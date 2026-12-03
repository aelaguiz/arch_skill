"""Decision deck attachments: the whole documents behind a diff decision, opened from its slide.

A diff slide shows the change as a redline; the owner sometimes needs the full document it changes, or the source
it quotes. A diff decision may name them: "attachments": {"files": [{"id", "label", "file"}]}, each a visible .txt,
.md or .html file under the spec's folder, reached with no symlink. serve reads each file once at start (snapshot),
through the same one-part-at-a-time, no-symlink open as a video clip (decision_deck_evidence_files.open_under), and
serves the bytes from memory at /attachment/<sha16>.<ext>, the first 16 hex digits of their SHA-256, as pictures and
clips are: nothing else in the folder is reachable, a restarted server answers the same link for the same bytes, and
a file changed since an open page was drawn is a 404 there rather than other words under the old label. HTML opens
under a sandbox CSP with no script. The slide shows one link per file under the redline; `text` lists each by its
label. The check stamp covers each file's hash, so an edit after a CLEAN check is named. Stdlib only.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from decision_deck_core import ID_RE, safe_file  # noqa: E402
from decision_deck_evidence_files import PathError, open_under  # noqa: E402

MIME = {".txt": "text/plain; charset=utf-8", ".md": "text/plain; charset=utf-8",
        ".html": "text/html; charset=utf-8"}
MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_TOTAL_BYTES = 200 * 1024 * 1024
PREFIX = "/attachment/"
ROUTE = re.compile(re.escape(PREFIX) + r"([0-9a-f]{16}\.(?:txt|md|html))")
CSP = ("sandbox; default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; "
       "frame-ancestors 'none'")


@dataclass(frozen=True)
class Attachment:
    file: str
    label: str
    mime: str
    body: bytes

    @property
    def name(self) -> str:
        """`<sha16>.<ext>`: its route's last part, from its bytes."""
        return hashlib.sha256(self.body).hexdigest()[:16] + Path(self.file).suffix.lower()


def _file(root: Path, name) -> Path:
    """The attachment's path under `root`; ValueError naming why it cannot be one."""
    if (not isinstance(name, str) or "\\" in name or "\x00" in name or name.startswith("~")
            or any(not p or p.startswith(".") for p in name.split("/"))):
        raise ValueError("file must be a visible relative path under the spec folder")
    path = safe_file(root, name, decode=False)
    if path is None or path != root / name:
        raise ValueError("file must exist under the spec folder without a symlink")
    if path.suffix.lower() not in MIME:
        raise ValueError(f"file must have one of these extensions: {', '.join(MIME)}")
    return path


def check_declaration(dec: dict, root: Path, where: str, errors: list) -> None:
    """Append every problem with a decision's "attachments"; nothing when it has none."""
    if "attachments" not in dec:
        return
    block = dec["attachments"]
    where += " attachments"
    if not isinstance(block, dict) or set(block) != {"files"}:
        errors.append(f"{where}: use an object with 'files'")
        return
    evidence = dec.get("evidence")
    if not isinstance(evidence, dict) or evidence.get("kind") != "diff":
        errors.append(f"{where}: only a diff decision can declare attachments")
    entries = block.get("files")
    if not isinstance(entries, list) or not entries:
        errors.append(f"{where}: 'files' must be a non-empty list of id, label and file objects")
        return
    seen = set()
    for n, entry in enumerate(entries, 1):
        item = f"{where} file {n}"
        if not isinstance(entry, dict) or set(entry) != {"id", "label", "file"}:
            errors.append(f"{item}: expected an object with 'id', 'label' and 'file'")
            continue
        key = entry["id"]
        if not isinstance(key, str) or not ID_RE.fullmatch(key) or key in seen:
            errors.append(f"{item}: use a unique id matching {ID_RE.pattern}")
        else:
            seen.add(key)
        if not isinstance(entry["label"], str) or not entry["label"].strip():
            errors.append(f"{item}: use a nonblank link label")
        try:
            _file(root, entry["file"])
        except ValueError as exc:
            errors.append(f"{item}: {exc}")


def snapshot(spec: dict) -> dict[tuple[str, str], Attachment]:
    """(decision id, attachment id) -> its bytes, read once now; OSError naming the file when one is reached through
    a symlink, is no longer a regular file, is over the caps or is not UTF-8 text."""
    files = {}
    total = 0
    for dec in spec["decisions"]:
        for entry in (dec.get("attachments") or {}).get("files", []):
            try:
                path = _file(spec["root"], entry["file"])
                limit = min(MAX_FILE_BYTES, MAX_TOTAL_BYTES - total)
                with os.fdopen(open_under(spec["root"], entry["file"], "attachment"), "rb") as fh:
                    body = fh.read(limit + 1)
                if len(body) > limit:
                    raise ValueError("attachment exceeds the 25 MiB file or 200 MiB deck limit")
                body.decode("utf-8")
            except PathError as exc:
                raise OSError(f"attachment {entry['file']} {exc.why}") from exc
            except (OSError, ValueError) as exc:
                raise OSError(f"attachment {entry['file']}: {exc}") from exc
            files[dec["id"], entry["id"]] = Attachment(entry["file"], entry["label"], MIME[path.suffix.lower()], body)
            total += len(body)
    return files


def manifest(files: dict) -> dict[str, dict[str, str]]:
    """"<decision id>/<attachment id>" -> its file and SHA-256, for the check stamp."""
    return {f"{did}/{key}": {"file": item.file, "sha256": hashlib.sha256(item.body).hexdigest()}
            for (did, key), item in files.items()}


def routes_of(files: dict) -> tuple[dict[tuple[str, str], str], dict[str, Attachment]]:
    """((decision id, attachment id) -> its URL path, `<sha16>.<ext>` -> the attachment it serves)."""
    return ({key: PREFIX + item.name for key, item in files.items()},
            {item.name: item for item in files.values()})


def lookup(path: str, by_name: dict) -> Attachment | None:
    """The attachment a request path names, or None."""
    match = ROUTE.fullmatch(path)
    return by_name.get(match.group(1)) if match else None


def links_html(dec: dict, routes: dict) -> str:
    """The slide's links to its attachments, one line under the evidence; "" when it has none."""
    links = []
    for entry in (dec.get("attachments") or {}).get("files", []):
        url = routes.get((dec["id"], entry["id"]))
        if url:
            links.append(f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(entry["label"])}</a>')
    return f'<p class="src">{" · ".join(links)}</p>' if links else ""


def text_lines(dec: dict) -> list[str]:
    """One `text` line per attachment, by its label (never its file name)."""
    return [f"[Attachment, opens from the slide] {' '.join(entry['label'].split())}"
            for entry in (dec.get("attachments") or {}).get("files", [])]
