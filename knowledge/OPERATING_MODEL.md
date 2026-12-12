# Sakura Dev Operating Model (`0.200.00`)

This document defines the shared operating contract across all 7 skills.

## 1. Core Principles (Performance, Speed, Quality)
- **Performance (Context Economy):** Keep hot-path files short. Load `references/*.md` and cold-path skills (`sakura-audit`, `sakura-delegate`, `sakura-release`) only when triggered.
- **Speed (Zero Speculative Rework):** Clarify ambiguous goals upfront via 3–5 multiple-choice questions; run basic build/test verification in the same turn as implementation (`sakura-build`).
- **Quality (Mechanical Gates over Prose):** Rely on executable verification commands, local Git checkpoints, independent read-only review, and two-failure escalation rather than trusting long prose rules alone.

## 2. Dual-Track Modes
- **Lite Mode (Default for solo tools, plugins, prototypes, single-module apps):**
  - Uses only `AGENTS.md` (<= 50 lines) + `WORK.md` (<= 100 lines) + local Git.
  - Skips multi-module architecture scaffolding and release ledgers unless requested.
- **Full Mode (Multi-module, full-stack, or release-managed software):**
  - Adds `.sakura/ARCHITECTURE.md` (module ownership & contracts) and `.sakura/RELEASE.md` (version ledger & public release evidence).
  - Enforces independent read-only `sakura-audit` before milestone sign-off.

## 3. Local Git as Zero-Token State Engine
- Always inspect `git status -sb` and `git log -n 5 --oneline` when resuming work.
- Treat each verified milestone as a clean commit checkpoint so regressions can be bisected or reverted cleanly.
- Never silently reset or force-push user work; isolate failed diagnostic branches/stashes cleanly during escalation.

## 4. GitHub Reference Intake & Clean-Room Boundary
- Users may supply GitHub repository, Issue, PR, or documentation URLs as reference inputs.
- Read-only analysis is encouraged to extract patterns, API contracts, and gotchas into `references/*.md`.
- **Clean-room rule:** Implement from independently authored specs and contracts. Never copy or translate external source code, tests, or schemas with incompatible licenses.

## 5. Progressive `references/` Iteration
- Keep each `SKILL.md` focused on workflow mechanics (40–60 lines).
- Store framework playbooks, UI baselines, checklists, and recurring lessons inside `skills/<skill>/references/*.md`.
- When a user corrects a recurring habit or a new framework pattern is proven, capture it as a concise bullet in project `AGENTS.md` or a reusable `references/*.md` card.

## 6. Non-Negotiable Quality Guardrails
1. **Evidence-Driven Completion:** Never declare a milestone complete without executing real build, typecheck, test, or runtime checks and reporting observed output.
2. **Reopen on Regression:** If a later change breaks an already-checked milestone, uncheck it in `WORK.md` and fix it before advancing.
3. **Two-Failure Escalation:** Preserve failure attempt history across turns. After 1 failed fix, do not repeat the same patch without new evidence. After 2 consecutive failures on the same issue, stop guessing, preserve reproduction and `git diff`, and escalate to a fresh context (`sakura-delegate`) or present 2–3 root-cause options to the user.
