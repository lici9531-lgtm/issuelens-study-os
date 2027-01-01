"""
Milestone 1 Hardened Knowledge Content Engine
Fixes ALL Critic findings:
- C1: Deep-copies every returned nested structure via copy.deepcopy() -> ZERO mutation/cross-node pollution!
- C2: Imports 30+ full textbook-grade DEEP_TEXTBOOK_NOTES from knowledge_pillars.py
- C3: Granular per-topic SECTION_BLUEPRINTS (splits algo into 6 topic blueprints, deploy into 5, career/stress-tests into distinct topics!)
- M1: Reconciled real diagram inventory (16 unique Desktop PNGs + 12 Downloads PDF PNGs = 28 unique HD infographics), fixed 2.2.3/1.4.2/3.2.4/3.3.2/3.3.3/11.1.1 mappings!
- M4: Fixed 2.3.3 SVG -> 'mvcc-locks' and 2.1.x SVG -> 'python-engineering'.
"""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path
from typing import Any

from knowledge_pillars import DEEP_TEXTBOOK_NOTES
from knowledge_deep_v3 import enrich_note_v3
from knowledge_v4_unique import apply_v4_unique_enrichment
from knowledge_textbook_v11 import apply_v11_master_textbook

_WEB_DIR = Path(__file__).resolve().parent / "web"
_ASSET_HASH_CACHE: dict[str, str] = {}


def version_static_asset_path(path: str) -> str:
    """Append a short content SHA-256 (?v=<hash8>) to static ./assets/ image paths to bust stale browser disk caches."""
    p = str(path or "").strip()
    if not p or "?" in p or not p.startswith(("./assets/", "assets/")):
        return p
    if p not in _ASSET_HASH_CACHE:
        rel = p.lstrip("./")
        fp = _WEB_DIR / rel
        if fp.is_file():
            h = hashlib.sha256(fp.read_bytes()).hexdigest()[:8]
            _ASSET_HASH_CACHE[p] = f"{p}?v={h}"
        else:
            _ASSET_HASH_CACHE[p] = p
    return _ASSET_HASH_CACHE[p]


def get_versioned_real_images(code: str) -> list[dict[str, str]]:
    """Return deep-copied realImages for a node with content-hashed static URLs."""
    imgs = copy.deepcopy(REAL_DIAGRAM_MAP.get(code, []))
    for img in imgs:
        if img.get("type") == "static" and img.get("path"):
            img["path"] = version_static_asset_path(img["path"])
    return imgs


# 28 unique HD studio infographics (16 unique Desktop PNGs + 12 Downloads PDF PNGs) + 18 Studio WebP diagrams
REAL_DIAGRAM_MAP: dict[str, list[dict[str, str]]] = {
    # W01 Desktop Diagrams
    "1.1.1": [{"type": "desktop", "path": "每日学习笔记/W01/Day01-2026-12-07/assets/01-uv-vs-pip.png", "caption": "uv vs pip 依赖解析与 uv.lock 锁文件对比（桌面讲义原图）"}],
    "1.1.3": [{"type": "desktop", "path": "每日学习笔记/W01/Day01-2026-12-07/assets/02-fastapi-layered-arch.png", "caption": "FastAPI 后端四层解耦架构：api / service / db / core（桌面讲义原图）"}],
    "1.2.1": [{"type": "desktop", "path": "每日学习笔记/W01/Day01-2026-12-07/assets/02-fastapi-layered-arch.png", "caption": "FastAPI APIRouter 路由与请求分层流转（桌面讲义原图）"}],
    "1.2.2": [{"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/01-docker-compose-arch.png", "caption": "Docker Compose 一键编排 PostgreSQL + Redis 容器网络与数据卷（桌面讲义原图）"}],
    "1.3.1": [{"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/02-http-and-httpx-timeout.png", "caption": "HTTP 报文语义与 httpx 连接/读取超时拆解（桌面讲义原图）"}],
    "1.3.2": [{"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/02-http-and-httpx-timeout.png", "caption": "高频 HTTP 状态码与超时排错全景（桌面讲义原图）"}],
    "1.3.3": [{"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/02-http-and-httpx-timeout.png", "caption": "httpx.AsyncClient 四维超时与 GitHub API 调用安全边界（桌面讲义原图）"}],
    "1.3.4": [{"type": "desktop", "path": "每日学习笔记/W01/Day03-2026-12-09/assets/01-github-backoff-and-resume.png", "caption": "GitHub API 限流退避（X-RateLimit-Reset）与 Link 游标断点续传（桌面讲义原图）"}],
    "1.4.1": [
        {"type": "desktop", "path": "每日学习笔记/W01/Day01-2026-12-07/assets/03-two-sum-hashmap.png", "caption": "哈希表 O(1) 查补数直觉：LC 1 两数之和（桌面讲义原图）"},
        {"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/03-lc128-lc283.png", "caption": "LC 128 最长连续序列起点判定（桌面讲义原图）"},
    ],
    "1.4.2": [
        {"type": "desktop", "path": "每日学习笔记/W01/Day03-2026-12-09/assets/02-lc11-lc15-two-pointers.png", "caption": "对撞双指针收缩不变量与三数之和两层去重：LC 11 / LC 15（桌面讲义原图）"},
        {"type": "desktop", "path": "每日学习笔记/W01/Day02-2026-12-08/assets/03-lc128-lc283.png", "caption": "快慢双指针原地移动零：LC 283（桌面讲义原图）"},
    ],
    "1.4.3": [{"type": "desktop", "path": "每日学习笔记/W01/Day04-2026-12-10/assets/01-prefix-sum-and-array.png", "caption": "前缀和 + 哈希表（LC 560）与数组两趟滚雪球技巧（桌面讲义原图）"}],
    # W02 Desktop Diagrams
    "2.1.1": [{"type": "desktop", "path": "每日学习笔记/W02/Day01-2026-12-21/assets/01-pydantic-in-issuelens.png", "caption": "Pydantic v2 在 IssueLens 中的三重数据守门员架构（桌面讲义原图）"}],
    "2.1.2": [{"type": "desktop", "path": "每日学习笔记/W02/Day01-2026-12-21/assets/02-pydantic-data-io.png", "caption": "Pydantic v2 进出数据流与自定义校验关卡（桌面讲义原图）"}],
    "2.1.3": [{"type": "desktop", "path": "每日学习笔记/W02/Day01-2026-12-21/assets/02-pydantic-data-io.png", "caption": "model_validate / model_dump(mode='json') 序列化机制（桌面讲义原图）"}],
    "2.2.1": [
        {"type": "desktop", "path": "每日学习笔记/W02/Day02-2026-12-22/assets/01-why-split-3-tables.png", "caption": "为什么必须拆成 issues / issue_signals / triage_jobs 核心三表（桌面讲义原图）"},
        {"type": "desktop", "path": "每日学习笔记/W02/Day02-2026-12-22/assets/02-issuelens-er-schema.png", "caption": "IssueLens PostgreSQL 三表 ER 关系、外键与唯一约束图（桌面讲义原图）"},
    ],
    "2.2.2": [{"type": "desktop", "path": "每日学习笔记/W02/Day02-2026-12-22/assets/02-issuelens-er-schema.png", "caption": "SQLAlchemy 2.0 异步 ORM 映射与会话生命周期（桌面讲义原图）"}],
    "2.2.3": [{"type": "desktop", "path": "每日学习笔记/W02/Day02-2026-12-22/assets/02-issuelens-er-schema.png", "caption": "D-12 联合唯一索引 UNIQUE(repo, issue_number) 保障 Upsert 幂等落库（桌面讲义原图）"}],
    "2.2.4": [{"type": "desktop", "path": "每日学习笔记/W02/Day03-2026-12-23/assets/01-alembic-vs-create-all.png", "caption": "为什么不能一直用 create_all() —— Alembic 就是数据库的 Git（桌面讲义原图）"}],
    "2.2.5": [{"type": "desktop", "path": "每日学习笔记/W02/Day03-2026-12-23/assets/02-rule-extractor-pipeline.png", "caption": "确定性正则规则提取器流水线：0 Token 扫 5,856 条真数据（桌面讲义原图）"}],
    # W02-W03 Downloads PDF Extracted Studio Infographics (12 HD Diagrams!)
    "2.3.1": [{"type": "static", "path": "./assets/pdf_figs/btree-3layer.webp", "caption": "B+Tree 矮胖三层结构：非叶子只存键与指针，叶子双向链表串联（下载详版 PDF 原图）"}],
    "2.3.2": [{"type": "static", "path": "./assets/pdf_figs/btree-backtable.webp", "caption": "B+Tree 索引结构与同一张 issues 表内的回表 vs 覆盖索引路径（下载详版 PDF 原图）"}],
    "2.3.5": [{"type": "static", "path": "./assets/pdf_figs/sql-exec-order.webp", "caption": "SQL 逻辑执行顺序 7 步流水线、常见报错雷区与 WITH CTE Top-N 写法（下载详版 PDF 原图）"}],
    "3.1.1": [{"type": "static", "path": "./assets/pdf_figs/inverted-index-merge.webp", "caption": "倒排索引物理结构（Term → Posting List）与双指针升序归并求交集（下载详版 PDF 原图）"}],
    "3.1.2": [{"type": "static", "path": "./assets/pdf_figs/pg-fts-trgm-arch.webp", "caption": "PostgreSQL 全文检索（FTS + GIN）与 pg_trgm 协同架构及本地 5,856 行实测对比（下载详版 PDF 原图）"}],
    "3.1.3": [
        {"type": "static", "path": "./assets/pdf_figs/fts-vs-trgm-flow.webp", "caption": "PostgreSQL 标准全文检索 vs pg_trgm 三元组切片流程对比（下载详版 PDF 原图）"},
        {"type": "static", "path": "./assets/pdf_figs/pg-fts-trgm-arch.webp", "caption": "pg_trgm 实测：SchemaGeneration 0→60 条全召回与 %v2% 退回 Seq Scan 死穴（下载详版 PDF 原图）"},
    ],
    "3.1.4": [
        {"type": "static", "path": "./assets/pdf_figs/bm25-vs-tsrank.webp", "caption": "BM25 三大维度（Issue A vs Issue B 实战验收）与 PG 原生 ts_rank 三大短板（下载详版 PDF 原图）"},
        {"type": "static", "path": "./assets/pdf_figs/bm25-3-dims.webp", "caption": "BM25 词频饱和曲线 (k1)、全库 IDF 与文档长度归一化 (b) 原理图（下载详版 PDF 原图）"},
    ],
    "3.2.1": [
        {"type": "static", "path": "./assets/pdf_figs/vector-metrics-2d.webp", "caption": "2D 手算示例：未归一化时偏题长向量 B(2,2) 导致点积翻车，余弦与 L2 正确排序（下载详版 PDF 原图）"},
        {"type": "static", "path": "./assets/pdf_figs/embedding-hybrid-pipeline.webp", "caption": "余弦相似度 vs pgvector 余弦距离 (<=>) 与混合检索演进链路（下载详版 PDF 原图）"},
    ],
    "3.2.2": [{"type": "static", "path": "./assets/pdf_figs/pgvector-model-upgrade.webp", "caption": "pgvector 同维度换模型“不报错却变噪声”隐患与 4 步无痛切流升级流程（下载详版 PDF 原图）"}],
    "3.2.3": [{"type": "static", "path": "./assets/pdf_figs/exact-vs-hnsw.webp", "caption": "手算资源账：5.8k 条 Exact Scan（22.9 MiB，100% 召回）vs 100 万条 HNSW（3.81 GiB）（下载详版 PDF 原图）"}],
    "3.2.4": [{"type": "static", "path": "./assets/pdf_figs/exact-vs-hnsw.webp", "caption": "单库 pgvector vs 百万级独立向量库演进资源账（下载详版 PDF 原图）"}],
    "3.3.1": [{"type": "static", "path": "./assets/pdf_figs/embedding-hybrid-pipeline.webp", "caption": "混合检索打破词汇鸿沟：关键词保精确报错 + 向量补语义 + RRF + Rerank（下载详版 PDF 原图）"}],
    "3.3.2": [{"type": "static", "path": "./assets/pdf_figs/embedding-hybrid-pipeline.webp", "caption": "RRF 倒数排名融合在混合检索管线中的位置与作用（下载详版 PDF 原图）"}],
    "3.3.3": [{"type": "static", "path": "./assets/pdf_figs/embedding-hybrid-pipeline.webp", "caption": "Cross-Encoder Rerank 精排与超时优雅回退 RRF（下载详版 PDF 原图）"}],
    "11.1.1": [{"type": "desktop", "path": "每日学习笔记/W02/Day01-2026-12-21/assets/01-hiring-capability-map.png", "caption": "各大厂 AI 后端实习招聘能力矩阵全景图（桌面讲义原图）"}],
    # ==================== Studio Infographics (18 HD WebP Diagrams -> 158/158 Full Visual Coverage!) ====================
    # W01 Remaining Engineering & Git
    "1.1.2": [{"type": "static", "path": "./assets/studio_figs/python-env-git.webp", "caption": "现代 Python 类型注解契约（list[str] / str | None / Literal / Enum）到运行时校验流转图"}],
    "1.1.4": [{"type": "static", "path": "./assets/studio_figs/python-env-git.webp", "caption": "pydantic-settings 读取 .env 配置与 .gitignore 密钥隔离防泄露架构图"}],
    "1.2.3": [{"type": "static", "path": "./assets/studio_figs/python-env-git.webp", "caption": "规范化 Git 分支与原子 Commit（feat / fix / docs / test）演进工作流"}],
    # W02-W03 DB MVCC, Locks, Logs & EXPLAIN
    "2.3.3": [{"type": "static", "path": "./assets/studio_figs/mvcc-locks-logs.webp", "caption": "事务 ACID、MVCC 快照读视图（ReadView）与版本链可见性判定图解"}],
    "2.3.4": [{"type": "static", "path": "./assets/studio_figs/explain-deep-paging.webp", "caption": "SQL EXPLAIN 执行计划对比：全表扫描（Seq Scan）vs 索引扫描 + 索引下推（ICP）"}],
    "2.3.6": [{"type": "static", "path": "./assets/studio_figs/mvcc-locks-logs.webp", "caption": "PostgreSQL 统一 WAL（Shared Buffers → WAL Buffer → pg_wal / FPW）vs InnoDB 三大日志与 2PC 崩溃恢复闭环"}],
    "3.4.1": [{"type": "static", "path": "./assets/studio_figs/mvcc-locks-logs.webp", "caption": "MVCC 多版本并发控制原理：PostgreSQL 堆表 xmin/xmax + Autovacuum vs InnoDB Undo 版本链与 ReadView"}],
    "3.4.2": [{"type": "static", "path": "./assets/studio_figs/mvcc-locks-logs.webp", "caption": "悲观锁（FOR UPDATE / SKIP LOCKED）、乐观锁（CAS）、行锁粒度（PG vs InnoDB）与防死锁机制图解"}],
    "3.4.3": [{"type": "static", "path": "./assets/studio_figs/mvcc-locks-logs.webp", "caption": "PostgreSQL SI/SSI（写偏斜）vs InnoDB RR Next-Key Lock（Record + Gap Lock）防幻读与锁冲突对比图解"}],
    "3.4.4": [{"type": "static", "path": "./assets/studio_figs/explain-deep-paging.webp", "caption": "PostgreSQL EXPLAIN (ANALYZE, BUFFERS) 与 MySQL EXPLAIN 慢查询调优及深分页（Keyset / 延迟关联）对比图"}],
    # W03 Advanced RAG & Non-LLM Baseline
    "3.3.4": [{"type": "static", "path": "./assets/studio_figs/rag-parent-child-hyde.webp", "caption": "非 LLM 兜底基线（mode=hybrid_rules）：正则信号 + BM25 + 向量 RRF 零 Token 输出 Top-5"}],
    "3.3.5": [{"type": "static", "path": "./assets/studio_figs/rag-parent-child-hyde.webp", "caption": "工业级 RAG 演进：Parent-Child 小块检索大块喂入、HyDE 假设文档改写与 Agentic RAG 循环"}],
    # W02-W04 Algorithms I (Sliding Window, Linked List, LRU, Stack/Queue, Heap)
    "2.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "滑动窗口 [L, R] 右扩左缩不变量与 O(N) 均摊模板视觉速查"}],
    "2.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "链表核心技巧（Dummy 虚拟头节点、双指针与双向链表指针操作）图解"}],
    "2.4.3": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "LC 146 高频手撕：HashMap + 双向链表实现 O(1) get/put LRU 缓存架构图"}],
    "3.5.1": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "栈与队列高频核心模型视觉速查（括号匹配、最小栈与单调结构）"}],
    "3.5.2": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "单调栈 O(N) 求解「下一个更大元素」与下标入栈弹栈过程图解"}],
    "3.5.3": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "Python heapq 小顶堆维护 Top-K（堆顶守门员与 O(N log K) 空间优势）图解"}],
    "4.4.3": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "后端工程高频手撕：带 TTL 过期的 O(1) LRU 缓存与令牌桶限流数据结构图解"}],
    "10.3.2": [{"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "链表与堆进阶手撕：双向链表哨兵技巧与 heapq 合并 K 个升序链表图解"}],
    # W04 Redis Architecture & Cache Defenses
    "4.1.1": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "Redis 五大数据结构（String/Hash/List/Stream/ZSet SkipList）与项目场景全景图"}],
    "4.1.2": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "Redis 单线程高性能原理：纯内存 + epoll IO 多路复用 + 高效数据结构架构图"}],
    "4.1.3": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "Redis 内存引擎、过期删除与 LRU/LFU 内存淘汰全景架构图"}],
    "4.1.4": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "Redis 持久化机制对比：RDB fork() 二进制快照 vs AOF 追加写日志"}],
    "4.1.5": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "缓存三大灾难防线：穿透（布隆过滤器+空值）、击穿（互斥锁/逻辑过期）、雪崩（随机 TTL+熔断）"}],
    "4.1.6": [{"type": "static", "path": "./assets/studio_figs/redis-arch-cache.webp", "caption": "Redis ZSet 跳表底层、布隆过滤器防穿透与 LLM Semantic Cache 语义缓存架构图解"}],
    # W04 Async ARQ, State Machine & SSE
    "4.2.1": [{"type": "static", "path": "./assets/studio_figs/async-arq-sse.webp", "caption": "为什么 AI 分诊必须异步化：202 Accepted 立即返回 + 后台队列解耦全链路图"}],
    "4.2.2": [{"type": "static", "path": "./assets/studio_figs/async-arq-sse.webp", "caption": "ARQ 异步 Worker 实战架构：FastAPI 入队 → Redis/ARQ → 独立 Worker 消费落库"}],
    "4.2.3": [{"type": "static", "path": "./assets/studio_figs/async-arq-sse.webp", "caption": "显式任务状态机流转图：pending → retrieving → agent_running → verifying → completed / needs_human"}],
    "4.2.4": [{"type": "static", "path": "./assets/studio_figs/async-arq-sse.webp", "caption": "FastAPI SSE 流式输出（text/event-stream）实时推送任务进度至前端 UI 架构图"}],
    "4.2.5": [{"type": "static", "path": "./assets/studio_figs/async-arq-sse.webp", "caption": "异步任务队列在全链路中的职责边界（Redis/ARQ 轻量队列 vs Celery/Kafka 演进）"}],
    # W04 Idempotency, Distributed Lock & Retry
    "4.3.1": [{"type": "static", "path": "./assets/studio_figs/idempotency-dlock-retry.webp", "caption": "请求指纹幂等去重架构：sha256(repo+issue+mode) + Redis Gate + DB UNIQUE 联合防重"}],
    "4.3.2": [{"type": "static", "path": "./assets/studio_figs/idempotency-dlock-retry.webp", "caption": "Redis 分布式锁规范闭环：SET key uuid NX EX → Watchdog 续期 → Lua 原子校验解锁"}],
    "4.3.3": [{"type": "static", "path": "./assets/studio_figs/idempotency-dlock-retry.webp", "caption": "指数退避（Exponential Backoff）+ 随机抖动（Full Jitter）与 429/5xx 可重试错误分级图"}],
    # W04-W05 Python Concurrency, GIL, asyncio & ASGI
    "4.2.0": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "asyncio 事件循环工作原理与「同步阻塞代码卡死 FastAPI」致命陷阱图解"}],
    "5.3.1": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "进程、线程、协程核心差异对比：内存隔离、GIL 锁与协作式 yield 切换图解"}],
    "5.3.2": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "Python GIL 全局解释器锁原理：CPU 密集型互斥排队 vs IO 阻塞时释放 GIL"}],
    "5.3.3": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "asyncio 单线程 epoll/kqueue 事件循环如何并发托管上千个 DB/HTTP Socket"}],
    "5.3.4": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "FastAPI 高频生产坑：在 async def 里误用 time.sleep() / sync requests 冻结整个事件循环"}],
    "5.3.5": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "Python 内存管理（引用计数 + 分代 GC）、生成器 yield、深浅拷贝与 COW 虚拟内存分页图解"}],
    "5.3.6": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "Python 高频核心机制与 asyncio 异步并发运行模型图解"}],
    "5.3.7": [{"type": "static", "path": "./assets/studio_figs/python-gil-asyncio.webp", "caption": "生产部署架构：Uvicorn 多 Worker 进程 → FastAPI ASGI → asyncpg 异步连接池"}],
    # W04-W05 Algorithms II (Trees, BST, LCA & Binary Search)
    "4.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-tree-bst-binary.webp", "caption": "二叉树 DFS 递归三问（自底向上后序汇总）与 BFS 队列层序遍历模板图解"}],
    "4.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-tree-bst-binary.webp", "caption": "树形分治递归思维全景：最大深度、直径、翻转与右视图核心路径"}],
    "5.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-tree-bst-binary.webp", "caption": "BST 全局上下界 (lo, hi) 校验防坑示例与 LC 236 最近公共祖先 LCA 后序汇总图解"}],
    "5.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-tree-bst-binary.webp", "caption": "统一二分查找不死循环模板：红蓝分界线、闭区间 [left, right] 与三大高频变体"}],
    # W05 LLM Engineering, Context Budgeting, Prompt Caching & KV Cache
    "5.1.1": [{"type": "static", "path": "./assets/studio_figs/llm-context-kv-cache.webp", "caption": "OpenAI-Compatible 异步网关：lifespan 单例 AsyncOpenAI + 多厂商（DeepSeek/Qwen）回退架构"}],
    "5.1.2": [{"type": "static", "path": "./assets/studio_figs/llm-context-kv-cache.webp", "caption": "LLM 关键参数调优（temperature=0 / max_tokens / finish_reason / 分层超时）与 Token 计费架构"}],
    "5.1.3": [{"type": "static", "path": "./assets/studio_figs/llm-context-kv-cache.webp", "caption": "上下文预算裁剪（Context Budgeting）：静态前缀置顶 + 动态堆栈评论精准截断"}],
    "5.1.4": [{"type": "static", "path": "./assets/studio_figs/llm-context-kv-cache.webp", "caption": "Context Engineering、前缀 Prompt Caching 缓存命中铁律（禁放时间戳）与 KV Cache 显存图解"}],
    "7.2.6": [{"type": "static", "path": "./assets/studio_figs/llm-context-kv-cache.webp", "caption": "LLM 底层推理核心：Prefill/Decode 瓶颈、KV Cache 与 vLLM PagedAttention 虚拟页表映射图"}],
    # W05 Agent FSM, Tool Calling, MCP, Trace & Memory
    "5.2.1": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "Tool Calling 完整协议闭环：LLM Reason → tool_calls → Tool Router → role=tool 观测回传"}],
    "5.2.2": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "FastMCP 只读工具协议（stdio）架构：最小权限封装检索/详情/正则抽取三件套"}],
    "5.2.3": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "手写受控执行循环硬护栏：max_steps=4、单步超时、Token 预算与超限降级路径"}],
    "5.2.4": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "agent_traces 全链路轨迹持久化字段与每步决策可观测排障架构"}],
    "5.2.5": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "自研受控有限状态机 + MCP vs 重框架的透明度与可控性架构取舍"}],
    "5.2.6": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "Agent 四层记忆架构对照表：短期滑动窗口 vs 语义/情节/程序长期记忆"}],
    "5.2.7": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "ReAct 受控状态机、Checkpointer 持久状态与 MCP 工具边界架构全景"}],
    "5.4.3": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "AI Agent 高频工程手撕：Mini ReAct 防死循环护栏（max_steps + 超时 + Trace）图解"}],
    # W06 Structured Output, Citation Gate, Fallback & Security
    "6.1.1": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "强制结构化 JSON 输出契约：先证据后结论 + Pydantic v2 Schema 强校验闭环"}],
    "6.1.2": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "Pydantic v2 强解析校验 + ValidationError 精准错误栈自纠重试（1x Self-Heal）图解"}],
    "6.1.3": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "Structured Outputs 底层原理：FSM 状态机 + Logits Masking 把非法 Token 概率置为 -∞"}],
    "6.2.1": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "核心防幻觉门（Gate 03）：校验 duplicate_issue_number 必须真实落入本次候选池白名单"}],
    "6.2.2": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "引用证据可溯源校验：按 source_issue_number 隔离核验，拦截「真编号 + 假引文/张冠李戴」"}],
    "6.2.3": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "Agent 安全三层纵深防线：XML 数据隔离防间接提示词注入 + 只读最小权限 + HITL 审批"}],
    "6.3.1": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "生产级细粒度错误码字典：LLM_TIMEOUT / SCHEMA_INVALID / CITATION_VERIFY_FAILED 分级处置"}],
    "6.3.2": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "感知 Issue 生命周期（已关闭旧版 vs 开放）与证据冲突时优雅降级 NEEDS_HUMAN_REVIEW"}],
    "6.3.3": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "状态图编排思想对照：自研显式 FSM 门控与主流工作流图架构异同"}],
    # W06-W12 Algorithms III (Backtracking, Greedy, DP, Graph BFS/Topo, Review)
    "6.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "回溯决策树三步模板（做选择 path.append → 递归 → 撤销 path.pop）视觉图解"}],
    "6.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "排列/组合/子集核心区分与「先排序 + i > start 同层去重剪枝」图解"}],
    "6.4.3": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "回溯搜索经典变体（括号生成、字母组合、单词搜索、回文分割）决策树模型"}],
    "7.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "贪心局部最优 vs 动态规划状态表边界判定（股票、跳跃游戏、划分字母区间）"}],
    "7.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "DP 五部曲与一维高频题（爬楼梯、打家劫舍、最大子数组、零钱兑换、LIS）视觉速查"}],
    "8.4.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "二维 DP 状态转移格（dp[i-1][j-1] / 上 / 左 → dp[i][j]）：网格路径、LCS 与编辑距离"}],
    "8.4.2": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "背包遍历顺序铁律：0-1 背包容量倒序防重复选 vs 完全背包容量正序"}],
    "9.3.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "网格 DFS（岛屿数量 LC 200）与多源 BFS（腐烂橘子 LC 994 齐入队）图解"}],
    "9.3.2": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "Kahn 入度表拓扑排序（课程表 LC 207 判环）与 Trie / 矩阵热题速查"}],
    "10.3.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "W01–W09 标红错题复盘总览：回溯剪枝、DP 状态表与图论 BFS/拓扑模板"}],
    "11.3.1": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "45 分钟双题限时模考高频模板速查：回溯、DP 状态转移与图论 BFS"}],
    "11.3.2": [{"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "ACM 笔试 sys.stdin 一次读入模板与高频图论/DP 核心结构速查"}],
    "12.2.2": [
        {"type": "static", "path": "./assets/studio_figs/algo-window-stack-lru.webp", "caption": "高频手撕默写（上）：滑动窗口、O(1) LRU、单调栈与 Top-K 小顶堆"},
        {"type": "static", "path": "./assets/studio_figs/algo-backtrack-dp-graph.webp", "caption": "高频手撕默写（下）：回溯去重、DP 状态转移与图论拓扑排序"},
    ],
    # W07-W08 Temporal Split Evaluation, Ablation, RAGAS & Iteration
    "7.1.1": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "黄金标注集构建原则：正样本 + 报错极像的困难负样本 + 时间切分防泄题"}],
    "7.1.2": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "Temporal Split 时间防泄露铁律：检索库严格过滤 created_at < T 且排除 Query 自身"}],
    "7.2.1": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "检索层量化指标：Recall@5（进没进前 5）与 MRR（排第几位）评测板"}],
    "7.2.2": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "决策层与工程层量化指标板：Precision、误判率、Schema 合规率、P95 与单次成本"}],
    "7.2.3": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "V1 → V2 → V2.5 → V3 阶梯消融实验设计与 47 条小规模回归集诚实工程口径"}],
    "7.2.4": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "确定性 Ground Truth 离线回归（零成本可复现）vs LLM-as-a-Judge 互补评测图解"}],
    "7.2.5": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "RAGAS 三元组诊断体系（Context Recall / Faithfulness / Answer Relevancy）对照表"}],
    "7.3.1": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "基于 agent_traces 的失败样本三段归因：检索漏召回 vs 规则抽错 vs Agent 决策失误"}],
    "8.2.1": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "Bad Case 驱动调优闭环：按归因定向优化检索权重、正则规则与工具描述"}],
    "8.2.2": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "自动化回归脚本复跑对比：用真实 Git Commit 记录 V1→V3 指标演进"}],
    # W08 Computer Network (TCP, HTTP/2, TLS, SSE vs WebSocket, MQ)
    "8.3.1": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "TCP 三次握手、四次挥手（TIME_WAIT 2MSL 与 CLOSE_WAIT）核心状态与排障图解"}],
    "8.3.2": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "HTTP/1.1 队头阻塞演进至 HTTP/2 二进制分帧多路复用全链路位置图"}],
    "8.3.3": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "HTTPS / TLS 混合加密（非对称协商会话密钥 + 对称加密正文）与 CA 证书防中间人图解"}],
    "8.3.4": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "AI 应用流式输出选型对照表：为什么 SSE（纯 HTTP + 自动重连 + 断线感知）胜出"}],
    "8.3.5": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "从输入 URL 到页面展示完整网络链路：DNS → TCP → TLS → HTTP/2 → 反向代理"}],
    "8.3.6": [{"type": "static", "path": "./assets/studio_figs/network-tcp-tls-sse.webp", "caption": "TCP CLOSE_WAIT/TIME_WAIT 线上排障指南与消息队列「不丢、不重、保序」三板斧"}],
    # W08-W10 Frontend, Testing, Observability, Cloud Deploy & Linux Ops
    "8.1.1": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "Vite + React 核心演示前端在云端生产拓扑中的位置与任务状态流转闭环"}],
    "8.1.2": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "折叠式 Agent Trace 面板与全链路 trace_id JSON 日志可视化架构"}],
    "8.1.3": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "维护者「有用 / 无用」反馈按钮对接 user_feedback 闭环落库架构"}],
    "9.1.1": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "pytest + pytest-asyncio 异步单测/集成测试与四大核心用例矩阵"}],
    "9.1.2": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "Mock 外部 GitHub API 与 LLM API 实现 0 Token 离线秒跑 CI 测试闭环"}],
    "9.1.3": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "四大必测核心用例：规则提取、幂等去重、引用强校验拦截、LLM 超时降级"}],
    "9.2.1": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "结构化 JSON 日志 + 一根 trace_id 贯穿 FastAPI → ARQ Worker → agent_traces"}],
    "9.2.2": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "/health 健康探活接口（同时校验 PG & Redis 连通性）在生产部署中的守护作用"}],
    "9.2.3": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "Docker Compose 一键编排与健康检查 v1.0 封版生产拓扑图"}],
    "10.1.1": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "轻量云服务器（2C4G）开放 80/443 与 Docker Compose 线上生产架构图"}],
    "10.1.2": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "Caddy 反向代理自动签发 HTTPS 证书与前后端路由转发架构"}],
    "10.1.3": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "线上防刷双保险：Redis 单 IP 滑动窗口限流 + 全局每日 LLM 配额上限"}],
    "10.1.4": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "首页 3 个经典 Pydantic 一键体验案例与 Trace 演示前端拓扑"}],
    "10.2.1": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "真实用户试用反馈（user_feedback）驱动微迭代闭环架构"}],
    "10.2.2": [{"type": "static", "path": "./assets/studio_figs/cicd-obs-deploy.webp", "caption": "Linux 线上排障五大急救命令速查（logs / stats / free / df / ss / grep）"}],
    # W11-W13 Interview E2E Narrative, Stress Tests & Scaling
    "11.1.2": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "5 分钟简版 & 15 分钟深挖版项目讲解主线：6 步串联全栈工程亮点"}],
    "11.2.1": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "一条请求串通第 1–10 章全部八股：FastAPI → Redis → ARQ → PG → Agent → 校验降级"}],
    "12.1.1": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "高压压测 Q1 锚点：拔掉 LLM 切 hybrid_rules 兜底 + 消融量化增益对比"}],
    "12.1.2": [{"type": "static", "path": "./assets/studio_figs/eval-temporal-ragas.webp", "caption": "高压压测 Q2 锚点：Temporal Split created_at < T 防时间泄露与排自身"}],
    "12.1.3": [{"type": "static", "path": "./assets/studio_figs/structured-citation-security.webp", "caption": "高压压测 Q3 锚点：引用白名单强校验拦截伪造编号 + 生命周期检测降级人工"}],
    "12.1.4": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "高压压测 Q4 锚点：1 仓库扩 1,000 仓库 / 50 QPS 瓶颈识别与四阶渐进扩容路线图"}],
    "12.1.5": [{"type": "static", "path": "./assets/studio_figs/agent-fsm-mcp-memory.webp", "caption": "高压压测 Q5 锚点：为何自研受控 FSM + 原生 Tool Calling + 只读 MCP 而非黑盒框架"}],
    "12.1.6": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "高压压测 Q6 锚点：用 agent_traces 精准定位 Bad Case 根因并完成回归修复"}],
    "12.2.1": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "全真模拟面试三板块全景：算法手撕 + 6 步项目深挖链 + 扩容压测锚点"}],
    "12.2.3": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "三梯队投递表规划与全栈能力亮点对照全景"}],
    "13.1": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "春招开投策略：热身厂试水 → 三梯队全面铺开与核心项目话术速览"}],
    "13.2": [{"type": "static", "path": "./assets/studio_figs/interview-e2e-scaling.webp", "caption": "面试后 24 小时录音复盘与六大压测盲区动态修补飞轮"}],
}


def pick_svg_diagram(code: str) -> str:
    if code.startswith(("1.1", "1.2", "2.1")):
        return "python-engineering"
    if code.startswith("1.3"):
        return "network-tcp-sse"
    if code.startswith("1.4"):
        return "algo-window"
    if code == "2.3.3" or code.startswith("3.4"):
        return "mvcc-locks"
    if code.startswith(("2.2", "2.3")):
        return "btree-index"
    if code == "2.4.3":
        return "algo-lru"
    if code.startswith(("2.4", "3.5")):
        return "algo-window"
    if code.startswith("3.1"):
        return "inverted-bm25"
    if code.startswith("3.2"):
        return "vector-hnsw"
    if code.startswith("3.3"):
        return "hybrid-rrf"
    if code.startswith("4.1"):
        return "redis-arch"
    if code.startswith("4.2.0") or code.startswith("5.3"):
        return "python-gil-asyncio"
    if code.startswith("4.2"):
        return "async-arq-sse"
    if code.startswith("4.3"):
        return "idempotency-lock"
    if code.startswith(("4.4", "5.4", "6.4", "7.4", "8.4", "9.3", "10.3", "11.3")):
        return "algo-tree-dp"
    if code.startswith(("5.1", "5.2")):
        return "agent-fsm-mcp"
    if code.startswith(("6.1", "6.2", "6.3")):
        return "citation-gate"
    if code.startswith(("7.1", "7.2", "7.3", "8.2")):
        return "eval-temporal"
    if code.startswith("8.3"):
        return "network-tcp-sse"
    if code.startswith(("8.1", "9.", "10.")):
        return "deploy-testing"
    return "agent-fsm-mcp"


# Granular per-section textbooks so ZERO chapter has thin 1-paragraph filler or mismatched code!
SECTION_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "1.1": {
        "sourceBadge": "W01 Day 1 现代 Python 工程",
        "intuition": "用 `uv` 锁环境、用现代类型注解明确契约、按 `api/service/db/core` 四层解耦并用 `pydantic-settings` 隔离 `.env` 密钥。",
        "deepSections": [
            {"title": "类型注解与模块化分层", "body": "Python 3.11+ 直接使用 `list[str]`、`str | None`、`Literal` 与 `Enum`，路由层专注协议转换，业务与 SQL 下沉 `service/db` 实现多入口复用。"},
            {"title": "密钥安全隔离铁律", "body": "所有数据库连接串和 API Key 通过 `pydantic-settings` 从 `.env` 注入，`.env` 必须写进 `.gitignore` 绝不入 Git。"},
        ],
        "projectAnchor": "IssueLens 后端骨架已按四层规范完成落地。",
        "codeLang": "python",
        "codeExample": "from pydantic_settings import BaseSettings\nclass Settings(BaseSettings):\n    database_url: str\n    github_token: str | None = None\n    model_config = {'env_file': '.env'}",
        "interviewStandard": ["现代 Python 后端通过四层解耦让检索与业务核心可被 API、Worker 与离线评测共同复用，并由 pydantic-settings 严格隔离密钥。"],
        "interviewQA": [{"q": "为什么不要在 FastAPI 路由函数里直接写 SQL？", "a": "路由层应专注校验和协议包装；把 SQL 下沉到 db/service 后，ARQ 异步 Worker 与离线评测脚本可直接复用，且更方便 Mock 单测。"}],
    },
    "1.2": {
        "sourceBadge": "W01 Day 2 FastAPI 与容器化",
        "intuition": "FastAPI 用 `APIRouter` 组织清晰接口并自动生成校验与文档，配合规范 Git 提交让仓库从第 1 天就像成熟工程。",
        "deepSections": [
            {"title": "APIRouter 模块化 & response_model 脱敏", "body": "按资源域拆路由挂在 `/api/v1`，声明 `response_model` 自动过滤内部敏感字段，配合全局异常处理返回统一 JSON 错误码。"},
            {"title": "规范化 Git 提交历史", "body": "坚持 `feat:` / `fix:` / `docs:` / `test:` 原子提交并维护完善 `.gitignore`，让面试官翻 GitHub 提交树一眼看出扎实迭代过程。"},
        ],
        "projectAnchor": "IssueLens 接口路由与容器编排已按规范落地。",
        "codeLang": "python",
        "codeExample": "router = APIRouter(prefix='/api/v1/search', tags=['search'])\n@router.post('/candidates', response_model=CandidateSearchResp)\nasync def search_candidates(req: CandidateSearchReq, db: AsyncSession = Depends(get_db)):\n    return await hybrid_search(db, req)",
        "interviewStandard": ["FastAPI 通过 APIRouter 模块化分治和 response_model 自动做输出脱敏校验，辅以规范化 Git Commit 展现清晰工程演进。"],
        "interviewQA": [{"q": "FastAPI 里配置 `response_model` 除了生成文档还有什么实际安全作用？", "a": "它会严格按响应模型字段裁剪返回字典，即使业务层不慎把内部密码哈希或冗余数据库字段一起传出，也会被自动剥离防数据泄漏。"}],
    },
    "1.3": {
        "sourceBadge": "W01 Day 2 HTTP 协议与 httpx",
        "intuition": "外部 API 调用必须分清 HTTP 幂等语义与状态码重试边界，并在 `httpx.AsyncClient` 里把连接超时与读超时彻底配齐。",
        "deepSections": [
            {"title": "HTTP 动词幂等性与高频状态码分级", "body": "`GET/PUT/DELETE` 幂等，`POST` 默认非幂等；`429/502/503/504` 属可重试瞬时错，`400/401/404` 快速失败不重试。"},
            {"title": "httpx.AsyncClient 细粒度超时控制", "body": "拆分 `connect=5.0, read=15.0, write=5.0, pool=5.0`，既能快速暴露网络不通，又给慢响应留出缓冲，绝不无超时挂死协程。"},
        ],
        "projectAnchor": "W01 Day 2–3 已基于 `httpx` 实现稳定的 GitHub API 批量抓取管道。",
        "codeLang": "python",
        "codeExample": "timeout = httpx.Timeout(connect=5.0, read=15.0, write=5.0, pool=5.0)\nasync with httpx.AsyncClient(timeout=timeout) as client:\n    resp = await client.get(url, headers={'Authorization': f'Bearer {token}'})",
        "interviewStandard": ["HTTP 通信中需按状态码严格区分可重试瞬时错与不可重试业务错，并在 httpx 中拆分连接与读取超时杜绝协程无限挂起。"],
        "interviewQA": [{"q": "401 和 403 状态码的本质区别是什么？", "a": "401 代表未认证或凭证失效（不知道你是谁）；403 代表身份已识别但权限不足或触发配额限制（知道你是谁但拒绝放行）。"}],
    },
    "1.4": {
        "sourceBadge": "W01 算法专题一 · 哈希、双指针与前缀和",
        "intuition": "用哈希表把查找降到 O(1)，用双指针把嵌套循环压成一次扫描，用前缀和 + 哈希通杀含负数的区间和问题。",
        "deepSections": [
            {"title": "哈希表与双指针核心不变量（LC 1 / 49 / 128 / 283 / 11 / 15）", "body": "LC 128 只从 `x-1 not in s` 起点开扫防退化 O(N²)；LC 11 每次移动更短那根柱子绝不漏解；LC 15 排序后内外双层去重并同步移动 `left+=1; right-=1`。"},
            {"title": "前缀和 + 哈希（LC 560）与两趟滚雪球（LC 238）", "body": "LC 560 初始 `cnt={0:1}` 且必先查 `pre-k` 再存 `pre`；LC 238 先 `res[i]=left` 再 `left*=nums[i]`，O(1) 额外空间搞定！"},
        ],
        "projectAnchor": "专题一 9 题已全部完成 48h 盲敲验收 `[x]`！",
        "codeLang": "python",
        "codeExample": "cnt, pre, ans = {0: 1}, 0, 0\nfor x in nums:\n    pre += x\n    ans += cnt.get(pre - k, 0)\n    cnt[pre] = cnt.get(pre, 0) + 1",
        "interviewStandard": ["含负数的子数组和因无单调性须用前缀和+哈希 O(N) 求解，初始 {0:1} 且严格先查再存；三数之和排序后双指针收缩并做两层去重。"],
        "interviewQA": [{"q": "LC 11 盛最多水的容器，双指针遇到左右柱子一样高时随便移哪边会漏掉最优解吗？", "a": "不会！设当前高为 `h`、宽为 `w`，保留任意一边往内缩宽度必小于 `w`，而水面高度最多仍受限于 `h`，因此以当前两端中任意一根为边界的更窄组合面积必严格小于 `h * w`，绝不会漏解！"}],
    },
    "3.5": {
        "sourceBadge": "W03 算法专题三 · 栈、单调栈与堆",
        "intuition": "普通栈处理最近嵌套匹配，**单调栈存下标 O(N) 找左右首个更大/更小元素**，**Python 小顶堆 `heapq` 以 O(N log K) 内存友好地通杀 Top-K**！",
        "deepSections": [
            {"title": "单调栈模板（LC 739 每日温度 / LC 42 接雨水）", "body": "栈内只存**数组下标**并保持对应值单调递减；新元素比栈顶大时，说明栈顶苦等的「右边第一个更大元素」来了，循环 `pop()` 结算距离或蓄水凹槽宽度！"},
            {"title": "Python heapq 求 Top-K（LC 215 / LC 347）与合并区间（LC 56）", "body": "`heapq` 默认是小顶堆：求第 K 大只需维持大小为 K 的小顶堆，每来新元素 `heappushpop`，堆顶即答案（O(N log K)）。合并区间统一先按左端点排序再线性归并。"},
        ],
        "projectAnchor": "与后端检索 Top-K 排序天然呼应，W03 算法核心专题。",
        "codeLang": "python",
        "codeExample": "# LC 739 每日温度：单调递减栈 O(N)\nst, ans = [], [0] * len(temps)\nfor i, t in enumerate(temps):\n    while st and temps[st[-1]] < t:\n        idx = st.pop()\n        ans[idx] = i - idx\n    st.append(i)",
        "interviewStandard": ["单调栈通过维护栈内下标对应值的单调性，在 O(N) 时间内一次性求出每个元素左右首个更大或更小位置；海量流式 Top-K 问题使用大小为 K 的小顶堆将空间压至 O(K)。"],
        "interviewQA": [{"q": "求 10 亿个数里最大的 100 个，用排序还是堆？", "a": "用大小为 100 的小顶堆！全量排序 O(N log N) 且内存直接 OOM；小顶堆只需 O(100) 内存，单趟流式扫描 O(N log 100) 即可精确找出。"}],
    },
    "4.1": {
        "sourceBadge": "W04 Redis 底层原理与结构选型",
        "intuition": "Redis 靠「纯内存 + `epoll` 多路复用 + 紧凑底层编码」跑出 10 万 QPS，但正因命令执行单线程，线上严禁 `KEYS *` 和阻塞大 Key 操作！",
        "deepSections": [
            {"title": "五大结构项目落点 + 过期与淘汰", "body": "`String` 做缓存/锁、`Hash` 存任务快照、`List/Stream` 做异步队列、`ZSet` 用时间戳做滑动窗口限流；过期靠定期随机抽查 + 访问惰性删除，内存满按 `allkeys-lru`/`lfu` 淘汰。"},
            {"title": "持久化演进：RDB vs AOF vs 混合持久化", "body": "RDB 定时快照（体积小、重启恢复飞快，但可能丢最后几分钟）；AOF 追加每条写命令（安全性高，但文件大回放慢）；Redis 4.0+ 混合持久化采用「RDB 全量头部 + 增量 AOF 尾部」兼得快与稳！"},
        ],
        "projectAnchor": "W04 全面接入本地 Redis 支撑队列、锁、缓存与单 IP 限流。",
        "codeLang": "bash",
        "codeExample": "# ZSet 滑动窗口限流核心（清掉窗口外时间戳 -> 统计剩余请求数）\nZREMRANGEBYSCORE rl:ip:1.2.3.4 0 <now-60>\nZCARD rl:ip:1.2.3.4\nZADD rl:ip:1.2.3.4 <now> <req_uuid>",
        "interviewStandard": ["Redis 单线程极速源于纯内存、epoll IO 多路复用和无锁切换，线上应避免 KEYS * 等阻塞命令；持久化采用 RDB+AOF 混合模式兼顾恢复速度与数据安全。"],
        "interviewQA": [{"q": "Redis 执行 `BGSAVE` 生成 RDB 快照时，主线程还能继续处理读写吗？", "a": "可以！`BGSAVE` 会 `fork()` 一个子进程写盘，利用操作系统 **Copy-On-Write（写时复制）** 机制共享内存页；注意仅在 `fork()` 瞬间会短暂阻塞主线程，且写多时会产生额外内存拷贝开销。"}],
    },
    "4.2": {
        "sourceBadge": "W04 异步任务队列（ARQ）与 SSE",
        "intuition": "把耗时 3–20 秒的 AI 分诊从 HTTP 同步请求中彻底拆出：FastAPI 秒回 `job_id`，ARQ 独立异步 Worker 后台消费重试，前端通过 SSE 实时看到每步进度！",
        "deepSections": [
            {"title": "ARQ 异步 Worker 工程实战", "body": "ARQ 原生基于 Python `asyncio` + Redis，与 FastAPI 共享同一套异步数据库与 `httpx` 客户端，支持独立进程并发消费、任务超时中断与自动指数退避重试。"},
            {"title": "队列选型边界：Redis/ARQ vs RabbitMQ/Celery vs Kafka", "body": "轻量中小并发异步任务首选 Redis/ARQ（运维极简）；复杂路由/死信优先队列选 RabbitMQ；十万级以上削峰填谷、多业务消费组独立回溯选 Kafka。"},
        ],
        "projectAnchor": "W04 死线 1 核心交付物：FastAPI 接单 + ARQ Worker 执行 + SSE 实时流推送。",
        "codeLang": "python",
        "codeExample": "async def run_triage_job(ctx, job_id: str):\n    await transition_status(job_id, JobStatus.RETRIEVING)\n    candidates = await hybrid_search_for_job(job_id)\n    await transition_status(job_id, JobStatus.COMPLETED, candidates=candidates)\n\nclass WorkerSettings:\n    functions = [run_triage_job]\n    max_jobs = 10\n    job_timeout = 30",
        "interviewStandard": ["长耗时 AI 分诊通过 FastAPI 异步接单返回 job_id + ARQ 独立 Worker 消费解耦，避免 HTTP 超时并原生支持并发控制与自动重试。"],
        "interviewQA": [{"q": "为什么不直接用 FastAPI 内置的 `BackgroundTasks` 跑分诊任务，而要引入 ARQ 独立 Worker？", "a": "`BackgroundTasks` 跑在 Web 进程内存里，一旦容器重启/发版正在跑的任务直接永久丢失，且无法跨进程水平扩容或自动重试；ARQ 经 Redis 持久化队列与独立 Worker 进程彻底解决可靠性与扩展性问题。"}],
    },
    "4.3": {
        "sourceBadge": "W04 重试策略与高可靠设计",
        "intuition": "遇到外部错误别无脑循环猛撞——先分清「可重试瞬时错」vs「不可重试业务错」，再用 **指数退避 + Jitter 随机抖动** 彻底避免压垮下游的重试风暴！",
        "deepSections": [
            {"title": "可重试 vs 不可重试错误边界", "body": "网络超时、连接重置、`429 Too Many Requests`、`502/503/504` 值得有限次重试；`400 参数错`、`401/403 权限错`、`404 不存在` 立刻快速失败，重试纯属浪费资源。"},
            {"title": "为什么指数退避后面必须加随机抖动（Jitter）？", "body": "若下游宕机 5 秒，1,000 个请求如果都严格按 `1s → 2s → 4s` 同步重试，会在第 1/3/7 秒形成整齐的流量海啸把刚恢复的下游再次打趴；加上随机抖动把重试点均匀打散，平滑保护下游！"},
        ],
        "projectAnchor": "W04 & W06 贯穿 GitHub 抓取、Rerank 与 LLM 调用全链路的重试护栏。",
        "codeLang": "python",
        "codeExample": "for attempt in range(3):\n    try:\n        return await call_upstream()\n    except RetryableError:\n        if attempt == 2: raise\n        delay = (2 ** attempt) + random.uniform(0.1, 0.8)  # 指数退避 + Jitter\n        await asyncio.sleep(delay)",
        "interviewStandard": ["重试机制必须先剔除 400/404 等不可重试错误，再对超时、429、5xx 实施带最大次数上限的指数退避加随机抖动，防止并发齐发引发重试风暴。"],
        "interviewQA": [{"q": "线上如果下游 LLM 接口持续报错 503，重试都失败了怎么防止拖垮整个服务？", "a": "触发有限次退避失败后直接熔断并优雅降级返回 `NEEDS_HUMAN_REVIEW` + 非 LLM 混合检索候选，绝不无限重试堆积 Worker 队列。"}],
    },
    "4.4": {
        "sourceBadge": "W04 算法专题四 · 二叉树基础（DFS 与 BFS）",
        "intuition": "二叉树递归只需想清一件事：**「我把左右子树当黑盒，它们分别给我返回什么，我怎么拼出当前节点的答案？」**；按层看树（层序/右视图）一律上 `collections.deque` BFS 模板！",
        "deepSections": [
            {"title": "树形递归 DFS 三步心法（最大深度 / 翻转 / 对称 / 直径）", "body": "① 明确递归函数返回值含义；② 写空节点基准 `if not root: return ...`；③ 后序汇总左右子结果（如 LC 543 二叉树直径：递归返回子树高度，顺手用 `left_h + right_h` 更新全局最大直径）。"},
            {"title": "BFS 层序队列标准模板（LC 102 / LC 199 右视图）", "body": "外层 `while q:`，内层先锁死本层节点数 `for _ in range(len(q)):` 批量弹出，确保精确分层；右视图只需记录每层最后一个弹出的节点！"},
        ],
        "projectAnchor": "W04 算法 10 题主战场，建立条件反射级的 DFS 递归与 BFS 层序手感。",
        "codeLang": "python",
        "codeExample": "from collections import deque\ndef level_order(root):\n    if not root: return []\n    q, res = deque([root]), []\n    while q:\n        level = []\n        for _ in range(len(q)):  # 锁死当前层长度\n            node = q.popleft()\n            level.append(node.val)\n            if node.left: q.append(node.left)\n            if node.right: q.append(node.right)\n        res.append(level)\n    return res",
        "interviewStandard": ["二叉树 DFS 递归通过明确子问题返回定义与后序汇总化繁为简；BFS 层序遍历靠 deque 并在每轮锁定 len(q) 实现精确分层。"],
        "interviewQA": [{"q": "为什么 BFS 队列要用 `collections.deque` 而不要用普通 Python `list.pop(0)`？", "a": "`list.pop(0)` 每次删除队首都要把后面全部元素向前挪一位，时间复杂度 O(N)，整棵树会退化成 O(N²)；`deque.popleft()` 底层是双向链表块，严格 O(1)！"}],
    },
    "5.1": {
        "sourceBadge": "W05 LLM API 工程调用与上下文裁剪",
        "intuition": "调大模型绝不只是发个字符串拿回复——核心在于**OpenAI-Compatible 多厂商解耦 + 判重低 `temperature` 控方差 + Context Budgeting 剪掉万字噪音日志保信噪比**！",
        "deepSections": [
            {"title": "OpenAI-Compatible 客户端 & 参数调优直觉", "body": "通过统一配置 `base_url / api_key / model` 随时在 DeepSeek、Qwen、硅基流动间无缝切换；分诊判重任务必设 `temperature=0.0`、`max_tokens` 与硬 `timeout`，并把每次 `usage.prompt_tokens / completion_tokens` 落库核算单次成本。"},
            {"title": "Context Budgeting：对抗万字堆栈与 Lost in the Middle", "body": "GitHub Issue 常附带几万字重复日志，直接硬塞不仅贵而且稀释模型注意力！裁剪器按优先级分配 Token 预算：标题 + 提取出的版本/异常特征 + 首尾核心堆栈帧 + `OWNER/MEMBER` 维护者高权重评论，精准压到 2K–4K Token。"},
        ],
        "projectAnchor": "保障 IssueLens 12 周全量开发与离线消融评测总 API 成本稳控在 ¥30–80。",
        "codeLang": "python",
        "codeExample": "client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)\nresp = await client.chat.completions.create(\n    model=settings.llm_model,\n    messages=build_budgeted_messages(issue, candidates, max_chars=8000),\n    temperature=0.0,\n    max_tokens=800,\n    timeout=20.0,\n)",
        "interviewStandard": [
            "我们用 OpenAI-Compatible 异步客户端解耦大模型厂商，对判重任务设低 temperature 保证确定性与可评测性，并全量记录 Token 耗时账单。",
            "针对动辄数万字的 GitHub Issue 日志，采用结构优先的 Context Budgeting 裁剪堆栈与维护者评论，既省成本又避免长上下文注意力稀释。",
        ],
        "interviewQA": [{"q": "如果模型提示词太长触发上下文截断，你会从头部截还是从尾部截？", "a": "绝不简单粗暴截尾！Python Traceback 最关键的**根因异常行恰恰在堆栈最末尾**，而复现背景在开头；应采用「保留头部问题摘要 + 保留尾部 25 行堆栈 + 折叠中间重复帧」的策略。"}],
    },
    "5.2": {
        "sourceBadge": "W05 Tool Calling 与 FastMCP 协议",
        "intuition": "Function Calling 是一场严谨的 JSON 乒乓球，而 **MCP（Model Context Protocol）是把工具厨房标准化的 USB-C 通用接口**，让工具供给与 Agent 编排彻底解耦！",
        "deepSections": [
            {
                "title": "Tool Calling 完整协议四步交互循环",
                "body": "① 后端把工具 JSON Schema 放进 `tools` 参数发给模型 → ② 模型决定调用并返回 `tool_calls(id, name, arguments)` → ③ 后端校验参数、执行受控只读函数 → ④ 把执行结果包装成 `role='tool', tool_call_id=...` 追加进 `messages` 发下一轮。",
            },
            {
                "title": "FastMCP 只读封装 + 与 LangGraph/Dify 的取舍对照",
                "body": "原生状态机跑通后，用 ≤3h 借 FastMCP 将 2–3 个只读工具封装为 `stdio` 标准 MCP Server；并在 W06/W08 定向研读 LangGraph 状态图与 Dify Workflow DSL，能清晰讲出“何时自研轻状态机 vs 何时引入主流编排框架”。",
            },
        ],
        "projectAnchor": "W05 核心模块 + 决策 `D-08` FastMCP 快车道与 `D-10` 架构研读。",
        "codeLang": "python",
        "codeExample": "from mcp.server.fastmcp import FastMCP\nmcp = FastMCP('issuelens-readonly')\n\n@mcp.tool()\nasync def fetch_issue_comments(issue_number: int, limit: int = 5) -> list[dict]:\n    \"\"\"只读查询历史 Issue 的高权重维护者评论\"\"\"\n    return await issue_repo.get_maintainer_comments(issue_number, limit)",
        "interviewStandard": ["Tool Calling 通过 JSON Schema 约定工具契约并由后端受控执行回传结果，MCP 则将外部工具服务封装为标准化只读接口，实现工具供给与模型编排解耦。"],
        "interviewQA": [{"q": "为什么你们给 Agent 的工具全部严格限制为只读（Read-Only）？", "a": "遵循最小权限安全边界！大模型存在 Prompt 注入与幻觉误判风险，禁止 Agent 直接调用关闭 Issue 或写评论等不可逆写操作；Agent 只负责查证与给建议，真正写操作保留给维护者人工确认。"}],
    },
    "5.3": {
        "sourceBadge": "W05 操作系统并发、epoll 与 Python 内存",
        "intuition": "打通底层操作系统的三条血脉：进程/线程/协程的资源切换阶梯、`epoll` 红黑树 + 回调如何支撑 Redis 和 `asyncio` 万级并发、以及 Python 引用计数 + 分代 GC 如何防内存泄漏！",
        "deepSections": [
            {"title": "IO 多路复用演进：select vs poll vs epoll", "body": "`select` 每次拷贝全部 FD 集合进内核 O(N) 轮询且受 1024 上限限制；`poll` 去掉 1024 上限但仍 O(N) 遍历；**`epoll`** 在内核用红黑树存监听 FD，通过事件回调只把真正就绪的活跃连接塞进就绪链表返回（O(1)），是 Redis 与 `asyncio` 极速的共同基石！"},
            {"title": "Python 内存管理 & 6 大高频实测八股", "body": "引用计数为主（计数归零立刻回收）+ 标记清除/分代 GC 打破循环引用；牢记可变默认参数陷阱、深浅拷贝区别、装饰器本质、生成器 `yield` 惰性省内存与 `dict` 哈希扩容机制。"},
        ],
        "projectAnchor": "W05 底层八股总枢纽，直接把 OS、Redis 和 FastAPI 串成一个整体。",
        "codeLang": "python",
        "codeExample": "# 经典坑：可变默认参数陷阱（所有调用共享同一个 list!）\ndef bad_append(x, buf=[]): buf.append(x); return buf\n# ✓ 正解：用 None 哨兵每次现建新列表\ndef good_append(x, buf=None):\n    buf = [] if buf is None else buf\n    buf.append(x)\n    return buf",
        "interviewStandard": ["epoll 通过内核红黑树注册与就绪回调链表消除 select/poll 的 O(N) 全量轮询，是 Redis 和 Python asyncio 扛高并发的共同底层支柱；Python 靠引用计数实现即时回收，并靠标记清除和分代 GC 打破循环引用。"],
        "interviewQA": [{"q": "协程（Coroutine）为什么比操作系统线程轻量得多？", "a": "线程切换必须陷入操作系统内核态保存完整寄存器和内核栈（每个线程栈常占数 MB）；协程完全在用户态由事件循环调度切换，栈帧极小（仅几 KB），单进程轻松同时维护上万并发协程。"}],
    },
    "5.4": {
        "sourceBadge": "W05 算法专题五 · 二叉树进阶（BST/LCA）与二分查找",
        "intuition": "BST 永远记住「**中序遍历严格递增**」；最近公共祖先（LC 236 LCA）靠后序汇总左右返回值 5 行秒杀；二分查找死守一套**左闭右闭 `while l <= r`** 模板，这辈子不再写死循环！",
        "deepSections": [
            {"title": "BST 与最高频 LC 236 最近公共祖先（LCA）", "body": "验证 BST（LC 98）必须向下传递 `(low, high)` 区间上下界（不能只比当前节点和直接左右孩子！）；LC 236 LCA：若当前节点为空或等于 `p/q` 直接返回自己，递归求 `left/right`，若两边都非空说明 `p/q` 分居两侧、当前节点即 LCA，否则返回非空那侧！"},
            {"title": "统一左闭右闭二分查找模板（含旋转数组 LC 33）", "body": "无论常规查找还是找左右边界，一律用 `l, r = 0, len(nums) - 1; while l <= r:`，每次明确排除 `mid`（`l = mid + 1` 或 `r = mid - 1`），搜索空间严格缩小绝不死循环！旋转数组先看哪一半有序，再判 target 是否落入有序半边。"},
        ],
        "projectAnchor": "W05 算法 10 题核心（LC 236 LCA 为大厂一面最高频树题之一）。",
        "codeLang": "python",
        "codeExample": "# LC 236 最近公共祖先（后序递归 6 行封神模板）\ndef lowestCommonAncestor(root, p, q):\n    if not root or root is p or root is q:\n        return root\n    left = lowestCommonAncestor(root.left, p, q)\n    right = lowestCommonAncestor(root.right, p, q)\n    if left and right: return root\n    return left or right",
        "interviewStandard": ["验证 BST 必须递归传递合法值域上下界而非只比直接子节点；二分查找统一采用左闭右闭且每轮严格收缩 mid±1，彻底避免死循环与边界偏差。"],
        "interviewQA": [{"q": "为什么验证 BST 不能只判断 `root.left.val < root.val < root.right.val`？", "a": "因为 BST 要求左子树**所有节点**（含左子树的右孙子）都必须小于根节点！局部只看直接孩子会放过像 `[5, 1, 6, None, None, 3, 7]` 这种非法树。"}],
    },
    "6.1": {
        "sourceBadge": "W06 结构化输出与 Pydantic 自纠重试",
        "intuition": "开启模型 JSON 输出只是第一步，必须再过 **Pydantic v2 严格业务校验 + 捕获 `ValidationError` 回填错误触发 1 次自纠重试**，才能把概率文本变成后端敢信任的结构化契约！",
        "deepSections": [
            {"title": "为什么 JSON Mode 远远不够？", "body": "JSON Mode 只保证括号引号语法合法，管不住业务不变量（比如 `verdict=='DUPLICATE'` 却给 `duplicate_of=None`、`confidence` 飘成 `1.5`）；必须由 Pydantic `@model_validator` 守住全部业务规则。"},
            {"title": "带精确字段报错的 1 次自纠重试循环", "body": "捕获 `ValidationError` 后把 `e.errors()` 精准反馈给 LLM 要求修正（至多重试 1 次防死循环），实测能挽救绝大多数格式瑕疵；二次仍错直接记错误码 `SCHEMA_INVALID` 降级人工。",
            },
        ],
        "projectAnchor": "W06 支撑前端展示「结论 / 原帖链接 / 相似证据 / 关键差异 / 置信度」清晰结构化卡片。",
        "codeLang": "python",
        "codeExample": "class TriageDecision(BaseModel):\n    verdict: Literal['DUPLICATE', 'NOT_DUPLICATE', 'NEEDS_HUMAN']\n    duplicate_of: int | None = None\n    evidence: list[str] = Field(min_length=1)\n    key_diff: str\n    confidence: float = Field(ge=0.0, le=1.0)",
        "interviewStandard": ["大模型结构化输出必须结合 Pydantic v2 做业务级强校验，捕获 ValidationError 后回填精确字段错误触发至多 1 次自纠重试，仍失败则记录 SCHEMA_INVALID 降级人工。"],
        "interviewQA": [{"q": "为什么自纠重试次数要严格限制在 1 次？", "a": "如果模型连精确字段报错都改不对，多试 5 次不仅白烧延迟和 Token，还往往陷入反复错在同一个地方的死胡同；1 次自纠性价比最高，失败果断降级人工最稳。"}],
    },
    "6.3": {
        "sourceBadge": "W06 超时熔断与人工复核降级",
        "intuition": "生产级 AI 最可贵的品质是**知道自己何时不确定**——遇到证据冲突、生命周期矛盾或模型超时，果断降级 `NEEDS_HUMAN_REVIEW` 并保留非 LLM 检索候选，绝不硬编结论！",
        "deepSections": [
            {"title": "细粒度错误码分类与生命周期感知", "body": "明确区分 `GITHUB_TIMEOUT`、`LLM_TIMEOUT`、`SCHEMA_INVALID`、`CITATION_VERIFY_FAILED`；并感知原帖关闭状态与 Epic 层级，防止把新版本回归误关成旧帖重复。"},
            {"title": "定向研读 LangGraph 状态图思想（1.5h）", "body": "对照自研 80 行有限状态机与 LangGraph 的 Graph State / Checkpointer / Conditional Edges，能客观讲清不同复杂度的选型权衡。",
            },
        ],
        "projectAnchor": "W06 终极断网验收：拔掉 LLM API，系统零 500 崩溃，平滑输出 `NEEDS_HUMAN_REVIEW` + Top-5 非 LLM 候选。",
        "codeLang": "python",
        "codeExample": "except (httpx.TimeoutException, CitationVerifyError) as exc:\n    return TriageResponse(\n        status='NEEDS_HUMAN_REVIEW',\n        error_code=classify_error(exc),\n        candidates=hybrid_top5,  # 兜底保留非 LLM 检索成果\n    )",
        "interviewStandard": ["面向生产的高可靠 AI 系统通过细粒度错误码和生命周期检测识别风险，在超时、校验失败或证据冲突时优雅降级为 NEEDS_HUMAN_REVIEW 并保留非 LLM 候选。"],
        "interviewQA": [{"q": "降级给人工复核的比例怎么把控？", "a": "在 W07 离线评测集上联动观察「假阳性误判率」和「人工复核率」，调整置信度阈值将高危误判压到极低，同时把人工复核率控制在约 15%–25% 的高效区间。"}],
    },
    "6.4": {
        "sourceBadge": "W06 算法专题六 · 回溯决策树与去重",
        "intuition": "所有排列、组合、子集题本质都在画一棵决策树：**「选一个选项 → 递归进下一层 → 回溯撤销选择 (`path.pop()`)」**；唯一要盯死的细节是先排序区分「同层去重」与「树枝去重」！",
        "deepSections": [
            {"title": "回溯通用模板三要素（路径 / 选择列表 / 终止条件）", "body": "子集题在每个节点直接收集 `res.append(path[:])`（注意拷贝 `[:]`！）；组合题用 `start` 控制只往后选防重复；全排列用 `used` 布尔数组跳过已选元素。"},
            {"title": "同层去重黄金判断：`i > start and nums[i] == nums[i - 1]`", "body": "含重复数字求不重复组合/子集时，必须先 `nums.sort()`，再在循环里加 `if i > start and nums[i] == nums[i - 1]: continue`——含义是“同一树层里相同数字只能用第一次，绝不禁止不同树层向下继续选”。"},
        ],
        "projectAnchor": "W06 算法 9 题主线（46/78/17/39/22/79/131 + 链表进阶 24/138）。",
        "codeLang": "python",
        "codeExample": "# 组合总和 / 子集通用回溯模板\ndef backtrack(start: int, path: list[int], remain: int):\n    if remain == 0:\n        res.append(path[:])  # 务必拷贝快照!\n        return\n    for i in range(start, len(nums)):\n        if nums[i] > remain: break  # 排序后剪枝\n        path.append(nums[i])\n        backtrack(i, path, remain - nums[i])\n        path.pop()  # 撤销选择",
        "interviewStandard": ["回溯算法通过路径选择、递归探索和状态回撤遍历解空间树，记录答案时必须拷贝 path[:]，含重复元素去重需先排序再按同层去重条件剪枝。"],
        "interviewQA": [{"q": "回溯收集结果时直接写 `res.append(path)` 不加 `[:]` 会发生什么？", "a": "`path` 是全局复用的同一个列表引用，回溯结束后会被全部 `pop()` 清空，导致 `res` 里存的全是 `[[], [], []]` 空列表！必须浅拷贝 `path[:]`。"}],
    },
    "7.2": {
        "sourceBadge": "W07 四版本消融实验与 Bad Case 三层归因",
        "intuition": "用 V1（纯检索）→ V2（混合+RRF+规则）→ V2.5（+Rerank）→ V3（+受控 Agent）四组对照实验，配合 `agent_traces` 三层归因法，把优化变成有数据、有 Commit 的科学工程闭环！",
        "deepSections": [
            {"title": "Bad Case 三层精准归因法", "body": "拿 `agent_traces` 拆解每一个失败样本：① **检索层漏召回**（原帖压根不在 Top-20 → 调分词/版本号剥离/向量权重）；② **规则层抽错特征**（版本号或堆栈抽偏 → 升级正则）；③ **决策层误判**（原帖在候选里却判错 → 优化工具查评论或 Prompt 边界）。"},
            {"title": "一轮真实指标迭代留痕（W08）", "body": "针对 W07 定位的 5–8 个典型 Bad Case 定向修复后复跑同一评测集，把优化前后指标对比和 Git Commit 一起写进 README 与简历！"},
        ],
        "projectAnchor": "W07–W08 简历最硬核的量化亮点来源。",
        "codeLang": "text",
        "codeExample": "消融对比表模板（W07 填真实跑分，绝不编造）：\nVersion | Recall@5 | MRR  | 假阳性率 | 幻觉拦截 | P95延迟 | 单次Token\nV1 纯检索 |   --     |  --  |   --     |   --     |   --    |    0\nV2 混合+规则|  --    |  --  |   --     |   --     |   --    |    0\nV2.5+Rerank|  --    |  --  |   --     |   --     |   --    |    0\nV3 +受控Agent| --   |  --  |   --     |   --     |   --    |   --",
        "interviewStandard": ["通过四版本消融实验量化检索、精排和 Agent 每一层的精度增益与延迟成本，并用 agent_traces 按检索、规则、决策三层定位 Bad Case 形成可复现的迭代闭环。"],
        "interviewQA": [{"q": "为什么评测里既要看 Precision 也要看人工复核触发率？", "a": "如果不看人工复核率，只要把所有稍难的题全甩给人工，Precision 就能虚高到 100% 但系统毫无自动化价值；两个指标必须联合权衡。"}],
    },
    "7.4": {
        "sourceBadge": "W07 算法专题七 · 贪心与一维动态规划",
        "intuition": "贪心靠局部最优一步步推全局最优（跳跃游戏/股票）；动态规划不是玄学，死守 **DP 五部曲（状态定义 → 转移方程 → 初始化 → 遍历顺序 → 手算验算）**，一维高频题全是套路！",
        "deepSections": [
            {"title": "一维 DP 高频三剑客（打家劫舍 / 最大子数组和 / 零钱兑换 / LIS）", "body": "LC 198 打家劫舍：`dp[i] = max(dp[i-1], dp[i-2] + nums[i])`；LC 53 最大子数组和：`cur = max(x, cur + x)`；LC 322 零钱兑换（完全背包最值）：`dp[a] = min(dp[a], dp[a - coin] + 1)`，初始化 `float('inf')` 且 `dp[0] = 0`！"},
            {"title": "贪心高频直觉（LC 55/45 跳跃游戏 / LC 763 划分字母区间）", "body": "跳跃游戏只需维护当前能覆盖的最远下标 `max_reach`，不需要模拟每一步怎么跳；划分字母区间先记每个字符最远出现位置，扫到 `i == end` 立刻切一刀！"},
        ],
        "projectAnchor": "W07 算法 10 题核心（LC 322 零钱兑换与 LC 300 LIS 为面试超高频手撕题）。",
        "codeLang": "python",
        "codeExample": "# LC 322 零钱兑换（一维完全背包最少硬币数）\ndp = [float('inf')] * (amount + 1)\ndp[0] = 0\nfor coin in coins:\n    for a in range(coin, amount + 1):\n        dp[a] = min(dp[a], dp[a - coin] + 1)\nreturn dp[amount] if dp[amount] != float('inf') else -1",
        "interviewStandard": ["动态规划严守状态定义、转移方程、边界初始化、遍历顺序与小样例验算五部曲；零钱兑换等完全背包模型通过正序遍历容量实现物品可重复选取。"],
        "interviewQA": [{"q": "0-1 背包和完全背包在一维滚动数组里遍历顺序有什么本质区别？", "a": "0-1 背包每件物品只能用 1 次，容量必须**倒序遍历**防止同一物品被重复放入；完全背包物品可无限复用，容量**正序遍历**即可直接叠加使用！"}],
    },
    "8.4": {
        "sourceBadge": "W08 算法专题八 · 二维 DP、子序列与背包",
        "intuition": "遇到两个字符串比对（LCS、编辑距离）或网格走路径，立刻画一张 `dp[i][j]` 二维表：**每个格子只由左边、上边、左上角 3 个已算好的邻居推出来**！",
        "deepSections": [
            {"title": "双串二维 DP 王牌：最长公共子序列（LC 1143）& 编辑距离（LC 72）", "body": "定义 `dp[i][j]` 为 `s1[:i]` 与 `s2[:j]` 的答案（多开 1 行 1 列处理空串）：字符相等直接继承左上 `dp[i-1][j-1]`（LCS 加 1，编辑距离加 0）；不等时编辑距离取 `min(插入, 删除, 替换) + 1`！"},
            {"title": "0-1 背包拆分模型（LC 416 分割等和子集 / LC 139 单词拆分）", "body": "LC 416 先判总和是否为偶数，转化为容量 `sum//2` 的 0-1 背包（容量倒序更新 `dp[j] |= dp[j - x]`）；LC 139 单词拆分中 `dp[i]` 表示前 `i` 个字符能否由词典拼出。"},
        ],
        "projectAnchor": "W08 算法 10 题主攻，攻克大厂笔试/一面最具区分度的中档 DP 题。",
        "codeLang": "python",
        "codeExample": "# LC 72 编辑距离核心转移\nfor i in range(1, m + 1):\n    for j in range(1, n + 1):\n        if w1[i - 1] == w2[j - 1]:\n            dp[i][j] = dp[i - 1][j - 1]\n        else:\n            dp[i][j] = min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]) + 1",
        "interviewStandard": ["双字符串动态规划多开一行一列处理空串边界，dp[i][j] 仅依赖左、上、左上三个子问题；分割等和子集抽象为 0-1 背包并倒序更新一维滚动数组。"],
        "interviewQA": [{"q": "编辑距离的空间复杂度能从 O(M×N) 压到 O(N) 吗？", "a": "可以！每次计算第 `i` 行只需上一行和当前行左格，滚动保存 1 维数组并额外用单变量暂存旧左上角 `prev_diag` 即可把空间压到 O(min(M, N))。"}],
    },
    "8.1": {
        "sourceBadge": "W08 极简前端工作台联调（严控 ≤1 周）",
        "intuition": "你投的是后端 + AI 应用岗，前端工作台的目标是**干净、丝滑、把后端的 SSE 实时流、证据对照与折叠 Agent Trace 淋漓尽致演示给面试官看**，绝不在花哨特效上超期！",
        "deepSections": [
            {"title": "四大必做核心交互界面", "body": "① 顶部输入框粘贴 Issue 链接 + 首页 3 个一键预置经典案例；② 对接 `EventSource` 实时呈现状态机流转进度；③ 左右双栏展示「历史原帖证据 vs 关键差异」与 `NEEDS_HUMAN` 提示；④ **折叠式 Agent Trace 面板**（面试演示王牌！）+ 维护者「有用/无用」反馈入库 `user_feedback` 表。"},
        ],
        "projectAnchor": "W08 用 `Vite + React` 借助 AI 编码 3–4 天收工，重点联调 SSE 流式渲染与反馈落库。",
        "codeLang": "javascript",
        "codeExample": "const es = new EventSource(`/api/v1/jobs/${jobId}/stream`);\nes.onmessage = (e) => {\n  const ev = JSON.parse(e.data);\n  setStage(ev.status);\n  if (['completed', 'needs_human', 'failed'].includes(ev.status)) es.close();\n};",
        "interviewStandard": ["前端工作台严控工期，聚焦 SSE 状态流式反馈、候选证据与差异对照、可展开的 Agent Trace 轨迹以及维护者反馈落库四大核心演示闭环。"],
        "interviewQA": [{"q": "工作台里的「有用 / 无用」反馈按钮收集的数据有什么后续工程价值？", "a": "落库到 `user_feedback` 表后，标记为“无用”的真实案例可以直接回流扩充 W07 离线评测集的困难负样本库，形成线上数据飞轮驱动下一轮迭代！"}],
    },
    "8.3": {
        "sourceBadge": "W08 计算机网络高频核心",
        "intuition": "网络面试三大主线：TCP 靠三次握手/四次挥手/滑动窗口/拥塞控制打造可靠传输；HTTPS 用 CA + 非对称协商对称密钥兼顾安全与性能；HTTP/2 多路复用打破 HTTP/1.1 队头阻塞！",
        "deepSections": [
            {"title": "TCP 三次握手、四次挥手（TIME_WAIT 2MSL）与拥塞控制", "body": "三次握手防止延迟的失效旧 SYN 建立空连接浪费服务端资源；四次挥手因全双工需双方独立关闭发送通道；主动关闭方进 `TIME_WAIT` 等 `2MSL` 保末次 ACK 丢失可重传并让旧报文彻底消散；拥塞控制四阶段：慢启动 → 拥塞避免 → 快重传 → 快恢复。"},
            {"title": "HTTPS TLS 混合加密 & URL 到页面全链路", "body": "验证 CA 数字证书防中间人 → 非对称加密安全协商临时对称会话密钥 → 后续走高速对称加密。完整链路：DNS 解析 → TCP 三次握手 → TLS 握手 → HTTP 请求 → Caddy 反代 → FastAPI → 浏览器渲染。"},
        ],
        "projectAnchor": "贯穿 W01 HTTP、W08 SSE 流式通信与 W10 Caddy 自动 HTTPS 上线。",
        "codeLang": "text",
        "codeExample": "TCP 三次握手: SYN -> SYN+ACK -> ACK\nTCP 四次挥手: FIN -> ACK -> FIN -> ACK (主动方 TIME_WAIT 等 2MSL)\nHTTPS 握手:   CA 验公钥 -> 非对称协商对称密钥 -> AES 高速加密通信",
        "interviewStandard": ["TCP 三次握手防失效旧连接，四次挥手 TIME_WAIT 等 2MSL 保末次 ACK 重传并消散旧包；HTTPS 通过 CA 证书加非对称握手安全协商对称密钥，兼顾防中间人攻击与传输性能。"],
        "interviewQA": [{"q": "HTTP/2 多路复用彻底解决了所有队头阻塞吗？", "a": "只解决了应用层 HTTP/1.1 队头阻塞！因为 HTTP/2 所有并发流仍复用同一条 TCP 连接，一旦底层丢 1 个 TCP 包，整个 TCP 滑动窗口都得等重传（传输层队头阻塞）；HTTP/3 改用基于 UDP 的 QUIC 协议才彻底消除！"}],
    },
    "9.1": {
        "sourceBadge": "W09 工程化测试 · pytest 离线零成本回归",
        "intuition": "靠人工点网页测功能一改代码就漏测！用 **`pytest` + `pytest-asyncio` + Mock 外部 GitHub/LLM API**，1 秒离线跑完 4 大核心金钟罩测试，0 Token、100% 确定性！",
        "deepSections": [
            {"title": "必覆盖的 4 类核心自动化用例", "body": "① **规则提取器单测**（验证 `pydantic-core` 排除、版本号/异常类名/堆栈提取）；② **请求指纹幂等防重**（并发发 2 次只建 1 单）；③ **引用强校验拦截**（Mock LLM 吐伪造 `#999999` 必须被拦）；④ **超时降级测试**（Mock LLM 超时，验证任务落入 `NEEDS_HUMAN_REVIEW` 且保留非 LLM 候选）。"},
            {"title": "Mock 外部依赖的原则", "body": "绝不在单测里发真实公网 HTTP 或调收费大模型！用 `unittest.mock.AsyncMock` 或 `respx` 精准拦截外部边界，让任何新机器无网也能秒跑通过。",
            },
        ],
        "projectAnchor": "W09 死线 3（v1.0 封版）核心质量门禁。",
        "codeLang": "python",
        "codeExample": "@pytest.mark.asyncio\nasync def test_hallucinated_id_blocked(monkeypatch):\n    monkeypatch.setattr(llm_client, 'chat', AsyncMock(return_value=fake_bad_id_resp))\n    res = await run_triage(issue_num=10842, candidates=[10319, 10800])\n    assert res.status == 'NEEDS_HUMAN_REVIEW'\n    assert res.error_code == 'CITATION_VERIFY_FAILED'",
        "interviewStandard": ["通过 pytest-asyncio 与 AsyncMock 隔离 GitHub 和 LLM 外部依赖，实现零 Token 离线秒级回归，重点覆盖规则提取、幂等防重、引用幻觉拦截和超时降级四大核心路径。"],
        "interviewQA": [{"q": "单元测试里为什么要 Mock 外部大模型 API？", "a": "真实 LLM 接口慢、花钱、受网络波动影响且输出存在概率随机性，会导致 CI 频繁误报；Mock 掉外部边界后，单测能 100% 确定性地验证后端校验门禁与降级状态机是否正确工作。"}],
    },
    "9.2": {
        "sourceBadge": "W09 可观测性、健康探活与一键复现",
        "intuition": "线上排障最绝望的是满屏散乱的 `print()`！用**结构化 JSON 日志 + 贯穿 FastAPI → ARQ Worker → `agent_traces` 的统一 `trace_id` + 深度 `/health` 探活**，出事 10 秒锁死根因！",
        "deepSections": [
            {"title": "全链路 trace_id 与结构化 JSON 日志", "body": "FastAPI 中间件为每次请求生成唯一 `trace_id` 写入上下文，每条日志标准输出 `timestamp / level / trace_id / job_id / event / latency_ms`，并透传给 ARQ Worker 落入 `agent_traces` 表，一条 `grep trace_id` 串起完整请求一生！"},
            {"title": "/health 深度探活 + Dockerfile 层缓存优化", "body": "`/health` 真实执行 `SELECT 1` 与 `redis.ping()` 探测依赖连通性；Dockerfile 分离依赖安装层与代码复制层，配合 `ruff` 代码规范清理实现 v1.0 封版！"},
        ],
        "projectAnchor": "W09 死线 3 验收标准：任意新机器 `docker compose up` 一键启动跑通演示与测试。",
        "codeLang": "python",
        "codeExample": "@app.get('/health')\nasync def health_check(db: AsyncSession = Depends(get_db)):\n    await db.execute(text('SELECT 1'))\n    await redis_client.ping()\n    return {'status': 'ok', 'postgres': 'up', 'redis': 'up'}",
        "interviewStandard": ["通过结构化 JSON 日志和贯穿 FastAPI、ARQ Worker 与 agent_traces 的全局 trace_id 实现端到端可观测，配合探测 PG 与 Redis 的 /health 接口和健康检查容器编排完成一键复现封版。"],
        "interviewQA": [{"q": "为什么 `/health` 不能直接无脑 `return {'ok': True}`？", "a": "如果 PostgreSQL 或 Redis 已经断连但 `/health` 仍返回 200，负载均衡和监控会误以为服务健康而持续把流量打给故障节点；深度探活真实校验核心依赖才能第一时间摘除故障实例并告警。"}],
    },
    "9.3": {
        "sourceBadge": "W09 算法专题九 · 图论（DFS/BFS/拓扑排序）与前缀树",
        "intuition": "网格搜索（岛屿/腐烂橘子）用四方向偏移数组 + 原地标记防死循环；依赖判环（LC 207 课程表）一律上 **Kahn 入度表 BFS 拓扑排序**，模板清晰到闭眼都能敲对！",
        "deepSections": [
            {"title": "网格 DFS & 多源 BFS（LC 200 岛屿数量 / LC 994 腐烂的橘子）", "body": "LC 200 遇 `'1'` 计数 +1 并 DFS 把整片相连陆地淹成 `'0'`；LC 994 开头把**所有初始腐烂橘子同时入队**做多源 BFS，按层推进记录最短扩散分钟数。"},
            {"title": "拓扑排序（LC 207 课程表）& Trie 前缀树（LC 208）", "body": "拓扑排序建邻接表 `adj` + 入度数组 `indeg`，把所有 `indeg == 0` 的节点入队，每弹出 1 个把邻居入度减 1，归零再入队——最后判断弹出总数是否等于节点总数即可精确判环！"},
        ],
        "projectAnchor": "W09 春节周精简保手感 8 题，拓扑排序也是 DAG 多智能体任务编排的底层数据结构！",
        "codeLang": "python",
        "codeExample": "# LC 207 课程表：入度表 BFS 拓扑排序判环\nq = deque([i for i in range(n) if indeg[i] == 0])\nvisited = 0\nwhile q:\n    u = q.popleft()\n    visited += 1\n    for v in adj[u]:\n        indeg[v] -= 1\n        if indeg[v] == 0: q.append(v)\nreturn visited == n",
        "interviewStandard": ["网格连通块用 DFS/多源 BFS 解决，有向图依赖排程与判环采用基于入度表的 Kahn 拓扑排序，弹出节点数等于总节点数即无环。"],
        "interviewQA": [{"q": "拓扑排序在后端与 Agent 工程里有哪些真实应用？", "a": "多任务 DAG 依赖调度（如多个无依赖的 Agent 工具调用并行执行、有前后依赖的按拓扑层推进）、构建系统依赖解析与数据库迁移脚本排序。"}],
    },
    "10.1": {
        "sourceBadge": "W10 云服务器上线、Caddy HTTPS 与防刷保护",
        "intuition": "把演示站真正部署到公网 HTTPS 域名上，配上 **Caddy 5 行自动签证书 + Redis 单 IP 限流 + 全局每日 LLM 预算帽 + 3 个一键体验案例**，简历顶部挂上这个链接，面试转化率直接起飞！",
        "deepSections": [
            {"title": "Caddy 自动 HTTPS 反向代理", "body": "开放服务器 80/443 安全组端口，用 Caddy 几行配置自动申请续期 Let's Encrypt HTTPS 证书，同时原生支持 HTTP/2 与 SSE 流式透传，运维成本远低于手搓 Nginx + Certbot。"},
            {"title": "学生党防刷护钱包双保险", "body": "① Redis 滑动窗口单 IP 频率限制（如每分钟 5 次）；② 全局每日 LLM 调用总额度熔断（超限自动降级纯混合检索，绝不被恶意脚本刷爆账单）；③ 首页预置 3 个经典 Pydantic 一键体验案例（含困难负样本对比）降低面试官试用门槛！"},
        ],
        "projectAnchor": "W10 上线里程碑：获得可公开访问的 HTTPS 演示链接并邀请 3–5 位同学/学长真实试用。",
        "codeLang": "text",
        "codeExample": "# Caddyfile：极简自动 HTTPS + 反向代理\nissuelens.yourdomain.com {\n    reverse_proxy /api/* api:8000\n    reverse_proxy /* frontend:3000\n}",
        "interviewStandard": ["线上演示站通过 Docker Compose + Caddy 自动签发 HTTPS 并开启 HTTP/2，同时用 Redis 单 IP 限流和全局每日 LLM 调用上限防刷护账单，首页预置典型案例提升体验。"],
        "interviewQA": [{"q": "公开演示站不强制用户注册登录，怎么防止有人写脚本把你的大模型 API 余额刷光？", "a": "三层防刷：① 预置演示案例直接走缓存零 Token；② Redis 单 IP 滑动窗口限流拦截高频请求；③ 全局每日最大 LLM 调用硬配额熔断（超额后仍提供非 LLM 混合检索服务，保证零超支且站点不挂）。"}],
    },
    "10.2": {
        "sourceBadge": "W10 线上试用迭代与 Linux 运维排障实战",
        "intuition": "系统上线后遇到内存飙升、端口冲突或接口超时不要慌——手握 **7 条 Linux + Docker 排障核心命令**，3 分钟内精准揪出病灶！",
        "deepSections": [
            {"title": "线上排障黄金 4 步法（资源 → 日志 → 端口 → 慢 SQL）", "body": "① 看 CPU/内存/磁盘：`docker stats`、`top/htop`、`free -h`、`df -h`；② 追实时报错与 `trace_id`：`docker compose logs -f --tail=200 api | grep trace_id`；③ 查监听端口与冲突：`ss -tulpn`；④ 若 DB 慢查 `pg_stat_activity` + `EXPLAIN ANALYZE`。"},
            {"title": "真实试用反馈微迭代（留 Git Commit！）", "body": "邀请 3–5 位同学/学长试用并点「有用/无用」，把暴露出的真实交互或检索小问题整理成 Issue 并完成 1 轮带清晰 Commit 的微迭代，成为面试官超爱的真实运维故事！"},
        ],
        "projectAnchor": "W10 线上实战与运维排障双验收。",
        "codeLang": "bash",
        "codeExample": "# 1. 实时看各容器 CPU / 内存占用（防 OOM）\ndocker stats --no-stream\n# 2. 按 trace_id 串查完整错误链路\ndocker compose logs --tail 300 api worker | grep 'tr_9f2a8c'\n# 3. 查系统内存、磁盘和监听端口\nfree -h && df -h && ss -tulpn",
        "interviewStandard": ["线上故障排查按“资源水位(docker stats/free/df) → trace_id 结构化日志(docker compose logs/grep) → 端口网络(ss) → 数据库慢查询(EXPLAIN ANALYZE)”四步有序收敛。"],
        "interviewQA": [{"q": "容器里突然出现 `OOMKilled` (Exit Code 137) 怎么定位和修复？", "a": "用 `docker inspect` 确认 `OOMKilled: true`，看 `docker stats` 定位吃满内存的容器（常见原因如加载过大本地模型或全量把大表读进 Python 列表未分页/流式处理），通过流式分批处理、控制 Worker 并发数与在 Compose 设置合理 `mem_limit` 解决。"}],
    },
    "10.3": {
        "sourceBadge": "W10 算法收口 · 错题集中二刷与链表进阶",
        "intuition": "算法真正的分水岭不是刷过多少题，而是**消灭“看过题解以为会、两周后再写全忘光”的假会题**——集中二刷标红错题，再顺手补齐 K 组翻转/合并 K 链表！",
        "deepSections": [
            {"title": "链表与数组进阶 4 题核心套路（LC 25 / 148 / 23 / 31）", "body": "LC 25 K 个一组翻转链表：分段确认够 K 个 → 局部反转 → 接回前驱与后继；LC 23 合并 K 个升序链表：用小顶堆 `heapq` 存 `(node.val, idx, node)`，O(N log K) 优雅归并；LC 148 排序链表：快慢找中点 + 归并排序 O(N log N)。"},
        ],
        "projectAnchor": "W10 扫清 W01–W09 全部标红错题，为 W11 限时模拟铺平道路。",
        "codeLang": "python",
        "codeExample": "# LC 23 合并 K 个升序链表：小顶堆 O(N log K)（加序号 i 防止 val 相等比较 ListNode 报错！）\nheap = [(head.val, i, head) for i, head in enumerate(lists) if head]\nheapq.heapify(heap)\ndummy = cur = ListNode(0)\nwhile heap:\n    _, i, node = heapq.heappop(heap)\n    cur.next = node; cur = cur.next\n    if node.next: heapq.heappush(heap, (node.next.val, i, node.next))",
        "interviewStandard": ["通过集中无提示二刷消灭假会题；合并 K 个升序链表用小顶堆维护各链头节点，元组中加入链下标避免值相等时直接比较 ListNode 报错。"],
        "interviewQA": [{"q": "Python `heapq` 合并 K 链表时，为什么堆元素要放 `(node.val, i, node)` 而不是 `(node.val, node)`？", "a": "当两个链表当前节点 `val` 相等时，Python 元组会继续比较第二项 `node < other_node`，而 `ListNode` 默认没实现 `__lt__`，会直接炸 `TypeError`！塞入唯一下标 `i` 作为 tie-breaker 彻底规避。"}],
    },
    "11.3": {
        "sourceBadge": "W11 算法限时模拟与 ACM 输入输出实训",
        "intuition": "国内大厂笔试大多采用 **ACM 模式（自己写 `sys.stdin` 读输入、自己 `print` 输出）**，平时只在 LeetCode 核心代码模式刷题，上场极易因为不会读多组数据或 `input()` 太慢直接 TLE！",
        "deepSections": [
            {"title": "ACM 模式 Python 极速输入输出模板", "body": "数据量达到 `10^5` 行时，普通 `input()` 会因频繁刷新 I/O 超时！一律使用 **`data = sys.stdin.buffer.read().split()`** 一次性把全部 token 读进内存，用索引指针按需取 `int(data[ptr])`，速度直接提升 5–10 倍！"},
            {"title": "45 分钟限时双题模拟纪律", "body": "关闭 IDE 自动补全，随机抽 2 道 Hot 100 中等题限时 45 分钟完成，并养成边写边口述「思路 → 边界样例 → 时空复杂度」的白板面试节奏。"},
        ],
        "projectAnchor": "2026-12-20 审校重点补漏项：提前在 W10–W11 完成至少 2 次在线 ACM 输入输出实战！",
        "codeLang": "python",
        "codeExample": "import sys\n\ndef solve():\n    # 极速一次性读入全部 token，彻底告别 10^5 行 input() 超时！\n    tokens = sys.stdin.buffer.read().split()\n    if not tokens: return\n    it = iter(tokens)\n    n, k = int(next(it)), int(next(it))\n    nums = [int(next(it)) for _ in range(n)]\n    sys.stdout.write(f'{sum(nums[:k])}\\n')\n\nif __name__ == '__main__':\n    solve()",
        "interviewStandard": ["大厂 ACM 笔试在 Python 下必须用 sys.stdin.buffer.read().split() 配合迭代器极速读取，并用 sys.stdout.write 批量输出防大数据量 TLE。"],
        "interviewQA": [{"q": "Python 写深度递归 DFS 在 ACM 笔试里常报 `RecursionError`，怎么办？", "a": "Python 默认递归深度上限仅 1,000！在文件开头加 `sys.setrecursionlimit(200000)` 调高栈限（或直接改成显式栈迭代 DFS）。"}],
    },
    "11.": {
        "sourceBadge": "W11 高密度简历定稿与八股全链路串联",
        "intuition": "好简历绝不是“罗列用过的技术名词”，而是 **1 页高密度 STAR + 真实消融数据 + 顶部挂 GitHub 与公网 HTTPS 演示站**，面试时顺着 IssueLens 一条完整请求链路把全书八股串成你的绝对主场！",
        "deepSections": [
            {"title": "1 页简历黄金写法 & 5/15 分钟双版本讲稿", "body": "每条项目 bullet 严守「痛点 → 架构决策 → 真实量化收益」；提前写好 5 分钟电梯版与 15 分钟深挖版讲稿，并录制 2 分钟流畅演示视频（防面试现场网络波动翻车！）。"},
            {"title": "八股全链路串联法（把面试官带进主场）", "body": "从请求打进 FastAPI（HTTP/SSE/Asyncio）→ Redis 指纹幂等锁与限流 → ARQ 显式状态机 → PG16（B+Tree/MVCC/GIN/`pg_trgm`/`pgvector`/RRF）→ 受控 Agent + FastMCP + 引用强校验，每一个八股都能拿自己写过的真实代码与实测数字举例！"},
        ],
        "projectAnchor": "W11 核心收口交付（建议 01-31 W08 末就先出 1 页 v0.1 简历草稿倒推补洞！）。",
        "codeLang": "text",
        "codeExample": "5 分钟项目主线节奏：\n[30s] 痛点：开源重复 Issue 分诊成本高 + 纯大模型幻觉/贵/慢\n[90s] 非套壳底座：断点同步 5,856 条 + PG 混合检索 RRF + Redis 幂等异步 SSE\n[90s] 受控 Agent：80 行有限状态机预算护栏 + FastMCP + 后端引用强校验门禁\n[90s] 量化评测与排障：四版本消融数据 + Bad Case #1 (2.14.4) 真实修复闭环",
        "interviewStandard": ["简历坚持 1 页高密度 STAR 与真实消融实验数据，顶部附 GitHub 与可试用 HTTPS 演示站；面试时沿着请求主链路自然串联数据库、Redis、异步并发与 Agent 工程深挖。"],
        "interviewQA": [{"q": "面试官让你 3 分钟介绍一下你最得意的项目，最忌讳怎么讲？", "a": "最忌讳像念目录一样“我用了 FastAPI、PG、Redis、大模型，实现了增删改查”；应该直切「核心难题 → 为什么非套壳架构能解决 → 压测与消融评测真数据 → 一个真实 Bad Case 排障闭环」。"}],
    },
    "12.": {
        "sourceBadge": "W12–W13 项目高压压测、全真模面与梯度开投",
        "intuition": "把面试官最狠的 8 道灵魂拷问提前逐条打成肌肉记忆，通过 3 场全真模面暴露紧张盲区，再以「热身厂 → 全面铺开 T1/T2/T3 三梯队 + 24h 录音复盘」打赢春招实习战役！",
        "deepSections": [
            {"title": "8 大高压压测题核心破题锚点", "body": "① 拔掉 LLM 还能干啥 → `mode=hybrid_rules` 非 LLM 基线；② 防数据泄露 → Temporal Split `created_at < T` + 排除自身；③ 防幻觉误判 → 证据池白名单强校验 + 生命周期检测 + 降级人工；④ 1 仓扩 1,000 仓 50 QPS → 路由缓存 + Qdrant/ES 拆分 + Worker/Kafka 扩容；⑤ 为何自研状态机 → 轻量透明可控；⑥ 真实 Bad Case → `2.14.4` FTS 强绑漏召回 + Trace 定位！"},
            {"title": "三梯队梯度投递与 24 小时录音复盘飞轮", "body": "2 月中下旬先拿 3–5 家 AI 创业/中厂实战试水热身，3 月 1 日全面铺开大厂 AI 线（内推直推）+ AI 独角兽 + 稳妥中厂；每天保 1–2 道手热题，每场面试 24h 内必复盘修补盲区！"},
        ],
        "projectAnchor": "W12–W13 最终收官，稳稳拿下 2027 暑期后端 × AI Agent 优质实习 Offer！",
        "codeLang": "text",
        "codeExample": "1000 仓库 / 50 QPS 扩容瓶颈与演进顺序：\n1. LLM API 限流延迟先崩 -> 分级路由 + 指纹/语义缓存 + 队列削峰\n2. 单 PG 检索 IO 吃紧  -> 按 repo 分区，千万级拆 Qdrant/Milvus + ES\n3. 单 Worker 消费积压   -> 无状态 Worker 水平扩容 / 演进至 Kafka 分区\n4. 定时同步脚本超时     -> 分布式调度 + 多 GitHub Token 池轮换",
        "interviewStandard": ["面对扩容与高并发追问按“先定位第一瓶颈 → 给出渐进式演进方案 → 主动点明新引入的权衡（如双写最终一致性）”三步作答，展现扎实系统设计思维。"],
        "interviewQA": [{"q": "为什么面试完 24 小时内必须做录音复盘？", "a": "面试中卡壳的问题往往在下一家大厂面试里原封不动再次出现！趁记忆滚烫把没答好的深挖题补进自己的知识手账，每面一场实力肉眼可见跃升一档。"}],
    },
}


def get_rich_note(node: dict[str, Any]) -> dict[str, Any]:
    """Return a strictly deep-copied textbook note so caller mutations NEVER pollute global templates (fixes C1)."""
    code = node.get("code", "")
    title = node.get("title", "")
    priority = node.get("priority", "必会")
    stars = "★★★ 核心必会" if "必会" in priority else ("★★ 重要进阶" if "加分" in priority else "★ 了解备用")

    is_pillar = code in DEEP_TEXTBOOK_NOTES
    if is_pillar:
        base = copy.deepcopy(DEEP_TEXTBOOK_NOTES[code])
    else:
        prefix = ".".join(code.split(".")[:2])
        if prefix in SECTION_BLUEPRINTS:
            base = copy.deepcopy(SECTION_BLUEPRINTS[prefix])
        elif code.startswith("6.2"):
            base = copy.deepcopy(DEEP_TEXTBOOK_NOTES["6.2.1"])
        elif code.startswith("6."):
            base = copy.deepcopy(SECTION_BLUEPRINTS["6.1"])
        elif code.startswith(("7.", "8.2")):
            base = copy.deepcopy(SECTION_BLUEPRINTS["7.2"])
        elif code.startswith("11."):
            base = copy.deepcopy(SECTION_BLUEPRINTS["11."])
        elif code.startswith(("12.", "13.")):
            base = copy.deepcopy(SECTION_BLUEPRINTS["12."])
        else:
            base = copy.deepcopy(SECTION_BLUEPRINTS["5.2"])

        base["intuition"] = f"本节聚焦「**{title}**」——{base['intuition']}"

    real_imgs = get_versioned_real_images(code)
    rich = {
        "isPillar": is_pillar,
        "stars": stars,
        "readingMin": base.get("readingMin", 5),
        "sourceBadge": base.get("sourceBadge", "IssueLens 教材精编"),
        "intuition": base["intuition"],
        "realImages": real_imgs,
        "svgDiagram": pick_svg_diagram(code),
        "deepSections": base.get("deepSections", []),
        "comparison": base.get("comparison"),
        "projectAnchor": base.get("projectAnchor", ""),
        "codeLang": base.get("codeLang", "python"),
        "codeExample": base.get("codeExample", ""),
        "codeOutput": base.get("codeOutput", ""),
        "blindDrill": base.get("blindDrill"),
        "interviewStandard": base.get("interviewStandard", []),
        "interviewQA": base.get("interviewQA", []),
    }
    enriched = enrich_note_v3(node, rich)
    v4 = apply_v4_unique_enrichment(node, enriched)
    return copy.deepcopy(apply_v11_master_textbook(node, v4))
