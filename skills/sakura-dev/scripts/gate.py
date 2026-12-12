import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

BEGIN = "<!-- sakura:gate-v1 -->"
END = "<!-- /sakura:gate-v1 -->"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds")


def load_work(root):
    path = root / "WORK.md"
    require(not path.is_symlink(), "Symlinked ledger")
    if not path.exists():
        return "", None
    require(path.is_file() and path.stat().st_size <= 4_000_000, "Invalid ledger")
    text = path.read_bytes().decode()
    if BEGIN not in text and END not in text:
        return text, None
    require(text.count(BEGIN) == text.count(END) == 1 and text.index(BEGIN) < text.index(END),
            "Ambiguous ledger markers")
    block = text.split(BEGIN)[1].split(END)[0].strip()
    require(block.startswith("```json\n") and block.endswith("\n```"), "Incomplete ledger")
    data = json.loads(block[8:-4])
    require(isinstance(data, dict) and data.get("schema") == 1, "Unknown ledger schema")
    return text, data


def write_work(root, original, data):
    path = root / "WORK.md"
    block = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)
    require(BEGIN not in block and END not in block, "Reserved marker")
    block = BEGIN + "\n```json\n" + block + "\n```\n" + END
    if BEGIN in original:
        updated = original.split(BEGIN)[0] + block + original.split(END)[1]
    else:
        updated = original + ("\n\n" if original else "# WORK\n\n") + block + "\n"
    require(len(updated.encode()) <= 4_000_000, "Archive completed records first")
    lock = root / ".sakura-work.lock"
    with lock.open("x") as handle:
        tmp = None
        try:
            handle.write(str(os.getpid()))
            require(load_work(root)[0] == original, "Concurrent WORK.md change. Reconcile first")
            with tempfile.NamedTemporaryFile(dir=root, delete=False) as out:
                tmp = Path(out.name)
                out.write(updated.encode())
                out.flush()
                os.fsync(out.fileno())
            if path.exists():
                tmp.chmod(path.stat().st_mode & 0o777)
            os.replace(tmp, path)
        finally:
            if tmp:
                tmp.unlink(missing_ok=True)
            lock.unlink(missing_ok=True)
    return updated


class MissingInput(ValueError):
    pass


def snapshot(root, data):
    paths = set()
    for entry in data["inputs"]:
        rel = Path(entry)
        require(not rel.is_absolute() and rel.parts and ".." not in rel.parts and ".git" not in rel.parts,
                "Inputs must be scoped project paths")
        item = root / rel
        require(item.resolve() == item, f"Linked input: {entry}")
        if not item.exists():
            raise MissingInput(entry)
        paths.add(item)
        if item.is_dir():
            for current, folders, files in os.walk(item, onerror=raise_walk_error):
                folders[:] = [d for d in folders if d not in (".git", "__pycache__")]
                for name in folders + files:
                    paths.add(Path(current) / name)
    rows = []
    for path in sorted(paths):
        label = path.relative_to(root).as_posix()
        require(label not in ("WORK.md", ".sakura-work.lock") and not path.is_symlink(),
                f"Invalid input: {label}")
        if path.is_dir():
            rows.append([label, "dir"])
            continue
        require(path.is_file(), f"Unsupported input: {label}")
        h = hashlib.sha256()
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                h.update(chunk)
        rows.append([label, path.stat().st_mode & 0o111, h.hexdigest()])
    require(rows, "No inputs")
    return digest([data["id"], data["goal"], data["criteria"], data["independent"], data["inputs"], rows])


def raise_walk_error(error):
    raise error


def fields(row, *names):
    return all(isinstance(row.get(n), str) and row[n].strip() for n in names)


def valid_receipt(row, kind, key):
    if not key or row.get("snapshot") != key or row.get("result") != "pass":
        return False
    if not fields(row, "time", "environment", "expected"):
        return False
    if kind == "check":
        return fields(row, "command") and type(row.get("exit")) is int and row["exit"] == 0
    return kind == "observe" and fields(row, "actual", "proof")


def approval_digest(data):
    return digest([data["receipts"], data.get("review"), data["issues"]])


def status(root, data):
    missing_input = None
    try:
        key = snapshot(root, data)
    except MissingInput as error:
        key, missing_input = None, str(error)
    claims = data["receipts"]
    require("observe" in data["criteria"].values(), "Missing behavioral criteria")
    missing = sorted(name for name, kind in data["criteria"].items()
                     if not valid_receipt(claims.get(name, {}), kind, key))
    issues = [k for k, v in data["issues"].items() if not v.get("resolved")]
    paused = [k for k in issues if data["issues"][k]["streak"] >= 2]
    review = data.get("review") or {}
    reviewed = (review.get("snapshot") == key and review.get("decision") == "pass"
                and fields(review, "by", "proof", "time"))
    accepted = data.get("accepted") or {}
    changed = bool(accepted) and (accepted.get("evidence") != approval_digest(data)
                                  or not fields(accepted, "time", "snapshot"))
    action = data["next"]
    if not data["confirmed"]:
        state = "pending_decision"
    elif missing_input:
        state = "inputs_required"
        action = f"Restore {missing_input} or explicitly replace the input set"
    elif paused:
        state = "diagnosis_required"
    elif issues:
        state = "repair"
    elif missing or changed:
        state = "reopened" if accepted else "verification_required"
        if changed:
            action = "Recheck changed or incomplete evidence and obtain fresh review"
    elif (data["independent"] or data.get("needs_review")) and not reviewed:
        state = "review_required"
    elif accepted.get("snapshot") == key:
        state = "accepted"
    else:
        state = "ready_to_close"
    if action == "Complete" and state != "accepted":
        action = "Recheck affected inputs and evidence"
    return dict(id=data["id"], goal=data["goal"], state=state, snapshot=key, missing=missing,
                evidence_changed=changed, open_issues=issues, paused=paused, next=action,
                failed_attempts={k: data["issues"][k]["streak"] for k in issues})


def fresh(args, old):
    history = []
    if old:
        require(old.get("accepted"), "Finish the active outcome before replacing it")
        history = old["history"] + [dict(id=old["id"], **old["accepted"])]
    require(args.id not in [item["id"] for item in history], "Use a new outcome ID")
    checks = args.check or []
    behavior = args.behavior
    require(len(set(checks + behavior)) == len(checks + behavior), "Duplicate criterion")
    return dict(schema=1, id=args.id, goal=args.goal, next=args.next, history=history,
                confirmed=not args.pending, independent=args.independent or args.mode == "full",
                inputs=sorted(set(args.input)), issues={}, receipts={},
                criteria={name: "check" if name in checks else "observe" for name in checks + behavior})


def invalidate(data, name=None):
    if name:
        data["receipts"].pop(name, None)
    data.pop("accepted", None)
    data.pop("review", None)


def capture(root, data, args, key):
    require(data["criteria"].get(args.id) == args.action, "Wrong check ID or check type")
    record = dict(snapshot=key, environment=args.environment)
    if args.action == "check":
        cmd = args.command
        require(cmd and cmd[0] != "--", "Pass an explicit command after --")
        require(not re.search(r"(?i)(token|passwd|password|api[_-]?key|authorization|secret)[= :]|://[^ /]+@", shlex.join(cmd)),
                "Do not pass sensitive arguments")
        record.update(command=shlex.join(cmd), expected="exit 0")
        try:
            result = subprocess.run(cmd, cwd=root, stdout=sys.stderr)
            record.update(exit=result.returncode, result="pass" if result.returncode == 0 else "fail")
        except OSError as error:
            record.update(exit=None, result="unavailable", reason=type(error).__name__)
    else:
        record.update(result=args.result, expected=args.expect, actual=args.actual, proof=args.proof)
    if snapshot(root, data) != key:
        record["result"] = "inputs_changed"
    record["time"] = now()
    invalidate(data)
    data["receipts"][args.id] = record
    return {"pass": 0, "unavailable": 2}.get(record["result"], 1)


def repair(data, args, key):
    issues = data["issues"]
    if args.action == "issue":
        require(args.id not in issues and args.via in data["criteria"], "Issue exists or check unknown")
        issues[args.id] = dict(via=args.via, repro=args.repro, streak=0, attempts=[], diagnoses=[])
        invalidate(data, args.via)
        return
    item = issues.get(args.id)
    require(item and not item.get("resolved"), "Unknown or resolved issue")
    if args.action == "failed":
        require(item["streak"] < 2, "New diagnosis required before another repair")
        require(not any(a["evidence"] == args.evidence for a in item["attempts"]), "New evidence required")
        item["attempts"].append(dict(tried=args.tried, evidence=args.evidence, time=now()))
        item["streak"] += 1
        invalidate(data, item["via"])
    elif args.action == "diagnose":
        require(args.evidence not in item["diagnoses"] + [a["evidence"] for a in item["attempts"]],
                "Provide distinct diagnostic evidence")
        item["diagnoses"].append(args.evidence)
        if item["streak"] >= 2:
            item["streak"] = 0
        invalidate(data, item["via"])
    else:
        receipt = data["receipts"].get(item["via"], {})
        require(item["streak"] < 2 and valid_receipt(receipt, data["criteria"][item["via"]], key),
                "Current passing reproduction and any required diagnosis needed")
        item["resolved"] = dict(snapshot=key, time=now())
        invalidate(data)


def execute(root, args):
    original, data = load_work(root)
    if args.action == "status":
        print(encode(status(root, data) if data else {"state": "unmanaged"}))
        return 0
    if args.action == "start":
        if data:
            require(status(root, data)["state"] == "accepted", "Prior outcome has unresolved changes")
        data = fresh(args, data)
        snapshot(root, data)
    require(data, "No managed work entry")
    if args.action == "inputs":
        data["inputs"] = sorted(set(args.input))
        snapshot(root, data)
        data["receipts"] = {}
        invalidate(data)
        data["next"] = "Verify the revised input set"
    view = status(root, data)
    key = view["snapshot"]
    code = 0
    if args.action in ("start", "inputs"):
        pass
    elif args.action == "confirm":
        require(not data["confirmed"], "Already confirmed")
        data["confirmed"] = True
    elif args.action == "next":
        data["next"] = args.text
    else:
        require(data["confirmed"], "Scope decision still pending")
        require(key, "Missing input. Restore it or use inputs to re-declare the complete set")
        if view["evidence_changed"]:
            require(args.action in ("check", "observe"), "Recheck damaged evidence first")
            data["receipts"] = {}
            invalidate(data)
        if args.action in ("check", "observe"):
            if args.action == "check" and args.command and data["criteria"].get(args.id) == "check":
                invalidate(data, args.id)
                original = write_work(root, original, data)
            code = capture(root, data, args, key)
        elif args.action in ("issue", "failed", "diagnose", "resolve"):
            repair(data, args, key)
        elif args.action == "review":
            require(not view["missing"] and not view["open_issues"], "Verification incomplete")
            require(args.snapshot == key, "Reviewed snapshot has changed")
            require(args.by.lower() not in {"self", "implementer", "me", "本人", "自己"}, "Independent reviewer needed")
            invalidate(data)
            data["needs_review"] = True
            data["review"] = dict(by=args.by, snapshot=key, decision=args.decision, proof=args.proof, time=now())
            if args.decision != "pass":
                code = 1
        elif args.action == "close":
            require(view["state"] == "ready_to_close", "Cannot close: " + view["state"])
            data["accepted"] = dict(snapshot=key, time=now(), evidence=approval_digest(data))
            data["next"] = "Complete"
    updated = status(root, data)
    if args.action in ("review", "close"):
        require(key == updated["snapshot"], "Source changed during sign-off")
    write_work(root, original, data)
    print(encode(updated))
    return code


def cli():
    parser = argparse.ArgumentParser(description="Record scoped Sakura Dev acceptance in WORK.md.")
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("status")
    start = subs.add_parser("start")
    start.add_argument("id")
    for flag in ("goal", "next"):
        start.add_argument("--" + flag, required=True)
    start.add_argument("--mode", choices=("lite", "full"), default="lite")
    for flag in ("independent", "pending"):
        start.add_argument("--" + flag, action="store_true")
    for flag in ("input", "check", "behavior"):
        start.add_argument("--" + flag, action="append", required=flag != "check")
    subs.add_parser("inputs").add_argument("--input", action="append", required=True)
    subs.add_parser("confirm")
    subs.add_parser("next").add_argument("text")
    for kind, flags in (("check", ["environment"]), ("observe", ["environment", "expect", "actual", "proof"]),
                        ("issue", ["via", "repro"]), ("failed", ["tried", "evidence"]),
                        ("diagnose", ["evidence"]), ("resolve", []), ("review", ["by", "snapshot", "proof"])):
        sub = subs.add_parser(kind)
        if kind != "review":
            sub.add_argument("id")
        for label in flags:
            sub.add_argument("--" + label, required=True)
        if kind == "observe":
            sub.add_argument("--result", choices=("pass", "fail", "blocked"), required=True)
        if kind == "review":
            sub.add_argument("--decision", choices=("pass", "changes", "blocked"), required=True)
    subs.add_parser("close")
    argv = sys.argv[1:]
    command = []
    if argv[:1] == ["check"] and "--" in argv:
        at = argv.index("--")
        command, argv = argv[at + 1:], argv[:at]
    args = parser.parse_args(argv)
    for value in vars(args).values():
        for token in value if isinstance(value, list) else [value]:
            if isinstance(token, str):
                require(token.strip() and "\n" not in token, "Fields must be nonempty single lines")
    args.command = command
    return execute(Path.cwd().resolve(), args)


if __name__ == "__main__":
    try:
        sys.exit(cli())
    except (ValueError, KeyError, TypeError, OSError, AttributeError, IndexError) as error:
        print(f"Gate stopped: {error}", file=sys.stderr)
        sys.exit(2)
