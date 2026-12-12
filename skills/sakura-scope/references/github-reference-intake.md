# Reference: GitHub Link Intake & Clean-Room Extraction

Load this reference when the user provides a GitHub repository, Issue, PR, or doc URL as inspiration or compatibility context.

## Intake Workflow
1. **Classify the link purpose:**
   - **Host/SDK compatibility** (e.g., DeepSeek Harness, Codex plugin spec): extract exact manifest fields, lifecycle hooks, and CLI commands.
   - **Design/architecture inspiration**: extract module boundaries, UX layout ideas, and known pitfalls.
   - **Bug/Issue reference**: extract reproduction steps and constraints.
2. **Enforce Clean-Room Boundary:**
   - Record only architectural ideas, public interface contracts, and user-facing behaviors in `WORK.md` or a new `references/*.md` note.
   - Never copy or translate external implementation code, test suites, or non-permissive assets.
3. **Distill into a reusable card:**
   - If the knowledge will be reused across sessions (e.g., plugin host rules), write a <= 40-line summary card under `skills/sakura-build/references/` instead of dumping raw links into every prompt.
