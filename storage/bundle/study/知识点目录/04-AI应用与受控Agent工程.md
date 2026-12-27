# 04. AI 应用与受控 Agent 工程

> **对应周次**：W05（受控 Agent + Trace）、W06（强校验 + 降级）、W07–W08（量化评测 + Bad Case 迭代）  
> **学习底线**：一切设计围绕“**可控、可观测、可验证、可降级**”展开，坚决不做黑盒套壳。

---

## 1. LLM 工程调用与上下文治理（W05）
- [ ] `[P0]` OpenAI-Compatible API 异步调用（`openai` Python SDK `AsyncOpenAI` / `httpx`），兼容切换 DeepSeek / Qwen / 其他模型。
- [ ] `[P0]` 核心参数调优直觉：`temperature`（分诊/判重任务设为 `0` 或极低值保稳定）、`max_tokens`、`timeout`、Token 计数与成本核算。
- [ ] `[P0]` **上下文裁剪（Context Budgeting）**：GitHub Issue 正文和评论可能长达几万字，如何在送入 LLM 前抽取关键段落（标题 + 环境信息 + 核心堆栈 + 维护者评论）避免超长和稀释注意力。

## 2. Tool Calling 与受控 Agent 状态机（W05）
- [ ] `[P0]` **Tool Calling / Function Calling 底层机制**：后端把工具的 JSON Schema 描述发给模型 -> 模型返回 `tool_calls(name, arguments)` -> 后端解析校验参数并执行 -> 把执行结果作为 `tool` 角色消息回传继续下一轮。
- [ ] `[P0]` **手写有限状态机循环（拒绝黑盒套壳）**：
  - 维护 `messages`、当前步数 `step`、累计 Token、累计耗时；
  - 每次执行前检查预算：`step < max_steps(4)`、`elapsed < 25s`、`tokens < budget`；
  - 只读工具白名单（`fetch_issue_detail`, `fetch_issue_comments`, `search_issues_by_query`, `compare_repro_conditions`）。
- [ ] `[P0]` **全链路可观测（Agent Trace）**：把每轮思考/决策、工具名、入参、出参摘要、耗时、Token 消耗落库到 `agent_traces` 表，支持前端展开查看和离线排障。
- [ ] `[P1]` **Workflow vs Autonomous Agent 取舍**：为什么企业生产级 AI 应用大多采用“确定性后端管主链路 + 受控 Agent 只在歧义节点做有限决策”，能对比讲清与 LangGraph / Coze / Dify 的边界。

## 3. 结构化输出、幻觉抑制与兜底降级（W06）
- [ ] `[P0]` **结构化输出（Structured Outputs）**：强制模型按固定 JSON Schema 返回结论、证据列表、关键差异与置信度，并用 Pydantic 严格解析校验。
- [ ] `[P0]` **后端引用强校验（Anti-Hallucination Gate）**：
  - 校验模型声称的 `duplicate_issue_number` 必须真实存在于本次检索候选集或工具返回结果中；
  - 校验引用的证据片段非凭空捏造；
  - 校验失败触发最多 1 次带错误提示的自我修正重试，仍失败则直接降级。
- [ ] `[P0]` **人工复核降级策略（Human-in-the-Loop）**：遇到候选冲突、证据不足、低置信度或 LLM 故障时，绝不硬给确定结论，明确返回 `NEEDS_HUMAN_REVIEW` 并保留非 LLM 检索候选供人工判断。

## 4. 离线评测（Eval）与 Bad Case 排障（W07–W08，核心面试杀手锏）
- [ ] `[P0]` **防数据泄露评测集构建**：
  - 收集 60–80 条 Pydantic 真实历史案例（正样本 + 报错很像但非重复的“困难负样本” + 缺信息样本）；
  - **严格时间防泄露（Temporal Split）**：测某条历史 Issue 时，检索库只允许查创建于它之前的历史 Issue，且排除它自身。
- [ ] `[P0]` **核心指标体系**：
  - 检索层：`Recall@5`、`MRR`；
  - 决策层：判重 `Precision` / `Recall` / 假阳性误判率 / `NEEDS_HUMAN_REVIEW` 合理触发率；
  - 工程层：Schema 合规率、引用幻觉拦截次数、`P50/P95` 延迟、单次平均 Token 成本。
- [ ] `[P0]` **三版本消融对照实验**：V1 纯检索 vs V2 混合检索+规则 vs V3 完整受控 Agent，用真实数据说明每一层的增益与代价。
- [ ] `[P0]` **Bad Case 三层归因法**：挑出失败样本，通过 `agent_traces` 精准定性是「检索没召回」还是「规则抽错版本/异常」还是「Agent 漏查评论/误判」，完成至少一轮可量化的优化闭环。
- [ ] `[P2]` 了解 LLM-as-a-Judge 的适用场景与偏差问题（为什么你的项目优先用真实历史标签这种确定性 Ground Truth，比纯靠大模型互评更有说服力）。
