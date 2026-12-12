---
name: sakura-delegate
description: Delegate bounded exploration, independent read-only audit, parallel disjoint edits, or fresh-context two-failure diagnosis to native subagents, then clean up child contexts immediately after capturing durable results. Use only when isolation or parallelism genuinely improves quality or speed.
---

# Sakura Delegate

Use native host subagents strictly for bounded, isolated work. Never build custom queues or message buses. Follow `../../knowledge/OPERATING_MODEL.md`.

## Delegate with strict boundaries

1. **Confirm delegation is warranted.**
   - Good fits: independent read-only `sakura-audit`, fresh-context diagnosis after `sakura-fix` 2-failure escalation, or parallel edits with strictly disjoint file ownership.
   - Bad fits: simple sequential edits or tiny single-file lookups (handle directly in main context).
2. **Use a minimal, structured handoff prompt.**
   - Open with: `You are the [specialist] for this responsibility.`
   - Pass only: exact goal, baseline commit/files, allowed write scope (or `read-only`), acceptance criteria, and stop condition. Never dump full chat history.
3. **Enforce single-assignment and write isolation.**
   - Assign each child context once; do not keep reviving stale child threads.
   - Parallel writers must have zero overlapping files or shared schema writes; otherwise run serially.
4. **Capture durable results and clean up immediately.**
   - Verify returned evidence (diff, commit/checksum, or findings) in the main context, record outcome in `WORK.md`, and immediately close/archive the child context using native host controls.
