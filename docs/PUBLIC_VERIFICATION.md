# Public Verification Checklist (`0.200.00`)

## 1. 自动化发布树检查
```bash
sh scripts/verify-public-release.sh .
sh scripts/build-public-release.sh . /tmp/sakura-pub-verify
rm -rf /tmp/sakura-pub-verify
```

## 2. 核心冒烟场景
1. **模糊小工具起步（Lite + Discovery Gate）**：输入模糊想法，确认 `sakura-scope` 先提 3–5 个选择题并生成 <= 15 行 `WORK.md` 确认单，未越权写代码。
2. **本地 Git 续做（sakura-dev）**：在已有 Git 仓库中继续任务，确认先跑 `git status -sb` / `git log` 并只推进 1 个未勾选里程碑。
3. **GitHub 链接参考（Clean-room）**：提供 GitHub 仓库链接，确认只提炼设计思路/接口契约到 `references/` 或 `WORK.md`，不抄袭源码。
4. **独立只读审查（Audit）**：触发安全或精简审查，确认全程只读且清晰区分 `VERIFIED` / `SOURCE_SUPPORTED` / `HYPOTHESIS`。
5. **公开发布（Release）**：运行构建与校验脚本，确认无私有残留文件且 5 处版本号一致。
