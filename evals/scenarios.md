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

Keep executed results, environment limits, and artifact locations in the development project's `.sakura/` records. Treat unavailable scenarios as untested rather than successful.
