"""The check stamp: the record that decision_deck_check.py passed a spec, and serve's reading of it.

A CLEAN check writes `<spec stem>.checked.json` beside the spec: one SHA-256 over the spec's bytes, every picture it
shows, every video clip and every attachment (with each one's own hash, so a mismatch names the changed file), taken when the check loaded them, and read again before the stamp is written; a change during the check
writes no stamp (InputsChanged). `serve` reads the stamp: with no matching stamp it prints one warning line on stderr
and serves anyway, unless --require-checked, which makes it refuse.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from decision_deck_core import image_ids  # noqa: E402
from decision_deck_attachments import manifest as attachment_manifest, snapshot as attachment_snapshot  # noqa: E402
from decision_deck_video import manifest as clip_manifest, snapshot as clip_snapshot  # noqa: E402

CHANGED = ("the spec, a picture, a clip or an attachment changed while the check ran; no stamp was written, so run "
           "the check again")


class InputsChanged(RuntimeError):
    """The spec, a picture, a clip or an attachment changed while the check ran; no stamp is written."""


def digest(spec: dict, clips: dict | None = None, attachments: dict | None = None) -> str:
    """One SHA-256 over the spec's bytes, each shown picture's content hash, each video clip's (`clips`, the
    decision_deck_video.snapshot serve holds; read now when not given) and each attachment's (`attachments`,
    decision_deck_attachments.snapshot, likewise). A deck with no clip or attachment hashes exactly as before. Raises
    OSError when one is unreadable."""
    h = hashlib.sha256(Path(spec["path"]).read_bytes())
    for rel, sha in sorted(image_ids(spec).items()):
        h.update(f"\0image\0{rel}\0{sha}".encode("utf-8"))
    for rel, sha in clip_manifest(clip_snapshot(spec) if clips is None else clips).items():
        h.update(f"\0clip\0{rel}\0{sha}".encode("utf-8"))
    for key, item in attachment_manifest(attachment_snapshot(spec) if attachments is None else attachments).items():
        h.update(f"\0attachment\0{key}\0{item['sha256']}".encode("utf-8"))
    return h.hexdigest()


def stamp_path(spec: dict) -> Path:
    path = Path(spec["path"])
    return path.with_name(path.stem + ".checked.json")


def write_stamp(spec: dict, checked: str) -> Path:
    """Write the stamp for a clean check of the inputs whose digest was `checked` when the check loaded them.
    Raises InputsChanged when they differ now."""
    clips, attachments = clip_snapshot(spec), attachment_snapshot(spec)
    if digest(spec, clips, attachments) != checked:
        raise InputsChanged(CHANGED)
    out = stamp_path(spec)
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {"spec_sha256": checked, "checked_at": checked_at}
    if clips:
        record["clips"] = clip_manifest(clips)      # each clip's hash, so a mismatch names the changed clip
    if attachments:
        record["attachments"] = attachment_manifest(attachments)     # likewise each attachment
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return out


def _named(entry, key: str) -> str:
    """An attachment's file as the stamp or the snapshot names it, else its key (a malformed stamp entry)."""
    return entry["file"] if isinstance(entry, dict) and isinstance(entry.get("file"), str) else key


def stamp_problem(spec: dict, clips: dict | None = None, attachments: dict | None = None) -> str:
    """"" when the stamp names this spec's bytes (with `clips` and `attachments`, the snapshots the server will
    serve), else why not; a changed clip or attachment is named."""
    try:
        stamp = json.loads(stamp_path(spec).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stamp = None
    if not isinstance(stamp, dict):
        return f"no check stamp ({stamp_path(spec).name}): decision_deck_check.py has not printed CLEAN for this spec"
    if not isinstance(stamp.get("clips", {}), dict) or not isinstance(stamp.get("attachments", {}), dict):
        return (f"the check stamp ({stamp_path(spec).name}) is malformed (its clips or attachments are not a mapping): run "
                "decision_deck_check.py again")
    try:
        clips = clip_snapshot(spec) if clips is None else clips
        attachments = attachment_snapshot(spec) if attachments is None else attachments
        sha = digest(spec, clips, attachments)
    except OSError as exc:
        return f"a deck file cannot be read ({exc})"
    if stamp.get("spec_sha256") != sha:
        old, new = stamp.get("attachments") or {}, attachment_manifest(attachments)
        changed = sorted(_named(new.get(k) or old.get(k), k) for k in set(old) | set(new) if old.get(k) != new.get(k))
        if changed:
            return ("a diff decision's attachment changed (or appeared or went) since decision_deck_check.py last "
                    f"printed CLEAN: {', '.join(str(spec['root'] / f) for f in changed)}")
        old, new = stamp.get("clips") or {}, clip_manifest(clips)
        changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
        if changed:
            return ("a video decision's clip changed (or appeared or went) since decision_deck_check.py last printed "
                    f"CLEAN: {', '.join(str(spec['root'] / k) for k in changed)}")
        return "the spec or a picture changed since decision_deck_check.py last printed CLEAN"
    return ""


def serve_gate(spec: dict, require_checked: bool, clips: dict | None = None, attachments: dict | None = None) -> bool:
    """True when serve may start. An unchecked spec gets one stderr line: a warning, or with `require_checked` the
    refusal. `clips` and `attachments` are the snapshots the server will serve, so the bytes checked here are the
    bytes served."""
    why = stamp_problem(spec, clips, attachments)
    if not why:
        return True
    if require_checked:
        sys.stderr.write(f"decision_deck serve: refused: {why}. Run decision_deck_check.py --spec {spec['path']} "
                         "until it prints CLEAN.\n")
        return False
    sys.stderr.write(f"decision_deck serve: warning: {why}; serving anyway (--require-checked refuses).\n")
    return True
