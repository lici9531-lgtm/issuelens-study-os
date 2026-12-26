"""
Flagship Textbook-Grade Deep Notes (36+ Core Pillars across W01–W12).
Fused from:
- Desktop W01–W02 Daily Handbooks (W01D1–D4, W02D1–D3)
- 3 Downloads Textbook PDFs (W02–W03 Core, BM25+pgvector, DB+Inverted Index)
- IssueLens real architecture, benchmarks, and production pitfalls.
"""

from __future__ import annotations
from typing import Any

DEEP_TEXTBOOK_NOTES: dict[str, dict[str, Any]] = {
    # ======================== W01 PILLARS ========================
    "1.1.1": {
        "sourceBadge": "已融合 W01 Day 1 手把手讲义 + uv 架构图",
        "readingMin": 6,
        "intuition": "把 `uv` 想象成用 Rust 写的高速 Python 工程管家：它用 `pyproject.toml` 声明需求范围，用 `uv.lock` 锁死整棵依赖树（含间接依赖）的精确版本与 SHA256 哈希，彻底终结“我电脑能跑、面试官/服务器装完就炸”的环境灾难。",
        "deepSections": [
            {
                "title": "uv 为什么比传统 pip + venv 快 10–100 倍？",
                "body": "传统 `pip` 串行解析依赖、反复下载解压；`uv` 用 Rust 编写并行依赖解析器，并维护全局内容寻址缓存（通过硬链接秒级映射到项目 `.venv/`），创建虚拟环境 + 安装 FastAPI 全家桶仅需 1–3 秒。",
                "bullets": [
                    "**`pyproject.toml`**：写人看的顶层依赖范围（如 `fastapi>=0.115`），相当于菜单。",
                    "**`uv.lock`**：锁死全部直接与间接依赖的精确版本号和哈希值，**必须提交进 Git**；CI/线上用 `uv sync --frozen` 保证 100% 比特级一致。",
                    "**`uv run` 黄金习惯**：敲 `uv run pytest`、`uv run alembic upgrade head` 时会自动切入项目 `.venv`，彻底告别忘记 `source .venv/bin/activate` 污染全局 Python 的低级错误。",
                ],
            },
            {
                "title": "团队协作与 Docker 构建最佳实践",
                "body": "Dockerfile 中先单独 `COPY pyproject.toml uv.lock ./` 并执行 `uv sync --frozen --no-dev`，再利用 Docker 层缓存；只要依赖没变，改业务代码重新打包镜像只需 2 秒，无需重复拉包。",
            },
        ],
        "comparison": {
            "headers": ["对比项", "传统 pip + requirements.txt", "现代 uv + uv.lock"],
            "rows": [
                ["解析速度", "Python 串行解析，常耗时数十秒", "Rust 并行解析 + 全局硬链接缓存（1–3s）"],
                ["间接依赖锁定", "易漏锁间接依赖导致线上漂移", "`uv.lock` 锁死整棵依赖树 + SHA256"],
                ["环境隔离执行", "需手动 `source .venv/bin/activate`", "`uv run <cmd>` 自动隔离执行"],
            ],
        },
        "projectAnchor": "IssueLens 后端全量使用 `uv` 管理，保证面试官 Clone 仓库后一条 `uv sync` 或 `docker compose up` 零报错复现。",
        "codeLang": "bash",
        "codeExample": "# 初始化项目并添加核心依赖（自动更新 pyproject.toml + uv.lock）\nuv init backend && cd backend\nuv add fastapi uvicorn sqlalchemy asyncpg alembic pydantic-settings httpx\nuv add --dev pytest pytest-asyncio ruff\n\n# 线上/CI 严格按锁文件复现（若 lock 与 toml 不一致直接报错拦截）\nuv sync --frozen",
        "codeOutput": "Resolved 38 packages in 182ms\nInstalled 38 packages in 94ms -> .venv/",
        "interviewStandard": [
            "uv 用 Rust 并行解析和全局硬链接缓存替代传统 pip，通过 pyproject.toml 声明顶层依赖、uv.lock 锁死整棵依赖树与哈希，彻底解决环境漂移问题。",
            "生产 CI 与 Docker 构建应优先复制 pyproject.toml 与 uv.lock 执行 uv sync --frozen，既保证 100% 可复现又充分利用镜像层缓存。",
        ],
        "interviewQA": [
            {"q": "为什么不能只提交 `requirements.txt`，而必须提交 `uv.lock`？", "a": "`requirements.txt` 往往未锁死间接依赖或缺乏跨平台哈希校验；当某个二级库发破坏性小版本时，新环境 `pip install` 会静默装入新版本导致线上崩溃。`uv.lock` 锁死整棵树与 SHA256，杜绝隐形漂移。"},
        ],
    },

    "1.2.2": {
        "sourceBadge": "已融合 W01 Day 2–3 Docker 实战与排坑",
        "readingMin": 6,
        "intuition": "Docker Compose 就是把 PostgreSQL（含 `pgvector`）、Redis 和后端服务写进一份声明式清单，一条命令拉起隔离内网——但切记两大工程铁律：**容器 `Up` 不等于数据库 `healthy` 可连**，以及**不挂 `volumes` 重建容器数据当场清空**！",
        "deepSections": [
            {
                "title": "Up vs healthy：为什么刚启动 API 会连不上 PostgreSQL？",
                "body": "容器进入 `Up` 状态只代表主进程刚启动，PostgreSQL 此时可能还在初始化数据目录或回放 WAL 日志，5432 端口尚未就绪！必须配置 `healthcheck`（如 `pg_isready -U postgres`）并让后端服务声明 `depends_on: { postgres: { condition: service_healthy } }`。",
            },
            {
                "title": "Volumes 持久化与容器内网 DNS",
                "body": "容器本身的文件系统是临时的，执行 `docker compose down` 就会销毁；通过命名卷 `pgdata:/var/lib/postgresql/data` 把数据落到宿主机持久目录。容器间互相访问**绝不能写 `localhost`**（在容器里 `localhost` 指容器自己！），而要写 Compose 服务名（如 `postgres:5432`、`redis:6379`）。",
            },
        ],
        "projectAnchor": "W01 Day 3 已配置 Docker `daemon.json` 代理并稳定拉起 `issuelens-postgres` (5432) + `issuelens-redis` (6379)，承载 5,856 条真数据与全部向量/全文索引。",
        "codeLang": "yaml",
        "codeExample": "services:\n  postgres:\n    image: pgvector/pgvector:pg16\n    container_name: issuelens-postgres\n    ports: ['5432:5432']\n    volumes: ['pgdata:/var/lib/postgresql/data']\n    healthcheck:\n      test: ['CMD-SHELL', 'pg_isready -U postgres']\n      interval: 5s\n      retries: 10\n  redis:\n    image: redis:7-alpine\n    ports: ['6379:6379']\nvolumes:\n  pgdata:",
        "codeOutput": "NAME                 STATUS                   PORTS\nissuelens-postgres   Up 2 hours (healthy)     0.0.0.0:5432->5432/tcp\nissuelens-redis      Up 2 hours (healthy)     0.0.0.0:6379->6379/tcp",
        "interviewStandard": [
            "Docker Compose 通过声明式编排统一本地与线上基础设施，容器间通过内置 DNS 服务名而非 localhost 通信，并用命名 volumes 保证数据库重启重建不丢数据。",
            "容器状态 Up 仅表示进程启动而非服务就绪，必须配合 pg_isready 等 healthcheck 与 condition: service_healthy 防止应用启动时抢跑连接失败。",
        ],
        "interviewQA": [
            {"q": "在 Docker 容器里的 FastAPI 代码连 PostgreSQL，把地址写成 `localhost:5432` 为什么报 Connection Refused？", "a": "每个容器拥有独立的网络命名空间，`localhost` 指向的是 FastAPI 容器自身而不是宿主机或数据库容器；同一 Compose 网络下必须使用数据库的服务名（如 `postgres:5432`）。"},
        ],
    },

    "1.3.4": {
        "sourceBadge": "已融合 W01 Day 3 全量抓取 5,856 条真数据实战",
        "readingMin": 7,
        "intuition": "向 GitHub 批量拉取 5,856 条历史 Issue 必须解决三座大山：**被限流封 IP（精准区分 403）、翻页中途新帖插入导致数据漂移（`created asc` + `Link` 游标）、以及断网重跑不写坏本地文件（`.tmp` 原子写 + 断点续传）**！",
        "deepSections": [
            {
                "title": "精准区分 403 两种死因 vs 网络/5xx 指数退避",
                "body": "收到 `403 Forbidden` 绝不能一刀切重试！必须先检查响应头 `X-RateLimit-Remaining == '0'`：若为 0 才是配额耗尽，读取 `X-RateLimit-Reset` 精确休眠到重置时间戳；若不为 0 则是 Token 权限错误，应立刻抛错终止。而断网、`502/503/504` 才走**指数退避 + Jitter 随机抖动**。",
            },
            {
                "title": "为什么用 created asc + Link(rel='next') 游标，不用 updated desc + ?page=N？",
                "body": "① 按 `updated desc` 翻页时，只要抓取期间有人给旧 Issue 评论，它就会跳到第 1 页导致后面所有页整体后移，造成**分页漂移**（重复抓或漏抓）；② GitHub 限制普通分页上限，且深分页性能极差；③ 改用不可变的 `sort=created&direction=asc` 顺着响应头 `Link: rel=\"next\"` 游标抓取，零漂移、破百页上限！",
            },
            {
                "title": "D-15 三路真值抽取 + JSONL 追加 vs .tmp 原子写",
                "body": "增量同步时，对 `JSONL` 逐行追加后立刻 `flush()` 保证已落盘记录不丢；对断点游标状态文件 `cursor.json` 先写入 `.tmp` 再 `os.replace()` 原子覆盖，杜绝断电留下半截损坏 JSON。同时通过「`label:duplicate` ∪ `reason:duplicate` ∪ 评论 `'duplicate of #'`」三路并集配合 `author_association` 过滤 `pull_request`，实测精准拉出 **5,856 条 Issue + 377 条候选评论**！",
            },
        ],
        "projectAnchor": "W01 Day 3 已实测落盘 5,856 条 `pydantic/pydantic` 真数据 + 377 条评论，并作为 W01 模拟面试 Q3/Q4 4.5/5 高分通过！",
        "codeLang": "python",
        "codeExample": "if resp.status_code == 403 and resp.headers.get('X-RateLimit-Remaining') == '0':\n    reset_ts = int(resp.headers['X-RateLimit-Reset'])\n    await asyncio.sleep(max(1, reset_ts - int(time.time()) + 2))\nelif resp.status_code == 403:\n    raise PermissionError('Token 权限不足，非限流！')\n\n# 断点游标文件：.tmp 原子替换，绝不写坏状态\ntmp = cursor_path.with_suffix('.tmp')\ntmp.write_text(json.dumps({'next_url': next_url}), encoding='utf-8')\nos.replace(tmp, cursor_path)",
        "codeOutput": "Synced 5,856 issues + 377 duplicate candidate comments (pull_requests filtered, comments_completed=True)",
        "interviewStandard": [
            "处理 GitHub 限流需先判 X-RateLimit-Remaining==0 按 Reset 精确休眠，与权限不足的 403 严格区分；断网和 5xx 采用指数退避加随机抖动防重试风暴。",
            "全量拉取采用不可变的 created asc 排序配合 Link(rel='next') 游标避免分页漂移和深分页限制，游标状态通过写 .tmp 后 os.replace 原子落盘实现可靠断点续传。",
        ],
        "interviewQA": [
            {"q": "GitHub `/issues` 接口返回的数据里为什么还要过滤 `pull_request` 字段？", "a": "GitHub API 把每个 PR 也视作一种 Issue（带 `pull_request` 键）；如果不剔除，PR 代码改动说明会严重污染 Issue 查重库与评测真值。"},
        ],
    },

    # ======================== W02 PILLARS ========================
    "2.1.1": {
        "sourceBadge": "已融合 W02 Day 1 手把手教材 + Pydantic 架构图",
        "readingMin": 5,
        "intuition": "`BaseModel` 是数据的“强类型模具”，`Field` 是模具上的精密卡尺——但 Python 里最阴险的一个新手坑是把 `default_factory=list` 误加括号写成 `list()`，当场炸 `Field required`！",
        "deepSections": [
            {
                "title": "BaseModel + Field 的工程守门价值",
                "body": "用 `Field(ge=0.0, le=1.0, min_length=1)` 在模型定义处把业务边界写死，FastAPI 既会自动校验入参并生成精确 422 报错，又会自动同步生成 OpenAPI/Swagger 接口文档。",
            },
            {
                "title": "为什么列表默认值必须写 default_factory=list（绝不加括号！）",
                "body": "在 Python 中若直接写 `tags: list[str] = []`（普通函数参数）或多个实例共用同一列表对象会导致跨请求互相污染；Pydantic 推荐 `Field(default_factory=list)`，传入**可调用工厂函数本身**（不带括号），每次实例化都会新造一个干净空列表！",
            },
        ],
        "projectAnchor": "W02 Day 1 实测破除了 `list()` 误加括号坑，已在 IssueLens 请求/响应 DTO 与规则提取结果模型全面落地。",
        "codeLang": "python",
        "codeExample": "from pydantic import BaseModel, Field\n\nclass SignalResult(BaseModel):\n    pydantic_version: str | None = None\n    exception_types: list[str] = Field(default_factory=list)  # 传函数引用，绝不写 list()!\n    confidence: float = Field(default=0.0, ge=0.0, le=1.0)",
        "codeOutput": "SignalResult(pydantic_version=None, exception_types=[], confidence=0.0)",
        "interviewStandard": [
            "Pydantic v2 用 BaseModel 与 Field 声明强类型契约与数值/长度约束，在 Rust pydantic-core 层高速完成解析校验并驱动 FastAPI 自动生成接口文档。",
            "可变容器默认值必须使用 Field(default_factory=list) 传递工厂函数引用而非调用结果，确保每个实例拥有独立列表且避免初始化报错。",
        ],
        "interviewQA": [
            {"q": "`Field(default_factory=list)` 和 `Field(default_factory=list())` 运行时有什么区别？", "a": "`default_factory` 要求接收一个无参可调用对象；写成 `list()` 会立刻求值得到一个空列表 `[]`（不可调用），Pydantic 定义模型或校验时直接报错。"},
        ],
    },

    "2.1.2": {
        "sourceBadge": "已融合 W02 Day 1 手把手教材 + 真实 500 踩坑",
        "readingMin": 6,
        "intuition": "`@field_validator` 检查单个字段，`@model_validator` 检查跨字段逻辑——但千万牢记 W02 实测大坑：**只有 `ValueError` 会被 Pydantic 优雅打包成 FastAPI `422`，意外抛出的 `TypeError` 会直接穿透 `except ValidationError` 炸成线上 `500`！**",
        "deepSections": [
            {
                "title": "单字段校验 vs 跨字段校验的清晰边界",
                "body": "字段清洗（去首尾空格、规范化版本号、校验 URL 前缀）用 `@field_validator('field')`；涉及两个以上字段的联动规则（如 `closed_at >= created_at`、`verdict == 'DUPLICATE'` 时 `duplicate_of` 不能为空）必须用 `@model_validator(mode='after')`。",
            },
            {
                "title": "W02 真实生产踩坑：naive vs aware datetime 炸 500 完整链路",
                "body": "外部传入不带时区的 `\"2026-12-25T10:00:00\"` 被解析成 naive datetime，拿去和 `datetime.now(timezone.utc)`（aware datetime）比较时，Python 抛出的是 **`TypeError: can't compare offset-naive and offset-aware datetimes`**！Pydantic 只捕获 `ValueError/AssertionError` 包装成 `ValidationError`（422），`TypeError` 直接穿透崩成 500！",
            },
        ],
        "projectAnchor": "W02 模拟面试重点复测薄弱点 #1：入口统一补齐 UTC aware 时区，校验器业务错误一律显式 `raise ValueError(...)`。",
        "codeLang": "python",
        "codeExample": "class IssueIn(BaseModel):\n    created_at: datetime\n    closed_at: datetime | None = None\n\n    @field_validator('created_at', 'closed_at')\n    @classmethod\n    def require_tz(cls, v: datetime | None) -> datetime | None:\n        if v is not None and v.tzinfo is None:\n            raise ValueError('必须携带时区信息（如 Z 或 +08:00）')  # -> 422!\n        return v",
        "codeOutput": "传无时区字符串 -> HTTP 422 Unprocessable Entity (绝不炸 500!)",
        "blindDrill": {
            "prompt": "校验器里直接写 `if self.created_at > datetime.now(timezone.utc): raise ValueError(...)`，前端传入 `\"2026-12-25T10:00:00\"`（无时区），为什么接口返回了 500 而不是 422？怎么修？",
            "gentleHint": "先想 Python 比较 naive 和 aware datetime 时抛的异常叫什么名字，再看 Pydantic 只接哪种异常。",
            "solution": "无时区字符串解析成 naive datetime，与 UTC aware datetime 比较时 Python 抛出 `TypeError`；Pydantic 只把 `ValueError/AssertionError` 包装成 `ValidationError`（422），`TypeError` 直接穿透变成 500！修复：校验器内先查 `v.tzinfo is None`，要么显式 `raise ValueError(...)`，要么统一 `v.replace(tzinfo=timezone.utc)`。",
        },
        "interviewStandard": [
            "Pydantic v2 用 @field_validator 处理单字段清洗校验，用 @model_validator(mode='after') 处理跨字段业务不变量约束。",
            "校验器内必须显式抛出 ValueError 才会被包装成 ValidationError（FastAPI 返回 422）；若因代码缺陷（如 naive/aware datetime 混比）抛出 TypeError，会直接穿透异常处理导致 500。",
        ],
        "interviewQA": [
            {"q": "除了校验 HTTP 入参，Pydantic v2 在 AI Agent 项目里还有什么核心用途？", "a": "用来校验大模型输出的结构化 JSON（`TriageDecision.model_validate_json()`）！一旦捕获 `ValidationError`，可以把精确字段报错回填给 LLM 做 1 次自纠重试，是生产级 Agent 稳定性的第一道护城河。"},
        ],
    },

    "2.1.3": {
        "sourceBadge": "已融合 W02 Day 1 序列化实测",
        "readingMin": 5,
        "intuition": "把 `model_dump()` 的结果直接喂给 `json.dumps()` 为什么当场炸 `TypeError: Object of type datetime is not JSON serializable`？因为**普通 `model_dump()` 保留 Python 原生对象**，往 JSON/Redis/HTTP 里写必须加 **`mode='json'`** 或直接用 **`model_dump_json()`**！",
        "deepSections": [
            {
                "title": "四大核心进出方法一目了然",
                "body": "进模型两兄弟：`model_validate(dict)` 接 Python 字典，`model_validate_json(str)` 直接在 Rust 底层一步解析 JSON 文本并校验（性能高数倍，最适合解析 LLM 输出！）；出模型两兄弟：`model_dump()` 留原生类型给 ORM 写库，`model_dump(mode='json')` / `model_dump_json()` 自动把 `datetime`/`UUID`/`Enum` 转为纯 JSON 安全格式。",
            },
            {
                "title": "ORM 对象转 Pydantic：from_attributes=True",
                "body": "要把 SQLAlchemy 查出来的 ORM 实例直接转成响应模型时，在 `ConfigDict(from_attributes=True)` 开启属性读取模式，即可流畅执行 `IssueOut.model_validate(orm_obj)`。",
            },
        ],
        "projectAnchor": "W02 Day 1 已亲手在终端对比实测 `json.dumps(obj.model_dump())` 报错 vs `mode='json'` 成功。",
        "codeLang": "python",
        "codeExample": "# ✕ 含 datetime 时直接 json.dumps(obj.model_dump()) 会炸 TypeError!\n# ✓ 正解 1：转为纯 JSON 安全字典（方便写 Redis / JSONB）\nsafe_dict = obj.model_dump(mode='json')\n# ✓ 正解 2：Rust 一步序列化成 JSON 字符串（最快）\nraw_json = obj.model_dump_json()",
        "codeOutput": "{\"issue_number\": 10842, \"created_at\": \"2026-12-21T08:00:00Z\"}",
        "interviewStandard": [
            "Pydantic v2 中 model_validate_json 在 Rust 底层一步完成反序列化与校验，比先 json.loads 再 model_validate 更高效，尤其适合解析大模型 JSON 输出。",
            "model_dump() 默认保留 datetime 等 Python 原生对象，直接传给 json.dumps 会抛 TypeError；跨网络或写 JSON 必须使用 model_dump(mode='json') 或 model_dump_json()。",
        ],
        "interviewQA": [
            {"q": "Pydantic 模型要直接接收 SQLAlchemy ORM 查询对象需要开启什么配置？", "a": "配置 `model_config = ConfigDict(from_attributes=True)`（v1 叫 `orm_mode=True`），允许 `model_validate` 按属性点号读取对象字段而非仅查字典键。"},
        ],
    },

    "2.2.1": {
        "sourceBadge": "已融合 W02 Day 2 核心三表教材 + 2 张 ER 图",
        "readingMin": 7,
        "intuition": "为什么绝不把所有字段全塞进一张大宽表？因为 **PostgreSQL MVCC 每次 `UPDATE` 都会复制整行**！把只读大正文 `issues`、可重算规则特征 `issue_signals`、和高频更新状态的 `triage_jobs` 拆成核心三表，才扛得住并发写放大与 1:N 业务演进！",
        "deepSections": [
            {
                "title": "必须拆成核心三表的 3 个硬核底层原因",
                "body": "面试官最爱问「表结构为什么这么设计」——这 3 点答出来就是降维打击：",
                "bullets": [
                    "**① 避免 PG MVCC 写放大与表膨胀**：一条 Issue 正文 `body` 动辄几 KB，如果把高频流转的任务状态塞在同一行，每次 `pending → retrieving → completed` 更新都会在磁盘复制几 KB 死元组并触发行锁冲突！",
                    "**② 1:N 业务基数天然分离**：同一条 Issue 可能在不同时间、不同模式（纯规则 vs Agent）下被分诊多次，必须拆出独立的 `triage_jobs` 子表用外键 `issue_id`（配 `ON DELETE CASCADE`）关联。",
                    "**③ 规则层独立重算 + 强类型扩展**：升级 `extract_signals.py` 正则后只需重刷 `issue_signals`；`duplicate_of_numbers INTEGER[]` 兼容一对多重复真值；时间列一律用 **`TIMESTAMPTZ`** 防静默丢/重 8 小时；半结构化动态证据存 **`JSONB`**（二进制可建索引）。",
                ],
            },
            {
                "title": "D-12 多仓库隔离约束：联合唯一索引 (repo, issue_number)",
                "body": "不同开源仓库的 Issue 编号都会从 `#1` 开始撞号！通过 `UNIQUE(repo, issue_number)` 既保证了多仓扩展隔离，又直接成为 `INSERT ... ON CONFLICT DO UPDATE` 幂等入库的物理基石。",
            },
        ],
        "projectAnchor": "已在 `backend/app/db/models.py` 完整落地三表，支撑 5,856 条真实 Issue 与 5,856 条规则信号。",
        "codeLang": "python",
        "codeExample": "class Issue(Base):\n    __tablename__ = 'issues'\n    __table_args__ = (UniqueConstraint('repo', 'issue_number', name='uq_issues_repo_number'),)\n    id: Mapped[int] = mapped_column(primary_key=True)\n    repo: Mapped[str] = mapped_column(String(128))\n    issue_number: Mapped[int] = mapped_column(Integer)\n    duplicate_of_numbers: Mapped[list[int]] = mapped_column(ARRAY(Integer), default=list)\n    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # 必用 TIMESTAMPTZ!",
        "codeOutput": "Table 'issues' | Table 'issue_signals' (1:1 FK) | Table 'triage_jobs' (1:N FK)",
        "interviewStandard": [
            "将 issues、issue_signals、triage_jobs 按冷热读写和 1:N 基数拆成三表，既避免了 PostgreSQL MVCC 高频 UPDATE 复制大文本引发的表膨胀与锁冲突，又支持规则提取器独立重算。",
            "核心表通过联合唯一约束 (repo, issue_number) 实现多仓隔离与幂等 Upsert，所有时间列强制采用 TIMESTAMPTZ 防时区漂移，半结构化轨迹与证据使用支持索引的 JSONB。",
        ],
        "interviewQA": [
            {"q": "PostgreSQL 里 `JSON` 和 `JSONB` 有什么区别？项目里选哪个？", "a": "`JSON` 原样存纯文本，写入略快但每次查字段都要重新解析且不能建 GIN 索引；`JSONB` 存解析后的二进制格式，去掉多余空格、支持按键/路径快速查询和建 GIN 索引，生产上几乎一律选 `JSONB`。"},
        ],
    },

    "2.2.2": {
        "sourceBadge": "已融合 W02 Day 1–2 session.py 6行实验",
        "readingMin": 6,
        "intuition": "SQLAlchemy 2.0 异步会话的核心是**连接池复用 + `yield` 自动归还连接**：如果 `get_db()` 错写成 `return session` 而不是 `yield session`，哪怕只跑几百个请求就会把连接池全部漏干、全站直接卡死超时！",
        "deepSections": [
            {
                "title": "create_async_engine & async_sessionmaker 两大关键保命参数",
                "body": "在异步 FastAPI 后端里，下面两个参数面试必考、线上必配：",
                "bullets": [
                    "**`pool_pre_ping=True`**：借出连接前先轻探一次活性，自动剔除因数据库重启或防火墙超时断开的僵尸连接，杜绝偶发 `ConnectionDoesNotExistError`。",
                    "**`expire_on_commit=False`**：异步 SQLAlchemy 严禁在 `commit()` 后访问属性时偷偷发隐式同步懒加载 SQL（会直接炸 `MissingGreenlet`！）——设为 `False` 让已提交对象的字段依然留在内存里可直接返回给 Pydantic！",
                ],
            },
            {
                "title": "yield vs return：FastAPI Depends 的自动收尾机制",
                "body": "用 6 行 `print` 实验就能一眼看穿：`return` 会瞬间结束依赖函数，没有机会关连接；`yield session` 把连接借给路由函数，等路由响应完毕（甚至中途抛 500 异常！）后，FastAPI 自动恢复执行 `yield` 后面的 `async with` 退出块把连接安全归还给连接池。",
            },
        ],
        "projectAnchor": "已在 `backend/app/db/session.py` 落地，供 FastAPI 全部异步路由通过 `db: AsyncSession = Depends(get_db)` 注入。",
        "codeLang": "python",
        "codeExample": "engine = create_async_engine(settings.database_url, pool_pre_ping=True)\nAsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)\n\nasync def get_db() -> AsyncGenerator[AsyncSession, None]:\n    async with AsyncSessionLocal() as session:\n        yield session  # 路由结束或抛异常时自动 close 归还连接池！",
        "codeOutput": "1. 进入 get_db 借出连接 -> 2. 执行路由 SQL -> 3. 回到 yield 后自动归还连接池",
        "interviewStandard": [
            "SQLAlchemy 2.0 异步工程需配置 create_async_engine(pool_pre_ping=True) 剔除僵尸连接，并在 async_sessionmaker 中关闭 expire_on_commit 防止 commit 后读属性触发 MissingGreenlet 报错。",
            "FastAPI 的 get_db 依赖必须用 yield 而非 return，才能在路由正常返回或中途抛异常时自动执行上下文清理，杜绝连接池泄漏。",
        ],
        "interviewQA": [
            {"q": "异步 SQLAlchemy 里为什么经常遇到 `MissingGreenlet` 报错？怎么彻底规避？", "a": "因为异步环境下不允许触发隐式同步懒加载（如 `commit()` 后读过期属性或直接访问未预加载的 `relationship`）。解法：设 `expire_on_commit=False`，并在查询关联表时显式用 `selectinload()` / `joinedload()` 预加载。"},
        ],
    },

    "2.2.3": {
        "sourceBadge": "已融合 W02 Day 1 实测连跑两遍 5,856 行幂等",
        "readingMin": 5,
        "intuition": "增量同步脚本随时可能因为断网重跑——如果傻傻用普通 `INSERT`，第二遍直接炸主键/唯一键冲突！用 PostgreSQL **`INSERT ... ON CONFLICT (repo, issue_number) DO UPDATE`**，新帖插入、老帖更新，连跑 100 遍数据库依然稳稳 5,856 行！",
        "deepSections": [
            {
                "title": "为什么不用「先 SELECT 查有没有，再 INSERT/UPDATE」？",
                "body": "应用层拆成先查再写不仅把数据库往返（RTT）翻倍、批量入库极慢，而且在并发场景下存在经典的 **Check-Then-Act 竞态条件**：两个 Worker 同时查到不存在，紧接着同时 `INSERT`，第二个直接炸 `UniqueViolationError`！Upsert 把判断与写入压成数据库单条原子语句，快且绝对并发安全。",
            },
            {
                "title": "EXCLUDED 虚拟表的精妙用法",
                "body": "在 `ON CONFLICT DO UPDATE SET` 里，`stmt.excluded` 代表“本次原本想插进去的新值”；只挑可变字段更新（`title`、`body`、`state`、`updated_at`），不动 `id` 和 `created_at`，既保幂等又维持原有外键引用不断！",
            },
        ],
        "projectAnchor": "已在 `backend/app/ingestion/load_to_pg.py` 实测连续执行 2 遍均稳在 **5,856 行**，零重复、零报错。",
        "codeLang": "python",
        "codeExample": "from sqlalchemy.dialects.postgresql import insert\n\nstmt = insert(Issue).values(batch_rows)\nstmt = stmt.on_conflict_do_update(\n    index_elements=['repo', 'issue_number'],\n    set_={\n        'title': stmt.excluded.title,\n        'state': stmt.excluded.state,\n        'updated_at': stmt.excluded.updated_at,\n    },\n)\nawait session.execute(stmt)",
        "codeOutput": "Run #1: 5,856 rows upserted | Run #2 (idempotent re-run): total rows still 5,856!",
        "interviewStandard": [
            "相比应用层先 SELECT 再 INSERT 的竞态风险与翻倍 RTT，PostgreSQL 原生 INSERT ... ON CONFLICT DO UPDATE 在单条原子 SQL 内完成幂等写入，彻底消除并发唯一键冲突。",
            "配合联合唯一约束 (repo, issue_number) 与 excluded 虚拟表，增量同步脚本任意重跑都能保持数据行数恒定且不破坏既有外键关系。",
        ],
        "interviewQA": [
            {"q": "PostgreSQL 的 `ON CONFLICT DO UPDATE` 和 MySQL 的 `REPLACE INTO` 有什么危险区别？", "a": "`REPLACE INTO` 发生冲突时会**先 `DELETE` 旧行再 `INSERT` 新行**，会导致自增主键 `id` 变化、级联删除子表外键记录！而 PG 的 `ON CONFLICT DO UPDATE`（及 MySQL 的 `ON DUPLICATE KEY UPDATE`）只更新指定列，保留原主键和子表关联。"},
        ],
    },

    "2.2.4": {
        "sourceBadge": "已融合 W02 Day 3 15页手把手教材",
        "readingMin": 6,
        "intuition": "`Base.metadata.create_all()` 只在空表建表时管用，一旦库里装了 5,856 条真实数据，改表加列它会彻底“装死”！**Alembic 就是数据库表结构的 Git**：每改一次 `models.py` 生成一份可升级、可回滚的增量施工图纸，并用 `alembic_version` 记账表记住当前版本号。",
        "deepSections": [
            {
                "title": "日常改表永远只走这 3 条命令（前面务必加 uv run！）",
                "body": "① `uv run alembic revision --autogenerate -m \"描述\"`（对比 `models.py` 与真实库起草图纸，此时数据库还没变）；② 人眼核对生成的 `versions/*.py`（确认没有误删列！）后跑 `uv run alembic upgrade head` 正式施工；③ 后悔药 `uv run alembic downgrade -1` 一键回滚上一版。",
            },
            {
                "title": "异步项目 + 存量库 3 个必防真坑（W02 模面核心！）",
                "body": "① 初始化必须带 `-t async` 适配 `asyncpg`；② `alembic/env.py` 必须显式 `import app.db.models` 否则 `--autogenerate` 扫描不到任何表；③ **存量库 vs 空库的天壤之别**：`alembic stamp head` **只往 `alembic_version` 表写版本号，绝不执行任何建表 DDL**！已有 5,856 条数据的存量库首次接入用 `stamp head` 认领基线；全新空库冷启动必须跑 `upgrade head`，误跑 `stamp head` 会制造“假成功”导致后续查询全炸 `UndefinedTableError`！",
            },
        ],
        "projectAnchor": "IssueLens 已用 `0001_init_tables` → `0002_add_fts_gin` → `0003_add_pg_trgm` 全程无损演进，5,856 条真数据零丢失。",
        "codeLang": "bash",
        "codeExample": "# 1. 异步项目初始化\nuv run alembic init -t async alembic\n# 2. 改完 models.py 起草迁移脚本\nuv run alembic revision --autogenerate -m \"add_fts_gin\"\n# 3. 正式施工升级（全新空库也必须跑这句！）\nuv run alembic upgrade head\n# 4. 仅限已有表结构的存量库首次认领基线（不执行任何 DDL！）\nuv run alembic stamp head",
        "codeOutput": "INFO [alembic.runtime.migration] Running upgrade 0001_init_tables -> 0002_add_fts_gin",
        "interviewStandard": [
            "Alembic 是 SQLAlchemy 的数据库 Schema 版本管理工具，通过 revision/down_revision 链表脚本和数据库内的 alembic_version 记账表，实现对存量数据的无损增量升级与回滚，弥补 create_all() 无法改表的死穴。",
            "alembic stamp head 只修改 alembic_version 版本号而不执行任何 DDL，仅用于已有存量表首次接入认领基线；全新空库必须执行 upgrade head 建表。",
        ],
        "interviewQA": [
            {"q": "为什么生成 `--autogenerate` 迁移脚本后必须人工审阅再跑 `upgrade head`？", "a": "`--autogenerate` 无法 100% 理解业务意图（例如把列改名常会被误判成 `drop_column` + `add_column` 导致整列数据清空，且自定义 GIN/pg_trgm/pgvector 索引往往需要手工补充 `op.execute()`）。"},
        ],
    },

    "2.2.5": {
        "sourceBadge": "已融合 W02 Day 3 正则规则提取器教材 + 3,799 条命中实测",
        "readingMin": 7,
        "intuition": "如果把 5,856 条 Issue 全丢给大模型抽版本号和报错类名，既慢又贵还容易抽花！用**确定性正则规则提取器**，**0 Token、0.15 秒**就能精准抠出 3,799 条 Pydantic 版本号、3,783 条 Python 版本和 2,377 条异常类名，成为非套壳底座的硬核特征层！",
        "deepSections": [
            {
                "title": "真数据打磨：VER_PAT 如何把命中率从 399 条拉升到 3,799 条？",
                "body": "真实 GitHub Issue 里的版本写法五花八门（`pydantic version: 2.10.1`、`pydantic==2.9.2`、`pydantic 2.8`），初版死板正则只中了 399 条；升级后的五段式正则同时兼容冒号/等号/空格，并用**负向先行断言 `(?!-core)`** 精准排除 `pydantic-core 2.27.0` 的张冠李戴干扰，命中率直接暴涨近 10 倍到 **3,799 条**！",
            },
            {
                "title": "Python 正则 3 个最易踩的语法暗坑",
                "body": "在 `re.findall()` 提取异常类名与堆栈帧时，这 3 条细节决定代码对错：",
                "bullets": [
                    "**`(?:Error|Exception)` 必须写非捕获分组 `?:`**：`re.findall` 只要发现正则里有普通捕获括号 `(...)`，就会**只返回括号里的部分**（结果全是一堆 `'Error'` 而不是完整 `'ValidationError'`！）。",
                    "**`group(0)` vs `group(1)`**：`m.group(0)` 是整段匹配文本（如 `pydantic==2.10.1`），`m.group(1)` 才是括号抠出的纯版本号 `2.10.1`。",
                    "**去重保序 + PG `VARCHAR(32)` 长度陷阱**：提取出的异常类名列表用 `sorted(set(...))` 去重，入库字段用 `TEXT` 或显式截断，避免极长伪异常串撑爆 `VARCHAR(32)` 导致整批事务回滚！",
                ],
            },
        ],
        "projectAnchor": "已在 `extract_signals.py` 实测两遍幂等写入 5,856 行 `issue_signals`（`pydantic_version=3799 / python_version=3783 / exception_types=2377 / stack_frames=863`）。",
        "codeLang": "python",
        "codeExample": "import re\n\n# 负向先行断言 (?!-core) 精准避开 pydantic-core 版本号干扰！\nVER_PAT = re.compile(r'pydantic(?!-core)(?:\\s+version)?\\s*[:=\\s]+v?(\\d+\\.\\d+(?:\\.\\d+)?)', re.I)\n# 非捕获分组 (?:...) 让 findall 返回完整异常类名而非只返回 'Error'\nEXC_PAT = re.compile(r'\\b([A-Z][A-Za-z0-9]*(?:Error|Exception))\\b')\n\nm = VER_PAT.search('pydantic-core: 2.27.0\\npydantic version: 2.10.1')\nprint(m.group(1), sorted(set(EXC_PAT.findall('ValidationError & ValueError'))))",
        "codeOutput": "2.10.1 ['ValidationError', 'ValueError']",
        "blindDrill": {
            "prompt": "同事写了一句 `re.findall(r'\\b[A-Z][A-Za-z0-9]*(Error|Exception)\\b', 'ValidationError and TypeError')`，结果打印出 `['Error', 'Error']` 而不是完整类名！请问 Bug 在哪，怎么改？",
            "gentleHint": "回忆 `re.findall()` 遇到带捕获括号 `(...)` 的正则时会优先返回什么。",
            "solution": "当正则包含捕获组 `(Error|Exception)` 时，`re.findall()` 只会返回捕获括号里的子串！把普通括号改成**非捕获组 `(?:Error|Exception)`**，即可返回完整匹配的 `['ValidationError', 'TypeError']`。",
        },
        "interviewStandard": [
            "对版本号、异常类名和堆栈帧这类高确定性结构化信息，应优先用正则规则提取器零 Token、毫秒级离线入库，而不是花钱慢悠悠让大模型去抽。",
            "在真实 5,856 条数据打磨中，我们用负向先行断言 (?!-core) 排除了 pydantic-core 版本干扰，将版本号命中提升至 3,799 条，并用非捕获组 (?:Error|Exception) 与幂等入库确保信号干净可靠。",
        ],
        "interviewQA": [
            {"q": "确定性规则抽出来的特征在后续检索和 Agent 阶段具体起什么作用？", "a": "三重价值：① 混合检索阶段做 RRF 后的 `signal_boost` 精确加权；② 给 Agent 提供高信噪比结构化上下文（大幅压缩输入 Token）；③ W06 用来辅助检测「报错像但跨大版本已修复」的冲突案例触发人工复核。"},
        ],
    },

    # ======================== W02-W03 DATABASE & RETRIEVAL (PDF FUSED!) ========================
    "2.3.1": {
        "sourceBadge": "已融合 Downloads 教材级 PDF × 2",
        "readingMin": 6,
        "intuition": "在 5,856 行表里全表扫只要几毫秒，但如果 IssueLens 扩到 1,000 个仓库（2,000 万行），每次把几 GB 数据从硬盘搬进内存过一遍，磁盘 I/O 会瞬间被打爆。**B+Tree 就是为磁盘按页读写量身定制的“矮胖 3 层目录树”**：非叶子节点只存键和指针、叶子节点用双向链表按序串联，千万级数据最多 3 次磁盘 I/O 就能精准落袋！",
        "deepSections": [
            {
                "title": "为什么非选 B+Tree？先算清磁盘页（Page）的物理账",
                "body": "数据库读写硬盘的最小单位不是 1 行记录，而是**数据页（Page）**——MySQL InnoDB 默认 **16 KB**，PostgreSQL 默认 **8 KB**。索引设计的终极目标只有两个：① 尽量把树压矮以减少磁盘随机 I/O；② 保持键的有序性以支撑范围查询与 `ORDER BY`。",
                "bullets": [
                    "**为什么淘汰二叉树 / 红黑树？** 每个节点只有 2 个分支，存 1,677 万（2²⁴）行需要高达 24 层，最坏触发 24 次跨页磁盘随机 I/O，耗时直接爆炸。",
                    "**为什么淘汰哈希表？** 哈希函数把相邻编号（14505、14506、14507）彻底打散，虽能 O(1) 等值点查，但 `BETWEEN`、`>`、`ORDER BY`、`LIKE 'pydantic%'` 全部失效。",
                    "**为什么 B+Tree 完胜普通 B-Tree？** 假设 1 行 Issue 占 1 KB，普通 B-Tree 非叶子页要存整行，16 KB 页只能放 16 个键；而 B+Tree 非叶子页只存「8B 主键 + 6B 指针 = 14B」，单页可塞 **16384 / 14 ≈ 1,170 个分支**！3 层 B+Tree 总容量可达 **`1170 × 1170 × 16 ≈ 2,190 万行`**（根页常驻内存时仅需 1~2 次磁盘 I/O）！",
                ],
            },
            {
                "title": "叶子双向链表 & MySQL InnoDB vs PostgreSQL 关键底层差异",
                "body": "所有真实数据/指针都落在最底层叶子页并用双向链表按序串联。查 `created_at BETWEEN '2026-12-14' AND '2026-12-21'` 时，从树根落到起点后只需顺着底部链表一路横扫，无需回溯父节点，且每次查询路径长度恒等于树高 H，耗时极稳。",
                "bullets": [
                    "**MySQL InnoDB（聚簇索引 Clustered Index）**：表数据本身就是按主键组织的 B+Tree，主键叶子直接存整行，二级索引叶子存「索引列值 + 主键 id」。",
                    "**PostgreSQL（堆表 Heap Table）**：表数据存在无序堆表页里，**所有索引（含主键索引）本质都是二级索引**，叶子节点存的是指向堆表物理位置的指针 `ctid`（块号, 行偏移量）。",
                    "**工程代价提醒**：千万别给所有列乱建索引！每棵索引都要占磁盘空间，每次 `INSERT/UPDATE/DELETE` 都要同步维护有序性，可能触发**页分裂（Page Split）**拖慢写入。",
                ],
            },
        ],
        "comparison": {
            "headers": ["数据结构", "大白话原理", "磁盘 I/O 表现", "范围查询 / ORDER BY", "最终结论"],
            "rows": [
                ["全表扫描", "没目录，从第 1 行翻到末行", "极差（O(N)，动辄上万页）", "支持但全靠蛮力硬扫", "小表凑合，大表必崩"],
                ["二叉树 / 红黑树", "每节点只分左右 2 叉", "极差（24 层 = 24 次随机 I/O）", "需反复跨页中序遍历", "树太瘦高，不适合磁盘"],
                ["哈希表", "哈希函数直接算槽位", "等值点查 O(1) 极快", "完全不支持（顺序被打散）", "只适合内存 KV 点查"],
                ["普通 B-Tree", "多路平衡，但非叶子也存整行", "较好，单页扇出低、树更高", "范围查需反复回溯父节点", "被 B+Tree 全面取代"],
                ["B+Tree（最优）", "非叶子只存键+指针；叶子双向链表", "极佳（3~4 层存 2,190 万行）", "原生极快（顺叶子链表横扫）", "关系型数据库默认首选"],
            ],
        },
        "projectAnchor": "IssueLens 已在 `issues` 表建好联合唯一 B+Tree 索引 `uq_issues_repo_number(repo, issue_number)`，本地 5,856 行实测 `Index Scan` 仅 **0.408 ms**（对比全表扫 **6.802 ms**）。",
        "codeLang": "sql",
        "codeExample": "CREATE UNIQUE INDEX uq_issues_repo_number\nON issues (repo, issue_number);\n\nSELECT id, title, created_at FROM issues\nWHERE created_at BETWEEN '2026-12-14' AND '2026-12-21'\nORDER BY created_at DESC;",
        "codeOutput": "Index Scan using uq_issues_repo_number on issues (cost=0.28..8.30) -> 0.408 ms",
        "interviewStandard": [
            "数据库选 B+Tree 是为了匹配磁盘按页读写的特性：它的非叶子节点只存索引键和指针而不存整行数据，单页能容纳上千个分支，让千万级数据也能压在 3~4 层高，极大减少磁盘随机 I/O。",
            "相比哈希表不支持范围和排序、普通 B-Tree 范围查询需频繁回溯父节点，B+Tree 把所有数据放在底层叶子节点并用双向链表按序串联，同时兼顾了高效的等值点查、范围扫描与稳定耗时。",
        ],
        "interviewQA": [
            {"q": "MySQL InnoDB 和 PostgreSQL 在 B+Tree 叶子节点存的内容有什么本质区别？", "a": "InnoDB 是聚簇索引，主键 B+Tree 叶子直接存整行数据，二级索引叶子存主键值；PostgreSQL 是堆表结构，所有索引（包括主键索引）叶子节点存的都是指向堆表物理位置的指针 `ctid`（页号 + 偏移）。"},
        ],
    },

    "2.3.2": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（W02–W03 精讲）",
        "readingMin": 7,
        "intuition": "把联合索引 `(repo, issue_number)` 想象成一本按「姓氏 → 名字」排好序的纸质电话簿：给全名或只给姓氏都能秒翻；跳过姓氏只找名字只能从头翻到尾。而**回表绝不是跨表 JOIN**——它是在同一张表内部先查二级索引拿主键，再回主键树/堆表捞整行！",
        "deepSections": [
            {
                "title": "最左前缀原则 & 优化器自动重排（面试高频纠偏）",
                "body": "对于联合索引 `(a, b, c)`，条件只要包含最左侧连续前缀即可命中。**SQL 里 `WHERE` 的书写顺序不影响最左前缀！** 写 `WHERE issue_number = 14506 AND repo = 'pydantic/pydantic'` 绝对不会失效，因为查询优化器（Query Optimizer）会自动重排 `AND` 等值条件来命中 `(repo, issue_number)`。真正失效的是压根漏写最左列 `repo`。",
            },
            {
                "title": "回表 vs 覆盖索引（绝非跨表！W02 模面核心复测点）",
                "body": "回表发生在**同一张表内部的两棵 B+Tree（或索引与堆表）之间**：",
                "bullets": [
                    "**会回表**：查 `SELECT id, repo, issue_number, title FROM issues WHERE repo=... AND issue_number=14506`。二级索引叶子不含 `title`，InnoDB 必须拿主键 `id` 回同一张表的主键聚簇索引树捞整行（PG 则是拿 `ctid` 回堆表页取行）。",
                    "**免回表（覆盖索引 Covering Index）**：如果 `SELECT` 只查 `id, repo, issue_number`，所需列全在二级索引叶子内，直接返回零回表！PG 中配合 Visibility Map 可走极快的 `Index Only Scan`。这也是为什么线上严禁随手 `SELECT *` 拉出大正文 `body`！",
                ],
            },
            {
                "title": "4 大必背索引失效场景",
                "body": "只要破坏了 B+Tree 原值的有序二分能力，索引就会立刻罢工：",
                "bullets": [
                    "① **违背最左前缀**：联合索引 `(repo, issue_number)` 跳过 `repo` 只查 `issue_number`；或最左列用了范围查询 `repo > 'a'` 导致右侧列局部无序。",
                    "② **索引列左侧做算术计算或套函数**：`WHERE issue_number - 1 = 14505` 或 `LOWER(repo) = ...`（注意失效原因是对索引列做计算，**不是引号问题**！应把计算移到等号右侧 `issue_number = 14505 + 1`）。",
                    "③ **LIKE 前导通配符**：`LIKE '%ValidationError%'` 失去首字母锚点彻底失效（`LIKE 'Validation%'` 前缀固定可以走索引）。",
                    "④ **隐式类型转换**：字符串列漏加引号 `WHERE repo = 12345`，MySQL 会隐式对列转浮点（等价套函数失效），PG 强类型会直接报错更早暴露 Bug。",
                ],
            },
        ],
        "projectAnchor": "本地 5,856 行实测：跳过 `repo` 只查 `issue_number=14506`，执行代价 `cost` 从 `8.30` 暴涨 **34.7 倍**到 `288.21`（耗时 `0.408ms → 1.994ms`）。",
        "codeLang": "sql",
        "codeExample": "-- ✓ 命中联合索引（优化器重排 AND），且只查索引内字段触发覆盖索引免回表\nSELECT id, repo, issue_number\nFROM issues\nWHERE issue_number = 14506 AND repo = 'pydantic/pydantic';\n\n-- ✕ 索引失效：对索引列做减法计算（应改为 issue_number = 14505 + 1）\nSELECT id, title FROM issues\nWHERE repo = 'pydantic/pydantic' AND issue_number - 1 = 14505;",
        "codeOutput": "正确版: Index Only Scan using uq_issues_repo_number (cost=0.28..4.30)\n错误版: Seq Scan / Filter on issues",
        "blindDrill": {
            "prompt": "某同学说：“联合索引 `(repo, issue_number)` 查 `SELECT repo, issue_number, title FROM issues WHERE issue_number = 14506 AND repo = 'pydantic/pydantic'`，因为 `issue_number` 写在了前面，索引会失效；就算不失效，因为用了联合索引也不用回表。”请揪出他这句话里的 2 处致命错误！",
            "gentleHint": "提示：① 查询优化器看到 AND 等值条件会做什么？② `title` 在联合索引的叶子节点里吗？",
            "solution": "① **“顺序写反索引失效”错**：AND 等值条件且包含最左列 `repo`，查询优化器会自动重排顺序完美命中联合索引；② **“不用回表”错**：`SELECT` 要了 `title`，联合索引叶子只含 `(repo, issue_number, id/ctid)`，不含 `title`，必须回到同一张表的主键聚簇树（或 PG 堆表）捞取整行，一定会回表！",
        },
        "interviewStandard": [
            "联合索引遵循最左前缀原则，查询条件顺序写反不会失效（优化器会自动重排 AND），但跳过最左列、对索引列做计算或套函数、前导通配符 LIKE '%x' 以及隐式类型转换都会导致索引失效。",
            "回表是指在同一张表内部，先查二级索引 B+Tree 拿到主键 id（PG 中是堆表指针 ctid），再回到主键聚簇索引（或堆表）取整行；如果所需列全在二级索引中就能直接返回，则称为覆盖索引，可免去回表开销。",
        ],
        "interviewQA": [
            {"q": "为什么说处处写 `SELECT *` 是数据库性能隐形杀手？", "a": "`SELECT *` 会把 `body` 等大字段强行拉出来，彻底断送覆盖索引（Index Only Scan）的机会，迫使引擎每次查询都额外回表/回堆表做随机磁盘 I/O，同时浪费大量网络带宽与内存。"},
        ],
    },

    "2.3.3": {
        "sourceBadge": "已融合 Downloads 教材级 PDF × 2",
        "readingMin": 6,
        "intuition": "IssueLens 同步新工单时要同时写 `issues` 和 `issue_signals` 两张表——写完第一张突然断电就会留下半残废数据。事务就是把多条 SQL 装进一个不可拆散的防弹包裹，用 ACID 和隔离级别守住数据底线。",
        "deepSections": [
            {
                "title": "ACID 四大特性与 A vs C 的灵魂区分",
                "body": "很多同学背混原子性（A）与一致性（C）：**如果转账代码只写了“A 扣 100”忘了写“B 加 100”并顺利提交，数据库完美保证了原子性（A），但彻底破坏了业务一致性（C）！** A（Undo Log/元组中止）、I（锁+MVCC）、D（Redo Log/WAL 预写日志）三大技术手段加上业务约束，共同服务于 C 这一最终目标。",
            },
            {
                "title": "三大并发异常 & 高频口误防线",
                "body": "按严重程度从重到轻：① **脏读**：读到别人未提交的假数据；② **不可重复读**：同一事务内两次读**同一行**值变了（中间被 `UPDATE` 并提交）；③ **幻读**：同一事务内两次按条件范围查**行数变了**（中间被 `INSERT/DELETE` 并提交）。",
                "bullets": [
                    "**高频口误警报**：背诵时务必重读「**不**」字——PostgreSQL 默认隔离级别是 **RC（读已提交）**，它会防住脏读，但**会发生“不”可重复读**和幻读！",
                    "**MySQL InnoDB 默认 RR（可重复读）**：通过首次快照读生成的 ReadView 复用防住不可重复读，并配合间隙锁（Next-Key Lock）极大缓解幻读。",
                ],
            },
        ],
        "comparison": {
            "headers": ["隔离级别（从松到严）", "脏读", "不可重复读（同行值变）", "幻读（范围行数变）", "数据库默认与说明"],
            "rows": [
                ["1. 读未提交 (RU)", "可能发生", "可能发生", "可能发生", "极不安全，生产几乎不用"],
                ["2. 读已提交 (RC)", "避免", "可能发生", "可能发生", "PostgreSQL 默认（每条 SQL 刷快照）"],
                ["3. 可重复读 (RR)", "避免", "避免", "InnoDB 极大缓解", "MySQL InnoDB 默认（首查锁快照+间隙锁）"],
                ["4. 串行化 (Serializable)", "避免", "避免", "避免", "强制等效排队，并发吞吐最低"],
            ],
        },
        "projectAnchor": "IssueLens 同步脚本与异步状态机落库均包裹在 `async with session.begin():` 事务内，保障 `issues` 与 `issue_signals` 双表写入全成或全回滚。",
        "codeLang": "sql",
        "codeExample": "SHOW transaction_isolation;  -- PG 默认输出: read committed\n\nBEGIN;\n  INSERT INTO issues (repo, issue_number, title, state) VALUES ('pydantic/pydantic', 99999, 'Demo', 'open');\n  INSERT INTO issue_signals (issue_id, pydantic_version) VALUES (currval(pg_get_serial_sequence('issues', 'id')), '2.10.0');\nCOMMIT;",
        "codeOutput": "transaction_isolation = read committed",
        "blindDrill": {
            "prompt": "在 PostgreSQL 默认隔离级别（RC）下，事务 A 先读 `id=10` 的 `state` 为 `'open'`；事务 B 将其改为 `'closed'` 并提交；事务 A 未提交再次查询同一行。① 第二次读到什么？属于哪种并发异常？② 换成 MySQL InnoDB 默认级别结果有何不同？",
            "gentleHint": "记住：PG 默认每条 SQL 刷新快照；MySQL 默认整个事务复用第一次普通 SELECT 的 ReadView 快照。",
            "solution": "① PG 默认 RC 下第二次读到 **`'closed'`**，属于**不可重复读**；② 换成 MySQL InnoDB 默认 RR，第二次依然读到 **`'open'`**，因为首次快照读创建的 ReadView 全程复用，屏蔽了中途已提交的修改！",
        },
        "interviewStandard": [
            "事务 ACID 中，原子性保证动作全有或全无、隔离性防并发干扰、持久性靠 WAL/Redo Log 保提交不丢，三者与业务约束共同守住一致性这一最终目标。",
            "并发异常分脏读（未提交）、不可重复读（同行值变）和幻读（行数变）；PostgreSQL 默认 RC 隔离级别只防脏读，而 MySQL InnoDB 默认 RR 级别，通过 MVCC 快照读配合间隙锁同时防住了脏读、不可重复读及绝大多数幻读场景。",
        ],
        "interviewQA": [
            {"q": "MySQL Redo Log 和 PostgreSQL WAL 都在解决 ACID 里的哪一个特性？为什么不直接改完立刻刷盘数据页？", "a": "都在解决 **D（持久性）**。数据页修改是离散随机磁盘 I/O（极慢），而 WAL / Redo Log 是**顺序追加写盘**（极快）；提交时只要日志顺序落盘即可秒返成功，脏页留待后台异步批量刷盘，兼顾性能与断电不丢。"},
        ],
    },

    "2.3.4": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（本地 5,856 行真实实测）",
        "readingMin": 5,
        "intuition": "`EXPLAIN` 只是让优化器“纸上谈兵”估计划，加上 `ANALYZE` 才会**真刀真枪跑一遍**并把真实耗时、扫描方式以及白白扔掉的废行数全部摊在聚光灯下！",
        "deepSections": [
            {
                "title": "读懂执行计划紧盯这 4 个指标",
                "body": "排查慢 SQL 时别被几十行英文吓到，只需像医生看化验单一样盯死 4 项：",
                "bullets": [
                    "**`Seq Scan` vs `Index Scan` / `Index Only Scan`**：大表出现 `Seq Scan`（全表扫描）立刻拉响警报。",
                    "**`cost=启动代价..总代价`**：优化器估算的相对开销，越小越省力。",
                    "**`actual time=...`**：真实毫秒级执行耗时（注意有 `loops` 嵌套循环时总耗时要乘以 `loops`）。",
                    "**`Rows Removed by Filter`**：数据库辛苦从磁盘读出来、过滤后又扔掉的废行数——越大说明索引过滤性越差、浪费越惨重！",
                ],
            },
            {
                "title": "线上保命铁律：绝不直接对写 SQL 跑 EXPLAIN ANALYZE！",
                "body": "因为 `EXPLAIN ANALYZE` 会**真正执行语句**！生产环境若直接对 `UPDATE` 或 `DELETE` 跑它，数据会被真改真删！必须老老实实用 `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` 包裹，看完计划立刻回滚。",
            },
        ],
        "comparison": {
            "headers": ["本地 5,856 行实测场景", "执行方式", "估算 cost", "真实耗时", "底层真相"],
            "rows": [
                ["命中联合索引 `(repo, issue_number)`", "Index Scan", "8.30", "0.408 ms", "遵循最左前缀，B+Tree 瞬间定位 1 行"],
                ["跳过最左列只查 `issue_number=14506`", "扫描整棵索引树", "288.21", "1.994 ms", "违背最左前缀，估算代价暴涨 34.7 倍"],
                ["前导通配符 `LIKE '%ValidationError%'`", "Seq Scan", "1974.20", "6.802 ms", "索引彻底失效，白白过滤扔掉 5,777 废行"],
            ],
        },
        "projectAnchor": "以上三组数据全部来自你在本地 PostgreSQL 16 的 `issues` 表（5,856 行）亲手实测，面试时直接报出 `0.408 ms vs 6.802 ms` 极有说服力！",
        "codeLang": "sql",
        "codeExample": "EXPLAIN ANALYZE\nSELECT id, title FROM issues\nWHERE repo = 'pydantic/pydantic' AND issue_number = 14506;\n\n-- 排查写语句必须套事务回滚保命！\nBEGIN; EXPLAIN ANALYZE DELETE FROM issues WHERE issue_number = 14506; ROLLBACK;",
        "codeOutput": "Index Scan using uq_issues_repo_number (cost=0.28..8.30) -> Execution Time: 0.408 ms",
        "interviewStandard": [
            "排查慢 SQL 时我会用 EXPLAIN ANALYZE 对比估算 cost、扫描方式（Seq Scan vs Index Scan）和 Rows Removed by Filter，定位是否因索引失效扫了大量无效行。",
            "在我的 5,856 行 issues 表实测中，命中 (repo, issue_number) 走 Index Scan 仅需 0.408 ms（cost=8.30），跳过最左列涨到 1.994 ms，而 LIKE '%ValidationError%' 退化为 Seq Scan，耗时 6.802 ms 且过滤丢弃了 5,777 行。",
        ],
        "interviewQA": [
            {"q": "`EXPLAIN` 和 `EXPLAIN ANALYZE` 最大的区别是什么？线上排查 `UPDATE` 慢查询时怎么安全用？", "a": "`EXPLAIN` 只基于统计信息估算计划，不真执行；`EXPLAIN ANALYZE` 会真实执行 SQL 并给出实际耗时与扫描行数。排查 `UPDATE/DELETE` 时必须包在 `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` 事务里，确保绝不改动真实线上数据。"},
        ],
    },

    "2.3.5": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（含 7 步执行图解 + 4 大模板）",
        "readingMin": 7,
        "intuition": "手写复杂 SQL 老报错，90% 是因为把**书写顺序**当成了**执行顺序**！死记 7 步真实执行流水线：`1. FROM/JOIN → 2. WHERE → 3. GROUP BY → 4. HAVING → 5. SELECT(含窗口函数) → 6. ORDER BY → 7. LIMIT`，所有雷区一眼看穿！",
        "deepSections": [
            {
                "title": "3 条由执行顺序推导出的铁律",
                "body": "背下 7 步顺序后，下面 3 个经典报错再也不会踩：",
                "bullets": [
                    "**为什么 `WHERE` 里绝对不能写 `COUNT(*) > 50`？** 第 2 步 `WHERE` 跑在第 3 步 `GROUP BY` 之前，此时还没分组聚合，根本算不出 `COUNT(*)`！分组后筛小组必须放第 4 步 `HAVING`。",
                    "**为什么 `GROUP BY state` 不能配 `SELECT *`？** `GROUP BY` 把每组几千行压扁成 1 行汇总，其他非分组列到底取哪一行的值有歧义，PG 会直接报错拒绝！",
                    "**为什么同层 `WHERE rn <= 3` 会报错？** 窗口函数 `ROW_NUMBER() AS rn` 在第 5 步 `SELECT` 才算出来，而 `WHERE` 第 2 步就跑完了！必须套一层 `WITH CTE` 在外层 `WHERE rn <= 3`。",
                ],
            },
            {
                "title": "四大面试必考手写 SQL 模式（全通杀）",
                "body": "面试白板手写 SQL 几乎 95% 逃不出这 4 种组合：① `GROUP BY` 聚合统计；② `WHERE`（分组前筛单行）+ `HAVING`（分组后筛小组）；③ `LEFT JOIN ... WHERE 右表主键 IS NULL`（查 A 表有但 B 表缺失的未分诊工单，绝不能写 `= NULL`！）；④ `WITH CTE + ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` 解决任意分组 Top-N。",
            },
        ],
        "projectAnchor": "已在本地 PG `issues` + `issue_signals` + `triage_jobs` 三张真表全部手敲跑通！",
        "codeLang": "sql",
        "codeExample": "WITH ranked_by_ver AS (\n    SELECT s.pydantic_version, i.issue_number, i.title, i.comments_count,\n           ROW_NUMBER() OVER (\n               PARTITION BY s.pydantic_version\n               ORDER BY i.comments_count DESC, i.id DESC\n           ) AS rn\n    FROM issues AS i\n    INNER JOIN issue_signals AS s ON s.issue_id = i.id\n    WHERE s.pydantic_version IS NOT NULL\n)\nSELECT pydantic_version, issue_number, title, comments_count\nFROM ranked_by_ver WHERE rn <= 3 ORDER BY pydantic_version, rn;",
        "codeOutput": "pydantic_version | issue_number | comments_count | rn\n2.10.0           | 10912        | 42             | 1",
        "blindDrill": {
            "prompt": "下面 SQL 试图查「每个 state 下 `comments_count >= 10` 的最新 3 条 Issue，且只保留组内总数超 50 条的 state」，请揪出其中的 3 个致命 Bug：",
            "buggyCode": "SELECT *, ROW_NUMBER() OVER (PARTITION BY state ORDER BY created_at DESC) AS rn\nFROM issues\nWHERE comments_count >= 10 AND COUNT(*) > 50 AND rn <= 3\nGROUP BY state;",
            "gentleHint": "对照 7 步执行顺序逐一核查：① GROUP BY 能否配 SELECT *？② WHERE 能否放 COUNT(*)？③ 同层 WHERE 能看见 rn 吗？",
            "solution": "3 处致命 Bug：① `GROUP BY state` 会压扁原行且绝不能配 `SELECT *`（应改用窗口函数 `COUNT(*) OVER (PARTITION BY state)`）；② `WHERE` 跑在分组前，严禁写聚合函数 `COUNT(*) > 50`；③ `rn` 在第 5 步 `SELECT` 才生成，不能在第 2 步同层 `WHERE rn <= 3` 过滤，必须外包 `WITH CTE` 在外层过滤！",
        },
        "interviewStandard": [
            "SQL 逻辑执行顺序决定了 WHERE 在分组前过滤单行（不能写聚合函数），HAVING 在 GROUP BY 后过滤小组，而查“A 表存在但 B 表缺失”的标准写法是 LEFT JOIN ... WHERE 右表主键 IS NULL。",
            "面对“每组取 Top-N”场景，标准解法是用 WITH CTE 搭配窗口函数 ROW_NUMBER() OVER (PARTITION BY 分组列 ORDER BY 排序列 DESC) 编号，再在外层用 WHERE rn <= N 截断。",
        ],
        "interviewQA": [
            {"q": "`ROW_NUMBER()`、`RANK()` 和 `DENSE_RANK()` 遇到并列分数时排名有什么区别？", "a": "假设分数为 `100, 100, 90`：`ROW_NUMBER()` 强制连续不重复（`1, 2, 3`）；`RANK()` 并列跳号（`1, 1, 3`）；`DENSE_RANK()` 并列不跳号（`1, 1, 2`）。"},
        ],
    },

    "2.4.1": {
        "sourceBadge": "已融合 W02 滑窗实战 + Downloads 算法防错卡",
        "readingMin": 6,
        "intuition": "滑动窗口是一把“只往右滑不倒车”的弹性卡尺：右指针负责吸纳新字符，一旦窗口不合法就收缩左指针恢复合法——每个字符最多进出窗口各 1 次，把 O(N²) 压成严格 **O(N)**！",
        "deepSections": [
            {
                "title": "变长滑动窗口（LC 3）：防止 left 倒退的 max 铁律",
                "body": "在 LC 3（无重复字符的最长子串）中，哈希表 `last_pos` 记录每个字符上次出现的下标。遇到重复字符 `ch` 时，绝不能直接写 `left = last_pos[ch] + 1`——遇到 `\"abba\"` 扫到第二个 `'a'` 时，旧的 `last_pos['a']=0` 会把已推进到 2 的 `left` 拽回 1！必须写 **`left = max(last_pos[ch] + 1, left)`**！",
            },
            {
                "title": "定长滑动窗口（LC 438）：严格三拍节律，严禁用 elif！",
                "body": "找所有字母异位词（窗口长度固定为 `len(p)`）用长度 26 的数组 `ord(ch) - 97`（注意 `ord()` 用圆括号！），严守**① 右进 → ② 若超长则左出 → ③ 判 `win == need`** 三拍顺序；绝不能把②和③写成 `if ... elif ...` 互斥！",
            },
        ],
        "comparison": {
            "headers": ["题号", "窗口类型", "1 行保命口诀", "时间 / 空间"],
            "rows": [
                ["LC 3 无重复最长子串", "变长滑窗 + 哈希", "`left = max(last_pos[ch] + 1, left)` 防 `\"abba\"` 倒退", "O(N) / O(Σ)"],
                ["LC 438 字母异位词", "定长滑窗 + 26 数组", "右进 → 左出 → 判相等三拍，严禁用 `elif` 互斥", "O(N) / O(26)"],
            ],
        },
        "projectAnchor": "LC 3（7/7 AC）与 LC 438（6/6 AC）已改通标 `[~]`，明日（12-26）无提示盲敲复测后正式升级 `[x]`！",
        "codeLang": "python",
        "codeExample": "# LC 3: 无重复字符的最长子串\nlast_pos, left, ans = {}, 0, 0\nfor right, ch in enumerate(s):\n    if ch in last_pos:\n        left = max(last_pos[ch] + 1, left)  # 保命 max，防 abba 倒退!\n    last_pos[ch] = right\n    ans = max(ans, right - left + 1)",
        "codeOutput": "s='abba' -> ans=2 | s='abcabcbb' -> ans=3",
        "interviewStandard": [
            "滑动窗口通过保证左右指针单调右移将子串问题降到 O(N)：变长窗口靠哈希表配合 max(last_pos[ch]+1, left) 防止左边界倒退。",
            "定长异位词滑窗用 26 维频次数组严格按“右进 → 超长左出 → 判定相等”三拍推进，绝不能用 elif 互斥收缩与判定。",
        ],
        "interviewQA": [
            {"q": "什么时候不能用滑动窗口？", "a": "当数组包含负数导致窗口扩大/缩小时目标值不具备单调性时（如 LC 560 和为 K 的子数组），滑动窗口失效，应改用前缀和 + 哈希表。"},
        ],
    },

    "2.4.2": {
        "sourceBadge": "已融合 W02 链表 4 题 AC + Downloads 算法防错卡",
        "readingMin": 6,
        "intuition": "链表手撕的终极保命法则就三条：**头节点可能变一律立 `dummy` 哨兵、快慢指针严守 `while fast and fast.next:` 短路求值、相交链表允许停在 `None` 1 步防死循环**！",
        "deepSections": [
            {
                "title": "你亲手 AC 并总结的 4 题防炸雷清单",
                "body": "把 W02 实战暴露的细节一次钉死，链表剩余 3 题（LC 19 / 142 / 234）顺手拿下：",
                "bullets": [
                    "**LC 206 反转链表**：必须 `while head:`！写 `while head.next:` 会漏翻最后一个新头节点且传入空链表直接炸错。",
                    "**LC 141 环形链表**：`while fast and fast.next:` 顺序绝不能写反！靠 Python 短路求值防 `NoneType` 访问 `.next`。",
                    "**LC 21 合并有序链表**：开头立 `dummy = ListNode(0)`，循环结束直接 `curr.next = list1 or list2` 一步接上剩余半截。",
                    "**LC 160 相交链表**：双指针互换跑道必须允许停在 `None` 1 步（`pA = pA.next if pA else headB`），切忌跳过 `None` 导致不相交链表永久死循环！",
                ],
            },
            {
                "title": "明日收尾 3 题速通心法（LC 19 / 142 / 234）",
                "body": "LC 19 删除倒数第 N 个节点：`dummy` + 快指针先走 `n+1` 步，慢指针刚好停在待删节点前驱；LC 142 环形链表 II：快慢相遇后一个放回 `head` 同速各走 1 步必在入环点重逢；LC 234 回文链表：快慢找中点 + 原地反转后半段 + 双指针比对。",
            },
        ],
        "projectAnchor": "已完成 4/7（206/141/21/160），明日（12-26）攻克剩余 3 题完成链表全通！",
        "codeLang": "python",
        "codeExample": "# LC 160 相交链表（允许停在 None 1 步！）\npA, pB = headA, headB\nwhile pA is not pB:\n    pA = pA.next if pA else headB\n    pB = pB.next if pB else headA\nreturn pA",
        "codeOutput": "相交 -> 在交点相遇 | 不相交 -> 同步在 None 相遇并退出循环",
        "blindDrill": {
            "prompt": "找出下面 LC 160 与 LC 141 代码里各自埋藏的 1 个必炸雷：",
            "buggyCode": "def getIntersectionNode(headA, headB):\n    pA, pB = headA, headB\n    while pA is not pB:\n        pA = pA.next if pA.next else headB\n        pB = pB.next if pB.next else headA\n    return pA\n\ndef hasCycle(head):\n    slow = fast = head\n    while fast.next and fast:\n        slow, fast = slow.next, fast.next.next\n        if slow is fast: return True\n    return False",
            "gentleHint": "① 函数 1 遇到长 2 和长 3 且不相交的链表会停吗？② 函数 2 传入 `head = None` 第一瞬间会报什么错？",
            "solution": "① 函数 1 写了 `if pA.next` 跳过了 `None`，不相交链表会永远兜圈死循环，必须改为 `pA = pA.next if pA else headB`；② 函数 2 把 `fast.next` 写在 `fast` 前面，空链表直接炸 `AttributeError`，必须写成 `while fast and fast.next:`！",
        },
        "interviewStandard": [
            "链表操作统一用 dummy 虚拟头节点消除头节点边界特判，反转链表循环条件必为 while head:，快慢指针必写 while fast and fast.next: 利用短路防空指针。",
            "双指针找相交链表时必须允许指针停在 None 一步后再切对方表头，确保不相交链表也能在走完 m+n 步后同步于 None 终止。",
        ],
        "interviewQA": [
            {"q": "LC 19 删除倒数第 N 个节点为什么快指针要提前走 `n + 1` 步而不是 `n` 步？", "a": "单向链表删除目标节点需要拿到它的**前驱节点**；快慢指针都从 `dummy` 出发，快指针多走 1 步（共 `n + 1` 步）后齐步走，当快指针到达 `None` 时，慢指针恰好稳稳停在待删节点的前驱上！"},
        ],
    },

    "2.4.3": {
        "sourceBadge": "明日 12-26 高频手撕 · 配套动态演练台",
        "readingMin": 6,
        "intuition": "LRU 要同时做到「查得快 O(1)」和「挪位置快 O(1)」：单独哈希表没顺序，单独链表查得慢 O(N)——所以**哈希表管 O(1) 直达节点，双向链表管 O(1) 摘链提头与尾淘汰**！",
        "deepSections": [
            {
                "title": "手撕零 Bug 三大设计细节（面试官必逐个追问！）",
                "body": "把下面 3 个“为什么”答透，手写 LRU 永远满分：",
                "bullets": [
                    "**① 为什么必须用双向链表，单向链表不行？** 哈希表直接给你目标节点指针 `node`，单向链表不知道它的前驱 `prev`，删自己必须从头遍历找前驱，瞬间退化为 O(N)！",
                    "**② 为什么必须加 `head` 和 `tail` 两个 dummy 哨兵？** 消除一切空链表/单节点/首尾判空分支，摘除 `_remove` 和头插 `_add_front` 各只需 2–4 行纯指针赋值！",
                    "**③ 为什么 Node 里既存 `val` 又必须存 `key`？** 容量满淘汰最久未用的 `tail.prev` 时，必须取出 `lru_node.key` 去顺手执行 **`del self.cache[lru_node.key]`**，否则哈希表内存泄漏且查出幽灵数据！",
                ],
            },
            {
                "title": "完整 get / put 指针重连流程 & 与 Redis 近似 LRU 的工程关联",
                "body": "`get(k)`：不在 `cache` 返 `-1`，在则 `_remove(node)` + `_add_front(node)` 返回 `node.val`；`put(k, v)`：若 `k` 已在，改值并提头；若不在，先建新节点插头并写入 `cache`，若 `len(cache) > cap` 则摘除 `tail.prev` 并同步 `del cache[evicted.key]`。延伸：Redis 内存淘汰 `allkeys-lru` 因维护全局双向链表开销太大，改用**随机采样 5 个键淘汰最久未用**的近似 LRU！",
            },
        ],
        "projectAnchor": "Hot 100 最高频面试手撕题（LC 146），同时直接连通 Redis `allkeys-lru` 与操作系统页面置换算法！下滑即可单步演练。",
        "codeLang": "python",
        "codeExample": "class Node:\n    def __init__(self, key=0, val=0):\n        self.key, self.val = key, val\n        self.prev = self.next = None\n\nclass LRUCache:\n    def __init__(self, capacity: int):\n        self.cap, self.cache = capacity, {}\n        self.head, self.tail = Node(), Node()\n        self.head.next, self.tail.prev = self.tail, self.head\n\n    def _remove(self, n: Node):\n        n.prev.next, n.next.prev = n.next, n.prev\n\n    def _add_front(self, n: Node):\n        n.next, n.prev = self.head.next, self.head\n        self.head.next.prev = self.head.next = n",
        "codeOutput": "get(k) -> O(1) | put(k, v) -> O(1) | Space -> O(capacity)",
        "blindDrill": {
            "prompt": "写完 `put(key, value)` 容量满淘汰逻辑时，某同学只写了 `self._remove(self.tail.prev)` 却忘了从 `self.cache` 删键，而且他的 `Node` 类只存了 `self.val` 没存 `self.key`。线上会出什么严重 Bug？",
            "gentleHint": "想想淘汰之后再调用 `get(被淘汰的旧key)` 以及 `len(self.cache)` 会发生什么？",
            "solution": "① 被淘汰的旧 key 依然留在 `self.cache` 里，`get(旧key)` 会复活一个已摘链的幽灵节点并把链表搞乱；② `self.cache` 无限膨胀内存泄漏，每次新 `put` 都会因 `len(self.cache) > cap` 错误触发淘汰！因此 `Node` 必须存 `key` 且淘汰时同步 `del self.cache[evicted.key]`。",
        },
        "interviewStandard": [
            "LRU 缓存用哈希表实现 O(1) 定位节点，用带头尾哨兵的双向链表实现 O(1) 摘链提头与尾部淘汰，单向链表无法 O(1) 拿到前驱节点。",
            "链表节点必须同时存 key 和 val，因为在满容量淘汰 tail.prev 时，必须拿到 node.key 才能同步把哈希表里的旧键删干净。",
        ],
        "interviewQA": [
            {"q": "Redis 的 `allkeys-lru` 也是维护一条覆盖几千万个 Key 的大双向链表吗？", "a": "不是！维护全局大链表内存指针开销巨大且淘汰竞争严重；Redis 采用**近似 LRU**：每个对象头记录 24 位最近访问时间戳，内存不足时随机抽样（默认 5 个 Key）直接淘汰其中最久未访问的那个，省内存且效果极接近精确 LRU。"},
        ],
    },

    "3.1.1": {
        "sourceBadge": "已融合 Downloads 教材级 PDF × 2",
        "readingMin": 5,
        "intuition": "正排扫表就像查“事务”出现在哪几页时从第 1 页翻到末页；**倒排索引就是教科书最后面的主题索引页**——建立 `词元(Term) → 有序文档 ID 列表(Posting List)` 映射，多词查询直接双指针升序归并求交集，O(n+m) 瞬间跳过 99% 无关文档！",
        "deepSections": [
            {
                "title": "倒排索引的两大物理组件与双指针归并",
                "body": "文本先经过分词归一化（转小写、去 `on/in/the` 等停用词、提取词干 `parsing → pars`），生成：① **有序词典（Term Dictionary）**，支持 O(log V) 查词；② 每个词对应的**升序倒排表（Posting List）**，记录 `[DocID: 出现位置]`。搜索 `timeout AND ValidationError` 时用双指针归并 `[1, 2] ∩ [1, 3] = [1]`，全程不读正文！",
            },
            {
                "title": "工业级优化：跳表加速、Roaring Bitmap 与写放大权衡",
                "body": "当一个高频词的倒排表长达百万项、另一个稀缺词只有 10 项时，工业引擎（Lucene/ES/PG GIN）会给倒排表挂上**跳表（Skip List）或 Roaring Bitmap** 实现大跨步跳跃求交集；但任何倒排索引都是**空间换时间**——每次增改文档都要切出几十上百个词元同步更新多条倒排链，带来明显写入放大。",
            },
        ],
        "projectAnchor": "倒排索引是 IssueLens「关掉大模型也能毫秒出候选」的第一块基石，直接驱动 W03 的 GIN 索引与 `pg_trgm`。",
        "codeLang": "text",
        "codeExample": "Term Dictionary (有序词典)   ->  Posting List (升序文档 ID 列表)\n--------------------------------------------------------------\n\"pydant\"                     ->  [Doc 1: pos 1]\n\"timeout\"                    ->  [Doc 1: pos 4, Doc 2: pos 2]\n\"validationerror\"            ->  [Doc 1: pos 2, Doc 3: pos 1]\n\n查询 timeout AND validationerror => 双指针归并 [1, 2] ∩ [1, 3] = [1] !",
        "codeOutput": "命中 Doc 1（跳过 99% 无关文档正文）",
        "interviewStandard": [
            "传统 LIKE '%xxx%' 属于正排扫表，必须逐行扫描全文；倒排索引通过建立“词元（Term）→ 有序文档 ID 列表（Posting List）”的反向映射，像书末主题索引一样跳过绝大多数无关文档。",
            "多词检索时，引擎先在词典中快速定位各词元的有序倒排链表，再通过双指针归并（配合跳表/Bitmap）求交集或并集，将检索耗时从全表线性扫描降到毫秒级。",
        ],
        "interviewQA": [
            {"q": "如果一个词的倒排表长 100 万，另一个词的倒排表只有 10 个元素，双指针求交集还要扫 100 万次吗？", "a": "不用！工业级倒排表会附带**跳表（Skip List）或 Roaring Bitmap**，短表每拿一个 DocID 可以大跨步跳过长表里成千上万个小 ID，实现亚线性求交集。"},
        ],
    },

    "3.1.2": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（含 75.6 倍实测 + 3 大暗坑）",
        "readingMin": 7,
        "intuition": "在 PostgreSQL 全文检索中记住一对黄金搭档分工：**每行独立的 `search_vector` 存储生成列负责“准”（记录词干、位置与标题 A / 正文 B 权重供 `ts_rank` 算分）；整张表共用的 `GIN` 索引负责“快”（维护全局倒排清单毫秒级筛候选）**！",
        "deepSections": [
            {
                "title": "为什么绝不能在 WHERE 里现场跑 to_tsvector？",
                "body": "如果写成 `WHERE to_tsvector('english', body) @@ ...`，每次查询都要把 5,856 条正文现场重新分词，CPU 直接飙爆且完全走不了索引！生产标准写法是用 `GENERATED ALWAYS AS (...) STORED` 存储生成列提前算好存盘，再在生成列上建 `GIN` 索引。",
            },
            {
                "title": "三大实战暗坑（含你亲手捕获的 Bad Case #1！）",
                "body": "这三条踩坑全来自本地真库实测，面试讲出来直接拉满工程可信度：",
                "bullets": [
                    "**暗坑 1：`to_tsquery` 遇空格直接语法崩溃**——接收用户输入必须用 `plainto_tsquery`（或 `websearch_to_tsquery`），自动拆词防报错。",
                    "**暗坑 2（真实 Bad Case #1）：`plainto_tsquery` 用 `&` 强绑版本号**——查询句只要带了新版本号 `\"2.14.4\"`，老版本同款报错帖会被 FTS 整片误杀！",
                    "**暗坑 3：两大抓瞎场景 & 写放大代价**——① 搜半截驼峰类名 `SchemaGeneration` 直接返回 **0 条**；② 同义词字面零重叠得 0 分；③ 每次增改都要重算 `search_vector` 并更新 GIN 里多条倒排项（`fts_gin` 占 6.5 MB）。",
                ],
            },
        ],
        "projectAnchor": "已在 `Alembic 0002_add_fts_gin` 实测落地：5,856 行 `issues` 表查询延迟从 **`149.504 ms → 1.978 ms`（提速 75.6 倍）**！",
        "codeLang": "sql",
        "codeExample": "ALTER TABLE issues ADD COLUMN search_vector tsvector GENERATED ALWAYS AS (\n    setweight(to_tsvector('english', coalesce(title, '')), 'A') ||\n    setweight(to_tsvector('english', coalesce(body, '')), 'B')\n) STORED;\nCREATE INDEX ix_issues_search_vector ON issues USING GIN (search_vector);\n\nSELECT id, issue_number, title, ts_rank(search_vector, q) AS score\nFROM issues, plainto_tsquery('english', 'validation error timeout') AS q\nWHERE search_vector @@ q ORDER BY score DESC LIMIT 10;",
        "codeOutput": "Before GIN: 149.504 ms | After GIN: 1.978 ms (75.6x speedup!)",
        "blindDrill": {
            "prompt": "既然 GIN 索引里已经存了所有词根和行号，为什么不把 `search_vector` 列删掉省硬盘？或者反过来，既然每行都有 `search_vector` 列了，为什么不删掉 GIN 索引？",
            "gentleHint": "回想核心分工：谁负责「快」（定位行号），谁负责「准」（保留位置与 A/B 权重算 `ts_rank`）？",
            "solution": "① 删掉 `search_vector` 列会导致每次给候选行算 `ts_rank` 时必须现场重新对标题/正文做分词与加权，CPU 飙升（失去「准」的高效支撑）；② 删掉 GIN 索引则失去全局倒排目录，`WHERE search_vector @@ query` 会退化为全表 `Seq Scan` 扫完 5,856 行（失去「快」的支撑）。两者各司其职缺一不可！",
        },
        "interviewStandard": [
            "在 PostgreSQL 全文检索中，每行独立的 search_vector 存储生成列记录词干、位置和标题 A/正文 B 权重，负责给 ts_rank 算准分；整张表共用的 GIN 索引维护词根到行号的倒排清单，负责毫秒级筛出候选行——在我的 5,856 行本地库实测中将耗时从 149.504 ms 压到了 1.978 ms（提速 75.6 倍）。",
            "但它的代价是写入时需重算 search_vector 并更新多条 GIN 倒排项带来写放大，且对半截报错类名/版本号等子串匹配以及同义语义改写会抓瞎，因此需要搭配 pg_trgm 和向量检索补齐短板。",
        ],
        "interviewQA": [
            {"q": "`to_tsquery` 和 `plainto_tsquery` 接收用户自由输入时有什么致命区别？", "a": "`to_tsquery('english', 'timeout error')` 会因缺少显式布尔运算符 `&` 直接抛出语法错误崩溃；`plainto_tsquery` 会把任意带空格/标点的自然语言安全拆词并用 `&` 连接，绝不因用户输入格式崩溃。"},
        ],
    },

    "3.1.3": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（含 11.3 倍实测与 %v2% 死穴）",
        "readingMin": 5,
        "intuition": "标准全文检索像认整词的英语老师，遇到半截驼峰报错名 `SchemaGeneration` 直接懵圈返回 0 条；**`pg_trgm` 根本不看词典，直接把字符串按连续 3 个字符滑动切碎片塞进 GIN 索引**，专治报错类名、函数名、版本号子串与拼写容错！",
        "deepSections": [
            {
                "title": "3 字符滑动切片原理（show_trgm 眼见为实）",
                "body": "`pg_trgm` 会给每个单词首补 2 个空格、尾补 1 个空格，再按步长 1 切成所有连续 3 字符碎片（Trigram）。例如 `'Schema'` 会被切成 `{\"  s\", \" sc\", \"che\", \"ema\", \"hem\", \"ma \", \"sch\"}`。建好 `USING GIN (title gin_trgm_ops)` 后，连前后带通配符的 `ILIKE '%ValidationError%'` 都能秒走索引！",
            },
            {
                "title": "本地 5,856 行实测战绩 + 必讲 2 大工程代价",
                "body": "在面试时既报收益又主动讲清代价与失效边界，最显高级工程素养：",
                "bullets": [
                    "**实测收益**：搜半截类名 `SchemaGeneration` 从 FTS 的 **0 条 → 60 条全召回**；`ILIKE '%ValidationError%'` 从 **`6.80 ms → 0.60 ms`（提速 11.3 倍）**！",
                    "**死穴（< 3 字符内部子串失效）**：查 `LIKE '%v2%'` 时内部只有 2 个字符，切不出任何 3 字符三元组，直接退回 **`Seq Scan (4.609 ms)`**！",
                    "**体积与写放大代价**：给大字段正文建 `body_trgm` 占用高达 **8.9 MB**（比整个 `fts_gin` 索引 6.5 MB 还大！），且每次更新长正文会切出海量三元组写入 GIN 造成明显写放大。",
                ],
            },
        ],
        "projectAnchor": "W03 已通过 Alembic `0003_add_pg_trgm` 落地，并在真实 Bad Case #1（含 `2.14.4`）中成功兜底撑起了整个 Top-5 召回！",
        "codeLang": "sql",
        "codeExample": "CREATE EXTENSION IF NOT EXISTS pg_trgm;\nSELECT show_trgm('Schema');\n-- 输出: {\"  s\",\" sc\",che,ema,hem,\"ma \",sch}\nCREATE INDEX idx_issues_title_trgm ON issues USING GIN (title gin_trgm_ops);\nEXPLAIN ANALYZE SELECT id, title FROM issues WHERE title ILIKE '%ValidationError%';",
        "codeOutput": "Bitmap Index Scan on idx_issues_title_trgm -> 0.60 ms (原 6.80 ms，提速 11.3 倍)\n注意: WHERE title LIKE '%v2%' -> 退回 Seq Scan (4.609 ms)",
        "interviewStandard": [
            "pg_trgm 不依赖自然语言词典，而是把文本按连续 3 字符切分为三元组并建立 GIN 索引，让 ILIKE '%xxx%' 也能走索引；本地实测把 SchemaGeneration 从 FTS 的 0 条救回 60 条全召回，ILIKE '%ValidationError%' 从 6.80 ms 加速到 0.60 ms（提速 11.3 倍）。",
            "但它对长度不足 3 字符的内部子串（如 LIKE '%v2%'）无法提取三元组，会直接退回 Seq Scan（4.609 ms），且索引体积膨胀明显（body_trgm 占 8.9 MB，比 fts_gin 的 6.5 MB 还大）并带来较高写放大。",
        ],
        "interviewQA": [
            {"q": "为什么 `LIKE '%v2%'` 在装了 `pg_trgm` 后依然走了全表扫描？", "a": "因为 `pg_trgm` 的最小索引单位是连续 3 个字符（Trigram）；内部子串 `v2` 两端都被 `%` 隔开且本身只有 2 个字符，无法拼出任何完整三元组，查询规划器只能放弃索引退回 `Seq Scan`。"},
        ],
    },

    "3.1.4": {
        "sourceBadge": "已融合 Downloads 教材级 PDF × 2（BM25 专题详版）",
        "readingMin": 6,
        "intuition": "在 Pydantic 仓库里搜 `\"pydantic ValidationError\"`：Issue A（3,000 字长帖，15 次 `pydantic` + 1 次 `ValidationError`）vs Issue B（80 字短帖，1 次 `pydantic` + 2 次 `ValidationError`）。**BM25 会稳稳把 Issue B 排第 1**，因为它用「全库 IDF + TF 词频饱和 + 长度归一化」三大杠杆彻底打穿了关键词堆砌作弊！",
        "deepSections": [
            {
                "title": "BM25 三大核心支柱（Issue B 凭什么完胜 Issue A？）",
                "body": "现代搜索引擎核心公式 `Score(D, Q) = Σ IDF(q) · [f(q,D)·(k1+1)] / [f(q,D) + k1·(1 - b + b·|D|/avgdl)]` 背后是三个极其优雅的直觉：",
                "bullets": [
                    "**① 全库 IDF（逆文档频率）**：`ValidationError` 全库罕见、区分度极高；`pydantic` 满大街都是，IDF 趋近于 0。",
                    "**② TF 词频饱和度（参数 k1 ≈ 1.2~2.0）**：得分曲线趋于渐近上限 `k1 + 1`——Issue A 刷屏 15 次 `pydantic` 边际收益几乎为 0，Issue B 的 `ValidationError` 从 1 次涨到 2 次刚好落在最陡涨分区间！",
                    "**③ 文档长度归一化（参数 b ≈ 0.75）**：`|D| / avgdl` 写在分母里（并非三项连乘），80 字短帖更聚焦得高分，3,000 字水帖被压分。",
                ],
            },
            {
                "title": "PostgreSQL 原生 ts_rank 的 3 大短板与演进路线",
                "body": "PG 原生 `ts_rank` ① 只看单行词向量、不算全库 IDF；② 默认不开启长度归一化（需显式传第 3 参数如 `32`）；③ 缺乏 k1 非线性词频饱和曲线。工程上 5.8k 小规模先用 PG FTS 省去 ES 双写与运维，靠混合检索 + RRF + Rerank 兜准精度，十万/百万级再拆独立 ES！",
            },
        ],
        "projectAnchor": "你已在 W03 口答全通 3.1.4，并用 `Issue A vs Issue B` 实战案例建立了对 BM25 和 PG `ts_rank` 边界的清晰判断。",
        "codeLang": "sql",
        "codeExample": "-- 开启 PG ts_rank 文档长度归一化（显式传第 3 参数 32）\nSELECT id, title, ts_rank(search_vector, q, 32) AS norm_score\nFROM issues, plainto_tsquery('english', 'pydantic ValidationError') AS q\nWHERE search_vector @@ q ORDER BY norm_score DESC LIMIT 10;",
        "codeOutput": "BM25 天花板 = 词汇鸿沟（字面零重叠 f(q,D)=0 即得 0 分） -> 必须引入向量路互补！",
        "interviewStandard": [
            "BM25 下 Issue B 排在前面，因为它同时占了三大便宜：高 IDF（ValidationError 更罕见、区分度高）、TF 词频饱和（A 堆砌 15 次 pydantic 边际收益极低）、以及长度归一化（80 字短帖比 3000 字长帖更聚焦）。",
            "PostgreSQL 原生 ts_rank 的最大短板是只看单行词向量、不算全库 IDF，且默认不做长度归一化、缺乏标准的词频饱和曲线，因此工程上 5.8k 小规模先用 PG FTS 省运维，靠混合检索 + RRF + Rerank 兜准精度，十万级再拆 ES。",
        ],
        "interviewQA": [
            {"q": "BM25 里文档长度归一化因子是直接乘在总分外面的吗？", "a": "不是简单三项连乘！`|D| / avgdl` 是加权 `b` 后乘以 `k1` 放在**词频分式的分母里**，起到动态调节词频饱和速度的作用——文档越长，需要出现更多次才能达到同样的 TF 饱和度。"},
        ],
    },

    "3.2.1": {
        "sourceBadge": "已融合 Downloads 教材级 PDF × 2（含 2D 手算翻车案例）",
        "readingMin": 6,
        "intuition": "旧帖写 `\"app freezes when calling API\"`，新帖写 `\"program hangs on HTTP request\"`——两个句子一个重合单词都没有，倒排和 BM25 全得 0 分！**Embedding 就是一台“语义 GPS”**，把句子映射为高维方向箭头，意思越近夹角越小！",
        "deepSections": [
            {
                "title": "2D 手算翻车实例：为什么未归一化绝不能盲用点积？",
                "body": "设查询向量 `q = (1, 0)`，候选 A 是纯超时 `(1, 0)`（方向完美重合），候选 B 是偏题长向量 `(2, 2)`（夹角 45° 但模长 ≈ 2.83）：",
                "bullets": [
                    "**余弦相似度**：`cos(q, A) = 1.000` > `cos(q, B) = 0.707` → **✓ A 排第一（正确！）**",
                    "**未归一化点积**：`q·A = 1.0` < `q·B = 2.0` → **✕ B 居然反超翻车！**（点积被模长带偏了！）",
                    "**L2 归一化魔法结论（必背！）**：当所有向量提前归一化到单位长度（`‖u‖ = ‖v‖ = 1`）时，**点积 `u·v ≡ 余弦相似度 cos θ`**，且 **`‖u - v‖² = 2 - 2 cos θ`**！三者 Top-K 排序完全等价，此时用点积还能省去求模和开根号！",
                ],
            },
            {
                "title": "纯向量检索的 2 大工程死穴（绝不能单腿走路）",
                "body": "① **对精确报错类名、函数名、版本号极不敏感**，容易语义“糊成一片”（`Pydantic 2.9` 与 `2.10` 在向量空间几乎贴在一起）；② **受限于模型 Token 上限**（长 Traceback 尾部会被截断），且每次写入与查询都要花钱与耗时。",
            },
        ],
        "comparison": {
            "headers": ["度量方式", "核心公式", "几何特征", "取值范围与方向", "pgvector 运算符"],
            "rows": [
                ["余弦相似度", "`(u·v) / (‖u‖×‖v‖)`", "只看夹角，忽略模长", "`[-1, 1]`，越大越像（1 最像）", "文本检索默认语义"],
                ["余弦距离", "`1 - cos θ`", "夹角越大距离越远", "`[0, 2]`，越小越像（0 最像）", "`<=>`（必须 ASC!）"],
                ["点积 / 内积", "`Σ ui × vi`", "同时受夹角与模长影响", "`(-∞, +∞)`，越大越像", "`<#>`（负内积 ASC）"],
                ["L2 欧氏距离", "`√(Σ (ui - vi)²)`", "两箭头尖端直线距离", "`[0, +∞)`，越小越像（0 重合）", "`<->`（ASC）"],
            ],
        },
        "projectAnchor": "已在本地 PostgreSQL `pgvector 1.0.0` 实测验证 `<=>` 范围 `0/1/2` 与 `ORDER BY ... ASC` 排序铁律。",
        "codeLang": "sql",
        "codeExample": "SELECT id, title,\n       embedding <=> :query_vec AS cosine_dist,\n       1 - (embedding <=> :query_vec) AS cosine_sim\nFROM issues\nWHERE embedding IS NOT NULL AND state = 'open'\nORDER BY embedding <=> :query_vec ASC LIMIT 5;",
        "codeOutput": "id=10842 | cosine_dist=0.112 | cosine_sim=0.888 (Top-1 最相似)",
        "interviewStandard": [
            "向量未做 L2 归一化时，直接用点积会受模长干扰，导致方向偏但模长更大的向量排在前面，而通用文本语义检索通常主要看夹角方向。",
            "提前归一化到单位长度后，点积严格等于余弦相似度（都是越大越接近 1 越相似），排序一致且省去求模开销；只有换成 pgvector 的余弦距离 <=>（1 - cos θ）时，才是越接近 0 越相似、必须用 ASC 升序。",
        ],
        "interviewQA": [
            {"q": "如果一条 SQL 写成 `ORDER BY embedding <=> :q DESC LIMIT 5` 且没写 `WHERE embedding IS NOT NULL`，线上会发生哪两重灾难？", "a": "① `<=>` 是余弦距离，写 `DESC` 会把最不相关的反义帖子排在最前面；② PostgreSQL 默认 `DESC` 是 **`NULLS FIRST`**，还没生成向量的 `NULL` 行会直接霸占 Top-5！"},
        ],
    },

    "3.2.2": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（含无痛升级 4 步流程图）",
        "readingMin": 6,
        "intuition": "中小规模阶段在 PostgreSQL 里直接启用 `pgvector`，能把事务管理、业务字段过滤（`WHERE state='open'`）和向量检索全收进同一个库，免掉独立向量库的双写一致性灾难——但切记**同维度换模型“不报错却变噪声”**的隐蔽巨坑！",
        "deepSections": [
            {
                "title": "为什么绝不能用普通数组 real[] 存向量？",
                "body": "偷懒用 `real[]` 既无法使用 `<=>` 专用向量距离运算符，也无法在数据量涨到十万级后挂载 `HNSW` 专用向量索引；必须启用 `CREATE EXTENSION IF NOT EXISTS vector` 并定义严格维度的 `vector(N)`。",
            },
            {
                "title": "隐蔽翻车王：同维度（1024 → 1024）换 Embedding 模型！",
                "body": "如果把 1024 维换成 1536 维，PostgreSQL 写入瞬间就会报错拦截；但如果换成另一个**同样是 1024 维的新模型**，`vector(1024)` 只校验类型和长度、不校验语义坐标轴对齐！写入和查询**完全不报错**，但新旧模型跨空间算出的距离形同随机噪声！",
                "bullets": [
                    "**生产级无痛升级 4 步流程**：① 新增新列 `embedding_v2` 并记录模型版本名 → ② 后台异步脚本全量重算全部历史 Issue 回填新列 → ③ 原子切流让查询与新入库统一走 `v2` → ④ 校验召回稳定后下线清理旧列。",
                ],
            },
        ],
        "projectAnchor": "W03 本地 PG16 已启用 `pgvector 1.0.0` 并实测验证 `<=>` 升序查询与模型版本隔离规范。",
        "codeLang": "sql",
        "codeExample": "CREATE EXTENSION IF NOT EXISTS vector;\nALTER TABLE issues ADD COLUMN embedding vector(1024);\n\nSELECT id, title, 1 - (embedding <=> :query_vec) AS cosine_sim\nFROM issues\nWHERE embedding IS NOT NULL AND repo = 'pydantic/pydantic'\nORDER BY embedding <=> :query_vec ASC LIMIT 5;",
        "codeOutput": "CREATE EXTENSION | ALTER TABLE | 5 rows ordered by cosine_dist ASC",
        "blindDrill": {
            "prompt": "下面这段向量检索 SQL 藏了 2 个必炸线上体验的致命错误，请全部揪出：",
            "buggyCode": "SELECT id, title, embedding <=> :query_vec AS dist\nFROM issues\nORDER BY embedding <=> :query_vec DESC\nLIMIT 5;",
            "gentleHint": "① `<=>` 是相似度还是距离？② 在 PostgreSQL 里如果部分行 `embedding IS NULL`，`DESC` 会把 `NULL` 排哪里？",
            "solution": "① `<=>` 返回的是**余弦距离**（越小越相似），写 `DESC` 会把最不相关的反义文档排在 Top-5，必须改为 **`ASC`**；② 漏了 **`WHERE embedding IS NOT NULL`**，在 PostgreSQL 中 `ORDER BY ... DESC` 默认 `NULLS FIRST`，会把所有空向量行顶到最前面！",
        },
        "interviewStandard": [
            "pgvector 的 <=> 返回余弦距离（值越小越相似），写 DESC 会把最不相关的结果排在最前面，必须改为 ASC 升序取 Top-5 并过滤 embedding IS NOT NULL。",
            "同维度（如均为 1024 维）的不同 Embedding 模型向量空间互不对齐，写入 vector(1024) 时数据库不会报错，但跨模型算出的距离近似随机噪声，因此切换模型时需走“建新列标版本 → 后台全量重算 → 原子切流 → 清理旧列”四步无痛升级。",
        ],
        "interviewQA": [
            {"q": "为什么你们 5.8k 条数据阶段直接用 `pgvector` 而不立刻搭一套 Milvus / Qdrant？", "a": "独立向量库会多一套运维组件、额外吃内存，还会带来 PG 业务状态（如 Issue 关闭/打标签）与向量库双写不一致的麻烦；中小规模用 `pgvector` 能在单库事务内同时完成元数据过滤与向量排序，开发与一致性成本最低。"},
        ],
    },

    "3.2.3": {
        "sourceBadge": "已融合 Downloads 教材级 PDF（含 22.9MiB vs 3.81GiB 手算账）",
        "readingMin": 6,
        "intuition": "很多同学一听到向量检索就盲目建 HNSW 索引——真正懂工程的工程师先算内存与计算量的账：**5,856 条 1024 维向量总共才 22.9 MiB，CPU 暴力扫只要几毫秒且 100% 无损召回！** 等涨到十万/百万级（3.81 GiB）再上 HNSW 分层图用极小召回损失换低延迟！",
        "deepSections": [
            {
                "title": "手算资源账：为什么 5.8k 坚决先跑 Exact Scan 基线？",
                "body": "以 1024 维 `float32`（每维 4 字节，单条 **4 KiB**）精确算账：",
                "bullets": [
                    "**当前 5,856 条（Exact Scan 精确扫描）**：原始向量总计仅 **`5,856 × 4 KiB ≈ 22.9 MiB`**，单次全扫仅 ~600 万次乘加，CPU 毫秒级扫完、**0 额外索引内存**、**理论 100% 精确召回**，且 `WHERE` 业务过滤绝不会缺条！",
                    "**100 万条规模（HNSW 分层可导航小世界图）**：原始向量达 **`3.81 GiB`**（还不算图边内存），暴力全扫需 10.2 亿次乘加延迟爆炸！此时必须启用 HNSW（顶层高架快跳 → 中层主干逼近 → 底层局部精搜），将查询压回近似 O(log N) 毫秒级，代价是额外内存、较慢建图写入与约 95%–99% 近似召回。",
                ],
            },
            {
                "title": "HNSW 建索引的 3 个核心工程旋钮",
                "body": "建索引时运算符类必须严格对齐查询（`<=>` 对 `vector_cosine_ops`，`<#>` 对 `vector_ip_ops`，`<->` 对 `vector_l2_ops`），并理解三大参数：",
                "bullets": [
                    "**`m`（默认 16）**：每个节点最多连几条邻居边——越大召回越高，但越吃内存、建得越慢。",
                    "**`ef_construction`（默认 64）**：建索引时挑邻居的候选池——只影响构图耗时与图质量。",
                    "**`hnsw.ef_search`（默认 40）**：**查询时可随时动态调整**的探索候选池，无需重建索引即可在线上自由权衡“更快 vs 更准”！",
                ],
            },
        ],
        "comparison": {
            "headers": ["对比维度", "Exact Scan（精确暴力扫描）", "HNSW（分层小世界图索引）"],
            "rows": [
                ["适用规模", "数千 ~ 数万条（如 5,856 条）", "十万 ~ 百万级以上"],
                ["召回率 Recall", "理论 100% 精确无损", "近似 ~95%–99%（可能漏个别真邻居）"],
                ["资源账（1024d float32）", "5.8k 条仅 22.9 MiB，零索引开销", "100 万条 3.81 GiB + 多层图连线内存"],
                ["写入与 WHERE 过滤", "写入极快；过滤后结果绝对不缺条", "建图更新慢；过滤过严可能候选不足"],
            ],
        },
        "projectAnchor": "这是面试官最爱的“反过度设计”筛人题——主动报出 `22.9 MiB` 与 `3.81 GiB` 的计算过程，直接拉开与背概念选手的差距。",
        "codeLang": "sql",
        "codeExample": "CREATE INDEX idx_issues_embedding_hnsw\nON issues USING hnsw (embedding vector_cosine_ops)\nWITH (m = 16, ef_construction = 64);\n\nSET hnsw.ef_search = 100;",
        "codeOutput": "5.8k 基线: Exact Scan ~3-8ms (100% Recall) | 1M 演进: HNSW ~10ms (~97% Recall)",
        "interviewStandard": [
            "在只有几千条（如 5.8k）向量的小规模场景下，向量总内存仅约 22.9 MiB，Exact Scan（精确扫描）已经足够快且能做到 100% 精确召回，不应盲目提前建 HNSW 索引。",
            "当数据增长到十万/百万级、线性扫描延迟扛不住时，再引入 HNSW 分层图索引，本质上是用额外的内存、构建耗时和少量近似召回损失换取 O(log N) 低延迟查询，并可通过 ef_search 线上动态权衡快与准。",
        ],
        "interviewQA": [
            {"q": "如果用 HNSW 索引同时带很严苛的 `WHERE state = 'open' AND repo = 'xxx'` 过滤条件，为什么有时返回条数不够 `LIMIT 5`？", "a": "因为 HNSW 图遍历时默认先按向量距离探索 `ef_search` 个近邻再做 `WHERE` 后过滤，若满足过滤条件的数据占比极低，候选池扫完可能凑不够 5 条。解法：调大 `hnsw.ef_search`、启用 `pgvector 0.8+` iterative scan 或按热门仓库分区。"},
        ],
    },

    "3.2.4": {
        "sourceBadge": "已融合 Downloads 教材级 PDF · 架构演进分界",
        "readingMin": 5,
        "intuition": "架构设计最忌“5 千条数据硬上分布式集群”——掌握 **`pgvector` 单库一体 vs 拆出独立向量库（Qdrant/Milvus）+ ES** 的三道规模演进分界线，面试场景扩容题稳拿高分！",
        "deepSections": [
            {
                "title": "三阶段规模演进路线图",
                "body": "按数据量、并发写入与多租户隔离三个维度做理性架构决策：",
                "bullets": [
                    "**阶段一（< 10 万条，如当前 5.8k）**：单 PG16 + `GIN` + `pg_trgm` + `pgvector`（Exact Scan），零双写同步坑、强事务一致性、2C2G 轻量云都能流畅跑。",
                    "**阶段二（10 万 ~ 100 万条）**：同库开启 `pgvector HNSW` 索引 + 按 `repo` 逻辑分区/局部索引，开始做读写分离减轻主库检索压力。",
                    "**阶段三（千万级向量 / 50+ QPS 写入 / 1,000+ 仓库）**：单机内存装不下全量 HNSW 图索引（1,000 万 × 4 KiB ≈ 38 GiB+），此时必须拆出分布式 **Qdrant / Milvus** 专司向量分片检索 + **Elasticsearch** 专司 BM25 全文倒排，PG 退回核心元数据主存储并通过 CDC/Kafka 异步同步！",
                ],
            },
            {
                "title": "拆分独立向量库必须同步解决的 2 个新坑",
                "body": "① **双写一致性**：Issue 关闭或编辑后需经 Outbox / Kafka 异步同步更新向量库与 ES，接受最终一致性；② **多仓隔离过滤**：在 Qdrant/Milvus 里按 `repo` 建 Payload 索引或租户分区，防跨仓库串台召回。",
            },
        ],
        "projectAnchor": "直接作为 W12 压测题 #4（“从 1 个仓扩到 1,000 个仓、50 QPS 怎么演进”）的核心底座答案。",
        "codeLang": "text",
        "codeExample": "5.8k 条 (现在)  --> 单 PG16 (Exact Scan 22.9 MiB + GIN/trgm，零双写)\n50万 条 (成长)  --> PG16 + HNSW + 读写分离 + repo 分区\n1000万 条 (大厂) --> PG(主数据) --CDC/Kafka--> Qdrant/Milvus(向量分片) + ES(BM25)",
        "codeOutput": "每一步演进都有明确的瓶颈触发阈值，绝不盲目过度设计！",
        "interviewStandard": [
            "十万到百万级以内优先用 pgvector 单库一体方案，天然支持强事务与 SQL 元数据过滤且免除双写同步负担。",
            "当向量内存突破单机上限（千万级）或面临高频并发写入与多租户扩展时，再拆出独立分布式向量库（Qdrant/Milvus）和 Elasticsearch，并通过 CDC/消息队列做最终一致性同步。",
        ],
        "interviewQA": [
            {"q": "拆出独立向量库之后，如何保证 PostgreSQL 更新了 Issue 状态后向量库不丢更新？", "a": "采用 **Transactional Outbox（本地消息表）或 Debezium CDC**：在更新 PG 业务表的同一事务里写入变更事件，由异步消费者幂等同步到 Qdrant/ES，避免应用层双写半途失败导致数据长期不一致。"},
        ],
    },

    "3.3.1": {
        "sourceBadge": "已融合 W03 混合检索前置过滤与分块实战",
        "readingMin": 5,
        "intuition": "检索系统最怕“垃圾进、垃圾出”：如果在进混合检索前不把 `[bot]` 自动帖和 `wontfix` 过滤掉、不把超长 Issue 和高价值评论合理切块映射，Top-5 候选池很快就会被噪音淹没！",
        "deepSections": [
            {
                "title": "混合检索为什么必须两腿走路？",
                "body": "关键词路（GIN + `pg_trgm`）死守精确异常类名、函数名与错误码；向量路（`pgvector`）打通“app freezes”与“program hangs”的词汇鸿沟。两路互补才能在开源技术工单场景拿到最高召回天花板。",
            },
            {
                "title": "前置噪音过滤 & 正文/评论映射策略",
                "body": "在 `hybrid.py` 查询条件里前置剔除 `author LIKE '%[bot]'`（本地实测排除 9 条 Bot 帖）及 `wontfix` / `design-discussion` 等非查重标签；对超长 Issue 与维护者关键评论做结构感知切块（保留 `issue_id` 外键回溯），避免长尾日志截断或稀释主题向量。",
            },
        ],
        "projectAnchor": "已在 `backend/app/retrieval/hybrid.py` 实测落地，过滤 9 条 Bot 噪音与无效标签。",
        "codeLang": "sql",
        "codeExample": "-- 前置噪音过滤：剔除 Bot、wontfix 与待测自身\nWHERE repo = :repo\n  AND author NOT LIKE '%[bot]'\n  AND NOT (labels && ARRAY['wontfix', 'design-discussion'])\n  AND (:exclude_num IS NULL OR issue_number != CAST(:exclude_num AS INTEGER))",
        "codeOutput": "Filtered 9 bot issues + non-duplicate labels cleanly before RRF ranking",
        "interviewStandard": [
            "混合检索结合了关键词检索对精确报错类名/版本号的高敏度与向量检索对同义改写的语义泛化能力，是技术文档与工单检索的黄金范式。",
            "召回前必须做前置噪音过滤（剔除 Bot 与无效标签）和合理的文档分块回溯映射，避免噪音挤占 Top-K 候选位。",
        ],
        "interviewQA": [
            {"q": "如果一条 Issue 正文很长被切成了 5 个块，检索时 3 个块都命中了，怎么防止 Top-5 全被同一条 Issue 霸屏？", "a": "在归并层按 `issue_id` 去重聚合（取该 Issue 命中块的最高分或 Top-2 均分代表整帖），确保 Top-5 返回的是 5 条不同的候选历史原帖。"},
        ],
    },

    "3.3.2": {
        "sourceBadge": "已融合 W03 实战 + 真实 Bad Case #1 (2.14.4)",
        "readingMin": 6,
        "intuition": "FTS 打分在 `0.01~0.8`，`pg_trgm` 在 `0.1~1.0`，向量余弦在 `0.5~0.95`——量纲完全不同硬加权必乱套！**RRF 根本不看原始分，只看每路排第几名：`Σ 1 / (60 + rank)`**，天然免疫分数漂移，让多路交叉看中的候选稳居榜首！",
        "deepSections": [
            {
                "title": "为什么常数 k 通常选 60，设成 1 行不行？",
                "body": "若 `k=1`，某一路的第 1 名得分 `1/2 = 0.50`，第 5 名仅 `1/6 = 0.16`，单路第 1 名几乎不可撼动，两路都排第 3 的候选（`0.25 + 0.25 = 0.50`）甚至打不过单路第 1！设为 **`k=60`** 后，第 1 名 `1/61 ≈ 0.0164`、第 5 名 `1/65 ≈ 0.0154`，差距平滑，真正让「多路达成共识」的候选压过「单路偶发高分噪音」！",
            },
            {
                "title": "真实实战复盘：Bad Case #1（\"2.14.4\" 强绑漏召回）",
                "body": "在 2026-12-25 实测 5,856 条真数据时，查询含新版本号 `\"2.14.4\"` 时 `plainto_tsquery` 用 `&` 强绑版本号导致老版本同款报错帖 FTS 召回为 0，**全靠 `pg_trgm` 路 + RRF + 规则异常信号加权硬生生把真正原帖拉回 Top-5**！（下滑即可在嵌入式实验室亲手调参复现！）",
            },
        ],
        "projectAnchor": "已在 `backend/app/retrieval/hybrid.py` + `POST /api/v1/search/candidates` 实测跑通 5,856 条真实库（0 LLM / 0 Token，`mode=hybrid_rules` 当前走 `GIN + pg_trgm -> RRF -> signal_boost`）。",
        "codeLang": "python",
        "codeExample": "def rrf_fuse(ranked_lists: list[list[int]], k: int = 60) -> dict[int, float]:\n    scores: dict[int, float] = {}\n    for docs in ranked_lists:\n        for rank, doc_id in enumerate(docs, start=1):\n            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)\n    return scores",
        "codeOutput": "#10842 (FTS: MISS, trgm: #1, Vector: #1, Signal: +0.012) => RRF Total: 0.0432 -> Top-1!",
        "interviewStandard": [
            "不同检索路（BM25/FTS、pg_trgm、向量余弦）的原始打分量纲与分布完全不同，直接加权极易被某一路高分淹没；RRF 只利用各路排名按 1/(k+rank) 累加融合，零调参且跨量纲鲁棒。",
            "常数 k=60 用于平滑头部排名差距，防止单路第一名一家独大，确保多路交叉命中的候选稳居前列，再叠加版本号/异常类名等确定性规则信号加权。",
        ],
        "interviewQA": [
            {"q": "你在 `hybrid.py` 里遇到 `asyncpg` 绑定参数报类型错误是怎么修的？", "a": "在 SQL 里对可能为 `None` 的参数（如 `:exclude_num`）显式写 `CAST(:exclude_num AS INTEGER)`，防止 `asyncpg` 无法推断空参数类型而抛 `AmbiguousParameterError`。"},
        ],
    },

    "3.3.3": {
        "sourceBadge": "已融合 W03 Rerank 精排 + 决策 D-09",
        "readingMin": 6,
        "intuition": "双塔粗排（Bi-Encoder）像海选——把查询和文档分开各算一个向量，速度快但双方从未见过面；**交叉精排（Cross-Encoder / BGE-Reranker）像终面——把查询和候选拼在一起逐字做全注意力精读**，准得多但只给粗排 Top-20 用，且超时必回退 RRF！",
        "deepSections": [
            {
                "title": "Bi-Encoder（双塔粗排）vs Cross-Encoder（交叉精排）",
                "body": "双塔可以离线把 5,856 条文档预编码存进 `pgvector`，线上只需 1 次向量化 + 毫秒级距离计算；缺点是整篇文档被压成一个向量，细节丢失严重。Cross-Encoder 把 `[CLS] Query [SEP] Candidate [SEP]` 一起送入 Transformer，每个词都能跨句做全注意力细比对，专门把“报错类名极像但复现条件相反”的困难负样本精准踢下去！",
            },
            {
                "title": "生产必配高可用护栏：超时自动回退 RRF（绝不回退纯向量！）",
                "body": "Reranker 推理耗时较长或外部 API 偶发抖动，必须设硬超时（如 `1.5s`）：一旦超时或报错立刻降级返回**RRF 融合序**（保留关键词+向量双路共识，绝不退回容易语义糊成一片的纯向量序！）。",
            },
        ],
        "comparison": {
            "headers": ["对比维度", "Bi-Encoder（双塔粗排）", "Cross-Encoder（BGE-Reranker 精排）"],
            "rows": [
                ["输入方式", "Query 与 Doc 分开独立编码", "`[CLS] Query [SEP] Doc [SEP]` 拼接联合编码"],
                ["能否离线预计算", "✓ 可以（存 pgvector）", "✕ 不能（必须在线两两实时推理）"],
                ["速度与规模", "毫秒级扫数万~百万条", "数百毫秒仅适合 Top-20 候选精排"],
                ["判别精度", "中等（易被困难负样本迷惑）", "极高（词级全注意力交叉比对）"],
            ],
        },
        "projectAnchor": "决策 `D-09` 已将 BGE-Reranker + 消融实验定为 P0，W07 将定量测出 V2（RRF）vs V2.5（+Rerank）的 MRR 增益与 P95 延迟代价。",
        "codeLang": "python",
        "codeExample": "async def rerank_with_fallback(query: str, rrf_top20: list[Candidate]) -> list[Candidate]:\n    try:\n        return await asyncio.wait_for(bge_rerank(query, rrf_top20), timeout=1.5)\n    except (asyncio.TimeoutError, httpx.HTTPError):\n        logger.warning('rerank_timeout_fallback_to_rrf')\n        return rrf_top20[:5]  # 优雅回退 RRF，绝不回退纯向量！",
        "codeOutput": "Normal: Top-5 reranked in 320ms | Timeout > 1.5s: Graceful fallback to RRF Top-5",
        "interviewStandard": [
            "Bi-Encoder 双塔将查询和文档分开编码，支持离线预计算和毫秒级海量粗排，但缺少词级细粒度交互；Cross-Encoder 拼接联合编码做全注意力交互，精度极高但算力重，适合对粗排 Top-20 做精排。",
            "生产接入 Rerank 必须加超时熔断，异常时平滑回退到融合后的 RRF 排序（而非纯向量），兼顾高精度与服务可用性。",
        ],
        "interviewQA": [
            {"q": "既然 Cross-Encoder 更准，为什么不直接拿它扫全库 5,856 条 Issue？", "a": "Cross-Encoder 无法离线缓存文档向量，每来 1 个查询都要把 Query 与 5,856 条文档两两拼接做 5,856 次神经网络前向传播，耗时会飙到几十秒且 GPU/API 成本爆炸；因此必须走「毫秒级粗排取 Top-20 → 精排取 Top-5」的漏斗架构。"},
        ],
    },

    "3.3.4": {
        "sourceBadge": "已融合 W03 12-25 封关实测接口",
        "readingMin": 5,
        "intuition": "检验一个 AI 后端项目是不是「调 Prompt 套壳」的终极试金石只有一句：**把大模型 API 拔掉，你的系统还能干什么？** `mode=hybrid_rules` 就是你的硬核答案——0 Token、几十毫秒独立返回带匹配信号解释的 Top-5 候选！",
        "deepSections": [
            {
                "title": "非 LLM 基线接口的三大工程战略价值",
                "body": "① **高可用降级底盘**：线上 LLM 限流、宕机或额度耗尽时，服务秒切 `hybrid_rules` 不白屏；② **客观消融标尺**：W07 评测时拿 V2（非 LLM）和 V3（+Agent）跑同一批 47+ 真值样本，用数字证明大模型到底值不值这笔延迟与 Token 账单；③ **可解释信号输出**：每条候选明确标注命中路数（`fts` / `trgm`）及重合的异常类名与版本号。",
            },
            {
                "title": "面试诚实口径提醒",
                "body": "当前（W03 收官版）`mode=hybrid_rules` 底层走的是 **`GIN 全文 + pg_trgm 三元组 → RRF → signal_boost`**，面试官问到此刻版本时**绝不提前虚吹成已接向量检索**，等向量路回填后同步更新口径！",
            },
        ],
        "projectAnchor": "已在 `backend/app/api/search.py`（`POST /api/v1/search/candidates`）落地并实测跑通 5,856 条真实库。",
        "codeLang": "bash",
        "codeExample": "curl -X POST http://localhost:8000/api/v1/search/candidates \\\n  -H 'Content-Type: application/json' \\\n  -d '{\"repo\":\"pydantic/pydantic\",\"query\":\"PydanticSchemaGenerationError Annotated\",\"mode\":\"hybrid_rules\",\"top_k\":5}'",
        "codeOutput": "{\"mode\":\"hybrid_rules\",\"llm_tokens\":0,\"candidates\":[{\"issue_number\":10842,\"signals\":[\"trgm\",\"exception_match\"]}]}",
        "interviewStandard": [
            "我们专门设计了 mode=hybrid_rules 非 LLM 开关，在完全关闭大模型 API 时仍能依靠规则提取、PostgreSQL 混合检索和 RRF 毫秒级返回带匹配依据的 Top-5 候选。",
            "这一非 LLM 基线既是线上模型故障时的无缝降级底盘，也是离线消融实验中量化验证 Agent 真实增益的客观标尺。",
        ],
        "interviewQA": [
            {"q": "如果面试官追问“那你既然非 LLM 都能召回 Top-5 了，为什么还要加 Agent？”", "a": "检索能高效把范围从 5,856 缩到 5 条（解决召回），但遇到「报错类名完全相同、实际是不同版本或不同复现条件」的困难负样本时，光靠静态检索无法判断要不要去翻历史帖评论区核对维护者结论；受控 Agent 专门用来处理最后这步高歧义证据比对，并输出可溯源的相似证据与关键差异！"},
        ],
    },

    "3.4.1": {
        "sourceBadge": "明日 12-26 新课精讲 · 配套交互沙箱",
        "readingMin": 7,
        "intuition": "MVCC（多版本并发控制）就像给数据库装了**时光机快照**：写事务改数据时不粗暴加锁原地覆盖，而是悄悄追加一个带事务 ID 的新版本——于是**读事务安稳看旧快照，写事务自由写新版本，真正做到读不阻塞写、写不阻塞读**！",
        "deepSections": [
            {
                "title": "PostgreSQL 实现：堆表多版本元组（xmin / xmax）",
                "body": "PG 把新旧版本行都直接存在主表 Heap 页里，每行自带两个隐藏系统列：`xmin`（创建它的事务 ID）和 `xmax`（删除/更新它的事务 ID）。当你执行 `UPDATE` 时，PG **绝不原地改旧行**，而是给旧行盖上 `xmax = 当前事务ID`，再追加写入一行带 `xmin = 当前事务ID` 的新元组！旧死元组随后由 `autovacuum` 异步清理回收。",
            },
            {
                "title": "MySQL InnoDB 实现：Undo Log 版本链 + ReadView",
                "body": "MySQL 聚簇索引里只保留最新版本，老版本通过隐藏指针 `roll_ptr` 串在独立的 **Undo Log 回滚日志链**里。执行快照读时，引擎生成一个 `ReadView`（记录当前活跃未提交事务列表 `m_ids`、最小活跃事务 `min_trx_id`、下一个待分配事务 `max_trx_id`），顺着版本链找到第一条对自己可见的历史记录。",
            },
            {
                "title": "RC vs RR 的唯一分水岭（快照生成时机）",
                "body": "两种隔离级别底层的 MVCC 判断算法一模一样，**唯一差别就是什么时候拍快照**：**RC（PG 默认）**是每执行一条 `SELECT` 都重新拍一张最新快照，因此能立刻看到期间别人已提交的新值（发生不可重复读）；**RR（MySQL 默认）**只在本事务第一次普通 `SELECT` 时拍一次快照并全程复用，因此反复读结果恒定不变！",
            },
        ],
        "comparison": {
            "headers": ["对比维度", "PostgreSQL MVCC", "MySQL InnoDB MVCC"],
            "rows": [
                ["旧版本存放位置", "直接存在主表 Heap 页（多版本元组）", "存在独立 Undo Log 回滚版本链"],
                ["核心隐藏字段", "`xmin`（出生证）、`xmax`（死亡证）", "`trx_id`（事务 ID）、`roll_ptr`（回滚指针）"],
                ["默认隔离级别", "Read Committed（每条 SQL 刷快照）", "Repeatable Read（首查锁死快照）"],
                ["工程代价与清理", "高频 UPDATE 导致表膨胀，依赖 `VACUUM`", "长事务拖住旧视图导致 Undo Log 暴涨"],
            ],
        },
        "projectAnchor": "这直接解释了 W02 为什么要把高频变更状态的 `triage_jobs` 从宽表 `issues` 拆出来——如果合在一张表，PG 每次改任务状态都会复制几 KB 的 Issue 正文造成严重表膨胀与写放大！下滑即可亲手操作 MVCC 双事务沙箱。",
        "codeLang": "sql",
        "codeExample": "SELECT ctid, xmin, xmax, issue_number, state\nFROM issues\nWHERE issue_number = 14506;",
        "codeOutput": "  ctid  | xmin | xmax | issue_number | state\n (42,7) |  814 |    0 |        14506 | open",
        "blindDrill": {
            "prompt": "事务 B 在 `t=1` 时刻 `BEGIN` 并查到 `status='open'`；事务 A 在 `t=2` 执行 `UPDATE status='duplicate'` 但尚未提交；事务 A 在 `t=3` 执行 `COMMIT`。请问事务 B 在 `t=2.5` 和 `t=4` 两次 `SELECT` 分别读到什么？（分 PG 默认 RC 与 MySQL 默认 RR 回答）",
            "gentleHint": "先判断 `t=2.5`（Tx A 未提交）会不会脏读；再看 `t=4`（Tx A 已提交）RC 和 RR 谁刷新了快照。",
            "solution": "① `t=2.5`（Tx A 未提交）：RC 和 RR 下都读到 **`'open'`**（均成功防止脏读）；② `t=4`（Tx A 已提交）：PG 默认 **RC** 重新拍了新快照，读到 **`'duplicate'`**（不可重复读）；MySQL 默认 **RR** 复用 `t=1` 的旧快照，依然读到 **`'open'`**（可重复读）！",
        },
        "interviewStandard": [
            "MVCC 通过保存数据的多个历史版本配合快照可见性规则，让普通快照读不阻塞写、写也不阻塞读，大幅提升数据库并发吞吐。",
            "PostgreSQL 把多版本元组直接存在 Heap 页里靠 xmin/xmax 判定并依赖 VACUUM 清理；MySQL InnoDB 则把旧版本串在 Undo Log 里靠 ReadView 判定；RC 每条语句刷新快照，RR 整个事务复用首次快照。",
        ],
        "interviewQA": [
            {"q": "MVCC 里的「快照读」和「当前读」有什么区别？", "a": "普通 `SELECT` 是快照读，读取历史版本不加锁；`UPDATE`、`DELETE`、`SELECT ... FOR UPDATE` 是当前读，必须读最新已提交版本并加行锁，防止并发更新丢失。"},
        ],
    },

    "3.4.2": {
        "sourceBadge": "明日 12-26 新课精讲 · 锁机制与死锁排查",
        "readingMin": 6,
        "intuition": "MVCC 管的是“读写不打架”，而锁机制管的是“**两个写事务同时改同一行谁先谁后**”——读多写少用乐观锁（版本号 CAS）换高吞吐，高冲突短事务用悲观锁（`FOR UPDATE`），并用统一加锁顺序彻底杜绝死锁！",
        "deepSections": [
            {
                "title": "乐观锁（CAS 版本号）vs 悲观锁（SELECT ... FOR UPDATE）",
                "body": "悲观锁假设冲突一定发生，读数据时直接上排他行锁把别人堵在外面，适合高频抢同一行（秒杀扣库存）；乐观锁不加数据库长锁，靠 `version` 列做原子条件更新 `WHERE id=:id AND version=:old`，影响行数为 0 说明被别人抢先改了再重试，并发吞吐极高！",
            },
            {
                "title": "死锁成因、预防 3 铁律与线上排查视图",
                "body": "事务 A 锁住行 1 等行 2，事务 B 锁住行 2 等行 1 即成死锁环。工程防线：① 批量更新多条记录一律先按主键升序排序保证加锁顺序一致；② **严禁把慢外部 HTTP / LLM API 调用包进数据库事务**；③ 给 `WHERE` 列建好索引防行锁退化为全表扫锁。排查查看 PG `pg_locks` / `pg_stat_activity` 或 MySQL `SHOW ENGINE INNODB STATUS`。",
            },
        ],
        "comparison": {
            "headers": ["对比维度", "乐观锁（version CAS）", "悲观锁（FOR UPDATE）"],
            "rows": [
                ["实现方式", "`UPDATE ... SET ver=ver+1 WHERE id=? AND ver=?`", "`SELECT ... FROM ... WHERE id=? FOR UPDATE`"],
                ["加锁开销", "无长锁等待，读多写少吞吐极高", "持有行排他锁直到 COMMIT，并发等待高"],
                ["适用场景", "任务状态机抢单、低冲突业务更新", "高竞争核心账务扣款、库存扣减"],
            ],
        },
        "projectAnchor": "IssueLens 多 Worker 并发推进 `triage_jobs` 状态机时使用乐观锁 `WHERE id=:id AND status='pending'`，绝不把 10 秒的 LLM 调用放进 DB 事务！",
        "codeLang": "sql",
        "codeExample": "-- 乐观锁原子抢单：并发 10 个 Worker 抢同一个任务，只有 1 个受影响行数=1\nUPDATE triage_jobs\nSET status = 'retrieving', version = version + 1\nWHERE id = :job_id AND status = 'pending' AND version = :old_ver;\n\n-- PostgreSQL 线上排查活跃阻塞与锁等待\nSELECT pid, state, wait_event_type, query FROM pg_stat_activity WHERE wait_event_type = 'Lock';",
        "codeOutput": "UPDATE 1 (抢单成功) | 其他并发 Worker: UPDATE 0 (跳过不重复执行)",
        "interviewStandard": [
            "写冲突少时用基于 version 的乐观锁 CAS 避免锁等待提升吞吐，高冲突核心短事务用 SELECT FOR UPDATE 悲观锁兜底。",
            "防死锁核心是按固定主键顺序加锁、建好索引避免锁升级、且绝不把外部 RPC/LLM 调用包进事务；线上通过 pg_locks/pg_stat_activity 或 SHOW ENGINE INNODB STATUS 定位死锁环。",
        ],
        "interviewQA": [
            {"q": "在 MySQL InnoDB 中，如果 `UPDATE issues SET state='closed' WHERE title='xxx'` 的 `title` 列没建索引，会只锁命中那 1 行吗？", "a": "不会！InnoDB 的行锁是加在索引记录上的；如果 `WHERE` 没走索引退化为全表扫描，引擎会给扫描过的大量甚至全表记录加锁，极易引发严重锁阻塞和死锁！"},
        ],
    },

    # ======================== W04–W08 FLAGSHIP PILLARS ========================
    "4.1.5": {
        "sourceBadge": "W04 高频面试王牌 · 缓存三异常与一致性",
        "readingMin": 6,
        "intuition": "缓存是挡在数据库前的三道护城河：恶意查根本不存在的 Key 叫**穿透**，单个爆款 Key 过期瞬间万箭齐发叫**击穿**，大片 Key 同秒集体过期拖垮 DB 叫**雪崩**！",
        "deepSections": [
            {
                "title": "缓存三异常精准拆解与工程防线",
                "body": "面试官最常让你一口气区分三者并给出落地代码手段：",
                "bullets": [
                    "**缓存穿透（查不存在数据）**：请求既不命中缓存又在 DB 查不到，每次都直击 DB → ① 入口参数强校验先拦非法 ID；② 对 DB 查无结果的 Key 缓存短 TTL 空对象（如 `\"__NULL__\"` 60s）；③ 海量数据前置布隆过滤器（Bloom Filter）。",
                    "**缓存击穿（单热点 Key 过期）**：某个超级热点 Key 过期一瞬间，上万并发同时回源查 DB → ① 分布式互斥锁（Singleflight 单飞，只放 1 个请求回源重建，其余短等重试）；② 逻辑过期（物理永不过期，后台异步刷新）。",
                    "**缓存雪崩（批量同秒过期 / Redis 宕机）**：给 TTL 加上随机抖动 `base + random(0, 300)` 打散过期时间 + 多级缓存/熔断降级 + Redis 主从哨兵高可用。",
                ],
            },
            {
                "title": "Cache-Aside 旁路缓存一致性：为什么「先更新 DB，再删除缓存」？",
                "body": "① 为什么删缓存而不是更新缓存？避免冷数据高频写白算缓存，也防止两个并发写顺序颠倒把旧值覆回缓存；② 为什么先更 DB 再删缓存？若先删缓存再更 DB（写 DB 慢），窗口期内任意读请求都会把旧值重新灌回缓存造成长期脏数据；先更 DB 再删缓存出脏数据的概率极低（且可配短 TTL 或延迟双删兜底）。",
            },
        ],
        "comparison": {
            "headers": ["异常类型", "诱因本质", "典型症状", "工程防线"],
            "rows": [
                ["缓存穿透", "查根本不存在的 Key", "每次直穿 DB 且缓存存不住", "参数校验 + 空值缓存 + 布隆过滤器"],
                ["缓存击穿", "单个爆款热点过期", "瞬间万级请求同击 DB 单行", "分布式互斥锁(单飞) / 逻辑过期"],
                ["缓存雪崩", "批量同秒失效或宕机", "大面积流量涌向 DB 级联崩盘", "TTL 随机抖动 + 降级 + 哨兵集群"],
            ],
        },
        "projectAnchor": "IssueLens 线上演示站给预置高频案例缓存加随机 TTL 防雪崩，并用请求指纹互斥锁防止并发点击同一 URL 击穿 LLM 配额。",
        "codeLang": "python",
        "codeExample": "# 1. 防雪崩：基础 TTL + 随机抖动\nttl = 1800 + random.randint(0, 300)\nawait redis.set(cache_key, payload, ex=ttl)\n\n# 2. Cache-Aside 写路径：先更新数据库，再删除缓存\nawait db.execute(update_stmt)\nawait db.commit()\nawait redis.delete(cache_key)",
        "codeOutput": "TTL spread across [1800s, 2100s] | Cache-Aside dirty-read window minimized",
        "interviewStandard": [
            "缓存穿透用空值缓存与布隆过滤器防不存在的 Key 打穿 DB；击穿用互斥锁或逻辑过期防单热点失效踩踏；雪崩用随机 TTL 抖动与高可用降级防批量同时失效。",
            "Cache-Aside 模式下通常采用“先更新数据库、再删除缓存”的懒加载策略，既避免并发写覆盖旧值，又比先删缓存再更 DB 的脏数据窗口小得多。",
        ],
        "interviewQA": [
            {"q": "如果“先更 DB，再删缓存”里第二步删缓存碰巧网络失败了怎么办？", "a": "① 给所有缓存设置合理的兜底 TTL，保证最终一致；② 将删缓存失败的 Key 写入消息队列/重试表异步重试，直到删除成功。"},
        ],
    },

    "4.2.0": {
        "sourceBadge": "W04 审校前置必修 · 配套阻塞模拟器",
        "readingMin": 6,
        "intuition": "`asyncio` 就像只有 **1 位超级服务员（单线程事件循环）** 的高档餐厅：客人下单等厨房出菜（`await I/O`）时服务员立刻去服务下一桌；但只要有一桌拉着服务员原地干等 3 秒（在 `async def` 里误写了同步 `time.sleep` 或 `requests.get`），全餐厅所有客人都得彻底卡死！",
        "deepSections": [
            {
                "title": "协程高并发的本质 & FastAPI 路由的隐藏陷阱",
                "body": "在 FastAPI 中，`def` 普通同步路由会被框架自动放进 AnyIO 外部线程池执行；而 **`async def` 路由直接跑在主线程的事件循环（Event Loop）上**！只有执行到真正的异步非阻塞 `await`（如 `httpx.AsyncClient`、`asyncpg`、`redis.asyncio`）时才会交出控制权给 `epoll` 调度别的请求。",
                "bullets": [
                    "**灾难现场**：在 `async def` 里调同步 `requests.get()` 或 `time.sleep()`，整个 Uvicorn Worker 瞬间冻死，连 `/health` 探活都跟着超时！",
                    "**3 种标准解法**：① 全链路换异步库；② 不得不调同步 SDK 时包一层 `await asyncio.to_thread(sync_fn)` 甩给线程池；③ 长耗时多轮 Agent 推理直接扔给独立 **ARQ 异步 Worker 进程**！",
                ],
            },
            {
                "title": "并发编排利器：asyncio.gather + asyncio.Semaphore",
                "body": "多路检索（同时查 GIN FTS、pg_trgm、pgvector）可以用 `asyncio.gather()` 并发发出把总延迟从串行相加压到最慢单路耗时；而批量抓外部 API 时务必套上 `asyncio.Semaphore(10)` 限制最大并发数，防止瞬间把下游接口或自己连接池打爆！",
            },
        ],
        "projectAnchor": "2026-12-20 审校特别前置的 W04 必修底座！下滑直接体验 Event Loop 模拟器，点一下红色炸弹看主循环如何冻死。",
        "codeLang": "python",
        "codeExample": "# ✕ 灾难：async def 里写同步阻塞，卡死全站所有并发请求\n@app.get('/bad')\nasync def bad():\n    time.sleep(3)  # 霸占主线程 3 秒不撒手！\n\n# ✓ 正解：非阻塞 await 或用 to_thread 隔离同步函数\n@app.get('/good')\nasync def good():\n    await asyncio.to_thread(legacy_sync_sdk_call)",
        "codeOutput": "并发 5 个 await httpx -> 1.3s 全部 200 OK\n混入 1 个 time.sleep(2.4s) -> 其余请求被迫排队卡死至 3.5s+!",
        "interviewStandard": [
            "Python asyncio 在单线程事件循环中依靠 epoll 非阻塞 I/O 多路复用实现高并发，协程遇到 await I/O 时主动让出控制权去调度其他就绪任务。",
            "FastAPI 的 async def 路由直接运行在主事件循环线程上，一旦误写同步阻塞代码（如 requests.get 或重 CPU 计算）会冻死整个 Worker；应改用全异步驱动、asyncio.to_thread 甩进线程池，或交给独立 ARQ Worker 进程。",
        ],
        "interviewQA": [
            {"q": "那为什么给 FastAPI 起多进程 `uvicorn --workers 4` 不能替代写好异步代码？", "a": "4 个 Worker 进程也只扛得住 4 个同时阻塞的同步请求——第 5 个请求依然要排队等！异步非阻塞让单个 Worker 就能同时挂起几千个等待数据库/LLM 响应的连接，内存和吞吐量级完全不同。"},
        ],
    },

    "4.2.3": {
        "sourceBadge": "W04 核心架构 · 显式任务状态机",
        "readingMin": 5,
        "intuition": "不要用散落各处的布尔标志（`is_done / is_error / need_check`）管理长耗时 AI 任务——8 种组合里 5 种都是非法鬼状态！**显式有限状态机把所有合法状态与允许跃迁写进一张白名单表**，彻底杜绝并发乱序覆盖和非法回退！",
        "deepSections": [
            {
                "title": "IssueLens 7 态显式状态机设计",
                "body": "定义单向合法跃迁：`pending → retrieving → agent_running → verifying → {completed | needs_human | failed}`。其中 `completed / needs_human / failed` 为终态，严禁任何超时重试的旧 Worker 把已完成任务回退覆盖成 `retrieving`！",
            },
            {
                "title": "原子跃迁 + 错误码 + 耗时审计",
                "body": "每次状态跃迁都在 SQL 里校验前驱状态（`WHERE id=:id AND status=:expected_prev`），同时更新 `updated_at`、`stage_latency_ms` 和细粒度 `error_code`，既支持前端 SSE 丝滑进度条，又给线上排障留出完整审计轨迹。",
            },
        ],
        "projectAnchor": "W04 `triage_jobs` 表与 ARQ Worker 核心骨架，直接决定系统高并发与故障恢复的稳健度。",
        "codeLang": "python",
        "codeExample": "class JobStatus(str, Enum):\n    PENDING = 'pending'\n    RETRIEVING = 'retrieving'\n    AGENT_RUNNING = 'agent_running'\n    VERIFYING = 'verifying'\n    COMPLETED = 'completed'\n    NEEDS_HUMAN = 'needs_human'\n    FAILED = 'failed'\n\nALLOWED_TRANSITIONS = {\n    JobStatus.PENDING: {JobStatus.RETRIEVING, JobStatus.FAILED},\n    JobStatus.RETRIEVING: {JobStatus.AGENT_RUNNING, JobStatus.COMPLETED, JobStatus.NEEDS_HUMAN, JobStatus.FAILED},\n    JobStatus.AGENT_RUNNING: {JobStatus.VERIFYING, JobStatus.NEEDS_HUMAN, JobStatus.FAILED},\n    JobStatus.VERIFYING: {JobStatus.COMPLETED, JobStatus.NEEDS_HUMAN, JobStatus.FAILED},\n}",
        "codeOutput": "Transition Guard: completed -> retrieving BLOCKED (IllegalStateTransitionError)",
        "interviewStandard": [
            "长耗时异步 AI 任务必须用显式状态机枚举全部状态与合法跃迁白名单，取代容易产生非法组合的零散布尔标志。",
            "结合数据库条件更新校验前驱状态（乐观锁），可彻底防止重试任务乱序覆盖终态，并清晰记录每阶段耗时与细粒度错误码。",
        ],
        "interviewQA": [
            {"q": "如果 Worker 在 `agent_running` 阶段突然被 OOM 杀掉，任务永远卡死在 `agent_running` 怎么办？", "a": "在表里记录 `heartbeat_at / started_at` 租约时间，配一个轻量级定时巡检（Sweeper）扫描超期无心跳的僵尸任务，按重试上限安全回置 `pending` 重新入队或标记 `failed / needs_human`。"},
        ],
    },

    "4.3.1": {
        "sourceBadge": "W04 核心防线 · 请求指纹幂等防重",
        "readingMin": 5,
        "intuition": "用户手抖连点 5 次提交按钮，或者网络超时客户端自动重试，绝不能连烧 5 份大模型账单！**用 `sha256(repo + issue_number + mode)` 生成确定性请求指纹 + Redis 原子锁 + DB 复用**，连点 100 次只跑 1 次推理！",
        "deepSections": [
            {
                "title": "三层防重闭环（Redis 短锁 + DB 进行中复用 + 近期结果缓存）",
                "body": "收到 `POST /api/v1/triage` 后：① 规范化参数算出指纹 `fp = sha256(f'{repo}:{num}:{mode}')`；② 先抢 Redis `SET lock:fp uuid NX EX 15` 挡住毫秒级并发双点；③ 查 `triage_jobs` 若存在同指纹的**进行中任务**或**10 分钟内已完成任务**，直接返回原有 `job_id`；否则新建任务入队 ARQ！",
            },
            {
                "title": "什么是严格的 HTTP / 业务幂等性？",
                "body": "幂等（Idempotency）指「**同一个请求执行 1 次和执行 N 次，对系统产生的业务副作用完全相同**」。`POST` 提交任务天生非幂等，必须靠业务指纹或客户端 `Idempotency-Key` + 数据库唯一约束把它改造成强幂等接口！",
            },
        ],
        "projectAnchor": "W04 硬验收指标：并发提交 5 次相同 Issue URL，数据库仅建 1 条任务、不重复调用 LLM。",
        "codeLang": "python",
        "codeExample": "fp = hashlib.sha256(f'{repo}:{issue_num}:{mode}'.encode()).hexdigest()\nasync with redis_lock(f'lock:triage:{fp}', ttl=15):\n    existing = await repo.find_active_or_recent_job(fp, within_minutes=10)\n    if existing:\n        return {'job_id': existing.id, 'reused': True}\n    job = await repo.create_and_enqueue(fp, repo_name, issue_num, mode)\n    return {'job_id': job.id, 'reused': False}",
        "codeOutput": "Request #1 -> created job_9a2f | Requests #2~#5 -> reused job_9a2f (0 extra LLM tokens!)",
        "interviewStandard": [
            "POST 提交异步分诊任务天然非幂等，我们通过 sha256(repo+issue+mode) 计算请求指纹，结合 Redis 分布式短锁和 DB 状态表复用进行中/近期任务，确保重复提交不重复扣 Token。",
            "幂等设计必须由 Redis 挡瞬时并发 + 数据库状态/唯一约束兜底，防止锁过期后出现重复任务。",
        ],
        "interviewQA": [
            {"q": "如果用户明确修改了 Issue 正文后想强制重新分诊怎么办？", "a": "两招兼容：① 把 `issue.updated_at` 或正文哈希纳入指纹（正文一变自动生成新指纹）；② 接口提供一个显式 `force_refresh: bool = False` 开关（受更严单 IP 限流保护）。"},
        ],
    },

    "4.3.2": {
        "sourceBadge": "W04 分布式工程 · Redis 锁与 Lua 解锁",
        "readingMin": 6,
        "intuition": "分布式锁不是一句 `SETNX` 就能糊弄过去的——要同时防住**宕机死锁（`NX EX` 原子加锁）、误删别人的锁（`unique_val` + Lua 原子解锁）、以及任务跑太慢锁提前过期（续期/DB 兜底）**三大经典坑！",
        "deepSections": [
            {
                "title": "为什么加锁和解锁都必须保证原子性？",
                "body": "① **加锁**：若拆成 `SETNX` 和 `EXPIRE` 两条命令，第一句跑完进程崩了锁就永不过期变成死锁；必须用单条原子命令 `SET key uuid NX EX 30`；② **解锁**：若在 Python 里先 `GET` 判断相等再 `DEL`，两句之间若卡顿锁刚好过期被 Worker B 抢走，紧接着的 `DEL` 就会**把 Worker B 的锁误删掉**！必须用 Redis **Lua 脚本**把校验与删除合成单线程原子执行！",
            },
            {
                "title": "锁超时续期（看门狗）与最终防线认知",
                "body": "如果任务执行超过锁 TTL，生产级方案（如 Redisson Watchdog）会起后台定时续期；而在我们后端工程里，除了合理估算锁粒度（仅锁“建单防重”几毫秒而非锁住整个 15 秒 LLM 推理！），还应配数据库唯一索引或乐观锁做最终防线。",
            },
        ],
        "projectAnchor": "W04 请求指纹建单防重的核心锁实现，严控锁粒度在毫秒级建单阶段，绝不把慢 LLM 调用锁死在分布式锁里！",
        "codeLang": "lua",
        "codeExample": "-- 加锁: SET lock:triage:<fp> <uuid> NX EX 15\n-- 解锁 Lua 脚本（原子比对归属 + 删除，绝不误删他人的锁）\nif redis.call('GET', KEYS[1]) == ARGV[1] then\n    return redis.call('DEL', KEYS[1])\nelse\n    return 0\nend",
        "codeOutput": "Return 1 (Owner matched & unlocked) | Return 0 (Lock already expired/owned by others -> safe no-op)",
        "interviewStandard": [
            "Redis 分布式锁加锁必须用 SET key unique_val NX EX ttl 单条原子命令防死锁，解锁必须用 Lua 脚本原子校验 unique_val 后再 DEL 防止锁过期后误删其他 Worker 的锁。",
            "工程上要尽量缩小锁粒度（只锁毫秒级建单查重，不锁长耗时 LLM 推理），并配合数据库唯一约束/乐观锁做最终一致性兜底。",
        ],
        "interviewQA": [
            {"q": "Redis 主从异步复制场景下，主节点刚加完锁就宕机了，从节点升级成主节点没同步到这把锁怎么办？", "a": "这就是分布式锁的经典极限场景：从节点不知锁存在会放行第二个客户端。要求极强一致性时需引入 Redlock 认知或改用基于 Raft/Paxos 的强一致协调组件（etcd / ZooKeeper），但大多数业务仍以 Redis 锁 + 数据库唯一键/乐观锁幂等兜底为性价比最高解。"},
        ],
    },

    "5.2.3": {
        "sourceBadge": "W05 核心壁垒 · 手写受控有限状态机 Agent",
        "readingMin": 7,
        "intuition": "生产环境绝不能把系统交给“放飞自我的无限循环 Agent”！受控 Agent 的本质是**80 行透明有限状态机 + 三重硬预算熔断（`max_steps=4` / 耗时 / Token）+ 工具调用去重 + 全链路 Trace 落库**！",
        "deepSections": [
            {
                "title": "为什么自研有限状态机胜过盲套黑盒框架？",
                "body": "Issue 查重分诊 80% 链路是确定性的，手写受控循环让你对每一行 Prompt 组装、单步 `asyncio.wait_for` 超时、工具入参校验、错误码分类和 `agent_traces` 落库拥有 100% 掌控力；面试官顺着代码追问任何细节都能答穿，绝不像套了 10 层 LangChain 封装一样答不上底层机制。",
            },
            {
                "title": "防死循环与防账单爆炸的四道硬防线",
                "body": "每轮循环开始前强制过四关：① **`step <= max_steps(4)`** 硬上限；② **总耗时 `< 25s` & 累计 Token `< budget`** 预算熔断；③ **工具调用哈希去重**——对 `(tool_name, normalized_args)` 建集合，模型连续两次重复查同一个词立刻拦截并强制提示收口；④ **只读工具白名单 + 单步独立超时**，触发任何熔断优雅降级到 `NEEDS_HUMAN_REVIEW`！",
            },
        ],
        "projectAnchor": "IssueLens W05 灵魂模块：配合 4 个只读工具（FastMCP 封装）与 `agent_traces` 表支撑前端轨迹展开及 W07 Bad Case 归因。",
        "codeLang": "python",
        "codeExample": "seen_calls: set[str] = set()\nfor step in range(1, MAX_STEPS + 1):  # 硬上限 max_steps=4\n    if time.monotonic() - start > 25.0 or used_tokens > TOKEN_BUDGET:\n        return fallback_to_human('BUDGET_EXCEEDED', candidates)\n    resp = await llm.chat(messages, tools=READONLY_TOOLS, temperature=0.0)\n    await save_trace(job_id, step, resp)\n    if not resp.tool_calls:\n        return verify_citations(resp.content, candidates)\n    for tc in resp.tool_calls:\n        sig = f'{tc.name}:{canonical_json(tc.arguments)}'\n        if sig in seen_calls:\n            messages.append({'role': 'tool', 'tool_call_id': tc.id, 'content': 'DUPLICATE_CALL_BLOCKED: 请基于已有证据立刻收敛结论'})\n            continue\n        seen_calls.add(sig)",
        "codeOutput": "Step 1: fetch_issue_comments(#10842) 180ms -> Step 2: Final structured JSON -> Verified!",
        "interviewStandard": [
            "我们手写有限状态机驱动受控 Agent，通过 max_steps=4、总耗时和 Token 预算硬熔断、以及 (tool_name, args) 哈希去重彻底杜绝死循环与账单失控。",
            "全部工具限定在只读白名单并配单步超时，每轮决策与入参出参全量落库 agent_traces，触发任何异常均优雅降级为人工复核并保留非 LLM 候选。",
        ],
        "interviewQA": [
            {"q": "如果工具返回了超长的 20 条评论，直接原样塞回 `messages` 会出什么问题？", "a": "会瞬间撑爆下一轮上下文 Token 预算并稀释模型注意力！必须在工具执行层做好截断与排序（如优先保留 `OWNER/MEMBER` 维护者评论、只取前 5 条且每条限 500 字），从源头控制每轮上下文体积。"},
        ],
    },

    "5.3.2": {
        "sourceBadge": "W05 必考底层 · Python GIL 真相与选型",
        "readingMin": 6,
        "intuition": "关于 GIL 最常见的一句半吊子误解是“Python 多线程完全没用”——错！**GIL 只锁 CPU 字节码执行，遇到网络/磁盘 I/O 时线程会主动释放 GIL**，所以多线程对 I/O 密集型有效、只对纯 CPU 计算密集型无效！",
        "deepSections": [
            {
                "title": "GIL 为什么存在？它在什么时刻释放？",
                "body": "CPython 用引用计数管内存，如果没有全局解释器锁（GIL），多线程并发改同一个对象的引用计数必须给每个对象加细粒度锁，会大幅拖慢单线程性能且极易死锁。因此 CPython 加了一把进程级大锁：同进程同一时刻只许 1 个线程跑字节码，但每当线程**发起阻塞 I/O（Socket/磁盘）或运行超过时间片（默认 5ms）或进入释放 GIL 的 C 扩展（如 NumPy）**时，就会主动交出 GIL！",
            },
            {
                "title": "后端工程师并发选型黄金法则",
                "body": "① **高并发网络 I/O（FastAPI / 调 DB / 调 LLM）**：首选 **`asyncio` 单线程协程**（切换开销远低于线程、扛万级连接）；② **不得不调同步阻塞 I/O 库**：用线程池 `asyncio.to_thread`（I/O 时释放 GIL 依然并发）；③ **重 CPU 计算（本地模型推理 / 密集解析）**：必须上**多进程（`multiprocessing` / `uvicorn --workers N`）**，每个进程独立一份 GIL 吃满多核！",
            },
        ],
        "comparison": {
            "headers": ["并发方式", "受 GIL 限制？", "切换开销", "最佳适用场景"],
            "rows": [
                ["多进程", "不受（各进程独立 GIL）", "高（独立内存空间）", "CPU 密集计算 / 多核水平扩展 Uvicorn"],
                ["多线程", "CPU 密集受限；I/O 时释放", "中（内核态线程切换）", "封装同步阻塞 I/O SDK (`to_thread`)"],
                ["asyncio 协程", "单线程无锁竞争", "极低（用户态几纳秒）", "高并发网络 I/O（FastAPI / SSE / LLM API）"],
            ],
        },
        "projectAnchor": "W05 核心底层八股，直接解释为什么 IssueLens 采用 `Uvicorn 多进程 + 单进程内 asyncio 协程 + ARQ 独立 Worker 进程` 的经典组合！",
        "codeLang": "python",
        "codeExample": "# I/O 密集：asyncio 协程并发\nresults = await asyncio.gather(search_fts(q), search_trgm(q), search_vec(q))\n\n# CPU 密集：部署层起多进程绕开 GIL\n# uvicorn app.main:app --workers 4",
        "codeOutput": "3 retrieval branches executed concurrently in max(t1, t2, t3) instead of t1+t2+t3!",
        "interviewStandard": [
            "GIL 是 CPython 保护引用计数线程安全的进程级互斥锁，导致同一进程内多线程无法利用多核并行执行 Python 字节码，因此对纯 CPU 密集型任务无效。",
            "但线程在执行网络/磁盘 I/O 或 C 扩展时会主动释放 GIL，所以 I/O 密集场景多线程依然有效；现代 Python Web 后端通常采用“单进程内 asyncio 协程扛高并发 I/O + 部署层多进程吃满多核”的组合。",
        ],
        "interviewQA": [
            {"q": "有了 GIL，Python 多线程写 `count += 1` 是线程安全的吗？", "a": "**绝对不是！** `count += 1` 对应多条字节码（LOAD → ADD → STORE），线程可能在执行完 LOAD 后因时间片到期被强制切换交出 GIL，导致竞态丢失更新！多线程共享写依然必须加 `threading.Lock()`。"},
        ],
    },

    "6.2.1": {
        "sourceBadge": "W06 反幻觉核心门禁 · 非套壳王牌",
        "readingMin": 6,
        "intuition": "大模型天生会“一本正经胡说八道”——反幻觉不能靠在 Prompt 里求它“请不要编造”，而必须用**确定性后端代码做最后一道铁门**：模型吐出的任何 Issue 编号，不在本次真实检索证据池里的一律当场枪毙！",
        "deepSections": [
            {
                "title": "确定性引用白名单校验（零成本 100% 拦假编号）",
                "body": "后端维护本次任务真实触达过的 `valid_issue_ids: set[int]`（粗排候选 + Agent 工具实际查询过的 ID）。收到 LLM 的结构化结论后，硬校验 `duplicate_of in valid_issue_ids` 及引用原文片段确实来自对应 Issue，彻底杜绝模型把预训练记忆里的无关编号张冠李戴！",
            },
            {
                "title": "校验失败自纠 1 次 → 仍错即降级 NEEDS_HUMAN_REVIEW",
                "body": "一旦抓到幻觉编号，把精确报错（`Issue #99999 不在本次证据池 [10842, 10319...] 中`）回填给 LLM 触发至多 1 次自纠重试；若依然违规或冲突，立刻落入 **`NEEDS_HUMAN_REVIEW`** 并展示非 LLM 候选，绝不把假结论端给开源维护者！",
            },
        ],
        "projectAnchor": "IssueLens 最核心的「非套壳技术壁垒」，W07 评测表里将单独汇报「幻觉拦截次数」作为核心工程指标！",
        "codeLang": "python",
        "codeExample": "def verify_citation(decision: TriageDecision, evidence_ids: set[int]) -> None:\n    if decision.verdict == 'DUPLICATE':\n        if decision.duplicate_of not in evidence_ids:\n            raise CitationVerifyError(\n                f'拦截幻觉编号 #{decision.duplicate_of}，合法候选仅限 {sorted(evidence_ids)}'\n            )",
        "codeOutput": "Injected fake #999999 -> CitationVerifyError caught -> 1 retry -> NEEDS_HUMAN_REVIEW!",
        "interviewStandard": [
            "生产级反幻觉绝不能只靠 Prompt 软约束，必须在后端构建确定性引用强校验门禁，硬校验模型输出的 Issue 编号和证据片段严格存在于本次检索候选或工具返回结果中。",
            "拦截到幻觉后回填精确报错触发至多 1 次自纠重试，仍不通过则优雅降级为 NEEDS_HUMAN_REVIEW 并保留非 LLM 检索候选。",
        ],
        "interviewQA": [
            {"q": "除了校验编号是否存在，怎么防止模型把一条已经关闭修复的老 Bug 和新版本回归误判为简单重复？", "a": "在校验门禁层叠加确定性元信息冲突检测：比对规则层提取的版本号、老帖 `state == 'closed'` 与关闭时间；若新帖版本号明显高于老帖修复版本，自动降低置信度或强制转入人工复核并高亮版本差异。"},
        ],
    },

    "7.1.2": {
        "sourceBadge": "W07 死线 2 核心 · 防数据泄露评测",
        "readingMin": 6,
        "intuition": "评测历史数据时最大的作弊陷阱就是“拿未来剧透过去”：测 2024 年的一条 Issue 时，如果检索库里放了 2025 年才创建的帖子（甚至包含了它自己），跑分再高也是自欺欺人的数据泄露！",
        "deepSections": [
            {
                "title": "严格时间切分（Temporal Split）+ 自召回排除",
                "body": "评测历史样本 `T` 时，检索 SQL 必须硬性加上两条防泄露条件：`WHERE created_at < T.created_at AND issue_number != T.issue_number`，100% 还原它当年刚提交那一秒的真实世界。",
            },
            {
                "title": "困难负样本 + 诚实工程口径（绝不虚吹！）",
                "body": "评测集故意纳入「报错类名极像但非重复」的困难负样本以考验假阳性率；同时按 2026-12-20 审校裁决，诚实定位为「小规模回归评测集（47 条纯 1v1 正样本 + 困难负样本，单条波动 ~2.1%）+ 配对 Bad Case 定性归因」，面试官最欣赏这种实事求是的科学严谨度！",
            },
        ],
        "projectAnchor": "W07 死线 2（2027-01-24）核心验收：跑出 V1 / V2 / V2.5 / V3 四版本真实消融对比表。",
        "codeLang": "sql",
        "codeExample": "-- 时间防泄露评测查询：严禁穿越未来、严禁召回自己\nSELECT issue_number, title FROM issues\nWHERE repo = :repo\n  AND created_at < :target_created_at\n  AND issue_number != :target_issue_number;",
        "codeOutput": "Temporal Split verified: 0 future leaks, 0 self-recalls across all eval cases",
        "interviewStandard": [
            "历史工单查重评测极易发生未来信息穿越与自召回泄露，必须通过 created_at < target 且排除自身实现严格的时间防泄露切分。",
            "评测集不仅含重复正样本，更必须纳入报错极像但根因不同的困难负样本，且如实汇报小样本波动边界并辅以配对 Bad Case 归因。",
        ],
        "interviewQA": [
            {"q": "如果在时间切分下发现某条正样本标注的“原帖”其实创建得比测试样本晚，怎么处理？", "a": "在真实开源社区里确实会出现后发的 Issue 写得更清晰，维护者反过来把早发的关成后发的重复！评测前清洗样本时要检测 `truth.created_at < target.created_at`，过滤掉逆向时间标注或将其归入双向等价簇评估。"},
        ],
    },

    "7.2.1": {
        "sourceBadge": "W07 核心指标 · Recall@5 与 MRR 数学实现",
        "readingMin": 5,
        "intuition": "评检索质量不能只看“有没有找到”，还要看“排在第几位”——**`Recall@5` 衡量前 5 名有没有把真正原帖捞进来（决定天花板），`MRR`（平均倒数排名）衡量原帖排第 1 还是第 5（衡量排序精良度）**！",
        "deepSections": [
            {
                "title": "Recall@K 与 MRR 公式直觉",
                "body": "① **`Recall@5`**：在所有重复正样本中，真实原帖出现在 Top-5 候选里的比例；若 `Recall@5` 只有 60%，说明 40% 的题在进 Agent 前就丢了，改 Prompt 根本救不回来！② **`MRR = (1/N) Σ (1 / rank_i)`**：原帖排第 1 得 `1.0`、排第 2 得 `0.5`、排第 5 得 `0.2`、未进前 5 得 `0`——专门用来量化 **BGE-Reranker 把原帖从第 4 名顶到第 1 名**的真实价值！",
            },
            {
                "title": "检索指标必须与决策/成本指标联动汇报",
                "body": "W07 跑分表同时输出：检索层（`Recall@5`、`MRR`）+ 决策层（判重 `Precision`、假阳性误判率、人工复核率）+ 工程层（Schema 合规率、幻觉拦截数、`P50/P95` 延迟、单次平均 Token 成本），用一张表讲清每一层技术的 ROI。",
            },
        ],
        "projectAnchor": "W07 自动化离线评测脚本核心指标计算模块，直接生成简历上的真实量化数据！",
        "codeLang": "python",
        "codeExample": "def eval_retrieval(cases: list[tuple[list[int], set[int]]], k: int = 5) -> dict[str, float]:\n    hits, rr_sum = 0, 0.0\n    for preds, truths in cases:\n        top_k = preds[:k]\n        first_rank = next((i for i, pid in enumerate(top_k, 1) if pid in truths), None)\n        if first_rank is not None:\n            hits += 1\n            rr_sum += 1.0 / first_rank\n    n = max(1, len(cases))\n    return {'recall_at_k': round(hits / n, 4), 'mrr': round(rr_sum / n, 4)}",
        "codeOutput": "{'recall_at_k': 0.8723, 'mrr': 0.7145}",
        "interviewStandard": [
            "Recall@5 衡量粗排前 5 候选是否覆盖真实原帖，决定了下游 Agent 判断的天花板；MRR 按首个命中位置的倒数取均值，精准反映 RRF 与 Rerank 把正确原帖往前推的排序提升。",
            "在多版本消融实验中，我们将 Recall@5/MRR 与误判率、人工复核率、P95 延迟和单次 Token 成本联合对比，避免只看单一指标陷入盲目堆复杂度。",
        ],
        "interviewQA": [
            {"q": "如果一条样本在 `duplicate_of_numbers` 里有多个等价历史原帖，怎么算 Recall@5 和 MRR？", "a": "在 Top-5 候选里命中任意一个有效原帖即算命中（Recall 计 1），MRR 取**首次命中**的最高排名倒数 `1 / first_rank`，如上面代码用 `truths: set[int]` 自然兼容一对多真值！"},
        ],
    },

    "8.3.4": {
        "sourceBadge": "W04/W08 AI 应用必考 · SSE vs WebSocket vs 轮询",
        "readingMin": 6,
        "intuition": "大模型吐字和异步任务进度更新都是**服务端往浏览器单向推送**——WebSocket 像双向对讲机过重、短轮询像每秒狂问浪费带宽，**SSE（Server-Sent Events）就是一条纯标准 HTTP 的轻巧单向广播水管**，原生支持流式推送与自动断线重连！",
        "deepSections": [
            {
                "title": "为什么 AI 流式产品清一色首选 SSE？",
                "body": "① **纯标准 HTTP/1.1 或 HTTP/2**：无需 `Upgrade` 协议切换，天然穿透公司防火墙、Nginx/Caddy 反代和鉴权中间件；② **浏览器 `EventSource` 原生自带断线自动重连**与 `Last-Event-ID` 续传；③ **完美匹配单向流语义**：客户端只需接收服务端持续吐出的进度事件或增量 Token。",
            },
            {
                "title": "FastAPI 落地必考生死线：断线检测 + 关闭反代缓冲！",
                "body": "① 用户关掉标签页后，如果后端异步生成器继续调 LLM 会白烧大量 Token，必须在 `yield` 前轮询 `await request.is_disconnected()` 及时中止；② 上线配 Nginx/Caddy 反代时切记设置 `X-Accel-Buffering: no`（关闭代理响应缓冲），否则流式事件会被攒满 4KB 才一口气吐给前端失去实时感！",
            },
        ],
        "comparison": {
            "headers": ["方案", "通信方向", "底层协议", "断线重连", "典型场景"],
            "rows": [
                ["SSE（首选）", "服务端 → 客户端单向", "标准 HTTP", "原生自动重连", "LLM 流式吐字、异步分诊进度流"],
                ["WebSocket", "全双工双向", "WS（TCP 升级）", "需手写心跳重连", "IM 聊天、协同编辑、全双工语音"],
                ["短轮询", "客户端定时拉取", "标准 HTTP", "天然无状态", "低频状态查询（高频浪费带宽）"],
                ["长轮询", "挂起 HTTP 等响应", "标准 HTTP", "每次重发请求", "老旧浏览器兼容推送"],
            ],
        },
        "projectAnchor": "决策 `D-07` 已升为 P0：W04 先用极简 FastAPI `StreamingResponse` + `is_disconnected()` 落地，W08 对接前端工作台实时渲染状态流。",
        "codeLang": "python",
        "codeExample": "@app.get('/api/v1/jobs/{job_id}/stream')\nasync def stream_job(job_id: str, request: Request):\n    async def event_gen():\n        async for ev in watch_job_events(job_id):\n            if await request.is_disconnected():\n                break  # 感知断线立刻收尾，停止浪费资源!\n            yield f\"data: {ev.model_dump_json()}\\n\\n\"\n    return StreamingResponse(\n        event_gen(),\n        media_type='text/event-stream',\n        headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'},\n    )",
        "codeOutput": "HTTP/2 200 OK | Content-Type: text/event-stream\ndata: {\"status\":\"retrieving\"}\ndata: {\"status\":\"completed\"}",
        "interviewStandard": [
            "AI 流式输出与异步分诊进度本质是服务端到客户端的单向流，SSE 基于标准 HTTP、原生支持断线重连且穿透代理无障碍，工程复杂度远低于全双工的 WebSocket。",
            "FastAPI 落地 SSE 时需在生成器内检查 request.is_disconnected() 防止客户端离开后继续白烧 Token，并在响应头加上 X-Accel-Buffering: no 防止反向代理攒包破坏流式体验。",
        ],
        "interviewQA": [
            {"q": "HTTP/1.1 下浏览器开太多 SSE 标签页会遇到什么隐藏限制？怎么解决？", "a": "HTTP/1.1 规范限制浏览器对同一域名最多保持 **6 个并发 TCP 连接**，开 6 个 SSE 页面就会把普通接口全部堵死！升级到 **HTTP/2 多路复用**（如 Caddy 自动开启 HTTPS + HTTP/2）即可在单条 TCP 连接上复用上百路 SSE 流彻底解决。"},
        ],
    },
}
