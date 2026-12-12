#!/usr/bin/env sh
set -eu

SRC_DIR="${1:-.}"
TMP_ROOT="$(mktemp -d /tmp/sakura_release_tests.XXXXXX)"
trap 'rm -rf "$TMP_ROOT"' EXIT

assert_pass() {
  label="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "PASS [positive]: $label"
  else
    echo "FAIL [expected pass]: $label" >&2
    exit 1
  fi
}

assert_fail() {
  label="$1"
  expected_substr="$2"
  shift 2
  out_file="$TMP_ROOT/last_out.txt"
  if "$@" >"$out_file" 2>&1; then
    echo "FAIL [expected failure but passed]: $label" >&2
    exit 1
  fi
  if grep -q "$expected_substr" "$out_file"; then
    echo "PASS [negative]: $label (caught: $expected_substr)"
  else
    echo "FAIL [wrong error message]: $label" >&2
    cat "$out_file" >&2
    exit 1
  fi
}

make_copy() {
  dest="$TMP_ROOT/$1"
  mkdir -p "$dest"
  cp -R "$SRC_DIR"/. "$dest"/
  rm -rf "$dest/.git"
  echo "$dest"
}

# 1. Positive: clean repo passes verify & build
assert_pass "clean repo verify" sh "$SRC_DIR/scripts/verify-public-release.sh" "$SRC_DIR"
assert_pass "clean repo build-public-release" sh "$SRC_DIR/scripts/build-public-release.sh" "$SRC_DIR" "$TMP_ROOT/pub_out"

# 2. Negative: unexpected file outside whitelist
c2="$(make_copy case2_whitelist)"
mkdir -p "$c2/evals"
echo "private eval" > "$c2/evals/leak.md"
assert_fail "rejects file outside whitelist" "File outside public release whitelist: evals/leak.md" sh "$c2/scripts/verify-public-release.sh" "$c2"

# 3. Negative: leaked secret token
c3="$(make_copy case3_secret)"
printf '\nleaked token: %s%s\n' "ghp_" "1234567890abcdef1234567890abcdef" >> "$c3/README.md"
assert_fail "rejects leaked secret token" "Potential secret matched in README.md" sh "$c3/scripts/verify-public-release.sh" "$c3"

# 4. Negative: version mismatch in marketplace.json
c4="$(make_copy case4_version)"
node -e "const fs=require('fs');const p='$c4/examples/marketplace.json';fs.writeFileSync(p,fs.readFileSync(p,'utf8').replace('v0.200.00','v0.199.99'));"
assert_fail "rejects marketplace version mismatch" "examples/marketplace.json ref" sh "$c4/scripts/verify-public-release.sh" "$c4"

# 5. Negative: mismatched frontmatter name
c5="$(make_copy case5_frontmatter)"
node -e "const fs=require('fs');const p='$c5/skills/sakura-build/SKILL.md';fs.writeFileSync(p,fs.readFileSync(p,'utf8').replace('name: sakura-build','name: wrong-name'));"
assert_fail "rejects broken skill frontmatter" "frontmatter name must match folder" sh "$c5/scripts/verify-public-release.sh" "$c5"

# 6. Negative: missing required core skill (sakura-dev)
c6="$(make_copy case6_missing_core)"
rm -rf "$c6/skills/sakura-dev"
assert_fail "rejects missing core sakura-dev skill" "Missing required core skill: skills/sakura-dev" sh "$c6/scripts/verify-public-release.sh" "$c6"

# 7. Negative: invalid JSON in plugin.json
c7="$(make_copy case7_bad_json)"
echo "{ invalid json" > "$c7/.codex-plugin/plugin.json"
assert_fail "rejects invalid plugin.json" "Invalid JSON in .codex-plugin/plugin.json" sh "$c7/scripts/verify-public-release.sh" "$c7"

echo "ALL 7 POSITIVE & NEGATIVE TESTS PASSED!"
