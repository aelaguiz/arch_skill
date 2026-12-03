"""How a decision deck evidence kind reads a file from the spec's folder.

open_under(): a read-only descriptor on a file under a folder, reached race-free one path part at a time: each
  folder opened with O_NOFOLLOW relative to the one before (dir_fd) and checked to be a folder, then the file with O_NOFOLLOW |
  O_NONBLOCK, and fstat must call it a regular file. A symlink at any part, a folder become a file, or the file become
  a folder or FIFO is a PathError (an OSError) naming the file and the part, so a folder on the way swapped for a
  symlink after the spec loaded is refused, not only a symlink at the last part. The folder it reads under is the
  real path resolved when the spec loaded, walked from / the same way, so that folder or any folder above it swapped
  for a symlink since is refused too. A ".." part is refused before anything is opened. Each folder on the way is
  opened for search only where the system allows it (O_SEARCH, else Linux's O_PATH), so a folder this user may pass
  through but not list does not stop the walk; the file itself is opened for reading.
Video clips (decision_deck_video.py) and attachments (decision_deck_attachments.py) are read through it. Stdlib
only, so decision_deck.py stays stdlib only.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path


class PathError(OSError):
    """A file reached through a symlink, or no longer a regular file, when it is opened; serve refuses (exit 2).
    `why` is the refusal without the file's name, as the spec check words it."""

    def __init__(self, where: str, why: str):
        super().__init__(f"{where} {why}")
        self.why = why


class PathNotFound(PathError, FileNotFoundError):
    """A file, or a folder on its way, that is not there when it is opened: a PathError naming the file, and a
    FileNotFoundError, so a spec check can still word a missing file its own way."""


class PathDenied(PathError, PermissionError):
    """A file, or a folder on its way, this user may not open: a PathError naming the file, and a PermissionError."""


SEARCH = getattr(os, "O_SEARCH", getattr(os, "O_PATH", os.O_RDONLY))  # a folder on the way: search (x) only, not read
# O_PATH with O_NOFOLLOW opens a symlink itself, so a folder is opened without O_DIRECTORY there and the fstat after
# each open refuses a symlink or a non-folder by name; elsewhere O_DIRECTORY refuses them at the open.
FOLDER = SEARCH if SEARCH == getattr(os, "O_PATH", None) else SEARCH | os.O_DIRECTORY


def _unopened(where: str, exc: OSError, part: str, last: bool) -> PathError:
    """The refusal for a part that exists but would not open: the file itself "cannot be read", a folder on the way
    "cannot be opened" at that folder; a PathDenied when permission was the reason."""
    why = (f"cannot be read ({exc.strerror or exc})" if last
           else f"cannot be opened at {part} ({exc.strerror or exc})")
    return (PathDenied if isinstance(exc, PermissionError) else PathError)(where, why)


def open_under(root: Path, rel: str, noun: str) -> int:
    """A read-only descriptor on the file `rel` (posix, under `root`), reached race-free as the module says. `root`
    is the real path resolved when the spec loaded (the spec's folder), and it
    is walked from / one part at a time like `rel`, so a folder anywhere on the way swapped for a symlink since is
    refused, the spec's folder and the folders above it included. Raises
    PathError naming the `noun` file and the part when a part is a symlink, not a folder, missing (PathNotFound) or
    cannot be opened, or the file is not a regular file; every other descriptor is closed on every
    path, and the caller closes the one returned."""
    root = Path(os.path.abspath(root))
    above = list(root.parts[1:])
    parts = above + [p for p in rel.split("/") if p not in ("", ".")]
    where = f"{noun} {(root / rel).as_posix()}"
    if ".." in rel.split("/"):
        raise PathError(where, "leaves the spec's folder (..)")
    if len(parts) == len(above):
        raise PathError(where, "names no file")

    def shown(k: int) -> str:       # the path up to part k: absolute above the root, as the spec names it below
        return "/" + "/".join(parts[:k + 1]) if k < len(above) else "/".join(parts[len(above):k + 1])
    dfd = os.open("/", FOLDER)
    try:
        for k, part in enumerate(parts):
            last = k == len(parts) - 1
            flags = os.O_NOFOLLOW | (os.O_RDONLY | os.O_NONBLOCK if last else FOLDER)
            try:
                fd = os.open(part, flags, dir_fd=dfd)
            except OSError as exc:
                try:
                    mode = os.stat(part, dir_fd=dfd, follow_symlinks=False).st_mode
                except FileNotFoundError:
                    raise PathNotFound(where, "is not found" if last else f"is not found ({shown(k)} is missing)"
                                       ) from None
                except OSError:
                    raise _unopened(where, exc, shown(k), last) from None
                if stat.S_ISLNK(mode):
                    raise PathError(where, f"is reached through a symlink ({shown(k)}); "
                                           "name the file by its real path") from None
                if not last and not stat.S_ISDIR(mode):
                    raise PathError(where, f"is reached through {shown(k)}, which is not a folder") from None
                raise _unopened(where, exc, shown(k), last) from None
            os.close(dfd)
            dfd = fd
            mode = os.fstat(fd).st_mode
            if not last and not stat.S_ISDIR(mode):     # see FOLDER
                raise PathError(where, f"is reached through a symlink ({shown(k)}); name the file by its real path"
                                if stat.S_ISLNK(mode) else f"is reached through {shown(k)}, which is not a folder")
            if last:
                if not stat.S_ISREG(mode):
                    raise PathError(where, "is not a regular file")
                os.set_blocking(fd, True)
                dfd = -1
                return fd
        raise PathError(where, "names no file")
    finally:
        if dfd >= 0:
            os.close(dfd)
