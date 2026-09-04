---
name: sakura-fix
description: Diagnose and repair a reproducible software failure without repeating the same unsuccessful patch. Use after a test, build, runtime, integration, package, or review failure has produced concrete evidence.
---

# Sakura Fix

When maintaining or resuming project records, use [Active Operating Model](../../knowledge/ACTIVE_OPERATING_MODEL.md) for their ownership and continuity rules.

Turn an observed failure into an evidence-supported root cause, the smallest corrective change, and a successful rerun of the original check.

Keep failure IDs, hypotheses, attempt counts, diagnostic branches, logs, and recovery states concise by default. Explain or show them when useful or requested, but do not require the user to diagnose the failure. Lead with what visible behavior is not working, whether Codex can continue, what different direction it is trying, or the exact product choice or access needed from the user.

## Diagnose before changing

- Reproduce the failure and confirm that its evidence matches the current project state.
- Compare expected and actual behavior and trace the first meaningful divergence.
- Form one root-cause explanation that current evidence can support or reject.
- Inspect only the code, data, configuration, and environment needed to test that explanation.
- Check the same problem's repair history in the current workstream or its established equivalent before applying another change. A fresh conversation does not reset its failed approaches or attempt history.

## Repair and reverify

- Apply the smallest change that addresses the supported cause.
- Do not disable validation, weaken assertions, swallow errors, hide failures, or add unrelated refactoring.
- Rerun the original failed check, then the closest affected regressions.
- Record what new evidence the attempt produced.
- When the repaired Bug is complete, create or update one version-increment event in the project's release record. If the repair is committed, associate that commit with the same event rather than incrementing again; include the version change in the repair commit and never create a separate self-triggering version-only commit.
- Use an independent diagnosis subagent when it can test a different hypothesis without contaminating the active implementation context. Use [Sakura Delegate](../sakura-delegate/SKILL.md) for every supporting diagnosis, including the required fresh context after two failed repairs.

After one unsuccessful repair, do not repeat the same patch or explanation without new evidence. When two repairs fail, stop work in the current context, preserve the exact reproduction and evidence, and move diagnosis to a clean subagent or separate Codex task using a materially different evidence-producing angle. If one evidence-based alternative still fails, choose a different recovery path: replace the implementation approach, reduce scope while preserving the accepted outcome, restore a stable state, defer independent work, or request the specific product decision or external prerequisite that blocks progress.

Return repaired work to verification. Never jump directly from a code change to completion.

Read `../../knowledge/PROJECT_ARCHITECTURE_AND_VERSIONING.md` when the repair completes a counted Bug fix, changes a full-stack boundary, replaces an implementation path, or resolves architecture congestion.
