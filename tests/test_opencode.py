import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import enable_opencode as install


class OpenCodeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.target = self.root / ".opencode"
        self.target.mkdir()
        self.custom = self.target / "opencode.json"
        self.custom.write_text("{}")
        self.current = install.snapshot(install.ROOT)
        self.context = contextlib.ExitStack()
        self.addCleanup(self.context.close)
        self.context.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def seed(self):
        for name in install.OLD:
            file = self.target / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(name.encode())
        files = install.snapshot(self.target)
        self.context.enter_context(patch.object(install, "OLD_ID", install.fingerprint(files)))
        return files

    def test_fresh_project_and_repeat(self):
        self.assertEqual(install.deploy(self.target), ("0.300.00", None))
        self.assertEqual(install.snapshot(self.target), self.current)
        self.assertEqual(install.deploy(self.target), ("0.300.00", None))
        self.assertEqual(self.custom.read_text(), "{}")
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_upgrade_and_restore_interrupted_state(self):
        old = self.seed()
        version, backup = install.deploy(self.target)
        self.assertEqual(version, "0.300.00")
        self.assertEqual(install.snapshot(backup), old)
        name = "skills/sakura-dev/SKILL.md"
        (self.target / name).write_bytes(old[name])
        self.assertEqual(install.deploy(self.target, rollback=backup), ("0.200.00", None))
        self.assertEqual(install.snapshot(self.target), old)
        self.assertEqual(self.custom.read_text(), "{}")

    def test_customized_file_protected(self):
        self.seed()
        _, backup = install.deploy(self.target)
        (self.target / "knowledge/OPERATING_MODEL.md").write_text("personal")
        edited = install.snapshot(self.target)
        for option in (None, backup):
            with self.assertRaises(ValueError):
                install.deploy(self.target, rollback=option)
            self.assertEqual(install.snapshot(self.target), edited)

    def test_linked_skills_rejected(self):
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (self.target / "skills").symlink_to(elsewhere)
        with self.assertRaises(ValueError):
            install.deploy(self.target)
        self.assertEqual(list(elsewhere.iterdir()), [])
        self.assertEqual(len(list(self.target.iterdir())), 2)

    def test_resume_fresh_install_only_for_matching_files(self):
        name = "skills/sakura-dev/SKILL.md"
        file = self.target / name
        file.parent.mkdir(parents=True)
        file.write_bytes(b"personal")
        with self.assertRaises(ValueError):
            install.deploy(self.target)
        self.assertEqual(install.snapshot(self.target), {name: b"personal"})
        file.write_bytes(self.current[name])
        self.assertEqual(install.deploy(self.target), ("0.300.00", None))
        self.assertEqual(install.snapshot(self.target), self.current)
        self.assertEqual(self.custom.read_text(), "{}")

    def test_recover_other_files_despite_concurrent_edit(self):
        old = self.seed()
        original = install.replace
        written = []
        conflicts = []

        def interrupted(folder, name, before, after):
            if len(written) == 4 and not conflicts:
                conflicts.append(written[-1])
                (folder / conflicts[0]).write_bytes(b"personal")
                raise OSError("write failed")
            original(folder, name, before, after)
            written.append(name)

        with patch.object(install, "replace", side_effect=interrupted):
            with self.assertRaisesRegex(ValueError, "Automatic recovery incomplete") as problem:
                install.deploy(self.target)
        self.assertIn(conflicts[0], str(problem.exception))
        self.assertEqual(install.snapshot(self.target), {**old, conflicts[0]: b"personal"})
        self.assertEqual(self.custom.read_text(), "{}")

    def test_failed_write_restores_previous_version(self):
        old = self.seed()
        original = install.replace
        touched = []

        def interrupted(*args):
            touched.append(args[1])
            if len(touched) == 5:
                raise OSError("write failed")
            original(*args)

        with patch.object(install, "replace", side_effect=interrupted):
            with self.assertRaisesRegex(OSError, "write failed"):
                install.deploy(self.target)
        self.assertEqual(install.snapshot(self.target), old)
        self.assertEqual(self.custom.read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
