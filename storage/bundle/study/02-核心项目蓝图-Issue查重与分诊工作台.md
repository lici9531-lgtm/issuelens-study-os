# 核心项目工程蓝图：开源 Issue 查重与分诊工作台

> **试点数据源（`D-15` 已实测核验定案）**：`pydantic/pydantic` 单仓主战（全量同步 ~5,856 条历史 Issue，采用「`label:duplicate` ∪ `reason:duplicate` ∪ 评论 `'duplicate of #'`」三路并集提取真值，已实测可稳定获得 47 条维护者 1 对 1 铁证 / 83 条全身份样本，详见 [07-数据源可行性探查报告.md](./07-数据源可行性探查报告.md)）  
> **范围控制（`D-11` 修订已确认）**：v1 严格聚焦**「维护者贴 Issue 链接查重分诊 + 客观评测闭环」**；自由粘贴报错文本找解法降级为 v1.1 选做项（仅在 W10 封版上线且有余力时再加，避免增加理解债务）。  
> **核心防套壳准绳**：**关掉大模型之后，系统依然是一个完整可用的“Issue 同步 + 异步任务去重 + 混合检索 + 特征提取”后端系统；打开 Agent 之后，必须能在评测集上拿出可量化的收益与延迟/成本账单。**

---

## 一、推荐技术栈与选型理由（面试可直接作答）

| 模块 | 推荐选型 | 为什么选它（面试标准回答） |
| :--- | :--- | :--- |
| **Web API 框架** | `FastAPI` + `Pydantic v2` + `uvicorn` | 原生异步适合 IO 密集的 GitHub/LLM 调用；Pydantic 强校验同时保证 API 与 LLM 结构化输出可靠 |
| **数据库与检索** | `PostgreSQL 16` + `pgvector` + `tsvector/pg_trgm` | 一个引擎同时搞定事务持久化、全文关键词检索与向量检索，避免初期引入 ES + Milvus 导致运维和内存爆炸（学生机 2C2G/2C4G 跑得动），同时面试可对比讲演进到 ES/Milvus 的分界点 |
| **ORM 与迁移** | `SQLAlchemy 2.0 (async)` + `Alembic` | 工业级标准异步 ORM + 可追溯的 Schema 版本迁移 |
| **缓存与异步队列** | `Redis` + `ARQ`（或 `Celery`） | 查重涉及检索+多轮 LLM 调用（耗时数秒），必须异步化；`ARQ` 基于纯 `asyncio` 极轻量，与 FastAPI 共享异步代码，Redis 同时承担幂等锁、频率限制和状态缓存 |
| **Agent 与工具协议** | **原生 Tool Calling + 自研有限状态机 + FastMCP（MCP 协议）** | 拒绝黑盒套壳框架！自研状态机精确控 `max_steps`、超时、预算与 Trace 落库；同时用标准 **MCP 协议**封装 4 个只读工具，贴合 2026 大厂工具治理标准（并对比 LangGraph/Dify 说明演进取舍） |
| **检索与精排** | `PostgreSQL FTS` + `pgvector` + `RRF` + **BGE-Reranker** | 完整覆盖工业界 RAG 三段式（双路召回 → RRF 融合 → Cross-Encoder 精排），Reranker 异常时自动回退 RRF 排序 |
| **前端工作台** | `Vite + React`（极简单页） | 轻量直观，能展示“粘贴链接 -> 进度 -> 候选原帖对照 -> 证据/差异 -> Agent 轨迹折叠 -> 人工反馈”，控制开发量在 1 周内 |
| **工程与部署** | `uv` + `pytest` + `Docker Compose` + `Caddy` | `uv` 统一依赖，`pytest` 保核心逻辑不回归，Docker Compose 实现本地一键复现与线上同构部署，Caddy 自动配置 HTTPS |

---

## 二、系统分层架构（4 层解耦）

```text
[前端工作台: 粘贴 Issue URL / 查看分诊结果与轨迹 / 标记有用或无用]
                         │ HTTP (提交任务 / 查询状态 / 提交反馈)
                         ▼
┌────────────────────────────────────────────────────────────────┐
│ 1. API 接入层 (FastAPI)                                        │
│  - URL 解析与校验 / IP 限流 / 请求指纹计算                     │
│  - 幂等去重 (Redis Lock + DB job fingerprint)                  │
│  - 提交任务至 Redis 队列，立即返回 job_id                      │
└────────────────────────┬───────────────────────────────────────┘
                         │ 异步消费
                         ▼
┌────────────────────────────────────────────────────────────────┐
│ 2. 异步 Worker 层 (ARQ Worker) — 显式任务状态机                 │
│  pending -> fetching -> retrieving -> agent_running            │
│          -> verifying -> completed / needs_human / failed      │
└───────┬────────────────────────┬───────────────────────────────┘
        │                        │
        ▼                        ▼
┌──────────────────────┐  ┌──────────────────────────────────────┐
│ 3A. 非 LLM 业务层     │  │ 3B. 受控 Agent 决策层 (可选开关)      │
│ - GitHub 增量同步     │  │ - 仅在检索存在歧义/Top-K 接近时介入   │
│ - 规则信号提取        │  │ - 只读工具箱 (max_steps=4, timeout)  │
│   (版本/异常/堆栈)    │  │   1) fetch_issue_detail              │
│ - Hybrid Search:     │  │   2) fetch_issue_comments            │
│   FTS + pgvector     │  │   3) search_issues_by_query          │
│   + RRF 融合排序      │  │   4) compare_repro_conditions        │
│ - 后端引用强校验      │  │ - 步步写 Trace；异常/冲突自动降级     │
└──────────┬───────────┘  └──────────────────┬───────────────────┘
           └──────────────┬──────────────────┘
                          ▼
┌────────────────────────────────────────────────────────────────┐
│ 4. 数据与可观测层 (PostgreSQL 16 + pgvector & Redis)            │
│  - issues / issue_signals / triage_jobs / agent_traces /       │
│    user_feedback                                               │
│  - 结构化 JSON 日志 + trace_id 全链路串联                       │
└────────────────────────────────────────────────────────────────┘
```

---

## 三、核心数据库表设计（W02 实现）

1. **`issues`（历史 Issue 知识库）**
   - `id`, `repo` (`pydantic/pydantic`, 联合唯一索引 `(repo, issue_number)` 实现多仓库隔离), `issue_number`, `title`, `body`, `state` (`open/closed`), `state_reason`, `labels` (JSONB), `is_duplicate` (bool), `duplicate_of_numbers` (`INTEGER[]`，兼容一对多重复真值), `ground_truth_confidence` (`maintainer_verified | community_claimed | null`), `created_at`, `updated_at`, `search_tsv` (tsvector 索引), `embedding` (`vector(1024)` 或对应模型维度，HNSW 索引)。
2. **`issue_signals`（规则提取的结构化信号）**
   - `issue_id` (FK), `pydantic_version`, `python_version`, `exception_types` (TEXT[]), `traceback_frames` (JSONB), `code_blocks_count`, `extracted_at`。
3. **`triage_jobs`（异步分诊任务与幂等记录）**
   - `id` (UUID), `request_fingerprint` (唯一/时间窗幂等键，如 `sha256(repo + issue_number + mode)`), `input_url`, `input_issue_number`, `mode` (`retrieval_only | hybrid_rules | agent`), `status` (`pending | retrieving | agent_running | completed | needs_human | failed`), `candidates_json` (检索层 Top-K), `final_result_json` (校验通过后的结构化结论), `error_code`, `error_message`, `retry_count`, `latency_ms`, `total_tokens`, `created_at`, `updated_at`。
4. **`agent_traces`（Agent 全链路可观测轨迹）**
   - `id`, `job_id` (FK), `step_index`, `action_type` (`llm_plan | tool_call | citation_check | fallback`), `tool_name`, `tool_args_json`, `tool_result_summary`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `created_at`。
5. **`user_feedback`（维护者/试用者反馈闭环）**
   - `id`, `job_id` (FK), `is_helpful` (bool), `selected_duplicate_number` (可空), `comment`, `created_at`。

---

## 四、四大核心“非套壳”工程亮点拆解

### 亮点 1：后端工程与可靠性（W01 & W04 & W09）
- **GitHub 增量同步**：使用 `since` + `ETag` / `If-Modified-Since` 减少无效请求，读取响应头 `X-RateLimit-Remaining` 和 `X-RateLimit-Reset` 做主动限流与退避，支持中断后续跑。
- **幂等去重**：维护者连续点击两次、或两个人同时粘贴同一个 Issue 链接时，后端通过 `request_fingerprint` + Redis 锁复用进行中或近期刚完成的 `job_id`，避免重复打爆 LLM 预算。
- **可定位的错误与重试**：把错误细分为 `GITHUB_FETCH_TIMEOUT`、`LLM_TIMEOUT`、`LLM_SCHEMA_INVALID`、`CITATION_VERIFY_FAILED`，针对网络超时做有限次指数退避重试，超过阈值自动降级而不是直接 500 报错。

### 亮点 2：混合检索 + 确定性业务规则（W02 & W03）
- **结构化信号提取**：用正则与轻量解析器从 Issue 正文抓取 Pydantic 版本（v1 vs v2 差异极大！）、Python 版本、异常类名（如 `ValidationError`, `PydanticSchemaGenerationError`）与关键报错行。
- **Hybrid Search + RRF + Rerank（三段式精排）**：全文检索擅长精确命中报错类名、函数名和字段名；向量检索擅长捕捉同义描述。先用 **RRF** 融合取 Top-15，再通过 **BGE-Reranker（Cross-Encoder）** 精排到 Top-5（API 异常时自动回退 RRF），并叠加版本/异常信号与前置过滤（跳过 `dependabot[bot]`、`wontfix`、`design-discussion` 等噪音 Issue；正文与评论分块索引并统一映射 `issue_id`）。
- **关掉 LLM 验证**：系统提供 `mode=hybrid_rules` 开关，完全不调用大模型也能输出 Top-5 候选、匹配信号和原帖跳转链接。

### 亮点 3：受控 Agent 决策与后端强校验（W05 & W06）
- **何时值得调用工具**：面对两条报错很像的 Issue（例如都是 `ValidationError`，但一个在 Pydantic v1、一个在 v2；或一个开启了 `arbitrary_types_allowed` 复现条件不同），纯检索会给高相似度。Agent 可以调用 `fetch_issue_comments` 看维护者当时的定性结论，或用 `search_issues_by_query` 换关键报错词补查。
- **硬边界约束与 MCP 工具封装**：
  - 4 个只读工具通过标准 **MCP（FastMCP）** 协议暴露，严格只读（禁止任何写 GitHub 操作），并向 Agent 提供原帖生命周期状态（已关闭修复 vs 开放）及类型层级（防把子任务误判成 Epic 重复）。
  - 步数上限 `max_steps = 4`，总超时上限（如 `25s`），Token 预算上限；过程事件通过 **FastAPI SSE（`StreamingResponse`）** 实时推送前端，支持客户端断线感知与清理。
- **后端引用强校验（Anti-Hallucination Gate）**：
  - LLM 返回结构化结论 `{verdict, duplicate_issue_number, similar_evidence[], key_differences[], confidence, reason}`。
  - **后端代码必须校验**：`duplicate_issue_number` 必须真实存在于本次检索候选集或工具查到的 Issue 集合中；否则判定为幻觉，触发 1 次纠错重试，仍失败则强制降级为 `NEEDS_HUMAN_REVIEW`。

### 亮点 4：量化评测与 Bad Case 排障闭环（W07 & W08）
- **评测集构造（60–80 条，拒绝“拍脑袋看几个例子”）**：
  - **正样本（30–40 条）**：Pydantic 历史中明确被标记为 `duplicate` 且可提取出原帖编号的历史 Issue（注意时间防泄露：检索池只包含比待测 Issue **更早创建**的历史 Issue！这是极高分的面试细节！）。
  - **困难负样本（20–30 条）**：报错类型或关键词高度重合，但实际被维护者独立修复/非重复的 Issue（专门测试系统是否会胡乱判重）。
  - **模糊/缺信息样本（10 条）**：描述简短、缺少复现代码或版本的 Issue（专门测试系统能否正确返回 `NEEDS_HUMAN_REVIEW`）。
- **三版本对照实验指标表（W07 必须产出真实数据）**：

| 版本 | Recall@5（原帖进前 5） | MRR | 判重 Precision | 误判率（假阳性） | 人工复核触发率 | P95 延迟 | 单次平均 Token 成本 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| V1: 纯向量/纯关键词检索 | 待测 | 待测 | 待测 | 待测 | — | 待测 | ¥0 |
| V2: 混合检索 + RRF + 规则信号 | 待测 | 待测 | 待测 | 待测 | — | 待测 | ¥0 |
| V2.5: V2 + BGE-Reranker 精排 | 待测 | 待测 | 待测 | 待测 | — | 待测 | 极低 |
| V3: V2.5 + 受控 Agent(MCP) + 强校验 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 | 待测 |

- **面试杀手锏演示脚本（W08 准备并在 W10 预置到线上站首页）**：
  - 精选 1 组“两条报错几乎一样，但版本/复现条件不同”的真实 Pydantic 案例：
    1. 打开网页点击一键演示 -> 展示任务异步流转；
    2. 展示检索层先命中了 Top-5 候选（关掉模型就能看到）；
    3. 展开 Agent Trace：看到 Agent 主动调用 `fetch_issue_comments` 与复现条件比对，发现差异；
    4. 最终给出「非重复 / 需人工复核」及可核对的原帖差异证据；
    5. 顺手切到评测报告与数据库 Trace 表，讲清时间防泄露、幂等去重与失败重试。

---

## 五、推荐代码仓库结构（W01 即按此初始化）

```text
issue-triage-workbench/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI 路由 (jobs, feedback, demo, health)
│   │   ├── core/           # 配置、结构化日志、限流、错误码
│   │   ├── db/             # SQLAlchemy models, session, alembic migrations
│   │   ├── ingestion/      # GitHub 同步脚本、限流退避、duplicate 标签解析
│   │   ├── retrieval/      # 规则信号提取、FTS、pgvector、RRF 融合
│   │   ├── agent/          # 有限状态机、只读工具箱、Schema 与引用强校验
│   │   ├── workers/        # ARQ 异步任务 worker、状态机流转、幂等与重试
│   │   └── eval/           # 评测集加载、时间防泄露过滤、V1/V2/V3 跑分脚本
│   ├── tests/              # pytest 单元测试与核心流程集成测试
│   └── pyproject.toml
├── frontend/               # Vite + React 极简工作台
├── docs/
│   ├── architecture.md     # 架构图与设计取舍
│   └── eval-report.md      # 三版本评测结果 + Bad Case 复盘
├── docker-compose.yml      # 一键拉起 api + worker + postgres(pgvector) + redis + frontend
└── README.md
```
