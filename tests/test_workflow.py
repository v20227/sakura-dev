import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "skills/sakura-dev/scripts"
GATE = TOOLS / "gate.py"
INSPECT = TOOLS / "project_check.py"


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.src = self.root / "src"
        self.src.mkdir()
        self.code = self.src / "model.py"
        self.code.write_text("value = 1\n")
        self.work = self.root / "WORK.md"

    def execute(self, script, *args, code=0):
        job = subprocess.run([sys.executable, "-B", script, *args], cwd=self.root, capture_output=True,
                             text=True, timeout=15)
        self.assertEqual(job.returncode, code, (args, job.stdout, job.stderr))
        return json.loads(job.stdout) if job.stdout else job.stderr

    def gate(self, *args, code=0):
        return self.execute(GATE, *args, code=code)

    def start(self, *flags):
        return self.gate("start", "M1", "--goal", "Restore edits", "--next", "Test reopen",
                         "--input", "src", "--behavior", "reopen", *flags)

    def observe(self, result="pass", code=0):
        return self.gate("observe", "reopen", "--environment", "desktop", "--expect", "saved",
                         "--actual", "saved" if result == "pass" else "missing", "--proof", "local-run",
                         "--result", result, code=code)

    def review(self, key, decision="pass", by="peer", code=0):
        return self.gate("review", "--by", by, "--snapshot", key, "--proof", "R1", "--decision", decision, code=code)

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Tester", "-c", "user.email=local@example.invalid",
                                        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=self.root, text=True).strip()


class GateTests(Workspace):
    def test_no_start_no_writes(self):
        self.assertEqual(self.gate("status")["state"], "unmanaged")
        self.gate("close", code=2)
        self.assertFalse(self.work.exists())

    def test_pending_scope_survives_new_process(self):
        self.start("--pending")
        self.assertEqual(self.gate("status")["state"], "pending_decision")
        self.observe(code=2)
        self.gate("confirm")
        self.assertEqual(self.observe()["state"], "ready_to_close")

    def test_full_waits_for_real_review(self):
        self.start("--mode", "full")
        view = self.observe()
        self.assertEqual(view["state"], "review_required")
        self.gate("close", code=2)
        self.review(view["snapshot"], by="self", code=2)
        self.review(view["snapshot"], "changes", code=1)
        self.gate("close", code=2)
        self.review(view["snapshot"])
        self.assertEqual(self.gate("close")["state"], "accepted")

    def test_reopen_on_regression(self):
        self.start("--independent")
        key = self.observe()["snapshot"]
        self.review(key)
        self.gate("close")
        (self.root / "unrelated.md").write_text("unrelated")
        self.assertEqual(self.gate("status")["state"], "accepted")
        self.code.write_text("value = 2")
        view = self.gate("status")
        self.assertEqual(view["state"], "reopened")
        self.assertIn("reopen", view["missing"])
        self.assertEqual(self.observe()["state"], "review_required")
        self.review(key, code=2)
        self.gate("close", code=2)

    def test_original_contents_and_next_task(self):
        self.work.write_bytes(b"Owner text\r\n")
        self.start()
        self.gate("next", "Review changes")
        self.observe()
        self.gate("close")
        self.gate("start", "M2", "--goal", "Edit", "--input", "src", "--next", "Save", "--behavior", "edit")
        self.assertTrue(self.work.read_bytes().startswith(b"Owner text\r\n"))
        self.assertEqual(self.work.read_text().count("<!-- sakura:gate-v1 -->"), 1)
        self.assertIn('"id": "M1"', self.work.read_text())

    def test_command_alone_cannot_complete(self):
        self.start("--check", "suite")
        view = self.gate("check", "suite", "--environment", "local", "--", sys.executable, "-c", "print(42)")
        self.assertEqual(view["missing"], ["reopen"])
        self.gate("close", code=2)
        self.observe()
        self.assertEqual(self.gate("close")["state"], "accepted")

    def test_unavailable_command_invalidates_old_evidence(self):
        self.start("--check", "suite")
        self.gate("check", "suite", "--environment", "local", "--", sys.executable, "-V")
        self.observe()
        self.gate("check", "suite", "--environment", "local", "--", "absent-9492-executable", code=2)
        self.assertIn("suite", self.gate("status")["missing"])

    def test_command_failure_and_mutation(self):
        self.start("--check", "suite")
        self.observe()
        self.gate("check", "suite", "--environment", "local", "--", sys.executable, "-c", "exit(7)", code=1)
        self.assertIn('"exit": 7', self.work.read_text())
        self.gate("check", "suite", "--environment", "local", "--", sys.executable, "-c",
                  "from pathlib import Path; Path('src/new').touch()", code=1)
        self.assertIn("inputs_changed", self.work.read_text())
        self.gate("close", code=2)

    def test_two_different_issues_across_turns(self):
        self.start()
        self.gate("issue", "A", "--via", "reopen", "--repro", "Empty")
        self.gate("failed", "A", "--tried", "Flush", "--evidence", "Trace1")
        self.gate("issue", "B", "--via", "reopen", "--repro", "Blank title")
        self.gate("failed", "A", "--tried", "Close", "--evidence", "Trace2")
        v = self.gate("status")
        self.assertEqual(v["paused"], ["A"])
        self.assertEqual(set(v["open_issues"]), {"A", "B"})
        self.gate("failed", "A", "--tried", "Retry", "--evidence", "Trace3", code=2)
        self.gate("diagnose", "A", "--evidence", "Trace2", code=2)
        self.gate("diagnose", "A", "--evidence", "Path difference")
        self.gate("resolve", "A", code=2)
        self.observe()
        self.assertEqual(self.gate("resolve", "A")["open_issues"], ["B"])
        self.gate("close", code=2)
        self.gate("resolve", "B")
        self.assertEqual(self.gate("close")["state"], "accepted")
        self.assertIn("Trace1", self.work.read_text())

    def test_unavailable_observation(self):
        self.start()
        self.observe("blocked", code=1)
        self.gate("close", code=2)

    def test_refuse_paths_and_invalid_markers(self):
        for path in ("../outside", ".", str(self.src)):
            self.gate("start", "A", "--goal", "x", "--next", "y", "--input", path, "--behavior", "z", code=2)
        self.work.write_text("old\n<!-- sakura:gate-v1 -->")
        self.gate("status", code=2)
        self.assertEqual(self.work.read_text(), "old\n<!-- sakura:gate-v1 -->")

    def test_gate_record_visible_from_checker(self):
        self.start()
        self.assertEqual(self.execute(INSPECT, ".", "--json", code=1)["ledger"]["managed"]["id"], "M1")

    def test_lost_or_changed_proof_reopens(self):
        self.start("--mode", "full")
        key = self.observe()["snapshot"]
        self.review(key)
        self.gate("close")
        original = self.work.read_text()
        for field in ('"proof": "R1"', '"proof": "local-run"', '"actual": "saved"'):
            with self.subTest(field=field):
                self.assertIn(field, original)
                self.work.write_text(original.replace(field, '"edited": "changed"'))
                self.assertTrue(self.gate("status")["evidence_changed"])
                self.assertEqual(self.gate("status")["state"], "reopened")
                self.gate("close", code=2)
                self.gate("start", "M2", "--goal", "x", "--next", "n", "--behavior", "b", "--input", "src", code=2)
        self.assertEqual(self.observe()["state"], "review_required")

    def test_move_and_rebind(self):
        self.start()
        self.observe()
        self.gate("close")
        self.src.rename(self.root / "lib")
        self.assertEqual(self.gate("status")["state"], "inputs_required")
        self.gate("next", "Check moved path")
        self.gate("close", code=2)
        self.gate("inputs", "--input", "missing", code=2)
        self.assertEqual(self.gate("inputs", "--input", "lib")["missing"], ["reopen"])
        self.gate("close", code=2)
        self.observe()
        self.assertEqual(self.gate("close")["state"], "accepted")

    def test_concurrent_writer(self):
        self.start()
        before = self.work.read_bytes()
        (self.root / ".sakura-work.lock").touch()
        self.observe(code=2)
        self.assertEqual(before, self.work.read_bytes())


class InspectTests(Workspace):
    def test_legacy_without_git(self):
        old = self.root / ".sakura"
        old.mkdir()
        (old / "CURRENT_WORKSTREAM.md").write_text("existing")
        self.assertEqual(self.execute(INSPECT, ".", "--json", code=1)["ledger"]["legacy"],
                         [".sakura/CURRENT_WORKSTREAM.md"])
        self.assertFalse(self.work.exists())

    def test_git_states_and_record_drift(self):
        self.git("init", "-q")
        self.work.write_text("基线提交：尚无提交\n当前活动里程碑：里程碑 1 完成\n## 最近一次真实校验记录\n- 命令：one\n- 结果：OK\n")
        other = self.root / "extra.md"
        other.write_text("origin")
        self.git("add", ".")
        self.git("commit", "-qm", "feat(m1): initial")
        self.git("tag", "base")
        self.work.write_text(self.work.read_text().replace("：one", "：two"))
        self.git("add", "WORK.md")
        self.git("commit", "-qm", "feat(m2): new")
        other.write_text("staged")
        self.git("add", "extra.md")
        other.write_text("changed again")
        self.code.write_text("working")
        (self.root / "新 file").touch()
        def hashes():
            return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        before = hashes()
        view = self.execute(INSPECT, ".", "--base", "base", "--json", "--paths", code=1)
        self.assertEqual(hashes(), before)
        self.assertEqual(view["changes"]["unique_paths"], 4)
        self.assertEqual(view["changes"]["paths"], {"committed": ["WORK.md"], "staged": ["extra.md"],
                                                     "unstaged": ["extra.md", "src/model.py"], "untracked": ["新 file"]})
        self.assertEqual(view["ledger"]["pointer_hints"], ["M1"])
        self.assertEqual(view["ledger"]["head_hint"], "M2")
        self.assertEqual(len(set(view["ledger"]["line_origins"].values())), 2)
        self.execute(INSPECT, ".", "--base", "no-branch", code=2)

    def test_unborn(self):
        self.git("init", "-q")
        self.assertEqual(self.execute(INSPECT, ".", "--json", code=1)["head"], "unborn")


if __name__ == "__main__":
    unittest.main()
