# Sakura Dev (`using-sakura-dev`)

> 当前版本：**0.200.00**（面向 Codex、DeepSeek Harness (DSH) 与 Gemini CLI 的分层 AI 研发工作流）

`using-sakura-dev` 是一套兼顾**性能（低 Token 消耗）**、**速度（少轮次少返工）**与**质量（实证验收与防死循环）**的 AI 软件开发工作流。

相比 `0.100.x` 全量常驻的 12-Skill / 8-文件治理架构，`0.200.00` 重构为**热/冷分层架构**：日常开发只走极轻热路径，重型审计、子智能体委派、领域知识与发版流水线全部按需加载。

## 核心设计

1. **双轨自动分流（Lite / Full）**
   - **Lite 模式（默认用于个人工具、插件、原型、单模块项目）**：只维护 `AGENTS.md`（50 行内反例铁律）和 `WORK.md`（100 行内动态进度），配合本地 Git 秒级恢复现场。
   - **Full 模式（多模块全栈与正式发布项目）**：按需叠加 `.sakura/ARCHITECTURE.md` 与 `.sakura/RELEASE.md`，启用独立只读审查与发布流水线。
2. **需求清晰直推，模糊先走“选择题闸门”**
   - `sakura-scope` 在你目标清晰时直接切入最小垂直切片；当你想法还不完整时，强制先提 3–5 个选择题，收口成 15 行确认单并经你确认后再写代码，避免 AI 盲猜返工。
3. **本地 Git 作为零 Token 状态引擎**
   - 每次会话以 `git status` + `git log` + `WORK.md` 还原真实进度；每个里程碑验收通过即形成清晰 commit 检查点，回归可精准定位和回退。
4. **GitHub 链接参考 + Clean-room 红线**
   - 允许贴 GitHub 仓库、Issue 或 PR 链接作为只读设计参考，提炼为自有 `references/` 卡片；严禁复制或翻译受限许可源码。
5. **`references/` 渐进式知识迭代**
   - 每个 `SKILL.md` 保持在 40–60 行内，领域规范与踩坑经验全部下沉到 `skills/*/references/*.md`。以后越用越强只需新增或迭代参考卡，主上下文永远轻快。
6. **三大不可妥协质量护栏**
   - **证据驱动验收**：只认真实命令退出码与运行输出，拒绝口头宣称完成。
   - **回归即重开**：后续改动破坏已验收能力时必须取消勾选并修复。
   - **两次失败熔断**：同一错误连续修复 2 次失败立刻停下，用 Git 隔离失败现场并切换全新上下文诊断，修完后将教训沉淀为 `AGENTS.md` 反例。

## 7 个核心 Skill（热路径 4 个 + 冷路径 3 个）

| 分层 | Skill | 核心职责 |
| :--- | :--- | :--- |
| **热路径** | `sakura-dev` | 入口路由：用本地 Git + `WORK.md` 恢复现场，自动分流 Lite / Full 模式 |
| **热路径** | `sakura-scope` | 范围定界：清晰需求直接切片；模糊需求走 3–5 题选择题闸门；支持只读解析 GitHub 参考链接 |
| **热路径** | `sakura-build` | 实施与同回合门禁：按单个里程碑编码并立刻运行硬校验命令，验收后打 Git 检查点 |
| **热路径** | `sakura-fix` | 证据驱动修复：跨会话记录失败次数、2 次失败熔断换上下文，并回写反例至 `AGENTS.md` / `references/` |
| **冷路径** | `sakura-audit` | 独立只读审查：支持 `verify`（验收）、`security`（安全）、`simplify`（精简）三种模式，禁止自我审批 |
| **冷路径** | `sakura-delegate` | 原生子智能体委派：单次指派、写范围互斥隔离、产出入账后即刻清理 |
| **冷路径** | `sakura-release` | 公开脱敏构建与发版：声明式白名单校验、版本号同步检查与 GitHub Release 发布 |

## 安装与多宿主使用

- **Codex（ChatGPT 桌面应用内置 Codex / Codex CLI）**：通过插件市场安装或将 `examples/marketplace.json` 加入自己的 marketplace（指向 Release Tag `v0.200.00`），安装后开启新对话即可。
- **DeepSeek Harness (DSH) / Gemini CLI / 其他本地编码 Agent**：无需专用插件壳，直接参考 [`adapters/README.md`](adapters/README.md) 复制 `templates/lite/AGENTS.md` 与 `WORK.md` 到项目根目录，或按需引用 `skills/` 下的规则即可。

## 仓库校验与公开发布

```bash
# 校验仓库完整性、版本号一致性、Skill frontmatter 与脱敏边界
sh scripts/verify-public-release.sh .

# 生成干净的公开发布目录树并自动执行校验
sh scripts/build-public-release.sh . /tmp/sakura-public-release
```

更多说明见 [`docs/DEVELOPMENT_REPORT.md`](docs/DEVELOPMENT_REPORT.md)、[`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md) 与 [`MIGRATION_GUIDE.md`](MIGRATION_GUIDE.md)。
