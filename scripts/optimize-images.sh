#!/usr/bin/env bash
# Compresses the images it's given, or the game's own (assets/ and docs/images/), never resizing
# them: the table's playfield must stay at its size. Only files git knows or would add, so never
# .venv/ or site/, and never assets/table/: vuk me's maps, whose colors are what the balls feel.
# A file that shrinks by less than MIN_SAVINGS is put back. Either way, the manifest remembers it
# at its size, so the next run tries only new and changed images.
#
#   scripts/optimize-images.sh                       # assets/ and docs/images/
#   scripts/optimize-images.sh assets/images/new.png
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"
MIN_SAVINGS=0.10  # 10%
MANIFEST="$REPO_ROOT/.optimize-images-manifest"

# Manifest entries are "path|size" lines. Updates are
# appended to a working copy (last entry for a path wins)
# so this runs on macOS's bash 3.2 (no associative arrays).
MANIFEST_WORK="${MANIFEST}.tmp"
if [ -f "$MANIFEST" ]; then
  cp "$MANIFEST" "$MANIFEST_WORK"
else
  : > "$MANIFEST_WORK"
fi

manifest_get() {
  awk -F'|' -v p="$1" '$1 == p { v = $2 } END { print v }' "$MANIFEST_WORK"
}

manifest_set() {
  echo "${1}|${2}" >> "$MANIFEST_WORK"
}

# Save manifest, keeping only the latest entry per path
save_manifest() {
  awk -F'|' '{ v[$1] = $2 } END { for (p in v) print p "|" v[p] }' \
    "$MANIFEST_WORK" | sort > "$MANIFEST"
  rm -f "$MANIFEST_WORK"
}

optimize_image() {
  local file="$1"
  local current_size
  current_size=$(stat -f%z "$file")

  # Skip if already optimized (size matches manifest)
  if [ "$(manifest_get "$file")" = "$current_size" ]; then
    echo "⏭ $file: already optimized, skipping"
    return
  fi

  local ext="${file##*.}"
  local original_size="$current_size"
  local backup="${file}.optimize-backup"

  # Backup original
  cp "$file" "$backup"

  # Optimize based on file type
  case "$ext" in
    png)
      # no dithering: a picture in blocks (scripts/pixelate_images.py) keeps each block one color
      pngquant --quality=65-80 --nofs --force --output "$file" "$file" 2>/dev/null || true
      optipng -o7 -quiet "$file" 2>/dev/null || true
      ;;
    jpg|jpeg)
      jpegoptim --max=85 --strip-all --quiet "$file" 2>/dev/null || true
      ;;
    webp)
      cwebp -q 80 "$file" -o "${file}.tmp" 2>/dev/null && mv "${file}.tmp" "$file" || true
      ;;
  esac

  # Check savings
  local new_size
  new_size=$(stat -f%z "$file")
  local savings
  savings=$(echo "scale=4; ($original_size - $new_size) / $original_size" | bc)

  if (( $(echo "$savings >= $MIN_SAVINGS" | bc -l) )); then
    local savings_pct
    savings_pct=$(echo "scale=1; $savings * 100" | bc)
    echo "✓ $file: ${original_size} -> ${new_size} bytes (${savings_pct}% saved)"
    manifest_set "$file" "$new_size"
    rm -f "$backup"
  else
    # Revert if savings < 10%
    echo "✗ $file: Only $(echo "scale=1; $savings * 100" | bc)% saved, reverting"
    mv "$backup" "$file"
    manifest_set "$file" "$original_size"      # as small as it gets: not tried again
  fi
}

echo "Starting image optimization..."
echo "Minimum savings threshold: $(echo "$MIN_SAVINGS * 100" | bc)%"
echo ""

if [ $# -eq 0 ]; then
  set -- assets docs/images
fi

while read -r img; do
  case "$img" in
    assets/table/*) ;;                         # the maps: exact colors
    *.[pP][nN][gG]|*.[jJ][pP][gG]|*.[jJ][pP][eE][gG]|*.[wW][eE][bB][pP]) optimize_image "$img" ;;
  esac
done < <(git ls-files --cached --others --exclude-standard -- "$@")

echo ""
echo "Optimization complete!"
save_manifest
echo "Manifest saved to $MANIFEST"
