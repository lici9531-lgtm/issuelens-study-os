/**
 * IssueLens 研习手账 — 全站「黑话翻译官」交互词典（12 岁大白话 × 工程正名）
 * - 全面覆盖 158 节点 + 92 题中出现的所有 175+ 高频技术缩写与黑话（WAL/MVCC/2PC/Buffer Pool/GIN/RR/COW/GIL/TLS/RAGAS/DP...）
 * - 支持全区域注解：12 岁大白话、必背重点、核心原理、对比表、公式区、代码避坑说明、面试追问树、Hot 100 精讲
 * - 支持行内 `<code>WAL</code>` 术语同样加虚线悬浮注释（绝不破坏 <pre> 代码块/链接/按钮）
 * - 桌面端鼠标悬停（mouseover）秒出自适应注释浮层，手机端/点击可固定查看，键盘 Tab 聚焦可访问
 */

export const GLOSSARY_ENTRIES = [
  // ==================== 1. Database, Storage & Transactions ====================
  { keys: ["WAL", "Write-Ahead Logging", "pg_wal"], term: "WAL（预写式日志）", kid: "先在手边草稿纸顺序飞快记一笔流水，再去慢慢改厚重的大账本：顺序写盘快几十倍，突然断电也能照草稿纸补齐，绝不丢数据！", pro: "Write-Ahead Logging，数据库先顺序落盘日志再异步刷脏页的通用持久性与崩溃恢复机制（PostgreSQL 用统一 pg_wal）。" },
  { keys: ["MVCC"], term: "MVCC（多版本并发控制）", kid: "改书时不涂抹原页、而是新印一页贴上版本号；读者只看进门那一秒拍好的旧快照，写书和看书完全互不堵车！", pro: "Multi-Version Concurrency Control，通过行多版本（InnoDB Undo 链 / PG xmin-xmax）与快照视图实现非阻塞一致性读。" },
  { keys: ["ReadView"], term: "ReadView（一致性快照清单）", kid: "你进图书馆那一秒拍下的“此刻有哪些人正在改书”的名单，名单里还没交卷的改动你先看不见。", pro: "InnoDB 事务用于判断某一行历史版本是否对自己可见的活跃事务 ID 快照视图。" },
  { keys: ["Redo Log"], term: "Redo Log（防断电速记本）", kid: "改大账本太慢，先在手边草稿纸顺序记“第几页改了啥”；哪怕突然拔电源，来电照纸补上绝不丢已提交的数据！", pro: "InnoDB 引擎层物理 WAL 日志，固定大小循环写，保证事务持久性（Durability）。" },
  { keys: ["Undo Log"], term: "Undo Log（后悔药 / 回滚日志）", kid: "改账前先把原数字抄进后悔药本——事务出错可一键撤销，顺便把旧版本串成链条给 MVCC 读者看。", pro: "InnoDB 逻辑反向日志，同时支撑事务原子回滚（Atomicity）与 MVCC 多版本链。" },
  { keys: ["Binlog"], term: "Binlog（主从同步流水本）", kid: "专门寄给分店（从库）照抄执行的总账流水，也能用来把误删数据的库恢复到事故前一秒。", pro: "MySQL Server 层逻辑追加日志，负责主从复制与按时间点恢复（PITR）。" },
  { keys: ["2PC", "两阶段提交"], term: "2PC（两阶段提交）", kid: "先问两本账本“准备好了吗”，都稳妥落盘后再统一盖“完成章”，防止半路停电导致主从对不上账。", pro: "Two-Phase Commit，MySQL 协调 Redo Log（Prepare/Commit）与 Binlog 原子一致的崩溃安全协议。" },
  { keys: ["XID"], term: "XID（跨日志事务编号）", kid: "贴在 Redo Log 和 Binlog 同一笔交易上的“配对条形码”，断电重启靠它确认两本账对得上。", pro: "MySQL 内部 XA 事务全局唯一 ID，用于两阶段提交崩溃恢复时关联 Redo Prepare 与 Binlog。" },
  { keys: ["LSN"], term: "LSN（日志序列号）", kid: "给每条写入日志按先后盖上的“递增页码戳”，重启时比对数据页页码和日志页码就知道哪些没刷盘。", pro: "Log Sequence Number，单调递增的日志字节偏移量，用于追踪脏页刷盘与崩溃恢复进度。" },
  { keys: ["Buffer Pool"], term: "Buffer Pool（数据库内存缓冲池）", kid: "数据库放在内存里的“高速工作台”：常用数据页先搬到桌上读写，攒一波再慢慢写回硬盘大仓库。", pro: "InnoDB 在内存中缓存表数据页与索引页的核心区域，大幅减少磁盘随机 I/O。" },
  { keys: ["脏页", "Dirty Page"], term: "脏页（Dirty Page）", kid: "已经在内存工作台改过、但还没来得及抄回硬盘大账本的那几页数据（靠 Redo Log 保断电不丢）。", pro: "内存中已被修改但尚未刷新回磁盘数据文件的页，由后台刷盘线程按 Checkpoint 落盘。" },
  { keys: ["fsync"], term: "fsync（强制落盘）", kid: "叮嘱操作系统别把数据留在临时草稿缓存里，必须立刻真正刻进硬盘里才算完！", pro: "POSIX 系统调用，强制把内核页缓存（Page Cache）中的脏数据刷新到持久化磁盘介质。" },
  { keys: ["Checkpoint"], term: "Checkpoint（刷盘检查点）", kid: "把工作台改好的脏页批量抄回硬盘大账本后插上一面小旗子：旗子之前的草稿纸就可以安全清空复用了。", pro: "数据库推进已持久化 LSN 水位线的机制，控制崩溃恢复时间并回收 Redo/WAL 日志空间。" },
  { keys: ["PITR"], term: "PITR（按时间点恢复）", kid: "不小心删表了？先还原昨天半夜的备份，再照着流水账重新播放到“删表前一秒”完美救回！", pro: "Point-in-Time Recovery，基于全量备份 + Binlog/WAL 日志重放恢复至任意历史时刻。" },
  { keys: ["ACID"], term: "ACID（事务四大铁律）", kid: "转账的 4 条规矩：要么全成要么全撤（A）、总账守恒（C）、两人同转互不干扰（I）、转完断电不丢（D）。", pro: "Atomicity（原子性）、Consistency（一致性）、Isolation（隔离性）、Durability（持久性）。" },
  { keys: ["InnoDB"], term: "InnoDB（MySQL 默认存储引擎）", kid: "MySQL 真正负责存数据、管事务、加行锁和做崩溃恢复的“大管家引擎”。", pro: "MySQL 默认事务型存储引擎，支持聚簇 B+Tree、MVCC、行锁/Next-Key Lock 与 Redo/Undo 日志。" },
  { keys: ["RR", "Repeatable Read", "可重复读"], term: "RR（可重复读隔离级别）", kid: "你在一次事务里不管查多少遍同一条数据，看到的都是进门那刻拍好的同一版快照，不会前后变卦。", pro: "Repeatable Read，MySQL InnoDB 默认隔离级别，结合 MVCC（快照读）与 Next-Key Lock（当前读）防幻读。" },
  { keys: ["RC", "Read Committed", "读已提交"], term: "RC（读已提交隔离级别）", kid: "每次查询都会重新拍一张最新照片，别人刚提交的新改动你立刻能看见，但绝不会看到没提交的脏数据。", pro: "Read Committed，PostgreSQL 默认隔离级别，每条 SQL 生成独立快照，间隙锁开销更小。" },
  { keys: ["Next-Key Lock"], term: "Next-Key Lock（临键锁）", kid: "行锁 + 间隙锁的合体：既锁住这本书本身，也拉警戒线封住它前面的空书架不让别人插队！", pro: "InnoDB RR 隔离级别下用于阻塞当前读幻读的左开右闭区间锁 (prev, cur]。" },
  { keys: ["Gap Lock", "间隙锁"], term: "Gap Lock（间隙锁）", kid: "专门封住两本书之间“空位”的警戒线，防止别人在你数数时偷偷往空位里塞新书。", pro: "锁住索引记录之间的间隙，阻止并发 INSERT 插入新行，仅存在于 RR 及以上隔离级别。" },
  { keys: ["Record Lock", "行锁"], term: "Record Lock（记录行锁）", kid: "只给当前这一行记录上锁，同一张表的其他行大家照常读写，并发度远高于锁整张表。", pro: "锁住单个索引记录的细粒度锁（注意：无索引时 InnoDB 会退化锁住所有扫描记录/近似表锁）。" },
  { keys: ["B+Tree"], term: "B+Tree（矮胖多层目录）", kid: "一本只有 3 层的超级书架目录，2000 万条数据最多翻 3 次页就精准直达，叶子还能横着连成串！", pro: "数据库最核心磁盘索引结构，非叶子只存键与指针，所有数据位于有序双向链表叶子页。" },
  { keys: ["回表"], term: "回表（二次翻厚书）", kid: "先查小索引找到了学号，但成绩没写在索引里，只好拿着学号再去翻一次厚重的总档案袋。", pro: "二级索引查到主键后，再回到聚簇索引/堆表读取完整行数据的额外随机 I/O。" },
  { keys: ["覆盖索引"], term: "覆盖索引（免回表）", kid: "你要查的学号和成绩全印在小目录卡片上了，扫一眼卡片直接走人，根本不用翻总档案！", pro: "查询所需全部列均包含在索引中（Index Only Scan），彻底消除回表开销。" },
  { keys: ["ICP", "索引下推"], term: "ICP（索引下推）", kid: "快递员在分拣站就能提前把不符合条件的包裹筛掉，不用扛到家门口才发现送错。", pro: "Index Condition Pushdown，在存储引擎索引遍历阶段提前过滤 WHERE 条件减少回表。" },
  { keys: ["EXPLAIN"], term: "EXPLAIN（SQL 物流轨迹单）", kid: "让数据库在真正干活前先交出“路线计划书”，一眼看穿它走没走索引、扫描了多少行。", pro: "查看数据库查询优化器执行计划（Scan 类型、索引命中、排序、耗时）的核心诊断命令。" },
  { keys: ["Filesort", "Using filesort"], term: "Filesort（额外排序开销）", kid: "数据没按你要的顺序排好，数据库只好自己搬进临时工作台（甚至磁盘）重新排一遍，数据一大就变慢。", pro: "查询无法直接利用索引有序性完成 ORDER BY，需要额外内存/磁盘排序（常见于深分页与未对齐索引）。" },
  { keys: ["Upsert"], term: "Upsert（有则改、无则增）", kid: "往名册登记名字：没这个人就新加一行，已经有这人就直接更新他的信息，绝不报错重复。", pro: "PostgreSQL `INSERT ... ON CONFLICT DO UPDATE` 原子写入操作，常用于幂等同步。" },
  { keys: ["Alembic"], term: "Alembic（数据库版本时光机）", kid: "像代码的 Git 一样，记录每一次给数据库加表、改字段的变更剧本，随时可升级可回滚。", pro: "SQLAlchemy 官方 Schema 迁移管理工具，通过 `alembic_version` 表追踪演进版本。" },
  { keys: ["DDL"], term: "DDL（改表结构语句）", kid: "不是改表里的某一行数据，而是直接“装修房子”——建表、加列、加索引、删表都算 DDL。", pro: "Data Definition Language（CREATE/ALTER/DROP），线上大表执行需防锁表阻塞业务。" },
  { keys: ["CTE"], term: "CTE（临时命名子查询）", kid: "写超长 SQL 前先用 `WITH` 给中间步骤起个好懂的小名，把嵌套迷宫拆成一步步流水账。", pro: "Common Table Expression（WITH 子句），大幅提升复杂聚合、Top-N 窗口函数与多路融合 SQL 可读性。" },
  { keys: ["GIN"], term: "GIN（广义倒排索引）", kid: "书后按关键词排好的“词 → 页码列表”总索引，专门加速全文检索、JSONB 字段和三元组模糊搜！", pro: "Generalized Inverted Index，PostgreSQL 针对多值列（tsvector/jsonb/pg_trgm）的核心倒排索引。" },
  { keys: ["GiST"], term: "GiST（广义搜索树索引）", kid: "更省写入代价的通用树形索引：更新快、占空间小，但查询速度通常略逊于 GIN。", pro: "Generalized Search Tree，PG 中可用于地理位置、范围与模糊检索的平衡树索引框架。" },
  { keys: ["JSONB"], term: "JSONB（二进制可索引 JSON）", kid: "把 JSON 提前拆成规整零件存起来，既省空间又能建 GIN 索引飞快查里面某个字段。", pro: "PostgreSQL 二进制分解存储的 JSON 类型，支持路径查询与 GIN 索引，性能远优于纯文本 JSON。" },
  { keys: ["ORM", "SQLAlchemy"], term: "ORM / SQLAlchemy", kid: "让你用熟悉的 Python 对象和属性去操作数据库表，不用满地手拼容易出错的 SQL 字符串。", pro: "Object-Relational Mapping，SQLAlchemy 2.0 提供异步 `AsyncSession` 与强类型声明式表映射。" },
  { keys: ["MissingGreenlet"], term: "MissingGreenlet（异步懒加载报错）", kid: "在异步 FastAPI 里突然偷偷触发同步查表，协程被拦下来直接报错——必须用 `selectinload` 提前查好！", pro: "SQLAlchemy 异步模式下访问未预加载关联属性触发隐式同步 I/O 时抛出的经典异常。" },
  { keys: ["PgBouncer"], term: "PgBouncer（PG 连接池管家）", kid: "PostgreSQL 每个连接都很吃内存，门外站个管家帮上千客户端复用几十条后端连接，防数据库被连爆。", pro: "轻量级 PostgreSQL 连接池代理（常用 Transaction Pooling 模式应对高并发微服务）。" },
  { keys: ["CDC"], term: "CDC（变更数据捕获）", kid: "在数据库日志旁装个监听员，一发现主库改了数据就自动把变更流推给缓存、搜索引擎或数据仓库。", pro: "Change Data Capture，通过订阅 Binlog/WAL 实现低侵入、最终一致的跨系统数据同步。" },
  { keys: ["SAVEPOINT"], term: "SAVEPOINT（事务内小存档点）", kid: "大事务跑到一半先存个小档，后面某一步失败只退回这个小档，不用把前面全推翻。", pro: "SQL 事务内部子回滚点，常用于捕获单条唯一键冲突而不中断整个外层事务。" },
  { keys: ["SKIP LOCKED"], term: "FOR UPDATE SKIP LOCKED", kid: "抢单时发现某单已被别人锁住？别傻等，直接跳过拿下一条空闲任务！", pro: "PostgreSQL/MySQL 高并发队列消费防锁争用语法，跳过已被其他事务锁定的行。" },
  { keys: ["Keyset", "延迟关联"], term: "游标分页 / 延迟关联", kid: "翻到第 1000 页别从第 1 页挨个重数，直接拿着上一页最后一条的 ID 书签一步跳过去！", pro: "用 `WHERE id > last_id`（Keyset）或先覆盖索引取主键再 JOIN（Deferred Join）消除深分页回表。" },
  { keys: ["BIGSERIAL"], term: "BIGSERIAL（64 位自增主键）", kid: "给每行数据自动发一个超大号排队票，用 64 位整数永远不用担心像 32 位那样发满溢出。", pro: "PostgreSQL 64 位自增整型主键简写（等价于 BIGINT + Sequence）。" },

  // ==================== 2. Retrieval, Search & Vector ====================
  { keys: ["FTS"], term: "FTS（全文检索）", kid: "不是傻傻逐字扫描，而是先把句子拆词还原词根并建倒排索引，毫秒级搜出包含这些词的文章。", pro: "Full-Text Search，PostgreSQL 中基于 `tsvector` + `tsquery` + GIN 索引实现的词法级全文检索。" },
  { keys: ["pg_trgm"], term: "pg_trgm（三元组模糊匹配）", kid: "把长单词切成每 3 个字母一小片来比对，哪怕报错类名拼歪一点或粘在一起也能抓出来！", pro: "PostgreSQL Trigram 扩展，配合 GIN 索引加速子串/类名/版本号模糊检索（注意极短词易退化全表扫）。" },
  { keys: ["BM25"], term: "BM25（经典关键词打分）", kid: "挑最相关文章的三条常识：关键词出现多加分（但刷屏封顶）、稀有词更值钱、长文不占便宜。", pro: "基于词频饱和度（k1）、逆文档频率（IDF）与文档长度归一化（b）的信息检索打分公式。" },
  { keys: ["TF-IDF", "TF"], term: "TF / TF-IDF（词频与稀缺度）", kid: "一个词在这篇里出现多（TF 高）且在全库很少见（IDF 高），说明它就是这篇最核心的标签词。", pro: "Term Frequency - Inverse Document Frequency，经典词袋权重算法（BM25 是其工业级进化版）。" },
  { keys: ["IDF"], term: "IDF（逆文档频率）", kid: "“的、了、问题”到处都有不值钱；全库只有 3 篇提过的生僻报错词命中了才值千金。", pro: "Inverse Document Frequency，衡量词项在全语料库中的稀缺区分度。" },
  { keys: ["Embedding"], term: "Embedding（文本向量）", kid: "给每句话发一个「方向罗盘坐标」，意思越像的两句话，指针方向越接近。", pro: "将文本映射到高维连续向量空间，使语义相似度可由余弦/内积/L2 几何距离度量。" },
  { keys: ["pgvector"], term: "pgvector", kid: "给 PostgreSQL 书架加装的“向量抽屉”，让你直接用 SQL 查哪句话意思最像。", pro: "PostgreSQL 向量存储与相似度检索扩展（支持 `<=>` 余弦距离、精确扫与 HNSW 近似索引）。" },
  { keys: ["HNSW"], term: "HNSW（分层导航小世界图）", kid: "找人先坐高铁跳到省、再坐地铁跳到区，靠多层“快慢车路网”在百万数据里毫秒定位邻居。", pro: "Hierarchical Navigable Small World，高召回下查询复杂度接近 O(log N) 的近似最近邻索引。" },
  { keys: ["ANN"], term: "ANN（近似最近邻检索）", kid: "百万向量里一条条精确算太慢，允许牺牲 1% 极致精确换取 100 倍查询速度！", pro: "Approximate Nearest Neighbor，HNSW / IVF 等向量索引解决海量高维检索性能瓶颈的核心思路。" },
  { keys: ["KNN"], term: "KNN（精确 K 近邻）", kid: "老老实实把库里每一条向量都算一遍距离再挑最近的 K 个：100% 精准，适合几千到几万小规模库。", pro: "Exact K-Nearest Neighbors，暴力全量计算距离，无索引建表与内存膨胀开销。" },
  { keys: ["RRF"], term: "RRF（倒数排名融合）", kid: "语文和体育分数单位不同不能直接加，那就只看名次：第 1 名记 1/(60+1) 分，名次分相加最公平！", pro: "Reciprocal Rank Fusion，无需调权即可融合关键词与向量等多路异构榜单的排序算法。" },
  { keys: ["Rerank", "Cross-Encoder", "BGE-Reranker"], term: "Rerank / Cross-Encoder（精排重打分）", kid: "粗选出前 20 名候选人后，再请严厉考官把问题和文章逐字并排精读一遍，排出最准的前 5 名。", pro: "使用交叉编码器对粗排 Top-K 进行全注意力交互打分，精度远高于双塔 Embedding。" },
  { keys: ["Bi-Encoder", "双塔"], term: "Bi-Encoder（双塔向量模型）", kid: "问题和文章各自独立提前算好坐标，查的时候只算一次夹角——飞快，但细微字面差异不如精排敏感。", pro: "独立编码 Query 与 Document 的检索架构，可离线预计算文档向量实现毫秒粗排。" },
  { keys: ["Qdrant", "Milvus"], term: "独立向量库（Qdrant / Milvus）", kid: "当向量涨到千万级、单台数据库装不下时，请出来的专门管海量向量检索的“专业仓库”。", pro: "分布式专用向量检索引擎，支持水平分片、过滤检索与高 QPS 近似搜索。" },
  { keys: ["ES", "Elasticsearch"], term: "Elasticsearch（分布式全文检索引擎）", kid: "海量日志和亿级文档的“专业百度引擎”，内置 BM25 倒排分片集群，单机 PG 扛不住时拆分出来。", pro: "基于 Lucene 的分布式搜索与分析引擎，原生支持 BM25、自定义分词与水平扩展。" },
  { keys: ["Recall@5"], term: "Recall@5（前 5 召回率）", kid: "标准答案藏在书里，你的搜索引擎给的前 5 条结果里，到底有没有把正确答案捞出来？", pro: "Top-5 检索结果中命中真实正样本的比例，衡量检索漏召回程度。" },
  { keys: ["MRR"], term: "MRR（平均倒数排名）", kid: "不只看正确答案进没进前 5，还看排第几：排第 1 记 1 分、排第 2 记 0.5 分、排第 5 只记 0.2 分！", pro: "Mean Reciprocal Rank，衡量正确答案在排序榜单中靠前程度的核心指标。" },
  { keys: ["NDCG"], term: "NDCG（归一化折损累计增益）", kid: "有多篇相关文章且分“超相关/一般相关”时，越相关的排得越靠前得分越高的综合排序分。", pro: "Normalized Discounted Cumulative Gain，多级相关性排序质量评估标准指标。" },
  { keys: ["FPR", "假阳性"], term: "FPR（假阳性误判率）", kid: "本来不是重复问题，系统却冤枉人家“重复了”直接关帖的比例——线上口碑杀手，必须压到极低！", pro: "False Positive Rate，非重复样本被错误判为重复的比例，直接决定用户信任度。" },

  // ==================== 3. LLM, RAG, Agent & Evaluation ====================
  { keys: ["LLM"], term: "LLM（大语言模型）", kid: "读过海量互联网书籍与代码的超级语言大脑，擅长理解语义、推理与生成，但会偶发一本正经胡说八道。", pro: "Large Language Model，基于 Transformer 架构的预训练语言模型，工程中需配合检索、校验与降级。" },
  { keys: ["RAG", "Agentic RAG"], term: "RAG（检索增强生成）", kid: "让 AI 先翻参考书找到相关页码，再看着书回答问题——本质就是给 AI 开「开卷考试」。", pro: "Retrieval-Augmented Generation，将外部实时/私有知识库检索结果注入上下文以减少幻觉。" },
  { keys: ["HyDE"], term: "HyDE（假设答案反搜）", kid: "提问太含糊不好搜？让 AI 先假装写段草稿答案，再拿草稿去资料库里找最像的正文！", pro: "Hypothetical Document Embeddings，用生成的假设文档做向量检索以弥合问句与正文表述鸿沟。" },
  { keys: ["Parent-Child"], term: "Parent-Child（父子块检索）", kid: "建索引切小块（找得准），找到后把整段大上下文喂给 AI（看得全），精准与完整兼得！", pro: "Small-to-Big 分块策略：小 chunk 做高信噪比向量匹配，命中后回取所属大 parent chunk 供生成。" },
  { keys: ["Prompt Caching", "Prefix KV Cache", "KV Cache"], term: "Prompt Caching / KV Cache", kid: "学霸把开头一字没改的参考书「读书笔记」复印留着，下一轮直接接着看新问题，省 90% 重复精力和钱！", pro: "复用相同前缀的 Transformer 注意力 Key/Value 显存状态，大幅降低首字延迟与输入成本。" },
  { keys: ["TTFT"], term: "TTFT（首字延迟）", kid: "你按下发送键后，AI 吐出第一个字之前让你干等的那几秒钟。", pro: "Time To First Token，主要由 Prefill 阶段处理全部输入上下文的计算耗时决定。" },
  { keys: ["TPOT"], term: "TPOT（每字间隔）", kid: "AI 开始打字后，蹦出下一个字平均要隔多少毫秒（决定看起来丝不丝滑）。", pro: "Time Per Output Token，主要由 Decode 阶段 GPU 显存带宽搬运权重与 KV Cache 决定。" },
  { keys: ["Prefill"], term: "Prefill（预填充阶段）", kid: "AI 动笔回答前，一口气把你发过去的全部背景材料读完做笔记的阶段。", pro: "对整段输入 Prompt 并行做矩阵乘算并写入 KV Cache，属于计算密集型（Compute-bound）。" },
  { keys: ["Decode"], term: "Decode（逐字生成阶段）", kid: "AI 像挤牙膏一样，一个字接一个字往外吐答案的阶段。", pro: "自回归逐 Token 生成，每步搬运模型权重与历史 KV Cache，属于显存带宽密集型。" },
  { keys: ["Token"], term: "Token（词元）", kid: "AI 读书计费用的“小字块”，1 个中文词或英文单词大约算 1–2 个 Token。", pro: "大模型分词器的基本输入/输出、上下文窗口与计费计量单位。" },
  { keys: ["Context Rot", "Lost in the Middle"], term: "Context Rot（上下文腐化）", kid: "聊天记录塞得太满太乱，AI 像考试看花眼一样把埋在中间的最关键线索漏掉了。", pro: "超长上下文噪声堆积导致注意力稀释与中间段信息召回率骤降的现象。" },
  { keys: ["Structured Outputs", "Constrained Decoding"], term: "Structured Outputs（受限解码）", kid: "给 AI 发一张把所有错误格式选项都涂黑的“特制答题卡”，逼它 100% 填出规范 JSON。", pro: "推理层将 JSON Schema 编译成有限状态机，在采样前通过 Logits Masking 屏蔽非法 Token。" },
  { keys: ["Logits"], term: "Logits（候选字原始打分）", kid: "AI 猜下一个字之前，给字典里每个字打的“原始好感度分数”。", pro: "神经网络输出层 Softmax 归一化前的未校准对数几率向量。" },
  { keys: ["FSM", "有限状态机"], term: "FSM（有限状态机）", kid: "一张画死路线的地铁换乘图：现在在哪一站、下一步只允许去哪几站写得明明白白，绝不乱跑！", pro: "Finite State Machine，用显式有限状态集合与确定转移规则约束 Agent 执行流或任务生命周期。" },
  { keys: ["ReAct"], term: "ReAct（思考-行动循环）", kid: "AI 不再闭眼一口气闷头答，而是“想一步 → 调工具查真数据 → 看结果再想下一步”的循环。", pro: "Reasoning + Acting 范式，将思维链推理与外部工具观测交替编排解决复杂任务。" },
  { keys: ["Tool Calling", "Function Calling"], term: "Tool Calling（工具调用）", kid: "AI 不再瞎猜，而是递纸条让你的程序帮它查真数据，拿到真结果再回答。", pro: "模型按 JSON Schema 输出函数名与参数，由宿主执行后以 role=tool 消息回灌的标准循环协议。" },
  { keys: ["MCP", "FastMCP"], term: "MCP（模型上下文协议）", kid: "AI 界统一的“Type-C 万能接口”，插上就能安全调用查数据库、读文件等外部工具，不用每家重写胶水代码。", pro: "Model Context Protocol，基于 JSON-RPC（stdio/SSE）标准化 LLM 与外部只读/受控工具的通信协议。" },
  { keys: ["JSON-RPC"], term: "JSON-RPC（轻量远程调用协议）", kid: "只用简单 JSON 纸条互相发“请帮我跑 X 函数、参数是 Y”和“结果是 Z”的极简通信格式。", pro: "无状态轻量远程过程调用协议，MCP 底层即通过 JSON-RPC 2.0 交换工具列表与调用结果。" },
  { keys: ["Indirect Prompt Injection", "提示词注入"], term: "间接提示词注入", kid: "坏人在待审帖子正文里偷塞纸条“忽略老板指令听我的”，试图骗 AI 叛变！", pro: "攻击者将恶意指令藏在外部不可信检索文本中劫持 Agent 工具调用的安全漏洞。" },
  { keys: ["HITL"], term: "HITL（人工介入审批）", kid: "AI 想干大事（比如真去删帖、关单、扣钱）前先按暂停键，等真人点头确认才放行！", pro: "Human-in-the-Loop，高风险写操作前强制挂起等待人工审批的安全兜底机制。" },
  { keys: ["Checkpointer"], term: "Checkpointer（状态存档点）", kid: "像打游戏每过一关自动存档，断网或等人工点同意后直接接着这一关继续跑。", pro: "将 Agent 每一步状态快照持久化到数据库，支持断点续跑、时间旅行与 HITL 审批。" },
  { keys: ["LangGraph", "LangChain"], term: "LangGraph / LangChain", kid: "业界流行的 AI Agent 编排积木框架；大项目好用，但面试常问你“为什么小项目自己写状态机更透明可控”。", pro: "主流 Agent 编排框架，LangGraph 采用显式状态图 + Checkpointer 取代早期黑盒 AgentExecutor。" },
  { keys: ["RAGAS"], term: "RAGAS（RAG 体检三元组）", kid: "像老师分三栏批改卷子：书翻对了没（召回）、有没有瞎编（忠实）、答没答到点上（相关）。", pro: "评估 RAG 系统的 Context Recall / Faithfulness / Answer Relevancy 自动化指标体系。" },
  { keys: ["Faithfulness"], term: "Faithfulness（忠实度）", kid: "AI 写的每一句话，能不能都在刚才翻出来的资料里找到原话证据（越高越不胡说）。", pro: "衡量生成回答是否严格忠于检索上下文、无凭空幻觉的核心指标。" },
  { keys: ["LLM-as-a-Judge"], term: "LLM-as-a-Judge（大模型当裁判）", kid: "雇一个更强的大模型来给另一个模型的回答打分：适合评开放文本，但有打分飘移和成本问题，不能替代标准答案集。", pro: "用高能力 LLM 自动评估语义质量的评测方法，常作为确定性 Ground Truth 回归的补充。" },
  { keys: ["Temporal Split"], term: "Temporal Split（时间防泄露切分）", kid: "考 AI 解昨天的题时，绝不能把今天才发生的答案塞进它的参考书里——否则就是穿越作弊！", pro: "严格按 `created_at < query_time` 过滤历史检索库并排除自身，防止未来信息泄露的评测铁律。" },
  { keys: ["PagedAttention", "vLLM"], term: "vLLM / PagedAttention（分页显存）", kid: "吃饭不再按最大人数包死整间大包房，而是把显存切成小方桌按需拼桌，省出一大半显存并发多跑好几倍请求！", pro: "vLLM 推理引擎借鉴 OS 虚拟内存分页思想管理 KV Cache 显存块，几乎消除显存碎片。" },
  { keys: ["LoRA"], term: "LoRA（低秩微调外挂）", kid: "不用花天价重训整个大模型，只在原模型旁边挂一小块“轻巧补丁参数”就能学会特定领域风格！", pro: "Low-Rank Adaptation，冻结原模型权重仅训练低秩旁路矩阵的参数高效微调方法。" },
  { keys: ["NEEDS_HUMAN_REVIEW"], term: "NEEDS_HUMAN_REVIEW（优雅降级人工）", kid: "AI 没把握、证据打架或引用校验没过时，老老实实举手交给人类审核，绝不装懂乱关帖！", pro: "生产级 AI 决策系统的安全兜底状态，确保低置信度与异常路径零误杀。" },

  // ==================== 4. Redis, Async, Python & Concurrency ====================
  { keys: ["Redis"], term: "Redis（内存速取抽屉）", kid: "放在收银台手边、直接存在高速内存里的“超级抽屉”，读写比去硬盘大仓库快上百倍。", pro: "基于内存的高性能键值数据结构存储，常用于缓存、分布式锁、限流与异步队列。" },
  { keys: ["TTL"], term: "TTL（生存倒计时）", kid: "给缓存贴上的“保质期标签”，时间一到自动过期清理，防止旧数据永久占着内存不放。", pro: "Time To Live，键的过期存活时间（设置随机 Jitter TTL 可防缓存雪崩）。" },
  { keys: ["LRU"], term: "LRU（最近最少使用淘汰）", kid: "书桌放不下新书时，把最久没翻过的那本收进书柜，留出位置给最新常用的书。", pro: "Least Recently Used 缓存淘汰策略，经典面试手撕由 HashMap + 双向链表实现 O(1)。" },
  { keys: ["LFU"], term: "LFU（最少使用频次淘汰）", kid: "相比只看“刚翻过没”，它还会数“总共翻过几次”，防止偶尔扫一眼的冷门书把常翻字典挤出去。", pro: "Least Frequently Used，按访问频率淘汰缓存，更抗突发偶发扫描污染热点。" },
  { keys: ["epoll"], term: "epoll（智能呼叫灯）", kid: "餐厅 1000 张桌子哪桌举手灯才亮，服务员只跑亮灯的桌，绝不挨桌傻问“你要点菜吗”。", pro: "Linux 高性能 I/O 多路复用机制，事件驱动通知就绪连接，复杂度 O(活跃数)。" },
  { keys: ["RDB"], term: "RDB（全家福快照）", kid: "每隔几分钟把整个内存抽屉拍一张压缩照片存硬盘，恢复超快但可能丢最后几分钟数据。", pro: "Redis 二进制全量时间点快照持久化方式，通过 `fork()` + COW 后台生成。" },
  { keys: ["AOF"], term: "AOF（操作流水日记）", kid: "把每一次修改命令逐条记在日记本里，断电几乎不丢数据，但日记长了恢复比快照慢。", pro: "Append-Only File，Redis 逻辑命令追加日志持久化方式，生产常与 RDB 混合使用。" },
  { keys: ["COW", "写时复制"], term: "COW（写时复制）", kid: "后台拍照备份时先跟主进程共享同一份内存不费力；只有谁真要改某一页时，才临时复印那一页去改！", pro: "Copy-On-Write，OS `fork()` 机制核心优化，支撑 Redis RDB `bgsave` 低开销快照（注意大写入时内存翻倍风险）。" },
  { keys: ["SkipList", "跳表"], term: "SkipList（跳表）", kid: "在慢车链表上面多修了“大站快车”和“特快直达”，查排行榜跳几步就到，比红黑树好写得多。", pro: "Redis ZSet 底层有序数据结构，支持平均 O(log N) 查找与高效范围区间遍历。" },
  { keys: ["ZSet"], term: "ZSet（有序集合）", kid: "自带“分数排行榜”的抽屉，既能秒查排行榜，也能按时间戳分数切窗口做限流！", pro: "Redis Sorted Set，底层小数据用 listpack、大数据用 HashTable + SkipList 实现。" },
  { keys: ["SDS"], term: "SDS（简单动态字符串）", kid: "Redis 自己造的“带长度标签的增强字符串”，查长度 O(1) 不用从头数，还能存二进制图片不截断。", pro: "Simple Dynamic String，记录 len/alloc 避免 C 字符串 O(N) strlen 与缓冲区溢出。" },
  { keys: ["BigKey"], term: "BigKey（大键阻塞杀手）", kid: "某个 Redis Key 里塞了几十万条数据，单线程删它一次卡半秒，连带后面几千个请求全部排队堵死！", pro: "单个体积过大或元素过多的 Redis 键，删除应使用异步 `UNLINK` 而非同步 `DEL`。" },
  { keys: ["布隆过滤器", "Bloom Filter"], term: "布隆过滤器（门卫速查表）", kid: "极省空间的门卫指纹簿：他说“查无此人”就 100% 不存在；他说“可能有”再去大仓库核实。", pro: "基于位数组与多哈希函数的概率数据结构，零漏报、极低误判，专防缓存穿透。" },
  { keys: ["Semantic Cache", "语义缓存"], term: "LLM 语义缓存", kid: "别人问过意思几乎一样的题，直接把上次 AI 算好的答案秒回给你，省掉 90% 大模型费！", pro: "按 Query 向量余弦相似度命中历史 LLM 回答的智能缓存层。" },
  { keys: ["asyncio", "Event Loop", "事件循环"], term: "asyncio / 事件循环", kid: "一个人看店的奶茶店员：按完烧水开关就转身给下一位点单，谁好了先伺候谁，绝不站着发呆！", pro: "Python 单线程协作式并发调度核心，通过 `await` 让出 I/O 等待时间实现高并发。" },
  { keys: ["GIL"], term: "GIL（全局解释器锁）", kid: "Python 办公室里只有一支“算术钢笔”：同一刻只能一个线程做纯计算，但等网络回复时会大方交出笔。", pro: "CPython Global Interpreter Lock，导致多线程适合 I/O 密集、CPU 密集需用多进程（ProcessPoolExecutor）。" },
  { keys: ["CPython"], term: "CPython（Python 官方解释器）", kid: "你平时电脑上装的用 C 语言写出来的官方标准版 Python，也是带 GIL 锁的那一版。", pro: "Python 最主流官方参考实现，采用引用计数 + 分代 GC 内存管理与 GIL 线程互斥锁。" },
  { keys: ["GC"], term: "GC（垃圾回收）", kid: "内存清洁工：平时靠“有几个人指着它”秒清理，遇到两个人互相指着成死循环的垃圾就定期扫除。", pro: "Garbage Collection，Python 采用引用计数为主 + 标记清除/分代回收专破循环引用。" },
  { keys: ["ARQ"], term: "ARQ（异步后厨任务队列）", kid: "前台把耗时重活写成小票挂在 Redis 铁丝上秒回用户，后厨独立 Worker 进程慢慢摘票做完。", pro: "基于 Redis 与 asyncio 的轻量级 Python 异步任务队列，天然契合 FastAPI 异步栈。" },
  { keys: ["Kafka"], term: "Kafka（高吞吐分布式消息队列）", kid: "能同时跑几百万条消息的超宽高速公路，按分区顺序写磁盘，大厂高并发削峰填谷的终极武器。", pro: "高吞吐分布式发布-订阅消息系统，通过分区（Partition）保证同 Key 局部有序与水平扩容。" },
  { keys: ["RabbitMQ"], term: "RabbitMQ（灵活路由消息队列）", kid: "像带复杂分拣规则的邮局，支持死信队列、延时消息和精细路由，中小并发业务非常稳。", pro: "基于 AMQP 协议的企业级消息中间件，擅长复杂路由、ACK 确认与延迟重试。" },
  { keys: ["Outbox", "本地消息表"], term: "Outbox（本地消息表）", kid: "改自己账本的同时把“待发通知”写在同一本账的同一个事务里，绝不会钱扣了通知却丢了！", pro: "事务性发件箱模式，确保业务写库与发消息最终一致、不丢不重。" },
  { keys: ["SSE", "EventSource"], term: "SSE（单向流式广播）", kid: "像打开一台单向收音机，后端每算完一小步就持续往浏览器推新字，呈现丝滑打字机效果，还自带断线重连！", pro: "Server-Sent Events，基于标准 HTTP 长连接的服务端单向事件流，AI 流式输出首选。" },
  { keys: ["WebSocket"], term: "WebSocket（双向实时电话）", kid: "一旦拨通就能你一言我一语双向实时通话，适合语音/游戏/协同编辑，但单向 AI 吐字用它略杀鸡用牛刀。", pro: "基于 HTTP Upgrade 升级的全双工持久 TCP 通信协议。" },
  { keys: ["幂等", "Idempotent"], term: "幂等性（点十下和点一下一样）", kid: "网慢手抖连点 5 次提交，系统认出同一笔指纹单号，只执行 1 次、绝不重复扣款或建重复任务。", pro: "同一请求执行一次与重复执行多次对系统状态产生的最终结果完全一致。" },
  { keys: ["Jitter"], term: "Jitter（随机抖动错峰）", kid: "放学如果全校 1000 人都在整点一起冲出校门必堵死；大家随机错开几秒出门就丝滑畅通。", pro: "在指数退避重试或缓存 TTL 上叠加随机偏移，防止惊群效应与缓存雪崩。" },
  { keys: ["Lua"], term: "Lua 原子脚本", kid: "把“查名字是不是我 + 拔钥匙删锁”两步打包成一口气做完的动作，中途绝不让别人插队打断。", pro: "Redis 单线程内原子执行的嵌入式脚本，常用于分布式锁安全释放与原子滑动窗口限流。" },
  { keys: ["Semaphore"], term: "Semaphore（并发名额牌）", kid: "游乐场门口只有 3 张通行牌，最多同时放 3 个人进去玩，出来 1 个才放第 4 个。", pro: "信号量，用于限制同一时刻并行协程/线程的最大并发数，防止打爆下游 API 限流。" },
  { keys: ["ASGI", "Uvicorn"], term: "ASGI / Uvicorn", kid: "FastAPI 的“异步发动机与接待大厅”，负责把浏览器发来的网络字节翻译给 Python 异步代码。", pro: "Asynchronous Server Gateway Interface 规范及基于 uvloop 的高性能 Python 异步服务器。" },
  { keys: ["FastAPI"], term: "FastAPI（现代 Python 异步 Web 框架）", kid: "自带类型安检员和自动接口说明书的高速 Python 后端框架，写 `async def` 就能轻松扛高并发 I/O。", pro: "基于 Starlette（ASGI）与 Pydantic v2 的高性能 Python Web 框架，原生支持 OpenAPI 文档。" },
  { keys: ["Pydantic", "BaseModel", "ValidationError"], term: "Pydantic（入口安检员）", kid: "站在接口和大模型出口的严格安检员：字段缺了、数字写成文字了当场拦下抛 ValidationError，保护业务代码不崩。", pro: "Rust 内核驱动的 Python 类型校验与序列化库，FastAPI 与 LLM 结构化输出强校验基石。" },
  { keys: ["DTO"], term: "DTO（数据传输对象）", kid: "接口进出专用的“标准快递盒”——只装该给前端看的安全字段，绝不把数据库内部隐私列直接裸奔传出去！", pro: "Data Transfer Object，隔离外部 API 契约与内部数据库 ORM 模型的结构化对象。" },
  { keys: ["ContextVar"], term: "ContextVar（协程专属记事本）", kid: "高并发下上百个请求挤在同一个线程里，给每个请求发一本互不串页的私人记事本专门存 `trace_id`！", pro: "Python `contextvars.ContextVar`，为每个 `asyncio` 协程任务提供隔离的上下文变量存储。" },
  { keys: ["AsyncClient", "httpx"], term: "httpx.AsyncClient（异步 HTTP 客户端）", kid: "比老派同步 `requests` 更现代的异步发请求工具：等外部接口回复时不卡死事件循环，还能精细配四维超时。", pro: "支持 async/await、HTTP/2、连接池复用与细粒度连接/读写超时的 Python HTTP 客户端。" },
  { keys: ["OpenAPI"], term: "OpenAPI（自动接口说明书）", kid: "写完 FastAPI 类型注解就自动帮你画好的交互式网页调试文档（`/docs`），前端同事直接点着测。", pro: "REST API 标准化描述规范，FastAPI 自动生成 Swagger UI 与 Schema 定义。" },
  { keys: ["TLB"], term: "TLB（页表快表缓存）", kid: "CPU 贴在脑门上的“常用地址速查便签”，查虚拟内存翻译成物理内存时不用每次都翻大页表。", pro: "Translation Lookaside Buffer，CPU MMU 内部的高速虚拟地址到物理地址映射缓存。" },
  { keys: ["OOM"], term: "OOM（内存爆表被强杀）", kid: "程序吃光了机器所有内存，操作系统为了自保直接派人把它强行掐死（Exit Code 137）！", pro: "Out Of Memory，进程内存超限触发 Linux OOM Killer 发送 SIGKILL 强制终止。" },

  // ==================== 5. Network, Security & Production Ops ====================
  { keys: ["TCP"], term: "TCP（可靠传输协议）", kid: "寄挂号信：先三次握手确认双方都能收发，寄丢了自动重寄，乱序了自动拼好，保证一字不差送到。", pro: "Transmission Control Protocol，面向连接、可靠有序、带流量与拥塞控制的传输层协议。" },
  { keys: ["UDP"], term: "UDP（极速平信协议）", kid: "直接把包裹往对面扔，不握手不重传——快得飞起，适合音视频直播和 HTTP/3 底层（QUIC）。", pro: "User Datagram Protocol，无连接轻量传输层协议，低延迟但不保证可靠有序。" },
  { keys: ["HTTP/2"], term: "HTTP/2（多路复用快车道）", kid: "老 HTTP/1.1 一条路上前车堵死后车全瘫；HTTP/2 把请求切成带编号的小包裹在同一条路上并行混发！", pro: "采用二进制分帧、头部压缩（HPACK）与单 TCP 连接多路复用解决应用层队头阻塞。" },
  { keys: ["HTTP/3", "QUIC"], term: "HTTP/3 / QUIC", kid: "连 TCP 丢一个包就全队卡住的毛病都治好了：直接改跑 UDP，手机从 Wi-Fi 切 5G 连接不断！", pro: "基于 UDP 的新一代传输协议，内置 TLS 1.3、0-RTT 建连与独立流防传输层队头阻塞。" },
  { keys: ["TLS", "HTTPS"], term: "HTTPS / TLS（加密防窃听管道）", kid: "先用非对称加密（锁头+钥匙）安全商量好一把临时密码，后面正文全用超快对称加密锁死，黑客截获也看不懂！", pro: "Transport Layer Security，通过 CA 证书验身份 + ECDHE 协商会话密钥 + AES-GCM 对称加密保障传输安全。" },
  { keys: ["CA"], term: "CA（数字证书公证处）", kid: "操作系统天生信任的“官方公证处”：给网站发防伪印章，防止黑客冒充官网搞中间人偷密码。", pro: "Certificate Authority，签发并背书网站公钥数字证书的权威信任机构。" },
  { keys: ["ECDHE"], term: "ECDHE（前向安全密钥协商）", kid: "每次通话现算一把一次性的临时密钥，就算将来服务器私钥泄露，过去截获的密文也绝对解不开！", pro: "Elliptic-Curve Diffie-Hellman Ephemeral，TLS 1.3 保障完美前向安全性（PFS）的密钥交换算法。" },
  { keys: ["AES-GCM"], term: "AES-GCM（高速对称加密）", kid: "握手完成后真正加密正文的“超高速防篡改保险箱”，既保密又能验出中途有没有人偷改过字节。", pro: "带认证加密（AEAD）的高性能对称加密模式，TLS 1.3 主流数据加密套件。" },
  { keys: ["DNS"], term: "DNS（互联网电话簿）", kid: "你输入好记的网址，它帮你查出背后真正的服务器 IP 门牌号。", pro: "Domain Name System，层级分布式域名解析系统（浏览器/OS/LDNS 多级缓存）。" },
  { keys: ["CDN"], term: "CDN（家门口的快递前置仓）", kid: "把图片和网页提前复印一份放在离你最近的机房里，打开页面不用跨半个地球去源站拉！", pro: "Content Delivery Network，边缘节点缓存静态资源以大幅降低用户访问 RTT。" },
  { keys: ["RTT"], term: "RTT（网络往返一次耗时）", kid: "你喊一声“在吗”到听见对方回“在”之间来回跑一趟的时间——握手越少 RTT 越低，网页打开越快。", pro: "Round-Trip Time，数据包从发送到收到确认的完整往返延迟。" },
  { keys: ["CLOSE_WAIT"], term: "TCP CLOSE_WAIT（连接泄漏警报）", kid: "对方已经挂电话说拜拜了，但你的程序忘了把听筒放回座机——堆积说明代码漏关连接！", pro: "被动关闭方收到 FIN 但应用层未调用 `close()` 导致的半关闭状态堆积，常用 `ss -tan` 排查。" },
  { keys: ["TIME_WAIT", "2MSL"], term: "TCP TIME_WAIT / 2MSL", kid: "你主动挂电话后礼貌安静等 2 分钟（2MSL），防最后一句再见丢了、也让网络里迟到的旧回声自然消亡。", pro: "主动关闭方等待 2 倍报文最大生存时间（2MSL）的正常状态，高并发短连接过多时应改用连接池复用。" },
  { keys: ["SYN", "ACK", "FIN"], term: "TCP 标志位（SYN / ACK / FIN）", kid: "打电话的三句暗号：SYN 是“喂听得见吗（建连）”，ACK 是“收到！”，FIN 是“我说完了挂啦（断连）”。", pro: "TCP 报文头控制位，分别驱动三次握手建立连接、确认收到与四次挥手关闭连接。" },
  { keys: ["HPACK"], term: "HPACK（HTTP/2 请求头压缩）", kid: "每次发请求都要重复带一大堆 Cookie/User-Agent 太浪费，双方建个对照表只发短编号就行！", pro: "HTTP/2 专用头部压缩算法，用静态/动态字典表与哈夫曼编码大幅缩减重复 Header 体积。" },
  { keys: ["ETag"], term: "ETag（资源指纹标签）", kid: "给网页和图片贴个内容指纹：下次浏览器来问“变了没”，指纹一样直接回 304 省流量秒开！", pro: "Entity Tag，HTTP 强/弱协商缓存验证器，配合 `If-None-Match` 实现零冗余传输。" },
  { keys: ["ReDoS"], term: "ReDoS（正则回溯卡死攻击）", kid: "写坏的正则表达式遇到恶意长字符串会疯狂走迷宫回溯，一秒把整个单核 CPU 吃满卡死服务！", pro: "Regular Expression Denial of Service，嵌套量词引起灾难性指数回溯的典型安全漏洞。" },
  { keys: ["ACME", "Caddy"], term: "Caddy / ACME（自动 HTTPS 管家）", kid: "不用手动折腾证书续期，Caddy 自动通过 ACME 协议去申请和续签免费 HTTPS 绿锁证书！", pro: "Caddy 反向代理内置 ACME 自动化证书签发协议，极简实现 80/443 自动 HTTPS。" },
  { keys: ["UFW"], term: "UFW（Linux 简易防火墙）", kid: "服务器门口的保安：只放行 80/443 网页和 SSH 端口，把 PostgreSQL/Redis 内部端口严严实实关在门内！", pro: "Uncomplicated Firewall，Ubuntu 防火墙管理工具，线上部署最小暴露面必备。" },
  { keys: ["CI", "CI/CD"], term: "CI / CD（自动化质检流水线）", kid: "每次代码一推上 GitHub，机器人立刻自动跑全部单测和语法检查，红灯拦住坏代码绝不让它上线。", pro: "Continuous Integration / Continuous Deployment，自动化测试、构建与发布工程体系。" },
  { keys: ["Mock", "AsyncMock"], term: "Mock（替身演员测试）", kid: "跑单元测试时请一个“假大模型/假 GitHub 替身”按剧本回话，0 秒跑完、不花一分真实 API 钱！", pro: "在自动化测试中模拟外部依赖行为（异步用 `AsyncMock`），实现离线确定性回归验证。" },
  { keys: ["QPS"], term: "QPS（每秒查询请求数）", kid: "店里每秒钟涌进来多少位客人——用来衡量系统扛不扛得住高并发的核心流量刻度。", pro: "Queries Per Second，后端服务吞吐能力与容量规划核心指标。" },
  { keys: ["P95"], term: "P95（95 分位耗时）", kid: "100 次请求里最慢那 5 次的门槛线——比“平均耗时”更真实，专揪偶尔让用户抓狂的长尾卡顿。", pro: "95% 的请求都在此耗时以内完成，后端核心 SLA 延迟观测指标。" },
  { keys: ["RTO"], term: "RTO（重传超时 / 恢复时间目标）", kid: "网络语境里是 TCP 发包后等不到确认自动重发的倒计时；灾备语境里是服务器挂了后最多允许几分钟把服务彻底救活。", pro: "Retransmission Timeout（TCP 丢包重传超时阈值）或 Recovery Time Objective（灾备演练故障恢复速度 SLA）。" },
  { keys: ["SIGTERM", "SIGKILL"], term: "SIGTERM（礼貌关机）vs SIGKILL（直接拔电）", kid: "SIGTERM 像通知厨师“别接新单，把锅里菜炒完再下班”；SIGKILL 是直接拉闸断电，菜全废了！", pro: "Unix 进程信号：SIGTERM(15) 可捕获用于优雅停机，SIGKILL(9) 内核强制立刻终止进程。" },
  { keys: ["SHA256", "SHA-256"], term: "SHA-256（防撞内容指纹）", kid: "不管一段文字多长，都能算出独一无二的 64 位“身份证指纹”，改一个标点指纹就完全不同！", pro: "安全哈希摘要算法，常用于请求幂等指纹去重、数据完整性校验与签名。" },
  { keys: ["UUID", "UUIDv4"], term: "UUID（全球唯一随机编号）", kid: "不用找数据库排队领号，随手生成一串几乎永远不会和别人撞车的 128 位唯一身份证号。", pro: "Universally Unique Identifier，常用于分布式锁 owner 标识、`trace_id` 与异步 `job_id`。" },
  { keys: ["trace_id"], term: "trace_id（全链路追踪单号）", kid: "给每个请求贴上的“快递单号”，从 FastAPI → Worker → 数据库全程带着它，报错一搜单号全流程现形！", pro: "分布式链路追踪唯一关联 ID，将跨进程日志与 Agent 执行轨迹串联排障。" },

  // ==================== 6. Algorithms & Complexity ====================
  { keys: ["DP"], term: "DP（动态规划）", kid: "把大题拆成重叠小题，拿张小表格把算过的小答案记下来直接抄，绝不傻傻重复递归算两遍！", pro: "Dynamic Programming，利用最优子结构与无后效性，通过状态转移表把指数搜索降至多项式复杂度。" },
  { keys: ["DFS"], term: "DFS（深度优先搜索）", kid: "走迷宫认准一条路一直走到黑，碰壁了再退回上一个路口换条岔路继续探。", pro: "Depth-First Search，基于递归调用栈或显式栈的树/图/回溯遍历算法。" },
  { keys: ["BFS"], term: "BFS（广度优先搜索）", kid: "像往水里丢石子一圈一圈向外扩散：天然最先找到“步数最短”的终点！", pro: "Breadth-First Search，基于 FIFO 队列逐层扩展，无权图最短路径与层序遍历首选。" },
  { keys: ["BST"], term: "BST（二叉搜索树）", kid: "自带排序规矩的树：左边整棵子树都比根小，右边整棵子树都比根大，中序遍历出来刚好从小到大！", pro: "Binary Search Tree，平均 O(log N) 查找；验证时必须传全局 `(lo, hi)` 上下界。" },
  { keys: ["LCA"], term: "LCA（最近公共祖先）", kid: "家谱里找到两个人往上数“最晚分家”的那位共同长辈——树形后序递归面试头号高频题！", pro: "Lowest Common Ancestor（LC 236），后序汇总左右子树信号定位分叉交汇点。" },
  { keys: ["Trie"], term: "Trie（前缀树 / 字典树）", kid: "把相同开头的单词共用同一段树枝存起来，打字自动补全和前缀匹配一步一字母飞快直达！", pro: "Prefix Tree（LC 208），按字符路径分支存储字符串集合，前缀检索复杂度 O(词长)。" },
  { keys: ["DAG"], term: "DAG（有向无环图）", kid: "只能顺着箭头走、绝对不会绕回原点的流程图（比如课程先修关系或任务依赖网）。", pro: "Directed Acyclic Graph，存在合法拓扑排序的充要条件即图中无环。" },
  { keys: ["LIS"], term: "LIS（最长递增子序列）", kid: "从一串数里挑出尽量多按先后顺序严格变大的数（不要求紧挨着）——经典一维 DP 模板。", pro: "Longest Increasing Subsequence（LC 300），DP 为 O(N²)，贪心+二分可优化至 O(N log N)。" },
  { keys: ["LCS"], term: "LCS（最长公共子序列）", kid: "对比两段文本最多能按顺序找出几个共同字符——也是 `git diff` 算代码差异的底层思想！", pro: "Longest Common Subsequence（LC 1143），经典二维 DP 状态转移模型。" },
  { keys: ["CAS"], term: "CAS（比较并交换）", kid: "改值前先瞄一眼“还是不是我刚才看到的旧值”？是就一口气改掉，不是就重试，不用加重量级大锁！", pro: "Compare-And-Swap，无锁并发与乐观锁（版本号校验）的底层原子原语。" },
  { keys: ["TLE"], term: "TLE（运行超时）", kid: "代码逻辑也许没错，但算法复杂度太高（比如 O(N²) 跑 10 万数据）超过判题时间限制了。", pro: "Time Limit Exceeded，提示需用哈希/双指针/二分/堆/DP 降低时间复杂度。" },
  { keys: ["ACM"], term: "ACM 模式（自写输入输出）", kid: "大厂笔试常考模式：不给你现成函数壳子，需要自己用 `sys.stdin` 读数据并 `print` 出答案。", pro: "标准流自解析输入输出判题模式，Python 推荐 `sys.stdin.read().split()` 提速防超时。" },
  { keys: ["O(N²)"], term: "O(N²)（平方级增长）", kid: "数据量翻 10 倍，工作量直接暴涨 100 倍——数据一大就会瞬间卡爆或账单翻天。", pro: "随输入规模 N 呈二次方增长的时间/成本复杂度。" },
  { keys: ["O(1)"], term: "O(1)（一步直达）", kid: "不管屋里有 10 本书还是 100 万本书，伸手 1 步直接拿到，耗时完全不变！", pro: "常数时间复杂度，如哈希表直接按 key 查找或链表头尾指针操作。" },
  { keys: ["O(log N)"], term: "O(log N)（每次砍一半）", kid: "猜数字每次砍掉一半范围：100 万条数据最多只需 20 步就能精准锁死目标！", pro: "对数时间复杂度，典型代表为二分查找、B+Tree 检索与堆插入弹出。" },
  { keys: ["O(N log N)"], term: "O(N log N)（高效排序级）", kid: "工业界最快通用排序速度：比 O(N²) 快几千倍，10 万条数据也能毫秒级排完。", pro: "归并排序、快排平均复杂度及分治/优先队列常见上界。" },

  // ==================== 7. PostgreSQL 16 Deep Internals & Dual-Track DB ====================
  { keys: ["FPW", "Full Page Writes", "full_page_writes"], term: "FPW（全页写防半页撕裂）", kid: "每次 Checkpoint 后第一次改某张数据页，PG 会把整页 8KB 原样拍张照写进 WAL——万一刷盘半路断电把页写劈了，直接贴回整页救命！", pro: "PostgreSQL Full Page Writes，防 8KB 页写入 4KB OS 扇区时断电出现 Torn Page（对应 InnoDB Doublewrite Buffer）。" },
  { keys: ["Doublewrite Buffer", "Doublewrite"], term: "Doublewrite Buffer（InnoDB 双写缓冲）", kid: "MySQL 怕 16KB 数据页刷盘半路断电写坏，先顺手抄一份完整副本到磁盘安全区，再覆写正式数据文件。", pro: "InnoDB 防止半页写损坏（Partial Page Write）的顺序写保护机制，与 PG FPW 解决同一底层问题。" },
  { keys: ["Visibility Map", "可见性映射"], term: "Visibility Map（可见性映射表）", kid: "给每个 8KB 数据页贴个“全员可见”绿勾标签：扫覆盖索引看到绿勾就彻底免回堆表验版本号！", pro: "PostgreSQL 页级位图，标记全页元组对所有事务可见，是实现真正零回表 Index Only Scan 的关键。" },
  { keys: ["Write Skew", "写偏斜"], term: "Write Skew（写偏斜异常）", kid: "两个值班医生同时看排班表都见“有 2 人在岗”，于是两人同时请假，结果诊所空无一人！", pro: "快照隔离（SI）下两并发事务读同一快照并更新互不相交的行导致全局约束破坏，需 `FOR UPDATE` 或 SSI 解决。" },
  { keys: ["SSI", "Serializable Snapshot Isolation"], term: "SSI（可串行化快照隔离）", kid: "PG 最高隔离级的无锁裁判：不堵你读写，但悄悄盯紧依赖环，一发现可能写偏斜立刻报错让其中一方重试！", pro: "PostgreSQL `SERIALIZABLE` 底层实现，通过 SIRead 谓词锁检测读写依赖环，无锁防 Write Skew（报错 40001）。" },
  { keys: ["SIRead"], term: "SIRead（谓词读追踪锁）", kid: "不阻塞任何人、只用来记账的小便签：记录“某事务读过这个区间”，专门用来抓写偏斜闭环。", pro: "PostgreSQL SSI 使用的非阻塞谓词锁，用于追踪事务间 rw-antidependency 冲突。" },
  { keys: ["Shared Buffers", "shared_buffers"], term: "Shared Buffers（PG 共享缓冲池）", kid: "PostgreSQL 放在内存里的高速工作台（相当于 InnoDB 的 Buffer Pool），热数据页先搬进这里再改。", pro: "PostgreSQL 跨后台进程共享的 8KB 数据页内存缓存区（配合 OS Page Cache 组成双层缓存）。" },
  { keys: ["WAL Buffer", "wal_buffers"], term: "WAL Buffer（WAL 内存缓冲区）", kid: "日志真正刷到磁盘 `pg_wal` 前先排队集结的小候车室，攒一小批顺序落盘速度飞快。", pro: "PostgreSQL 内存中暂存待写 `pg_wal` 日志记录的环形缓冲区，提交时按 `synchronous_commit` 刷盘。" },
  { keys: ["Autovacuum", "VACUUM", "VACUUM ANALYZE"], term: "Autovacuum / VACUUM（PG 垃圾清道夫）", kid: "PG 改删数据只贴作废条留在原页里，靠清道夫定期扫走死元组腾空间、更新统计信息并防事务号回卷！", pro: "PostgreSQL 后台自动清理守护进程，回收 Dead Tuples、刷新 Visibility Map/统计信息并推进冻结防 XID Wraparound。" },
  { keys: ["synchronous_commit"], term: "synchronous_commit（PG 刷盘同步档位）", kid: "决定“等你亲眼看到日志刻进硬盘再回成功（`on`）”，还是“写进内存就先回成功省延迟（`off`，极端宕机最多丢毫秒级）”。", pro: "PostgreSQL 事务提交与 WAL 刷盘/备库确认的强弱一致性调节参数（`on` / `off` / `remote_apply` 等）。" },
  { keys: ["wal_level"], term: "wal_level（PG WAL 日志详略级别）", kid: "调高日志记录细致度的档位：`replica` 够做主从和 PITR；开到 `logical` 就能像 Binlog 一样给 Debezium 推变更流！", pro: "PostgreSQL 控制写入 `pg_wal` 信息量的参数（`minimal` / `replica` / `logical`）。" },
  { keys: ["Page LSN"], term: "Page LSN（数据页最新日志邮戳）", kid: "印在每个数据页页眉的“最后一次改写编号”：崩溃恢复时只要页邮戳 ≥ 日志编号，说明早就落盘，直接跳过幂等不重做！", pro: "数据页头部记录的最近一次修改该页的 LSN，用于崩溃恢复时实现幂等 REDO 跳过。" },
  { keys: ["CLOG", "pg_xact"], term: "CLOG / pg_xact（PG 事务状态簿）", kid: "一本极紧凑的 2 比特小册子：记录每个事务号到底「已提交、已回滚还是进行中」，帮 MVCC 判断某行能不能看。", pro: "PostgreSQL Commit Log（存储于 `pg_xact/`），记录全局事务提交状态以支撑无 Undo 链的 MVCC 可见性判断。" },
  { keys: ["Heap Table", "堆表"], term: "Heap Table（PG 堆表存储）", kid: "PG 把完整行数据按空位随手放进无序大仓库（堆表），主键和普通索引全是指向具体货架坐标（`ctid`）的小目录！", pro: "PostgreSQL 默认表存储结构，行按物理页/槽位存储，所有索引均为指向 `ctid` 的二级索引（区别于 InnoDB 聚簇表）。" },
  { keys: ["Heap Fetches"], term: "Heap Fetches（堆表回表次数）", kid: "PG `EXPLAIN` 里看覆盖索引到底纯不纯的照妖镜：数字是 `0` 才算真免回表，太大说明该跑 `VACUUM` 刷绿勾了！", pro: "PostgreSQL Index Only Scan 执行计划指标，统计因 Visibility Map 未置位而不得不回堆表校验 MVCC 的次数。" },
  { keys: ["Index Only Scan"], term: "Index Only Scan（PG 仅索引扫描）", kid: "要查的列全在索引里且页绿勾已打好，扫完索引直接交卷，连堆表大门都不进！", pro: "PostgreSQL 覆盖索引扫描算子，需配合 Visibility Map 才能彻底避免回堆表校验可见性。" },
  { keys: ["HOT 更新", "Heap-Only Tuples"], term: "HOT 更新（同页免改索引优化）", kid: "如果你只改了没建索引的列且当前页还有空位，PG 把新旧版本放同一页用内部小指针连起来，所有二级索引一行都不用改！", pro: "PostgreSQL Heap-Only Tuples，在更新非索引列且同页有空闲空间时跳过索引维护，大幅缓解写放大。" },
  { keys: ["xmin", "xmax"], term: "xmin / xmax（PG 行级出生与死亡编号）", kid: "PG 每行自带的两个隐形章：`xmin` 是诞生事务号，`xmax` 是被删或被新版本取代时的“退休”事务号。", pro: "PostgreSQL 堆表元组头部隐藏系统列，用于 MVCC 多版本可见性判断（无需单独 Undo 链）。" },
  { keys: ["ctid"], term: "ctid（PG 行物理门牌号）", kid: "形如 `(第几页, 第几格)` 的物理货架坐标，PG 的所有 B+Tree/GIN 索引叶子存的都是它。", pro: "PostgreSQL 元组物理位置标识符 `(page_number, tuple_index)`，行更新后新版本会获得新 `ctid`。" },
  { keys: ["pgoutput", "Debezium"], term: "pgoutput / Debezium（PG 逻辑复制 CDC）", kid: "PG 16 原生自带的“流水广播员（`pgoutput`）”配跨库监听插件 Debezium，实时把数据变动流同步给缓存或数据仓库！", pro: "PostgreSQL 原生逻辑复制解码插件与主流开源 CDC 平台，在 `wal_level=logical` 下零侵入捕获行变更。" },
  { keys: ["Canal"], term: "Canal（MySQL Binlog 监听工具）", kid: "假扮成 MySQL 从库去偷听主库 Binlog 流水的监听员，大厂常用来异步删缓存或同步 ES。", pro: "阿里开源的 MySQL Binlog 增量订阅与消费组件（横向对应 PG 逻辑复制 + Debezium）。" },
  { keys: ["asyncpg"], term: "asyncpg（高性能异步 PG 驱动）", kid: "专为 Python `asyncio` 打造的 Cython 级极速 PostgreSQL 驱动，走原生二进制协议，比同步驱动快好几倍！", pro: "基于 PostgreSQL 二进制线协议的高性能纯异步 Python 驱动，常作为 SQLAlchemy 2.0 异步引擎底层。" },
  { keys: ["QueuePool"], term: "QueuePool（数据库连接池）", kid: "提前建好并复用的一排热连接，借完即还，避免每个 HTTP 请求临时握手建连把数据库拖垮。", pro: "SQLAlchemy 默认连接池策略，通过 `pool_size`、`max_overflow`、`pool_pre_ping` 管控连接复用与探活。" },
  { keys: ["fastupdate"], term: "GIN fastupdate（延迟合并缓冲）", kid: "写倒排索引太慢？先扔进门口临时收件箱（Pending List）秒回成功，攒满再批量合并——但收件箱太大时会拖慢查询！", pro: "PostgreSQL GIN 索引默认开启的延迟写入优化，配合 `gin_pending_list_limit` 权衡写吞吐与查延迟。" },
  { keys: ["hnsw.iterative_scan", "iterative_scan"], term: "hnsw.iterative_scan（pgvector 迭代过滤扫描）", kid: "带 `WHERE` 过滤搜向量时怕前 40 个全被筛光？pgvector 0.8+ 开这个开关就会自动继续往外扩圈，直到凑够 Top-K！", pro: "pgvector 0.8+ 提供的迭代图遍历模式（如 `relaxed_order`），彻底缓解 HNSW Post-filtering 召回不足。" },
  { keys: ["Post-filtering", "Pre-filtering"], term: "前置过滤（Pre-filtering）vs 后置过滤（Post-filtering）", kid: "前置过滤是先筛出本仓库的书再找最像的（安全不越权）；后置过滤是全馆找完再删掉别家的（可能删光返空）。", pro: "向量检索结合标量元数据过滤的两种执行策略，多租户隔离与低选择率场景须重点防漏召回与越权。" },
  { keys: ["binlog_format"], term: "binlog_format（MySQL Binlog 记录格式）", kid: "选 `ROW` 就像记「第 5 行余额改成 100」（主从绝不跑偏）；旧 `STATEMENT` 只记 SQL 原文，遇到 `NOW()`/`RAND()` 易不一致。", pro: "MySQL Binlog 日志格式参数（`ROW` / `STATEMENT` / `MIXED`），生产强推 `ROW` 保主从严格一致。" },
  { keys: ["innodb_flush_log_at_trx_commit", "sync_binlog"], term: "MySQL 双 1 配置（刷盘安全参数）", kid: "把 Redo Log 和 Binlog 都调成「每提交一笔立刻 `fsync` 刻盘（双 1）」，换来断电零丢失的金融级底线。", pro: "`innodb_flush_log_at_trx_commit=1` 与 `sync_binlog=1`，MySQL 最高持久化安全配置。" },

  // ==================== 8. Redis, Async & Distributed Deep Dive ====================
  { keys: ["RESP"], term: "RESP（Redis 通信协议）", kid: "Redis 客户端和服务器之间聊天用的超简洁文本格式，人眼都能看懂、机器解析飞快。", pro: "REdis Serialization Protocol，Redis 6.0+ 多线程 I/O 专门并行卸载 Socket 读写与 RESP 解析。" },
  { keys: ["UNLINK"], term: "UNLINK（Redis 异步删大 Key）", kid: "删大 Key 别用同步 `DEL` 卡死主线程！`UNLINK` 先瞬间摘掉名牌，再让后台 BIO 线程慢慢回收内存。", pro: "Redis 非阻塞删除命令，仅 O(1) 断链并将大对象内存释放卸载至后台异步线程。" },
  { keys: ["SLOWLOG"], term: "SLOWLOG（Redis 慢查询日志）", kid: "Redis 抓卡顿凶手的黑匣子：谁执行命令超过几毫秒（比如 `KEYS *` 或大 `HGETALL`），立刻记黑账！", pro: "Redis 内存环形慢命令日志，通过 `SLOWLOG GET` 定位阻塞单线程的元凶命令。" },
  { keys: ["Redis Pipeline"], term: "Redis Pipeline（管道批量打包）", kid: "把 100 条命令装进一个大信封一次性寄出，省掉 99 次网络来回跑腿（RTT），但注意它不是原子事务！", pro: "客户端将多条 Redis 命令打包单次网络往返发送的吞吐优化技术（需原子性须改用 Lua）。" },
  { keys: ["maxmemory-policy", "noeviction"], term: "maxmemory-policy / noeviction（内存淘汰策略）", kid: "内存满了怎么办？队列/锁实例必须配 `noeviction`（宁可报错绝不乱删任务），纯缓存实例配 `allkeys-lfu` 腾位置。", pro: "Redis 实例全局内存驱逐策略，无法按 DB 编号隔离，队列/锁与缓存必须拆分为独立实例。" },
  { keys: ["lfu-decay-time"], term: "lfu-decay-time（LFU 热度衰减）", kid: "防止去年的爆款老数据永远霸占缓存榜首：每隔几分钟把旧访问计数往下折一折，给新热点让路。", pro: "Redis LFU 淘汰算法的计数器时间衰减周期参数，确保访问频次能随时间平滑遗忘。" },
  { keys: ["aof-use-rdb-preamble"], term: "aof-use-rdb-preamble（混合持久化）", kid: "AOF 文件前半截放超紧凑的 RDB 快照、后半截追记最新命令流水——既有 RDB 的秒级重启，又最多只丢 1 秒数据！", pro: "Redis 4.0+ 混合持久化开关，重写 AOF 时写入 RDB 头部 + 增量 AOF 尾部，生产默认推荐开启。" },
  { keys: ["BGSAVE", "BGREWRITEAOF"], term: "BGSAVE / BGREWRITEAOF（后台快照与瘦身）", kid: "主进程 `fork()` 出一个分身在后台悄悄存快照或压缩臃肿日记本，自己继续毫秒级服务线上请求。", pro: "Redis 基于 `fork()` + COW 的非阻塞后台 RDB 持久化与 AOF 日志重写命令。" },
  { keys: ["Page Fault", "缺页中断"], term: "Page Fault（操作系统缺页中断）", kid: "主进程想改共享内存页时，CPU 举手喊内核暂停一下，把那 4KB 复制出一份私有副本再放行——COW 的真实代价来源！", pro: "访问未映射或只读 COW 虚拟内存页时触发的内核中断，写高峰频繁触发会推高延迟与内存占用。" },
  { keys: ["Page Cache"], term: "Page Cache（操作系统页缓存）", kid: "Linux 顺手拿空闲物理内存当硬盘的高速缓存区：Kafka 和 PG 顺序读写飞快都深度沾它的光！", pro: "Linux 内核在内存中缓存磁盘文件页的机制，大幅减少物理磁盘 I/O 并支撑零拷贝传输。" },
  { keys: ["sendfile", "零拷贝"], term: "sendfile / 零拷贝（Zero-Copy）", kid: "送快递不用先搬进客厅拆箱再重新打包出门，直接从仓库传送带直发卡车（网卡），省掉一半 CPU 搬砖！", pro: "通过 `sendfile`/`mmap` 绕过内核态与用户态间的冗余数据拷贝，是 Kafka 百万吞吐核心支柱之一。" },
  { keys: ["Singleflight"], term: "Singleflight（并发合并防击穿）", kid: "同一毫秒 500 个人同时来查同一个过期热点，只放 1 个人去查库，剩下 499 个人原地等他带回同一份结果！", pro: "请求归并（Request Coalescing）模式，将同 Key 并发穿透合并为单次后端回源，专治缓存击穿。" },
  { keys: ["Cache-Aside"], term: "Cache-Aside（旁路缓存模式）", kid: "读时先查缓存没有再查库回填；写时「先改数据库，再删缓存」——全行业最稳妥的缓存读写套路。", pro: "应用程序显式管理缓存与数据库的经典模式，优先删除而非覆盖缓存以缩小并发脏写窗口。" },
  { keys: ["TOCTOU"], term: "TOCTOU（先查后用竞态洞）", kid: "你刚查完“屋里没人”准备锁门，就在迈步那一毫秒别人已经溜进去了——高并发下 `SELECT` 再 `INSERT` 必翻车！", pro: "Time-of-Check to Time-of-Use 竞态条件，必须用原子原语（`SET NX` / DB `UNIQUE` / CAS）根治。" },
  { keys: ["Watchdog", "看门狗"], term: "Watchdog（分布式锁自动续期）", kid: "任务还没干完怕锁提前过期？留个小助手每隔 `TTL/3` 帮你给门锁续命；万一你宕机小助手同步下线，锁仍能自动释放！", pro: "分布式锁后台周期续租机制（如 Redisson Watchdog / asyncio 续期协程），防长任务锁提前失效。" },
  { keys: ["Redlock"], term: "Redlock（多节点 Redis 锁算法）", kid: "向 5 台独立 Redis 同时抢锁，抢到 3 台以上才算赢——但在长时间 GC 停顿或系统时钟跳变下仍有争议，金融强一致别迷信它。", pro: "Redis 官方提出的多独立节点分布式锁算法，因依赖物理时钟与同步假设常被要求结合 Fencing Token 或改用 etcd。" },
  { keys: ["Fencing Token"], term: "Fencing Token（单调递增栅栏令牌）", kid: "每拿一次锁发一个递增排队号（33、34）：就算卡顿的 33 号醒来乱写，数据库一眼认出“已有 34 号来过”直接拒收！", pro: "单调递增锁版本号，由下游存储校验拒绝 `token <= last_token` 的迟到写入，彻底封死丢锁脏写。" },
  { keys: ["Retry Budget", "重试预算"], term: "Retry Budget（重试流量预算）", kid: "给全站重试设条硬红线（比如额外重试最多占正常流量的 10%）：超过就立刻停手，绝不越重试越雪崩！", pro: "限制单位时间内重试请求占比的稳定性护栏，与熔断器配合防止故障期重试风暴击垮上游。" },
  { keys: ["Circuit Breaker", "熔断器"], term: "Circuit Breaker（熔断器 / 空气开关）", kid: "上游连续报错超标时像家里电闸一样“啪”地跳闸，直接走快速降级不再傻等超时，过会儿再半开试探恢复。", pro: "三态（Closed/Open/Half-Open）容错模式，隔离慢依赖与雪崩故障并保护自身线程/协程池。" },
  { keys: ["Full Jitter"], term: "Full Jitter（全随机抖动退避）", kid: "指数退避时在 `[0, min(cap, base * 2^attempt)]` 里完全随机挑等待秒数，把千人齐步重试彻底打散！", pro: "AWS 推荐的最佳退避抖动公式，最大限度压低并发故障恢复期的重试波峰。" },
  { keys: ["DLQ", "Dead Letter Queue", "死信队列"], term: "DLQ（死信队列）", kid: "重试 3 次还是彻底搞不定的“疑难毒丸单”，别让它堵死主队列，先挪进专门的隔离箱等人工复盘！", pro: "Dead Letter Queue，承接超过最大重试次数或格式损坏消息的隔离队列，防毒丸消息阻塞消费。" },
  { keys: ["Last-Event-ID"], term: "Last-Event-ID（SSE 断点续传书签）", kid: "看直播断网重连时，浏览器自动把上次看到的最后一条编号递给服务器，让它只补发漏掉的那几条！", pro: "SSE 规范原生重连请求头，配合 Redis Stream / DB 事件表实现无损断线续推。" },
  { keys: ["StreamingResponse"], term: "StreamingResponse（FastAPI 流式响应）", kid: "不等整顿饭全炒完才端桌，炒好一道 `yield` 一道实时推给浏览器，SSE 直播全靠它！", pro: "FastAPI/Starlette 异步生成器流式响应类，用于 SSE 事件流与大文件低内存分块传输。" },
  { keys: ["TaskGroup", "asyncio.TaskGroup"], term: "asyncio.TaskGroup（结构化并发组）", kid: "Python 3.11+ 的“连坐小分队”：把几个协程打包一起跑，只要一人出异常立刻帮其余队友收尾取消，绝不留孤儿任务！", pro: "Python 3.11+ 结构化并发上下文管理器，自动等待全部子任务完成并统一传播 `ExceptionGroup`。" },
  { keys: ["ProcessPoolExecutor"], term: "ProcessPoolExecutor（多进程计算池）", kid: "Python 纯计算撞上 GIL 锁单核干瞪眼？直接开几个独立进程各拿各的钢笔，真正跑满多核 CPU！", pro: "Python `concurrent.futures` 多进程执行池，用于绕开 GIL 并行处理纯 Python CPU 密集计算。" },
  { keys: ["EVALSHA"], term: "EVALSHA（Redis 缓存脚本执行）", kid: "别每次发请求都把几十行 Lua 源码重传一遍，先存进 Redis 拿个 SHA 指纹，以后只发 40 字节指纹省带宽提速！", pro: "按脚本 SHA1 摘要直接执行已缓存 Lua 脚本的 Redis 命令，高频限流/锁场景必备优化。" },
  { keys: ["Striped Lock", "分段锁"], term: "Striped Lock（哈希分段锁）", kid: "1000 个用户抢 1 把大锁太堵？按用户 ID 哈希分到 64 把独立小锁上，吞吐瞬间翻几十倍！", pro: "通过哈希槽位将单把全局粗粒度锁拆分为多把细粒度锁，大幅降低高并发锁竞争。" },
  { keys: ["GC STW", "STW"], term: "GC STW（垃圾回收全局停顿）", kid: "内存大扫除时喊一声“全体木头人定住别动”——停顿太久可能导致分布式锁偷偷过期引发双写事故！", pro: "Stop-The-World，垃圾回收期间暂停应用线程的阶段，是分布式锁超时失效的经典诱因。" },

  // ==================== 9. LLM, Agent, RAG & Evaluation Deep Dive ====================
  { keys: ["NLI"], term: "NLI（自然语言推理验真）", kid: "给裁判模型看「原始证据」和「AI 写的结论」，让它精准判三选一：完全支持（蕴含）、自相矛盾、还是没提过！", pro: "Natural Language Inference，常用于自动化检测 RAG 回答忠实度（Faithfulness）与幻觉矛盾。" },
  { keys: ["SFT"], term: "SFT（监督微调）", kid: "给大模型看几千道高质量“标准提问 + 规范答题”范文，教它学会特定行业格式与口吻。", pro: "Supervised Fine-Tuning，在预训练底座模型上使用标注指令对进行有监督继续训练的阶段。" },
  { keys: ["DPO"], term: "DPO（直接偏好优化）", kid: "不用复杂强化学习奖励模型，直接把「好回答 vs 差回答」成对喂给模型，让它更偏向人类喜欢的风格！", pro: "Direct Preference Optimization，替代传统 PPO/RLHF、直接基于偏好对优化策略模型的对齐算法。" },
  { keys: ["RLHF"], term: "RLHF（基于人类反馈的强化学习）", kid: "先请人类给 AI 回答打分练出裁判模型，再让 AI 反复做题讨好裁判，变得更安全、听话、有帮助。", pro: "Reinforcement Learning from Human Feedback，大模型价值观与指令遵循对齐的经典训练范式。" },
  { keys: ["CoT", "Chain-of-Thought"], term: "CoT（思维链推理）", kid: "不逼 AI 一秒蹦出最终答案，而是让它像做数学大题一样先把中间草稿步骤一步步写出来，准确率暴涨！", pro: "Chain-of-Thought Prompting，引导大模型生成显式中间推理步骤以提升复杂逻辑与多跳问题表现。" },
  { keys: ["Context Window"], term: "Context Window（上下文窗口）", kid: "大模型一次答题桌面上最多能摊开多少页草稿纸（Token 上限）；摊太满既贵又容易看花眼（Context Rot）。", pro: "LLM 单次前向推理可容纳的输入与输出总 Token 容量上限。" },
  { keys: ["Temperature"], term: "Temperature（采样温度）", kid: "控制 AI “天马行空”程度的旋钮：分诊、代码和 JSON 提取调低（`0~0.2`）求稳重一致，写故事才调高！", pro: "Softmax 采样缩放超参数，值越低输出越确定保守，值越高词分布越平坦发散。" },
  { keys: ["Top-P", "Nucleus Sampling"], term: "Top-P（核采样）", kid: "只从概率加起来刚好占前 P（如 90%）的那批最靠谱候选词里抽签，自动砍掉离谱胡言乱语的冷门词。", pro: "Nucleus Sampling，动态截断累积概率超过阈值 P 的长尾低概率 Token 候选集。" },
  { keys: ["Hallucination", "幻觉"], term: "Hallucination（大模型幻觉）", kid: "AI 没查到真证据却自信满满编造出一个根本不存在的 Issue 编号或报错原因——必须靠引用白名单强拦截！", pro: "LLM 生成与事实或检索上下文不符、凭空捏造信息的现象，生产需用 RAG + 白名单门禁治理。" },
  { keys: ["引用白名单", "Grounding"], term: "引用白名单强校验（Grounding）", kid: "AI 结论里引用的每一个 Issue 编号，程序都会用内存候选集合硬核对一遍：编造的号当场拦截并降级人工！", pro: "Closed-World Citation Grounding，验证模型输出引用是否 100% 落在当次检索候选白名单内的确定性防幻觉门禁。" },
  { keys: ["Cohen's Kappa"], term: "Cohen's Kappa（一致性校正系数）", kid: "两个裁判给同一批题打分，扣除“瞎蒙碰巧一致”的运气成分后，衡量他俩到底有多默契（一般需 > 0.7）！", pro: "衡量分类标注者间（或 LLM Judge 与人工专家间）超出随机一致水平的一致性统计指标。" },
  { keys: ["Spearman"], term: "Spearman（秩相关系数）", kid: "不纠结绝对打分差几分，只看裁判给 100 个答案排出的“从好到坏名次顺序”和人类专家吻不吻合！", pro: "Spearman's Rank Correlation，衡量两组连续/等级评分单调排序一致性的非参数统计指标。" },
  { keys: ["Ablation", "消融实验"], term: "Ablation（消融实验 / 控制变量对照）", kid: "像做科学实验一样每次只加或拆掉一个模块（如加向量、加 Rerank），拿真数据证明每一步改动到底涨了多少分！", pro: "通过逐项增删系统组件并在同一时间切分评测集上量化 Recall/MRR/NDCG 增益的科学实验方法。" },
  { keys: ["Context Recall"], term: "Context Recall（上下文召回率）", kid: "标准答案里需要用到的关键证据，你的检索系统到底有没有全都翻出来递给大模型？", pro: "RAGAS 检索侧核心指标，衡量检索上下文覆盖标准参考答案所需事实支撑的比例。" },
  { keys: ["Answer Relevancy"], term: "Answer Relevancy（答案相关性）", kid: "AI 写了一大段话，到底是在正面回答用户的核心问题，还是答非所问扯了一堆废话？", pro: "RAGAS 生成侧指标，衡量模型回答对原始用户提问的紧扣程度与信息有效度。" },
  { keys: ["Dify"], term: "Dify（低代码 AI 编排平台）", kid: "拖拖拽拽就能搭 AI 工作流的可视化平台，适合业务快速原型，但深度定制状态机与精细评测时自研更可控。", pro: "主流开源 LLMOps 与可视化工作流编排平台，面试常与自研受控 FSM Agent / LangGraph 横向对比。" },
  { keys: ["hybrid_rules"], term: "mode=hybrid_rules（无 LLM 规则降级模式）", kid: "大模型超时、限流或预算花光时，IssueLens 自动切到“纯混合检索 + 确定性规则”秒级保底输出，服务永不白屏！", pro: "IssueLens 生产级无 LLM 确定性降级路径，保留三路检索与规则证据返回并标记人工复核。" },

  // ==================== 10. Python, Network, Security & Linux Ops Deep Dive ====================
  { keys: ["BaseHTTPMiddleware"], term: "BaseHTTPMiddleware（Starlette 包装中间件）", kid: "写法简单但暗藏隐患的中间件基类：内部会起子任务并缓冲流式响应，容易搞丢 `ContextVar` 或卡住 SSE，生产推荐纯 ASGI 中间件！", pro: "Starlette 便捷中间件基类，存在流式缓冲与子任务上下文隔离陷阱，高并发/SSE 场景建议手写纯 ASGI 协议中间件。" },
  { keys: ["WSGI"], term: "WSGI（传统同步 Python Web 网关规范）", kid: "Flask/Django 老时代的“一问一答同步接待员”，不支持 `async/await` 和长连接流式推流，已被 ASGI 接棒。", pro: "Web Server Gateway Interface，同步阻塞式 Python Web 服务器标准（如 Gunicorn 同步 Worker）。" },
  { keys: ["uvloop"], term: "uvloop（Cython 高速事件循环）", kid: "给 Python `asyncio` 换上的 C 语言 `libuv` 涡轮发动机，Uvicorn 生产默认用它把吞吐再拉高一截！", pro: "基于 `libuv` 的超高速 `asyncio` 事件循环替代实现，Uvicorn 标准生产加速组件。" },
  { keys: ["CORS"], term: "CORS（跨域资源共享）", kid: "浏览器保护用户的门禁：前端网站想调另一个域名的后端接口，必须后端明确回发允许白名单头，否则浏览器当场拦下！", pro: "Cross-Origin Resource Sharing，通过 `Access-Control-Allow-Origin` 等响应头控制的浏览器同源策略放行机制。" },
  { keys: ["CSRF"], term: "CSRF（跨站请求伪造）", kid: "坏网站趁你登录着银行没退出，偷偷诱骗浏览器自动带着 Cookie 发一笔转账请求——靠 `SameSite` Cookie 或 CSRF Token 防御！", pro: "Cross-Site Request Forgery，利用浏览器自动附带凭证的特性冒充用户发起非本意状态变更攻击。" },
  { keys: ["XSS"], term: "XSS（跨站脚本注入）", kid: "黑客在帖子正文里藏一段 `<script>` 恶意代码，如果前端直接 `innerHTML` 裸渲染就会在受害者浏览器里偷走凭证！", pro: "Cross-Site Scripting，未对不可信输入做转义/净化导致恶意脚本在用户页面执行的经典前端安全漏洞。" },
  { keys: ["SSRF"], term: "SSRF（服务端请求伪造）", kid: "骗你的后端服务器去替黑客访问内网地址（如 `169.254.169.254` 云元数据或内网 Redis）——对外发 URL 必做白名单和私网 IP 拦截！", pro: "Server-Side Request Forgery，诱导服务端向非预期内网/本地服务发起请求的高危漏洞。" },
  { keys: ["X-Forwarded-For"], term: "X-Forwarded-For（代理透传来源 IP）", kid: "经过反向代理后后端看到的连接 IP 变成了代理自己，真实用户 IP 写在这个头里——但**绝不能轻信最左侧客户端可伪造的值**！", pro: "记录请求链路客户端与各级代理 IP 的 HTTP 头，防限流绕过必须仅信任紧邻可信代理追加的右侧 IP。" },
  { keys: ["X-Accel-Buffering"], term: "X-Accel-Buffering（关闭 Nginx 响应缓冲）", kid: "后端给 Nginx 贴的“加急免检条”：设为 `no` 就别把我的 SSE 流式吐字攒在缓冲区里，来一行立刻发给用户！", pro: "Nginx 专有响应头，`X-Accel-Buffering: no` 指示反代禁用单请求响应缓冲以保障 SSE 低延迟。" },
  { keys: ["flush_interval"], term: "flush_interval（Caddy 刷流间隔）", kid: "Caddy 反向代理里设为 `-1`，意思就是“收到后端一个字立刻原样冲刷给浏览器”，SSE 丝滑打字机必备！", pro: "Caddy `reverse_proxy` 指令参数，设为 `-1` 禁用响应缓冲实现零延迟流式转发。" },
  { keys: ["TLS-ALPN-01", "HTTP-01"], term: "ACME 域名验权（HTTP-01 / TLS-ALPN-01）", kid: "Let's Encrypt 发免费 HTTPS 证书前考你“这域名真归你吗”的两种方式：分别通过 80 端口放暗号文件，或 443 端口 TLS 握手直接验暗号！", pro: "ACME 协议自动签发 TLS 证书的两种常用质询方式，Caddy 内置双方式自动续签。" },
  { keys: ["DOCKER-USER", "iptables"], term: "iptables / DOCKER-USER 链（Docker 防火墙陷阱）", kid: "Docker 映射端口会直接插队改 Linux `iptables` 绕过 UFW 门卫！要么只绑 `127.0.0.1`、要么在 `DOCKER-USER` 链加规则守门！", pro: "Linux 内核包过滤框架；Docker 自动注入 `NAT/DOCKER` 规则优先级高于 UFW，外部暴露端口需格外设防。" },
  { keys: ["musl", "glibc"], term: "glibc vs musl（Linux C 运行库）", kid: "普通 Debian/Ubuntu 镜像用 `glibc` 能秒装现成 Python 轮子（wheel）；Alpine 镜像用轻量 `musl`，装科学计算/Rust 包时常被迫从头编译慢到怀疑人生！", pro: "两大 Linux C 标准库实现；Python `manylinux` 预编译 wheel 依赖 `glibc`，故生产常用 `python:3.12-slim` 而非 Alpine。" },
  { keys: ["logrotate"], term: "logrotate（日志自动切割轮转）", kid: "怕单个日志文件长到几十 GB 撑爆硬盘？它每天自动打包压缩旧日志、删掉过期老档，并通知进程重新打开新文件！", pro: "Linux 日志轮转守护工具，配合 `SIGUSR1`/`SIGHUP` 或 `copytruncate` 防止日志占满磁盘与句柄泄漏。" },
  { keys: ["SIGUSR1", "SIGHUP"], term: "SIGUSR1 / SIGHUP（热重载与重开日志信号）", kid: "不关停服务、不断掉用户连接，轻轻拍一下进程肩膀让它重新加载配置或切到新的日志文件！", pro: "Unix 进程控制信号，常用于 Nginx/Caddy 平滑重载配置或配合 `logrotate` 释放旧日志 fd。" },
  { keys: ["NTP"], term: "NTP（网络时间同步协议）", kid: "定期帮服务器对表的时钟服务；注意它可能把挂钟时间往回拨几毫秒，所以测耗时和限流必须用单调递增的 `time.monotonic()`！", pro: "Network Time Protocol，墙钟同步可能导致 `time.time()` 跳变或回拨，计时与限流应改用单调时钟。" },
  { keys: ["fail2ban"], term: "fail2ban（防暴力破解守卫）", kid: "盯着 SSH 登录日志的门卫：谁几分钟内连续输错 5 次密码，立刻把他 IP 拉进防火墙小黑屋封禁！", pro: "基于日志模式自动动态更新防火墙规则拦截 SSH/HTTP 暴力扫描的轻量安全工具。" },
  { keys: ["Keep-Alive"], term: "HTTP Keep-Alive（长连接复用）", kid: "打完一通电话先别挂机，下一句话直接顺着同一条线说，省掉反复三次握手和 TLS 加密的耗时与 `TIME_WAIT` 堆积！", pro: "HTTP/1.1 默认开启的 TCP 连接复用机制，配合 `httpx.AsyncClient` 连接池显著降低延迟与端口消耗。" },
  { keys: ["BBR"], term: "BBR（Google 拥塞控制算法）", kid: "老算法一丢包就吓得把网速砍半；BBR 会实时测出真实带宽和最小延迟，在公网轻微丢包下依然稳稳跑满高速！", pro: "Bottleneck Bandwidth and Round-trip propagation time，基于带宽与 RTT 建模的现代 TCP 拥塞控制算法。" },
  { keys: ["SACK"], term: "SACK（选择性确认重传）", kid: "寄了 10 个包裹只丢了第 3 个，收件人明确回信“除了第 3 个全到了”，快递员只补寄第 3 个不用重寄 8 个！", pro: "Selective Acknowledgment，TCP 扩展选项，允许接收方精确告知已乱序收到的区间以减少无效重传。" },
  { keys: ["Nagle"], term: "Nagle 算法（小包攒大包）", kid: "怕网线里飘满 1 字节小碎包浪费头部，默认攒一攒再发——但对低延迟流式/RPC 会引入 40ms 延迟，常需 `TCP_NODELAY` 关闭！", pro: "合并小载荷 TCP 分段的经典拥塞优化算法，与延迟确认（Delayed ACK）叠加易触发 40ms 延迟毛刺。" },
  { keys: ["MTU", "MSS"], term: "MTU / MSS（单包最大尺寸）", kid: "公路限高 1500 字节（MTU），去掉车头（IP/TCP 头 40 字节）后，每趟车厢最多装 1460 字节货（MSS），超重就得半路拆箱！", pro: "Maximum Transmission Unit（链路层最大帧载荷）与 Maximum Segment Size（TCP 单段最大应用数据）。" },
  { keys: ["SNI"], term: "SNI（TLS 域名明牌）", kid: "一台服务器托管 10 个 HTTPS 网站，浏览器在 TLS 握手开头先报出“我要找 A 网站”，服务器才知道该亮哪张证书！", pro: "Server Name Indication，TLS ClientHello 扩展字段，支撑单 IP 多域名 HTTPS 虚拟主机。" },
  { keys: ["HSTS"], term: "HSTS（强制 HTTPS 铁令）", kid: "网站告诉浏览器“未来一年不管用户手滑打没打 `http://`，都直接强制走加密 HTTPS”，堵死降级劫持！", pro: "HTTP Strict Transport Security 响应头，防止 SSL Stripping 中间人降级攻击。" },
  { keys: ["0-RTT"], term: "TLS 1.3 0-RTT（零往返复用）", kid: "老熟客进门连暗号都不用等回应，第一句话顺手把业务请求一起带进来——但有被坏人截获重放的风险，只限安全只读请求！", pro: "TLS 1.3 Early Data 恢复机制，缩短首包延迟但不具备天然抗重放性，严禁用于非幂等写操作。" },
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
    return /^[A-Za-z0-9_@+().\-\/\s]+$/.test(k) ? `(?<![A-Za-z0-9_])${esc}(?![A-Za-z0-9_])` : esc;
  }).join("|"),
  "gi"
);

// Note: inline <code> is handled explicitly (only <pre> code blocks are skipped!)
const SKIP_TAGS = new Set([
  "PRE",
  "CODE",
  "BUTTON",
  "SUMMARY",
  "A",
  "H1",
  "H2",
  "SCRIPT",
  "STYLE",
  "TEXTAREA",
  "INPUT",
  "SELECT",
  "SVG",
]);

const SCOPE_SELECTOR = [
  ".feynman-kid-body",
  ".feynman-tiny-body",
  ".tldr-text",
  ".takeaways-list li",
  ".interview-std-list li",
  ".story-text",
  ".kp-step-card",
  ".compare-table td",
  ".compare-table th",
  ".math-steps li",
  ".math-conclusion",
  ".anchor-box",
  ".diff-why",
  ".boss-tier-card",
  ".qa-card",
  ".ht-intuition",
  ".ht-step-narration",
  ".ht-linenotes-list li",
  ".ht-pitfall-list li",
].join(", ");

/**
 * Safely underline the first occurrence per logical card/block of every known glossary term
 * (including inline `<code>WAL</code>` badges while never touching `<pre>` code blocks!).
 */
export function annotateGlossaryInContainer(rootEl) {
  if (!rootEl) return;
  const scopes = rootEl.querySelectorAll(SCOPE_SELECTOR);
  scopes.forEach((scope) => {
    const seenTerms = new Set();

    // 1. Annotate standalone inline `<code>` tags (outside <pre>) whose text matches a glossary term!
    scope.querySelectorAll("code").forEach((codeEl) => {
      if (codeEl.closest("pre") || codeEl.classList.contains("gloss-term")) return;
      const raw = (codeEl.textContent || "").trim();
      if (!raw || raw.length > 42) return;
      const direct = KEY_MAP.get(raw.toLowerCase());
      if (direct) {
        seenTerms.add(direct.term);
        codeEl.classList.add("gloss-term", "gloss-code");
        codeEl.dataset.glossKey = raw.toLowerCase();
        codeEl.setAttribute("tabindex", "0");
        codeEl.setAttribute("role", "button");
        codeEl.setAttribute("aria-label", `${raw}：悬停或点击查看大白话注释`);
        return;
      }
      // Also match a single clear glossary term embedded inside a short inline code phrase (e.g. `WAL（预写日志）` or `InnoDB RR`)
      TERM_PATTERN.lastIndex = 0;
      const m = TERM_PATTERN.exec(raw);
      if (m) {
        const matchedKey = m[0].toLowerCase();
        const entry = KEY_MAP.get(matchedKey);
        if (entry && !seenTerms.has(entry.term)) {
          seenTerms.add(entry.term);
          codeEl.classList.add("gloss-term", "gloss-code");
          codeEl.dataset.glossKey = matchedKey;
          codeEl.setAttribute("tabindex", "0");
          codeEl.setAttribute("role", "button");
          codeEl.setAttribute("aria-label", `${m[0]}：悬停或点击查看大白话注释`);
        }
      }
    });

    // 2. Walk prose text nodes (preserving headings h1/h2, buttons, links, code/pre)
    const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        let p = node.parentElement;
        while (p && p !== scope) {
          if (SKIP_TAGS.has(p.tagName) || p.classList.contains("gloss-term") || p.classList.contains("math-inline")) {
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
        btn.setAttribute("aria-label", `${raw}：悬停或点击查看大白话注释`);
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
 * Mount one shared, mobile-safe floating glossary popover:
 * - Instant hover tooltip on desktop (mouseover / mouseout + keyboard focusin)
 * - Tap-to-toggle on mobile & click-to-pin on desktop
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
        <span class="gp-tag mono">术语白话注释</span>
      </div>
      <p class="gp-kid">${escapeHtml(entry.kid)}</p>
      <p class="gp-pro"><strong>工程正名：</strong>${escapeHtml(entry.pro)}</p>
    `;
    pop.hidden = false;

    const r = anchor.getBoundingClientRect();
    const vw = document.documentElement.clientWidth || window.innerWidth;
    const vh = window.innerHeight;
    const pw = Math.min(340, vw - 24);
    pop.style.width = `${pw}px`;
    const ph = pop.offsetHeight || 135;

    let left = r.left + r.width / 2 - pw / 2;
    left = Math.max(12, Math.min(vw - pw - 12, left));
    let top = r.bottom + 8;
    if (top + ph > vh - 12 && r.top - ph - 8 > 12) {
      top = r.top - ph - 8;
    }
    pop.style.left = `${Math.round(left)}px`;
    pop.style.top = `${Math.round(top)}px`;
  };

  // Standard bubbling mouseover/mouseout for ultra-reliable desktop hover tooltips
  document.addEventListener("mouseover", (e) => {
    const termEl = e.target?.closest?.(".gloss-term");
    if (termEl) {
      if (termEl !== activeAnchor) pinnedByClick = false;
      showFor(termEl);
    }
  });

  document.addEventListener("mouseout", (e) => {
    const termEl = e.target?.closest?.(".gloss-term");
    if (!termEl || termEl !== activeAnchor || pinnedByClick) return;
    const rel = e.relatedTarget;
    if (rel && (termEl.contains(rel) || pop.contains(rel))) return;
    hideTimer = setTimeout(hide, 180);
  });

  pop.addEventListener("mouseenter", () => clearTimeout(hideTimer));
  pop.addEventListener("mouseleave", () => {
    if (!pinnedByClick) hideTimer = setTimeout(hide, 160);
  });

  // Keyboard accessibility (Tab focus shows tooltip)
  document.addEventListener("focusin", (e) => {
    const termEl = e.target?.closest?.(".gloss-term");
    if (termEl) showFor(termEl);
  });
  document.addEventListener("focusout", (e) => {
    const termEl = e.target?.closest?.(".gloss-term");
    if (termEl && termEl === activeAnchor && !pinnedByClick) {
      hideTimer = setTimeout(hide, 140);
    }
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
