/**
 * IssueLens 研习手账 V3 — Milestone 4: 「3 分钟模拟面试官」抽考 Studio
 * - Scope Selector: 已学章节强化 / 薄弱复测专项 / 全 12 周随机高压 / 当前章节定向
 * - 180s Circular SVG Countdown Timer (cleanly torn down via cleanupMockInterview())
 * - 3 Chained Interview Questions (Tier 1 -> Tier 2 -> Tier 3 from interviewTree) + 1 Blind Code-Review Drill
 * - Self-Rating (fluent / stumbled / failed) -> POST /api/mock/save -> persistent weak-node radar
 * - Interactive Weak-Node Radar with 1-click "进入分屏精读" & POST /api/weak/remove ("标记攻克")
 */

import { highlightCode } from "./highlighter.js";
import { buildAntigravityMockGradePrompt } from "./quick_capture.js";

let activeTimerId = null;
let mountEpoch = 0;

export function cleanupMockInterview() {
  mountEpoch += 1;
  if (activeTimerId) {
    clearInterval(activeTimerId);
    activeTimerId = null;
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

function scopeLabel(scope) {
  if (scope === "mastered") return "已学章节强化";
  if (scope === "weak") return "薄弱复测专项";
  if (scope === "all") return "全 12 周随机高压";
  const raw = String(scope || "");
  if (raw.startsWith("chapter:")) {
    const wk = raw.slice("chapter:".length).trim();
    return wk ? `${wk} 章节定向压测` : "当前章节专项";
  }
  return raw || "综合抽考";
}

function buildQuestionDeck(appData, scope, focusChapterId = null) {
  const allNodes = appData.nodes || [];
  const weakSet = new Set(appData.weakNodeIds || []);
  const masteredPool = allNodes.filter((n) => n.status === "mastered" || n.status === "partial" || ["W01", "W02", "W03"].includes(n.week));

  let pool = [];
  if (scope === "weak") {
    pool = allNodes.filter((n) => weakSet.has(n.id));
  } else if (scope === "chapter" && focusChapterId) {
    pool = allNodes.filter((n) => n.chapterId === focusChapterId);
  } else if (scope === "mastered") {
    pool = masteredPool;
  } else {
    pool = [...allNodes];
  }

  if (pool.length === 0) pool = masteredPool.length ? [...masteredPool] : [...allNodes];

  // Prefer nodes with full 3-tier interviewTree & real buggyCode for Q4 Blind Code Review
  // When weak pool has < 4 nodes, pad preferentially from masteredPool before allNodes
  const treePool = shuffle(pool.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0));
  const masteredTreePad = scope === "weak" ? shuffle(masteredPool.filter((n) => !weakSet.has(n.id) && Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0)) : [];
  const drillPool = shuffle(pool.filter((n) => Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim())));
  const diffFallbackPool = shuffle(pool.filter((n) => Boolean(n.rich?.codeDiff?.badCode && String(n.rich.codeDiff.badCode).trim())));
  const masteredDrillPad = scope === "weak" ? shuffle(masteredPool.filter((n) => !weakSet.has(n.id) && Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim()))) : [];
  const fallbackTreePool = shuffle(allNodes.filter((n) => Array.isArray(n.rich?.interviewTree) && n.rich.interviewTree.length > 0));
  const fallbackDrillPool = shuffle(allNodes.filter((n) => Boolean(n.rich?.blindDrill?.buggyCode && String(n.rich.blindDrill.buggyCode).trim())));

  const deck = [];
  const usedNodeIds = new Set();

  // 3 Chained Interview Questions (Tier 0 -> Tier 1 -> Tier 2 across distinct nodes when available)
  const tierNames = ["一面 · 基础原理", "二面 · 底层深挖", "三面 · 线上事故与设计"];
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

  // 1 Blind Code-Review Drill (GUARANTEED real syntax-highlighted buggyCode & distinct node!)
  const candidateDrills = [...drillPool, ...diffFallbackPool, ...masteredDrillPad, ...fallbackDrillPool];
  const drillNode = candidateDrills.find((n) => !usedNodeIds.has(n.id)) || candidateDrills[0];
  if (drillNode) {
    const bd = drillNode.rich?.blindDrill;
    const cd = drillNode.rich?.codeDiff;
    const useBlind = Boolean(bd?.buggyCode && String(bd.buggyCode).trim());
    const drillKps =
      Array.isArray(bd?.keyPoints) && bd.keyPoints.length > 0
        ? bd.keyPoints
        : Array.isArray(drillNode.rich?.interviewTree?.[0]?.keyPoints) && drillNode.rich.interviewTree[0].keyPoints.length > 0
          ? drillNode.rich.interviewTree[0].keyPoints
          : [];
    deck.push({
      kind: "drill",
      tierIdx: 3,
      badge: `Q${deck.length + 1} · 无剧透代码找茬`,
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
    });
  }

  return deck;
}

export function renderMockInterviewStudio(root, appData, actions, opts = {}) {
  cleanupMockInterview();
  const myEpoch = mountEpoch;

  const TOTAL_SECONDS = 180;
  const focusNode = opts.focusNodeId ? appData.nodes.find((n) => n.id === opts.focusNodeId) : null;
  let phase = "lobby"; // lobby | active | debrief
  let selectedScope = focusNode ? "chapter" : (appData.weakNodeIds || []).length >= 3 ? "weak" : "mastered";
  let deck = [];
  let currentIdx = 0;
  let revealed = false;
  let recallDraft = "";
  let remainingSec = TOTAL_SECONDS;
  let paused = false;
  let timedOut = false;
  let answers = []; // [{ question, rating }]
  let saving = false;
  let lastSavedEntry = null;

  const stopTimer = () => {
    if (activeTimerId) {
      clearInterval(activeTimerId);
      activeTimerId = null;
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
    if (!answers.length) {
      phase = "lobby";
      render();
      return;
    }

    // Aggregate worst rating per unique nodeId so client score & server history counts match 100%
    const rankOrder = { failed: 0, stumbled: 1, fluent: 2 };
    const byNode = new Map();
    for (const a of answers) {
      const nid = a.question.nodeId;
      const prev = byNode.get(nid);
      if (!prev || rankOrder[a.rating] < rankOrder[prev]) {
        byNode.set(nid, a.rating);
      }
    }
    const results = Array.from(byNode.entries()).map(([nodeId, rating]) => ({ nodeId, rating }));
    const score = computeScoreFromRatings(results);
    const durationSeconds = Math.max(1, TOTAL_SECONDS - remainingSec);
    const scopeKey = selectedScope === "chapter" && focusNode ? `chapter:${focusNode.week}` : selectedScope;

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

  const beginSession = () => {
    deck = buildQuestionDeck(appData, selectedScope, focusNode?.chapterId || null);
    if (!deck.length) {
      actions.toast("当前范围暂无可用抽考题，请切换到全 12 周范围");
      return;
    }
    currentIdx = 0;
    revealed = false;
    recallDraft = "";
    remainingSec = TOTAL_SECONDS;
    paused = false;
    timedOut = false;
    answers = [];
    lastSavedEntry = null;
    phase = "active";
    render();
    startTimer();
  };

  const renderLobby = () => {
    const nodes = appData.nodes || [];
    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const weakNodes = (appData.weakNodeIds || []).map((id) => nodeMap.get(id)).filter(Boolean);
    const history = appData.mockHistory || [];
    const masteredPoolCnt = nodes.filter((n) => n.status === "mastered" || n.status === "partial" || ["W01", "W02", "W03"].includes(n.week)).length;

    const scopes = [];
    if (focusNode) {
      const chapCnt = nodes.filter((n) => n.chapterId === focusNode.chapterId).length;
      scopes.push({
        id: "chapter",
        kicker: `${focusNode.week} · CURRENT CHAPTER`,
        title: `定向压测：${focusNode.week} 本章专题`,
        desc: `刚读完「${focusNode.code} ${focusNode.title}」？趁热从本章 ${chapCnt} 个节点中抽 3 道连环追问 + 1 道找茬检验吸收度。`,
        meta: `${chapCnt} 题池`,
        disabled: false,
      });
    }
    scopes.push(
      {
        id: "mastered",
        kicker: "RECOMMENDED · W01–W03",
        title: "已学章节高频强化",
        desc: "聚焦你已推进的 W01–W03 与标注过关/初过的核心节点，专治「当时看懂、隔天忘光」的假会幻觉。",
        meta: `${masteredPoolCnt} 题池`,
        disabled: false,
      },
      {
        id: "weak",
        kicker: "WEAKNESS RADAR",
        title: "薄弱复测专项清零",
        desc: weakNodes.length >= 4
          ? `专门针对你历史抽考中「卡壳 / 不会」的 ${weakNodes.length} 个薄弱节点精准重考，答顺即自动移出雷达。`
          : weakNodes.length > 0
            ? `精准重考当前 ${weakNodes.length} 项薄弱节点，并优先从已学章节补齐至 4 题标准压测，答顺即移出雷达。`
            : "当前薄弱雷达已清零！先跑一轮已学章节抽考，遇到卡壳题系统会自动沉淀到这里。",
        meta: `${weakNodes.length} 项待复测`,
        disabled: weakNodes.length === 0,
      },
      {
        id: "all",
        kicker: "FULL 12-WEEK STRESS",
        title: "全 12 周随机高压模拟",
        desc: `覆盖后端底座、混合检索、Redis/ARQ、受控 Agent、评测部署与 Hot 100 全量 ${nodes.length} 篇真题库。`,
        meta: `${nodes.length} 题池`,
        disabled: false,
      }
    );

    if (selectedScope === "weak" && weakNodes.length === 0) selectedScope = "mastered";

    root.innerHTML = `
      <div class="container-wide">
        <section class="mock-hero anim-rise">
          <div class="mock-hero-copy">
            <span class="eyebrow mono" style="color:var(--violet);">3-MINUTE MOCK INTERVIEWER STUDIO</span>
            <h1 class="hero-headline" style="font-size:32px;margin-bottom:10px;">3 分钟模拟面试官 · 高压口述抽考</h1>
            <p class="mock-hero-sub">
              每轮随机抽取 <strong>3 道连环追问（一面 → 二面 → 三面）+ 1 道无剧透代码找茬</strong>，180 秒倒计时脱稿自评。答卡壳或答不出的考点自动写入下方<strong>薄弱复测雷达</strong>，直连分屏精读清零。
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

        <!-- Scope Selection Cards -->
        <section class="mock-scope-section anim-rise">
          <div class="sec-head" style="margin-bottom:14px;">
            <h2 class="sec-title" style="font-size:19px;">选择本轮抽考范围</h2>
            <span class="sec-sub mono">180s 倒计时 · 4 题标准压测</span>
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
          </div>

          <div class="mock-launch-bar">
            <div class="mlb-meta">
              <span class="mlb-pill mono">Q1 一面基础</span>
              <span class="mlb-pill mono">Q2 二面深挖</span>
              <span class="mlb-pill mono">Q3 三面事故</span>
              <span class="mlb-pill rose mono">Q4 代码找茬</span>
            </div>
            <button type="button" class="btn-solid mock-start-btn" id="btn-start-mock">开始 3 分钟抽考 →</button>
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
                     <p>开启一轮 3 分钟抽考，任何自评为「有点卡壳」或「不会」的知识点都会自动沉淀在这里，方便回头逐项精准复习。</p>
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
                     <p>完成第一轮 3 分钟抽考后，这里会记录你的得分走势、用时与流畅/卡壳分布。</p>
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
                return `<span class="mock-dot ${cls} mono">Q${i + 1}</span>`;
              })
              .join("")}
          </div>

          <div class="mock-arena-ctrls">
            <button type="button" class="pill-action" id="btn-mock-pause">${paused ? "继续计时" : "暂停"}</button>
            ${answers.length > 0 ? `<button type="button" class="pill-action" id="btn-mock-finish-early">提前交卷</button>` : ""}
            <button type="button" class="pill-action" id="btn-mock-exit">退出</button>
          </div>
        </div>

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
                   <label class="field" style="margin-bottom:14px;">
                     <span class="field-lbl">防假会关键词速记（可选：先敲下 2–3 个核心机制词，翻牌后自动核对采分点命中率）</span>
                     <textarea id="mock-recall-draft" rows="2" placeholder="例如：量纲不同 / RRF k=60 / xmin xmax / Lua 原子删锁...">${escapeHtml(recallDraft)}</textarea>
                   </label>
                   <div class="mock-think-row">
                     <span class="mock-think-tip">请用 30–45 秒脱稿口述完整回答，讲清底层机制与项目数据后再核对：</span>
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
                            <span>关键词自测核对：命中 <strong style="color:${hitCnt >= Math.ceil(q.keyPoints.length / 2) ? "var(--sage)" : "var(--amber)"};">${hitCnt} / ${q.keyPoints.length}</strong> 项核心采分点</span>
                            <span style="color:var(--ink-muted);">你的速记：「${escapeHtml(recallDraft.trim().slice(0, 60))}${recallDraft.trim().length > 60 ? "…" : ""}」</span>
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
                                const pre = fl === true ? "✓ " : fl === false ? "○ " : "";
                                return `<span class="${cls}">${pre}${escapeHtml(kp)}</span>`;
                              })
                              .join("")}
                          </div>`
                       : ""
                   }
                   <div class="boss-answer" style="margin-bottom:16px;">
                     ${renderParagraphs(q.answer)}
                   </div>

                   <!-- Mock 2.0: Antigravity Subscription Grilling OR Optional BYO-LLM Live Grader -->
                   ${
                     !draftClean
                       ? `<label class="field" style="margin-bottom:10px;">
                            <span class="field-lbl">补充你的口述草稿（选填：填完可直接请 AI 面试官逐句打分 &amp; 生成二面反问）</span>
                            <textarea id="mock-revealed-draft" rows="2" placeholder="敲下 2–3 句你的真实作答思路，再点下方批改或复制给反重力..."></textarea>
                          </label>`
                       : ""
                   }
                   <div class="mock-ai-toolbar">
                     <button type="button" class="pill-action" id="btn-mock-copy-agy">📋 复制给反重力订阅深度追问（0 费用）</button>
                     <button type="button" class="pill-action" id="btn-mock-ai-grade">✨ 可选 AI 面试官逐句批改 &amp; 二面反问</button>
                   </div>
                   <div class="mock-ai-grade-box" id="mock-ai-grade-box" hidden></div>

                   <div class="mock-rate-label" style="margin-top:16px;">如实自评本题口述表现（决定是否写入薄弱复测雷达）：</div>
                   <div class="mock-rate-grid">
                     <button type="button" class="mock-rate-btn fluent" data-rate="fluent">
                       <strong>流畅秒答</strong>
                       <span>核心原理与数据讲清 · 移出薄弱雷达</span>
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
    });
    root.querySelector("#mock-revealed-draft")?.addEventListener("input", (e) => {
      recallDraft = e.target.value;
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
      phase = "lobby";
      render();
    });
    root.querySelector("#btn-mock-reveal")?.addEventListener("click", () => {
      const box = root.querySelector("#mock-recall-draft");
      if (box) recallDraft = box.value;
      revealed = true;
      renderActive();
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
      btn.addEventListener("click", () => {
        if (saving || phase !== "active") return;
        answers.push({ question: q, rating: btn.dataset.rate });
        if (currentIdx + 1 < deck.length) {
          currentIdx += 1;
          revealed = false;
          recallDraft = "";
          renderActive();
        } else {
          finishSession();
        }
      });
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
            <h1 class="hero-headline" style="font-size:26px;margin-bottom:8px;">本轮 3 分钟抽考复盘报告</h1>
            <p style="margin:0 0 14px;font-size:14.5px;color:var(--ink-secondary);line-height:1.72;">${escapeHtml(verdict)}</p>
            <div class="debrief-stats mono">
              <span class="mini-tag cobalt">用时 ${formatClock(dur)}</span>
              <span class="mini-tag sage">流畅秒答 ${fluentCnt}</span>
              <span class="mini-tag amber">有点卡壳 ${stumbledCnt}</span>
              <span class="mini-tag rose">不会待复测 ${failedCnt}</span>
            </div>
          </div>
        </section>

        <section class="paper-panel" style="margin-top:20px;">
          <div class="sec-head" style="margin-bottom:14px;">
            <h2 class="sec-title" style="font-size:19px;">逐题复盘与精读直达</h2>
            <span class="sec-sub mono">卡壳 / 不会的考点已自动同步到首页与薄弱雷达</span>
          </div>
          <div class="debrief-list">
            ${answers
              .map(({ question: q, rating }) => {
                const rTone = rating === "fluent" ? "sage" : rating === "stumbled" ? "amber" : "rose";
                const rText = rating === "fluent" ? "✓ 流畅秒答" : rating === "stumbled" ? "~ 有点卡壳 · 已入雷达" : "✕ 不会 · 重点复测";
                return `
                <div class="debrief-item">
                  <div style="min-width:0;flex:1;">
                    <div class="debrief-item-top mono">
                      <span style="color:var(--cobalt);">${escapeHtml(q.nodeWeek)} · ${escapeHtml(q.nodeCode)}</span>
                      <span class="mini-tag ${rTone}">${rText}</span>
                    </div>
                    <strong class="debrief-item-q">${fmtRichText(q.prompt)}</strong>
                    <div class="debrief-item-node">${escapeHtml(q.nodeTitle)}</div>
                  </div>
                  <button type="button" class="${rating === "fluent" ? "btn-outline" : "btn-solid"}" style="padding:8px 14px;font-size:12.5px;" data-debrief-open="${escapeHtml(q.nodeId)}">
                    进入分屏精读 →
                  </button>
                </div>`;
              })
              .join("")}
          </div>

          <div class="debrief-actions">
            <button type="button" class="btn-solid" id="btn-debrief-again" ${saving ? "disabled" : ""}>再来一轮 3 分钟抽考 →</button>
            <button type="button" class="btn-outline" id="btn-debrief-lobby" ${saving ? "disabled" : ""}>查看薄弱雷达与战绩</button>
            <button type="button" class="btn-outline" id="btn-debrief-home">返回全景架构</button>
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
    root.querySelector("#btn-debrief-home")?.addEventListener("click", () => actions.switchView("home"));
  };

  const render = () => {
    if (phase === "lobby") renderLobby();
    else if (phase === "active") renderActive();
    else renderDebrief();
  };

  render();
}
