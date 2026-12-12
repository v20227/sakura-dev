---
name: sakura-build
description: Implement exactly one active milestone from WORK.md within AGENTS.md boundaries, run the project's real verification command in the same turn, and prepare a clean local Git checkpoint. Use when scope is confirmed and ready for implementation.
---

# Sakura Build

Execute one vertical milestone cleanly and verify it with real command output before stopping. Follow `../../knowledge/OPERATING_MODEL.md`.

## Implement and verify in one tight loop

1. **Read hot constraints and load matching references.**
   - Read `AGENTS.md` and the single active unchecked milestone in `WORK.md`.
   - Load domain references **only if applicable**:
     - Desktop fixed-viewport UI -> `references/desktop-fixed-viewport.md`
     - DeepSeek Harness (DSH) Cordis plugin -> `references/dsh-cordis-plugin.md`
2. **Stay strictly inside milestone scope.**
   - Implement **only** the current milestone; do not prematurely build later milestones or add unrequested features (auth, cloud sync, complex settings, speculative abstractions).
   - Touch only files required for this milestone; do not refactor unrelated code.
   - Never use mock data to fake local persistence when real file I/O is required.
3. **Run the hard verification gate (same turn).**
   - Execute the verification command defined in `AGENTS.md` (typecheck, build, tests, or local load check).
   - For persistence features, verify real write -> reload/restart -> read consistency.
   - Never treat `skipped`, `unavailable`, or compile-only checks as full behavioral `PASS`.
   - If verification fails, hand off to `sakura-fix` rather than silently weakening assertions.
4. **Update `WORK.md` and checkpoint with local Git.**
   - Record exact command output summary in `WORK.md` and check off the milestone only when all checks pass.
   - If a later change breaks a previously checked milestone, uncheck it immediately (Reopen on Regression).
   - Suggest or create a clean milestone commit (e.g., `feat(m1): ...`) once verified, without force-pushing or deploying without user consent.
