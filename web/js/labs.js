/**
 * Sunlit Editorial Interactive Engineering Labs (Milestone 4 Polished)
 * Supports both standalone Lab Workspace and inline embedding inside Study Notes,
 * with full Sunlit Paper + Eye-Care Night theme awareness and live HashMap inspection.
 */

import { renderLiveFlowSimHtml, mountLiveFlowSim, cleanupLiveFlowSim } from "./live_flow_sim.js";

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

let activeLabId = "hybrid-rrf";
let activeLoopRaf = null;

export function stopLabAnimations() {
  if (activeLoopRaf) {
    cancelAnimationFrame(activeLoopRaf);
    activeLoopRaf = null;
  }
  cleanupLiveFlowSim();
}

export function setActiveLab(id) {
  activeLabId = id;
}

export function renderLabsPage(container, onSelectLab = null, appData = null, actions = null) {
  stopLabAnimations();

  const nodeMap = new Map((appData?.nodes || []).map((n) => [n.id, n]));
  const statusTag = (nodeId, fallbackWeek) => {
    const n = nodeMap.get(nodeId);
    if (!n) return fallbackWeek;
    const st = n.status === "mastered" ? "已真过关 ✓" : n.status === "partial" ? "48h 复测" : "S 级待攻克";
    return `${n.week} · ${n.code} · ${st}`;
  };

  const tabs = [
    { id: "hybrid-rrf", k: statusTag("kp-3.3.2", "W03 · 搜索融合"), title: "混合检索 × RRF 融合", sub: "亲手调权重看 2.14.4 如何逆转排第 1" },
    { id: "mvcc", k: statusTag("kp-3.4.1", "W03 · 事务快照"), title: "PG MVCC 多版本快照", sub: "两事务并发读写对比 RC 与 RR" },
    { id: "asyncio-loop", k: statusTag("kp-4.2.0", "W04 · 异步防卡死"), title: "FastAPI 事件循环阻塞", sub: "一眼看懂同步阻塞为什么卡死全站" },
    { id: "lru-cache", k: statusTag("kp-2.4.3", "W02 · LC 146"), title: "LRU 双向链表 + 哈希", sub: "单步演示 O(1) 提头与淘汰删键" },
    { id: "live-flow", k: "全栈全景 · IssueLens", title: "全栈请求流量仿真", sub: "看一条提问如何穿过搜索、锁与 Agent" },
  ];

  container.innerHTML = `
    <div class="container-wide">
      <div class="anim-rise" style="margin-bottom:24px;">
        <span class="eyebrow mono">INTERACTIVE SANDBOXES · 亲手点一点就看懂</span>
        <h1 class="hero-headline" style="font-size:29px;margin-bottom:8px;">互动原理演练台</h1>
        <p style="margin:0;color:var(--ink-secondary);font-size:14.5px;">看不懂干巴巴的文字时来这里：选一个下面的原理模型，亲手调参数、点按钮，亲眼看见底层是怎么一步步跑起来的。</p>
      </div>

      <div class="lab-switcher stagger-grid" role="tablist" aria-label="互动原理演练台切换">
        ${tabs
          .map(
            (t) => `
          <button type="button" role="tab" aria-selected="${activeLabId === t.id ? "true" : "false"}" class="lab-pill-card ${activeLabId === t.id ? "active" : ""}" data-lab="${t.id}">
            <div class="mono" style="font-size:10.5px;color:var(--cobalt);font-weight:700;margin-bottom:4px;">${escapeHtml(t.k)}</div>
            <div style="font-size:14.5px;font-weight:700;margin-bottom:3px;">${t.title}</div>
            <div style="font-size:12px;color:var(--ink-muted);line-height:1.45;">${t.sub}</div>
          </button>`
          )
          .join("")}
      </div>

      <div class="lab-shell anim-rise" id="lab-mount-target" role="tabpanel" aria-label="当前实验区"></div>
    </div>
  `;

  const tabBtns = Array.from(container.querySelectorAll("[data-lab]"));
  const mountTarget = container.querySelector("#lab-mount-target");
  tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeLabId = btn.dataset.lab;
      tabBtns.forEach((b) => {
        const isAct = b.dataset.lab === activeLabId;
        b.classList.toggle("active", isAct);
        b.setAttribute("aria-selected", isAct ? "true" : "false");
      });
      if (typeof onSelectLab === "function") onSelectLab(activeLabId);
      mountSingleLab(activeLabId, mountTarget, actions);
    });
  });

  mountSingleLab(activeLabId, mountTarget, actions);
}

export function mountSingleLab(labId, stage, actions = null) {
  stopLabAnimations();
  if (!stage) return;
  if (labId === "hybrid-rrf") mountHybridRRFLab(stage);
  else if (labId === "mvcc") mountMVCCLab(stage);
  else if (labId === "asyncio-loop") mountAsyncioLab(stage);
  else if (labId === "lru-cache") mountLRULab(stage);
  else if (labId === "live-flow") {
    stage.innerHTML = `<div class="lab-live-flow-wrap">${renderLiveFlowSimHtml()}</div>`;
    const sec = stage.querySelector(".reveal-on-scroll");
    if (sec) sec.classList.add("is-revealed");
    mountLiveFlowSim(stage, {
      onOpenNote: (nid) => actions?.openNote?.(nid),
    });
  }
}

/* ==================== 1. Hybrid Search + RRF (Static Slider DOM, Zero Drag-Break) ==================== */
function mountHybridRRFLab(stage) {
  const defaults = { badCase: true, k: 60, wFts: 1.0, wTrgm: 1.0, wVec: 0.9, sig: 0.012 };
  const cfg = { ...defaults };

  const candidates = [
    {
      num: 10842,
      title: "PydanticSchemaGenerationError when using Generic with Annotated validator (v2.9.2)",
      truth: true,
      ftsOk: 1,
      ftsBad: null,
      trgm: 1,
      vec: 1,
      sameExc: true,
      note: "真正历史原帖（老版本 2.9.2 同款根因）",
    },
    {
      num: 11405,
      title: "Release notes & regression checklist for Pydantic 2.14.4",
      truth: false,
      ftsOk: 5,
      ftsBad: 1,
      trgm: 4,
      vec: 5,
      sameExc: false,
      note: "干扰帖：只因含 2.14.4 被 FTS 顶到第 1",
    },
    {
      num: 10319,
      title: "SchemaGenerationError on recursive TypeAliasType inside Union",
      truth: false,
      ftsOk: 2,
      ftsBad: null,
      trgm: 2,
      vec: 2,
      sameExc: true,
      note: "困难负样本：报错类名极像但复现结构不同",
    },
    {
      num: 11290,
      title: "ValidationError message formatting changed in 2.14.4",
      truth: false,
      ftsOk: 4,
      ftsBad: 2,
      trgm: 5,
      vec: 4,
      sameExc: false,
      note: "版本号噪音帖：异常类型完全不同",
    },
  ];

  // Build static slider controls ONCE so pointer drag & keyboard arrows never lose focus!
  stage.innerHTML = `
    <div class="lab-split">
      <div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:4px;">
          <span class="eyebrow mono" style="margin-bottom:0;">BAD CASE #1 · 2.14.4 实时调参</span>
          <button type="button" class="pill-action mono" id="rrf-reset">重置 ↻</button>
        </div>
        <h3 style="margin:0 0 12px;font-family:var(--font-serif);font-size:19px;">切换查询与 RRF 权重</h3>

        <div style="display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap;">
          <button type="button" class="filter-tab active" id="rrf-bad">含版本号 "2.14.4"</button>
          <button type="button" class="filter-tab" id="rrf-ok">剥离版本号查询</button>
        </div>

        <div class="slider-row">
          <div class="slider-row-top"><span>RRF 平滑常数 <code>k</code></span><strong class="mono" id="val-k">${cfg.k}</strong></div>
          <input type="range" id="sl-k" aria-label="RRF 平滑常数 k" min="1" max="120" value="${cfg.k}" />
        </div>
        <div class="slider-row">
          <div class="slider-row-top"><span>GIN 全文权重 (FTS)</span><strong class="mono" id="val-fts">${cfg.wFts.toFixed(1)}</strong></div>
          <input type="range" id="sl-fts" aria-label="GIN 全文权重" min="0" max="2" step="0.1" value="${cfg.wFts}" />
        </div>
        <div class="slider-row">
          <div class="slider-row-top"><span>pg_trgm 模糊权重</span><strong class="mono" id="val-trgm">${cfg.wTrgm.toFixed(1)}</strong></div>
          <input type="range" id="sl-trgm" aria-label="pg_trgm 模糊权重" min="0" max="2" step="0.1" value="${cfg.wTrgm}" />
        </div>
        <div class="slider-row">
          <div class="slider-row-top"><span>pgvector 语义权重 (0 = 纯规则)</span><strong class="mono" id="val-vec">${cfg.wVec.toFixed(1)}</strong></div>
          <input type="range" id="sl-vec" aria-label="pgvector 语义权重" min="0" max="2" step="0.1" value="${cfg.wVec}" />
        </div>

        <div id="rrf-verdict"></div>
      </div>

      <div>
        <span class="eyebrow mono">实时融合排序 · SCORE = Σ w / (k + rank) + signal</span>
        <div id="rrf-rank-list"></div>
      </div>
    </div>
  `;

  const slK = stage.querySelector("#sl-k");
  const slFts = stage.querySelector("#sl-fts");
  const slTrgm = stage.querySelector("#sl-trgm");
  const slVec = stage.querySelector("#sl-vec");
  const btnBad = stage.querySelector("#rrf-bad");
  const btnOk = stage.querySelector("#rrf-ok");
  const valK = stage.querySelector("#val-k");
  const valFts = stage.querySelector("#val-fts");
  const valTrgm = stage.querySelector("#val-trgm");
  const valVec = stage.querySelector("#val-vec");
  const verdictEl = stage.querySelector("#rrf-verdict");
  const rankListEl = stage.querySelector("#rrf-rank-list");

  function updateResults() {
    valK.textContent = String(cfg.k);
    valFts.textContent = cfg.wFts.toFixed(1);
    valTrgm.textContent = cfg.wTrgm.toFixed(1);
    valVec.textContent = cfg.wVec.toFixed(1);
    btnBad.classList.toggle("active", cfg.badCase);
    btnOk.classList.toggle("active", !cfg.badCase);

    const scored = candidates
      .map((c) => {
        const fr = cfg.badCase ? c.ftsBad : c.ftsOk;
        const sFts = fr ? cfg.wFts / (cfg.k + fr) : 0;
        const sTrgm = cfg.wTrgm / (cfg.k + c.trgm);
        const sVec = cfg.wVec > 0 ? cfg.wVec / (cfg.k + c.vec) : 0;
        const sSig = c.sameExc ? cfg.sig : 0;
        return { ...c, fr, sFts, sTrgm, sVec, sSig, total: sFts + sTrgm + sVec + sSig };
      })
      .sort((a, b) => b.total - a.total);

    const topIsTruth = scored[0].truth;
    verdictEl.style.cssText = `padding:13px 15px;border-radius:12px;background:${topIsTruth ? "var(--sage-soft)" : "var(--rose-soft)"};border:1px solid ${topIsTruth ? "var(--sage-border)" : "var(--rose-border)"};font-size:13px;line-height:1.65;`;
    verdictEl.innerHTML = topIsTruth
      ? `<strong>✓ 原帖 #10842 稳居 Top-1：</strong>尽管 FTS 因 <code>plainto_tsquery</code> 强绑 <code>2.14.4</code> 漏召回，<code>pg_trgm + RRF(k=${cfg.k}) + 信号加权</code> 依然稳稳拉回！`
      : `<strong>⚠ 噪音帖篡位！</strong>调低了多路兜底权重后，仅命中版本号的发布帖冲上第一。试试调高 <code>pg_trgm</code> 或点击「剥离版本号查询」！`;

    rankListEl.innerHTML = scored
      .map(
        (item, idx) => `
      <div class="rank-item ${item.truth ? "truth" : ""}">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:5px;">
          <div>
            <span class="mono" style="font-weight:700;color:${item.truth ? "var(--sage)" : "var(--cobalt)"};margin-right:6px;">#${idx + 1}</span>
            <strong style="font-size:14px;">#${item.num} ${escapeHtml(item.title)}</strong>
            <div style="font-size:12px;color:var(--ink-muted);margin-top:2px;">${escapeHtml(item.note)}</div>
          </div>
          <span class="mono" style="font-weight:700;color:var(--sage);flex-shrink:0;">${item.total.toFixed(4)}</span>
        </div>
        <div class="mono" style="font-size:11px;color:var(--ink-secondary);display:flex;flex-wrap:wrap;gap:12px;">
          <span>FTS: ${item.fr ? `#${item.fr}` : '<b style="color:var(--rose)">MISS</b>'}</span>
          <span>trgm: #${item.trgm}</span>
          <span>Vector: ${cfg.wVec > 0 ? `#${item.vec}` : "OFF"}</span>
          <span>Signal: ${item.sameExc ? `+${item.sSig.toFixed(3)}` : "0"}</span>
        </div>
      </div>`
      )
      .join("");
  }

  stage.querySelector("#rrf-reset").addEventListener("click", () => {
    Object.assign(cfg, defaults);
    slK.value = String(cfg.k);
    slFts.value = String(cfg.wFts);
    slTrgm.value = String(cfg.wTrgm);
    slVec.value = String(cfg.wVec);
    updateResults();
  });
  btnBad.addEventListener("click", () => { cfg.badCase = true; updateResults(); });
  btnOk.addEventListener("click", () => { cfg.badCase = false; updateResults(); });
  slK.addEventListener("input", () => { cfg.k = Number(slK.value); updateResults(); });
  slFts.addEventListener("input", () => { cfg.wFts = Number(slFts.value); updateResults(); });
  slTrgm.addEventListener("input", () => { cfg.wTrgm = Number(slTrgm.value); updateResults(); });
  slVec.addEventListener("input", () => { cfg.wVec = Number(slVec.value); updateResults(); });

  updateResults();
}

/* ==================== 2. PostgreSQL MVCC ==================== */
function mountMVCCLab(stage) {
  const sim = {
    iso: "RC",
    txA: "IDLE",
    txB: "IDLE",
    bSnapBeforeA: false,
    tuples: [{ id: "Tuple v1", val: 'status = "open"', xmin: 100, xmax: 0 }],
    lastRead: "点击下方按钮依次启动 Tx B 与 Tx A，观察可见性变化",
  };

  function visibleToB(t) {
    const aCommitted = sim.txA === "COMMITTED" && (sim.iso === "RC" || !sim.bSnapBeforeA);
    const created = t.xmin === 100 || (t.xmin === 101 && aCommitted);
    if (!created) return false;
    return !(t.xmax === 101 && aCommitted);
  }

  function paint() {
    stage.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:18px;">
        <div>
          <span class="eyebrow mono">POSTGRESQL MVCC SANDBOX</span>
          <h3 style="margin:0;font-family:var(--font-serif);font-size:19px;">亲手操盘双事务，对比 RC 与 RR 隔离快照</h3>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="filter-tab ${sim.iso === "RC" ? "active" : ""}" id="m-rc">PG 默认：Read Committed</button>
          <button type="button" class="filter-tab ${sim.iso === "RR" ? "active" : ""}" id="m-rr">Repeatable Read</button>
          <button type="button" class="btn-outline" style="padding:6px 12px;font-size:12px;" id="m-reset">重置 ↻</button>
        </div>
      </div>

      <div class="mvcc-cols">
        <div class="sim-box">
          <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--amber);margin-bottom:6px;">写事务 Tx A (xid=101) · ${sim.txA}</div>
          <p style="margin:0 0 12px;font-size:13px;color:var(--ink-secondary);">把 status 改为 <code>"duplicate"</code>：PG 会给 v1 标上 <code>xmax=101</code> 并追加新元组 v2。</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn-outline" style="padding:7px 12px;font-size:12.5px;" id="a-upd" ${sim.txA !== "IDLE" ? "disabled" : ""}>1. BEGIN &amp; UPDATE</button>
            <button type="button" class="btn-solid" style="padding:7px 12px;font-size:12.5px;" id="a-com" ${sim.txA !== "ACTIVE" ? "disabled" : ""}>2. COMMIT Tx A</button>
          </div>
        </div>
        <div class="sim-box">
          <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--cobalt);margin-bottom:6px;">读事务 Tx B (xid=102) · ${sim.txB} · ${sim.iso}</div>
          <p style="margin:0 0 12px;font-size:13px;color:var(--ink-secondary);">在 Tx A 提交前后分别点 <code>SELECT</code>，零加锁体验快照隔离差异。</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn-outline" style="padding:7px 12px;font-size:12.5px;" id="b-beg" ${sim.txB !== "IDLE" ? "disabled" : ""}>1. BEGIN Tx B</button>
            <button type="button" class="btn-solid" style="padding:7px 12px;font-size:12.5px;" id="b-sel" ${sim.txB !== "ACTIVE" ? "disabled" : ""}>2. SELECT status</button>
          </div>
        </div>
      </div>

      <div class="tuple-belt mono">
        ${sim.tuples
          .map((t, i) => {
            const vis = sim.txB === "ACTIVE" ? visibleToB(t) : null;
            return `
            ${i > 0 ? '<span style="font-size:20px;color:var(--cobalt);">→</span>' : ""}
            <div class="tuple-card ${vis === true ? "vis-yes" : vis === false ? "vis-no" : ""}">
              <div style="font-weight:700;color:var(--cobalt);margin-bottom:4px;">${t.id}</div>
              <div style="font-size:13px;margin-bottom:6px;color:var(--ink);">${t.val}</div>
              <div style="font-size:11px;color:var(--ink-muted);">xmin = ${t.xmin} · xmax = ${t.xmax}</div>
              <div style="font-size:11.5px;margin-top:6px;font-weight:700;color:${vis === true ? "var(--sage)" : vis === false ? "var(--rose)" : "var(--ink-muted)"};">
                ${vis === true ? "✓ Tx B 当前可见" : vis === false ? "✕ Tx B 不可见" : "待 Tx B 启动"}
              </div>
            </div>`;
          })
          .join("")}
      </div>

      <div class="sim-box" style="background:var(--sage-soft);border-color:var(--sage-border);">
        <strong style="color:var(--sage);">读事务返回：</strong>${escapeHtml(sim.lastRead)}
      </div>
    `;

    stage.querySelector("#m-rc").addEventListener("click", () => { sim.iso = "RC"; paint(); });
    stage.querySelector("#m-rr").addEventListener("click", () => { sim.iso = "RR"; paint(); });
    stage.querySelector("#m-reset").addEventListener("click", () => mountMVCCLab(stage));
    stage.querySelector("#a-upd").addEventListener("click", () => {
      sim.txA = "ACTIVE";
      sim.tuples[0].xmax = 101;
      sim.tuples.push({ id: "Tuple v2", val: 'status = "duplicate"', xmin: 101, xmax: 0 });
      paint();
    });
    stage.querySelector("#a-com").addEventListener("click", () => { sim.txA = "COMMITTED"; paint(); });
    stage.querySelector("#b-beg").addEventListener("click", () => {
      sim.txB = "ACTIVE";
      sim.bSnapBeforeA = sim.txA !== "COMMITTED";
      paint();
    });
    stage.querySelector("#b-sel").addEventListener("click", () => {
      const v = sim.tuples.filter(visibleToB);
      const chosen = v[v.length - 1];
      sim.lastRead = chosen
        ? `读到 ${chosen.id} (${chosen.val}) — ` +
          (sim.txA === "ACTIVE"
            ? "成功防止脏读！"
            : sim.txA === "COMMITTED" && sim.iso === "RC"
            ? "RC 刷新了快照，看到已提交新值（即不可重复读）。"
            : sim.txA === "COMMITTED"
            ? "RR 锁死旧快照，依然看到 v1（可重复读）！"
            : "当前无并发写冲突。")
        : "无可见行";
      paint();
    });
  }
  paint();
}

/* ==================== 3. FastAPI Asyncio Event Loop (Theme-Aware!) ==================== */
function mountAsyncioLab(stage) {
  stage.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:16px;">
      <div>
        <span class="eyebrow mono">FASTAPI ASYNCIO SIMULATOR</span>
        <h3 style="margin:0;font-family:var(--font-serif);font-size:19px;">体验 <code>await httpx</code> 并发 vs 同步 <code>time.sleep</code> 冻死主循环</h3>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button type="button" class="btn-solid" id="al-async">⚡ 并发 5 个 await httpx</button>
        <button type="button" class="btn-outline" style="color:var(--rose);border-color:var(--rose-border);" id="al-block">💣 混入同步 time.sleep(2.4s)</button>
        <button type="button" class="btn-outline" id="al-clear">清空</button>
      </div>
    </div>

    <div class="asyncio-canvas-frame">
      <canvas id="al-canvas" width="900" height="270" style="width:100%;aspect-ratio:900/270;height:auto;display:block;"></canvas>
    </div>
  `;

  const canvas = stage.querySelector("#al-canvas");
  const ctx = canvas.getContext("2d");
  const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
  let angle = 0;
  let blockedUntil = 0;
  let seq = 1;
  const tasks = [];

  stage.querySelector("#al-async").addEventListener("click", () => {
    const now = performance.now();
    for (let i = 0; i < 5; i++) {
      tasks.push({ id: `REQ-${seq++}`, state: "io", start: now + i * 80, dur: 1300 + Math.random() * 400, p: 0 });
    }
  });
  stage.querySelector("#al-block").addEventListener("click", () => {
    const now = performance.now();
    blockedUntil = now + 2400;
    tasks.push({ id: `SLEEP-${seq++}`, state: "blocking", start: now, dur: 2400, p: 0 });
    for (let i = 0; i < 3; i++) {
      tasks.push({ id: `WAIT-${seq++}`, state: "queued", start: now + i * 60, dur: 1100, p: 0 });
    }
  });
  stage.querySelector("#al-clear").addEventListener("click", () => { tasks.length = 0; blockedUntil = 0; });

  function tick(now) {
    if (!canvas.isConnected) {
      activeLoopRaf = null;
      return;
    }
    const isNight = document.documentElement.dataset.theme === "night";
    const pal = isNight
      ? {
          bg: "#141821",
          ink: "#EEF2F7",
          sub: "#A8B3C4",
          lane: "#242B3A",
          sage: "#34D399",
          cobalt: "#60A5FA",
          rose: "#FB7185",
          amber: "#FBBF24",
          barInkDark: "#0B111C",
        }
      : {
          bg: "#FAF8F4",
          ink: "#1A2130",
          sub: "#4C576B",
          lane: "#EAE5DC",
          sage: "#1A7A5C",
          cobalt: "#285DC8",
          rose: "#C73851",
          amber: "#D97706",
          barInkDark: "#FFFFFF",
        };

    const blocked = now < blockedUntil;
    if (!blocked && !reducedMotion) angle += 0.05;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Wheel
    const cx = 155, cy = 135;
    ctx.strokeStyle = blocked ? pal.rose : pal.sage;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(cx, cy, 66, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = blocked ? pal.rose : pal.cobalt;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(angle) * 58, cy + Math.sin(angle) * 58);
    ctx.stroke();

    ctx.fillStyle = blocked ? pal.rose : pal.ink;
    ctx.font = '700 13px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    ctx.fillText(blocked ? "FROZEN!" : "EVENT LOOP", cx, cy - 8);
    ctx.font = "500 11px sans-serif";
    ctx.fillStyle = pal.sub;
    ctx.fillText(blocked ? "主线程已被同步锁死" : "单线程非阻塞 epoll", cx, cy + 14);

    // Lanes
    ctx.textAlign = "left";
    ctx.fillStyle = pal.sub;
    ctx.font = '600 11.5px "JetBrains Mono", monospace';
    ctx.fillText("CONCURRENT REQUEST LANES", 290, 32);

    const visible = tasks.slice(-6);
    if (visible.length === 0) {
      ctx.fillStyle = pal.sub;
      ctx.font = "500 12.5px sans-serif";
      ctx.fillText("点击右上角「并发 5 个 await httpx」或「混入同步 time.sleep」观察事件循环实时状态 →", 290, 140);
    }

    visible.forEach((t, idx) => {
      if (t.state === "blocking") {
        t.p = Math.min(1, (now - t.start) / t.dur);
        if (t.p >= 1) t.state = "done";
      } else if (t.state === "queued" && !blocked) {
        t.state = "io";
        t.start = now;
      } else if (t.state === "io" && !blocked) {
        t.p = Math.min(1, Math.max(0, (now - t.start) / t.dur));
        if (t.p >= 1) t.state = "done";
      }

      const y = 48 + idx * 34;
      const barW = 570 * t.p;
      const barColor = t.state === "blocking" ? pal.rose : t.state === "queued" ? pal.amber : t.state === "done" ? pal.sage : pal.cobalt;
      ctx.fillStyle = pal.lane;
      ctx.fillRect(290, y, 570, 24);
      ctx.fillStyle = barColor;
      ctx.fillRect(290, y, barW, 24);

      ctx.font = '600 11px "JetBrains Mono", monospace';
      const txt =
        t.state === "blocking"
          ? `${t.id} [time.sleep 占死主线程!]`
          : t.state === "queued"
          ? `${t.id} [卡在队列干等...]`
          : t.state === "done"
          ? `${t.id} [200 OK]`
          : `${t.id} [await httpx 并行等待 I/O]`;

      // Dual-pass clipped text: high-contrast ink over filled bar AND high-contrast ink over unfilled lane!
      ctx.save();
      ctx.beginPath();
      ctx.rect(290, y, barW, 24);
      ctx.clip();
      ctx.fillStyle = pal.barInkDark;
      ctx.fillText(txt, 300, y + 16);
      ctx.restore();

      ctx.save();
      ctx.beginPath();
      ctx.rect(290 + barW, y, Math.max(0, 570 - barW), 24);
      ctx.clip();
      ctx.fillStyle = pal.ink;
      ctx.fillText(txt, 300, y + 16);
      ctx.restore();
    });

    activeLoopRaf = requestAnimationFrame(tick);
  }
  activeLoopRaf = requestAnimationFrame(tick);
}

/* ==================== 4. LC 146 LRU Cache (with Live HashMap Inspector) ==================== */
function mountLRULab(stage) {
  const CAP = 3;
  const list = [{ k: "k1", v: "100" }, { k: "k2", v: "200" }];
  let hot = "k1";
  let lastEvicted = null;
  let trace = "容量 cap = 3，左侧靠近 HEAD 为最近使用，右侧靠近 TAIL 优先淘汰。";

  function put(k, v) {
    lastEvicted = null;
    const i = list.findIndex((n) => n.k === k);
    if (i !== -1) {
      list.splice(i, 1);
      list.unshift({ k, v });
      hot = k;
      trace = `put(${k}, ${v})：命中已有节点，O(1) 摘链移到 HEAD。`;
      return;
    }
    const ev = list.length >= CAP ? list.pop() : null;
    list.unshift({ k, v });
    hot = k;
    lastEvicted = ev;
    trace = ev
      ? `put(${k}, ${v})：容量已满！O(1) 淘汰 TAIL 前驱 [${ev.k}=${ev.v}] 并通过 node.key 同步 del cache["${ev.k}"]，新节点插到 HEAD！`
      : `put(${k}, ${v})：新节点插到 HEAD，并记录 cache["${k}"] = Node(${k}, ${v})。`;
  }

  function get(k) {
    lastEvicted = null;
    const i = list.findIndex((n) => n.k === k);
    if (i === -1) { hot = null; trace = `get(${k})：哈希表未命中，直接返回 -1。`; return; }
    const [node] = list.splice(i, 1);
    list.unshift(node);
    hot = k;
    trace = `get(${k})：O(1) 哈希命中 (${node.v})，摘链提升至 HEAD！`;
  }

  function paint() {
    stage.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:16px;">
        <div>
          <span class="eyebrow mono">LC 146 · CAPACITY = 3</span>
          <h3 style="margin:0;font-family:var(--font-serif);font-size:19px;">双向链表 + 哈希表 O(1) 指针重连演练</h3>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="btn-solid mono" id="lru-p3">put(k3, 300)</button>
          <button type="button" class="btn-outline mono" id="lru-g1">get(k1) 命中提头</button>
          <button type="button" class="btn-outline mono" style="color:var(--amber);border-color:var(--amber-border);" id="lru-p4">put(k4, 400) 触发淘汰</button>
          <button type="button" class="btn-outline mono" id="lru-rst">重置 ↻</button>
        </div>
      </div>

      <div class="lru-track mono">
        <div class="lru-cell sentinel">HEAD<br/><small>最新</small></div>
        ${list
          .map(
            (n) => `
          <span style="color:var(--cobalt);font-size:18px;">⇄</span>
          <div class="lru-cell ${hot === n.k ? "hot" : ""}">
            <div style="font-size:11px;color:var(--cobalt);">key: ${escapeHtml(n.k)}</div>
            <div style="font-size:17px;font-weight:700;">val: ${escapeHtml(n.v)}</div>
          </div>`
          )
          .join("")}
        <span style="color:var(--cobalt);font-size:18px;">⇄</span>
        <div class="lru-cell sentinel">TAIL<br/><small>待淘汰</small></div>
      </div>

      <div class="lru-map-bar mono">
        <span style="color:var(--ink-muted);font-weight:700;">dict cache (${list.length}/${CAP}):</span>
        ${list
          .map(
            (n) => `<span class="lru-map-chip ${hot === n.k ? "hot" : ""}">"${escapeHtml(n.k)}" → Node(${escapeHtml(n.k)}, ${escapeHtml(n.v)})</span>`
          )
          .join("")}
        ${
          lastEvicted
            ? `<span class="lru-map-chip evicted">del cache["${escapeHtml(lastEvicted.k)}"]</span>`
            : ""
        }
      </div>

      <div class="sim-box" style="background:var(--sage-soft);border-color:var(--sage-border);font-size:13.5px;">
        <strong style="color:var(--sage);">步骤追踪：</strong>${escapeHtml(trace)}
      </div>
    `;

    stage.querySelector("#lru-p3").addEventListener("click", () => { put("k3", "300"); paint(); });
    stage.querySelector("#lru-g1").addEventListener("click", () => { get("k1"); paint(); });
    stage.querySelector("#lru-p4").addEventListener("click", () => { put("k4", "400"); paint(); });
    stage.querySelector("#lru-rst").addEventListener("click", () => mountLRULab(stage));
  }
  paint();
}
