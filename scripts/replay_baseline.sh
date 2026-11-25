#!/bin/sh
# Replay the unmodified reference movie using a user-supplied ROM.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "Usage: $0 /absolute/path/to/SuperMarioBros.nes" >&2
  exit 1
fi
ROM=$(cd -- "$(dirname -- "$1")" && pwd)/$(basename -- "$1")
MOVIE="$ROOT/movies/reference/happylee-smb-warps-1715M.fm2"
if [ ! -f "$MOVIE" ]; then
  echo "Baseline movie is missing; see docs/SETUP.md." >&2
  exit 1
fi
exec "$ROOT/scripts/fceux.sh" --playmov "$MOVIE" "$ROM"
