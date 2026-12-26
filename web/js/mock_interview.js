/**
 * IssueLens 研习手账 V8 — 「大厂连环拷打模拟面试官」Studio
 * - 3 Modes:
 *   1) 单点三层连环深挖 (deep_drill, default): Lock 1 high-value node -> Tier 1 -> Tier 2 -> Tier 3 + Code Review Drill
 *   2) 8 道 IssueLens 项目压测专场 (project_stress): Interactive STAR stress exam linked to real catalog nodes
 *   3) 跨章高压扫盲 (cross_chapter): 4 distinct nodes breadth stress test
 * - Anti-Self-Deception Gate: requires >= 12 chars pre-reveal draft (or voice dictation) to unlock "流畅秒答", with explicit override confirmation
 * - Zero-Cost Web Speech API Dictation (zh-CN) + Keyboard shortcuts (Space reveal, 1/2/3 rate)
 * - Clean teardown via cleanupMockInterview()
 */

import { highlightCode } from "./highlighter.js";
import { buildAntigravityMockGradePrompt } from "./quick_capture.js";

let activeTimerId = null;
let activeKeyHandler = null;
let activeSpeechRec = null;
let mountEpoch = 0;

function stopSpeechRec() {
  if (activeSpeechRec) {
    try {
      activeSpeechRec.onresult = null;
      activeSpeechRec.onerror = null;
      activeSpeechRec.onend = null;
      activeSpeechRec.abort();
    } catch { /* ignore */ }
    activeSpeechRec = null;
  }
}

export function cleanupMockInterview() {
  mountEpoch += 1;
  if (activeTimerId) {
    clearInterval(activeTimerId);
    activeTimerId = null;
  }
  if (activeKeyHandler) {
    document.removeEventListener("keydown", activeKeyHandler);
    activeKeyHandler = null;
  }
  stopSpeechRec();
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function fmtRichText(s) {
  const codeSpans = [];
  let out = escapeHtml(s || "").replace(/`([^`]+)`/g, (_, code) => {
    const token = `\u0000CODE${codeSpans.length}\u0000`;
    codeSpans.push(`<code>${code}</code>`);
    return token;
  });
  out = out.replace(/\*\*([\s\S]+?)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/\u0000CODE(\d+)\u0000/g, (_, idx) => codeSpans[Number(idx)] || "");
  return out;
}

function renderParagraphs(text) {
  const blocks = String(text || "")
    .replace(/\r\n/g, "\n")
    .split(/\n{2,}/)
    .map((b) => b.trim())
    .filter(Boolean);
  if (!blocks.length) return "";
  return blocks.map((b) => `<p>${fmtRichText(b).replace(/\n/g, "<br/>")}</p>`).join("");
}

function formatClock(totalSec) {
  const s = Math.max(0, Math.floor(totalSec));
  const mm = String(Math.floor(s / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return `${mm}:${ss}`;
}

function shuffle(arr) {
  const out = [...arr];
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/* Exact 1-to-1 STAR scoring rubrics & verified catalog nodeIds for the 8 IssueLens Stress-Test Questions */
const PROJECT_STRESS_RUBRICS = [
  {
    match: ["防套壳", "断掉", "关掉"],
    nodeId: "kp-12.1.1",
    keyPoints: ["无 LLM 确定性基线", "三路召回 + RRF(k=60)", "四版本消融量化增益", "高歧义样本再交 Agent"],
    answer: "**STAR 高分骨架**：① **断掉 LLM 仍可用**：后端已有「确定性硬规则（版本号/异常类名）+ PG FTS + pg_trgm + pgvector 三路召回 + RRF(k=60)」的无 LLM 查重基线，P95 ~19ms 独立给出 Top-K 候选；② **LLM 量化增益**：通过四版本消融实验（V0→V3）量化证明，Agent 仅介入高歧义样本做多跳源码/评论核验，带来了清晰的 Recall@5 与准确率增量，绝非“套壳调 Prompt”。",
  },
  {
    match: ["数据泄露", "未来", "自己召回"],
    nodeId: "kp-7.1.2",
    keyPoints: ["Temporal Split 严格时间截断", "created_at < T_query", "排除自身 ID (id != query_id)", "历史快照无未来标签污染"],
    answer: "**STAR 高分骨架**：① **Temporal Split（时间防泄露）**：评测历史任意查询 Issue 时，检索库严格过滤 `created_at < query.created_at`，绝不让未来才出现的 Issue 混入索引；② **防自召回与标签污染**：SQL 硬性排除 `id != query.id`，且索引语料中剥离事后人工贴上的 `duplicate of #xxx` 评论/标签，保证离线指标 100% 真实可信。",
  },
  {
    match: ["幻觉", "可靠性", "版本不同"],
    nodeId: "kp-6.2.1",
    keyPoints: ["SQL 候选集存在性强校验", "结构化版本号/异常类硬过滤", "Pydantic Schema 校验", "拦截后退回 L4 无 LLM 基线"],
    answer: "**STAR 高分骨架**：① **杜绝编造编号**：Agent 输出的 `duplicate_issue_number` 必须通过后端确定性门禁核验——严格存在于本次候选集或只读 MCP 工具真实返回结果中，否则直接拦截并记入幻觉审计；② **版本错判防护**：提取结构化版本/报错堆栈特征，当两条 Issue 主版本或异常根因冲突时降权/标为 `needs_human`，连续失败则退回 L4 确定性基线。",
  },
  {
    match: ["高并发", "扩容", "1000", "50"],
    nodeId: "kp-12.1.4",
    keyPoints: ["PG 读写分离与连接池拆分", "独立向量检索 / HNSW 分区", "ARQ/Redis 队列按仓库分片与限流", "多级缓存 + 大小模型分级路由"],
    answer: "**STAR 高分骨架**：① **先崩的 3 个点**：单机 PG 的连接池与向量计算争抢 CPU、单 Redis 队列积压、上游 LLM API 触发 429 限流；② **四步演进**：(a) DB 读写分离 + 按 `repo_id` 分区，向量检索独立迁出或建 HNSW 索引；(b) ARQ Worker 水平扩容 + 入口 Redis Lua 令牌桶按租户限流；(c) 引入语义/结果多级缓存与大小模型分级路由（简单样本小模型/无 LLM，高难样本才走强模型）。",
  },
  {
    match: ["工具调用失控", "死循环", "30 秒"],
    nodeId: "kp-5.2.3",
    keyPoints: ["max_steps=4 硬上限", "seen_calls 同构死循环拦截", "单步超时 + 总 Deadline 熔断", "Token 硬预算 + 优雅降级"],
    answer: "**STAR 高分骨架**：① **防死循环**：用 `seen_calls` 集合记录 `(tool_name, canonical_args)`，连续重复相同查询立即拦截并强制收敛，叠加 `max_steps <= 4` 硬上限；② **防 30s 外部超时拖垮系统**：每个工具调用用 `asyncio.wait_for(..., timeout=5.0)` 设单步超时 + 总任务 20s Deadline + `httpx` 指数退避带 Jitter；超时或超 Token 预算直接触发熔断，降级输出确定性基线结果。",
  },
  {
    match: ["技术选型", "状态机", "LangChain"],
    nodeId: "kp-5.2.5",
    keyPoints: ["确定性主流程由代码强掌控", "全链路可观测 agent_traces", "零黑盒抽象易调优与单测", "清晰边界：受控 FSM vs 自由编排"],
    answer: "**STAR 高分骨架**：① **核心考量**：Issue 分诊主链路是高度确定的（入库→规则→三路召回→门禁→审计），需要精确控制每步超时、Token 预算、SQL 门禁和降级路径；② **对比取舍**：LangChain/Dify 适合快速原型，但黑盒抽象重、版本迭代碎、出错难下钻；自研轻量 FSM + 原生 Tool Calling + 只读 MCP 代码不到几百行，每一步状态转换都落盘 `agent_traces`、单测可 100% Mock 离线回归。",
  },
  {
    match: ["Bad Case", "Trace", "复盘"],
    nodeId: "kp-7.3.1",
    keyPoints: ["Bad Case #1 (2.14.4) 漏召回", "查 agent_traces 归因于检索层", "三路 FTS+pg_trgm+Vector + RRF(k=60)", "量化指标从 0.0431 逆转至 0.0595"],
    answer: "**STAR 高分骨架**：① **定位归因**：先看 `agent_traces` 的候选集快照——若真实重复 Issue 压根不在 Top-K 候选里，就是**检索层漏召回**（而非 Agent 傻）；若在候选里却判错，再区分规则特征提取 vs Agent 推理；② **典型案例**：Bad Case #1（2.14.4）纯向量漏掉精确版本号，叠加 `pg_trgm` + RRF(k=60) 融合后，目标 Issue 融合分从 `0.0431` 逆转登顶 `0.0595`，离线 Recall@5 显著拉升。",
  },
  {
    match: ["Python 后端", "异步坑", "EXPLAIN"],
    nodeId: "kp-5.3.4",
    keyPoints: ["async def 严禁同步阻塞 I/O", "CPU 密集/同步库用 to_thread 或 ARQ", "asyncpg 连接池防长事务占坑", "EXPLAIN (ANALYZE, BUFFERS) 看回表与扫描"],
    answer: "**STAR 高分骨架**：① **异步三大坑**：在 `async def` 里误用同步 `requests`/阻塞驱动直接卡死单线程 Event Loop；把外部 LLM HTTP 请求包进 DB 事务导致连接池耗尽；异步任务异常未捕获或缺少并发 `Semaphore` 打爆限流；② **SQL 调优**：用 `EXPLAIN (ANALYZE, BUFFERS)` 排查 `Seq Scan`、索引失效、回表过滤比过高（`Rows Removed by Filter`）以及深分页 `OFFSET`，通过联合覆盖索引与游标分页把慢查压回毫秒级。",
  },
];

function matchStressRubric(st, idx) {
  const hay = `${st?.title || ""} ${st?.question || ""}`;
  const hit = PROJECT_STRESS_RUBRICS.find((r) => r.match.some((kw) => hay.includes(kw)));
  return hit || PROJECT_STRESS_RUBRICS[idx % PROJECT_STRESS_RUBRICS.length];
}

function scopeLabel(scope) {
  const raw = String(scope || "");
  if (raw === "project_stress") return "8 道项目压测专场";
  if (raw.startsWith("deep:")) return `单点三层深挖 (${raw.slice(5)})`;
  if (raw === "mastered") return "已学章节强化";
  if (raw === "weak") return "薄弱复测专项";
  if (raw === "all") return "全 12 周随机高压";
  if (raw.startsWith("chapter:")) {
    const wk = raw.slice("chapter:".length).trim();
    return wk ? `${wk} 章节定向压测` : "当前章节专项";
  }
  return raw || "综合抽考";
}

function buildProjectStressDeck(appData) {
  const stressTests = appData.hot100?.stressTests || [];
  const nodeMap = new Map((appData.nodes || []).map((n) => [n.id, n]));
  const items = stressTests.map((st, idx) => {
    const rub = matchStressRubric(st, idx);
    const linked = nodeMap.get(rub.nodeId) || (appData.nodes || [])[0];
    return {
      kind: "stress",
      tierIdx: idx,
      badge: `压测 0${idx + 1} · ${st.title || "IssueLens 项目深挖"}`,
      tone: idx % 3 === 0 ? "amber" : idx % 3 === 1 ? "cobalt" : "violet",
      nodeId: linked?.id || "kp-3.3.2",
      nodeCode: linked?.code || "项目压测",
      nodeWeek: linked?.week || "W11",
      nodeTitle: linked?.title || st.title || "IssueLens 核心架构",
      prompt: st.question || st.title,
      keyPoints: rub.keyPoints,
      answer: rub.answer,
    };
  });
  return shuffle(items).slice(0, Math.min(4, items.length));
}

function buildDrillQuestionForNode(drillNode, qNum) {
  const bd = drillNode.rich?.blindDrill;
  const cd = drillNode.rich?.codeDiff;
  const useBlind = Boolean(bd?.buggyCode && String(bd.buggyCode).trim());
  if (!useBlind && !(cd?.badCode && String(cd.badCode).trim())) return null;
  const drillKps =
    Array.isArray(bd?.keyPoints) && bd.keyPoints.length > 0
      ? bd.keyPoints
      : Array.isArray(drillNode.rich?.interviewTree?.[0]?.keyPoints) && drillNode.rich.interviewTree[0].keyPoints.length > 0
        ? drillNode.rich.interviewTree[0].keyPoints
        : [];
  return {
    kind: "drill",
    tierIdx: 3,
    badge: `Q${qNum} · 无剧透代码找茬`,
    tone: "rose",
    nodeId: drillNode.id,
    nodeCode: drillNode.code,
    nodeWeek: drillNode.week,
    nodeTitle: drillNode.title,
    prompt: useBlind
      ? bd.title || "找出下面这段生产代码中的致命隐患："
      : `代码审查实战：找出「${cd?.title || drillNode.title}」中下面这段写法的致命隐患`,
    scenario: useBlind ? bd.prompt || bd.scenario || "" : "先独立审查下方代码并口述上线后会触发的故障，再展开核对生产级修法。",
    buggyCode: useBlind ? bd.buggyCode : cd?.badCode || "",
    lang: useBlind ? bd.lang || drillNode.rich?.codeLang || "python" : cd?.lang || drillNode.rich?.codeLang || "python",
    hint: useBlind ? bd.gentleHint || bd.hint || "" : "",
    keyPoints: drillKps,
    answer: useBlind
      ? bd.solution || drillNode.rich?.intuition || ""
      : `${cd?.badWhy ? `**翻车根因：**${cd.badWhy}\n\n` : ""}${cd?.goodWhy ? `**生产修法：**${cd.goodWhy}` : ""}`,
  };
}

function buildQuestionDeck(appData, scope, sessionMode = "deep_drill", focusNode = null) {
  if (sessionMode === "project_stress") {
    return buildProjectStressDeck(appData);
  }

  const allNodes = appData.nodes || [];
  const weakSet = new Set(appData.weakNodeIds || []);
  const masteredPool = allNodes.filter((n) => n.status === "mastered" || n.status === "partial" || ["W01", "W02", "W03"].includes(n.week));

  let pool = [];
  if (scope === "weak") {
    pool = allNodes.filter((n) => weakSet.has(n.id));
  } else if (scope === "chapter" && focusNode?.chapterId) {
    pool = allNodes.filter((n) => n.chapterId === focusNode.chapterId);
  } else if (scope === "mastered") {
    pool = masteredPool;
  } else {
    pool = [...allNodes];
  }
  if (pool.length === 0) pool = masteredPool.length ? [...masteredPool] : [...allNodes];

  const tierNames = ["一面 · 基础原理", "二面 · 底层深挖", "三面 · 线上事故与设计"];

  // MODE 1 (DEFAULT): TRUE SINGLE-TOPIC 3-TIER ESCALATION GRILLING!
  if (sessionMode === "deep_drill") {
    const rich3Pool = pool.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length >= 3);
    const sTierRich = rich3Pool.filter((n) => n.interviewFreq === "S");
    const targetNode =
      (focusNode && Array.isArray(focusNode.rich?.interviewTree) && focusNode.rich.interviewTree.length >= 2 ? focusNode : null) ||
      shuffle(sTierRich)[0] ||
      shuffle(rich3Pool)[0] ||
      shuffle(pool.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0))[0] ||
      shuffle(allNodes.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length >= 3))[0];

    if (!targetNode) return [];

    const tree = targetNode.rich.interviewTree || [];
    const deck = tree.slice(0, 3).map((item, tierIdx) => ({
      kind: "tree",
      tierIdx,
      badge: `第 ${tierIdx + 1} 层追问 · ${item.tier || tierNames[tierIdx] || "进阶追问"}`,
      tone: tierIdx === 0 ? "sage" : tierIdx === 1 ? "cobalt" : "violet",
      nodeId: targetNode.id,
      nodeCode: targetNode.code,
      nodeWeek: targetNode.week,
      nodeTitle: targetNode.title,
      prompt: item.q || `请讲清「${targetNode.title}」的核心原理与实战边界。`,
      keyPoints: Array.isArray(item.keyPoints) ? item.keyPoints : [],
      answer: item.a || targetNode.rich?.intuition || "",
    }));

    // Append same-node (or same-chapter fallback) Blind Code-Review Drill as Q4!
    let drillQ = buildDrillQuestionForNode(targetNode, deck.length + 1);
    if (!drillQ) {
      const sibling = shuffle(pool.filter((n) => n.id !== targetNode.id && (n.rich?.blindDrill?.buggyCode || n.rich?.codeDiff?.badCode)))[0];
      if (sibling) drillQ = buildDrillQuestionForNode(sibling, deck.length + 1);
    }
    if (drillQ) deck.push(drillQ);
    return deck;
  }

  // MODE 3: CROSS-CHAPTER BREADTH STRESS TEST
  const treePool = shuffle(pool.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0));
  const masteredTreePad = scope === "weak" ? shuffle(masteredPool.filter((n) => !weakSet.has(n.id) && Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0)) : [];
  const drillPool = shuffle(pool.filter((n) => Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim())));
  const diffFallbackPool = shuffle(pool.filter((n) => Boolean(n.rich?.codeDiff?.badCode && String(n.rich.codeDiff.badCode).trim())));
  const masteredDrillPad = scope === "weak" ? shuffle(masteredPool.filter((n) => !weakSet.has(n.id) && Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim()))) : [];
  const fallbackTreePool = shuffle(allNodes.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0));
  const fallbackDrillPool = shuffle(allNodes.filter((n) => Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim())));

  const deck = [];
  const usedNodeIds = new Set();
  const candidateTrees = [...treePool, ...masteredTreePad, ...fallbackTreePool];

  for (let tierIdx = 0; tierIdx < 3; tierIdx += 1) {
    let picked = candidateTrees.find((n) => !usedNodeIds.has(n.id));
    if (!picked) picked = candidateTrees[tierIdx % Math.max(1, candidateTrees.length)];
    if (!picked) break;
    usedNodeIds.add(picked.id);
    const tree = picked.rich.interviewTree;
    const item = tree[Math.min(tierIdx, tree.length - 1)] || tree[0];
    deck.push({
      kind: "tree",
      tierIdx,
      badge: `Q${deck.length + 1} · ${item.tier || tierNames[tierIdx]}`,
      tone: tierIdx === 0 ? "sage" : tierIdx === 1 ? "cobalt" : "violet",
      nodeId: picked.id,
      nodeCode: picked.code,
      nodeWeek: picked.week,
      nodeTitle: picked.title,
      prompt: item.q || `请讲清「${picked.title}」的核心原理与实战边界。`,
      keyPoints: Array.isArray(item.keyPoints) ? item.keyPoints : [],
      answer: item.a || picked.rich?.intuition || "",
    });
  }

  const candidateDrills = [...drillPool, ...diffFallbackPool, ...masteredDrillPad, ...fallbackDrillPool];
  const drillNode = candidateDrills.find((n) => !usedNodeIds.has(n.id)) || candidateDrills[0];
  if (drillNode) {
    const dq = buildDrillQuestionForNode(drillNode, deck.length + 1);
    if (dq) deck.push(dq);
  }
  return deck;
}

export function renderMockInterviewStudio(root, appData, actions, opts = {}) {
  cleanupMockInterview();
  const myEpoch = mountEpoch;

  const TOTAL_SECONDS = 180;
  const MIN_DRAFT_CHARS = 12;
  const SpeechAPI = typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : null;

  const focusNode = opts.focusNodeId ? appData.nodes.find((n) => n.id === opts.focusNodeId) : null;
  let phase = "lobby"; // lobby | active | debrief
  let sessionMode = opts.mode || "deep_drill"; // deep_drill | project_stress | cross_chapter
  let selectedScope = focusNode ? "chapter" : (appData.weakNodeIds || []).length >= 3 ? "weak" : "mastered";
  let deck = [];
  let currentIdx = 0;
  let revealed = false;
  let recallDraft = "";
  let preRevealDraftLen = 0;
  let gateOverride = false;
  let gateWarnVisible = false;
  let voiceListening = false;
  let remainingSec = TOTAL_SECONDS;
  let paused = false;
  let timedOut = false;
  let answers = [];
  let saving = false;
  let lastSavedEntry = null;

  const stopTimer = () => {
    if (activeTimerId) {
      clearInterval(activeTimerId);
      activeTimerId = null;
    }
  };

  const unbindKeys = () => {
    if (activeKeyHandler) {
      document.removeEventListener("keydown", activeKeyHandler);
      activeKeyHandler = null;
    }
  };

  const updateTimerDom = () => {
    const clockEl = root.querySelector("#mock-clock-text");
    const ringEl = root.querySelector("#mock-clock-ring");
    const boxEl = root.querySelector("#mock-clock-box");
    const bannerEl = root.querySelector("#mock-timeout-banner");
    if (clockEl) clockEl.textContent = formatClock(remainingSec);
    if (ringEl) {
      const r = 24;
      const c = 2 * Math.PI * r;
      const ratio = Math.max(0, Math.min(1, remainingSec / TOTAL_SECONDS));
      ringEl.style.strokeDasharray = c.toFixed(1);
      ringEl.style.strokeDashoffset = (c * (1 - ratio)).toFixed(1);
      const col = remainingSec <= 20 ? "var(--rose)" : remainingSec <= 60 ? "var(--amber)" : "var(--cobalt)";
      ringEl.style.stroke = col;
    }
    if (boxEl) {
      boxEl.classList.toggle("warn", remainingSec <= 60 && remainingSec > 20);
      boxEl.classList.toggle("danger", remainingSec <= 20);
    }
    if (bannerEl) bannerEl.hidden = !timedOut;
  };

  const startTimer = () => {
    stopTimer();
    activeTimerId = setInterval(() => {
      if (paused || phase !== "active" || myEpoch !== mountEpoch) return;
      if (remainingSec > 0) {
        remainingSec -= 1;
        if (remainingSec === 0) {
          timedOut = true;
          stopTimer();
        }
        updateTimerDom();
      } else {
        stopTimer();
      }
    }, 1000);
  };

  const computeScoreFromRatings = (ratingItems) => {
    if (!ratingItems.length) return 0;
    const pts = ratingItems.reduce((acc, a) => acc + (a.rating === "fluent" ? 100 : a.rating === "stumbled" ? 55 : 0), 0);
    return Math.round(pts / ratingItems.length);
  };

  const finishSession = async () => {
    if (saving || phase !== "active") return;
    stopTimer();
    unbindKeys();
    stopSpeechRec();
    voiceListening = false;
    if (!answers.length) {
      phase = "lobby";
      render();
      return;
    }

    const results = answers.map((a) => ({ nodeId: a.question.nodeId, rating: a.rating }));
    const score = computeScoreFromRatings(answers);
    const durationSeconds = Math.max(1, TOTAL_SECONDS - remainingSec);
    const scopeKey =
      sessionMode === "project_stress"
        ? "project_stress"
        : sessionMode === "deep_drill" && deck[0]?.nodeCode
          ? `deep:${deck[0].nodeCode}`
          : selectedScope === "chapter" && focusNode
            ? `chapter:${focusNode.week}`
            : selectedScope;

    phase = "debrief";
    saving = true;
    lastSavedEntry = null;
    render();

    try {
      const out = await actions.saveMockSession({ scope: scopeKey, score, durationSeconds, results });
      if (myEpoch === mountEpoch && out?.entry) lastSavedEntry = out.entry;
    } finally {
      saving = false;
      if (myEpoch === mountEpoch && phase === "debrief") render();
    }
  };

  const submitRating = (rating) => {
    if (saving || phase !== "active") return;
    const q = deck[currentIdx];
    if (!q) return;
    if (rating === "fluent" && preRevealDraftLen < MIN_DRAFT_CHARS && !gateOverride) {
      gateWarnVisible = true;
      renderActive();
      root.querySelector(".mock-gate-alert")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
      return;
    }
    answers.push({ question: q, rating });
    if (currentIdx + 1 < deck.length) {
      currentIdx += 1;
      revealed = false;
      recallDraft = "";
      preRevealDraftLen = 0;
      gateOverride = false;
      gateWarnVisible = false;
      stopSpeechRec();
      voiceListening = false;
      renderActive();
    } else {
      finishSession();
    }
  };

  const triggerReveal = () => {
    if (revealed || phase !== "active") return;
    const box = root.querySelector("#mock-recall-draft");
    if (box) recallDraft = box.value;
    stopSpeechRec();
    voiceListening = false;
    preRevealDraftLen = recallDraft.trim().length;
    gateOverride = false;
    gateWarnVisible = false;
    revealed = true;
    renderActive();
  };

  const bindActiveKeys = () => {
    unbindKeys();
    activeKeyHandler = (e) => {
      if (phase !== "active" || myEpoch !== mountEpoch) return;
      if (document.querySelector(".modal-mask:not([hidden]), #mobile-nav-sheet:not([hidden]), #acp-drawer:not([hidden])")) return;
      const tag = e.target?.tagName;
      if (tag === "TEXTAREA" || tag === "INPUT" || tag === "SELECT" || e.target?.isContentEditable) return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.code === "Space" && !revealed) {
        if (e.target?.closest?.("button, a, summary, [role='button'], [role='tab']")) return;
        e.preventDefault();
        triggerReveal();
      } else if (revealed && e.key === "1") {
        e.preventDefault();
        submitRating("fluent");
      } else if (revealed && e.key === "2") {
        e.preventDefault();
        submitRating("stumbled");
      } else if (revealed && e.key === "3") {
        e.preventDefault();
        submitRating("failed");
      }
    };
    document.addEventListener("keydown", activeKeyHandler);
  };

  const beginSession = () => {
    deck = buildQuestionDeck(appData, selectedScope, sessionMode, focusNode);
    if (!deck.length) {
      actions.toast(sessionMode === "project_stress" ? "未读取到项目压测题，请先点击同步或切换到单点三层深挖模式" : "当前范围暂无可用抽考题，请切换到全 12 周范围");
      return;
    }
    currentIdx = 0;
    revealed = false;
    recallDraft = "";
    preRevealDraftLen = 0;
    gateOverride = false;
    gateWarnVisible = false;
    voiceListening = false;
    remainingSec = TOTAL_SECONDS;
    paused = false;
    timedOut = false;
    answers = [];
    lastSavedEntry = null;
    phase = "active";
    render();
    startTimer();
    bindActiveKeys();
  };

  const renderLobby = () => {
    unbindKeys();
    stopSpeechRec();
    const nodes = appData.nodes || [];
    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const weakNodes = (appData.weakNodeIds || []).map((id) => nodeMap.get(id)).filter(Boolean);
    const history = appData.mockHistory || [];
    const stressCount = (appData.hot100?.stressTests || []).length;
    const masteredPoolCnt = nodes.filter((n) => n.status === "mastered" || n.status === "partial" || ["W01", "W02", "W03"].includes(n.week)).length;

    const scopes = [];
    if (focusNode) {
      const chapCnt = nodes.filter((n) => n.chapterId === focusNode.chapterId).length;
      scopes.push({
        id: "chapter",
        kicker: `${focusNode.week} · CURRENT NODE`,
        title: `定向深挖：${focusNode.code}`,
        desc: `锁定「${focusNode.title}」或本章 ${chapCnt} 节点，连追 3 层底线 + 1 道代码找茬。`,
        meta: `${chapCnt} 题池`,
        disabled: false,
      });
    }
    scopes.push(
      {
        id: "mastered",
        kicker: "RECOMMENDED · W01–W03",
        title: "已学章节高频强化",
        desc: "聚焦你已推进的核心节点，专治「当时看懂、隔天忘光」的假会幻觉。",
        meta: `${masteredPoolCnt} 题池`,
        disabled: false,
      },
      {
        id: "weak",
        kicker: "WEAKNESS RADAR",
        title: "薄弱复测专项清零",
        desc: weakNodes.length > 0
          ? `精准重考当前 ${weakNodes.length} 项薄弱节点，脱稿流畅应答即自动移出雷达。`
          : "当前薄弱雷达已清零！先跑一轮抽考，卡壳题会自动沉淀到这里。",
        meta: `${weakNodes.length} 项待复测`,
        disabled: weakNodes.length === 0,
      },
      {
        id: "all",
        kicker: "FULL 12-WEEK STRESS",
        title: "全 12 周随机高压模拟",
        desc: `覆盖后端底座、混合检索、Redis/ARQ、受控 Agent、2026 真题补漏全量 ${nodes.length} 篇题库。`,
        meta: `${nodes.length} 题池`,
        disabled: false,
      }
    );

    if (selectedScope === "weak" && weakNodes.length === 0) selectedScope = "mastered";

    const modes = [
      {
        id: "deep_drill",
        kicker: "DEFAULT · TRUE GRILLING",
        title: "单点三层连环深挖",
        desc: "模拟真实字节/腾讯一面：死磕 1 个高价值节点，连续追问 一面→二面→三面 + 同题代码找茬！",
      },
      {
        id: "project_stress",
        kicker: `ISSUELENS · ${stressCount} STRESS TESTS`,
        title: "8 道项目压测专场",
        desc: "专攻简历 50% 录用率命门：随机抽取 4 道 IssueLens 真实项目压测题，附 STAR 采分骨架。",
      },
      {
        id: "cross_chapter",
        kicker: "BREADTH SCAN",
        title: "跨章高压扫盲",
        desc: "4 道不同章节高频考点快速切换，适合考前全栈广度扫雷。",
      },
    ];

    root.innerHTML = `
      <div class="container-wide">
        <section class="mock-hero anim-rise">
          <div class="mock-hero-copy">
            <span class="eyebrow mono" style="color:var(--violet);">ANTI-SELF-DECEPTION MOCK STUDIO · V8</span>
            <h1 class="hero-headline" style="font-size:32px;margin-bottom:10px;">大厂连环拷打 · 反自嗨模拟面试官</h1>
            <p class="mock-hero-sub">
              支持<strong>单点三层连环深挖</strong>与<strong>8 道 IssueLens 项目压测专场</strong>；内置<strong>脱稿门禁</strong>（翻牌前未口述或键入 ≥12 字将锁定「流畅秒答」）与零费用语音转文字，彻底堵死“看一眼答案以为自己会”的假会漏洞。
            </p>
          </div>
          <div class="mock-hero-stat">
            <div class="mhs-item">
              <span class="mono mhs-num" style="color:${weakNodes.length > 0 ? "var(--rose)" : "var(--sage)"};">${weakNodes.length}</span>
              <span class="mhs-lbl">待复测薄弱项</span>
            </div>
            <div class="mhs-div"></div>
            <div class="mhs-item">
              <span class="mono mhs-num" style="color:var(--cobalt);">${history.length}</span>
              <span class="mhs-lbl">累计模拟场次</span>
            </div>
          </div>
        </section>

        <!-- Mode Selector -->
        <section class="mock-scope-section anim-rise" style="margin-bottom:18px;">
          <div class="sec-head" style="margin-bottom:12px;">
            <h2 class="sec-title" style="font-size:18.5px;">第一步 · 选择拷打模式</h2>
            <span class="sec-sub mono">支持 Space 翻牌 · 1/2/3 快捷自评 · 语音口述</span>
          </div>
          <div class="mock-mode-grid" role="radiogroup" aria-label="模拟面试拷打模式">
            ${modes
              .map(
                (m) => `
              <button type="button" role="radio" aria-checked="${sessionMode === m.id ? "true" : "false"}" tabindex="${sessionMode === m.id ? "0" : "-1"}" class="mock-mode-card ${sessionMode === m.id ? "active" : ""}" data-mock-mode="${m.id}">
                <span class="mono msc-kicker">${escapeHtml(m.kicker)}</span>
                <strong class="msc-title">${escapeHtml(m.title)}</strong>
                <p class="msc-desc">${escapeHtml(m.desc)}</p>
              </button>`
              )
              .join("")}
          </div>
        </section>

        <!-- Scope Selection Cards (hidden when project_stress mode is chosen) -->
        <section class="mock-scope-section anim-rise">
          ${
            sessionMode !== "project_stress"
              ? `
            <div class="sec-head" style="margin-bottom:12px;">
              <h2 class="sec-title" style="font-size:18.5px;">第二步 · 选择抽考题池范围</h2>
              <span class="sec-sub mono">180s 倒计时 · 反自嗨门禁已开启</span>
            </div>
            <div class="mock-scope-grid ${scopes.length === 4 ? "cols-4" : "cols-3"}" role="radiogroup" aria-label="模拟面试抽考范围">
              ${scopes
                .map(
                  (sc) => `
                <button type="button" role="radio" aria-checked="${selectedScope === sc.id ? "true" : "false"}" tabindex="${selectedScope === sc.id ? "0" : "-1"}" class="mock-scope-card ${selectedScope === sc.id ? "active" : ""}" data-mock-scope="${sc.id}" ${sc.disabled ? "disabled" : ""}>
                  <div class="msc-top mono">
                    <span>${escapeHtml(sc.kicker)}</span>
                    <span class="msc-meta">${escapeHtml(sc.meta)}</span>
                  </div>
                  <strong class="msc-title">${escapeHtml(sc.title)}</strong>
                  <p class="msc-desc">${escapeHtml(sc.desc)}</p>
                </button>`
                )
                .join("")}
            </div>`
              : `<div class="mock-stress-preview">
                   <span class="mono" style="font-size:11px;font-weight:700;color:var(--amber);">ISSUELENS PROJECT DEFENSE · 8 道核心项目压测题已接入</span>
                   <p style="margin:6px 0 0;font-size:13.5px;color:var(--ink-secondary);line-height:1.68;">
                     每轮随机抽取 4 道必问项目压测题（防套壳无 LLM 基线、时间切分防数据泄露、幻觉与版本可靠性门禁、1000 仓库 50 QPS 扩容、工具失控与 30s 超时熔断、自研 FSM 选型、Bad Case Trace 复盘、FastAPI+ARQ 异步坑与 EXPLAIN），自带 1 对 1 STAR 采分点与对应精读节点直达！
                   </p>
                 </div>`
          }

          <div class="mock-launch-bar">
            <div class="mlb-meta">
              ${
                sessionMode === "project_stress"
                  ? `<span class="mlb-pill mono">STAR 量化骨架</span><span class="mlb-pill mono">4 道随机压测</span><span class="mlb-pill rose mono">防自嗨脱稿门禁</span>`
                  : sessionMode === "deep_drill"
                    ? `<span class="mlb-pill mono">同节点 Tier 1→2→3 连环追问</span><span class="mlb-pill rose mono">+ 同题代码找茬</span><span class="mlb-pill mono">防自嗨脱稿门禁</span>`
                    : `<span class="mlb-pill mono">Q1 一面基础</span><span class="mlb-pill mono">Q2 二面深挖</span><span class="mlb-pill mono">Q3 三面事故</span><span class="mlb-pill rose mono">Q4 代码找茬</span>`
              }
            </div>
            <button type="button" class="btn-solid mock-start-btn" id="btn-start-mock">开始 3 分钟连环拷打 →</button>
          </div>
        </section>

        <!-- Bottom 2-Column Dashboard: Weak-Node Radar + Mock History -->
        <section class="mock-dash-grid">
          <div class="paper-panel">
            <div class="sec-head" style="margin-bottom:12px;">
              <h2 class="sec-title" style="font-size:18.5px;">薄弱复测雷达</h2>
              <span class="sec-sub mono" style="color:${weakNodes.length > 0 ? "var(--rose)" : "var(--sage)"};">${weakNodes.length > 0 ? `${weakNodes.length} 项待清零` : "已清零 ✓"}</span>
            </div>
            ${
              weakNodes.length === 0
                ? `<div class="mock-empty-box">
                     <strong style="color:var(--sage);">当前无待复测薄弱项</strong>
                     <p>开启一轮 3 分钟连环拷打，任何自评为「有点卡壳」或「不会」的知识点都会自动沉淀在这里。</p>
                   </div>`
                : `<div class="weak-radar-list">
                     ${weakNodes
                       .map(
                         (n) => `
                       <div class="weak-row">
                         <div class="weak-row-main">
                           <span class="mono weak-code">${escapeHtml(n.week)} · ${escapeHtml(n.code)}</span>
                           <strong class="weak-title">${escapeHtml(n.title)}</strong>
                         </div>
                         <div class="weak-row-actions">
                           <button type="button" class="pill-action" data-weak-open="${escapeHtml(n.id)}">分屏精读 →</button>
                           <button type="button" class="pill-action ok" data-weak-clear="${escapeHtml(n.id)}">✓ 标记攻克</button>
                         </div>
                       </div>`
                       )
                       .join("")}
                   </div>`
            }
          </div>

          <div class="paper-panel">
            <div class="sec-head" style="margin-bottom:12px;">
              <h2 class="sec-title" style="font-size:18.5px;">历史模拟面试战绩</h2>
              <span class="sec-sub mono">持久化本地记录</span>
            </div>
            ${
              history.length === 0
                ? `<div class="mock-empty-box">
                     <strong>还没有模拟面试记录</strong>
                     <p>完成第一轮抽考后，这里会记录你的得分走势、用时与流畅/卡壳分布。</p>
                   </div>`
                : `<div class="mock-history-list">
                     ${history
                       .slice(0, 8)
                       .map((h) => {
                         const scoreTone = h.score >= 80 ? "sage" : h.score >= 60 ? "amber" : "rose";
                         return `
                         <div class="mh-row">
                           <div>
                             <div class="mh-top">
                               <strong>${escapeHtml(scopeLabel(h.scope))}</strong>
                               <span class="mono mh-at">${escapeHtml(h.at || "")}</span>
                             </div>
                             <div class="mono mh-sub">
                               用时 ${formatClock(h.durationSeconds || 0)} · 流畅 ${h.fluent ?? 0} · 卡壳 ${h.stumbled ?? 0} · 不会 ${h.failed ?? 0}
                             </div>
                           </div>
                           <span class="mh-score ${scoreTone} mono">${h.score} 分</span>
                         </div>`;
                       })
                       .join("")}
                   </div>`
            }
          </div>
        </section>
      </div>
    `;

    const modeBtns = Array.from(root.querySelectorAll("[data-mock-mode]"));
    modeBtns.forEach((btn, idx) => {
      btn.addEventListener("click", () => {
        sessionMode = btn.dataset.mockMode;
        renderLobby();
      });
      btn.addEventListener("keydown", (e) => {
        let nextIdx = -1;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") nextIdx = (idx + 1) % modeBtns.length;
        else if (e.key === "ArrowLeft" || e.key === "ArrowUp") nextIdx = (idx - 1 + modeBtns.length) % modeBtns.length;
        else if (e.key === "Home") nextIdx = 0;
        else if (e.key === "End") nextIdx = modeBtns.length - 1;
        if (nextIdx >= 0) {
          e.preventDefault();
          sessionMode = modeBtns[nextIdx].dataset.mockMode;
          renderLobby();
          root.querySelector(`[data-mock-mode="${sessionMode}"]`)?.focus();
        }
      });
    });

    const scopeBtns = Array.from(root.querySelectorAll("[data-mock-scope]"));
    const enabledScopes = scopeBtns.filter((b) => !b.disabled);
    const selectScopeBtn = (btn) => {
      if (!btn || btn.disabled) return;
      selectedScope = btn.dataset.mockScope;
      scopeBtns.forEach((b) => {
        const act = b.dataset.mockScope === selectedScope;
        b.classList.toggle("active", act);
        b.setAttribute("aria-checked", act ? "true" : "false");
        b.setAttribute("tabindex", act ? "0" : "-1");
      });
    };
    scopeBtns.forEach((btn) => {
      btn.addEventListener("click", () => selectScopeBtn(btn));
      btn.addEventListener("keydown", (e) => {
        const curPos = enabledScopes.indexOf(btn);
        if (curPos < 0) return;
        let nextPos = -1;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") nextPos = (curPos + 1) % enabledScopes.length;
        else if (e.key === "ArrowLeft" || e.key === "ArrowUp") nextPos = (curPos - 1 + enabledScopes.length) % enabledScopes.length;
        else if (e.key === "Home") nextPos = 0;
        else if (e.key === "End") nextPos = enabledScopes.length - 1;
        if (nextPos >= 0) {
          e.preventDefault();
          selectScopeBtn(enabledScopes[nextPos]);
          enabledScopes[nextPos].focus();
        }
      });
    });

    root.querySelector("#btn-start-mock")?.addEventListener("click", beginSession);
    root.querySelectorAll("[data-weak-open]").forEach((btn) => {
      btn.addEventListener("click", () => actions.openNote(btn.dataset.weakOpen));
    });
    root.querySelectorAll("[data-weak-clear]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (btn.disabled) return;
        btn.disabled = true;
        const ok = await actions.removeWeakNode(btn.dataset.weakClear);
        if (myEpoch !== mountEpoch || phase !== "lobby") return;
        if (ok) renderLobby();
        else if (btn.isConnected) btn.disabled = false;
      });
    });
  };

  const renderActive = () => {
    const q = deck[currentIdx];
    if (!q) {
      finishSession();
      return;
    }
    const r = 24;
    const c = 2 * Math.PI * r;
    const ratio = Math.max(0, Math.min(1, remainingSec / TOTAL_SECONDS));
    const clockCol = remainingSec <= 20 ? "var(--rose)" : remainingSec <= 60 ? "var(--amber)" : "var(--cobalt)";
    const fluentGated = revealed && preRevealDraftLen < MIN_DRAFT_CHARS && !gateOverride;

    root.innerHTML = `
      <div class="container-wide mock-arena-wrap">
        <!-- Top Telemetry Bar -->
        <div class="mock-telemetry-bar">
          <div class="mock-clock-box ${remainingSec <= 20 ? "danger" : remainingSec <= 60 ? "warn" : ""}" id="mock-clock-box">
            <svg class="mock-clock-svg" viewBox="0 0 60 60" aria-hidden="true">
              <circle class="ring-bg" cx="30" cy="30" r="${r}" style="stroke-width:4.5;"></circle>
              <circle id="mock-clock-ring" class="ring-fg" cx="30" cy="30" r="${r}" style="stroke-width:4.5;stroke:${clockCol};stroke-dasharray:${c.toFixed(1)};stroke-dashoffset:${(c * (1 - ratio)).toFixed(1)};"></circle>
            </svg>
            <div>
              <div class="mono mock-clock-num" id="mock-clock-text">${formatClock(remainingSec)}</div>
              <div class="mock-clock-sub" id="mock-clock-sub">倒计时 · ${paused ? "已暂停" : "进行中"}</div>
            </div>
          </div>

          <div class="mock-step-dots" aria-label="答题进度">
            ${deck
              .map((item, i) => {
                const ans = answers[i];
                const cls = i === currentIdx ? "current" : ans ? `done-${ans.rating}` : "pending";
                const lbl = sessionMode === "deep_drill" && i < 3 ? `L${i + 1}` : `Q${i + 1}`;
                return `<span class="mock-dot ${cls} mono">${lbl}</span>`;
              })
              .join("")}
          </div>

          <div class="mock-arena-ctrls">
            <button type="button" class="pill-action" id="btn-mock-pause">${paused ? "继续计时" : "暂停"}</button>
            ${answers.length > 0 ? `<button type="button" class="pill-action" id="btn-mock-finish-early">提前交卷</button>` : ""}
            <button type="button" class="pill-action" id="btn-mock-exit">退出</button>
          </div>
        </div>

        ${
          sessionMode === "deep_drill"
            ? `<div class="mock-drill-ladder mono">
                 <span>单点连环深挖中 · <strong>${escapeHtml(deck[0]?.nodeWeek || "")} ${escapeHtml(deck[0]?.nodeCode || "")} ${escapeHtml((deck[0]?.nodeTitle || "").slice(0, 34))}</strong></span>
                 <span>${currentIdx < 3 ? `正在连追第 ${currentIdx + 1}/3 层（一面→二面→三面）` : "终局代码找茬验收"}</span>
               </div>`
            : ""
        }

        <div class="mock-timeout-banner" id="mock-timeout-banner" role="status" aria-live="polite" ${timedOut ? "" : "hidden"}>
          <strong>3 分钟倒计时已到！</strong> 你可以完成本题自评后交卷，系统会自动记录真实用时与薄弱点。
        </div>

        <!-- Question Arena Card -->
        <article class="mock-q-card anim-rise">
          <div class="mock-q-head">
            <span class="boss-tier-badge ${q.tone} mono">${escapeHtml(q.badge)}</span>
            <span class="mono mock-q-node">${escapeHtml(q.nodeWeek)} · ${escapeHtml(q.nodeCode)} · ${escapeHtml(q.nodeTitle)}</span>
          </div>

          <h2 class="mock-q-prompt">${fmtRichText(q.prompt)}</h2>

          ${q.scenario ? `<div class="mock-q-scenario">${renderParagraphs(q.scenario)}</div>` : ""}

          ${
            q.buggyCode
              ? `<div class="code-card" style="margin:16px 0;">
                   <div class="code-card-head mono">
                     <span>待审查生产隐患代码（请先口述问题根因与修法）</span>
                     <span>${escapeHtml((q.lang || "python").toUpperCase())}</span>
                   </div>
                   <pre><code>${highlightCode(q.buggyCode, q.lang || "python")}</code></pre>
                 </div>`
              : ""
          }

          ${
            !revealed
              ? `<div class="mock-think-box">
                   ${
                     q.hint
                       ? `<details class="drill-hint" style="margin-bottom:14px;">
                            <summary>卡壳了？查看一句温和提示（不剧透答案）</summary>
                            <div class="drill-body">${renderParagraphs(q.hint)}</div>
                          </details>`
                       : ""
                   }
                   <div class="field" style="margin-bottom:14px;">
                     <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
                       <label class="field-lbl" for="mock-recall-draft" style="margin:0;">防自嗨脱稿速记（≥12 字自动解锁「流畅秒答」并核对采分点命中率）</label>
                       ${
                         SpeechAPI
                           ? `<button type="button" class="pill-action ${voiceListening ? "ok" : ""}" id="btn-mock-voice">${voiceListening ? "⏹ 停止语音识别..." : "🎙️ 开口口述转文字"}</button>`
                           : ""
                       }
                     </div>
                     <textarea id="mock-recall-draft" rows="3" placeholder="先敲下或语音口述 2–3 句核心机制、边界与项目量化数据，例如：量纲不同 / RRF k=60 / xmin xmax / Lua 原子删锁...">${escapeHtml(recallDraft)}</textarea>
                     <div class="mono" style="font-size:11px;color:var(--ink-muted);margin-top:4px;display:flex;justify-content:space-between;">
                       <span id="mock-draft-counter">当前已写 ${recallDraft.trim().length} / ${MIN_DRAFT_CHARS} 字${recallDraft.trim().length >= MIN_DRAFT_CHARS ? " ✓ 已解锁流畅秒答" : "（未满 12 字翻牌后将触发防自嗨门禁）"}</span>
                       <span>快捷键：Space 翻牌</span>
                     </div>
                   </div>
                   <div class="mock-think-row">
                     <span class="mock-think-tip">请用 30–45 秒脱稿作答，讲清底层机制与项目数据后再核对：</span>
                     <button type="button" class="btn-solid" id="btn-mock-reveal">揭示面试官采分点与解析 →</button>
                   </div>
                 </div>`
              : (() => {
                  const draftClean = recallDraft.trim().toLowerCase();
                  const EN_STOP = new Set([
                    "in", "on", "of", "to", "is", "vs", "or", "by", "at", "as", "an", "if",
                    "no", "do", "up", "id", "it", "be", "we", "so", "for", "and", "the", "not",
                  ]);
                  const ZH_STOP = new Set([
                    "的", "了", "和", "与", "在", "中", "后", "为", "防", "用", "把", "被",
                    "将", "对", "是", "有", "及", "或", "以", "从", "到", "等", "这", "那",
                    "一", "个", "不", "会", "可", "能", "给", "出", "做", "去", "让", "使",
                  ]);
                  const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
                  const extractDomainTokens = (text) => {
                    const low = String(text || "").toLowerCase();
                    const ascii = (low.match(/[a-z0-9_+#.=/-]{2,}/g) || []).filter(
                      (t) => !EN_STOP.has(t) && /[a-z0-9]/.test(t)
                    );
                    const zhRuns = low.match(/[\u4e00-\u9fa5]{2,}/g) || [];
                    const zhBigrams = [];
                    for (const run of zhRuns) {
                      for (let i = 0; i < run.length - 1; i += 1) {
                        const a = run[i];
                        const b = run[i + 1];
                        if (!ZH_STOP.has(a) && !ZH_STOP.has(b)) zhBigrams.push(a + b);
                      }
                    }
                    return { ascii, zhBigrams };
                  };
                  const hitFlags = (q.keyPoints || []).map((kp) => {
                    if (!draftClean) return null;
                    const { ascii, zhBigrams } = extractDomainTokens(kp);
                    const asciiHit = ascii.some((tok) => {
                      const re = new RegExp(`(^|[^a-z0-9_])${escapeRe(tok)}([^a-z0-9_]|$)`, "i");
                      return re.test(draftClean);
                    });
                    if (asciiHit) return true;
                    const zhHits = zhBigrams.filter((bg) => draftClean.includes(bg));
                    return zhHits.length >= (zhBigrams.length >= 4 ? 2 : 1);
                  });
                  const hitCnt = hitFlags.filter((x) => x === true).length;
                  return `<div class="mock-reveal-panel anim-rise">
                   ${
                     draftClean && q.keyPoints && q.keyPoints.length > 0
                       ? `<div class="mock-match-bar mono">
                            <span>脱稿关键词核对：命中 <strong style="color:${hitCnt >= Math.ceil(q.keyPoints.length / 2) ? "var(--sage)" : "var(--rose)"};">${hitCnt} / ${q.keyPoints.length}</strong> 项核心采分点</span>
                            <span style="color:var(--ink-muted);">你的速记：「${escapeHtml(recallDraft.trim().slice(0, 56))}${recallDraft.trim().length > 56 ? "…" : ""}」</span>
                          </div>`
                       : ""
                   }
                   ${
                     q.keyPoints && q.keyPoints.length > 0
                       ? `<div class="boss-kp-row" style="margin-bottom:12px;">
                            ${q.keyPoints
                              .map((kp, ki) => {
                                const fl = hitFlags[ki];
                                const cls = fl === true ? "boss-kp-chip hit" : fl === false ? "boss-kp-chip miss" : "boss-kp-chip";
                                const pre = fl === true ? "✓ " : fl === false ? "✗ 漏答：" : "";
                                return `<span class="${cls}">${pre}${escapeHtml(kp)}</span>`;
                              })
                              .join("")}
                          </div>`
                       : ""
                   }
                   <div class="boss-answer" style="margin-bottom:14px;">
                     ${renderParagraphs(q.answer)}
                   </div>

                   ${
                     !draftClean
                       ? `<label class="field" style="margin-bottom:10px;">
                            <span class="field-lbl">补充你的口述草稿（选填：填完可直接请 AI 面试官逐句打分 &amp; 生成二面反问）</span>
                            <textarea id="mock-revealed-draft" rows="2" placeholder="敲下 2–3 句你的真实作答思路，再点下方批改或复制给反重力..."></textarea>
                          </label>`
                       : ""
                   }
                   <div class="mock-ai-toolbar">
                     ${actions.isAcpAvailable?.() ? `<button type="button" class="btn-solid" style="padding:7.5px 13px;font-size:12.5px;" id="btn-mock-acp-grade">⚡ 本机反重力 (ACP) 实时批改 &amp; 追问</button>` : ""}
                     <button type="button" class="pill-action" id="btn-mock-copy-agy">📋 复制给反重力订阅深度追问（0 费用）</button>
                     <button type="button" class="pill-action" id="btn-mock-ai-grade">✨ 可选 AI 面试官逐句批改 &amp; 二面反问</button>
                     ${q.nodeId ? `<button type="button" class="pill-action" id="btn-mock-open-node">精读关联节点 →</button>` : ""}
                   </div>
                   <div class="mock-ai-grade-box" id="mock-ai-grade-box" hidden></div>

                   ${
                     gateWarnVisible && fluentGated
                       ? `<div class="mock-gate-alert" role="alert">
                            <div>
                              <strong>防自嗨门禁已拦截：</strong>你在翻牌前未留下脱稿记录（&lt;${MIN_DRAFT_CHARS} 字）。看一眼答案觉得“我也知道”是实习面试最大杀手，建议诚实选「有点卡壳」进入 48h 复测。
                            </div>
                            <button type="button" class="pill-action" id="btn-mock-override-gate">我确已脱稿完整口述，解锁流畅秒答</button>
                          </div>`
                       : ""
                   }

                   <div class="mock-rate-label" style="margin-top:16px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;">
                     <span>如实自评本题口述表现（决定是否写入薄弱复测雷达）：</span>
                     <span class="mono" style="font-size:11px;color:var(--ink-muted);">快捷键：1 流畅 · 2 卡壳 · 3 不会</span>
                   </div>
                   <div class="mock-rate-grid">
                     <button type="button" class="mock-rate-btn fluent ${fluentGated ? "gated" : ""}" data-rate="fluent">
                       <strong>${fluentGated ? "🔒 流畅秒答" : "流畅秒答"}</strong>
                       <span>${fluentGated ? `翻牌前需脱稿 ≥${MIN_DRAFT_CHARS} 字解锁` : "核心原理与数据讲清 · 移出薄弱雷达"}</span>
                     </button>
                     <button type="button" class="mock-rate-btn stumbled" data-rate="stumbled">
                       <strong>有点卡壳</strong>
                       <span>大方向对但细节含糊 · 加入薄弱复测</span>
                     </button>
                     <button type="button" class="mock-rate-btn failed" data-rate="failed">
                       <strong>不会 / 漏关键点</strong>
                       <span>需要重新精读 · 标红重点复测</span>
                     </button>
                   </div>
                 </div>`;
                })()
          }
        </article>
      </div>
    `;

    root.querySelector("#mock-recall-draft")?.addEventListener("input", (e) => {
      recallDraft = e.target.value;
      const cntEl = root.querySelector("#mock-draft-counter");
      if (cntEl) {
        const len = recallDraft.trim().length;
        cntEl.textContent = `当前已写 ${len} / ${MIN_DRAFT_CHARS} 字${len >= MIN_DRAFT_CHARS ? " ✓ 已解锁流畅秒答" : "（未满 12 字翻牌后将触发防自嗨门禁）"}`;
      }
    });
    root.querySelector("#mock-revealed-draft")?.addEventListener("input", (e) => {
      recallDraft = e.target.value;
    });
    const syncVoiceBtn = () => {
      const vb = root.querySelector("#btn-mock-voice");
      if (!vb) return;
      vb.classList.toggle("ok", voiceListening);
      vb.textContent = voiceListening ? "⏹ 停止语音识别..." : "🎙️ 开口口述转文字";
    };
    root.querySelector("#btn-mock-voice")?.addEventListener("click", () => {
      if (!SpeechAPI) return;
      if (voiceListening) {
        stopSpeechRec();
        voiceListening = false;
        syncVoiceBtn();
        return;
      }
      try {
        const rec = new SpeechAPI();
        rec.lang = "zh-CN";
        rec.continuous = true;
        rec.interimResults = false;
        rec.onresult = (ev) => {
          if (myEpoch !== mountEpoch || phase !== "active" || revealed) return;
          let delta = "";
          for (let i = ev.resultIndex || 0; i < ev.results.length; i += 1) {
            if (ev.results[i].isFinal) delta += ev.results[i][0]?.transcript || "";
          }
          if (!delta) return;
          const ta = root.querySelector("#mock-recall-draft");
          const curVal = (ta ? ta.value : recallDraft).trim();
          recallDraft = curVal ? `${curVal} ${delta}` : delta;
          if (ta) {
            ta.value = recallDraft;
            ta.dispatchEvent(new Event("input"));
          }
        };
        rec.onerror = () => {
          if (myEpoch !== mountEpoch || phase !== "active" || revealed) return;
          voiceListening = false;
          stopSpeechRec();
          actions.toast?.("语音识别不可用，请检查麦克风权限或直接打字");
          syncVoiceBtn();
        };
        rec.onend = () => {
          if (myEpoch !== mountEpoch || phase !== "active" || revealed) return;
          voiceListening = false;
          activeSpeechRec = null;
          syncVoiceBtn();
        };
        activeSpeechRec = rec;
        voiceListening = true;
        rec.start();
        syncVoiceBtn();
      } catch {
        voiceListening = false;
        actions.toast?.("浏览器暂未开放语音识别权限，请直接打字速记");
        syncVoiceBtn();
      }
    });
    root.querySelector("#btn-mock-pause")?.addEventListener("click", (e) => {
      paused = !paused;
      e.currentTarget.textContent = paused ? "继续计时" : "暂停";
      const subEl = root.querySelector("#mock-clock-sub");
      if (subEl) subEl.textContent = `倒计时 · ${paused ? "已暂停" : "进行中"}`;
    });
    root.querySelector("#btn-mock-finish-early")?.addEventListener("click", finishSession);
    root.querySelector("#btn-mock-exit")?.addEventListener("click", () => {
      stopTimer();
      unbindKeys();
      stopSpeechRec();
      voiceListening = false;
      phase = "lobby";
      render();
    });
    root.querySelector("#btn-mock-reveal")?.addEventListener("click", triggerReveal);
    root.querySelector("#btn-mock-override-gate")?.addEventListener("click", () => {
      gateOverride = true;
      gateWarnVisible = false;
      renderActive();
      actions.toast?.("已解锁「流畅秒答」，请如实评估本题");
    });
    root.querySelector("#btn-mock-open-node")?.addEventListener("click", () => {
      stopTimer();
      unbindKeys();
      stopSpeechRec();
      actions.openNote(q.nodeId);
    });
    root.querySelector("#btn-mock-acp-grade")?.addEventListener("click", () => {
      actions.openAcpDrawer?.({
        fresh: true,
        nodeId: q.nodeId,
        title: `${q.nodeWeek} · ${q.nodeCode} ${q.nodeTitle}`,
        initialPrompt: buildAntigravityMockGradePrompt(q, recallDraft.trim(), { acpReadOnly: true }),
        displayPrompt: `【本机反重力实时批改 & 追问】${q.prompt}`,
        autoSend: true,
      });
    });
    root.querySelector("#btn-mock-copy-agy")?.addEventListener("click", () => {
      actions.copyText?.(
        buildAntigravityMockGradePrompt(q, recallDraft.trim()),
        "✓ 已复制面试批改 Prompt！粘贴到反重力即可深度追问并回写薄弱点"
      );
    });
    root.querySelector("#btn-mock-ai-grade")?.addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const box = root.querySelector("#mock-ai-grade-box");
      if (!recallDraft.trim()) {
        actions.toast?.("请先在上方草稿框里敲下 2–3 句你的口述要点，或点左侧按钮直接粘贴到反重力追问");
        root.querySelector("#mock-revealed-draft")?.focus();
        return;
      }
      if (!actions.apiPost || !box) return;
      btn.disabled = true;
      btn.textContent = "正在调用面试官逐句批改...";
      try {
        const out = await actions.apiPost("/api/mock/ai-grade", {
          question: q.prompt,
          answer: q.answer,
          keyPoints: q.keyPoints || [],
          draft: recallDraft.trim(),
        });
        const g = out.grade || {};
        box.hidden = false;
        box.innerHTML = `
          <div class="mag-top mono">
            <span>AI 面试官实战评分：<strong style="color:${Number(g.score || 0) >= 80 ? "var(--sage)" : "var(--amber)"};">${escapeHtml(String(g.score ?? "--"))} / 100</strong></span>
            <span>判定：${escapeHtml(g.verdict || "")}</span>
          </div>
          ${g.strengths ? `<p><strong>答对亮点：</strong>${escapeHtml(g.strengths)}</p>` : ""}
          ${g.gaps ? `<p><strong>扣分与漏洞：</strong>${escapeHtml(g.gaps)}</p>` : ""}
          ${g.followupQuestion ? `<div class="mag-follow"><strong>现场二面追问：</strong>${escapeHtml(g.followupQuestion)}${g.followupHint ? `<div class="mag-hint">满分方向：${escapeHtml(g.followupHint)}</div>` : ""}</div>` : ""}
        `;
      } catch (err) {
        box.hidden = false;
        box.innerHTML = `<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;"><span>${escapeHtml(err.message || "未配置可选 AI Key")}</span><button type="button" class="pill-action" id="btn-open-ai-settings">去配置可选 Key →</button></div>`;
        box.querySelector("#btn-open-ai-settings")?.addEventListener("click", () => actions.openQuickCapture?.({ tab: "settings" }));
      } finally {
        btn.disabled = false;
        btn.textContent = "✨ 可选 AI 面试官逐句批改 & 二面反问";
      }
    });
    root.querySelectorAll("[data-rate]").forEach((btn) => {
      btn.addEventListener("click", () => submitRating(btn.dataset.rate));
    });
  };

  const renderDebrief = () => {
    const score = lastSavedEntry?.score ?? computeScoreFromRatings(answers);
    const dur = lastSavedEntry?.durationSeconds ?? Math.max(1, TOTAL_SECONDS - remainingSec);
    const fluentCnt = lastSavedEntry?.fluent ?? answers.filter((a) => a.rating === "fluent").length;
    const stumbledCnt = lastSavedEntry?.stumbled ?? answers.filter((a) => a.rating === "stumbled").length;
    const failedCnt = lastSavedEntry?.failed ?? answers.filter((a) => a.rating === "failed").length;
    const scoreColor = score >= 80 ? "var(--sage)" : score >= 60 ? "var(--amber)" : "var(--rose)";
    const verdict =
      score >= 85
        ? "大厂面试直通水准！底层机制与工程量化都非常扎实。"
        : score >= 60
          ? "主线清晰，但还有几处细节卡壳——已自动写入薄弱雷达，点击下方卡片精准补齐。"
          : "这 3 分钟血赚！提前暴露真实盲区比在面试现场卡壳强 100 倍，逐篇精读就能迅速清零。";

    const r = 42;
    const c = 2 * Math.PI * r;
    const offset = c * (1 - Math.max(0, Math.min(100, score)) / 100);

    root.innerHTML = `
      <div class="container-wide mock-arena-wrap">
        <section class="paper-panel mock-debrief-hero anim-rise">
          <div class="debrief-ring-wrap">
            <svg viewBox="0 0 100 100" aria-hidden="true">
              <circle class="ring-bg" cx="50" cy="50" r="${r}" style="stroke-width:7;"></circle>
              <circle class="ring-fg" cx="50" cy="50" r="${r}" style="stroke-width:7;stroke:${scoreColor};stroke-dasharray:${c.toFixed(1)};stroke-dashoffset:${offset.toFixed(1)};"></circle>
            </svg>
            <div class="debrief-ring-txt mono">
              <strong style="color:${scoreColor};">${score}</strong>
              <small>/ 100</small>
            </div>
          </div>

          <div style="min-width:0;flex:1;">
            <span class="eyebrow mono" style="color:${scoreColor};">${saving ? "正在保存本轮战绩..." : "MOCK INTERVIEW DEBRIEF · 已持久化"}</span>
            <h1 class="hero-headline" style="font-size:26px;margin-bottom:8px;">本轮连环拷打复盘报告</h1>
            <p style="margin:0 0 14px;font-size:14.5px;color:var(--ink-secondary);line-height:1.72;">${escapeHtml(verdict)}</p>
            <div class="debrief-stats mono">
              <span>用时 ${formatClock(dur)}</span>
              <span style="color:var(--sage);">流畅 ${fluentCnt}</span>
              <span style="color:var(--amber);">卡壳 ${stumbledCnt}</span>
              <span style="color:var(--rose);">不会 ${failedCnt}</span>
            </div>
          </div>
        </section>

        <section class="paper-panel anim-rise" style="margin-top:20px;">
          <div class="sec-head" style="margin-bottom:14px;">
            <h2 class="sec-title" style="font-size:18.5px;">逐题表现与薄弱点直达</h2>
            <span class="sec-sub mono">卡壳 / 不会的考点已写入薄弱复测雷达</span>
          </div>
          <div class="debrief-list">
            ${answers
              .map((a) => {
                const badgeTxt = a.rating === "fluent" ? "✓ 流畅秒答" : a.rating === "stumbled" ? "~ 有点卡壳 · 已入雷达" : "✕ 不会 · 重点复测";
                return `
                <div class="debrief-item ${a.rating}">
                  <div style="min-width:0;flex:1;">
                    <div class="debrief-item-top mono">
                      <span>${escapeHtml(a.question.badge)}</span>
                      <span class="debrief-tag ${a.rating}">${badgeTxt}</span>
                    </div>
                    <div class="debrief-item-q">${fmtRichText(a.question.prompt)}</div>
                    <div class="debrief-item-node mono">${escapeHtml(a.question.nodeWeek)} · ${escapeHtml(a.question.nodeCode)} ${escapeHtml(a.question.nodeTitle)}</div>
                  </div>
                  <button type="button" class="pill-action" data-debrief-open="${escapeHtml(a.question.nodeId)}">进入分屏精读 →</button>
                </div>`;
              })
              .join("")}
          </div>

          <div class="debrief-actions">
            <button type="button" class="btn-solid" id="btn-debrief-again">再来一轮连环拷打 →</button>
            <button type="button" class="btn-outline" id="btn-debrief-lobby">返回面试官大厅与薄弱雷达</button>
          </div>
        </section>
      </div>
    `;

    root.querySelectorAll("[data-debrief-open]").forEach((btn) => {
      btn.addEventListener("click", () => actions.openNote(btn.dataset.debriefOpen));
    });
    root.querySelector("#btn-debrief-again")?.addEventListener("click", beginSession);
    root.querySelector("#btn-debrief-lobby")?.addEventListener("click", () => {
      phase = "lobby";
      render();
    });
  };

  function render() {
    if (phase === "lobby") renderLobby();
    else if (phase === "active") renderActive();
    else renderDebrief();
  }

  render();
}
