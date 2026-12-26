/**
 * IssueLens 研习手账 V5 — Flagship Visual Showcase Engine
 * Linear × Aceternity UI × Magic UI × Raycast × Stripe
 *
 * - 60fps 3D-Projected Neural & Architecture Constellation Canvas (auto-paused offscreen)
 * - 3D Perspective Tilting Glassmorphic Live Pipeline Stage + Animated SVG Laser Beams
 * - Interactive 3-Scenario Telemetry Switcher (RRF 逆转 · Redis 幂等 · Agent 降级)
 * - Exact Catalog-Verified Note Links + Full Keyboard / ARIA Accessibility
 * - Kinetic Count-Up Telemetry & Dual-Row Edge-Faded Infinite Marquee
 * - Scroll-Triggered Blur-to-Sharp Choreographed Reveals (prefers-reduced-motion safe)
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const HERO_SCENARIOS = [
  {
    id: "rrf",
    label: "Bad Case #1 · RRF 逆转",
    latency: "19.4 ms",
    badgeTop: "✦ #10842 升第 1 (+38% RRF)",
    badgeTopSub: "0.0431 → 0.0595 · k=60",
    badgeBottom: "⚡ Index Only · 0.408ms",
    badgeBottomSub: "0 回表 · PG 16 B+Tree",
    input: { title: "New Issue", sub: "v2.14.4 报错", noteId: "kp-1.2.1", aria: "打开 FastAPI 入口与请求模型精讲" },
    branches: [
      { key: "b0", kicker: "LEXICAL · GIN", title: "FTS + BM25", sub: "O(m+n) 归并", noteId: "kp-3.1.2", aria: "打开 PostgreSQL FTS 与 GIN 倒排索引精讲", active: true },
      { key: "b1", kicker: "FUZZY · TRGM", title: "pg_trgm 精确串", sub: "2.14.4 召回", noteId: "kp-3.1.3", aria: "打开 pg_trgm 精确报错与版本号模糊匹配精讲", active: true },
      { key: "b2", kicker: "SEMANTIC · VEC", title: "pgvector 向量", sub: "22.9 MiB 驻内存", noteId: "kp-3.2.3", aria: "打开 pgvector Exact Scan 与 HNSW 权衡精讲", active: true },
    ],
    hub: { title: "RRF k=60", sub: "0.0595 ↑", noteId: "kp-3.3.2", aria: "打开 RRF 混合融合排序精讲" },
    gate: { title: "0-Hallucination", sub: "Citation PASS ✓", noteId: "kp-6.2.1", aria: "打开引用强校验门禁精讲" },
    logs: [
      { ts: "0.8ms", tag: "API", cls: "cobalt", text: "POST /search validated (Pydantic v2) · query='2.14.4 timeout'" },
      { ts: "3.2ms", tag: "GIN", cls: "sage", text: "FTS + pg_trgm(0.41) + pgvector(22.9MiB) parallel recall" },
      { ts: "12.1ms", tag: "RRF", cls: "amber", text: "k=60 fusion -> #10842 promoted #4→#1 (vs distractor #11405)" },
      { ts: "19.4ms", tag: "GATE", cls: "violet", text: "Citation SQL gate PASS · 0 hallucinated issue IDs" },
    ],
  },
  {
    id: "redis",
    label: "并发幂等 · Redis 锁",
    latency: "6.2 ms",
    badgeTop: "🔒 Lua 原子解锁 · 0 误删",
    badgeTopSub: "SET NX EX + token 校验",
    badgeBottom: "⚡ 202 Accepted · ARQ",
    badgeBottomSub: "异步解耦 · 0 重复 Token",
    input: { title: "POST /triage", sub: "5× 并发重复提交", noteId: "kp-4.2.1", aria: "打开长耗时 AI 分诊异步化设计精讲" },
    branches: [
      { key: "b0", kicker: "IDEMPOTENT", title: "请求指纹去重", sub: "SHA256 复用", noteId: "kp-4.3.1", aria: "打开请求指纹幂等去重设计精讲", active: true },
      { key: "b1", kicker: "LOCK · LUA", title: "SET NX EX 锁", sub: "原子比对解锁", noteId: "kp-4.3.2", aria: "打开 Redis 分布式锁与 Lua 解锁精讲", active: true },
      { key: "b2", kicker: "WORKER · ARQ", title: "ARQ 独立进程", sub: "不阻塞主协程", noteId: "kp-4.2.2", aria: "打开 ARQ 异步 Worker 实战精讲", active: true },
    ],
    hub: { title: "State FSM", sub: "202 Accepted", noteId: "kp-4.2.3", aria: "打开显式任务状态机设计精讲" },
    gate: { title: "SSE Stream", sub: "实时推流 ✓", noteId: "kp-4.2.4", aria: "打开 FastAPI SSE 流式输出精讲" },
    logs: [
      { ts: "0.6ms", tag: "LOCK", cls: "amber", text: "SET lock:issue:10842 uuid-9f2a NX EX 30 -> OK (winner)" },
      { ts: "1.4ms", tag: "IDEM", cls: "cobalt", text: "4 concurrent duplicates hit SHA256 fingerprint -> 202 reused" },
      { ts: "3.8ms", tag: "ARQ", cls: "sage", text: "Job enqueued to Redis · FastAPI EventLoop unblocked" },
      { ts: "6.2ms", tag: "LUA", cls: "violet", text: "EVAL compare-and-del token match -> safe unlock ✓" },
    ],
  },
  {
    id: "agent",
    label: "受控 Agent · 4 步降级",
    latency: "42.0 ms",
    badgeTop: "🛡 4-Step 硬预算熔断",
    badgeTopSub: "FastMCP Read-Only 隔离",
    badgeBottom: "✦ L4 无 LLM 确定性兜底",
    badgeBottomSub: "Upstream 503 -> 0 报错",
    input: { title: "Triage FSM", sub: "LLM 上游 503", noteId: "kp-5.1.1", aria: "打开 OpenAI-Compatible 异步 SDK 调用精讲" },
    branches: [
      { key: "b0", kicker: "TOOL · MCP", title: "FastMCP 只读", sub: "白名单 3 工具", noteId: "kp-5.2.2", aria: "打开 FastMCP 只读工具封装精讲", active: true },
      { key: "b1", kicker: "BUDGET CAP", title: "max_steps ≤ 4", sub: "防死循环熔断", noteId: "kp-5.2.3", aria: "打开手写受控执行循环硬预算精讲", active: true },
      { key: "b2", kicker: "DEGRADE · L4", title: "错误码与兜底", sub: "退回无 LLM 基线", noteId: "kp-6.3.1", aria: "打开细粒度错误码与降级策略精讲", active: true },
    ],
    hub: { title: "4-Step FSM", sub: "Budget 2/4", noteId: "kp-5.2.3", aria: "打开受控 Agent 状态机硬预算精讲" },
    gate: { title: "L4 Fallback", sub: "结构化直出 ✓", noteId: "kp-6.2.1", aria: "打开引用门禁与无幻觉校验精讲" },
    logs: [
      { ts: "4.1ms", tag: "MCP", cls: "violet", text: "FastMCP tool search_similar_issues(read_only=True) -> 5 hits" },
      { ts: "14.8ms", tag: "FSM", cls: "amber", text: "LLM upstream timeout (503) -> circuit breaker OPEN" },
      { ts: "28.5ms", tag: "FALL", cls: "cobalt", text: "Degraded L4: deterministic RRF top-3 evidence synthesis" },
      { ts: "42.0ms", tag: "SSE", cls: "sage", text: "Streamed verified JSON + real issue links · SLA 99.9% ✓" },
    ],
  },
];

const MARQUEE_ROW_1 = [
  { badge: "PG 16", label: "MVCC 多版本快照 xmin/xmax", metric: "无锁读", color: "cobalt", noteId: "kp-3.4.1" },
  { badge: "RRF", label: "混合检索倒数秩融合 k=60", metric: "0.0595", color: "amber", noteId: "kp-3.3.2" },
  { badge: "B+TREE", label: "联合索引、回表与覆盖索引", metric: "0.408ms", color: "sage", noteId: "kp-2.3.2" },
  { badge: "PGVECTOR", label: "Exact Scan 与 HNSW 拐点权衡", metric: "22.9 MiB", color: "violet", noteId: "kp-3.2.3" },
  { badge: "GIN", label: "PostgreSQL 倒排索引与 ts_rank", metric: "O(m+n)", color: "teal", noteId: "kp-3.1.2" },
  { badge: "BM25", label: "词频饱和与文档长度归一", metric: "vs ts_rank", color: "amber", noteId: "kp-3.1.4" },
  { badge: "LC 146", label: "双向链表 + 哈希表手撕 LRU", metric: "O(1)", color: "sage", noteId: "kp-2.4.3" },
];

const MARQUEE_ROW_2 = [
  { badge: "REDIS", label: "分布式锁 SET NX EX + Lua 解锁", metric: "0 误删", color: "rose", noteId: "kp-4.3.2" },
  { badge: "ARQ", label: "显式异步任务状态机 202 Accepted", metric: "解耦长耗时", color: "cobalt", noteId: "kp-4.2.3" },
  { badge: "AGENT", label: "4-Step 受控有限状态机硬预算", metric: "零死循环", color: "violet", noteId: "kp-5.2.3" },
  { badge: "FASTMCP", label: "只读工具协议与沙箱隔离", metric: "Read-Only", color: "teal", noteId: "kp-5.2.2" },
  { badge: "GATE", label: "引用强校验门禁 · 拒绝编造", metric: "0 幻觉", color: "sage", noteId: "kp-6.2.1" },
  { badge: "ASYNCIO", label: "FastAPI 事件循环防阻塞排坑", metric: "非阻塞 I/O", color: "amber", noteId: "kp-5.3.4" },
  { badge: "SSE", label: "流式推送与断线清理机制", metric: "HTTP/1.1", color: "cobalt", noteId: "kp-4.2.4" },
];

function renderMarqueeItem(item, isClone = false) {
  return `
    <button type="button" class="marquee-chip" data-open-note="${escapeHtml(item.noteId)}"${
      isClone ? ' tabindex="-1" aria-hidden="true"' : ""
    }>
      <span class="mc-badge mono ${escapeHtml(item.color)}">${escapeHtml(item.badge)}</span>
      <span class="mc-label">${escapeHtml(item.label)}</span>
      <span class="mc-metric mono">${escapeHtml(item.metric)}</span>
    </button>`;
}

export function renderHeroShowcaseHtml({ progress, nodes, pdfCount, totalRealFigs }) {
  const uniqueDrills = nodes.filter((n) => Boolean(n.rich?.blindDrill?.buggyCode)).length;
  const sc = HERO_SCENARIOS[0];
  const [b0, b1, b2] = sc.branches;

  return `
    <!-- ==================== V5 CINEMATIC SPLIT HERO SHOWCASE (LINEAR × ACETERNITY × MAGIC UI) ==================== -->
    <section class="hero-showcase-band" id="hero-showcase-band" aria-label="IssueLens 旗舰交互舞台">
      <!-- Volumetric Aurora Mesh + Aceternity Overhead Spotlight + Interactive 3D Constellation Canvas -->
      <div class="hero-ambient-layer" aria-hidden="true">
        <div class="hero-spotlight-cone"></div>
        <div class="hero-aurora-orb orb-1"></div>
        <div class="hero-aurora-orb orb-2"></div>
        <div class="hero-aurora-orb orb-3"></div>
        <canvas class="hero-constellation-canvas" id="hero-constellation-canvas"></canvas>
        <div class="hero-grid-fade"></div>
      </div>

      <div class="hero-showcase-inner">
        <!-- LEFT COLUMN: Monumental Editorial Headline + Kinetic Telemetry + Border-Beam CTA -->
        <div class="hero-copy-col">
          <div class="hero-shimmer-pill mono">
            <span class="live-pulse" style="width:7px;height:7px;"></span>
            <span class="hsp-tag">LIVE STUDY OS</span>
            <span class="hsp-sep" aria-hidden="true">·</span>
            <span class="hsp-week">${escapeHtml(progress.currentWeek)}</span>
          </div>

          <h1 class="hero-flagship-title">
            把 12 周后端与 AI Agent，<br class="hero-title-br"/>读成一座<span class="hero-iridescent-text">可交互的工程博物馆</span>。
          </h1>

          <p class="hero-flagship-lead">
            融合桌面 <strong>学习规划</strong> 与 <strong>${pdfCount} 份教材级 PDF</strong>，全量 <strong>${nodes.length}</strong> 篇深挖精讲，每节自带<strong>4 步动态图解</strong>、<strong>红绿代码排坑</strong>、<strong>3 层连环追问</strong>与 <strong>${totalRealFigs} 张高清信息图</strong>。
          </p>

          <div class="hero-cta-row">
            <button type="button" class="cta-beam-btn" id="home-open-tomorrow">
              <span class="cta-beam-ring" aria-hidden="true"></span>
              <span class="cta-beam-inner">
                <span>进入 3.4.1 MVCC 精读</span>
                <span class="cta-arrow">→</span>
              </span>
            </button>
            <button type="button" class="hero-glass-btn" id="home-open-mock">
              <span class="hgb-dot violet"></span>
              <span>3 分钟模拟面试官</span>
            </button>
            <button type="button" class="hero-glass-btn" id="home-open-roadmap">
              <span>12 周知识地图</span>
            </button>
          </div>

          <!-- Kinetic Count-Up Live Telemetry Strip -->
          <div class="hero-kpi-strip" aria-label="系统核心工程指标">
            <div class="hero-kpi-item">
              <strong class="mono hero-kpi-num" data-count-to="${nodes.length}" data-count-fmt="int">${nodes.length}</strong>
              <span class="hero-kpi-lbl">教材级精讲节点</span>
            </div>
            <div class="hero-kpi-item">
              <strong class="mono hero-kpi-num" data-count-to="${uniqueDrills}" data-count-fmt="int">${uniqueDrills}</strong>
              <span class="hero-kpi-lbl">无剧透找茬源码</span>
            </div>
            <div class="hero-kpi-item">
              <strong class="mono hero-kpi-num" data-count-to="5856" data-count-fmt="comma">5,856</strong>
              <span class="hero-kpi-lbl">真实 Issue 压测库</span>
            </div>
            <div class="hero-kpi-item">
              <strong class="mono hero-kpi-num" data-count-to="0.408" data-count-fmt="ms">0.408ms</strong>
              <span class="hero-kpi-lbl">覆盖索引实测耗时</span>
            </div>
          </div>
        </div>

        <!-- RIGHT COLUMN: 3D PERSPECTIVE TILTING INTERACTIVE GLASSMORPHIC PIPELINE STAGE -->
        <div class="hero-visual-col">
          <div class="hero-3d-scene" id="hero-3d-scene">
            <div class="hero-3d-card border-beam-card" id="hero-3d-card">
              <span class="card-beam-border" aria-hidden="true"></span>

              <!-- Floating 3D Parallax Glass Chips -->
              <div class="hero-float-badge top-right" id="hero-float-top">
                <strong class="hfb-main mono">${escapeHtml(sc.badgeTop)}</strong>
                <span class="hfb-sub mono">${escapeHtml(sc.badgeTopSub)}</span>
              </div>
              <div class="hero-float-badge bottom-left" id="hero-float-bottom">
                <strong class="hfb-main mono">${escapeHtml(sc.badgeBottom)}</strong>
                <span class="hfb-sub mono">${escapeHtml(sc.badgeBottomSub)}</span>
              </div>

              <!-- Glass Window Header -->
              <div class="h3d-chrome">
                <div class="h3d-dots" aria-hidden="true">
                  <span class="dot-r"></span>
                  <span class="dot-y"></span>
                  <span class="dot-g"></span>
                </div>
                <div class="h3d-title mono">IssueLens · Live Pipeline Engine</div>
                <div class="h3d-latency mono" id="h3d-latency">
                  <span class="live-pulse" style="width:6px;height:6px;"></span>
                  <span id="h3d-latency-val">${escapeHtml(sc.latency)}</span>
                </div>
              </div>

              <!-- Scenario Selector Pills Inside 3D Card -->
              <div class="h3d-scenario-tabs" role="tablist" aria-label="切换实时管线演示场景">
                ${HERO_SCENARIOS.map(
                  (s, idx) => `
                  <button type="button" role="tab" aria-selected="${idx === 0 ? "true" : "false"}" tabindex="${idx === 0 ? "0" : "-1"}" class="h3d-sc-btn mono ${idx === 0 ? "active" : ""}" data-hero-scenario="${escapeHtml(s.id)}">
                    ${escapeHtml(s.label)}
                  </button>`
                ).join("")}
              </div>

              <!-- Animated Glowing SVG Laser Beam Architecture Visualizer -->
              <div class="h3d-diagram-stage">
                <svg class="hero-beam-svg" id="hero-beam-svg" viewBox="0 0 560 256" role="img" aria-label="IssueLens 实时混合检索与受控 Agent 激光管线图">
                  <defs>
                    <linearGradient id="beamGradCobalt" x1="0%" y1="0%" x2="100%" y2="0%">
                      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.15"/>
                      <stop offset="50%" stop-color="#60a5fa" stop-opacity="1"/>
                      <stop offset="100%" stop-color="#a78bfa" stop-opacity="0.25"/>
                    </linearGradient>
                    <linearGradient id="beamGradSage" x1="0%" y1="0%" x2="100%" y2="0%">
                      <stop offset="0%" stop-color="#34d399" stop-opacity="0.2"/>
                      <stop offset="50%" stop-color="#2dd4bf" stop-opacity="1"/>
                      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.2"/>
                    </linearGradient>
                    <linearGradient id="beamGradAmber" x1="0%" y1="0%" x2="100%" y2="0%">
                      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.2"/>
                      <stop offset="50%" stop-color="#f59e0b" stop-opacity="1"/>
                      <stop offset="100%" stop-color="#34d399" stop-opacity="0.3"/>
                    </linearGradient>
                    <filter id="neonGlow" x="-30%" y="-30%" width="160%" height="160%">
                      <feGaussianBlur stdDeviation="3.2" result="blur"/>
                      <feMerge>
                        <feMergeNode in="blur"/>
                        <feMergeNode in="SourceGraphic"/>
                      </feMerge>
                    </filter>
                  </defs>

                  <!-- Static Guide Rails -->
                  <g class="beam-rails" fill="none" stroke-width="1.5">
                    <path d="M 108 128 C 142 128, 146 44, 178 44" />
                    <path d="M 108 128 L 178 128" />
                    <path d="M 108 128 C 142 128, 146 212, 178 212" />
                    <path d="M 300 44 C 326 44, 328 128, 354 128" />
                    <path d="M 300 128 L 354 128" />
                    <path d="M 300 212 C 326 212, 328 128, 354 128" />
                    <path d="M 432 128 L 456 128" />
                  </g>

                  <!-- Animated Flowing Laser Beams -->
                  <g class="beam-pulses" fill="none" stroke-width="2.4" stroke-linecap="round" filter="url(#neonGlow)">
                    <path class="beam-path active" data-branch="b0" stroke="url(#beamGradSage)" d="M 108 128 C 142 128, 146 44, 178 44" />
                    <path class="beam-path active" data-branch="b1" stroke="url(#beamGradCobalt)" d="M 108 128 L 178 128" />
                    <path class="beam-path active" data-branch="b2" stroke="url(#beamGradCobalt)" d="M 108 128 C 142 128, 146 212, 178 212" />
                    <path class="beam-path active" data-branch="b0" stroke="url(#beamGradSage)" d="M 300 44 C 326 44, 328 128, 354 128" />
                    <path class="beam-path active" data-branch="b1" stroke="url(#beamGradAmber)" d="M 300 128 L 354 128" />
                    <path class="beam-path active" data-branch="b2" stroke="url(#beamGradAmber)" d="M 300 212 C 326 212, 328 128, 354 128" />
                    <path class="beam-path active" data-branch="gate" stroke="url(#beamGradAmber)" d="M 432 128 L 456 128" />
                  </g>

                  <!-- Interactive Clickable Pipeline Nodes -->
                  <!-- Input Node -->
                  <g class="svg-node clickable" id="svg-node-input" data-svg-note="${escapeHtml(sc.input.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(sc.input.aria)}">
                    <rect class="sn-box sn-input" x="8" y="94" width="100" height="68" rx="14" />
                    <text class="sn-kicker mono" x="58" y="114" text-anchor="middle">INPUT</text>
                    <text class="sn-title" id="svg-input-title" x="58" y="133" text-anchor="middle">${escapeHtml(sc.input.title)}</text>
                    <text class="sn-sub mono" id="svg-input-sub" x="58" y="150" text-anchor="middle">${escapeHtml(sc.input.sub)}</text>
                  </g>

                  <!-- Branch 0 (Top) -->
                  <g class="svg-node clickable" id="svg-node-b0" data-branch-node="b0" data-svg-note="${escapeHtml(b0.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(b0.aria)}">
                    <rect class="sn-box sn-sage" x="178" y="12" width="122" height="64" rx="13" />
                    <text class="sn-kicker mono" id="svg-b0-kicker" x="239" y="31" text-anchor="middle">${escapeHtml(b0.kicker)}</text>
                    <text class="sn-title" id="svg-b0-title" x="239" y="49" text-anchor="middle">${escapeHtml(b0.title)}</text>
                    <text class="sn-sub mono" id="svg-b0-sub" x="239" y="65" text-anchor="middle">${escapeHtml(b0.sub)}</text>
                  </g>

                  <!-- Branch 1 (Middle) -->
                  <g class="svg-node clickable" id="svg-node-b1" data-branch-node="b1" data-svg-note="${escapeHtml(b1.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(b1.aria)}">
                    <rect class="sn-box sn-cobalt" x="178" y="96" width="122" height="64" rx="13" />
                    <text class="sn-kicker mono" id="svg-b1-kicker" x="239" y="115" text-anchor="middle">${escapeHtml(b1.kicker)}</text>
                    <text class="sn-title" id="svg-b1-title" x="239" y="133" text-anchor="middle">${escapeHtml(b1.title)}</text>
                    <text class="sn-sub mono" id="svg-b1-sub" x="239" y="149" text-anchor="middle">${escapeHtml(b1.sub)}</text>
                  </g>

                  <!-- Branch 2 (Bottom) -->
                  <g class="svg-node clickable" id="svg-node-b2" data-branch-node="b2" data-svg-note="${escapeHtml(b2.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(b2.aria)}">
                    <rect class="sn-box sn-violet" x="178" y="180" width="122" height="64" rx="13" />
                    <text class="sn-kicker mono" id="svg-b2-kicker" x="239" y="199" text-anchor="middle">${escapeHtml(b2.kicker)}</text>
                    <text class="sn-title" id="svg-b2-title" x="239" y="217" text-anchor="middle">${escapeHtml(b2.title)}</text>
                    <text class="sn-sub mono" id="svg-b2-sub" x="239" y="233" text-anchor="middle">${escapeHtml(b2.sub)}</text>
                  </g>

                  <!-- Center Fusion Hub -->
                  <g class="svg-node clickable" id="svg-node-hub" data-svg-note="${escapeHtml(sc.hub.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(sc.hub.aria)}">
                    <circle class="sn-hub-halo" cx="393" cy="128" r="43" />
                    <circle class="sn-hub" cx="393" cy="128" r="37" />
                    <text class="sn-hub-title mono" id="svg-hub-title" x="393" y="124" text-anchor="middle">${escapeHtml(sc.hub.title)}</text>
                    <text class="sn-hub-sub mono" id="svg-hub-sub" x="393" y="141" text-anchor="middle">${escapeHtml(sc.hub.sub)}</text>
                  </g>

                  <!-- Output Verified Gate -->
                  <g class="svg-node clickable" id="svg-node-gate" data-svg-note="${escapeHtml(sc.gate.noteId)}" role="button" tabindex="0" aria-label="${escapeHtml(sc.gate.aria)}">
                    <rect class="sn-box sn-gate" x="456" y="94" width="96" height="68" rx="14" />
                    <text class="sn-kicker mono" x="504" y="114" text-anchor="middle">VERIFIED</text>
                    <text class="sn-title" id="svg-out-title" x="504" y="133" text-anchor="middle">${escapeHtml(sc.gate.title)}</text>
                    <text class="sn-sub mono" id="svg-out-sub" x="504" y="150" text-anchor="middle">${escapeHtml(sc.gate.sub)}</text>
                  </g>
                </svg>
              </div>

              <!-- Live Streaming Micro-Trace Terminal Feed -->
              <div class="h3d-terminal mono" id="h3d-terminal" aria-live="polite">
                ${sc.logs
                  .map(
                    (row, i) => `
                  <div class="h3d-log-row ${i === 0 ? "active" : ""}" data-log-idx="${i}">
                    <span class="h3d-log-ts">${escapeHtml(row.ts)}</span>
                    <span class="h3d-log-tag ${escapeHtml(row.cls)}">${escapeHtml(row.tag)}</span>
                    <span class="h3d-log-txt">${escapeHtml(row.text)}</span>
                  </div>`
                  )
                  .join("")}
              </div>

              <div class="h3d-foot mono">
                <span>点击上方任意管线模块直达对应精讲笔记</span>
                <button type="button" class="h3d-jump-btn mono" id="h3d-jump-trace">展开 7 层全链路回放 ↓</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ==================== VERCEL / LINEAR INFINITE DUAL-ROW KINETIC MARQUEE ==================== -->
    <section class="marquee-band" aria-label="核心技术栈与实测工程指标速览">
      <div class="marquee-row">
        <div class="marquee-track">
          ${MARQUEE_ROW_1.map((it) => renderMarqueeItem(it, false)).join("")}
          ${MARQUEE_ROW_1.map((it) => renderMarqueeItem(it, true)).join("")}
        </div>
      </div>
      <div class="marquee-row">
        <div class="marquee-track reverse">
          ${MARQUEE_ROW_2.map((it) => renderMarqueeItem(it, false)).join("")}
          ${MARQUEE_ROW_2.map((it) => renderMarqueeItem(it, true)).join("")}
        </div>
      </div>
    </section>
  `;
}

let activeCleanupFns = [];

export function cleanupShowcaseFx() {
  for (const fn of activeCleanupFns) {
    try {
      fn();
    } catch {
      // ignore teardown errors
    }
  }
  activeCleanupFns = [];
}

function mountConstellationCanvas(canvas, heroBand, reducedMotion) {
  if (!canvas || !heroBand) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  let rafId = 0;
  let isVisible = true;
  let isPageVisible = !document.hidden;
  let pointerX = 0.5;
  let pointerY = 0.5;
  let smoothX = 0.5;
  let smoothY = 0.5;

  const NODE_COUNT = 44;
  const nodes = [];

  function seedNodes() {
    nodes.length = 0;
    for (let i = 0; i < NODE_COUNT; i++) {
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        z: 0.35 + Math.random() * 0.95,
        vx: (Math.random() - 0.5) * 0.32,
        vy: (Math.random() - 0.5) * 0.26,
        r: 1.3 + Math.random() * 2.1,
        hue: i % 3 === 0 ? "sage" : i % 3 === 1 ? "cobalt" : "violet",
      });
    }
  }

  function resize() {
    const rect = heroBand.getBoundingClientRect();
    width = Math.max(320, Math.round(rect.width));
    height = Math.max(380, Math.round(rect.height));
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (nodes.length === 0) seedNodes();
    else {
      for (const n of nodes) {
        if (n.x > width) n.x = Math.random() * width;
        if (n.y > height) n.y = Math.random() * height;
      }
    }
    drawFrame(false);
  }

  function palette() {
    const isNight = document.documentElement.dataset.theme === "night";
    if (isNight) {
      return {
        sage: "52, 211, 153",
        cobalt: "96, 165, 250",
        violet: "167, 139, 250",
        line: "96, 165, 250",
        lineAlpha: 0.17,
        nodeAlpha: 0.72,
      };
    }
    return {
      sage: "20, 122, 91",
      cobalt: "35, 88, 200",
      violet: "94, 75, 209",
      line: "35, 88, 200",
      lineAlpha: 0.12,
      nodeAlpha: 0.48,
    };
  }

  function drawFrame(advance = true) {
    if (!width || !height) return;
    ctx.clearRect(0, 0, width, height);
    const pal = palette();

    smoothX += (pointerX - smoothX) * 0.05;
    smoothY += (pointerY - smoothY) * 0.05;
    const parallaxX = (smoothX - 0.5) * 28;
    const parallaxY = (smoothY - 0.5) * 22;

    const proj = nodes.map((n) => {
      if (advance) {
        n.x += n.vx * n.z;
        n.y += n.vy * n.z;
        if (n.x < -20) n.x = width + 20;
        if (n.x > width + 20) n.x = -20;
        if (n.y < -20) n.y = height + 20;
        if (n.y > height + 20) n.y = -20;
      }
      return {
        px: n.x + parallaxX * n.z,
        py: n.y + parallaxY * n.z,
        z: n.z,
        r: n.r,
        hue: n.hue,
      };
    });

    const maxDist = 152;
    for (let i = 0; i < proj.length; i++) {
      const a = proj[i];
      for (let j = i + 1; j < proj.length; j++) {
        const b = proj[j];
        const dx = a.px - b.px;
        const dy = a.py - b.py;
        const d2 = dx * dx + dy * dy;
        if (d2 < maxDist * maxDist) {
          const ratio = 1 - Math.sqrt(d2) / maxDist;
          ctx.beginPath();
          ctx.strokeStyle = `rgba(${pal.line}, ${(ratio * pal.lineAlpha).toFixed(3)})`;
          ctx.lineWidth = 0.9 * ratio + 0.3;
          ctx.moveTo(a.px, a.py);
          ctx.lineTo(b.px, b.py);
          ctx.stroke();
        }
      }
    }

    for (const p of proj) {
      const rgb = pal[p.hue];
      const alpha = (pal.nodeAlpha * (0.45 + 0.55 * p.z)).toFixed(3);
      ctx.beginPath();
      ctx.fillStyle = `rgba(${rgb}, ${alpha})`;
      ctx.arc(p.px, p.py, p.r * (0.75 + 0.35 * p.z), 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function loop() {
    rafId = 0;
    if (!isVisible || !isPageVisible || reducedMotion) return;
    drawFrame(true);
    rafId = requestAnimationFrame(loop);
  }

  function ensureRunning() {
    if (!reducedMotion && isVisible && isPageVisible && !rafId) {
      rafId = requestAnimationFrame(loop);
    }
  }

  const onMove = (e) => {
    const r = heroBand.getBoundingClientRect();
    if (!r.width || !r.height) return;
    pointerX = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
    pointerY = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height));
  };
  const onVis = () => {
    isPageVisible = !document.hidden;
    if (isPageVisible) ensureRunning();
    else if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    }
  };

  let ro = null;
  if (typeof ResizeObserver !== "undefined") {
    ro = new ResizeObserver(() => resize());
    ro.observe(heroBand);
  } else {
    window.addEventListener("resize", resize, { passive: true });
  }

  let io = null;
  if (typeof IntersectionObserver !== "undefined") {
    io = new IntersectionObserver(
      (entries) => {
        isVisible = Boolean(entries[0]?.isIntersecting);
        if (isVisible) ensureRunning();
        else if (rafId) {
          cancelAnimationFrame(rafId);
          rafId = 0;
        }
      },
      { threshold: 0.02 }
    );
    io.observe(heroBand);
  }

  const mo = new MutationObserver(() => drawFrame(false));
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  heroBand.addEventListener("pointermove", onMove, { passive: true });
  document.addEventListener("visibilitychange", onVis);

  resize();
  ensureRunning();

  activeCleanupFns.push(() => {
    if (rafId) cancelAnimationFrame(rafId);
    ro?.disconnect();
    io?.disconnect();
    mo.disconnect();
    window.removeEventListener("resize", resize);
    heroBand.removeEventListener("pointermove", onMove);
    document.removeEventListener("visibilitychange", onVis);
  });
}

function mount3DTiltCard(scene, card, reducedMotion) {
  if (!scene || !card || reducedMotion) return;
  let targetRx = 0;
  let targetRy = 0;
  let curRx = 0;
  let curRy = 0;
  let rafId = 0;

  function step() {
    rafId = 0;
    curRx += (targetRx - curRx) * 0.12;
    curRy += (targetRy - curRy) * 0.12;
    card.style.transform = `rotateX(${curRx.toFixed(2)}deg) rotateY(${curRy.toFixed(2)}deg)`;
    if (Math.abs(targetRx - curRx) > 0.03 || Math.abs(targetRy - curRy) > 0.03) {
      rafId = requestAnimationFrame(step);
    }
  }

  const onMove = (e) => {
    if (e.pointerType === "touch") return;
    const r = scene.getBoundingClientRect();
    const nx = (e.clientX - r.left) / Math.max(1, r.width) - 0.5;
    const ny = (e.clientY - r.top) / Math.max(1, r.height) - 0.5;
    targetRy = nx * 11;
    targetRx = -ny * 9;
    card.style.setProperty("--mx", `${(e.clientX - r.left).toFixed(1)}px`);
    card.style.setProperty("--my", `${(e.clientY - r.top).toFixed(1)}px`);
    if (!rafId) rafId = requestAnimationFrame(step);
  };

  const onLeave = () => {
    targetRx = 0;
    targetRy = 0;
    if (!rafId) rafId = requestAnimationFrame(step);
  };

  scene.addEventListener("pointermove", onMove, { passive: true });
  scene.addEventListener("pointerleave", onLeave);

  activeCleanupFns.push(() => {
    if (rafId) cancelAnimationFrame(rafId);
    scene.removeEventListener("pointermove", onMove);
    scene.removeEventListener("pointerleave", onLeave);
    card.style.transform = "";
  });
}

function mountKineticCountUp(root, reducedMotion) {
  if (reducedMotion) return;
  const nums = Array.from(root.querySelectorAll("[data-count-to]"));
  if (!nums.length) return;
  const start = performance.now();
  const duration = 900;
  let rafId = 0;

  function formatVal(val, fmt) {
    if (fmt === "comma") return Math.round(val).toLocaleString("en-US");
    if (fmt === "ms") return `${val.toFixed(3)}ms`;
    return String(Math.round(val));
  }

  function tick(now) {
    const t = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - t, 3);
    for (const el of nums) {
      const target = Number(el.dataset.countTo || 0);
      const fmt = el.dataset.countFmt || "int";
      el.textContent = formatVal(target * eased, fmt);
    }
    if (t < 1) rafId = requestAnimationFrame(tick);
  }
  rafId = requestAnimationFrame(tick);
  activeCleanupFns.push(() => {
    if (rafId) cancelAnimationFrame(rafId);
  });
}

function mountScrollReveals(root, reducedMotion) {
  const targets = Array.from(root.querySelectorAll(".reveal-on-scroll"));
  if (!targets.length) return;
  if (reducedMotion || typeof IntersectionObserver === "undefined") {
    targets.forEach((el) => el.classList.add("is-revealed"));
    return;
  }

  const io = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-revealed");
          io.unobserve(entry.target);
        }
      }
    },
    { threshold: 0.06, rootMargin: "0px 0px -24px 0px" }
  );

  for (const el of targets) {
    const rect = el.getBoundingClientRect();
    if (rect.top < window.innerHeight * 0.96) {
      el.classList.add("is-revealed");
    } else {
      io.observe(el);
    }
  }

  activeCleanupFns.push(() => io.disconnect());
}

export function mountShowcaseFx(root, { onOpenNote } = {}) {
  cleanupShowcaseFx();
  if (!root) return;

  const reducedMotion = Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches);

  const heroBand = root.querySelector("#hero-showcase-band");
  const canvas = root.querySelector("#hero-constellation-canvas");
  mountConstellationCanvas(canvas, heroBand, reducedMotion);

  const scene = root.querySelector("#hero-3d-scene");
  const card = root.querySelector("#hero-3d-card");
  mount3DTiltCard(scene, card, reducedMotion);

  mountKineticCountUp(root, reducedMotion);
  mountScrollReveals(root, reducedMotion);

  // Interactive 3-Scenario Switcher inside 3D Glass Hero Card (updates ALL 6 SVG nodes + beams + ARIA!)
  let activeLogIdx = 0;
  const scBtns = Array.from(root.querySelectorAll("[data-hero-scenario]"));
  const latVal = root.querySelector("#h3d-latency-val");
  const floatTop = root.querySelector("#hero-float-top");
  const floatBottom = root.querySelector("#hero-float-bottom");
  const terminal = root.querySelector("#h3d-terminal");
  const beamPaths = Array.from(root.querySelectorAll(".beam-path"));

  const setText = (sel, val) => {
    const el = root.querySelector(sel);
    if (el) el.textContent = val;
  };
  const setNodeMeta = (sel, noteId, aria, dimmed = false) => {
    const el = root.querySelector(sel);
    if (!el) return;
    if (noteId) el.dataset.svgNote = noteId;
    if (aria) el.setAttribute("aria-label", aria);
    el.classList.toggle("dimmed", Boolean(dimmed));
  };

  function applyScenario(idx) {
    activeLogIdx = 0;
    const sc = HERO_SCENARIOS[idx] || HERO_SCENARIOS[0];
    scBtns.forEach((b, i) => {
      const act = i === idx;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
      b.setAttribute("tabindex", act ? "0" : "-1");
    });
    if (latVal) latVal.textContent = sc.latency;
    if (floatTop) {
      floatTop.innerHTML = `<strong class="hfb-main mono">${escapeHtml(sc.badgeTop)}</strong><span class="hfb-sub mono">${escapeHtml(sc.badgeTopSub)}</span>`;
    }
    if (floatBottom) {
      floatBottom.innerHTML = `<strong class="hfb-main mono">${escapeHtml(sc.badgeBottom)}</strong><span class="hfb-sub mono">${escapeHtml(sc.badgeBottomSub)}</span>`;
    }

    // Update Input, 3 Branches, Hub & Gate dynamically
    setText("#svg-input-title", sc.input.title);
    setText("#svg-input-sub", sc.input.sub);
    setNodeMeta("#svg-node-input", sc.input.noteId, sc.input.aria, false);

    const activeBranchKeys = new Set(["gate"]);
    sc.branches.forEach((br) => {
      setText(`#svg-${br.key}-kicker`, br.kicker);
      setText(`#svg-${br.key}-title`, br.title);
      setText(`#svg-${br.key}-sub`, br.sub);
      setNodeMeta(`#svg-node-${br.key}`, br.noteId, br.aria, !br.active);
      if (br.active) activeBranchKeys.add(br.key);
    });

    setText("#svg-hub-title", sc.hub.title);
    setText("#svg-hub-sub", sc.hub.sub);
    setNodeMeta("#svg-node-hub", sc.hub.noteId, sc.hub.aria, false);

    setText("#svg-out-title", sc.gate.title);
    setText("#svg-out-sub", sc.gate.sub);
    setNodeMeta("#svg-node-gate", sc.gate.noteId, sc.gate.aria, false);

    beamPaths.forEach((p) => {
      p.classList.toggle("active", activeBranchKeys.has(p.dataset.branch || ""));
    });

    if (terminal) {
      terminal.innerHTML = sc.logs
        .map(
          (row, i) => `
        <div class="h3d-log-row ${i === 0 ? "active" : ""}" data-log-idx="${i}">
          <span class="h3d-log-ts">${escapeHtml(row.ts)}</span>
          <span class="h3d-log-tag ${escapeHtml(row.cls)}">${escapeHtml(row.tag)}</span>
          <span class="h3d-log-txt">${escapeHtml(row.text)}</span>
        </div>`
        )
        .join("");
    }
  }

  scBtns.forEach((btn, idx) => {
    btn.addEventListener("click", () => applyScenario(idx));
    btn.addEventListener("keydown", (e) => {
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % scBtns.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + scBtns.length) % scBtns.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = scBtns.length - 1;
      if (nextIdx >= 0) {
        e.preventDefault();
        applyScenario(nextIdx);
        scBtns[nextIdx]?.focus();
      }
    });
  });

  // Gentle live log row highlight pulse every 2.2s
  let logTimer = 0;
  if (!reducedMotion && terminal) {
    logTimer = window.setInterval(() => {
      const rows = terminal.querySelectorAll(".h3d-log-row");
      if (!rows.length) return;
      activeLogIdx = (activeLogIdx + 1) % rows.length;
      rows.forEach((r, i) => r.classList.toggle("active", i === activeLogIdx));
    }, 2200);
    activeCleanupFns.push(() => clearInterval(logTimer));
  }

  // Clickable SVG nodes inside 3D Hero Card
  root.querySelectorAll("[data-svg-note]").forEach((el) => {
    const go = () => {
      const nid = el.dataset.svgNote;
      if (nid && onOpenNote) onOpenNote(nid);
    };
    el.addEventListener("click", go);
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        go();
      }
    });
  });

  // Smooth jump down to 7-Layer Live Trace Stage
  root.querySelector("#h3d-jump-trace")?.addEventListener("click", () => {
    const stage = root.querySelector("#arch-stage-root");
    if (stage) stage.scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth", block: "start" });
  });
}
