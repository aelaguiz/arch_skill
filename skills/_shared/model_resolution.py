"""Shared runtime/model/effort resolution for arch_skill subprocesses.

This module is deterministic plumbing for skill scripts. It encodes the
provider-owned routing rule: Codex runs GPT/GBT/OpenAI models and Fugu profiles,
Claude Code runs supported Claude models, Cursor Agent runs Composer 2.5 Fast,
Grok CLI runs Grok models, Kimi Code runs Kimi models, and the Antigravity
CLI (`agy`) runs Gemini models. `agy` also lists Claude and GPT-OSS models;
those are never routed through `agy`.
Cross-provider phrases fail loud instead of routing an expensive model through
the wrong harness.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any


VALID_RUNTIMES = {"agent", "agy", "claude", "codex", "grok", "kimi"}
VALID_EFFORTS = {"low", "medium", "high", "xhigh", "max", "ultra"}
PREFERRED_CODEX_MODEL = "gpt-6.2-sol"
PREFERRED_ASTRA_MODEL = "gpt-6.3-astra"
PREFERRED_CODEX_EFFORT = "xhigh"
PREFERRED_GROK_MODEL = "grok-4.6"
PREFERRED_KIMI_MODEL = "kimi-code/k3"
KIMI_DEFAULT_EFFORT = "max"
KIMI_EFFORT_ENV = "KIMI_MODEL_THINKING_EFFORT"
KIMI_NO_AUTO_UPDATE_ENV = "KIMI_CODE_NO_AUTO_UPDATE"
PREFERRED_AGY_MODEL = "gemini-4-neon"
AGY_HELIUM_MODEL = "gemini-helium"
AGY_HYDROGEN_MODEL = "gemini-4-hydrogen"
AGY_CARBON_MODEL = "gemini-4-carbon"
PREFERRED_AGY_EFFORT = "high"
# Every scripted agy launch streams events, waits for the whole turn (older
# builds stopped print mode after 5 minutes), and skips permission prompts a
# headless run cannot answer.
AGY_HEADLESS_ARGS = (
    "--output-format",
    "stream-json",
    "--print-timeout",
    "0",
    "--dangerously-skip-permissions",
)
CODEX_6_VARIANTS = ("sol", "luna")
CODEX_56_VARIANTS = ("terra",)
CODEX_BARE_MODELS = {
    "sol": PREFERRED_CODEX_MODEL,
    "astra": PREFERRED_ASTRA_MODEL,
    "luna": "gpt-6-luna",
    "terra": "gpt-6.1-terra",
}
# The newest of each family. A Codex whose bundled catalog predates a release, or
# that cannot refresh its catalog, omits it, so these are a floor for bare family
# names and resolve even when discovery does not list them.
CODEX_NEWEST_KNOWN_MODELS = frozenset({PREFERRED_CODEX_MODEL, PREFERRED_ASTRA_MODEL})
BLOCKED_CODEX_MODELS = frozenset({"gpt-5.4", "gpt-5.5"})

_CLAUDE_FAMILIES = {"fable", "opus", "sonnet"}
_CODEX_6_VARIANT_PATTERN = "|".join(CODEX_6_VARIANTS)
_CODEX_56_VARIANT_PATTERN = "|".join(CODEX_56_VARIANTS)
_CODEX_VARIANT_PATTERN = "|".join(CODEX_BARE_MODELS)
_CODEX_SUFFIX_PATTERN = "|".join(
    ("mini", "codex", "spark", "astra", *CODEX_6_VARIANTS, *CODEX_56_VARIANTS)
)
_CODEX_FAMILY_RE = re.compile(
    r"\b(?:gpt|gbt)[\s_-]*(?P<version>\d+(?:\.\d+)?)"
    rf"(?P<suffix>(?:[\s_-]*(?:{_CODEX_SUFFIX_PATTERN}))*)\b",
    re.IGNORECASE,
)
_CODEX_56_COMPACT_RE = re.compile(
    rf"\b(?:gpt|gbt)[\s_-]*56[\s_-]*(?P<variant>{_CODEX_56_VARIANT_PATTERN})"
    r"(?:[\s_-]*(?:xhigh|xi|x))?\b",
    re.IGNORECASE,
)
_CODEX_6_COMPACT_RE = re.compile(
    rf"\b(?:gpt|gbt)[\s_-]*6[\s_-]*(?P<variant>{_CODEX_6_VARIANT_PATTERN})"
    r"(?:[\s_-]*(?:xhigh|xi|x))?\b",
    re.IGNORECASE,
)
_CODEX_61_COMPACT_RE = re.compile(
    r"\b(?:gpt|gbt)[\s_-]*6\.?1[\s_-]*sol"
    r"(?:[\s_-]*(?:xhigh|xi|x))?\b",
    re.IGNORECASE,
)
_CODEX_NAMED_VERSION_RE = re.compile(
    r"\b(?P<family>sol|astra)[\s_-]*(?P<version>\d+(?:\.\d+)?)\b", re.IGNORECASE
)
_ASTRA_VERSION_FIRST_RE = re.compile(
    r"\b(?P<version>\d+\.\d+)[\s_-]*astra\b", re.IGNORECASE
)
_CODEX_BARE_VARIANT_RE = re.compile(
    rf"\b(?P<variant>{_CODEX_VARIANT_PATTERN})\b", re.IGNORECASE
)
_BLOCKED_GPT55_COMPACT_RE = re.compile(
    r"\b(?:gpt|gbt)[\s_-]*55(?:[\s_-]*(?:xhigh|xi|x))?\b",
    re.IGNORECASE,
)
_FUGU_MODEL_RE = re.compile(r"\bfugu(?:[\s_-]*ultra)?\b", re.IGNORECASE)
_FUGU_EFFORTS = {
    "fugu": {"high"},
    "fugu-ultra": {"high", "xhigh", "max"},
}
_FUGU_PROFILE_DEFAULT_EFFORTS = {
    "fugu": "high",
    "fugu-ultra": "xhigh",
}
_CODEX_ULTRA_MODELS = {
    PREFERRED_ASTRA_MODEL,
    "gpt-6.2-astra",
    "gpt-6.2-sol",
    "gpt-6-astra",
    "gpt-6-sol",
    "gpt-6.1-sol",
    "gpt-5.6-terra",
    "gpt-6.1-terra",
}
_CLAUDE_EFFORTS = {"low", "medium", "high", "xhigh", "max"}
_KIMI_EFFORTS = {"low", "medium", "high", "xhigh", "max"}
_AGY_EFFORTS = {"low", "medium", "high", "xhigh"}
_AGY_CARBON_EFFORTS = {"low", "medium", "high"}
_AGY_KEYWORD_RE = re.compile(
    r"\b(agy|antigravity|gemini|neon|helium|hydrogen|carbon|argon)\b", re.IGNORECASE
)
_AGY_SLUG_RE = re.compile(
    r"\bgemini-(?:\d[a-z0-9.]*(?:-[a-z0-9.]+)+|helium(?:-[a-z0-9.]+)*)\b", re.IGNORECASE
)
_AGY_EFFORT_SUFFIX_RE = re.compile(
    r"-(?:none|minimal|low|medium|high|xhigh|max|ultra)$", re.IGNORECASE
)
_AGY_NATURAL_RE = re.compile(
    r"\b(?:gemini[\s_]*(?P<version>\d+(?:\.\d+)?)?[\s_]*)?(?P<family>neon|helium|hydrogen|carbon)\b"
    r"(?:[\s_-]*v?(?P<post_version>\d+(?:\.\d+)?)\b)?",
    re.IGNORECASE,
)
_AGY_OTHER_FAMILY_RE = re.compile(
    r"\b(?P<flash_lite>flash[\s_-]*lite)\b|\b(?P<family>pro|nano|lite|flash|composer)\b",
    re.IGNORECASE,
)
_AGY_RETIRED_RE = re.compile(r"\bargon\b", re.IGNORECASE)
_AGY_UNSUPPORTED_EFFORT_RE = re.compile(r"\b(none|minimal|off)\b", re.IGNORECASE)
_AGY_SIGN_IN_RE = re.compile(r"sign[\s-]*in|log[\s-]*in|authenticat", re.IGNORECASE)
_AGY_NATURAL_MODELS = {
    "neon": ("4", PREFERRED_AGY_MODEL),
    "helium": (None, AGY_HELIUM_MODEL),
    "hydrogen": ("4", AGY_HYDROGEN_MODEL),
    "carbon": ("4", AGY_CARBON_MODEL),
}
_AGY_MODEL_CHOICES = (
    f"{PREFERRED_AGY_MODEL!r}, {AGY_HELIUM_MODEL!r}, {AGY_HYDROGEN_MODEL!r}, "
    f"{AGY_CARBON_MODEL!r}, or an exact gemini-* id"
)
_CLAUDE_FAMILY_RE = re.compile(
    r"\b(?P<family>fable|opus|sonnet|haiku)"
    r"(?:[\s_-]*(?P<version>\d+(?:[\.-]\d+)*))?\b",
    re.IGNORECASE,
)
_GROK_MODEL_RE = re.compile(r"\bgrok(?:[-_][a-z0-9.]+)+\b", re.IGNORECASE)
_KIMI_MODEL_RE = re.compile(
    r"(?<![a-z0-9])(?:kimi-code/k3|kimi(?:[-_\s]+code)?[-_\s]+k3|k3)(?![a-z0-9])",
    re.IGNORECASE,
)
_KIMI_ALIAS_RE = re.compile(
    r"(?<![a-z0-9])kimi-code/(?P<alias>[a-z0-9._-]+)",
    re.IGNORECASE,
)
_KIMI_VERSION_RE = re.compile(
    r"(?<![a-z0-9])k(?P<version>\d+(?:\.\d+)?)(?![a-z0-9])",
    re.IGNORECASE,
)
_NATURAL_GROK_VERSION_RE = re.compile(
    r"\bgrok(?:[\s_]+(?:cli|build))?"
    r"(?:[\s_]+(?:version|model))?[\s_]+v?"
    r"(?P<version>\d+(?:\.\d+)*)(?![a-z0-9])",
    re.IGNORECASE,
)
_GROK_CATALOG_EFFORTS = {"low", "medium", "high"}
_GROK_MODELS_WITH_CATALOG_EFFORTS = frozenset({"grok-4.5", "grok-4.6"})
_ROLE_ALIASES = {
    "planner": "epic_planner",
    "plan": "epic_planner",
    "implementation": "implementation_worker",
    "implementer": "implementation_worker",
    "worker": "implementation_worker",
    "repair": "repair_worker",
    "fixer": "repair_worker",
    "critics": "critic",
}


@dataclass(frozen=True)
class ResolvedExecution:
    runtime: str
    model: str
    effort: str
    runtime_source: str
    model_source: str
    effort_source: str
    source_quote: str
    resolution_reason: str
    codex_profile: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "runtime": self.runtime,
            "model": self.model,
            "effort": self.effort,
            "codex_profile": self.codex_profile,
            "runtime_source": self.runtime_source,
            "model_source": self.model_source,
            "effort_source": self.effort_source,
            "source_quote": self.source_quote,
            "resolution_reason": self.resolution_reason,
        }


class ModelResolutionError(ValueError):
    """Raised when a model phrase cannot be safely resolved."""


def execution_sha256(payload: dict[str, Any]) -> str:
    """Hash a resolved execution policy with stable JSON ordering."""

    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def codex_model_or_profile_args(
    model: str,
    effort: str,
    *,
    codex_profile: str = "",
) -> list[str]:
    """Return Codex CLI argv for a normal model id or local profile.

    Fugu runs through Codex profiles so the selected provider and custom model
    catalog load from `$CODEX_HOME/<profile>.config.toml`. Ordinary Codex
    models still use `--model`.
    """

    if codex_profile:
        args = ["-p", codex_profile]
        default_effort = _FUGU_PROFILE_DEFAULT_EFFORTS.get(codex_profile)
        if effort and effort != default_effort:
            args.extend(["-c", f'model_reasoning_effort="{effort}"'])
        return args
    _reject_blocked_codex_model(model)
    return ["--model", model, "-c", f'model_reasoning_effort="{effort}"']


def astra_resume_args(model: str, effort: str) -> list[str]:
    """Astra turns need the resolved flags again or resume can select the default Sol."""
    return codex_model_or_profile_args(model, effort) if model.endswith("-astra") else []


def kimi_model_args(model: str) -> list[str]:
    """Return the Kimi Code CLI argv that pins an exact model alias."""

    return ["-m", model]


def agy_model_args(model: str, effort: str) -> list[str]:
    """Return the Antigravity CLI argv that pins an exact model and effort."""

    return ["--model", model, "--effort", effort]


def agy_prompt_arg(prompt: str) -> str:
    """Return the print-mode prompt as one attached argv value.

    The attached form keeps a prompt that looks like a flag from being read
    as one.
    """

    return f"--print={prompt}"


def discover_codex_models() -> list[str]:
    """Return model ids from `codex debug models` when available.

    This is intentionally conservative. If the CLI is absent or the command
    shape drifts, callers get an empty list and must ask for a runnable id
    instead of guessing.
    """

    if shutil.which("codex") is None:
        return []
    proc = subprocess.run(
        ["codex", "debug", "models"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []

    candidates: set[str] = set()
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        payload = None
    if isinstance(payload, dict):
        for item in payload.get("models", []):
            slug = item.get("slug") if isinstance(item, dict) else item
            if isinstance(slug, str) and slug.strip():
                candidates.add(slug.strip().lower())
        if candidates:
            return sorted(candidates)

    for token in re.findall(
        r"\b(?:(?:gpt|gbt)-[a-z0-9._-]+|o\d[a-z0-9._-]*)\b",
        proc.stdout,
        re.IGNORECASE,
    ):
        cleaned = token.strip("`'\",:;()[]{}")
        if cleaned:
            candidates.add(cleaned.lower())
    return sorted(candidates)


def discover_grok_models() -> list[str]:
    """Return model ids from `grok models` when available."""

    if shutil.which("grok") is None:
        return []
    proc = subprocess.run(
        ["grok", "models"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    candidates: set[str] = set()
    for token in re.findall(r"\bgrok-\S+", proc.stdout):
        cleaned = token.strip("`'\",:;()[]{}")
        if cleaned:
            candidates.add(cleaned)
    return sorted(candidates)


def discover_kimi_models() -> list[str]:
    """Return provider/model aliases from `kimi provider list --json`.

    Kimi Code exposes the runnable aliases as keys of the top-level `models`
    object. Treat any other output shape as unavailable rather than guessing.
    """

    if shutil.which("kimi") is None:
        return []
    proc = subprocess.run(
        ["kimi", "provider", "list", "--json"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return []
    if not isinstance(payload, dict):
        return []
    models = payload.get("models")
    if not isinstance(models, dict):
        return []
    return sorted(
        alias.strip().lower()
        for alias in models
        if isinstance(alias, str) and alias.strip()
    )


def discover_agy_models() -> list[str]:
    """Return base model ids from `agy models` when available.

    Each model line is `<id>\t<display name>`, and each id carries its effort
    as a suffix (`gemini-4-neon-high`). Return the ids without that suffix.
    Any other output shape is treated as unavailable rather than guessed.
    """

    if shutil.which("agy") is None:
        return []
    proc = subprocess.run(
        ["agy", "models"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        if _AGY_SIGN_IN_RE.search(proc.stdout):
            raise ModelResolutionError(
                "agy is installed but not signed in (`agy models`: "
                f"{proc.stdout.strip()[:200]!r}). A headless agy run would open the "
                "Google sign-in page in the browser, so no agy run can start until "
                "someone signs in by running `agy` interactively"
            )
        return []
    return parse_agy_models(proc.stdout)


def check_agy_ready(model: str) -> None:
    """Fail before an agy launch that cannot work.

    Raises when agy is signed out, or when its catalog is readable and lacks
    `model`. Call it immediately before starting an agy process.
    """

    models = discover_agy_models()
    if models and model not in models:
        gemini_models = ", ".join(m for m in models if m.startswith("gemini-"))
        raise ModelResolutionError(
            f"agy does not list {model!r} for this sign-in; it lists: "
            f"{gemini_models or '<no Gemini models>'}"
        )


def parse_agy_models(text: str) -> list[str]:
    """Parse `agy models` output into sorted base model ids."""

    candidates: set[str] = set()
    for line in text.splitlines():
        if "\t" not in line:
            continue
        model_id = line.split("\t", 1)[0].strip().lower()
        if not model_id or " " in model_id:
            continue
        candidates.add(_AGY_EFFORT_SUFFIX_RE.sub("", model_id))
    return sorted(candidates)


def resolve_execution_phrase(
    source_quote: str,
    *,
    codex_models: list[str] | None = None,
    agent_models: list[str] | None = None,
    grok_models: list[str] | None = None,
    kimi_models: list[str] | None = None,
    agy_models: list[str] | None = None,
) -> ResolvedExecution:
    """Resolve a compact user phrase into runtime/model/effort.

    Examples:
    - "Claude Fable 5.1 high" -> claude / claude-fable-5-1 / high
    - "Claude Opus 5.6 xhigh" -> claude / claude-opus-5-6 / xhigh
    - "codex gpt 5.4 mini high" -> codex / gpt-5.4-mini / high
    - "GPT6SOLXI" -> codex / gpt-6-sol / xhigh
    - "GPT61SOLXI" -> codex / gpt-6.1-sol / xhigh
    - "Sol 6.1 high" -> codex / gpt-6.1-sol / high
    - "codex" -> codex / gpt-6.2-sol / xhigh
    - "sol" -> codex / gpt-6.2-sol / xhigh
    - "astra" -> codex / gpt-6.3-astra / xhigh
    - "luna xhigh" -> codex / gpt-6-luna / xhigh
    - "terra xhigh" -> codex / gpt-6.1-terra / xhigh
    - "GPT56TERRAXI" -> codex / gpt-5.6-terra / xhigh
    - "codex high" -> codex / gpt-6.2-sol / high
    - "Fugu high" -> codex / profile fugu / high
    - "Fugu Ultra xhigh" -> codex / profile fugu-ultra / xhigh
    - "cursor agent composer-2.5-fast" -> agent / composer-2.5-fast / encoded-in-model
    - "cursor agent composer 2.5" -> agent / composer-2.5-fast / encoded-in-model
    - "grok build high" -> grok / grok-4.6 / high
    - "grok composer 2.5 high" -> grok / grok-composer-2.5-fast / high
    - "kimi k3" -> kimi / kimi-code/k3 / max
    - "kimi-code/k3 xhigh" -> kimi / kimi-code/k3 / xhigh
    - "gemini" -> agy / gemini-4-neon / high
    - "gemini neon medium" -> agy / gemini-4-neon / medium
    - "gemini-4-neon-xhigh" -> agy / gemini-4-neon / xhigh
    - "helium xhigh" -> agy / gemini-helium / xhigh
    - "hydrogen high" -> agy / gemini-4-hydrogen / high
    - "carbon" -> agy / gemini-4-carbon / high

    The function raises ModelResolutionError when a required value is missing
    or when exact-version-preserving model discovery is impossible. Cursor
    Agent is Composer-only even if the local CLI lists other model ids.
    """

    raw = source_quote.strip()
    if not raw:
        raise ModelResolutionError("execution phrase is empty")

    lowered = raw.lower()
    effort = _extract_effort(lowered)
    runtime, runtime_source = _infer_runtime(lowered)
    if runtime is None:
        raise ModelResolutionError(
            f"could not infer runtime from {raw!r}; name claude, codex, agent, grok, kimi, or agy"
        )
    fugu_candidate = (
        _extract_fugu_model_candidate(lowered) if runtime == "codex" else None
    )

    codex_profile = ""
    model_source = "explicit"
    if runtime == "claude":
        model = _resolve_claude_model(raw)
    elif runtime == "codex":
        model, model_source = _resolve_codex_model(
            raw, codex_models=codex_models
        )
        if fugu_candidate is not None:
            codex_profile = model
    elif runtime == "agent":
        model = _resolve_agent_model(raw, agent_models=agent_models)
    elif runtime == "grok":
        model, model_source = _resolve_grok_model(raw, grok_models=grok_models)
    elif runtime == "agy":
        model, model_source = _resolve_agy_model(raw, agy_models=agy_models)
    else:
        model, model_source = _resolve_kimi_model(raw, kimi_models=kimi_models)

    effort_source = "explicit"
    if effort is None and fugu_candidate is not None:
        effort = _FUGU_PROFILE_DEFAULT_EFFORTS[fugu_candidate]
        effort_source = "profile_default"
    if (
        effort is None
        and runtime == "codex"
        and (model.endswith("-astra") or model in {PREFERRED_CODEX_MODEL, "gpt-6.1-sol", "gpt-6-sol"})
    ):
        effort = PREFERRED_CODEX_EFFORT
        effort_source = "preference_default"
    if effort is None and runtime == "kimi":
        effort = KIMI_DEFAULT_EFFORT
        effort_source = "model_default"
    if effort is None and runtime == "agy":
        unsupported = _AGY_UNSUPPORTED_EFFORT_RE.search(lowered)
        if unsupported:
            raise ModelResolutionError(
                f"{raw!r} names effort {unsupported.group(1)!r}, but agy supports only: "
                + ", ".join(sorted(_AGY_EFFORTS))
            )
        effort = PREFERRED_AGY_EFFORT
        effort_source = "preference_default"
    if effort is None and runtime != "agent":
        raise ModelResolutionError(
            f"could not infer effort from {raw!r}; name an effort supported "
            "by the selected runtime and model"
        )

    if runtime == "claude":
        _validate_claude_effort(effort or "", raw)
    elif runtime == "codex":
        _validate_codex_effort(model, effort or "", raw)
    elif runtime == "agent":
        _validate_agent_effort(effort or "", raw)
        effort = f"encoded-in-model:{effort}" if effort else "encoded-in-model"
    elif runtime == "grok":
        _validate_grok_effort(model, effort or "", raw)
    elif runtime == "agy":
        _validate_agy_effort(model, effort or "", raw)
    else:
        _validate_kimi_effort(effort or "", raw)

    return ResolvedExecution(
        runtime=runtime,
        model=model,
        effort=effort or "",
        runtime_source=runtime_source,
        model_source=model_source,
        effort_source=effort_source,
        source_quote=source_quote,
        resolution_reason=(
            f"{source_quote!r} resolved to runtime={runtime}, model={model}, "
            f"effort={effort}, model_source={model_source}, "
            f"codex_profile={codex_profile or '<none>'} "
            "with exact model family/version preservation."
        ),
        codex_profile=codex_profile,
    )


def resolve_role_execution_policy(
    role_sources: dict[str, str],
    *,
    codex_models: list[str] | None = None,
    agent_models: list[str] | None = None,
    grok_models: list[str] | None = None,
    kimi_models: list[str] | None = None,
    agy_models: list[str] | None = None,
    poll_seconds: int = 180,
    quiet_floor_seconds: int = 900,
    stuck_floor_seconds: int = 1800,
    max_runtime_seconds: int = 7200,
    approval_policy: str = "auto_after_decomposition",
) -> dict[str, Any]:
    """Resolve arch-epic automatic-mode role execution choices.

    Role values may be ordinary execution phrases or `same as <role>`.
    References are resolved after the target role has a concrete execution
    block. Cycles and unknown roles fail loud.
    """

    if poll_seconds <= 0:
        raise ModelResolutionError("poll_seconds must be a positive integer")
    if quiet_floor_seconds <= 0:
        raise ModelResolutionError("quiet_floor_seconds must be a positive integer")
    if stuck_floor_seconds < quiet_floor_seconds:
        raise ModelResolutionError(
            "stuck_floor_seconds must be greater than or equal to quiet_floor_seconds"
        )
    if max_runtime_seconds < stuck_floor_seconds:
        raise ModelResolutionError(
            "max_runtime_seconds must be greater than or equal to stuck_floor_seconds"
        )

    pending = dict(role_sources)
    resolved: dict[str, dict[str, str]] = {}

    while pending:
        progressed = False
        for role, phrase in list(pending.items()):
            phrase_clean = phrase.strip()
            same_as = _same_as_role(phrase_clean)
            if same_as is not None:
                if same_as not in role_sources:
                    raise ModelResolutionError(
                        f"role {role!r} references unknown role {same_as!r}"
                    )
                if same_as not in resolved:
                    continue
                inherited = dict(resolved[same_as])
                inherited.update(
                    {
                        "source": f"same_as:{same_as}",
                        "source_quote": phrase,
                        "resolution_reason": (
                            f"{role} inherits runtime/model/effort from {same_as}."
                        ),
                    }
                )
                resolved[role] = inherited
            else:
                block = resolve_execution_phrase(
                    phrase_clean,
                    codex_models=codex_models,
                    agent_models=agent_models,
                    grok_models=grok_models,
                    kimi_models=kimi_models,
                    agy_models=agy_models,
                ).to_dict()
                block["source"] = "user_table"
                resolved[role] = block
            del pending[role]
            progressed = True
        if not progressed:
            cycle = ", ".join(sorted(pending))
            raise ModelResolutionError(
                f"could not resolve role references, possible cycle among: {cycle}"
            )

    policy = {
        "schema_version": 1,
        "approval_policy": approval_policy,
        "poll_seconds": poll_seconds,
        "quiet_floor_seconds": quiet_floor_seconds,
        "stuck_floor_seconds": stuck_floor_seconds,
        "max_runtime_seconds": max_runtime_seconds,
        "roles": resolved,
        "source_quotes": role_sources,
    }
    policy["execution_sha256"] = execution_sha256(policy)
    return policy


def _extract_effort(lowered: str) -> str | None:
    normalized = re.sub(
        r"\bfugu[\s_-]*ultra\b",
        " fugu_profile ",
        lowered,
    )
    normalized = re.sub(
        r"\b(?:extra[\s_-]*high|x[\s_-]*high)\b",
        " xhigh ",
        normalized,
    )
    normalized = re.sub(
        rf"\b(?:gpt|gbt)[\s_-]*(?:55|56[\s_-]*(?:{_CODEX_56_VARIANT_PATTERN})|6\.?1[\s_-]*sol|6[\s_-]*(?:{_CODEX_6_VARIANT_PATTERN}))"
        r"[\s_-]*(?:xhigh|xi|x)\b",
        " xhigh ",
        normalized,
    )
    efforts = VALID_EFFORTS
    if re.search(r"\bastra\b", normalized):
        efforts = efforts | {"persistent"}
    found = sorted(
        effort
        for effort in efforts
        if re.search(rf"\b{effort}\b", normalized)
    )
    if len(found) == 1:
        return found[0]
    if len(found) > 1:
        raise ModelResolutionError(
            "execution phrase names multiple distinct effort levels "
            f"{found}; choose exactly one"
        )
    return None


def _infer_runtime(lowered: str) -> tuple[str | None, str]:
    has_codex = bool(
        re.search(r"\b(codex|openai|gpt|gbt|sakana|astra)\b", lowered)
        or _CODEX_56_COMPACT_RE.search(lowered)
        or _CODEX_6_COMPACT_RE.search(lowered)
        or _CODEX_61_COMPACT_RE.search(lowered)
        or _CODEX_NAMED_VERSION_RE.search(lowered)
        or _CODEX_BARE_VARIANT_RE.search(lowered)
        or _BLOCKED_GPT55_COMPACT_RE.search(lowered)
        or _FUGU_MODEL_RE.search(lowered)
    )
    has_claude = bool(
        re.search(r"\b(claude|anthropic|fable|opus|sonnet|haiku)\b", lowered)
    )
    has_agy = bool(_AGY_KEYWORD_RE.search(lowered))
    has_agent = bool(
        re.search(r"\b(cursor(?:[-\s]+agent)?|cursor-agent|agent)\b", lowered)
    )
    if has_agy and not re.search(r"\bcursor\b", lowered):
        # "Antigravity agent" names the agy harness; only Cursor's own name
        # selects Cursor Agent alongside an agy word.
        has_agent = False
    has_grok = bool(
        re.search(r"\b(grok|xai|x\.ai)\b", lowered)
        or _GROK_MODEL_RE.search(lowered)
    )
    has_kimi = bool(
        re.search(r"\b(kimi|moonshot|k3)\b", lowered)
        or _KIMI_MODEL_RE.search(lowered)
        or _KIMI_ALIAS_RE.search(lowered)
        or _KIMI_VERSION_RE.search(lowered)
    )
    has_composer = bool(
        re.search(r"(?<![a-z0-9])composer(?![a-z0-9])", lowered)
        or re.search(r"(?<![\d])2[-_.]5(?![\d])", lowered)
    )
    families = {
        "Codex": has_codex,
        "Claude": has_claude,
        "Cursor Agent": has_agent,
        "Grok": has_grok,
        "Kimi": has_kimi,
        "Gemini (agy)": has_agy,
    }
    selected = [name for name, present in families.items() if present]
    if len(selected) > 1:
        raise ModelResolutionError(
            "execution phrase names multiple runtime families "
            f"({', '.join(selected)}); split the roles"
        )
    if has_agy:
        return "agy", "inferred_from_model_family"
    if has_kimi:
        return "kimi", "inferred_from_model_family"
    if has_grok:
        return "grok", "inferred_from_model_family"
    if has_agent:
        return "agent", "inferred_from_runtime_name"
    if has_codex:
        return "codex", "inferred_from_model_family"
    if has_claude:
        return "claude", "inferred_from_model_family"
    if has_composer:
        raise ModelResolutionError(
            "Composer phrasing is ambiguous now that Cursor Agent and Grok both "
            "have Composer models; name Cursor Agent or Grok explicitly"
        )
    return None, "unresolved"


def _resolve_claude_model(raw: str) -> str:
    match = _CLAUDE_FAMILY_RE.search(raw)
    if not match:
        raise ModelResolutionError(
            f"could not find a Claude model family in {raw!r}"
        )
    family = match.group("family").lower()
    version = match.group("version")
    if family not in _CLAUDE_FAMILIES:
        raise ModelResolutionError(f"unsupported Claude family: {family}")
    if not version:
        return family
    normalized_version = version.replace(".", "-").replace("_", "-")
    return f"claude-{family}-{normalized_version}"


def _resolve_codex_model(
    raw: str,
    *,
    codex_models: list[str] | None,
) -> tuple[str, str]:
    candidate = _extract_fugu_model_candidate(raw.lower())
    if candidate is not None:
        return candidate, "codex_profile"
    if codex_models is None:
        codex_models = discover_codex_models()

    match = _CODEX_FAMILY_RE.search(raw)
    compact_variant = _CODEX_56_COMPACT_RE.search(raw)
    compact_6_variant = _CODEX_6_COMPACT_RE.search(raw)
    compact_61_variant = _CODEX_61_COMPACT_RE.search(raw)
    named_version = _CODEX_NAMED_VERSION_RE.search(raw)
    astra_version = _ASTRA_VERSION_FIRST_RE.search(raw)
    bare_variant = _CODEX_BARE_VARIANT_RE.search(raw)
    blocked_compact = _BLOCKED_GPT55_COMPACT_RE.search(raw)

    model_source = "explicit"
    if compact_61_variant:
        candidate = "gpt-6.1-sol"
    elif compact_6_variant:
        candidate = f"gpt-6-{compact_6_variant.group('variant').lower()}"
    elif compact_variant:
        candidate = f"gpt-5.6-{compact_variant.group('variant').lower()}"
    elif blocked_compact:
        candidate = "gpt-5.5"
    elif match:
        version = match.group("version")
        suffix_words = re.findall(
            rf"({_CODEX_SUFFIX_PATTERN})",
            match.group("suffix"),
            re.IGNORECASE,
        )
        candidate = f"gpt-{version}"
        if suffix_words:
            candidate += "-" + "-".join(word.lower() for word in suffix_words)
    elif named_version:
        candidate = f"gpt-{named_version.group('version')}-{named_version.group('family').lower()}"
    elif astra_version:
        candidate = f"gpt-{astra_version.group('version')}-astra"
    elif bare_variant:
        family = bare_variant.group("variant").lower()
        candidate = _newest_codex_model(family, CODEX_BARE_MODELS[family], codex_models)
    else:
        candidate = _newest_codex_model("sol", PREFERRED_CODEX_MODEL, codex_models)
        model_source = "default"

    resolved = _resolve_codex_candidate(raw, candidate, codex_models=codex_models)
    return resolved, model_source


def _newest_codex_model(family: str, fallback: str, models: list[str]) -> str:
    """A bare family name means its newest runnable version, never below a newest-known fallback."""
    versions = []
    floor = [fallback] if fallback in CODEX_NEWEST_KNOWN_MODELS else []
    for model in [*floor, *models]:
        match = re.fullmatch(rf"gpt-(\d+(?:\.\d+)*)-{family}", model.lower())
        if match:
            version = tuple(int(part) for part in match.group(1).split("."))
            versions.append((version, model.lower()))
    return max(versions)[1] if versions else fallback


def _resolve_codex_candidate(
    raw: str,
    candidate: str,
    *,
    codex_models: list[str] | None,
) -> str:
    _reject_blocked_codex_model(candidate)
    models = codex_models
    if models is None:
        models = discover_codex_models()
    normalized_models = [model.lower() for model in models]

    if not normalized_models:
        return candidate
    # An explicit 6.2 pin remains valid on clients whose catalog predates it.
    if (
        candidate in normalized_models
        or candidate in CODEX_NEWEST_KNOWN_MODELS
        or candidate == "gpt-6.2-astra"
    ):
        return candidate
    compatible = [
        model
        for model in normalized_models
        if _same_codex_family_and_version(candidate, model)
    ]
    if len(compatible) == 1:
        return compatible[0]
    if len(compatible) > 1:
        raise ModelResolutionError(
            f"{raw!r} matches multiple runnable Codex models: {compatible}"
        )
    raise ModelResolutionError(
        f"{raw!r} did not match an available Codex model with the same family "
        f"and exact version; candidate was {candidate!r}"
    )


def _reject_blocked_codex_model(model: str) -> None:
    normalized = model.strip().lower()
    if normalized not in BLOCKED_CODEX_MODELS:
        return
    raise ModelResolutionError(
        f"blocked Codex model {normalized!r}; use {PREFERRED_CODEX_MODEL!r} instead"
    )


def _same_codex_family_and_version(candidate: str, model: str) -> bool:
    return model == candidate


def _extract_fugu_model_candidate(lowered: str) -> str | None:
    if re.search(r"\bfugu[\s_-]*ultra\b", lowered):
        return "fugu-ultra"
    if re.search(r"\bfugu\b", lowered):
        return "fugu"
    return None


def _validate_codex_effort(model: str, effort: str, raw: str) -> None:
    allowed = _FUGU_EFFORTS.get(model)
    if allowed is not None and effort not in allowed:
        allowed_text = ", ".join(sorted(allowed))
        raise ModelResolutionError(
            f"{raw!r} uses effort {effort!r}, but {model!r} supports only: {allowed_text}"
        )
    if effort == "persistent" and model != PREFERRED_ASTRA_MODEL:
        raise ModelResolutionError(f"{model!r} does not advertise persistent")
    if effort != "ultra" or model in _CODEX_ULTRA_MODELS:
        return
    raise ModelResolutionError(
        f"{raw!r} uses effort 'ultra', but {model!r} does not advertise ultra"
    )


def _validate_claude_effort(effort: str, raw: str) -> None:
    if effort in _CLAUDE_EFFORTS:
        return
    allowed_text = ", ".join(sorted(_CLAUDE_EFFORTS))
    raise ModelResolutionError(
        f"{raw!r} uses effort {effort!r}, but Claude supports only: {allowed_text}"
    )


def _validate_agent_effort(effort: str, raw: str) -> None:
    if effort != "ultra":
        return
    raise ModelResolutionError(
        f"{raw!r} requests ultra, but Cursor Agent effort is encoded in the model id"
    )


def _validate_kimi_effort(effort: str, raw: str) -> None:
    if effort in _KIMI_EFFORTS:
        return
    allowed_text = ", ".join(sorted(_KIMI_EFFORTS))
    raise ModelResolutionError(
        f"{raw!r} uses effort {effort!r}, but Kimi supports only: {allowed_text}"
    )


def _validate_agy_effort(model: str, effort: str, raw: str) -> None:
    allowed = _AGY_CARBON_EFFORTS if model == AGY_CARBON_MODEL else _AGY_EFFORTS
    if effort in allowed:
        return
    allowed_text = ", ".join(sorted(allowed))
    raise ModelResolutionError(
        f"{raw!r} uses effort {effort!r}, but {model!r} in agy supports only: "
        f"{allowed_text}"
    )


def _resolve_agy_model(
    raw: str,
    *,
    agy_models: list[str] | None,
) -> tuple[str, str]:
    candidate, model_source = _extract_agy_model_candidate(raw.lower())
    models = agy_models
    if models is None:
        models = discover_agy_models()
    normalized_models = [model.strip().lower() for model in models if model.strip()]
    if not normalized_models or candidate in normalized_models:
        return candidate, model_source
    gemini_models = ", ".join(m for m in normalized_models if m.startswith("gemini-"))
    hint = (
        "; Gemini 4 Carbon in agy needs a Google AI Ultra sign-in"
        if candidate == AGY_CARBON_MODEL
        else ""
    )
    raise ModelResolutionError(
        f"{raw!r} did not match an available agy model id; candidate was "
        f"{candidate!r}; this agy sign-in lists: "
        f"{gemini_models or '<no Gemini models>'}{hint}"
    )


def _extract_agy_model_candidate(lowered: str) -> tuple[str, str]:
    if _AGY_RETIRED_RE.search(lowered):
        raise ModelResolutionError(
            "Gemini 4 Argon is retired and agy no longer runs it; name "
            f"{_AGY_MODEL_CHOICES}"
        )
    slug = _AGY_SLUG_RE.search(lowered)
    if slug:
        return _AGY_EFFORT_SUFFIX_RE.sub("", slug.group(0)), "explicit"
    other = _AGY_OTHER_FAMILY_RE.search(lowered)
    if other:
        family = "flash lite" if other.group("flash_lite") else other.group("family")
        raise ModelResolutionError(
            f"{family!r} is not an agy model this resolver routes; name "
            f"{_AGY_MODEL_CHOICES}"
        )
    natural = _AGY_NATURAL_RE.search(lowered)
    if natural:
        version, model = _AGY_NATURAL_MODELS[natural.group("family")]
        for named_version in (natural.group("version"), natural.group("post_version")):
            if named_version is None or named_version == version:
                continue
            raise ModelResolutionError(
                f"natural Gemini wording names unsupported version {named_version!r} "
                f"for {natural.group('family')!r}; use {model!r} or an exact "
                "gemini-* model id"
            )
        return model, "explicit"
    if re.search(r"\bgemini[\s_-]*\d", lowered):
        raise ModelResolutionError(
            "Gemini wording names a version without a model name; name "
            f"{_AGY_MODEL_CHOICES}"
        )
    return PREFERRED_AGY_MODEL, "default"


def _looks_like_agent_model_id(token: str) -> bool:
    return token.startswith("composer-")


def _resolve_agent_model(raw: str, *, agent_models: list[str] | None) -> str:
    normalized_models = [
        model.lower() for model in (agent_models or []) if model.lower().startswith("composer-")
    ]
    lowered = raw.lower()

    candidate = _extract_agent_model_candidate(lowered)
    if candidate == "composer-2.5-fast":
        if not normalized_models or candidate in normalized_models:
            return candidate
        raise ModelResolutionError(
            f"{raw!r} did not match an available Cursor Agent model id; candidate was {candidate!r}"
        )

    if candidate is None:
        raise ModelResolutionError(
            f"could not find Composer 2.5 in {raw!r}; Cursor Agent is limited to composer-2.5-fast"
        )

    raise ModelResolutionError(
        f"unsupported Cursor Agent model in {raw!r}; Cursor Agent is limited to composer-2.5-fast"
    )


def _resolve_grok_model(
    raw: str,
    *,
    grok_models: list[str] | None,
) -> tuple[str, str]:
    models = grok_models
    if models is None:
        models = discover_grok_models()
    normalized_models = [model.lower() for model in models]
    candidate, model_source = _extract_grok_model_candidate(raw.lower())
    if candidate is None:
        raise ModelResolutionError(f"could not find a Grok model in {raw!r}")

    if not normalized_models or candidate in normalized_models:
        return candidate, model_source
    raise ModelResolutionError(
        f"{raw!r} did not match an available Grok model id; candidate was {candidate!r}"
    )


def _extract_grok_model_candidate(lowered: str) -> tuple[str | None, str]:
    match = _GROK_MODEL_RE.search(lowered)
    if match:
        token = match.group(0).replace("_", "-")
        if token == "grok-composer" or token.startswith("grok-composer-2-5"):
            return "grok-composer-2.5-fast", "explicit"
        return token, "explicit"

    if re.search(
        r"\bgrok[-_\s]*composer(?:[-_\s]*2[-_\s]*5(?:[-_\s]*fast)?)?\b",
        lowered,
    ):
        return "grok-composer-2.5-fast", "explicit"
    if re.search(r"\bgrok[\s_]+build\b", lowered):
        _validate_natural_grok_version(lowered)
        return PREFERRED_GROK_MODEL, "default"

    if re.search(r"\bgrok\b", lowered):
        _validate_natural_grok_version(lowered)
        return PREFERRED_GROK_MODEL, "default"
    return None, "unresolved"


def _validate_natural_grok_version(lowered: str) -> None:
    match = _NATURAL_GROK_VERSION_RE.search(lowered)
    preferred_version = PREFERRED_GROK_MODEL.removeprefix("grok-")
    if match is None or match.group("version") == preferred_version:
        return
    raise ModelResolutionError(
        "natural Grok wording names unsupported numeric version "
        f"{match.group('version')!r}; use {PREFERRED_GROK_MODEL!r} or an exact "
        "grok-* model id"
    )


def _validate_grok_effort(model: str, effort: str, raw: str) -> None:
    if model not in _GROK_MODELS_WITH_CATALOG_EFFORTS or effort in _GROK_CATALOG_EFFORTS:
        return
    allowed_text = ", ".join(sorted(_GROK_CATALOG_EFFORTS))
    raise ModelResolutionError(
        f"{raw!r} uses effort {effort!r}, but {model!r} supports only: {allowed_text}"
    )


def _resolve_kimi_model(
    raw: str,
    *,
    kimi_models: list[str] | None,
) -> tuple[str, str]:
    lowered = raw.lower()
    alias_match = _KIMI_ALIAS_RE.search(lowered)
    if alias_match and alias_match.group("alias") != "k3":
        raise ModelResolutionError(
            f"unsupported Kimi model id {alias_match.group(0)!r}; this rollout "
            f"supports only {PREFERRED_KIMI_MODEL!r}, so name K3"
        )
    version_match = _KIMI_VERSION_RE.search(lowered)
    if version_match and version_match.group("version") != "3":
        raise ModelResolutionError(
            f"unsupported Kimi K{version_match.group('version')} model phrase; "
            f"this rollout supports only {PREFERRED_KIMI_MODEL!r}, so name K3"
        )
    if not (
        re.search(r"\b(kimi|moonshot|k3)\b", lowered)
        or _KIMI_MODEL_RE.search(lowered)
    ):
        raise ModelResolutionError(f"could not find a Kimi model in {raw!r}")

    models = kimi_models
    if models is None:
        models = discover_kimi_models()
    normalized_models = [model.strip().lower() for model in models if model.strip()]
    if normalized_models and PREFERRED_KIMI_MODEL not in normalized_models:
        raise ModelResolutionError(
            f"{raw!r} did not match an available Kimi model id; "
            f"candidate was {PREFERRED_KIMI_MODEL!r}"
        )
    explicit = bool(re.search(r"\bk3\b", lowered) or _KIMI_MODEL_RE.search(lowered))
    return PREFERRED_KIMI_MODEL, "explicit" if explicit else "default"


def _extract_agent_model_candidate(lowered: str) -> str | None:
    composer_mention = re.search(r"(?<![a-z0-9])composer(?![a-z0-9])", lowered)
    composer_version = re.search(r"composer[-_.\s]*(\d+(?:[-_.]\d+)?)", lowered)
    composer_25 = re.search(r"composer[-_.\s]*2[-_.\s]*5", lowered)
    bare_25 = re.search(r"(?<![\d])2[-_.]5(?![\d])", lowered)
    other_family_25 = re.search(
        r"\b(?:gpt|claude|fable|sonnet|opus|haiku)[-_.\s]*2[-_.\s]*5",
        lowered,
    )
    if composer_25 or (composer_mention and composer_version is None) or (composer_mention and bare_25):
        return "composer-2.5-fast"
    if not composer_mention and bare_25 and not other_family_25:
        return "composer-2.5-fast"

    for token in re.findall(r"\b[a-z][a-z0-9]*(?:[-_.][a-z0-9]+)+\b", lowered):
        token = token.strip("`'\",:;()[]{}")
        if token == "cursor-agent":
            continue
        if _looks_like_agent_model_id(token):
            return token
    return None


def _same_as_role(value: str) -> str | None:
    match = re.fullmatch(r"same\s+as\s+([a-zA-Z0-9_-]+)", value.strip(), re.IGNORECASE)
    if not match:
        return None
    role = match.group(1).replace("-", "_").lower()
    return _ROLE_ALIASES.get(role, role)
