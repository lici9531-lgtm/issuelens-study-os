/**
 * IssueLens 研习手账 — Hot 100 算法题可视化精讲室
 * - 7 种交互式逐步执行动画渲染器（array_ptr / linked_list / stack_heap / tree / dp_grid / backtrack / graph_topo）
 * - 动画步骤与右侧实际 Python 3 代码行号实时联动高亮
 * - 配套高清原理图解（可点击放大）+ 力扣官方跳转链接 + 相似题目站内/外链双跳转
 */

import { escapeHtml, isSafeUrl } from "./utils.js";
import { copyTextWithFallback } from "./quick_capture.js";
import { annotateGlossaryInContainer, initGlossaryPopover } from "./glossary.js";

let activeAutoTimer = null;

export function stopHot100TutorTimer() {
  if (activeAutoTimer) {
    clearInterval(activeAutoTimer);
    activeAutoTimer = null;
  }
}

function resolveDiagramSrc(diag) {
  if (!diag || !diag.path) return "";
  if (diag.type === "desktop") {
    return `/api/asset?path=${encodeURIComponent(diag.path)}`;
  }
  const p = String(diag.path).trim();
  return isSafeUrl(p, false) ? p : "";
}

function highlightPyLine(line) {
  let s = escapeHtml(line);
  // Split inline comment first
  let comment = "";
  const hashIdx = s.indexOf("#");
  if (hashIdx >= 0) {
    comment = `<span class="tok-cm">${s.slice(hashIdx)}</span>`;
    s = s.slice(0, hashIdx);
  }
  // Strings
  s = s.replace(/(&quot;[^&]*?&quot;|&#39;[^&]*?&#39;)/g, '<span class="tok-str">$1</span>');
  // Keywords
  s = s.replace(
    /\b(def|class|return|if|elif|else|for|while|in|not|and|or|break|continue|pass|None|True|False|from|import|as|nonlocal|lambda|yield)\b/g,
    '<span class="tok-kw">$1</span>'
  );
  // Builtins / types
  s = s.replace(
    /\b(list|dict|set|tuple|int|str|bool|float|len|range|enumerate|min|max|sum|sorted|abs|zip|deque|heapq|defaultdict|Counter|inf)\b/g,
    '<span class="tok-bi">$1</span>'
  );
  // Numbers
  s = s.replace(/\b(\d+)\b/g, '<span class="tok-num">$1</span>');
  return s + comment;
}

function renderPointerMap(pointers) {
  const byIdx = new Map();
  if (pointers && typeof pointers === "object") {
    for (const [name, idx] of Object.entries(pointers)) {
      const n = Number(idx);
      if (!Number.isFinite(n)) continue;
      if (!byIdx.has(n)) byIdx.set(n, []);
      byIdx.get(n).push(name);
    }
  }
  return byIdx;
}

function renderAuxBox(step) {
  const items = Array.isArray(step.auxItems) ? step.auxItems : null;
  if (!step.auxTitle && (!items || items.length === 0)) return "";
  return `
    <div class="ht-aux-box">
      <div class="ht-aux-title mono">${escapeHtml(step.auxTitle || "辅助结构")}</div>
      <div class="ht-aux-chips">
        ${
          items && items.length > 0
            ? items.map((x) => `<span class="ht-aux-chip mono">${escapeHtml(String(x))}</span>`).join("")
            : `<span class="ht-aux-empty mono">（空）</span>`
        }
      </div>
    </div>`;
}

function renderVarsStrip(vars) {
  if (!vars || typeof vars !== "object" || Object.keys(vars).length === 0) return "";
  return `
    <div class="ht-vars-strip">
      <span class="ht-vars-lbl mono">变量状态</span>
      ${Object.entries(vars)
        .map(
          ([k, v]) =>
            `<span class="ht-var-pill mono"><strong>${escapeHtml(k)}</strong> = ${escapeHtml(
              typeof v === "object" ? JSON.stringify(v) : String(v)
            )}</span>`
        )
        .join("")}
    </div>`;
}

function renderArrayPtrStage(step) {
  const items = Array.isArray(step.items) ? step.items : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));
  const ptrByIdx = renderPointerMap(step.pointers);
  const win = Array.isArray(step.window) && step.window.length === 2 ? step.window.map(Number) : null;

  return `
    <div class="ht-array-wrap">
      ${items
        .map((val, idx) => {
          const inWin = win && idx >= win[0] && idx <= win[1];
          const cls = [
            "ht-cell",
            hi.has(idx) ? "is-active" : "",
            done.has(idx) ? "is-done" : "",
            inWin ? "is-window" : "",
          ]
            .filter(Boolean)
            .join(" ");
          const ptrs = ptrByIdx.get(idx) || [];
          return `
            <div class="ht-cell-col">
              <div class="ht-ptr-slot">
                ${ptrs.map((p) => `<span class="ht-ptr-badge mono">${escapeHtml(p)}</span>`).join("")}
              </div>
              <div class="${cls}">
                <span class="ht-cell-val mono">${escapeHtml(String(val))}</span>
              </div>
              <span class="ht-cell-idx mono">${idx}</span>
            </div>`;
        })
        .join("")}
    </div>
    ${renderAuxBox(step)}
  `;
}

function renderLinkedListStage(step) {
  const items = Array.isArray(step.items) ? step.items : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));
  const ptrByIdx = renderPointerMap(step.pointers);
  const revSet = new Set((step.reversedIdx || []).map(Number));

  return `
    <div class="ht-ll-wrap">
      ${items
        .map((val, idx) => {
          const ptrs = ptrByIdx.get(idx) || [];
          const isNull = /^none|null$/i.test(String(val).trim());
          const cls = [
            "ht-ll-node",
            isNull ? "is-null" : "",
            hi.has(idx) ? "is-active" : "",
            done.has(idx) ? "is-done" : "",
          ]
            .filter(Boolean)
            .join(" ");
          const arrow =
            idx < items.length - 1
              ? `<span class="ht-ll-arrow mono ${revSet.has(idx) ? "is-rev" : ""}">${revSet.has(idx) ? "←" : "→"}</span>`
              : "";
          return `
            <div class="ht-ll-unit">
              <div class="ht-ll-col">
                <div class="ht-ptr-slot">
                  ${ptrs.map((p) => `<span class="ht-ptr-badge mono">${escapeHtml(p)}</span>`).join("")}
                </div>
                <div class="${cls} mono">${escapeHtml(String(val))}</div>
              </div>
              ${arrow}
            </div>`;
        })
        .join("")}
    </div>
    ${renderAuxBox(step)}
  `;
}

function renderStackHeapStage(step) {
  const items = Array.isArray(step.items) ? step.items : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));
  const ptrByIdx = renderPointerMap(step.pointers);
  const stackItems = Array.isArray(step.auxItems) ? step.auxItems : [];

  return `
    <div class="ht-sh-grid">
      <div class="ht-sh-stream">
        <div class="ht-aux-title mono">输入序列</div>
        <div class="ht-array-wrap compact">
          ${items
            .map((val, idx) => {
              const ptrs = ptrByIdx.get(idx) || [];
              const cls = ["ht-cell", hi.has(idx) ? "is-active" : "", done.has(idx) ? "is-done" : ""].filter(Boolean).join(" ");
              return `
                <div class="ht-cell-col">
                  <div class="ht-ptr-slot">${ptrs.map((p) => `<span class="ht-ptr-badge mono">${escapeHtml(p)}</span>`).join("")}</div>
                  <div class="${cls}"><span class="ht-cell-val mono">${escapeHtml(String(val))}</span></div>
                  <span class="ht-cell-idx mono">${idx}</span>
                </div>`;
            })
            .join("")}
        </div>
      </div>
      <div class="ht-sh-vessel">
        <div class="ht-aux-title mono">${escapeHtml(step.auxTitle || "栈 / 堆")}</div>
        <div class="ht-stack-col">
          ${
            stackItems.length > 0
              ? [...stackItems]
                  .reverse()
                  .map(
                    (it, rIdx) =>
                      `<div class="ht-stack-item mono ${rIdx === 0 ? "is-top" : ""}">${escapeHtml(String(it))}${rIdx === 0 ? ' <small>TOP</small>' : ""}</div>`
                  )
                  .join("")
              : `<div class="ht-aux-empty mono">（空）</div>`
          }
        </div>
      </div>
    </div>
  `;
}

function renderTreeStage(step) {
  const nodes = Array.isArray(step.nodes) ? step.nodes : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));

  // Compute clean coordinates for level-order binary tree (up to 15 nodes / 4 levels)
  const W = 460;
  const maxNodes = Math.min(nodes.length, 15);
  const levels = maxNodes <= 1 ? 1 : maxNodes <= 3 ? 2 : maxNodes <= 7 ? 3 : 4;
  const H = levels <= 2 ? 130 : levels === 3 ? 190 : 245;
  const pos = [];
  for (let i = 0; i < maxNodes; i++) {
    const lvl = Math.floor(Math.log2(i + 1));
    const idxInLvl = i - (Math.pow(2, lvl) - 1);
    const countInLvl = Math.pow(2, lvl);
    const x = ((idxInLvl + 0.5) / countInLvl) * (W - 44) + 22;
    const y = 32 + lvl * 58;
    pos.push({ x, y });
  }

  let edgesSvg = "";
  for (let i = 0; i < maxNodes; i++) {
    if (nodes[i] === null || nodes[i] === undefined || nodes[i] === "") continue;
    const left = 2 * i + 1;
    const right = 2 * i + 2;
    if (left < maxNodes && nodes[left] !== null && nodes[left] !== undefined && nodes[left] !== "") {
      edgesSvg += `<line x1="${pos[i].x}" y1="${pos[i].y}" x2="${pos[left].x}" y2="${pos[left].y}" class="ht-tree-edge" />`;
    }
    if (right < maxNodes && nodes[right] !== null && nodes[right] !== undefined && nodes[right] !== "") {
      edgesSvg += `<line x1="${pos[i].x}" y1="${pos[i].y}" x2="${pos[right].x}" y2="${pos[right].y}" class="ht-tree-edge" />`;
    }
  }

  let nodesSvg = "";
  for (let i = 0; i < maxNodes; i++) {
    const v = nodes[i];
    if (v === null || v === undefined || v === "") continue;
    const cls = ["ht-tree-node", hi.has(i) ? "is-active" : "", done.has(i) ? "is-done" : ""].filter(Boolean).join(" ");
    nodesSvg += `
      <g class="${cls}" transform="translate(${pos[i].x}, ${pos[i].y})">
        <circle r="19"></circle>
        <text dy="5" text-anchor="middle">${escapeHtml(String(v))}</text>
      </g>`;
  }

  return `
    <div class="ht-tree-wrap">
      <svg viewBox="0 0 ${W} ${H}" class="ht-tree-svg" role="img" aria-label="二叉树动画演示">
        ${edgesSvg}
        ${nodesSvg}
      </svg>
    </div>
    ${renderAuxBox(step)}
  `;
}

function renderDpGridStage(step) {
  const grid = Array.isArray(step.grid) ? step.grid : [];
  const rows = Array.isArray(step.rows) ? step.rows : [];
  const cols = Array.isArray(step.cols) ? step.cols : [];
  const act = Array.isArray(step.activeCell) && step.activeCell.length === 2 ? `${step.activeCell[0]},${step.activeCell[1]}` : "";
  const fromSet = new Set((step.fromCells || []).map((c) => `${c[0]},${c[1]}`));

  return `
    <div class="ht-dp-wrap">
      <table class="ht-dp-table mono">
        ${
          cols.length > 0
            ? `<thead><tr>${rows.length > 0 ? "<th></th>" : ""}${cols.map((c) => `<th>${escapeHtml(String(c))}</th>`).join("")}</tr></thead>`
            : ""
        }
        <tbody>
          ${grid
            .map(
              (row, r) => `
            <tr>
              ${rows.length > 0 ? `<th>${escapeHtml(String(rows[r] ?? r))}</th>` : ""}
              ${row
                .map((cell, c) => {
                  const key = `${r},${c}`;
                  const cls = key === act ? "is-active" : fromSet.has(key) ? "is-from" : "";
                  return `<td class="${cls}">${escapeHtml(String(cell))}</td>`;
                })
                .join("")}
            </tr>`
            )
            .join("")}
        </tbody>
      </table>
    </div>
    ${renderAuxBox(step)}
  `;
}

function renderBacktrackStage(step) {
  const items = Array.isArray(step.items) ? step.items : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));
  const results = Array.isArray(step.results) ? step.results : [];

  return `
    <div class="ht-bt-wrap">
      <div class="ht-aux-title mono">可选分支 / 元素池</div>
      <div class="ht-array-wrap compact">
        ${items
          .map((val, idx) => {
            const cls = ["ht-cell", hi.has(idx) ? "is-active" : "", done.has(idx) ? "is-done" : ""].filter(Boolean).join(" ");
            return `<div class="ht-cell-col"><div class="${cls}"><span class="ht-cell-val mono">${escapeHtml(String(val))}</span></div></div>`;
          })
          .join("")}
      </div>
      ${renderAuxBox(step)}
      ${
        results.length > 0
          ? `<div class="ht-aux-box is-results">
               <div class="ht-aux-title mono">已收集解集 (${results.length})</div>
               <div class="ht-aux-chips">${results.map((r) => `<span class="ht-aux-chip ok mono">${escapeHtml(String(r))}</span>`).join("")}</div>
             </div>`
          : ""
      }
    </div>
  `;
}

function renderGraphTopoStage(step) {
  const nodes = Array.isArray(step.nodes) ? step.nodes : [];
  const edges = Array.isArray(step.edges) ? step.edges : [];
  const indeg = Array.isArray(step.indegree) ? step.indegree : [];
  const hi = new Set((step.highlight || []).map(Number));
  const done = new Set((step.done || []).map(Number));

  const W = 440;
  const H = 150;
  const n = Math.max(1, nodes.length);
  const pos = nodes.map((_, i) => ({
    x: ((i + 0.5) / n) * (W - 60) + 30,
    y: i % 2 === 0 ? 52 : 104,
  }));

  const edgesSvg = edges
    .map(([u, v]) => {
      if (!pos[u] || !pos[v]) return "";
      return `<line x1="${pos[u].x}" y1="${pos[u].y}" x2="${pos[v].x}" y2="${pos[v].y}" class="ht-tree-edge" marker-end="url(#htArrow)" />`;
    })
    .join("");

  const nodesSvg = nodes
    .map((label, i) => {
      const cls = ["ht-tree-node", hi.has(i) ? "is-active" : "", done.has(i) ? "is-done" : ""].filter(Boolean).join(" ");
      const inTxt = indeg[i] !== undefined ? `in=${indeg[i]}` : "";
      return `
        <g class="${cls}" transform="translate(${pos[i].x}, ${pos[i].y})">
          <circle r="21"></circle>
          <text dy="${inTxt ? "-1" : "5"}" text-anchor="middle">${escapeHtml(String(label))}</text>
          ${inTxt ? `<text dy="13" text-anchor="middle" class="ht-indeg-txt">${escapeHtml(inTxt)}</text>` : ""}
        </g>`;
    })
    .join("");

  return `
    <div class="ht-tree-wrap">
      <svg viewBox="0 0 ${W} ${H}" class="ht-tree-svg" role="img" aria-label="图论拓扑排序动画演示">
        <defs>
          <marker id="htArrow" viewBox="0 0 10 10" refX="26" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M0,1 L9,5 L0,9 z" fill="currentColor"></path>
          </marker>
        </defs>
        ${edgesSvg}
        ${nodesSvg}
      </svg>
    </div>
    ${renderAuxBox(step)}
  `;
}

function renderAnimVisual(kind, step) {
  if (!step) return `<div class="ht-aux-empty">暂无动画帧</div>`;
  switch (kind) {
    case "linked_list":
      return renderLinkedListStage(step);
    case "stack_heap":
      return renderStackHeapStage(step);
    case "tree":
      return renderTreeStage(step);
    case "dp_grid":
      return renderDpGridStage(step);
    case "backtrack":
      return renderBacktrackStage(step);
    case "graph_topo":
      return renderGraphTopoStage(step);
    default:
      return renderArrayPtrStage(step);
  }
}

export function renderHot100Studio(container, { guide, problem, status, prevProb, nextProb, actions }) {
  stopHot100TutorTimer();
  const codeLines = String(guide.code || "").split("\n");
  const anim = guide.anim || { kind: "array_ptr", title: "", steps: [] };
  const steps = Array.isArray(anim.steps) ? anim.steps : [];
  const lineNotes = Array.isArray(guide.lineNotes) ? guide.lineNotes : [];
  const pitfalls = Array.isArray(guide.pitfalls) ? guide.pitfalls : [];
  const links = (guide.leetcodeLinks || []).filter((l) => isSafeUrl(l.url, true));
  const similars = Array.isArray(guide.similarProblems) ? guide.similarProblems : [];
  const diagSrc = resolveDiagramSrc(guide.diagram);

  let stepIdx = 0;
  let playing = false;

  const diffTone = guide.difficulty === "简单" ? "sage" : guide.difficulty === "困难" ? "rose" : "amber";

  container.innerHTML = `
    <div class="ht-studio anim-rise">
      <!-- Top Bar -->
      <div class="ht-studio-top">
        <div class="ht-top-left">
          <button type="button" class="note-back-btn" id="ht-btn-back">← 返回刷题馆</button>
          <span class="mono ht-crumb">${escapeHtml(problem?.week || "")} · ${escapeHtml(guide.lc || "")}</span>
          <span class="ht-diff-pill ${diffTone} mono">${escapeHtml(guide.difficulty || "中等")}</span>
          <span class="ht-pattern-pill mono">${escapeHtml(guide.pattern || "核心模板")}</span>
        </div>
        <div class="ht-top-right">
          <div class="mastery-seg" id="ht-status-seg" role="group" aria-label="刷题掌握状态">
            <button type="button" data-hst="none" class="${status === "none" ? "active" : ""}" aria-pressed="${status === "none" ? "true" : "false"}">未刷</button>
            <button type="button" data-hst="reviewed" class="${status === "reviewed" ? "active" : ""}" aria-pressed="${status === "reviewed" ? "true" : "false"}">看解 AC (48h盲敲)</button>
            <button type="button" data-hst="blind_ac" class="${status === "blind_ac" ? "active" : ""}" aria-pressed="${status === "blind_ac" ? "true" : "false"}">✓ 盲敲稳过</button>
          </div>
        </div>
      </div>

      <!-- Hero Title + Official LeetCode Links + Complexity -->
      <div class="ht-hero-card">
        <div class="ht-hero-row">
          <div>
            <h1 class="ht-hero-title">${escapeHtml(guide.lc ? `${guide.lc} · ${guide.title}` : guide.title)}</h1>
            <p class="ht-intuition"><strong>核心直觉：</strong>${escapeHtml(guide.intuition || "")}</p>
          </div>
          <div class="ht-hero-actions">
            <div class="ht-complexity-row mono">
              <span>时间 <strong>${escapeHtml(guide.complexity?.time || "O(N)")}</strong></span>
              <span>空间 <strong>${escapeHtml(guide.complexity?.space || "O(N)")}</strong></span>
            </div>
            <div class="ht-lc-links">
              ${links
                .map(
                  (lk) =>
                    `<a class="btn-solid ht-lc-btn" href="${escapeHtml(lk.url)}" target="_blank" rel="noopener noreferrer">↗ 去力扣刷 ${escapeHtml(lk.lc)}</a>`
                )
                .join("")}
            </div>
          </div>
        </div>
      </div>

      <!-- Main Split: Left Interactive Step Animation | Right Synced Python 3 Code -->
      <div class="ht-main-grid">
        <section class="ht-panel ht-anim-panel" aria-label="交互式逐步执行动画">
          <div class="ht-panel-head">
            <div>
              <span class="eyebrow mono" style="margin-bottom:2px;">LIVE VISUAL ANIMATOR · 逐步动画演示</span>
              <h2 class="ht-panel-title">${escapeHtml(anim.title || "小例子逐步可视化推演")}</h2>
            </div>
            <span class="mono ht-step-counter" id="ht-step-counter">Step 1 / ${Math.max(1, steps.length)}</span>
          </div>

          <div class="ht-anim-controls">
            <button type="button" class="pill-action mono" id="ht-btn-reset" title="回到第 1 步">⏮ 重置</button>
            <button type="button" class="pill-action mono" id="ht-btn-prev">◀ 上一步</button>
            <button type="button" class="btn-solid ht-play-btn mono" id="ht-btn-play">▶ 自动播放</button>
            <button type="button" class="pill-action mono" id="ht-btn-next">下一步 ▶</button>
          </div>

          <div class="ht-anim-stage" id="ht-anim-stage"></div>
          <div id="ht-vars-host"></div>
          <div class="ht-step-narration" id="ht-step-narration"></div>
        </section>

        <section class="ht-panel ht-code-panel" aria-label="实际 Python 代码精讲">
          <div class="ht-panel-head">
            <div>
              <span class="eyebrow mono" style="margin-bottom:2px;">PYTHON 3 INTERVIEW SOLUTION · 行号与动画联动</span>
              <h2 class="ht-panel-title">面试可直接手写的 Python 代码</h2>
            </div>
            <button type="button" class="pill-action mono" id="ht-btn-copy-code">复制代码</button>
          </div>

          <div class="ht-code-box" id="ht-code-box">
            ${codeLines
              .map(
                (ln, i) => `
              <div class="ht-code-line" data-code-line="${i + 1}">
                <span class="ht-ln mono">${i + 1}</span>
                <code class="ht-lc">${highlightPyLine(ln) || " "}</code>
              </div>`
              )
              .join("")}
          </div>

          ${
            lineNotes.length > 0
              ? `<div class="ht-sub-block">
                   <div class="ht-sub-title mono">📌 关键代码逐行拆解（点击跳到对应代码行）</div>
                   <ul class="ht-linenotes-list">
                     ${lineNotes
                       .map(
                         (n) => `
                       <li data-focus-line="${Number(n.line)}">
                         <span class="ht-line-tag mono">L${Number(n.line)}</span>
                         <span>${escapeHtml(n.text)}</span>
                       </li>`
                       )
                       .join("")}
                   </ul>
                 </div>`
              : ""
          }

          ${
            pitfalls.length > 0
              ? `<div class="ht-sub-block is-pitfall">
                   <div class="ht-sub-title mono">⚠ 面试高频坑点与边界条件</div>
                   <ul class="ht-pitfall-list">
                     ${pitfalls.map((p) => `<li>${escapeHtml(p)}</li>`).join("")}
                   </ul>
                 </div>`
              : ""
          }
        </section>
      </div>

      <!-- Bottom Row: HD Visual Diagram + Similar Problems with Local & LeetCode Links -->
      <div class="ht-bottom-grid">
        ${
          diagSrc
            ? `<section class="ht-panel ht-diag-panel">
                 <div class="ht-panel-head">
                   <div>
                     <span class="eyebrow mono" style="margin-bottom:2px;">CONCEPT DIAGRAM · 原理配图助记</span>
                     <h2 class="ht-panel-title">高清模型图解（点击放大）</h2>
                   </div>
                   <button type="button" class="pill-action mono" id="ht-btn-zoom-diag">全屏放大 ↗</button>
                 </div>
                 <figure class="editorial-inline-figure" style="margin:6px 0 0;">
                   <div class="editorial-fig-frame">
                     <img
                       class="real-diagram-img"
                       src="${escapeHtml(diagSrc)}"
                       alt="${escapeHtml(guide.diagram?.caption || "算法模型图解")}"
                       id="ht-diag-img"
                       loading="lazy"
                     />
                   </div>
                   <figcaption>${escapeHtml(guide.diagram?.caption || "")}</figcaption>
                 </figure>
               </section>`
            : ""
        }

        <section class="ht-panel ht-sim-panel">
          <div class="ht-panel-head">
            <div>
              <span class="eyebrow mono" style="margin-bottom:2px;">SIMILAR PROBLEMS · 举一反三关联题</span>
              <h2 class="ht-panel-title">相似题目与一键跳转</h2>
            </div>
          </div>
          <div class="ht-sim-list">
            ${similars
              .map(
                (sim) => `
              <div class="ht-sim-card">
                <div class="ht-sim-info">
                  <div class="ht-sim-head">
                    <span class="ht-sim-lc mono">${escapeHtml(sim.lc)}</span>
                    <strong>${escapeHtml(sim.title)}</strong>
                  </div>
                  <p class="ht-sim-reason">${escapeHtml(sim.reason || "")}</p>
                </div>
                <div class="ht-sim-btns">
                  ${
                    sim.localId
                      ? `<button type="button" class="pill-action ok" data-open-sim="${escapeHtml(sim.localId)}">站内精讲 →</button>`
                      : ""
                  }
                  ${
                    isSafeUrl(sim.url, true)
                      ? `<a class="pill-action" href="${escapeHtml(sim.url)}" target="_blank" rel="noopener noreferrer">↗ 力扣原题</a>`
                      : ""
                  }
                </div>
              </div>`
              )
              .join("")}
          </div>
        </section>
      </div>

      <!-- Prev / Next Problem Pager -->
      <nav class="note-pager" aria-label="上下题切换" style="margin-top:20px;">
        ${
          prevProb
            ? `<button type="button" class="pager-card" data-jump-prob="${escapeHtml(prevProb.id)}">
                <span class="mono">← 上一题 · ${escapeHtml(prevProb.week || "")}</span>
                <strong>${escapeHtml(prevProb.label)}</strong>
              </button>`
            : `<div></div>`
        }
        ${
          nextProb
            ? `<button type="button" class="pager-card next" data-jump-prob="${escapeHtml(nextProb.id)}">
                <span class="mono">下一题 · ${escapeHtml(nextProb.week || "")} →</span>
                <strong>${escapeHtml(nextProb.label)}</strong>
              </button>`
            : `<div></div>`
        }
      </nav>
    </div>
  `;

  const stageEl = container.querySelector("#ht-anim-stage");
  const varsEl = container.querySelector("#ht-vars-host");
  const narrEl = container.querySelector("#ht-step-narration");
  const counterEl = container.querySelector("#ht-step-counter");
  const playBtn = container.querySelector("#ht-btn-play");

  const highlightCodeLine = (ln) => {
    container.querySelectorAll(".ht-code-line.is-exec").forEach((el) => el.classList.remove("is-exec"));
    if (!ln) return;
    const row = container.querySelector(`.ht-code-line[data-code-line="${ln}"]`);
    if (row) row.classList.add("is-exec");
  };

  const renderStep = () => {
    const st = steps[stepIdx] || steps[0];
    if (counterEl) counterEl.textContent = `Step ${stepIdx + 1} / ${Math.max(1, steps.length)}`;
    if (stageEl) stageEl.innerHTML = renderAnimVisual(anim.kind, st);
    if (varsEl) varsEl.innerHTML = renderVarsStrip(st?.vars);
    if (narrEl) {
      narrEl.innerHTML = `<span class="ht-step-dot mono">第 ${stepIdx + 1} 步</span><p>${escapeHtml(st?.desc || "")}</p>`;
      annotateGlossaryInContainer(narrEl.parentElement || container);
    }
    highlightCodeLine(st?.line);
  };

  const setPlaying = (nextPlay) => {
    playing = nextPlay;
    stopHot100TutorTimer();
    if (playBtn) playBtn.textContent = playing ? "⏸ 暂停播放" : "▶ 自动播放";
    if (playing && steps.length > 1) {
      activeAutoTimer = setInterval(() => {
        if (stepIdx < steps.length - 1) {
          stepIdx += 1;
          renderStep();
        } else {
          setPlaying(false);
        }
      }, 1700);
    }
  };

  initGlossaryPopover();
  annotateGlossaryInContainer(container);
  renderStep();

  container.querySelector("#ht-btn-back")?.addEventListener("click", () => {
    setPlaying(false);
    actions.closeHot100Studio();
  });
  container.querySelector("#ht-btn-reset")?.addEventListener("click", () => {
    setPlaying(false);
    stepIdx = 0;
    renderStep();
  });
  container.querySelector("#ht-btn-prev")?.addEventListener("click", () => {
    setPlaying(false);
    stepIdx = Math.max(0, stepIdx - 1);
    renderStep();
  });
  container.querySelector("#ht-btn-next")?.addEventListener("click", () => {
    setPlaying(false);
    stepIdx = Math.min(Math.max(0, steps.length - 1), stepIdx + 1);
    renderStep();
  });
  playBtn?.addEventListener("click", () => {
    if (!playing && stepIdx >= steps.length - 1) {
      stepIdx = 0;
      renderStep();
    }
    setPlaying(!playing);
  });

  container.querySelector("#ht-btn-copy-code")?.addEventListener("click", async () => {
    const ok = await copyTextWithFallback(guide.code || "");
    actions.toast?.(ok ? "✓ 已复制 Python 3 题解代码" : "复制失败，请手动选中复制");
  });

  container.querySelectorAll("[data-focus-line]").forEach((li) => {
    li.addEventListener("click", () => {
      setPlaying(false);
      highlightCodeLine(Number(li.dataset.focusLine));
    });
  });

  if (diagSrc) {
    const openZoom = () => actions.openLightbox?.(diagSrc, guide.diagram?.caption || "算法模型图解");
    container.querySelector("#ht-diag-img")?.addEventListener("click", openZoom);
    container.querySelector("#ht-btn-zoom-diag")?.addEventListener("click", openZoom);
  }

  container.querySelectorAll("#ht-status-seg button").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const nextSt = btn.dataset.hst;
      await actions.toggleHot100(guide.id, nextSt, { stayInStudio: true });
      container.querySelectorAll("#ht-status-seg button").forEach((b) => {
        const act = b.dataset.hst === nextSt;
        b.classList.toggle("active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
    });
  });

  container.querySelectorAll("[data-open-sim], [data-jump-prob]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.dataset.openSim || btn.dataset.jumpProb;
      if (targetId) {
        setPlaying(false);
        actions.openHot100Problem(targetId);
      }
    });
  });
}
