"""Public-domain demo books for the README and AppStream screenshots.

Texts are 19th-century public-domain openings; covers are drawn here as SVG and
converted to PNG, so nothing in the screenshots comes from anyone's library.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib  # noqa: E402

from tests.fixtures import XHTML, _write_epub  # noqa: E402

CSS = """
body { font-family: serif; }
h1 { font-size: 1.5em; text-align: center; margin: 1.5em 0 1em; font-weight: normal; letter-spacing: .04em; }
h2.subtitle { font-size: 1em; text-align: center; font-style: italic; font-weight: normal; margin-bottom: 2em; }
p { text-indent: 1.5em; margin: 0; }
p.first { text-indent: 0; }
p.first::first-letter { font-size: 2.6em; float: left; line-height: .9; margin: .05em .08em 0 0; }
a[epub|type~="noteref"] { font-size: .75em; vertical-align: super; line-height: 0; }
aside p, li p { text-indent: 0; }
"""

ALICE_CHAPTERS = [
    "Down the Rabbit-Hole", "The Pool of Tears", "A Caucus-Race and a Long Tale",
    "The Rabbit Sends in a Little Bill", "Advice from a Caterpillar", "Pig and Pepper",
    "A Mad Tea-Party", "The Queen’s Croquet-Ground", "The Mock Turtle’s Story",
    "The Lobster Quadrille", "Who Stole the Tarts?", "Alice’s Evidence",
]

ALICE_I = [
    "Alice was beginning to get very tired of sitting by her sister on the bank, and of having "
    "nothing to do: once or twice she had peeped into the book her sister was reading, but it had "
    "no pictures or conversations in it, “and what is the use of a book,” thought Alice “without "
    "pictures or conversations?”{n1}",
    "So she was considering in her own mind (as well as she could, for the hot day made her feel "
    "very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the "
    "trouble of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes "
    "ran close by her.",
    "There was nothing so very remarkable in that; nor did Alice think it so very much out of the "
    "way to hear the Rabbit say to itself, “Oh dear! Oh dear! I shall be late!” (when she thought "
    "it over afterwards, it occurred to her that she ought to have wondered at this, but at the "
    "time it all seemed quite natural); but when the Rabbit actually took a watch out of its "
    "waistcoat-pocket, and looked at it, and then hurried on, Alice started to her feet, for it "
    "flashed across her mind that she had never before seen a rabbit with either a "
    "waistcoat-pocket, or a watch to take out of it, and burning with curiosity, she ran across "
    "the field after it, and fortunately was just in time to see it pop down a large rabbit-hole "
    "under the hedge.",
    "In another moment down went Alice after it, never once considering how in the world she was "
    "to get out again.",
    "The rabbit-hole went straight on like a tunnel for some way, and then dipped suddenly down, "
    "so suddenly that Alice had not a moment to think about stopping herself before she found "
    "herself falling down a very deep well.",
    "Either the well was very deep, or she fell very slowly, for she had plenty of time as she "
    "went down to look about her and to wonder what was going to happen next. First, she tried to "
    "look down and make out what she was coming to, but it was too dark to see anything; then she "
    "looked at the sides of the well, and noticed that they were filled with cupboards and "
    "book-shelves; here and there she saw maps and pictures hung upon pegs. She took down a jar "
    "from one of the shelves as she passed; it was labelled “ORANGE MARMALADE”, but to her great "
    "disappointment it was empty: she did not like to drop the jar for fear of killing somebody "
    "underneath, so managed to put it into one of the cupboards as she fell past it.{n2}",
    "“Well!” thought Alice to herself, “after such a fall as this, I shall think nothing of "
    "tumbling down stairs! How brave they’ll all think me at home! Why, I wouldn’t say anything "
    "about it, even if I fell off the top of the house!” (Which was very likely true.)",
    "Down, down, down. Would the fall never come to an end? “I wonder how many miles I’ve fallen "
    "by this time?” she said aloud. “I must be getting somewhere near the centre of the earth. Let "
    "me see: that would be four thousand miles down, I think—” (for, you see, Alice had learnt "
    "several things of this sort in her lessons in the schoolroom, and though this was not a "
    "very good opportunity for showing off her knowledge, as there was no one to listen to her, "
    "still it was good practice to say it over) “—yes, that’s about the right distance—but then "
    "I wonder what Latitude or Longitude I’ve got to?”",
]

# Editor's notes, written for this demo (not part of Carroll's text).
ALICE_NOTES = {
    "n1": "Carroll first told the story to the three Liddell sisters on a rowing trip up the "
          "Thames on 4 July 1862.",
    "n2": "The book was published in 1865 with illustrations by John Tenniel.",
}

LIBRARY = [
    # (file stem, title, author, cover colours (bg, fg), opening line, progress or None)
    ("pride", "Pride and Prejudice", "Jane Austen", ("#7a2e3a", "#f3e6d0"),
     "It is a truth universally acknowledged, that a single man in possession of a good fortune, "
     "must be in want of a wife.", 0.42),
    ("frankenstein", "Frankenstein", "Mary Shelley", ("#1f3a3d", "#d8e4d6"),
     "You will rejoice to hear that no disaster has accompanied the commencement of an "
     "enterprise which you have regarded with such evil forebodings.", 1.0),
    ("moby-dick", "Moby-Dick", "Herman Melville", ("#173a5e", "#e9eef2"),
     "Call me Ishmael. Some years ago—never mind how long precisely—having little or no money in "
     "my purse, and nothing particular to interest me on shore, I thought I would sail about a "
     "little and see the watery part of the world.", 0.15),
    ("time-machine", "The Time Machine", "H. G. Wells", ("#c8a24a", "#2b2418"),
     "The Time Traveller (for so it will be convenient to speak of him) was expounding a "
     "recondite matter to us.", None),
    ("dracula", "Dracula", "Bram Stoker", ("#2a1416", "#d9c7a7"),
     "Left Munich at 8:35 P. M., on 1st May, arriving at Vienna early next morning.", 0.67),
    ("sherlock", "The Adventures of Sherlock Holmes", "Arthur Conan Doyle", ("#3b3f2a", "#ece2c4"),
     "To Sherlock Holmes she is always the woman.", None),
    ("middlemarch", "Middlemarch", "George Eliot", ("#55607a", "#f1ede4"),
     "Miss Brooke had that kind of beauty which seems to be thrown into relief by poor dress.", None),
]
ALICE = ("alice", "Alice’s Adventures in Wonderland", "Lewis Carroll", ("#e8d9b5", "#5a2d1c"))


def _cover_png(title: str, author: str, bg: str, fg: str) -> bytes:
    """A plain typographic cover: title, rule and author on a coloured board."""
    words, lines, line = title.split(), [], ""
    for w in words:
        if len(line) + len(w) > 12 and line:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    y0 = 300 - 34 * (len(lines) - 1)
    title_svg = "".join(
        f'<text x="300" y="{y0 + i * 68}" font-size="56" text-anchor="middle">{escape(t)}</text>'
        for i, t in enumerate(lines)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="900" viewBox="0 0 600 900">
  <rect width="600" height="900" fill="{bg}"/>
  <rect x="36" y="36" width="528" height="828" fill="none" stroke="{fg}" stroke-opacity=".55" stroke-width="3"/>
  <rect x="50" y="50" width="500" height="800" fill="none" stroke="{fg}" stroke-opacity=".3" stroke-width="1.5"/>
  <g fill="{fg}" font-family="DejaVu Serif, serif">{title_svg}
    <line x1="230" x2="370" y1="{y0 + 68 * len(lines) + 10}" y2="{y0 + 68 * len(lines) + 10}" stroke="{fg}" stroke-width="2"/>
    <text x="300" y="{y0 + 68 * len(lines) + 70}" font-size="30" font-style="italic" text-anchor="middle">{escape(author)}</text>
  </g>
</svg>"""
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(svg.encode())
    loader.close()
    ok, buf = loader.get_pixbuf().save_to_bufferv("png", [], [])
    assert ok
    return bytes(buf)


def _opf(uid: str, title: str, author: str, items: list[tuple[str, str]]) -> str:
    manifest = "".join(
        f'<item id="{i}" href="{h}" media-type="application/xhtml+xml"/>' for i, h in items)
    spine = "".join(f'<itemref idref="{i}"/>' for i, _ in items)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="uid">urn:ebookread-demo:{uid}</dc:identifier>
    <dc:title>{escape(title)}</dc:title><dc:creator>{escape(author)}</dc:creator><dc:language>en</dc:language>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>{manifest}
    <item id="css" href="style.css" media-type="text/css"/>
    <item id="cover" href="cover.png" media-type="image/png" properties="cover-image"/>
  </manifest>
  <spine>{spine}</spine>
</package>"""


def _roman(n: int) -> str:
    out = ""
    for v, s in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out


def alice(dest: Path) -> Path:
    stem, title, author, (bg, fg) = ALICE
    files: dict[str, str | bytes] = {"style.css": CSS, "cover.png": _cover_png(title, author, bg, fg)}
    items, toc = [], []
    for i, name in enumerate(ALICE_CHAPTERS, start=1):
        href = f"ch{i:02d}.xhtml"
        items.append((f"ch{i}", href))
        toc.append(f'<li><a href="{href}">{_roman(i)}. {escape(name)}</a></li>')
        if i == 1:
            paras = []
            for k, para in enumerate(ALICE_I):
                for nid in ALICE_NOTES:
                    para = para.replace(
                        "{" + nid + "}",
                        f'<a epub:type="noteref" id="ref-{nid}" href="notes.xhtml#{nid}">{nid[1:]}</a>')
                paras.append(f'<p{" class=\"first\"" if k == 0 else ""}>{para}</p>')
            body = "".join(paras)
        else:
            body = "".join(f"<p>{p}</p>" for p in ALICE_I[3:])  # placeholder pages for later chapters
        files[href] = XHTML.format(title=name, body=(
            f"<h1>Chapter {_roman(i)}</h1><h2 class=\"subtitle\">{escape(name)}</h2>{body}"))
    items.append(("notes", "notes.xhtml"))
    toc.append('<li><a href="notes.xhtml">Editor’s Notes</a></li>')
    files["notes.xhtml"] = XHTML.format(title="Notes", body="<h1>Editor’s Notes</h1><ol class=\"notes\">" + "".join(
        f'<li epub:type="endnote" id="{nid}"><p>{escape(text)}</p></li>' for nid, text in ALICE_NOTES.items())
        + "</ol>")
    files["nav.xhtml"] = XHTML.format(title="Contents", body=f'<nav epub:type="toc"><ol>{"".join(toc)}</ol></nav>')
    return _write_epub(dest / f"{stem}.epub", _opf(stem, title, author, items), files)


def library_book(dest: Path, stem: str, title: str, author: str, colours: tuple[str, str], opening: str) -> Path:
    files: dict[str, str | bytes] = {"style.css": CSS, "cover.png": _cover_png(title, author, *colours)}
    items, toc = [], []
    for i in range(1, 9):
        href = f"ch{i}.xhtml"
        items.append((f"ch{i}", href))
        toc.append(f'<li><a href="{href}">Chapter {_roman(i)}</a></li>')
        files[href] = XHTML.format(title=f"Chapter {i}", body=(
            f"<h1>Chapter {_roman(i)}</h1>" + f'<p class="first">{escape(opening)}</p>' * 12))
    files["nav.xhtml"] = XHTML.format(title="Contents", body=f'<nav epub:type="toc"><ol>{"".join(toc)}</ol></nav>')
    return _write_epub(dest / f"{stem}.epub", _opf(stem, title, author, items), files)


def build(dest: Path) -> dict[str, float | None]:
    """Writes every demo book into dest; returns {file name: reading progress to show}."""
    dest.mkdir(parents=True, exist_ok=True)
    progress: dict[str, float | None] = {alice(dest).name: 0.04}
    for stem, title, author, colours, opening, frac in LIBRARY:
        progress[library_book(dest, stem, title, author, colours, opening).name] = frac
    return progress


if __name__ == "__main__":
    import sys

    out = Path(sys.argv[1] if len(sys.argv) > 1 else GLib.get_tmp_dir()) / "ebookread-demo"
    print(build(out))
