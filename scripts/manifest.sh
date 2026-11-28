#!/usr/bin/env bash
# Regenerate MANIFEST.sha256 for every git-ignored large file in the asset directories.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
dirs=(runs runs_bringup runs_aux archive audio footage deliverables assets video/public/gen video/public/renders renders analysis)
existing=()
for d in "${dirs[@]}"; do [ -d "$d" ] && existing+=("$d"); done
[ ${#existing[@]} -eq 0 ] && { : > MANIFEST.sha256; echo "0 files"; exit 0; }
find "${existing[@]}" -type f -print0 \
  | while IFS= read -r -d '' f; do if git check-ignore -q "$f"; then printf '%s\0' "$f"; fi; done \
  | sort -z | xargs -0 -r sha256sum > MANIFEST.sha256
echo "$(wc -l < MANIFEST.sha256) files in MANIFEST.sha256"
