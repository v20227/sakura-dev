#!/usr/bin/env sh
set -eu

if [ "$#" -ne 2 ]; then
  echo "Usage: sh scripts/build-public-release.sh SOURCE_DIR OUTPUT_DIR" >&2
  exit 1
fi

SRC_DIR="$1"
OUT_DIR="$2"

if [ ! -d "$SRC_DIR" ]; then
  echo "Error: SOURCE_DIR does not exist: $SRC_DIR" >&2
  exit 1
fi

if [ -e "$OUT_DIR" ]; then
  echo "Error: OUTPUT_DIR already exists (refusing to overwrite): $OUT_DIR" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"

copy_file() {
  rel="$1"
  if [ -f "$SRC_DIR/$rel" ]; then
    mkdir -p "$OUT_DIR/$(dirname "$rel")"
    cp "$SRC_DIR/$rel" "$OUT_DIR/$rel"
  fi
}

for f in \
  .gitignore \
  README.md \
  CHANGELOG.md \
  CONTRIBUTING.md \
  SECURITY.md \
  CODE_OF_CONDUCT.md \
  MIGRATION_GUIDE.md \
  LICENSE \
  .codex-plugin/plugin.json \
  .github/CODEOWNERS \
  .github/PULL_REQUEST_TEMPLATE.md \
  examples/marketplace.json \
  scripts/build-public-release.sh \
  scripts/verify-public-release.sh \
  scripts/test-release-scripts.sh
do
  copy_file "$f"
done

chmod +x "$OUT_DIR/scripts/build-public-release.sh" "$OUT_DIR/scripts/verify-public-release.sh" "$OUT_DIR/scripts/test-release-scripts.sh"

for dir in .github/ISSUE_TEMPLATE knowledge docs adapters templates/lite templates/full; do
  if [ -d "$SRC_DIR/$dir" ]; then
    for file in "$SRC_DIR/$dir"/*.md; do
      [ -f "$file" ] || continue
      rel="$dir/$(basename "$file")"
      copy_file "$rel"
    done
  fi
done

for skill_dir in "$SRC_DIR"/skills/*; do
  [ -d "$skill_dir" ] || continue
  skill_name="$(basename "$skill_dir")"
  copy_file "skills/$skill_name/SKILL.md"
  if [ -d "$skill_dir/references" ]; then
    for ref_file in "$skill_dir/references"/*.md; do
      [ -f "$ref_file" ] || continue
      copy_file "skills/$skill_name/references/$(basename "$ref_file")"
    done
  fi
done

echo "Public release tree built at: $OUT_DIR"
sh "$OUT_DIR/scripts/verify-public-release.sh" "$OUT_DIR"
