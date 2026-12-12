"""Keeps books readable across restarts when Ebookread runs as a Flatpak.

Inside the sandbox every outside file arrives through the document portal as
/run/user/<uid>/doc/<id>/<name>. Files picked in the file chooser get a persistent
grant and stay readable. Files dragged in (FileTransfer portal) or opened with
"Open with" (flatpak --file-forwarding) get a transient one that ends with the
session, after which the book would look "missing". Those books are therefore
copied into the app's own library folder: one copy per distinct book, removed
again when the book is removed from the library.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .config import get_data_dir

IN_FLATPAK = Path("/.flatpak-info").exists()


def library_dir() -> Path:
    return get_data_dir() / "books"


def is_portal_path(path: Path) -> bool:
    return path.parts[:3] == ("/", "run", "user") and len(path.parts) > 4 and path.parts[4] == "doc"


def needs_copy(path: Path) -> bool:
    """True for files that will become unreadable once the current portal grant ends."""
    return IN_FLATPAK and is_portal_path(path)


def keep_copy(path: Path, file_hash: str, dest_root: Path | None = None) -> Path:
    """Copies path into the library folder (once per distinct book) and returns the copy."""
    dest = (dest_root or library_dir()) / file_hash[:16] / path.name
    if dest.is_file() and dest.stat().st_size == path.stat().st_size:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    shutil.copyfile(path, tmp)
    os.replace(tmp, dest)
    return dest


def is_copy(path: Path | str, dest_root: Path | None = None) -> bool:
    return Path(path).resolve().is_relative_to((dest_root or library_dir()).resolve())


def discard_copy(path: Path | str, dest_root: Path | None = None) -> None:
    """Deletes a library copy (never a file outside the library folder) and its empty folder."""
    p = Path(path)
    if not is_copy(p, dest_root):
        return
    p.unlink(missing_ok=True)
    try:
        p.parent.rmdir()
    except OSError:
        pass
