#!/usr/bin/env bash
# Runs Rotato's bundled CLI, wherever Rotato.app is installed.
#   scripts/rotato.sh --version
#   scripts/rotato.sh inspect scene.rotato --json
# Set ROTATO_APP=/path/to/Rotato.app to pick a specific build.
set -euo pipefail

find_app() {
  if [[ -n "${ROTATO_APP:-}" ]]; then
    printf '%s\n' "$ROTATO_APP"
    return
  fi
  for candidate in /Applications/Rotato.app "$HOME/Applications/Rotato.app"; do
    [[ -d "$candidate" ]] && { printf '%s\n' "$candidate"; return; }
  done
  # Spotlight, for unusual install locations.
  mdfind "kMDItemCFBundleIdentifier == 'app.otato.rotato*'" 2>/dev/null | head -1
}

app="$(find_app)"
cli="$app/Contents/Resources/rotato"
if [[ -z "$app" || ! -f "$cli" ]]; then
  echo "Rotato.app with a bundled CLI wasn't found. Install Rotato (rotato.app) or set ROTATO_APP." >&2
  exit 69
fi
exec /bin/bash "$cli" "$@"
