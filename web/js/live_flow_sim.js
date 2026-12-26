/**
 * IssueLens 研习手账 V6 — Samwho-Inspired Live Physical Backend Traffic Simulator
 *
 * - Real-time 60fps HTML5 Canvas Particle Simulation of IssueLens Full-Stack Pipeline:
 *   FastAPI Entry -> 3-Way Parallel Split (PG FTS GIN / pg_trgm / pgvector) ->
 *   RRF k=60 Fusion Funnel -> Redis Lua Idempotency Shield ->
 *   4-Step Agent FSM (with L4 No-LLM Circuit Breaker Bypass!) -> 0-Hallucination Gate
 * - 4 Interactive Hardware Mode Switches + Live QPS Rate Slider + Pause/Play
 * - Clickable Processing Stations that sync the 7-Layer Inspector & link straight to exact Notes
 * - Auto-paused when off-screen or tab hidden · prefers-reduced-motion static render fallback
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const SIM_MODES = [
  {
    id: "normal",
    code: "01",
    label: "正常混合流量",
    badge: "BALANCED HYBRID",
    summary: "每个 Issue 在 FastAPI 校验后并行分裂为 3 路召回，经 RRF k=60 融合、Redis 锁放行、Agent 4 步核验零幻觉输出。",
    p99: "19.4 ms",
    sla: "99.98%",
    dedupRate: "0%",
    accent: "sage",
    spawnMs: 560,
  },
  {
    id: "noise",
    code: "02",
    label: "注入 2.14.4 版本噪音",
    badge: "BAD CASE #1 · RRF RESCUE",
    summary: "琥珀色版本号噪音包击穿纯 FTS（顶部通道变暗降权），但 pg_trgm 与 pgvector 同步护送 #10842 在 RRF 漏斗实现 0.0595 逆转！",
    p99: "22.8 ms",
    sla: "99.96%",
    dedupRate: "12%",
    accent: "amber",
    spawnMs: 470,
  },
  {
    id: "burst",
    code: "03",
    label: "5× 并发洪峰 · Redis 锁",
    badge: "IDEMPOTENCY SHIELD",
    summary: "红色重复提交并发冲击：Redis SET NX EX 幂等护盾将 80% 重复包直接物理弹回（202 Reused），仅放行 1 个胜出包，节省 80% LLM Token！",
    p99: "6.2 ms",
    sla: "100.0%",
    dedupRate: "80%",
    accent: "rose",
    spawnMs: 260,
  },
  {
    id: "outage",
    code: "04",
    label: "触发 LLM 503 熔断降级",
    badge: "L4 NO-LLM FALLBACK",
    summary: "上游大模型 503 超时触发熔断器 OPEN！所有流量自动改道下方发光的 L4 无 LLM 确定性降级旁路直出，业务可用性保持 99.95% 零报错。",
    p99: "38.0 ms",
    sla: "99.95%",
    dedupRate: "100% 降级",
    accent: "violet",
    spawnMs: 440,
  },
];

// Logical 1200 × 382 coordinate map for crisp HiDPI rendering & hit-testing
const STATIONS = [
  { id: "entry", x: 108, y: 174, w: 128, h: 70, kicker: "01 ENTRY", title: "FastAPI", sub: "Pydantic v2", layerId: "arch-api", noteId: "kp-1.2.1", colorKey: "cobalt" },
  { id: "fts", x: 334, y: 58, w: 138, h: 68, kicker: "LEXICAL", title: "PG FTS · GIN", sub: "O(m+n) 归并", layerId: "arch-retrieval", noteId: "kp-3.1.2", colorKey: "sage" },
  { id: "trgm", x: 334, y: 174, w: 138, h: 68, kicker: "FUZZY", title: "pg_trgm", sub: "精确报错串", layerId: "arch-retrieval", noteId: "kp-3.1.3", colorKey: "cobalt" },
  { id: "vec", x: 334, y: 290, w: 138, h: 68, kicker: "SEMANTIC", title: "pgvector", sub: "22.9 MiB 向量", layerId: "arch-retrieval", noteId: "kp-3.2.3", colorKey: "violet" },
  { id: "rrf", x: 556, y: 174, w: 128, h: 74, kicker: "03 FUSION", title: "RRF k=60", sub: "0.0595 融合", layerId: "arch-retrieval", noteId: "kp-3.3.2", colorKey: "amber" },
  { id: "redis", x: 742, y: 174, w: 130, h: 70, kicker: "04 LOCK", title: "Redis Lua", sub: "NX EX 幂等盾", layerId: "arch-async", noteId: "kp-4.3.2", colorKey: "rose" },
  { id: "agent", x: 924, y: 146, w: 134, h: 70, kicker: "05 AGENT", title: "4-Step FSM", sub: "FastMCP 只读", layerId: "arch-agent", noteId: "kp-5.2.3", colorKey: "violet" },
  { id: "fallback", x: 924, y: 314, w: 144, h: 68, kicker: "L4 BYPASS", title: "无 LLM 兜底", sub: "确定性 Top-3", layerId: "arch-eval", noteId: "kp-6.3.1", colorKey: "teal" },
  { id: "gate", x: 1106, y: 174, w: 128, h: 72, kicker: "06 GATE", title: "0 幻觉门禁", sub: "SSE 实名校验", layerId: "arch-eval", noteId: "kp-6.2.1", colorKey: "sage" },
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

      <!-- Full-Width 60fps Interactive Physical Canvas -->
      <div class="sim-canvas-shell" id="sim-canvas-shell">
        <canvas class="sim-canvas" id="sim-flow-canvas" role="img" aria-label="IssueLens 实时后端请求粒子流动物理仿真画布，点击任意模块直达精讲"></canvas>
        <div class="sim-canvas-legend mono">
          <span><i class="leg-dot sage"></i> 正常检索请求</span>
          <span><i class="leg-dot amber"></i> 2.14.4 噪音包</span>
          <span><i class="leg-dot rose"></i> 并发重复包（Redis 弹回 202）</span>
          <span><i class="leg-dot teal"></i> L4 无 LLM 降级流</span>
          <span class="leg-tip">· 点击画布任意节点穿透精读</span>
        </div>
      </div>

      <!-- Dynamic Mode Engineering Explanation Strip -->
      <div class="sim-caption-bar" id="sim-caption-bar" aria-live="polite">
        <span class="sim-cap-badge mono ${escapeHtml(m.accent)}" id="sim-cap-badge">${escapeHtml(m.badge)}</span>
        <p class="sim-cap-text" id="sim-cap-text">${escapeHtml(m.summary)}</p>
        <button type="button" class="pill-action" id="sim-open-focused-note" data-sim-note="kp-3.3.2">精读当前核心机制 →</button>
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
  const LOGICAL_W = 1200;
  const LOGICAL_H = 382;

  let modeId = "normal";
  let rateMul = 1.0;
  let paused = reducedMotion;
  let inViewport = true;
  let pageVisible = !document.hidden;
  let rafId = 0;
  let lastTs = 0;
  let spawnAcc = 0;
  let hoveredStation = null;

  let passedCount = 128;
  let dedupCount = 14;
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
  const rateSlider = root.querySelector("#sim-rate-slider");
  const rateVal = root.querySelector("#sim-rate-val");
  const playBtn = root.querySelector("#sim-toggle-play");

  const stationById = Object.fromEntries(STATIONS.map((s) => [s.id, s]));

  function getPalette() {
    const isNight = document.documentElement.dataset.theme === "night";
    if (isNight) {
      return {
        bg: "#090c14",
        grid: "rgba(255, 255, 255, 0.032)",
        rail: "rgba(148, 163, 184, 0.17)",
        railActive: "rgba(96, 165, 250, 0.42)",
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
      railActive: "rgba(35, 88, 200, 0.35)",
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

  // Define directed curved pipe segments between stations
  function getSegment(fromId, toId) {
    const a = stationById[fromId];
    const b = stationById[toId];
    const p0 = { x: a.x + a.w / 2, y: a.y };
    const p1 = { x: b.x - b.w / 2, y: b.y };
    const cp = {
      x: (p0.x + p1.x) / 2,
      y: fromId === "redis" && toId === "fallback" ? 318 : fromId === "fallback" && toId === "gate" ? 318 : (p0.y + p1.y) / 2,
    };
    return { p0, cp, p1 };
  }

  function addRipple(x, y, colorKey, maxR = 28) {
    ripples.push({ x, y, r: 4, maxR, alpha: 0.85, colorKey });
  }

  function spawnWave() {
    const m = modeId;
    if (m === "burst") {
      // 1 winner + 3 crimson duplicates that bounce off Redis Lock
      particles.push({ seg: ["entry", "trgm"], t: 0, speed: 0.92, kind: "normal", colorKey: "sage", r: 4.5, isDup: false });
      for (let i = 0; i < 3; i += 1) {
        particles.push({
          seg: ["rrf", "redis"],
          t: -i * 0.14,
          speed: 1.05,
          kind: "dup",
          colorKey: "rose",
          r: 4.2,
          isDup: true,
        });
      }
      stationPulse.entry = 1;
      return;
    }

    const isNoise = m === "noise" && Math.random() < 0.72;
    const baseColor = isNoise ? "amber" : "sage";
    // Parallel 3-way split from FastAPI entry
    particles.push({ seg: ["entry", "fts"], t: 0, speed: isNoise ? 0.65 : 0.96, kind: isNoise ? "noise_drop" : "normal", colorKey: baseColor, r: 4.1 });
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
      if (particles.length < 48) spawnWave();
    }

    for (const k of Object.keys(stationPulse)) {
      stationPulse[k] = Math.max(0, stationPulse[k] - dt * 2.4);
    }

    const nextParticles = [];
    for (const p of particles) {
      p.t += dt * p.speed * rateMul;
      if (p.t < 0) {
        nextParticles.push(p);
        continue;
      }
      if (p.t < 1) {
        nextParticles.push(p);
        continue;
      }
      // Reached destination station!
      const dest = p.seg[1];
      stationPulse[dest] = 1;

      if (dest === "fts") {
        if (p.kind === "noise_drop") {
          // FTS drops noisy version token -> soft amber fade ripple
          addRipple(stationById.fts.x, stationById.fts.y, "amber", 20);
        } else {
          nextParticles.push({ seg: ["fts", "rrf"], t: 0, speed: 1.0, kind: p.kind, colorKey: p.colorKey, r: 4.0 });
        }
      } else if (dest === "trgm" || dest === "vec") {
        nextParticles.push({ seg: [dest, "rrf"], t: 0, speed: 1.02, kind: p.kind, colorKey: p.colorKey, r: 4.2 });
      } else if (dest === "rrf") {
        // Merge: emit 1 fused packet out of RRF (~every 2nd arrival to keep visual rhythm crisp)
        if (Math.random() < 0.55) {
          addRipple(stationById.rrf.x, stationById.rrf.y, modeId === "noise" ? "amber" : "cobalt", 26);
          nextParticles.push({ seg: ["rrf", "redis"], t: 0, speed: 1.05, kind: "fused", colorKey: modeId === "noise" ? "amber" : "sage", r: 4.7 });
        }
      } else if (dest === "redis") {
        if (p.isDup) {
          // Physical collision bounce back off Redis Lock shield!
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
          // Reroute smoothly down L4 No-LLM deterministic bypass!
          addRipple(stationById.agent.x, stationById.agent.y, "rose", 22);
          nextParticles.push({ seg: ["redis", "fallback"], t: 0, speed: 0.92, kind: "fallback", colorKey: "teal", r: 4.8 });
        } else {
          nextParticles.push({ seg: ["redis", "agent"], t: 0, speed: 0.96, kind: "agent", colorKey: "violet", r: 4.7 });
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

    // Advance bounce particles
    bounceParticles = bounceParticles
      .map((bp) => ({ ...bp, x: bp.x + bp.vx * dt, y: bp.y + bp.vy * dt, vy: bp.vy + 140 * dt, life: bp.life - dt * 1.9 }))
      .filter((bp) => bp.life > 0);

    // Advance shockwave ripples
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

  function roundRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
  }

  function draw() {
    const pal = getPalette();
    ctx.clearRect(0, 0, LOGICAL_W, LOGICAL_H);

    // Background + Subtle Engineering Dot Matrix
    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, LOGICAL_W, LOGICAL_H);
    ctx.fillStyle = pal.grid;
    for (let gx = 24; gx < LOGICAL_W; gx += 28) {
      for (let gy = 20; gy < LOGICAL_H; gy += 28) {
        ctx.fillRect(gx, gy, 1.5, 1.5);
      }
    }

    // Draw Pipes (Curved Bezier Channels)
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

    // Draw Ripples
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

    // Draw Moving Physical Request Particles (with glowing comet tails!)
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

    // Draw Redis Bounce-Back Duplicate Particles
    for (const bp of bounceParticles) {
      ctx.save();
      ctx.globalAlpha = Math.max(0, bp.life);
      ctx.fillStyle = pal.rose;
      ctx.beginPath();
      ctx.arc(bp.x, bp.y, 3.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Draw Processing Stations
    for (const st of STATIONS) {
      const isHover = hoveredStation === st.id;
      const isOutageAgent = modeId === "outage" && st.id === "agent";
      const isActiveFallback = modeId === "outage" && st.id === "fallback";
      const isDimFallback = modeId !== "outage" && st.id === "fallback";
      const isBurstShield = modeId === "burst" && st.id === "redis";
      const accent = isOutageAgent ? pal.rose : pal[st.colorKey] || pal.cobalt;
      const pulse = stationPulse[st.id] || 0;

      const x = st.x - st.w / 2;
      const y = st.y - st.h / 2;

      ctx.save();
      if (isDimFallback && !isHover) ctx.globalAlpha = 0.45;

      // Subtle glow when pulsed or hovered
      if (isHover || pulse > 0.15 || isActiveFallback || isBurstShield) {
        ctx.shadowColor = accent;
        ctx.shadowBlur = isHover ? 18 : 10 * Math.max(pulse, isActiveFallback || isBurstShield ? 0.7 : 0);
      }

      roundRect(x, y, st.w, st.h, 13);
      ctx.fillStyle = pal.boxBg;
      ctx.fill();

      ctx.lineWidth = isHover || isOutageAgent || isActiveFallback || isBurstShield ? 2 : 1.25;
      ctx.strokeStyle = isHover || pulse > 0.25 || isOutageAgent || isActiveFallback || isBurstShield ? accent : pal.boxBorder;
      ctx.stroke();
      ctx.shadowBlur = 0;

      // Redis Shield Bar in Burst Mode
      if (isBurstShield) {
        ctx.beginPath();
        ctx.moveTo(x - 6, y + 6);
        ctx.lineTo(x - 6, y + st.h - 6);
        ctx.strokeStyle = pal.rose;
        ctx.lineWidth = 3.2;
        ctx.lineCap = "round";
        ctx.stroke();
      }

      // Station Text (clean 18px vertical spacing between kicker / title / sub)
      ctx.textAlign = "center";
      ctx.font = '700 9.5px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillStyle = accent;
      ctx.fillText(isOutageAgent ? "CIRCUIT OPEN" : st.kicker, st.x, y + 18);

      ctx.font = '700 13px "Inter", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = pal.ink;
      ctx.fillText(st.title, st.x, y + 39);

      ctx.font = '500 10px "JetBrains Mono", ui-monospace, monospace';
      ctx.fillStyle = pal.inkSub;
      ctx.fillText(isOutageAgent ? "503 超时熔断" : st.sub, st.x, y + st.h - 11);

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

  function hitStation(clientX, clientY) {
    const r = canvas.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    const lx = ((clientX - r.left) / r.width) * LOGICAL_W;
    const ly = ((clientY - r.top) / r.height) * LOGICAL_H;
    for (const st of STATIONS) {
      if (lx >= st.x - st.w / 2 && lx <= st.x + st.w / 2 && ly >= st.y - st.h / 2 && ly <= st.y + st.h / 2) {
        return st;
      }
    }
    return null;
  }

  function applyMode(nextId) {
    const mode = SIM_MODES.find((m) => m.id === nextId) || SIM_MODES[0];
    modeId = mode.id;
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
    const modeNoteMap = { normal: "kp-3.3.2", noise: "kp-3.3.2", burst: "kp-4.3.2", outage: "kp-6.3.1" };
    if (focusedNoteBtn) focusedNoteBtn.dataset.simNote = modeNoteMap[modeId] || "kp-3.3.2";

    // Immediate visual burst so the user sees the switch instantly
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

  const onCanvasMove = (e) => {
    const hit = hitStation(e.clientX, e.clientY);
    const nextHover = hit?.id || null;
    if (nextHover !== hoveredStation) {
      hoveredStation = nextHover;
      canvas.style.cursor = hoveredStation ? "pointer" : "default";
      if (paused) draw();
    }
  };
  const onCanvasLeave = () => {
    if (hoveredStation) {
      hoveredStation = null;
      canvas.style.cursor = "default";
      if (paused) draw();
    }
  };
  const onCanvasClick = (e) => {
    const hit = hitStation(e.clientX, e.clientY);
    if (!hit) return;
    if (hit.layerId) onSelectLayer?.(hit.layerId);
    if (hit.noteId) onOpenNote?.(hit.noteId);
  };

  canvas.addEventListener("pointermove", onCanvasMove, { passive: true });
  canvas.addEventListener("pointerleave", onCanvasLeave);
  canvas.addEventListener("click", onCanvasClick);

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
    canvas.removeEventListener("pointermove", onCanvasMove);
    canvas.removeEventListener("pointerleave", onCanvasLeave);
    canvas.removeEventListener("click", onCanvasClick);
  });
}
