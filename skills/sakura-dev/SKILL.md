---
name: sakura-dev
description: Lead software work from an idea, feature, bug, or continuation through verified delivery. Resolve interrupted projects, stale progress, and connected changes. Keep reviews and questions read-only.
---

# Sakura Dev

Use the shared [operating model](../../knowledge/OPERATING_MODEL.md). The user's accepted outcome determines when to stop. A delegated assignment never takes over the lead's plan.

1. Identify the requested action, target project, actual launch path and prior decisions. Answer a pure question directly. Keep analysis and diagnosis read-only. Do not initialize records for a discussion.
2. On continuation, read applicable instructions, relevant parts of WORK.md or the existing equivalent, and the current Git state. For a multi-step task, handoff or stale claim, run the read-only [project check](scripts/project_check.py) with Python 3.9+, passing the project root and, if known, `--base <verified-ancestor> --paths`. A finding requests reconciliation. Inspect actual changes, including files outside ordinary diff output. Reuse legacy records without duplicating them. Distinguish no Git, no commits and no known baseline.
3. Record only missing decisions, the next eligible task, dependencies, preserved behavior and checks. Existing approval carries forward. A draft stays pending until the specific unresolved decision is answered. Keep unrelated authorized work moving.
4. Route by intent. Use sakura-scope for product decisions and references, sakura-build for approved work, sakura-fix for a failing path, sakura-audit for review, sakura-delegate for isolated assignments and sakura-release for packaging or delivery. Direct stage entry follows the same rules.
5. For complex or interrupted work, use the [workflow commands](references/workflow.md) and [local gate](scripts/gate.py) if the project can use a managed block in WORK.md. Otherwise preserve equivalent evidence in the established tracker. Never create a second source of truth. No automation is needed for one isolated fix.
6. After each result, reconcile remaining requirements. Continue the next authorized item until complete, blocked by a real dependency, or paused by the user. Report verified entrypoint, result and residual gaps. Do not infer install or publish from a build.
