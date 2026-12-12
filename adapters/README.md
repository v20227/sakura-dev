# Multi-Host Adapters（多宿主接入指南）

`using-sakura-dev` `0.200.00` 将核心工作流（`skills/`、`templates/`、`scripts/`）与宿主外壳解耦，可在以下环境中直接复用同一套规则：

## 1. Codex（ChatGPT 桌面应用内置 Codex / Codex CLI）
- 仓库根目录已提供 `.codex-plugin/plugin.json`（自动扫描 `./skills/`）。
- 参考 `examples/marketplace.json` 将仓库以 Release Tag（`v0.200.00`）加入 marketplace 安装。
- 安装或更新后，请开启新的对话/CLI 会话生效。

## 2. DeepSeek Harness (DSH)
DSH 的 `dsh-skill-filesystem` 原生支持一级 `<name>/SKILL.md`（kebab-case，不支持递归嵌套）并通过 Chokidar 热监听自动生效，优先级由高到低为：
- 项目级：`<projectRoot>/.dsh/skills/`（Rank `100`） > `<projectRoot>/.agents/skills/`（Rank `200`）
- 用户级：`<dshHome>/skills/`（Rank `400`） > `<agentsHome>/skills/`（Rank `500`）

**推荐接入方式**：
1. 将本仓库 `skills/` 下的 7 个目录复制到 `~/.dsh/skills/`（全局生效，无需重启），或复制到单个项目的 `.dsh/skills/`（项目级覆盖）。
2. 将 `templates/lite/AGENTS.md` 和 `templates/lite/WORK.md` 复制到你的项目根目录。
3. 开发 DSH 插件时，自动遵循 `skills/sakura-build/references/dsh-cordis-plugin.md` 与 DSH 内置 `dsh-doc` / `cordis_inspect` / `plugin_manager.install_bundle` 规范。

## 3. Gemini CLI / Claude Code / 其他本地终端 Agent
- 将 `templates/lite/AGENTS.md` 与 `WORK.md` 放入项目根目录（如需复用 Skill，可同步放到 `.agents/skills/`）。
- 开场直接说：`先读 AGENTS.md、WORK.md 并运行 git status -sb，按 sakura-dev 与 sakura-build 流程只推进当前里程碑。`
