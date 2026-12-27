/**
 * IssueLens 研习手账 V3 — Interactive 4-Step Animated Visual Steppers
 * 13 bespoke theme-adaptive SVG engines (Light & Night Mode WCAG AA+)
 * Zero timer leaks: call cleanupSteppers() on unmount.
 */

const activeIntervals = new Set();

export function cleanupSteppers() {
  for (const id of activeIntervals) clearInterval(id);
  activeIntervals.clear();
}

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function fmtStepperCaption(s) {
  return escapeHtml(s)
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>");
}

function prefersReducedMotion() {
  return typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
}

/* Shared SVG helper for clean glowing step nodes (legible on both Desktop & 390px Mobile + Night Mode) */
function box(x, y, w, h, title, sub, active, accent = "var(--accent-cobalt)", done = false, dimmed = false) {
  const fill = active
    ? `color-mix(in srgb, ${accent} 16%, var(--surface))`
    : done
      ? `color-mix(in srgb, var(--accent-sage) 8%, var(--surface))`
      : "var(--surface)";
  const stroke = active ? accent : done ? "var(--accent-sage)" : "var(--border-strong)";
  const sw = active ? "2.2" : "1.2";
  const cls = active ? "sv-node active" : done ? "sv-node done" : "sv-node";
  const op = dimmed ? ' opacity="0.46"' : "";
  return `
    <g class="${cls}"${op}>
      ${active ? `<rect x="${x - 3}" y="${y - 3}" width="${w + 6}" height="${h + 6}" rx="12" fill="none" stroke="${accent}" stroke-opacity="0.28" stroke-width="4" />` : ""}
      <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" />
      <text x="${x + w / 2}" y="${y + (sub ? h / 2 - 5 : h / 2 + 4)}" text-anchor="middle" font-size="12.2" font-weight="700" fill="${active ? accent : "var(--ink)"}">${escapeHtml(title)}</text>
      ${sub ? `<text x="${x + w / 2}" y="${y + h / 2 + 12}" text-anchor="middle" font-size="10.2" fill="var(--ink-secondary)">${escapeHtml(sub)}</text>` : ""}
    </g>`;
}

function markerIdFor(accent) {
  if (!accent) return "sv-arr-cobalt";
  if (accent.includes("sage")) return "sv-arr-sage";
  if (accent.includes("amber")) return "sv-arr-amber";
  if (accent.includes("violet")) return "sv-arr-violet";
  if (accent.includes("rose")) return "sv-arr-rose";
  if (accent.includes("teal")) return "sv-arr-teal";
  return "sv-arr-cobalt";
}

function arrow(x1, y1, x2, y2, active, accent = "var(--accent-cobalt)") {
  const stroke = active ? accent : "var(--border-strong)";
  const cls = active ? "sv-arrow active" : "sv-arrow";
  const mId = active ? markerIdFor(accent) : "sv-arr-off";
  return `<line class="${cls}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${active ? 2.4 : 1.5}" stroke-dasharray="${active ? "5 4" : "none"}" marker-end="url(#${mId})" />`;
}

function svgShell(inner, ariaLabel = "交互式原理演进图解", height = 228) {
  const defs = [
    ["sv-arr-cobalt", "var(--accent-cobalt)"],
    ["sv-arr-sage", "var(--accent-sage)"],
    ["sv-arr-amber", "var(--accent-amber)"],
    ["sv-arr-violet", "var(--accent-violet)"],
    ["sv-arr-rose", "var(--accent-rose)"],
    ["sv-arr-teal", "var(--accent-teal)"],
    ["sv-arr-off", "var(--border-strong)"],
  ]
    .map(
      ([id, col]) =>
        `<marker id="${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="${col}" /></marker>`
    )
    .join("");
  return `
    <svg class="stepper-svg" viewBox="0 0 540 ${height}" role="img" aria-label="${escapeHtml(ariaLabel)}">
      <defs>${defs}</defs>
      ${inner}
    </svg>`;
}

/**
 * Render bespoke animated SVG for each of the 13 V3 stepper engines at active step `s` (0..3).
 */
export function renderStepperSvg(engine, s, ariaLabel = "交互式原理演进图解") {
  const idx = Math.max(0, Math.min(3, Number(s) || 0));

  switch (engine) {
    case "btree": {
      const probeTxt = [
        "PROBE key=1842 → Step 1: 根节点命中区间 [100..5000]",
        "PROBE key=1842 → Step 2: 分支页二分命中 [1000..2500]",
        "PROBE key=1842 → Step 3: 叶子页 #A 顺序扫 · 0.408ms",
        "PROBE key=1842 → Step 4: Covering INCLUDE 命中 · 0 回表!",
      ][idx];
      return svgShell(`
        ${box(195, 16, 150, 40, "Root 根节点 (Page 0)", "键范围 [100 | 5000]", idx === 0, "var(--accent-cobalt)", idx > 0)}
        ${arrow(235, 56, 145, 84, idx >= 1)}
        ${arrow(305, 56, 395, 84, false)}
        ${box(65, 84, 160, 40, "Branch 分支页 (Page 12)", "二分定位 [1000..2500]", idx === 1, "var(--accent-teal)", idx > 1)}
        ${box(315, 84, 160, 40, "Branch 分支页 (Page 88)", "跳过无关分支", false, "var(--accent-cobalt)", false, true)}
        ${arrow(145, 124, 115, 156, idx >= 2, "var(--accent-sage)")}
        ${arrow(180, 124, 265, 156, idx >= 2, "var(--accent-sage)")}
        ${box(20, 156, 160, 50, "Leaf 叶子页 #A", "双向链表顺序扫 · 0.4ms", idx === 2, "var(--accent-sage)", idx > 2)}
        ${box(196, 156, 154, 50, "Leaf 叶子页 #B", idx === 3 ? "Index Only · 0 回表!" : "Covering INCLUDE", idx === 3, "var(--accent-sage)", false)}
        <line x1="180" y1="181" x2="196" y2="181" stroke="${idx >= 2 ? "var(--accent-sage)" : "var(--border-strong)"}" stroke-width="2" />
        ${box(378, 156, 144, 50, "Heap 表数据页", idx === 3 ? "✕ 跳过回表" : "Random I/O 回表", false, "var(--accent-rose)", false, idx === 3)}
        ${
          idx === 3
            ? `<line x1="350" y1="181" x2="378" y2="181" stroke="var(--accent-rose)" stroke-width="1.5" stroke-dasharray="3 3" opacity="0.6" />
               <text x="364" y="174" text-anchor="middle" font-size="11" font-weight="700" fill="var(--accent-rose)">✕</text>`
            : arrow(350, 181, 378, 181, false)
        }
        <g>
          <rect x="20" y="218" width="500" height="24" rx="12" fill="var(--cta-bg)" />
          <text x="270" y="234" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--cta-fg)">${escapeHtml(probeTxt)}</text>
        </g>
      `, ariaLabel, 254);
    }

    case "sql": {
      const stages = [
        { y: 14, w: 460, x: 40, t: "1. FROM / JOIN", sub: "先拼出工作表笛卡尔/连接集", c: "var(--accent-cobalt)" },
        { y: 66, w: 400, x: 70, t: "2. WHERE 行级过滤", sub: "进分组前砍掉 90% 无关行 (早用索引)", c: "var(--accent-teal)" },
        { y: 118, w: 340, x: 100, t: "3. GROUP BY / HAVING + 窗口函数", sub: "OVER(PARTITION BY ... ORDER BY ...) 算排名", c: "var(--accent-amber)" },
        { y: 170, w: 280, x: 130, t: "4. SELECT 投影 → ORDER BY → LIMIT", sub: "此时才生成别名，最后截断 Top-N 输出", c: "var(--accent-sage)" },
      ];
      return svgShell(
        stages
          .map(
            (st, i) =>
              box(st.x, st.y, st.w, 40, st.t, st.sub, idx === i, st.c, idx > i) +
              (i < 3 ? arrow(270, st.y + 40, 270, st.y + 52, idx > i, st.c) : "")
          )
          .join(""),
        ariaLabel
      );
    }

    case "inverted": {
      const p1 = idx === 0 ? 0 : idx === 1 ? 1 : 2;
      const p2 = idx <= 1 ? 0 : 1;
      const listA = ["#12", "#405", "#10842"];
      const listB = ["#88", "#10842", "#11200"];
      const cellRow = (items, y, ptr, accent, label) => `
        <text x="20" y="${y + 17}" font-size="10" font-weight="700" fill="var(--ink-secondary)">${label}</text>
        ${items
          .map((val, i) => {
            const x = 138 + i * 74;
            const isPtr = i === ptr;
            const hit = idx >= 2 && val === "#10842";
            const fill = hit ? "color-mix(in srgb, var(--accent-sage) 22%, var(--surface))" : isPtr ? `color-mix(in srgb, ${accent} 16%, var(--surface))` : "var(--surface)";
            const st = hit ? "var(--accent-sage)" : isPtr ? accent : "var(--border-strong)";
            return `<rect x="${x}" y="${y}" width="64" height="24" rx="6" fill="${fill}" stroke="${st}" stroke-width="${hit || isPtr ? 2 : 1}" />
                    <text x="${x + 32}" y="${y + 15.5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="${hit ? "var(--accent-sage)" : isPtr ? accent : "var(--ink)"}">${val}</text>`;
          })
          .join("")}`;
      return svgShell(`
        ${box(18, 12, 152, 46, "Query 分词", "ValidationError ∩ Generic", idx === 0, "var(--accent-cobalt)", idx > 0)}
        ${arrow(170, 35, 200, 35, idx >= 1)}
        ${box(200, 12, 148, 46, "GIN 词典树定位", "O(log V) 找 Posting", idx === 1, "var(--accent-teal)", idx > 1)}
        ${arrow(348, 35, 376, 35, idx >= 2)}
        ${box(376, 12, 146, 46, idx === 3 ? "pg_trgm 3-gram" : "双指针有序归并", idx === 3 ? "类名变体兜底召回" : idx >= 2 ? "p1==p2 命中 #10842!" : "推进较小 doc_id", idx >= 2, idx === 3 ? "var(--accent-violet)" : "var(--accent-sage)", false)}
        <rect x="14" y="76" width="512" height="136" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="26" y="96" font-size="10" font-weight="700" fill="var(--accent-cobalt)">LIVE POINTER MERGE · 双指针实时归并演示</text>
        ${cellRow(listA, 108, p1, "var(--accent-teal)", "ValidationError →")}
        ${cellRow(listB, 146, p2, "var(--accent-cobalt)", "Generic →")}
        <rect x="372" y="108" width="142" height="62" rx="10" fill="${idx >= 2 ? "color-mix(in srgb, var(--accent-sage) 14%, var(--surface))" : "var(--surface-subtle)"}" stroke="${idx >= 2 ? "var(--accent-sage)" : "var(--border-strong)"}" stroke-width="${idx >= 2 ? 2 : 1}" />
        <text x="443" y="133" text-anchor="middle" font-size="11" font-weight="700" fill="${idx >= 2 ? "var(--accent-sage)" : "var(--ink-secondary)"}">${idx === 0 ? "等待对比" : idx === 1 ? "405 > 88 → p2++" : idx === 2 ? "✓ 命中 #10842" : "trgm 补全类名"}</text>
        <text x="443" y="152" text-anchor="middle" font-size="9.5" fill="var(--ink-secondary)">${idx >= 2 ? "O(n+m) 跳过 99% 无关行" : "p1=" + listA[p1] + " vs p2=" + listB[p2]}</text>
        <text x="270" y="198" text-anchor="middle" font-size="10" fill="var(--ink-secondary)">有序 Posting List 无需全表扫描，双指针线性推进即得精确交集</text>
      `, ariaLabel);
    }

    case "vector":
      return svgShell(`
        ${box(18, 18, 236, 86, "BM25 三维打分", "TF 饱和 (k1=1.2) × 罕见度 IDF × 篇幅 b", idx === 0, "var(--accent-teal)", idx > 0)}
        ${box(286, 18, 236, 86, "Embedding 语义向量", "高维空间余弦夹角 cos(θ) ∈ [-1, 1]", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${arrow(254, 61, 286, 61, idx >= 1)}
        <g>
          <rect x="18" y="122" width="236" height="92" rx="10" fill="${idx === 2 ? "color-mix(in srgb, var(--accent-rose) 12%, var(--surface))" : "var(--surface)"}" stroke="${idx === 2 ? "var(--accent-rose)" : "var(--border-strong)"}" stroke-width="${idx === 2 ? 2.2 : 1.2}" />
          <line x1="46" y1="196" x2="220" y2="196" stroke="var(--border-strong)" stroke-width="1.2" />
          <line x1="46" y1="196" x2="46" y2="136" stroke="var(--border-strong)" stroke-width="1.2" />
          <line x1="46" y1="196" x2="180" y2="196" stroke="var(--accent-cobalt)" stroke-width="2.4" />
          <line x1="46" y1="196" x2="152" y2="182" stroke="var(--accent-sage)" stroke-width="2.4" />
          <line x1="46" y1="196" x2="112" y2="138" stroke="var(--accent-rose)" stroke-width="2.2" stroke-dasharray="4 3" />
          <text x="246" y="181" text-anchor="end" font-size="9.5" font-weight="700" fill="var(--accent-sage)">C(0.9,0.1) cos=0.994</text>
          <text x="246" y="148" text-anchor="end" font-size="9.5" font-weight="700" fill="var(--accent-rose)">B(2,2) dot=2.0!</text>
          <text x="136" y="209" text-anchor="middle" font-size="9.5" fill="var(--ink-secondary)">未归一化点积会被长模长 B(2,2) 误导</text>
        </g>
        ${box(286, 122, 236, 92, "HNSW 图索引拐点", "<10K 精确扫描 (22.9MiB) · >50K 建 HNSW", idx === 3, "var(--accent-violet)", false)}
      `, ariaLabel);

    case "rrf": {
      const flipped = idx >= 2;
      const w10842 = flipped ? 268 : 186;
      const w11405 = flipped ? 168 : 204;
      const s10842 = flipped ? "0.0595 (#1 逆转!)" : "0.0431 (FTS MISS)";
      const s11405 = flipped ? "0.0377 (降回噪音)" : "0.0459 (噪音篡位!)";
      return svgShell(`
        ${box(14, 14, 110, 56, "1. 剥离版本号", "剔除 2.14.4", idx === 0, "var(--accent-amber)", idx > 0)}
        ${arrow(124, 42, 148, 42, idx >= 1)}
        ${box(148, 14, 126, 56, "2. 三路并行召回", "FTS + trgm + vec", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${arrow(274, 42, 298, 42, idx >= 2)}
        ${box(298, 14, 114, 56, "3. RRF(k=60)", "Σ w/(60+rank)", idx === 2, "var(--accent-sage)", idx > 2)}
        ${arrow(412, 42, 434, 42, idx >= 3)}
        ${box(434, 14, 92, 56, "4. Rerank", "3s 秒降级", idx === 3, "var(--accent-rose)", false)}
        <rect x="14" y="88" width="512" height="126" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="28" y="109" font-size="10" font-weight="700" fill="${flipped ? "var(--accent-sage)" : "var(--accent-rose)"}">${flipped ? "LIVE SCORE RACE · 剥离 2.14.4 后 #10842 断层夺回 Top-1!" : "BAD CASE #1 · 含 2.14.4 时版本噪音帖 #11405 篡位 Top-1"}</text>
        <text x="28" y="138" font-size="10.5" font-weight="700" fill="var(--accent-sage)">#10842 真原帖</text>
        <rect x="128" y="125" width="${w10842}" height="18" rx="6" fill="var(--accent-sage)" opacity="${flipped ? "0.92" : "0.55"}" />
        <text x="${134 + w10842}" y="138" font-size="10" font-weight="700" fill="var(--accent-sage)">${s10842}</text>
        <text x="28" y="172" font-size="10.5" font-weight="700" fill="var(--accent-rose)">#11405 噪音帖</text>
        <rect x="128" y="159" width="${w11405}" height="18" rx="6" fill="var(--accent-rose)" opacity="${flipped ? "0.48" : "0.88"}" />
        <text x="${134 + w11405}" y="172" font-size="10" font-weight="700" fill="var(--accent-rose)">${s11405}</text>
        <text x="270" y="201" text-anchor="middle" font-size="10" fill="var(--ink-secondary)">RRF 仅依赖排名免去跨算法分数校准，叠加同异常信号 +0.012 稳准兜底</text>
      `, ariaLabel);
    }

    case "mvcc":
      return svgShell(`
        ${box(18, 22, 162, 54, "Tuple v1 (初始版本)", idx === 0 ? "xmin=100 · xmax=0 · open" : "xmin=100 · xmax=101 · open", idx === 0, "var(--accent-sage)", idx > 0)}
        ${arrow(180, 49, 214, 49, idx >= 1, "var(--accent-amber)")}
        ${box(214, 22, 170, 54, "Tuple v2 (写时复制)", idx === 0 ? "尚未产生新版本" : "xmin=101 (未提交) · closed", idx === 1, "var(--accent-amber)", idx > 1, idx === 0)}
        ${arrow(384, 49, 412, 49, idx >= 3, "var(--accent-rose)")}
        ${box(412, 22, 112, 54, "VACUUM 回收", "清理死元组防膨胀", idx === 3, "var(--accent-rose)", false, idx < 2)}
        ${box(18, 116, 238, 88, "Tx B 快照 (xid=102 · RC / RR)", "无锁读 v1 ('open') · 读写互不阻塞!", idx === 2, "var(--accent-cobalt)", idx > 2)}
        ${box(284, 116, 240, 88, "并发更新防覆盖", "SELECT FOR UPDATE / 乐观锁 version+1", idx === 3, "var(--accent-violet)", false)}
        ${arrow(95, 116, 95, 76, idx === 2, "var(--accent-cobalt)")}
      `, ariaLabel);

    case "pydantic":
      return svgShell(`
        ${box(16, 68, 114, 82, "1. 外部请求", "JSON / Webhook", idx === 0, "var(--accent-amber)", idx > 0)}
        ${arrow(130, 109, 154, 109, idx >= 1)}
        ${box(154, 68, 118, 82, "2. Pydantic v2", "Rust 强类型校验", idx === 1, "var(--accent-sage)", idx > 1)}
        ${arrow(272, 109, 296, 109, idx >= 2)}
        ${box(296, 68, 114, 82, "3. Upsert 落库", "ON CONFLICT 幂等", idx === 2, "var(--accent-cobalt)", idx > 2)}
        ${arrow(410, 109, 434, 109, idx >= 3)}
        ${box(434, 68, 92, 82, "4. Alembic", "版本可回滚", idx === 3, "var(--accent-violet)", false)}
        <text x="270" y="196" text-anchor="middle" font-size="10.5" fill="var(--ink-secondary)">脏数据 422 挡在入口 · 重复同步零报错 · Schema 变更全留痕</text>
      `, ariaLabel);

    case "async":
      return svgShell(`
        ${box(14, 64, 112, 84, "1. Redis 幂等锁", "SET NX EX + Lua", idx === 0, "var(--accent-rose)", idx > 0)}
        ${arrow(126, 106, 150, 106, idx >= 1)}
        ${box(150, 64, 112, 84, "2. 202 秒回", "18ms 释放连接", idx === 1, "var(--accent-amber)", idx > 1)}
        ${arrow(262, 106, 286, 106, idx >= 2)}
        ${box(286, 64, 112, 84, "3. ARQ Worker", "异步协程不堵 Loop", idx === 2, "var(--accent-cobalt)", idx > 2)}
        ${arrow(398, 106, 422, 106, idx >= 3)}
        ${box(422, 64, 104, 84, "4. SSE 推流", "单向事件实时渲染", idx === 3, "var(--accent-sage)", false)}
        <text x="270" y="194" text-anchor="middle" font-size="10.5" fill="var(--ink-secondary)">pending → retrieving → agent_running → verifying → completed</text>
      `, ariaLabel);

    case "prompt-cache": {
      const hitPct = [0, 45, 88, 92][idx];
      const barW = [14, 214, 418, 438][idx];
      const barCol = idx === 0 ? "var(--accent-rose)" : idx === 1 ? "var(--accent-cobalt)" : "var(--accent-sage)";
      const metricLine = [
        "0% 命中 · 顶部放时间戳，10 轮重算 Prefill (75k Token)",
        "Prefill 决定 TTFT · Decode 显存带宽决定 TPOT",
        "88% 命中 · System+Tools 静态置顶，成本直降",
        "4 步治理 · 外存 + 摘要 + 隔离，75k → 14k (−81%)",
      ][idx];
      return svgShell(`
        ${box(14, 16, 114, 72, "1. 缓存杀手", idx === 0 ? "顶部 ts 击穿!" : "已移至末尾 ✓", idx === 0, idx === 0 ? "var(--accent-rose)" : "var(--accent-sage)", idx > 0)}
        ${arrow(128, 52, 148, 52, idx >= 1)}
        ${box(148, 16, 118, 72, "2. TTFT/TPOT", "Prefill vs Decode", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${arrow(266, 52, 286, 52, idx >= 2)}
        ${box(286, 16, 118, 72, "3. 静态前缀", "System+Tools 置顶", idx === 2, "var(--accent-violet)", idx > 2)}
        ${arrow(404, 52, 424, 52, idx >= 3)}
        ${box(424, 16, 102, 72, "4. 上下文治理", "外存+截断隔离", idx === 3, "var(--accent-teal)", false)}
        <rect x="14" y="108" width="512" height="98" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="28" y="134" font-size="11.5" font-weight="700" fill="${barCol}">PREFIX KV CACHE · 命中率 ${hitPct}%（缓存按 1 折计费）</text>
        <rect x="28" y="148" width="484" height="14" rx="7" fill="var(--surface-subtle)" stroke="var(--border)" />
        <rect x="28" y="148" width="${barW}" height="14" rx="7" fill="${barCol}" />
        <text x="28" y="186" font-size="11.5" font-weight="600" fill="var(--ink)">${escapeHtml(metricLine)}</text>
      `, ariaLabel);
    }

    case "innodb-2pc": {
      const crashNote = [
        "先写 Undo Log（MVCC/回滚），再改 Buffer Pool 脏页",
        "写 Redo PREPARE（无 Binlog 宕机自动回滚）",
        "Binlog fsync 落盘（宕机凭 XID 自动补提交）",
        "写 Redo COMMIT → 崩溃安全 + 主从 100% 强一致",
      ][idx];
      return svgShell(`
        ${box(14, 18, 114, 74, "1. Undo+脏页", "Buffer Pool 修改", idx === 0, "var(--accent-amber)", idx > 0)}
        ${arrow(128, 55, 148, 55, idx >= 1)}
        ${box(148, 18, 114, 74, "2. Redo 预写", "PREPARE 顺序写", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${arrow(262, 55, 282, 55, idx >= 2)}
        ${box(282, 18, 118, 74, "3. Binlog 落盘", "fsync + XID 归档", idx === 2, "var(--accent-violet)", idx > 2)}
        ${arrow(400, 55, 420, 55, idx >= 3)}
        ${box(420, 18, 106, 74, "4. Redo 提交", "2PC COMMIT 完成", idx === 3, "var(--accent-sage)", false)}
        <rect x="14" y="112" width="512" height="94" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="28" y="138" font-size="11.5" font-weight="700" fill="var(--accent-cobalt)">MYSQL INNODB 2PC · 崩溃恢复裁决轴 (XID)</text>
        <line x1="28" y1="160" x2="510" y2="160" stroke="var(--border-strong)" stroke-width="2" />
        <circle cx="90" cy="160" r="6" fill="${idx >= 0 ? "var(--accent-amber)" : "var(--border)"}" />
        <circle cx="220" cy="160" r="6" fill="${idx >= 1 ? "var(--accent-cobalt)" : "var(--border)"}" />
        <circle cx="355" cy="160" r="6" fill="${idx >= 2 ? "var(--accent-violet)" : "var(--border)"}" />
        <circle cx="480" cy="160" r="6" fill="${idx >= 3 ? "var(--accent-sage)" : "var(--border)"}" />
        <text x="28" y="189" font-size="11.5" font-weight="600" fill="var(--ink)">${escapeHtml(crashNote)}</text>
      `, ariaLabel);
    }

    case "next-key-lock": {
      const lockNote = [
        "普通 SELECT 走快照读（ReadView MVCC，不加锁）",
        "FOR UPDATE 当前读加 Next-Key Lock 锁住 (5, 15]",
        "并发 INSERT id=12 被间隙锁阻塞，杜绝当前读幻读",
        "避坑：禁先快照读再 UPDATE，改用入口加锁 / Upsert",
      ][idx];
      return svgShell(`
        ${box(14, 18, 104, 68, "id = 5", "已有索引记录", false, "var(--accent-teal)", idx > 0)}
        ${box(138, 18, 118, 68, "id = 10", idx >= 1 ? "Record+Gap 锁" : "索引记录", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${box(276, 18, 118, 68, "Gap (10,15)", idx === 2 ? "INSERT 12 阻塞" : "间隙锁防幻读", idx === 2, "var(--accent-rose)", idx > 2)}
        ${box(414, 18, 112, 68, "混用避坑", idx === 3 ? "入口加锁/Upsert" : "防见幻影行", idx === 3, "var(--accent-sage)", false)}
        ${arrow(118, 52, 138, 52, idx >= 1)}
        ${arrow(256, 52, 276, 52, idx >= 2)}
        ${arrow(394, 52, 414, 52, idx >= 3)}
        <rect x="14" y="108" width="512" height="96" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="28" y="136" font-size="11.5" font-weight="700" fill="${idx === 2 ? "var(--accent-rose)" : "var(--accent-cobalt)"}">INNODB RR · 快照读 ReadView vs 当前读 Next-Key Lock</text>
        <text x="28" y="172" font-size="11.5" font-weight="600" fill="var(--ink)">${escapeHtml(lockNote)}</text>
      `, ariaLabel);
    }

    case "agent": {
      const budgetBarW = [16, 161, 259, 293][idx];
      const budgetTxt = [
        "0 / 4,000 (0%) · Step 1 纯确定性四路粗排 38ms",
        "1,350 / 4,000 (34%) · Step 2 只读 MCP 核对",
        "2,180 / 4,000 (55%) · Step 3 SQL 引用门禁校验",
        "2,460 / 4,000 (62%) · DONE 剩余 38% 余量 (0 幻觉)",
      ][idx];
      return svgShell(`
        ${box(16, 18, 110, 74, "1. RETRIEVE", "确定性四路粗排", idx === 0, "var(--accent-teal)", idx > 0)}
        ${arrow(126, 55, 150, 55, idx >= 1)}
        ${box(150, 18, 114, 74, "2. 只读 MCP", "max_steps ≤ 4", idx === 1, "var(--accent-violet)", idx > 1)}
        ${arrow(264, 55, 288, 55, idx >= 2)}
        ${box(288, 18, 114, 74, "3. 引用门禁", "SQL 核验零幻觉", idx === 2, "var(--accent-rose)", idx > 2)}
        ${arrow(402, 55, 426, 55, idx >= 3)}
        ${box(426, 18, 100, 74, "4. 审计/降级", "Trace + 兜底", idx === 3, "var(--accent-sage)", false)}
        <rect x="16" y="112" width="508" height="94" rx="12" fill="var(--surface)" stroke="var(--border)" />
        <text x="32" y="138" font-size="11.5" font-weight="700" fill="var(--accent-violet)">HARD BUDGET · 已消耗 Token / 上限 4,000</text>
        <rect x="32" y="152" width="476" height="14" rx="7" fill="var(--surface-subtle)" stroke="var(--border)" />
        <rect x="32" y="152" width="${budgetBarW}" height="14" rx="7" fill="${idx === 3 ? "var(--accent-sage)" : "var(--accent-cobalt)"}" />
        <text x="32" y="188" font-size="11.5" font-weight="600" fill="var(--ink)">${escapeHtml(budgetTxt)}</text>
      `, ariaLabel);
    }

    case "eval":
      return svgShell(`
        ${box(20, 22, 236, 76, "1. 时间截断防泄露", "候选严格满足 created_at < T_query", idx === 0, "var(--accent-rose)", idx > 0)}
        ${box(284, 22, 236, 76, "2. 排除自召回与假阳性", "剔除自身 ID 与重复标注污染", idx === 1, "var(--accent-amber)", idx > 1)}
        ${arrow(256, 60, 284, 60, idx >= 1)}
        ${box(20, 124, 236, 82, "3. V0 → V3 四版本消融", "FTS → Hybrid → +Rerank → +Agent", idx === 2, "var(--accent-cobalt)", idx > 2)}
        ${box(284, 124, 236, 82, "4. pytest 离线 Mock 回归", "零真实 Token 消耗秒验边界条件", idx === 3, "var(--accent-sage)", false)}
        ${arrow(256, 165, 284, 165, idx >= 3)}
      `, ariaLabel);

    case "algo":
      return svgShell(`
        ${box(18, 22, 240, 74, "1. 提炼核心不变式", "窗口单调性 / 指针定义 / 状态转移", idx === 0, "var(--accent-cobalt)", idx > 0)}
        ${box(282, 22, 240, 74, "2. 选定 O(1) 协同结构", "HashMap 定位 ↔ 双向链表 O(1) 移头", idx === 1, "var(--accent-violet)", idx > 1)}
        ${arrow(258, 59, 282, 59, idx >= 1)}
        ${box(18, 124, 240, 82, "3. 边界与淘汰同步", "虚拟头尾哨兵 · 删节点必同步删 dict[key]", idx === 2, "var(--accent-rose)", idx > 2)}
        ${box(282, 124, 240, 82, "4. 48h 无提示盲敲验收", "口述时空复杂度 + 追问并发分段锁", idx === 3, "var(--accent-sage)", false)}
        ${arrow(258, 165, 282, 165, idx >= 3)}
      `, ariaLabel);

    case "http":
      return svgShell(`
        ${box(16, 64, 112, 84, "1. uv 锁依赖", "pyproject.toml", idx === 0, "var(--accent-sage)", idx > 0)}
        ${arrow(128, 106, 152, 106, idx >= 1)}
        ${box(152, 64, 112, 84, "2. 分层解耦", "API/Service/Repo", idx === 1, "var(--accent-cobalt)", idx > 1)}
        ${arrow(264, 106, 288, 106, idx >= 2)}
        ${box(288, 64, 112, 84, "3. 异步抓取", "httpx + 限流退避", idx === 2, "var(--accent-amber)", idx > 2)}
        ${arrow(400, 106, 424, 106, idx >= 3)}
        ${box(424, 64, 102, 84, "4. 增量续传", "since / ETag", idx === 3, "var(--accent-teal)", false)}
        <text x="270" y="194" text-anchor="middle" font-size="10.5" fill="var(--ink-secondary)">零凭空硬编码密钥 · 幂等重试 · 断点续传不重抓</text>
      `, ariaLabel);

    case "network":
    default:
      return svgShell(`
        ${box(16, 64, 112, 84, "1. 浏览器/前端", "TCP + TLS 1.3", idx === 0, "var(--accent-cobalt)", idx > 0)}
        ${arrow(128, 106, 152, 106, idx >= 1)}
        ${box(152, 64, 112, 84, "2. Caddy 反代", "自动 HTTPS 证书", idx === 1, "var(--accent-sage)", idx > 1)}
        ${arrow(264, 106, 288, 106, idx >= 2)}
        ${box(288, 64, 112, 84, "3. FastAPI+ARQ", "配额防刷限流", idx === 2, "var(--accent-amber)", idx > 2)}
        ${arrow(400, 106, 424, 106, idx >= 3)}
        ${box(424, 64, 102, 84, "4. PG + Redis", "内网容器隔离", idx === 3, "var(--accent-violet)", false)}
        <text x="270" y="194" text-anchor="middle" font-size="10.5" fill="var(--ink-secondary)">2C2G 轻量云稳跑公网 · 简历附可点击演示链接</text>
      `, ariaLabel);
  }
}

/**
 * Mount a full interactive 4-step Visual Stepper inside `host`.
 * Returns a controller `{ setStep, stop }` for external sync if needed.
 */
export function mountStepperWidget(host, stepperData, options = {}) {
  if (!host || !stepperData || !Array.isArray(stepperData.steps) || stepperData.steps.length === 0) {
    return { setStep: () => {}, stop: () => {}, setCompact: () => {} };
  }

  const steps = stepperData.steps;
  const engine = stepperData.engine || "rrf";
  let compact = Boolean(options.compactStage);
  let cur = 0;
  let timer = null;

  const stopPlay = () => {
    if (timer) {
      clearInterval(timer);
      activeIntervals.delete(timer);
      timer = null;
    }
    const playBtn = host.querySelector("[data-st-play]");
    if (playBtn) {
      playBtn.textContent = "▶ 自动演进";
      playBtn.setAttribute("aria-pressed", "false");
    }
  };

  const render = (isManual = false) => {
    const activeEl = document.activeElement;
    let restoreSelector = null;
    if (activeEl && host.contains(activeEl)) {
      if (activeEl.hasAttribute("data-st-idx")) restoreSelector = `[data-st-idx="${activeEl.getAttribute("data-st-idx")}"]`;
      else if (activeEl.hasAttribute("data-st-prev")) restoreSelector = "[data-st-prev]";
      else if (activeEl.hasAttribute("data-st-next")) restoreSelector = "[data-st-next]";
      else if (activeEl.hasAttribute("data-st-play")) restoreSelector = "[data-st-play]";
    }

    const step = steps[cur] || steps[0];
    const svgAria = `${stepperData.title || "原理步进"} — Step ${cur + 1}/${steps.length}: ${step.label || ""}`;
    // In compact left split-stage: eliminate duplicate H1/subtitle/Step-1 story wall — keep pure visual focus!
    const compactLabel = String(step.label || `Step ${cur + 1}`).replace(/^Step\s*\d+\s*[·:：]\s*/i, "");
    host.innerHTML = `
      <div class="stepper-card ${compact ? "is-compact-stage" : ""}">
        ${
          compact
            ? ""
            : `<div class="stepper-head">
                <div style="min-width:0;">
                  <div class="stepper-title">${escapeHtml(stepperData.title || "分步原理交互演进")}</div>
                  ${stepperData.subtitle ? `<div class="stepper-sub">${escapeHtml(stepperData.subtitle)}</div>` : ""}
                </div>
                <button type="button" class="stepper-play-btn mono" data-st-play aria-pressed="${timer ? "true" : "false"}">${timer ? "⏸ 暂停" : "▶ 自动演进"}</button>
              </div>`
        }

        <div class="stepper-pills" role="tablist" aria-label="原理步骤切换">
          ${steps
            .map(
              (st, i) => `
            <button type="button" role="tab" aria-selected="${i === cur ? "true" : "false"}" tabindex="${i === cur ? "0" : "-1"}" class="stepper-pill ${i === cur ? "active" : ""} ${i < cur ? "done" : ""}" data-st-idx="${i}">
              <span class="mono">0${i + 1}</span>
              <span>${escapeHtml(st.badge || `Step ${i + 1}`)}</span>
            </button>`
            )
            .join("")}
        </div>

        <div class="stepper-canvas">
          ${renderStepperSvg(engine, cur, svgAria)}
        </div>

        ${
          compact
            ? `<div class="stepper-compact-foot" ${isManual ? 'aria-live="polite"' : ""}>
                 <strong class="stepper-cap-label">${escapeHtml(compactLabel)}</strong>
                 <button type="button" class="stepper-play-btn mono" data-st-play aria-pressed="${timer ? "true" : "false"}">${timer ? "⏸ 暂停" : "▶ 演进"}</button>
               </div>`
            : `<div class="stepper-caption-card" ${isManual ? 'aria-live="polite"' : ""}>
                 <div class="stepper-cap-top">
                   <strong class="stepper-cap-label">${escapeHtml(step.label || `Step ${cur + 1}`)}</strong>
                   ${step.metric ? `<span class="stepper-metric mono">${escapeHtml(step.metric)}</span>` : ""}
                 </div>
                 <p class="stepper-cap-text">${fmtStepperCaption(step.caption || "")}</p>
               </div>`
        }

        <div class="stepper-controls">
          <button type="button" class="stepper-nav-btn" data-st-prev ${cur === 0 ? "disabled" : ""}>← 上一步</button>
          <span class="mono stepper-counter">${cur + 1} / ${steps.length}</span>
          <button type="button" class="stepper-nav-btn primary" data-st-next>${cur === steps.length - 1 ? "重播 ↺" : "下一步 →"}</button>
        </div>
      </div>
    `;

    const tabBtns = Array.from(host.querySelectorAll("[data-st-idx]"));
    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        stopPlay();
        cur = Number(btn.dataset.stIdx);
        render(true);
      });
      btn.addEventListener("keydown", (e) => {
        let next = -1;
        if (e.key === "ArrowRight") next = (cur + 1) % steps.length;
        else if (e.key === "ArrowLeft") next = (cur - 1 + steps.length) % steps.length;
        else if (e.key === "Home") next = 0;
        else if (e.key === "End") next = steps.length - 1;
        if (next >= 0) {
          e.preventDefault();
          stopPlay();
          cur = next;
          render(true);
          host.querySelector(`[data-st-idx="${cur}"]`)?.focus();
        }
      });
    });

    host.querySelector("[data-st-prev]")?.addEventListener("click", () => {
      stopPlay();
      if (cur > 0) {
        cur -= 1;
        render(true);
      }
    });

    host.querySelector("[data-st-next]")?.addEventListener("click", () => {
      stopPlay();
      cur = (cur + 1) % steps.length;
      render(true);
    });

    host.querySelector("[data-st-play]")?.addEventListener("click", () => {
      if (timer) {
        stopPlay();
        return;
      }
      if (prefersReducedMotion()) {
        cur = (cur + 1) % steps.length;
        render(true);
        return;
      }
      timer = setInterval(() => {
        cur = (cur + 1) % steps.length;
        render(false);
      }, 2600);
      activeIntervals.add(timer);
      render(true);
    });

    if (restoreSelector) {
      const target = host.querySelector(restoreSelector);
      if (target && !target.disabled) target.focus({ preventScroll: true });
      else host.querySelector(`[data-st-idx="${cur}"]`)?.focus({ preventScroll: true });
    }
  };

  render();

  return {
    setStep(i) {
      const next = Math.max(0, Math.min(steps.length - 1, Number(i) || 0));
      if (next !== cur) {
        stopPlay();
        cur = next;
        render();
      }
    },
    setCompact(flag) {
      const next = Boolean(flag);
      if (next !== compact) {
        compact = next;
        render();
      }
    },
    stop: stopPlay,
    isPlaying: () => Boolean(timer),
  };
}
