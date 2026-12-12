---
name: sakura-fix
description: Evidence-driven root-cause debugging with local Git failure isolation, cross-turn two-failure escalation, and automatic anti-example capture into AGENTS.md or references/. Use whenever a build, test, runtime check, or user-reported behavior fails.
---

# Sakura Fix

Fix reproducible failures by root cause, stop blind retry loops, and prevent repeat mistakes. Follow `../../knowledge/OPERATING_MODEL.md`.

## Diagnose, fix, and capture lessons

1. **Bind the failure to real evidence.**
   - Reproduce or inspect the exact error output, failing check, and `git diff`.
   - If the failure invalidates a previously checked milestone in `WORK.md`, reopen (uncheck) that milestone immediately.
2. **Enforce the Two-Failure Circuit Breaker.**
   - Track failed attempts in `WORK.md` (do not reset failure count across turns).
   - **After 1 failed fix:** Do not retry the same patch or explanation without new diagnostic evidence.
   - **After 2 consecutive failed fixes on the same root issue:** Stop patching immediately. Isolate the failed state cleanly (via `git diff` / branch / stash without destroying user work), and either:
     - Delegate a fresh read-only diagnosis via `sakura-delegate` with only reproduction steps + failed paths, OR
     - Present 2–3 concrete root-cause hypotheses and options to the user for decision.
3. **Verify the fix and check regressions.**
   - Re-run the original failing command plus the project verification gate in `AGENTS.md`.
   - Stop once real evidence confirms the fix; do not run redundant verification loops.
4. **Capture recurring lessons (Anti-example loop).**
   - Whenever a fix resolves a repeated mistake, framework gotcha, or user preference correction, propose adding a 1-line `Do NOT ...` rule to `AGENTS.md` (project-specific) or updating a `skills/*/references/*.md` card (cross-project).
