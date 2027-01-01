"""
Exam-aligned `coreTakeaways` (本节必背重点) for the 41 existing W01–W04 V11_MASTER_NOTES entries.
Ensures every single Tier-1/2/3 interviewTree keyPoint is explicitly highlighted and taught
before the user starts an Antigravity 3-round grilling session.
"""

from __future__ import annotations

V11_CORE_TAKEAWAYS: dict[str, list[str]] = {
    "1.1.2": [
        "**运行时不强校验**：CPython 仅把类型注解存进 `__annotations__`；真正拦截靠开发期 `mypy / pyright` 静态检查，以及接口边界的 Pydantic / FastAPI 运行时校验。",
        "**`Literal` vs `StrEnum`**：局部 2–4 个开关用轻量 `Literal`，跨模块复用的状态机用 `str, Enum`（Python 3.11+ `StrEnum`），可直接 JSON 序列化并与字符串比较。",
        "**可变默认参数陷阱**：函数默认参数只在 `def` 定义期求值一次并挂在 `__defaults__` 上跨调用共享，必须改用 `items: list[int] | None = None` 在函数内初始化。",
    ],
    "1.1.3": [
        "**四层单向依赖（DAG）**：严格遵守 `api → service → db`（均可读 `core`），实现 HTTP 接口 / ARQ Worker / 离线评测多入口复用与单测 Mock 解耦，边界清晰无循环导入。",
        "**事务边界收敛在 `service`**：单次业务常跨多张表写入，`db` 层只做 `add/flush` 拿自增 ID 绝不擅自 `commit`，由外层 `service` 统一提交/回滚保障原子性。",
        "**根治循环导入**：跨层共享 DTO 抽离到独立 `schemas/models` 公共层；仅用于类型注解的互引使用 `if TYPE_CHECKING:` 延迟解析。",
    ],
    "1.1.4": [
        "**`pydantic-settings` 集中配置**：启动期 **Fail-Fast** 强校验防半夜崩盘、自动把字符串环境变量转为 `int/bool`，遵循「系统环境变量 > `.env` > 默认值」优先级。",
        "**密钥泄露应急铁律**：把 `.env` 推到公开仓库后，仅靠新 commit 删除远远不够（Git 历史永久可见），必须**第一步立刻吊销并轮换旧密钥**，第二步再清洗历史并核查 `.gitignore`。",
        "**`SecretStr` 防日志泄密**：用 `SecretStr` 包装敏感 Key，`repr/str`/日志打印自动脱敏显示为 `**********`，仅在真正传给 SDK 时显式调用 `.get_secret_value()`。",
    ],
    "1.2.1": [
        "**参数自动路由原理**：FastAPI 用 `inspect` 读取函数签名与类型注解——路径模板占位符解析为 Path、`BaseModel` 子类解析为 Body、其余标量解析为 Query，并基于 JSON Schema 自动生成 OpenAPI 文档。",
        "**`response_model` 双重护城河**：既是输出字段**白名单脱敏裁剪**（防密码/内部字段外泄），也是响应契约校验（防后端吐脏数据），且支持 `from_attributes=True` 自动转换 ORM 对象。",
        "**`Depends` + `yield` 生命周期**：即使接口内抛异常，`finally` 块也一定会执行，可在 `except` 中显式 `rollback()` 并在 `finally` 关闭连接；注意 `StreamingResponse` 下需防止流未结束时会话提前关闭。",
    ],
    "1.2.3": [
        "**`revert` vs `reset` 铁律**：`revert` 新增一条反向提交不改写历史，`reset` 会回拨指针改写历史——公共主干（`main`）永远只能用 `revert`。",
        "**`merge` vs `rebase`**：`merge` 保留分叉拓扑，`rebase` 重放提交生成全新 commit hash；只可在个人未共享分支用 `rebase`，公共分支强行 rebase 会导致协作者历史分裂与重复冲突。",
        "**误删救命稻草**：`git reflog` 记录了本地所有 HEAD 移动轨迹，Git 对象在 GC 前仍留在 `.git/objects` 中，找到目标 hash 后 `git reset --hard` 或 `git checkout` 即可完整救回。",
    ],
    "1.3.1": [
        "**HTTP 幂等定义与方法区分**：幂等指同一请求发 1 次与发 N 次服务端最终状态一致——`GET` 安全且幂等、`PUT` 全量覆盖幂等、`POST` 默认非幂等。",
        "**GET vs POST 安全性真相**：两者在传输层同样明文，POST 并不比 GET 更安全（加密全靠 HTTPS/TLS）；GET 的真实风险是参数暴露在 URL 中并落入浏览器历史与网关访问日志。",
        "**POST 幂等三道防线**：客户端/服务端生成唯一幂等键或业务指纹，入口用 **Redis `SET NX EX`** 拦截并发窗口，底层用数据库 `UNIQUE` 唯一约束兜底。",
    ],
    "1.3.2": [
        "**4xx 精准语义**：`401` 未认证（不知道你是谁）、`403` 无权限（知道是谁但不让进）、`400` 语法/JSON 格式损坏、`422` 语义或 Pydantic Schema 校验失败。",
        "**502 vs 504 排障分水岭**：`502 Bad Gateway` 意味着上游进程崩溃/OOM 重启或连接被拒（先查崩溃日志）；`504 Gateway Timeout` 意味着上游活着但响应超时（先查慢 SQL 与外部阻塞）。",
        "**504 重试致命误区**：`504` 不等于服务端没执行，后端可能已经落库或发出评论；非幂等 POST 收到 504 严禁盲目重试，必须配合 `Idempotency-Key` 去重。",
    ],
    "1.3.3": [
        "**`httpx` 分段超时与连接复用**：必须精细拆分 `pool`（等池空位）、`connect`（TCP/TLS 握手）、`read`（等服务端吐字节）超时，并复用全局 `AsyncClient` 开启 Keep-Alive 防 `TIME_WAIT` 与 fd 耗尽。",
        "**游标分页 + 增量同步**：`OFFSET` 分页遇新增会重复、遇删除会漏数据，且 GitHub Search API 有 1000 条上限与深分页 422；正解是跟随 `Link: rel='next'` 游标并按 `since=<ISO8601>` + `ON CONFLICT DO UPDATE` 增量同步。",
        "**分级重试铁律**：`400/401/404/422` 快速失败；`429` 与限流 `403` 严格遵循 `Retry-After / X-RateLimit-Reset`；`504` 下非幂等 POST 不盲重试，其余用指数退避 + **Full Jitter** 打散波峰。",
    ],
    "1.4.1": [
        "**最长连续序列 O(N) 剪枝**：用 `if (x - 1) not in num_set` 保证只有序列真正起点才进入 `while` 扩张，且必须遍历去重后的 `num_set` 而非原数组，确保每个元素最多被访问两次。",
        "**字母异位词分组两种 Key 权衡**：排序 Key 复杂度为 `O(N · K log K)`，26 字母频次数组 Key 为 `O(N · (K + 26))`——当字符串很长时计数法更优。",
        "**Python `dict` 底层与 Key 不可变性**：CPython 3.6+ 采用紧凑 `entries` 数组 + 稀疏 `indices` 索引表；Key 必须不可变且可哈希（`__hash__`），若可变对象修改后哈希值变化将永远找不到原槽位。",
    ],
    "1.4.2": [
        "**盛水容器双指针贪心证明**：面积由短板高度与宽度共同决定，移动长板必然导致宽度减 1 且高度受限于原短板而严格变小，因此每次淘汰短板等价于安全剪掉短板与其余所有板子的组合。",
        "**三数之和去重边界**：允许同一个三元组内部出现相同数字（如 `[-1, -1, 2]`），但不允许不同三元组起点重复；写 `nums[i] == nums[i-1]`（比前一个）才能保证首次出现时被充分搜索，而不会提前跳过合法解。",
        "**泛化 K 数之和**：先排序，递归固定前 `k - 2` 个数并做同样去重与极值剪枝，最内层退化为 O(n) 双指针，总时间复杂度为 `O(n^(k-1))`。",
    ],
    "1.4.3": [
        "**和为 K 的子数组（前缀和 + 哈希）**：因数组含负数/0 破坏滑动窗口单调性，改用前缀和哈希表；必须初始化 `{0: 1}` 覆盖从下标 0 开始的子数组，且严格**先查询 `pre - k` 再更新 `cnt[pre]`**。",
        "**除自身以外数组的乘积**：数组含 0 会触发除零异常（含 2 个及以上 0 结果全 0）；两趟遍历——第一趟把左前缀积存入 `ans`，第二趟用标量 `right` 从右向左累乘做到 O(1) 额外空间。",
        "**前缀和适用边界**：最适合静态区间统计、时间窗口计数与图像积分图；若频繁单点修改会让前缀和 O(n) 重建，需升级为**树状数组（BIT）或线段树**做到 O(log n)。",
    ],
    "2.3.6": [
        "**PostgreSQL 统一 WAL 链路**：写入走 `Shared Buffers → WAL Buffer → pg_wal` 顺序落盘，靠 `LSN / Page LSN` 与 `Checkpoint` 幂等恢复；无独立 Undo Log，靠堆表 `xmin/xmax` + `CLOG (pg_xact)` 实现 O(1) 回滚并由 `Autovacuum` 回收死元组。",
        "**防半页撕裂双轨**：OS 4KB 扇区与 DB 8KB/16KB 页不对齐可能写出半页撕裂（Torn Page）；PG 用 **`FPW`（Full Page Writes，Checkpoint 后首改整页写 WAL）**，InnoDB 用 **`Doublewrite Buffer`**。",
        "**PG 调优与 MySQL 2PC 对照**：PG 凭统一 WAL 免除双日志 2PC，核心看 `synchronous_commit` 与 `wal_level`；MySQL 因引擎层（Redo/Undo）与 Server 层（Binlog）分离，必须靠 `Redo Prepare → Binlog → Redo Commit`（按 `XID` 裁决）及双 1 配置保主从一致。",
    ],
    "2.4.1": [
        "**无重复最长子串反例 `abba`**：旧重复字符可能已落在当前 `left` 左侧，必须写 `left = max(left, last[ch] + 1)` 保证**左指针单调不减**，否则 `left` 回退导致窗口混入重复字符。",
        "**滑动窗口两大前提**：对象必须是连续子数组/子串，且必须满足**单调性**（扩窗状态单调变坏、缩窗单调变好）；含负数的子数组求和破坏单调性，不能用滑动窗口。",
        "**最小覆盖子串 O(1) 判定**：维护 `valid` 计数器，某字符频次刚好达到 `need[c]` 时 `valid += 1`，出窗刚好跌破时 `valid -= 1`，用 `valid == len(need)` 实现 O(1) 全覆盖判断。",
    ],
    "2.4.2": [
        "**反转链表三指针防断链**：改写 `cur.next = prev` 前必须先保存 `nxt = cur.next` 否则丢失后继引用；迭代只需 O(1) 空间，而递归占用 O(n) 调用栈，长链表会直接爆栈。",
        "**环形链表入环口数学推导**：快指针速度是慢指针 2 倍，相遇时满足 `2(a+b) = a+b+k(b+c)`，化简得 `a = c + (k-1)*环长`，因此同速从头和相遇点出发必在入环口汇合。",
        "**相交链表无缝拼接终止条件**：两指针走完 `lenA + lenB` 后若不相交会同时变成 `None`，因 `None == None` 自然跳出 `while`，绝不会死循环。",
    ],
    "2.4.3": [
        "**哈希表 + 双向链表黄金组合**：哈希表提供 O(1) 定位节点，双向链表支持拿到节点后 O(1) 删除与移至头部；单链表无法 O(1) 找到前驱节点故不适用。",
        "**节点必须同时存 `key` 和 `val`**：淘汰尾部最久未用节点 `tail.prev` 时，必须靠节点里的 `key` 反查并同步删除哈希表记录，否则引发内存泄漏和脏命中。",
        "**并发与 TTL 工程扩展**：多线程加 `RLock` 或按 key 哈希分片（**Segmented LRU**）降锁粒度；支持 TTL 需在节点加 `expire_at` 字段，采用「`get` 惰性删除 + 定期/小顶堆清理」防过期键泄漏。",
    ],
    "3.2.2": [
        "**pgvector 三大距离算子**：`<=>` 余弦距离（`1 - cos`，只看语义方向不受向量模长干扰）、`<->` L2 欧氏距离、`<#>` 负内积。",
        "**换 Embedding 模型静默灾难与 4 步升级**：同维度换模型不会报 SQL 错，但向量空间不对齐导致召回全变噪声；必须记录 `model_version` 字段并走「双列回填 → 灰切验证 → 下线旧列」无痛切换。",
        "**HNSW + WHERE 过滤掉条数坑（Post-filtering）**：HNSW 先召回 `ef_search` 个候选再做 WHERE 过滤，高选择性过滤可能把结果筛光导致返回不足 10 条；PG vector 0.8+ 开启 `hnsw.iterative_scan = relaxed_order` 或按租户分区化解。",
    ],
    "3.4.1": [
        "**MVCC 核心目标与快照差异**：靠「版本链 + 快照视图（ReadView / PG Snapshot）」实现**读不阻塞写、写不阻塞读**；`RC` 每条 SELECT 生成新快照，`RR` 整个事务复用首次 SELECT 快照。",
        "**PG vs MySQL 底层实现**：PG 堆表多版本（`xmin / xmax` + `CLOG` + `HOT`），UPDATE 等价标旧插新，必须依赖 `Autovacuum` 清理死元组防表膨胀与 32 位 XID 回卷；MySQL 原地更新 + Undo Log 版本链。",
        "**长事务线上杀手**：长事务会钉死最老的快照水位（`xmin / ReadView`），导致 PG `Autovacuum` 无法回收死元组（表极速膨胀）与 MySQL Undo Log 无法 purge；生产务必配置 `idle_in_transaction_session_timeout` 强杀。",
    ],
    "3.4.2": [
        "**悲观锁 vs 乐观锁选型**：悲观锁 `SELECT ... FOR UPDATE`（队列抢单用 `SKIP LOCKED`）适合高频写冲突；乐观锁 `WHERE version = old` 校验 `rowcount == 1` 适合读多写少场景。",
        "**行锁粒度双轨差异**：InnoDB 行锁加在索引记录上，无索引或索引失效退化全表扫会锁住全部扫描记录等价锁表；**PostgreSQL** 行锁存在堆元组头（`xmax`/`MultiXact`）且不占共享内存锁表，全表扫 `FOR UPDATE` 也只锁实际匹配 `WHERE` 的行。",
        "**死锁排查与根治**：通过 PG `pg_locks + pg_stat_activity` / MySQL `SHOW ENGINE INNODB STATUS` 定位环路 SQL；根治靠**统一按主键升序加锁**打破循环等待、压缩事务时长，并在应用层捕获 Deadlock 有限重试。",
    ],
    "3.4.3": [
        "**PG SI/SSI（项目主场）**：PG 的 RR 是真正的**快照隔离（SI）**、无间隙锁（并发改同行直接报 `serialization failure` 拒绝脏覆盖），但仍防不住跨行**写偏斜（Write Skew）**，升级 `SERIALIZABLE` 靠 **SSI（`SIRead` 谓词锁检测读写依赖环）** 根治。",
        "**InnoDB RR 防幻读真相（横向对比）**：快照读靠 MVCC 复用 ReadView，当前读靠 **Next-Key Lock（行锁 + 间隙锁）** 阻断区间插入；但「先快照读再当前读更新」仍会复活幻读。",
        "**间隙锁死锁与 RC + ROW**：间隙锁之间互相兼容、与插入意向锁互斥易诱发死锁；高并发写常降级 `RC`（关闭间隙锁，且必须配 `binlog_format=ROW` 防主从重放乱序）或用唯一索引 Upsert 替代先查后插。",
    ],
    "3.4.4": [
        "**PG `EXPLAIN (ANALYZE, BUFFERS)` 主场指标**：看扫描算子（`Seq / Index / Index Only / Bitmap Heap Scan`）、`actual time × loops`、`Buffers: shared hit/read`、`Heap Fetches`（Visibility Map 未刷新会偏高）及 `Sort Method: external merge Disk`；统计失真跑 `VACUUM ANALYZE`。",
        "**MySQL `EXPLAIN` 横向对照**：重点看 `type`（`const / ref / range` 优于 `ALL`）、`key` 与 `rows`，以及 `Extra` 中的 `Using index`（覆盖索引）、`Using index condition`（ICP 索引下推），警惕 `Using filesort` / `Using temporary`。",
        "**深分页 `OFFSET 100万` 两大解法**：`OFFSET` 会回表扫完前 100 万行再丢弃；顺序翻页首选**游标分页（Keyset `WHERE (created_at, id) < ...`）**恒定 O(log N)，必须跳页用**延迟关联**（先覆盖索引捞 20 个 ID 再回表）。",
    ],
    "3.5.1": [
        "**双栈队列均摊 O(1) 证明**：只有 `out_stack` 为空时才把 `in_stack` 全部倾倒；每个元素一生最多经历入 `in`、出 `in`、入 `out`、出 `out` 共 4 次 O(1) 操作，总成本 `4N / N = 均摊 O(1)`。",
        "**最小栈 O(1) 方案**：最稳妥写法是栈内同步存 `(val, cur_min)` 元组；进阶差值法存 `val - cur_min` 更省空间但需注意整数语义边界。",
        "**`deque` vs `list.pop(0)`**：Python `list.pop(0)` 是 O(n) 数组整体左移搬移；`collections.deque` 底层是定长块组成的双向链表，两端 `append / popleft` 均严格 O(1)。",
    ],
    "3.5.2": [
        "**单调栈为什么存下标**：既需要计算间隔天数 `i - j`，又能通过下标 O(1) 反查原数组值；每个下标一生最多入栈一次、出栈一次，严格 O(n)。",
        "**接雨水两种思维对比**：单调栈按横向凹槽分层算水需 O(n) 空间；双指针按纵向逐列算水仅 O(1) 空间，核心是当 `left_max < right_max` 时当前左列蓄水量只由 `left_max` 唯一决定。",
        "**滑动窗口最大值（单调队列 vs 堆）**：堆解法 O(n log n) 且需懒删除过期元素；单调递减队列严格 O(n)，在超大窗口或流式实时监控场景吞吐显著更高。",
    ],
    "3.5.3": [
        "**Top-K 选小顶堆的直觉**：维护容量为 K 的小顶堆，堆顶就是当前前 K 名的最低门槛，新元素大于堆顶才替换；时间 `O(N log K)`，空间仅 `O(K)`，天然支持流式海量数据。",
        "**`heapq.heapify` 为什么严格 O(N)**：采用自底向上下沉（**sift-down**），一半叶子节点在底层无需下沉，高度越高节点数指数减半，错位相减级数收敛至 `≤ 2N`。",
        "**快速选择防退化终极解法**：仅随机选 pivot 仍无法解决全相等元素偏斜退化到 O(N²)；必须改用**荷兰国旗三路划分（`< / == / >`）**，目标落入中间相等区间直接返回 pivot。",
    ],
    "4.1.1": [
        "**核心数据结构选型**：`String`（分布式锁/计数/整块缓存）、`Hash`（单字段局部读写省带宽）、`List`（轻量队列）/`Stream`（Consumer Group + ACK 持久化消息流）、`Set`（去重/交集）、`ZSet`（排行/Lua 滑动窗口限流）。",
        "**SDS 相比 C 字符串四大优势**：记录 `len` O(1) 取长度、**二进制安全**（兼容 `\\0`）、`alloc` 空间预分配减少 `realloc` + 惰性空间释放、杜绝缓冲区溢出。",
        "**大 Key 与热 Key 治理**：优先从库用 `redis-cli --bigkeys -i 0.1` / `MEMORY USAGE` + `SLOWLOG GET` 排查；严禁 `DEL` 阻塞主线程，改用 **`UNLINK`**（BIO 后台线程异步释放）或 `HSCAN/ZSCAN/SSCAN` 分批删；热 Key 靠本地缓存或 Key 分片打散。",
    ],
    "4.1.2": [
        "**Redis 单线程仍达 10 万 QPS 四大支柱**：纯内存操作极快、`epoll` I/O 多路复用监听海量连接、无多线程锁竞争与上下文切换开销、高效底层数据结构与渐进式 rehash。",
        "**Redis 6.0+ 多线程边界**：高并发下瓶颈转移到网络 Socket 读写与 `RESP` 协议解析，因此 6.0 多线程**只负责网络 I/O 与 RESP 解析**，核心内存命令执行依然单线程、无需加锁。",
        "**批量合并与原子性区分**：用 `MGET` 或 **Pipeline** 合并为 1 次网络 RTT，但 Pipeline 不是原子操作（命令间可能被其他客户端插队）；需多步强原子必须用 **Lua 脚本**。",
    ],
    "4.1.3": [
        "**过期 Key 清理策略**：TTL 到期采用「**惰性删除**（访问时校验删除）+ **定期删除**（周期随机抽样删除并控时长防 CPU 卡死）」双机制。",
        "**LRU vs LFU 淘汰差异**：LRU 看最近访问时间，突发爬虫扫描易污染缓存；LFU 按访问频次并配合 **`lfu-decay-time` 时间衰减**防老热 Key 霸榜，天然免疫扫描污染。",
        "**实例隔离铁律（`maxmemory-policy` 为实例全局生效）**：切 `SELECT 1` 独立 DB 无法隔离淘汰策略！缓存与 ARQ 队列/分布式锁必须拆**独立 Redis 实例**——队列/锁配 `noeviction`，缓存配 `allkeys-lfu/lru`。",
    ],
    "4.1.4": [
        "**RDB vs AOF 与混合持久化**：RDB 体积紧凑恢复快但可能丢分钟级数据，AOF `everysec` 最多丢 1 秒但文件大恢复慢；生产默认开启 **`aof-use-rdb-preamble yes`** 混合持久化兼取所长。",
        "**`BGSAVE` / `BGREWRITEAOF` 底层 `fork()` + COW**：`fork()` 拷贝页表并将共享物理页标为只读，主进程写修改时触发操作系统**缺页中断（Page Fault）**才复制 4KB 副本。",
        "**单实例内存严控 ≤ 10GB 原因**：大内存页表膨胀到几十 MB 导致 `fork()` 阻塞主线程几十到上百 ms，写高峰 COW 内存翻倍易 OOM，且重启与主从全量同步耗时过长（超规模应切 Redis Cluster 分片）。",
    ],
    "4.1.5": [
        "**缓存三大经典事故精准解法**：**穿透**（空值短 TTL + 布隆过滤器）、**击穿**（单热点过期 → 互斥锁 / `Singleflight` / 逻辑过期）、**雪崩**（随机 TTL 抖动 + 哨兵/Cluster 高可用 + 熔断降级）。",
        "**Cache-Aside 为什么先改库再删缓存**：不直接更新缓存（避免并发写乱序脏数据与冷数据白算）；也不先删缓存再改库（中间读请求易回填旧值）；先改库再删缓存并发窗口极小，再加 TTL 兜底。",
        "**删缓存失败最终一致方案**：方案 1 通过 MQ 异步退避重试删缓存；方案 2 订阅 **PostgreSQL WAL 逻辑复制（`pgoutput` + Debezium）** 或横向对比 **MySQL Binlog（Canal）** 异步删缓存，彻底解耦业务。",
    ],
    "4.1.6": [
        "**ZSet 为什么用跳表而非红黑树/B+Tree**：范围查询（`ZRANGE`）沿底层双向链表顺序扫描极快、实现简单无复杂旋转、`p = 0.25` 时平均指针少于红黑树，且纯内存无磁盘页 IO 无需 B+Tree。",
        "**布隆过滤器核心性质**：说「不存在」100% 绝不存在（零漏报），说「存在」有极小误判率；不支持直接删除是因为多个键共享比特位，清零会造成漏报，工程用定时**双缓冲重建**或计数布隆过滤器化解。",
        "**AI 两级缓存与 Semantic Cache 风险治理**：L1 放 Redis 指纹精确缓存（<1ms），L2 放向量相似度语义缓存（~20ms）；必须先做**多租户/`repo_id` 前置过滤**防越权泄露，再卡极严阈值（`≥ 0.96`）+ 版本号/否定词硬校验！",
    ],
    "4.2.0": [
        "**为什么 Python 有 GIL 但 `asyncio` 仍高并发**：GIL 只限制多线程并行跑 CPU 字节码，而 Web/Agent 服务 95% 时间在等网络/DB/LLM 等 I/O；`asyncio` 在单线程内靠 `epoll + await` 切换协程，零线程切换且完美避开 GIL 争抢。",
        "**FastAPI `def` vs `async def` 与 CPU 卸载边界**：在 `async def` 中误写同步阻塞 I/O 会卡死整个事件循环；阻塞 I/O 或释放 GIL 的 C 扩展可放 `asyncio.to_thread()`，**纯 Python 重 CPU 计算受 GIL 限制必须用 `ProcessPoolExecutor` 或独立 ARQ Worker 进程**！",
        "**无界并发治理**：裸跑 `asyncio.gather` 会打爆连接池/fd 与上游 429 限流；必须用 **`asyncio.Semaphore`** 控并发，并配合 `return_exceptions=True`、`asyncio.wait_for()` 或 Python 3.11+ **`asyncio.TaskGroup`** 统一管控异常与超时。",
    ],
    "4.2.1": [
        "**长耗时任务必须异步化的四大原因**：防止网关/代理 504 超时触发客户端盲目重试烧 Token、避免长连接占满 Web Worker 拖垮轻接口、队列削峰填谷防打爆上游 LLM 限流、支持状态追踪与失败局部重试。",
        "**异步受理标准协议**：提交接口返回 **`202 Accepted`**（而非 200），响应体含 `job_id`、初始 `status: pending` 及 `stream_url` / `poll_url`；幂等命中时复用原 `job_id` 同样返回 202。",
        "**刷新断网不丢结果**：任务状态与最终结果持久化在 PostgreSQL `triage_jobs`，前端保存 `job_id` 重连后重新查询/订阅——已完成直接查库返快照，进行中无缝接续 SSE 流。",
    ],
    "4.2.2": [
        "**为什么用 ARQ 而非 `BackgroundTasks` / Celery**：`BackgroundTasks` 跑在 Web 同进程，重启即丢且无重试与跨机扩容；Celery 对原生 `asyncio` 支持差且笨重；**ARQ** 原生异步 + Redis 持久化队列 + `WorkerSettings` 重试/并发与优雅停机。",
        "**Worker 资源与连接池核算**：在 `on_startup` 创建 DB/Redis/HTTP 连接池存入 `ctx` 复用，在 `on_shutdown` 中 `await engine.dispose()` / `aclose()` 优雅关闭；牢记 `PG max_connections > (Web 进程 + Worker 进程) × 单池上限`。",
        "**优雅停机防任务腰斩**：捕获 `SIGTERM` 后停止拉取新任务并等待在途任务落库；Docker 需配置 **`stop_grace_period` 大于单任务 `job_timeout`**，防止容器引擎提前发 **`SIGKILL`** 强杀。",
    ],
    "4.2.3": [
        "**细粒度状态机价值**：统一流转 `pending → retrieving → agent_running → verifying → completed / needs_human / failed`，既让前端精准展示进度、故障一眼定位卡点，也让终态不可逆以防并发覆盖。",
        "**CAS 条件原子状态迁移**：依靠 PostgreSQL 行锁执行 `UPDATE ... SET status=:next WHERE id=:id AND status=:expected_prev` 并校验 `rowcount == 1`；终态（`completed / needs_human / failed`）出度为 0，拒绝反向覆盖。",
        "**僵尸任务自动回收（Reaper）**：Worker 维护 `heartbeat_at` 与 **`lease_expires_at`** 租约到期时间，巡检任务扫描超期僵尸单——未达重试上限 CAS 重置入队，超上限标 `failed` 或降级 `needs_human`（`mode=hybrid_rules`）。",
    ],
    "4.2.4": [
        "**AI 流式为什么首选 SSE**：大模型流式输出本质是服务端单向推送，SSE 基于纯 HTTP、易穿透防火墙与代理且浏览器原生支持自动重连；FastAPI 用 `StreamingResponse(..., media_type=\"text/event-stream\")`，每条事件以 `\\n\\n` 结尾。",
        "**反代缓冲攒包踩坑修复**：Caddy 主场需配置 **`flush_interval -1`** 实时直刷；横向对比 Nginx 默认开启 `proxy_buffering` 与 `gzip` 也会攒包，须配响应头 `X-Accel-Buffering: no` + `Cache-Control: no-cache` 并关掉该路径 `gzip off`。",
        "**断线续传与鉴权细节**：每条事件带递增 `id` 并落 Redis Stream / DB 事件表，重连带 `Last-Event-ID` 补发增量；浏览器原生 `EventSource` 仅支持 `GET` 且不能带自定义 `Authorization` 头，需携带 Token 或 `POST` 时改用 `fetch + ReadableStream`。",
    ],
    "4.2.5": [
        "**ARQ vs RabbitMQ vs Kafka 务实选型**：中小规模 AI 异步任务不搞过度设计，复用已有 Redis + 原生 `asyncio` 的 ARQ 降低运维复杂度（Celery 是 Python 任务框架，RabbitMQ 是 AMQP 消息中间件），同时清晰掌握三者在吞吐、可靠性与历史回放上的边界。",
        "**Kafka 百万级高吞吐四大底层原理**：**磁盘顺序追加写**（比随机写快百倍、接近内存速度）、**Page Cache** 操作系统页缓存、**零拷贝 `sendfile`** 减少内核态/用户态拷贝、批量压缩与 Partition 并行。",
        "**Kafka 局部有序技巧**：Kafka 只保证单个 Partition 内部严格有序；发送时以 `repo_id` 或 `issue_id` 作为 Partition Key 做哈希路由，确保同一 Issue 永远落入同一分区顺序消费、不同 Issue 跨分区并行。",
    ],
    "4.3.1": [
        "**先查再插的 TOCTOU 竞态洞**：`SELECT` 判重再 `INSERT` 不是原子操作，并发两请求同时查到空会双双插入脏数据；必须靠原子唯一约束（DB `UNIQUE` + `ON CONFLICT`）或 Redis `SET NX EX` 实现。",
        "**失败任务允许重试的键治理**：失败终态应主动释放幂等键允许重新提交；PostgreSQL 可用**部分唯一索引**仅限制进行中任务，或由客户端显式传递 `force_retry` / `force_refresh` 参数区分。",
        "**幂等键为什么必须由客户端生成**：由客户端在发起单笔业务意图时生成并透传——同一笔请求弱网重试带相同 Key，用户重新发起新一笔请求生成新 Key；后端仅凭内容哈希无法区分“超时重试”与“真想再买一杯”。",
    ],
    "4.3.2": [
        "**Redis 分布式锁三件套**：加锁用 `SET key uuid NX EX ttl` 原子占坑并设过期防死锁；value 存唯一 UUID 标记锁归属；解锁用 **Lua 脚本**原子执行「校验归属 + 删除锁」，杜绝误删他人锁，并放 `try/finally` 保证必释。",
        "**看门狗（Watchdog）续期机制**：类似 Redisson 后台守护任务每隔 `TTL / 3` 用 Lua 验主并 `PEXPIRE` 续命防止业务未完锁提前过期；一旦进程崩溃看门狗同步消失，锁仍能到期自动释放不死锁。",
        "**承认 AP 弱一致与 Fencing Token 兜底**：Redis 锁属 AP 弱一致模型（Redlock 仍有 GC STW 与时钟漂移争议）；高危场景必须靠 **Fencing Token（单调递增令牌，下游拒绝 `token <= last_token`）** + 数据库唯一约束/乐观锁兜底，强一致锁改用 etcd/ZooKeeper。",
    ],
    "4.3.3": [
        "**可重试 vs 不可重试边界**：`429 / 502 / 503 / 504` 与网络超时可重试（优先尊重 `Retry-After`），`400 / 401 / 404 / 422` 快速失败；非幂等写操作超时可能对方已成功，盲目重试会造脏数据。",
        "**指数退避 + Full Jitter 防重试风暴**：同一时刻失败的千级请求若同步退避会齐步再次打垮刚恢复的上游（惊群效应 / Retry Storm）；采用 `Full Jitter = random.uniform(0, min(cap, base * 2^attempt))` 均匀打散波峰。",
        "**防重试放大效应**：每层「1 次初试 + 3 次重试 = 4 倍」——两层串联即 `4×4 = 16` 倍、三层 `4³ = 64` 倍（仅算重试也有 `3³ = 27` 倍）雪崩！必须单层收敛重试，并透传 **Deadline** + 配 **Retry Budget（额外重试流量 ≤ 10%）** 与熔断降级。",
    ],
    "4.4.1": [
        "**BFS 层序遍历核心模板**：每轮循环开头先记录 `size = len(q)`，内层严格弹出 `size` 个节点即当前一整层；队列必须用 `deque.popleft()` O(1)，严禁 `list.pop(0)` 退化为 O(n)。",
        "**DFS 三序迭代套路**：中序「一路向左压栈 → 弹栈访问 → 转向右子树」；前序「弹栈即访问，先压右孩子再压左孩子」；后序按「根-右-左」跑完反转结果，或记录 `prev_visited` 指针。",
        "**退化链状树爆栈防线**：Python 默认递归栈深仅 1000，极深链状树会触发 `RecursionError`；工程正解是改写为显式栈迭代 DFS 或 BFS，`sys.setrecursionlimit` 仅限笔试临时救急。",
    ],
    "4.4.2": [
        "**验证 BST 全局上下界**：BST 要求整棵左子树全部小于根、整棵右子树全部大于根（反例：根 5 → 右 6 → 左 3 局部合法但全局非法）；解法是递归传递区间 `(low, high)` 或检验中序遍历严格递增。",
        "**最大路径和“拐弯 vs 向上汇报”**：最优路径可在任意节点拐弯（`左 + 根 + 右` 更新全局答案），但返回给父节点时只能挑单边 `max(左, 右) + 自己` 不能分叉，并用 `max(0, gain)` 丢弃负贡献子树。",
        "**最近公共祖先（LCA）与倍增进阶**：后序返回子树中发现的 `p / q` 或它们的 LCA（都没找到返 `None`），左右子树各找到一个时当前 `root` 即 LCA；海量高频查询可预处理父指针**倍增（Binary Lifting）**做到 O(log N) 单次查询。",
    ],
    "4.4.3": [
        "**三大限流算法与单调时钟**：令牌桶允许桶容量内突发，漏桶严格匀速整形，滑动窗口消除固定窗口边界双倍突发；单机必须用 **`time.monotonic()`** 免疫 NTP 时钟回拨，分布式放 Redis 用 **Lua 脚本**原子补票扣减。",
        "**带 TTL 的 LRU 防冷过期键泄漏**：纯惰性删除无法清理永不访问的冷过期键；优化需结合「按 `expire_at` 排序的小顶堆在 `put`/后台定时弹掉到期键」或参考 Redis 定期随机抽样清理。",
        "**高并发限流锁优化**：按租户/接口 Key 哈希分片（**Striped Lock**）分散锁竞争；超热 Key 用**本地批量预支令牌**降低中心 Redis QPS；而在单线程 `asyncio` 下无 `await` 的纯内存代码块天然免锁。",
    ],
}
