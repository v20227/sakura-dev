---
name: sakura-release
description: Package a user's software, verify a local installation or prepare an explicitly authorized release. Apply Sakura Dev's own distribution rules only when packaging the plugin itself.
---

# Sakura Release

Apply the [operating model](../../knowledge/OPERATING_MODEL.md). Identify the requested endpoint before running any release step.

1. Read the project's documented checks, platform, package format, version policy, accepted release baseline and recovery path. Respect uncommitted work. Use project commands for other products. For Sakura Dev itself only, load the [distribution contract](references/public-release-boundary.md).
2. Build into a fresh destination. Verify actual contents against required assets, notices, version and exclusions. Protect source records. Inspect the built artifact, run its entrypoint in a clean environment and verify a real action. For an upgrade, preserve data and the previous installation. Record artifact digest and runtime.
3. Local packaging stops at a verified local artifact. Installation requires an installation request and a confirmed target. Verify the active version and entrypoint separately from an isolated profile. Use [release history](../../templates/full/RELEASE.md) only where needed.
4. Publish, push a release, deploy or tag only when the requested action and destination are authorized. Confirm the remote reference, payload and install path after release. An example ref, a local commit and a passing build do not prove a remote release.
