---
name: sakura-scope
description: Clarify requirements, digest optional GitHub reference links, and lock in a minimal vertical-slice plan before coding. Enforces a 3-5 multiple-choice Discovery Gate when requirements are ambiguous, and writes concise WORK.md / AGENTS.md baselines. Use for new tools, unclear features, or reference-driven scoping.
---

# Sakura Scope

Turn fuzzy ideas or external references into a crisp, approved v1 boundary in under 2 minutes. Follow `../../knowledge/OPERATING_MODEL.md`.

## Clarify and lock scope

1. **Digest GitHub links if provided (Read-only + Clean-room).**
   - If the user shares GitHub repos, Issues, PRs, or docs, consult `references/github-reference-intake.md`.
   - Extract patterns, constraints, and interface ideas only; never copy third-party source code.
2. **Apply the Discovery Gate when requirements are underspecified.**
   - If the user's goal is vague (e.g., "I want to build a tool for X" without clear inputs/outputs, UI layout, or v1 cuts), **do not write implementation code yet**.
   - Ask **3 to 5 concise multiple-choice questions** covering: (a) core use case & inputs/outputs, (b) runtime form factor & layout constraints, (c) explicit v1 non-goals (what to cut).
   - If the user already gave an explicit, unambiguous target, skip questions and proceed directly to step 3.
3. **Write or update the 2 hot files.**
   - Ensure `AGENTS.md` exists (from `../../templates/lite/AGENTS.md`) with tech stack, UI baseline, `Do NOT` anti-examples, and the single verification command.
   - Summarize the confirmed scope into `WORK.md` (from `../../templates/lite/WORK.md`): keep the spec section to **15 lines max**, and break delivery into **3 to 5 independently testable vertical milestones**.
   - In Full mode only, also initialize `.sakura/ARCHITECTURE.md` from `../../templates/full/ARCHITECTURE.md`.
4. **Confirm before building.** For newly scoped tools or major direction changes, show the 15-line confirmation sheet and wait for user approval before handing off to `sakura-build`.
