# agent_related_project

个人 **AI Agent 工程实践合集**。**核心项目 3 个**（对应简历，含完整 README 与可运行入口）；其余为练习与学习笔记，均为 demo 级。

## 核心项目

### 1. enterprise-agent-platform — Agent 工作流平台

验证「Agent 应用从 demo 到可部署差什么」：以补齐生产级基础件为主体。

- 架构：Streamlit 前端 → FastAPI 网关（鉴权/限流/日志，X-Tenant-ID 轻量隔离演示）→ LangGraph 编排引擎（**JSON DSL 动态编译为 StateGraph**，qwen3.7-plus）→ Harness 控制层（JSON Schema 校验 / 沙箱 / 自愈重试）→ MCP Server 集群（FastMCP）。
- 基础设施：Docker Compose 编排 PostgreSQL / Redis / Prometheus；Milvus 与 LangFuse 单独部署接入。
- 验证边界：Locust **单机**压测脚本（无真实流量；指标仅用于配置间相对比较，不构成生产性能承诺）。

### 2. agentic_rag_knowledge_assistant_v3 — Agentic RAG 知识库问答

基于 **LangGraph + 通义千问（Qwen）**。

- 意图条件路由：检索增强问答 / 闲聊分流；检索必要性前置判断（简单问题直接作答、检索不相关先改写再重试），避免所有 query 走全链路。
- 检索链路：Milvus 向量库粗筛（k=10）→ bge-reranker 精排取 Top 3 → Qwen 生成；内置幻觉检查与确定性状态图。
- 评测：Ragas 自动化评测流水线（retrieve/rerank 过程评估 + 指标断言），**自建评测集做配置间回归比较，不代表绝对准确率**。

### 3. deep_research_agent_v3 — Deep Research 多智能体

- 五个分工 Agent：Planner（规划/路由）、Web Searcher（多源检索）、Document Analyzer（提炼/引用）、Report Writer（撰写）、Quality Reviewer（质检反馈闭环）；Supervisor 分发汇总，**生成与审核分离**。
- 多源检索：Tavily、arXiv、GitHub、博查；Tool 注册表动态自省；质量评分未达阈值自动迭代。
- Streamlit 控制台 + SQLite checkpoints 断点续传；LangFuse 链路追踪（延迟/Token/成功率）。
- 边界：定位架构与链路验证，未做量化评测。

## 练习与探索（demo 级，供参考）

| 目录 | 说明 |
|---|---|
| `autonomous_repair_loop_agent` / `_v1` | 自主代码修复循环：沙箱隔离执行测试 → 失败则 Qwen 诊断并生成修复 → 再次验证循环至通过；LangFuse 采集耗时/Token/节点状态；批量回归入口 `eval_runner.py`（自定义 JSON 测试集） |
| `customer_service_agent` | LangGraph 智能客服：意图路由（订单/退款/推荐）+ **高额退款 Human-in-the-Loop 熔断**（FastAPI 审批 API）+ MemorySaver/SqliteSaver 多轮状态管理 |
| `hermes_agent_system_demo` | Hermes 风格 Skill 自进化学习 demo：`/learn` 将 Markdown/OpenAPI 文档编译为 Python 工具并热加载（工具内部为 mock 数据，引擎链路与模型 API 交互为真实） |
| `personal_mcp_assistant` | FastMCP 个人助理中台：Tools（天气/新闻/计算/日程/SQLite）+ Resources + Prompts，一次编写跨模型复用 |
| `text_to_sql` | Text-to-SQL 原型：Schema 提取 → LLM 生成 SQL → SQLite 执行（仅放行 SELECT），8 个端到端测试用例 |
| `eval_exercise` | 评测框架学习笔记（Ragas / DeepEval / SWE-bench / Inspect AI 的定位对比与嵌入方式） |

> 各子目录自带 README，含架构图、执行流程与排障说明，可进入对应目录查阅。
