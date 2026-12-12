import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import upgrade_local as install
from release import FILES, build, manifest_hash


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.target = self.root / "plugins/sakura-dev"
        self.backups = self.root / "plugins/backup"
        self.source = self.root / "new"
        self.expected = build(install.ROOT, self.source)[1]
        self.names = install.EXTENDED_FILES
        for name in self.names:
            file = self.target / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("Old copy of " + name)
        self.digest = manifest_hash(self.target, self.names)
        self.draft = self.target / "notes.txt"
        self.draft.write_text("user data")
        self.context = contextlib.ExitStack()
        self.addCleanup(self.context.close)
        for key, value in {"TARGET": self.target, "BACKUPS": self.backups,
                           "EXTENDED_DIGEST": self.digest}.items():
            self.context.enter_context(patch.object(install, key, value))
        self.context.enter_context(patch.object(install, "version", return_value="fixture"))
        self.verify = self.context.enter_context(patch.object(install, "activate", return_value=self.target))
        self.context.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.context.enter_context(contextlib.redirect_stderr(io.StringIO()))
        self.backup = install.save_files(self.target, self.names, self.digest)

    def test_interrupted_mixed_restore(self):
        for name in ("README.md", "CHANGELOG.md", "scripts/test_release.py"):
            install.copy_atomic(self.source / name, self.target / name)
        install.restore(self.backup)
        install.inspect_tree(self.target, self.names, self.digest)
        self.assertTrue(self.verify.called)
        self.assertEqual(self.draft.read_text(), "user data")

    def test_third_party_edits_protected(self):
        shutil.copy2(self.source / "README.md", self.target / "README.md")
        (self.target / "templates/lite/WORK.md").write_text("another change")
        before = manifest_hash(self.target, self.names)
        with self.assertRaisesRegex(ValueError, "Preserve modified"):
            install.restore(self.backup)
        self.assertEqual(manifest_hash(self.target, self.names), before)
        self.verify.assert_not_called()

    def test_corrupt_backup_refused(self):
        (self.backup / "LICENSE").write_text("unverified")
        with self.assertRaisesRegex(ValueError, "Files have changed"):
            install.restore(self.backup)
        install.inspect_tree(self.target, self.names, self.digest)

    def test_activation_failure_reverts_files(self):
        self.verify.side_effect = [ValueError("activation failed"), self.target]
        with self.assertRaisesRegex(ValueError, "activation failed"):
            install.switch(self.source, FILES, self.expected, self.names, self.digest)
        install.inspect_tree(self.target, self.names, self.digest)
        self.assertEqual(self.verify.call_count, 2)
        self.assertEqual(self.draft.read_text(), "user data")

    def test_switch_and_restore(self):
        install.switch(self.source, FILES, self.expected, self.names, self.digest)
        install.inspect_tree(self.target, FILES, self.expected)
        install.restore(self.backup)
        install.inspect_tree(self.target, self.names, self.digest)
        self.assertEqual(self.draft.read_text(), "user data")


if __name__ == "__main__":
    unittest.main()
