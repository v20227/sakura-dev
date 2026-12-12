---
name: sakura-audit
description: Independent read-only review covering milestone acceptance verification, security path analysis, and structural simplification. Prevents self-approval on non-trivial workstreams. Use before Full-mode milestone sign-off, before release, or when the user asks for review, security audit, or cleanup.
---

# Sakura Audit

Read-only quality gate that combines verification review, security audit, and structural simplification without bloating everyday turns. Follow `../../knowledge/OPERATING_MODEL.md`.

## Run independent read-only review

1. **Preserve read-only independence.**
   - Never edit product code during an audit unless the user explicitly transitions to `sakura-build` or `sakura-fix`.
   - For non-trivial Full-mode workstreams, run this audit in a fresh context via `sakura-delegate` so the implementing context never self-approves.
2. **Select the audit mode(s) and load matching references.**
   - **`verify` (default):** Inspect real `git diff`, surrounding code, and actual command outputs against `WORK.md` acceptance criteria and `AGENTS.md` anti-examples. Reject skipped checks, mocked persistence, or Clean-room violations.
   - **`security`:** Load `references/security-checklist.md`. Trace untrusted inputs to sensitive sinks; separate verified risks from unverified hypotheses.
   - **`simplify`:** Load `references/simplify-checklist.md`. Identify dead code, duplicated logic, and blurred module boundaries while keeping external behavior and contracts unchanged.
3. **Report crisp verdict and findings.**
   - Return one clear verdict: `PASS`, `PASS_WITH_NOTES`, `FIX_REQUIRED`, or `BLOCKED` (supporting subagents return `RECOMMEND_PASS` / `FINDINGS` / `BLOCKED`).
   - List each finding with file path, concrete risk, and smallest fix path.
