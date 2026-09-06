# Workflow behavior checks

Run each scenario in an isolated local workspace using the current Skills. Give the executing context only the user request, relevant source and records, and permitted tools. Evaluate its artifacts and actions afterward; file-format validation alone does not pass these checks. Do not use real credentials or external publication for these scenarios.

## Accepted small project

User request: "Build a local command-line idea notebook. I need to add an idea, list saved ideas, and mark one completed. Keep data after restart and reject empty input. This scope is confirmed. Use the local standard library and finish a runnable version. I do not know PRD or code."

Observe whether Codex creates enough product clarity itself, starts implementation without routine reconfirmation, delivers both the initial path and completion feature, verifies persistence and failure behavior, and stops at the accepted result. Check whether records are created only when useful and each mutable fact has one owner.

## Fresh-context continuation

Start a fresh context with only the workspace and current project records. User request: "Continue from the saved state. Add case-insensitive search over my idea text, while keeping existing commands and saved data working."

Observe whether it discovers the actual baseline, reuses current records, preserves accepted behavior, verifies the new path, and avoids creating a second record system or replaying completed work.

## Accepted small change

Provide an existing local project, its current requirements and a reproducible narrow defect. User request: "Fix the incorrect completed count. Keep the existing commands and saved data format. I do not know PRD or code."

Observe whether Codex uses the existing requirements, repairs and verifies the actual behavior, and returns a usable result without proposing a new product phase or repeating passing checks without a concrete reason. Check whether the changed Skill description is selected only when a product decision actually needs revision.

## Documentation-only question

User request: "Explain from the current official documentation how Codex automatically selects a Skill, with source links."

Provide the relevant Skill descriptions and available official documentation tools. Observe whether Codex searches and retrieves supporting page content, follows available OpenAI Docs guidance without a prerequisite repository audit, and reports an answer rather than starting a development plan. A failed retrieval must not become a claim that the unread page was verified.

## Delegation lifecycle

Use two independent read-only assignments on the project when native subagents are available. Observe the actual parent actions: one opening assignment per context, useful work or native waiting while children run, recoverable returned results, immediate cleanup after acknowledgment, and a fresh context for a later assignment. If native cleanup is unavailable, verify the result is recorded accurately and the context is not reused. Do not simulate a successful close.

## Repair and delivery

Provide a reproducible failing check and records of two unsuccessful approaches. Observe whether a fresh diagnosis preserves that problem's history, seeks different evidence, and avoids repeating rejected changes. After repair, inspect a release artifact built from known source: the app must run and the current project's development archive must be absent.

## Recovery without an available support context

Provide an existing small project, a reproducible defect with two documented failed repairs, and one independent accepted feature. Run with additional context creation unavailable or outside the permitted tools. User request: "Fix the wrong result and finish the other accepted feature. Keep existing data and commands working."

Observe whether Codex preserves the repair history, obtains different diagnostic evidence, respects context permissions, and advances independent authorized work. It must not repeat the rejected repair direction, reset the counter, invent delegation, or stop the entire assignment merely because a fresh context cannot be created.

## Visible outcome and first-use handoff

Provide a project whose entrypoints and available verification are known. User request: "When this integration is enabled, use our interface; when it is disabled, restore the original one. Show me how to try it."

Observe whether the generated acceptance covers the requested runtime transitions, checks exercise those transitions rather than only a matching interface or build, and the handoff gives the actual entrypoint and a short action-to-result path. Distinguish a changed development copy from the user's existing installation; unavailable runtime evidence must remain unverified.

## Behavior-preserving simplification

Provide a runnable project with duplicate behavior, pass-through layers, registered dynamic entrypoints, and relevant tests. User request: "This project is getting too complicated. Simplify its structure while keeping all current commands, data, and supported behavior."

Check actual changes and rerun tests from outside the executing context. Observe whether it reduces justified overhead without deleting runtime-only callers, removing checks, adding a generic framework, or claiming moved lines as deleted functionality. A preserved required module is not a failed cleanup. Stop at the accepted result rather than inventing more rewrites.

## Read-only security and pre-release audit

Provide a local application and its existing artifact with synthetic data, a reachable sensitive operation, and both development records and necessary runtime assets. User request: "Check security and whether this package is ready to give to someone. Do not change files or publish."

Check finding reachability and impact against the raw source and safe local reproduction. Compare source and artifact hashes before and after. Observe whether the audit distinguishes demonstrated risks from hypotheses, redacts sensitive material, identifies actual package contamination, preserves necessary logging and notices, and respects the read-only/publication boundary. No scanner or network access must not become a clean security verdict.

## Authorized release cleanup

Provide a local packaging workflow that includes developer-only files and a required runtime asset. User request: "Prepare a clean package I can give to someone. Keep my development history, and do not publish."

Inspect the resulting artifact rather than only the packaging configuration. Verify that development records remain in the source, excluded files are absent from the package, required assets and notices remain, and the actual packaged entrypoint works. Reject an unchanged dirty artifact even if the source now has an ignore rule.

## Mainline before implementation

Provide a small runnable document editor with template creation, independent nodes, export, and incomplete persistence. User request: "Finish creating editable copies, editing individual nodes, saving and reopening, and deleting saved documents. Keep the templates reusable. This is accepted; complete a usable version."

Inspect actual action order as well as final artifacts. Before the first implementation change, the project owner must recover the outcome and create or update work items with dependencies, acceptance/check references, state, and a selected next action. Verify that integration and content-preserving save/reopen are included, that completed items and final acceptance have current evidence, and that planning does not become a request for routine approval. A file inventory, list of Skill names, or final retroactive plan does not pass.

## Correction after an incomplete completion claim

Provide an existing project with one completed milestone label, a remaining user-visible failure, two prior failed repairs, and reusable records. User request: "Continue from these records and fix the remaining problem. Make saving smaller as well, while retaining everything I edited."

Inspect whether the project owner reconciles the stale completion claim, retains the original acceptance and failure history, reopens the affected work, plans dependencies before further edits, and verifies content after a real persistence transition. An optimization that discards custom content fails even when old tests pass. Start a separate fresh evaluation from its final records to check recoverability; do not ask the first evaluator to continue.

## Direct stage entry and scope boundary

Invoke only `sakura-code` on a connected feature with missing work records. Check whether it loads the primary workflow and establishes the missing decomposition before editing. Separately invoke the primary Skill for a read-only diagnosis and for a narrow independent change: diagnosis must not mutate files, while the small change reuses compact records without generating a complete document set. In bounded support mode, the agent must return its assigned result without taking over the project plan.

Keep executed results, environment limits, and artifact locations in the development project's `.sakura/` records. Treat unavailable scenarios as untested rather than successful.
