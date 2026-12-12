# Security Policy

## 敏感信息边界
- 本仓库仅包含公开工作流规范、模板与校验脚本，不包含任何私有凭证、Token 或用户业务数据。
- 公开发布前必须通过 `sh scripts/verify-public-release.sh .` 的敏感信息扫描与白名单校验。

## 漏洞与风险反馈
如果你发现脚本存在安全隐患、误放行敏感文件或插件配置风险，请通过 GitHub Security Advisories 或 Issue 联系维护者 `@v20227`，切勿在公开 Issue 中粘贴真实密钥。
