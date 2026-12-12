# Sakura Dev Development Report (`0.200.00`)

## 1. 重构背景与核心目标
在 `0.100.12` 中，Sakura Dev 建立了完善的 12-Skill 治理体系与严格的公开脱敏流水线，但在个人工具、插件与快速原型场景下存在上下文过重、8 个 `.sakura/` 台账同步开销大、以及模糊需求默认盲推导致返工的问题。

`0.200.00` 在保留全部核心工程护栏的前提下，完成**热/冷分层重构**：
- **性能**：将 12 个平铺 Skill 收敛为 4 个热路径 + 3 个冷路径按需 Skill，领域规范下沉至 `skills/*/references/*.md`，大幅降低日常上下文占用。
- **速度**：模糊需求前置 3–5 题选择题闸门（`sakura-scope`），编码与基础验证合入同一回合（`sakura-build`），用本地 Git 替代手工台账。
- **质量**：保留证据驱动验收、回归即重开、两次失败熔断换上下文、独立只读审查（反自我审批）与 Clean-room 红线，并将踩坑反例沉淀为 `AGENTS.md` / `references/` 闭环。

## 2. 仓库目录职责
- `.codex-plugin/plugin.json`：Codex 插件清单，自动扫描 `skills/`。
- `knowledge/OPERATING_MODEL.md`：精简版全局运行契约。
- `skills/`：7 个核心 Skill 及渐进式 `references/*.md`。
- `templates/lite/` 与 `templates/full/`：双轨项目起步模板。
- `adapters/`：Codex、DSH、Gemini CLI 多宿主接入说明。
- `scripts/`：声明式公开脱敏构建（`build-public-release.sh`）与自动校验（`verify-public-release.sh`）。

## 3. 预发布验证状态
- `sh scripts/verify-public-release.sh .`：验证版本一致、必需文件、动态 Skill frontmatter、白名单边界与敏感词扫描。
- `sh scripts/build-public-release.sh . <output_dir>`：验证可重复构造干净公开树并自动通过校验。
