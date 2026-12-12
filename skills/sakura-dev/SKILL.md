---
name: sakura-dev
description: Entry router for Sakura Dev. Restores real workspace state via local Git and WORK.md, classifies requests into Lite or Full mode, and routes to the minimal required skill without loading unnecessary context. Use at the start of any new project, continuation, feature request, or bug report.
---

# Sakura Dev

Fast entry point for every coding session. Follow `../../knowledge/OPERATING_MODEL.md`.

## Route and restore state

1. **Inspect real state first (Local Git + hot files).**
   - If inside a Git repository, run `git status -sb` and `git log -n 5 --oneline` to ground yourself in actual branch, uncommitted edits, and recent checkpoints.
   - Read root `AGENTS.md` (project rules and anti-examples) and `WORK.md` (confirmed scope and active milestone) if present.
   - Only read `.sakura/ARCHITECTURE.md` or `.sakura/RELEASE.md` if they already exist or the project is Full mode.
2. **Select the right mode.**
   - **Lite Mode (default):** Personal tools, plugins, scripts, prototypes, or single-module apps. Use `AGENTS.md` + `WORK.md` only.
   - **Full Mode:** Multi-module repos, frontend/backend contract separation, or versioned public releases.
3. **Dispatch to the minimal next skill.**
   - New or ambiguous idea, or GitHub reference link to digest -> `sakura-scope`.
   - Clear active milestone ready to implement -> `sakura-build`.
   - Reproducible error, test failure, or user-reported bug -> `sakura-fix`.
   - Explicit review, security audit, code simplification, or Full-mode milestone sign-off -> `sakura-audit`.
   - Public packaging, version bump, or GitHub Release -> `sakura-release`.
   - Pure read-only question or quick explanation -> answer directly without modifying files.
4. **Protect user velocity.** Never create 8-file `.sakura/` scaffolding for a Lite project, and never skip `AGENTS.md` anti-examples.
