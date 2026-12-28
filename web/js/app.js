/**
 * IssueLens 研习手账 V3 — Apple Editorial × Stripe Press Main Controller
 * Top-Nav Zero-Sidebar Shell · Live 7-Layer Architecture Stage · 12-Week Metro Roadmap
 */

import { renderStudyNote, cleanupNoteReader } from "./note_view.js";
import { renderLabsPage, setActiveLab, stopLabAnimations } from "./labs.js";
import { renderMockInterviewStudio, cleanupMockInterview } from "./mock_interview.js";
import {
  renderCapabilityRadarHtml,
  renderHeatmapAndSrsHtml,
} from "./trace_sim.js";
import {
  renderBookshelfHeroHtml,
  mountBookshelf3D,
  cleanupBookshelf3D,
} from "./bookshelf_3d.js";
import {
  renderLiveFlowSimHtml,
  mountLiveFlowSim,
  cleanupLiveFlowSim,
} from "./live_flow_sim.js";
import {
  copyTextWithFallback,
  renderDailyFocusHtml,
  initQuickCaptureModal,
} from "./quick_capture.js";
import { initAcpDrawer } from "./acp_drawer.js";
import { highlightCode } from "./highlighter.js";
import {
  escapeHtml,
  isSafeUrl,
  cleanChapterTitle,
  compressImageDataUrl,
  bindModalFocusTrap,
} from "./utils.js";

let homeRevealObserver = null;
function cleanupHomeReveal() {
  homeRevealObserver?.disconnect();
  homeRevealObserver = null;
}
function mountHomeReveals(root) {
  cleanupHomeReveal();
  const targets = Array.from(root.querySelectorAll(".reveal-on-scroll"));
  if (!targets.length) return;
  const reduced = Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches);
  if (reduced || typeof IntersectionObserver === "undefined") {
    targets.forEach((el) => el.classList.add("is-revealed"));
    return;
  }
  homeRevealObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-revealed");
          homeRevealObserver?.unobserve(entry.target);
        }
      }
    },
    { threshold: 0.05, rootMargin: "0px 0px -20px 0px" }
  );
  for (const el of targets) {
    if (el.getBoundingClientRect().top < window.innerHeight * 0.96) el.classList.add("is-revealed");
    else homeRevealObserver.observe(el);
  }
}

let appData = null;
let runtimeCapabilities = {
  cloudMode: false,
  firestoreEnabled: false,
  pdfExtractAvailable: true,
  maxCloudPasteKb: 664,
};

function applyRuntimeCapabilities(caps) {
  if (!caps || typeof caps !== "object") return;
  runtimeCapabilities = { ...runtimeCapabilities, ...caps };
  const syncBtn = document.getElementById("btn-sync-now");
  if (syncBtn && runtimeCapabilities.cloudMode) {
    syncBtn.title = "从云端 Firestore 同步最新学习进度与远程推送笔记";
    syncBtn.setAttribute("aria-label", "同步云端笔记");
  }
  const importSub = document.getElementById("import-modal-sub");
  const dropHint = document.getElementById("dropzone-hint");
  const fileInput = document.getElementById("import-file-input");
  const dropTitle = document.getElementById("dropzone-title");
  if (!runtimeCapabilities.pdfExtractAvailable) {
    if (importSub) {
      importSub.textContent = "云端轻量模式支持直接导入 .md / .markdown / .txt 笔记并持久化到 Cloud Firestore；大型教材 PDF 请在本机运行 scripts/bundle_for_cloud.py 后同步。";
    }
    if (dropTitle) dropTitle.textContent = "把 Markdown / 文本笔记拖到这里，或点击选择文件";
    if (dropHint) dropHint.textContent = "云端支持 .md / .markdown / .txt · 正文直存 Cloud Firestore 持久不丢";
    if (fileInput) fileInput.setAttribute("accept", ".md,.markdown,.txt");
  }
}

let state = {
  view: "home", // home | handbook | note | mock | labs | library | hot100
  chapterId: "chap-3",
  activeArchId: "arch-retrieval",
  handbookFilter: "all",
  hot100Filter: "all",
  libQuery: "",
  activeNoteId: null,
  activeDocPath: null,
  mockFocusNodeId: null,
};

function stripInlineMd(s) {
  return String(s || "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/`([^`]+)`/g, "$1");
}

function resolveThemeColor(raw) {
  const key = String(raw || "").trim().toUpperCase();
  const map = {
    "#1A7A5C": "var(--accent-sage)",
    "#147A5B": "var(--accent-sage)",
    "#1E8262": "var(--accent-sage)",
    "#285DC8": "var(--accent-cobalt)",
    "#2358C8": "var(--accent-cobalt)",
    "#2563EB": "var(--accent-cobalt)",
    "#0F766E": "var(--accent-teal)",
    "#B86A14": "var(--accent-amber)",
    "#B4640E": "var(--accent-amber)",
    "#C26D14": "var(--accent-amber)",
    "#624FD4": "var(--accent-violet)",
    "#5E4BD1": "var(--accent-violet)",
    "#7C3AED": "var(--accent-violet)",
    "#C73851": "var(--accent-rose)",
    "#C7344D": "var(--accent-rose)",
    "#9A3412": "var(--accent-rust)",
  };
  return map[key] || "var(--accent-cobalt)";
}

function shortPillTitle(raw) {
  const clean = String(raw || "")
    .replace(/^第\s*\d+\s*章\s*/, "")
    .replace(/^终章\s*/, "")
    .trim();
  if (/^Redis/i.test(clean)) return "Redis 与异步任务";
  const firstChunk = clean.split(/[、，与和及&/]/)[0].trim();
  if (firstChunk.length >= 4 && firstChunk.length <= 13) return firstChunk;
  const trimmed = firstChunk.slice(0, 12).replace(/[A-Za-z0-9与和及、，\s]+$/, "").trim();
  return trimmed || firstChunk.slice(0, 12);
}

function isValidRealImage(img) {
  if (!img || typeof img.path !== "string") return false;
  const p = img.path.trim();
  if (!p) return false;
  return img.type === "desktop" || isSafeUrl(p, false);
}

function countValidRealImages(node) {
  const imgs = node?.rich?.realImages;
  if (!Array.isArray(imgs)) return 0;
  return imgs.filter(isValidRealImage).length;
}

function bindTablistArrows(buttons, onSelect) {
  buttons.forEach((btn, idx) => {
    btn.addEventListener("keydown", (e) => {
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % buttons.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + buttons.length) % buttons.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = buttons.length - 1;
      if (nextIdx >= 0) {
        e.preventDefault();
        buttons[nextIdx].focus();
        onSelect(buttons[nextIdx]);
      }
    });
  });
}

function toast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.remove("show"), 2400);
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  let data = {};
  try { data = await res.json(); } catch { data = {}; }
  if (res.status === 401 && url !== "/api/auth/login") {
    ensureAuthenticated().then(() => toast("✓ 会话已重新解锁，请重试刚才的操作"));
    throw new Error("会话已过期，请先重新输入访问密码");
  }
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

function daysUntil(dateStr) {
  const now = new Date();
  const target = new Date(`${dateStr}T23:59:59+08:00`);
  return Math.max(0, Math.ceil((target - now) / (1000 * 60 * 60 * 24)));
}

function buildRingSvg(pct, color, labelTop, labelSub) {
  const r = 34;
  const c = 2 * Math.PI * r;
  const offset = c * (1 - Math.max(0, Math.min(100, pct)) / 100);
  return `
    <div class="ring-box">
      <svg viewBox="0 0 82 82" aria-hidden="true">
        <circle class="ring-bg" cx="41" cy="41" r="${r}"></circle>
        <circle class="ring-fg" cx="41" cy="41" r="${r}" style="stroke:${color};stroke-dasharray:${c.toFixed(1)};stroke-dashoffset:${offset.toFixed(1)};"></circle>
      </svg>
      <div class="ring-label mono">
        <span>${escapeHtml(labelTop)}</span>
        <small>${escapeHtml(labelSub)}</small>
      </div>
    </div>`;
}

/* ==================== Floating Top Navigation Live State ==================== */
function positionNavSlidingPill() {
  const nav = document.getElementById("topnav-tabs");
  const pill = document.getElementById("nav-sliding-pill");
  if (!nav || !pill) return;
  const active = nav.querySelector(".nav-tab.active");
  if (!active || nav.offsetParent === null) {
    pill.style.opacity = "0";
    nav.classList.remove("has-slider");
    return;
  }
  nav.classList.add("has-slider");
  pill.style.width = `${active.offsetWidth}px`;
  pill.style.transform = `translate3d(${active.offsetLeft}px, 0, 0)`;
  pill.style.opacity = "1";
}

function renderTopNav() {
  const { nodes, notes, weakNodeIds } = appData;
  const total = Math.max(1, nodes.length);
  const m = nodes.filter((n) => n.status === "mastered").length;
  const pct = Math.round((m / total) * 100);

  const pill = document.getElementById("nav-progress-pill");
  if (pill) pill.textContent = `${m}/${nodes.length} · ${pct}%`;
  const cntNodes = document.getElementById("nav-cnt-nodes");
  if (cntNodes) cntNodes.textContent = String(nodes.length);
  const cntDocs = document.getElementById("nav-cnt-docs");
  if (cntDocs) cntDocs.textContent = String(notes.length);
  const hasWeak = Boolean(weakNodeIds && weakNodeIds.length > 0);
  document.querySelectorAll("[data-weak-dot]").forEach((dot) => {
    dot.hidden = !hasWeak;
  });

  document.querySelectorAll("#topnav-tabs .nav-tab, #mobile-nav-links .nav-tab").forEach((btn) => {
    const isActive =
      btn.dataset.view === state.view || (state.view === "note" && btn.dataset.view === "handbook");
    btn.classList.toggle("active", isActive);
  });
  requestAnimationFrame(positionNavSlidingPill);
}

function closeMobileMenu() {
  const sheet = document.getElementById("mobile-nav-sheet");
  const backdrop = document.getElementById("mobile-nav-backdrop");
  const btn = document.getElementById("btn-mobile-menu");
  if (sheet) sheet.hidden = true;
  if (backdrop) backdrop.hidden = true;
  if (btn) btn.setAttribute("aria-expanded", "false");
}

/* ==================== VIEW 1: V3 INTERACTIVE ARCHITECTURE STAGE + MAGAZINE BENTO ==================== */
function renderArchInspectorHtml(layer) {
  const nodeMap = new Map(appData.nodes.map((n) => [n.id, n]));
  const layerNodes = (layer.nodeIds || []).map((id) => nodeMap.get(id)).filter(Boolean);
  const mastered = layerNodes.filter((n) => n.status === "mastered").length;
  const pct = Math.round((mastered / Math.max(1, layerNodes.length)) * 100);
  const accent = resolveThemeColor(layer.color);

  return `
    <div class="ai-left">
      ${buildRingSvg(pct, accent, `${pct}%`, `${mastered}/${layerNodes.length}`)}
      <div style="min-width:0;">
        <div class="mono" style="font-size:11px;font-weight:700;color:${accent};letter-spacing:0.06em;">
          LAYER ${escapeHtml(layer.step)} · ${escapeHtml(layer.weekRange)}
        </div>
        <h3 class="ai-title">${escapeHtml(layer.name)}</h3>
        <span class="ai-metric-pill mono">${escapeHtml(layer.metric)}</span>
        <p class="ai-summary">${escapeHtml(layer.summary)}</p>
      </div>
    </div>

    <div class="ai-nodes-grid">
      ${layerNodes
        .map((n) => {
          const stDot = n.status === "mastered" ? "var(--sage)" : n.status === "partial" ? "var(--amber)" : "var(--border-strong)";
          const stText = n.status === "mastered" ? "真过关" : n.status === "partial" ? "待复测" : "待学习";
          return `
          <button type="button" class="ai-node-pill" data-open-note="${escapeHtml(n.id)}">
            <span class="ain-top mono">
              <span style="color:${accent};">${escapeHtml(n.code)} · ${escapeHtml(n.priority)}</span>
              <span style="color:${stDot};">● ${stText}</span>
            </span>
            <span class="ain-title">${escapeHtml(n.title)}</span>
          </button>`;
        })
        .join("")}
    </div>
  `;
}

function renderHome(root) {
  const {
    parts,
    chapters,
    nodes,
    notes,
    progress,
    resolvedBlindspots,
    architectureLayers,
    weakNodeIds,
    studyActivity,
    srsReviews,
    hot100,
  } = appData;
  const resolvedSet = new Set(resolvedBlindspots || []);
  const layers = architectureLayers || [];
  const activeLayer = layers.find((l) => l.id === state.activeArchId) || layers[0];
  const nodeMap = new Map(nodes.map((n) => [n.id, n]));

  const pdfDocs = notes.filter((d) => d.kind === "downloads_pdf" || d.kind === "downloads_auto_pdf");
  const totalRealFigs = new Set(
    nodes.flatMap((n) => (n.rich?.realImages || []).filter(isValidRealImage).map((img) => img.path))
  ).size;

  root.innerHTML = `
    <!-- ACT 1: STRIPE PRESS 3D PHYSICAL HARDCOVER BOOKSHELF -->
    ${renderBookshelfHeroHtml({ parts, chapters, nodes, progress, totalRealFigs, pdfCount: pdfDocs.length })}

    <div class="container-xl home-below-fold">
      <!-- ACT 2: UNIFIED TODAY'S COMMAND DECK (Daily 15-Min Focus + Deadlines & Blindspots, ZERO Duplication!) -->
      ${renderDailyFocusHtml(appData)}

      <section class="home-bottom-grid reveal-on-scroll" aria-label="错题复测清单与三道硬死线">
        <div class="paper-panel">
          <div class="sec-head" style="margin-bottom:10px;">
            <h2 class="sec-title" style="font-size:18.5px;">错题与薄弱点复测清单</h2>
            <span class="sec-sub mono">拒绝假会 · 逐项清零</span>
          </div>
          ${progress.blindspots
            .map((bs) => {
              const done = resolvedSet.has(bs.id);
              return `
              <div class="blindspot-row ${done ? "done" : ""}">
                <div>
                  <span class="mono" style="font-size:10.5px;font-weight:700;color:${bs.severity === "high" ? "var(--rose)" : "var(--amber)"};">${escapeHtml(
                bs.tag
              )}</span>
                  <div class="bs-title">${escapeHtml(bs.title)}</div>
                  <div class="bs-desc">${escapeHtml(bs.detail)}</div>
                </div>
                <div class="bs-btn-col">
                  <button type="button" class="pill-action" data-open-note="${escapeHtml(bs.relatedNodeId)}">精读笔记 →</button>
                  <button type="button" class="pill-action ${done ? "ok" : ""}" data-bs-toggle="${escapeHtml(bs.id)}">${done ? "✓ 已吃透" : "标记吃透"}</button>
                </div>
              </div>`;
            })
            .join("")}
        </div>

        <div class="paper-panel">
          <div class="sec-head" style="margin-bottom:10px;gap:6px;">
            <h2 class="sec-title" style="font-size:18.5px;white-space:nowrap;">三道硬死线</h2>
            <span class="sec-sub mono" style="white-space:nowrap;">防烂尾里程碑</span>
          </div>
          ${progress.deadlines
            .map(
              (dl) => `
            <div class="deadline-row">
              <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:4px;">
                <strong style="font-size:14px;">${escapeHtml(dl.name)}</strong>
                <span class="mono" style="font-size:12px;font-weight:700;color:var(--amber);">剩 ${daysUntil(dl.date)} 天</span>
              </div>
              <div style="font-size:12.5px;color:var(--ink-secondary);">${escapeHtml(dl.target)}</div>
              <div class="mono" style="font-size:11px;color:var(--ink-muted);margin-top:3px;">目标日：${escapeHtml(dl.date)}</div>
            </div>`
            )
            .join("")}
        </div>
      </section>

      <!-- ACT 3: SAMWHO LIVE BACKEND TRAFFIC PHYSICS SIMULATOR + INTEGRATED 7-LAYER INSPECTOR DRAWER -->
      ${renderLiveFlowSimHtml()}

      ${
        activeLayer
          ? `
        <section class="arch-stage is-compact glow-card reveal-on-scroll" id="arch-stage-root" aria-label="IssueLens 7 大工程层级掌握度解剖面板">
          <div class="arch-stage-top">
            <div class="arch-stage-title">
              <span class="live-pulse"></span>
              <span>联动架构解剖 · ${escapeHtml(activeLayer.name)}</span>
              <span class="arch-stage-hint mono" style="font-size:11.5px;color:var(--ink-muted);font-weight:500;">· 点击上方活体仿真任意站台即实时切换下钻</span>
            </div>
            <button type="button" class="pill-action mono" id="btn-toggle-arch-bar" aria-controls="arch-pipeline-wrap" aria-expanded="false">展开 7 层切换栏 ▾</button>
          </div>

          <div class="arch-pipeline-wrap" id="arch-pipeline-wrap">
            <svg class="arch-flow-svg" viewBox="0 0 1200 24" preserveAspectRatio="none" aria-hidden="true">
              <line class="arch-flow-line" x1="0" y1="12" x2="1200" y2="12"></line>
              <line class="arch-flow-packets" x1="0" y1="12" x2="1200" y2="12"></line>
            </svg>
            <div class="arch-nodes-row" role="tablist" aria-label="架构层级选择">
              ${layers
                .map((layer) => {
                  const lNodes = (layer.nodeIds || []).map((id) => nodeMap.get(id)).filter(Boolean);
                  const lm = lNodes.filter((n) => n.status === "mastered").length;
                  const lPct = Math.round((lm / Math.max(1, lNodes.length)) * 100);
                  const isAct = layer.id === activeLayer.id;
                  const accent = resolveThemeColor(layer.color);
                  return `
                  <button type="button" role="tab" id="arch-tab-${escapeHtml(layer.id)}" aria-controls="arch-inspector" aria-selected="${isAct ? "true" : "false"}" tabindex="${isAct ? "0" : "-1"}" class="arch-node-btn ${isAct ? "active" : ""}" style="--layer-color:${accent};" data-arch-id="${escapeHtml(layer.id)}">
                    <span class="an-top mono">
                      <span class="an-step">${escapeHtml(layer.step)}</span>
                      <span class="an-pct">${lPct}%</span>
                    </span>
                    <span class="an-name">${escapeHtml(layer.name)}</span>
                    <span class="an-short">${escapeHtml(layer.short)}</span>
                  </button>`;
                })
                .join("")}
            </div>
          </div>

          <div class="arch-inspector" id="arch-inspector" role="tabpanel" aria-labelledby="arch-tab-${escapeHtml(activeLayer.id)}">
            ${renderArchInspectorHtml(activeLayer)}
          </div>
        </section>`
          : ""
      }

      <!-- ACT 4: ENTERPRISE INTERVIEW READINESS MATRIX + 12-WEEK HEATMAP & 48H SRS QUEUE -->
      <section class="telemetry-bento stagger-grid reveal-on-scroll">
        <div class="bento-card glow-card">
          <div class="sec-head" style="margin-bottom:12px;">
            <div>
              <span class="eyebrow mono" style="margin-bottom:4px;">INTERVIEW READINESS · 实时同步 ${nodes.length} 篇</span>
              <h2 class="sec-title" style="font-size:19.5px;">大厂面试就绪度矩阵</h2>
            </div>
            <button type="button" class="pill-action mono" data-df-view="library">原稿与 PDF (${pdfDocs.length}) →</button>
          </div>
          ${renderCapabilityRadarHtml(parts, chapters, nodes, hot100)}
        </div>

        <div class="bento-card glow-card">
          <div class="sec-head" style="margin-bottom:12px;">
            <div>
              <span class="eyebrow mono" style="margin-bottom:4px;">LEARNING PULSE &amp; 48H SRS</span>
              <h2 class="sec-title" style="font-size:19.5px;">学习活跃热力图与 48h 盲测队列</h2>
            </div>
            <span class="sec-sub mono">反遗忘 · 真过关</span>
          </div>
          ${renderHeatmapAndSrsHtml(studyActivity, srsReviews, nodes, hot100)}
        </div>
      </section>
    </div>
  `;

  // Wire Architecture Stage interactive switching (collapsible drawer + live sync with Samwho simulator)
  const archStageEl = root.querySelector("#arch-stage-root");
  const toggleArchBtn = root.querySelector("#btn-toggle-arch-bar");
  toggleArchBtn?.addEventListener("click", () => {
    const compact = archStageEl?.classList.toggle("is-compact");
    toggleArchBtn.textContent = compact ? "展开 7 层切换栏 ▾" : "收起 7 层切换栏 ▴";
    toggleArchBtn.setAttribute("aria-expanded", compact ? "false" : "true");
  });
  const archBtns = Array.from(root.querySelectorAll("[data-arch-id]"));
  const inspector = root.querySelector("#arch-inspector");
  const bindInspectorNotes = () => {
    inspector?.querySelectorAll("[data-open-note]").forEach((el) => {
      el.addEventListener("click", () => actions.openNote(el.dataset.openNote));
    });
  };
  bindInspectorNotes();

  const selectArchBtn = (btn) => {
    const nextId = btn.dataset.archId;
    const nextLayer = layers.find((l) => l.id === nextId);
    if (!nextLayer || !inspector) return;
    state.activeArchId = nextId;
    const titleSpan = archStageEl?.querySelector(".arch-stage-title span:nth-child(2)");
    if (titleSpan) titleSpan.textContent = `联动架构解剖 · ${nextLayer.name}`;
    archBtns.forEach((b) => {
      const act = b.dataset.archId === nextId;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
      b.setAttribute("tabindex", act ? "0" : "-1");
    });
    inspector.setAttribute("aria-labelledby", `arch-tab-${nextId}`);
    inspector.innerHTML = renderArchInspectorHtml(nextLayer);
    bindInspectorNotes();
  };
  archBtns.forEach((btn) => btn.addEventListener("click", () => selectArchBtn(btn)));
  bindTablistArrows(archBtns, (btn) => selectArchBtn(btn));

  // Mount V6 Screen 1 (Stripe Press 3D Physical Hardcover Bookshelf) & Screen 2 (Samwho Traffic Physics Engine)
  mountBookshelf3D(root, {
    parts,
    chapters,
    nodes,
    onOpenChapter: (chapId) => actions.openChapter(chapId),
    onOpenNote: (noteId) => actions.openNote(noteId),
  });
  mountLiveFlowSim(root, {
    onSelectLayer: (layerId) => {
      const targetBtn = archBtns.find((b) => b.dataset.archId === layerId);
      if (targetBtn) selectArchBtn(targetBtn);
    },
    onOpenNote: (noteId) => actions.openNote(noteId),
  });
  mountHomeReveals(root);

  // Wire Sequential Daily Focus Strip actions & 2-Pace Switcher (30min vs 2.5h)
  const bindDailyFocusEvents = (scope) => {
    scope.querySelectorAll("[data-df-note]").forEach((btn) => {
      btn.addEventListener("click", () => actions.openNote(btn.dataset.dfNote));
    });
    scope.querySelectorAll("[data-df-view]").forEach((btn) => {
      btn.addEventListener("click", () => actions.switchView(btn.dataset.dfView));
    });
    scope.querySelector("#df-open-capture")?.addEventListener("click", () => actions.openQuickCapture());
    scope.querySelectorAll("[data-df-pace]").forEach((btn) => {
      btn.addEventListener("click", () => {
        localStorage.setItem("issuelens-daily-pace", btn.dataset.dfPace);
        const strip = root.querySelector("#daily-focus-strip");
        if (strip) {
          const tmp = document.createElement("div");
          tmp.innerHTML = renderDailyFocusHtml(appData).trim();
          const fresh = tmp.firstElementChild;
          if (fresh) {
            fresh.classList.add("is-revealed");
            strip.replaceWith(fresh);
            bindDailyFocusEvents(fresh);
          }
        }
      });
    });
  };
  bindDailyFocusEvents(root);

  // Wire 48h SRS Queue & Hot 100 quick actions
  root.querySelectorAll("[data-srs-pass]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (btn.disabled) return;
      btn.disabled = true;
      await actions.completeSrs(btn.dataset.srsPass, "pass");
    });
  });
  root.querySelectorAll("[data-go-hot100]").forEach((btn) => {
    btn.addEventListener("click", () => actions.switchView("hot100"));
  });

  root.querySelectorAll("[data-open-doc]").forEach((el) => {
    el.addEventListener("click", () => {
      state.activeDocPath = el.dataset.openDoc;
      actions.switchView("library");
    });
  });
  root.querySelectorAll("[data-open-note]").forEach((el) => {
    if (!inspector || !inspector.contains(el)) {
      el.addEventListener("click", () => actions.openNote(el.dataset.openNote));
    }
  });
  root.querySelectorAll("[data-home-chap]").forEach((el) => {
    el.addEventListener("click", () => actions.openChapter(el.dataset.homeChap));
  });
  root.querySelectorAll("[data-bs-toggle]").forEach((el) => {
    el.addEventListener("click", () => actions.toggleBlindspot(el.dataset.bsToggle));
  });
}

/* ==================== VIEW 2: VISUAL 12-WEEK LEARNING METRO ROADMAP (知识地图) ==================== */
function renderMetroNodesHtml(allChapNodes) {
  let filtered = allChapNodes;
  if (state.handbookFilter === "mastered") filtered = allChapNodes.filter((n) => n.status === "mastered");
  else if (state.handbookFilter === "todo") filtered = allChapNodes.filter((n) => n.status !== "mastered");
  else if (state.handbookFilter === "S") filtered = allChapNodes.filter((n) => n.interviewFreq === "S");
  else if (state.handbookFilter === "gap") filtered = allChapNodes.filter((n) => Boolean(n.isMarketGap));
  else if (state.handbookFilter === "必会") filtered = allChapNodes.filter((n) => n.priority.includes("必会"));

  const groups = new Map();
  for (const n of filtered) {
    const key = n.section || "本节知识点";
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(n);
  }

  if (groups.size === 0) {
    return `<div class="paper-panel" style="text-align:center;padding:42px;color:var(--ink-muted);">当前筛选下暂无知识点，切换到「全部」查看本章完整路线。</div>`;
  }

  return Array.from(groups.entries())
    .map(
      ([secName, list]) => `
      <section class="section-group compact-sec-group">
        <div class="section-group-head">
          <h2 class="section-group-title">${escapeHtml(secName.replace(/`([^`]+)`/g, "$1"))}</h2>
          <span class="mono section-group-count">${list.filter((x) => x.status === "mastered").length}/${list.length}</span>
        </div>
        <div class="lesson-list-surface stagger-grid">
          ${list
            .map((n) => {
              const stLabel = n.status === "mastered" ? "真过关" : n.status === "partial" ? "初过" : "待学";
              const imgCount = countValidRealImages(n);
              const readMin = n.rich?.readingMin || 6;
              const unmetPrereq = (n.prerequisites || []).find((p) => p.status !== "mastered");
              const attrs = [
                unmetPrereq ? `先懂 ${unmetPrereq.code}` : "",
                `${readMin}m`,
                imgCount ? `原图×${imgCount}` : "",
                n.labId ? "沙箱" : "",
                n.rich?.blindDrill ? "找茬" : "",
              ]
                .filter(Boolean)
                .join(" · ");
              const oneLine = stripInlineMd(n.rich?.kidAnalogy || n.rich?.intuition || "").replace(/\s+/g, " ").trim();
              const cleanTitle = String(n.title || "").replace(/([、，。；：！？])\s+/g, "$1");
              return `
              <article class="lesson-row-item is-${escapeHtml(n.status)}" tabindex="0" role="button" aria-label="打开 ${escapeHtml(n.code)} ${escapeHtml(cleanTitle)}" data-open-note="${escapeHtml(n.id)}">
                <div class="lr-main">
                  <div class="lr-top">
                    <span class="lr-dot ${escapeHtml(n.status)}" aria-hidden="true"></span>
                    <span class="lr-code mono">${escapeHtml(n.code)}</span>
                    <h3 class="lr-title"><span class="lr-inline-prefix mono"><span class="lr-dot ${escapeHtml(n.status)}" aria-hidden="true"></span>${escapeHtml(n.code)}</span>${escapeHtml(cleanTitle)}</h3>
                  </div>
                  ${oneLine ? `<p class="lr-summary">${escapeHtml(oneLine)}</p>` : ""}
                </div>
                <div class="lr-right">
                  <div class="lr-signals mono">
                    ${n.interviewFreq === "S" ? `<span class="lr-s-flag">S 必考</span>` : ""}
                    ${n.isMarketGap ? `<span class="lr-gap-flag">2026</span>` : ""}
                    <span class="status-badge compact ${escapeHtml(n.status)}">${stLabel}</span>
                  </div>
                  <span class="lr-attrs mono">${escapeHtml(attrs)}</span>
                </div>
              </article>`;
            })
            .join("")}
        </div>
      </section>`
    )
    .join("");
}

function renderHandbook(root) {
  const { parts = [], chapters = [], nodes = [] } = appData || {};
  if (!chapters.length || !parts.length) {
    root.innerHTML = `
      <div class="container-wide">
        <div class="paper-panel" style="padding:28px;margin-top:16px;">
          <span class="eyebrow mono">STANDALONE CLOUD MODE · 尚未打包桌面原稿快照</span>
          <h2 style="margin:6px 0 10px;">检测到当前环境未找到桌面学习规划目录</h2>
          <p style="color:var(--ink-secondary);line-height:1.7;margin:0 0 14px;">
            若你正在云端 Docker 容器中运行，请先在本机执行 <code>python3 scripts/bundle_for_cloud.py</code> 将桌面学习规划打包到 <code>storage/bundle/</code> 后再部署。
            当前仍可直接精读已内置的 ${nodes.length} 篇 2025–2026 企业真实面经补漏与同步笔记：
          </p>
          <div style="display:flex;flex-wrap:wrap;gap:8px;">
            ${nodes
              .slice(0, 24)
              .map((n) => `<button type="button" class="pill-action" data-fallback-note="${escapeHtml(n.id)}">${escapeHtml(n.code)} ${escapeHtml(n.title.slice(0, 26))}</button>`)
              .join("")}
          </div>
        </div>
      </div>`;
    root.querySelectorAll("[data-fallback-note]").forEach((btn) => {
      btn.addEventListener("click", () => actions.openNote(btn.dataset.fallbackNote));
    });
    return;
  }
  const chap = chapters.find((c) => c.id === state.chapterId) || chapters[0];
  const part = parts.find((p) => p.id === chap.partId) || parts[0];
  const partAccent = resolveThemeColor(part.color);

  const allChapNodes = nodes.filter((n) => n.chapterId === chap.id);
  const totalInChap = allChapNodes.length;
  const masteredInChap = allChapNodes.filter((n) => n.status === "mastered").length;
  const chapPct = Math.round((masteredInChap / Math.max(1, totalInChap)) * 100);

  root.innerHTML = `
    <div class="container-wide">
      <!-- Horizontal Week Metro Ribbon (Replaces Permanent Left Sidebar!) -->
      <div class="week-ribbon-shell">
        <button type="button" class="ribbon-nav-btn" id="ribbon-prev" aria-label="向左滚动周次">‹</button>
        <div class="week-ribbon" id="week-ribbon" role="tablist" aria-label="全周期章节切换">
          ${chapters
            .map((c) => {
              const cNodes = nodes.filter((n) => n.chapterId === c.id);
              const cm = cNodes.filter((n) => n.status === "mastered").length;
              const isAct = c.id === chap.id;
              const short = shortPillTitle(c.title);
              const cAccent = resolveThemeColor(c.color);
              return `
              <button type="button" role="tab" id="week-tab-${escapeHtml(c.id)}" aria-controls="handbook-tabpanel" aria-selected="${isAct ? "true" : "false"}" tabindex="${isAct ? "0" : "-1"}" class="week-pill ${isAct ? "active" : ""}" data-week-chap="${escapeHtml(c.id)}">
                <span class="wp-top mono">
                  <span style="color:${cAccent};">${escapeHtml(c.week)}</span>
                  <span style="color:${cm === cNodes.length && cNodes.length > 0 ? "var(--sage)" : "var(--ink-muted)"};">${cm}/${cNodes.length}</span>
                </span>
                <span class="wp-name">${escapeHtml(short)}</span>
              </button>`;
            })
            .join("")}
        </div>
        <button type="button" class="ribbon-nav-btn" id="ribbon-next" aria-label="向右滚动周次">›</button>
      </div>

      <div id="handbook-tabpanel" role="tabpanel" aria-labelledby="week-tab-${escapeHtml(chap.id)}">
        <!-- Compact Chapter Editorial Header (reclaims first fold on both Desktop & Mobile!) -->
        <div class="chapter-header-card compact-chap-head anim-rise">
          <div class="chapter-header-main">
            ${buildRingSvg(chapPct, partAccent, `${chapPct}%`, `${masteredInChap}/${totalInChap}`)}
            <div style="min-width:0;flex:1;">
              <span class="eyebrow mono" style="color:${partAccent};margin-bottom:4px;">${escapeHtml(part.shortTitle)} · <span style="white-space:nowrap;">${escapeHtml(chap.week)}${chap.dates ? ` (${escapeHtml(chap.dates)})` : ""}</span></span>
              <h1 class="chap-h1">${escapeHtml(cleanChapterTitle(chap.title))}</h1>
            </div>
          </div>
          <div class="chap-head-actions">
            ${(() => {
              const nextTarget = allChapNodes.find((n) => n.status !== "mastered") || allChapNodes[0];
              return nextTarget
                ? `<button type="button" class="btn-solid chap-primary-cta" id="chap-start-first" data-next-note="${escapeHtml(nextTarget.id)}">${nextTarget.status === "mastered" ? "复习本章首节" : `继续攻克 ${escapeHtml(nextTarget.code)}`} →</button>`
                : "";
            })()}
            <button type="button" class="btn-outline chap-sec-cta" id="chap-weekly-pdf">周复盘 PDF</button>
            <details class="chap-more-menu">
              <summary class="btn-outline chap-more-btn" aria-label="更多章节操作">···</summary>
              <div class="chap-more-pop">
                <button type="button" id="chap-import-new">导入 PDF / Markdown</button>
                <button type="button" id="chap-add-new">新建知识点卡片</button>
              </div>
            </details>
          </div>
        </div>

        <!-- Filter Pills (with Real Enterprise Interview Frequency & Market Gap Filters) -->
        <div class="chapter-filter-bar">
          <button type="button" class="filter-tab ${state.handbookFilter === "all" ? "active" : ""}" data-hf="all">全部 (${totalInChap})</button>
          <button type="button" class="filter-tab ${state.handbookFilter === "S" ? "active" : ""}" data-hf="S">S 级必考 (${allChapNodes.filter((n) => n.interviewFreq === "S").length})</button>
          ${allChapNodes.some((n) => n.isMarketGap) ? `<button type="button" class="filter-tab ${state.handbookFilter === "gap" ? "active" : ""}" data-hf="gap">2026 真题补漏 (${allChapNodes.filter((n) => n.isMarketGap).length})</button>` : ""}
          <button type="button" class="filter-tab ${state.handbookFilter === "todo" ? "active" : ""}" data-hf="todo">未过关 (${totalInChap - masteredInChap})</button>
          <button type="button" class="filter-tab ${state.handbookFilter === "mastered" ? "active" : ""}" data-hf="mastered">已真过关 (${masteredInChap})</button>
        </div>

        <!-- Connected Vertical Learning Metro Spine (isolated container so filtering never jumps ribbon!) -->
        <div id="metro-nodes-host">
          ${renderMetroNodesHtml(allChapNodes)}
        </div>
      </div>
    </div>
  `;

  const ribbon = root.querySelector("#week-ribbon");
  const activeWeekPill = ribbon?.querySelector(".week-pill.active");
  if (ribbon && activeWeekPill) {
    const targetLeft = Math.max(0, activeWeekPill.offsetLeft - (ribbon.clientWidth - activeWeekPill.offsetWidth) / 2);
    ribbon.scrollLeft = targetLeft;
  }
  root.querySelector("#ribbon-prev")?.addEventListener("click", () => ribbon?.scrollBy({ left: -280, behavior: "smooth" }));
  root.querySelector("#ribbon-next")?.addEventListener("click", () => ribbon?.scrollBy({ left: 280, behavior: "smooth" }));

  const weekBtns = Array.from(root.querySelectorAll("[data-week-chap]"));
  weekBtns.forEach((btn) => {
    btn.addEventListener("click", () => actions.openChapter(btn.dataset.weekChap));
  });
  bindTablistArrows(weekBtns, (btn) => actions.openChapter(btn.dataset.weekChap));

  const bindLessonCards = (scopeEl) => {
    scopeEl.querySelectorAll("[data-open-note]").forEach((card) => {
      card.addEventListener("click", () => actions.openNote(card.dataset.openNote));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); actions.openNote(card.dataset.openNote); }
      });
    });
  };
  const host = root.querySelector("#metro-nodes-host");
  if (host) bindLessonCards(host);

  root.querySelector("#chap-start-first")?.addEventListener("click", (e) => {
    const nid = e.currentTarget.dataset.nextNote || allChapNodes[0]?.id;
    if (nid) actions.openNote(nid);
  });
  root.querySelector("#chap-weekly-pdf")?.addEventListener("click", () => actions.openQuickCapture({ tab: "sync", week: chap.week }));
  root.querySelector("#chap-import-new")?.addEventListener("click", (e) => {
    e.currentTarget.closest("details")?.removeAttribute("open");
    actions.openImportModal({ chapterId: chap.id });
  });
  root.querySelector("#chap-add-new")?.addEventListener("click", (e) => {
    e.currentTarget.closest("details")?.removeAttribute("open");
    actions.openCreateModal(chap.id);
  });

  const filterBtns = Array.from(root.querySelectorAll("[data-hf]"));
  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.handbookFilter = btn.dataset.hf;
      filterBtns.forEach((b) => b.classList.toggle("active", b.dataset.hf === state.handbookFilter));
      if (host) {
        host.innerHTML = renderMetroNodesHtml(allChapNodes);
        bindLessonCards(host);
      }
    });
  });
}

/* ==================== VIEW 3: 3-MINUTE MOCK INTERVIEWER STUDIO (V3 M4) ==================== */
function renderMockView(root) {
  renderMockInterviewStudio(root, appData, actions, { focusNodeId: state.mockFocusNodeId, mode: state.mockMode || "deep_drill" });
}

/* ==================== VIEW 4: DESKTOP ORIGINAL MARKDOWN & PDF LIBRARY ==================== */
function renderMdLite(md) {
  const lines = md.replace(/\r\n/g, "\n").split("\n");
  let html = "", inCode = false, codeLang = "text", buf = [], inList = false, inTbl = false, tRows = [], inQuote = false, qBuf = [];

  const fmt = (s) => {
    let o = escapeHtml(s);
    o = o.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (_, alt, url) => {
      if (!isSafeUrl(url, true)) return alt;
      return `<img src="${url}" alt="${alt}" data-zoom-src="${url}" data-zoom-cap="${alt}" />`;
    });
    o = o.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, (_, label, url) => {
      if (!isSafeUrl(url, true)) return label;
      return `<a href="${url}" target="_blank" rel="noopener noreferrer" style="color:var(--cobalt);">${label}</a>`;
    });
    o = o.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<span style="color:var(--cobalt);">$1</span>');
    o = o.replace(/\*\*([\s\S]+?)\*\*/g, "<strong>$1</strong>");
    o = o.replace(/`([^`]+)`/g, "<code>$1</code>");
    return o;
  };
  const closeList = () => { if (inList) { html += "</ul>"; inList = false; } };
  const closeQuote = () => {
    if (!inQuote) return;
    html += `<blockquote>${qBuf.map((l) => `<div>${fmt(l)}</div>`).join("")}</blockquote>`;
    inQuote = false;
    qBuf = [];
  };
  const closeTbl = () => {
    if (!inTbl) return;
    if (tRows.length >= 2) {
      html += `<table><thead><tr>${tRows[0].map((h) => `<th>${fmt(h)}</th>`).join("")}</tr></thead><tbody>${tRows
        .slice(2)
        .map((r) => `<tr>${r.map((c) => `<td>${fmt(c)}</td>`).join("")}</tr>`)
        .join("")}</tbody></table>`;
    }
    inTbl = false; tRows = [];
  };

  for (const raw of lines) {
    const t = raw.trim();
    if (t.startsWith("```")) {
      closeList(); closeTbl(); closeQuote();
      if (!inCode) {
        inCode = true;
        codeLang = t.slice(3).trim().split(/\s+/)[0] || "text";
        buf = [];
      } else {
        html += `<pre><code>${highlightCode(buf.join("\n"), codeLang)}</code></pre>`;
        inCode = false;
        codeLang = "text";
      }
      continue;
    }
    if (inCode) { buf.push(raw); continue; }
    if (t.startsWith(">")) {
      closeList(); closeTbl();
      inQuote = true;
      const cleaned = t.replace(/^>\s?/, "").replace(/^\[![a-zA-Z]+\]\s*/, "").replace(/^-\s+/, "• ");
      if (cleaned) qBuf.push(cleaned);
      continue;
    } else if (inQuote) closeQuote();
    if (t.startsWith("|") && t.endsWith("|")) { closeList(); inTbl = true; tRows.push(t.slice(1, -1).split("|").map((c) => c.trim())); continue; }
    else if (inTbl) closeTbl();
    if (!t) { closeList(); continue; }
    if (t === "---") { closeList(); html += `<hr style="border:none;border-top:1px solid var(--border);margin:24px 0;"/>`; continue; }
    const hm = t.match(/^(#{1,4})\s+(.+)$/);
    if (hm) { closeList(); html += `<h${hm[1].length}>${fmt(hm[2])}</h${hm[1].length}>`; continue; }
    if (/^[-*]\s+/.test(t) || /^\d+\.\s+/.test(t)) {
      if (!inList) { html += "<ul>"; inList = true; }
      html += `<li>${fmt(t.replace(/^[-*]\s+|^\d+\.\s+/, ""))}</li>`;
      continue;
    }
    closeList();
    html += `<p>${fmt(t)}</p>`;
  }
  closeList(); closeTbl(); closeQuote();
  return html;
}

let libraryReqSeq = 0;

function formatPdfPageHtml(rawChunk) {
  const lines = String(rawChunk || "").replace(/\r\n/g, "\n").split("\n");
  let html = "";
  let inList = false;
  let paraBuf = "";
  let tableBuf = [];

  const flushPara = () => {
    if (!paraBuf) return;
    html += `<p class="pdf-page-p">${escapeHtml(paraBuf)}</p>`;
    paraBuf = "";
  };
  const closeList = () => { if (inList) { html += "</ul>"; inList = false; } };
  const flushTable = () => {
    if (tableBuf.length === 0) return;
    html += `<pre class="pdf-page-table mono">${escapeHtml(tableBuf.join("\n"))}</pre>`;
    tableBuf = [];
  };

  for (const raw of lines) {
    const rtrim = raw.replace(/\s+$/, "");
    const trimmed = rtrim.trim();
    if (!trimmed) { flushPara(); closeList(); flushTable(); continue; }
    if (/(?:Page\s+\d+\s+of\s+\d+\s*$|^\d+\s*\/\s*\d+$|^第\s*\d+\s*页$|^\d+$)/i.test(trimmed)) continue;

    const wideGaps = (trimmed.match(/  +/g) || []).length;
    if ((wideGaps >= 2 && !/[。！？]$/.test(trimmed)) || (tableBuf.length > 0 && wideGaps >= 1 && !/[。！？]$/.test(trimmed))) {
      flushPara(); closeList();
      tableBuf.push(rtrim.replace(/^\s{1,6}/, ""));
      continue;
    } else if (tableBuf.length > 0) flushTable();

    const compact = trimmed.replace(/\s{2,}/g, " ");
    if (
      /^(?:第[一二三四五六七八九十\d]+[章篇节部分]|[一二三四五六七八九十]+[、.．]|\d+\.\d+(?:\.\d+)?\s+|\d+[.、]\s+|Part\s+\d+)/i.test(compact) &&
      compact.length <= 58 &&
      !/[。；]$/.test(compact)
    ) {
      flushPara(); closeList();
      html += `<h3 class="pdf-page-h3">${escapeHtml(compact)}</h3>`;
      continue;
    }
    if (/^(?:核心直觉|核心结论|面试标准|避坑|致命陷阱|实测数据|总结|口诀|一句话直觉)[：:]/.test(compact)) {
      flushPara(); closeList();
      html += `<div class="pdf-page-callout">${escapeHtml(compact)}</div>`;
      continue;
    }
    if (/^[•▪●◆►▸\-*]\s+/.test(compact)) {
      flushPara();
      if (!inList) { html += '<ul class="pdf-page-list">'; inList = true; }
      html += `<li>${escapeHtml(compact.replace(/^[•▪●◆►▸\-*]\s+/, ""))}</li>`;
      continue;
    }
    closeList();
    if (!paraBuf) paraBuf = compact;
    else if (/[。！？；.!?;]$/.test(paraBuf)) { flushPara(); paraBuf = compact; }
    else {
      const needsSpace = /[A-Za-z0-9]$/.test(paraBuf) && /^[A-Za-z0-9]/.test(compact);
      paraBuf += (needsSpace ? " " : "") + compact;
    }
  }
  flushPara(); closeList(); flushTable();
  return html;
}

async function loadLibraryDoc(root) {
  const { notes } = appData;
  if (!state.activeDocPath) return;
  const reqId = ++libraryReqSeq;
  const activeMeta = notes.find((d) => d.path === state.activeDocPath);
  const kindParam = activeMeta?.kind ? `&kind=${encodeURIComponent(activeMeta.kind)}` : "";
  const prose = root.querySelector("#lib-prose");
  if (prose) {
    prose.classList.remove("raw-bright");
    prose.innerHTML = `<div style="color:var(--ink-muted);padding:12px 0;">正在加载文档...</div>`;
  }

  let res, doc = {};
  try {
    res = await fetch(`/api/note?path=${encodeURIComponent(state.activeDocPath)}${kindParam}`);
    doc = await res.json();
  } catch {
    if (reqId !== libraryReqSeq) return;
    if (prose && prose.isConnected) prose.innerHTML = `<div class="paper-panel" style="color:var(--rose);">文档请求失败，请检查本地服务。</div>`;
    return;
  }
  if (reqId !== libraryReqSeq || !prose || !prose.isConnected) return;
  if (!res.ok) {
    prose.innerHTML = `<div class="paper-panel" style="color:var(--rose);">文档加载失败：${escapeHtml(doc.error || "未知错误")}</div>`;
    return;
  }

  if (doc.kind === "downloads_pdf" || doc.kind === "imported_pdf") {
    const figs = doc.figures || [];
    const pages = String(doc.text || "").split(/\n---\n/).map((s) => s.trim()).filter(Boolean);
    const sourceLabel = doc.kind === "downloads_pdf" ? "Downloads 融合 PDF" : "网页导入 PDF";
    prose.innerHTML = `
      <div class="pdf-doc-hero">
        <div style="min-width:0;flex:1;">
          <span class="eyebrow mono">${sourceLabel} · 更新于 ${escapeHtml(doc.mtime || "")}</span>
          <h1 style="margin:0 0 6px;font-size:24px;">${escapeHtml(doc.title || doc.path)}</h1>
          <div class="mono" style="font-size:11.5px;color:var(--ink-muted);">原文件：${escapeHtml(doc.path || "")} · ${figs.length} 张高清提取图 · ${pages.length} 页正文</div>
        </div>
        ${doc.rawPdfUrl && isSafeUrl(doc.rawPdfUrl, false) ? `<a class="btn-solid" href="${escapeHtml(doc.rawPdfUrl)}" target="_blank" rel="noopener noreferrer">打开原版 PDF ↗</a>` : ""}
      </div>
      ${
        figs.length > 0
          ? `
        <div class="lib-fig-head">
          <h2>高清原理图集（${figs.length} 张 · 点击全屏放大）</h2>
          <button type="button" class="pill-action mono" id="btn-lib-img-mode">暗夜护眼柔光：开（点击切原图高亮）</button>
        </div>
        <div class="lib-fig-shell" id="lib-fig-shell">
        <div class="pdf-fig-grid">
          ${figs
            .map((fig) => {
              const src = fig.src || fig.path || "";
              if (!isSafeUrl(src, false)) return "";
              return `
              <figure class="pdf-fig-card">
                <img src="${escapeHtml(src)}" alt="${escapeHtml(fig.caption || "")}" tabindex="0" role="button" data-zoom-src="${escapeHtml(src)}" data-zoom-cap="${escapeHtml(fig.caption || "")}" />
                <figcaption>${escapeHtml(fig.caption || "高清配图")}</figcaption>
              </figure>`;
            })
            .join("")}
        </div>
        </div>`
          : ""
      }
      <h2>教材级完整正文</h2>
      ${
        pages.length > 0
          ? pages
              .map(
                (chunk, idx) => `
            <section class="pdf-page-card">
              <div class="pdf-page-kicker mono">PAGE ${String(idx + 1).padStart(2, "0")} / ${String(pages.length).padStart(2, "0")}</div>
              ${formatPdfPageHtml(chunk)}
            </section>`
              )
              .join("")
          : `<div class="pdf-page-card">暂未提取到可检索文本，请点击右上角「打开原版 PDF ↗」阅读。</div>`
      }
    `;
  } else {
    const renderedMd = renderMdLite(doc.markdown || "");
    const hasMdImg = renderedMd.includes("<img ");
    prose.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
        <div class="mono" style="font-size:11.5px;color:var(--ink-muted);">
          原稿路径：${escapeHtml(doc.path)} · 更新于 ${escapeHtml(doc.mtime)}
        </div>
        ${hasMdImg ? `<button type="button" class="pill-action mono" id="btn-lib-img-mode">暗夜护眼柔光：开（点击切原图高亮）</button>` : ""}
      </div>
      ${renderedMd}
    `;
  }

  prose.querySelector("#btn-lib-img-mode")?.addEventListener("click", (e) => {
    const isRaw = prose.classList.toggle("raw-bright");
    prose.querySelector("#lib-fig-shell")?.classList.toggle("raw-bright", isRaw);
    e.currentTarget.textContent = isRaw ? "当前原图高亮（点击切暗夜护眼柔光）" : "暗夜护眼柔光：开（点击切原图高亮）";
  });
  prose.querySelectorAll("[data-zoom-src]").forEach((img) => {
    const openZoom = () => actions.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCap);
    img.addEventListener("click", openZoom);
    img.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openZoom(); }
    });
  });
}

function renderLibrary(root) {
  const { notes } = appData;
  if (!state.activeDocPath && notes.length > 0) state.activeDocPath = notes[0].path;

  root.innerHTML = `
    <div class="lib-layout">
      <aside class="lib-index">
        <div style="padding:4px 8px 10px;">
          <span class="eyebrow mono" style="margin-bottom:2px;">DESKTOP × DOWNLOADS LIVE SYNC</span>
          <div style="font-size:15px;font-weight:700;margin-bottom:10px;">原稿与 PDF 资料馆 (${notes.length})</div>
          <input type="text" class="lib-search" id="lib-search-input" value="${escapeHtml(state.libQuery || "")}" placeholder="筛选讲义或 PDF（如 BM25、W02）..." autocomplete="off" />
        </div>
        <div id="lib-list-host"></div>
      </aside>
      <div class="lib-pane">
        <article class="md-prose" id="lib-prose">正在加载文档...</article>
      </div>
    </div>
  `;

  const listHost = root.querySelector("#lib-list-host");
  const libSearch = root.querySelector("#lib-search-input");

  function renderLibraryIndex() {
    const q = (state.libQuery || "").trim().toLowerCase();
    const filteredNotes = notes.filter((d) => !q || `${d.title} ${d.badge} ${d.group} ${d.path}`.toLowerCase().includes(q));
    const groups = new Map();
    for (const d of filteredNotes) {
      if (!groups.has(d.group)) groups.set(d.group, []);
      groups.get(d.group).push(d);
    }

    listHost.innerHTML =
      groups.size === 0
        ? `<div style="padding:18px 10px;font-size:12.5px;color:var(--ink-muted);">无匹配文档</div>`
        : Array.from(groups.entries())
            .map(
              ([g, docs]) => `
            <div class="lib-grp mono">${escapeHtml(g)}</div>
            ${docs
              .map(
                (d) => `
              <button type="button" class="lib-item ${state.activeDocPath === d.path ? "active" : ""}" data-doc="${escapeHtml(d.path)}">
                <div style="font-size:13px;font-weight:600;line-height:1.4;margin-bottom:2px;">${escapeHtml(d.title)}</div>
                <div class="mono" style="font-size:10.5px;color:var(--ink-muted);">${escapeHtml(d.badge)} · ${d.sizeKb}KB${d.imgCount ? ` · <span style="white-space:nowrap;">🖼️ ${d.imgCount}图</span>` : ""}</div>
              </button>`
              )
              .join("")}`
            )
            .join("");

    listHost.querySelectorAll("[data-doc]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeDocPath = btn.dataset.doc;
        syncHashFromState(false);
        renderLibraryIndex();
        loadLibraryDoc(root);
      });
    });
  }

  libSearch?.addEventListener("input", () => {
    state.libQuery = libSearch.value;
    renderLibraryIndex();
  });

  renderLibraryIndex();
  loadLibraryDoc(root);
}

/* ==================== VIEW 5: HOT 100 & INTERVIEW STRESS TESTS ==================== */
function renderHot100(root) {
  const { weeks, stressTests, statusMap } = appData.hot100;
  let blind = 0, rev = 0, total = 0;
  weeks.forEach((w) => w.problems.forEach((p) => {
    total++;
    if (statusMap[p.id] === "blind_ac") blind++;
    else if (statusMap[p.id] === "reviewed") rev++;
  }));
  const blindPct = Math.round((blind / Math.max(1, total)) * 100);
  const revPct = Math.round((rev / Math.max(1, total)) * 100);

  const visibleWeeks = weeks
    .map((w) => {
      const probs = w.problems.filter((p) => {
        const st = statusMap[p.id] || "none";
        if (state.hot100Filter === "blind_ac") return st === "blind_ac";
        if (state.hot100Filter === "pending") return st !== "blind_ac";
        return true;
      });
      return { ...w, visibleProblems: probs };
    })
    .filter((w) => w.visibleProblems.length > 0);

  root.innerHTML = `
    <div class="container-wide">
      <div class="hot100-summary-bar anim-rise">
        <div style="flex:1;min-width:260px;">
          <span class="eyebrow mono">HOT 100 ANTI-INFLATION TRACKER</span>
          <h1 style="margin:0 0 6px;font-family:var(--font-serif);font-size:29px;">算法 12 周打卡 &amp; 8 道高压压测题</h1>
          <p style="margin:0;color:var(--ink-secondary);font-size:14.5px;">点题目标签切换状态：未刷 → 看解 AC（黄，待 48h 盲敲）→ 48h 盲敲稳过（绿）。</p>
        </div>
        <div style="min-width:260px;">
          <div class="mono" style="font-size:12.5px;display:flex;justify-content:space-between;gap:12px;margin-bottom:6px;">
            <span style="color:var(--sage);font-weight:700;">● 盲敲稳过 ${blind}/${total} (${blindPct}%)</span>
            <span style="color:var(--amber);font-weight:700;">● 待复测 ${rev}</span>
          </div>
          <div class="progress-bar" style="height:8px;">
            <div class="pb-mastered" style="width:${blindPct}%;"></div>
            <div class="pb-partial" style="width:${revPct}%;"></div>
          </div>
        </div>
      </div>

      <div class="chapter-filter-bar">
        <button type="button" class="filter-tab ${state.hot100Filter === "all" ? "active" : ""}" data-h100-f="all">全部题目 (${total})</button>
        <button type="button" class="filter-tab ${state.hot100Filter === "pending" ? "active" : ""}" data-h100-f="pending">待盲敲 / 待刷 (${total - blind})</button>
        <button type="button" class="filter-tab ${state.hot100Filter === "blind_ac" ? "active" : ""}" data-h100-f="blind_ac">已盲敲稳过 (${blind})</button>
      </div>

      ${
        visibleWeeks.length === 0
          ? `<div class="paper-panel" style="text-align:center;padding:38px;margin-bottom:32px;color:var(--ink-muted);">当前筛选下暂无题目，切换到「全部题目」查看完整 12 周打卡清单。</div>`
          : `<div class="hot100-grid stagger-grid">
        ${visibleWeeks
          .map((w) => {
            const done = w.problems.filter((p) => statusMap[p.id] === "blind_ac").length;
            const revCnt = w.problems.filter((p) => statusMap[p.id] === "reviewed").length;
            const algoNoteMap = {
              W01: "kp-1.4.1",
              W02: "kp-2.4.3",
              W03: "kp-3.5.2",
              W04: "kp-4.4.2",
              W05: "kp-5.4.2",
              W06: "kp-6.4.2",
              W07: "kp-7.4.2",
              W08: "kp-8.4.1",
              W09: "kp-9.3.2",
              W10: "kp-10.3.2",
              W11: "kp-11.3.1",
              W12: "kp-12.2.2",
            };
            const linkedNoteId = algoNoteMap[w.week] || "";
            return `
            <div class="paper-panel glow-card" style="padding:20px 22px;display:flex;flex-direction:column;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
                <strong style="font-size:14.5px;"><span class="mono" style="color:var(--cobalt);margin-right:6px;">${escapeHtml(w.week)}</span>${escapeHtml(w.topic)}</strong>
                <div style="display:flex;align-items:center;gap:6px;flex-shrink:0;">
                  ${revCnt > 0 ? `<span class="mini-tag amber mono">48h待盲敲 ×${revCnt}</span>` : ""}
                  <span class="mono" style="font-size:11.5px;color:var(--sage);font-weight:700;">${done}/${w.problems.length}</span>
                </div>
              </div>
              <div style="display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px;">
                ${w.visibleProblems
                  .map((p) => {
                    const st = statusMap[p.id] || "none";
                    const pre = st === "blind_ac" ? "✓ " : st === "reviewed" ? "~ " : "";
                    return `<button type="button" class="prob-chip ${st}" data-prob="${escapeHtml(p.id)}">${pre}${escapeHtml(p.label)}</button>`;
                  })
                  .join("")}
              </div>
              <div style="margin-top:auto;padding-top:10px;border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;">
                <span style="font-size:12px;color:var(--ink-muted);flex:1;min-width:180px;">过关标准：${escapeHtml(w.goal)}</span>
                ${
                  linkedNoteId && appData.nodes.some((n) => n.id === linkedNoteId)
                    ? `<button type="button" class="pill-action" style="margin-left:auto;flex-shrink:0;" data-h100-note="${escapeHtml(linkedNoteId)}">精读本专题模板 →</button>`
                    : ""
                }
              </div>
            </div>`;
          })
          .join("")}
      </div>`
      }

      <div class="sec-head" style="margin-top:16px;">
        <div>
          <h2 class="sec-title">面试官必问的 8 道 IssueLens 项目压测题</h2>
          <span class="sec-sub">W11–W12 必须脱稿流畅应答 · 已接入模拟面试官防自嗨专场</span>
        </div>
        <button type="button" class="btn-solid" style="padding:9px 15px;font-size:13px;" id="btn-h100-start-stress">进入 8 道项目压测专场模面 →</button>
      </div>

      <div class="hot100-grid stagger-grid">
        ${stressTests
          .map(
            (st, i) => `
          <div class="paper-panel" style="padding:20px 22px;">
            <div class="mono" style="font-size:11px;font-weight:700;color:var(--amber);margin-bottom:6px;">STRESS TEST 0${i + 1} · ${escapeHtml(st.title)}</div>
            <p style="margin:0;font-size:14.5px;line-height:1.75;color:var(--ink);">${escapeHtml(st.question)}</p>
          </div>`
          )
          .join("")}
      </div>
    </div>
  `;

  root.querySelectorAll("[data-h100-f]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.hot100Filter = btn.dataset.h100F;
      renderHot100(root);
    });
  });

  root.querySelector("#btn-h100-start-stress")?.addEventListener("click", () => actions.startProjectStressMock());

  root.querySelectorAll("[data-h100-note]").forEach((btn) => {
    btn.addEventListener("click", () => actions.openNote(btn.dataset.h100Note));
  });

  root.querySelectorAll("[data-prob]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.prob;
      const cur = statusMap[id] || "none";
      const next = cur === "none" ? "reviewed" : cur === "reviewed" ? "blind_ac" : "none";
      actions.toggleHot100(id, next);
    });
  });
}

/* ==================== URL Hash Router (F5 Refresh & Browser Back/Forward) ==================== */
let lastSyncedHash = "";

function safeDecode(str) {
  try {
    return decodeURIComponent(str);
  } catch {
    return "";
  }
}

function buildHashFromState() {
  if (state.view === "note" && state.activeNoteId) return `#note/${encodeURIComponent(state.activeNoteId)}`;
  if (state.view === "handbook") return `#handbook/${encodeURIComponent(state.chapterId || "chap-3")}`;
  if (state.view === "mock") {
    if (state.mockMode === "project_stress") return "#mock/project_stress";
    return state.mockFocusNodeId ? `#mock/${encodeURIComponent(state.mockFocusNodeId)}` : "#mock";
  }
  if (state.view === "labs") return state.activeLabId ? `#labs/${encodeURIComponent(state.activeLabId)}` : "#labs";
  if (state.view === "library") return state.activeDocPath ? `#library/${encodeURIComponent(state.activeDocPath)}` : "#library";
  if (state.view === "hot100") return "#hot100";
  return "#home";
}

function syncHashFromState(replace = false) {
  const nextHash = buildHashFromState();
  lastSyncedHash = nextHash;
  if (window.location.hash === nextHash) return;
  if (window.history?.pushState && window.history?.replaceState) {
    if (replace) window.history.replaceState(null, "", nextHash);
    else window.history.pushState(null, "", nextHash);
  } else {
    window.location.hash = nextHash;
  }
}

function applyHashRoute(rawHash) {
  const clean = String(rawHash || "").replace(/^#\/?/, "").trim();
  if (!clean || clean === "home") {
    state.view = "home";
    return true;
  }
  const slashIdx = clean.indexOf("/");
  const head = (slashIdx >= 0 ? clean.slice(0, slashIdx) : clean).toLowerCase();
  const tail = slashIdx >= 0 ? safeDecode(clean.slice(slashIdx + 1)) : "";

  if (head === "note" && tail) {
    const found = appData?.nodes?.find((n) => n.id === tail);
    if (found) {
      state.view = "note";
      state.activeNoteId = found.id;
      state.chapterId = found.chapterId;
      return true;
    }
  }
  if (head === "handbook") {
    state.view = "handbook";
    if (tail && appData?.chapters?.some((c) => c.id === tail)) state.chapterId = tail;
    return true;
  }
  if (head === "mock") {
    state.view = "mock";
    if (tail === "project_stress") {
      state.mockMode = "project_stress";
      state.mockFocusNodeId = null;
    } else {
      state.mockMode = "deep_drill";
      state.mockFocusNodeId = tail && appData?.nodes?.some((n) => n.id === tail) ? tail : null;
    }
    return true;
  }
  if (head === "labs") {
    state.view = "labs";
    const validLabs = new Set(["hybrid-rrf", "mvcc", "asyncio-loop", "lru-cache"]);
    const nextLab = tail && validLabs.has(tail) ? tail : "hybrid-rrf";
    state.activeLabId = nextLab;
    setActiveLab(nextLab);
    return true;
  }
  if (head === "library") {
    state.view = "library";
    if (tail) state.activeDocPath = tail;
    return true;
  }
  if (head === "hot100") {
    state.view = "hot100";
    return true;
  }
  state.view = "home";
  return false;
}

/* ==================== Central Router & Actions ==================== */
function renderCurrentView(opts = {}) {
  closeMobileMenu();
  stopLabAnimations();
  cleanupNoteReader();
  cleanupMockInterview();
  cleanupBookshelf3D();
  cleanupLiveFlowSim();
  cleanupHomeReveal();
  if (!opts.skipHash) syncHashFromState(Boolean(opts.replaceHash));
  renderTopNav();
  const root = document.getElementById("view-root");
  const prevY = window.scrollY;
  if (!opts.preserveScroll) window.scrollTo(0, 0);

  if (state.view === "home") renderHome(root);
  else if (state.view === "handbook") renderHandbook(root);
  else if (state.view === "note") {
    const node = appData.nodes.find((n) => n.id === state.activeNoteId);
    if (node) renderStudyNote(root, node, appData.nodes, actions);
    else renderHandbook(root);
  } else if (state.view === "mock") renderMockView(root);
  else if (state.view === "labs") {
    renderLabsPage(root, (labId) => {
      state.activeLabId = labId;
      syncHashFromState(false);
    }, appData);
  } else if (state.view === "library") renderLibrary(root);
  else if (state.view === "hot100") renderHot100(root);

  if (opts.preserveScroll) {
    root.querySelectorAll(".anim-rise, .stagger-grid > *").forEach((el) => { el.style.animation = "none"; });
    root.querySelectorAll(".reveal-on-scroll").forEach((el) => {
      el.style.transition = "none";
      el.classList.add("is-revealed");
    });
    window.scrollTo(0, prevY);
  }
}

let quickCaptureCtrl = null;
let acpDrawerCtrl = null;

const actions = {
  toast,
  apiPost,
  isAcpAvailable() {
    return Boolean(acpDrawerCtrl?.isAvailable?.());
  },
  openAcpDrawer(opts = {}) {
    closeMobileMenu();
    acpDrawerCtrl?.open(opts);
  },
  openQuickCapture(opts = {}) {
    closeMobileMenu();
    quickCaptureCtrl?.open(opts);
  },
  async copyText(text, okMsg = "✓ 已复制到剪贴板") {
    const ok = await copyTextWithFallback(text);
    toast(ok ? okMsg : "复制失败，请手动选中复制");
    return ok;
  },
  switchView(viewName) {
    if (viewName === "mock") {
      state.mockFocusNodeId = null;
      state.mockMode = "deep_drill";
    }
    state.view = viewName;
    renderCurrentView();
  },
  startMockForNode(nodeId) {
    state.mockFocusNodeId = nodeId || null;
    state.mockMode = "deep_drill";
    state.view = "mock";
    renderCurrentView();
  },
  startProjectStressMock() {
    state.mockFocusNodeId = null;
    state.mockMode = "project_stress";
    state.view = "mock";
    renderCurrentView();
  },
  async saveMockSession(payload) {
    try {
      const out = await apiPost("/api/mock/save", payload);
      if (out.ok) {
        if (Array.isArray(out.weakNodeIds)) appData.weakNodeIds = out.weakNodeIds;
        if (Array.isArray(out.mockHistory)) appData.mockHistory = out.mockHistory;
        if (out.srsReviews) appData.srsReviews = out.srsReviews;
        if (out.studyActivity) appData.studyActivity = out.studyActivity;
        renderTopNav();
        toast(`✓ 已保存本轮抽考（${out.entry?.score ?? payload.score} 分）`);
        return out;
      }
    } catch (err) {
      toast(`保存抽考记录失败：${err.message || "请重试"}`);
    }
    return null;
  },
  async removeWeakNode(nodeId) {
    try {
      const out = await apiPost("/api/weak/remove", { id: nodeId });
      if (out.ok) {
        if (Array.isArray(out.weakNodeIds)) appData.weakNodeIds = out.weakNodeIds;
        renderTopNav();
        toast("✓ 已从薄弱复测雷达中标记攻克");
        return true;
      }
    } catch (err) {
      toast(`更新薄弱雷达失败：${err.message || "请重试"}`);
    }
    return false;
  },
  async completeSrs(itemId, outcome = "pass") {
    try {
      const out = await apiPost("/api/srs/complete", { id: itemId, outcome });
      if (out.ok) {
        if (out.srsReviews) appData.srsReviews = out.srsReviews;
        if (out.hot100StatusMap && appData.hot100) appData.hot100.statusMap = out.hot100StatusMap;
        if (out.studyActivity) appData.studyActivity = out.studyActivity;
        toast(outcome === "pass" ? "✓ 复测过关，已同步更新状态并拉长间隔" : "已重置为 48 小时后再次提醒");
        renderCurrentView({ preserveScroll: true, skipHash: true });
        return true;
      }
    } catch (err) {
      toast(`更新复测队列失败：${err.message || "请重试"}`);
    }
    return false;
  },
  async pasteImage(dataUrl) {
    const payloadUrl = runtimeCapabilities.firestoreEnabled
      ? await compressImageDataUrl(dataUrl, Math.min(550, runtimeCapabilities.maxCloudPasteKb - 60) * 1024)
      : dataUrl;
    const out = await apiPost("/api/asset/paste", { contentBase64: payloadUrl });
    if (out.ok && out.url) return out.url;
    throw new Error(out.error || "图片上传失败");
  },
  openChapter(chapId) { state.chapterId = chapId; state.handbookFilter = "all"; state.view = "handbook"; renderCurrentView(); },
  backToChapter(chapId) { actions.openChapter(chapId || state.chapterId); },
  openNote(nodeId) {
    const node = appData.nodes.find((n) => n.id === nodeId);
    if (!node) return;
    state.chapterId = node.chapterId;
    state.activeNoteId = node.id;
    state.view = "note";
    renderCurrentView();
  },
  openLab(labId) { state.activeLabId = labId; setActiveLab(labId); state.view = "labs"; renderCurrentView(); },

  async updateNode(nodeId, patch) {
    const node = appData.nodes.find((n) => n.id === nodeId);
    if (!node) return false;
    let out = null;
    try {
      out = await apiPost("/api/node/state", { id: nodeId, ...patch });
    } catch (err) {
      toast(`保存失败：${err.message || "请重试"}`);
      return false;
    }
    Object.assign(node, patch);
    if (out?.srsReviews) appData.srsReviews = out.srsReviews;
    if (out?.studyActivity) appData.studyActivity = out.studyActivity;
    if (patch.status === "mastered") toast(`✦ 已将「${node.code}」标记为真过关 [x]`);
    else if (patch.status) toast(`已更新「${node.code}」掌握度`);
    else toast(`已保存「${node.code}」个人笔记`);

    if (state.view === "note" && state.activeNoteId === nodeId) {
      renderTopNav();
      if (patch.status) {
        document.querySelectorAll("#note-mastery-seg button").forEach((btn) => {
          const isAct = btn.dataset.st === patch.status;
          btn.classList.toggle("active", isAct);
          btn.setAttribute("aria-pressed", isAct ? "true" : "false");
        });
      }
    } else {
      renderCurrentView({ preserveScroll: true });
    }
    return true;
  },

  async setStatus(nodeId, status) {
    return actions.updateNode(nodeId, { status });
  },

  async saveUserNote(nodeId, userNote, codeSnippet) {
    return actions.updateNode(nodeId, { userNote, codeSnippet });
  },

  async deleteCustomNode(nodeId) {
    try {
      await apiPost("/api/node/delete", { id: nodeId });
    } catch (err) {
      toast(`删除失败：${err.message || "请重试"}`);
      return;
    }
    appData.nodes = appData.nodes.filter((n) => n.id !== nodeId);
    appData.weakNodeIds = (appData.weakNodeIds || []).filter((id) => id !== nodeId);
    toast("已删除自定义笔记");
    state.view = "handbook";
    renderCurrentView();
  },

  async toggleBlindspot(bsId) {
    try {
      const res = await apiPost("/api/blindspot/toggle", { id: bsId });
      appData.resolvedBlindspots = res.resolvedBlindspots || [];
      renderCurrentView({ preserveScroll: true });
    } catch (err) {
      toast(`更新失败：${err.message || "请重试"}`);
    }
  },

  async toggleHot100(id, next) {
    const prev = appData.hot100.statusMap[id];
    appData.hot100.statusMap[id] = next;
    try {
      const out = await apiPost("/api/hot100/toggle", { id, status: next });
      if (out?.srsReviews) appData.srsReviews = out.srsReviews;
      if (out?.studyActivity) appData.studyActivity = out.studyActivity;
      renderCurrentView({ preserveScroll: true, skipHash: true });
    } catch (err) {
      if (prev === undefined) delete appData.hot100.statusMap[id];
      else appData.hot100.statusMap[id] = prev;
      toast(`保存打卡失败：${err.message || "请重试"}`);
    }
  },

  openCreateModal(defaultChapId = null) {
    closeMobileMenu();
    const sel = document.getElementById("create-chapter");
    sel.innerHTML = appData.chapters
      .map((c) => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.week)} · ${escapeHtml(cleanChapterTitle(c.title))}</option>`)
      .join("");
    sel.value = defaultChapId || state.chapterId || "chap-3";
    document.getElementById("create-modal").hidden = false;
    setTimeout(() => document.getElementById("create-title").focus(), 30);
  },

  openImportModal(opts = {}) {
    if (importState.uploading) return;
    closeMobileMenu();
    const modal = document.getElementById("import-modal");
    const chapSel = document.getElementById("import-chapter");
    const filterInput = document.getElementById("import-node-filter");
    const targetLbl = document.getElementById("import-target-label");
    chapSel.innerHTML = appData.chapters
      .map((c) => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.week)} · ${escapeHtml(cleanChapterTitle(c.title))}</option>`)
      .join("");
    chapSel.value = opts.chapterId || state.chapterId || "chap-3";
    if (targetLbl) targetLbl.textContent = `选择要补充的已有知识点（共 ${appData.nodes.length} 篇，支持关键词筛选）`;
    if (filterInput) filterInput.value = "";
    populateImportNodeSelect("", opts.targetNodeId || "");
    setImportMode(opts.targetNodeId ? "attach" : "new");
    resetImportPicker();
    modal.hidden = false;
  },

  async syncNow() {
    const icon = document.getElementById("sync-icon");
    if (icon) icon.classList.add("spinning");
    try {
      const res = await fetch("/api/sync", { cache: "no-store" });
      if (res.status === 401) {
        await ensureAuthenticated(true);
        toast("✓ 会话已重新解锁，请再次点击同步");
        return;
      }
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      appData = await res.json();
      if (appData.capabilities) applyRuntimeCapabilities(appData.capabilities);
      renderCurrentView({ preserveScroll: true });
      const pdfCount = appData.notes.filter((d) => d.kind === "downloads_pdf" || d.kind === "downloads_auto_pdf").length;
      const prefix = runtimeCapabilities.cloudMode ? "云端同步完成" : "同步完成";
      toast(`✓ ${prefix}：${appData.nodes.length} 篇知识笔记 · ${appData.notes.length} 份原稿（含 ${pdfCount} 份 PDF）`);
    } catch (err) {
      toast(
        runtimeCapabilities.cloudMode
          ? `云端同步失败：${err?.message || "请检查网络连接"}`
          : "同步失败，请确认本地服务正在运行"
      );
    } finally {
      if (icon) setTimeout(() => icon.classList.remove("spinning"), 420);
    }
  },

  openLightbox(src, cap) {
    if (!isSafeUrl(src, true)) return;
    actions._lastFocus = document.activeElement;
    document.getElementById("lightbox-img").src = src;
    document.getElementById("lightbox-cap").textContent = cap || "高清原理图预览";
    document.getElementById("lightbox-modal").hidden = false;
    document.getElementById("btn-close-lightbox")?.focus();
  },
};

/* ==================== ⌘K Omni Search ==================== */
function initSearch() {
  const modal = document.getElementById("search-modal");
  const input = document.getElementById("search-input");
  const list = document.getElementById("search-list");
  let currentRows = [];
  let activeIdx = 0;

  const setActive = (nextIdx) => {
    const btns = list.querySelectorAll("[data-si]");
    if (!btns.length) return;
    activeIdx = ((nextIdx % btns.length) + btns.length) % btns.length;
    btns.forEach((b, i) => b.classList.toggle("active", i === activeIdx));
    btns[activeIdx]?.scrollIntoView({ block: "nearest" });
  };

  const open = () => {
    closeMobileMenu();
    modal.hidden = false;
    input.value = "";
    paint("");
    setTimeout(() => input.focus(), 20);
  };
  const close = () => { modal.hidden = true; };

  function paint(q) {
    const t = q.trim().toLowerCase();
    const rows = [];

    appData.nodes
      .filter((n) => !t || `${n.code} ${n.title} ${n.section} ${n.userNote} ${n.rich?.intuition || ""}`.toLowerCase().includes(t))
      .slice(0, 14)
      .forEach((n) => {
        rows.push({ label: `${n.code} ${n.title}`, tag: `${n.week} · 精读笔记`, run: () => actions.openNote(n.id) });
      });

    [
      { id: "hybrid-rrf", label: "⚡ 实验室：Hybrid Search × RRF (2.14.4 Bad Case)" },
      { id: "mvcc", label: "⚡ 实验室：PostgreSQL MVCC 双事务快照沙箱" },
      { id: "asyncio-loop", label: "⚡ 实验室：FastAPI asyncio 事件循环阻塞模拟" },
      { id: "lru-cache", label: "⚡ 实验室：LC 146 LRU 双向链表演练台" },
    ].forEach((l) => {
      if (!t || l.label.toLowerCase().includes(t)) rows.push({ label: l.label, tag: "LAB", run: () => actions.openLab(l.id) });
    });

    appData.notes
      .filter((d) => !t || d.title.toLowerCase().includes(t))
      .slice(0, 6)
      .forEach((d) => {
        rows.push({ label: `◫ ${d.title}`, tag: d.badge, run: () => { state.activeDocPath = d.path; actions.switchView("library"); } });
      });

    currentRows = rows;
    activeIdx = 0;

    list.innerHTML = rows.length
      ? rows
          .map(
            (r, i) => `
          <button type="button" class="search-row ${i === 0 ? "active" : ""}" data-si="${i}">
            <span>${escapeHtml(r.label)}</span>
            <span class="mono" style="font-size:11px;color:var(--ink-muted);flex-shrink:0;">${escapeHtml(r.tag)}</span>
          </button>`
          )
          .join("")
      : `<div style="padding:24px;text-align:center;color:var(--ink-muted);">未找到匹配内容</div>`;

    list.querySelectorAll("[data-si]").forEach((btn) => {
      btn.addEventListener("mouseenter", () => setActive(Number(btn.dataset.si)));
      btn.addEventListener("click", () => { close(); rows[Number(btn.dataset.si)]?.run(); });
    });
  }

  input.addEventListener("input", () => paint(input.value));
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActive(activeIdx + 1);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActive(activeIdx - 1);
    } else if (e.key === "Enter" && currentRows[activeIdx]) {
      e.preventDefault();
      close();
      currentRows[activeIdx].run();
    }
  });
  modal.addEventListener("click", (e) => { if (e.target === modal) close(); });
  document.getElementById("btn-open-search").addEventListener("click", open);

  document.addEventListener("keydown", (e) => {
    const authModal = document.getElementById("auth-modal");
    if (authModal && !authModal.hidden) return;
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (modal.hidden) open(); else close();
    } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "j") {
      e.preventDefault();
      if (quickCaptureCtrl?.isOpen?.()) quickCaptureCtrl.close();
      else actions.openQuickCapture({ keepText: true });
    } else if (e.key === "Escape") {
      // Dismiss ONLY the topmost visible overlay in z-index priority order
      const lbEl = document.getElementById("lightbox-modal");
      const createEl = document.getElementById("create-modal");
      const importEl = document.getElementById("import-modal");
      const mobileEl = document.getElementById("mobile-nav-sheet");
      const navMoreEl = document.getElementById("nav-more-menu");
      if (lbEl && !lbEl.hidden) {
        lbEl.hidden = true;
        actions._lastFocus?.focus?.();
      } else if (!modal.hidden) {
        close();
      } else if (quickCaptureCtrl?.isOpen?.()) {
        quickCaptureCtrl.close();
      } else if (createEl && !createEl.hidden) {
        createEl.hidden = true;
      } else if (importEl && !importEl.hidden) {
        if (!importState.uploading) importEl.hidden = true;
      } else if (navMoreEl && !navMoreEl.hidden) {
        navMoreEl.hidden = true;
        document.getElementById("btn-nav-more")?.setAttribute("aria-expanded", "false");
      } else if (mobileEl && !mobileEl.hidden) {
        closeMobileMenu();
      } else if (acpDrawerCtrl?.isOpen?.()) {
        acpDrawerCtrl.close();
      }
    }
  });
}

/* ==================== Seamless PDF / Markdown Drag-and-Drop Importer ==================== */
let importState = { mode: "new", file: null, uploading: false };

function populateImportNodeSelect(query = "", preferredId = "") {
  const nodeSel = document.getElementById("import-target-node");
  if (!nodeSel || !appData) return;
  const q = String(query || "").trim().toLowerCase();
  const filtered = appData.nodes.filter((n) => !q || `${n.code} ${n.title} ${n.week} ${n.section}`.toLowerCase().includes(q));
  nodeSel.innerHTML = filtered.length
    ? filtered.map((n) => `<option value="${escapeHtml(n.id)}">${escapeHtml(n.code)} · ${escapeHtml(n.title)}</option>`).join("")
    : `<option value="">未找到匹配知识点</option>`;
  if (preferredId && filtered.some((n) => n.id === preferredId)) nodeSel.value = preferredId;
}

function setImportMode(mode) {
  importState.mode = mode === "attach" ? "attach" : "new";
  document.querySelectorAll("[data-import-mode]").forEach((btn) => {
    const isActive = btn.dataset.importMode === importState.mode;
    btn.classList.toggle("active", isActive);
    btn.setAttribute("aria-checked", isActive ? "true" : "false");
  });
  document.getElementById("import-chapter-field").hidden = importState.mode !== "new";
  document.getElementById("import-target-field").hidden = importState.mode !== "attach";
}

function resetImportPicker() {
  importState.file = null;
  const dz = document.getElementById("import-dropzone");
  const fileInput = document.getElementById("import-file-input");
  if (fileInput) fileInput.value = "";
  dz.classList.remove("has-file", "dragover");
  document.getElementById("dropzone-title").textContent = "把 PDF / Markdown 拖到这里，或点击选择文件";
  document.getElementById("dropzone-hint").textContent = "支持 .pdf / .md / .markdown / .txt · 最大 30 MB · 自动过滤小图标提取高清配图";
  document.getElementById("btn-submit-import").disabled = true;
  document.getElementById("import-status-bar").hidden = true;
}

function initImportModal() {
  const modal = document.getElementById("import-modal");
  const dz = document.getElementById("import-dropzone");
  const fileInput = document.getElementById("import-file-input");
  const filterInput = document.getElementById("import-node-filter");
  const submitBtn = document.getElementById("btn-submit-import");
  const statusBar = document.getElementById("import-status-bar");
  const statusText = document.getElementById("import-status-text");

  const closeImport = () => { if (!importState.uploading) modal.hidden = true; };
  document.getElementById("btn-open-import").addEventListener("click", () => actions.openImportModal());
  document.getElementById("btn-close-import").addEventListener("click", closeImport);
  document.getElementById("btn-cancel-import").addEventListener("click", closeImport);
  modal.addEventListener("click", (e) => { if (e.target === modal) closeImport(); });
  filterInput?.addEventListener("input", () => populateImportNodeSelect(filterInput.value));
  document.querySelectorAll("[data-import-mode]").forEach((btn) => {
    btn.addEventListener("click", () => setImportMode(btn.dataset.importMode));
  });

  function selectFile(file) {
    if (!file || importState.uploading) return;
    const ext = "." + (file.name.split(".").pop() || "").toLowerCase();
    if (![".pdf", ".md", ".markdown", ".txt"].includes(ext)) { toast("仅支持导入 .pdf / .md / .markdown / .txt 文件"); return; }
    if (file.size === 0) { toast("所选文件为空（0 字节），请选择有效笔记文件"); return; }
    if (file.size > 30 * 1024 * 1024) { toast("文件超出 30 MB 限制"); return; }
    importState.file = file;
    dz.classList.add("has-file");
    document.getElementById("dropzone-title").textContent = `✓ 已选择：${file.name}`;
    document.getElementById("dropzone-hint").textContent = `${ext.toUpperCase().slice(1)} 文件 · ${(file.size / 1024).toFixed(1)} KB · 点击下方按钮立即解析入库`;
    submitBtn.disabled = false;
  }

  dz.addEventListener("click", () => { if (!importState.uploading) fileInput.click(); });
  dz.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && !importState.uploading) { e.preventDefault(); fileInput.click(); } });
  fileInput.addEventListener("change", () => selectFile(fileInput.files?.[0]));
  ["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); if (!importState.uploading) dz.classList.add("dragover"); }));
  ["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); dz.classList.remove("dragover"); }));
  dz.addEventListener("drop", (e) => selectFile(e.dataTransfer?.files?.[0]));

  document.getElementById("import-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const file = importState.file;
    if (!file || importState.uploading) return;
    if (importState.mode === "attach" && !document.getElementById("import-target-node").value) { toast("请先选择一个目标知识点"); return; }

    importState.uploading = true;
    submitBtn.disabled = true;
    statusBar.hidden = false;
    statusText.textContent = `正在解析「${file.name}」并抽取正文与高清原理图...`;

    try {
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("文件读取失败"));
        reader.readAsDataURL(file);
      });
      const out = await apiPost("/api/import", {
        filename: file.name,
        contentBase64: dataUrl,
        chapterId: document.getElementById("import-chapter").value,
        targetNodeId: importState.mode === "attach" ? document.getElementById("import-target-node").value : "",
      });
      const syncRes = await fetch("/api/sync", { cache: "no-store" });
      if (syncRes.ok) appData = await syncRes.json();
      importState.uploading = false;
      modal.hidden = true;
      const figMsg = out.figureCount > 0 ? `，自动提取 ${out.figureCount} 张高清配图` : "";
      toast(`✓ 已成功导入「${file.name}」${figMsg}`);
      if (out.attachedTo) actions.openNote(out.attachedTo);
      else if (out.createdNode?.id) actions.openNote(out.createdNode.id);
      else renderCurrentView();
    } catch (err) {
      importState.uploading = false;
      statusBar.hidden = true;
      submitBtn.disabled = false;
      toast(`导入失败：${err.message || "未知错误"}`);
    }
  });
}

/* ==================== Boot (Zero-401 Auth Check, Modal Focus Traps & PWA SW) ==================== */
let pendingAuthPromise = null;
function setAuthLocked(locked) {
  document.body.classList.toggle("is-auth-locked", Boolean(locked));
  const nav = document.getElementById("topnav-wrap");
  const main = document.getElementById("main-stage");
  if (nav) nav.inert = Boolean(locked);
  if (main) main.inert = Boolean(locked);
}

async function ensureAuthenticated(forcePrompt = false) {
  if (pendingAuthPromise) return pendingAuthPromise;
  if (!forcePrompt) {
    try {
      const r = await fetch("/api/auth/status", { cache: "no-store" });
      if (r.ok) {
        const st = await r.json();
        if (st.capabilities) applyRuntimeCapabilities(st.capabilities);
        if (!st.authRequired || st.authenticated) {
          setAuthLocked(false);
          return true;
        }
      } else {
        return true;
      }
    } catch {
      return true;
    }
  }

  pendingAuthPromise = new Promise((resolve) => {
    const authModal = document.getElementById("auth-modal");
    const authForm = document.getElementById("auth-form");
    const pwdInput = document.getElementById("auth-password-input");
    const errEl = document.getElementById("auth-error-msg");
    if (!authModal || !authForm) { pendingAuthPromise = null; resolve(true); return; }
    bindModalFocusTrap(authModal);
    setAuthLocked(true);
    authModal.hidden = false;
    setTimeout(() => pwdInput?.focus(), 40);
    authForm.onsubmit = async (e) => {
      e.preventDefault();
      if (errEl) errEl.hidden = true;
      try {
        await apiPost("/api/auth/login", { password: pwdInput?.value || "" });
        if (pwdInput) pwdInput.value = "";
        authModal.hidden = true;
        setAuthLocked(false);
        pendingAuthPromise = null;
        resolve(true);
      } catch (err) {
        if (errEl) {
          errEl.textContent = err.message || "密码不正确";
          errEl.hidden = false;
        }
      }
    };
  });
  return pendingAuthPromise;
}

async function boot() {
  // Bind keyboard focus traps across all modal overlays
  ["auth-modal", "search-modal", "create-modal", "import-modal", "capture-modal", "lightbox-modal"].forEach((id) => {
    bindModalFocusTrap(document.getElementById(id));
  });

  // Register lightweight static-shell Service Worker for PWA offline speed
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  try {
    // Check auth status first to avoid spurious 401 console errors on /api/bootstrap
    await ensureAuthenticated(false);
    let res = await fetch("/api/bootstrap");
    if (res.status === 401) {
      await ensureAuthenticated(true);
      res = await fetch("/api/bootstrap");
    }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    appData = await res.json();
    if (appData.capabilities) applyRuntimeCapabilities(appData.capabilities);
  } catch (err) {
    setAuthLocked(false);
    const root = document.getElementById("view-root");
    if (root) {
      root.innerHTML = `<div class="container-wide"><div class="paper-panel" style="color:var(--rose);"><strong>无法连接学习服务</strong><p style="margin:8px 0 0;color:var(--ink-secondary);">请检查网络连接或确认服务已启动后刷新页面（${escapeHtml(err?.message || "网络不可达")}）。</p></div></div>`;
    }
    return;
  }

  document.getElementById("btn-brand-home").addEventListener("click", () => actions.switchView("home"));
  document.querySelectorAll("#topnav-tabs .nav-tab, #mobile-nav-links .nav-tab").forEach((btn) => {
    btn.addEventListener("click", () => actions.switchView(btn.dataset.view));
  });

  // Mobile Menu Toggle & Quick Actions (with backdrop click-outside dismiss)
  const mobileBtn = document.getElementById("btn-mobile-menu");
  const mobileSheet = document.getElementById("mobile-nav-sheet");
  const mobileBackdrop = document.getElementById("mobile-nav-backdrop");
  mobileBtn?.addEventListener("click", () => {
    const opening = mobileSheet.hidden;
    mobileSheet.hidden = !opening;
    if (mobileBackdrop) mobileBackdrop.hidden = !opening;
    mobileBtn.setAttribute("aria-expanded", opening ? "true" : "false");
  });
  mobileBackdrop?.addEventListener("click", closeMobileMenu);
  mobileSheet?.querySelectorAll("[data-mobile-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      closeMobileMenu();
      const act = btn.dataset.mobileAction;
      if (act === "capture") actions.openQuickCapture();
      else if (act === "import") actions.openImportModal();
      else if (act === "create") actions.openCreateModal();
      else if (act === "sync") actions.syncNow();
    });
  });

  // Zero-Friction Quick Capture (⌘J), Antigravity Sync & Optional AI Settings
  quickCaptureCtrl = initQuickCaptureModal({
    getAppData: () => appData,
    apiPost,
    toast,
    pasteImage: (dataUrl) => actions.pasteImage(dataUrl),
    onLogout: async () => {
      await ensureAuthenticated();
      window.location.reload();
    },
    onIngested: async (nodeId) => {
      const syncRes = await fetch("/api/sync", { cache: "no-store" });
      if (syncRes.ok) appData = await syncRes.json();
      if (nodeId && appData.nodes.some((n) => n.id === nodeId)) actions.openNote(nodeId);
      else renderCurrentView();
    },
  });
  document.getElementById("btn-open-capture")?.addEventListener("click", () => actions.openQuickCapture());

  // Official Local `agy acp` Slide-Over Drawer (localhost-only, non-blocking!)
  acpDrawerCtrl = initAcpDrawer({
    toast,
    openQuickCapture: (opts) => actions.openQuickCapture(opts),
  });
  const isLocalHost = ["localhost", "127.0.0.1", "::1", "[::1]"].includes(window.location.hostname);
  if (isLocalHost) {
    acpDrawerCtrl.refreshStatus().catch(() => {});
  }

  // Create Note Modal
  document.getElementById("btn-open-create").addEventListener("click", () => actions.openCreateModal());
  const closeCreate = () => { document.getElementById("create-modal").hidden = true; };
  document.getElementById("btn-close-create").addEventListener("click", closeCreate);
  document.getElementById("btn-cancel-create").addEventListener("click", closeCreate);
  document.getElementById("create-modal").addEventListener("click", (e) => { if (e.target.id === "create-modal") closeCreate(); });

  document.getElementById("create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("create-title").value.trim();
    if (!title) return;
    try {
      const out = await apiPost("/api/node/create", {
        chapterId: document.getElementById("create-chapter").value,
        svgDiagram: document.getElementById("create-diagram").value,
        status: document.getElementById("create-status").value,
        priority: document.getElementById("create-priority").value,
        title,
        intuition: document.getElementById("create-intuition").value,
        userNote: document.getElementById("create-note").value,
        codeSnippet: document.getElementById("create-code").value,
      });
      if (out.ok && out.node) {
        appData.nodes.push(out.node);
        closeCreate();
        e.target.reset();
        toast(`已存入新图解笔记「${out.node.title}」`);
        actions.openNote(out.node.id);
      }
    } catch (err) {
      toast(`保存新笔记失败：${err.message || "请重试"}`);
    }
  });

  // Lightbox (with focus restoration on close)
  const lb = document.getElementById("lightbox-modal");
  const closeLb = () => {
    lb.hidden = true;
    actions._lastFocus?.focus?.();
  };
  document.getElementById("btn-close-lightbox").addEventListener("click", closeLb);
  lb.addEventListener("click", (e) => { if (e.target === lb) closeLb(); });

  // Theme Toggle (V5 Obsidian Studio default, 1-click switch to Sunlit Paper)
  const MOON_SVG = `<svg class="ui-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z"/></svg>`;
  const SUN_SVG = `<svg class="ui-ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32l1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41m11.32-11.32l1.41-1.41"/></svg>`;
  const themeIcon = document.getElementById("theme-icon");
  const themeLabel = document.getElementById("theme-label");
  const applyThemeUi = (t) => {
    document.documentElement.dataset.theme = t;
    if (themeIcon) themeIcon.innerHTML = t === "paper" ? MOON_SVG : SUN_SVG;
    if (themeLabel) themeLabel.textContent = t === "paper" ? "暗夜" : "暖纸";
  };
  const saved = localStorage.getItem("handbook-theme");
  applyThemeUi(saved === "paper" || saved === "night" ? saved : "night");
  document.getElementById("btn-toggle-theme").addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "paper" ? "night" : "paper";
    applyThemeUi(next);
    localStorage.setItem("handbook-theme", next);
    toast(next === "paper" ? "已切换至日光暖纸精读模式" : "已切换至星云暗夜旗舰模式");
  });

  document.getElementById("btn-sync-now").addEventListener("click", () => actions.syncNow());

  // Compact topnav "+" dropdown menu (keeps topbar calm & uncluttered)
  const navMoreBtn = document.getElementById("btn-nav-more");
  const navMoreMenu = document.getElementById("nav-more-menu");
  const closeNavMore = () => {
    if (navMoreMenu) navMoreMenu.hidden = true;
    navMoreBtn?.setAttribute("aria-expanded", "false");
  };
  navMoreBtn?.addEventListener("click", (e) => {
    e.stopPropagation();
    const opening = navMoreMenu?.hidden;
    if (navMoreMenu) navMoreMenu.hidden = !opening;
    navMoreBtn.setAttribute("aria-expanded", opening ? "true" : "false");
  });
  navMoreMenu?.addEventListener("click", () => closeNavMore());
  document.addEventListener("click", (e) => {
    if (navMoreMenu && !navMoreMenu.hidden && !e.target?.closest?.("#nav-more-wrap")) {
      closeNavMore();
    }
  });

  initImportModal();
  initSearch();

  // Apply initial URL Hash Route so F5 refresh restores exact note/chapter/view!
  applyHashRoute(window.location.hash);
  renderCurrentView({ replaceHash: true });

  // Browser Back / Forward route listener (race-free)
  const onExternalRouteChange = () => {
    if (window.location.hash === lastSyncedHash) return;
    const valid = applyHashRoute(window.location.hash);
    if (!valid) {
      renderCurrentView({ replaceHash: true });
    } else {
      lastSyncedHash = window.location.hash;
      renderCurrentView({ skipHash: true });
    }
  };
  window.addEventListener("hashchange", onExternalRouteChange);
  window.addEventListener("popstate", onExternalRouteChange);
  window.addEventListener("resize", () => requestAnimationFrame(positionNavSlidingPill), { passive: true });

  // Subtle rAF-throttled luminous cursor sheen on .glow-card elements
  if (!window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches) {
    let glowRaf = 0;
    document.addEventListener(
      "pointermove",
      (e) => {
        const card = e.target?.closest?.(".glow-card");
        if (!card || glowRaf) return;
        const { clientX, clientY } = e;
        glowRaf = requestAnimationFrame(() => {
          glowRaf = 0;
          const r = card.getBoundingClientRect();
          card.style.setProperty("--mx", `${(clientX - r.left).toFixed(1)}px`);
          card.style.setProperty("--my", `${(clientY - r.top).toFixed(1)}px`);
        });
      },
      { passive: true }
    );
  }
}

boot();
