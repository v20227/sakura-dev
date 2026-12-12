---
name: sakura-release
description: Prepare sanitized public release trees, verify cross-file version consistency and secret hygiene via declarative scripts, and guide clean GitHub Release tagging. Use when preparing a public release or updating marketplace metadata.
---

# Sakura Release

Ship clean, reproducible, secret-free public releases. Follow `../../knowledge/OPERATING_MODEL.md` and load `references/public-release-boundary.md`.

## Execute release pipeline

1. **Check Git cleanliness and release scope.**
   - Run `git status -sb` and review `git diff` since the last release tag.
   - Ensure no private logs, `evals/`, `archive/`, or temporary artifacts are staged.
2. **Align versions in one single bump event.**
   - Keep display version (`0.XXX.XX`) and manifest version (`0.XXX.XX+codex.YYYYMMDDHHMMSS`) synchronized across `.codex-plugin/plugin.json`, `README.md`, `CHANGELOG.md`, `docs/DEVELOPMENT_REPORT.md`, and `examples/marketplace.json` (`v0.XXX.XX`).
   - Do not create duplicate version-bump commits.
3. **Run automated build and verification gates.**
   - Run `sh scripts/verify-public-release.sh .` and `sh scripts/build-public-release.sh . /tmp/sakura-release-check`.
   - Both must exit `0` with zero warnings or unexpected files.
4. **Tag and publish.**
   - Commit the verified release state, tag `v<displayVersion>`, push to GitHub, and verify `examples/marketplace.json` points to that exact tag.
