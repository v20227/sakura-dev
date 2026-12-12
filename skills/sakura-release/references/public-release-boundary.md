# Reference: Public Release Boundary

Load during `sakura-release`.

## Allowed in Public Tree
- Root docs & governance: `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `MIGRATION_GUIDE.md`, `.gitignore`, optional `LICENSE`.
- Plugin & host adapters: `.codex-plugin/plugin.json`, `adapters/*.md`, `examples/marketplace.json`.
- Workflow core: `knowledge/*.md`, `skills/*/SKILL.md`, `skills/*/references/*.md`, `templates/lite/*.md`, `templates/full/*.md`.
- Docs & scripts: `docs/*.md`, `scripts/build-public-release.sh`, `scripts/verify-public-release.sh`, `.github/*`.

## Strictly Excluded
- `evals/`, `archive/`, `.sakura/` private project states, `.env*`, local logs, OS junk (`.DS_Store`), and any token/key patterns.
