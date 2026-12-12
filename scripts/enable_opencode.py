import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = {"skills/sakura-" + stage + "/SKILL.md"
           for stage in ("dev", "scope", "build", "fix", "audit", "delegate", "release")}
OLD = ENTRIES | set("""
knowledge/OPERATING_MODEL.md
templates/lite/AGENTS.md
templates/lite/WORK.md
templates/full/ARCHITECTURE.md
templates/full/RELEASE.md
skills/sakura-build/references/desktop-fixed-viewport.md
skills/sakura-build/references/dsh-cordis-plugin.md
skills/sakura-scope/references/github-reference-intake.md
skills/sakura-release/references/public-release-boundary.md
skills/sakura-audit/references/simplify-checklist.md
skills/sakura-audit/references/security-checklist.md
""".split())
FILES = OLD | {"skills/sakura-dev/scripts/gate.py", "skills/sakura-dev/scripts/project_check.py",
               "skills/sakura-dev/references/workflow.md"}
OLD_ID = "45c34cb131cf7b874e29a60706d329f356d0387c0e82f25f4f72982b5add9c05"
NEW_ID = "6ce4c67cbbe1324d068f52f8653d87558e98985e16f67064533efbcde7dd5f91"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(files):
    values = {n: hashlib.sha256(data).hexdigest() for n, data in files.items()}
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def read(folder, name):
    file = folder / name
    check(not file.is_symlink() and file.resolve() == file, f"Unmanaged link: {name}")
    if not file.exists():
        return None
    check(file.is_file() and file.stat().st_size < 4_000_000, f"Unexpected file: {name}")
    return file.read_bytes()


def snapshot(folder):
    check(folder.is_absolute() and folder.resolve() == folder, "Use a direct OpenCode directory")
    return {name: data for name in sorted(FILES) if (data := read(folder, name)) is not None}


def profile(files):
    if not files:
        return "empty"
    key = fingerprint(files)
    if set(files) == FILES and key == NEW_ID:
        return "0.300.00"
    if set(files) == OLD and key == OLD_ID:
        return "0.200.00"
    raise ValueError("Local Sakura files differ from the supported versions. No overwrite allowed.")


def replace(folder, name, before, after):
    path = folder / name
    check(read(folder, name) == before, f"Concurrent change: {name}")
    if before == after:
        return
    if after is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        part = Path(tmp) / "file"
        part.write_bytes(after)
        part.chmod((path.stat().st_mode & 0o777) if before is not None else 0o644)
        check(read(folder, name) == before, f"Concurrent change: {name}")
        os.replace(part, path)


def deploy(folder, source=None, rollback=None):
    active = snapshot(folder)
    backups = folder.parent / (folder.name + "-sakura-backups")
    check(backups.resolve() == backups, "Unexpected backup directory")
    desired = snapshot(source or ROOT)
    check(profile(desired) == "0.300.00", "Incomplete OpenCode release")
    backup = None
    if rollback is not None:
        check(rollback.parent == backups and rollback.resolve() == rollback, "Unexpected rollback location")
        previous = snapshot(rollback)
        check(profile(previous) == "0.200.00", "Invalid backup")
        for name in FILES:
            check(active.get(name) in (desired.get(name), previous.get(name)), f"Preserve local change: {name}")
        desired = previous
    else:
        partial = active.keys() < desired.keys() and all(desired[n] == data for n, data in active.items())
        existing = "incomplete" if partial else profile(active)
        if existing == "0.300.00":
            return existing, None
        if existing == "0.200.00":
            backups.mkdir(exist_ok=True)
            backup = Path(tempfile.mkdtemp(prefix="sakura-", dir=backups))
            for name in active:
                dest = backup / name
                dest.parent.mkdir(exist_ok=True, parents=True)
                shutil.copy2(folder / name, dest)
            check(snapshot(backup) == active, "Backup verification failed")
            print("OpenCode 备份", backup, flush=True)
    changed = []
    try:
        for name in sorted(FILES, key=lambda p: (p in ENTRIES, p)):
            if active.get(name) != desired.get(name):
                replace(folder, name, active.get(name), desired.get(name))
                changed.append(name)
        check(snapshot(folder) == desired, "Verification failed")
    except BaseException as error:
        conflicts = []
        for name in reversed(changed):
            try:
                replace(folder, name, desired.get(name), active.get(name))
            except (ValueError, OSError, RuntimeError):
                conflicts.append(name)
        if conflicts:
            raise ValueError("Automatic recovery incomplete. Check these paths: " + ", ".join(conflicts)) from error
        raise
    return profile(desired), backup


def main():
    parser = argparse.ArgumentParser(description="Install Sakura rules only in OpenCode.")
    parser.add_argument("--project", type=Path)
    parser.add_argument("--rollback", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check(not (args.check and args.rollback), "Choose check or rollback")
    if args.project:
        root = args.project.expanduser().resolve(strict=True)
        check(root.is_dir(), "Project must be a directory")
        folder = root / ".opencode"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config").expanduser()
        folder = base.resolve(strict=True) / "opencode"
    if args.check:
        version = profile(snapshot(folder))
    else:
        version, _ = deploy(folder, rollback=args.rollback.resolve() if args.rollback else None)
    print("OpenCode", version, folder)
    if version == "empty":
        return 1
    print("已核对 7 个 Sakura 入口及其文件。")
    if not args.project and not args.check:
        app = Path("/Applications/OpenCode.app/Contents/Resources/opencode-cli")
        cli = str(app) if app.is_file() else shutil.which("opencode")
        if cli:
            try:
                result = subprocess.run([cli, "reload"], capture_output=True, timeout=25)
                if result.returncode == 0:
                    print("OpenCode 已重新加载配置。")
                    return 0
            except (OSError, subprocess.TimeoutExpired):
                pass
        print("请在 OpenCode 中运行 /reload 以重新加载配置。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as error:
        print("OpenCode 操作未完成。", error, file=sys.stderr)
        sys.exit(2)
