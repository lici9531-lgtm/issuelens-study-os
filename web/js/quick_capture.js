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

function weekRank(w) {
  const m = String(w || "").match(/W(\d+)/i);
  return m ? Number(m[1]) : 99;
}

export function isAlgorithmTopicNode(node) {
  if (!node) return false;
  const sec = String(node.section || "");
  const code = String(node.code || "");
  return sec.includes("算法专题") || code === "12.2.2";
}

function formatCooldownLabel(secRemaining) {
  const s = Math.max(0, Number(secRemaining || 0));
  const hrs = Math.ceil(s / 3600);
  if (hrs < 24) return `${Math.max(1, hrs)} 小时后`;
  const days = Math.floor(hrs / 24);
  const remH = hrs % 24;
  return remH >= 4 ? `${days} 天 ${remH} 小时后` : `${days} 天后`;
}

/**
 * Pick the truly next sequential mainline lesson:
 * - Skips paused LeetCode algorithm-topic nodes (replaced by daily Hot 100 interactive problem studio!).
 * - Advances IMMEDIATELY to the next `todo` lesson once you mark the current lesson `partial` (初过),
 *   so newly `partial` lessons enter their 48h SRS cooldown instead of blocking daily forward progress!
 * - Treats both `partial` and `mastered` as learned prerequisites.
 */
export function pickSequentialNextNode(nodes) {
  const all = (nodes || []).filter((n) => !isAlgorithmTopicNode(n));
  const todoNodes = all.filter((n) => n.status === "todo");
  const candidates = todoNodes.length > 0 ? todoNodes : all.filter((n) => n.status !== "mastered");
  if (!candidates.length) return all[0] || (nodes || [])[0] || null;

  const nodeMap = new Map((nodes || []).map((n) => [n.id, n]));
  const freqRank = { S: 0, A: 1, B: 2 };
  const isLearned = (st) => st === "partial" || st === "mastered";
  const isPrereqMet = (n) =>
    !Array.isArray(n.prerequisites) ||
    n.prerequisites.every((p) => {
      const pn = nodeMap.get(p.id);
      if (pn && isAlgorithmTopicNode(pn)) return true;
      return isLearned(pn?.status || p.status);
    });

  // Group by earliest week first
  const minWeek = Math.min(...candidates.map((n) => weekRank(n.week)));
  const sameWeek = candidates.filter((n) => weekRank(n.week) === minWeek);
  const regularInWeek = sameWeek.filter((n) => !n.isMarketGap);
  const pool = regularInWeek.length > 0 ? regularInWeek : sameWeek;

  const sorted = [...pool].sort((a, b) => {
    const pmDiff = Number(isPrereqMet(b)) - Number(isPrereqMet(a));
    if (pmDiff !== 0) return pmDiff;
    const fDiff = (freqRank[a.interviewFreq] ?? 2) - (freqRank[b.interviewFreq] ?? 2);
    if (fDiff !== 0) return fDiff;
    return String(a.code || "").localeCompare(String(b.code || ""), "zh-CN", { numeric: true });
  });

  // If the top pick has an unstarted (`todo`) non-paused prerequisite, surface that prerequisite first!
  const top = sorted[0];
  if (top && Array.isArray(top.prerequisites)) {
    const unmet = top.prerequisites
      .map((p) => nodeMap.get(p.id))
      .find((pn) => pn && !isAlgorithmTopicNode(pn) && !isLearned(pn.status));
    if (unmet) return unmet;
  }
  return top;
}

/**
 * Compute a scientifically ordered, honest Daily Study Plan:
 * - Pauses 27 LeetCode algorithm-topic chapters; replaces them with daily interactive Hot 100 practice!
 * - Newly marked `partial` (初过) nodes enter 48h SRS cooldown and never nag immediately.
 * - Step 1: Due SRS reviews only (`nextDueAt <= now`).
 * - Step 2: Next unstarted (`todo`) Backend / AI mainline lesson.
 * - Step 3: Today's 1 Hot 100 interactive problem (Animation + Python Code + LeetCode Link).
 */
export function renderDailyFocusHtml(appData) {
  const { nodes = [], weakNodeIds = [], srsReviews = {}, hot100 = {}, progress = {}, resolvedBlindspots = [] } = appData || {};
  const activeNodes = nodes.filter((n) => !isAlgorithmTopicNode(n));
  const pausedAlgoCount = nodes.length - activeNodes.length;
  const nodeMap = new Map(nodes.map((n) => [n.id, n]));
  const nowSec = Math.floor(Date.now() / 1000);
  const pace = localStorage.getItem("issuelens-daily-pace") === "full" ? "full" : "light";

  const hMap = hot100?.statusMap || {};
  const allHotProbs = (hot100?.weeks || []).flatMap((w) =>
    (w.problems || []).map((p) => ({ ...p, week: w.week, topic: w.topic }))
  );
  const nextHotProb =
    allHotProbs.find((p) => !hMap[p.id] || hMap[p.id] === "none") ||
    allHotProbs.find((p) => hMap[p.id] === "reviewed") ||
    allHotProbs[0] ||
    null;

  const reviewedHotList = Object.entries(hMap)
    .filter(([, st]) => st === "reviewed")
    .map(([id]) => id);
  const dueHotList = reviewedHotList.filter((id) => {
    const rec = srsReviews?.[id];
    return !rec || Number(rec.nextDueAt || 0) <= nowSec;
  });
  const openBlindspots = (progress?.blindspots || []).filter((b) => !resolvedBlindspots.includes(b.id));

  // Strictly due SRS nodes (`nextDueAt <= now` and already studied, excluding paused algo topics)
  const dueSrsEntries = Object.entries(srsReviews)
    .filter(([id, rec]) => {
      if (!rec || Number(rec.nextDueAt || 0) > nowSec) return false;
      const n = nodeMap.get(id);
      return Boolean(n && !isAlgorithmTopicNode(n) && n.status !== "todo");
    })
    .sort((a, b) => Number(a[1].nextDueAt || 0) - Number(b[1].nextDueAt || 0));
  const dueSrsIds = new Set(dueSrsEntries.map(([id]) => id));
  const dueSrsNodes = dueSrsEntries.map(([id]) => nodeMap.get(id));

  // Legacy `partial` nodes without any SRS timestamp still qualify as due; ones with future `nextDueAt` stay in cooldown!
  const dueLegacyPartialNodes = activeNodes
    .filter((n) => {
      if (n.status !== "partial" || dueSrsIds.has(n.id)) return false;
      const rec = srsReviews?.[n.id];
      return !rec || Number(rec.nextDueAt || 0) <= nowSec;
    })
    .sort((a, b) => weekRank(a.week) - weekRank(b.week));

  const upcomingCooling = Object.entries(srsReviews)
    .filter(([id, rec]) => {
      if (!rec || Number(rec.nextDueAt || 0) <= nowSec) return false;
      const n = nodeMap.get(id);
      return Boolean((n && !isAlgorithmTopicNode(n) && n.status !== "todo") || (rec.kind === "hot100" && hMap[id] === "reviewed"));
    })
    .sort((a, b) => Number(a[1].nextDueAt || 0) - Number(b[1].nextDueAt || 0));

  const mainlinePick = pickSequentialNextNode(nodes);
  const activeWeekNum = mainlinePick ? weekRank(mainlinePick.week) : 1;
  const activeWeekLabel = mainlinePick?.week || "W01";

  // Earlier + current-week real unmastered count (excluding paused algorithm-topic chapters!)
  const backlogNodes = activeNodes
    .filter((n) => n.status !== "mastered" && weekRank(n.week) <= Math.max(3, activeWeekNum))
    .sort((a, b) => weekRank(a.week) - weekRank(b.week));

  // Step 1: Clear ONLY genuinely due reviews (due SRS -> due Hot 100 -> legacy partial without timer -> calm cooldown status)
  const totalDueNodes = dueSrsNodes.length + dueLegacyPartialNodes.length;
  let step1;
  if (dueSrsNodes.length > 0) {
    const n = dueSrsNodes[0];
    const rec = srsReviews[n.id] || {};
    const stageLbl = Number(rec.intervalHours || 48) <= 24 ? "24h 抢救复测" : `${Math.round(Number(rec.intervalHours || 48) / 24)} 天间隔到期`;
    step1 = {
      kicker: `STEP 01 · 到期复测（共 ${totalDueNodes} 项 · ${stageLbl}）`,
      title: `${n.week} ${n.code} ${n.title}`,
      sub: "已到科学遗忘临界点：合上正文口述核心要点，过关自动升真过关并拉长间隔",
      cta: "立即盲测复盘 →",
      actionAttr: `data-df-note="${escapeHtml(n.id)}"`,
      tone: "amber",
    };
  } else if (dueHotList.length > 0) {
    step1 = {
      kicker: `STEP 01 · 算法盲敲到期（共 ${dueHotList.length} 题）`,
      title: dueHotList[0],
      sub: `48h 冷却已满的 ${dueHotList.length} 道题，打开精讲室合上代码先盲敲，再对照动画复盘`,
      cta: "打开此题盲敲复盘 →",
      actionAttr: `data-df-hot100-prob="${escapeHtml(dueHotList[0])}"`,
      tone: "amber",
    };
  } else if (dueLegacyPartialNodes.length > 0) {
    const n = dueLegacyPartialNodes[0];
    step1 = {
      kicker: `STEP 01 · 初过待复测（共 ${dueLegacyPartialNodes.length} 篇）`,
      title: `${n.week} ${n.code} ${n.title}`,
      sub: "早期标记「初过」的知识点尚未盲测过关，口述核对后自动拉长至 7 天复习",
      cta: "复测过关 →",
      actionAttr: `data-df-note="${escapeHtml(n.id)}"`,
      tone: "amber",
    };
  } else {
    const nextItem = upcomingCooling[0];
    const nextNode = nextItem ? nodeMap.get(nextItem[0]) : null;
    const nextWhen = nextItem ? formatCooldownLabel(Number(nextItem[1].nextDueAt || 0) - nowSec) : "";
    const nextLabel = nextNode ? `${nextNode.week} ${nextNode.code}` : nextItem ? nextItem[0] : "";
    step1 = {
      kicker: upcomingCooling.length > 0 ? `STEP 01 · 复测冷却中（${upcomingCooling.length} 项排期中）` : "STEP 01 · 到期复测已清零",
      title: upcomingCooling.length > 0 ? "今日暂无到期复测，安心推进新课 ✓" : "太棒了！前面无到期复测与盲敲欠账",
      sub:
        upcomingCooling.length > 0
          ? `初过内容正按 48h→7d→15d→30d 科学沉淀，下一项「${nextLabel}」将在 ${nextWhen} 提醒`
          : "今天可以直接推进后端/AI 主线新课，学完点「初过」即自动进入 48h 冷却排期",
      cta: "去刷题馆看看 →",
      actionAttr: 'data-df-view="hot100"',
      tone: "sage",
    };
  }

  // Step 2: Strict chronological next unstarted (`todo`) Backend / AI mainline lesson (Algorithm topics paused!)
  const unmetPrereq = (mainlinePick?.prerequisites || []).find((p) => {
    const pn = nodeMap.get(p.id);
    if (pn && isAlgorithmTopicNode(pn)) return false;
    const st = pn?.status || p.status;
    return st !== "partial" && st !== "mastered";
  });
  const step2 = mainlinePick
    ? {
        kicker: `STEP 02 · 后端/AI 主线 ${mainlinePick.week}（已跳过算法专题）`,
        title: `${mainlinePick.week} ${mainlinePick.code} ${mainlinePick.title}`,
        sub: unmetPrereq
          ? `建议先看前置 ${unmetPrereq.code}；进页默认「小白启蒙」先用 12 岁大白话看懂`
          : mainlinePick.status === "todo"
            ? "未学新课：看图解 + 必背重点后点「初过」立刻切下一节，48h 后自动提醒复测"
            : "主线新课已全部初过，继续把剩余节点逐篇升级为真过关",
        cta: mainlinePick.status === "todo" ? "用 12 岁白话开读 →" : "继续攻克 →",
        actionAttr: `data-df-note="${escapeHtml(mainlinePick.id)}"`,
        tone: "cobalt",
      }
    : null;

  // Step 3: Daily 1 Hot 100 Algorithm Problem (Interactive Animation + Python Code + LeetCode Link!)
  const weakCnt = weakNodeIds.length;
  const step3 = nextHotProb
    ? {
        kicker: `STEP 03 · 每日 1 道算法题（动画 + Python 精讲）`,
        title: `${nextHotProb.week} · ${nextHotProb.label}`,
        sub: `专题：${nextHotProb.topic} · 含逐步动画演示、实际 Python 代码讲解、力扣直达与相似题举一反三`,
        cta: "看动画 + Python 精讲 →",
        actionAttr: `data-df-hot100-prob="${escapeHtml(nextHotProb.id)}"`,
        tone: "sage",
      }
    : {
        kicker: "STEP 03 · 5 MIN · 费曼开口验收",
        title: weakCnt > 0 ? `消灭 ${weakCnt} 项模面薄弱雷达` : "开启 1 轮 3 分钟模拟面试官",
        sub: "用「能给 12 岁孩子讲懂」的标准检验今天刚学的 1 节",
        cta: "开始抽考 →",
        actionAttr: 'data-df-view="mock"',
        tone: "sage",
      };

  const sMastered = activeNodes.filter((n) => n.interviewFreq === "S" && n.status === "mastered").length;
  const sTotal = Math.max(1, activeNodes.filter((n) => n.interviewFreq === "S").length);

  // Full 2.5h Mode extra backlog breakdown pills so user sees EVERY earlier gap transparently!
  const backlogPreview = backlogNodes.slice(0, 6);

  return `
    <section class="daily-focus-strip reveal-on-scroll" id="daily-focus-strip" aria-label="科学顺序每日学习计划">
      <div class="df-head">
        <div>
          <span class="eyebrow mono" style="margin-bottom:3px;">SEQUENTIAL STUDY PLAN · 后端/AI 主线 + 每日 1 题动画刷题</span>
          <h2 class="df-title">今日科学学习路径（当前主线锚定 ${escapeHtml(activeWeekLabel)}）</h2>
        </div>
        <div class="df-meta mono">
          <div class="df-pace-seg" role="group" aria-label="学习节奏切换">
            <button type="button" class="${pace === "light" ? "active" : ""}" data-df-pace="light" aria-pressed="${pace === "light" ? "true" : "false"}">轻量 30min</button>
            <button type="button" class="${pace === "full" ? "active" : ""}" data-df-pace="full" aria-pressed="${pace === "full" ? "true" : "false"}">完整 2.5h</button>
          </div>
          <span>S 级必考 <strong style="color:var(--sage);">${sMastered}/${sTotal}</strong></span>
          <button type="button" class="pill-action" id="df-open-capture">记笔记 (⌘J)</button>
        </div>
      </div>

      <!-- Honest Backlog Bar: Never hide earlier unfinished work! -->
      <div class="df-backlog-bar mono">
        <span class="df-backlog-label">进度速览：</span>
        <span>后端/AI 未过关 <strong>${backlogNodes.length}</strong> 篇</span>
        <span>·</span>
        <span>算法专题已暂缓 <strong>${pausedAlgoCount}</strong> 节（改在 Hot 100 刷题学）</span>
        <span>·</span>
        <span>待销账错题 <strong>${openBlindspots.length}</strong> 条</span>
        ${
          backlogPreview.length > 0
            ? `<details class="df-backlog-details">
                 <summary>展开清单</summary>
                 <div class="df-backlog-pills">
                   ${backlogPreview
                     .map(
                       (n) =>
                         `<button type="button" class="df-backlog-pill" data-df-note="${escapeHtml(n.id)}">${escapeHtml(n.week)} ${escapeHtml(n.code)} ${escapeHtml(n.title.slice(0, 18))}${n.title.length > 18 ? "…" : ""}</button>`
                     )
                     .join("")}
                   ${backlogNodes.length > 6 ? `<button type="button" class="df-backlog-pill more" data-df-view="handbook">查看全部 ${backlogNodes.length} 篇 →</button>` : ""}
                 </div>
               </details>`
            : ""
        }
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

      ${
        pace === "full"
          ? `<div class="df-full-schedule mono">
               <span>今日 2.5h 分配建议：</span>
               <span>① 工程实战 <strong>1.5h</strong>（围绕 ${escapeHtml(activeWeekLabel)} 写代码跑通）</span>
               <span>·</span>
               <span>② 算法盲敲 <strong>40m</strong>（优先清 ${reviewedHotList.length} 道黄灯题）</span>
               <span>·</span>
               <span>③ 费曼复述 <strong>20m</strong>（用 12 岁大白话讲透今日 1 节）</span>
             </div>`
          : ""
      }
    </section>
  `;
}

/**
 * Build a Feynman 12-Year-Old Beginner-to-Expert Interactive Tutor Prompt
 * (teaches step-by-step from 0 jargon -> tiny example -> real terms -> IssueLens mastery!).
 */
export function buildFeynmanKidTutorPrompt(node, opts = {}) {
  const rich = node?.rich || {};
  const closingStep = opts.acpReadOnly
    ? `第 4 步验收完后，帮我用极简结构化笔记总结我刚才用大白话复述出的核心收获（当前为只读纯聊天教学模式，请勿调用文件或命令工具，我会点底部按钮一键存回节点 ${node.id}）。`
    : `第 4 步验收完后，如果我提出新的好类比或踩坑点，请调用 issuelens-sync 技能以 mode="append" 帮我追加存回节点 ${node.id}。`;
  return [
    `请你扮演世界上最会讲课的费曼式导师，把我当成一个聪明但零基础的 **12 岁孩子**，目标是用最容易听懂的方式，一步步把我教成【${node.week} ${node.code} ${node.title}】这个知识点的真正专家！`,
    `请严格遵守以下 4 步教学节奏（**每次只讲 1 步，讲完停下来问我“听懂了吗 / 猜猜下一步会发生什么”，等我回复后再进下一步，绝不一次倒一堆大字！**）：`,
    `1. **第 1 步 · 0 黑话生活类比**：完全禁止出现任何未解释的英文缩写或专业术语！先用一个 12 岁孩子一听就笑出来的日常生活故事，讲清“为什么需要这个东西、没有它会出什么糗事”。`,
    `2. **第 2 步 · 3 行小数字眼见为实**：举一个只有 3–4 行的小数字或小表格例子，带着我亲手算一遍/推一遍，让我真正“看见”它是怎么工作的。`,
    `3. **第 3 步 · 专业黑话对号入座**：把刚才生活故事里的角色，和真实工程/面试里的英文专业名词一一连线（告诉我“哦！原来刚才的草稿纸就是 Redo Log！”）。`,
    `4. **第 4 步 · 跃迁到 IssueLens 专家级 & 费曼反讲**：带我扫一眼 1 个真实生产翻车代码，然后让我用自己的大白话复述给你听，你帮我打分并补全最后一块拼图。`,
    rich.kidAnalogy ? `（背景参考：本节核心画面可围绕「${rich.kidAnalogy.slice(0, 80)}…」展开或换更生动的新比喻）` : "",
    closingStep,
    `现在请开始**第 1 步（0 黑话生活类比）**吧！`,
  ]
    .filter(Boolean)
    .join("\n");
}

/**
 * Build a ready-to-paste Antigravity 3-round grilling prompt for any study node
 * (zero extra API cost — runs natively on the user's Antigravity subscription!).
 */
export function buildAntigravityGrillPrompt(node, opts = {}) {
  const rich = node?.rich || {};
  const freq = node?.interviewFreq || "A";
  const secTopics = (rich.deepSections || [])
    .map((s) => String(s?.title || "").replace(/^[①②③④⑤⑥⑦⑧\d.\s]+/, "").trim())
    .filter(Boolean)
    .slice(0, 5)
    .join(" / ");
  const takeaways = (rich.coreTakeaways || [])
    .map((s) => String(s || "").replace(/\*\*/g, "").trim())
    .filter(Boolean)
    .slice(0, 5)
    .join("；");
  const kps = (rich.interviewTree || [])
    .flatMap((t) => t.keyPoints || [])
    .slice(0, 8)
    .join(" / ");
  const closingStep = opts.acpReadOnly
    ? `4. **< 70 分自动大白话补课（核心铁律）**：3 轮结束后按 0–100 分打分。只要总分 **< 70 分**（或任一轮出现核心概念模糊），绝不只列扣分点就结束！请**当场自动切回「12 岁零基础费曼私教」**，把每一个我答错/没答透的概念用「0 黑话生活类比 + 3 行小例子 + 我刚才为什么容易想错」讲透，并用简洁结构化 Markdown 总结（当前为只读纯聊天模式，请勿调用文件或命令工具，我会点底部按钮一键沉淀回节点 ${node.id}）。`
    : `4. **< 70 分自动大白话补课 + 同步入库（核心铁律）**：3 轮结束后按 0–100 分打分。只要总分 **< 70 分**（或任一轮答偏），绝不只列冷冰冰的扣分清单！请**立刻自动切回「12 岁零基础费曼私教」**，把每一个我答错/漏掉的概念用「0 黑话生活类比 + 3 行小例子 + 为什么容易想错」彻底讲透，并调用 \`issuelens-sync\` 技能以 \`mode="append"\` 把这份**通俗补课讲解 + 正反代码对照 + 3 道复测 Q&A** 同步写回节点 \`${node.id}\`（自动排入 48h 间隔复习）！`;
  return [
    `请你扮演字节跳动/腾讯 2026 届「后端 + AI Agent 应用实习」一面/二面面试官，针对知识点【${node.week} ${node.code} ${node.title}】（${freq} 级考频）对我做严格的 3 轮递进拷打：`,
    `1. **考教一致 & 严禁超纲串台（最高铁律）**：你的 3 轮问题必须 **100% 严格限定** 在本节已讲授的模块（${secTopics || node.title}）、本节必背重点（${takeaways || rich.intuition || node.title}）与参考采分点（${kps || "底层原理 / 生产排坑 / 量化权衡"}）之内！**严禁**拿本节未讲过的兄弟章节概念、冷门框架或未学过的名词突袭我；若我指出某概念本节未学过，请立刻换回本节已学范围。每次只问 1 题，等我作答后再挑刺并追问下一层，不一次性剧透答案；`,
    `2. **由浅入深**：第 1 轮考本节核心直觉与主机制，第 2 轮考本节讲过的典型踩坑与边界条件，第 3 轮结合 IssueLens 项目追问本节落地方案；`,
    `3. 如果我在某一轮卡住说“没学透/不确定”，先给一个 1 句话生活小提示引导我想，而不是直接甩一堆术语；`,
    closingStep,
    `现在请出第 1 题。`,
  ].join("\n");
}

export function buildAntigravityMockGradePrompt(q, draft, opts = {}) {
  const closingLine = opts.acpReadOnly
    ? `请指出我漏掉的核心采分点或逻辑漏洞并给出 0–100 分；**若得分 < 70，请顺手用 12 岁大白话生活类比把漏掉的点当场讲懂**，再追问 1 道二面深挖题（当前为只读纯聊天模式，请勿调用文件或命令工具，我会点底部按钮一键沉淀）。`
    : `请指出我漏掉的核心采分点或逻辑漏洞并给出 0–100 分；**若得分 < 70，请自动用 12 岁大白话生活类比 + 3 行小例子把漏掉的概念当场讲透**，再追问 1 道二面深挖题，并用 \`issuelens-sync\` 技能把补课要点追加到节点 \`${q.nodeId}\`！`;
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
