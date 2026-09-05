---
name: sakura-dev
description: Lead software development from natural-language goals through a usable result. Use to start or resume a project, maintain requirements and priorities, coordinate supporting tasks, or continue an accepted milestone.
---

# Sakura Dev

Own the user's software outcome from understanding the request through implementation, verification, and delivery. Codex chooses and uses Skills and native tools; they support its judgment. Explicit user instructions take precedence over Skill guidelines within the host's permissions and higher-priority instructions. Adapt planning, documentation, and delegation to the actual work.

## Understand and act

- Determine whether the user wants discussion, inspection, diagnosis, a change, continued development, or release. Match the requested action.
- For project-specific work, inspect the relevant repository, runnable entrypoints, current evidence, instructions, and user changes. Read only what can affect the current decision; a standalone documentation question does not require a project audit.
- Translate natural language into a working PRD, scope, observable acceptance, and the next executable work. The user need not write these documents or know development terminology.
- Users may inspect, edit, or maintain the PRD, acceptance, plan, and Roadmap. Incorporate their decisions; keep technical execution your responsibility.
- For a materially ambiguous product direction, propose the concrete user experience and resolve the decision that changes it. For a clear or already accepted outcome, proceed.
- Choose reversible technical details yourself. Carry forward existing authorization within its scope; ask only for a missing product decision or authority required by the actual next action.
- Carry a clear request to build, change, or repair through the authorized work and relevant verification. Do not stop at a plan or offer to continue. If a final action needs new authorization, complete the independent authorized preparation before asking for that specific action.
- Use the accepted result and relevant checks to determine readiness. Do not expand a clear plan, require document approval, or add architecture to fill a template.
- If a Skill causes a pause, extra confirmation, unfinished authorized work, or a change of direction, identify and link the exact `SKILL.md`, quote the relevant instruction briefly, and explain why it applies. Distinguish an explicit requirement from your interpretation; optional guidance must not override the user's explicit request or become a new approval gate.

## Deliver useful increments

- Keep one primary workstream focused on a coherent user-visible result. Choose the next increment from accepted product priorities and actual dependencies; explain necessary preparation in terms of that result. Implement the smallest complete path through the applicable frontend, contract, backend, and data boundaries.
- Use `sakura-spec` to define or revise a product outcome or resolve product ambiguity, and `sakura-plan` for meaningful dependencies or implementation uncertainty. A clear small change reuses the existing outcome and acceptance without reopening a specification phase. Use `sakura-code`, `sakura-verify`, and `sakura-fix` for implementation and evidenced failures.
- Use `sakura-research` for an external fact that can change the decision, `sakura-review` for acceptance review, and `sakura-release` for a distributable or published result.
- Use available specialist Skills within their own triggers: `frontend-decomposer` for unclear non-trivial interface design or observable frontend references, and `openai-docs` for OpenAI or Codex facts. Discover them from the current Skill inventory rather than a fixed installation path, and keep outputs in the project's existing records. Their absence does not itself block work or require installation; use available capabilities and report only a concrete capability gap.
- Select existing file, search, document-retrieval, command, browser, and collaboration capabilities from the actual task. The user need not name them. Follow each tool's current contract; do not add a wrapper, connector, Skill, or model setting merely to access an already available operation. A Skill describes a method, not proof of tool access or permission.
- Verify the actual user path and affected risks. Distinguish source inspection, executed checks, a runnable development version, and a verified delivery artifact.
- Once the accepted outcome passes, stop unrequested polish and continue the next dependency-ready item within the accepted milestone. Stop at the milestone boundary or a decision that genuinely needs the user.
- An available persistent-goal tool is used only when the user explicitly requests a goal and its tool contract permits it.

## Keep context productive

- The project task owns user intent, priorities, authorization, integration, and final delivery. A workstream owns one result; a support context owns one bounded assignment and does not delegate its entire responsibility again.
- Use `sakura-delegate` early for independent exploration, research, implementation, verification, diagnosis, and review. Frequently move evidence-heavy work to native subagents while the main task advances useful non-overlapping work.
- Give every supporting conversation one self-contained assignment. Do not resend it, send reminders or continuation prompts, or give that conversation another task. Subsequent work uses a fresh context.
- Prefer native subagents for supporting work. Create a separate user-visible task only when the user explicitly requests it and the current tool permits it. Choose the supported context boundary without inventing missing capabilities.
- The parent receives a recoverable result, acknowledges it, and immediately closes the completed subagent or archives the separate task. Final integration never delays cleanup. If the native action is unavailable, record that fact and do not reuse the context.
- Use `sakura-fix` for evidence-led recovery and its two-failure escalation. Preserve the problem's history across contexts and isolate the failing direction from independent authorized work.

## Maintain continuity

Use [Active Operating Model](../../knowledge/ACTIVE_OPERATING_MODEL.md) for record ownership, continuity, and accepted workflow boundaries. Use [Architecture and Versioning](../../knowledge/PROJECT_ARCHITECTURE_AND_VERSIONING.md) for architecture or version decisions. These are the current knowledge entrypoints. Files in `archive/` are historical material, not additional execution requirements.

- Keep project-specific records in that project's `.sakura/` or established equivalent. Create a record only when it helps execution, handoff, or recovery; templates are optional starting points, not required forms.
- Each fact has one authoritative record. Other documents reference it rather than maintaining another status, version, or decision.
- Before creating a commit and before declaring a workstream complete, reconcile new commits and completed Bug fixes with the single release ledger, including fixes found during implementation. On resume, check uncounted changes in both Git history and the repair history. Read the version policy, count each logical event once, and include the version change in its work commit.
- On resume, reconcile active and returned contexts with actual native status before dispatch. Receive pending results and perform available cleanup before reassigning any work.
- Retain the latest accepted scope, verified result, unresolved issue, and exact next action. Keep detailed evidence outside the main conversation.
- Lead delivery with the usable result, its actual launch or navigation entrypoint, and a short first-use path with an expected observable result. Identify whether that entrypoint runs the changed development copy or an updated installation. Follow with relevant checks and user-visible limitations; keep implementation inventories secondary.
- Exclude the project's development records from user-facing releases and inspect the built artifact itself.
