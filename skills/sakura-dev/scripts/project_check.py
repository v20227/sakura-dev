import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

STAGES = ("dev", "scope", "build", "fix", "audit", "delegate", "release")
SKILL_IDS = tuple("sakura-" + stage for stage in STAGES)


def read(base, rel):
    path = base / rel
    if not path.resolve().is_relative_to(base):
        raise ValueError(f"File outside project: {rel}")
    if not path.exists():
        return ""
    if not path.is_file() or path.stat().st_size > 4_000_000:
        raise ValueError(f"Cannot check file: {rel}")
    return path.read_text(encoding="utf-8-sig")


def read_rel(base, rel):
    """read() that returns (text, error) instead of raising."""
    try:
        return read(base, rel), ""
    except (OSError, ValueError) as exc:
        return "", str(exc)


def strip_jsonc(text):
    """Remove // and /* */ comments and trailing commas (string-aware)."""
    out = []
    i = 0
    in_string = False
    while i < len(text):
        ch = text[i]
        if in_string:
            out.append(ch)
            if ch == "\\" and i + 1 < len(text):
                out.append(text[i + 1])
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
        elif ch == "/" and text[i + 1:i + 2] == "/":
            while i < len(text) and text[i] != "\n":
                i += 1
        elif ch == "/" and text[i + 1:i + 2] == "*":
            i += 2
            while i + 1 < len(text) and text[i:i + 2] != "*/":
                i += 1
            i += 2
        else:
            out.append(ch)
            i += 1
    cleaned = "".join(out)
    return re.sub(r",(\s*[}\]])", r"\1", cleaned)


def parse_jsonc(text):
    try:
        return json.loads(text)
    except ValueError:
        return json.loads(strip_jsonc(text))


def parse_frontmatter(text):
    """Minimal SKILL.md frontmatter scan: name / description / autoinvoke."""
    info = {}
    match = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.S)
    if not match:
        return info
    for line in match.group(1).splitlines():
        stripped = line.strip().strip('"').strip("'")
        if stripped.startswith("description:"):
            info["description"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
        elif stripped.startswith("opencode/autoinvoke:"):
            info["autoinvoke"] = stripped.split(":", 1)[1].strip().lower()
    return info


def git(root, *args, optional=False):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    proc = subprocess.run(
        ["git", "--no-pager", "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", *args],
        cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
    )
    if proc.returncode:
        if optional:
            return ""
        raise ValueError(proc.stderr.decode(errors="replace").strip() or f"git {args[0]} failed")
    return proc.stdout.decode(errors="surrogateescape").rstrip("\n")


def changes(root, rev, base, findings, show_paths):
    def names(*args):
        paths = git(root, *args).split("\0")
        return set(filter(None, paths))

    diff = ("diff", "--name-only", "--no-renames", "--no-ext-diff", "--no-textconv", "-z")
    groups = {
        "staged": names(*diff, "--cached", "--"),
        "unstaged": names(*diff, "--"),
        "untracked": names("ls-files", "--others", "--exclude-standard", "-z"),
    }
    sha = ""
    if base:
        if not rev:
            raise ValueError("Cannot compare a baseline before the first commit")
        sha = git(root, "rev-parse", "--verify", "--end-of-options", base + "^{commit}")
        common = git(root, "merge-base", sha, rev)
        if common != sha:
            raise ValueError("Baseline is not an ancestor of HEAD. Choose the intended common ancestor.")
        groups["committed"] = names(*diff, sha, rev, "--")
    unique = set().union(*groups.values())
    if not base and rev:
        findings.append("未提供验收基线，已提交的差异尚未核对。")
    result = {key: len(files) for key, files in groups.items()}
    result.update(unique_paths=len(unique), baseline=sha[:12] if base else None)
    if groups["staged"]:
        findings.append("有已暂存的改动。普通 git diff 不覆盖暂存内容，请单独核对。")
    if groups["untracked"]:
        findings.append("有未跟踪文件。逐项确认归属，普通 git diff 不覆盖它们。")
    if show_paths:
        result["paths"] = {key: sorted(files) for key, files in groups.items()}
    return result


def inspect_work(root, work, rev, findings, work_exists=True):
    legacy = [str(p) for p in (Path(".sakura/CURRENT_WORKSTREAM.md"), Path(".sakura/STATE.md")) if (root / p).is_file()]
    if not work:
        if legacy:
            findings.append("存在旧工作记录。续做时先核对原记录，避免建立第二份进度表。")
        return {"work": "empty" if work_exists else "absent", "legacy": legacy}
    if legacy:
        findings.append("工作单与旧进度文件并存（" + "、".join(legacy) + "）。确认哪份是当前记录，避免双台账。")
    if "<!-- sakura:gate-v1 -->" in work:
        from gate import load_work, status
        data = load_work(root)[1]
        if data is None:
            raise ValueError("Incomplete managed work entry")
        view = status(root, data)
        if view["state"] != "accepted":
            findings.append("当前进度为 " + view["state"] + "，请核对下一步。")
        return {"managed": view}
    lines = work.splitlines()
    checked = re.findall(r"^\s*[-*] +\[[xX]\]\s*里程碑\s*(\d+)\b", work, re.M)
    result = {"lines": len(lines), "characters": len(work), "max_line_chars": max(map(len, lines), default=0),
              "completed_entries": len(checked), "legacy": legacy}
    if not rev:
        return result
    if re.search(r"^.*(?:基线提交|当前分支).*尚无提交", work, re.M):
        findings.append("当前已有 Git 提交，工作单仍写着尚无提交。")
    subject = git(root, "log", "-1", "--format=%s", rev, "--")
    match = re.search(r"\bm(\d+)\b", subject, re.I)
    if match:
        milestone = match.group(1)
        result["head_hint"] = "M" + milestone
        pointer = next((line for line in lines if "当前活动里程碑" in line), "")
        mentions = re.findall(r"(?:里程碑\s*|\bM)(\d+)\b", pointer, re.I)
        result["pointer_hints"] = ["M" + number for number in mentions]
        if mentions and milestone not in mentions:
            findings.append(f"最新提交标题包含 M{milestone}，工作单指针提到 " +
                            "、".join(result["pointer_hints"]) + "。核对差异后再续做。")
    if not git(root, "ls-files", "--", "WORK.md"):
        findings.append("工作单未跟踪，无法从 Git 核对记录版本。")
        return result
    if not git(root, "ls-tree", "--name-only", rev, "--", "WORK.md"):
        findings.append("当前提交尚未包含工作单。")
        return result
    last = git(root, "log", "-1", "--format=%H", rev, "--", "WORK.md")
    if last:
        result["work_last_commit"] = last[:12]
        result["commits_since_work"] = int(git(root, "rev-list", "--count", last + ".." + rev))
    if git(root, "diff", "--name-only", "--no-ext-diff", "--", "WORK.md") or \
            git(root, "diff", "--cached", "--name-only", "--no-ext-diff", "--", "WORK.md"):
        findings.append("工作单有未提交修改。最近校验记录以已提交版本为准，工作区改动单独核对。")
    recent = False
    origins = {}
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            recent = "最近一次真实校验记录" in line
        label = re.match(r"^\s*[-*]\s*\**(命令|结果)\**\s*[：:]", line)
        if recent and label:
            blame = git(root, "blame", "--no-textconv", "--line-porcelain", "-L", f"{number},{number}", "--", "WORK.md")
            commit = blame.split()[0]
            key = "command" if label[1] == "命令" else "result"
            origins[key] = commit[:12] if commit.strip("0") else "uncommitted"
    result["line_origins"] = origins
    if "uncommitted" in origins.values():
        labels = {"command": "命令", "result": "结果"}
        raw = "、".join(labels.get(name, name) for name, origin in origins.items() if origin == "uncommitted")
        findings.append(f"最近校验记录的{raw}行尚未提交，不能作为已入库的验证证据。")
    if len(set(origins.values())) > 1:
        findings.append("最近校验的命令行和结果行最后修改于不同版本。应核对同次验证的原始记录。")
    return result


def global_config_dir():
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg).expanduser() / "opencode"
    return Path.home() / ".config" / "opencode"


def config_skill_entries(root, findings):
    """`skills` array entries from opencode.json(c) files, in discovery order."""
    entries = []
    remote = 0
    for rel in ("opencode.json", "opencode.jsonc",
                ".opencode/opencode.json", ".opencode/opencode.jsonc"):
        text, error = read_rel(root, rel)
        if error:
            findings.append(f"OpenCode 配置无法读取（{rel}）：{error}")
            continue
        if not text.strip():
            continue
        try:
            obj = parse_jsonc(text)
        except ValueError as exc:
            findings.append(f"OpenCode 配置无法解析（{rel}）：{exc}")
            continue
        if not isinstance(obj, dict) or "skills" not in obj:
            continue
        values = obj.get("skills")
        if not isinstance(values, list):
            findings.append(f"OpenCode 配置的 skills 字段不是数组（{rel}）。")
            continue
        for value in values:
            if not isinstance(value, str) or not value.strip():
                continue
            if value.startswith(("http://", "https://")):
                remote += 1
            else:
                entries.append(value)
    return entries, remote


def skill_sources(root, findings):
    """OpenCode skill sources, lowest precedence first.

    Each entry: (label, resolved source dir, boundary dir, runtime tag).
    Boundary is the directory relative references inside skills may not
    escape: the target root for sources inside it, otherwise the source
    dir's parent (e.g. ~/.config/opencode for the global skills source).
    """
    home = Path.home()
    cfg = global_config_dir()
    raw = [
        ("compat-global: ~/.claude/skills", home / ".claude" / "skills", home / ".claude", "opencode"),
        ("compat-global: ~/.agents/skills", home / ".agents" / "skills", home / ".agents", "opencode"),
        ("global: ~/.config/opencode/skills", cfg / "skills", cfg, "opencode"),
        ("compat-project: .claude/skills", root / ".claude" / "skills", root, "opencode"),
        ("compat-project: .agents/skills", root / ".agents" / "skills", root, "opencode"),
        ("project: .opencode/skills", root / ".opencode" / "skills", root, "opencode"),
        ("repo: skills/", root / "skills", root, "codex-layout"),
    ]
    entries, remote = config_skill_entries(root, findings)
    for entry in entries:
        path = Path(entry).expanduser()
        if not path.is_absolute():
            path = root / path
        boundary = root if path.resolve().is_relative_to(root) else path.parent
        raw.append((f"config: {entry}", path, boundary, "opencode"))
    sources = []
    seen = set()
    for label, folder, boundary, runtime in raw:
        if not folder.is_dir():
            continue
        resolved = folder.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        sources.append({"label": label, "dir": resolved,
                        "boundary": boundary.resolve(), "runtime": runtime})
    missing_dirs = []
    for entry in entries:
        path = Path(entry).expanduser()
        if not path.is_absolute():
            path = root / path
        if not path.is_dir():
            missing_dirs.append(entry)
            findings.append(f"OpenCode 配置引用的技能源目录不存在：{entry}")
    return sources, remote, missing_dirs


def skill_candidates(folder):
    """stage -> (skill file, form) for sakura-* skills present in a source."""
    found = {}
    for stage in STAGES:
        skill_id = "sakura-" + stage
        nested = folder / skill_id / "SKILL.md"
        flat = folder / (skill_id + ".md")
        if nested.is_file():
            found[skill_id] = (nested, "dir")
        elif flat.is_file():
            found[skill_id] = (flat, "flat")
    return found


def check_skill_refs(skill_path, boundary, references, broken):
    rel = skill_path.resolve().relative_to(boundary)
    text, error = read_rel(boundary, rel)
    if error:
        broken.add(str(rel))
        return ""
    skill_dir = skill_path.parent
    refs = re.findall(r"`((?:references/|\.\./\.\./)[a-zA-Z0-9_./-]+\.md)`", text)
    refs.extend(re.findall(r"\]\(((?:scripts/|references/|\.\./\.\./)[a-zA-Z0-9_./-]+\.(?:py|md))\)", text))
    for ref in set(refs):
        target = (skill_dir / ref).resolve()
        try:
            target_rel = target.relative_to(boundary)
        except ValueError:
            broken.add(ref)
            references.add(ref)
            continue
        references.add(str(target_rel))
        ref_text, ref_error = read_rel(boundary, target_rel)
        if ref_error or not ref_text.strip():
            broken.add(str(target_rel))
    return text


def inspect_package(root, findings):
    codex_version = None
    codex_present = (root / ".codex-plugin" / "plugin.json").is_file()
    if codex_present:
        text, error = read_rel(root, Path(".codex-plugin/plugin.json"))
        if error:
            findings.append(f"插件清单无法读取：{error}")
        elif text.strip():
            try:
                obj = json.loads(text)
            except ValueError as exc:
                findings.append(f"插件清单无法解析：{exc}")
            else:
                if isinstance(obj, dict) and obj.get("name") == "sakura-dev":
                    codex_version = str(obj.get("version", "")).split("+")[0]
                elif isinstance(obj, dict):
                    codex_present = False
                else:
                    findings.append("插件清单不是 JSON 对象。")
    if codex_version is not None and not codex_version.startswith(("0.200.", "0.300.")):
        return {"version": codex_version, "profile": "unrecognized", "runtime": ["codex"]}

    sources, remote_sources, missing_dirs = skill_sources(root, findings)
    effective = {}
    sources_with_sakura = []
    for source in sources:
        found = skill_candidates(source["dir"])
        if found:
            sources_with_sakura.append(source["label"])
        for skill_id, (path, form) in found.items():
            effective[skill_id] = {"path": path, "form": form, "source": source}
    if not effective and codex_version is None:
        if codex_present:
            return {"version": None, "profile": "codex-unreadable", "runtime": ["codex"],
                    "sources": sources_with_sakura, "missing_sources": missing_dirs,
                    "remote_skill_sources": remote_sources, "remote_tag_checked": False}
        return None

    missing = [stage for stage in STAGES if "sakura-" + stage not in effective]
    references = set()
    broken = set()
    for skill_id, info in sorted(effective.items()):
        source = info["source"]
        text = check_skill_refs(info["path"], source["boundary"], references, broken)
        if not text:
            continue
        meta = parse_frontmatter(text)
        if not meta.get("description"):
            findings.append(f"{skill_id} 缺少 frontmatter description，OpenCode 不会向模型公布该技能。")
        if meta.get("autoinvoke") == "false":
            findings.append(f"{skill_id} 设置了 opencode/autoinvoke: false，模型技能列表中不可见（仍可按 ID 显式加载）。")
    if missing:
        findings.append("sakura-dev 技能不全（缺失见 missing）。已安装的全局技能与项目内覆盖合并后仍应齐全。")
    if broken:
        findings.append("技能明确引用的相对文件缺失或越界（见 broken）。OpenCode 按技能目录解析相对路径。")

    if codex_version is not None and codex_version.startswith("0.300."):
        heading = re.search(r"^# Sakura Dev (\S+)\s*$", read_rel(root, "README.md")[0], re.M)
        if not heading or heading[1] != codex_version:
            findings.append("README 当前版本字段缺失或与本地插件不符。")
        market_text = read_rel(root, "examples/marketplace.json")[0]
        try:
            entries = json.loads(market_text)["plugins"]
            sources = [obj["source"] for obj in entries if obj["name"] == "sakura-dev"]
            if sources != [{"source": "local", "path": "./plugins/sakura-dev"}]:
                findings.append("安装示例的来源与本地插件目录不一致。")
        except (ValueError, TypeError, KeyError):
            findings.append("本地安装示例缺失或不可读。")
        absent = [s for s in SKILL_IDS if not (root / "skills" / s / "SKILL.md").is_file()]
        if absent:
            findings.append("当前插件本身缺少入口 " + "、".join(absent))
    elif codex_version is not None:
        heading = re.search(r"当前版本\s*[：:]\s*[*` ]*([\d.]+)", read_rel(root, "README.md")[0])
        if not heading or heading[1] != codex_version:
            findings.append("README 当前版本字段缺失或与本地插件不符。")
        market_text = read_rel(root, "examples/marketplace.json")[0]
        refs = None
        if market_text.strip():
            try:
                market = json.loads(market_text)
            except ValueError as exc:
                findings.append(f"安装示例无法解析：{exc}")
            else:
                plugins = market.get("plugins", []) if isinstance(market, dict) else []
                refs = []
                for entry in plugins if isinstance(plugins, list) else []:
                    if isinstance(entry, dict) and entry.get("name") == "sakura-dev":
                        source = entry.get("source")
                        refs.append(source.get("ref") if isinstance(source, dict) else None)
        if refs is not None and refs != ["v" + codex_version]:
            findings.append("安装示例里的版本标记与插件版本不一致。")

    runtimes = set()
    if codex_version is not None:
        runtimes.add("codex")
    for info in effective.values():
        tag = info["source"]["runtime"]
        if tag == "opencode":
            runtimes.add("opencode")
        else:
            runtimes.add("codex")
    profile = "codex+opencode" if runtimes == {"codex", "opencode"} else \
        ("codex" if "codex" in runtimes else "opencode")
    return {"version": codex_version, "profile": profile, "runtime": sorted(runtimes),
            "sources": sources_with_sakura,
            "effective": {skill_id: info["source"]["label"] for skill_id, info in sorted(effective.items())},
            "missing": missing, "references": len(references), "broken": sorted(broken),
            "missing_sources": missing_dirs, "remote_skill_sources": remote_sources,
            "remote_tag_checked": False}


def inspect(root, base=None, show_paths=False, packages=False):
    root = Path(root).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Expected a project directory")
    findings = []
    summary = {"project": root.name}
    rev = ""
    if (root / ".git").exists():
        top = Path(git(root, "rev-parse", "--show-toplevel")).resolve()
        if top != root:
            raise ValueError(f"Run at the repository root: {top}")
        rev = git(root, "rev-parse", "--verify", "HEAD", optional=True)
        summary["head"] = rev[:12] or "unborn"
        summary["changes"] = changes(root, rev, base, findings, show_paths)
    else:
        top = git(root, "rev-parse", "--show-toplevel", optional=True) if shutil.which("git") else ""
        if top:
            raise ValueError(f"Run at the repository root: {Path(top).resolve()}")
        if base:
            raise ValueError("Baseline requires a Git repository root")
        summary["head"] = None
        findings.append("未在指定目录发现 Git 根标识。按本地记录核对，不推断版本。")
    work_text, work_error = read_rel(root, "WORK.md")
    if work_error:
        findings.append(f"工作单无法读取：{work_error}")
        summary["ledger"] = {"work": "unreadable", "error": work_error}
    else:
        summary["ledger"] = inspect_work(root, work_text, rev, findings, (root / "WORK.md").is_file())
    if packages:
        summary["package"] = inspect_package(root, findings)
    if summary["head"] is not None and rev != git(root, "rev-parse", "--verify", "HEAD", optional=True):
        raise ValueError("HEAD changed during inspection. Run again.")
    summary.update(findings=findings, behavior_checked=False)
    return summary


def display(report):
    head = report["head"]
    revision = "无 Git 基线" if head is None else ("还没有提交" if head == "unborn" else head)
    print(f"{report['project']}  ·  {revision}")
    if "changes" in report:
        states = report["changes"]
        scope = f"从 {states['baseline']} 到 HEAD 有 {states['committed']} 个变更路径" if states["baseline"] else "未指定基线，未比较已提交的改动"
        print(scope)
        print(f"已暂存 {states['staged']}，未暂存 {states['unstaged']}，未跟踪 {states['untracked']}，合计去重 {states['unique_paths']} 个路径")
        for group, paths in states.get("paths", {}).items():
            for name in paths:
                print(f"  {group}  {json.dumps(name, ensure_ascii=False)}")
    ledger = report["ledger"]
    if "managed" in ledger:
        print(json.dumps(ledger["managed"], ensure_ascii=False))
    elif "lines" in ledger:
        print(f"工作单共 {ledger['lines']} 行，{ledger['characters']} 个字符，最长一行 {ledger['max_line_chars']} 个字符")
        origins = ledger.get("line_origins", {})
        if origins:
            print("最近校验的记录行最后改动   命令 " + origins.get("command", "未知") + "   结果 " + origins.get("result", "未知"))
        if ledger.get("legacy"):
            print("旧进度文件  " + "、".join(ledger["legacy"]))
    elif ledger.get("work") == "empty":
        print("WORK.md 为空文件")
    elif ledger.get("work") == "unreadable":
        print("WORK.md 无法读取  " + ledger.get("error", ""))
    elif ledger.get("legacy"):
        print("旧进度文件  " + "、".join(ledger["legacy"]))
    else:
        print("未找到 WORK.md")
    package = report.get("package")
    if package:
        if "error" in package:
            print("包检查未完成  " + package["error"])
        else:
            version = package.get("version")
            title = "Sakura Dev " + version if version else "Sakura Dev（无版本清单）"
            runtime = package.get("runtime") or []
            print(title + ("，运行时 " + "、".join(runtime) if runtime else "") + "，未联网核实标签")
            if package.get("sources"):
                print("技能来源  " + "、".join(package["sources"]))
            if "references" in package:
                print(f"已识别 {package['references']} 个明确引用的相对文件路径")
                if package["missing"]:
                    print("missing   " + "、".join(package["missing"]))
                if package["broken"]:
                    print("broken    " + "、".join(package["broken"]))
            elif package.get("profile") == "unrecognized":
                print("此版本没有适用的包检查规则。")
            if package.get("remote_skill_sources"):
                print(f"远程技能源 {package['remote_skill_sources']} 个，未联网核对")
    for issue in report["findings"]:
        print("· " + issue)
    print("本次仅检查本地记录和文件，未验证产品功能。")


def main(packages=False):
    parser = argparse.ArgumentParser(description="Inspect a Sakura project (Codex or OpenCode layout) without running project commands.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--base", help="Also review committed differences since this ancestor")
    parser.add_argument("--paths", action="store_true", help="Include relative file paths, grouped by Git state")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()
    try:
        data = inspect(args.root, args.base, args.paths, packages)
    except (OSError, ValueError, subprocess.SubprocessError, KeyError, TypeError, AttributeError) as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        display(data)
    return 1 if data["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
