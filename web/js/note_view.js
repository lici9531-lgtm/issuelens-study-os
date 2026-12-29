/**
 * IssueLens 研习手账 V3 — Milestone 3 Cinematic Split-Screen Scrollytelling Reader
 * Apple Editorial × Stripe Press × Brilliant.org 「图随文动」体验:
 * - Sticky Sub-Bar with 1-Click Split-Screen ("分屏图随文动") ↔ Single-Column ("专注单栏") toggle
 * - Left Sticky Visual Theater (46% width) morphing via scroll-spy across 5 live channels:
 *   1) Playable 4-Step Animated Visual Stepper (13 bespoke SVG engines)
 *   2) HD Infographics Carousel + Fullscreen Lightbox + Vector Diagram
 *   3) Interactive ❌/✅ Red-Green Code Diff Inspector
 *   4) Math Derivation + Clickable Line-by-Line EXPLAIN Spotlight
 *   5) 3-Tier Interview Boss-Fight Live HUD
 * - Right Textbook Monograph (54% width) rendering 100% of V3 deep schema:
 *   storyIntro, intuition, realImages, deepSections, comparison, side-by-side codeDiff,
 *   mathBox, projectAnchor, codeExample + codeOutput + interactive explainLines,
 *   no-spoiler blindDrill, inline Lab, progressive-unlock 3-tier interviewTree,
 *   interviewStandard, interviewQA, and persistent Feynman notepad.
 */

import { renderConceptDiagram } from "./diagrams.js";
import { mountSingleLab, stopLabAnimations } from "./labs.js";
import { highlightCode } from "./highlighter.js";
import { buildAntigravityGrillPrompt, buildFeynmanKidTutorPrompt, copyTextWithFallback } from "./quick_capture.js";
import { mountStepperWidget, cleanupSteppers } from "./steppers.js";
import { escapeHtml } from "./utils.js";
import { annotateGlossaryInContainer, initGlossaryPopover } from "./glossary.js";

let activeScrollCleanup = null;

export function cleanupNoteReader() {
  cleanupSteppers();
  if (typeof activeScrollCleanup === "function") {
    activeScrollCleanup();
    activeScrollCleanup = null;
  }
  const bar = document.getElementById("note-reading-progress");
  if (bar) bar.remove();
}

function isSafeAssetUrl(url) {
  const u = String(url || "").trim();
  if (!u || /\.\.|[\s"'<>]/.test(u)) return false;
  return /^(\/api\/asset\?path=|\.\/assets\/|assets\/)/.test(u);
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

function cleanZhTitle(s) {
  return String(s || "").replace(/([、，。；：！？])\s+/g, "$1");
}

function renderParagraphs(text) {
  const blocks = String(text || "")
    .replace(/\r\n/g, "\n")
    .split(/\n{2,}/)
    .map((b) => b.trim())
    .filter(Boolean);
  if (blocks.length === 0) return "";
  return blocks
    .map((b) => {
      // Auto-break dense inline ① ② ③ ④ walls into crisp scannable editorial list items
      // while properly balancing any **...** bold markup spanning across the circled items!
      if (b.includes("①") && b.includes("②")) {
        const parts = b.split(/(?=[①②③④⑤⑥⑦⑧])/).map((p) => p.trim()).filter(Boolean);
        let lead = parts[0] && !/^[①②③④⑤⑥⑦⑧]/.test(parts[0]) ? parts.shift() : "";
        let inBold = false;
        const countStars = (s) => (s.match(/\*\*/g) || []).length;
        if (lead) {
          if (countStars(lead) % 2 === 1) {
            // Bold opened right before ① (e.g. `治理四招 = **① ...**`) -> strip dangling ** from lead & apply inside items
            lead = lead.replace(/\*\*\s*$/, "").trim();
            if (countStars(lead) % 2 === 1) lead += "**";
            inBold = true;
          }
        }
        const listHtml = `<ul class="editorial-enum-list">${parts
          .map((item) => {
            const sym = item.slice(0, 1);
            let rest = item.slice(1).replace(/^[、.\s]+/, "");
            const stars = countStars(rest);
            if (inBold) {
              if (stars % 2 === 1) {
                // Closing ** is inside this item -> wrap from start up to that closing **
                rest = `**${rest}`;
                inBold = false;
              } else {
                // Entire item sits inside the spanning bold block -> render cleanly without unbalanced **
                rest = `**${rest}**`;
              }
            } else if (stars % 2 === 1) {
              rest = `${rest}**`;
              inBold = true;
            }
            // Strip any stray empty **** or dangling unbalanced ** safety net
            rest = rest.replace(/\*\*\*\*/g, "").replace(/^\*\*\s*$/, "");
            return `<li><span class="enum-sym mono">${escapeHtml(sym)}</span><span>${fmtRichText(rest)}</span></li>`;
          })
          .join("")}</ul>`;
        return `${lead ? `<p>${fmtRichText(lead)}</p>` : ""}${listHtml}`;
      }
      return `<p>${fmtRichText(b).replace(/\n/g, "<br/>")}</p>`;
    })
    .join("");
}

function resolveRealImageSrc(img) {
  if (!img || !img.path) return "";
  if (img.type === "desktop") {
    return `/api/asset?path=${encodeURIComponent(img.path)}`;
  }
  const p = String(img.path).trim();
  return isSafeAssetUrl(p) ? p : "";
}

function cleanSectionTitle(s) {
  return String(s || "").replace(/`([^`]+)`/g, "$1");
}

function stripInlineMd(s) {
  return String(s || "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/`([^`]+)`/g, "$1");
}

function cleanDiffHeading(raw, fallback) {
  const cleaned = String(raw || "")
    .trim()
    .replace(/^[❌✅✕✓]\s*/, "")
    .replace(/^(?:翻车写法|生产级写法|生产写法)[：:]\s*/, "")
    .trim();
  return cleaned || fallback;
}

function tagTone(tag) {
  const t = String(tag || "").toUpperCase();
  if (t === "OK" || t === "FAST" || t === "HIT") return "sage";
  if (t === "WARN" || t === "WAIT") return "amber";
  if (t === "ERR" || t === "MISS" || t === "SLOW" || t === "BUG") return "rose";
  return "cobalt";
}

export function renderStudyNote(container, node, allNodes, actions) {
  stopLabAnimations();
  cleanupNoteReader();

  const rich = node.rich || {};
  const sameChapNodes = allNodes.filter((n) => n.chapterId === node.chapterId);
  const idxInChap = sameChapNodes.findIndex((n) => n.id === node.id);
  const prevNode = idxInChap > 0 ? sameChapNodes[idxInChap - 1] : null;
  const nextNode = idxInChap >= 0 && idxInChap < sameChapNodes.length - 1 ? sameChapNodes[idxInChap + 1] : null;

  const realImgs = (rich.realImages || [])
    .map((img) => ({ src: resolveRealImageSrc(img), caption: img.caption || "原理图解" }))
    .filter((img) => Boolean(img.src));
  const hasRealImgs = realImgs.length > 0;
  const deepSections = rich.deepSections || rich.keyPoints || [];
  const stepper = rich.visualStepper || null;
  const codeDiff = rich.codeDiff || null;
  const mathBox = rich.mathBox || null;
  const explainLines = Array.isArray(rich.explainLines) ? rich.explainLines : [];
  const interviewTree = Array.isArray(rich.interviewTree) ? rich.interviewTree : [];
  const interviewStd = Array.isArray(rich.interviewStandard)
    ? rich.interviewStandard.filter(Boolean)
    : rich.interviewStandard
      ? [rich.interviewStandard]
      : [];
  const interviewQA = rich.interviewQA || [];
  const blindDrill = rich.blindDrill || null;
  const readingMin = rich.readingMin || Math.max(5, Math.min(18, Math.round(deepSections.length * 2.2)));

  // Reader mode preference ("split" vs "focus")
  let readerMode = localStorage.getItem("issuelens-reader-mode") === "focus" ? "focus" : "split";

  // Left Sticky Visual Stage: PURE VISUAL ONLY — default to HD Infographic FIRST so every node opens visually!
  const hasStepper = Boolean(stepper && Array.isArray(stepper.steps) && stepper.steps.length > 0);
  const stageChannels = [];
  if (hasRealImgs) {
    stageChannels.push({ id: "media", label: realImgs.length > 1 ? `高清图解 (${realImgs.length})` : "高清图解" });
    if (hasStepper) stageChannels.push({ id: "stepper", label: "交互步进" });
  } else {
    if (hasStepper) stageChannels.push({ id: "stepper", label: "交互步进" });
    stageChannels.push({ id: "media", label: "概念图解" });
  }

  const detectStepMeta = (sec, idx) => {
    const t = String(sec?.title || "");
    if (/坑|避坑|反例|死穴|陷阱|翻车|误区|泄露|防线|拦截|安全|限流/.test(t)) {
      return { tone: "pitfall", label: "高频避坑" };
    }
    if (/实战|落地|项目|工程|演进|调优|部署|排障|复盘|面试|扩容/.test(t)) {
      return { tone: "practice", label: "工程落地" };
    }
    if (idx === 0 || /痛点|直觉|为什么|本质|场景|对比/.test(t)) {
      return { tone: "intuition", label: "痛点直觉" };
    }
    return { tone: "mechanism", label: "核心机制" };
  };

  const renderInlineFigure = (img, extraCls = "") => `
    <figure class="editorial-inline-figure ${extraCls}">
      <div class="editorial-fig-frame">
        <img
          class="real-diagram-img"
          src="${escapeHtml(img.src)}"
          alt="${escapeHtml(img.caption)}"
          loading="lazy"
          tabindex="0"
          role="button"
          aria-label="放大查看：${escapeHtml(img.caption)}"
          data-zoom-src="${escapeHtml(img.src)}"
          data-zoom-cap="${escapeHtml(img.caption)}"
        />
        <button type="button" class="editorial-fig-zoom mono" data-zoom-src="${escapeHtml(img.src)}" data-zoom-cap="${escapeHtml(img.caption)}">放大看图 ↗</button>
      </div>
      <figcaption>${escapeHtml(img.caption)}</figcaption>
    </figure>`;

  const pickCue = (preferred) => (stageChannels.some((c) => c.id === preferred) ? preferred : stageChannels[0]?.id || "media");
  const hasDeepContent = deepSections.length > 0 || Boolean(rich.comparison && Array.isArray(rich.comparison.headers) && Array.isArray(rich.comparison.rows));
  const hasCodePhase = Boolean(codeDiff || rich.codeExample || explainLines.length > 0 || blindDrill || node.labId);

  // Unified 3-Phase Reading Tabs (Numbered 1-2-3 so the learning order is unmistakable!)
  const phaseTabs = [
    { id: "core", label: "① 先看懂原理" },
    ...(hasCodePhase ? [{ id: "code", label: "② 看代码避坑" }] : []),
    { id: "interview", label: hasCodePhase ? "③ 面试验收 & 笔记" : "② 面试验收 & 笔记" },
  ];
  let activePhase = "core"; // core | code | interview | all

  // Mount top reading progress bar inside body
  const progTrack = document.createElement("div");
  progTrack.id = "note-reading-progress";
  progTrack.className = "reading-progress-track";
  progTrack.innerHTML = `<div class="reading-progress-fill" id="note-reading-fill"></div>`;
  document.body.appendChild(progTrack);

  const cleanChap = String(node.chapterTitle || "").replace(/^(第\s*\d+\s*章)\s*/, "$1 ");
  const eyebrowParts = [
    `${node.week} · ${node.code}`,
    `约 ${readingMin} min`,
    rich.sourceBadge && !/^IssueLens/i.test(rich.sourceBadge) ? rich.sourceBadge : "",
  ].filter(Boolean);

  // Dual-Perspective Learner Mode ("kid" = 12-year-old beginner on-ramp, "pro" = expert fast review)
  const savedLearner = localStorage.getItem("issuelens-learner-mode");
  let learnerMode =
    savedLearner === "kid" || savedLearner === "pro"
      ? savedLearner
      : node.status === "mastered"
        ? "pro"
        : "kid";

  const prereqs = Array.isArray(node.prerequisites) ? node.prerequisites : [];
  const unmetPrereqs = prereqs.filter((p) => p.status !== "mastered");
  const isUnlearned = node.status === "todo";
  const hasAcp = Boolean(actions.isAcpAvailable?.());

  // Local interactive states for Left Stage & 3-Tier Boss-Fight
  let activeChannel = stageChannels[0]?.id || "media";
  let manualPin = false;
  let activeMediaIdx = 0;
  let activeExplainIdx = 0;
  let unlockedTierCount = 1;
  const revealedTiers = new Set();

  container.innerHTML = `
    <!-- Non-Sticky Calm Top Bar (scrolls away cleanly so only Topnav + Phase Tab stay sticky = 106px!) -->
    <div class="note-sticky-bar is-nonsticky">
      <div class="note-sticky-left">
        <button type="button" class="note-back-btn" id="btn-note-back">← 课程</button>
        <span class="note-crumb mono" title="${escapeHtml(`${node.week} · ${cleanChap} · ${node.code}`)}">${escapeHtml(node.week)} · ${escapeHtml(cleanChap)}</span>
      </div>

      <div class="note-sticky-right">
        <div class="mastery-seg" id="note-mastery-seg" role="group" aria-label="掌握度切换">
          <button type="button" data-st="todo" aria-pressed="${node.status === "todo" ? "true" : "false"}" class="${node.status === "todo" ? "active" : ""}">待学</button>
          <button type="button" data-st="partial" aria-pressed="${node.status === "partial" ? "true" : "false"}" class="${node.status === "partial" ? "active" : ""}">初过</button>
          <button type="button" data-st="mastered" aria-pressed="${node.status === "mastered" ? "true" : "false"}" class="${node.status === "mastered" ? "active" : ""}">真过关</button>
        </div>
        ${
          isUnlearned
            ? `<button type="button" class="note-acp-pill tutor-pill mono" id="${hasAcp ? "btn-note-acp-tutor" : "btn-note-tutor-prompt-top"}" title="让 AI 把你当 12 岁孩子从 0 黑话讲到专家级">🎓 小白私教</button>`
            : `<button type="button" class="note-acp-pill mono" id="${hasAcp ? "btn-note-acp-grill" : "btn-note-grill-prompt-top"}" title="开启大厂 3 轮递进拷打验收">✦ 3轮拷打</button>`
        }
        <details class="note-more-menu" id="note-more-menu">
          <summary class="note-more-btn" aria-label="更多学习操作" title="小白私教、拷打 Prompt、追加笔记与补充资料">···</summary>
          <div class="note-more-pop">
            ${hasAcp ? `<button type="button" id="btn-note-acp-tutor-menu">🎓 本机反重力 · 12岁小白私教</button>` : ""}
            <button type="button" id="btn-note-tutor-prompt">复制「12岁小白 → 专家」教学 Prompt</button>
            ${hasAcp ? `<button type="button" id="btn-note-acp-grill-menu">✦ 本机反重力 · 3轮面试拷打</button>` : ""}
            <button type="button" id="btn-note-grill-prompt">复制「3 轮大厂面试拷打」Prompt</button>
            <button type="button" id="btn-note-append-chat">+ 追加聊天笔记到此节</button>
            <button type="button" id="btn-sticky-import">导入 PDF / MD 补充资料</button>
          </div>
        </details>
      </div>
    </div>

    <!-- UNIFIED ROCK-STEADY NOTE CONTAINER (Zero horizontal jump across Tab 1 / Tab 2 / Tab 3!) -->
    <div class="note-page-wrap ${readerMode === "focus" ? "focus-mode" : ""} learner-${learnerMode}" id="scrolly-shell">
      <!-- 3-SECOND ANCHOR HEADER: Quiet Eyebrow + Perspective Toggle -> H1 -> Prereq Hint -> 12yo Starter / TL;DR -> Gold Script -->
      <header class="note-hero unified-note-hero" data-stage-cue="${pickCue(hasRealImgs ? "media" : "stepper")}">
        <div class="note-eyebrow-row">
          <div class="note-eyebrow-line mono" style="margin-bottom:0;">
            <span>${escapeHtml(eyebrowParts.join(" · "))}</span>
            ${node.interviewFreq === "S" ? `<span class="eyebrow-s-pill">S 级必考</span>` : ""}
            ${node.isMarketGap ? `<span class="eyebrow-gap-pill">2026 真题</span>` : ""}
          </div>
          <div class="learner-mode-seg mono" id="note-learner-seg" role="group" aria-label="讲解深度视角切换">
            <button type="button" data-learner-mode="kid" aria-pressed="${learnerMode === "kid" ? "true" : "false"}" class="${learnerMode === "kid" ? "active" : ""}" title="先看 12 岁 0 黑话大白话类比 + 3 行小例子">小白启蒙</button>
            <button type="button" data-learner-mode="pro" aria-pressed="${learnerMode === "pro" ? "true" : "false"}" class="${learnerMode === "pro" ? "active" : ""}" title="折叠白话类比，直奔 5 秒直觉与面试考纲">专家速通</button>
          </div>
        </div>
        <h1 class="note-h1">${escapeHtml(cleanZhTitle(node.title))}</h1>

        ${
          unmetPrereqs.length > 0
            ? `<div class="prereq-strip mono">
                 <span class="prereq-lbl">建议先懂前置：</span>
                 ${unmetPrereqs
                   .map(
                     (p) =>
                       `<button type="button" class="prereq-chip" data-jump="${escapeHtml(p.id)}">${escapeHtml(p.week)} ${escapeHtml(p.code)} ${escapeHtml(cleanZhTitle(p.title).slice(0, 16))}${p.title.length > 16 ? "…" : ""} →</button>`
                   )
                   .join("")}
               </div>`
            : ""
        }

        ${
          rich.kidAnalogy
            ? `<div class="feynman-kid-stage" id="feynman-kid-stage" ${learnerMode === "pro" ? "hidden" : ""}>
                 <div class="feynman-kid-head">
                   <span class="feynman-kicker mono">第 1 阶 · 12 岁 0 黑话秒懂</span>
                   <span class="feynman-gloss-tip mono">带虚线的术语鼠标指上去就能看白话注释</span>
                 </div>
                 <div class="feynman-kid-body">${renderParagraphs(rich.kidAnalogy)}</div>
                 ${
                   rich.tinyExample
                     ? `<div class="feynman-tiny-box">
                          <div class="feynman-tiny-lbl mono">第 2 阶 · 3 行小数字眼见为实</div>
                          <div class="feynman-tiny-body">${renderParagraphs(rich.tinyExample)}</div>
                        </div>`
                     : ""
                 }
               </div>
               <details class="feynman-kid-collapsed" id="feynman-kid-collapsed" ${learnerMode === "pro" ? "" : "hidden"}>
                 <summary class="mono">12 岁大白话类比与 3 行小例子</summary>
                 <div class="feynman-kid-body" style="padding:10px 14px 12px;">
                   ${renderParagraphs(rich.kidAnalogy)}
                   ${rich.tinyExample ? `<div class="feynman-tiny-box" style="margin-top:10px;"><div class="feynman-tiny-lbl mono">3 行小数字眼见为实</div><div class="feynman-tiny-body">${renderParagraphs(rich.tinyExample)}</div></div>` : ""}
                 </div>
               </details>`
            : ""
        }

        ${
          rich.intuition && rich.intuition.trim()
            ? `<div class="tldr-anchor">
                 <div class="tldr-kicker mono">5 秒核心直觉 · 工程正名</div>
                 <div class="tldr-text">${renderParagraphs(rich.intuition)}</div>
               </div>`
            : ""
        }

        ${
          Array.isArray(rich.coreTakeaways) && rich.coreTakeaways.length > 0
            ? `<div class="takeaways-card" aria-label="本节必背重点">
                 <div class="takeaways-head">
                   <span class="takeaways-kicker mono">★ 本节必背重点 · 考教一致范围</span>
                   <span class="takeaways-badge mono">共 ${rich.coreTakeaways.length} 条 · 拷打只考本节已学内容</span>
                 </div>
                 <ul class="takeaways-list">
                   ${rich.coreTakeaways.map((pt) => `<li>${fmtRichText(pt)}</li>`).join("")}
                 </ul>
               </div>`
            : ""
        }

        ${
          interviewStd.length > 0
            ? `<details class="std-quick-peek">
                 <summary>
                   <span class="mono">★ 面试标准两句话（点击速览脱稿话术）</span>
                 </summary>
                 <div class="std-quick-body">
                   <ol class="interview-std-list">
                     ${interviewStd.map((line) => `<li>${fmtRichText(line)}</li>`).join("")}
                   </ol>
                   <button type="button" class="pill-action" id="btn-copy-std-top" style="margin-top:8px;">复制标准话术</button>
                 </div>
               </details>`
            : ""
        }
      </header>

      <!-- SINGLE-ROW STICKY 3-PHASE READING BAR (Fixed X-anchor across all tabs + Mobile!) -->
      <nav class="note-phase-bar" id="note-phase-bar" role="tablist" aria-label="学习阶段切换">
        <div class="phase-tabs-group">
          ${phaseTabs
            .map(
              (t) => `
            <button type="button" role="tab" class="phase-tab ${t.id === activePhase ? "active" : ""}" aria-selected="${t.id === activePhase ? "true" : "false"}" data-note-phase="${t.id}">
              ${escapeHtml(t.label)}
            </button>`
            )
            .join("")}
        </div>
        <div class="phase-bar-right">
          <div class="layout-mode-seg compact-layout-seg" id="note-layout-seg" role="group" aria-label="阅读布局切换">
            <button type="button" data-reader-mode="split" aria-pressed="${readerMode === "split" ? "true" : "false"}" class="${readerMode === "split" ? "active" : ""}">分屏</button>
            <button type="button" data-reader-mode="focus" aria-pressed="${readerMode === "focus" ? "true" : "false"}" class="${readerMode === "focus" ? "active" : ""}">单栏</button>
          </div>
          <button type="button" class="phase-all-btn mono" id="btn-phase-all" aria-pressed="false" title="展开单页全览（方便 Ctrl+F 全文搜索）">全览</button>
        </div>
      </nav>

      <!-- ==================== PHASE 1: 原理精读 (41% Pure-Visual Left | 59% Right Monograph on Desktop) ==================== -->
      <div class="note-phase-pane" data-phase-pane="core">
        <div class="core-split-grid">
          <!-- LEFT STICKY PURE-VISUAL STAGE -->
          <aside class="scrolly-visual-stage pure-visual-stage" id="scrolly-visual-stage" aria-label="纯视觉交互舞台">
            <div class="stage-chrome-head">
              ${
                stageChannels.length > 1
                  ? `<div class="stage-tabs inline-stage-tabs" id="stage-tabs" role="tablist" aria-label="视觉画布切换">
                      ${stageChannels
                        .map(
                          (ch) => `
                        <button type="button" role="tab" id="st-tab-${ch.id}" aria-controls="stage-panel-${ch.id}" aria-selected="${ch.id === activeChannel ? "true" : "false"}" tabindex="${ch.id === activeChannel ? "0" : "-1"}" class="stage-tab ${ch.id === activeChannel ? "active" : ""}" data-stage-ch="${ch.id}">
                          ${escapeHtml(ch.label)}
                        </button>`
                        )
                        .join("")}
                    </div>`
                  : `<div class="stage-chrome-title"><span>图解画布</span></div>`
              }
              ${
                stageChannels.length > 1
                  ? `<button type="button" class="stage-sync-pill mono" id="btn-stage-sync" title="自动跟随右侧阅读进度">跟随中</button>`
                  : ""
              }
            </div>

            <div class="stage-body">
              ${
                stepper
                  ? `<div class="stage-panel" id="stage-panel-stepper" role="tabpanel" aria-labelledby="st-tab-stepper" ${activeChannel === "stepper" ? "" : "hidden"}>
                       <div id="stage-stepper-slot"></div>
                     </div>`
                  : ""
              }

              <div class="stage-panel" id="stage-panel-media" role="tabpanel" aria-labelledby="st-tab-media" ${activeChannel === "media" ? "" : "hidden"}>
                <div id="stage-media-host"></div>
              </div>
            </div>
          </aside>

          <!-- RIGHT EDITORIAL MONOGRAPH -->
          <article class="scrolly-narrative anim-rise">
            ${
              rich.storyIntro && rich.storyIntro.trim()
                ? `<section class="note-section compact-quote-sec" id="sec-intuition" data-stage-cue="${pickCue(hasRealImgs ? "media" : "stepper")}">
                    <div class="story-intro-card editorial-quote">
                      <div class="story-kicker mono">痛点场景</div>
                      <div class="story-text">${renderParagraphs(rich.storyIntro)}</div>
                    </div>
                  </section>`
                : ""
            }

            <!-- Inline Stepper Slot (Focus Mode or <= 1100px mobile) -->
            ${stepper ? `<div class="inline-stepper-wrap" id="inline-stepper-slot"></div>` : ""}

            <!-- De-boxed Editorial Deep Sections + Interleaved Visual Figures + Comparison Table -->
            ${
              hasDeepContent
                ? `<section class="note-section" id="sec-deep" data-stage-cue="${pickCue(hasRealImgs ? "media" : "stepper")}">
                    <div class="sec-h2-row">
                      <h2 class="note-h2">核心原理拆解</h2>
                      <div style="display:flex;gap:8px;flex-wrap:wrap;">
                        ${hasRealImgs ? `<button type="button" class="stage-cue-btn mono" data-zoom-src="${escapeHtml(realImgs[0].src)}" data-zoom-cap="${escapeHtml(realImgs[0].caption)}">全屏看原理图 ↗</button>` : ""}
                        ${hasStepper ? `<button type="button" class="stage-cue-btn mono" data-pin-stage="stepper">看交互步进 ↗</button>` : ""}
                      </div>
                    </div>
                    <p class="note-sec-hint">图文对照精读：按「痛点直觉 → 图解速览 → 底层机制 → 高频避坑 → 工程落地」循序讲透，点击任意图解可全屏放大。</p>
                    ${
                      deepSections.length > 0
                        ? `<div class="keypoints-stack deboxed-stream">
                            ${deepSections
                              .map((sec, i) => {
                                const meta = detectStepMeta(sec, i);
                                const primaryBreak =
                                  i === 0 && hasRealImgs
                                    ? `${renderInlineFigure(realImgs[0], "inline-diagrams-only")}
                                       <div class="split-visual-anchor">
                                         <img class="sva-thumb" src="${escapeHtml(realImgs[0].src)}" alt="${escapeHtml(realImgs[0].caption)}" loading="lazy" data-zoom-src="${escapeHtml(realImgs[0].src)}" data-zoom-cap="${escapeHtml(realImgs[0].caption)}" />
                                         <div class="sva-body">
                                           <span class="sva-kicker mono">图解对照 · 点击放大看细节</span>
                                           <p class="sva-cap">${escapeHtml(realImgs[0].caption)}</p>
                                         </div>
                                         <div class="sva-actions">
                                           <button type="button" class="stage-cue-btn mono" data-zoom-src="${escapeHtml(realImgs[0].src)}" data-zoom-cap="${escapeHtml(realImgs[0].caption)}">放大 ↗</button>
                                           ${hasStepper ? `<button type="button" class="stage-cue-btn mono" data-pin-stage="stepper">步进</button>` : ""}
                                         </div>
                                       </div>`
                                    : "";
                                const secondaryBreak =
                                  i === 1 && realImgs.length > 1
                                    ? renderInlineFigure(realImgs[1], "editorial-secondary-fig")
                                    : "";
                                return `
                              <div class="kp-step-card deboxed-step" data-step-tone="${meta.tone}" data-step-sync="${Math.min(3, i)}">
                                <div class="kp-step-num">${String(i + 1).padStart(2, "0")}</div>
                                <div class="kp-step-body">
                                  <div class="kp-step-head">
                                    <h3>${escapeHtml(cleanZhTitle(sec.title))}</h3>
                                    <span class="kp-step-tag mono">${meta.label}</span>
                                  </div>
                                  ${renderParagraphs(sec.body)}
                                  ${
                                    Array.isArray(sec.bullets) && sec.bullets.length > 0
                                      ? `<ul class="kp-bullets">${sec.bullets
                                          .map((b) => `<li>${fmtRichText(b)}</li>`)
                                          .join("")}</ul>`
                                      : ""
                                  }
                                </div>
                              </div>
                              ${primaryBreak}${secondaryBreak}`;
                              })
                              .join("")}
                          </div>`
                        : hasRealImgs
                          ? renderInlineFigure(realImgs[0], "inline-diagrams-only")
                          : ""
                    }

                    ${
                      rich.comparison && Array.isArray(rich.comparison.headers) && Array.isArray(rich.comparison.rows)
                        ? `
                      <div class="compare-table-wrap">
                        <table class="compare-table">
                          <thead>
                            <tr>${rich.comparison.headers.map((h) => `<th>${escapeHtml(h)}</th>`).join("")}</tr>
                          </thead>
                          <tbody>
                            ${rich.comparison.rows
                              .map((r) => `<tr>${r.map((c) => `<td>${fmtRichText(c)}</td>`).join("")}</tr>`)
                              .join("")}
                          </tbody>
                        </table>
                      </div>`
                        : ""
                    }
                  </section>`
                : ""
            }

            <!-- Back-of-the-Envelope Math / Quantitative Derivation -->
            ${
              mathBox
                ? `
              <section class="note-section" id="sec-math" data-stage-cue="${pickCue("stepper")}">
                <h2 class="note-h2">量化估算与公式</h2>
                <div class="math-card deboxed-math">
                  <div class="math-card-title">${escapeHtml(mathBox.title || "核心量化推演")}</div>
                  ${mathBox.formula ? `<div class="math-formula mono">${escapeHtml(mathBox.formula)}</div>` : ""}
                  ${
                    Array.isArray(mathBox.steps) && mathBox.steps.length > 0
                      ? `<ol class="math-steps">${mathBox.steps.map((st) => `<li>${fmtRichText(st)}</li>`).join("")}</ol>`
                      : ""
                  }
                  ${mathBox.legend && (!Array.isArray(mathBox.steps) || mathBox.steps.length === 0) ? `<div class="math-conclusion">${fmtRichText(mathBox.legend)}</div>` : ""}
                  ${mathBox.conclusion ? `<div class="math-conclusion"><strong>工程结论：</strong>${fmtRichText(mathBox.conclusion)}</div>` : ""}
                </div>
              </section>`
                : ""
            }

            <!-- Project Anchor in IssueLens -->
            ${
              rich.projectAnchor || node.sourceNote
                ? `
              <section class="note-section" id="sec-anchor" data-stage-cue="${pickCue("stepper")}">
                <h2 class="note-h2">项目落地留痕</h2>
                <div class="anchor-box deboxed-anchor">
                  ${rich.projectAnchor ? renderParagraphs(rich.projectAnchor) : ""}
                  ${
                    node.sourceNote
                      ? `<div class="anchor-trace"><strong>实测依据：</strong>${fmtRichText(node.sourceNote)}</div>`
                      : ""
                  }
                </div>
              </section>`
                : ""
            }

            <!-- Clear 2-Step AI Coach Duo: Learn First (12yo), Then Grill (<70 Auto-Remediate!) -->
            <div class="note-ai-duo-bar">
              <div class="note-ai-duo-copy">
                <strong>读完原理还觉得有点绕？先找 AI 私教讲懂，懂了再去拷打验收：</strong>
                <span>3 轮拷打若低于 70 分，AI 会自动切回 12 岁大白话把答错的点讲透并同步到本节笔记。</span>
              </div>
              <div class="note-ai-duo-btns">
                <button type="button" class="pill-action" id="btn-note-tutor-inline">🎓 没看懂 · 复制 12 岁私教 Prompt</button>
                <button type="button" class="pill-action" id="btn-note-grill-inline-core">⚔️ 看懂了 · 复制 3 轮拷打 Prompt</button>
              </div>
            </div>

            ${
              hasCodePhase
                ? `<div class="phase-next-bar"><button type="button" class="btn-outline" data-goto-phase="code">下一步：② 看红绿代码与排障 →</button></div>`
                : `<div class="phase-next-bar"><button type="button" class="btn-outline" data-goto-phase="interview">下一步：面试验收与记笔记 →</button></div>`
            }
          </article>
        </div>
      </div>

      <!-- ==================== PHASE 2: 代码排障 (Full 1140px Width for Zero-Scroll Side-by-Side Diff!) ==================== -->
      ${
        hasCodePhase
          ? `<div class="note-phase-pane phase-wide-code" data-phase-pane="code" hidden>
              ${
                codeDiff
                  ? `
                <section class="note-section" id="sec-diff">
                  <h2 class="note-h2">红绿代码对照 · 翻车 vs 生产级</h2>
                  <p class="note-sec-hint">左边是新手和线上最容易踩坑的反面写法，右边是直接可以照抄进项目的生产级正确写法。</p>
                  <div class="diff-shell">
                    <div class="diff-shell-title">${escapeHtml(codeDiff.title || "反面写法 vs 生产级正确写法")}</div>
                    <div class="diff-grid-2">
                      <div class="diff-pane bad">
                        <div class="diff-pane-head">
                          <span class="diff-pill bad mono">✕ 翻车写法</span>
                          <strong>${escapeHtml(cleanDiffHeading(codeDiff.badTitle, "常见隐患实现"))}</strong>
                        </div>
                        <pre class="diff-code"><code>${highlightCode(codeDiff.badCode || "", codeDiff.lang || rich.codeLang || "python")}</code></pre>
                        ${codeDiff.badWhy ? `<div class="diff-why bad"><strong>为什么翻车：</strong>${fmtRichText(codeDiff.badWhy)}</div>` : ""}
                      </div>

                      <div class="diff-pane good">
                        <div class="diff-pane-head">
                          <span class="diff-pill good mono">✓ 生产写法</span>
                          <strong>${escapeHtml(cleanDiffHeading(codeDiff.goodTitle, "推荐工程实现"))}</strong>
                        </div>
                        <pre class="diff-code"><code>${highlightCode(codeDiff.goodCode || "", codeDiff.lang || rich.codeLang || "python")}</code></pre>
                        ${codeDiff.goodWhy ? `<div class="diff-why good"><strong>为什么稳健：</strong>${fmtRichText(codeDiff.goodWhy)}</div>` : ""}
                      </div>
                    </div>
                  </div>
                </section>`
                  : ""
              }

              ${
                rich.codeExample || explainLines.length > 0
                  ? `
                <section class="note-section" id="sec-code">
                  <h2 class="note-h2">核心代码与逐行剖析</h2>
                  ${
                    rich.codeExample
                      ? `
                    <div class="code-card">
                      <div class="code-card-head mono">
                        <span class="code-lang-pill">${escapeHtml((rich.codeLang || "python").toUpperCase())}</span>
                        <button type="button" class="copy-code-btn mono" id="btn-copy-code">复制代码</button>
                      </div>
                      <pre><code id="note-code-raw">${highlightCode(rich.codeExample, rich.codeLang || "python")}</code></pre>
                    </div>`
                      : ""
                  }
                  ${
                    explainLines.length > 0
                      ? `
                    <div class="explain-card" id="inline-explain-card">
                      <div class="explain-head mono">
                        <span>▸ 点击任意一行查看解码</span>
                        <span>${explainLines.length} LINES</span>
                      </div>
                      <div class="explain-list">
                        ${explainLines
                          .map(
                            (item, i) => `
                          <button type="button" class="explain-row ${i === 0 ? "active" : ""}" aria-pressed="${i === 0 ? "true" : "false"}" data-exp-idx="${i}">
                            <span class="exp-badge ${tagTone(item.tag)} mono">${escapeHtml(item.tag || "INFO")}</span>
                            <code class="exp-line mono">${escapeHtml(item.line || "")}</code>
                          </button>`
                          )
                          .join("")}
                      </div>
                      <div class="explain-detail" id="inline-explain-detail">
                        <strong class="mono" style="color:var(--cobalt);">解码：</strong>
                        <span>${fmtRichText(explainLines[0]?.note || "")}</span>
                      </div>
                    </div>`
                      : ""
                  }
                  ${
                    rich.codeOutput
                      ? `
                    <div class="code-output-box">
                      <div class="code-output-head mono"><span>▸ 实测终端输出</span></div>
                      <pre class="mono">${escapeHtml(rich.codeOutput)}</pre>
                    </div>`
                      : ""
                  }
                </section>`
                  : ""
              }

              ${
                blindDrill
                  ? `
                <section class="note-section" id="sec-drill">
                  <h2 class="note-h2">给 AI 找茬 · 无剧透盲测</h2>
                  <p class="note-sec-hint">先自己盯 30 秒找隐藏 Bug，再点开提示和答案——自己抓过一次虫，面试绝不会再犯。</p>
                  <div class="drill-card">
                    <div class="drill-head">
                      <span class="drill-badge mono">BLIND REVIEW</span>
                      <h3>${escapeHtml(blindDrill.title || "先独立思考 30 秒：找出下面代码的隐藏坑")}</h3>
                    </div>
                    ${blindDrill.prompt || blindDrill.scenario ? `<div class="drill-scenario">${renderParagraphs(blindDrill.prompt || blindDrill.scenario)}</div>` : ""}
                    ${
                      blindDrill.buggyCode
                        ? `<div class="code-card drill-code">
                            <div class="code-card-head mono">
                              <span>待审查代码</span>
                              <span>${escapeHtml((blindDrill.lang || rich.codeLang || "python").toUpperCase())}</span>
                            </div>
                            <pre><code>${highlightCode(blindDrill.buggyCode, blindDrill.lang || rich.codeLang || "python")}</code></pre>
                          </div>`
                        : ""
                    }
                    <div class="drill-disclosures">
                      ${
                        blindDrill.gentleHint || blindDrill.hint
                          ? `<details class="drill-hint"><summary>查看温和提示</summary><div class="drill-body">${renderParagraphs(blindDrill.gentleHint || blindDrill.hint)}</div></details>`
                          : ""
                      }
                      ${
                        blindDrill.solution
                          ? `<details class="drill-answer"><summary>展开根因剖析与正确写法</summary><div class="drill-body">${renderParagraphs(blindDrill.solution)}</div></details>`
                          : ""
                      }
                    </div>
                  </div>
                </section>`
                  : ""
              }

              ${
                node.labId
                  ? `<section class="note-section" id="sec-lab">
                      <h2 class="note-h2">动手验证：互动原理沙箱</h2>
                      <div class="lab-shell" id="inline-lab-host"></div>
                    </section>`
                  : ""
              }

              <div class="phase-next-bar"><button type="button" class="btn-outline" data-goto-phase="interview">下一步：③ 面试验收与记笔记 →</button></div>
            </div>`
          : ""
      }

      <!-- ==================== PHASE 3: 面试通关 (TIER 01 FIRST! Grill Tools Below!) ==================== -->
      <div class="note-phase-pane phase-centered-interview" data-phase-pane="interview" hidden>
        ${
          interviewTree.length > 0 || interviewStd.length > 0 || interviewQA.length > 0
            ? `
          <section class="note-section" id="sec-interview">
            <div class="sec-h2-row">
              <h2 class="note-h2">面试官 3 层连环追问树</h2>
              ${
                interviewTree.length > 0
                  ? `<div style="display:flex;gap:8px;flex-wrap:wrap;">
                       <button type="button" class="stage-cue-btn mono" id="btn-boss-expand-all">展开全部 ${interviewTree.length} 层</button>
                       <button type="button" class="stage-cue-btn mono" id="btn-boss-reset">重置盲答</button>
                     </div>`
                  : ""
              }
            </div>
            <p class="note-sec-hint">从一面基础 → 二面深挖 → 三面高并发：先自己在脑子里口述一遍，再点击展开核对采分点。</p>

            ${interviewTree.length > 0 ? `<div class="boss-tree-stack" id="boss-tree-host"></div>` : ""}

            ${
              interviewStd.length > 0
                ? `
              <div class="interview-std-box">
                <div class="interview-std-head">
                  <span class="mono">★ 面试标准两句话（脱稿背诵级）</span>
                  <button type="button" class="pill-action" id="btn-copy-std">复制话术</button>
                </div>
                <ol class="interview-std-list">
                  ${interviewStd.map((line) => `<li>${fmtRichText(line)}</li>`).join("")}
                </ol>
              </div>`
                : ""
            }
            ${(() => {
              const treeQs = new Set(interviewTree.map((t) => String(t.q || "").trim()));
              const uniqueQA = interviewQA.filter((qa) => !treeQs.has(String(qa.q || "").trim()));
              return uniqueQA.length > 0
                ? `
              <div class="qa-stack">
                ${uniqueQA
                  .map(
                    (qa) => `
                  <details class="qa-card">
                    <summary>${fmtRichText(qa.q)}</summary>
                    <div class="qa-body">${renderParagraphs(qa.a)}</div>
                  </details>`
                  )
                  .join("")}
              </div>`
                : "";
            })()}
          </section>`
            : ""
        }

        <!-- Calm Secondary Grill & Mock Bar BELOW Boss Tree (Never competes with TIER 01!) -->
        <div class="interview-grill-strip compact-grill-strip">
          <span class="mono" style="font-size:12px;color:var(--ink-secondary);">深度演练与回写</span>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            ${actions.isAcpAvailable?.() ? `<button type="button" class="pill-action" id="btn-note-acp-grill-inline">✦ 本机反重力实时拷打</button>` : ""}
            <button type="button" class="pill-action" id="btn-note-grill-prompt-inline">复制 3 轮拷打 Prompt</button>
            <button type="button" class="pill-action" id="btn-boss-inline-mock">3 分钟模拟抽考 →</button>
          </div>
        </div>

        <!-- Personal Feynman Notes Studio -->
        <section class="note-section" id="sec-personal">
          <div class="sec-h2-row">
            <h2 class="note-h2">我的费曼复述与私人笔记</h2>
            <div class="feynman-mode-seg" role="group" aria-label="费曼笔记视图切换">
              <button type="button" class="active" data-fn-mode="edit" aria-pressed="true">编辑</button>
              <button type="button" data-fn-mode="preview" aria-pressed="false">预览</button>
            </div>
          </div>
          <p class="note-sec-hint">合上正文，用你自己的大白话记下 3 句最核心的理解（支持直接 <code>Ctrl+V</code> 粘贴截图），保存后同步云端不丢失。</p>
          <div class="notepad-card">
            <div id="feynman-edit-pane">
              <label class="field">
                <span class="field-lbl">用自己的话复述要点 / 直接 <code>Ctrl+V</code> 粘贴截图</span>
                <textarea id="note-personal-text" rows="5" placeholder="写下你自己的类比、Markdown 要点，或直接 Ctrl+V 粘贴截图...">${escapeHtml(
                  node.userNote || ""
                )}</textarea>
              </label>
              <label class="field" style="margin-top:12px;">
                <span class="field-lbl">补充代码 / 排障命令（可选）</span>
                <textarea id="note-personal-code" class="mono" rows="3" placeholder="粘贴你在终端实测跑出的关键命令或验证代码...">${escapeHtml(
                  node.codeSnippet || ""
                )}</textarea>
              </label>
            </div>
            <div id="feynman-preview-pane" class="feynman-preview" hidden></div>
            <input type="file" id="feynman-img-input" accept="image/png,image/jpeg,image/webp,image/gif" hidden />
            <div class="notepad-actions">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <button type="button" class="btn-solid" id="btn-save-personal">保存笔记</button>
                <button type="button" class="btn-outline" id="btn-insert-img" style="padding:9px 14px;font-size:12.5px;">插入截图</button>
                <span class="dirty-badge mono" id="notepad-dirty" hidden>● 未保存</span>
              </div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <button type="button" class="btn-outline" id="btn-attach-more" style="padding:9px 14px;font-size:12.5px;">导入资料</button>
                ${node.isCustom ? `<button type="button" class="btn-danger-ghost" id="btn-delete-custom">删除自建笔记</button>` : ""}
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- Prev / Next Pager -->
      <nav class="note-pager" aria-label="上下篇切换">
        ${
          prevNode
            ? `<button type="button" class="pager-card" data-jump="${escapeHtml(prevNode.id)}">
                <span class="mono">← 上一篇 · ${escapeHtml(prevNode.code)}</span>
                <strong>${escapeHtml(cleanZhTitle(prevNode.title))}</strong>
              </button>`
            : `<div></div>`
        }
        ${
          nextNode
            ? `<button type="button" class="pager-card next" data-jump="${escapeHtml(nextNode.id)}">
                <span class="mono">下一篇 · ${escapeHtml(nextNode.code)} →</span>
                <strong>${escapeHtml(cleanZhTitle(nextNode.title))}</strong>
              </button>`
            : `<div></div>`
        }
      </nav>
    </div>
  `;

  /* ==================== Single Stepper DOM Node Mounted & Placed Cleanly ==================== */
  let stepperNode = null;
  let stepperCtrl = null;
  const shouldUseInlineStepper = () => {
    const isNarrow = window.matchMedia("(max-width: 1100px)").matches;
    const isSinglePhase = activePhase === "code" || activePhase === "interview";
    return readerMode === "focus" || isNarrow || isSinglePhase;
  };
  if (stepper) {
    stepperNode = document.createElement("div");
    stepperNode.className = "stepper-live-root";
    stepperCtrl = mountStepperWidget(stepperNode, stepper, { compactStage: !shouldUseInlineStepper() });
  }

  const placeStepperNode = () => {
    if (!stepperNode) return;
    const useInline = shouldUseInlineStepper();
    stepperCtrl?.setCompact?.(!useInline);
    const targetSlot = container.querySelector(useInline ? "#inline-stepper-slot" : "#stage-stepper-slot");
    if (targetSlot && stepperNode.parentElement !== targetSlot) {
      targetSlot.appendChild(stepperNode);
    }
  };
  placeStepperNode();

  /* ==================== Stage Panel Renderers ==================== */
  const renderStageMedia = () => {
    const host = container.querySelector("#stage-media-host");
    if (!host) return;
    if (!hasRealImgs) {
      host.innerHTML = `
        <div class="stage-media-card">
          <div class="stage-subhead mono">VECTOR CONCEPT ARCHITECTURE</div>
          <div class="stage-svg-box">${renderConceptDiagram(rich.svgDiagram)}</div>
        </div>`;
      return;
    }
    const curImg = realImgs[activeMediaIdx] || realImgs[0];
    host.innerHTML = `
      <div class="stage-media-card">
        <div class="stage-subhead mono">
          <span>高清原理图 · ${activeMediaIdx + 1} / ${realImgs.length}</span>
          <button type="button" class="stage-mini-btn" id="stage-zoom-cur">全屏放大 ↗</button>
        </div>
        <div class="stage-img-frame">
          <img src="${escapeHtml(curImg.src)}" alt="${escapeHtml(curImg.caption)}" data-zoom-src="${escapeHtml(curImg.src)}" data-zoom-cap="${escapeHtml(curImg.caption)}" />
        </div>
        <p class="stage-img-cap">${escapeHtml(curImg.caption)}</p>
        ${
          realImgs.length > 1
            ? `<div class="stage-thumb-strip">
                ${realImgs
                  .map(
                    (img, i) => `
                  <button type="button" class="stage-thumb ${i === activeMediaIdx ? "active" : ""}" data-media-idx="${i}" title="${escapeHtml(img.caption)}">
                    <img src="${escapeHtml(img.src)}" alt="" />
                  </button>`
                  )
                  .join("")}
               </div>`
            : ""
        }
        ${
          rich.svgDiagram
            ? `<details class="stage-svg-details">
                 <summary class="mono">展开配套矢量概念简图</summary>
                 <div class="stage-svg-box" style="margin-top:10px;">${renderConceptDiagram(rich.svgDiagram)}</div>
               </details>`
            : ""
        }
      </div>`;

    host.querySelector("#stage-zoom-cur")?.addEventListener("click", () => actions.openLightbox(curImg.src, curImg.caption));
    host.querySelector(".stage-img-frame img")?.addEventListener("click", () => actions.openLightbox(curImg.src, curImg.caption));
    host.querySelectorAll("[data-media-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeMediaIdx = Number(btn.dataset.mediaIdx);
        renderStageMedia();
        host.querySelector(`[data-media-idx="${activeMediaIdx}"]`)?.focus({ preventScroll: true });
      });
    });
  };

  const renderBossTreeAndHud = () => {
    const treeHost = container.querySelector("#boss-tree-host");
    const hudHost = container.querySelector("#stage-boss-host");
    const totalTiers = interviewTree.length;

    if (treeHost && totalTiers > 0) {
      treeHost.innerHTML = interviewTree
        .map((item, idx) => {
          const isUnlocked = idx < unlockedTierCount;
          const isRevealed = revealedTiers.has(idx);
          const tierNum = idx + 1;
          const tone = idx === 0 ? "sage" : idx === 1 ? "cobalt" : "violet";
          return `
          <div class="boss-tier-card ${isUnlocked ? "unlocked" : "locked"} ${isRevealed ? "cleared" : ""}" id="boss-tier-${idx}">
            <div class="boss-tier-top">
              <span class="boss-tier-badge ${tone} mono">TIER 0${tierNum} · ${escapeHtml(item.tier || `第 ${tierNum} 层追问`)}</span>
              <span class="mono boss-tier-state">${isRevealed ? "✓ 已解锁解析" : isUnlocked ? "● 当前回合" : "🔒 解锁前一层后开启"}</span>
            </div>
            ${
              isUnlocked
                ? `
              <h3 class="boss-q">${fmtRichText(item.q || "")}</h3>
              ${
                isRevealed
                  ? `
                ${
                  Array.isArray(item.keyPoints) && item.keyPoints.length > 0
                    ? `<div class="boss-kp-row">${item.keyPoints.map((kp) => `<span class="boss-kp-chip">${escapeHtml(kp)}</span>`).join("")}</div>`
                    : ""
                }
                <div class="boss-answer">${renderParagraphs(item.a || "")}</div>
              `
                  : `
                <div class="boss-action-row">
                  <span class="boss-hint-txt">先试着脱稿口述 20 秒，再核对面试官采分点：</span>
                  <button type="button" class="btn-solid boss-reveal-btn" data-reveal-tier="${idx}">
                    ${idx < totalTiers - 1 ? `核对解析 · 解锁第 ${tierNum + 1} 层追问 →` : "核对三面终极解析 ✓"}
                  </button>
                </div>`
              }`
                : `<p class="boss-locked-msg">完成上一层追问口述并点击核对解析后，面试官将抛出本层深挖题。</p>`
            }
          </div>`;
        })
        .join("");

      treeHost.querySelectorAll("[data-reveal-tier]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.dataset.revealTier);
          revealedTiers.add(idx);
          if (idx + 2 > unlockedTierCount) unlockedTierCount = Math.min(totalTiers, idx + 2);
          renderBossTreeAndHud();
        });
      });
      annotateGlossaryInContainer(treeHost);
    }

    if (hudHost && totalTiers > 0) {
      const cleared = revealedTiers.size;
      const pct = Math.round((cleared / totalTiers) * 100);
      hudHost.innerHTML = `
        <div class="stage-boss-card">
          <div class="stage-subhead mono">
            <span>${totalTiers} 层连环追问进度</span>
            <span style="color:var(--sage);">${cleared} / ${totalTiers} 已通关</span>
          </div>
          <div class="progress-bar" style="margin:8px 0 14px;">
            <div class="pb-mastered" style="width:${pct}%;"></div>
          </div>
          <div class="stage-boss-list">
            ${interviewTree
              .map((item, idx) => {
                const isRevealed = revealedTiers.has(idx);
                const isUnlocked = idx < unlockedTierCount;
                const cleanQ = stripInlineMd(item.q || "");
                const preview = isUnlocked
                  ? `${cleanQ.slice(0, 32)}${cleanQ.length > 32 ? "…" : ""}`
                  : "完成上一层追问后解锁本层深挖题";
                return `
                <button type="button" class="stage-boss-row ${isRevealed ? "cleared" : isUnlocked ? "active" : "locked"}" data-jump-tier="${idx}">
                  <span class="mono">0${idx + 1}</span>
                  <span class="sbr-body">
                    <strong>${escapeHtml(item.tier || `第 ${idx + 1} 层`)}</strong>
                    <small>${escapeHtml(preview)}</small>
                  </span>
                  <span class="mono">${isRevealed ? "✓" : isUnlocked ? "→" : "🔒"}</span>
                </button>`;
              })
              .join("")}
          </div>
          <button type="button" class="btn-outline" style="width:100%;margin-top:14px;font-size:12.5px;" id="stage-go-mock">进入 3 分钟模拟面试官抽考 →</button>
        </div>`;

      hudHost.querySelectorAll("[data-jump-tier]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const el = container.querySelector(`#boss-tier-${btn.dataset.jumpTier}`);
          el?.scrollIntoView({ behavior: "smooth", block: "center" });
        });
      });
      hudHost.querySelector("#stage-go-mock")?.addEventListener("click", () => actions.startMockForNode(node.id));
    }
  };

  renderStageMedia();
  renderBossTreeAndHud();

  /* ==================== Unified 3-Phase Reading Tabs (core | code | interview | all) ==================== */
  const scrollyShell = container.querySelector("#scrolly-shell");
  const layoutSeg = container.querySelector("#note-layout-seg");
  const phaseBar = container.querySelector("#note-phase-bar");
  const phaseBtns = Array.from(container.querySelectorAll("[data-note-phase]"));
  const phasePanes = Array.from(container.querySelectorAll("[data-phase-pane]"));
  const allBtn = container.querySelector("#btn-phase-all");

  const setActivePhase = (nextPhase, { scrollToBar = false } = {}) => {
    activePhase = nextPhase;
    const isAll = activePhase === "all";
    const isSingleColPhase = activePhase === "code" || activePhase === "interview";

    phaseBtns.forEach((b) => {
      const act = !isAll && b.dataset.notePhase === activePhase;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", act ? "true" : "false");
    });
    if (allBtn) {
      allBtn.classList.toggle("active", isAll);
      allBtn.setAttribute("aria-pressed", isAll ? "true" : "false");
    }
    phasePanes.forEach((pane) => {
      pane.hidden = !isAll && pane.dataset.phasePane !== activePhase;
    });
    scrollyShell?.classList.toggle("phase-single-col", isSingleColPhase);
    if (layoutSeg) layoutSeg.hidden = isSingleColPhase;
    placeStepperNode();

    if (scrollToBar && phaseBar) {
      const rect = phaseBar.getBoundingClientRect();
      if (rect.top < 62 || rect.top > window.innerHeight * 0.65) {
        const y = Math.max(0, window.scrollY + rect.top - 66);
        window.scrollTo({ top: y, behavior: "smooth" });
      }
    }
    requestAnimationFrame(onScroll);
  };

  phaseBtns.forEach((btn, idx) => {
    btn.addEventListener("click", () => setActivePhase(btn.dataset.notePhase, { scrollToBar: true }));
    btn.addEventListener("keydown", (e) => {
      let next = -1;
      if (e.key === "ArrowRight") next = (idx + 1) % phaseBtns.length;
      else if (e.key === "ArrowLeft") next = (idx - 1 + phaseBtns.length) % phaseBtns.length;
      if (next >= 0) {
        e.preventDefault();
        phaseBtns[next].focus();
        setActivePhase(phaseBtns[next].dataset.notePhase);
      }
    });
  });

  allBtn?.addEventListener("click", () => {
    setActivePhase(activePhase === "all" ? "core" : "all", { scrollToBar: true });
  });

  container.querySelectorAll("[data-goto-phase]").forEach((btn) => {
    btn.addEventListener("click", () => setActivePhase(btn.dataset.gotoPhase, { scrollToBar: true }));
  });

  /* ==================== Stage Channel Switching & Scroll-Spy ("图随文动") ==================== */
  const stageTabs = Array.from(container.querySelectorAll("[data-stage-ch]"));
  const syncPill = container.querySelector("#btn-stage-sync");

  const updateSyncBadge = () => {
    if (!syncPill) return;
    if (manualPin) {
      syncPill.textContent = "已锁定";
      syncPill.classList.add("pinned");
    } else {
      syncPill.textContent = "跟随中";
      syncPill.classList.remove("pinned");
    }
  };

  const setActiveChannel = (chId, isManual = false) => {
    if (!stageChannels.some((c) => c.id === chId)) return;
    activeChannel = chId;
    if (isManual) manualPin = true;
    updateSyncBadge();

    stageTabs.forEach((btn) => {
      const act = btn.dataset.stageCh === chId;
      btn.classList.toggle("active", act);
      btn.setAttribute("aria-selected", act ? "true" : "false");
      btn.setAttribute("tabindex", act ? "0" : "-1");
    });

    stageChannels.forEach((c) => {
      const panel = container.querySelector(`#stage-panel-${c.id}`);
      if (panel) panel.hidden = c.id !== chId;
    });
  };

  stageTabs.forEach((btn, idx) => {
    btn.addEventListener("click", () => setActiveChannel(btn.dataset.stageCh, true));
    btn.addEventListener("keydown", (e) => {
      let next = -1;
      if (e.key === "ArrowRight") next = (idx + 1) % stageTabs.length;
      else if (e.key === "ArrowLeft") next = (idx - 1 + stageTabs.length) % stageTabs.length;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = stageTabs.length - 1;
      if (next >= 0) {
        e.preventDefault();
        stageTabs[next].focus();
        setActiveChannel(stageTabs[next].dataset.stageCh, true);
      }
    });
  });

  syncPill?.addEventListener("click", () => {
    manualPin = false;
    updateSyncBadge();
    onScroll();
  });

  container.querySelectorAll("[data-pin-stage]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (readerMode === "focus") {
        setReaderMode("split");
      }
      setActiveChannel(btn.dataset.pinStage, true);
    });
  });

  /* ==================== Layout Mode Toggle (Split-Screen ↔ Focus Single-Column) ==================== */
  const modeBtns = Array.from(container.querySelectorAll("[data-reader-mode]"));
  const setReaderMode = (nextMode) => {
    readerMode = nextMode === "focus" ? "focus" : "split";
    localStorage.setItem("issuelens-reader-mode", readerMode);
    scrollyShell?.classList.toggle("focus-mode", readerMode === "focus");
    modeBtns.forEach((b) => {
      const act = b.dataset.readerMode === readerMode;
      b.classList.toggle("active", act);
      b.setAttribute("aria-pressed", act ? "true" : "false");
    });
    placeStepperNode();
  };
  modeBtns.forEach((btn) => btn.addEventListener("click", () => setReaderMode(btn.dataset.readerMode)));

  /* ==================== Inline Explain Sync & Boss Tree Bulk Controls ==================== */
  const inlineExpRows = Array.from(container.querySelectorAll("[data-exp-idx]"));
  const inlineExpDetail = container.querySelector("#inline-explain-detail");
  const syncInlineExplain = () => {
    inlineExpRows.forEach((r) => {
      const act = Number(r.dataset.expIdx) === activeExplainIdx;
      r.classList.toggle("active", act);
      r.setAttribute("aria-pressed", act ? "true" : "false");
    });
    if (inlineExpDetail && explainLines[activeExplainIdx]) {
      inlineExpDetail.innerHTML = `<strong class="mono" style="color:var(--cobalt);">解码：</strong><span>${fmtRichText(
        explainLines[activeExplainIdx].note || ""
      )}</span>`;
    }
  };
  inlineExpRows.forEach((row) => {
    row.addEventListener("click", () => {
      activeExplainIdx = Number(row.dataset.expIdx);
      syncInlineExplain();
    });
  });

  container.querySelector("#btn-boss-inline-mock")?.addEventListener("click", () => actions.startMockForNode(node.id));
  container.querySelector("#btn-boss-expand-all")?.addEventListener("click", () => {
    unlockedTierCount = interviewTree.length;
    interviewTree.forEach((_, i) => revealedTiers.add(i));
    renderBossTreeAndHud();
  });
  container.querySelector("#btn-boss-reset")?.addEventListener("click", () => {
    unlockedTierCount = 1;
    revealedTiers.clear();
    renderBossTreeAndHud();
  });

  /* ==================== Standard Note Interactions ==================== */
  const closeNoteMore = () => container.querySelector("#note-more-menu")?.removeAttribute("open");
  container.querySelector("#btn-note-back").addEventListener("click", () => actions.backToChapter(node.chapterId));
  container.querySelector("#btn-sticky-import")?.addEventListener("click", () => {
    closeNoteMore();
    actions.openImportModal({ targetNodeId: node.id });
  });
  container.querySelector("#btn-attach-more")?.addEventListener("click", () => actions.openImportModal({ targetNodeId: node.id }));

  const segBtns = container.querySelectorAll("#note-mastery-seg button");
  segBtns.forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ok = await actions.setStatus(node.id, btn.dataset.st);
      if (ok) {
        segBtns.forEach((b) => {
          const active = b.dataset.st === btn.dataset.st;
          b.classList.toggle("active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
      }
    });
  });

  // Lightbox Zoom
  container.querySelectorAll("[data-zoom-src]").forEach((img) => {
    const open = () => actions.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCap);
    img.addEventListener("click", open);
    img.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); }
    });
  });

  // Dual-Mode AI Teacher: 12-Year-Old Feynman Tutor (learn first!) + 3-Round Interviewer (verify after!)
  const triggerAcpTutor = () => {
    closeNoteMore();
    actions.openAcpDrawer?.({
      fresh: true,
      nodeId: node.id,
      title: `🎓 12岁小白私教 · ${node.week} ${node.code}`,
      initialPrompt: buildFeynmanKidTutorPrompt(node, { acpReadOnly: true }),
      displayPrompt: `【开启 12 岁小白 → 专家 4 步教学】${node.week} ${node.code} ${cleanZhTitle(node.title)}`,
      autoSend: true,
    });
  };
  const triggerCopyTutor = () => {
    closeNoteMore();
    actions.copyText?.(
      buildFeynmanKidTutorPrompt(node),
      "✓ 已复制「12 岁小白 → 专家」4 步私教 Prompt！粘进反重力窗口即可零黑话一步步学会"
    );
  };
  const triggerAcpGrill = () => {
    closeNoteMore();
    actions.openAcpDrawer?.({
      fresh: true,
      nodeId: node.id,
      title: `${node.week} · ${node.code} ${cleanZhTitle(node.title)}`,
      initialPrompt: buildAntigravityGrillPrompt(node, { acpReadOnly: true }),
      displayPrompt: `【开启 3 轮大厂实时拷打】${node.week} ${node.code} ${cleanZhTitle(node.title)}`,
      autoSend: true,
    });
  };
  const triggerCopyGrill = () => {
    closeNoteMore();
    actions.copyText?.(
      buildAntigravityGrillPrompt(node),
      "✓ 已复制三连拷打 Prompt！直接粘进反重力聊天框即可用订阅做真人级追问"
    );
  };
  container.querySelector("#btn-note-acp-tutor")?.addEventListener("click", triggerAcpTutor);
  container.querySelector("#btn-note-acp-tutor-menu")?.addEventListener("click", triggerAcpTutor);
  container.querySelector("#btn-note-tutor-prompt")?.addEventListener("click", triggerCopyTutor);
  container.querySelector("#btn-note-tutor-prompt-top")?.addEventListener("click", triggerCopyTutor);
  container.querySelector("#btn-note-tutor-inline")?.addEventListener("click", triggerCopyTutor);
  container.querySelector("#btn-note-acp-grill")?.addEventListener("click", triggerAcpGrill);
  container.querySelector("#btn-note-acp-grill-menu")?.addEventListener("click", triggerAcpGrill);
  container.querySelector("#btn-note-acp-grill-inline")?.addEventListener("click", triggerAcpGrill);
  container.querySelector("#btn-note-grill-prompt")?.addEventListener("click", triggerCopyGrill);
  container.querySelector("#btn-note-grill-prompt-top")?.addEventListener("click", triggerCopyGrill);
  container.querySelector("#btn-note-grill-prompt-inline")?.addEventListener("click", triggerCopyGrill);
  container.querySelector("#btn-note-grill-inline-core")?.addEventListener("click", triggerCopyGrill);
  container.querySelector("#btn-note-append-chat")?.addEventListener("click", () => {
    closeNoteMore();
    actions.openQuickCapture?.({ mode: "append", targetNodeId: node.id });
  });

  // Perspective Toggle ("小白启蒙" <-> "专家速通")
  const learnerBtns = Array.from(container.querySelectorAll("[data-learner-mode]"));
  const kidStageEl = container.querySelector("#feynman-kid-stage");
  const kidCollapsedEl = container.querySelector("#feynman-kid-collapsed");
  learnerBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      learnerMode = btn.dataset.learnerMode === "pro" ? "pro" : "kid";
      localStorage.setItem("issuelens-learner-mode", learnerMode);
      learnerBtns.forEach((b) => {
        const act = b.dataset.learnerMode === learnerMode;
        b.classList.toggle("active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
      if (kidStageEl) kidStageEl.hidden = learnerMode === "pro";
      if (kidCollapsedEl) kidCollapsedEl.hidden = learnerMode !== "pro";
    });
  });

  // Interactive "黑话翻译官" Glossary Tooltips across all rendered prose!
  initGlossaryPopover();
  annotateGlossaryInContainer(container);

  // Safe Copy Buttons (works on both localhost/HTTPS and non-HTTPS LAN/Tailscale HTTP)
  container.querySelector("#btn-copy-code")?.addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    const ok = await copyTextWithFallback(rich.codeExample || "");
    btn.textContent = ok ? "✓ 已复制" : "请手动复制";
    if (ok) setTimeout(() => { btn.textContent = "复制代码"; }, 1600);
  });

  const wireCopyStd = (btn) => {
    if (!btn) return;
    const orig = btn.textContent;
    btn.addEventListener("click", async () => {
      const ok = await copyTextWithFallback(interviewStd.join("\n"));
      btn.textContent = ok ? "✓ 已复制" : "请手动复制";
      if (ok) setTimeout(() => { btn.textContent = orig; }, 1600);
    });
  };
  wireCopyStd(container.querySelector("#btn-copy-std"));
  wireCopyStd(container.querySelector("#btn-copy-std-top"));

  // Inline Interactive Lab
  if (node.labId) {
    const labHost = container.querySelector("#inline-lab-host");
    if (labHost) mountSingleLab(node.labId, labHost);
  }

  // Personal Feynman Notepad + Ctrl+V Screenshot Paste + Live Markdown Preview + Dirty Indicator
  const noteInput = container.querySelector("#note-personal-text");
  const codeInput = container.querySelector("#note-personal-code");
  const dirtyBadge = container.querySelector("#notepad-dirty");
  const editPane = container.querySelector("#feynman-edit-pane");
  const previewPane = container.querySelector("#feynman-preview-pane");
  const imgFileInput = container.querySelector("#feynman-img-input");

  const checkDirty = () => {
    if (!dirtyBadge) return;
    const isDirty = noteInput.value !== (node.userNote || "") || codeInput.value !== (node.codeSnippet || "");
    dirtyBadge.hidden = !isDirty;
  };
  noteInput?.addEventListener("input", checkDirty);
  codeInput?.addEventListener("input", checkDirty);

  const renderFeynmanPreview = () => {
    if (!previewPane) return;
    const rawText = (noteInput?.value || "").trim();
    const rawCode = (codeInput?.value || "").trim();
    if (!rawText && !rawCode) {
      previewPane.innerHTML = `<div style="color:var(--ink-muted);text-align:center;padding:24px;">还没有个人复述内容，切回「编辑」输入文字或按 <code>Ctrl+V</code> 粘贴截图即可实时渲染。</div>`;
      return;
    }
    const htmlBlocks = rawText
      .replace(/\r\n/g, "\n")
      .split(/\n{2,}/)
      .map((blk) => {
        const t = blk.trim();
        if (!t) return "";
        const figs = [];
        const tokenized = t.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (_, alt, url) => {
          const cleanUrl = String(url || "").trim();
          if (!isSafeAssetUrl(cleanUrl)) return alt || "";
          const safe = escapeHtml(cleanUrl);
          const safeAlt = escapeHtml(alt || "费曼笔记截图");
          const idx = figs.length;
          figs.push(
            `<figure class="feynman-fig"><img src="${safe}" alt="${safeAlt}" data-zoom-src="${safe}" data-zoom-cap="${safeAlt}" /><figcaption>${safeAlt}</figcaption></figure>`
          );
          return `\u0000FIG${idx}\u0000`;
        });
        const restoreFigs = (html) => html.replace(/\u0000FIG(\d+)\u0000/g, (_, idx) => figs[Number(idx)] || "");
        if (/^\u0000FIG\d+\u0000$/.test(tokenized.trim())) {
          return restoreFigs(tokenized.trim());
        }
        if (tokenized.startsWith("- ") || tokenized.startsWith("* ")) {
          const items = tokenized
            .split("\n")
            .map((l) => l.replace(/^[-*]\s+/, "").trim())
            .filter(Boolean);
          return `<ul class="kp-bullets">${items.map((it) => `<li>${restoreFigs(fmtRichText(it))}</li>`).join("")}</ul>`;
        }
        return `<p>${restoreFigs(fmtRichText(tokenized).replace(/\n/g, "<br/>"))}</p>`;
      })
      .join("");

    const codeHtml = rawCode
      ? `<div class="code-card" style="margin-top:14px;"><div class="code-card-head mono"><span>我的补充代码 / 排障命令</span></div><pre><code>${highlightCode(
          rawCode,
          rich.codeLang || "python"
        )}</code></pre></div>`
      : "";
    previewPane.innerHTML = `${htmlBlocks}${codeHtml}`;
    previewPane.querySelectorAll("[data-zoom-src]").forEach((img) => {
      img.addEventListener("click", () => actions.openLightbox(img.dataset.zoomSrc, img.dataset.zoomCap));
    });
  };

  const fnModeBtns = Array.from(container.querySelectorAll("[data-fn-mode]"));
  fnModeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const isPrev = btn.dataset.fnMode === "preview";
      fnModeBtns.forEach((b) => {
        const act = b === btn;
        b.classList.toggle("active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
      if (editPane) editPane.hidden = isPrev;
      if (previewPane) {
        previewPane.hidden = !isPrev;
        if (isPrev) renderFeynmanPreview();
      }
    });
  });

  const uploadAndInsertImage = async (file) => {
    if (!file || !actions.pasteImage) return;
    if (file.size > 8 * 1024 * 1024) {
      actions.toast("图片超过 8MB 上限，请压缩后再粘贴");
      return;
    }
    actions.toast("正在上传截图到本地素材库...");
    try {
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(new Error("读取图片失败"));
        reader.readAsDataURL(file);
      });
      const url = await actions.pasteImage(dataUrl);
      const mdImg = `\n\n![笔记截图](${url})\n`;
      if (noteInput) {
        const start = noteInput.selectionStart ?? noteInput.value.length;
        const end = noteInput.selectionEnd ?? noteInput.value.length;
        noteInput.value = noteInput.value.slice(0, start) + mdImg + noteInput.value.slice(end);
        checkDirty();
      }
      actions.toast("✓ 截图已插入笔记，点「保存笔记」持久留存");
    } catch (err) {
      actions.toast(`贴图失败：${err.message || "请重试"}`);
    }
  };

  noteInput?.addEventListener("paste", (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    for (const item of items) {
      if (item.type && item.type.startsWith("image/")) {
        const file = item.getAsFile();
        if (file) {
          e.preventDefault();
          uploadAndInsertImage(file);
          return;
        }
      }
    }
  });
  container.querySelector("#btn-insert-img")?.addEventListener("click", () => imgFileInput?.click());
  imgFileInput?.addEventListener("change", () => {
    const f = imgFileInput.files?.[0];
    if (f) uploadAndInsertImage(f);
    imgFileInput.value = "";
  });

  container.querySelector("#btn-save-personal")?.addEventListener("click", async () => {
    const ok = await actions.saveUserNote(node.id, noteInput.value, codeInput.value);
    if (ok && dirtyBadge) dirtyBadge.hidden = true;
  });

  container.querySelector("#btn-delete-custom")?.addEventListener("click", () => actions.deleteCustomNode(node.id));

  // Prev / Next Pager
  container.querySelectorAll("[data-jump]").forEach((btn) => {
    btn.addEventListener("click", () => actions.openNote(btn.dataset.jump));
  });

  /* ==================== Window Scroll Progress + Scrollytelling Cue Spy ==================== */
  const fillEl = document.getElementById("note-reading-fill");
  const cueEls = Array.from(container.querySelectorAll("[data-stage-cue]"));
  const stepCardEls = Array.from(container.querySelectorAll("[data-step-sync]"));

  const onScroll = () => {
    const doc = document.documentElement;
    const maxScroll = Math.max(1, doc.scrollHeight - window.innerHeight);
    const pct = Math.max(0, Math.min(100, (window.scrollY / maxScroll) * 100));
    if (fillEl) fillEl.style.width = `${pct.toFixed(1)}%`;

    // Scrollytelling: morph Left Pure-Visual Stage + Paragraph-Driven Stepper Frame Sync (Tab 1 Split-Screen ONLY)
    const splitVisualActive = readerMode === "split" && (activePhase === "core" || activePhase === "all");
    if (!manualPin && splitVisualActive) {
      let desiredCue = cueEls[0]?.dataset.stageCue || activeChannel;
      for (const el of cueEls) {
        if (el.offsetParent === null) continue;
        if (el.getBoundingClientRect().top <= 260) {
          desiredCue = el.dataset.stageCue || desiredCue;
        }
      }
      if (desiredCue && desiredCue !== activeChannel && stageChannels.some((c) => c.id === desiredCue)) {
        setActiveChannel(desiredCue, false);
      }

      if (activeChannel === "stepper" && stepperCtrl && !stepperCtrl.isPlaying?.() && stepCardEls.length > 0) {
        let desiredStep = -1;
        for (const card of stepCardEls) {
          if (card.offsetParent === null) continue;
          const rect = card.getBoundingClientRect();
          if (rect.top <= 310 && rect.bottom >= 140) {
            desiredStep = Number(card.dataset.stepSync);
          }
        }
        if (desiredStep >= 0) stepperCtrl.setStep(desiredStep);
      }
    }
  };

  let scrollRaf = 0;
  const throttledScroll = () => {
    if (scrollRaf) return;
    scrollRaf = requestAnimationFrame(() => {
      scrollRaf = 0;
      onScroll();
    });
  };

  const mqNarrow = window.matchMedia("(max-width: 1100px)");
  const onMqChange = () => placeStepperNode();

  window.addEventListener("scroll", throttledScroll, { passive: true });
  mqNarrow.addEventListener?.("change", onMqChange);
  onScroll();

  activeScrollCleanup = () => {
    if (scrollRaf) cancelAnimationFrame(scrollRaf);
    window.removeEventListener("scroll", throttledScroll);
    mqNarrow.removeEventListener?.("change", onMqChange);
  };
}
