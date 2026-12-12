# 从 `0.100.12` 迁移到 `0.200.00` 操作指南

本压缩包已完整保留原版 `LICENSE`、完整 `CHANGELOG.md` 历史记录以及 `.github/ISSUE_TEMPLATE/`，且主入口保留为 `skills/sakura-dev/`（无破坏性改名）。

## 1. 在本地仓库切新分支

```bash
cd using-sakura-dev
git status
git checkout -b refactor/v0.200.00
```

## 2. 清理旧目录并解压覆盖

清理旧版 `skills/`（12 个旧 Skill）和 `templates/.sakura/` 等目录（保留 `.git`）：

```bash
rm -rf skills templates knowledge docs scripts examples .codex-plugin adapters .github
```

然后将 `using-sakura-dev-v0.200.00.zip` 解压覆盖到仓库根目录。

## 3. 运行内置校验、脱敏构建与正/负面自测

```bash
sh scripts/verify-public-release.sh .
sh scripts/test-release-scripts.sh .
```

确认输出 `PASS` 及 `ALL 7 POSITIVE & NEGATIVE TESTS PASSED!`。

## 4. 提交、合并并打 Release Tag

```bash
git add -A
git commit -m "refactor: v0.200.00 layered 7-skill workflow with git state and references"
git push -u origin refactor/v0.200.00
```

合入 `main` 后打上对应 Tag：

```bash
git checkout main
git merge --no-ff refactor/v0.200.00
git tag -a v0.200.00 -m "Release v0.200.00"
git push origin main --tags
```
