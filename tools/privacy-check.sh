#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  if git ls-files | grep -q '^original/'; then
    echo "FEHLER: Dateien aus original/ sind in Git erfasst." >&2
    exit 1
  fi
fi

private_patterns='C:/Users/[^/]+|/Users/[^/]+|/home/[^/]+|OneDrive/Documents/OBS'
if rg -n -i "$private_patterns" --glob '!original/**' --glob '!tools/privacy-check.sh' .; then
  echo "FEHLER: Mögliche personenbezogene Daten oder private Pfade gefunden." >&2
  exit 1
fi

# The source filenames may be mentioned in the legal documentation, but must
# never appear as redistributed media or runtime configuration references.
if rg -n -i 'Schlag den Raab - Soundtrack' \
  --glob '!original/**' \
  --glob '!*.md' \
  --glob '!tools/privacy-check.sh' .; then
  echo "FEHLER: TV-Soundtrack wird außerhalb der Dokumentation referenziert." >&2
  exit 1
fi

echo "OK: Keine bekannten privaten Pfade oder Namen in veröffentlichten Dateien gefunden."

