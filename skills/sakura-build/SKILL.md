---
name: sakura-build
description: Implement approved software outcomes in dependency order, verify real behavior in the same turn and continue until the accepted work is delivered. Use for a feature, refactor or ready task.
---

# Sakura Build

Use the [operating model](../../knowledge/OPERATING_MODEL.md). Recover actual state and acceptance before editing, including on direct invocation. If work is already defined, reuse it. Never require a project template for a small fix.

1. Pick one ready outcome. Check existing behavior and scoped changes, identify the test that would fail, then implement the smallest complete path. For shared interfaces include callers and data ownership. Preserve unrelated user work. Use [desktop layout](references/desktop-fixed-viewport.md) only for fixed panes and [DSH](references/dsh-cordis-plugin.md) only for its host.
2. Exercise the changed path and a relevant failure or preservation case. Run the project's required checks. For storage write, restart and compare actual content. For UI use the intended launch entry, test an interaction and inspect the result at relevant sizes. For performance compare equivalent datasets, builds, sample counts and conditions while checking correctness.
3. Record expected and actual behavior, environment, tested source or artifact, command and exit status together. Skips, unavailable environments and compilation alone do not prove runtime behavior. On failure enter sakura-fix. Do not weaken tests to obtain success.
4. A change to covered code invalidates its dependent checks and review. For Full or high-impact work mark verified work pending independent review. Hand off to sakura-audit with the full diff scope and evidence. An implementer cannot sign their own independent review.
5. Reconcile all accepted items and proceed to the next ready one within the same request. Keep commits scoped and authorized. Give the actual entrypoint and identify any difference between the tested copy and the user's installation. Keep publication separate.
