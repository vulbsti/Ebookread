# Ebookread

A calm, distraction-free e-book reader for Linux. It reads **EPUB, Kindle (MOBI and AZW3),
FictionBook (FB2), comic books (CBZ) and PDF**, remembers exactly where you stopped in every
book, and keeps your library one click away.

Built with GTK 4 and Libadwaita. Books are rendered by
[foliate-js](https://github.com/johnfactotum/foliate-js) inside WebKitGTK.

![Reading with the contents sidebar and a footnote open](data/screenshots/reader.png)

## Features

**Finding your way**
- Contents in a sidebar that follows you as you read, for every format
- Footnotes open in a popover, so you don't lose your page
- Back and forward after any jump: links, contents, search results or the scrubber
- Search with highlighted results, grouped by chapter
- Bookmarks you can rename
- A scrubber with chapter marks, plus pages left in the chapter and reading time left

**Reading comfortably**
- Light, sepia, dark and black themes, or follow the system
- Your choice of font, size, line and paragraph spacing, justification, hyphenation and margins.
  Or keep the book's own design.
- Warmth, contrast, colour and brightness sliders; PDFs can be inverted in dark themes
- Smooth page turns with the keyboard, mouse wheel or a click on either side of the page
- The toolbars step aside while you read, without moving the text

**Your library**
- Import single books or whole folders, with the file picker or by dragging them onto the window
- Covers and titles for every format
- Duplicates are skipped and moved books are recognised
- Continue reading where you left off. Removing a book can be undone.

**Private by design**
- No network access, accounts or tracking
- Scripts inside books never run

| Library | Dark theme, controls hidden |
|---|---|
| ![Library with continue reading](data/screenshots/library.png) | ![Dark theme](data/screenshots/dark.png) |

## Install

### Flatpak (any distribution)

Build and install from this repository:

```bash
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak-builder --user --install --install-deps-from=flathub --force-clean build-dir build-aux/flatpak/io.github.vulbsti.Ebookread.json
flatpak run io.github.vulbsti.Ebookread
```

The first build downloads the GNOME 51 SDK, about 1–2 GB. Other GNOME apps share it.

The Flatpak has no access to your files. Every book comes in through your desktop's file portal:

| How you add a book | What the library stores |
|---|---|
| File picker (**+** in the library, or <kbd>Ctrl</kbd>+<kbd>O</kbd>) | A link to the original file. Access is kept permanently. |
| Dragging files or folders onto the window | A copy, kept in the app's own folder |
| "Open with Ebookread" from the file manager | A copy, kept in the app's own folder |

The portal only grants access to dropped and "Open with" files until you log out, so the
library keeps its own copy of those. Removing a book from the library also deletes that copy.
To keep books where they are, use the file picker.

### Debian and Ubuntu package

For **Ubuntu 24.04 or later** and **Debian 13 or later**, there is a native package that uses
your system's GTK, Libadwaita and WebKitGTK. WebKitGTK then gets its security updates through
your normal system updates. Each tagged release attaches the package. To build it yourself:

```bash
build-aux/deb/build-deb.sh
```
```bash
sudo apt install ./dist/ebookread_0.3.0_all.deb
```

Older releases such as Ubuntu 22.04 and Debian 12 ship GTK and Libadwaita versions that are too
old. apt will refuse the package there, so use the Flatpak instead.

### From source (current user only)

```bash
./install.sh
```

The script installs the system packages it needs (`python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`,
`gir1.2-webkit-6.0`), then installs Ebookread into `~/.local`. It needs the same Ubuntu or
Debian versions as the package. To run straight from a checkout without installing, use
`python3 run.py [book]`.

## Using it

The library opens first. Click a book to read it; the back button or <kbd>Alt</kbd>+<kbd>←</kbd>
takes you back. Click the left or right part of a page to turn it, or the middle to show and
hide the controls. The **Typography and Theme** button (the letter icon in the header) holds the
theme, typography, layout and colour settings.

| Keys | Action |
|---|---|
| <kbd>→</kbd> <kbd>Page Down</kbd> <kbd>Space</kbd> | Next page |
| <kbd>←</kbd> <kbd>Page Up</kbd> <kbd>Shift</kbd>+<kbd>Space</kbd> | Previous page |
| <kbd>End</kbd> / <kbd>Home</kbd> | Next / previous chapter |
| <kbd>Alt</kbd>+<kbd>←</kbd> / <kbd>Alt</kbd>+<kbd>→</kbd> | Back to where you were (or to the library) / forward again |
| <kbd>Ctrl</kbd>+<kbd>T</kbd> | Contents |
| <kbd>Ctrl</kbd>+<kbd>F</kbd> | Search in the book (in the library: search titles and authors) |
| <kbd>Ctrl</kbd>+<kbd>G</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> | Next / previous search result |
| <kbd>Ctrl</kbd>+<kbd>B</kbd> / <kbd>Ctrl</kbd>+<kbd>D</kbd> | Bookmarks / bookmark this page |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | Import books |
| <kbd>F11</kbd> | Fullscreen |
| <kbd>Esc</kbd> | Close a footnote, or show the controls |
| <kbd>F1</kbd> or <kbd>Ctrl</kbd>+<kbd>?</kbd> | All keyboard shortcuts |

Your library and reading positions are stored in `~/.local/share/ebookread/`, and your
settings in `~/.config/ebookread/`. The Flatpak keeps both under
`~/.var/app/io.github.vulbsti.Ebookread/`.

## Development

```
epubread/core/   library database, importer, metadata and cover extraction, settings
epubread/ui/     GTK windows: library, reader, sidebar, settings popover
epubread/web/    the reader page: bridge to foliate-js, styling, footnote popover
epubread/web/foliate-js/   vendored foliate-js (see PATCHES.md)
build-aux/       Flatpak manifest, .deb build, shared install script, screenshot tools
tests/           unit tests, and integration tests that drive the real app
```

The app serves the reader page and the open book from a custom `ebookread://app` origin, under
a strict Content Security Policy. The page and the GTK side talk through a small message
bridge. Every message carries a per-book token, and only known message types are accepted.

Run the tests (the integration tests need a display; under SSH or in CI, wrap them in `xvfb-run -a`):

```bash
python3 -m pytest tests
```

Regenerate the screenshots from the public-domain demo books:

```bash
xvfb-run -a -s "-screen 0 1600x1100x24" python3 build-aux/screenshots/take_screenshots.py
```

## Licence

Ebookread is free software under the [GNU General Public License, version 3 or later](LICENSE).
It includes foliate-js (MIT licence) and its bundled libraries: pdf.js (Apache 2.0), zip.js
(BSD) and fflate (MIT). See `build-aux/deb/copyright` for the full list.
