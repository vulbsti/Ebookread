"""Regenerates data/screenshots/{library,reader,dark}.png from public-domain demo books.

Run from the repository root, ideally on a hidden display so nothing pops up:
    xvfb-run -a -s "-screen 0 1600x1100x24" python3 build-aux/screenshots/take_screenshots.py
Uses a throwaway profile; the user's own library and settings are never touched.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "screenshots"
WIDTH, HEIGHT = 1200, 780

PROFILE = Path(tempfile.mkdtemp(prefix="ebookread-shots-"))
for name in ("config", "data", "cache"):
    (PROFILE / name).mkdir()
    os.environ[f"XDG_{name.upper()}_HOME"] = str(PROFILE / name)
(PROFILE / "config" / "ebookread").mkdir()
(PROFILE / "config" / "ebookread" / "settings.json").write_text(json.dumps({
    "theme": "sepia", "window_width": WIDTH, "window_height": HEIGHT, "auto_hide_controls": True,
}))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Graphene", "1.0")
from gi.repository import Graphene, Gtk  # noqa: E402

import demo_books  # noqa: E402
from tests.integration import driver  # noqa: E402


def save_png(widget: Gtk.Widget, path: Path) -> None:
    """Renders the window (header bars and web page included, no shadow) to a PNG."""
    w, h = widget.get_width(), widget.get_height()
    snap = Gtk.Snapshot()
    Gtk.WidgetPaintable.new(widget).snapshot(snap, w, h)
    node = snap.to_node()
    texture = widget.get_native().get_renderer().render_texture(node, Graphene.Rect().init(0, 0, w, h))
    texture.save_to_png(str(path))


def shots(d: driver.Driver, books: list[Path], out: dict):
    folder = books[0]
    progress = demo_books.build(folder)
    lv, db = d.win.library_view, d.win.db
    lv.import_paths([folder])
    yield ("until", lambda: getattr(lv, "last_report", None) is not None, 60)

    # Reading progress, oldest first so Alice is the book to continue.
    by_name = {Path(b.file_path).name: b for b in db.list_books()}
    for name, frac in sorted(progress.items(), key=lambda kv: kv[0] == "alice.epub"):
        if frac is not None:
            db.update_progress(by_name[name].id, 0, 0.0, frac)
    lv.refresh()
    yield 6.0  # let the "Added 8 books" toast time out
    save_png(d.win, OUT / "library.png")

    # Reading, with contents and a footnote open.
    lv.open_book(db.get_book(by_name["alice.epub"].id))
    yield from d.wait_ready()
    d.reader.show_panel("toc")
    yield 0.8
    yield ("js", """
        const v = document.querySelector('foliate-view');
        for (const { doc } of v.renderer.getContents()) doc.getElementById('ref-n1')?.click();
        return 1;""")
    yield ("until", lambda: bool(d.msgs("footnote")), 8)
    yield 1.0
    save_png(d.win, OUT / "reader.png")

    # Dark theme, controls hidden.
    yield ("js", "Ebookread.closeFootnote(); return 1;")
    d.reader.split_view.set_show_sidebar(False)
    d.reader.config.update(theme="dark")
    d.reader.apply_settings(d.reader.config.settings)
    yield 0.8
    d.reader.toggle_distraction_free(force_show=False)
    yield 1.2
    save_png(d.win, OUT / "dark.png")
    out["saved"] = sorted(p.name for p in OUT.glob("*.png"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    result = PROFILE / "result.json"
    driver.run(shots, result, [PROFILE / "books"], open_first=False)
    print(result.read_text())
