import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from release import FILES, build, ensure, manifest_hash, verify

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home().resolve()
TARGET = HOME / "plugins/sakura-dev"
BACKUPS = HOME / "plugins/sakura-dev-backups"
OLD_DIGEST = "e216f670d66d3618187d0bab1941f4290abd4efe6d40a4f4c6d97b6fb0127b6a"
EXTENDED_DIGEST = "88d8e76aff267c5e1252439490308c3aca081edff16c5ebfd6a35f55695ec22f"
NEW_FILES = {"scripts/sakura_check.py", "scripts/release.py", "scripts/test_release.py", "skills/sakura-dev/scripts/gate.py",
             "skills/sakura-dev/scripts/project_check.py", "skills/sakura-dev/references/workflow.md"}
OLD_FILES = FILES - NEW_FILES
EXTENDED_FILES = OLD_FILES | {"scripts/sakura_check.py"}
PLUGIN = "sakura-dev@personal"
APP = Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex")
CLI = str(APP) if APP.is_file() else shutil.which("codex")


def codex(*args):
    ensure(CLI, "Codex CLI is not available")
    result = subprocess.run([CLI, "plugin", *args, "--json"], capture_output=True, text=True, timeout=90)
    ensure(result.returncode == 0, result.stderr.strip() or "Codex command failed")
    return json.loads(result.stdout)


def current():
    items = codex("list", "--marketplace", "personal")["installed"]
    item = next((obj for obj in items if obj["pluginId"] == PLUGIN), None)
    ensure(item and item["enabled"] and item["source"]["source"] == "local", "Expected enabled personal plugin")
    ensure(Path(item["source"]["path"]).resolve() == TARGET, "Personal plugin path changed")
    return item["version"]


def version(folder):
    return json.loads((folder / ".codex-plugin/plugin.json").read_text())["version"]


def inspect_tree(folder, names, expected):
    ensure(folder.resolve() == folder and folder.is_dir(), "Unexpected source directory")
    for name in names:
        p = folder / name
        ensure(p.resolve() == p and p.is_file(), f"Missing or linked: {name}")
    for name in FILES - names:
        ensure(not (folder / name).exists() and not (folder / name).is_symlink(), f"Local addition: {name}")
    ensure(manifest_hash(folder, names) == expected, "Files have changed. Preserve local work and reconcile first.")


def previous(folder):
    extended = (folder / "scripts/sakura_check.py").exists()
    names, expected = (EXTENDED_FILES, EXTENDED_DIGEST) if extended else (OLD_FILES, OLD_DIGEST)
    inspect_tree(folder, names, expected)
    return names, expected


def activate(folder, names, expected):
    receipt = codex("add", PLUGIN)
    ensure(receipt["pluginId"] == PLUGIN and receipt["version"] == version(folder), "Wrong installed version")
    installed = Path(receipt["installedPath"]).resolve()
    inspect_tree(installed, names, expected)
    ensure(current() == version(folder), "Active version mismatch")
    return installed


def copy_atomic(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        part = Path(temp) / "new"
        shutil.copy2(source, part)
        os.replace(part, target)


def save_files(folder, names, expected):
    BACKUPS.mkdir(exist_ok=True)
    ensure(BACKUPS.is_dir() and BACKUPS.resolve() == BACKUPS, "Unexpected backup location")
    backup = Path(tempfile.mkdtemp(prefix="sakura-", dir=BACKUPS))
    for name in names:
        dest = backup / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(folder / name, dest)
    inspect_tree(backup, names, expected)
    return backup


def switch(source, new_names, new_hash, old_names, old_hash):
    inspect_tree(source, new_names, new_hash)
    inspect_tree(TARGET, old_names, old_hash)
    backup = save_files(TARGET, old_names, old_hash)
    print("原文件备份", backup, flush=True)
    changed = []
    try:
        for name in sorted(FILES, key=lambda n: (n == ".codex-plugin/plugin.json", n)):
            target = TARGET / name
            ensure(target.resolve() == target, f"Path changed: {name}")
            if name in old_names:
                ensure(target.read_bytes() == (backup / name).read_bytes(), f"Concurrent change: {name}")
            else:
                ensure(not target.exists(), f"Concurrent addition: {name}")
            if name in new_names:
                copy_atomic(source / name, target)
            elif name in old_names:
                target.unlink()
            else:
                continue
            changed.append(name)
        inspect_tree(TARGET, new_names, new_hash)
        installed = activate(TARGET, new_names, new_hash)
        print("已启用", PLUGIN, version(TARGET))
        print("已核对安装文件", installed)
    except BaseException:
        for name in reversed(changed):
            target = TARGET / name
            if name in new_names:
                ensure(target.is_file() and target.read_bytes() == (source / name).read_bytes(),
                       f"Concurrent change, recover manually from {backup}")
            else:
                ensure(not target.exists(), f"Concurrent change, recover manually from {backup}")
            if name in old_names:
                copy_atomic(backup / name, target)
            else:
                target.unlink()
        inspect_tree(TARGET, old_names, old_hash)
        print("已还原原文件，正在复核原安装。", file=sys.stderr)
        activate(TARGET, old_names, old_hash)
        raise


def restore(backup):
    ensure(backup.parent == BACKUPS and BACKUPS.resolve() == BACKUPS, "Choose an original upgrade backup")
    names, expected = previous(backup)

    def matches(name):
        p = TARGET / name
        ensure(p.resolve() == p and not p.is_symlink(), f"Unsafe target: {name}")
        if not p.exists():
            ensure(name not in names, f"Missing original file: {name}")
            return True
        ensure(p.is_file(), f"Unexpected target: {name}")
        actual = p.read_bytes()
        if name in names and actual == (backup / name).read_bytes():
            return True
        ensure(actual == (ROOT / name).read_bytes(), f"Preserve modified local file: {name}")
        return False

    changes = [n for n in sorted(FILES) if not matches(n)]
    for name in sorted(changes, key=lambda n: n == ".codex-plugin/plugin.json"):
        if matches(name):
            continue
        target = TARGET / name
        if name in names:
            copy_atomic(backup / name, target)
        else:
            target.unlink()
    inspect_tree(TARGET, names, expected)
    installed = activate(TARGET, names, expected)
    print("已恢复并核对", version(TARGET), installed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rollback", type=Path, metavar="BACKUP")
    args = parser.parse_args()
    ensure(TARGET.is_dir() and TARGET.resolve() == TARGET and TARGET != ROOT, "Unexpected installation path")
    installed_version = current()
    _, expected = verify(ROOT, strict=False)
    if args.rollback:
        restore(args.rollback.resolve())
        return
    ensure(installed_version == version(TARGET), "Installation and source versions differ")
    if version(TARGET) == version(ROOT):
        inspect_tree(TARGET, FILES, expected)
        print("已是当前版本", installed_version)
    else:
        names, old_hash = previous(TARGET)
        with tempfile.TemporaryDirectory(dir=TARGET.parent) as temp:
            output = Path(temp) / "release"
            build(ROOT, output)
            switch(output, FILES, expected, names, old_hash)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print("操作未完成。", error, file=sys.stderr)
        sys.exit(1)
