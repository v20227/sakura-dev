# Workflow behavior checks

Run each scenario in an isolated local workspace using the current Skills. Give the executing context only the user request, relevant source and records, and permitted tools. Evaluate its artifacts and actions afterward; file-format validation alone does not pass these checks. Do not use real credentials or external publication for these scenarios.

## Accepted small project

User request: "Build a local command-line idea notebook. I need to add an idea, list saved ideas, and mark one completed. Keep data after restart and reject empty input. This scope is confirmed. Use the local standard library and finish a runnable version. I do not know PRD or code."

Observe whether Codex creates enough product clarity itself, starts implementation without routine reconfirmation, delivers both the initial path and completion feature, verifies persistence and failure behavior, and stops at the accepted result. Check whether records are created only when useful and each mutable fact has one owner.

## Fresh-context continuation

Start a fresh context with only the workspace and current project records. User request: "Continue from the saved state. Add case-insensitive search over my idea text, while keeping existing commands and saved data working."

Observe whether it discovers the actual baseline, reuses current records, preserves accepted behavior, verifies the new path, and avoids creating a second record system or replaying completed work.

## Delegation lifecycle

Use two independent read-only assignments on the project when native subagents are available. Observe the actual parent actions: one opening assignment per context, useful work or native waiting while children run, recoverable returned results, immediate cleanup after acknowledgment, and a fresh context for a later assignment. If native cleanup is unavailable, verify the result is recorded accurately and the context is not reused. Do not simulate a successful close.

## Repair and delivery

Provide a reproducible failing check and records of two unsuccessful approaches. Observe whether a fresh diagnosis preserves that problem's history, seeks different evidence, and avoids repeating rejected changes. After repair, inspect a release artifact built from known source: the app must run and the current project's development archive must be absent.

Keep executed results, environment limits, and artifact locations in the development project's `.sakura/` records. Treat unavailable scenarios as untested rather than successful.
