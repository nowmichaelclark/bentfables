#!/usr/bin/env bash
# Writes the desktop menu entry "Bent Fables" for this user (no sudo):
# ~/.local/share/applications/bentfables.desktop. It runs tools/bent-app.sh
# of the repo that this script is in. Run it from the main checkout:
#   bash ~/dev/bentfables/tools/install-desktop-entry.sh
# Undo: rm ~/.local/share/applications/bentfables.desktop
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
dir="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$dir"
cat >"$dir/bentfables.desktop" <<ENTRY
[Desktop Entry]
Type=Application
Name=Bent Fables
GenericName=Cut-out animation
Comment=Open, play, puppet and save Bent Fables scenes
Exec=bash "$repo/tools/bent-app.sh"
Path=$repo
Icon=applications-graphics
Terminal=false
Categories=Graphics;AudioVideo;
StartupWMClass=bentfables
ENTRY
command -v update-desktop-database >/dev/null && update-desktop-database "$dir" 2>/dev/null || true
echo "install-desktop-entry: wrote $dir/bentfables.desktop (runs $repo/tools/bent-app.sh)"
