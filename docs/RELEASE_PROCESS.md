# Release Process

1. 在发布分支同步更新以下 5 处版本号（例如 `0.200.00`）：
   - `.codex-plugin/plugin.json`（`0.200.00+codex.20261209112500`）
   - `README.md`
   - `CHANGELOG.md`
   - `docs/DEVELOPMENT_REPORT.md`
   - `examples/marketplace.json`（`ref: "v0.200.00"`）
2. 运行全量校验与脱敏构建测试：
   ```bash
   sh scripts/verify-public-release.sh .
   sh scripts/build-public-release.sh . /tmp/sakura-release-test
   rm -rf /tmp/sakura-release-test
   ```
3. 提交、合入 `main`、打 annotated tag `v0.200.00` 并推送至 GitHub 创建 Release。
