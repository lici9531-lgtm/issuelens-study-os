/**
 * IssueLens 研习手账 V4 — Flagship Home Centerpieces:
 * 1. Live End-to-End Issue Request Trace Simulator across all 7 Architecture Layers
 * 2. 4-Axis Engineering Capability Radar SVG (computed live from 142 nodes)
 * 3. 12-Week Real Learning Activity Heatmap + 48h Blind-Review SRS Queue
 * Zero timer leaks: call cleanupTraceSim() on route switch.
 */

let traceTimerId = null;

export function cleanupTraceSim() {
  if (traceTimerId) {
    clearInterval(traceTimerId);
    traceTimerId = null;
  }
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function prefersReducedMotion() {
  return typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
}

export const TRACE_SCENARIOS = [
  {
    id: "badcase-2144",
    label: "Bad Case #1 · 2.14.4 逆转",
    requestTag: 'POST /api/triage  { repo: "pydantic/pydantic", issue: "#new", ver: "2.14.4" }',
    hops: [
      {
        layerId: "arch-gateway",
        latencyMs: 0.8,
        status: "200 VALID",
        tone: "sage",
        headline: "Pydantic v2 Rust 入口校验 & 正则信号提取",
        payload: "extract_signals() -> exc='PydanticSchemaGenerationError', ver='2.14.4' (已从 FTS 强绑剥离)",
        noteId: "kp-2.1.1",
      },
      {
        layerId: "arch-storage",
        latencyMs: 3.2,
        status: "UPSERT OK",
        tone: "cobalt",
        headline: "PostgreSQL 幂等落库 & B+Tree 覆盖索引查询",
        payload: "INSERT INTO issues ... ON CONFLICT (repo, number) DO UPDATE | Index Only Scan 0.408ms",
        noteId: "kp-2.3.2",
      },
      {
        layerId: "arch-retrieval",
        latencyMs: 19.4,
        status: "TOP-1 逆转",
        tone: "sage",
        headline: "FTS + pg_trgm + pgvector 三路召回 → RRF(k=60) 融合",
        payload: "#10842 (v2.9.2 真原帖): 0.0431 -> 0.0595 (#1!) >> #11405 (2.14.4 噪音): 0.0377",
        noteId: "kp-3.3.2",
      },
      {
        layerId: "arch-async",
        latencyMs: 18.0,
        status: "202 QUEUED",
        tone: "amber",
        headline: "Redis SET NX EX 幂等加锁 → ARQ 异步入队 → SSE 建链",
        payload: "lock=sha256(repo+issue) TTL=120s | HTTP 202 Accepted 18ms 释放网关协程",
        noteId: "kp-4.3.1",
      },
      {
        layerId: "arch-agent",
        latencyMs: 640.0,
        status: "GATE PASS",
        tone: "violet",
        headline: "受控 Agent 4 步 FSM + 只读 MCP + SQL 引用强校验门禁",
        payload: "Step 2/4: duplicate_of=#10842 verified in candidates -> agent_traces 落盘 (0 幻觉)",
        noteId: "kp-6.2.1",
      },
      {
        layerId: "arch-eval",
        latencyMs: 4.5,
        status: "NO LEAK",
        tone: "cobalt",
        headline: "时间截断评测对齐 & 线上配额审计记录",
        payload: "assert candidate.created_at < query.created_at AND id != self_id -> Recall@5 归档",
        noteId: "kp-7.1.2",
      },
      {
        layerId: "arch-interview",
        latencyMs: 0.0,
        status: "STAR READY",
        tone: "sage",
        headline: "沉淀为 1 页简历量化指标 & 8 道面试官压测应答",
        payload: "端到端全链路闭环 · 随时点击任意环节穿透源码与 3 层追问树",
        noteId: "kp-11.1.1",
      },
    ],
  },
  {
    id: "idempotent-hit",
    label: "并发幂等 · 0 重复 Token",
    requestTag: "并发双击 POST /api/triage ×2 (同一 Issue 间隔 40ms)",
    hops: [
      {
        layerId: "arch-gateway",
        latencyMs: 0.6,
        status: "200 VALID",
        tone: "sage",
        headline: "双请求同时到达 FastAPI 异步网关",
        payload: "Req A & Req B 均通过 Pydantic v2 校验，生成完全一致的 sha256 请求指纹",
        noteId: "kp-1.2.1",
      },
      {
        layerId: "arch-storage",
        latencyMs: 2.1,
        status: "MVCC SNAP",
        tone: "cobalt",
        headline: "PostgreSQL MVCC 查近期任务表（无锁读快照）",
        payload: "SELECT id, status FROM triage_tasks WHERE fingerprint=$1 AND status IN ('running','done')",
        noteId: "kp-3.4.1",
      },
      {
        layerId: "arch-retrieval",
        latencyMs: 0.0,
        status: "CACHE HIT",
        tone: "sage",
        headline: "命中近期分诊缓存，直接跳过向量计算与粗排",
        payload: "节省 pgvector Exact Scan (11.3ms) + Rerank API 费用 $0",
        noteId: "kp-3.2.2",
      },
      {
        layerId: "arch-async",
        latencyMs: 1.4,
        status: "LOCK REUSE",
        tone: "amber",
        headline: "Redis SET NX EX 拦截 Req B，直接复用 Req A 的 task_id",
        payload: "Req A 抢锁成功入队 | Req B 命中锁 -> 返回 202 { task_id: A, reused: true }",
        noteId: "kp-4.3.1",
      },
      {
        layerId: "arch-agent",
        latencyMs: 0.0,
        status: "0 TOKEN",
        tone: "violet",
        headline: "避免重复拉起 Agent FSM，零重复消耗 LLM Token",
        payload: "Req B 直接订阅同一个 SSE event stream 接收实时分诊进度",
        noteId: "kp-5.2.3",
      },
      {
        layerId: "arch-eval",
        latencyMs: 1.0,
        status: "MOCK PASS",
        tone: "cobalt",
        headline: "pytest 并发单测 100% 回归验证幂等性",
        payload: "asyncio.gather(post(), post()) -> assert len(created_tasks) == 1",
        noteId: "kp-9.1.1",
      },
      {
        layerId: "arch-interview",
        latencyMs: 0.0,
        status: "HIGH FREQ",
        tone: "sage",
        headline: "大厂三面高频：分布式锁误删防线 (Lua 验主) + 续期权衡",
        payload: "面试必杀答法：SET NX EX + 唯一 token + Lua 原子比对删锁",
        noteId: "kp-4.3.2",
      },
    ],
  },
  {
    id: "llm-fallback",
    label: "上游熔断 · 4 级无 LLM 降级",
    requestTag: "LLM / Rerank API 返回 429 / 3.0s 超时故障注入",
    hops: [
      {
        layerId: "arch-gateway",
        latencyMs: 0.9,
        status: "200 VALID",
        tone: "sage",
        headline: "入口校验与每日 IP/Token 配额闸门放行",
        payload: "Redis ZSet 滑动窗口限流通过 -> 分配单次硬预算 max_steps=4, timeout=15s",
        noteId: "kp-1.3.4",
      },
      {
        layerId: "arch-storage",
        latencyMs: 2.9,
        status: "DB READY",
        tone: "cobalt",
        headline: "单库 PostgreSQL 5,856 条真实 Issue 随时就绪",
        payload: "所有核心检索数据全在本地 PG，不依赖外部黑盒向量云",
        noteId: "kp-2.2.3",
      },
      {
        layerId: "arch-retrieval",
        latencyMs: 19.8,
        status: "RRF READY",
        tone: "sage",
        headline: "纯本地四路混合检索 (FTS + trgm + pgvector) 19.8ms 出候选",
        payload: "Top-5 候选已就绪，Rerank API 超时 3.0s -> 自动无缝回退 RRF 排序!",
        noteId: "kp-3.3.3",
      },
      {
        layerId: "arch-async",
        latencyMs: 16.0,
        status: "SSE STREAM",
        tone: "amber",
        headline: "ARQ Worker 捕获 TimeoutError，SSE 推送降级状态事件",
        payload: "event: degraded -> { mode: 'hybrid_only', reason: 'llm_timeout' }",
        noteId: "kp-8.3.4",
      },
      {
        layerId: "arch-agent",
        latencyMs: 3000.0,
        status: "FALLBACK",
        tone: "rose",
        headline: "Agent 触发 4 级自动降级：绝不编造、绝不白屏",
        payload: "返回无 LLM 混合检索 Top-5 原帖证据 + 标明 needs_human 交由工程师复核",
        noteId: "kp-6.2.2",
      },
      {
        layerId: "arch-eval",
        latencyMs: 2.0,
        status: "CADDY OK",
        tone: "cobalt",
        headline: "2C2G 公网演示站抗压演练：断网/限流照样 200 可用",
        payload: "可用性 SLA 兜底：无 LLM 基线本身就是完整可用的 Issue 查重引擎",
        noteId: "kp-10.2.2",
      },
      {
        layerId: "arch-interview",
        latencyMs: 0.0,
        status: "BOSS KILL",
        tone: "sage",
        headline: "面试官最爱的工程稳健性回答：优雅降级 > 盲目重试",
        payload: "讲清 4 级降级阶梯：Full Agent → 无 Rerank → 纯混合检索 → 规则关键词",
        noteId: "kp-12.1.4",
      },
    ],
  },
];

/**
 * Mount the Live End-to-End Request Trace Simulator bar inside the Home Architecture Stage.
 */
export function mountTraceSimulator(stageEl, layers, onSelectLayerId, onOpenNote) {
  cleanupTraceSim();
  if (!stageEl) return;
  const host = stageEl.querySelector("#arch-trace-host");
  if (!host) return;

  let scenarioIdx = 0;
  let hopIdx = -1; // -1 = idle
  let playing = false;

  const stop = () => {
    playing = false;
    cleanupTraceSim();
  };

  const highlightNodes = () => {
    const sc = TRACE_SCENARIOS[scenarioIdx];
    const btns = Array.from(stageEl.querySelectorAll("[data-arch-id]"));
    btns.forEach((btn) => {
      const lid = btn.dataset.archId;
      const hPos = sc.hops.findIndex((h) => h.layerId === lid);
      btn.classList.toggle("trace-passed", hopIdx >= 0 && hPos >= 0 && hPos < hopIdx);
      btn.classList.toggle("trace-current", hopIdx >= 0 && hPos === hopIdx);
      let badge = btn.querySelector(".trace-lat-pill");
      if (hopIdx >= 0 && hPos >= 0 && hPos <= hopIdx) {
        const hop = sc.hops[hPos];
        if (!badge) {
          badge = document.createElement("span");
          badge.className = "trace-lat-pill mono";
          btn.appendChild(badge);
        }
        badge.textContent = hop.latencyMs > 0 ? `${hop.latencyMs}ms` : hop.status;
      } else if (badge) {
        badge.remove();
      }
    });
  };

  const renderBar = () => {
    const activeEl = document.activeElement;
    let restoreSelector = null;
    if (activeEl && host.contains(activeEl)) {
      if (activeEl.id) restoreSelector = `#${activeEl.id}`;
      else if (activeEl.dataset?.traceSc != null) restoreSelector = `[data-trace-sc="${activeEl.dataset.traceSc}"]`;
    }
    const sc = TRACE_SCENARIOS[scenarioIdx];
    const curHop = hopIdx >= 0 ? sc.hops[hopIdx] : null;
    const totalMs =
      hopIdx >= 0
        ? sc.hops.slice(0, hopIdx + 1).reduce((s, h) => s + h.latencyMs, 0).toFixed(1)
        : "0.0";

    host.innerHTML = `
      <div class="trace-bar">
        <div class="trace-bar-top">
          <div class="trace-scenarios" role="tablist" aria-label="选择全链路回放场景">
            ${TRACE_SCENARIOS.map(
              (item, i) => `
              <button type="button" role="tab" aria-selected="${i === scenarioIdx ? "true" : "false"}" class="trace-sc-pill ${i === scenarioIdx ? "active" : ""}" data-trace-sc="${i}">
                ${escapeHtml(item.label)}
              </button>`
            ).join("")}
          </div>
          <div class="trace-controls">
            <button type="button" class="trace-play-btn" id="btn-trace-play">
              ${playing ? "⏸ 暂停回放" : hopIdx >= sc.hops.length - 1 ? "↺ 重新发射请求" : hopIdx >= 0 ? "▶ 继续推进" : "▶ 发射真实 Issue 请求"}
            </button>
            <button type="button" class="trace-step-btn mono" id="btn-trace-step" title="单步推进到下一工程层">单步 ›</button>
            ${hopIdx >= 0 ? `<button type="button" class="trace-step-btn mono" id="btn-trace-reset">重置</button>` : ""}
          </div>
        </div>

        ${
          curHop
            ? `<div class="trace-telemetry anim-rise">
                 <div class="tt-left">
                   <span class="tt-badge ${escapeHtml(curHop.tone)} mono">HOP 0${hopIdx + 1}/0${sc.hops.length} · ${escapeHtml(curHop.status)}</span>
                   <strong class="tt-head">${escapeHtml(curHop.headline)}</strong>
                   <code class="tt-payload mono">${escapeHtml(curHop.payload)}</code>
                 </div>
                 <div class="tt-right">
                   <div class="tt-lat mono">
                     <span>累计耗时</span>
                     <strong>${totalMs} ms</strong>
                   </div>
                   <button type="button" class="pill-action" id="btn-trace-open-note">穿透本环精读 →</button>
                 </div>
               </div>`
            : `<div class="trace-idle-line mono">
                 <span>▸ 模拟载荷：${escapeHtml(sc.requestTag)}</span>
                 <span>点击右侧「发射真实 Issue 请求」看数据包逐层点亮 7 大架构模块</span>
               </div>`
        }
      </div>
    `;

    highlightNodes();

    host.querySelectorAll("[data-trace-sc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        stop();
        scenarioIdx = Number(btn.dataset.traceSc);
        hopIdx = -1;
        renderBar();
      });
    });

    const stepForward = () => {
      const s = TRACE_SCENARIOS[scenarioIdx];
      if (hopIdx + 1 >= s.hops.length) {
        stop();
        renderBar();
        return;
      }
      hopIdx += 1;
      const targetLayerId = s.hops[hopIdx].layerId;
      onSelectLayerId(targetLayerId);
      renderBar();
    };

    host.querySelector("#btn-trace-step")?.addEventListener("click", () => {
      stop();
      if (hopIdx >= TRACE_SCENARIOS[scenarioIdx].hops.length - 1) hopIdx = -1;
      stepForward();
    });

    host.querySelector("#btn-trace-reset")?.addEventListener("click", () => {
      stop();
      hopIdx = -1;
      renderBar();
    });

    host.querySelector("#btn-trace-open-note")?.addEventListener("click", () => {
      if (curHop?.noteId) onOpenNote(curHop.noteId);
    });

    host.querySelector("#btn-trace-play")?.addEventListener("click", () => {
      if (playing) {
        stop();
        renderBar();
        return;
      }
      if (hopIdx >= TRACE_SCENARIOS[scenarioIdx].hops.length - 1) hopIdx = -1;
      if (prefersReducedMotion()) {
        stepForward();
        return;
      }
      playing = true;
      stepForward();
      traceTimerId = setInterval(() => {
        if (!playing) return;
        const s = TRACE_SCENARIOS[scenarioIdx];
        if (hopIdx + 1 >= s.hops.length) {
          stop();
          renderBar();
          return;
        }
        stepForward();
      }, 1650);
    });

    if (restoreSelector) {
      const target = host.querySelector(restoreSelector);
      if (target && !target.disabled) target.focus({ preventScroll: true });
    }
  };

  renderBar();

  return {
    stop() {
      if (playing || hopIdx >= 0) {
        stop();
        hopIdx = -1;
        renderBar();
      }
    },
    syncToLayer(layerId) {
      stop();
      const sc = TRACE_SCENARIOS[scenarioIdx];
      const idx = sc.hops.findIndex((h) => h.layerId === layerId);
      hopIdx = idx;
      renderBar();
    },
  };
}

/**
 * Render 4-Axis Engineering Capability Radar SVG computed live from all 142 nodes.
 */
export function renderCapabilityRadarHtml(parts, chapters, nodes) {
  const axes = parts.slice(0, 4).map((p, idx) => {
    const pNodes = nodes.filter((n) => n.partId === p.id);
    const mastered = pNodes.filter((n) => n.status === "mastered").length;
    const partial = pNodes.filter((n) => n.status === "partial").length;
    const score = Math.round(((mastered + partial * 0.45) / Math.max(1, pNodes.length)) * 100);
    const firstChap = chapters.find((c) => c.partId === p.id);
    const shortLabels = ["后端与混合检索", "Redis 异步与 Agent", "评测工程与部署", "简历与 Hot 100"];
    return {
      id: p.id,
      chapId: firstChap?.id || "chap-1",
      label: shortLabels[idx] || p.shortTitle,
      mastered,
      total: pNodes.length,
      pct: Math.round((mastered / Math.max(1, pNodes.length)) * 100),
      radarVal: Math.max(12, score), // keep tiny visible floor so shape is legible
    };
  });

  const cx = 148;
  const cy = 115;
  const maxR = 72;
  const angles = [-Math.PI / 2, 0, Math.PI / 2, Math.PI];

  const pt = (r, a) => `${(cx + r * Math.cos(a)).toFixed(1)},${(cy + r * Math.sin(a)).toFixed(1)}`;
  const ringPolys = [0.25, 0.5, 0.75, 1].map(
    (k) => `<polygon points="${angles.map((a) => pt(maxR * k, a)).join(" ")}" fill="none" stroke="var(--border-strong)" stroke-width="${k === 1 ? 1.2 : 0.8}" stroke-dasharray="${k === 1 ? "none" : "3 3"}" />`
  );
  const dataPoints = axes.map((ax, i) => pt((maxR * ax.radarVal) / 100, angles[i])).join(" ");
  const dots = axes.map((ax, i) => {
    const x = cx + ((maxR * ax.radarVal) / 100) * Math.cos(angles[i]);
    const y = cy + ((maxR * ax.radarVal) / 100) * Math.sin(angles[i]);
    return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.2" fill="var(--cobalt)" stroke="var(--surface)" stroke-width="2" />`;
  });

  const nextTarget = axes.find((ax) => ax.pct < 100) || axes[0];
  const totalMastered = nodes.filter((n) => n.status === "mastered").length;
  const totalPartial = nodes.filter((n) => n.status === "partial").length;
  const totalPct = Math.round((totalMastered / Math.max(1, nodes.length)) * 100);

  return `
    <div class="radar-panel-stacked">
      <div class="radar-svg-wrap">
        <svg class="radar-svg" viewBox="0 0 296 230" role="img" aria-label="四大后端与 Agent 工程能力雷达图">
          <defs>
            <linearGradient id="radarFillGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="var(--sage)" stop-opacity="0.34" />
              <stop offset="100%" stop-color="var(--cobalt)" stop-opacity="0.28" />
            </linearGradient>
          </defs>
          ${ringPolys.join("")}
          <line x1="${cx}" y1="${cy - maxR}" x2="${cx}" y2="${cy + maxR}" stroke="var(--border)" stroke-width="1" />
          <line x1="${cx - maxR}" y1="${cy}" x2="${cx + maxR}" y2="${cy}" stroke="var(--border)" stroke-width="1" />
          <polygon points="${dataPoints}" fill="url(#radarFillGrad)" stroke="var(--cobalt)" stroke-width="2.2" stroke-linejoin="round" />
          ${dots.join("")}
          <text x="${cx}" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">${escapeHtml(axes[0]?.label || "")} (${axes[0]?.pct || 0}%)</text>
          <text x="226" y="${cy + 4}" text-anchor="start" font-size="11.5" font-weight="700" fill="var(--ink)">异步/Agent</text>
          <text x="226" y="${cy + 19}" text-anchor="start" font-size="11" fill="var(--cobalt)">${axes[1]?.pct || 0}%</text>
          <text x="${cx}" y="216" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">${escapeHtml(axes[2]?.label || "")} (${axes[2]?.pct || 0}%)</text>
          <text x="70" y="${cy + 4}" text-anchor="end" font-size="11.5" font-weight="700" fill="var(--ink)">简历/算法</text>
          <text x="70" y="${cy + 19}" text-anchor="end" font-size="11" fill="var(--cobalt)">${axes[3]?.pct || 0}%</text>
        </svg>
      </div>

      <div class="radar-legend-grid">
        ${axes
          .map(
            (ax, i) => `
          <button type="button" class="radar-legend-row" data-home-chap="${escapeHtml(ax.chapId)}">
            <div>
              <span class="mono" style="font-size:10.5px;color:var(--ink-muted);">PART 0${i + 1}</span>
              <strong style="display:block;font-size:12.5px;color:var(--ink);">${escapeHtml(ax.label)}</strong>
            </div>
            <div style="text-align:right;flex-shrink:0;">
              <span class="mono" style="font-size:13px;font-weight:700;color:${ax.pct >= 60 ? "var(--sage)" : "var(--cobalt)"};">${ax.pct}%</span>
              <small class="mono" style="display:block;font-size:10.5px;color:var(--ink-muted);">${ax.mastered}/${ax.total}</small>
            </div>
          </button>`
          )
          .join("")}
      </div>

      <div class="radar-focus-strip">
        <div class="rfs-top">
          <span class="mono" style="font-size:10.5px;font-weight:700;color:var(--sage);">OVERALL MASTERY · ${totalPct}%</span>
          <span class="mono" style="font-size:10.5px;color:var(--ink-muted);">真过关 ${totalMastered} · 初过 ${totalPartial} · 总计 ${nodes.length}</span>
        </div>
        <div class="progress-bar" style="height:6px;margin:7px 0 10px;">
          <div class="pb-mastered" style="width:${totalPct}%;"></div>
          <div class="pb-partial" style="width:${Math.round((totalPartial / Math.max(1, nodes.length)) * 100)}%;"></div>
        </div>
        <div class="rfs-bottom">
          <span style="font-size:12px;color:var(--ink-secondary);">下一主攻阶段：<strong>${escapeHtml(nextTarget?.label || "")}</strong>（待攻克 ${Math.max(0, (nextTarget?.total || 0) - (nextTarget?.mastered || 0))} 节）</span>
          <button type="button" class="pill-action" data-home-chap="${escapeHtml(nextTarget?.chapId || "chap-3")}">直达推进 →</button>
        </div>
      </div>
    </div>
  `;
}

/**
 * Render 12-Week Real Learning Activity Heatmap + 48-Hour Blind-Review SRS Queue.
 */
export function renderHeatmapAndSrsHtml(studyActivity, srsReviews, nodes, hot100) {
  const actMap = studyActivity || {};
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  // Build 12 weeks (84 days) ending today
  const cells = [];
  let totalEvents = 0;
  let activeDays = 0;
  for (let i = 83; i >= 0; i -= 1) {
    const d = new Date(today.getTime() - i * 86400000);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    const cnt = Number(actMap[iso] || 0);
    totalEvents += cnt;
    if (cnt > 0) activeDays += 1;
    const lvl = cnt === 0 ? 0 : cnt === 1 ? 1 : cnt <= 3 ? 2 : cnt <= 5 ? 3 : 4;
    cells.push({ iso, cnt, lvl });
  }

  // Build actionable 48h SRS Due Queue (real due SRS reviews + current [~] partial nodes + Hot 100 reviewed)
  const nowSec = Math.floor(Date.now() / 1000);
  const nodeMap = new Map(nodes.map((n) => [n.id, n]));
  const dueItems = [];
  const seen = new Set();

  for (const [id, rec] of Object.entries(srsReviews || {})) {
    if (!rec || Number(rec.nextDueAt || 0) > nowSec) continue;
    const n = nodeMap.get(id);
    if (n) {
      seen.add(id);
      dueItems.push({ id, kind: "node", code: `${n.week} · ${n.code}`, title: n.title, tag: "到期复测", nodeId: n.id });
    } else if (rec.kind === "hot100") {
      seen.add(id);
      dueItems.push({ id, kind: "hot100", code: "Hot 100", title: id, tag: "48h 盲敲到期", nodeId: null });
    }
  }

  // Include current Hot 100 "reviewed" (need 48h blind AC) and [~] partial nodes if queue < 4
  const hStatus = hot100?.statusMap || {};
  for (const [probId, st] of Object.entries(hStatus)) {
    if (st === "reviewed" && !seen.has(probId) && dueItems.length < 4) {
      const rec = srsReviews?.[probId];
      if (!rec || Number(rec.nextDueAt || 0) <= nowSec) {
        seen.add(probId);
        dueItems.push({ id: probId, kind: "hot100", code: "48h 盲敲", title: probId, tag: "待盲敲升 [x]", nodeId: null });
      }
    }
  }
  for (const n of nodes) {
    if (n.status === "partial" && !seen.has(n.id) && dueItems.length < 4) {
      const rec = srsReviews?.[n.id];
      if (!rec || Number(rec.nextDueAt || 0) <= nowSec) {
        seen.add(n.id);
        dueItems.push({ id: n.id, kind: "node", code: `${n.week} · ${n.code}`, title: n.title, tag: "初过 [~] 复测", nodeId: n.id });
      }
    }
  }

  return `
    <div class="heatmap-head-meta mono">
      <span>近 12 周真实学习留痕：<strong>${activeDays}</strong> 天活跃 · <strong>${totalEvents}</strong> 次记录</span>
      <span class="hm-legend">少 <i class="hm-dot l0"></i><i class="hm-dot l1"></i><i class="hm-dot l2"></i><i class="hm-dot l3"></i><i class="hm-dot l4"></i> 多</span>
    </div>
    <div class="heatmap-grid" role="img" aria-label="近 12 周学习活跃热力图">
      ${cells
        .map(
          (c) =>
            `<span class="hm-cell l${c.lvl}" title="${escapeHtml(`${c.iso} · ${c.cnt} 次学习留痕`)}"></span>`
        )
        .join("")}
    </div>
    <div class="heatmap-axis mono">
      <span>${escapeHtml(cells[0]?.iso.slice(5) || "")}</span>
      <span>12 周 × 7 天</span>
      <span>今日 (${escapeHtml(cells[cells.length - 1]?.iso.slice(5) || "")})</span>
    </div>

    <div class="srs-queue-box">
      <div class="srs-queue-head">
        <span class="mono" style="font-size:11px;font-weight:700;color:var(--amber);">48H 间隔重复 · 今日建议盲测 (${dueItems.length})</span>
        <span class="mono" style="font-size:10.5px;color:var(--ink-muted);">过关自动拉长至 7 天</span>
      </div>
      ${
        dueItems.length === 0
          ? `<div class="srs-empty">今日暂无到期盲测项，继续推进新章节或去模拟面试官抽考吧 ✓</div>`
          : `<div class="srs-list">
               ${dueItems
                 .slice(0, 4)
                 .map(
                   (it) => `
                 <div class="srs-row">
                   <div class="srs-row-info">
                     <span class="mono srs-code">${escapeHtml(it.code)} · ${escapeHtml(it.tag)}</span>
                     <strong class="srs-title">${escapeHtml(it.title)}</strong>
                   </div>
                   <div class="srs-row-btns">
                     ${
                       it.nodeId
                         ? `<button type="button" class="pill-action" data-open-note="${escapeHtml(it.nodeId)}">精读</button>`
                         : `<button type="button" class="pill-action" data-go-hot100="1">去盲敲</button>`
                     }
                     <button type="button" class="pill-action ok" data-srs-pass="${escapeHtml(it.id)}">✓ 过关</button>
                   </div>
                 </div>`
                 )
                 .join("")}
             </div>`
      }
    </div>
  `;
}
