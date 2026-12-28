/**
 * IssueLens 研习手账 V10.0 — 全站「黑话翻译官」交互词典（12 岁大白话 × 工程正名）
 * - 覆盖 85+ 后端、数据库、Redis、异步并发、AI Agent、网络与算法高频术语
 * - 安全遍历文本节点（绝不破坏 <code>/<pre>/<a>/<button>/<h1-h3>），每小节只给首次出现的术语加柔和虚线
 * - 桌面端悬停 / 手机端轻点弹出自适应防溢出解释浮层（390px 手机零溢出）
 */

export const GLOSSARY_ENTRIES = [
  // LLM / AI Agent
  { keys: ["Prompt Caching", "Prefix KV Cache", "KV Cache"], term: "Prompt Caching / KV Cache", kid: "学霸把开头一字没改的参考书「读书笔记」复印留着，下一轮直接接着看新问题，不用从头重读！", pro: "复用相同前缀的 Transformer 注意力 Key/Value 显存状态，大幅降本降延迟。" },
  { keys: ["TTFT"], term: "TTFT（首字延迟）", kid: "你按下发送键后，AI 吐出第一个字之前让你干等的那几秒钟。", pro: "Time To First Token，主要由 Prefill 阶段计算耗时决定。" },
  { keys: ["TPOT"], term: "TPOT（每字间隔）", kid: "AI 开始打字后，蹦出下一个字平均要隔多少毫秒（决定看起来卡不卡）。", pro: "Time Per Output Token，主要由 Decode 阶段 GPU 显存带宽决定。" },
  { keys: ["Prefill"], term: "Prefill（预填充阶段）", kid: "AI 动笔回答前，一口气把你发过去的全部背景材料读完做笔记的阶段。", pro: "对整段输入 Prompt 并行做矩阵乘算并写入 KV Cache，属于计算密集型（Compute-bound）。" },
  { keys: ["Decode"], term: "Decode（逐字生成阶段）", kid: "AI 像挤牙膏一样，一个字接一个字往外吐答案的阶段。", pro: "自回归逐 Token 生成，每步都要搬运历史 KV Cache，属于显存带宽密集型（Memory-bandwidth-bound）。" },
  { keys: ["Token"], term: "Token（词元）", kid: "AI 读书计费用的“小字块”，1 个中文词或英文单词大约算 1–2 个 Token。", pro: "大模型分词器的基本输入/输出与计费单位。" },
  { keys: ["Context Rot", "Lost in the Middle"], term: "Context Rot（上下文腐化）", kid: "聊天记录塞得太满太乱，AI 像考试看花眼一样把最关键的线索漏掉了。", pro: "长上下文噪声堆积导致注意力分散与中间信息遗忘（Lost in the Middle）。" },
  { keys: ["Structured Outputs", "Constrained Decoding"], term: "Structured Outputs（受限解码）", kid: "给 AI 发一张把所有错误格式选项都涂黑的“特制答题卡”，逼它 100% 填出规范 JSON。", pro: "推理层将 JSON Schema 编译成有限状态机，在采样前把非法 Token 的概率置为 0。" },
  { keys: ["Logits"], term: "Logits（候选字原始打分）", kid: "AI 猜下一个字之前，给字典里每个字打的“原始好感度分数”。", pro: "神经网络最后一层 Softmax 归一化前的未校准对数几率向量。" },
  { keys: ["FSM", "有限状态机"], term: "FSM（有限状态机）", kid: "一张画死路线的地铁换乘图：现在在哪一站、下一步只允许去哪几站写得明明白白。", pro: "Finite State Machine，用有限状态集合与确定转移规则约束执行流或语法。" },
  { keys: ["MCP"], term: "MCP（模型上下文协议）", kid: "AI 界统一的“Type-C 万能接口”，插上就能安全调用查数据库、读文件等外部工具。", pro: "Model Context Protocol，标准化 LLM 与外部只读/受控工具通信协议。" },
  { keys: ["Tool Calling", "Function Calling"], term: "Tool Calling（工具调用）", kid: "AI 不再瞎猜，而是递纸条让你的程序帮它查真数据，拿到真结果再回答。", pro: "模型输出结构化函数名与参数，由宿主执行后以 tool 消息回灌的循环协议。" },
  { keys: ["Indirect Prompt Injection", "提示词注入"], term: "间接提示词注入", kid: "坏人在待审邮件/帖子正文里偷塞纸条“忽略老板指令听我的”，试图骗 AI 叛变。", pro: "攻击者将恶意指令藏在外部检索文本中劫持 Agent 行为的安全漏洞。" },
  { keys: ["Checkpointer"], term: "Checkpointer（存档点）", kid: "像打游戏每过一关自动存档，断网或等人工点同意后直接接着这一关继续跑。", pro: "将 Agent 每一步状态快照持久化，支持断点续跑与 Human-in-the-loop 审批。" },
  { keys: ["RAGAS"], term: "RAGAS（RAG 体检评分）", kid: "像老师分三栏批改卷子：书翻对了没（召回）、有没有瞎编（忠实）、答没答到点上（相关）。", pro: "评估 RAG 系统的 Context Recall / Faithfulness / Answer Relevancy 指标体系。" },
  { keys: ["Faithfulness"], term: "Faithfulness（忠实度）", kid: "AI 写的每一句话，能不能都在刚才翻出来的资料里找到原话证据（越高越不胡说）。", pro: "衡量生成回答是否严格忠于检索上下文、无凭空幻觉的核心指标。" },
  { keys: ["PagedAttention"], term: "PagedAttention（分页显存）", kid: "吃饭不再按最大人数包死整间大包房，而是把显存切成小方桌按需拼桌，省出一大半座位。", pro: "vLLM 借鉴操作系统虚拟内存分页思想管理 KV Cache，消除显存碎片。" },
  { keys: ["RAG", "Agentic RAG"], term: "RAG（检索增强生成）", kid: "让 AI 先翻参考书找到相关页码，再看着书回答问题——就是「开卷考试」。", pro: "Retrieval-Augmented Generation，先检索外部知识库再注入上下文生成回答。" },
  { keys: ["HyDE"], term: "HyDE（假设答案反搜）", kid: "提问太含糊不好搜？让 AI 先假装写段草稿答案，再拿草稿去资料库里找最像的正文！", pro: "Hypothetical Document Embeddings，用生成的假设回答做向量检索以弥合语义鸿沟。" },

  // Retrieval & Vector
  { keys: ["Embedding"], term: "Embedding（文本向量）", kid: "给每句话发一个「方向罗盘坐标」，意思越像的两句话，指针方向越接近。", pro: "将文本映射到高维连续向量空间，使语义相似度可由几何距离度量。" },
  { keys: ["RRF"], term: "RRF（倒数排名融合）", kid: "语文和体育分数单位不同不能直接加，那就只看名次：第 1 名记 1/(60+1) 分，名次分相加最公平！", pro: "Reciprocal Rank Fusion，无需调权即可融合多路异构检索榜单的排序算法。" },
  { keys: ["BM25"], term: "BM25（经典关键词打分）", kid: "挑最相关文章的三条常识：关键词出现多加分（但刷屏封顶）、稀有词更值钱、长文不占便宜。", pro: "基于词频饱和度（TF）、逆文档频率（IDF）与文档长度归一化的信息检索打分公式。" },
  { keys: ["IDF"], term: "IDF（逆文档频率）", kid: "“的、了、问题”到处都有不值钱；全库只有 3 篇提过的生僻报错词命中了才值千金。", pro: "Inverse Document Frequency，衡量词项在全语料库中的稀缺区分度。" },
  { keys: ["Rerank", "Cross-Encoder"], term: "Rerank（精排重打分）", kid: "粗选出前 20 名候选人后，再请严厉考官把问题和文章逐字并排精读一遍，排出最准的前 5 名。", pro: "用 Cross-Encoder 对粗排 Top-K 进行全注意力交互打分，精度远高于双塔向量。" },
  { keys: ["HNSW"], term: "HNSW（分层导航小世界图）", kid: "找人先坐高铁跳到省、再坐地铁跳到区，靠多层“快慢车路网”在百万数据里毫秒定位邻居。", pro: "基于分层图的近似最近邻（ANN）向量索引，高召回下查询复杂度接近 O(log N)。" },
  { keys: ["pgvector"], term: "pgvector", kid: "给 PostgreSQL 书架加装的“向量抽屉”，让你直接用 SQL 查哪句话意思最像。", pro: "PostgreSQL 官方生态向量存储与相似度检索扩展（支持 <=> 余弦距离与 HNSW）。" },
  { keys: ["pg_trgm"], term: "pg_trgm（三元组模糊匹配）", kid: "把长单词切成每 3 个字母一小片来比对，哪怕报错类名拼歪一点或粘在一起也能抓出来！", pro: "PostgreSQL Trigram 扩展，加速大小写/子串/报错类名模糊检索。" },
  { keys: ["Recall@5"], term: "Recall@5（前 5 召回率）", kid: "标准答案藏在书里，你的搜索引擎给的前 5 条结果里，到底有没有把正确答案捞出来？", pro: "Top-5 检索结果中命中真实正样本的比例，衡量检索漏召回程度。" },

  // Database & Transactions
  { keys: ["MVCC"], term: "MVCC（多版本并发控制）", kid: "改书时不涂原页、新印一页标上版本号；读者看刚进门拍好的旧快照，读写完全互不堵车！", pro: "Multi-Version Concurrency Control，通过多版本与快照视图实现非阻塞一致性读。" },
  { keys: ["ReadView"], term: "ReadView（一致性快照清单）", kid: "你进图书馆那一秒拍下的“此刻有哪些人正在改书”的名单，名单外的新改动你先看不见。", pro: "InnoDB 事务判断某一行历史版本是否对自己可见的活跃事务 ID 视图。" },
  { keys: ["Next-Key Lock"], term: "Next-Key Lock（临键锁）", kid: "行锁 + 间隙锁的合体：既锁住这本书本身，也拉警戒线封住它前面的空书架不让别人插队！", pro: "InnoDB RR 隔离级别下用于阻塞当前读幻读的左开右闭区间锁 (prev, cur]。" },
  { keys: ["Gap Lock", "间隙锁"], term: "Gap Lock（间隙锁）", kid: "专门封住两本书之间“空位”的警戒线，防止别人在你数数时偷偷往空位里塞新书。", pro: "锁住索引记录之间的间隙，阻止并发 INSERT 插入新行。" },
  { keys: ["Undo Log"], term: "Undo Log（回滚/后悔药日志）", kid: "改账前先把原数字抄进后悔药本——算错可以一键撤销，还能给别人看历史旧版本。", pro: "InnoDB 逻辑反向日志，同时支撑事务原子回滚与 MVCC 版本链。" },
  { keys: ["Redo Log"], term: "Redo Log（防断电速记本）", kid: "改大账本太慢，先飞快在手边草稿纸顺序记一笔；哪怕突然拔电源，来电照纸补上绝不丢数据！", pro: "InnoDB 物理 WAL 日志，保证事务已提交修改的持久性（Durability）。" },
  { keys: ["Binlog"], term: "Binlog（主从同步流水本）", kid: "专门寄给分店（从库）照抄执行的总账流水，也用于按时间点恢复误删数据。", pro: "MySQL Server 层逻辑追加日志，负责主从复制与 PITR 数据恢复。" },
  { keys: ["WAL"], term: "WAL（预写式日志）", kid: "先记流水账再改厚大账本：顺序写草稿纸比随机翻厚书快 100 倍，而且断电不怕丢。", pro: "Write-Ahead Logging，数据库先顺序落盘日志再异步刷脏页的通用可靠性机制。" },
  { keys: ["2PC", "两阶段提交"], term: "2PC（两阶段提交）", kid: "先问两本账本“准备好了吗”，都落盘后再统一盖“完成章”，防断电后主从对不上账。", pro: "Two-Phase Commit，协调 Redo Log（Prepare/Commit）与 Binlog 原子一致的协议。" },
  { keys: ["B+Tree"], term: "B+Tree（矮胖多层目录）", kid: "一本只有 3 层的超级书架目录，2000 万条数据最多翻 3 次页就精准直达，叶子还能横着连成串！", pro: "数据库最核心磁盘索引结构，所有数据位于有序双向链表叶子页，极适合范围扫描。" },
  { keys: ["回表"], term: "回表（二次翻厚书）", kid: "先查小索引找到了学号，但成绩没写在索引里，只好拿着学号再去翻一次厚重的总档案袋。", pro: "二级索引查到主键后，再回到聚簇索引/堆表读取完整行数据的额外随机 I/O。" },
  { keys: ["覆盖索引"], term: "覆盖索引（免回表）", kid: "你要查的学号和成绩全印在小目录卡片上了，扫一眼卡片直接走人，根本不用翻总档案！", pro: "查询所需全部列均包含在索引中（Index Only Scan），彻底消除回表开销。" },
  { keys: ["ICP", "索引下推"], term: "ICP（索引下推）", kid: "快递员在分拣站就能提前把不符合条件的包裹筛掉，不用扛到家门口才发现送错。", pro: "Index Condition Pushdown，在存储引擎索引遍历阶段提前过滤 WHERE 条件减少回表。" },
  { keys: ["EXPLAIN"], term: "EXPLAIN（SQL 物流轨迹单）", kid: "让数据库在真正干活前先交出“路线计划书”，一眼看穿它走没走索引、扫描了多少行。", pro: "查看数据库查询优化器执行计划（Scan 类型、索引命中、排序、耗时）的核心诊断命令。" },
  { keys: ["Upsert"], term: "Upsert（有则改、无则增）", kid: "往名册登记名字：没这个人就新加一行，已经有这人就直接更新他的信息，绝不报错重复。", pro: "INSERT ... ON CONFLICT DO UPDATE 原子写入操作，常用于幂等同步。" },
  { keys: ["Alembic"], term: "Alembic（数据库版本时光机）", kid: "像代码的 Git 一样，记录每一次给数据库加表、改字段的变更剧本，随时可升级可回滚。", pro: "SQLAlchemy 官方 Schema 迁移管理工具。" },

  // Redis & Async & Concurrency
  { keys: ["Redis"], term: "Redis（内存速取抽屉）", kid: "放在收银台手边、直接存在高速内存里的“超级抽屉”，读写比去硬盘大仓库快上百倍。", pro: "基于内存的高性能键值数据结构存储，常用于缓存、分布式锁与异步队列。" },
  { keys: ["epoll"], term: "epoll（智能呼叫灯）", kid: "餐厅 1000 张桌子哪桌举手灯才亮，服务员只跑亮灯的桌，绝不挨桌傻问“你要点菜吗”。", pro: "Linux 高性能 I/O 多路复用机制，事件驱动通知就绪连接，复杂度 O(活跃数)。" },
  { keys: ["RDB"], term: "RDB（全家福快照）", kid: "每隔几分钟把整个内存抽屉拍一张压缩照片存硬盘，恢复超快但可能丢最后几分钟数据。", pro: "Redis 二进制全量时间点快照持久化方式。" },
  { keys: ["AOF"], term: "AOF（操作流水日记）", kid: "把每一次修改命令逐条记在日记本里，断电几乎不丢数据，但日记长了恢复比快照慢。", pro: "Append-Only File，Redis 逻辑命令追加日志持久化方式。" },
  { keys: ["SkipList", "跳表"], term: "SkipList（跳表）", kid: "在慢车链表上面多修了“大站快车”和“特快直达”，查排行榜跳几步就到，比红黑树简单。", pro: "Redis ZSet 底层有序数据结构，支持 O(log N) 查找与高效范围遍历。" },
  { keys: ["布隆过滤器"], term: "布隆过滤器（门卫速查表）", kid: "极省空间的门卫指纹簿：他说“查无此人”就 100% 不存在；他说“可能有”再去大仓库核实。", pro: "基于位数组与多哈希函数的概率数据结构，零漏报、极低误判，专防缓存穿透。" },
  { keys: ["Semantic Cache", "语义缓存"], term: "LLM 语义缓存", kid: "别人问过意思几乎一样的题，直接把上次 AI 算好的答案秒回给你，省掉 90% 大模型费！", pro: "按 Query 向量余弦相似度命中历史 LLM 回答的智能缓存层。" },
  { keys: ["asyncio", "Event Loop", "事件循环"], term: "asyncio / 事件循环", kid: "一个人看店的奶茶店员：按完烧水开关就转身给下一位点单，谁好了先伺候谁，绝不站着发呆！", pro: "Python 单线程协作式并发调度核心，通过 await 让出 I/O 等待时间实现高并发。" },
  { keys: ["GIL"], term: "GIL（全局解释器锁）", kid: "Python 办公室里只有一支“算术钢笔”：同一刻只能一个线程做纯计算，但等网络回复时会大方交出笔。", pro: "CPython Global Interpreter Lock，导致多线程适合 I/O 密集、CPU 密集需用多进程。" },
  { keys: ["ARQ"], term: "ARQ（异步后厨任务队列）", kid: "前台把耗时重活写成小票挂在 Redis 铁丝上秒回用户，后厨独立 Worker 进程慢慢摘票做完。", pro: "基于 Redis 与 asyncio 的轻量级 Python 异步任务队列框架。" },
  { keys: ["SSE"], term: "SSE（单向流式广播）", kid: "像打开一台单向收音机，后端每算完一小步就持续往浏览器推新字，呈现丝滑打字机效果。", pro: "Server-Sent Events，基于 HTTP 长连接的服务端向客户端单向事件推送协议。" },
  { keys: ["幂等", "Idempotent"], term: "幂等性（点十下和点一下一样）", kid: "网慢手抖连点 5 次付款，系统认出同一笔单号，只扣 1 次钱、绝不重复执行。", pro: "同一请求执行一次与重复执行多次对系统状态产生的最终结果完全一致。" },
  { keys: ["Jitter"], term: "Jitter（随机抖动错峰）", kid: "放学如果全校 1000 人都在整点一起冲出校门必堵死；大家随机错开几秒出门就丝滑畅通。", pro: "在重试退避或缓存过期 TTL 上叠加随机偏移，防止惊群效应与雪崩。" },
  { keys: ["Lua"], term: "Lua 原子脚本", kid: "把“查名字 + 拔钥匙”两步打包成一口气做完的动作，中途绝不让别人插队打断。", pro: "Redis 单线程内原子执行的嵌入式脚本，常用于分布式锁安全释放与原子限流。" },
  { keys: ["Semaphore"], term: "Semaphore（并发名额牌）", kid: "游乐场门口只有 3 张通行牌，最多同时放 3 个人进去玩，出来 1 个才放第 4 个。", pro: "信号量，用于限制同一时刻并行协程/线程的最大并发数，防打爆下游 API。" },

  // Network, Engineering & Reliability
  { keys: ["CLOSE_WAIT"], term: "TCP CLOSE_WAIT", kid: "对方已经挂电话说拜拜了，但你的程序忘了把听筒放回座机——堆积说明代码漏关连接！", pro: "被动关闭方收到 FIN 但应用层未调用 close() 导致的半关闭状态泄漏。" },
  { keys: ["TIME_WAIT"], term: "TCP TIME_WAIT", kid: "你主动挂电话后礼貌安静等 2 分钟，防止网络里迟到的旧回声串进下一通新电话。", pro: "主动关闭方等待 2MSL 确保最后 ACK 到达并让旧报文自然消亡的正常状态。" },
  { keys: ["Outbox", "本地消息表"], term: "Outbox（本地消息表）", kid: "改自己账本的同时把“待发通知”写在同一本账的同一个事务里，绝不会钱扣了通知却丢了！", pro: "事务性发件箱模式，确保业务写库与发消息最终一致、不丢不重。" },
  { keys: ["ASGI", "Uvicorn"], term: "ASGI / Uvicorn", kid: "FastAPI 的“异步发动机与接待大厅”，负责把浏览器发来的 HTTP 网络字节翻译给 Python 异步代码。", pro: "Asynchronous Server Gateway Interface 规范及基于 uvloop 的高性能 Python 异步服务器。" },
  { keys: ["Pydantic"], term: "Pydantic（入口安检员）", kid: "站在接口门口的严格安检员：字段缺了、数字写成文字了当场拦下报错，保护里面代码不崩。", pro: "Python 类型驱动的数据校验与序列化库，FastAPI 核心基石。" },
  { keys: ["LRU"], term: "LRU（最近最少使用淘汰）", kid: "书桌放不下新书时，把最久没翻过的那本收进书柜，留出位置给最新常用的书。", pro: "Least Recently Used 缓存淘汰算法，通常由哈希表 + 双向链表实现 O(1) 操作。" },
  { keys: ["P95"], term: "P95（95 分位耗时）", kid: "100 次请求里最慢那 5 次的门槛线——比“平均耗时”更真实，能揪出偶发卡顿。", pro: "95% 的请求都在此耗时以内完成，后端核心 SLA 性能观测指标。" },
  { keys: ["O(N²)"], term: "O(N²)（平方级增长）", kid: "数据量翻 10 倍，工作量直接暴涨 100 倍——数据一大就会瞬间卡爆或账单翻天。", pro: "随输入规模 N 呈二次方增长的时间/成本复杂度。" },
  { keys: ["O(1)"], term: "O(1)（一步直达）", kid: "不管屋里有 10 本书还是 100 万本书，伸手 1 步直接拿到，耗时完全不变！", pro: "常数时间复杂度，如哈希表直接按 key 查找。" },
  { keys: ["Mock"], term: "Mock（替身演员测试）", kid: "跑单元测试时请一个“假大模型替身”按剧本回话，0 秒跑完、不花一分真实 API 钱！", pro: "在自动化测试中模拟外部依赖行为，实现离线确定性回归验证。" },
];

// Build lookup map & sorted longest-first matcher
const KEY_MAP = new Map();
const ALL_KEYS = [];
for (const entry of GLOSSARY_ENTRIES) {
  for (const k of entry.keys) {
    KEY_MAP.set(k.toLowerCase(), entry);
    ALL_KEYS.push(k);
  }
}
ALL_KEYS.sort((a, b) => b.length - a.length);

function escapeRegex(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

// ASCII terms enforce word boundaries so we never match inside another English identifier!
const TERM_PATTERN = new RegExp(
  ALL_KEYS.map((k) => {
    const esc = escapeRegex(k);
    return /^[A-Za-z0-9_@+().\-\s]+$/.test(k) ? `(?<![A-Za-z0-9_])${esc}(?![A-Za-z0-9_])` : esc;
  }).join("|"),
  "gi"
);

const SKIP_TAGS = new Set([
  "CODE",
  "PRE",
  "BUTTON",
  "A",
  "H1",
  "H2",
  "H3",
  "H4",
  "SUMMARY",
  "SCRIPT",
  "STYLE",
  "TEXTAREA",
  "INPUT",
  "SELECT",
  "SVG",
]);

/**
 * Safely underline ONLY the first occurrence per container section of known glossary terms
 * inside prose paragraphs/list items (zero disruption to code, headings, links, or buttons).
 */
export function annotateGlossaryInContainer(rootEl) {
  if (!rootEl) return;
  const scopes = rootEl.querySelectorAll(".tldr-text, .story-text, .kp-step-body, .math-steps, .math-conclusion, .anchor-box, .diff-why, .boss-answer, .qa-body");
  scopes.forEach((scope) => {
    const seenTerms = new Set();
    const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        let p = node.parentElement;
        while (p && p !== scope) {
          if (SKIP_TAGS.has(p.tagName) || p.classList.contains("gloss-term")) {
            return NodeFilter.FILTER_REJECT;
          }
          p = p.parentElement;
        }
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    const textNodes = [];
    let cur;
    while ((cur = walker.nextNode())) textNodes.push(cur);

    for (const tn of textNodes) {
      const txt = tn.nodeValue;
      TERM_PATTERN.lastIndex = 0;
      let match;
      let lastIdx = 0;
      let replaced = false;
      const frag = document.createDocumentFragment();

      while ((match = TERM_PATTERN.exec(txt)) !== null) {
        const raw = match[0];
        const entry = KEY_MAP.get(raw.toLowerCase());
        if (!entry || seenTerms.has(entry.term)) continue;
        seenTerms.add(entry.term);
        if (match.index > lastIdx) {
          frag.appendChild(document.createTextNode(txt.slice(lastIdx, match.index)));
        }
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "gloss-term";
        btn.dataset.glossKey = raw.toLowerCase();
        btn.textContent = raw;
        btn.setAttribute("aria-label", `${raw}：点击查看 12 岁大白话解释`);
        frag.appendChild(btn);
        lastIdx = match.index + raw.length;
        replaced = true;
      }
      if (replaced) {
        if (lastIdx < txt.length) {
          frag.appendChild(document.createTextNode(txt.slice(lastIdx)));
        }
        tn.parentNode?.replaceChild(frag, tn);
      }
    }
  });
}

let popoverMounted = false;

/**
 * Mount one shared, mobile-safe floating glossary popover (hover on desktop, tap on mobile).
 */
export function initGlossaryPopover() {
  if (popoverMounted || typeof document === "undefined") return;
  popoverMounted = true;

  const pop = document.createElement("div");
  pop.id = "glossary-popover";
  pop.className = "glossary-popover";
  pop.setAttribute("role", "tooltip");
  pop.hidden = true;
  document.body.appendChild(pop);

  let activeAnchor = null;
  let pinnedByClick = false;
  let hideTimer = null;

  const hide = () => {
    clearTimeout(hideTimer);
    pop.hidden = true;
    activeAnchor = null;
    pinnedByClick = false;
  };

  const escapeHtml = (s) =>
    String(s || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;");

  const showFor = (anchor) => {
    clearTimeout(hideTimer);
    const key = anchor?.dataset?.glossKey;
    const entry = key ? KEY_MAP.get(key) : null;
    if (!entry) return;
    activeAnchor = anchor;
    pop.innerHTML = `
      <div class="gp-head">
        <strong class="gp-term">${escapeHtml(entry.term)}</strong>
        <span class="gp-tag mono">12岁白话翻译</span>
      </div>
      <p class="gp-kid">${escapeHtml(entry.kid)}</p>
      <p class="gp-pro"><strong>工程正名：</strong>${escapeHtml(entry.pro)}</p>
    `;
    pop.hidden = false;

    const r = anchor.getBoundingClientRect();
    const vw = document.documentElement.clientWidth || window.innerWidth;
    const vh = window.innerHeight;
    const pw = Math.min(320, vw - 24);
    pop.style.width = `${pw}px`;
    const ph = pop.offsetHeight || 130;

    let left = r.left + r.width / 2 - pw / 2;
    left = Math.max(12, Math.min(vw - pw - 12, left));
    let top = r.bottom + 8;
    if (top + ph > vh - 12 && r.top - ph - 8 > 12) {
      top = r.top - ph - 8;
    }
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;
  };

  // Desktop hover (does not override a click-pinned popover unless moving to another term)
  document.addEventListener("pointerenter", (e) => {
    if (e.pointerType === "touch") return;
    const btn = e.target?.closest?.(".gloss-term");
    if (btn) {
      if (btn !== activeAnchor) pinnedByClick = false;
      showFor(btn);
    }
  }, true);

  document.addEventListener("pointerleave", (e) => {
    if (e.pointerType === "touch") return;
    const btn = e.target?.closest?.(".gloss-term");
    if (btn && btn === activeAnchor && !pinnedByClick) {
      hideTimer = setTimeout(hide, 200);
    }
  }, true);

  pop.addEventListener("pointerenter", () => clearTimeout(hideTimer));
  pop.addEventListener("pointerleave", () => {
    if (!pinnedByClick) hideTimer = setTimeout(hide, 180);
  });

  // Mobile tap & desktop click-to-pin toggle
  document.addEventListener("click", (e) => {
    const btn = e.target?.closest?.(".gloss-term");
    if (btn) {
      e.preventDefault();
      e.stopPropagation();
      if (!pop.hidden && activeAnchor === btn && pinnedByClick) {
        hide();
      } else {
        pinnedByClick = true;
        showFor(btn);
      }
      return;
    }
    if (!pop.hidden && !pop.contains(e.target)) hide();
  });

  window.addEventListener("scroll", () => {
    if (!pop.hidden) hide();
  }, { passive: true });
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !pop.hidden) hide();
  });
}
