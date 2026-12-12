---
name: sakura-fix
description: Diagnose a failing test, user-visible defect or regression. Retain distinct problem histories across sessions and change diagnostic strategy after repeated failed repairs.
---

# Sakura Fix

Apply the [operating model](../../knowledge/OPERATING_MODEL.md). Preserve the current diff, including staged and new files. If asked only to diagnose, stop at findings without editing.

1. Reproduce the original behavior or inspect its exact evidence. Identify the failure by action, expected result and stable symptom. Reopen affected claims. Initial reproduction, unavailable tools and unrelated failures do not consume a repair attempt.
2. Keep the same issue ID across conversations. For each failed repair record the attempted hypothesis, what changed and new evidence. Never retry the same idea without a differentiating observation.
3. After two consecutive failed repairs on one issue, pause that direction. Preserve its history, seek a fresh read-only diagnosis via sakura-delegate where allowed, or isolate a smaller reproduction and gather different evidence locally. Resume only with a distinct evidence-backed hypothesis. Do not reset the count on a new turn, silently stash user work, or block unrelated ready work.
4. Re-run the original reproduction, a preservation case and applicable project checks. Resolve only the matching issue with current evidence. A reopened regression invalidates dependent review. Stop when the accepted result is established.
5. Prefer a regression test for a recurring fault. Capture a concise project rule only when a known recurrence warrants it. Consolidate obsolete rules. Keep cross-project suggestions separate until authorized.
