#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 "$project_dir/tools/generate-audio.py"
echo "Studio-Signaltöne und Stinger wurden erzeugt."
