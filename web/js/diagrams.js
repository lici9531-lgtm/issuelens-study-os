/**
 * Bespoke Editorial Textbook SVG Concept Diagrams
 * Styled in sunlit Swiss / Stripe Press stationery clarity:
 * pure white stage, calm sage/cobalt/amber/rose tint blocks, crisp Chinese typography, zero clipping.
 */

const DEFS = `
  <defs>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#4E5A6E"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#2F66D0"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#1E7E62"/>
    </marker>
    <marker id="arr-rose" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#D9485F"/>
    </marker>
  </defs>
`;

const DIAGRAMS = {
  "hybrid-rrf": {
    caption: "图解：IssueLens 混合检索 + RRF 无量纲融合 + Cross-Encoder 精排与优雅降级链路",
    svg: `<svg viewBox="0 0 780 310" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="310" rx="16" fill="#FFFFFF"/>
      <!-- Query Input -->
      <rect x="22" y="114" width="118" height="82" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="81" y="142" text-anchor="middle" font-size="12" font-weight="700" fill="#1C2331">用户新 Issue</text>
      <text x="81" y="162" text-anchor="middle" font-size="10.5" fill="#4E5A6E">标题 + 报错堆栈</text>
      <text x="81" y="180" text-anchor="middle" font-size="10" fill="#1E7E62">先滤掉 Bot/wontfix</text>

      <!-- 3 Parallel Recall Tracks -->
      <path d="M 140 155 C 168 155, 165 64, 198 64" stroke="#2F66D0" stroke-width="1.7" fill="none" marker-end="url(#arr-blue)"/>
      <path d="M 140 155 L 198 155" stroke="#1E7E62" stroke-width="1.7" fill="none" marker-end="url(#arr-green)"/>
      <path d="M 140 155 C 168 155, 165 246, 198 246" stroke="#6B5CE7" stroke-width="1.7" fill="none" marker-end="url(#arr-ink)"/>

      <rect x="202" y="28" width="168" height="72" rx="12" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.4"/>
      <text x="286" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">① GIN 全文倒排</text>
      <text x="286" y="74" text-anchor="middle" font-size="10.5" fill="#3B557D">关键词精确词干 · 1.98ms</text>
      <text x="286" y="90" text-anchor="middle" font-size="9.5" fill="#64748B">擅长：标准英文词项</text>

      <rect x="202" y="119" width="168" height="72" rx="12" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.4"/>
      <text x="286" y="145" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">② pg_trgm 三元组</text>
      <text x="286" y="165" text-anchor="middle" font-size="10.5" fill="#2A5E4D">驼峰报错名子串 · 0.60ms</text>
      <text x="286" y="181" text-anchor="middle" font-size="9.5" fill="#64748B">兜底：2.14.4 Bad Case</text>

      <rect x="202" y="210" width="168" height="72" rx="12" fill="#F3F1FE" stroke="#C4B5FD" stroke-width="1.4"/>
      <text x="286" y="236" text-anchor="middle" font-size="12" font-weight="700" fill="#5B45D6">③ pgvector 语义路</text>
      <text x="286" y="256" text-anchor="middle" font-size="10.5" fill="#4C417A">余弦距离 &lt;=&gt; 语义召回</text>
      <text x="286" y="272" text-anchor="middle" font-size="9.5" fill="#64748B">补齐：同义不同词鸿沟</text>

      <!-- Converge to RRF -->
      <path d="M 370 64 C 402 64, 400 142, 428 148" stroke="#4E5A6E" stroke-width="1.5" fill="none" marker-end="url(#arr-ink)"/>
      <path d="M 370 155 L 428 155" stroke="#4E5A6E" stroke-width="1.5" fill="none" marker-end="url(#arr-ink)"/>
      <path d="M 370 246 C 402 246, 400 168, 428 162" stroke="#4E5A6E" stroke-width="1.5" fill="none" marker-end="url(#arr-ink)"/>

      <rect x="432" y="96" width="142" height="118" rx="14" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.6"/>
      <text x="503" y="124" text-anchor="middle" font-size="12.5" font-weight="700" fill="#A85D0E">RRF 融合排序</text>
      <rect x="448" y="136" width="110" height="28" rx="7" fill="#FFFFFF" stroke="#F5C06B" stroke-width="1"/>
      <text x="503" y="154" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#1C2331">Σ 1 / (60 + r)</text>
      <text x="503" y="182" text-anchor="middle" font-size="10" fill="#7C5422">+ 规则信号加权</text>
      <text x="503" y="199" text-anchor="middle" font-size="10" fill="#7C5422">产出 Top-20 候选</text>

      <!-- Rerank & Fallback -->
      <path d="M 574 155 L 614 155" stroke="#1E7E62" stroke-width="1.8" fill="none" marker-end="url(#arr-green)"/>
      <rect x="618" y="84" width="140" height="142" rx="14" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.6"/>
      <text x="688" y="114" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">BGE-Reranker</text>
      <text x="688" y="134" text-anchor="middle" font-size="10.5" fill="#2A5E4D">Cross-Encoder 精排</text>
      <text x="688" y="152" text-anchor="middle" font-size="10.5" fill="#2A5E4D">输出 Top-5 原帖</text>
      <rect x="630" y="168" width="116" height="44" rx="8" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1"/>
      <text x="688" y="186" text-anchor="middle" font-size="9.5" font-weight="700" fill="#D9485F">超时/故障优雅降级</text>
      <text x="688" y="202" text-anchor="middle" font-size="9.5" fill="#4E5A6E">自动回退 RRF 排序</text>
    </svg>`,
  },

  "mvcc-locks": {
    caption: "图解：PostgreSQL MVCC 多版本元组链（xmin/xmax）与 RC / RR 隔离级别快照差异",
    svg: `<svg viewBox="0 0 780 305" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="305" rx="16" fill="#FFFFFF"/>
      <!-- Heap Page Box -->
      <rect x="24" y="22" width="732" height="120" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="44" y="46" font-size="12" font-weight="700" fill="#1C2331">PostgreSQL 表页（Heap Page）：UPDATE 不原地覆盖，而是“旧行盖 xmax + 追加新元组”</text>

      <rect x="44" y="62" width="248" height="64" rx="11" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="60" y="84" font-size="12" font-weight="700" fill="#0F6A4E">Tuple v1 · status = "open"</text>
      <text x="60" y="106" font-size="11" font-family="monospace" fill="#2A5E4D">xmin = 100 (已提交) | xmax = 101</text>

      <path d="M 294 94 L 352 94" stroke="#2F66D0" stroke-width="2" fill="none" marker-end="url(#arr-blue)"/>
      <text x="323" y="84" text-anchor="middle" font-size="10" font-weight="600" fill="#2F66D0">Tx 101</text>
      <text x="323" y="110" text-anchor="middle" font-size="9.5" fill="#64748B">UPDATE</text>

      <rect x="358" y="62" width="256" height="64" rx="11" fill="#FDF5E7" stroke="#D97706" stroke-width="1.5"/>
      <text x="374" y="84" font-size="12" font-weight="700" fill="#A85D0E">Tuple v2 · status = "duplicate"</text>
      <text x="374" y="106" font-size="11" font-family="monospace" fill="#7C5422">xmin = 101 (写事务) | xmax = 0</text>

      <rect x="632" y="66" width="108" height="56" rx="10" fill="#FEF2F2" stroke="#FDA4AF" stroke-width="1.2"/>
      <text x="686" y="90" text-anchor="middle" font-size="11" font-weight="700" fill="#BE123C">VACUUM</text>
      <text x="686" y="108" text-anchor="middle" font-size="9.5" fill="#881337">异步清理死元组</text>

      <!-- Bottom Comparison: RC vs RR -->
      <rect x="24" y="164" width="354" height="118" rx="14" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.4"/>
      <text x="44" y="192" font-size="12.5" font-weight="700" fill="#1D4ED8">PG 默认：Read Committed (RC)</text>
      <text x="44" y="216" font-size="11.5" fill="#334155">• 每条 SELECT 重新拍一次最新快照</text>
      <text x="44" y="238" font-size="11.5" fill="#334155">• Tx 101 未提交时读 v1（防脏读）</text>
      <text x="44" y="260" font-size="11.5" fill="#1D4ED8" font-weight="600">• Tx 101 一旦 COMMIT，下一条立刻读到 v2</text>

      <rect x="402" y="164" width="354" height="118" rx="14" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.4"/>
      <text x="422" y="192" font-size="12.5" font-weight="700" fill="#0F6A4E">Repeatable Read (RR · MySQL 默认)</text>
      <text x="422" y="216" font-size="11.5" fill="#334155">• 整个事务锁死首次 SELECT 的快照</text>
      <text x="422" y="238" font-size="11.5" fill="#334155">• 即使 Tx 101 中途 COMMIT 提交了 v2</text>
      <text x="422" y="260" font-size="11.5" fill="#0F6A4E" font-weight="600">• Tx B 反复读依然稳定看到 v1（可重复读）</text>
    </svg>`,
  },

  "btree-index": {
    caption: "图解：3 层 B+Tree 磁盘页结构（非叶子只存键+指针，叶子双向链表）与回表 vs 覆盖索引",
    svg: `<svg viewBox="0 0 780 300" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="300" rx="16" fill="#FFFFFF"/>
      <!-- Root -->
      <rect x="285" y="20" width="210" height="44" rx="10" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.6"/>
      <text x="390" y="39" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1D4ED8">根节点（常驻内存 · 仅存键与页指针）</text>
      <text x="390" y="55" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#334155">[ 1000 | 5000 | 9000 ]</text>

      <!-- Lines Root -> Internal -->
      <path d="M 330 64 L 180 102" stroke="#4E5A6E" stroke-width="1.4" marker-end="url(#arr-ink)"/>
      <path d="M 450 64 L 600 102" stroke="#4E5A6E" stroke-width="1.4" marker-end="url(#arr-ink)"/>

      <!-- Internal nodes -->
      <rect x="75" y="106" width="210" height="40" rx="10" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.4"/>
      <text x="180" y="130" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">非叶子页：[ 100 | 500 | 999 ]</text>

      <rect x="495" y="106" width="210" height="40" rx="10" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.4"/>
      <text x="600" y="130" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">非叶子页：[ 5001 | 7200 | 8999 ]</text>

      <!-- Lines Internal -> Leaves -->
      <path d="M 130 146 L 100 184" stroke="#1E7E62" stroke-width="1.4" marker-end="url(#arr-green)"/>
      <path d="M 230 146 L 290 184" stroke="#1E7E62" stroke-width="1.4" marker-end="url(#arr-green)"/>
      <path d="M 550 146 L 490 184" stroke="#1E7E62" stroke-width="1.4" marker-end="url(#arr-green)"/>
      <path d="M 650 146 L 680 184" stroke="#1E7E62" stroke-width="1.4" marker-end="url(#arr-green)"/>

      <!-- Leaf Pages with Doubly Linked Arrows -->
      <rect x="26" y="188" width="154" height="46" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="103" y="208" text-anchor="middle" font-size="11" font-weight="700" fill="#0F6A4E">叶子页 #1 (有序)</text>
      <text x="103" y="224" text-anchor="middle" font-size="10" font-family="monospace" fill="#2A5E4D">101, 102, 105 ...</text>

      <path d="M 184 211 L 210 211" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)" marker-start="url(#arr-green)"/>

      <rect x="214" y="188" width="154" height="46" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="291" y="208" text-anchor="middle" font-size="11" font-weight="700" fill="#0F6A4E">叶子页 #2 (有序)</text>
      <text x="291" y="224" text-anchor="middle" font-size="10" font-family="monospace" fill="#2A5E4D">501, 508, 520 ...</text>

      <path d="M 372 211 L 408 211" stroke="#1E7E62" stroke-width="1.6" stroke-dasharray="3 3"/>

      <rect x="412" y="188" width="154" height="46" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="489" y="208" text-anchor="middle" font-size="11" font-weight="700" fill="#0F6A4E">叶子页 #3 (有序)</text>
      <text x="489" y="224" text-anchor="middle" font-size="10" font-family="monospace" fill="#2A5E4D">5010, 5044 ...</text>

      <path d="M 570 211 L 596 211" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)" marker-start="url(#arr-green)"/>

      <rect x="600" y="188" width="154" height="46" rx="10" fill="#FDF5E7" stroke="#D97706" stroke-width="1.5"/>
      <text x="677" y="208" text-anchor="middle" font-size="11" font-weight="700" fill="#A85D0E">叶子页 #4 (命中!)</text>
      <text x="677" y="224" text-anchor="middle" font-size="10" font-family="monospace" fill="#7C5422">10842 → 指向行数据</text>

      <!-- Bottom takeaway strip -->
      <rect x="26" y="250" width="728" height="36" rx="9" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.2"/>
      <text x="390" y="272" text-anchor="middle" font-size="11" fill="#334155">
        <tspan font-weight="700" fill="#1E7E62">覆盖索引：</tspan>所需列全在二级索引叶子内（零回表）  |  <tspan font-weight="700" fill="#D9485F">回表：</tspan>拿主键回同一张表聚簇索引/Heap 捞其余列
      </text>
    </svg>`,
  },

  "inverted-bm25": {
    caption: "图解：倒排索引（Term → Posting List）为何比 LIKE '%xxx%' 快 75 倍 + BM25 三要素",
    svg: `<svg viewBox="0 0 780 286" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="286" rx="16" fill="#FFFFFF"/>
      <!-- Left: Bad LIKE -->
      <rect x="24" y="22" width="332" height="240" rx="14" fill="#FEF2F2" stroke="#FECDD3" stroke-width="1.5"/>
      <text x="44" y="50" font-size="13" font-weight="700" fill="#BE123C">✕ 传统 LIKE '%ValidationError%'</text>
      <text x="44" y="72" font-size="11" fill="#881337">左侧带 % 通配符 → B+Tree 彻底失效 → 全表扫描</text>
      <rect x="44" y="92" width="292" height="36" rx="8" fill="#FFFFFF" stroke="#FDA4AF"/>
      <text x="60" y="114" font-size="11" fill="#334155">逐行读取第 1 条 Issue 正文扫描...</text>
      <rect x="44" y="138" width="292" height="36" rx="8" fill="#FFFFFF" stroke="#FDA4AF"/>
      <text x="60" y="160" font-size="11" fill="#334155">逐行读取第 2 ... 5,856 条正文扫描...</text>
      <rect x="44" y="192" width="292" height="50" rx="10" fill="#FFE4E6"/>
      <text x="190" y="214" text-anchor="middle" font-size="12" font-weight="700" fill="#BE123C">本地 5,856 行实测：149.5 ms</text>
      <text x="190" y="233" text-anchor="middle" font-size="10.5" fill="#9F1239">数据涨到 50 万行直接飙升至数秒卡死</text>

      <!-- Right: GIN Inverted Index -->
      <rect x="382" y="22" width="374" height="240" rx="14" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.5"/>
      <text x="402" y="50" font-size="13" font-weight="700" fill="#0F6A4E">✓ PostgreSQL GIN 倒排索引 + setweight</text>
      <text x="402" y="72" font-size="11" fill="#2A5E4D">提前建好「词元 → 文档 ID 列表」字典，查询直接取交集</text>

      <rect x="402" y="92" width="122" height="34" rx="8" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="463" y="113" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#1C2331">validation</text>
      <path d="M 526 109 L 558 109" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)"/>
      <rect x="562" y="92" width="174" height="34" rx="8" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="649" y="113" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#0F6A4E">[#108, #402, #10842]</text>

      <rect x="402" y="138" width="122" height="34" rx="8" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="463" y="159" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#1C2331">annotated</text>
      <path d="M 526 155 L 558 155" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)"/>
      <rect x="562" y="138" width="174" height="34" rx="8" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="649" y="159" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#0F6A4E">[#992, #10842, #11201]</text>

      <rect x="402" y="192" width="334" height="50" rx="10" fill="#D1FAE5"/>
      <text x="569" y="214" text-anchor="middle" font-size="12" font-weight="700" fill="#065F46">本地 5,856 行实测：1.98 ms（提速 75.6 倍！）</text>
      <text x="569" y="233" text-anchor="middle" font-size="10.5" fill="#047857">BM25 三直觉：TF 词频饱和 · IDF 稀缺度 · 文档长度归一化</text>
    </svg>`,
  },

  "vector-hnsw": {
    caption: "图解：Embedding 语义夹角空间 + Exact Scan（5.8k 100% 精确）vs HNSW 分层跳表演进",
    svg: `<svg viewBox="0 0 780 286" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="286" rx="16" fill="#FFFFFF"/>
      <!-- Left: Cosine Vector Space -->
      <rect x="24" y="22" width="334" height="242" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="44" y="48" font-size="12.5" font-weight="700" fill="#1C2331">① 高维语义夹角（余弦距离 &lt;=&gt;）</text>
      <!-- Axes -->
      <line x1="64" y1="224" x2="324" y2="224" stroke="#94A3B8" stroke-width="1.4" marker-end="url(#arr-ink)"/>
      <line x1="64" y1="224" x2="64" y2="74" stroke="#94A3B8" stroke-width="1.4" marker-end="url(#arr-ink)"/>
      <!-- Vectors -->
      <line x1="64" y1="224" x2="235" y2="108" stroke="#2F66D0" stroke-width="2.2" marker-end="url(#arr-blue)"/>
      <text x="242" y="102" font-size="10.5" font-weight="700" fill="#1D4ED8">Query："内存爆了"</text>
      <line x1="64" y1="224" x2="255" y2="132" stroke="#1E7E62" stroke-width="2.2" marker-end="url(#arr-green)"/>
      <text x="260" y="136" font-size="10.5" font-weight="700" fill="#0F6A4E">历史帖："OOM killed"</text>
      <text x="165" y="156" font-size="10" fill="#0F6A4E">夹角极小 → 距离近!</text>

      <line x1="64" y1="224" x2="112" y2="96" stroke="#94A3B8" stroke-width="1.6" stroke-dasharray="4 3"/>
      <text x="118" y="92" font-size="10" fill="#64748B">无关帖："文档错别字"</text>
      <text x="44" y="250" font-size="10.5" fill="#4E5A6E">pgvector &lt;=&gt; 范围 [0, 2]：越小越相似，必须 ASC</text>

      <!-- Right: HNSW Multi-Layer Graph -->
      <rect x="380" y="22" width="376" height="242" rx="14" fill="#F3F1FE" stroke="#C4B5FD" stroke-width="1.4"/>
      <text x="400" y="48" font-size="12.5" font-weight="700" fill="#5B45D6">② HNSW 分层导航图（高铁 → 地铁 → 步行）</text>

      <!-- Layer 2 -->
      <rect x="402" y="68" width="332" height="44" rx="9" fill="#FFFFFF" stroke="#DDD6FE"/>
      <text x="416" y="94" font-size="10.5" font-weight="700" fill="#6B5CE7">Layer 2 顶层</text>
      <circle cx="520" cy="90" r="6" fill="#2F66D0"/>
      <line x1="526" y1="90" x2="674" y2="90" stroke="#2F66D0" stroke-width="2" marker-end="url(#arr-blue)"/>
      <circle cx="684" cy="90" r="6" fill="#2F66D0"/>
      <text x="600" y="82" text-anchor="middle" font-size="9.5" fill="#4E5A6E">长距离大步跳</text>

      <!-- Layer 1 -->
      <rect x="402" y="124" width="332" height="44" rx="9" fill="#FFFFFF" stroke="#DDD6FE"/>
      <text x="416" y="150" font-size="10.5" font-weight="700" fill="#6B5CE7">Layer 1 中层</text>
      <circle cx="520" cy="146" r="5" fill="#94A3B8"/>
      <circle cx="585" cy="146" r="5" fill="#94A3B8"/>
      <circle cx="684" cy="146" r="6" fill="#2F66D0"/>
      <line x1="678" y1="146" x2="638" y2="146" stroke="#1E7E62" stroke-width="1.8" marker-end="url(#arr-green)"/>
      <circle cx="628" cy="146" r="6" fill="#1E7E62"/>

      <!-- Layer 0 -->
      <rect x="402" y="180" width="332" height="44" rx="9" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="416" y="206" font-size="10.5" font-weight="700" fill="#0F6A4E">Layer 0 底层</text>
      <circle cx="510" cy="202" r="4.5" fill="#CBD5E1"/>
      <circle cx="550" cy="202" r="4.5" fill="#CBD5E1"/>
      <circle cx="590" cy="202" r="4.5" fill="#CBD5E1"/>
      <circle cx="628" cy="202" r="6" fill="#1E7E62"/>
      <circle cx="658" cy="202" r="7" fill="#D97706"/>
      <text x="698" y="206" font-size="10" font-weight="700" fill="#A85D0E">精确命中!</text>

      <text x="400" y="250" font-size="10.5" fill="#4C417A">5.8k 规模 Exact Scan 更快且 100% 召回；10万+ 再上 HNSW</text>
    </svg>`,
  },

  "redis-arch": {
    caption: "图解：Redis 单线程极速架构（纯内存 + epoll）与缓存穿透 / 击穿 / 雪崩三道工程防线",
    svg: `<svg viewBox="0 0 780 296" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="296" rx="16" fill="#FFFFFF"/>
      <!-- Top Row: Why Fast -->
      <rect x="24" y="20" width="732" height="74" rx="13" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.4"/>
      <text x="44" y="45" font-size="12.5" font-weight="700" fill="#1D4ED8">Redis 单线程 10 万 QPS 三大基石</text>
      <rect x="44" y="55" width="214" height="28" rx="7" fill="#FFFFFF"/><text x="151" y="73" text-anchor="middle" font-size="11" fill="#1C2331">① 纯内存操作（纳秒级）</text>
      <rect x="278" y="55" width="228" height="28" rx="7" fill="#FFFFFF"/><text x="392" y="73" text-anchor="middle" font-size="11" fill="#1C2331">② epoll 非阻塞 IO 多路复用</text>
      <rect x="526" y="55" width="210" height="28" rx="7" fill="#FFFFFF"/><text x="631" y="73" text-anchor="middle" font-size="11" fill="#1C2331">③ 避免线程切换与锁竞争</text>

      <!-- Bottom Row: 3 Shields -->
      <rect x="24" y="114" width="232" height="160" rx="14" fill="#FEF2F2" stroke="#FDA4AF" stroke-width="1.4"/>
      <text x="42" y="142" font-size="13" font-weight="700" fill="#BE123C">① 缓存穿透</text>
      <text x="42" y="164" font-size="11" fill="#881337">查根本不存在的 ID，每次</text>
      <text x="42" y="180" font-size="11" fill="#881337">都直穿数据库</text>
      <rect x="42" y="196" width="196" height="62" rx="9" fill="#FFFFFF"/>
      <text x="54" y="218" font-size="11" font-weight="700" fill="#0F6A4E">防线：</text>
      <text x="54" y="236" font-size="10.5" fill="#334155">• 布隆过滤器前置拦截</text>
      <text x="54" y="252" font-size="10.5" fill="#334155">• 缓存短 TTL 空对象</text>

      <rect x="274" y="114" width="232" height="160" rx="14" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.4"/>
      <text x="292" y="142" font-size="13" font-weight="700" fill="#A85D0E">② 缓存击穿</text>
      <text x="292" y="164" font-size="11" fill="#7C5422">单个爆款热点 Key 过期，</text>
      <text x="292" y="180" font-size="11" fill="#7C5422">万级请求瞬间踩踏 DB</text>
      <rect x="292" y="196" width="196" height="62" rx="9" fill="#FFFFFF"/>
      <text x="304" y="218" font-size="11" font-weight="700" fill="#0F6A4E">防线：</text>
      <text x="304" y="236" font-size="10.5" fill="#334155">• 分布式互斥锁单飞重建</text>
      <text x="304" y="252" font-size="10.5" fill="#334155">• 逻辑过期异步后台刷新</text>

      <rect x="524" y="114" width="232" height="160" rx="14" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.4"/>
      <text x="542" y="142" font-size="13" font-weight="700" fill="#0F6A4E">③ 缓存雪崩</text>
      <text x="542" y="164" font-size="11" fill="#2A5E4D">大批 Key 同秒过期或宕机，</text>
      <text x="542" y="180" font-size="11" fill="#2A5E4D">全量流量涌向 DB</text>
      <rect x="542" y="196" width="196" height="62" rx="9" fill="#FFFFFF"/>
      <text x="554" y="218" font-size="11" font-weight="700" fill="#0F6A4E">防线：</text>
      <text x="554" y="236" font-size="10.5" fill="#334155">• TTL 加随机抖动打散</text>
      <text x="554" y="252" font-size="10.5" fill="#334155">• 熔断降级 + 哨兵高可用</text>
    </svg>`,
  },

  "async-arq-sse": {
    caption: "图解：长耗时 AI 分诊异步解耦架构（FastAPI 秒返 job_id → ARQ 显式状态机 → SSE 实时流）",
    svg: `<svg viewBox="0 0 780 280" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="280" rx="16" fill="#FFFFFF"/>
      <!-- Top Flow -->
      <rect x="24" y="34" width="136" height="74" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="92" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="#1C2331">前端工作台</text>
      <text x="92" y="84" text-anchor="middle" font-size="10.5" fill="#4E5A6E">粘贴 Issue URL</text>

      <path d="M 160 58 L 210 58" stroke="#2F66D0" stroke-width="1.7" marker-end="url(#arr-blue)"/>
      <path d="M 210 86 L 160 86" stroke="#1E7E62" stroke-width="1.7" marker-end="url(#arr-green)"/>
      <text x="185" y="50" text-anchor="middle" font-size="9.5" fill="#2F66D0">POST</text>
      <text x="185" y="102" text-anchor="middle" font-size="9.5" fill="#1E7E62">秒回 job_id</text>

      <rect x="214" y="34" width="156" height="74" rx="12" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.5"/>
      <text x="292" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">FastAPI 网关</text>
      <text x="292" y="82" text-anchor="middle" font-size="10.5" fill="#3B557D">指纹幂等去重 + SSE 流</text>

      <path d="M 370 71 L 420 71" stroke="#4E5A6E" stroke-width="1.7" marker-end="url(#arr-ink)"/>
      <rect x="424" y="34" width="132" height="74" rx="12" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.5"/>
      <text x="490" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="#A85D0E">Redis 队列</text>
      <text x="490" y="82" text-anchor="middle" font-size="10.5" fill="#7C5422">削峰解耦 + 锁</text>

      <path d="M 556 71 L 604 71" stroke="#1E7E62" stroke-width="1.7" marker-end="url(#arr-green)"/>
      <rect x="608" y="34" width="148" height="74" rx="12" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="682" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">ARQ Worker</text>
      <text x="682" y="82" text-anchor="middle" font-size="10.5" fill="#2A5E4D">独立进程 · 超时重试</text>

      <!-- State Machine Rail -->
      <rect x="24" y="142" width="732" height="114" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="44" y="168" font-size="12" font-weight="700" fill="#1C2331">显式任务状态机（严禁非法回退 · 每步实时经 SSE 推送并检测 request.is_disconnected()）</text>

      <rect x="44" y="186" width="106" height="44" rx="9" fill="#FFFFFF" stroke="#94A3B8"/><text x="97" y="212" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#334155">pending</text>
      <path d="M 150 208 L 178 208" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)"/>

      <rect x="182" y="186" width="114" height="44" rx="9" fill="#EEF4FE" stroke="#93C5FD"/><text x="239" y="212" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#1D4ED8">retrieving</text>
      <path d="M 296 208 L 324 208" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)"/>

      <rect x="328" y="186" width="128" height="44" rx="9" fill="#F3F1FE" stroke="#C4B5FD"/><text x="392" y="212" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#5B45D6">agent_running</text>
      <path d="M 456 208 L 484 208" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)"/>

      <rect x="488" y="186" width="108" height="44" rx="9" fill="#FDF5E7" stroke="#F5C06B"/><text x="542" y="212" text-anchor="middle" font-size="11" font-family="monospace" font-weight="700" fill="#A85D0E">verifying</text>
      <path d="M 596 208 L 624 208" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)"/>

      <rect x="628" y="178" width="112" height="60" rx="9" fill="#ECF7F3" stroke="#1E7E62"/>
      <text x="684" y="201" text-anchor="middle" font-size="10.5" font-family="monospace" font-weight="700" fill="#0F6A4E">completed</text>
      <text x="684" y="222" text-anchor="middle" font-size="9.5" font-family="monospace" fill="#A85D0E">/ needs_human</text>
    </svg>`,
  },

  "idempotency-lock": {
    caption: "图解：请求指纹幂等防重 + Redis 分布式锁（Lua 原子校验解锁）+ 指数退避重试",
    svg: `<svg viewBox="0 0 780 274" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="274" rx="16" fill="#FFFFFF"/>
      <rect x="24" y="26" width="150" height="86" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="99" y="58" text-anchor="middle" font-size="12" font-weight="700" fill="#1C2331">用户连点 5 次提交</text>
      <text x="99" y="79" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#4E5A6E">sha256(repo+id+mode)</text>
      <text x="99" y="98" text-anchor="middle" font-size="10" fill="#1E7E62">生成唯一请求指纹</text>

      <path d="M 174 69 L 218 69" stroke="#2F66D0" stroke-width="1.8" marker-end="url(#arr-blue)"/>

      <rect x="222" y="26" width="214" height="86" rx="12" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.5"/>
      <text x="329" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">Redis 原子抢锁</text>
      <text x="329" y="76" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#1C2331">SET key uuid NX EX 30</text>
      <text x="329" y="97" text-anchor="middle" font-size="10" fill="#3B557D">只有第 1 次成功，其余 4 次直接复用</text>

      <path d="M 436 69 L 480 69" stroke="#1E7E62" stroke-width="1.8" marker-end="url(#arr-green)"/>

      <rect x="484" y="26" width="272" height="86" rx="12" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.5"/>
      <text x="620" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">Lua 脚本原子校验解锁</text>
      <text x="620" y="76" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#2A5E4D">if GET(k) == uuid then DEL(k)</text>
      <text x="620" y="97" text-anchor="middle" font-size="10" fill="#0F6A4E">防止锁过期后误删其他 Worker 的新锁!</text>

      <!-- Bottom: Exponential Backoff + Jitter -->
      <rect x="24" y="142" width="732" height="106" rx="14" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.4"/>
      <text x="44" y="170" font-size="12.5" font-weight="700" fill="#A85D0E">失败重试铁律：只重试瞬时错误（429 / 5xx / Timeout），拒绝重试 400 / 404</text>
      <rect x="44" y="186" width="138" height="42" rx="9" fill="#FFFFFF" stroke="#F5C06B"/><text x="113" y="211" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">第1次：1s + rand</text>
      <path d="M 184 207 L 222 207" stroke="#A85D0E" stroke-width="1.6" marker-end="url(#arr-ink)"/>
      <rect x="226" y="186" width="138" height="42" rx="9" fill="#FFFFFF" stroke="#F5C06B"/><text x="295" y="211" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">第2次：2s + rand</text>
      <path d="M 366 207 L 404 207" stroke="#A85D0E" stroke-width="1.6" marker-end="url(#arr-ink)"/>
      <rect x="408" y="186" width="138" height="42" rx="9" fill="#FFFFFF" stroke="#F5C06B"/><text x="477" y="211" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">第3次：4s + rand</text>
      <path d="M 548 207 L 586 207" stroke="#D9485F" stroke-width="1.6" marker-end="url(#arr-rose)"/>
      <rect x="590" y="186" width="146" height="42" rx="9" fill="#FEF2F2" stroke="#FDA4AF"/><text x="663" y="211" text-anchor="middle" font-size="11" font-weight="700" fill="#BE123C">降级人工复核</text>
    </svg>`,
  },

  "agent-fsm-mcp": {
    caption: "图解：受控有限状态机 Agent（步数/耗时/Token 三重护栏）↔ FastMCP 只读工具 ↔ Trace 落库",
    svg: `<svg viewBox="0 0 780 300" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="300" rx="16" fill="#FFFFFF"/>
      <!-- Guardrail Box -->
      <rect x="24" y="22" width="230" height="174" rx="14" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.6"/>
      <text x="139" y="50" text-anchor="middle" font-size="13" font-weight="700" fill="#1D4ED8">受控有限状态机循环</text>
      <rect x="42" y="66" width="194" height="30" rx="8" fill="#FFFFFF"/><text x="139" y="85" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">① step &lt;= max_steps (4)</text>
      <rect x="42" y="106" width="194" height="30" rx="8" fill="#FFFFFF"/><text x="139" y="125" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">② elapsed &lt; 25s 超时熔断</text>
      <rect x="42" y="146" width="194" height="30" rx="8" fill="#FFFFFF"/><text x="139" y="165" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">③ tokens &lt; budget + 去重</text>

      <!-- Bidirectional arrows to LLM & MCP -->
      <path d="M 254 78 L 310 78" stroke="#2F66D0" stroke-width="1.7" marker-end="url(#arr-blue)"/>
      <path d="M 310 100 L 254 100" stroke="#6B5CE7" stroke-width="1.7" marker-end="url(#arr-ink)"/>

      <rect x="314" y="34" width="174" height="96" rx="14" fill="#F3F1FE" stroke="#C4B5FD" stroke-width="1.5"/>
      <text x="401" y="64" text-anchor="middle" font-size="12.5" font-weight="700" fill="#5B45D6">LLM 推理决策</text>
      <text x="401" y="86" text-anchor="middle" font-size="10.5" fill="#4C417A">temperature = 0</text>
      <text x="401" y="106" text-anchor="middle" font-size="10.5" fill="#4C417A">产出 tool_calls 或结论</text>

      <path d="M 488 82 L 542 82" stroke="#1E7E62" stroke-width="1.8" marker-end="url(#arr-green)"/>

      <rect x="546" y="22" width="210" height="174" rx="14" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.6"/>
      <text x="651" y="50" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0F6A4E">FastMCP 只读工具沙箱</text>
      <rect x="564" y="66" width="174" height="26" rx="7" fill="#FFFFFF"/><text x="651" y="83" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#0F6A4E">fetch_issue_detail()</text>
      <rect x="564" y="100" width="174" height="26" rx="7" fill="#FFFFFF"/><text x="651" y="117" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#0F6A4E">fetch_issue_comments()</text>
      <rect x="564" y="134" width="174" height="26" rx="7" fill="#FFFFFF"/><text x="651" y="151" text-anchor="middle" font-size="10.5" font-family="monospace" fill="#0F6A4E">search_issues_by_query()</text>
      <text x="651" y="182" text-anchor="middle" font-size="10" fill="#2A5E4D">零写权限 · 单步独立超时</text>

      <!-- Bottom Observability Bus -->
      <path d="M 139 196 L 139 224" stroke="#A85D0E" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-ink)"/>
      <path d="M 401 130 L 401 224" stroke="#A85D0E" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-ink)"/>
      <path d="M 651 196 L 651 224" stroke="#A85D0E" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-ink)"/>

      <rect x="24" y="228" width="732" height="50" rx="12" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.4"/>
      <text x="390" y="258" text-anchor="middle" font-size="12" font-weight="700" fill="#A85D0E">agent_traces 全链路轨迹表：持久化每步思考、工具入参/出参、耗时与 Token → 支撑前端展开 &amp; Bad Case 归因</text>
    </svg>`,
  },

  "citation-gate": {
    caption: "图解：反幻觉铁门 —— Pydantic Schema 校验 + 确定性引用证据池白名单 + 人工优雅降级",
    svg: `<svg viewBox="0 0 780 278" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="278" rx="16" fill="#FFFFFF"/>
      <rect x="22" y="88" width="134" height="92" rx="12" fill="#F3F1FE" stroke="#C4B5FD" stroke-width="1.5"/>
      <text x="89" y="122" text-anchor="middle" font-size="12" font-weight="700" fill="#5B45D6">LLM 输出 JSON</text>
      <text x="89" y="144" text-anchor="middle" font-size="10" font-family="monospace" fill="#4C417A">duplicate_of: #???</text>
      <text x="89" y="162" text-anchor="middle" font-size="10" fill="#64748B">存在格式/编号幻觉风险</text>

      <path d="M 156 134 L 194 134" stroke="#4E5A6E" stroke-width="1.7" marker-end="url(#arr-ink)"/>

      <rect x="198" y="76" width="156" height="116" rx="13" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.5"/>
      <text x="276" y="106" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">第 1 关：Pydantic v2</text>
      <text x="276" y="128" text-anchor="middle" font-size="10.5" fill="#334155">强校验字段类型、范围</text>
      <text x="276" y="146" text-anchor="middle" font-size="10.5" fill="#334155">与跨字段逻辑不变量</text>
      <text x="276" y="172" text-anchor="middle" font-size="10" font-weight="600" fill="#A85D0E">失败 → 带报错自纠 1 次</text>

      <path d="M 354 134 L 394 134" stroke="#2F66D0" stroke-width="1.7" marker-end="url(#arr-blue)"/>

      <rect x="398" y="76" width="174" height="116" rx="13" fill="#FDF5E7" stroke="#D97706" stroke-width="1.6"/>
      <text x="485" y="106" text-anchor="middle" font-size="12" font-weight="700" fill="#A85D0E">第 2 关：引用强校验门禁</text>
      <text x="485" y="128" text-anchor="middle" font-size="10.5" fill="#7C5422">核对编号 ∈ 本次候选证据池</text>
      <text x="485" y="148" text-anchor="middle" font-size="10.5" fill="#7C5422">核对版本 / 关闭态无冲突</text>
      <text x="485" y="172" text-anchor="middle" font-size="10" font-weight="700" fill="#BE123C">伪造编号 100% 当场拦截!</text>

      <!-- Pass vs Fallback -->
      <path d="M 572 110 C 594 110, 594 74, 616 74" stroke="#1E7E62" stroke-width="1.8" fill="none" marker-end="url(#arr-green)"/>
      <path d="M 572 160 C 594 160, 594 202, 616 202" stroke="#D9485F" stroke-width="1.8" fill="none" marker-end="url(#arr-rose)"/>

      <rect x="620" y="34" width="138" height="82" rx="12" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="689" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">✓ 校验通过</text>
      <text x="689" y="84" text-anchor="middle" font-size="10.5" fill="#2A5E4D">返回带可点击证据的</text>
      <text x="689" y="100" text-anchor="middle" font-size="10.5" fill="#2A5E4D">结构化分诊结论</text>

      <rect x="620" y="158" width="138" height="88" rx="12" fill="#FEF2F2" stroke="#FDA4AF" stroke-width="1.5"/>
      <text x="689" y="186" text-anchor="middle" font-size="11.5" font-weight="700" fill="#BE123C">⚠ 优雅降级人工</text>
      <text x="689" y="206" text-anchor="middle" font-size="10" font-family="monospace" fill="#9F1239">NEEDS_HUMAN</text>
      <text x="689" y="226" text-anchor="middle" font-size="10" fill="#4E5A6E">保留非 LLM 检索 Top-5</text>
    </svg>`,
  },

  "python-gil-asyncio": {
    caption: "图解：Python asyncio 单线程事件循环如何用 await 实现高并发，以及同步阻塞卡死全场的原理",
    svg: `<svg viewBox="0 0 780 284" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="284" rx="16" fill="#FFFFFF"/>
      <!-- Top: Good Async -->
      <rect x="24" y="20" width="732" height="114" rx="14" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.5"/>
      <text x="44" y="46" font-size="12.5" font-weight="700" fill="#0F6A4E">✓ 正确：await httpx / asyncpg（遇到 I/O 立刻让出主线程，epoll 并发等 5 个请求）</text>
      <rect x="44" y="62" width="120" height="24" rx="6" fill="#1E7E62"/><text x="104" y="78" text-anchor="middle" font-size="10.5" fill="#FFFFFF">Req 1: CPU</text>
      <rect x="168" y="62" width="380" height="24" rx="6" fill="#FFFFFF" stroke="#6EE7B7" stroke-dasharray="4 3"/><text x="358" y="78" text-anchor="middle" font-size="10.5" fill="#0F6A4E">await 等待数据库 / LLM 网络 I/O（零占 CPU）</text>
      <rect x="552" y="62" width="100" height="24" rx="6" fill="#1E7E62"/><text x="602" y="78" text-anchor="middle" font-size="10.5" fill="#FFFFFF">返回 200</text>

      <rect x="168" y="94" width="110" height="24" rx="6" fill="#2F66D0"/><text x="223" y="110" text-anchor="middle" font-size="10.5" fill="#FFFFFF">Req 2 无缝插队</text>
      <rect x="284" y="94" width="110" height="24" rx="6" fill="#2F66D0"/><text x="339" y="110" text-anchor="middle" font-size="10.5" fill="#FFFFFF">Req 3 无缝插队</text>
      <rect x="400" y="94" width="144" height="24" rx="6" fill="#2F66D0"/><text x="472" y="110" text-anchor="middle" font-size="10.5" fill="#FFFFFF">Req 4/5 并行推进</text>

      <!-- Bottom: Bad Blocking -->
      <rect x="24" y="152" width="732" height="112" rx="14" fill="#FEF2F2" stroke="#FDA4AF" stroke-width="1.5"/>
      <text x="44" y="178" font-size="12.5" font-weight="700" fill="#BE123C">✕ 灾难：在 async def 里写了同步 time.sleep(3) / requests.get()（冻死整个事件循环！）</text>
      <rect x="44" y="194" width="440" height="26" rx="6" fill="#D9485F"/><text x="264" y="211" text-anchor="middle" font-size="11" font-weight="700" fill="#FFFFFF">Req 1 霸占单线程原地干等 3 秒（绝不交出控制权！）</text>
      <rect x="490" y="194" width="246" height="26" rx="6" fill="#FFE4E6" stroke="#FDA4AF"/><text x="613" y="211" text-anchor="middle" font-size="10.5" fill="#9F1239">Req 2/3/4/health 全部排队假死超时!</text>
      <text x="44" y="246" font-size="11" fill="#881337">记忆口诀：IO 密集用 asyncio/多线程（IO 释放 GIL）；CPU 密集用多进程（uvicorn --workers N）绕开 GIL！</text>
    </svg>`,
  },

  "eval-temporal": {
    caption: "图解：时间防泄露评测（Temporal Split）与 V1 → V2 → V2.5 → V3 四版本消融阶梯",
    svg: `<svg viewBox="0 0 780 284" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="284" rx="16" fill="#FFFFFF"/>
      <!-- Top: Temporal Split Timeline -->
      <rect x="24" y="20" width="732" height="106" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="44" y="46" font-size="12.5" font-weight="700" fill="#1C2331">① 时间防泄露（Temporal Split）：严格禁止未来穿越与自召回</text>
      <rect x="44" y="64" width="336" height="42" rx="9" fill="#ECF7F3" stroke="#1E7E62"/>
      <text x="212" y="89" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0F6A4E">✓ 允许检索的历史库：created_at &lt; T</text>
      <rect x="392" y="60" width="124" height="50" rx="9" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.8"/>
      <text x="454" y="82" text-anchor="middle" font-size="11" font-weight="700" fill="#1D4ED8">待测样本 T</text>
      <text x="454" y="99" text-anchor="middle" font-size="9.5" fill="#3B557D">排除自身 id != T</text>
      <rect x="528" y="64" width="208" height="42" rx="9" fill="#FEF2F2" stroke="#FDA4AF"/>
      <text x="632" y="89" text-anchor="middle" font-size="11" font-weight="700" fill="#BE123C">✕ 未来 Issue：严格屏蔽</text>

      <!-- Bottom: 4-Version Ablation Ladder -->
      <text x="28" y="156" font-size="12.5" font-weight="700" fill="#1C2331">② 四版本消融对照阶梯（每层用 Recall@5 / MRR / 误判率 / P95 / Token 成本说话）</text>
      <rect x="24" y="172" width="166" height="90" rx="12" fill="#F8FAFC" stroke="#CBD5E1"/>
      <text x="107" y="198" text-anchor="middle" font-size="12" font-weight="700" fill="#334155">V1 · 纯单路检索</text>
      <text x="107" y="220" text-anchor="middle" font-size="10.5" fill="#64748B">最简基线</text>
      <text x="107" y="242" text-anchor="middle" font-size="10" fill="#94A3B8">0 LLM · 易漏召回</text>

      <path d="M 192 217 L 210 217" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)"/>

      <rect x="214" y="172" width="166" height="90" rx="12" fill="#EEF4FE" stroke="#93C5FD"/>
      <text x="297" y="198" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">V2 · 混合+RRF+规则</text>
      <text x="297" y="220" text-anchor="middle" font-size="10.5" fill="#3B557D">非 LLM 强基线</text>
      <text x="297" y="242" text-anchor="middle" font-size="10" fill="#2F66D0">0 Token · 高召回底盘</text>

      <path d="M 382 217 L 400 217" stroke="#2F66D0" stroke-width="1.6" marker-end="url(#arr-blue)"/>

      <rect x="404" y="172" width="166" height="90" rx="12" fill="#FDF5E7" stroke="#F5C06B"/>
      <text x="487" y="198" text-anchor="middle" font-size="12" font-weight="700" fill="#A85D0E">V2.5 · +BGE精排</text>
      <text x="487" y="220" text-anchor="middle" font-size="10.5" fill="#7C5422">Cross-Encoder 提 MRR</text>
      <text x="487" y="242" text-anchor="middle" font-size="10" fill="#A85D0E">压制困难负样本</text>

      <path d="M 572 217 L 590 217" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)"/>

      <rect x="594" y="172" width="162" height="90" rx="12" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.6"/>
      <text x="675" y="198" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">V3 · +受控 Agent</text>
      <text x="675" y="220" text-anchor="middle" font-size="10.5" fill="#2A5E4D">补查评论 + 引用强校验</text>
      <text x="675" y="242" text-anchor="middle" font-size="10" font-weight="700" fill="#0F6A4E">最低误判 + 优雅降级</text>
    </svg>`,
  },

  "network-tcp-sse": {
    caption: "图解：TCP 可靠握手 / TIME_WAIT 与 AI 流式输出协议选型（SSE vs WebSocket）",
    svg: `<svg viewBox="0 0 780 280" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="280" rx="16" fill="#FFFFFF"/>
      <!-- Left: TCP Handshake -->
      <rect x="24" y="22" width="334" height="236" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.4"/>
      <text x="44" y="48" font-size="12.5" font-weight="700" fill="#1C2331">TCP 三次握手 &amp; 四次挥手核心</text>
      <line x1="88" y1="74" x2="88" y2="238" stroke="#2F66D0" stroke-width="2"/>
      <line x1="292" y1="74" x2="292" y2="238" stroke="#1E7E62" stroke-width="2"/>
      <text x="88" y="68" text-anchor="middle" font-size="11" font-weight="700" fill="#1D4ED8">Client</text>
      <text x="292" y="68" text-anchor="middle" font-size="11" font-weight="700" fill="#0F6A4E">Server</text>

      <path d="M 92 94 L 286 114" stroke="#2F66D0" stroke-width="1.6" marker-end="url(#arr-blue)"/>
      <text x="190" y="96" text-anchor="middle" font-size="10" font-family="monospace" fill="#1D4ED8">1. SYN (seq=x)</text>
      <path d="M 286 132 L 92 152" stroke="#1E7E62" stroke-width="1.6" marker-end="url(#arr-green)"/>
      <text x="190" y="135" text-anchor="middle" font-size="10" font-family="monospace" fill="#0F6A4E">2. SYN+ACK (ack=x+1)</text>
      <path d="M 92 170 L 286 190" stroke="#2F66D0" stroke-width="1.6" marker-end="url(#arr-blue)"/>
      <text x="190" y="172" text-anchor="middle" font-size="10" font-family="monospace" fill="#1D4ED8">3. ACK (防失效旧连接!)</text>

      <rect x="44" y="206" width="294" height="36" rx="8" fill="#FDF5E7" stroke="#F5C06B"/>
      <text x="191" y="228" text-anchor="middle" font-size="10.5" fill="#A85D0E">挥手 TIME_WAIT 等 2MSL：保末次 ACK + 消散旧包</text>

      <!-- Right: SSE vs WebSocket -->
      <rect x="380" y="22" width="376" height="236" rx="14" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.4"/>
      <text x="400" y="48" font-size="12.5" font-weight="700" fill="#0F6A4E">AI 流式输出首选：SSE（Server-Sent Events）</text>

      <rect x="400" y="66" width="336" height="78" rx="11" fill="#FFFFFF" stroke="#6EE7B7"/>
      <text x="416" y="88" font-size="11.5" font-weight="700" fill="#0F6A4E">✓ SSE：标准 HTTP 单向增量流</text>
      <text x="416" y="108" font-size="10.5" fill="#334155">Server ── data: {"step":"retrieving"} ──▶ Browser</text>
      <text x="416" y="128" font-size="10" fill="#64748B">原生断线重连 · 穿透代理无障碍 · 极简无状态负担</text>

      <rect x="400" y="158" width="336" height="82" rx="11" fill="#EEF4FE" stroke="#93C5FD"/>
      <text x="416" y="180" font-size="11.5" font-weight="700" fill="#1D4ED8">对比 WebSocket / 轮询</text>
      <text x="416" y="201" font-size="10.5" fill="#334155">• WebSocket：双向全双工（适合 IM/协同，流式吐字过重）</text>
      <text x="416" y="222" font-size="10.5" fill="#334155">• 短轮询：高频无效空请求，延迟高且浪费带宽</text>
    </svg>`,
  },

  "algo-lru": {
    caption: "图解：LC 146 LRU 缓存核心结构 —— 哈希表 O(1) 定位 + 双向链表 O(1) 提头与尾淘汰",
    svg: `<svg viewBox="0 0 780 264" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="264" rx="16" fill="#FFFFFF"/>
      <!-- HashMap Top -->
      <rect x="24" y="22" width="732" height="68" rx="13" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.4"/>
      <text x="44" y="46" font-size="12" font-weight="700" fill="#1D4ED8">哈希表 dict[key] → Node*（O(1) 精准直达任意链表节点）</text>
      <rect x="190" y="54" width="112" height="26" rx="6" fill="#FFFFFF"/><text x="246" y="71" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">"k1" → ptr1</text>
      <rect x="342" y="54" width="112" height="26" rx="6" fill="#FFFFFF"/><text x="398" y="71" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">"k2" → ptr2</text>
      <rect x="494" y="54" width="112" height="26" rx="6" fill="#FFFFFF"/><text x="550" y="71" text-anchor="middle" font-size="11" font-family="monospace" fill="#1C2331">"k3" → ptr3</text>

      <!-- Pointers Down -->
      <path d="M 246 80 L 246 132" stroke="#2F66D0" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-blue)"/>
      <path d="M 398 80 L 398 132" stroke="#2F66D0" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-blue)"/>
      <path d="M 550 80 L 550 132" stroke="#2F66D0" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr-blue)"/>

      <!-- Doubly Linked List -->
      <rect x="30" y="138" width="110" height="58" rx="11" fill="#F8FAFC" stroke="#94A3B8" stroke-dasharray="4 3"/>
      <text x="85" y="164" text-anchor="middle" font-size="11.5" font-weight="700" fill="#4E5A6E">HEAD 哨兵</text>
      <text x="85" y="182" text-anchor="middle" font-size="9.5" fill="#64748B">最新活跃侧</text>

      <path d="M 144 167 L 184 167" stroke="#1E7E62" stroke-width="1.8" marker-end="url(#arr-green)" marker-start="url(#arr-green)"/>

      <rect x="188" y="138" width="116" height="58" rx="11" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.7"/>
      <text x="246" y="162" text-anchor="middle" font-size="11.5" font-family="monospace" font-weight="700" fill="#0F6A4E">k1 : 100</text>
      <text x="246" y="182" text-anchor="middle" font-size="9.5" fill="#2A5E4D">刚被访问(MRU)</text>

      <path d="M 308 167 L 336 167" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)" marker-start="url(#arr-ink)"/>

      <rect x="340" y="138" width="116" height="58" rx="11" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="398" y="162" text-anchor="middle" font-size="11.5" font-family="monospace" font-weight="700" fill="#1C2331">k2 : 200</text>
      <text x="398" y="182" text-anchor="middle" font-size="9.5" fill="#64748B">prev ⇄ next</text>

      <path d="M 460 167 L 488 167" stroke="#4E5A6E" stroke-width="1.6" marker-end="url(#arr-ink)" marker-start="url(#arr-ink)"/>

      <rect x="492" y="138" width="116" height="58" rx="11" fill="#FEF2F2" stroke="#FDA4AF" stroke-width="1.6"/>
      <text x="550" y="162" text-anchor="middle" font-size="11.5" font-family="monospace" font-weight="700" fill="#BE123C">k3 : 300</text>
      <text x="550" y="182" text-anchor="middle" font-size="9.5" fill="#9F1239">满容优先淘汰!</text>

      <path d="M 612 167 L 640 167" stroke="#D9485F" stroke-width="1.6" marker-end="url(#arr-rose)" marker-start="url(#arr-rose)"/>

      <rect x="644" y="138" width="106" height="58" rx="11" fill="#F8FAFC" stroke="#94A3B8" stroke-dasharray="4 3"/>
      <text x="697" y="164" text-anchor="middle" font-size="11.5" font-weight="700" fill="#4E5A6E">TAIL 哨兵</text>
      <text x="697" y="182" text-anchor="middle" font-size="9.5" fill="#64748B">最久未用侧</text>

      <rect x="24" y="212" width="732" height="36" rx="9" fill="#FDF5E7" stroke="#F5C06B"/>
      <text x="390" y="234" text-anchor="middle" font-size="11" font-weight="600" fill="#A85D0E">必考追问：Node 里为何既存 val 又存 key？→ 淘汰 tail.prev 时必须拿 node.key 去同步 del cache[node.key]！</text>
    </svg>`,
  },

  "algo-window": {
    caption: "图解：滑动窗口 / 双指针 / 单调栈的核心不变量直觉",
    svg: `<svg viewBox="0 0 780 248" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="248" rx="16" fill="#FFFFFF"/>
      <text x="32" y="42" font-size="13" font-weight="700" fill="#1C2331">滑动窗口 &amp; 双指针不变量：每个元素最多进窗口 1 次、出窗口 1 次 → 严格 O(N)</text>

      <!-- Array cells -->
      <g font-family="monospace" font-size="15" font-weight="700" text-anchor="middle">
        <rect x="52" y="72" width="78" height="56" rx="10" fill="#F8FAFC" stroke="#CBD5E1"/><text x="91" y="106" fill="#94A3B8">a</text>
        <rect x="142" y="72" width="78" height="56" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="2"/><text x="181" y="106" fill="#0F6A4E">b</text>
        <rect x="232" y="72" width="78" height="56" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="2"/><text x="271" y="106" fill="#0F6A4E">c</text>
        <rect x="322" y="72" width="78" height="56" rx="10" fill="#ECF7F3" stroke="#1E7E62" stroke-width="2"/><text x="361" y="106" fill="#0F6A4E">a</text>
        <rect x="412" y="72" width="78" height="56" rx="10" fill="#FDF5E7" stroke="#D97706" stroke-width="2"/><text x="451" y="106" fill="#A85D0E">b</text>
        <rect x="502" y="72" width="78" height="56" rx="10" fill="#F8FAFC" stroke="#CBD5E1"/><text x="541" y="106" fill="#64748B">d</text>
        <rect x="592" y="72" width="78" height="56" rx="10" fill="#F8FAFC" stroke="#CBD5E1"/><text x="631" y="106" fill="#64748B">e</text>
      </g>

      <!-- Window highlight frame -->
      <rect x="134" y="64" width="274" height="72" rx="14" fill="none" stroke="#2F66D0" stroke-width="2" stroke-dasharray="5 4"/>
      <text x="181" y="160" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1D4ED8">↑ left（只进不退）</text>
      <text x="451" y="160" text-anchor="middle" font-size="11.5" font-weight="700" fill="#A85D0E">↑ right（探测冲突）</text>

      <rect x="32" y="182" width="716" height="46" rx="10" fill="#EEF4FE" stroke="#93C5FD"/>
      <text x="390" y="209" text-anchor="middle" font-size="11.5" fill="#1E3A8A">三步口诀：① 右指针进窗更新状态  →  ② 若破坏合法条件则循环收缩 left  →  ③ 更新最优答案</text>
    </svg>`,
  },

  "algo-tree-dp": {
    caption: "图解：树形递归 / 回溯决策树 与 动态规划五部曲状态转移网格",
    svg: `<svg viewBox="0 0 780 264" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="264" rx="16" fill="#FFFFFF"/>
      <!-- Left: Backtracking / Tree -->
      <rect x="24" y="22" width="346" height="220" rx="14" fill="#F8FAFC" stroke="#CBD5E1"/>
      <text x="44" y="48" font-size="12.5" font-weight="700" fill="#1C2331">① 二叉树 DFS &amp; 回溯决策树</text>
      <circle cx="196" cy="84" r="18" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.6"/><text x="196" y="88" text-anchor="middle" font-size="11" font-weight="700" fill="#1D4ED8">Root</text>
      <line x1="182" y1="98" x2="122" y2="136" stroke="#4E5A6E" stroke-width="1.5"/>
      <line x1="210" y1="98" x2="270" y2="136" stroke="#4E5A6E" stroke-width="1.5"/>
      <circle cx="114" cy="148" r="17" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/><text x="114" y="152" text-anchor="middle" font-size="10.5" fill="#0F6A4E">选 A</text>
      <circle cx="278" cy="148" r="17" fill="#FDF5E7" stroke="#D97706" stroke-width="1.5"/><text x="278" y="152" text-anchor="middle" font-size="10.5" fill="#A85D0E">选 B</text>
      <text x="196" y="200" text-anchor="middle" font-size="11" fill="#334155">做选择 → 递归深入 → 撤销选择(pop)</text>
      <text x="196" y="222" text-anchor="middle" font-size="10.5" fill="#64748B">树题核心：明确子问题向上返回什么值</text>

      <!-- Right: DP Grid -->
      <rect x="392" y="22" width="364" height="220" rx="14" fill="#ECF7F3" stroke="#6EE7B7"/>
      <text x="412" y="48" font-size="12.5" font-weight="700" fill="#0F6A4E">② 动态规划状态转移表 dp[i][j]</text>
      <g font-family="monospace" font-size="11" text-anchor="middle">
        <rect x="430" y="70" width="64" height="38" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/><text x="462" y="93" fill="#334155">dp[0][0]</text>
        <rect x="502" y="70" width="64" height="38" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/><text x="534" y="93" fill="#334155">dp[0][1]</text>
        <rect x="574" y="70" width="64" height="38" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/><text x="606" y="93" fill="#334155">dp[0][2]</text>
        <rect x="430" y="116" width="64" height="38" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/><text x="462" y="139" fill="#334155">dp[1][0]</text>
        <rect x="502" y="116" width="64" height="38" rx="6" fill="#EEF4FE" stroke="#2F66D0" stroke-width="1.6"/><text x="534" y="139" font-weight="700" fill="#1D4ED8">dp[1][1]</text>
        <rect x="574" y="116" width="64" height="38" rx="6" fill="#FDF5E7" stroke="#D97706" stroke-width="1.8"/><text x="606" y="139" font-weight="700" fill="#A85D0E">dp[1][2]</text>
      </g>
      <path d="M 568 135 L 574 135" stroke="#D97706" stroke-width="2"/>
      <path d="M 606 108 L 606 115" stroke="#D97706" stroke-width="2"/>
      <text x="574" y="188" text-anchor="middle" font-size="11" fill="#065F46">由已算好的左边 / 上边 / 左上子问题推演当前格</text>
      <text x="574" y="212" text-anchor="middle" font-size="10.5" fill="#2A5E4D">五部曲：定义 → 方程 → 初始化 → 遍历序 → 验算</text>
    </svg>`,
  },

  "deploy-testing": {
    caption: "图解：IssueLens 生产级容器编排（Caddy 自动 HTTPS + 防刷限流 + 离线 pytest 测试闭环）",
    svg: `<svg viewBox="0 0 780 264" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="264" rx="16" fill="#FFFFFF"/>
      <rect x="24" y="34" width="128" height="84" rx="12" fill="#ECF7F3" stroke="#1E7E62" stroke-width="1.5"/>
      <text x="88" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="#0F6A4E">Caddy 网关</text>
      <text x="88" y="84" text-anchor="middle" font-size="10.5" fill="#2A5E4D">自动 HTTPS 证书</text>
      <text x="88" y="102" text-anchor="middle" font-size="10" fill="#2A5E4D">80 / 443 反向代理</text>

      <path d="M 152 76 L 194 76" stroke="#1E7E62" stroke-width="1.7" marker-end="url(#arr-green)"/>

      <rect x="198" y="26" width="180" height="100" rx="12" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.5"/>
      <text x="288" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">FastAPI + 前端容器</text>
      <text x="288" y="76" text-anchor="middle" font-size="10.5" fill="#3B557D">单 IP 限流 + 每日预算帽</text>
      <text x="288" y="96" text-anchor="middle" font-size="10.5" fill="#3B557D">/health 探活 + trace_id 日志</text>
      <text x="288" y="114" text-anchor="middle" font-size="10" fill="#1D4ED8">预置 3 个一键演示案例</text>

      <path d="M 378 76 L 420 76" stroke="#2F66D0" stroke-width="1.7" marker-end="url(#arr-blue)"/>

      <rect x="424" y="26" width="150" height="100" rx="12" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.5"/>
      <text x="499" y="58" text-anchor="middle" font-size="12" font-weight="700" fill="#A85D0E">ARQ Worker</text>
      <text x="499" y="80" text-anchor="middle" font-size="10.5" fill="#7C5422">异步检索 + Agent</text>
      <text x="499" y="100" text-anchor="middle" font-size="10" fill="#7C5422">共享 trace_id 透传</text>

      <path d="M 574 76 L 614 76" stroke="#4E5A6E" stroke-width="1.7" marker-end="url(#arr-ink)"/>

      <rect x="618" y="26" width="138" height="100" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="687" y="56" text-anchor="middle" font-size="12" font-weight="700" fill="#1C2331">PG16 + Redis</text>
      <text x="687" y="78" text-anchor="middle" font-size="10.5" fill="#4E5A6E">pgvector + FTS</text>
      <text x="687" y="98" text-anchor="middle" font-size="10" fill="#1E7E62">Docker Volumes 持久</text>

      <!-- Bottom QA & Linux -->
      <rect x="24" y="154" width="732" height="86" rx="14" fill="#F8FAFC" stroke="#CBD5E1"/>
      <text x="44" y="182" font-size="12" font-weight="700" fill="#1C2331">工程化双翼：离线 pytest-asyncio 测试（Mock LLM 零花钱） + Linux 线上排障</text>
      <text x="44" y="206" font-size="11" fill="#4E5A6E">• 4 大必测用例：规则提取 / 指纹幂等 / 伪造 Issue ID 拦截 / LLM 超时降级 NEEDS_HUMAN</text>
      <text x="44" y="226" font-size="11" font-family="monospace" fill="#1D4ED8">• 排障命令：docker compose logs -f | docker stats | free -h | ss -tulpn | EXPLAIN ANALYZE</text>
    </svg>`,
  },

  "python-engineering": {
    caption: "图解：现代 Python 后端四层解耦架构（api / service / db / core）与 uv 环境隔离",
    svg: `<svg viewBox="0 0 780 250" xmlns="http://www.w3.org/2000/svg" class="editorial-svg">${DEFS}
      <rect x="0" y="0" width="780" height="250" rx="16" fill="#FFFFFF"/>
      <rect x="24" y="34" width="160" height="126" rx="13" fill="#EEF4FE" stroke="#93C5FD" stroke-width="1.5"/>
      <text x="104" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#1D4ED8">api/ 路由层</text>
      <text x="104" y="90" text-anchor="middle" font-size="10.5" fill="#3B557D">APIRouter 接请求</text>
      <text x="104" y="110" text-anchor="middle" font-size="10.5" fill="#3B557D">Pydantic 入参校验</text>
      <text x="104" y="130" text-anchor="middle" font-size="10.5" fill="#3B557D">绝不直接写 SQL</text>

      <path d="M 184 97 L 216 97" stroke="#2F66D0" stroke-width="1.7" marker-end="url(#arr-blue)"/>

      <rect x="220" y="34" width="168" height="126" rx="13" fill="#ECF7F3" stroke="#6EE7B7" stroke-width="1.5"/>
      <text x="304" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#0F6A4E">service/ 业务层</text>
      <text x="304" y="90" text-anchor="middle" font-size="10.5" fill="#2A5E4D">混合检索编排</text>
      <text x="304" y="110" text-anchor="middle" font-size="10.5" fill="#2A5E4D">规则提取 + Agent</text>
      <text x="304" y="130" text-anchor="middle" font-size="10.5" fill="#2A5E4D">API/Worker/Eval 复用</text>

      <path d="M 388 97 L 420 97" stroke="#1E7E62" stroke-width="1.7" marker-end="url(#arr-green)"/>

      <rect x="424" y="34" width="164" height="126" rx="13" fill="#FDF5E7" stroke="#F5C06B" stroke-width="1.5"/>
      <text x="506" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#A85D0E">db/ 数据层</text>
      <text x="506" y="90" text-anchor="middle" font-size="10.5" fill="#7C5422">SQLAlchemy 2.0 异步</text>
      <text x="506" y="110" text-anchor="middle" font-size="10.5" fill="#7C5422">Alembic 版本迁移</text>
      <text x="506" y="130" text-anchor="middle" font-size="10.5" fill="#7C5422">yield 自动关连接</text>

      <rect x="608" y="34" width="148" height="126" rx="13" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
      <text x="682" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#1C2331">core/ 配置层</text>
      <text x="682" y="90" text-anchor="middle" font-size="10.5" fill="#4E5A6E">pydantic-settings</text>
      <text x="682" y="110" text-anchor="middle" font-size="10.5" fill="#4E5A6E">读取 .env 密钥</text>
      <text x="682" y="130" text-anchor="middle" font-size="10.5" fill="#BE123C">密钥绝不入 Git!</text>

      <rect x="24" y="182" width="732" height="44" rx="10" fill="#F8FAFC" stroke="#E2E8F0"/>
      <text x="390" y="209" text-anchor="middle" font-size="11.5" fill="#334155">
        <tspan font-weight="700" fill="#0F6A4E">uv.lock</tspan> 锁死整棵依赖树版本与哈希 · 新机器 <tspan font-family="monospace" fill="#1D4ED8">uv sync</tspan> 秒级无损复现
      </text>
    </svg>`,
  },
};

export function renderConceptDiagram(diagramId) {
  const item = DIAGRAMS[diagramId] || DIAGRAMS["agent-fsm-mcp"];
  return `
    <figure class="diagram-figure">
      <div class="diagram-canvas">${item.svg}</div>
      <figcaption>${item.caption}</figcaption>
    </figure>
  `;
}
