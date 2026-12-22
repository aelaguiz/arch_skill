#!/usr/bin/env python3
"""Read Artificial Analysis's per-model, per-level scores into two CSV files.

Its tables show a handful of models; the page's own data carries every model at
every thinking level. This fetches the two public pages, or reads copies saved
with --models-html / --agents-html, and writes:

  <out>/aa-models-<date>.csv   intelligence index, its parts, cost and minutes a task
  <out>/aa-coding-<date>.csv   coding agent index and its three parts, in each maker's CLI

It reads and formats. What the numbers mean for routing is the reader's call.
"""

import argparse
import csv
import datetime
import json
import pathlib
import re
import sys
import urllib.request

MODELS_URL = "https://artificialanalysis.ai/leaderboards/models"
AGENTS_URL = "https://artificialanalysis.ai/agents/coding-agents"
LEVELS = ["minimal", "low", "medium", "high", "xhigh", "max", "persistent"]
MODEL_COLUMNS = {
    "briefcase_elo": "aa-briefcase",
    "terminal_pct": "terminalbench-4-1",
    "merge_pct": "frontiercode-2-0",
    "workflows_pct": "automationbench-aa",
    "long_documents_pct": "gdp-pdf",
    "hard_questions_pct": "hle-diamond",
    "does_not_invent_pct": "omniscience-non-hallucination",
}
PERCENT = {"terminal_pct", "merge_pct", "workflows_pct", "long_documents_pct",
           "hard_questions_pct", "does_not_invent_pct"}


def page(source: str | None, url: str) -> str:
    if source:
        return pathlib.Path(source).read_text(encoding="utf-8", errors="replace")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", errors="replace")


def embedded(html: str) -> str:
    """Join the strings a Next.js page streams its data in."""
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', html)
    return "".join(json.loads(f'"{chunk}"') for chunk in chunks)


def objects(text: str, opening: str):
    decoder = json.JSONDecoder()
    for match in re.finditer(opening, text):
        try:
            yield decoder.raw_decode(text, match.start())[0]
        except json.JSONDecodeError:
            continue


def split_level(name: str) -> tuple[str, str]:
    match = re.search(r"\s*\(([^)]*)\)\s*$", name)
    if not match:
        return name, ""
    return name[: match.start()], match.group(1).split(",")[0].strip().lower()


def rounded(value, digits=1):
    return "" if value is None else round(value, digits)


def model_rows(text: str) -> list[dict]:
    rows = {}
    for item in objects(text, r'\{"id":"[0-9a-f-]{36}","release":'):
        name = item.get("shortName") or item.get("name")
        if not name or "scores" not in item or item.get("intelligenceIndex") is None:
            continue
        model, level = split_level(name)
        seconds = item.get("intelligenceIndexTimePerTask")
        row = {
            "model": model,
            "level": level,
            "index": rounded(item["intelligenceIndex"]),
            "usd_per_task": rounded(item.get("intelligenceIndexCostPerTask"), 2),
            "minutes_per_task": rounded(seconds / 60 if seconds else None),
        }
        for column, key in MODEL_COLUMNS.items():
            value = item["scores"].get(key)
            if value is not None and column in PERCENT:
                value *= 100
            row[column] = rounded(value, 0 if column == "briefcase_elo" else 1)
        rows[name] = row
    return list(rows.values())


def coding_rows(text: str) -> list[dict]:
    rows = {}
    for item in objects(text, r'\{"id":"[0-9a-f]{32}","isDefault"'):
        label = item.get("shortLabel")
        parts = {e["datasetIndexName"]: e["mean"].get("reward") for e in item.get("evals", [])}

        def part(word):
            value = next((v for k, v in parts.items() if word in k), None)
            return rounded(value * 100 if value is not None else None)

        if not label or item.get("indexScore") is None:
            continue
        agent, level = split_level(label)
        mean = item.get("mean", {})
        seconds = mean.get("agentWallTimeSec")
        rows[label] = {
            "agent": agent,
            "level": level,
            "index": rounded(item["indexScore"] * 100),
            "merge_pct": part("frontiercode"),
            "code_questions_pct": part("qna"),
            "terminal_pct": part("terminal"),
            "usd_per_task": rounded(mean.get("costUsd"), 2),
            "minutes_per_task": rounded(seconds / 60 if seconds else None),
        }
    return list(rows.values())


def write(path: pathlib.Path, rows: list[dict], name_key: str) -> None:
    rank = {level: i for i, level in enumerate(LEVELS)}
    rows.sort(key=lambda r: (r[name_key], rank.get(r["level"], len(rank))))
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{path}: {len(rows)} rows")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="folder for the two CSV files")
    parser.add_argument("--models-html", help="a saved copy of the models page")
    parser.add_argument("--agents-html", help="a saved copy of the coding agents page")
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    models = model_rows(embedded(page(args.models_html, MODELS_URL)))
    coding = coding_rows(embedded(page(args.agents_html, AGENTS_URL)))
    if not models or not coding:
        print("No scores found: the page's data has changed shape. Read the page itself.", file=sys.stderr)
        return 1
    write(out / f"aa-models-{today}.csv", models, "model")
    write(out / f"aa-coding-{today}.csv", coding, "agent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
