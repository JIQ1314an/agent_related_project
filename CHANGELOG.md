# CHANGELOG

> 格式：日期 | 症状/目标 → 假设 → 定位 → 修法 → 结果

## 2026-12-05

- **README 治理**：对齐已验证能力——删除「100 并发 P95<5s」性能承诺（改为 Locust 单机压测、结果仅用于配置间比较）、eval_runner 的 HumanEval/MBPP 引用（改为自定义 JSON 测试集）、docker-compose 未实装的 Milvus/LangFuse（标注为单独部署）、「多租户网关」降级为 X-Tenant-ID 轻量隔离演示；README 置顶 3 个核心项目（对应简历），其余标注练习/demo
- **修复**：目录 typo `personal_mcp_assistan` → `personal_mcp_assistant`；移除误提交的 `.workbuddy/`（本地 agent 记忆）并加入 .gitignore
- **基线状态**：核心项目本地可跑通（逐项验收中）；后续升级按「完成定义 → 验收 → 回归 → 本日志」循环推进

<!-- 之后每次升级在此追加一行：做了什么 → 怎么验收 → 结果 → commit hash -->
