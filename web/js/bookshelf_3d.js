/**
 * IssueLens 研习手账 V6 — Stripe Press-Inspired 3D Physical Hardcover Bookshelf
 *
 * - 4 Real 6-Face Physical 3D Hardcover Volumes (Front Jacket, Ribbed Paper Pages,
 *   Embossed Spine, Top/Bottom Edges, Back Cover & Ground Shadow)
 * - Smooth 60fps Spring-Damped Hover/Selection + Continuous 360° Drag Inspection
 * - Live Pointer-Tracked Specular Metallic Foil Sheen + Dual-Theme WCAG AA+ Foil Contrast
 * - Clean Delegated Placard Ownership · Zero SaaS Clutter · prefers-reduced-motion Compliant
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const VOLUME_THEMES = [
  {
    vol: "VOL. 01",
    edition: "CORE ENGINE",
    spineTag: "W01—W03",
    clothBg: "linear-gradient(155deg, #0d2b26 0%, #091e1b 55%, #061412 100%)",
    spineBg: "linear-gradient(90deg, #071714 0%, #123831 38%, #0a221d 100%)",
    foil: "#5eead4",
    paperFoil: "#0f766e",
    foilSoft: "rgba(94, 234, 212, 0.24)",
    aura: "rgba(20, 184, 166, 0.22)",
    paperAura: "rgba(15, 118, 110, 0.13)",
    metric: "0.408 ms · RRF 0.0595",
    quote: "从 FastAPI、B+Tree 覆盖索引到 pgvector 混合检索的工程底座",
    featuredNoteId: "kp-3.4.1",
    featuredNoteLabel: "3.4.1 MVCC 快照精读",
    foilCover: "./assets/cover-vol1-foil.jpg",
  },
  {
    vol: "VOL. 02",
    edition: "DISTRIBUTED & AI",
    spineTag: "W04—W06",
    clothBg: "linear-gradient(155deg, #102042 0%, #0b1630 55%, #070e20 100%)",
    spineBg: "linear-gradient(90deg, #070e20 0%, #173063 38%, #0c1936 100%)",
    foil: "#93c5fd",
    paperFoil: "#1d4ed8",
    foilSoft: "rgba(147, 197, 253, 0.24)",
    aura: "rgba(59, 130, 246, 0.24)",
    paperAura: "rgba(37, 99, 235, 0.12)",
    metric: "4-Step FSM · 0 幻觉门禁",
    quote: "Redis Lua 原子锁、ARQ 异步状态机、FastMCP 只读沙箱与引用强校验",
    featuredNoteId: "kp-5.2.3",
    featuredNoteLabel: "5.2.3 受控 Agent 硬预算",
    foilCover: "./assets/cover-vol2-foil.jpg",
  },
  {
    vol: "VOL. 03",
    edition: "EVAL & PRODUCTION",
    spineTag: "W07—W10",
    clothBg: "linear-gradient(155deg, #33210b 0%, #241607 55%, #160d04 100%)",
    spineBg: "linear-gradient(90deg, #160d04 0%, #4d3110 38%, #291a08 100%)",
    foil: "#fcd34d",
    paperFoil: "#b45309",
    foilSoft: "rgba(252, 211, 77, 0.26)",
    aura: "rgba(245, 158, 11, 0.20)",
    paperAura: "rgba(180, 100, 14, 0.12)",
    metric: "V0→V3 消融 · 2C2G 部署",
    quote: "防时间穿越评测、四版本消融实验、pytest 回归与公网 Caddy 生产上线",
    featuredNoteId: "kp-7.1.1",
    featuredNoteLabel: "7.1.1 防数据泄露评测集",
    foilCover: "./assets/cover-vol3-foil.jpg",
  },
  {
    vol: "VOL. 04",
    edition: "INTERVIEW & ALGO",
    spineTag: "W11—终章",
    clothBg: "linear-gradient(155deg, #27153d 0%, #1b0e2b 55%, #11081c 100%)",
    spineBg: "linear-gradient(90deg, #11081c 0%, #3b205c 38%, #211136 100%)",
    foil: "#d8b4fe",
    paperFoil: "#6d28d9",
    foilSoft: "rgba(216, 180, 254, 0.26)",
    aura: "rgba(168, 85, 247, 0.22)",
    paperAura: "rgba(124, 58, 237, 0.12)",
    metric: "Hot 100 · 8 道高压压测",
    quote: "简历量化重写、3 分钟连环追问反杀、手撕 LRU 与 48h 盲敲过关",
    featuredNoteId: "kp-2.4.3",
    featuredNoteLabel: "LC 146 双向链表 LRU",
    foilCover: "./assets/cover-vol4-foil.jpg",
  },
];

function cleanShortChap(raw) {
  const clean = String(raw || "")
    .replace(/^第\s*\d+\s*章\s*/, "")
    .replace(/^终章\s*/, "")
    .trim();
  if (/^Redis/i.test(clean)) return "Redis 与异步任务";
  const first = clean.split(/[、，与和及&/]/)[0].trim();
  return first.length > 10 ? first.slice(0, 10) : first;
}

function pickVolumeNextNode(pNodes, fallbackId, fallbackLabel) {
  const unmastered = (pNodes || []).filter((n) => n.status !== "mastered");
  const regular = unmastered.filter((n) => !n.isMarketGap);
  const pick = regular.find((n) => n.status === "partial") || regular[0] || unmastered[0];
  if (pick) {
    const shortT = String(pick.title || "").replace(/（.*?）/g, "").slice(0, 18);
    return { id: pick.id, label: `继续攻克 ${pick.code} ${shortT}` };
  }
  return { id: fallbackId, label: `重温精讲：${fallbackLabel}` };
}

export function renderBookshelfHeroHtml({ parts, chapters, nodes, progress, totalRealFigs, pdfCount }) {
  const volumes = (parts || []).slice(0, 4).map((part, idx) => {
    const theme = VOLUME_THEMES[idx] || VOLUME_THEMES[0];
    const pChaps = (chapters || []).filter((c) => c.partId === part.id);
    const pNodes = (nodes || []).filter((n) => n.partId === part.id);
    const mastered = pNodes.filter((n) => n.status === "mastered").length;
    const pct = Math.round((mastered / Math.max(1, pNodes.length)) * 100);
    const dynNext = pickVolumeNextNode(pNodes, theme.featuredNoteId, theme.featuredNoteLabel);
    return {
      idx,
      part,
      theme,
      chapters: pChaps,
      firstChapId: pChaps[0]?.id || "chap-1",
      nextNoteId: dynNext.id,
      nextNoteLabel: dynNext.label,
      mastered,
      total: pNodes.length,
      pct,
    };
  });

  const active = volumes[0];
  const totalMastered = (nodes || []).filter((n) => n.status === "mastered").length;

  return `
    <!-- ==================== V6 SCREEN 1: STRIPE PRESS 3D PHYSICAL HARDCOVER BOOKSHELF ==================== -->
    <section
      class="press-hero-stage"
      id="press-hero-stage"
      style="--stage-aura:${active?.theme.aura || "rgba(20, 184, 166, 0.22)"};--stage-paper-aura:${active?.theme.paperAura || "rgba(15, 118, 110, 0.13)"};--stage-foil:${active?.theme.foil || "#5eead4"};--stage-paper-foil:${active?.theme.paperFoil || "#0f766e"};"
      aria-label="IssueLens 3D 精装工程书阁"
    >
      <!-- Subtle Museum Film Grain + Breathing Overhead Gallery Spotlight -->
      <div class="press-ambient" aria-hidden="true">
        <div class="press-spot-halo" id="press-spot-halo"></div>
        <div class="press-floor-glow"></div>
        <div class="press-grain"></div>
      </div>

      <div class="press-hero-inner">
        <!-- Minimalist Museum Header (Extreme Restraint — Zero SaaS Box Noise) -->
        <header class="press-masthead">
          <div class="press-kicker mono">
            <span class="press-kicker-dot" aria-hidden="true"></span>[ ISSUELENS EDITION · ${escapeHtml(progress.currentWeek)} ]
          </div>
          <h1 class="press-title">
            后端与 AI Agent 的<span class="press-title-em">实体工程书阁</span>
          </h1>
          <p class="press-subtitle">
            全书四卷 · ${nodes.length} 篇深挖精讲 · ${totalRealFigs} 张高清图 · ${pdfCount} 份教材 PDF — 切换或拖拽 360° 旋转精装卷册，点按即读。
          </p>
        </header>

        <!-- THE CENTERPIECE: 4 REAL 6-FACE PHYSICAL 3D HARDCOVER VOLUMES -->
        <div class="bookshelf-arena" id="bookshelf-arena" role="tablist" aria-label="选择精装工程书卷册">
          <div class="bookshelf-lineup" id="bookshelf-lineup">
            ${volumes
              .map((v) => {
                const isAct = v.idx === 0;
                return `
              <div
                class="book3d-slot ${isAct ? "is-active" : ""}"
                data-book-idx="${v.idx}"
                role="tab"
                tabindex="${isAct ? "0" : "-1"}"
                aria-selected="${isAct ? "true" : "false"}"
                aria-label="${escapeHtml(`${v.theme.vol} ${v.part.shortTitle}，已完成 ${v.mastered} / ${v.total} 节，点击选中或翻开`)}"
              >
                <div class="book3d-body" data-book-body="${v.idx}">
                  <!-- 1. FRONT HARDCOVER JACKET -->
                  <div class="book3d-face book3d-front" style="--cloth:${v.theme.clothBg};--foil:${v.theme.foil};--foil-soft:${v.theme.foilSoft};">
                    <div class="book3d-cloth-grain" aria-hidden="true"></div>
                    <div class="book3d-foil-sheen" aria-hidden="true"></div>
                    <div class="book3d-hinge-crease" aria-hidden="true"></div>

                    <div class="book3d-front-inner">
                      <div class="b3-top mono">
                        <span>${escapeHtml(v.theme.vol)}</span>
                        <span>${escapeHtml(v.theme.spineTag)}</span>
                      </div>

                      <div class="b3-plate">
                        ${
                          v.theme.foilCover || v.part.cover
                            ? `<img src="${escapeHtml(v.theme.foilCover || v.part.cover)}" alt="" loading="eager" draggable="false" />`
                            : ""
                        }
                        <div class="b3-plate-tint"></div>
                      </div>

                      <div class="b3-title-block">
                        <span class="b3-edition mono">${escapeHtml(v.theme.edition)}</span>
                        <h2 class="b3-title">${escapeHtml(v.part.shortTitle)}</h2>
                      </div>

                      <div class="b3-foot">
                        <div class="b3-progress-track">
                          <div class="b3-progress-fill" style="width:${v.pct}%;"></div>
                        </div>
                        <div class="b3-foot-meta mono">
                          <span>${v.mastered}/${v.total} 节</span>
                          <span class="b3-tap-cue">点按翻开 →</span>
                          <span class="b3-pct-val">${v.pct}%</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- 2. LEFT 3D SPINE -->
                  <div class="book3d-face book3d-spine" style="--spine:${v.theme.spineBg};--foil:${v.theme.foil};">
                    <span class="b3-spine-band top"></span>
                    <span class="b3-spine-vol mono">0${v.idx + 1}</span>
                    <span class="b3-spine-title">${escapeHtml(v.part.shortTitle)}</span>
                    <span class="b3-spine-tag mono">${escapeHtml(v.theme.spineTag)}</span>
                    <span class="b3-spine-band bot"></span>
                  </div>

                  <!-- 3. RIGHT RIBBED CREAM PAPER PAGES BLOCK -->
                  <div class="book3d-face book3d-pages-right" aria-hidden="true"></div>

                  <!-- 4. TOP & BOTTOM PAPER EDGES -->
                  <div class="book3d-face book3d-pages-top" aria-hidden="true"></div>
                  <div class="book3d-face book3d-pages-bottom" aria-hidden="true"></div>

                  <!-- 5. BACK HARDCOVER -->
                  <div class="book3d-face book3d-back" style="--cloth:${v.theme.clothBg};--foil:${v.theme.foil};">
                    <div class="b3-back-inner">
                      <span class="mono" style="font-size:10px;letter-spacing:0.12em;color:var(--foil);">${escapeHtml(v.theme.vol)} · ISSUELENS</span>
                      <p class="b3-back-quote">${escapeHtml(v.theme.quote)}</p>
                      <span class="b3-back-metric mono">${escapeHtml(v.theme.metric)}</span>
                    </div>
                  </div>
                </div>

                <!-- Ground Contact Shadow -->
                <div class="book3d-shadow" aria-hidden="true"></div>
              </div>`;
              })
              .join("")}
          </div>

          <div class="bookshelf-plinth" aria-hidden="true"></div>
          <div class="bookshelf-hint mono" aria-hidden="true">
            <span>← / → 切换卷册</span>
            <span>·</span>
            <span>左右拖拽当前书本可 360° 自由旋转观赏书脊与封底</span>
            <span>·</span>
            <span>点击翻开</span>
          </div>
        </div>

        <!-- QUIET MUSEUM PLACARD (Single-Owner Event Delegation, Zero Double-Fire) -->
        ${
          active
            ? `
          <div class="press-placard" id="press-placard" aria-live="polite">
            <div class="pp-left">
              <div class="pp-meta mono" id="pp-meta">
                <span class="pp-vol-tag">${escapeHtml(active.theme.vol)} / 04</span>
                <span>·</span>
                <span>${escapeHtml(active.theme.metric)}</span>
                <span>·</span>
                <span>全书总掌握 ${totalMastered}/${nodes.length}</span>
              </div>
              <h2 class="pp-title" id="pp-title">${escapeHtml(active.part.shortTitle)}</h2>
              <p class="pp-desc" id="pp-desc">${escapeHtml(active.theme.quote)}</p>
              <div class="pp-chaps" id="pp-chaps">
                ${active.chapters
                  .map(
                    (c) =>
                      `<button type="button" class="pp-chap-link mono" data-book-chap="${escapeHtml(c.id)}">[ ${escapeHtml(c.week)} ${escapeHtml(cleanShortChap(c.title))} ]</button>`
                  )
                  .join("")}
              </div>
            </div>

            <div class="pp-actions">
              <button type="button" class="press-btn-primary" id="pp-open-vol" data-book-chap="${escapeHtml(active.firstChapId)}">
                <span>翻开 ${escapeHtml(active.theme.vol)} 章节地图</span>
                <span class="pp-arrow">→</span>
              </button>
              <button type="button" class="press-btn-ghost" id="pp-open-featured" data-book-note="${escapeHtml(active.nextNoteId)}">
                <span>${escapeHtml(active.nextNoteLabel)}</span>
              </button>
              <button type="button" class="press-btn-scroll mono" id="pp-scroll-sim">
                <span>↓ 进入第二屏：Samwho 活体流量引擎</span>
              </button>
            </div>
          </div>`
            : ""
        }
      </div>
    </section>
  `;
}

let bookshelfCleanup = [];

export function cleanupBookshelf3D() {
  for (const fn of bookshelfCleanup) {
    try {
      fn();
    } catch {
      // ignore teardown errors
    }
  }
  bookshelfCleanup = [];
}

export function mountBookshelf3D(root, { parts, chapters, nodes, onOpenChapter, onOpenNote } = {}) {
  cleanupBookshelf3D();
  if (!root) return;

  const stage = root.querySelector("#press-hero-stage");
  const slots = Array.from(root.querySelectorAll(".book3d-slot"));
  if (!stage || !slots.length) return;

  const reducedMotion = Boolean(window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches);
  const totalMastered = (nodes || []).filter((n) => n.status === "mastered").length;

  const isCompact = () => window.innerWidth <= 960;
  const activeLift = () => (isCompact() ? { tz: 14, ty: -4 } : { tz: 56, ty: -12 });

  const volumes = (parts || []).slice(0, 4).map((part, idx) => {
    const theme = VOLUME_THEMES[idx] || VOLUME_THEMES[0];
    const pChaps = (chapters || []).filter((c) => c.partId === part.id);
    const pNodes = (nodes || []).filter((n) => n.partId === part.id);
    const dynNext = pickVolumeNextNode(pNodes, theme.featuredNoteId, theme.featuredNoteLabel);
    return {
      idx,
      part,
      theme,
      chapters: pChaps,
      firstChapId: pChaps[0]?.id || "chap-1",
      nextNoteId: dynNext.id,
      nextNoteLabel: dynNext.label,
    };
  });

  let activeIdx = 0;
  const initLift = activeLift();

  // Per-book spring physics state
  const physics = slots.map((_, i) => ({
    rx: i === 0 ? 2 : 0,
    ry: i === 0 ? -8 : -30,
    tz: i === 0 ? initLift.tz : 0,
    ty: i === 0 ? initLift.ty : 0,
    targetRx: i === 0 ? 2 : 0,
    targetRy: i === 0 ? -8 : -30,
    targetTz: i === 0 ? initLift.tz : 0,
    targetTy: i === 0 ? initLift.ty : 0,
    dragSpin: 0,
  }));

  let rafId = 0;
  let dragging = false;
  let dragMoved = false;
  let justSelectedOnDown = false;
  let dragStartX = 0;
  let dragBaseSpin = 0;

  const ppMeta = root.querySelector("#pp-meta");
  const ppTitle = root.querySelector("#pp-title");
  const ppDesc = root.querySelector("#pp-desc");
  const ppChaps = root.querySelector("#pp-chaps");
  const ppOpenVol = root.querySelector("#pp-open-vol");
  const ppOpenFeatured = root.querySelector("#pp-open-featured");
  const ppScrollSim = root.querySelector("#pp-scroll-sim");

  function updateTargets() {
    const lift = activeLift();
    physics.forEach((p, i) => {
      if (i === activeIdx) {
        p.targetTz = lift.tz;
        p.targetTy = lift.ty;
        if (!dragging) {
          p.targetRy = -8 + p.dragSpin;
          p.targetRx = 2;
        }
      } else {
        p.dragSpin = 0;
        p.targetTz = 0;
        p.targetTy = 0;
        p.targetRx = 0;
        p.targetRy = i < activeIdx ? -32 : -26;
      }
    });
    startLoop();
  }

  function renderInstant() {
    slots.forEach((slot, i) => {
      const body = slot.querySelector(".book3d-body");
      if (!body) return;
      const p = physics[i];
      if (reducedMotion) {
        p.rx = p.targetRx;
        p.ry = p.targetRy;
        p.tz = p.targetTz;
        p.ty = p.targetTy;
      }
      body.style.transform = `translate3d(0, ${p.ty.toFixed(2)}px, ${p.tz.toFixed(2)}px) rotateX(${p.rx.toFixed(2)}deg) rotateY(${p.ry.toFixed(2)}deg)`;
    });
  }

  function step() {
    rafId = 0;
    let moving = false;
    const lerp = 0.14;
    for (let i = 0; i < physics.length; i += 1) {
      const p = physics[i];
      p.rx += (p.targetRx - p.rx) * lerp;
      p.ry += (p.targetRy - p.ry) * lerp;
      p.tz += (p.targetTz - p.tz) * lerp;
      p.ty += (p.targetTy - p.ty) * lerp;
      if (
        Math.abs(p.targetRx - p.rx) > 0.05 ||
        Math.abs(p.targetRy - p.ry) > 0.05 ||
        Math.abs(p.targetTz - p.tz) > 0.08 ||
        Math.abs(p.targetTy - p.ty) > 0.08
      ) {
        moving = true;
      }
    }
    renderInstant();
    if (moving && !reducedMotion) {
      rafId = requestAnimationFrame(step);
    }
  }

  function startLoop() {
    if (reducedMotion) {
      renderInstant();
      return;
    }
    if (!rafId) rafId = requestAnimationFrame(step);
  }

  function selectBook(idx) {
    const next = Math.max(0, Math.min(volumes.length - 1, idx));
    if (next === activeIdx && slots[next]?.classList.contains("is-active")) return;
    activeIdx = next;
    const vol = volumes[activeIdx];
    if (!vol) return;

    stage.style.setProperty("--stage-aura", vol.theme.aura);
    stage.style.setProperty("--stage-paper-aura", vol.theme.paperAura);
    stage.style.setProperty("--stage-foil", vol.theme.foil);
    stage.style.setProperty("--stage-paper-foil", vol.theme.paperFoil);

    slots.forEach((s, i) => {
      const act = i === activeIdx;
      s.classList.toggle("is-active", act);
      s.setAttribute("aria-selected", act ? "true" : "false");
      s.setAttribute("tabindex", act ? "0" : "-1");
    });

    if (ppMeta) {
      ppMeta.innerHTML = `
        <span class="pp-vol-tag">${escapeHtml(vol.theme.vol)} / 04</span>
        <span>·</span>
        <span>${escapeHtml(vol.theme.metric)}</span>
        <span>·</span>
        <span>全书总掌握 ${totalMastered}/${(nodes || []).length}</span>`;
    }
    if (ppTitle) ppTitle.textContent = vol.part.shortTitle;
    if (ppDesc) ppDesc.textContent = vol.theme.quote;
    if (ppChaps) {
      ppChaps.innerHTML = vol.chapters
        .map(
          (c) =>
            `<button type="button" class="pp-chap-link mono" data-book-chap="${escapeHtml(c.id)}">[ ${escapeHtml(c.week)} ${escapeHtml(cleanShortChap(c.title))} ]</button>`
        )
        .join("");
    }
    if (ppOpenVol) {
      ppOpenVol.dataset.bookChap = vol.firstChapId;
      ppOpenVol.innerHTML = `<span>翻开 ${escapeHtml(vol.theme.vol)} 章节地图</span><span class="pp-arrow">→</span>`;
    }
    if (ppOpenFeatured) {
      ppOpenFeatured.dataset.bookNote = vol.nextNoteId;
      ppOpenFeatured.innerHTML = `<span>${escapeHtml(vol.nextNoteLabel)}</span>`;
    }

    updateTargets();
  }

  slots.forEach((slot, idx) => {
    const front = slot.querySelector(".book3d-front");

    const onEnter = () => {
      if (!dragging) selectBook(idx);
    };

    const onPointerDown = (e) => {
      if (e.button !== 0) return;
      justSelectedOnDown = false;
      if (idx !== activeIdx) {
        justSelectedOnDown = true;
        selectBook(idx);
        return;
      }
      dragging = true;
      dragMoved = false;
      dragStartX = e.clientX;
      dragBaseSpin = physics[idx].dragSpin;
      slot.setPointerCapture?.(e.pointerId);
    };

    const onPointerMove = (e) => {
      const r = slot.getBoundingClientRect();
      if (front && r.width > 0 && r.height > 0) {
        const px = Math.max(0, Math.min(100, ((e.clientX - r.left) / r.width) * 100));
        const py = Math.max(0, Math.min(100, ((e.clientY - r.top) / r.height) * 100));
        front.style.setProperty("--sx", `${px.toFixed(1)}%`);
        front.style.setProperty("--sy", `${py.toFixed(1)}%`);
      }
      if (dragging && idx === activeIdx) {
        const dx = e.clientX - dragStartX;
        if (Math.abs(dx) > 6) dragMoved = true;
        // Continuous unconstrained 360° drag rotation!
        const spin = dragBaseSpin + dx * 0.72;
        physics[idx].dragSpin = spin;
        physics[idx].targetRy = -8 + spin;
        startLoop();
      } else if (idx === activeIdx && !reducedMotion && e.pointerType !== "touch") {
        const nx = (e.clientX - r.left) / Math.max(1, r.width) - 0.5;
        const ny = (e.clientY - r.top) / Math.max(1, r.height) - 0.5;
        physics[idx].targetRy = -8 + physics[idx].dragSpin + nx * 16;
        physics[idx].targetRx = 2 - ny * 10;
        startLoop();
      }
    };

    const onPointerUp = (e) => {
      if (dragging) {
        dragging = false;
        slot.releasePointerCapture?.(e.pointerId);
        // Normalize nearest full turn; snap gently if within ±26° of front-facing
        const mod = ((physics[idx].dragSpin % 360) + 540) % 360 - 180;
        if (Math.abs(mod) < 26) {
          physics[idx].dragSpin -= mod;
          physics[idx].targetRy = -8 + physics[idx].dragSpin;
          startLoop();
        }
      }
    };

    const onPointerLeave = () => {
      if (!dragging && idx === activeIdx) {
        physics[idx].targetRx = 2;
        physics[idx].targetRy = -8 + physics[idx].dragSpin;
        startLoop();
      }
    };

    const onClick = () => {
      if (dragMoved || justSelectedOnDown) {
        dragMoved = false;
        justSelectedOnDown = false;
        return;
      }
      if (idx !== activeIdx) {
        selectBook(idx);
      } else {
        onOpenChapter?.(volumes[idx]?.firstChapId);
      }
    };

    const onKeyDown = (e) => {
      if (e.key === "ArrowRight") {
        e.preventDefault();
        const next = (idx + 1) % slots.length;
        selectBook(next);
        slots[next]?.focus();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        const prev = (idx - 1 + slots.length) % slots.length;
        selectBook(prev);
        slots[prev]?.focus();
      } else if (e.key === "Home") {
        e.preventDefault();
        selectBook(0);
        slots[0]?.focus();
      } else if (e.key === "End") {
        e.preventDefault();
        selectBook(slots.length - 1);
        slots[slots.length - 1]?.focus();
      } else if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        onOpenChapter?.(volumes[idx]?.firstChapId);
      }
    };

    slot.addEventListener("mouseenter", onEnter);
    slot.addEventListener("pointerdown", onPointerDown);
    slot.addEventListener("pointermove", onPointerMove, { passive: true });
    slot.addEventListener("pointerup", onPointerUp);
    slot.addEventListener("pointercancel", onPointerUp);
    slot.addEventListener("pointerleave", onPointerLeave);
    slot.addEventListener("click", onClick);
    slot.addEventListener("keydown", onKeyDown);

    bookshelfCleanup.push(() => {
      slot.removeEventListener("mouseenter", onEnter);
      slot.removeEventListener("pointerdown", onPointerDown);
      slot.removeEventListener("pointermove", onPointerMove);
      slot.removeEventListener("pointerup", onPointerUp);
      slot.removeEventListener("pointercancel", onPointerUp);
      slot.removeEventListener("pointerleave", onPointerLeave);
      slot.removeEventListener("click", onClick);
      slot.removeEventListener("keydown", onKeyDown);
    });
  });

  // Single-Owner Delegated Placard Handlers (registered cleanly for teardown!)
  const onChapsClick = (e) => {
    const btn = e.target?.closest?.("[data-book-chap]");
    if (btn?.dataset.bookChap) onOpenChapter?.(btn.dataset.bookChap);
  };
  const onOpenVolClick = () => {
    const cid = ppOpenVol?.dataset.bookChap || volumes[activeIdx]?.firstChapId;
    if (cid) onOpenChapter?.(cid);
  };
  const onOpenFeatClick = () => {
    const nid = ppOpenFeatured?.dataset.bookNote || volumes[activeIdx]?.theme.featuredNoteId;
    if (nid) onOpenNote?.(nid);
  };
  const onScrollSimClick = () => {
    const sim = root.querySelector("#samwho-sim-section");
    if (sim) sim.scrollIntoView({ behavior: reducedMotion ? "auto" : "smooth", block: "start" });
  };
  const onResize = () => updateTargets();

  ppChaps?.addEventListener("click", onChapsClick);
  ppOpenVol?.addEventListener("click", onOpenVolClick);
  ppOpenFeatured?.addEventListener("click", onOpenFeatClick);
  ppScrollSim?.addEventListener("click", onScrollSimClick);
  window.addEventListener("resize", onResize, { passive: true });

  renderInstant();

  bookshelfCleanup.push(() => {
    if (rafId) cancelAnimationFrame(rafId);
    ppChaps?.removeEventListener("click", onChapsClick);
    ppOpenVol?.removeEventListener("click", onOpenVolClick);
    ppOpenFeatured?.removeEventListener("click", onOpenFeatClick);
    ppScrollSim?.removeEventListener("click", onScrollSimClick);
    window.removeEventListener("resize", onResize);
  });
}
