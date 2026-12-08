# CHANGELOG

> 格式：日期 | 症状/目标 → 假设 → 定位 → 修法 → 结果

## 2026-12-05

- **README 治理**：对齐已验证能力——删除「100 并发 P95<5s」性能承诺（改为 Locust 单机压测、结果仅用于配置间比较）、eval_runner 的 HumanEval/MBPP 引用（改为自定义 JSON 测试集）、docker-compose 未实装的 Milvus/LangFuse（标注为单独部署）、「多租户网关」降级为 X-Tenant-ID 轻量隔离演示；README 置顶 3 个核心项目（对应简历），其余标注练习/demo
- **修复**：目录 typo `personal_mcp_assistan` → `personal_mcp_assistant`；移除误提交的 `.workbuddy/`（本地 agent 记忆）并加入 .gitignore
- **基线状态**：核心项目本地可跑通（逐项验收中）；后续升级按「完成定义 → 验收 → 回归 → 本日志」循环推进

## 2026-12-08（D2：混合检索验收）

- **修复 Milvus 集合永久 Loading（关键 bug）**：症状=三个集合全卡 Loading、querynode 实体数 0、ES/Milvus 端口正常。排查路径=9091 metrics → load_index_latency 正常但 querynode_entity_num=0 → datacoord 有 Growing segment、L0 有 1 条 delete 标记。
- **根因**：`vector_store.py` 旧逻辑「先插一条占位文档建表 → 立即 delete」留下 L0 删除标记，Milvus 2.5 segment 视图不一致；重启容器无效（已验证）。
- **怎么验收**：删掉占位 delete → 让 langchain_milvus 自己建集合 → 首次 query 容忍 collection-not-found → 灌库后显式 flush → 检查 `load_state=Loaded` 且 `num_entities=139`。
- **结果**：新集合 `rag_hybrid_v2_collection` 139 条、Loaded；ES 278 条。commit `863731a`，已 push。
- **实验**：新增 `experiment_hybrid.py`，对照纯向量/纯BM25/拼接去重/RRF，指标=required_entities 覆盖率。3 题全跑通，但**12 格全 5/5、零区分度 → 评测集对 top-5 太简单，需加噪或改 top-3**。这是本次实验最重要的发现。
- **commit**：`863731a`

<!-- 之后每次升级在此追加一行：做了什么 → 怎么验收 → 结果 → commit hash -->
