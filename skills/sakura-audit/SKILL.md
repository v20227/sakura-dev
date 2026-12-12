---
name: sakura-audit
description: Perform read-only verification, independent milestone review, security assessment or behavior-preserving simplification review. Use before final approval of connected or high-impact changes.
---

# Sakura Audit

Apply the [operating model](../../knowledge/OPERATING_MODEL.md). Leave product files and progress untouched. For a Full or high-impact sign-off, use a fresh independent reviewer via sakura-delegate. If unavailable, provide a self-check labelled pending independent review.

1. Start from the user outcome, preserved behavior, baseline, current source, tests and runtime evidence. Derive a counterexample independently. Examine changes since the accepted baseline and separately inspect staged, unstaged and untracked paths. Check overlapping paths in both versions. Include code reached dynamically, dependencies, relevant generated files and the actual artifact. Missing scope or baseline limits the verdict.
2. Compare every acceptance condition with the observed result and matching source identity. An earlier check with changed inputs needs revalidation. Test risky behavior in an isolated fixture when possible. Distinguish observed facts from inference. Never claim a skipped check passed.
3. For a security review load [security](references/security-checklist.md). For structural simplification load [simplify](references/simplify-checklist.md). Report concrete impact and smallest correction with path and evidence. Separate blockers from optional improvements.
4. Return PASS, PASS_WITH_NOTES, FIX_REQUIRED or BLOCKED and the reviewed identity. A supporting reviewer returns RECOMMEND_PASS, FINDINGS or BLOCKED. Only the lead records the independent decision, rechecks the reviewed identity and closes after all required evidence is present.
