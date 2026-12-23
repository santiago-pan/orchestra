#!/bin/zsh
# Finder launcher. Keep every performance in its own directory.
set -eu
cd "${0:A:h}"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
if [[ $# == 0 ]]; then
    midi=$(osascript -e 'POSIX path of (choose file with prompt "Choose a MIDI score" of type {"mid", "midi"})') || exit 0
else
    midi=$1
fi
folder="previews/${midi:t:r} $(date '+%Y-%m-%d %H-%M-%S')"
.venv/bin/python render.py "$midi" --out "$folder" --player
open "$folder/Listen.html"
