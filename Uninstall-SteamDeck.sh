#!/usr/bin/env bash
set -eu
folder="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$folder/steam_deck.py" uninstall "$@"
