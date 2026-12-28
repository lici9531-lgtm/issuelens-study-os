/**
 * IssueLens 研习手账 V7 — Zero-Friction Quick Capture (⌘J), Daily 15-Min Focus,
 * Antigravity Sync Guide, Handbook Exporter & Optional BYO-LLM Settings
 */

import { escapeHtml, cleanChapterTitle as cleanChapTitle } from "./utils.js";

/**
 * Copy text reliably on both localhost/HTTPS (Clipboard API) and non-HTTPS LAN/Tailscale HTTP (execCommand fallback).
 */
export async function copyTextWithFallback(text) {
  const str = String(text || "");
  if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
    try {
      await navigator.clipboard.writeText(str);
      return true;
    } catch {
      // fall through to legacy textarea fallback
    }
  }
  try {
    const ta = document.createElement("textarea");
    ta.value = str;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-9999px";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    return Boolean(ok);
  } catch {
    return false;
  }
}

/**
 * Compute the highest-ROI "Today's 15-Minute Study Path" dynamically from:
 * 1) 48h SRS due / Hot 100 blind-code debt
 * 2) Top priority unmastered S-tier (preferring real-interview gap or current week)
 * 3) 3-Minute Mock Interviewer targeting weak radar
 */
export function renderDailyFocusHtml(appData) {
  const { nodes = [], weakNodeIds = [], srsReviews = {}, hot100 = {} } = appData || {};
  const nodeMap = new Map(nodes.map((n) => [n.id, n]));
  const nowSec = Math.floor(Date.now() / 1000);

  // Step 1: Due 48h SRS or Hot 100 reviewed blind-code
  let step1 = {
    kicker: "STEP 01 · 5 MIN · 防遗忘清账",
    title: "Hot 100 盲敲 1 题清账",
    sub: "把黄色「看解 AC」盲敲升级为绿色真过关",
    cta: "去盲敲 →",
    actionAttr: 'data-df-view="hot100"',
    tone: "amber",
  };
  const hMap = hot100?.statusMap || {};
  const dueSrsNode = Object.entries(srsReviews).find(([id, rec]) => rec && Number(rec.nextDueAt || 0) <= nowSec && nodeMap.has(id));
  const dueSrsHot = Object.entries(srsReviews).find(([id, rec]) => rec && Number(rec.nextDueAt || 0) <= nowSec && hMap[id] === "reviewed");
  const dueHot = Object.entries(hMap).find(([id, st]) => {
    if (st !== "reviewed") return false;
    const rec = srsReviews[id];
    return !rec || Number(rec.nextDueAt || 0) <= nowSec;
  });
  if (dueSrsNode) {
    const n = nodeMap.get(dueSrsNode[0]);
    step1 = {
      kicker: "STEP 01 · 5 MIN · 48H 到期复测",
      title: `${n.code} ${n.title}`,
      sub: "间隔重复到期，脱稿复述一遍再点过关",
      cta: "立即复测 →",
      actionAttr: `data-df-note="${escapeHtml(n.id)}"`,
      tone: "amber",
    };
  } else if (dueSrsHot || dueHot) {
    const hotTitle = dueSrsHot ? dueSrsHot[0] : dueHot[0];
    step1 = {
      kicker: "STEP 01 · 5 MIN · 48H 盲敲清账",
      title: hotTitle,
      sub: "先看解过的题目已到 48h 盲敲节点，不看题解手写一遍",
      cta: "去 Hot 100 打卡 →",
      actionAttr: 'data-df-view="hot100"',
      tone: "amber",
    };
  }

  // Step 2: Top priority unmastered S-tier node (preferring W03/W04 or high-impact Market Gap!)
  const sTodo = nodes.filter((n) => n.interviewFreq === "S" && n.status !== "mastered");
  const priorityPick =
    sTodo.find((n) => n.id === "kp-3.4.1") ||
    sTodo.find((n) => n.isMarketGap) ||
    sTodo[0] ||
    nodes.find((n) => n.status !== "mastered") ||
    nodes[0];
  const step2 = priorityPick
    ? {
        kicker: `STEP 02 · 7 MIN · ${priorityPick.isMarketGap ? "S 级真题补漏" : "S 级高频必考"}`,
        title: `${priorityPick.week} ${priorityPick.code} ${priorityPick.title}`,
        sub: priorityPick.isMarketGap
          ? "2025–2026 企业面经高频盲区，直接补齐大厂一面短板"
          : "精读 4 步交互图解 + 红绿 Diff，并用反重力三连拷打验收",
        cta: "进入精读 →",
        actionAttr: `data-df-note="${escapeHtml(priorityPick.id)}"`,
        tone: "cobalt",
      }
    : null;

  // Step 3: 3-Min Mock Interviewer targeting weak radar
  const weakCnt = weakNodeIds.length;
  const step3 = {
    kicker: "STEP 03 · 3 MIN · 反自嗨抽考",
    title: weakCnt > 0 ? `复测 ${weakCnt} 项薄弱雷达节点` : "开启 1 轮 3 分钟模拟面试官",
    sub: weakCnt > 0 ? "3 道连环追问 + 1 道代码找茬，把红点逐个打绿" : "拒绝假会：脱稿敲下核心关键词验证真实采分率",
    cta: "开始抽考 →",
    actionAttr: 'data-df-view="mock"',
    tone: "sage",
  };

  const sMastered = nodes.filter((n) => n.interviewFreq === "S" && n.status === "mastered").length;
  const sTotal = Math.max(1, nodes.filter((n) => n.interviewFreq === "S").length);
  const gapCount = nodes.filter((n) => n.isMarketGap).length;

  return `
    <section class="daily-focus-strip reveal-on-scroll" aria-label="今日 15 分钟最短通关路径">
      <div class="df-head">
        <div>
          <span class="eyebrow mono" style="margin-bottom:3px;">DAILY 15-MIN FOCUS · 拒绝假会最短闭环</span>
          <h2 class="df-title">今日 15 分钟高回报通关路径</h2>
        </div>
        <div class="df-meta mono">
          <span>S 级真考频掌握 <strong style="color:var(--sage);">${sMastered}/${sTotal}</strong></span>
          <span>·</span>
          <span>已注入 <strong>${gapCount}</strong> 篇 2025–2026 大厂面经补漏</span>
          <button type="button" class="pill-action" id="df-open-capture">⚡ 速记入库 (⌘J)</button>
        </div>
      </div>

      <div class="df-grid">
        ${[step1, step2, step3]
          .filter(Boolean)
          .map(
            (st) => `
          <button type="button" class="df-card ${st.tone}" ${st.actionAttr}>
            <span class="df-kicker mono">${escapeHtml(st.kicker)}</span>
            <strong class="df-card-title">${escapeHtml(st.title)}</strong>
            <span class="df-card-sub">${escapeHtml(st.sub)}</span>
            <span class="df-card-cta mono">${escapeHtml(st.cta)}</span>
          </button>`
          )
          .join("")}
      </div>
    </section>
  `;
}

/**
 * Build a ready-to-paste Antigravity 3-round grilling prompt for any study node
 * (zero extra API cost — runs natively on the user's Antigravity subscription!).
 */
export function buildAntigravityGrillPrompt(node, opts = {}) {
  const rich = node?.rich || {};
  const freq = node?.interviewFreq || "A";
  const kps = (rich.interviewTree || [])
    .flatMap((t) => t.keyPoints || [])
    .slice(0, 6)
    .join(" / ");
  const closingStep = opts.acpReadOnly
    ? `3. 3 轮结束后按 0–100 分打分，并用简洁结构化 Markdown 总结我的核心盲区与补充避坑点（注意：当前为只读纯聊天拷打模式，请勿调用文件或命令工具，我会直接点底部按钮一键沉淀回节点 ${node.id}）。`
    : `3. 3 轮结束后按 0–100 分打分，如果发现我的知识盲区或补充案例，请直接用 issuelens-sync 技能以 mode="append" 追加保存到节点 ${node.id} 中！`;
  return [
    `请你扮演字节跳动/腾讯 2026 届「后端 + AI Agent 应用实习」一面/二面面试官，针对知识点【${node.week} ${node.code} ${node.title}】（${freq} 级考频）对我做严格的 3 轮递进拷打：`,
    `1. 每次只问 1 题，等我作答后再挑刺并追问下一层（不要一次性剧透答案！）；`,
    `2. 重点考核底层机制、并发/故障边界以及与我 IssueLens 项目的结合（参考采分方向：${kps || "底层原理 / 生产排坑 / 量化权衡"}）；`,
    closingStep,
    `现在请出第 1 题。`,
  ].join("\n");
}

export function buildAntigravityMockGradePrompt(q, draft, opts = {}) {
  const closingLine = opts.acpReadOnly
    ? `请指出我漏掉的核心采分点或逻辑漏洞，给出 0–100 分，再顺着我的薄弱处追问 1 道二面深挖题（当前为只读纯聊天批改模式，请勿调用文件或命令工具，我会点底部按钮一键沉淀避坑点）。`
    : `请指出我漏掉的核心采分点或逻辑漏洞，给出 0–100 分，再顺着我的薄弱处追问 1 道二面深挖题；如果总结出新避坑点，可直接调用 issuelens-sync 技能追加到节点 ${q.nodeId}！`;
  return [
    `请你扮演字节跳动/腾讯资深「后端 + AI Agent 实习」面试官，严格批改下面这道模拟面试题的我的口述草稿：`,
    `【原题】${q.prompt}`,
    `【所属节点】${q.nodeId} (${q.nodeWeek} ${q.nodeCode} ${q.nodeTitle})`,
    `【参考采分点】${(q.keyPoints || []).join(" / ")}`,
    `【我的口述草稿】${draft || "（我刚口头回答了，请先按 3 层标准追问我检验是否真懂）"}`,
    closingLine,
  ].join("\n");
}

/**
 * Build a strictly week-scoped Web Gemini Illustrated PDF Study Note Prompt
 * pre-loaded ONLY with that week's real studied nodes, Feynman notes, synced notes, weak radar & Hot 100!
 */
export function buildWeeklyGeminiPdfPrompt(appData, weekKey = "all") {
  const allNodes = appData?.nodes || [];
  const chapters = appData?.chapters || [];
  const weakSet = new Set(appData?.weakNodeIds || []);
  const isSpecific = /^W\d{2}$/i.test(String(weekKey || "").trim());
  const wk = isSpecific ? String(weekKey).trim().toUpperCase() : "all";
  const chap = isSpecific ? chapters.find((c) => c.week === wk) : null;
  const scopeLabel = isSpecific
    ? `${wk}${chap ? `（${cleanChapTitle(chap.title)}）` : ""}`
    : "全 12 周考前冲刺总览";

  const nodes = isSpecific ? allNodes.filter((n) => n.week === wk) : allNodes;
  const mastered = nodes.filter((n) => n.status === "mastered");
  const partial = nodes.filter((n) => n.status === "partial");
  const weakNodes = nodes.filter((n) => weakSet.has(n.id));
  const noted = nodes.filter(
    (n) => (n.userNote || "").trim() || (n.codeSnippet || "").trim() || n.isCustom || n.hasAppendedNotes
  );
  const sTodo = nodes.filter((n) => n.interviewFreq === "S" && n.status !== "mastered");

  const hotWeek = isSpecific ? (appData?.hot100?.weeks || []).find((w) => w.week === wk) : null;
  const hMap = appData?.hot100?.statusMap || {};

  const blocks = [
    `请你扮演资深后端与 AI Agent 架构师 + 顶级技术教材主编，结合下方我从 IssueLens 研习手账导出的【${scopeLabel}】真实学习记录，为我生成一份适合导出 PDF 珍藏与考前速览的「图文精讲复盘笔记」：`,
    ``,
    `### 生成要求`,
    `1. **严格聚焦范围**：只围绕【${scopeLabel}】展开，绝不发散到无关周次。`,
    `2. **重点倾斜（拒绝流水账）**：`,
    `   - 对下方「薄弱复测雷达 / 初过待复测 / 我的费曼与同步笔记」里暴露过的卡壳点，必须**加厚拆解**（为什么容易想错 → 底层机制 → 生产级正确写法）；`,
    `   - 对已经真过关 [x] 的基础点，用精炼的「5 秒直觉 + 核心对比表」一带而过。`,
    `3. **结构与图解标准**：`,
    `   - 每个核心专题按「真实线上痛点 → 底层原理图解（请画清晰结构图/流程图/对比表）→ 正反代码对比 → 大厂 3 层连环追问（一面/二面/三面）与量化回答口径」组织；`,
    `   - 紧密结合我的核心项目 **IssueLens（PostgreSQL + pgvector + FastAPI + Redis/ARQ + 受控 Agent）** 给出可直接背诵进面试的话术。`,
    ``,
    `---`,
    `### 我在【${scopeLabel}】的真实学习数据快照`,
    `- 节点统计：共 ${nodes.length} 篇 · 真过关 [x] ${mastered.length} 篇 · 初过待复测 [~] ${partial.length} 篇 · 薄弱雷达 ${weakNodes.length} 项 · 剩余 S 级必考 ${sTodo.length} 项`,
  ];

  if (weakNodes.length > 0) {
    blocks.push(``, `#### 1. 薄弱复测雷达（请重点加厚拆解！）`);
    weakNodes.forEach((n) => {
      blocks.push(`- **[${n.code} · ${n.interviewFreq || "A"}级] ${n.title}**`);
      if (n.rich?.intuition) blocks.push(`  - 5 秒直觉：${n.rich.intuition}`);
      if ((n.userNote || "").trim()) blocks.push(`  - 我的笔记：${n.userNote.trim()}`);
    });
  }

  if (mastered.length > 0 || partial.length > 0) {
    const studiedList = [...partial, ...mastered];
    blocks.push(``, `#### 2. 本阶段已学节点（[x] 真过关 / [~] 初过待巩固，共 ${studiedList.length} 篇）`);
    studiedList.slice(0, 30).forEach((n) => {
      const st = n.status === "mastered" ? "[x]" : "[~]";
      blocks.push(`- ${st} **${n.code}**（${n.interviewFreq || "A"}级）${n.title}`);
    });
    if (studiedList.length > 30) {
      blocks.push(`- ...（及另外 ${studiedList.length - 30} 篇已学节点，完整版见导出 .md）`);
    }
  }

  if (noted.length > 0) {
    blocks.push(``, `#### 3. 我的费曼复述与反重力同步沉淀笔记`);
    noted.slice(0, 18).forEach((n) => {
      blocks.push(`- **${n.code} ${n.title}**`);
      if ((n.userNote || "").trim()) blocks.push(`  - 费曼复述：${n.userNote.trim().slice(0, 420)}`);
      if ((n.codeSnippet || "").trim()) blocks.push(`  - 我的代码/命令：\`${n.codeSnippet.trim().slice(0, 260).replace(/\n+/g, " ; ")}\``);
      (n.appendedSections || []).slice(0, 3).forEach((sec) => {
        blocks.push(`  - 同步补充「${sec.title}」：${String(sec.body || "").slice(0, 320)}`);
      });
      if (n.isCustom) {
        if (n.rich?.intuition) blocks.push(`  - 自建同步卡直觉：${n.rich.intuition.slice(0, 260)}`);
        (n.rich?.deepSections || []).slice(0, 3).forEach((sec) => {
          blocks.push(`  - 要点「${sec.title}」：${String(sec.body || "").slice(0, 260)}`);
        });
      }
    });
  }

  if (hotWeek?.problems?.length) {
    blocks.push(``, `#### 4. 本周 Hot 100 算法刷题（${hotWeek.topic || ""}）`);
    hotWeek.problems.forEach((p) => {
      const st = hMap[p.id] || "none";
      const mark = st === "blind_ac" ? "[x] 盲敲稳过" : st === "reviewed" ? "[~] 看解 AC 待盲敲" : "[ ] 待刷";
      blocks.push(`- ${mark} · ${p.label || p.id}`);
    });
  } else if (!isSpecific) {
    const dueHotAll = Object.entries(hMap).filter(([, st]) => st === "reviewed");
    if (dueHotAll.length > 0) {
      blocks.push(``, `#### 4. Hot 100 待 48h 盲敲清账清单（共 ${dueHotAll.length} 题）`);
      dueHotAll.slice(0, 20).forEach(([pid]) => blocks.push(`- [~] ${pid}`));
    }
  }

  if (sTodo.length > 0) {
    blocks.push(``, `#### 5. 本阶段尚未过关的 S 级高频考点（请顺带给出速通提纲）`);
    sTodo.slice(0, 15).forEach((n) => {
      blocks.push(`- [ ] **${n.code}** ${n.isMarketGap ? "【2026真题补漏】" : ""}${n.title}`);
    });
  }

  return {
    prompt: blocks.join("\n"),
    summary: `${isSpecific ? wk : "全 12 周"} · 真过关 ${mastered.length}/${nodes.length} · 初过 ${partial.length} · 薄弱雷达 ${weakNodes.length} · 个人/同步笔记 ${noted.length} 篇`,
    weekParam: isSpecific ? wk : "all",
  };
}

/**
 * Initialize the Global ⌘J Quick Capture, Antigravity Sync & Optional AI Settings Modal.
 */
export function initQuickCaptureModal({ getAppData, apiPost, toast, onIngested, pasteImage, onLogout }) {
  const modal = document.getElementById("capture-modal");
  if (!modal) return { open: () => {}, close: () => {}, isOpen: () => false };

  const tabBtns = Array.from(modal.querySelectorAll("[data-cap-tab]"));
  const panes = {
    capture: modal.querySelector("#cap-pane-capture"),
    sync: modal.querySelector("#cap-pane-sync"),
    settings: modal.querySelector("#cap-pane-settings"),
  };

  const modeBtns = Array.from(modal.querySelectorAll("[data-cap-mode]"));
  const chapField = modal.querySelector("#cap-chapter-field");
  const targetField = modal.querySelector("#cap-target-field");
  const chapSelect = modal.querySelector("#cap-chapter");
  const freqSelect = modal.querySelector("#cap-freq");
  const targetFilter = modal.querySelector("#cap-node-filter");
  const targetSelect = modal.querySelector("#cap-target-node");
  const titleInput = modal.querySelector("#cap-title");
  const rawInput = modal.querySelector("#cap-raw-md");
  const previewBox = modal.querySelector("#cap-preview-box");
  const statusEl = modal.querySelector("#cap-status-msg");
  const submitBtn = modal.querySelector("#btn-cap-submit");
  const parseOfflineBtn = modal.querySelector("#btn-cap-parse-offline");
  const parseAiBtn = modal.querySelector("#btn-cap-parse-ai");

  const aiBaseInput = modal.querySelector("#set-ai-base");
  const aiModelInput = modal.querySelector("#set-ai-model");
  const aiKeyInput = modal.querySelector("#set-ai-key");
  const aiMaskEl = modal.querySelector("#set-ai-mask");
  const settingsForm = modal.querySelector("#cap-settings-form");
  const logoutRow = modal.querySelector("#cap-logout-row");
  const logoutBtn = modal.querySelector("#btn-auth-logout");
  const pdfWeekSelect = modal.querySelector("#pdf-week-select");
  const pdfWeekSummary = modal.querySelector("#pdf-week-summary");
  const pdfPromptPreview = modal.querySelector("#pdf-prompt-preview");
  const downloadWeeklyLink = modal.querySelector("#btn-download-weekly-md");

  let capMode = "new"; // new | append
  let structuredDraft = null;
  let busy = false;
  let lastFocus = null;
  let currentWeeklyPrompt = "";

  const refreshWeeklyPdfPanel = (forcedWeek = null) => {
    const data = getAppData();
    if (!data || !pdfWeekSelect) return;
    const chapters = data.chapters || [];
    const weeks = Array.from(new Set(chapters.map((c) => c.week).filter(Boolean)));
    const prevVal = pdfWeekSelect.value;
    const weeksSig = weeks.join(",");
    if (pdfWeekSelect.dataset.weeksSig !== weeksSig) {
      pdfWeekSelect.dataset.weeksSig = weeksSig;
      pdfWeekSelect.innerHTML = [
        ...weeks.map((wk) => {
          const ch = chapters.find((c) => c.week === wk);
          return `<option value="${escapeHtml(wk)}">${escapeHtml(wk)} · ${escapeHtml(cleanChapTitle(ch?.title || wk))}</option>`;
        }),
        `<option value="all">全 12 周考前冲刺总册（全部周次）</option>`,
      ].join("");
      if (prevVal && (weeks.includes(prevVal) || prevVal === "all")) pdfWeekSelect.value = prevVal;
    }
    if (forcedWeek && (weeks.includes(forcedWeek) || forcedWeek === "all")) {
      pdfWeekSelect.value = forcedWeek;
    } else if (!pdfWeekSelect.value) {
      // Auto-pick the active study week (first chapter with unmastered nodes, else W03)
      const activeWk =
        chapters.find((c) => (data.nodes || []).some((n) => n.chapterId === c.id && n.status !== "mastered"))?.week ||
        weeks[0] ||
        "all";
      pdfWeekSelect.value = activeWk;
    }
    const built = buildWeeklyGeminiPdfPrompt(data, pdfWeekSelect.value);
    currentWeeklyPrompt = built.prompt;
    if (pdfWeekSummary) pdfWeekSummary.textContent = built.summary;
    if (pdfPromptPreview) pdfPromptPreview.textContent = built.prompt;
    if (downloadWeeklyLink) {
      downloadWeeklyLink.href = `/api/export/handbook?week=${encodeURIComponent(built.weekParam)}`;
      downloadWeeklyLink.textContent = built.weekParam === "all" ? "下载全 12 周总手册 (.md) ↓" : `下载 ${built.weekParam} 精准周复盘 (.md) ↓`;
    }
  };

  const setTab = (tabName) => {
    tabBtns.forEach((b) => {
      const act = b.dataset.capTab === tabName;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
    });
    Object.entries(panes).forEach(([k, el]) => {
      if (el) el.hidden = k !== tabName;
    });
    if (tabName === "settings") loadSettings();
    if (tabName === "sync") refreshWeeklyPdfPanel();
  };

  const setCapMode = (m) => {
    capMode = m === "append" ? "append" : "new";
    modeBtns.forEach((b) => {
      const act = b.dataset.capMode === capMode;
      b.classList.toggle("active", act);
      b.setAttribute("aria-checked", act ? "true" : "false");
    });
    if (chapField) chapField.hidden = capMode !== "new";
    if (targetField) targetField.hidden = capMode !== "append";
  };

  const populateSelects = (presetTargetId = "") => {
    const data = getAppData();
    if (!data) return;
    if (chapSelect) {
      chapSelect.innerHTML = (data.chapters || [])
        .map((c) => `<option value="${escapeHtml(c.id)}">${escapeHtml(c.week)} · ${escapeHtml(cleanChapTitle(c.title))}</option>`)
        .join("");
      chapSelect.value = (data.chapters || []).some((c) => c.id === "chap-4") ? "chap-4" : (data.chapters?.[0]?.id || "");
    }
    const renderNodes = (q = "") => {
      const kw = q.trim().toLowerCase();
      const matched = (data.nodes || []).filter(
        (n) => !kw || `${n.week} ${n.code} ${n.title} ${n.id}`.toLowerCase().includes(kw)
      );
      if (targetSelect) {
        targetSelect.innerHTML = matched.length
          ? matched
              .map((n) => `<option value="${escapeHtml(n.id)}">${escapeHtml(n.week)} · ${escapeHtml(n.code)} ${escapeHtml(n.title.slice(0, 44))}</option>`)
              .join("")
          : `<option value="">未找到匹配知识点</option>`;
        if (presetTargetId && matched.some((n) => n.id === presetTargetId)) {
          targetSelect.value = presetTargetId;
        }
      }
    };
    renderNodes("");
    if (targetFilter) {
      targetFilter.value = "";
      targetFilter.oninput = () => renderNodes(targetFilter.value);
    }
  };

  const renderPreview = (st) => {
    if (!previewBox) return;
    if (!st) {
      previewBox.hidden = true;
      previewBox.innerHTML = "";
      return;
    }
    const secs = Array.isArray(st.deepSections) ? st.deepSections : [];
    const hasDiff = Boolean(st.codeDiff?.badCode);
    const hasDrill = Boolean(st.blindDrill?.buggyCode);
    const qaCnt = (st.interviewTree?.length || 0) + (st.extraQA?.length || 0);
    previewBox.hidden = false;
    previewBox.innerHTML = `
      <div class="cap-prev-head mono">
        <span>✓ 结构化预览就绪</span>
        <span>${secs.length} 节拆解${hasDiff ? " · 红绿Diff" : ""}${hasDrill ? " · 代码找茬" : ""}${qaCnt ? ` · ${qaCnt} 道追问` : ""}</span>
      </div>
      <strong class="cap-prev-title">${escapeHtml(st.title || titleInput?.value || "反重力速记")}</strong>
      ${st.intuition ? `<p class="cap-prev-int">${escapeHtml(st.intuition)}</p>` : ""}
    `;
  };

  const loadSettings = async () => {
    try {
      const res = await fetch("/api/settings", { cache: "no-store" });
      if (!res.ok) return;
      const cfg = await res.json();
      if (aiBaseInput) aiBaseInput.value = cfg.apiBase || "https://api.deepseek.com/v1";
      if (aiModelInput) aiModelInput.value = cfg.model || "deepseek-chat";
      if (aiKeyInput) aiKeyInput.value = "";
      if (aiMaskEl) {
        if (cfg.configured) {
          const scope = cfg.cloudMode
            ? cfg.envConfigured
              ? "云端环境变量 Key"
              : "云端临时容器 Key（缩容后需重填，建议改配 Cloud Run 环境变量 ISSUELENS_AI_KEY）"
            : "本机 Key";
          aiMaskEl.textContent = `已配置 ${scope}：${cfg.maskedKey}（留空保持不变，填新值覆盖）`;
        } else {
          aiMaskEl.textContent = cfg.cloudMode
            ? "当前未配置（纯离线可用；如需云端持久 AI 批改，请在 Cloud Run 环境变量设置 ISSUELENS_AI_KEY）"
            : "当前未配置（100% 离线模式 + 支持一键复制给反重力订阅免费批改）";
        }
      }
      if (logoutRow) logoutRow.hidden = !cfg.authRequired;
    } catch {
      // ignore
    }
  };

  const runParse = async (useAI) => {
    const rawText = (rawInput?.value || "").trim();
    if (!rawText) {
      toast("请先在下方粘贴反重力或 Gemini 聊天内容");
      return;
    }
    if (busy) return;
    busy = true;
    if (statusEl) {
      statusEl.hidden = false;
      statusEl.textContent = useAI ? "正在调用可选 AI 模型提炼教材级 JSON（约 5–12 秒）..." : "正在离线智能拆解 Markdown 结构...";
    }
    try {
      const out = await apiPost("/api/chat/parse", {
        rawText,
        title: titleInput?.value || "",
        useAI,
      });
      structuredDraft = out.structured || null;
      if (structuredDraft?.title && titleInput && !titleInput.value.trim()) {
        titleInput.value = structuredDraft.title;
      }
      if (structuredDraft?.interviewFreq && freqSelect) {
        freqSelect.value = structuredDraft.interviewFreq;
      }
      renderPreview(structuredDraft);
      toast(useAI ? "✓ AI 教材级提炼完成，点击下方按钮立即入库" : "✓ 离线结构化解析完成");
    } catch (err) {
      toast(`解析提示：${err.message || "失败"}`);
    } finally {
      busy = false;
      if (statusEl) statusEl.hidden = true;
    }
  };

  const close = () => {
    if (!busy && !modal.hidden) {
      modal.hidden = true;
      lastFocus?.focus?.();
    }
  };

  const isOpen = () => !modal.hidden;

  const open = (opts = {}) => {
    lastFocus = document.activeElement;
    if (opts.prefillText !== undefined || opts.prefillTitle !== undefined) {
      structuredDraft = null;
      renderPreview(null);
      if (rawInput) rawInput.value = String(opts.prefillText || "");
      if (titleInput) titleInput.value = String(opts.prefillTitle || "");
    } else if (!opts.keepText) {
      structuredDraft = null;
      renderPreview(null);
      if (rawInput) rawInput.value = "";
      if (titleInput) titleInput.value = "";
    }
    populateSelects(opts.targetNodeId || "");
    setCapMode(opts.targetNodeId ? "append" : opts.mode || "new");
    setTab(opts.tab || "capture");
    if (opts.week || opts.tab === "sync") refreshWeeklyPdfPanel(opts.week || null);
    modal.hidden = false;
    setTimeout(() => (opts.tab === "settings" ? aiBaseInput?.focus() : rawInput?.focus()), 30);
  };

  rawInput?.addEventListener("input", () => {
    if (structuredDraft) {
      structuredDraft = null;
      renderPreview(null);
    }
  });

  tabBtns.forEach((b) => b.addEventListener("click", () => setTab(b.dataset.capTab)));
  modeBtns.forEach((b) => b.addEventListener("click", () => setCapMode(b.dataset.capMode)));
  modal.querySelector("#btn-close-capture")?.addEventListener("click", close);
  modal.querySelector("#btn-cancel-capture")?.addEventListener("click", close);
  modal.addEventListener("click", (e) => { if (e.target === modal) close(); });

  parseOfflineBtn?.addEventListener("click", () => runParse(false));
  parseAiBtn?.addEventListener("click", () => runParse(true));

  // Clipboard image paste directly inside Quick Capture textarea!
  rawInput?.addEventListener("paste", async (e) => {
    const items = e.clipboardData?.items;
    if (!items || !pasteImage) return;
    for (const item of items) {
      if (item.type && item.type.startsWith("image/")) {
        const file = item.getAsFile();
        if (!file) continue;
        e.preventDefault();
        toast("正在上传截图并插入速记...");
        try {
          const dataUrl = await new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(String(reader.result || ""));
            reader.onerror = () => reject(new Error("读取截图失败"));
            reader.readAsDataURL(file);
          });
          const url = await pasteImage(dataUrl);
          const md = `\n\n![聊天截图](${url})\n`;
          const s = rawInput.selectionStart ?? rawInput.value.length;
          const end = rawInput.selectionEnd ?? rawInput.value.length;
          rawInput.value = rawInput.value.slice(0, s) + md + rawInput.value.slice(end);
          structuredDraft = null;
          renderPreview(null);
          toast("✓ 截图已插入速记内容");
        } catch (err) {
          toast(`贴图失败：${err.message || "请重试"}`);
        }
        return;
      }
    }
  });

  modal.querySelector("#cap-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (busy) return;
    const rawMd = (rawInput?.value || "").trim();
    if (!rawMd && !structuredDraft) {
      toast("请粘贴反重力聊天内容后再入库");
      return;
    }
    busy = true;
    if (submitBtn) submitBtn.disabled = true;
    try {
      const payload = {
        ...(structuredDraft || {}),
        mode: capMode,
        rawMarkdown: rawMd,
        title: (titleInput?.value || "").trim() || structuredDraft?.title || "",
        chapterId: chapSelect?.value || "chap-4",
        targetNodeId: capMode === "append" ? targetSelect?.value || "" : "",
        interviewFreq: freqSelect?.value || "A",
      };
      const out = await apiPost("/api/ingest/rich", payload);
      modal.hidden = true;
      toast(`✓ ${out.message || "已成功同步到研习手账"}`);
      await onIngested?.(out.nodeId);
    } catch (err) {
      toast(`入库失败：${err.message || "请重试"}`);
    } finally {
      busy = false;
      if (submitBtn) submitBtn.disabled = false;
    }
  });

  settingsForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const body = {
        apiBase: aiBaseInput?.value || "",
        model: aiModelInput?.value || "",
      };
      const rawKey = (aiKeyInput?.value || "").trim();
      if (rawKey) body.apiKey = rawKey;
      const out = await apiPost("/api/settings", body);
      if (aiKeyInput) aiKeyInput.value = "";
      if (aiMaskEl) {
        aiMaskEl.textContent = out.configured
          ? `✓ 已保存本机 Key：${out.maskedKey}`
          : "已更新配置（当前未设置 Key）";
      }
      toast("✓ 可选 AI 配置已安全保存至本机 storage/secrets.json");
    } catch (err) {
      toast(`保存失败：${err.message || "请检查 URL"}`);
    }
  });

  modal.querySelector("#btn-clear-ai-key")?.addEventListener("click", async () => {
    try {
      await apiPost("/api/settings", { apiKey: "" });
      await loadSettings();
      toast("已清除本机 API Key，切回 100% 离线模式");
    } catch (err) {
      toast(`清除失败：${err.message || "请重试"}`);
    }
  });

  logoutBtn?.addEventListener("click", async () => {
    try {
      await apiPost("/api/auth/logout", {});
      modal.hidden = true;
      toast("已安全退出当前设备登录");
      await onLogout?.();
    } catch (err) {
      toast(`退出失败：${err.message || "请重试"}`);
    }
  });

  pdfWeekSelect?.addEventListener("change", () => refreshWeeklyPdfPanel(pdfWeekSelect.value));

  modal.querySelector("#btn-copy-weekly-pdf-prompt")?.addEventListener("click", async () => {
    refreshWeeklyPdfPanel(pdfWeekSelect?.value);
    const ok = await copyTextWithFallback(currentWeeklyPrompt);
    toast(ok ? "✓ 已复制该周 Gemini 专题 PDF 完整提示词 + 本周素材！直接粘进网页版 Gemini 即可" : "复制失败，请展开下方预览手动复制");
  });

  modal.querySelector("#btn-copy-skill-cmd")?.addEventListener("click", async () => {
    const sample = "把我们刚才聊的知识点整理成教材级笔记，用 issuelens-sync 技能存入我的 IssueLens 研习手账（自动归入对应周次或追加到已有节点）。";
    const ok = await copyTextWithFallback(sample);
    toast(ok ? "✓ 已复制反重力一键入库指令" : "复制失败，请手动选中上方指令");
  });

  return { open, close, isOpen };
}
