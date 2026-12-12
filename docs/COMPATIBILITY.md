# Compatibility Matrix (`0.200.00`)

| 宿主环境 | 支持状态 | 接入方式 |
| :--- | :--- | :--- |
| **ChatGPT 桌面应用（Codex）** | 原生插件支持 | 通过插件目录或 `examples/marketplace.json` 安装，更新后开新对话 |
| **Codex CLI** | 原生插件支持 | 通过 `/plugins` 或 marketplace 安装，更新后开新会话 |
| **Codex IDE 扩展** | 暂不支持插件机制 | 可手动复制 `templates/lite/AGENTS.md` 与 `WORK.md` 使用规则 |
| **DeepSeek Harness (DSH)** | 规则级兼容 | 复制 `templates/lite/` 模板并参考 `skills/sakura-build/references/dsh-cordis-plugin.md` |
| **Gemini CLI / 其他本地 Agent** | 规则级兼容 | 将 `AGENTS.md` 与 `WORK.md` 放入项目根目录即可跨工具复用 |

## 版本策略
- 对外展示版本采用固定宽度十进制（如 `0.200.00`），Tag 为 `v0.200.00`。
- `.codex-plugin/plugin.json` 采用带时间戳的兼容 SemVer（如 `0.200.00+codex.20261209112500`）。
- 建议生产使用固定到 GitHub Release Tag，普通 PR 不递增版本号。
