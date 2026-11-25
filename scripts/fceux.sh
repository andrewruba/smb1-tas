#!/bin/sh
# Launch the pinned Homebrew FCEUX build with repo-local configuration.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
APP="${SMB1_FCEUX_BIN:-/opt/homebrew/Cellar/fceux/2.8.0/bin/fceux}"
if [ ! -x "$APP" ]; then
  echo "FCEUX is missing; see docs/SETUP.md." >&2
  exit 1
fi
mkdir -p "$ROOT/local/fceux-config" "$ROOT/local/qt-config/TasEmulators.org"
QT_SETTINGS="$ROOT/local/qt-config/TasEmulators.org/fceux.ini"
if [ ! -e "$QT_SETTINGS" ]; then
  printf '[Application]\nLanguage=en\nNativeSettingsMigrated=true\n' > "$QT_SETTINGS"
fi
FCEUX_CONFIG_DIR="$ROOT/local/fceux-config" XDG_CONFIG_HOME="$ROOT/local/qt-config" \
  exec "$APP" "$@"
