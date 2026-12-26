/**
 * IssueLens 研习手账 V6 — Samwho-Inspired Live Physical Backend Traffic Simulator
 *
 * - Real-time 60fps HTML5 Canvas Particle Simulation of IssueLens Full-Stack Pipeline:
 *   FastAPI Entry -> 3-Way Parallel Split (PG FTS GIN / pg_trgm / pgvector) ->
 *   RRF k=60 Fusion Funnel -> Redis Lua Idempotency Shield ->
 *   4-Step Agent FSM (with L4 No-LLM Circuit Breaker Bypass!) -> 0-Hallucination Gate
 * - 9 Keyboard-Accessible Interactive Station Overlays synced with Canvas + 7-Layer Inspector
 * - Mobile Horizontal Scroll Viewport (>= 780px legible stations & >= 44px touch targets)
 * - Honest Real-Time Counters · Auto-Paused Offscreen · prefers-reduced-motion Compliant
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const LOGICAL_W = 1200;
const LOGICAL_H = 404;

const SIM_MODES = [
  {
    id: "normal",
    code: "01",
    label: "正常混合流量",
    badge: "BALANCED HYBRID",
    summary: "每个 Issue 在 FastAPI 校验后并行分裂为 3 路召回，经 RRF k=60 融合、Redis 锁放行、Agent 4 步核验零幻觉输出。",
    p99: "19.4 ms",
    sla: "99.98%",
    accent: "sage",
    spawnMs: 560,
    noteId: "kp-3.3.2",
    noteLabel: "精读 RRF 融合机制 →",
  },
  {
    id: "noise",
    code: "02",
    label: "注入 2.14.4 版本噪音",
    badge: "BAD CASE #1 · RRF RESCUE",
    summary: "琥珀色版本号噪音包击穿纯 FTS（顶部通道降权），但 pg_trgm 与 pgvector 同步护送 #10842 在 RRF 漏斗实现 0.0595 逆转！",
    p99: "22.8 ms",
    sla: "99.96%",
    accent: "amber",
    spawnMs: 470,
    noteId: "kp-3.3.2",
    noteLabel: "精读 Bad Case #1 逆转 →",
  },
  {
    id: "burst",
    code: "03",
    label: "5× 并发洪峰 · Redis 锁",
    badge: "IDEMPOTENCY SHIELD",
    summary: "5× 并发请求从入口涌入：1 个绿色胜出包顺利通关，其余红色重复包在 Redis SET NX EX 护盾处被物理弹回（202 Reused），省 80% Token！",
    p99: "6.2 ms",
    sla: "100.0%",
    accent: "rose",
    spawnMs: 540,
    noteId: "kp-4.3.2",
    noteLabel: "精读 Redis Lua 分布式锁 →",
  },
  {
    id: "outage",
    code: "04",
    label: "触发 LLM 503 熔断降级",
    badge: "L4 NO-LLM FALLBACK",
    summary: "上游大模型 503 超时触发熔断器 OPEN！所有流量自动改道下方发光的 L4 无 LLM 确定性降级旁路直出，业务可用性保持 99.95% 零报错。",
    p99: "38.0 ms",
    sla: "99.95%",
    accent: "violet",
    spawnMs: 450,
    noteId: "kp-6.3.1",
    noteLabel: "精读 4 级熔断与降级 →",
  },
];

// Logical 1200 × 404 coordinate map with generous 74px height for crisp Latin/CJK descender clearance
const STATIONS = [
  {
    id: "entry", x: 108, y: 180, w: 128, h: 74,
    kicker: "01 ENTRY", title: "FastAPI", sub: "Pydantic v2",
    layerId: "arch-gateway", noteId: "kp-1.2.1", colorKey: "cobalt",
    detail: "异步网关入口：Pydantic v2 强校验请求结构与长度边界，将脏请求 422 拦在最外层，平均开销 0.8ms。",
  },
  {
    id: "fts", x: 334, y: 58, w: 140, h: 74,
    kicker: "LEXICAL", title: "PG FTS · GIN", sub: "O(m+n) 归并",
    layerId: "arch-retrieval", noteId: "kp-3.1.2", colorKey: "sage",
    detail: "PostgreSQL 全文倒排索引（GIN）：有序 Posting List 双指针归并求交集，精准匹配词干与高频报错词。",
  },
  {
    id: "trgm", x: 334, y: 180, w: 140, h: 74,
    kicker: "FUZZY", title: "pg_trgm", sub: "精确报错串",
    layerId: "arch-retrieval", noteId: "kp-3.1.3", colorKey: "cobalt",
    detail: "三元组字符切片召回：专治 ValidationError、类名变体与 2.14.4 版本号等标准分词器容易切碎的字符串。",
  },
  {
    id: "vec", x: 334, y: 302, w: 140, h: 74,
    kicker: "SEMANTIC", title: "pgvector", sub: "22.9 MiB 向量",
    layerId: "arch-retrieval", noteId: "kp-3.2.3", colorKey: "violet",
    detail: "语义向量召回：5.8k 规模 Exact Scan 仅 22.9 MiB 常驻内存实现 100% 精确召回，十万级平滑切 HNSW。",
  },
  {
    id: "rrf", x: 556, y: 180, w: 130, h: 76,
    kicker: "03 FUSION", title: "RRF k=60", sub: "0.0595 融合",
    layerId: "arch-retrieval", noteId: "kp-3.3.2", colorKey: "amber",
    detail: "倒数秩融合漏斗：仅凭各路排名 Σ w/(60+rank) 融合，免去跨算法量纲校准，让 #10842 逆转升至 Top-1。",
  },
  {
    id: "redis", x: 742, y: 180, w: 132, h: 74,
    kicker: "04 LOCK", title: "Redis Lua", sub: "NX EX 幂等盾",
    layerId: "arch-async", noteId: "kp-4.3.2", colorKey: "rose",
    detail: "并发幂等与分布式锁：SET key token NX EX + Lua 原子验主解锁，并发重复分诊直接复用 202 零重复烧 Token。",
  },
  {
    id: "agent", x: 924, y: 148, w: 136, h: 74,
    kicker: "05 AGENT", title: "4-Step FSM", sub: "FastMCP 只读",
    layerId: "arch-agent", noteId: "kp-5.2.3", colorKey: "violet",
    detail: "受控 Agent 有限状态机：硬约束 max_steps ≤ 4、单步超时与 Token 预算，配合 FastMCP 只读工具沙箱杜绝死循环。",
  },
  {
    id: "fallback", x: 924, y: 330, w: 146, h: 74,
    kicker: "L4 BYPASS", title: "无 LLM 兜底", sub: "确定性 Top-3",
    layerId: "arch-eval", noteId: "kp-6.3.1", colorKey: "teal",
    detail: "L4 无 LLM 确定性降级旁路：上游 503/限流时立刻熔断改道，直出结构化混合检索证据链，SLA 保持 99.95%。",
  },
  {
    id: "gate", x: 1106, y: 180, w: 130, h: 74,
    kicker: "06 GATE", title: "0 幻觉门禁", sub: "SSE 实名校验",
    layerId: "arch-eval", noteId: "kp-6.2.1", colorKey: "sage",
    detail: "输出强校验门禁：SQL 核验每条 duplicate_issue_number 必须真实存在于本次候选集，拦截任何大模型胡编编号。",
  },
];

function quadPoint(p0, cp, p1, t) {
  const u = 1 - t;
  return {
    x: u * u * p0.x + 2 * u * t * cp.x + t * t * p1.x,
    y: u * u * p0.y + 2 * u * t * cp.y + t * t * p1.y,
  };
}

export function renderLiveFlowSimHtml() {
  const m = SIM_MODES[0];
  return `
    <section class="samwho-sim-section reveal-on-scroll" id="samwho-sim-section" aria-label="Samwho 级活体 Issue 流量物理仿真引擎">
      <div class="sim-header">
        <div>
          <span class="eyebrow mono" style="margin-bottom:4px;">LIVE BACKEND TRAFFIC PHYSICS · 实时系统物理仿真</span>
          <h2 class="sim-title">亲眼看见每一条 Issue 如何穿越全栈后端与受控 Agent</h2>
        </div>
        <div class="sim-live-telemetry mono" aria-label="实时仿真遥测指标">
          <div class="slt-cell">
            <span>PROCESSED</span>
            <strong id="sim-stat-passed">0</strong>
          </div>
          <div class="slt-cell">
            <span>REDIS DEDUP</span>
            <strong id="sim-stat-dedup" style="color:var(--rose);">0</strong>
          </div>
          <div class="slt-cell">
            <span>P99 LATENCY</span>
            <strong id="sim-stat-p99" style="color:var(--cobalt);">${escapeHtml(m.p99)}</strong>
          </div>
          <div class="slt-cell">
            <span>SLA / 0 HALLUCINATION</span>
            <strong id="sim-stat-sla" style="color:var(--sage);">${escapeHtml(m.sla)}</strong>
          </div>
        </div>
      </div>

      <!-- 4 Tactile Industrial Scenario Switches + QPS Rate Control -->
      <div class="sim-toolbar">
        <div class="sim-mode-group" role="tablist" aria-label="选择系统故障或压测模式">
          ${SIM_MODES.map(
            (mode, idx) => `
            <button type="button" role="tab" aria-selected="${idx === 0 ? "true" : "false"}" tabindex="${idx === 0 ? "0" : "-1"}" class="sim-mode-btn ${idx === 0 ? "active" : ""}" data-sim-mode="${escapeHtml(mode.id)}">
              <span class="mono smb-code">${escapeHtml(mode.code)}</span>
              <span>${escapeHtml(mode.label)}</span>
            </button>`
          ).join("")}
        </div>

        <div class="sim-controls-right mono">
          <label class="sim-rate-wrap">
            <span>流量速率 <strong id="sim-rate-val">1.0×</strong></span>
            <input type="range" id="sim-rate-slider" min="0.5" max="2.4" step="0.1" value="1.0" aria-label="调节实时流量发射速率" />
          </label>
          <button type="button" class="sim-ctrl-btn" id="sim-toggle-play" aria-pressed="false">⏸ 暂停</button>
        </div>
      </div>

      <!-- Full-Width 60fps Interactive Physical Canvas + Keyboard-Accessible Station Overlay -->
      <div class="sim-canvas-shell" id="sim-canvas-shell">
        <div class="sim-mobile-scroll-tip mono" aria-hidden="true">← 左右滑动查看完整后端链路 · 点击节点联动下方解析 →</div>
        <div class="sim-canvas-scroll">
          <div class="sim-canvas-stage">
            <canvas class="sim-canvas" id="sim-flow-canvas" aria-hidden="true"></canvas>
            <div class="sim-station-overlay" role="group" aria-label="后端处理链路交互节点">
              ${STATIONS.map((st) => {
                const leftPct = (((st.x - st.w / 2) / LOGICAL_W) * 100).toFixed(2);
                const topPct = (((st.y - st.h / 2) / LOGICAL_H) * 100).toFixed(2);
                const wPct = ((st.w / LOGICAL_W) * 100).toFixed(2);
                const hPct = ((st.h / LOGICAL_H) * 100).toFixed(2);
                return `<button
                  type="button"
                  class="sim-station-hit"
                  data-sim-station="${escapeHtml(st.id)}"
                  style="left:${leftPct}%;top:${topPct}%;width:${wPct}%;height:${hPct}%;"
                  aria-label="${escapeHtml(`${st.kicker} ${st.title}（${st.sub}）：点击查看该层解析并同步下方架构面板，双击直达精讲`)}"
                ></button>`;
              }).join("")}
            </div>
          </div>
        </div>
        <div class="sim-canvas-legend mono">
          <span><i class="leg-dot sage"></i> 正常检索请求</span>
          <span><i class="leg-dot amber"></i> 2.14.4 噪音包</span>
          <span><i class="leg-dot rose"></i> 并发重复包（Redis 弹回 202）</span>
          <span><i class="leg-dot teal"></i> L4 无 LLM 降级流</span>
          <span class="leg-tip">· 点击节点就地联动下方架构解析（双击直达笔记）</span>
        </div>
      </div>

      <!-- Dynamic Mode / Selected Station Engineering Explanation Strip -->
      <div class="sim-caption-bar" id="sim-caption-bar" aria-live="polite">
        <span class="sim-cap-badge mono ${escapeHtml(m.accent)}" id="sim-cap-badge">${escapeHtml(m.badge)}</span>
        <p class="sim-cap-text" id="sim-cap-text">${escapeHtml(m.summary)}</p>
        <button type="button" class="pill-action" id="sim-open-focused-note" data-sim-note="${escapeHtml(m.noteId)}">${escapeHtml(m.noteLabel)}</button>
      </div>
    </section>
  `;
}

let simCleanups = [];

export function cleanupLiveFlowSim() {
  for (const fn of simCleanups) {
    try {
      fn();
    } catch {
      // ignore teardown
    }
  }
  simCleanups = [];
}

export function mountLiveFlowSim(root, { onSelectLayer, onOpenNote } = {}) {
  cleanupLiveFlowSim();
  if (!root) return;

  const section = root.querySelector("#samwho-sim-section");
  const canvas = root.querySelector("#sim-flow-canvas");
  if (!section || !canvas) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const reducedMotion = Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches);

  let modeId = "normal";
  let rateMul = 1.0;
  let paused = reducedMotion;
  let inViewport = true;
  let pageVisible = !document.hidden;
  let rafId = 0;
  let lastTs = 0;
  let spawnAcc = 0;
  let rrfMergeTick = 0;
  let hoveredStation = null;
  let selectedStation = null;

  // Honest real-time telemetry (static baseline shown immediately under prefers-reduced-motion)
  let passedCount = reducedMotion ? 128 : 0;
  let dedupCount = reducedMotion ? 14 : 0;
  let particles = [];
  let ripples = [];
  let bounceParticles = [];
  const stationPulse = Object.fromEntries(STATIONS.map((s) => [s.id, 0]));

  const statPassed = root.querySelector("#sim-stat-passed");
  const statDedup = root.querySelector("#sim-stat-dedup");
  const statP99 = root.querySelector("#sim-stat-p99");
  const statSla = root.querySelector("#sim-stat-sla");
  const capBadge = root.querySelector("#sim-cap-badge");
  const capText = root.querySelector("#sim-cap-text");
  const focusedNoteBtn = root.querySelector("#sim-open-focused-note");
  const modeBtns = Array.from(root.querySelectorAll("[data-sim-mode]"));
  const hitBtns = Array.from(root.querySelectorAll("[data-sim-station]"));
  const rateSlider = root.querySelector("#sim-rate-slider");
  const rateVal = root.querySelector("#sim-rate-val");
  const playBtn = root.querySelector("#sim-toggle-play");

  const stationById = Object.fromEntries(STATIONS.map((s) => [s.id, s]));

  if (statPassed) statPassed.textContent = String(passedCount);
  if (statDedup) statDedup.textContent = String(dedupCount);

  function getPalette() {
    const isNight = document.documentElement.dataset.theme === "night";
    if (isNight) {
      return {
        bg: "#090c14",
        grid: "rgba(255, 255, 255, 0.032)",
        rail: "rgba(148, 163, 184, 0.17)",
        boxBg: "#101626",
        boxBorder: "rgba(255, 255, 255, 0.13)",
        ink: "#f1f5f9",
        inkSub: "#94a3b8",
        cobalt: "#60a5fa",
        sage: "#34d399",
        amber: "#fbbf24",
        rose: "#fb7185",
        violet: "#a78bfa",
        teal: "#2dd4bf",
      };
    }
    return {
      bg: "#f9f6f0",
      grid: "rgba(21, 27, 38, 0.04)",
      rail: "rgba(21, 27, 38, 0.13)",
      boxBg: "#ffffff",
      boxBorder: "#d8d0c2",
      ink: "#151b26",
      inkSub: "#576275",
      cobalt: "#2358c8",
      sage: "#147a5b",
      amber: "#b4640e",
      rose: "#c7344d",
      violet: "#5e4bd1",
      teal: "#0f766e",
    };
  }

  function getSegment(fromId, toId) {
    const a = stationById[fromId];
    const b = stationById[toId];
    const p0 = { x: a.x + a.w / 2, y: a.y };
    const p1 = { x: b.x - b.w / 2, y: b.y };
    const cp = {
      x: (p0.x + p1.x) / 2,
      y: fromId === "redis" && toId === "fallback" ? 330 : fromId === "fallback" && toId === "gate" ? 330 : (p0.y + p1.y) / 2,
    };
    return { p0, cp, p1 };
  }

  function addRipple(x, y, colorKey, maxR = 28) {
    ripples.push({ x, y, r: 4, maxR, alpha: 0.85, colorKey });
  }

  function spawnWave() {
    const m = modeId;
    if (m === "burst") {
      // Spawn entire 5x burst visibly from FastAPI entry: 1 emerald winner + 3 crimson duplicates
      particles.push({ seg: ["entry", "fts"], t: 0, speed: 1.02, kind: "burst_winner", colorKey: "sage", r: 4.6, isDup: false });
      for (let i = 0; i < 3; i += 1) {
        const lane = i % 2 === 0 ? "trgm" : "vec";
        particles.push({
          seg: ["entry", lane],
          t: -i * 0.12,
          speed: 1.04,
          kind: "burst_dup",
          colorKey: "rose",
          r: 4.3,
          isDup: true,
        });
      }
      stationPulse.entry = 1;
      return;
    }

    const isNoise = m === "noise" && Math.random() < 0.72;
    const baseColor = isNoise ? "amber" : "sage";
    particles.push({ seg: ["entry", "fts"], t: 0, speed: isNoise ? 0.68 : 0.96, kind: isNoise ? "noise_drop" : "normal", colorKey: baseColor, r: 4.1 });
    particles.push({ seg: ["entry", "trgm"], t: 0, speed: 1.0, kind: isNoise ? "noise_rescue" : "normal", colorKey: isNoise ? "cobalt" : "sage", r: 4.4 });
    particles.push({ seg: ["entry", "vec"], t: 0, speed: 0.94, kind: isNoise ? "noise_rescue" : "normal", colorKey: isNoise ? "violet" : "sage", r: 4.4 });
    stationPulse.entry = 1;
  }

  function seedInitialParticles() {
    particles = [
      { seg: ["entry", "fts"], t: 0.45, speed: 0.9, kind: "normal", colorKey: "sage", r: 4.2 },
      { seg: ["entry", "trgm"], t: 0.55, speed: 0.95, kind: "normal", colorKey: "cobalt", r: 4.3 },
      { seg: ["entry", "vec"], t: 0.4, speed: 0.9, kind: "normal", colorKey: "violet", r: 4.2 },
      { seg: ["fts", "rrf"], t: 0.62, speed: 0.95, kind: "normal", colorKey: "sage", r: 4.2 },
      { seg: ["rrf", "redis"], t: 0.52, speed: 1.0, kind: "normal", colorKey: "sage", r: 4.6 },
      { seg: ["redis", "agent"], t: 0.48, speed: 0.9, kind: "normal", colorKey: "violet", r: 4.6 },
      { seg: ["agent", "gate"], t: 0.55, speed: 0.95, kind: "normal", colorKey: "sage", r: 4.6 },
    ];
  }

  function advancePhysics(dt) {
    const mode = SIM_MODES.find((x) => x.id === modeId) || SIM_MODES[0];
    spawnAcc += dt * 1000 * rateMul;
    if (spawnAcc >= mode.spawnMs) {
      spawnAcc = 0;
      if (particles.length < 52) spawnWave();
    }

    for (const k of Object.keys(stationPulse)) {
      stationPulse[k] = Math.max(0, stationPulse[k] - dt * 2.4);
    }

    const nextParticles = [];
    for (const p of particles) {
      p.t += dt * p.speed * rateMul;
      if (p.t < 0 || p.t < 1) {
        nextParticles.push(p);
        continue;
      }

      const dest = p.seg[1];
      stationPulse[dest] = 1;

      if (dest === "fts") {
        if (p.kind === "noise_drop") {
          addRipple(stationById.fts.x, stationById.fts.y, "amber", 20);
        } else {
          nextParticles.push({ seg: ["fts", "rrf"], t: 0, speed: 1.02, kind: p.kind, colorKey: p.colorKey, r: p.r, isDup: p.isDup });
        }
      } else if (dest === "trgm" || dest === "vec") {
        nextParticles.push({ seg: [dest, "rrf"], t: 0, speed: 1.04, kind: p.kind, colorKey: p.colorKey, r: p.r, isDup: p.isDup });
      } else if (dest === "rrf") {
        // Never drop burst winners or burst duplicates; use deterministic 1-in-2 thinning for 3-way normal merges
        const keep = p.kind === "burst_winner" || p.kind === "burst_dup" || rrfMergeTick++ % 2 === 0;
        if (keep) {
          addRipple(stationById.rrf.x, stationById.rrf.y, p.isDup ? "rose" : modeId === "noise" ? "amber" : "cobalt", 24);
          nextParticles.push({
            seg: ["rrf", "redis"],
            t: 0,
            speed: 1.06,
            kind: p.isDup ? "burst_dup" : "fused",
            colorKey: p.isDup ? "rose" : modeId === "noise" ? "amber" : "sage",
            r: p.isDup ? 4.3 : 4.7,
            isDup: Boolean(p.isDup),
          });
        }
      } else if (dest === "redis") {
        if (p.isDup) {
          dedupCount += 1;
          if (statDedup) statDedup.textContent = String(dedupCount);
          const rx = stationById.redis.x - stationById.redis.w / 2;
          const ry = stationById.redis.y;
          addRipple(rx, ry, "rose", 26);
          bounceParticles.push({
            x: rx,
            y: ry + (Math.random() - 0.5) * 16,
            vx: -115 - Math.random() * 55,
            vy: (Math.random() - 0.5) * 95,
            life: 1.0,
            colorKey: "rose",
          });
        } else if (modeId === "outage") {
          addRipple(stationById.agent.x, stationById.agent.y, "rose", 22);
          nextParticles.push({ seg: ["redis", "fallback"], t: 0, speed: 0.94, kind: "fallback", colorKey: "teal", r: 4.8 });
        } else {
          nextParticles.push({ seg: ["redis", "agent"], t: 0, speed: 0.98, kind: "agent", colorKey: "violet", r: 4.7 });
        }
      } else if (dest === "agent") {
        if (modeId === "outage") {
          nextParticles.push({ seg: ["redis", "fallback"], t: 0, speed: 0.95, kind: "fallback", colorKey: "teal", r: 4.8 });
        } else {
          nextParticles.push({ seg: ["agent", "gate"], t: 0, speed: 1.05, kind: "verified", colorKey: "sage", r: 4.7 });
        }
      } else if (dest === "fallback") {
        addRipple(stationById.fallback.x, stationById.fallback.y, "teal", 24);
        nextParticles.push({ seg: ["fallback", "gate"], t: 0, speed: 1.0, kind: "fallback_ok", colorKey: "teal", r: 4.8 });
      } else if (dest === "gate") {
        passedCount += 1;
        if (statPassed) statPassed.textContent = String(passedCount);
        addRipple(stationById.gate.x, stationById.gate.y, p.colorKey === "teal" ? "teal" : "sage", 28);
      }
    }
    particles = nextParticles;

    bounceParticles = bounceParticles
      .map((bp) => ({ ...bp, x: bp.x + bp.vx * dt, y: bp.y + bp.vy * dt, vy: bp.vy + 140 * dt, life: bp.life - dt * 1.9 }))
      .filter((bp) => bp.life > 0);

    ripples = ripples
      .map((rp) => ({ ...rp, r: rp.r + (rp.maxR - rp.r) * dt * 6.5, alpha: rp.alpha - dt * 1.7 }))
      .filter((rp) => rp.alpha > 0.02);
  }

  function resizeCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(LOGICAL_W * dpr);
    canvas.height = Math.round(LOGICAL_H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  function draw() {
    const pal = getPalette();
    ctx.clearRect(0, 0, LOGICAL_W, LOGICAL_H);

    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
    ctx.fillStyle = pal.grid;
    for (let gx = 24; gx < LOGICAL_W; gx += 28) {
      for (let gy = 20; gy < LOGICAL_H; gy += 28) {
        ctx.fillRect(gx, gy, 1.5, 1.5);
      }
    }

    const pipes = [
      { from: "entry", to: "fts", dim: modeId === "noise" },
      { from: "entry", to: "trgm" },
      { from: "entry", to: "vec" },
      { from: "fts", to: "rrf", dim: modeId === "noise" },
      { from: "trgm", to: "rrf" },
      { from: "vec", to: "rrf" },
      { from: "rrf", to: "redis" },
      { from: "redis", to: "agent", dim: modeId === "outage" },
      { from: "agent", to: "gate", dim: modeId === "outage" },
      { from: "redis", to: "fallback", highlight: modeId === "outage", dashed: modeId !== "outage" },
      { from: "fallback", to: "gate", highlight: modeId === "outage", dashed: modeId !== "outage" },
    ];

    for (const pipe of pipes) {
      const { p0, cp, p1 } = getSegment(pipe.from, pipe.to);
      ctx.save();
      ctx.beginPath();
      if (pipe.dashed) ctx.setLineDash([5, 6]);
      ctx.moveTo(p0.x, p0.y);
      ctx.quadraticCurveTo(cp.x, cp.y, p1.x, p1.y);
      ctx.strokeStyle = pipe.highlight ? pal.teal : pipe.dim ? "rgba(148,163,184,0.09)" : pal.rail;
      ctx.lineWidth = pipe.highlight ? 2.6 : 1.7;
      ctx.stroke();
      ctx.restore();
    }

    for (const rp of ripples) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(rp.x, rp.y, rp.r, 0, Math.PI * 2);
      ctx.strokeStyle = pal[rp.colorKey] || pal.cobalt;
      ctx.globalAlpha = Math.max(0, rp.alpha * 0.55);
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }

    for (const p of particles) {
      if (p.t < 0 || p.t > 1) continue;
      const seg = getSegment(p.seg[0], p.seg[1]);
      const pos = quadPoint(seg.p0, seg.cp, seg.p1, p.t);
      const tailPos = quadPoint(seg.p0, seg.cp, seg.p1, Math.max(0, p.t - 0.08));
      const col = pal[p.colorKey] || pal.sage;

      ctx.save();
      const grad = ctx.createLinearGradient(tailPos.x, tailPos.y, pos.x, pos.y);
      grad.addColorStop(0, "transparent");
      grad.addColorStop(1, col);
      ctx.strokeStyle = grad;
      ctx.lineWidth = p.r * 1.15;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(tailPos.x, tailPos.y);
      ctx.lineTo(pos.x, pos.y);
      ctx.stroke();

      ctx.shadowColor = col;
      ctx.shadowBlur = 10;
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.arc(pos.x, pos.y, p.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    for (const bp of bounceParticles) {
      ctx.save();
      ctx.globalAlpha = Math.max(0, bp.life);
      ctx.fillStyle = pal.rose;
      ctx.beginPath();
      ctx.arc(bp.x, bp.y, 3.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    for (const st of STATIONS) {
      const isHover = hoveredStation === st.id || selectedStation === st.id;
      const isOutageAgent = modeId === "outage" && st.id === "agent";
      const isActiveFallback = modeId === "outage" && st.id === "fallback";
      const isDimFallback = modeId !== "outage" && st.id === "fallback";
      const isBurstShield = modeId === "burst" && st.id === "redis";
      const accent = isOutageAgent ? pal.rose : pal[st.colorKey] || pal.cobalt;
      const pulse = stationPulse[st.id] || 0;

      const x = st.x - st.w / 2;
      const y = st.y - st.h / 2;

      ctx.save();
      if (isDimFallback && !isHover) ctx.globalAlpha = 0.48;

      if (isHover || pulse > 0.15 || isActiveFallback || isBurstShield) {
        ctx.shadowColor = accent;
        ctx.shadowBlur = isHover ? 18 : 10 * Math.max(pulse, isActiveFallback || isBurstShield ? 0.7 : 0);
      }

      ctx.beginPath();
      ctx.roundRect(x, y, st.w, st.h, 13);
      ctx.fillStyle = pal.boxBg;
      ctx.fill();

      ctx.lineWidth = isHover || isOutageAgent || isActiveFallback || isBurstShield ? 2.1 : 1.25;
      ctx.strokeStyle = isHover || pulse > 0.25 || isOutageAgent || isActiveFallback || isBurstShield ? accent : pal.boxBorder;
      ctx.stroke();
      ctx.shadowBlur = 0;

      if (isBurstShield) {
        ctx.beginPath();
        ctx.moveTo(x - 6, y + 6);
        ctx.lineTo(x - 6, y + st.h - 6);
        ctx.strokeStyle = pal.rose;
        ctx.lineWidth = 3.2;
        ctx.lineCap = "round";
        ctx.stroke();
      }

      // Generous vertical anchor spacing for crisp CJK + Latin descenders
      ctx.textAlign = "center";
      ctx.font = '700 9.5px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillStyle = accent;
      ctx.fillText(isOutageAgent ? "CIRCUIT OPEN" : st.kicker, st.x, y + 19);

      ctx.font = '700 13px "Inter", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = pal.ink;
      ctx.fillText(st.title, st.x, y + 42);

      ctx.font = '500 10px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillStyle = pal.inkSub;
      ctx.fillText(isOutageAgent ? "503 超时熔断" : st.sub, st.x, y + st.h - 12);

      ctx.restore();
    }
  }

  function tick(ts) {
    rafId = 0;
    if (paused || !inViewport || !pageVisible) return;
    const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0.016;
    lastTs = ts;
    advancePhysics(dt);
    draw();
    rafId = requestAnimationFrame(tick);
  }

  function ensureRunning() {
    if (!paused && inViewport && pageVisible && !rafId) {
      lastTs = 0;
      rafId = requestAnimationFrame(tick);
    }
  }

  function inspectStation(st) {
    if (!st) return;
    selectedStation = st.id;
    hitBtns.forEach((b) => b.classList.toggle("is-selected", b.dataset.simStation === st.id));
    if (st.layerId) onSelectLayer?.(st.layerId);
    const badgeCls = ["sage", "amber", "rose", "violet"].includes(st.colorKey) ? st.colorKey : "sage";
    if (capBadge) {
      capBadge.className = `sim-cap-badge mono ${badgeCls}`;
      capBadge.textContent = `${st.kicker} · ${st.title}`;
    }
    if (capText) capText.textContent = st.detail;
    if (focusedNoteBtn) {
      focusedNoteBtn.dataset.simNote = st.noteId;
      focusedNoteBtn.textContent = `精读「${st.title}」笔记 →`;
    }
    draw();
  }

  function applyMode(nextId) {
    const mode = SIM_MODES.find((m) => m.id === nextId) || SIM_MODES[0];
    modeId = mode.id;
    selectedStation = null;
    hitBtns.forEach((b) => b.classList.remove("is-selected"));
    modeBtns.forEach((b) => {
      const act = b.dataset.simMode === modeId;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
      b.setAttribute("tabindex", act ? "0" : "-1");
    });
    if (statP99) statP99.textContent = mode.p99;
    if (statSla) statSla.textContent = mode.sla;
    if (capBadge) {
      capBadge.className = `sim-cap-badge mono ${mode.accent}`;
      capBadge.textContent = mode.badge;
    }
    if (capText) capText.textContent = mode.summary;
    if (focusedNoteBtn) {
      focusedNoteBtn.dataset.simNote = mode.noteId;
      focusedNoteBtn.textContent = mode.noteLabel;
    }
    spawnWave();
    draw();
  }

  modeBtns.forEach((btn, idx) => {
    btn.addEventListener("click", () => applyMode(btn.dataset.simMode));
    btn.addEventListener("keydown", (e) => {
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % modeBtns.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + modeBtns.length) % modeBtns.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = modeBtns.length - 1;
      if (nextIdx >= 0) {
        e.preventDefault();
        applyMode(modeBtns[nextIdx].dataset.simMode);
        modeBtns[nextIdx]?.focus();
      }
    });
  });

  // Wire all 9 keyboard & mouse accessible station overlay buttons
  hitBtns.forEach((btn) => {
    const st = stationById[btn.dataset.simStation];
    if (!st) return;
    const onOver = () => {
      hoveredStation = st.id;
      if (paused) draw();
    };
    const onOut = () => {
      if (hoveredStation === st.id) {
        hoveredStation = null;
        if (paused) draw();
      }
    };
    const onClick = () => inspectStation(st);
    const onDblClick = () => onOpenNote?.(st.noteId);

    btn.addEventListener("mouseenter", onOver);
    btn.addEventListener("focus", onOver);
    btn.addEventListener("mouseleave", onOut);
    btn.addEventListener("blur", onOut);
    btn.addEventListener("click", onClick);
    btn.addEventListener("dblclick", onDblClick);

    simCleanups.push(() => {
      btn.removeEventListener("mouseenter", onOver);
      btn.removeEventListener("focus", onOver);
      btn.removeEventListener("mouseleave", onOut);
      btn.removeEventListener("blur", onOut);
      btn.removeEventListener("click", onClick);
      btn.removeEventListener("dblclick", onDblClick);
    });
  });

  rateSlider?.addEventListener("input", () => {
    rateMul = Number(rateSlider.value) || 1.0;
    if (rateVal) rateVal.textContent = `${rateMul.toFixed(1)}×`;
  });

  playBtn?.addEventListener("click", () => {
    paused = !paused;
    playBtn.textContent = paused ? "▶ 继续" : "⏸ 暂停";
    playBtn.setAttribute("aria-pressed", paused ? "true" : "false");
    if (!paused) ensureRunning();
    else if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    }
  });

  focusedNoteBtn?.addEventListener("click", () => {
    const nid = focusedNoteBtn.dataset.simNote;
    if (nid) onOpenNote?.(nid);
  });

  let io = null;
  if (typeof IntersectionObserver !== "undefined") {
    io = new IntersectionObserver(
      (entries) => {
        inViewport = Boolean(entries[0]?.isIntersecting);
        if (inViewport) ensureRunning();
        else if (rafId) {
          cancelAnimationFrame(rafId);
          rafId = 0;
        }
      },
      { threshold: 0.05 }
    );
    io.observe(section);
  }

  const onVis = () => {
    pageVisible = !document.hidden;
    if (pageVisible) ensureRunning();
    else if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    }
  };
  document.addEventListener("visibilitychange", onVis);

  const mo = new MutationObserver(() => draw());
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  if (playBtn && reducedMotion) {
    playBtn.textContent = "▶ 播放";
    playBtn.setAttribute("aria-pressed", "true");
  }

  seedInitialParticles();
  resizeCanvas();
  ensureRunning();

  simCleanups.push(() => {
    if (rafId) cancelAnimationFrame(rafId);
    io?.disconnect();
    mo.disconnect();
    document.removeEventListener("visibilitychange", onVis);
  });
}
