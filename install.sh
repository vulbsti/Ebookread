#!/usr/bin/env bash
# Ebookread installer: one command, menu entry and icon included.
#
#   curl -fsSL https://raw.githubusercontent.com/vulbsti/Ebookread/main/install.sh | bash
#
# Ubuntu 24.04+, Debian 13+ and their derivatives get the native .deb (system GTK and
# WebKitGTK, security updates through apt). Everything else gets the Flatpak.
# Downloads come from the latest GitHub release and are checked against its SHA256SUMS.
#
# Options (when piping, pass them after `bash -s --`, e.g. `| bash -s -- --flatpak`):
#   --flatpak    install the Flatpak even where the .deb would work
#   --deb        insist on the .deb (fails on older systems)
#   --uninstall  remove Ebookread, however it was installed (your library is kept)
#   --source     developers: install this checkout into ~/.local instead
set -euo pipefail
shopt -s inherit_errexit  # failures inside $(...) stop the script too

REPO="vulbsti/Ebookread"
APP_ID="io.github.vulbsti.Ebookread"
FLATHUB="https://dl.flathub.org/repo/flathub.flatpakrepo"

say() { printf '\033[1m==>\033[0m %s\n' "$*"; }
die() { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }

as_root() {
  if [ "$(id -u)" -eq 0 ]; then "$@"
  elif command -v sudo >/dev/null; then sudo "$@"
  else die "this step needs administrator rights; run it as root or install sudo: $*"
  fi
}

fetch() {  # fetch URL FILE
  if command -v curl >/dev/null; then curl -fsSL --retry 3 -o "$2" "$1"
  elif command -v wget >/dev/null; then wget -q -O "$2" "$1"
  else die "curl or wget is needed to download Ebookread"
  fi
}

# ------------------------------------------------------------------ release files

TMP=""
cleanup() {
  if [ -n "$TMP" ] && [ -d "$TMP" ]; then find "$TMP" -mindepth 1 -delete; rmdir "$TMP"; fi
  return 0
}
trap cleanup EXIT

workdir() {
  TMP="$(mktemp -d)"
  chmod 755 "$TMP"  # apt reads the .deb as the unprivileged _apt user
}

asset_urls() {
  # EBOOKREAD_ASSETS=<dir> uses local release files (for testing this script).
  if [ -n "${EBOOKREAD_ASSETS:-}" ]; then
    find "$EBOOKREAD_ASSETS" -maxdepth 1 -type f -printf 'file://%p\n'
    return
  fi
  fetch "https://api.github.com/repos/$REPO/releases/latest" "$TMP/release.json" \
    || die "could not reach GitHub to find the latest Ebookread release"
  grep -o '"browser_download_url": *"[^"]*"' "$TMP/release.json" | sed 's/.*"\(https:[^"]*\)"$/\1/'
}

download_verified() {  # download_verified SUFFIX -> prints the local path
  local urls url name
  urls="$(asset_urls)"
  url="$(printf '%s\n' "$urls" | grep -E -- "$1\$" | head -n1)" || true
  [ -n "$url" ] || die "the latest release has no file ending in $1"
  name="${url##*/}"
  fetch "$url" "$TMP/$name" || die "download failed: $url"
  local sums
  sums="$(printf '%s\n' "$urls" | grep -E '/SHA256SUMS$' | head -n1)" || true
  [ -n "$sums" ] || die "the release has no SHA256SUMS; refusing to install an unverified file"
  fetch "$sums" "$TMP/SHA256SUMS" || die "download failed: $sums"
  (cd "$TMP" && grep -E "  $name\$" SHA256SUMS | sha256sum -c --quiet -) >&2 \
    || die "$name does not match the release checksum; not installing it"
  chmod 644 "$TMP/$name"
  printf '%s\n' "$TMP/$name"
}

# ------------------------------------------------------------------ which package

os_field() { ( . /etc/os-release 2>/dev/null && eval "printf '%s' \"\${$1:-}\"" ) || true; }

version_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]; }

deb_fits_release() {
  # GTK >= 4.12 and Libadwaita >= 1.5 arrived in Ubuntu 24.04 (noble) and Debian 13 (trixie).
  command -v apt-get >/dev/null && command -v dpkg >/dev/null || return 1
  local id ver code ubuntu_code
  id="$(os_field ID)"; ver="$(os_field VERSION_ID)"
  code="$(os_field VERSION_CODENAME)"; ubuntu_code="$(os_field UBUNTU_CODENAME)"
  case "$id" in
    ubuntu) version_ge "$ver" 24.04 && return 0 ;;
    debian) { [ -n "$ver" ] && version_ge "$ver" 13; } && return 0
            case "$code" in trixie|forky|duke|sid) return 0 ;; esac ;;
  esac
  case "$ubuntu_code" in  # Mint, Pop!_OS, Zorin, elementary and other Ubuntu-based systems
    noble|oracular|plucky|questing|resolute) return 0 ;;
  esac
  return 1
}

candidate() { apt-cache policy "$1" 2>/dev/null | awk '/Candidate:/ {print $2}'; }

deb_packages_available() {
  local adw webkit
  adw="$(candidate gir1.2-adw-1)"; webkit="$(candidate gir1.2-webkit-6.0)"
  [ -n "$adw" ] && [ "$adw" != "(none)" ] && dpkg --compare-versions "$adw" ge 1.5 \
    && [ -n "$webkit" ] && [ "$webkit" != "(none)" ]
}

# ------------------------------------------------------------------ installing

# Never call the install_* functions as part of `a || b` or `if`: bash turns `set -e`
# off inside them there, and a failed download would carry on as if it had worked.

refresh_apt() {
  say "Checking your system's packages (needs your password for apt)…"
  as_root apt-get update -qq
}

install_deb() {
  say "Installing Ebookread as a native package…"
  local deb
  deb="$(download_verified '_all\.deb')"
  as_root apt-get install -y "$deb"
  if command -v flatpak >/dev/null && flatpak info "$APP_ID" >/dev/null 2>&1; then
    say "Note: the Flatpak version is also installed; remove it with: flatpak uninstall $APP_ID"
  fi
  say "Done. Open Ebookread from your applications, or run: ebookread"
}

ensure_flatpak() {
  command -v flatpak >/dev/null && return 0
  say "Installing Flatpak first (needs your password)…"
  if command -v apt-get >/dev/null; then as_root apt-get update -qq && as_root apt-get install -y flatpak
  elif command -v dnf >/dev/null; then as_root dnf install -y flatpak
  elif command -v pacman >/dev/null; then as_root pacman -S --needed --noconfirm flatpak
  elif command -v zypper >/dev/null; then as_root zypper --non-interactive install flatpak
  else die "please install Flatpak (https://flathub.org/setup), then run this again"
  fi
  FRESH_FLATPAK=1
}

install_flatpak() {
  [ "$(uname -m)" = "x86_64" ] || die "the Ebookread Flatpak is built for x86_64 only so far"
  FRESH_FLATPAK=0
  ensure_flatpak
  say "Installing the Ebookread Flatpak for your user…"
  flatpak remote-add --user --if-not-exists flathub "$FLATHUB"
  local bundle
  bundle="$(download_verified '-x86_64\.flatpak')"
  # The runtime (GNOME Platform) comes from Flathub; the first install downloads it once.
  flatpak install --user -y --noninteractive "$bundle"
  case "$FRESH_FLATPAK:${XDG_DATA_DIRS:-}:" in
    0:*flatpak/exports/share*) say "Done. Open Ebookread from your applications." ;;
    *) say "Done. Ebookread will appear in your applications after you log out and back in once."
       say "Until then, start it with: flatpak run $APP_ID" ;;
  esac
}

install_source() {
  local dir
  dir="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" && pwd)"
  [ -x "$dir/build-aux/install-app.sh" ] || die "--source needs a checkout of the repository"
  say "Installing system packages (GTK 4, Libadwaita, WebKitGTK 6.0)…"
  as_root apt-get update -qq
  as_root apt-get install -y python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 gir1.2-webkit-6.0
  local prefix="${PREFIX:-$HOME/.local}"
  say "Installing Ebookread from this checkout into $prefix…"
  "$dir/build-aux/install-app.sh" "$prefix"
  update-desktop-database "$prefix/share/applications" 2>/dev/null || true
  gtk-update-icon-cache -q -t "$prefix/share/icons/hicolor" 2>/dev/null || true
  say "Done. Launch Ebookread from your apps, or run: $prefix/bin/ebookread"
}

uninstall() {
  local found=0
  if dpkg -s ebookread >/dev/null 2>&1; then
    say "Removing the Ebookread package…"; as_root apt-get remove -y ebookread; found=1
  fi
  if command -v flatpak >/dev/null; then
    if flatpak info --user "$APP_ID" >/dev/null 2>&1; then
      say "Removing the Ebookread Flatpak…"; flatpak uninstall --user -y "$APP_ID"; found=1
    fi
    if flatpak info --system "$APP_ID" >/dev/null 2>&1; then
      say "Removing the system-wide Ebookread Flatpak…"; as_root flatpak uninstall --system -y "$APP_ID"; found=1
    fi
  fi
  local prefix="${PREFIX:-$HOME/.local}"
  if [ -d "$prefix/share/ebookread" ]; then
    say "Removing the copy installed from source in $prefix…"
    find "$prefix/share/ebookread" -mindepth 1 -delete && rmdir "$prefix/share/ebookread"
    for f in bin/ebookread share/applications/$APP_ID.desktop share/metainfo/$APP_ID.metainfo.xml \
             share/icons/hicolor/scalable/apps/$APP_ID.svg share/icons/hicolor/symbolic/apps/$APP_ID-symbolic.svg \
             share/man/man1/ebookread.1.gz share/licenses/$APP_ID/LICENSE share/licenses/$APP_ID/foliate-js.LICENSE; do
      [ -e "$prefix/$f" ] && find "$prefix/$f" -maxdepth 0 -type f -delete
    done
    rmdir "$prefix/share/licenses/$APP_ID" 2>/dev/null || true
    found=1
  fi
  [ "$found" -eq 1 ] || say "Ebookread is not installed."
  say "Your library and settings are kept (~/.local/share/ebookread, ~/.config/ebookread)."
}

main() {
  local mode="auto"
  for arg in "$@"; do
    case "$arg" in
      --flatpak) mode=flatpak ;;
      --deb) mode=deb ;;
      --source) mode=source ;;
      --uninstall) mode=uninstall ;;
      -h|--help) sed -n '2,15p' "${BASH_SOURCE[0]:-/dev/null}" 2>/dev/null \
                   || echo "usage: install.sh [--flatpak|--deb|--uninstall|--source]"; return 0 ;;
      *) die "unknown option: $arg (try --help)" ;;
    esac
  done
  case "$mode" in
    uninstall) uninstall; return ;;
    source) install_source; return ;;
  esac
  workdir
  case "$mode" in
    flatpak) install_flatpak ;;
    deb) deb_fits_release || die "this system's GTK and Libadwaita are too old for the .deb; use --flatpak"
         refresh_apt
         deb_packages_available || die "apt cannot provide Libadwaita >= 1.5 and WebKitGTK 6.0 here; use --flatpak"
         install_deb ;;
    auto) local use_deb=0
          if deb_fits_release; then
            refresh_apt
            if deb_packages_available; then use_deb=1
            else say "This system's packages are too old for the .deb; using the Flatpak instead."
            fi
          fi
          if [ "$use_deb" -eq 1 ]; then install_deb; else install_flatpak; fi ;;
  esac
}

# Everything runs from here, so a half-downloaded script never runs half an install.
main "$@"
