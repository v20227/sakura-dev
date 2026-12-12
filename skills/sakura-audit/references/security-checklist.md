# Reference: Security Audit Checklist

Load during `sakura-audit` (`security` mode).

- **Input -> Sink Tracing:** Trace user input, files, URLs, and IPC/HTTP payloads to command execution, filesystem writes, SQL/queries, HTML rendering, and outbound requests.
- **Path & Permission Boundaries:** Verify local file paths are normalized and confined to intended workspace/data directories (no path traversal).
- **Secret Hygiene:** Scan for hardcoded tokens, API keys, private keys, or credentials leaked into logs, snapshots, or git history.
- **Evidence Discipline:** Label every item clearly as `VERIFIED` (observed/reproduced), `SOURCE_SUPPORTED` (proven from code), or `HYPOTHESIS` (needs runtime check).
