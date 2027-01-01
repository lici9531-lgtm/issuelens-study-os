"""
IssueLens 研习手账 V12.0 — W01–W03 考教一致 × 12 岁小白到高级工程师深度教材库
覆盖 28 个核心节点（W01: 3, W02: 13, W03: 12）：
1. 每个节点严格包含：readingMin / intuition / kidAnalogy / tinyExample / coreTakeaways / deepSections(4段) / interviewTree(3层) / interviewStandard(2句)；
2. 严守「考教一致」铁律：绝不跨兄弟节点串题，且 interviewTree 的每一个 keyPoints 核心术语均已在本节点 deepSections 与 coreTakeaways 中加粗精讲；
3. 纯 Python 标准库，零第三方依赖。
"""

from __future__ import annotations

from typing import Any


V12_W1_W3_NOTES: dict[str, dict[str, Any]] = {
    # ==================== W01 (3) ====================
    "1.1.1": {
        "readingMin": 7,
        "intuition": "用 `uv` 管虚拟环境和 `pyproject.toml` + `uv.lock`，就是给每个项目配一间独立工具房和一张精确到螺丝批次的物料清单，彻底消灭「我电脑上能跑、上线就报错」。",
        "kidAnalogy": (
            "想象你在家里同时做「乐高城堡」和「手工泥塑」，如果把所有工具和零件混装在一个大箱子里，很快就会粘满泥巴、找不到零件。"
            "虚拟环境就是给每个手工单独准备一个透明收纳盒，互不污染；而清单和锁文件就像把每颗积木的编号、颜色、产地都抄在小本本上，"
            "发给同学后他能用一模一样的零件 100% 拼出同一座城堡，而且跑腿小哥 `uv` 速度快到几秒就送货上门！"
        ),
        "tinyExample": (
            "• 传统 `pip install -r requirements.txt`：安装 60 个包约 **38 秒**，且只锁直接依赖，间接包升级就炸。\n"
            "• `uv init && uv add fastapi pydantic sqlalchemy`：Rust 并行解析 + **全局缓存硬链接**，复建环境仅 **0.4 秒**。\n"
            "• 关键文件分工：`pyproject.toml` 声明范围（`fastapi>=0.115`），`uv.lock` 锁死精确版本与 **SHA256 哈希**。\n"
            "• 生产/CI 一键复现：`uv sync --frozen`，拒绝悄悄改锁文件，本地、CI、Docker 依赖 100% 一致。"
        ),
        "coreTakeaways": [
            "**虚拟环境隔离（`.venv`）**：每个项目独享解释器与 `site-packages`，避免全局依赖版本冲突。",
            "**`pyproject.toml`（愿望单） vs `uv.lock`（精确配料表）**：前者写直接依赖与兼容范围，后者锁死全量**传递依赖**精确版本与 **SHA256 哈希**。",
            "**`uv` 极速原理**：基于 **Rust 并行解析**、**全局缓存硬链接（Hardlink）** 与 **PubGrub 依赖求解器**，比传统 `pip` 快 10–100 倍。",
            "**生产复现铁律**：CI 与 Docker 必须使用 **`uv sync --frozen`**，禁止线上漂移升级。",
        ],
        "deepSections": [
            {
                "title": "为什么传统 `pip + requirements.txt` 在团队协作里经常翻车？",
                "body": "很多新手只用 `pip install fastapi` 然后 `pip freeze > requirements.txt`，但上线立刻遇到三大噩梦：① **直接依赖与传递依赖混成一锅粥**——你装了 5 个包，`freeze` 吐出 80 行，半年后想删掉一个弃用库，根本分不清哪 15 个子包是它带进来的；② **跨平台锁不住**——Mac 上 `freeze` 出来的包放到 Linux 容器里直接缺 wheel 或版本不兼容；③ **速度极慢**——`pip` 单线程下载解压，Docker 每次改一行代码重新构建都要苦等两分钟。",
            },
            {
                "title": "核心机制：`pyproject.toml`、`uv.lock` 与 `uv` 极速引擎",
                "body": "现代 Python 工程把「声明」和「锁定」彻底解耦，并交给 Rust 编写的 `uv` 一站式管理（同时接管 Python 版本、`.venv`、依赖解析与安装）：",
                "bullets": [
                    "**`pyproject.toml`（声明文件）**：遵循 PEP 621 标准，只记录项目真正直接依赖的包与版本区间（如 `fastapi>=0.115,<1.0`），并区分 `[project.dependencies]` 与 **`dependency-groups`（开发依赖如 `pytest`/`ruff`）**，清晰干净。",
                    "**`uv.lock`（跨平台锁文件）**：由 **`PubGrub` 依赖求解器**生成，精确锁死所有直接依赖和**传递依赖**的具体版本号、平台 Wheel 列表及 **SHA256 哈希**（防供应链篡改），支持 macOS/Linux/Windows 通用锁定。",
                    "**`uv` 为什么快 10–100 倍**：底层用 **Rust 并行解析与下载**，配合**全局缓存硬链接（Hardlink / Copy-on-Write，简称 `CoW`）**——本机装过的包存进全局缓存，新建 10 个项目 `.venv` 几乎零拷贝、零额外磁盘占用。",
                    "**`uv sync --frozen` 与 `uv run`**：`uv sync --frozen` 严格按 `uv.lock` 还原环境且拒绝修改锁文件；`uv run pytest` 自动在项目 `.venv` 中执行命令，不再忘记手动 `source .venv/bin/activate`。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：不提交 `uv.lock` & Docker 没拆依赖缓存层",
                "body": "① **把 `uv.lock` 写进 `.gitignore`**：应用型项目（如 Web 后端服务）如果只提交 `pyproject.toml` 而不提交 `uv.lock`，上周部署装 `pydantic 2.9`，下周重建自动漂移成 `2.11` 触发线上破坏性变更！**应用项目必须提交 `uv.lock`**（只有开源库才不强制锁死）。② **Dockerfile 先 `COPY . .` 再 `uv sync`**：每次改一行业务代码都会击穿依赖缓存层导致全量重装；正确做法是**先只 `COPY pyproject.toml uv.lock`**，执行 **`uv sync --frozen --no-install-project --no-dev`**（利用 `--no-install-project` 分层安装），最后再 `COPY` 源码。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 根目录通过 `pyproject.toml` 声明 `fastapi`、`sqlalchemy`、`asyncpg`、`pgvector`、`pydantic`、`httpx` 等核心包，开发工具 `pytest`、`ruff` 放进 `[dependency-groups] dev`；提交完整 `uv.lock` 到 Git，本地开发直接 `uv run uvicorn app.main:app --reload`，Dockerfile 与 GitHub Actions 统一跑 **`uv sync --frozen --no-dev`**，实现本地、CI、容器三端零漂移。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`pyproject.toml` 和 `uv.lock` 分别负责什么？为什么应用项目必须把 `uv.lock` 提交到 Git？",
                "keyPoints": ["pyproject.toml 声明直接依赖与范围", "uv.lock 锁死全量传递依赖与 SHA256 哈希", "防止环境漂移保障复现", "区分应用项目与开源库"],
                "a": "`pyproject.toml` 是给人类看的「声明文件」，只写直接依赖和版本范围；`uv.lock` 是给机器看的「精确锁文件」，把所有直接依赖和**传递依赖**的具体版本号与 **SHA256 哈希**全部锁死。对于 Web 后端这类应用项目，必须把 `uv.lock` 提交进 Git 并用 `uv sync --frozen` 安装，才能保证本地、CI 和线上拉到完全一致的包，杜绝今天能跑明天某子包发版就崩的依赖漂移。",
            },
            {
                "tier": "二面深挖",
                "q": "同样是装 Python 包，为什么 `uv` 比传统 `pip` 快一到两个数量级？",
                "keyPoints": ["Rust 并行解析与下载", "全局缓存硬链接", "PubGrub 依赖求解器", "跨平台通用锁文件"],
                "a": "核心有四点：① **Rust 原生编译 + 高并发异步 I/O**，省掉 Python 解释器启动与串行下载开销；② **全局缓存硬链接（Hardlink / CoW）**，同一个包下载解压一次后，多个 `.venv` 直接硬链接复用，几乎零拷贝；③ 采用高效的 **PubGrub 依赖求解器**减少版本回溯次数；④ 支持单次生成**跨平台通用 `uv.lock`**，部署时直接按锁装 wheel，无需再做依赖求解。",
            },
            {
                "tier": "三面工程",
                "q": "在 Dockerfile 和 CI 流水线中使用 `uv` 时，如何做到「既防依赖偷偷升级，又最大化镜像构建缓存」？",
                "keyPoints": ["uv sync --frozen 禁止改锁", "先 COPY pyproject.toml 与 uv.lock 拆层缓存", "--no-dev 剥离开发依赖", "利用 --no-install-project 分层安装"],
                "a": "构建 Dockerfile 分两步走：第一步先**只 `COPY pyproject.toml uv.lock`**，执行 `uv sync --frozen --no-install-project --no-dev`——`--frozen` 保证如果锁文件与声明不一致直接报错失败，`--no-dev` 剔除 `pytest/ruff` 减小镜像体积；第二步再 `COPY . .` 并安装项目本身。这样只要不增删依赖，改业务代码 100% 命中 Docker 缓存层，秒级出包。",
            },
        ],
        "interviewStandard": [
            "我用 `uv` 统一管理 `.venv` 与依赖：`pyproject.toml` 只声明直接依赖与 dev 分组，`uv.lock` 锁死全量传递依赖和 SHA256 哈希，依靠 Rust 并行解析与全局缓存硬链接将环境搭建压到秒级。",
            "CI 与 Dockerfile 严格按先拷贝锁文件再拷贝源码的分层顺序执行 `uv sync --frozen --no-dev`，既最大化构建缓存命中率，又杜绝线上依赖版本漂移。",
        ],
    },

    "1.2.2": {
        "readingMin": 7,
        "intuition": "`docker-compose.yml` 就是一份「本地基础设施拼装图纸」：敲一行 `docker compose up -d`，PostgreSQL（带 pgvector）和 Redis 带着固定端口、硬盘目录和健康检查同时启动，团队零配置开箱即用。",
        "kidAnalogy": (
            "以前搭开发环境就像让你自己从零买砖瓦盖厨房、接水管、装灶台，少拧一颗螺丝就漏水，换台电脑还得重盖一遍。"
            "`docker-compose.yml` 就像一份「房车营地部署清单」：一号车是装好扩展的大冰箱（数据库），二号车是速取柜（缓存），"
            "清单里写明各自接哪根电线、行李放哪个不会丢的储物箱、以及等冰箱制冷达标再开火做饭，按一个开关全营地 5 秒就绪！"
        ),
        "tinyExample": (
            "• 一键拉起：`docker compose up -d` → 同时启动 `postgres`（`pgvector/pgvector:pg16`, 5432）与 `redis`（`redis:7-alpine`, 6379）。\n"
            "• 数据持久化：挂载命名卷 `pg_data:/var/lib/postgresql/data`，`docker compose down` 删容器后 **5,800 条 Issue 零丢失**。\n"
            "• 依赖就绪顺序：`healthcheck` 执行 `pg_isready` + `depends_on: condition: service_healthy`，避免后端比 DB 早启 2 秒报错。\n"
            "• 容器内通信地址：同网络内直接用服务名 `postgres:5432`、`redis:6379`，**绝不能写 `localhost`**。"
        ),
        "coreTakeaways": [
            "**声明式多容器编排**：用 `services` 统一锁定镜像版本（如 `pgvector/pgvector:pg16`），消除环境差异。",
            "**命名卷（Named Volumes）持久化**：容器默认文件系统是临时的，必须挂载 `volumes` 防止重启/重建清库。",
            "**`healthcheck` + `depends_on: condition: service_healthy`**：普通 `depends_on` 只管「进程启动」不管「端口可连」，必须配合健康检查。",
            "**Bridge 网络服务名 DNS 发现**：容器间通信用服务名（`postgres`/`redis`），宿主机访问才用 `localhost:映射端口`。",
        ],
        "deepSections": [
            {
                "title": "为什么不能让每个人在本机手动装 PostgreSQL 和 Redis？",
                "body": "本机裸装数据库是团队新人入职的第一杀手：有人装了 PostgreSQL 14、有人装了 16，有人编译 `pgvector` C 扩展死活找不到头文件，还有人顺手把 Redis 绑在默认端口和另一个项目打架。用 `docker-compose.yml` 把数据库和缓存声明成代码放进 Git，任何新机器只要装了 Docker，执行 `docker compose up -d` 就能获得 100% 相同的数据库版本、扩展、端口和初始库名。",
            },
            {
                "title": "核心机制：Compose 四个必考配置块",
                "body": "一份生产级本地 `docker-compose.yml` 核心就靠四个模块协同工作：",
                "bullets": [
                    "**`services` 与锁定镜像 Tag**：明确写 `pgvector/pgvector:pg16` 和 `redis:7-alpine`，绝不写漂移的 `:latest`；敏感密码通过 **`${POSTGRES_PASSWORD}` 从 `.env` 注入**，不硬编码进 YAML。",
                    "**`volumes`（命名卷持久化）**：容器本身是**无状态临时文件系统（Writable Layer）**，一旦 `docker compose down` 重建容器，里面的表数据全蒸发！把 `/var/lib/postgresql/data` 挂到**命名卷（Named Volume）** `pg_data` 上，数据独立存在于宿主机 Docker 存储区，重建容器数据稳如泰山。",
                    "**`healthcheck` + `depends_on: condition: service_healthy`**：单纯写 `depends_on: [postgres]` 只能保证容器进程刚启动，此时 Postgres 还在初始化磁盘，后端立刻连上去就会爆 `ConnectionRefusedError`。给 Postgres 加上 **`pg_isready -U postgres` 健康检查**、给 Redis 加上 **`redis-cli ping` 健康检查**，再用 `condition: service_healthy`，才真正做到「就绪后再启动依赖服务」。",
                    "**默认 Bridge 网络与服务名 DNS**：Compose 会自动创建一张专用 **Bridge 内部网络**，通过**内置 DNS 按服务名解析容器 IP**（容器间直接写 `postgresql+asyncpg://...@postgres:5432/issuelens`）；而 `ports: '5432:5432'` 只是把容器端口暴露给宿主机调试用。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：容器内写 `localhost` & 误敲 `down -v`",
                "body": "① **容器里的后端连数据库写了 `localhost:5432`**：在容器视角里，`localhost` 指的是**它自己**，而不是宿主机或隔壁 Postgres 容器！结果宿主机跑 Python 能连上，一打进容器就 `Connection refused`——容器互联必须用服务名 **`postgres`**。② **随手执行 `docker compose down -v`**：`-v` 参数会连同**命名卷（Volumes）**一起彻底销毁！平时停服务只用 `docker compose stop` 或 `docker compose down`，只有真想清空重来时才加 `-v`。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `docker-compose.yml` 一键拉起 `postgres`（`pgvector/pgvector:pg16`，自带 `vector` 与 `pg_trgm` 扩展，挂 `pg_data` 卷并配 `pg_isready` 健康检查）和 `redis`（`redis:7-alpine`，开启 `--appendonly yes` 并配 `redis-cli ping` 健康检查）。本地开发时宿主机上的 FastAPI 与 ARQ Worker 通过 `127.0.0.1:5432/6379` 直连，切到全容器部署时仅需把 `.env` 里的主机名换成 `postgres` 和 `redis`。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "在 `docker-compose.yml` 里为什么必须配置 `volumes`？`docker compose down` 和 `docker compose down -v` 有什么区别？",
                "keyPoints": ["容器可写层随销毁丢失", "命名卷持久化独立于容器生命周期", "down 保留数据卷", "down -v 连同命名卷一并删除"],
                "a": "容器默认的可写层是临时的，容器一删里面的数据库文件就跟着没了，所以必须用**命名卷（Named Volume）**把 `/var/lib/postgresql/data` 持久化到容器外部。`docker compose down` 只停止并移除容器和网络，保留命名卷里的数据，下次 `up` 数据都在；而 `docker compose down -v` 会把**命名卷**也一起彻底删掉，相当于清库。",
            },
            {
                "tier": "二面深挖",
                "q": "已经在后端服务里写了 `depends_on: [postgres]`，为什么启动时后端还是经常报 `Connection refused`？怎么彻底解决？",
                "keyPoints": ["depends_on 默认只等容器进程启动", "数据库初始化需要数秒就绪时间", "配置 healthcheck 探测 pg_isready", "配合 condition: service_healthy"],
                "a": "因为普通的 `depends_on` 只管「容器进程已启动（running）」，不管里面的 PostgreSQL 是否已经初始化完磁盘并监听端口。彻底解法是在 `postgres` 服务下配置 **`healthcheck`**（定时执行 `pg_isready -U postgres`），并在依赖方写成 `depends_on: { postgres: { condition: service_healthy } }`；同时应用层连接池也应具备启动重试退避机制。",
            },
            {
                "tier": "三面工程",
                "q": "为什么宿主机跑代码连 `localhost:5432` 正常，把后端打包进 Compose 容器后连 `localhost:5432` 就失败了？容器间网络是怎么通信的？",
                "keyPoints": ["容器内 localhost 指向自身网络命名空间", "Compose 自动创建默认 Bridge 网络", "内置 DNS 按服务名解析容器 IP", "通过 .env 环境变量区分宿主机与容器地址"],
                "a": "每个容器拥有独立的网络命名空间，在后端容器内部 `localhost` 指向它自己而不是宿主机或数据库容器。Docker Compose 会为整组服务创建一张默认 **Bridge 网络**并提供内置 DNS，容器间直接通过**服务名**（如 `postgres:5432`、`redis:6379`）互通。工程上把 `DATABASE_URL` 抽到 `.env` 环境变量里，宿主机调试填 `localhost`，容器运行填服务名 `postgres`，一行代码不用改。",
            },
        ],
        "interviewStandard": [
            "我用 `docker-compose.yml` 锁定 `pgvector/pgvector:pg16` 与 `redis:7-alpine` 镜像，通过命名卷持久化数据，并用 `healthcheck`（`pg_isready`/`redis-cli ping`）配合 `condition: service_healthy` 确保依赖就绪顺序。",
            "容器间通过 Compose 默认 Bridge 网络的内置服务名 DNS 通信，宿主机与容器环境仅靠 `.env` 切换连接串，避免硬编码 `localhost` 和误删数据卷。",
        ],
    },

    "1.3.4": {
        "readingMin": 8,
        "intuition": "抓 GitHub API 既要「懂礼貌」——看响应头剩多少配额、触发限流就按复位时间加抖动退避，又要「记进度」——用 `since` 游标和 `ETag` 做到断网重跑不从头拉、没变化不扣配额。",
        "kidAnalogy": (
            "假设你去图书馆借 5,000 本漫画做笔记，馆长规定每小时最多借 50 本（限流）。"
            "聪明的做法是每借一本就瞄一眼门口的「剩余名额表」，快用完时看一眼几点重新发牌，定好闹钟歇一会儿再接着借（退避）；"
            "下次再来时直接告诉管理员「我上次抄到周二下午 3 点，且第 10 页我带了防伪标签，如果没改过你就别重印给我了」（增量与条件请求），既省次数又不白跑！"
        ),
        "tinyExample": (
            "• 认证配额：带 `GITHUB_TOKEN` 为 **5,000 req/h**（未认证仅 **60 req/h**），每次读响应头 `X-RateLimit-Remaining` 与 `X-RateLimit-Reset`。\n"
            "• 限流退避：当 `Remaining == 0` 或遇到 `403/429` 时，睡 `max(0, reset_ts - now) + random(1, 5)` 秒（防多协程同时惊群）。\n"
            "• 条件请求省配额：带上 `If-None-Match: <ETag>`，内容未变直接返回 **`304 Not Modified`**（**0 次配额消耗**）。\n"
            "• 增量断点续传：传入 `since=last_updated_at&sort=updated&direction=asc`，每页落库后持久化 `sync_cursor`，中断只补剩余页。"
        ),
        "coreTakeaways": [
            "**核心限流响应头**：紧盯 **`X-RateLimit-Remaining`**（剩余额度）、**`X-RateLimit-Reset`**（重置 Unix 时间戳）与 **`Retry-After`**。",
            "**二级限流与指数退避 + Jitter**：除主配额外，高频并发会触发 GitHub **Secondary Rate Limit（403/429）**，需限制并发并使用**指数退避 + 随机抖动（Jitter）**。",
            "**`ETag` + `If-None-Match` 零配额校验**：资源未变更时 GitHub 返回 **`304 Not Modified`**，**不扣减 API 配额**。",
            "**增量同步与断点续传**：利用 **`since`** 参数按 `updated` 升序分页拉取，每页成功入库后才推进 **`sync_cursor` 断点**。",
        ],
        "deepSections": [
            {
                "title": "为什么直接开 `for` 循环狂刷 GitHub API 十分钟就会被封停？",
                "body": "拉取 `pydantic/pydantic` 5,800+ 条 Issue 及其评论，光正文分页就要 60 多次请求，加上评论很容易破千次。如果没做限流保护：① 未带 Token 只有 60 次/小时，1 分钟直接 `403`；② 即使带了 Token 有 5,000 次/小时，开 50 个并发猛打也会瞬间触发 GitHub 的**二级限流（Secondary Rate Limit）**；③ 万一同步到第 4,200 条时网络断了，没有断点记录就只能从第 1 条重头再拉一遍，白白烧光配额。",
            },
            {
                "title": "核心机制：配额感知退避 + `ETag` 条件请求 + `since` 断点续传",
                "body": "工业级同步器把「限流保护」和「增量续传」做成两个正交闭环：",
                "bullets": [
                    "**主配额监控（Primary Rate Limit）**：每次收到响应立刻解析 **`X-RateLimit-Remaining`** 和 **`X-RateLimit-Reset`**。当剩余量低于安全水位（如 `< 50`）或收到 `403/429` 时，计算 `wait = reset_ts - time.time() + random.uniform(1, 5)`，优雅休眠到重置点后再继续。",
                    "**二级限流与指数退避 + Jitter**：短时间并发过高会返回 `403` / `429` 并可能附带 **`Retry-After`** 响应头。必须优先遵循 `Retry-After`；若无该头则按 **`base * 2^attempt + jitter`（指数退避 + 随机抖动）** 重试，同时用 `asyncio.Semaphore(5)` 控制最大并发度。",
                    "**`ETag` / `If-None-Match` 条件缓存**：把上次拉取某页或某 Issue 评论时 GitHub 返回的 **`ETag`** 存进本地表；下次请求带上 `If-None-Match: <etag>`，若未变化 GitHub 秒回 **`304 Not Modified`** 且**不消耗主配额**！",
                    "**`since` 增量游标与断点续传**：拉取列表时传 **`since=<ISO8601>`**、**`sort=updated`**、**`direction=asc`**，按更新时间从旧到新翻页；**每页数据成功落库后**再把该页最大 `updated_at` 写入持久化 **`sync_cursor`** 表。万一中途崩溃，重启时从 `sync_cursor`（可**回退 1 分钟安全重叠窗口**防边界同秒丢失）继续向后拉，重叠记录由下游**幂等入库**自然吸收，绝不漏数。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：按降序翻页推进游标 & 重试时不加 Jitter",
                "body": "① **用默认降序（`direction=desc`）拉取并在拉第一页时就更新 `since` 游标**：如果你先拉最新一页并把 `cursor` 改成「今天」，结果拉到第 5 页程序崩了，下次重启从「今天」开始拉，中间第 6–50 页的历史数据就**永久漏同步**了！**必须按 `sort=updated&direction=asc` 升序推进，或整轮全量成功后再推进高水位游标**。② **死等整点不加随机抖动（Jitter）**：多个 Worker 同时在 `X-RateLimit-Reset` 那一秒醒来集体冲锋，会造成「惊群效应」瞬间再次触发二级限流。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `github_sync` 任务在拉取 `pydantic/pydantic` 5,800+ 条 Issue 时，用 `httpx.AsyncClient` 统一挂载限流拦截器：实时读取 `X-RateLimit-Remaining/Reset` 与 `Retry-After`，并发上限 `Semaphore(4)`；每次增量同步把 `sync_state(repo, last_since, etag)` 持久化到 PostgreSQL，定时轮询时大部分未变页面直接命中 `304 Not Modified`，实现零配额浪费和任意断网秒级续传。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "调用 GitHub API 时如何判断是否快触及限流？遇到 `403` 或 `429` 限流响应应该怎么处理？",
                "keyPoints": ["读取 X-RateLimit-Remaining 与 X-RateLimit-Reset", "优先尊重 Retry-After 响应头", "指数退避加随机抖动 Jitter", "限制并发避免二级限流"],
                "a": "每次响应都要检查 **`X-RateLimit-Remaining`** 和 **`X-RateLimit-Reset`**；低于安全阈值或遇到 `403`/`429` 时，优先按 **`Retry-After`** 指定秒数休眠；若是主配额耗尽，就睡到 `Reset` 时间戳并加上几秒**随机抖动（Jitter）**防惊群；若是高频触发的**二级限流**，则执行**指数退避 + Jitter**并调低并发信号量。",
            },
            {
                "tier": "二面深挖",
                "q": "`ETag` 和 `since` 都能做增量同步，它们各自解决什么问题？为什么工程里经常把两者结合使用？",
                "keyPoints": ["since 按更新时间过滤增量列表", "ETag + If-None-Match 命中 304 不扣配额", "ETag 适合单资源与热页零成本探测", "两者结合兼顾增量范围与配额节省"],
                "a": "**`since`** 是服务端时间窗口过滤，告诉 GitHub「只给我某个时间点之后更新过的 Issue 列表」，适合缩小增量拉取范围；**`ETag` + `If-None-Match`** 是 HTTP 条件请求校验，只要资源内容没变就直接返回 **`304 Not Modified`** 且**不扣减 GitHub 配额**，特别适合定时轮询高频检查列表首页或单条 Issue 评论是否变化。两者配合既少拉数据又不烧配额。",
            },
            {
                "tier": "三面工程",
                "q": "如果同步 5,800 条 Issue 拉到一半进程崩了，怎么设计断点续传才能保证「既不从头重拉，又不漏掉中间页数据」？",
                "keyPoints": ["按 updated 升序 direction=asc 翻页", "每页落库后推进持久化 sync_cursor", "防边界同秒丢失可回退 1 分钟安全重叠", "配合幂等入库处理重叠记录"],
                "a": "关键是**排序方向 + 持久化游标**：拉取时显式指定 `sort=updated&direction=asc` 从旧到新翻页，**每页成功落库后再把本页最后一条的 `updated_at` 持久化到 `sync_cursor`**。如果中途崩溃，重启时从 `sync_cursor`（可适当回退 1 分钟作为安全重叠窗口防止同一秒内多条更新漏掉）继续向后拉；重叠的少量记录交给下游幂等入库自然吸收，做到既不丢数据也不从头重跑。",
            },
        ],
        "interviewStandard": [
            "我在 GitHub 同步器里监控 `X-RateLimit-Remaining/Reset` 与 `Retry-After`，针对二级限流使用 `Semaphore` 限并发加指数退避与随机 Jitter，并利用 `ETag / If-None-Match` 命中 `304 Not Modified` 零配额轮询。",
            "断点续传采用 `since` 配合 `sort=updated&direction=asc` 升序翻页，每页落库后再推进数据库里的 `sync_cursor`（附带小幅安全回退窗口），彻底防止中断重跑或漏拉历史页。",
        ],
    },

    # ==================== W02 (13) ====================
    "2.1.1": {
        "readingMin": 7,
        "intuition": "Pydantic v2 的 `BaseModel` + `Field` 就是接口和内部数据流的「铁血安检门」：字段缺没缺、数字超没超界、字符串合不合规，全在 Rust 内核里自动拦下来并给出精确到字段名的报错。",
        "kidAnalogy": (
            "想象寄国际快递时填的那张「报关单」：重量那一栏写着必须大于 0 且不超过 20 公斤，邮编必须是 6 位数字，寄件人姓名必填。"
            "如果用普通 Python 字典（`dict`），就等于拿一张空白草稿纸随便乱涂，寄到海关才发现少写重量；"
            "而 `BaseModel` + `Field` 就是带自动验票机的标准电子报关单，填错一格当场亮红灯指出哪一栏不对，绝不放烂数据进仓库！"
        ),
        "tinyExample": (
            "• `class IssueSignalDTO(BaseModel):` 定义强类型契约，底层由 Rust **`pydantic-core`** 校验，比 v1 快 **5–50 倍**。\n"
            "• `Field(ge=0.0, le=1.0)` 锁死置信度区间；`Field(min_length=1, max_length=120)` 锁死字符串长度；`Field(pattern=r'^\\d+\\.\\d+')` 锁死版本号格式。\n"
            "• 避免共享可变默认值：写 `frames: list[str] = Field(default_factory=list)`，每次实例化生成全新列表。\n"
            "• `model_config = ConfigDict(extra='forbid')`：前端多传未定义字段直接返回 **422 ValidationError**，防止拼写静默丢弃。"
        ),
        "coreTakeaways": [
            "**`BaseModel` 强类型 DTO 契约**：替代裸 `dict`，通过类型注解自动完成运行时**类型校验与合理强制转换（Coercion）**。",
            "**`Field` 声明式约束**：用 `ge/le/gt/lt`、`min_length/max_length`、`pattern`、**`default_factory`** 锁死字段边界并自动生成 **`JSON Schema` 与 `OpenAPI`** 接口文档。",
            "**`ConfigDict` 行为控制**：通过 **`extra='forbid'`**（拒收未知字段）、`str_strip_whitespace=True`、`frozen=True` 精细控制模型严格度。",
            "**`Annotated` 复用约束**：把常用约束（如 `ConfidenceScore = Annotated[float, Field(ge=0.0, le=1.0)]`）抽成可复用类型别名。",
        ],
        "deepSections": [
            {
                "title": "为什么不能直接用 Python `dict` 或普通 `@dataclass` 传接口数据？",
                "body": "在 Web 后端和规则提取流水线里，如果直接用裸 `dict` 传来传去，很快会陷入「盲人摸象」：你不知道 `signal['pydantic_version']` 是 `\"2.9.2\"`、`2.9` 还是 `None`，更不知道前端传来的 `top_k: -5` 或 `top_k: 99999` 会不会直接把数据库扫崩。普通 `@dataclass` 虽然能列出字段名，但**运行时根本不做类型和范围校验**；只有 Pydantic `BaseModel` 能在数据进门的第一微秒把非法输入全拦在门外。",
            },
            {
                "title": "核心机制：`pydantic-core`、`Field` 约束、`Annotated` 与 `ConfigDict`",
                "body": "Pydantic v2 把核心校验引擎全部用 Rust 重写为 **`pydantic-core`**，配合声明式 `Field` 兼顾了高性能与自文档化：",
                "bullets": [
                    "**`Field` 声明式边界约束**：数值用 `gt/ge/lt/le`（如 `top_k: int = Field(default=5, ge=1, le=20)`），字符串用 `min_length/max_length` 和正则 **`pattern`**，列表用 `max_length` 防超大 Payload 攻击；`description` 与 `examples` 还会自动渲染进 FastAPI Swagger 文档。",
                    "**`default_factory` 隔离可变与动态默认值**：列表或字典字段必须写 `Field(default_factory=list)`，确保每次创建实例都会调用工厂函数生成全新对象而非共享引用；它也同样适合动态生成唯一默认值（如 `default_factory=uuid4` 或 `datetime.now`）。",
                    "**`Annotated` 复用约束别名**：比如把 `NonEmptyStr = Annotated[str, Field(min_length=1, max_length=500)]`、`SemVerStr = Annotated[str, Field(pattern=r'^\\d+\\.\\d+(\\.\\d+)?$')]` 抽成公共类型，在十几个 DTO 里直接复用，彻底告别复制粘贴 `Field(...)`。",
                    "**`ConfigDict` 全局开关**：v2 废弃了旧版 `class Config:`，统一改为 `model_config = ConfigDict(...)`。常用参数包括 **`extra='forbid'`**（默认是 `'ignore'`，开启后多传字段立刻报错防拼写坑）、**`strict=True`**（关闭隐式类型转换，如拒绝把 `'123'` 自动转成 `123`）以及 **`frozen=True`**（生成不可变 DTO）。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：默认 `extra='ignore'` 吃掉拼写错误 & 误以为默认是严格模式",
                "body": "① **忽略未知字段导致静默 Bug**：Pydantic 默认 `extra='ignore'`，假如调用方把 `top_k` 拼成 `topK`，Pydantic 会悄悄扔掉 `topK` 然后用默认值 `5`，排查半天抓狂！对核心配置和写接口建议显式设 **`ConfigDict(extra='forbid')`**。② **宽松转换（Lax Mode）陷阱**：默认模式下 Pydantic 会尝试把 `\"123\"` 转成 `int`、把 `\"true\"` 转成 `bool`，大多数 HTTP 表单很方便，但在要求零歧义的内部规则提取结果里，若不希望 `\"1\"` 混充布尔值，应局部开启 **`StrictBool` / `strict=True`**。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 用 `BaseModel` + `Field` 严格定义了 `TriageRequest`（`query: str = Field(min_length=5, max_length=8000)`、`top_k: int = Field(default=5, ge=1, le=10)`）以及规则提取结果 **`ExtractedSignals`**（`pydantic_version: str | None`、`python_version: str | None`、`exception_types: list[str] = Field(default_factory=list)`、`stack_frames: list[str] = Field(default_factory=list)`），保证无论上游文本多脏，下游检索和入库拿到的永远是结构合法的强类型对象。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Python 已经有标准库 `@dataclass` 了，为什么 FastAPI 和工程项目还要用 Pydantic `BaseModel` + `Field`？",
                "keyPoints": ["dataclass 运行时不校验类型与范围", "BaseModel 提供运行时校验与类型转换", "Field 声明数值长度与正则边界", "自动生成 JSON Schema 与 OpenAPI"],
                "a": "标准库 `@dataclass` 只负责少写 `__init__`，运行时既不拦错类型也不校验取值范围；Pydantic `BaseModel` 底层基于 Rust **`pydantic-core`**，在运行时自动做类型校验与合理转换，配合 **`Field`** 能直接声明 `ge/le`、`min_length`、`pattern` 等边界规则，还能零成本生成 JSON Schema 驱动 FastAPI 的 OpenAPI 接口文档。",
            },
            {
                "tier": "二面深挖",
                "q": "Pydantic v2 的 `ConfigDict(extra='forbid')` 和 `strict=True` 分别解决什么线上问题？`default_factory` 为什么不能省略？",
                "keyPoints": ["extra='forbid' 拦住多余拼写错误字段", "strict=True 关闭宽松隐式类型转换", "default_factory 防止可变对象跨实例共享", "Pydantic v2 使用 ConfigDict 替代旧 Config"],
                "a": "默认 `extra='ignore'` 会静默丢弃调用方拼错的字段名（如 `topK`），设 **`extra='forbid'`** 能第一时间报错暴露契约不一致；默认宽松模式会把 `'123'` 自动转 `int`，开启 **`strict=True`** 可在敏感字段拒绝隐式转换。至于列表/字典默认值必须用 **`default_factory=list`**，虽然 Pydantic 对普通可变默认值会做浅拷贝保护，但使用 `default_factory` 更显式且支持动态生成默认值（如 `uuid4`、`datetime.now`）。",
            },
            {
                "tier": "三面工程",
                "q": "如果项目里有 20 个接口都要校验「版本号字符串」和「0–1 置信度」，怎么避免到处复制粘贴 `Field(...)`？",
                "keyPoints": ["使用 Annotated 抽取可复用类型别名", "集中管理业务域约束契约", "统一修改一处全局生效", "配合 pydantic-core 保持零额外性能损耗"],
                "a": "在 `schemas/types.py` 里用 **`Annotated`** 抽取领域类型别名，例如 `Confidence = Annotated[float, Field(ge=0.0, le=1.0)]`、`SemVerStr = Annotated[str, Field(pattern=r'^\\d+\\.\\d+(\\.\\d+)?$')]`，然后在所有 DTO 中直接引用该类型别名。这样既有统一语义、改一处全项目生效，编译到 `pydantic-core` 校验计划后也没有任何额外运行时开销。",
            },
        ],
        "interviewStandard": [
            "我用 Pydantic v2 的 `BaseModel`、`Field` 和 `Annotated` 定义接口 DTO 与规则提取结构，利用 Rust `pydantic-core` 在入口统一拦截越界值、空字符串和非法格式。",
            "对关键写请求显式开启 `ConfigDict(extra='forbid')` 防止前端拼写字段被静默吞掉，可变字段一律用 `default_factory` 初始化。",
        ],
    },

    "2.1.2": {
        "readingMin": 7,
        "intuition": "`Field` 只能管「单个字段合不合规」，而 `@field_validator` 和 `@model_validator` 是可编程的「定制质检员」，专门负责清洗脏格式（如把 `v2.9.1` 规整成 `2.9.1`）以及检查「多个字段组合起来合不合理」。",
        "kidAnalogy": (
            "游乐园买票时，普通规则（`Field`）只检查「身高是正数、日期是合法日期」；"
            "但遇到复杂规定就得靠人工质检员：① 单项质检员（`@field_validator`）看到你填了「1米3」，先帮你统一换算成「130厘米」再放行；"
            "② 全局质检员（`@model_validator`）则同时看两栏——「入园时间必须早于离园时间」「选了 VIP 通道就必须填会员号」，单看哪一栏都没错，合在一起不对照样拦下！"
        ),
        "tinyExample": (
            "• `@field_validator('pydantic_version', mode='before')`：进校验前先 `.strip().lstrip('vV')`，把 `' v2.9.2 '` 洗成 `'2.9.2'`。\n"
            "• `@field_validator('exception_types', mode='after')`：类型已是 `list[str]`，直接去重并过滤空串。\n"
            "• `@model_validator(mode='after')`：检查 `if self.mode == 'agent' and not self.api_key: raise ValueError(...)`。\n"
            "• 执行顺序：**`model(before)` → `field(before)` → 内置类型解析与 `Field` 约束 → `field(after)` → `model(after)`**。"
        ),
        "coreTakeaways": [
            "**`@field_validator` 管单字段**：必须配合 **`@classmethod`**，通过 **`mode='before'`** 做原始脏输入清洗、**`mode='after'`** 在类型就绪后做业务规则校验。",
            "**`@model_validator` 管跨字段联合校验**：**`mode='after'`** 拿到的 `self` 所有字段已完成类型校验，最适合写「字段 A 与字段 B 联动」规则。",
            "**异常规范**：校验器内统一抛出 **`ValueError`**（或 `AssertionError`），Pydantic 会自动收集并格式化为标准 **`ValidationError`**（FastAPI 返回 422）。",
            "**严格执行流水线**：`before` 在类型转换前执行（拿到原始 `Any`），`after` 在类型转换后执行（拿到强类型值），绝不混用。",
        ],
        "deepSections": [
            {
                "title": "有了 `Field` 约束，为什么还需要自定义校验器？",
                "body": "`Field(ge=1, pattern=...)` 只能解决静态单字段范围问题，但真实业务里到处是两类它搞不定的场景：① **脏数据规整**——用户输入 GitHub 仓库地址时可能带前后空格、末尾斜杠甚至整条 `https://github.com/` 前缀，或者异常列表里有大小写重复；② **跨字段联动规则**——比如 `start_date <= end_date`、或者当 `mode == 'hybrid_rules'` 时忽略模型参数而 `mode == 'agent'` 时必须配置预算上限。这些必须交给 `@field_validator` 和 `@model_validator`。",
            },
            {
                "title": "核心机制：`mode='before'` vs `mode='after'` 与跨字段校验流水线",
                "body": "Pydantic v2 把旧版混乱的 `@validator(pre=True)` 彻底重构为清晰直观的 `mode` 参数，完整执行链非常清晰：",
                "bullets": [
                    "**`@field_validator(..., mode='before')`**：在 Pydantic 做类型解析**之前**运行（必须加 `@classmethod`），拿到的是原始输入 `Any`。适合做格式预清洗，例如把逗号分隔的字符串 `'ValueError,KeyError'` 拆成 `list[str]`，或剥离版本号前缀 `'v'`。",
                    "**`@field_validator(..., mode='after')`**（默认模式）：在内置类型校验和 `Field` 约束**通过之后**运行，此时入参已经是确定的目标类型（如 `str` 或 `list[str]`），无需反复 `isinstance` 判空，直接写业务校验与归一化，且**必须 `return v`**。",
                    "**`@model_validator(mode='after')`**：作为普通实例方法（接收 `self`）在所有字段都合法之后运行，是写**跨字段联合校验**（如 `min_score <= max_score`、条件必填字段）的黄金位置，校验完必须 **`return self`**（相比在 `@field_validator` 里通过 **`info.data`** 偷读其他字段，它不耦合字段声明顺序，也不会踩前序字段校验失败导致 `info.data` 缺键的坑）。",
                    "**`@model_validator(mode='before')`**：接收整包原始字典 `data: Any`（配合 `@classmethod`），常用于兼容历史老字段名迁移（如把旧键 `issue_text` 映射到新键 `query`）。",
                    "**抛 `ValueError` 自动聚合**：校验不通过时只管 `raise ValueError('具体原因')`，Pydantic 会把多个字段的错误聚合进同一个 **`ValidationError`** 列表，一次性告诉前端所有问题。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：忘了 `return v / return self` & 在校验器里发网络/数据库 I/O",
                "body": "① **校验器结尾忘了写 `return v` 或 `return self`**：在 `@field_validator` 里修改完值没 `return`，Python 默认返回 `None`——字段瞬间被悄悄覆盖成 `None` 或报错；`@model_validator(mode='after')` 忘了 `return self` 更会直接触发 `TypeError`！② **把查数据库或调外部 HTTP 塞进 Pydantic 校验器**：Pydantic 校验器是**纯同步、CPU 级数据契约检查，不支持 `async/await` 异步 I/O**，一旦在里面做同步 DB/HTTP 调用会直接卡死 FastAPI 异步事件循环；查重、鉴权等 I/O 校验必须放在 `service` 层或异步 `Depends` 中！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的规则提取与请求模型大量使用这两类校验器：① 用 `@field_validator('pydantic_version', mode='before')` 清洗 `'pydantic==2.9.2'` / `'v2.9.2'` 为统一标准串 `'2.9.2'`；② 用 `@field_validator('exception_types', mode='after')` 按首次出现顺序去重并截断最多 10 个；③ 用 `@model_validator(mode='after')` 校验分诊请求中 `top_k <= candidate_pool_size` 且 `title` 与 `body` 不能同时为空。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`@field_validator` 的 `mode='before'` 和 `mode='after'` 有什么区别？分别适合做什么？",
                "keyPoints": ["before 在类型转换前执行拿到原始 Any", "after 在类型转换与 Field 约束后执行", "before 适合脏格式预清洗与拆串", "after 适合强类型业务校验且需 return v"],
                "a": "**`mode='before'`** 在 Pydantic 做类型解析之前触发，入参是未经转换的原始 `Any`，适合把逗号字符串拆成列表、去空白或剥离前缀等预清洗；**`mode='after'`**（默认）在类型转换和 `Field` 边界校验全部通过后触发，此时已保证拿到目标类型，代码更安全简洁，适合做去重、白名单校验等业务规则，且结尾必须 **`return v`**。",
            },
            {
                "tier": "二面深挖",
                "q": "要校验「`start_time` 必须早于 `end_time`」或「`title` 和 `body` 不能同时为空」，为什么推荐 `@model_validator(mode='after')` 而不是在 `@field_validator` 里偷读其他字段？",
                "keyPoints": ["model_validator(mode='after') 拿到完整已校验 self", "不依赖字段声明顺序", "避免单字段校验阶段另一字段尚未校验或失败", "必须 return self 并抛 ValueError"],
                "a": "如果硬在 `@field_validator` 里通过 `info.data` 读别的字段，会强耦合字段在类里的上下声明顺序——一旦前一个字段校验失败，`info.data` 里根本没有这个键！改用 **`@model_validator(mode='after')`** 时，能确保所有单字段都已经通过类型校验并挂在 `self` 上，直接写 `if self.start_time >= self.end_time: raise ValueError(...)` 并 `return self`，语义最清晰、零顺序陷阱。",
            },
            {
                "tier": "三面工程",
                "q": "能不能在 Pydantic 的 `@field_validator` 里查询 PostgreSQL 检查用户名或 Issue ID 是否存在？为什么？",
                "keyPoints": ["Pydantic 校验器是同步纯计算", "不支持 async/await 异步 I/O", "同步查库会阻塞 FastAPI 事件循环", "I/O 类业务校验应下沉至 service 或异步 Depends"],
                "a": "绝对不能！Pydantic 校验器是**同步执行的纯内存契约层**，不支持 `async/await`。如果在里面做同步数据库查询或 HTTP 调用，会直接阻塞 FastAPI 的单线程异步事件循环，拖垮整台服务的并发吞吐；而且还会让 DTO 强耦合数据库连接、没法单测。正确分工是：Pydantic 只做无状态格式与跨字段一致性校验，**涉及 DB/Redis/外部 API 的存在性校验一律放到异步 `Depends` 或 `service` 层**。",
            },
        ],
        "interviewStandard": [
            "我按职责严格拆分校验层：`Field` 管静态边界，`@field_validator(mode='before'/'after')` 管单字段预清洗与归一化，`@model_validator(mode='after')` 管跨字段联合约束，失败统一抛 `ValueError` 由 Pydantic 聚合为 422 错误。",
            "同时坚持 Pydantic 校验器只做无状态同步纯计算，绝不塞入数据库或网络 I/O，防止阻塞异步事件循环。",
        ],
    },

    "2.1.3": {
        "readingMin": 7,
        "intuition": "Pydantic v2 的 `model_validate`、`model_validate_json` 和 `model_dump` 是数据进出系统的三座高速立交桥：让 JSON、Python 字典和 SQLAlchemy ORM 对象在 Rust 引擎里丝滑互转，还不漏掉字段裁剪与 PATCH 部分更新。",
        "kidAnalogy": (
            "把你的后端程序想象成一家乐高工厂：工厂内部拼装用的是标准化的「积木模块」（Pydantic 对象），"
            "但外面发快递必须打包成扁平纸箱（JSON 文本），而仓库架子上摆的是另一种收纳盒（数据库 ORM 对象）。"
            "`model_validate_json` 就像一台「直接拆快递箱并组装成积木」的全自动机器（省掉先倒在桌子上再捡一遍的废功夫），"
            "`model_dump(exclude_unset=True)` 则是「只打包客人真正改动过的那几块零件」，不把没改的零件瞎覆盖！"
        ),
        "tinyExample": (
            "• 读原始 JSON 字节流：`IssueDTO.model_validate_json(raw_bytes)` → Rust 一步完成解析+校验，省去 `json.loads()` 中间字典，提速 **2–3 倍**。\n"
            "• ORM 转 DTO：配 `ConfigDict(from_attributes=True)` 后执行 `IssueDTO.model_validate(orm_row)`，直接读对象属性。\n"
            "• PATCH 部分更新：`patch_dto.model_dump(exclude_unset=True)` → 只导出用户实际传了的字段，未传字段不会用默认值覆盖数据库！\n"
            "• 写进 JSONB 或日志：`dto.model_dump(mode='json')` → 自动把 `datetime`/`UUID`/`Enum` 转成纯 JSON 合法类型。"
        ),
        "coreTakeaways": [
            "**`model_validate_json` 零中间字典解析**：直接把 JSON 字符串/字节流喂给 Rust **`pydantic-core`**，比先 `json.loads` 再 `model_validate` 快 2–3 倍且更省内存。",
            "**`from_attributes=True` 对接 ORM**：配合 `model_validate(orm_obj)` 替代旧版 `from_orm()`，按属性读取 SQLAlchemy 模型转成安全响应 DTO。",
            "**`exclude_unset=True` vs `exclude_none=True`**：写 PATCH 部分更新接口必须用 **`exclude_unset=True`**，才能精准**区分未传字段与显式传 `null` 清空**。",
            "**`model_dump(mode='json')` 与 `model_dump_json()`**：处理 `datetime`、`UUID`、`Decimal`、`HttpUrl` 等非原生 JSON 类型，杜绝 `TypeError: Object of type datetime is not JSON serializable`。",
        ],
        "deepSections": [
            {
                "title": "为什么不能无脑 `json.loads()` 再 `**data`，也不能直接 `json.dumps(model.model_dump())`？",
                "body": "写后端最常见的两个性能与报错坑就藏在序列化边界：① 从 Redis 缓存或 Webhook 拿到一段 50KB 的 JSON 字符串，先用 Python `json.loads()` 构造出一大堆临时 `dict`/`list` 对象，再丢给 `Model(**d)` 校验，相当于在 Python 堆内存里多折腾了一整轮；② 把 `model.model_dump()` 塞进 `json.dumps()` 或 PostgreSQL `JSONB` 参数时，里面只要有一个 `datetime` 或 `UUID`，立刻炸 **`Object of type UUID is not JSON serializable`**！",
            },
            {
                "title": "核心机制：反序列化与序列化全家桶精准选型",
                "body": "Pydantic v2 废弃了 v1 的 `parse_obj` / `parse_raw` / `dict()` / `json()`，统一收拢为语义极度清晰的 4 个核心方法：",
                "bullets": [
                    "**`model_validate(obj)`（Python 对象/ORM → 模型）**：接受字典；只要在 `ConfigDict(from_attributes=True)` 打开属性读取模式，就能直接接收 **SQLAlchemy ORM 实例**，把数据库行安全映射为 API 响应 DTO（绝不把密码哈希等敏感列漏出去）。",
                    "**`model_validate_json(json_str_or_bytes)`（JSON 字节流 → 模型）**：完全跳过 Python 的 `json.loads()`，由 Rust **`pydantic-core` 一步完成反序列化 + 校验**，既防大包内存抖动又提速 2–3 倍，且严格按 JSON 语义校验。",
                    "**`model_dump(...)`（模型 → Python 字典）**：支持四大高频开关——**`mode='json'`**（把 `datetime`/`UUID`/`Enum` 转为 JSON 友好原语，直接可存 JSONB）、**`exclude_unset=True`**（只输出调用方显式传入的字段）、**`exclude_none=True`**（过滤值为 `None` 的字段）、**`by_alias=True`**（按前端驼峰别名输出）。",
                    "**`model_dump_json(...)`（模型 → JSON 字符串）**：同样在 Rust 内核一步直出 JSON 字符串，最适合直接写入 **Redis 缓存**、日志或消息队列，比 `json.dumps(m.model_dump())` 快得多。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：PATCH 接口错用 `exclude_none` & ORM 懒加载触发异步报错",
                "body": "① **PATCH 部分更新用了 `exclude_none=True` 而不是 `exclude_unset=True`**：假设用户想把 `assignee` 清空，显式传了 `{\"assignee\": null}`；如果用了 `exclude_none=True`，这个字段会被滤掉导致永远清不掉！只有 **`exclude_unset=True`** 能精准区分「没传（不动库）」和「显式传了 `null`（置空）」。② **异步 SQLAlchemy 对象触发 `MissingGreenlet`**：`model_validate(orm_obj)` 开启 `from_attributes=True` 时，如果 DTO 里声明了关联子表字段（如 `signals`）而 SQL 查询没用 `selectinload` 预加载，访问属性瞬间会触发懒加载直接炸 `MissingGreenlet`！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 在三条热路径上把这几个方法用到了极致：① 从 Redis 读分诊缓存直接用 `TriageResult.model_validate_json(cached_bytes)`，写缓存直接用 `result.model_dump_json()`；② 规则提取结果落入 PostgreSQL `JSONB` 列前用 `signals.model_dump(mode='json')` 确保无 `datetime`/`Enum` 序列化异常；③ API 响应层用 `ConfigDict(from_attributes=True)` + `IssueDetailOut.model_validate(orm_issue)` 严格隔离数据库实体与对外契约。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "从 Redis 或 Webhook 拿到原始 JSON 字符串后，为什么推荐 `Model.model_validate_json(raw)` 而不是先 `json.loads(raw)` 再 `Model.model_validate(...)`？",
                "keyPoints": ["跳过 json.loads 避免生成临时 Python 字典", "Rust pydantic-core 一步完成解析与校验", "内存峰值更低且速度快 2-3 倍", "严格遵守 JSON 类型语义"],
                "a": "因为 `model_validate_json` 会直接把 JSON 字符串/字节流送进底层 Rust **`pydantic-core`**，一步完成解析和校验，完全跳过 Python `json.loads()` 构造中间字典的开销。在高并发或大文本场景下，不仅速度通常快 **2–3 倍**、减少 GC 内存抖动，而且能严格按 JSON 语义做校验。",
            },
            {
                "tier": "二面深挖",
                "q": "实现 `PATCH /issues/{id}` 部分更新接口时，`model_dump(exclude_unset=True)` 和 `model_dump(exclude_none=True)` 的本质区别是什么？选错会有什么 Bug？",
                "keyPoints": ["exclude_unset 只保留客户端实际传入的字段", "exclude_none 过滤所有值为 None 的字段", "区分未传字段与显式传 null 清空", "PATCH 更新必须使用 exclude_unset"],
                "a": "**`exclude_unset=True`** 只导出请求里真正出现过的字段，哪怕值是 `None` 也会保留；**`exclude_none=True`** 则是把所有值为 `None` 的字段统统踢掉。写 PATCH 部分更新时如果错用 `exclude_none`，当客户端显式传 `{\"assignee\": null}` 想把字段置空时会被滤掉导致无法清空；反过来如果不加 `exclude_unset`，没传的字段会带着默认值把数据库原值覆盖掉。所以 PATCH 更新必须用 **`exclude_unset=True`**。",
            },
            {
                "tier": "三面工程",
                "q": "把 Pydantic 模型转成字典存入 PostgreSQL `JSONB` 或写进 Redis 时，怎么避免 `UUID`/`datetime` 序列化报错？把 ORM 转 DTO 又要注意什么坑？",
                "keyPoints": ["model_dump(mode='json') 转为纯 JSON 原语", "写 Redis 直接用 model_dump_json() Rust 直出", "ORM 转 DTO 需开 from_attributes=True", "异步 ORM 需预加载关联关系防 MissingGreenlet"],
                "a": "写 `JSONB` 字典参数时调用 **`model_dump(mode='json')`**，会自动把 `UUID`、`datetime`、`Enum` 转为 JSON 合法的字符串/数字；写 Redis 字符串则直接用 **`model_dump_json()`** 一步出串最快。将 SQLAlchemy ORM 对象转 DTO 时需在 `ConfigDict` 开启 **`from_attributes=True`** 再调 `model_validate(orm_obj)`，并且在异步 SQLAlchemy 下务必先用 `selectinload` 预加载 DTO 需要的关联属性，否则访问未加载关系会直接抛 `MissingGreenlet`。",
            },
        ],
        "interviewStandard": [
            "我在反序列化 JSON 时优先使用 `model_validate_json` 直走 Rust 内核跳过中间字典，写缓存用 `model_dump_json`，写 `JSONB` 用 `model_dump(mode='json')` 规避 `datetime`/`UUID` 序列化异常。",
            "对接 SQLAlchemy ORM 开启 `from_attributes=True` 隔离内外部模型，而在 PATCH 部分更新场景坚持用 `exclude_unset=True` 精准区分「未传字段」与「显式传 `null` 置空」。",
        ],
    },

    "2.2.1": {
        "readingMin": 8,
        "intuition": "表结构设计就是给业务盖承重墙：用清晰的 `issues / issue_signals / triage_jobs` 三张主表分离「原始事实、结构化特征、异步任务状态」，用主键、外键、唯一约束守住数据底线，只在半结构化扩展字段上克制使用 `JSONB`。",
        "kidAnalogy": (
            "开一家汽车修理厂，不能把所有信息全抄在一张超长的纸上！你要分三本账本："
            "①「车辆档案本」（`issues`）：每辆车有一个厂内编号，但车牌号绝对不能重复（唯一约束）；"
            "②「故障体检单」（`issue_signals`）：贴在对应车辆档案上（外键），记录报错型号和零件版本；"
            "③「维修工单本」（`triage_jobs`）：记录谁几点报修、正在修还是修好了、花了多少钱。"
            "至于车主随手贴的零散便利贴，统一收进档案袋的「活页夹」（`JSONB`），既整洁又能随时翻查！"
        ),
        "tinyExample": (
            "• `issues`：代理主键 `id BIGSERIAL PRIMARY KEY` + 业务自然唯一键 **`UNIQUE(repo, github_number)`** + `labels JSONB`。\n"
            "• `issue_signals`：`issue_id BIGINT REFERENCES issues(id) ON DELETE CASCADE`（1:1 外键 + 唯一约束），存 `pydantic_version`、`exception_types JSONB`。\n"
            "• `triage_jobs`：`id UUID PRIMARY KEY`、`status VARCHAR(32)`、`mode`、`result_json JSONB`、`latency_ms`、`created_at`。\n"
            "• 存储选型对比：`JSON` 原样存文本每次查询重解析；**`JSONB`** 存二进制分解格式，支持 **`@>` 包含查询与 GIN 索引**！"
        ),
        "coreTakeaways": [
            "**三表职责解耦**：`issues` 存原始事实、`issue_signals` 存规则提取结构化信号、`triage_jobs` 存异步分诊任务与评测审计日志。",
            "**代理主键 + 业务自然唯一键**：内部用 **`BIGSERIAL`/`UUID` 代理主键**关联，对外同步源用 **`UNIQUE(repo, github_number)`** 守住零重复底线。",
            "**外键与级联策略**：`issue_signals.issue_id` 建 **`FOREIGN KEY ... ON DELETE CASCADE`** 保证引用完整性；高并发大表可权衡逻辑外键。",
            "**`JSONB` vs `JSON` 与克制原则**：`JSONB` 二进制存储、去重键并支持 **GIN 索引与 `@>`/`->>` 查询**；但高频 `WHERE/JOIN/ORDER BY` 字段必须提成独立结构化列！",
        ],
        "deepSections": [
            {
                "title": "为什么不把所有字段全塞进一张大宽表，也不全丢进一个 `JSONB`？",
                "body": "新手建表常走两个极端：极端一是把 Issue 正文、规则提取特征、向量、每次分诊的 Prompt 与耗时全塞进一张表——结果每次用户分诊都去改写原始 Issue 表，锁竞争爆炸，且无法记录同一条 Issue 被分诊多次的历史；极端二是建个 `(id, payload JSONB)` 万能表偷懒——结果连查「最近 7 天失败的分诊任务」都得解析 JSON、类型完全失控。正确做法是**按生命周期与读写频率拆表**。",
            },
            {
                "title": "核心机制：三表模型、三大约束与 `JSONB` 底层原理",
                "body": "围绕 IssueLens 真实业务，数据库 Schema 的四个设计支柱如下：",
                "bullets": [
                    "**三张核心表分工**：① **`issues`** 存从 GitHub 同步来的原始事实（`repo`, `github_number`, `title`, `body`, `state`, `labels`, `github_updated_at`）；② **`issue_signals`** 存确定性规则提取出的特征（`issue_id`, `pydantic_version`, `python_version`, `exception_types`, `stack_frames`），**规则重算不污染原始事实表**；③ **`triage_jobs`** 存每次分诊任务状态机（`status`, `mode`, `top_candidates JSONB`, `agent_output JSONB`, `cost_usd`, `latency_ms`），天然支撑异步追踪与评测回放。",
                    "**代理主键 vs 自然唯一键**：不要拿 `(repo, github_number)` 复合自然键当外键到处传播（太宽、占索引空间），而是用自增 **`BIGSERIAL`（或有序 UUIDv7）作为代理主键 `id`**，同时在 `(repo, github_number)` 上建 **`UNIQUE` 唯一约束**——既保证外部数据绝不插重，又为后续幂等同步提供冲突锚点。",
                    "**外键约束（`FOREIGN KEY`）与 `ON DELETE CASCADE`**：`issue_signals.issue_id` 引用 `issues(id)` 并设 `ON DELETE CASCADE`，从数据库引擎层杜绝「孤儿信号行」；注意外键列不会自动建索引，**外键列上必须显式补索引**（1:1 时直接加 `UNIQUE` 索引）。",
                    "**`JSONB` vs `JSON` 底层区别**：PostgreSQL 的 `JSON` 是纯文本原样存储（保留空格和重复键），每次查字段都要重新词法解析；**`JSONB`** 写入时解析成二进制树状结构（略慢一点写入，不保留键顺序），但读取极快、支持 **`->`（返回 JSONB）/`->>`（返回文本）/`@>`（包含判断）**，且能建 **GIN 索引**加速键值查询。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：把高频过滤列藏进 `JSONB` & 外键列忘了建索引",
                "body": "① **滥用 `JSONB` 导致统计与排序变慢**：把 `status`、`created_at`、`pydantic_version` 这些几乎每次查询都要 `WHERE`、`GROUP BY` 或 `ORDER BY` 的字段藏进 `JSONB`，会导致规划器**缺乏精准列级直方图统计信息**、类型无强约束、排序性能大跌。原则：**稳定高频查询字段用强类型普通列，动态半结构化扩展信息（如 `labels`、`stack_frames`、`top_candidates`）才用 `JSONB`**。② **只建了外键没建索引**：PostgreSQL 建 `FOREIGN KEY` 时**不会自动给子表外键列建索引**，删父表一行可能触发子表全表扫描锁表！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 将 5,800+ 条 `pydantic/pydantic` Issue 存入 `issues` 表（`UNIQUE(repo, github_number)` 护航），规则提取器把版本号、异常类名、堆栈帧写入 1:1 关联的 `issue_signals` 表（高频版本与主异常提为普通列，完整异常列表与堆栈帧存 `JSONB`），每次用户发起分诊写入 `triage_jobs`（`UUID` 主键防前端遍历 ID，完整引用证据与候选分存 `result_json JSONB`），读、写、重算三条链路完全解耦。",
            },
        ],
        "codeDiff": {
            "title": "大宽表 + 滥用 JSONB 存高频列 vs 三表解耦 + 强类型高频列 + 外键显式索引",
            "lang": "sql",
            "badTitle": "万能大宽表：高频过滤列藏进 JSONB，缺唯一约束与外键索引",
            "badCode": "-- 反例：把 Issue、特征、分诊日志全揉进一张表 + 万能 JSONB\nCREATE TABLE issues_all (\n    id SERIAL PRIMARY KEY,\n    payload JSONB NOT NULL,      -- repo/status/pydantic_version 全塞里面！\n    triage_result JSONB          -- 同一 Issue 多次分诊直接覆盖丢失历史\n);\n-- 查询被迫解析 JSON 且无列级直方图：WHERE payload->>'status' = 'open'",
            "badWhy": "缺少 UNIQUE(repo, github_number) 易插重；高频过滤排序列藏在 JSONB 里缺统计信息且类型失控；每次分诊改写原始 Issue 表导致锁竞争且无法保留历史记录。",
            "goodTitle": "三表职责解耦 + 高频列强类型 + JSONB 扩展 + 外键显式建索引",
            "goodCode": "CREATE TABLE issues (\n    id BIGSERIAL PRIMARY KEY,\n    repo TEXT NOT NULL, github_number INT NOT NULL, state VARCHAR(16) NOT NULL,\n    labels JSONB NOT NULL DEFAULT '[]'::jsonb,\n    CONSTRAINT uq_issues_repo_num UNIQUE (repo, github_number)\n);\nCREATE TABLE issue_signals (\n    id BIGSERIAL PRIMARY KEY,\n    issue_id BIGINT NOT NULL UNIQUE REFERENCES issues(id) ON DELETE CASCADE,\n    pydantic_version VARCHAR(32), exception_types JSONB NOT NULL DEFAULT '[]'::jsonb\n);\nCREATE TABLE triage_jobs (\n    id UUID PRIMARY KEY, issue_id BIGINT REFERENCES issues(id),\n    status VARCHAR(32) NOT NULL, result_json JSONB, created_at TIMESTAMPTZ DEFAULT NOW()\n);\nCREATE INDEX idx_triage_jobs_issue_id ON triage_jobs (issue_id);  -- PG 外键不自动建索引！",
            "goodWhy": "按生命周期与读写频次解耦三张表；高频过滤列强类型化利于 B+Tree 与统计信息，扩展属性用 JSONB 保持灵活；显式为外键列补索引防止 JOIN 慢和级联删全表扫。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "PostgreSQL 里 `JSON` 和 `JSONB` 有什么本质区别？什么字段适合放 `JSONB`，什么字段必须拆成普通列？",
                "keyPoints": ["JSON 原样存文本读取需重解析", "JSONB 存二进制结构支持 GIN 索引与 @> 查询", "高频 WHERE/JOIN/ORDER BY 字段必须用普通列", "动态半结构化扩展属性适合 JSONB"],
                "a": "`JSON` 原样保存文本，写快但每次查询都得重新解析，不能建索引；**`JSONB`** 写入时解析成二进制格式，去掉多余空格和重复键，读取极快且支持 **`@>` 包含查询与 GIN 索引**。设计原则是：频繁参与 `WHERE`、`JOIN`、`GROUP BY`、`ORDER BY` 且结构稳定的字段（如 `status`、`created_at`、`pydantic_version`）必须建**强类型普通列**；而结构多变、整体读写的扩展数据（如 GitHub `labels`、堆栈帧列表、分诊候选快照）放 `JSONB` 最合适。",
            },
            {
                "tier": "二面深挖",
                "q": "在 `issues` 表上为什么既要 `id BIGSERIAL` 做主键，又要额外给 `(repo, github_number)` 加 `UNIQUE` 唯一约束？外键列为什么要注意建索引？",
                "keyPoints": ["代理主键窄且稳定适合做外键引用", "业务自然唯一键防外部重复同步", "PostgreSQL 建外键不会自动给子表建索引", "缺外键索引会导致 JOIN 慢及父表删除扫全表"],
                "a": "用 **`BIGSERIAL` 代理主键**字段窄、顺序递增，作为子表外键引用时索引体积小、不随业务字段变化；同时对 **`(repo, github_number)` 加 `UNIQUE` 唯一约束**，是从数据库层兜底保证同一个仓库的同一个 Issue 绝不会插出两份脏数据。另外 PostgreSQL 创建外键约束时**不会自动给子表外键列建索引**，漏建会导致关联查询慢、以及父表 `DELETE` 级联检查时触发子表全表扫描。",
            },
            {
                "tier": "三面工程",
                "q": "为什么 IssueLens 要拆成 `issues`、`issue_signals`、`triage_jobs` 三张表，而不是把它们合并在一张表里？互联网高并发场景什么时候会放弃物理外键改用逻辑外键？",
                "keyPoints": ["按生命周期与读写频率解耦", "规则重算不污染原始事实表", "triage_jobs 支持同一 Issue 多次分诊历史审计", "超高并发分库分表时改用逻辑外键降锁开销"],
                "a": "三表拆分遵循**按生命周期与读写频次解耦**：`issues` 是同步来的低频变动原始事实；`issue_signals` 是派生特征，规则正则升级时可整表重刷不碰原表；`triage_jobs` 是高频写入的异步任务流水，支持同问题多次分诊与评测回溯。至于物理外键，中小规模单体库（如 IssueLens）强烈建议开启以零成本兜底数据一致性；只有当未来进入超高并发写入、多库分片（跨库无法建外键）或在线 DDL 变更受外键锁制约时，才在应用层用事务/补偿机制替代物理外键。",
            },
        ],
        "interviewStandard": [
            "我将核心存储拆成 `issues`（原始事实）、`issue_signals`（派生特征）和 `triage_jobs`（异步任务流水）三张表，采用 `BIGSERIAL`/`UUID` 代理主键搭配 `UNIQUE(repo, github_number)` 业务唯一键兜底零重复。",
            "字段设计上遵循「高频过滤排序列强类型化、半结构化扩展信息用 `JSONB`」的原则，并注意为子表外键列显式建索引以防级联删除触发全表扫描。",
        ],
    },

    "2.2.2": {
        "readingMin": 8,
        "intuition": "SQLAlchemy 2.0 异步会话靠「全局一个 `AsyncEngine` 连接池 + 每个 HTTP 请求通过 FastAPI `Depends` 领一个独立 `AsyncSession`」，既让高并发查询不卡事件循环，又保证请求结束时连接必归还、异常必回滚。",
        "kidAnalogy": (
            "把数据库想象成一家只有 10 张餐桌的网红面馆（连接池），服务员（FastAPI）同时接待 100 位客人。"
            "`create_async_engine` 就是门口统一调度这 10 张桌子的领位台，整个店只需建一个；"
            "`Depends(get_db)` 则是「每人领一张专属号牌」：客人点完吃完立刻交回桌位，哪怕中途打翻汤碗也会立刻清理干净（回滚），"
            "绝不会让两个陌生人共用同一双筷子（共享 Session）或者吃完不还桌子把全店堵死！"
        ),
        "tinyExample": (
            "• 全局单例引擎：`engine = create_async_engine(url, pool_size=10, max_overflow=20, pool_pre_ping=True)`（驱动用 `postgresql+asyncpg://`）。\n"
            "• 会话工厂：`AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)`，提交后属性不失效。\n"
            "• 请求级依赖注入：`async def get_db(): async with AsyncSessionLocal() as s: yield s`（FastAPI 自动在响应后关闭归还连接池）。\n"
            "• 异步避雷：禁止隐式懒加载，查关联子表必写 `select(Issue).options(selectinload(Issue.signal))`。"
        ),
        "coreTakeaways": [
            "**全局单例 `AsyncEngine`（`create_async_engine`）+ 连接池调优**：复用底层 **`asyncpg`** 异步连接池，核心参数 **`pool_size`**、**`max_overflow`**、**`pool_pre_ping=True`**（防死连接报错）。",
            "**`async_sessionmaker(..., expire_on_commit=False)`**：异步模式下必须关闭提交后过期，防止 `commit()` 后再访问对象属性触发隐式 I/O 爆 **`MissingGreenlet`**。",
            "**FastAPI `Depends(get_db)` 请求级生命周期**：通过 `async with` + `yield` 保证**一请求一 `AsyncSession`**，正常退出归还连接、异常自动 `rollback()`，严禁跨并发请求共享同一个 Session。",
            "**显式预加载替代懒加载**：异步 SQLAlchemy 禁止属性访问时隐式发 SQL，关联查询必须用 **`selectinload`** 或 **`joinedload`**。",
        ],
        "deepSections": [
            {
                "title": "为什么 FastAPI 异步路由里绝对不能用同步 SQLAlchemy + `psycopg2`？",
                "body": "FastAPI 的 `async def` 路由跑在单线程 `asyncio` 事件循环上。如果你在里面直接调同步 `psycopg2` 查数据库，一条耗时 50ms 的 SQL 会把整个事件循环彻底冻住 50ms，期间其余几百个并发请求全都排队干等！换成 SQLAlchemy 2.0 异步模式配合原生异步驱动 **`asyncpg`** 后，一旦发出 SQL 等待 Postgres 返回，协程立即 `await` 让出 CPU 去服务别的请求，单进程并发吞吐暴涨一个数量级。",
            },
            {
                "title": "核心机制：Engine 连接池、Session 工厂与 `Depends` 生命周期",
                "body": "把 SQLAlchemy 2.0 异步层稳稳接进 FastAPI，核心是分清「全局单例」和「每请求新建」两层边界：",
                "bullets": [
                    "**`create_async_engine`（全局唯一连接池）**：整个进程只初始化一次，内部默认由 **`QueuePool`** 维护 TCP 长连接池（最大同时借出上限 = `pool_size + max_overflow`）。必配 **`pool_size=10`**（常驻连接数）、**`max_overflow=20`**（突发临时扩容上限）、**`pool_pre_ping=True`**（借出连接前轻探活，自动剔除被数据库重启或空闲断开的僵尸连接）以及 `pool_recycle=1800`。",
                    "**`async_sessionmaker` + `expire_on_commit=False`**：每次请求从工厂创建一个轻量级 **`AsyncSession`**（它只占极小内存，真正执行 SQL 时才向 Engine 借连接）。**必须设置 `expire_on_commit=False`**——否则 `await session.commit()` 后，SQLAlchemy 会把刚插入的对象标记为过期，你下一行 `return issue.id` 试图重新触发隐式查库，在异步模式下当场炸 **`MissingGreenlet`**！",
                    "**FastAPI `Depends(get_db)`（`yield` 上下文托管）**：写成 `async def get_db(): async with AsyncSessionLocal() as session: try: yield session except Exception: await session.rollback(); raise`。FastAPI 会在请求进入前借出 Session、在路由返回（哪怕抛出异常）后自动执行清理与关闭，**100% 杜绝连接池泄漏**。",
                    "**显式预加载（`selectinload` / `joinedload`）**：异步环境下 ORM 关系访问无法做同步懒加载，需要联表数据时必须在 `select()` 语句上显式声明 `.options(selectinload(Issue.signal))`（一对多/多对多推荐 `selectinload` 避免笛卡尔积膨胀，一对一可用 `joinedload`）。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：跨协程共用一个 `AsyncSession` & 在长耗时 LLM 调用期间一直霸占 DB 连接",
                "body": "① **把 `AsyncSession` 做成全局变量或丢进 `asyncio.gather()` 并发执行多条 SQL**：单个 `AsyncSession` **不是并发安全的**（底层只绑定一条 DB 连接和一条事务状态机），在同一个 Session 上并发 `gather` 会直接抛 `InvalidRequestError: concurrent operations are not permitted`！并发查库必须每个协程独立领 Session。② **持有事务连接去 `await` 耗时 5 秒的大模型 API**：如果一个路由用 `Depends(get_db)` 开启了事务，查完数据不关闭事务就直接 `await llm_client.chat()` 等 5 秒，**整条数据库连接就会被白白占死 5 秒**，只要 30 个用户同时问 AI，立刻把 `pool_size + max_overflow` 全部打满并爆 **`QueuePool limit overflow`** 连接池耗尽雪崩！正确做法是查完立刻释放连接，或把长耗时外部调用放在独立短事务之间。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 在 `db/session.py` 中创建全局 `async_engine`（`postgresql+asyncpg`、`pool_size=10`、`max_overflow=20`、`pool_pre_ping=True`）和 `AsyncSessionLocal(expire_on_commit=False)`，并在 `api/deps.py` 暴露 `Depends(get_db)`；对耗时的 Agent 分诊流程，路由只用极短事务创建一条 `status='pending'` 的任务记录便立刻释放 DB 连接，把 LLM 推理交给后台 Worker 拆成「读数据释放连接 → 调模型 → 写结果释放连接」三段短会话，连接池常年零打满。",
            },
        ],
        "codeDiff": {
            "title": "共享 Session / 持锁等 LLM 拖垮连接池 vs Depends(get_db) + 短事务释放连接",
            "lang": "python",
            "badTitle": "跨协程共用同一 AsyncSession + 持有 DB 连接等待 5 秒慢 LLM API",
            "badCode": "@router.post('/triage/{issue_id}')\nasync def triage(issue_id: int, db: AsyncSession = Depends(get_db)):\n    # 坑 1：同一个 AsyncSession 丢进 gather 并发查 -> InvalidRequestError!\n    issue, sig = await asyncio.gather(\n        db.get(Issue, issue_id), db.scalar(select(IssueSignal).where(IssueSignal.issue_id == issue_id))\n    )\n    # 坑 2：事务和 DB 连接还没归还，就干等 5s 慢 LLM -> 30 并发直接 QueuePool limit overflow!\n    summary = await llm_client.analyze(issue.body)\n    issue.summary = summary\n    await db.commit()",
            "badWhy": "单个 AsyncSession 绑定单条连接非并发安全；长时间持连接等外部慢 I/O 会迅速耗尽 QueuePool(pool_size + max_overflow) 导致全站雪崩。",
            "goodTitle": "Depends(get_db) 托管 + 预加载短读释放连接后再调外部慢 API",
            "goodCode": "@router.post('/triage/{issue_id}')\nasync def triage(issue_id: int):\n    # 1. 短会话 + selectinload 一次查完立刻归还连接池\n    async with AsyncSessionLocal() as db:\n        stmt = select(Issue).options(selectinload(Issue.signal)).where(Issue.id == issue_id)\n        issue = (await db.scalars(stmt)).one()\n        body = issue.body\n    # 2. 不占任何 DB 连接执行 5 秒慢 LLM 推理\n    summary = await llm_client.analyze(body)\n    # 3. 另开极短事务写回结果（常规无慢 I/O 路由直接用 db: AsyncSession = Depends(get_db)）\n    async with AsyncSessionLocal() as db:\n        await db.execute(update(Issue).where(Issue.id == issue_id).values(summary=summary))\n        await db.commit()",
            "goodWhy": "常规接口由 Depends(get_db) 自动回滚并归还连接；含慢 LLM/HTTP 调用的链路拆成「短读释连接 → 慢调用 → 短写」，彻底消除 QueuePool 耗尽与并发冲突。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "SQLAlchemy 2.0 异步开发里，`create_async_engine` 和 `AsyncSession` 的生命周期分别是怎样的？为什么必须配 `expire_on_commit=False`？",
                "keyPoints": ["AsyncEngine 进程全局单例维护连接池", "AsyncSession 每请求新建用完即关", "expire_on_commit=False 防止提交后属性失效", "避免异步环境下触发隐式懒加载报 MissingGreenlet"],
                "a": "**`AsyncEngine`** 是进程级全局单例，负责维护底层 `asyncpg` 连接池；**`AsyncSession`** 则是每次 HTTP 请求或单个业务单元通过 `Depends(get_db)` 独立创建、结束即关闭归还连接。必须配置 **`expire_on_commit=False`**，因为默认提交后 SQLAlchemy 会把内存里的 ORM 属性置为过期，异步模式下再次访问这些属性无法发起隐式同步查库，会直接炸 **`MissingGreenlet`**。",
            },
            {
                "tier": "二面深挖",
                "q": "在 FastAPI 接口里用 `asyncio.gather()` 同时跑两条数据库查询，能把同一个 `Depends(get_db)` 注入进来的 `session` 传给两个协程并发查吗？",
                "keyPoints": ["单个 AsyncSession 非并发安全", "底层绑定单连接与单事务状态机", "并发 gather 会报 concurrent operations 错误", "并发查询需各自从 async_sessionmaker 申请独立 Session"],
                "a": "绝对不行！单个 **`AsyncSession` 不是并发安全的**，它在同一时刻只能绑定一条底层数据库连接和一条事务状态机；把同一个 `session` 丢进 `asyncio.gather()` 并发执行会直接触发 `InvalidRequestError`。如果确实需要并行查两路 SQL，应该让每个子协程分别从 **`async_sessionmaker`** 开启自己独立的 `AsyncSession`（前提是连接池容量够用）。",
            },
            {
                "tier": "三面工程",
                "q": "线上服务并发不高但数据库连接池经常报 `QueuePool limit overflow` 耗尽，除了调大 `pool_size`，最应该排查哪两个架构问题？",
                "keyPoints": ["长耗时外部 I/O（如 LLM/HTTP）期间持有 DB 事务连接", "异常分支未关闭或未回滚导致连接泄漏", "启用 pool_pre_ping 防僵尸连接", "拆分为短事务释放连接后再执行慢调用"],
                "a": "第一大元凶是**在数据库事务或会话生命周期内穿插了慢外部 I/O**（例如查完库还没释放连接就去 `await` 耗时 5 秒的 LLM API，30 个并发就能占满整个连接池），必须拆成「短查询释放连接 → 调外部 API → 短写入」；第二大元凶是手动建 Session 未用 `async with` / `Depends` 托管导致异常分支连接泄漏。同时开启 **`pool_pre_ping=True`** 避免半死连接长期占坑。",
            },
        ],
        "interviewStandard": [
            "我在 SQLAlchemy 2.0 异步架构中坚持「全局单例 `create_async_engine`（配 `asyncpg`、`pool_size/max_overflow`、`pool_pre_ping=True`）+ `Depends(get_db)` 请求级 `AsyncSession`」，并开启 `expire_on_commit=False` 与 `selectinload` 杜绝 `MissingGreenlet`。",
            "生产中严禁跨协程共享同一个 Session，且绝不在持有 DB 连接期间等待慢 LLM/HTTP 调用，防止连接池被慢 I/O 拖垮。",
        ],
    },

    "2.2.3": {
        "readingMin": 7,
        "intuition": "PostgreSQL 的 `INSERT ... ON CONFLICT DO UPDATE`（Upsert）能用**一条原子 SQL**完成「不存在就插入、已存在就更新」，彻底消灭先查再插的并发竞态和重跑同步产生重复脏数据的问题。",
        "kidAnalogy": (
            "想象你在班里登记同学的跳绳最好成绩。笨办法是先翻名册查「小明在不在？」——如果两个课代表同时查都发现不在，"
            "两个人就会同时写下两行「小明」，账本直接乱套！"
            "Upsert 就像直接对账本管理员下一句不可拆分的铁指令：「按学号登记小明成绩 180 下；如果这个学号已经在册，就直接把新成绩覆盖上去！」"
            "哪怕重复报 10 遍、或者两人同时报，最终名册里永远只有干净准确的一行小明！"
        ),
        "tinyExample": (
            "• 原子 Upsert SQL：`INSERT INTO issues (repo, github_number, title, body) VALUES (...) ON CONFLICT (repo, github_number) DO UPDATE SET title = EXCLUDED.title, body = EXCLUDED.body, updated_at = NOW();`\n"
            "• 防无效空写优化：加 `WHERE issues.github_updated_at < EXCLUDED.github_updated_at`，数据没变就不触发物理重写。\n"
            "• 幂等验证：同一批 500 条 Issue 重跑同步 3 次 → 表行数恒定 **500**（零重复、零报错）。\n"
            "• 纯去重场景：只需要「已存在就跳过」时，直接用 `ON CONFLICT (repo, github_number) DO NOTHING`。"
        ),
        "coreTakeaways": [
            "**单条 SQL 原子幂等**：`INSERT ... ON CONFLICT ... DO UPDATE` 由数据库引擎原生加锁保证原子性，天然免疫高并发下的 **Check-Then-Act 竞态条件（Race Condition）**。",
            "**冲突锚点必须是唯一索引/约束**：`ON CONFLICT (cols)` 指定的列上必须已有 **`PRIMARY KEY` 或 `UNIQUE` 约束**（如 `UNIQUE(repo, github_number)`）。",
            "**`EXCLUDED` 虚拟表**：代表「本次试图插入但撞上冲突的那一行新数据」，用于写 `SET col = EXCLUDED.col`。",
            "**`WHERE` 过滤防空更新 & 批量 Upsert**：在 `DO UPDATE` 后补 `WHERE` 避免未变更行反复产生死元组（Dead Tuple），并优先使用**批量 Values Upsert**降低网络往返。",
        ],
        "deepSections": [
            {
                "title": "为什么「先 `SELECT` 判断存在，再决定 `INSERT` 或 `UPDATE`」在生产环境一定翻车？",
                "body": "很多初学者写数据同步会下意识写两步：先 `SELECT id FROM issues WHERE repo=... AND github_number=100`，查不到就 `INSERT`，查到了就 `UPDATE`。这种「先查后改（Check-Then-Act）」在工程上有三大致命硬伤：① **并发竞态（Race Condition）**——两个同步 Worker 同时 `SELECT` 都返回空，紧接着同时 `INSERT`，第二个直接撞唯一约束炸 `UniqueViolationError`；② **往返翻倍**——同步 5,000 条记录就要多发 5,000 次无意义的 `SELECT`；③ **无法批量执行**。",
            },
            {
                "title": "核心机制：PostgreSQL `ON CONFLICT`、`EXCLUDED` 与 SQLAlchemy 写法",
                "body": "PostgreSQL 从 9.5 起原生提供真正的原子 Upsert 语法，配合 SQLAlchemy `postgresql.insert` 极其丝滑：",
                "bullets": [
                    "**冲突目标（Conflict Target）**：`ON CONFLICT (repo, github_number)` 必须精准对应表上已存在的 **`UNIQUE` 约束或唯一索引**（也可以写成 `ON CONFLICT ON CONSTRAINT uq_issues_repo_num`），Postgres 内部通过插入前对索引项加推测锁（Speculative Insertion）保障并发绝对安全。",
                    "**`EXCLUDED` 关键字**：当发生冲突转入 `DO UPDATE` 时，PostgreSQL 提供特殊行引用 **`EXCLUDED`** 表示「本来准备插进去的新值」，而原表名表示「库里已有的旧值」。例如 `SET title = EXCLUDED.title, body = EXCLUDED.body`。",
                    "**`DO UPDATE ... WHERE` 防无意义重写**：PostgreSQL 采用 MVCC 机制，哪怕把 `title` 更新成一模一样的值，底层也会写出一份新行版本并留下**死元组（Dead Tuple）**，加重索引写放大与后台 **`VACUUM` / `Autovacuum`** 清理回收压力、甚至造成表膨胀！加上 **`WHERE issues.github_updated_at < EXCLUDED.github_updated_at`** 后，只有新数据确实比旧数据新才真正执行更新，既**防止乱序消息用旧版本覆盖新版本**，又避免无效磁盘写入。",
                    "**`DO NOTHING` 与 `RETURNING`**：若只需「插过就跳过」（例如写去重日志）直接用 **`ON CONFLICT DO NOTHING`**；需要拿到受影响行的 `id` 时在末尾追加 **`RETURNING id`**（注意 `DO NOTHING` 跳过的行不会出现在 `RETURNING` 里）。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：同一批批量语句内包含重复键报错 & 自增 `SERIAL` 序列跳号",
                "body": "① **单条批量 Upsert 里自己撞自己**：如果你一次塞了 500 行到 `INSERT INTO ... VALUES (...), (...) ON CONFLICT DO UPDATE`，而这 500 行里**恰好有两条相同的 `(repo, github_number)`**，PostgreSQL 会直接报错 **`CardinalityViolationError: ON CONFLICT DO UPDATE command cannot affect row a second time`**！解法：批量入库前必须在 Python 内存里按冲突键去重（保留最新一条）。② **`BIGSERIAL` 主键空洞（跳号）**：每次尝试 `INSERT` 即使最终走了 `DO UPDATE`，PostgreSQL 依然会先消耗一个 `SEQUENCE` 编号！所以千万不要假设 `id` 必须严格连续，主键只保证唯一性，且大表高频 Upsert 必须用 **`BIGSERIAL`（64 位）**而不是 32 位 `SERIAL` 防耗尽溢出！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 同步 `pydantic/pydantic` 5,800+ 条 Issue 时，通过 `sqlalchemy.dialects.postgresql.insert(Issue).values(batch).on_conflict_do_update(index_elements=['repo', 'github_number'], set_={...}, where=Issue.github_updated_at <= stmt.excluded.github_updated_at)` 每 200 条一批执行幂等 Upsert。入库前先在内存按 `(repo, github_number)` 去重防批次内自撞，既实现断点续传任意重跑零重复，又让 5,800 条全量入库耗时压到 2 秒以内。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "数据同步时为什么要用 PostgreSQL 的 `INSERT ... ON CONFLICT DO UPDATE`，而不用先 `SELECT` 再决定 `INSERT` 还是 `UPDATE`？",
                "keyPoints": ["单条 SQL 原子性消除并发竞态条件", "避免高并发下报 UniqueViolationError", "减少一半网络往返且支持批量入库", "依赖唯一约束/唯一索引作为冲突锚点"],
                "a": "先 `SELECT` 再 `INSERT/UPDATE` 存在典型的 **Check-Then-Act 并发竞态**：两个进程同时查到不存在，接着同时插入就会撞唯一约束报错，而且多一倍查询往返、很难批量化。PostgreSQL 的 **`INSERT ... ON CONFLICT DO UPDATE`** 依赖表上的 **`UNIQUE` 约束/索引**在引擎层原子完成存在即更新、不存在即插入，彻底实现同步幂等且支持一次批量写入数百行。",
            },
            {
                "tier": "二面深挖",
                "q": "在 `ON CONFLICT DO UPDATE` 里，`EXCLUDED` 代表什么？为什么工程上经常要在 `DO UPDATE` 后面再加一个 `WHERE` 条件？",
                "keyPoints": ["EXCLUDED 代表本次试图插入的新行数据", "WHERE 过滤内容未变更或更旧的数据", "避免 MVCC 产生无意义死元组和表膨胀", "防止乱序消息用旧版本覆盖新版本"],
                "a": "**`EXCLUDED`** 是 PostgreSQL 提供的虚拟行，指向本次试图插入却发生冲突的新数据。在 `DO UPDATE` 后追加 `WHERE issues.github_updated_at < EXCLUDED.github_updated_at` 有两大工程价值：① 防止异步/乱序同步把老数据反向覆盖掉新数据；② 避免内容完全没变的行反复执行无效 `UPDATE`，减少 PostgreSQL MVCC 产生的**死元组（Dead Tuple）**、索引写放大与 VACUUM 压力。",
            },
            {
                "tier": "三面工程",
                "q": "使用批量 `INSERT ... VALUES (...), (...) ON CONFLICT DO UPDATE` 时遇到 `cannot affect row a second time` 是什么原因？另外高频 Upsert 会给 `SERIAL` 主键带来什么隐患？",
                "keyPoints": ["同一批次 Values 中存在重复冲突键导致自撞报错", "批量入库前需在应用内存按冲突键去重", "Upsert 即使走更新也会消耗自增序列号", "必须使用 64 位 BIGSERIAL 防主键序列耗尽"],
                "a": "报错 `cannot affect row a second time` 是因为**单条批量语句的 `VALUES` 列表里出现了两条相同冲突键的记录**，PostgreSQL 禁止同一条 `ON CONFLICT DO UPDATE` 两次修改同一目标行；必须在 Python 批处理发送前先按 `(repo, github_number)` 去重保留最新条。另一个隐藏坑是 PostgreSQL 在检测冲突前就已预分配了自增序列号，哪怕走 `DO UPDATE` 也会消耗序列导致跳号，因此高频 Upsert 的表务必用 **64 位 `BIGSERIAL`** 避免 32 位 `INT` 序列溢出。",
            },
        ],
        "interviewStandard": [
            "我用 PostgreSQL 原生 `INSERT ... ON CONFLICT (repo, github_number) DO UPDATE` 替代先查再插，依靠数据库原子性彻底消除并发竞态，并通过 `WHERE` 比较 `github_updated_at` 防止乱序旧数据覆盖与 MVCC 死元组膨胀。",
            "批量 Upsert 前先在内存按唯一键去重防止单批自撞报错，同时主键一律使用 `BIGSERIAL` 避免 Upsert 序列耗号导致 32 位整数溢出。",
        ],
    },

    "2.2.4": {
        "readingMin": 7,
        "intuition": "Alembic 就是数据库表结构的「Git 版本控制」：把每次建表、加字段、建索引都记录成可追溯、可升级、可回滚的迁移脚本，彻底告别手敲 `ALTER TABLE` 导致本地和线上表结构对不上的灾难。",
        "kidAnalogy": (
            "写代码时我们用 Git 记录每一次改动，随时知道昨天改了哪行、出了错还能退回上一版；"
            "可数据库表一旦建好，改结构就像在住着人的房子里砸墙加窗户——如果凭记忆在开发机手敲一句改表，上线时漏敲了一句，程序一启动就崩。"
            "Alembic 就是专门给房子结构拍的「施工图纸版本号」：每张图纸标明上一版编号、加什么墙（`upgrade`）、怎么拆回原样（`downgrade`），"
            "数据库角落里还贴着一块牌子写着当前施工到第几版，一键就能安全同步到最新版！"
        ),
        "tinyExample": (
            "• 自动生成差异脚本：`uv run alembic revision --autogenerate -m 'add_issue_signals'` → 对比 `Base.metadata` 与当前库生成带 `upgrade()/downgrade()` 的版本文件。\n"
            "• 推进到最新版本：`uv run alembic upgrade head` → 顺序执行未应用的脚本，并更新数据库内的 **`alembic_version`** 表。\n"
            "• 紧急回滚一版：`uv run alembic downgrade -1` → 逆向执行上一个版本的 `downgrade()`。\n"
            "• 零停机改列铁律：采用 **Expand-and-Contract（先扩后缩）** 分两轮发布，绝不在流量高峰直接删列或改列名。"
        ),
        "coreTakeaways": [
            "**Schema 即代码与 `alembic_version` 表**：Alembic 在数据库里维护单行版本指针表 **`alembic_version`**，把每次 DDL 变更串联成有向链表（`revision` / `down_revision`）。",
            "**`--autogenerate` 原理与必人工 Review**：通过对比 SQLAlchemy **`target_metadata`** 与实时数据库元数据自动生成差异，但**绝非 100% 准确**，提交前必须逐行审查！",
            "**自动检测的四大盲区**：**列重命名会被误判为 `DROP + ADD`（直接丢数据！）**、部分自定义 PostgreSQL 索引/扩展（如 `pgvector`/`pg_trgm`）、触发器与列级默认值变更常需手写补全。",
            "**生产零停机迁移**：绝不在生产直接用 `Base.metadata.create_all()`，利用 **PostgreSQL 11+ 带常量默认值加列不重写整表**特性，遵循 **Expand-and-Contract（双写平滑过渡）** 与 **`CREATE INDEX CONCURRENTLY`** 防锁表。",
        ],
        "deepSections": [
            {
                "title": "为什么 `Base.metadata.create_all()` 只能用来写玩具 Demo，绝不能上生产？",
                "body": "SQLAlchemy 的 `create_all()` 只会「发现表不存在时建一张新表」，一旦表已经建好，你往 ORM 类里新增一列、改一个索引或调大字段长度，`create_all()` **直接装作没看见，一行 DDL 都不执行**！而如果靠人工 SSH 上服务器手敲 `ALTER TABLE`，测试库、预发库、生产库很快就会版本漂移、没人知道谁改过什么。Alembic 正是为了让数据库 Schema 变更和业务代码一样可评审、可自动部署、可回滚。",
            },
            {
                "title": "核心机制：版本链、`env.py` 与标准迁移工作流",
                "body": "掌握 Alembic 只需要打通四个核心环节：",
                "bullets": [
                    "**`env.py` 绑定 `target_metadata`**：在 `alembic/env.py` 中导入所有 ORM 模型模块并将 `target_metadata = Base.metadata`，同时支持从 `pydantic-settings` 动态读取 `DATABASE_URL`（异步项目可用 `alembic init -t async` 模板或同步驱动执行迁移）。",
                    "**`alembic revision --autogenerate -m 'msg'`**：连接当前开发库读取实际表结构，与 `Base.metadata` 逐表逐列对比，生成一个包含 **`revision`**（本版哈希）、**`down_revision`**（父版哈希）、**`upgrade()`** 和 **`downgrade()`** 的 Python 迁移文件。",
                    "**`alembic upgrade head` & `downgrade -1`**：执行 `upgrade head` 时，Alembic 读取库里 **`alembic_version`** 表记录的当前版本号，沿链表顺序把尚未跑过的 `upgrade()` 全部跑完并推进版本号（PostgreSQL 支持 **Transactional DDL**，单个迁移脚本内出错会自动整批回滚！）。",
                    "**多人协作双头冲突合并（`alembic merge heads`）**：如果同事 A 和 B 在各自 Git 分支同时建了迁移，合入主干后会出现两个 `head`，执行 `alembic upgrade head` 会拒绝执行；此时用 **`alembic merge heads`** 生成合并节点或手动修正 `down_revision` 串联成单链即可；如果是把已有表接管进 Alembic，则用 **`alembic stamp head`** 只打版本戳不重复建表。",
                    "**`server_default` vs Python 侧 `default`（存量表加非空列铁律）**：SQLAlchemy 的 Python 侧 `default='unknown'` 只对 ORM 新插对象生效、不会写入数据库 DDL，给已有存量行的表直接加 `nullable=False` 且缺 **`server_default`** 会当场报错失败！正确写法是加数据库级常量 **`server_default=sa.text(\"'unknown'\")`**——PostgreSQL 11+ 对常量 `server_default` 只更新系统目录元数据，**$O(1)$ 毫秒级瞬间加列、不重写整表也不长时间锁表**（若为易变函数或非默认回填，则需先 `nullable=True` 再分批回填）。",
                ],
            },
            {
                "title": "最容易踩的 3 个坑：盲信 `--autogenerate` 删列丢数据、混用 `default` 与 `server_default` & 大表锁表建索引",
                "body": "① **把列改名被 `--autogenerate` 生成成「先删旧列再加新列」**：Alembic 看不懂你是「把 `body_text` 重命名为 `body`」，它只会生成 `op.drop_column('issues', 'body_text')` + `op.add_column('issues', 'body')`——一跑 `upgrade head`，**线上全表历史正文瞬间清零**！必须人工审查脚本并改成 `op.alter_column(..., new_column_name=...)`。② **存量表加 `nullable=False` 却忘了写 `server_default` 或留空 `downgrade()`**：只写 Python 侧 `default` 会导致迁移在存量表直接 `NotNullViolation` 失败；必须用常量 `server_default=sa.text(...)`（PG 11+ $O(1)$ 元数据秒级完成），且写明 `downgrade()` 保障随时回滚。③ **大表在事务内直接 `CREATE INDEX` 锁写流量**：普通建索引会持锁阻塞线上写入，生产大表建索引应在迁移脚本里用 **`with op.get_context().autocommit_block():`** 配合 PostgreSQL **`CREATE INDEX CONCURRENTLY`** 实现在线不锁写。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 严禁在应用启动时调 `create_all()`，所有结构演进——包括启用 `CREATE EXTENSION IF NOT EXISTS vector / pg_trgm`、创建 `issues / issue_signals / triage_jobs` 三张主表、添加 GIN 全文与 `pg_trgm` 索引——全部沉淀为带清晰编号的 Alembic 迁移脚本。CI 测试启动空库后自动执行 `alembic upgrade head` 验证端到端可重建，生产部署前先跑迁移再滚发新版本容器。",
            },
        ],
        "codeDiff": {
            "title": "create_all / 盲跑 autogenerate 丢数据 vs 审查改名 + autocommit_block 无锁索引 + stamp head",
            "lang": "python",
            "badTitle": "生产用 create_all() + 盲信 --autogenerate 误删列 + 事务内直接建索引锁写",
            "badCode": "# 反例 1：生产启动调 create_all() -> 对已存在表加列/改索引完全失效！\nBase.metadata.create_all(engine)\n\n# 反例 2：盲跑 --autogenerate 生成的改名 & 建索引脚本，直接清空历史数据并锁写表！\ndef upgrade():\n    op.drop_column('issues', 'body_text')            # 灾难：历史正文全删光！\n    op.add_column('issues', sa.Column('body', sa.Text(), nullable=False))\n    op.create_index('idx_issues_state', 'issues', ['state'])  # 大表持锁阻塞线上写入！",
            "badWhy": "create_all() 无法演进存量表；盲信 autogenerate 会把列重命名做成 DROP+ADD 瞬间丢数据，存量加非空列缺 server_default 直接报错，普通建索引还会锁写流量。",
            "goodTitle": "人工审查改名 + PG11+ server_default + autocommit_block CONCURRENTLY + stamp head",
            "goodCode": "# 接管存量库先打版本戳：uv run alembic stamp head\ndef upgrade():\n    # 1. 人工审查把 DROP+ADD 改为安全重命名\n    op.alter_column('issues', 'body_text', new_column_name='body')\n    # 2. 存量表加非空列用常量 server_default（PG 11+ O(1) 仅改元数据，不重写整表）\n    op.add_column('issues', sa.Column('source', sa.String(32), nullable=False, server_default=sa.text(\"'github'\")))\n    # 3. 跳出事务块在线无锁建索引\n    with op.get_context().autocommit_block():\n        op.execute('CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_issues_state ON issues (state)')",
            "goodWhy": "人工 Review 守住零丢数据底线，常量 server_default 毫秒级安全加非空列，autocommit_block 配合 CONCURRENTLY 实现大表在线无锁建索引。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Alembic 是如何知道当前数据库该执行哪些迁移脚本的？`--autogenerate` 生成完脚本后可以直接上线执行吗？",
                "keyPoints": ["alembic_version 表记录当前版本指针", "revision 与 down_revision 构成单向版本链", "autogenerate 必须人工 Review 不可盲信", "列重命名会被误生成为 DROP 加 ADD 导致丢数据"],
                "a": "Alembic 在数据库内维护一张 **`alembic_version`** 表保存当前版本号，再根据迁移文件里的 **`revision` / `down_revision`** 链表算出未执行的增量脚本顺序执行。`--autogenerate` 生成的脚本**绝对不能直接盲跑上线**——因为 Alembic 无法识别列重命名，会将其误判为 `DROP COLUMN + ADD COLUMN` 直接清空线上历史数据，且对自定义索引、`pgvector` 扩展等也常需要人工补全。",
            },
            {
                "tier": "二面深挖",
                "q": "团队两个人并行开发，各自执行了一次 `alembic revision`，合并代码后出现了 `Multiple head revisions` 报错，怎么解决？",
                "keyPoints": ["双分支基于同一父版本产生分叉双头", "方案一用 alembic merge heads 生成合并迁移", "方案二未上线前手动修改 down_revision 串成单链", "CI 应校验单 head 防止分叉入主干"],
                "a": "这是因为两位同学的新迁移文件写了同一个 `down_revision`，把线性历史分叉成了两个 `head`。有两种标准解法：① 如果分支代码还没合并部署，直接手动把后合入那个脚本的 **`down_revision`** 改成先合入脚本的 `revision`，保持历史干净单链；② 如果已产生复杂分支，运行 **`alembic merge heads -m 'merge'`** 自动生成一个空合并节点把双头重新汇合。",
            },
            {
                "tier": "三面工程",
                "q": "如果线上有一张千万级正在服务的表需要「改列名」或「新增非空字段并建索引」，怎样通过 Alembic 做到**零停机平滑发布**？",
                "keyPoints": ["Expand-and-Contract 先扩后缩两阶段发布", "新列先可空并双写回填再切读最后删旧列", "PostgreSQL 11+ 带常量默认值加列不重写整表", "使用 autocommit_block + CREATE INDEX CONCURRENTLY 防锁写"],
                "a": "严格执行 **Expand-and-Contract（先扩后缩）**：① **Expand 阶段**：Alembic 先新增可空新列（注意老版本代码仍在跑，绝不能直接删改旧列），上线新代码同时双写新旧两列，后台分批回填历史数据；② 建索引时在迁移里通过 **`autocommit_block()`** 执行 **`CREATE INDEX CONCURRENTLY`** 避免锁住线上写流量；③ **Contract 阶段**：确认全量切读新列无误且老版本全下线后，再发第二版 Alembic 迁移补 `NOT NULL` 并删除旧列。",
            },
        ],
        "interviewStandard": [
            "我用 Alembic 替代 `create_all()` 管控全部 DDL 变更：通过 `env.py` 绑定 `Base.metadata`、`--autogenerate` 生成初稿后必须人工 Review（重点拦截列改名误变 `DROP+ADD` 与扩展/索引盲区），再用 `alembic upgrade head` 推进 `alembic_version`。",
            "生产大表变更遵循 Expand-and-Contract 先扩后缩策略，并在 `autocommit_block` 中使用 `CREATE INDEX CONCURRENTLY` 实现零停机无锁建索引。",
        ],
    },

    "2.2.5": {
        "readingMin": 7,
        "intuition": "在调用昂贵的大模型之前，先用精心编写的确定性正则规则提取器在 **0.2 毫秒内、零成本、100% 可复现**地抠出 Pydantic/Python 版本号、异常类名与核心堆栈帧，是给整个分诊系统装上的「硬核事实骨架」。",
        "kidAnalogy": (
            "医院急诊室来了一位病人，医生绝不会上来先花 3,000 块钱做全身核磁共振（大模型），"
            "而是先让护士花 10 秒拿体温计测体温、看血常规化验单（确定性规则提取器）——「体温 39.2℃、白细胞偏高」是铁打的客观数字，不会看花眼也不花钱！"
            "有了这几条铁证据，后面的检索和专家会诊才能有的放矢、不胡猜！"
        ),
        "tinyExample": (
            "• 预编译命名正则：`PYDANTIC_VER_RE = re.compile(r'pydantic\\s*(?:version)?[:=\\s]+v?(?P<ver>\\d+\\.\\d+(?:\\.\\d+)?)', re.I)`。\n"
            "• 异常类提取：`EXC_RE = re.compile(r'\\b([A-Z][A-Za-z0-9]*(?:Error|Exception|Warning))\\b')` → 精准抓出 `ValidationError`、`PydanticUserError`。\n"
            "• 堆栈帧提取：`FRAME_RE = re.compile(r'File \"(?P<file>[^\"]+)\", line (?P<line>\\d+), in (?P<fn>\\w+)')` → 过滤掉标准库，只保留 `pydantic/` 核心帧。\n"
            "• 性能与稳定性：处理 5,800 条 Issue 耗时 **< 1.2 秒**、Token 费用 **$0**、重跑 100 次输出完全一致。"
        ),
        "coreTakeaways": [
            "**确定性规则优先于 LLM**：对版本号、异常类名、Python Traceback 等强格式信号，正则提取做到 **亚毫秒延迟、$0 成本、100% 确定可复现、零幻觉**。",
            "**`re.compile` 预编译 + 命名捕获组 `(?P<name>...)`**：模块加载期编译一次消除重复开销，命名捕获让提取逻辑自解释易维护。",
            "**防正则灾难性回溯（ReDoS）**：严禁写嵌套重复量词（如 `(a+)+`、`(.*)+`），用否定字符类（如 `[^\"\\n]+`）和**输入长度截断上限**兜底 CPU 安全。",
            "**精准降噪与归一化**：区分 `pydantic` 与 `pydantic-core` 版本号、过滤掉纯英文普通名词、对提取结果去重并保留最底层（最贴近根因的）业务堆栈帧。",
        ],
        "deepSections": [
            {
                "title": "既然有了大模型，为什么还要手写正则规则提取版本号和报错栈？",
                "body": "在 GitHub Issue 场景里，版本号（`pydantic 2.9.2` / `Python 3.12`）、异常类名（`ValidationError` / `PydanticSchemaGenerationError`）和堆栈帧（`File \".../pydantic/main.py\", line 214, in __init__`）具有极强的格式规律。如果把 5,800 条历史 Issue 全喂给 LLM 做结构化抽取：① 光离线入库就要烧掉几十美元和几十分钟；② LLM 偶尔会「脑补」不存在的版本号，且两次跑出的字段不完全一致；③ **一旦关掉 LLM（纯规则离线模式），整套系统直接瘫痪**。确定性规则提取器用 100 行纯 Python 就把这些高信噪比硬特征稳定、免费、毫秒级地装进 `issue_signals`。",
            },
            {
                "title": "核心机制：三类核心正则设计 + 降噪清洗流水线",
                "body": "写好工业级规则提取器不是随手糊一个 `.*`，而是按「预编译 → 精准锚定 → 降噪归一 → 防 ReDoS」四步走：",
                "bullets": [
                    "**版本号提取（区分库名防串位）**：GitHub Issue 模板里经常同时出现 `pydantic version: 2.9.2`、`pydantic-core version: 2.23.4`、`Python version: 3.12.5`。必须用**负向前瞻或词边界**严格区分 `pydantic(?!-core)` 与 `pydantic-core`，配合**命名捕获组 `(?P<ver>\\d+\\.\\d+(?:\\.\\d+)?)`** 精准落槽，避免把 `pydantic-core` 的 `2.23` 错当成 `pydantic` 版本！",
                    "**异常类名提取（驼峰后缀 + 堆栈末尾加权）**：用 `\\b([A-Z][A-Za-z0-9]*(?:Error|Exception|Warning))\\b` 捕获异常类名，同时优先给 **Traceback 最后一行**（如 `pydantic_core._pydantic_core.ValidationError:`）最高权重，因为它才是真正抛出的根异常，顺手过滤掉无信息量的泛化词（如单独的 `Error`），并**按首次或根因顺序去重输出强类型 DTO**。",
                    "**关键堆栈帧提取与路径归一**：用 `File \"(?P<file>[^\"\\n]{1,300})\", line (?P<line>\\d+), in (?P<fn>[A-Za-z0-9_<>]+)` 抓取调用链，把用户本机乱七八糟的前缀（如 `/Users/alice/.venv/lib/python3.12/site-packages/pydantic/main.py`）剥离归一为相对路径 **`pydantic/main.py:in __init__`**，这样不同开发者的同一崩溃点才能精准命中匹配！",
                    "**`re.compile` 预编译 + 防 ReDoS 防护**：所有正则在模块顶部用 **`re.compile`** 预编译一次；绝不写嵌套量词（如 `(.+)+`），用**受限否定字符类** `[^\"\\n]{1,300}` 替代贪婪 `.*`，并在提取入口先截断超长正文（如上限 `50_000` 字符），彻底杜绝恶意超长日志引发的 **ReDoS（正则表达式拒绝服务）** CPU 100% 卡死。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：灾难性回溯（ReDoS）卡死事件循环 & 没区分 `pydantic` 与 `pydantic-core`",
                "body": "① **写出嵌套量词导致线上 CPU 飙满**：Python 标准 `re` 是基于回溯（Backtracking NFA）引擎的，像 `r'(?:\\w+\\s*)+Error'` 一旦遇到一条没有 `Error` 结尾的 500 字长行，回溯次数呈 $2^N$ 指数爆炸，直接把 FastAPI 单线程事件循环卡死几分钟！务必避免嵌套量词，用边界清晰的字符集 + 输入长度上限保护。② **抓堆栈帧没去用户绝对路径**：不把 `/home/bob/.../site-packages/` 截掉，两个报完全相同 Bug 的人提取出的路径完全不同，后面做结构化加权检索根本匹配不上。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `service/signal_extractor.py` 针对 `pydantic/pydantic` 真实 Issue 模板编写了 100% 单元测试覆盖的确定性提取器：先剥离无关 Markdown 噪声，再通过预编译命名正则提取 `pydantic_version`、`pydantic_core_version`、`python_version`、`exception_types`（含根异常）与归一化后的 `pydantic/*` 核心堆栈帧，封装成强类型 `ExtractedSignals` DTO 存入 `issue_signals` 表，既驱动后续 RRF 结构化加权，也让 `mode=hybrid_rules` 无模型模式具备极高诊断准度。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "提取 Issue 里的版本号、异常类和堆栈信息时，为什么坚持用确定性正则提取器而不是直接让 LLM 抽？使用 `re.compile` 和命名捕获组有什么好处？",
                "keyPoints": ["亚毫秒零成本且 100% 可复现无幻觉", "支持离线批量重算与非 LLM 降级模式", "re.compile 避免循环内重复编译正则", "命名捕获组 (?P<name>...) 提升可读性与维护性"],
                "a": "版本号、异常类和 Python Traceback 属于高度结构化文本，确定性正则提取器具备**亚毫秒延迟、零 Token 成本、100% 可复现且零幻觉**四大优势，而且在关闭大模型（`mode=hybrid_rules`）或批量重跑 5,800 条历史数据时毫无压力。模块顶部使用 **`re.compile`** 预编译可省去每次调用的编译/缓存查找开销，**命名捕获组 `(?P<ver>...)`** 则让提取结果直接按字段名取值，避免数括号下标出错。",
            },
            {
                "tier": "二面深挖",
                "q": "在 FastAPI 服务里直接对用户提交的超长报错日志跑 Python `re` 正则，有什么严重的安全与稳定性隐患？怎么防御？",
                "keyPoints": ["Python re 基于回溯引擎易触发 ReDoS", "嵌套重复量词导致指数级 CPU 回溯卡死", "用受限否定字符类替代贪婪匹配", "入口截断最大输入长度与用样本压测"],
                "a": "最大隐患是 **ReDoS（正则表达式拒绝服务）**：Python 标准 `re` 是回溯型 NFA 引擎，如果正则里不小心写了嵌套量词（如 `(a+)+`、`(.*\\s)+`），恶意或异常超长文本未匹配时会触发 $2^N$ 级回溯，瞬间把单线程异步事件循环彻底卡死！防御四板斧：① 严禁嵌套量词；② 用明确上限和否定字符类（如 `[^\"\\n]{1,300}`）替代 `.*`；③ 对用户输入做硬性最大字符截断；④ 针对异常超长无匹配文本编写性能单测。",
            },
            {
                "tier": "三面工程",
                "q": "从真实 GitHub Issue 提取 `pydantic` 版本号和堆栈帧时，有哪些脏数据边界情况容易导致误提取？你怎么设计归一化规则？",
                "keyPoints": ["负向前瞻区分 pydantic 与 pydantic-core 版本", "优先提取 Traceback 末尾根异常过滤泛化词", "剥离用户本机绝对路径归一为包内相对路径", "按首次或根因顺序去重并输出强类型 DTO"],
                "a": "真实 Issue 至少有三大脏数据坑：① `pydantic-core: 2.23.4` 很容易被粗正则误抽成 `pydantic` 版本，必须用 `pydantic(?!-core)` 负向前瞻隔离；② 正文讨论里常出现各种无关词，需结合 Traceback 末尾行优先锁定根异常；③ 不同用户本机路径五花八门（`/Users/xx/.venv/.../pydantic/main.py`），必须正则剥离 `site-packages/` 前缀统一归一为 **`pydantic/main.py:in __init__`**，才能在下游跨 Issue 精准匹配。",
            },
        ],
        "interviewStandard": [
            "我在接入 LLM 前先用确定性正则提取器以亚毫秒、零成本、零幻觉提取版本号、根异常类和归一化堆栈帧，支撑离线批量建库与无模型降级模式。",
            "工程实现上坚持模块级 `re.compile` + 命名捕获组、负向前瞻隔离 `pydantic-core`、路径相对化归一，并通过禁用嵌套量词与输入长度截断彻底防御 ReDoS。",
        ],
    },

    "2.3.1": {
        "readingMin": 8,
        "intuition": "数据库之所以千挑万选 B+Tree 当默认索引，是因为硬盘按「页（Page）」读写慢如蜗牛：B+Tree 把一棵千万级大树压扁成只有 **3–4 层高**、数据全放最底层并串成**双向链表**，点查只需 3 次磁盘 I/O，范围扫顺着链表一路横推！",
        "kidAnalogy": (
            "假设你要在 1,000 万本书的大图书馆里找书号 `5001` 到 `5020` 的书。"
            "如果只按「一分为二」贴路标（二叉树），你得跑上 24 层楼梯累断腿；如果用哈希储物柜，虽然一步能拿到第 5001 本，可 5002 到 5020 散落在全馆各个角落没法按顺序拿。"
            "B+Tree 就像把指示牌改成超大路标牌：1 楼总牌指向 1000 个分区，2 楼分区牌指向 1000 个书架（路标牌上不摆书，才能写满 1000 个指引！），3 楼书架上把所有书按编号排好队还手拉手连成一条线——上 3 层楼找到 5001 号后，顺手往右一捋，5002 到 5020 一秒全拿齐！"
        ),
        "tinyExample": (
            "• 磁盘页大小：PostgreSQL 默认 **8KB**（MySQL InnoDB 16KB），每个内部节点可存约 **500–1,000 个 Key+指针（高扇出）**。\n"
            "• 树高对比（存 1,000 万行）：平衡二叉树高度 $\\log_2(10^7) \\approx$ **24 层**（最多 24 次磁盘 I/O）；B+Tree 高度仅 **3 层**（$1000^3 = 10$ 亿，顶多 3 次 I/O，且前 2 层常驻内存实测仅 **1 次磁盘 I/O**！）。\n"
            "• 对比普通 B-Tree：B-Tree 非叶子节点也塞整行数据，导致每页只能放 ~20 个 Key，树变高且范围查询要反复上下回溯。\n"
            "• 对比哈希表：Hash 点查 $O(1)$ 但完全打散顺序，**不支持 `>` / `<` / `BETWEEN` / `ORDER BY` / 前缀匹配**。"
        ),
        "coreTakeaways": [
            "**磁盘 I/O 是核心瓶颈**：磁盘随机读取慢于内存 4–5 个数量级，数据库索引第一目标就是**压低树高、减少磁盘页（Page）读取次数**。",
            "**B+Tree 两大核心特征**：① **非叶子节点只存 Key 和子页指针**，不存真实数据，最大化单页**扇出（Fan-out）**把树压到 3–4 层；② **所有数据/行指针全在叶子节点**，且叶子之间用**双向链表**相连，范围扫描与 `ORDER BY` 极快。",
            "**横评四大结构**：胜过**二叉树/红黑树**（树高 20+ 层磁盘 I/O 太多）、胜过**哈希表**（无序不支持范围与排序）、胜过**普通 B-Tree**（非叶存数据致扇出暴跌且范围扫需中序回溯）。",
            "**查询稳定性**：所有点查都必须落到叶子节点，每次路径长度恒定（$O(\\log_B N)$），延迟极其稳定可预测。",
        ],
        "deepSections": [
            {
                "title": "为什么内存中好用的哈希表和红黑树，放到数据库硬盘上就不灵了？",
                "body": "在纯内存数据结构课里，哈希表 $O(1)$、红黑树 $O(\\log_2 N)$ 都是王者；但数据库的主战场在**磁盘**（哪怕是 NVMe SSD，随机读页延迟也在几十微秒，比内存慢上百倍），且操作系统和数据库每次向磁盘读写的最小单位是一个**数据页（Page，Postgres 8KB / InnoDB 16KB）**。如果树太瘦高，查一条记录要随机跳 24 个磁盘页，延迟瞬间飙升；如果结构无序，一旦遇到 `WHERE created_at >= '2026-01-01' ORDER BY created_at` 就直接瘫痪。",
            },
            {
                "title": "核心机制：B+Tree 如何一举碾压哈希表、二叉树与普通 B-Tree？",
                "body": "B+Tree 是专为「按磁盘页局部性读写」量身打造的**多路平衡搜索树**，把每一项对比拆开看就秒懂它的统治地位：",
                "bullets": [
                    "**为什么优于二叉树 / 红黑树（高扇出矮树高）**：二叉树每个节点最多 2 个分支，存 1,000 万条数据树高 $\\log_2(10^7) \\approx 24$ 层，意味着最多 24 次随机磁盘 I/O；而 B+Tree 一个 8KB/16KB 页就能塞进 **500–1,000 个分支（高扇出 Fan-out）**，1,000 万甚至数亿行数据树高只有 **3 层**，根节点和中间层全部缓存在内存 Buffer Pool 里，查任意一条只需 **1 次磁盘 I/O**！",
                    "**为什么优于普通 B-Tree（内部节点不存数据 + 叶子双向链表）**：普通 B-Tree 的内部节点既存 Key 又存整行 Data，导致一个 8KB 页只能挤下十几个节点，**扇出骤降、树变高**；而且做范围查询时，B-Tree 必须在树上反复上下中序遍历。B+Tree 把**所有行数据/行指针全部下沉到叶子节点**，内部节点纯存 Key 和页指针（扇出拉满），并把**所有叶子节点串成有序双向链表**——查 `BETWEEN` 或 `ORDER BY` 只需定位起点，顺着链表顺序扫过去即可，且每条查询深度一致、耗时高度稳定！",
                    "**为什么优于哈希表（支持范围、排序与前缀匹配）**：哈希表通过 Hash 函数把 Key 彻底打散，只擅长 `=` 精确等值点查，完全无法支持 **`>`、`<`、`BETWEEN`、`ORDER BY`、`LIKE 'abc%'` 前缀查询和联合索引最左前缀**，且哈希冲突严重时还会退化，因此数据库默认索引永远首选 B+Tree（Hash 索引仅作极少数纯等值大字符串的补充）。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：用随机 UUIDv4 当主键引发频繁页分裂 & 误以为 PostgreSQL 和 MySQL 叶子存的东西一样",
                "body": "① **用完全随机的 UUIDv4 建 B+Tree 主键引发页分裂（Page Split）**：顺序自增 `BIGSERIAL` 或按时间递增的 **UUIDv7** 总是往 B+Tree 最右侧叶子页追加，页面紧凑；而完全随机的 **UUIDv4** 会随机插进中间已满的叶子页，频繁触发**页分裂**、产生大量页空洞（碎片）并大幅增加随机磁盘写！② **混淆 MySQL InnoDB 与 PostgreSQL 的叶子结构**：MySQL InnoDB 主键是**聚簇索引**（叶子直接存整行数据），而 **PostgreSQL 是堆表（Heap Table）结构**——包括主键在内的所有 B+Tree 索引叶子节点存的都是指向堆表物理位置的 **`ctid`（页号+行偏移）**，因此 PostgreSQL 任何索引（除非覆盖索引）都需要按 `ctid` 回堆表取数据。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `issues` 表用 `BIGSERIAL` 自增主键（顺序追加零页分裂）配合 `(repo, github_number)` 唯一 B+Tree 索引、`github_updated_at` B+Tree 索引，精准支撑「按仓库+编号毫秒点查」「按更新时间区间增量拉取」「按状态+时间倒序分页」三大高频查询，即使未来数据量从 5,800 条涨到千万级，树高也仅维持在 3–4 层。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "数据库默认索引为什么选用 B+Tree，而不是红黑树（平衡二叉树）或哈希表？",
                "keyPoints": ["磁盘按页读取需压低树高减少 I/O", "B+Tree 高扇出 3-4 层存千万级远矮于红黑树", "哈希表打散顺序不支持范围与排序查询", "B+Tree 叶子双向链表天然支持 BETWEEN 与 ORDER BY"],
                "a": "核心矛盾是**磁盘随机页 I/O 很慢**。红黑树每个节点只有 2 个分支，存千万级数据树高约 24 层，最坏要 24 次磁盘 I/O；而 B+Tree 单个 8KB/16KB 页能放上千个分支（**高扇出**），千万级数据树高仅 **3 层**。相比哈希表，虽然哈希等值点查是 $O(1)$，但它彻底打散了键序，完全无法支持 `>`、`<`、`BETWEEN`、`ORDER BY` 和前缀匹配；B+Tree 叶子节点串成**双向链表**，完美兼顾点查与范围排序。",
            },
            {
                "tier": "二面深挖",
                "q": "既然 B-Tree 也是多路平衡树，为什么数据库普遍选 **B+Tree** 而不选普通 **B-Tree**？",
                "keyPoints": ["B+Tree 非叶节点不存数据大幅提升单页扇出", "相同数据量下 B+Tree 更矮磁盘 I/O 更少", "叶子节点双向链表范围扫描无需上下回溯", "所有查询落到叶节点延迟更稳定"],
                "a": "主要有三点碾压优势：① **更高扇出更矮树高**：B+Tree 的非叶子节点只存 Key 和子页指针、不存数据，同样一个磁盘页能装下多得多的索引键，树更矮且中间层更容易全部常驻内存；② **范围扫描极快**：B+Tree 所有数据都在叶子节点并通过**双向链表**相连，查区间只需定位左边界后顺序遍历链表，而普通 B-Tree 要在树枝间反复中序上下回溯；③ **查询延迟稳定**：每次查找都走相同层数到叶子，不会忽快忽慢。",
            },
            {
                "tier": "三面工程",
                "q": "如果在一张高频写入的千万级大表上用完全随机的 `UUIDv4` 做 B+Tree 主键，会引发什么性能问题？另外 PostgreSQL 的 B+Tree 叶子节点和 MySQL InnoDB 有什么本质区别？",
                "keyPoints": ["随机 UUIDv4 破坏顺序追加导致频繁页分裂与碎片", "可用 BIGSERIAL 或时间有序 UUIDv7 替代", "InnoDB 主键为聚簇索引叶子存整行", "PostgreSQL 为堆表结构所有索引叶子存 ctid 物理指针"],
                "a": "随机 **`UUIDv4`** 无序插入 B+Tree 中间已满的叶子页，会引发高频**页分裂（Page Split）**、页面利用率暴跌（碎片膨胀）和大量随机写，工程上应改用 `BIGSERIAL` 或按时间单调递增的 **UUIDv7**。在存储架构上，MySQL InnoDB 的主键是**聚簇索引**（叶子直接存整行记录，二级索引叶子存主键值）；而 **PostgreSQL 采用堆表（Heap Table）**，所有 B+Tree 索引（含主键）的叶子节点存的都是指向堆表物理位置的 **`ctid`**（页号+槽位号）。",
            },
        ],
        "interviewStandard": [
            "数据库首选 B+Tree 是为了匹配磁盘按页读写特性：非叶节点只存 Key 与指针拉满单页扇出（千万级仅 3 层），数据全落叶子并串成双向链表，同时碾压红黑树的树高、哈希表的无序以及普通 B-Tree 的低扇出与回溯扫描。",
            "工程建主键时我会避开随机 UUIDv4 防止频繁页分裂，优先选用 `BIGSERIAL` 或时间有序 UUIDv7，并清楚区分 InnoDB 聚簇索引与 PostgreSQL 堆表 `ctid` 指针的底层差异。",
        ],
    },

    "2.3.2": {
        "readingMin": 8,
        "intuition": "联合索引 `(a, b, c)` 就像按「省 → 市 → 街道」排好序的通讯录：必须从最左边的「省」查起才能用上目录，一旦中间某个条件用了范围查询或函数变形，后面排好的顺序就断档失效；而把要查的列全包进索引（覆盖索引），连翻正文「回表」都省了！",
        "kidAnalogy": (
            "想象一本按「年级 → 班级 → 学号」排序的全校花名册目录（联合索引 `(grade, class, stu_no)`）："
            "• 查「初一 + 3 班」飞快，直接翻到初一再找 3 班；但如果只告诉你「找 3 班」不说几年级（跳过最左列），每个年级都有 3 班，目录完全帮不上忙，只能从头翻到尾！"
            "• 如果目录上只印了姓名没印电话，查完目录还得按页码去翻后面的详细档案页，这就叫「回表」；"
            "• 要是目录顺手把电话也印在旁边（覆盖索引），看完目录直接就能打电话，连档案页都不用翻！"
        ),
        "tinyExample": (
            "• 建联合索引 `CREATE INDEX idx_repo_state_upd ON issues (repo, state, github_updated_at DESC);`\n"
            "• **命中顺序**：`WHERE repo='pydantic' AND state='open' ORDER BY github_updated_at DESC` → 完美走索引且**免排序**！\n"
            "• **范围截断**：`WHERE repo='pydantic' AND github_number > 100 AND state='open'`（若索引是 `(repo, github_number, state)`）→ `github_number` 范围后 `state` 无序，无法精准定位。\n"
            "• **覆盖索引零回表**：`CREATE INDEX idx_cov ON issues (repo, state) INCLUDE (title)` → 只查 `title` 时触发 **`Index Only Scan`**，彻底省去回表！"
        ),
        "coreTakeaways": [
            "**最左前缀原则**：联合索引 `(a, b, c)` 内部先按 `a` 排、`a` 相同再按 `b` 排、`b` 相同再按 `c` 排；查询条件必须包含最左列 `a`（`WHERE` 里书写顺序无所谓，优化器会自动重排），遇到**范围查询（`>`/`<`/`BETWEEN`）会截断其右侧列的有序性**。",
            "**回表与覆盖索引**：普通二级索引叶子不含全部列，需按指针回到主表/堆表取剩余列即**回表**；若索引已包含查询所需全部列（或用 PG **`INCLUDE`** 附带非键列），就能走 **`Index Only Scan` 覆盖索引**彻底消灭回表。",
            "**六大经典索引失效场景**：① 索引列套**函数或算术运算**；② **隐式类型转换**；③ **`LIKE '%xxx'`** 左模糊；④ `OR` 两侧存在无索引列；⑤ 违反最左前缀跳过首列；⑥ **低选择性**（如命中率 > 20% 时优化器主动放弃索引改全表扫）。",
            "**联合索引列顺序设计铁律**：**等值过滤列放左边、区分度高的列放前面、范围/排序列放最右边**。",
        ],
        "deepSections": [
            {
                "title": "为什么表上明明建了索引，线上 SQL 跑起来还是慢成全表扫描？",
                "body": "面试和线上排障最常出现的一句话就是：「我明明给这个字段建了索引啊，怎么还是耗时 3 秒？」绝大多数时候不是数据库坏了，而是踩中了三大认知误区之一：① 建了 `(a, b, c)` 却只按 `b` 查；② 对索引列套了 `LOWER(title)` 或 `created_at + INTERVAL '1 day'` 破坏了 B+Tree 原值有序性；③ 过滤出的行数太多，每次回表随机读盘反倒比顺序全表扫更慢，优化器干脆主动放弃了索引。",
            },
            {
                "title": "核心机制：最左前缀、回表/覆盖索引与失效清单",
                "body": "把下面四条机制吃透，90% 的慢 SQL 调优一眼就能看穿：",
                "bullets": [
                    "**联合索引最左前缀原则**：索引 `(a, b, c)` 本质只建了一棵 B+Tree，排序规则是先比 `a`、相等比 `b`、再相等比 `c`。因此 `a` 全局有序，`b` 只在 `a` 确定时局部有序。查询条件写 `WHERE b=2 AND a=1` 完全命中（查询优化器会自动重排 `AND` 顺序）；但一旦写 **`WHERE a=1 AND b > 10 AND c=3`**，`b > 10` 范围内 `c` 是乱序的，索引定位到 `b` 就截止（不过数据库可通过索引下推/过滤减少回表）。",
                    "**回表与覆盖索引（Covering Index）**：通过普通索引查到目标行指针后再跳回数据页取 `SELECT` 所需其他列，这个额外随机 I/O 叫**回表**——MySQL InnoDB 是**聚簇索引**（二级索引叶子存主键，回表需再走一次主键 B+Tree），而 PostgreSQL 是**堆表（Heap Table）**（索引叶子直接存物理地址 `ctid`，一次随机跳堆表取整行）。如果把查询所需全部列放进索引（或在 PostgreSQL 中用 **`CREATE INDEX ... ON issues(repo, state) INCLUDE (title, github_number)`** 将展示列附在叶子上），就能走 **`Index Only Scan`（覆盖索引）**免去回表。需要注意 PostgreSQL 堆表的一个关键细节：PG 的 B+Tree 索引里**不存事务可见性信息（`xmin/xmax`）**，因此执行 `Index Only Scan` 时必须先查一张极小的 **Visibility Map（VM，可见性位图）**；如果对应堆页已被 **`VACUUM` / `Autovacuum`** 标记为「全页对所有事务可见（all-visible）」，就能实现 **`Heap Fetches: 0`** 彻底跳过堆表；否则仍需回堆表校验 MVCC 可见性！",
                    "**常见索引失效 6 大场景**：① **索引列参与函数/运算**（如 `WHERE LOWER(email) = 'a@b.com'`、`WHERE created_at + INTERVAL '7 day' < NOW()`、`WHERE id + 1 = 10`）——应把运算挪到常量侧（改为 `WHERE created_at < NOW() - INTERVAL '7 day'`），或建**表达式索引** `ON users(LOWER(email))`；② **隐式类型转换**（如给 `VARCHAR` 列传数字 `WHERE code = 123`）；③ **左模糊 `LIKE '%error%'`**（前导 `%` 无法按前缀定位，`LIKE 'prefix%'` 则可以走索引）；④ **`OR` 连接了未建索引的列**；⑤ **跳过联合索引最左列**；⑥ **过滤性极差（低选择性）**，比如 `state='closed'` 占了全表 85% 的行，优化器评估成本后直接弃用索引改全表扫描。",
                    "**联合索引建列黄金法则**：**等值条件列（`=` / `IN`）放左、范围条件（`>` / `BETWEEN`）或 `ORDER BY` 排序列放右**，同为等值列时把**区分度（基数/选择性）更高**的放前面，能用 1 个联合索引覆盖 3 种查询就绝不建 3 个冗余单列索引。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：给每个字段单独建单列索引 & 用 `SELECT *` 毁掉覆盖索引",
                "body": "① **把 5 个字段各建 1 个单列索引**：以为建得越多越快，结果多条件 `WHERE a=? AND b=?` 只能走其中一个单列索引（或开销更高的 BitmapAnd），不仅查得慢，还让每次 `INSERT/UPDATE` 都要同步维护 5 棵 B+Tree 拖垮写入！正确做法是按真实查询高频组合建 **1–2 个高复用联合索引**。② **随手写 `SELECT *` 彻底错失覆盖索引**：你明明建了 `(repo, state) INCLUDE (title)`，结果 ORM 默认 `SELECT *` 顺手把 20KB 的 `body` 大正文也拉了回来，直接把 `Index Only Scan` 逼退成海量回表！列表页接口务必按需只查需要的列。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 后台看板高频查询「指定仓库下 `open` 状态最新更新的 20 条 Issue 标题和编号」，我们在 `issues` 表建了复合覆盖索引 **`(repo, state, github_updated_at DESC) INCLUDE (github_number, title)`**：`repo` 和 `state` 两个等值列放最左，`github_updated_at DESC` 排序列放最右直接消除 `Sort` 算子，`INCLUDE` 顺带覆盖展示字段，列表页实测稳定走 `Index Only Scan` 亚毫秒返回。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "建了联合索引 `(a, b, c)`，请问 `WHERE b=2 AND a=1` 和 `WHERE a=1 AND b>5 AND c=3` 分别能用到索引的哪些列？为什么？",
                "keyPoints": ["优化器会重排 AND 顺序故 b=2 AND a=1 命中 (a,b)", "最左前缀按 (a, b, c) 字典序排列", "范围条件 b>5 会截断右侧列 c 的有序性", "故后者索引定位只用到 (a,b)，c 仅作过滤"],
                "a": "第一条 `WHERE b=2 AND a=1` 可以完整用到 `(a, b)`，因为 SQL 优化器会自动重排 `AND` 条件的顺序满足最左前缀。第二条 `WHERE a=1 AND b>5 AND c=3` 只能用索引有序定位到 `(a, b)`——因为在 `b > 5` 这个区间里，`c` 的值并不是全局有序的，发生**范围截断**；不过数据库仍可直接在索引叶子上顺手过滤 `c=3`（减少回表），只是无法靠 B+Tree 二分跳转。",
            },
            {
                "tier": "二面深挖",
                "q": "什么是「回表」？什么是「覆盖索引」？PostgreSQL 的 `INCLUDE` 语法有什么独特好处？",
                "keyPoints": ["回表指查完二级索引再按指针回主表/堆表取其余列", "覆盖索引包含查询全部列走 Index Only Scan 零回表", "PG INCLUDE 将非键展示列仅存于叶子不占内部页空间", "SELECT * 会破坏覆盖索引触发回表"],
                "a": "**回表**是指二级索引叶子只存了索引列和行指针，为了拿到 `SELECT` 里的其他列必须再随机跳回主表/堆表读数据。如果索引本身已经包含了查询所需的全部列，就能直接走 **`Index Only Scan`（覆盖索引）**免去回表（但写 `SELECT *` 会破坏它）。PostgreSQL 的 **`INCLUDE (col)`** 特别巧妙：它把只需要展示、不参与搜索排序的列只附在**叶子节点**上，不塞进非叶节点，从而在不降低树扇出的前提下白嫖覆盖索引！",
            },
            {
                "tier": "三面工程",
                "q": "线上有一条 `WHERE LOWER(email) = 'a@b.com'` 或 `WHERE created_at + INTERVAL '7 day' < NOW()` 导致索引失效，怎么改写？设计联合索引列顺序的通用原则是什么？",
                "keyPoints": ["禁止对索引列套函数或算术运算", "把时间运算挪到等号右侧常量侧", "大小写不敏感查询可建表达式索引 LOWER(email)", "联合索引等值高区分度放左、范围与排序放右"],
                "a": "对时间算术，只需把计算挪到常量侧改成 `WHERE created_at < NOW() - INTERVAL '7 day'` 立刻恢复走索引；对必须不区分大小写的 `LOWER(email)`，可在 PostgreSQL 上直接建**表达式索引** `CREATE INDEX ON users (LOWER(email))`。设计联合索引列顺序的铁律是：**等值过滤列放最左（同为等值时高区分度优先），范围过滤或 `ORDER BY` 排序列放最右**，同时避免盲目给每个字段建冗余单列索引。",
            },
        ],
        "interviewStandard": [
            "联合索引遵循最左前缀原则：设计时把等值高区分度列放左、范围和排序列放右；日常排查慢查询重点避开索引列套函数、隐式类型转换、左模糊 `%xxx` 及低选择性导致的索引失效。",
            "列表查询坚决避免 `SELECT *`，优先利用覆盖索引（PostgreSQL 可配合 `INCLUDE` 附带展示列）触发 `Index Only Scan` 彻底消除回表随机 I/O。",
        ],
    },

    "2.3.3": {
        "readingMin": 8,
        "intuition": "事务 ACID 是数据库守住「钱不错、账不乱」的四条铁规，而四种隔离级别就是你在「并发速度」和「多用户同时读写会不会互相看见半成品」之间调节的 4 档安全旋钮。",
        "kidAnalogy": (
            "假设你在银行给朋友转 100 块钱（事务）：你卡里扣 100、朋友卡里加 100 必须绑在一起「要么全成、要么全撤」（原子性），总钱数不变（一致性），转完哪怕银行停电钱也不能飞了（持久性）。"
            "如果转到一半时，旁边有三个查账员同时凑过来看账本，就可能出三种搞笑乌龙："
            "① 看到你刚扣完但马上又反悔撤销的假数字（**脏读**）；"
            "② 同一张查账单里，第 1 分钟看余额是 500、第 2 分钟再看变成 400 前后打架（**不可重复读**）；"
            "③ 刚数完今天有 5 笔账，一眨眼凭空多出第 6 笔账（**幻读**）——调高隔离级别就是给查账员发「定格照片」，但档位越高排队也越久！"
        ),
        "tinyExample": (
            "• **ACID 四要素**：A 原子性（Undo/回滚）、C 一致性（约束+业务守恒）、I 隔离性（MVCC+锁）、D 持久性（**WAL 预写日志**落盘）。\n"
            "• **四大隔离级别递进**：`Read Uncommitted`（全不管）→ **`Read Committed`**（防脏读，**PostgreSQL 默认**）→ **`Repeatable Read`**（防不可重复读，PG 下通过 MVCC 快照也几乎杜绝幻读）→ `Serializable`（防写偏斜，彻底串行化）。\n"
            "• **关键差异**：MySQL InnoDB 默认 **`Repeatable Read`**（靠 MVCC + Next-Key Lock 间隙锁）；**PostgreSQL 默认 `Read Committed`**，且 PG 中 `Read Uncommitted` 实际按 `Read Committed` 执行（**绝不发生脏读**）！\n"
            "• **经典陷阱**：`Repeatable Read` 仍防不住**写偏斜（Write Skew）**，需要 `SELECT ... FOR UPDATE` 或 `Serializable`。"
        ),
        "coreTakeaways": [
            "**ACID 底层支柱**：**原子性（Atomicity）**全成或全滚、**一致性（Consistency）**满足约束与守恒、**隔离性（Isolation）**靠 **MVCC + 锁**实现、**持久性（Durability）**靠 **WAL（Write-Ahead Logging）**顺序刷盘保障。",
            "**三大并发读异常**：**脏读**（读到未提交数据）、**不可重复读**（同事务两次读同一行值变了，侧重 `UPDATE/DELETE`）、**幻读**（同事务两次按条件查行数变了，侧重 `INSERT`）。",
            "**PostgreSQL 隔离级别真相**：默认 **`Read Committed`**（每条语句拍新快照）；**`Repeatable Read`**（整个事务共用第一条语句的 **MVCC 快照**，因此 PG 的 RR 也不会出现普通幻读，但并发改同一行会直接抛序列化冲突错误）；**`Serializable`** 使用 **SSI（可串行化快照隔离）**彻底消灭**写偏斜（Write Skew）**。",
            "**并发更新防丢失更新**：在默认 `Read Committed` 下做「先读余额/配额再扣减」必须用**原子 SQL（`SET quota = quota - 1 WHERE quota > 0`）**、**悲观锁 `SELECT ... FOR UPDATE`** 或**乐观锁版本号**。",
        ],
        "deepSections": [
            {
                "title": "为什么多用户并发读写数据库时，不配好事务隔离会悄悄算错账？",
                "body": "单人单线程操作数据库永远天下太平；但线上每秒几十个请求同时读写同一张表，如果不加隔离控制，就会出现诡异 Bug：任务状态刚改到一半还没提交就被另一个 Worker 读走（脏读）；后台对账脚本上半段算出总额 1000、下半段明细加起来却是 1200（不可重复读/幻读）；两个并发请求同时读到剩余配额 `1`，各自减一写回 `0`，结果放行了两次请求（**丢失更新 / 写偏斜**）！",
            },
            {
                "title": "核心机制：ACID、三大读异常与四级隔离在 PostgreSQL 的真实行为",
                "body": "死记硬背 SQL 标准表格很容易在面试被追问「PostgreSQL 和 MySQL 到底哪不一样」问懵，必须结合引擎实现吃透：",
                "bullets": [
                    "**ACID 与 WAL 预写日志**：**A（原子性）**保证事务内多条 SQL 要么全部生效要么全部回滚；**C（一致性）**是最终目的（结合主键/外键/唯一/Check 约束与业务规则）；**I（隔离性）**靠 **MVCC（多版本并发控制）**让读不阻塞写、写不阻塞读，配合行锁解决写写冲突；**D（持久性）**靠 **WAL（Write-Ahead Log）**——提交前先把变更顺序追加写进磁盘日志文件，哪怕瞬间断电，重启重放 WAL 也能 100% 找回已提交数据。",
                    "**三大并发读现象**：① **脏读（Dirty Read）**：事务 A 读到了事务 B **尚未 `COMMIT`** 的数据，若 B 随后 `ROLLBACK`，A 拿到的是从未存在过的幽灵数据；② **不可重复读（Non-Repeatable Read）**：事务 A 内前后两次读同一行，中途被已提交的事务 B `UPDATE` 了，两次结果不一致；③ **幻读（Phantom Read）**：事务 A 内前后两次按 `WHERE` 范围查询，中途被事务 B `INSERT` 了满足条件的新行，第二次凭空多出「幻影行」。",
                    "**四种隔离级别（含 PG 特有机制）**：① **`Read Uncommitted`**：标准允许脏读，但 **PostgreSQL 底层直接升级为 `Read Committed`，永远不会脏读**；② **`Read Committed`（PG 默认，对比 MySQL `InnoDB` 默认 `Repeatable Read`）**：只能读已提交数据，**每条 SQL 语句开始时获取最新 MVCC 快照**（杜绝脏读，但允许不可重复读和幻读）；③ **`Repeatable Read`**：**整个事务开始时只拍一次 MVCC 快照**，不仅杜绝不可重复读，在 PG 里也直接顺带屏蔽了幻读！但如果两个 RR 事务并发改同一行，后者会直接报错 `could not serialize access due to concurrent update` 需业务重试；④ **`Serializable`**：最高级别，PostgreSQL 并非粗暴全表加锁，而是用 **SSI（Serializable Snapshot Isolation）**检测读写依赖环，连 **`Repeatable Read` 防不住的「写偏斜（Write Skew）」**也能彻底拦截。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：在 `Read Committed` 下「先查后改」造成超卖/超额 & 拿长事务死锁拖垮库",
                "body": "① **先 `SELECT` 到 Python 内存再算完 `UPDATE` 导致丢失更新（Lost Update）**：比如限流配额表还剩 1 次，两个请求在默认的 `Read Committed` 下同时 `SELECT` 都看到 `1`，各自在 Python 里算出 `1 - 1 = 0` 再 `UPDATE SET remain = 0`，结果扣了一次却放行了两回！解法：优先用**单条原子 SQL** `UPDATE quotas SET remain = remain - 1 WHERE user_id = $1 AND remain > 0 RETURNING remain`，或者加行级排他锁 **`SELECT ... FOR UPDATE`**，或者加 **`version` 乐观锁（CAS 更新失败重试）**。② **大事务内交叉顺序锁两行引发死锁（Deadlock）**：事务 1 先锁行 A 再锁行 B，事务 2 先锁行 B 再锁行 A——约定**所有多行加锁一律按主键 `id` 升序锁定**即可从根源消灭死锁。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 运行在 PostgreSQL 默认的 `Read Committed` 隔离级别上：同步 `issues` 与 `issue_signals` 放在同一个原子事务里，确保不会出现「有 Issue 没信号」的半成品；多个 ARQ Worker 并发抢领 `triage_jobs` 任务或扣减每日 LLM 预算配额时，绝不「先查再改」，而是使用 **`UPDATE ... WHERE status = 'pending'` 原子状态机**或 **`SELECT ... FOR UPDATE SKIP LOCKED`**，既保零并发超额，又维持极高吞吐。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "请用自己的话讲清楚事务 ACID 的含义，以及脏读、不可重复读、幻读三者的区别。",
                "keyPoints": ["ACID 原子性/一致性/隔离性/持久性(WAL)", "脏读：读到未提交数据", "不可重复读：同事务两次读同一行值被修改", "幻读：同事务两次范围查询凭空多出/少了行"],
                "a": "**ACID** 分别是原子性（全成或全回滚）、一致性（满足约束与业务守恒）、隔离性（并发互不干扰，靠 MVCC+锁）和持久性（提交后靠 **WAL 预写日志**落盘不丢）。三大读异常递进：**脏读**是读到别人还没 `COMMIT` 的草稿数据；**不可重复读**是同一事务里两次读同一条记录，中途被别人提交 `UPDATE` 导致值变了；**幻读**是同一事务里两次按范围条件查，中途被别人提交 `INSERT` 了新行导致总行数凭空变化。",
            },
            {
                "tier": "二面深挖",
                "q": "PostgreSQL 和 MySQL InnoDB 的默认隔离级别分别是什么？PostgreSQL 在 `Repeatable Read` 下还会发生幻读吗？那为什么还需要 `Serializable`？",
                "keyPoints": ["PG 默认 Read Committed，InnoDB 默认 Repeatable Read", "PG 的 RR 整个事务共用单一 MVCC 快照已屏蔽普通幻读", "RR 仍防不住跨行约束的写偏斜 Write Skew", "PG Serializable 通过 SSI 检测依赖环拦截写偏斜"],
                "a": "**PostgreSQL 默认 `Read Committed`**（每条语句新拍快照），**MySQL InnoDB 默认 `Repeatable Read`**。在 PostgreSQL 中，开启 `Repeatable Read` 后整个事务共用第一条语句的 **MVCC 快照**，因此普通意义上的幻读已经被屏蔽了；但它仍然防不住**写偏斜（Write Skew）**——例如规定「至少留 1 名值班医生」，A 和 B 同时看到 2 人在岗，各自把自己的状态改成休假并提交，互不改同一行却双双破坏全局约束。这时就需要 **`Serializable`（底层 SSI 可串行化快照隔离）**检测读写环并回滚其中一方。",
            },
            {
                "tier": "三面工程",
                "q": "在 PostgreSQL 默认的 `Read Committed` 下，怎么防止两个并发请求同时扣除同一个用户的「每日 LLM 调用配额」造成超扣（丢失更新）？",
                "keyPoints": ["单条原子条件更新 UPDATE ... WHERE remain > 0", "悲观锁 SELECT ... FOR UPDATE 串行化该行", "乐观锁加 version 列 CAS 更新失败重试", "多行加锁按主键升序避免死锁"],
                "a": "千万不能先 `SELECT` 到 Python 算完再 `UPDATE`！工程上有三种成熟方案：① **首选单条原子 SQL**：`UPDATE quotas SET remain = remain - 1 WHERE user_id = $1 AND remain > 0 RETURNING remain`，靠数据库行锁一步完成校验与扣减；② 涉及多表复杂逻辑时用**悲观锁 `SELECT ... FOR UPDATE`** 锁住该用户行直到提交（多行加锁务必按 `id` 升序防死锁）；③ 读多写少长流程可用 **`version` 乐观锁** `WHERE id = $1 AND version = $2`，受影响行数为 0 则重试。",
            },
        ],
        "interviewStandard": [
            "事务靠 ACID 兜底正确性（持久性依赖 WAL、隔离性依赖 MVCC 与锁），PostgreSQL 默认 `Read Committed`（无脏读），`Repeatable Read` 基于事务级快照屏蔽不可重复读与普通幻读，`Serializable` 通过 SSI 防写偏斜。",
            "生产高并发扣配额或抢任务时，我坚持用单条原子条件 `UPDATE`、`SELECT ... FOR UPDATE SKIP LOCKED` 或乐观锁版本号消除丢失更新，严禁在应用内存里先查后改。",
        ],
    },

    "2.3.4": {
        "readingMin": 7,
        "intuition": "`EXPLAIN ANALYZE` 就是 SQL 的「医院 CT 拍片仪」：别凭感觉猜哪句 SQL 慢，一拍片就能看清数据库到底是走高速索引（`Index Scan`）还是傻傻扫全表（`Seq Scan`），以及每一步到底花了多少毫秒、读了多少磁盘页。",
        "kidAnalogy": (
            "假如妈妈让你去超市买 3 样东西，结果你花了 40 分钟才回来，妈妈肯定想知道时间到底花哪儿了。"
            "普通 `EXPLAIN` 就像出发前你拍胸脯估算的计划表（可能估不准）；"
            "而 `EXPLAIN (ANALYZE, BUFFERS)` 就像在你头上戴了一台运动相机真实跑完一趟并打印全程账单："
            "「找牛奶没看指示牌，把 20 条货架全逛了一遍（`Seq Scan`，花了 35 分钟）；结账走了自助通道（`Index Scan`，花了 1 分钟）！」——病根一秒现原形！"
        ),
        "tinyExample": (
            "• 最强诊断命令：`EXPLAIN (ANALYZE, BUFFERS) SELECT id, title FROM issues WHERE repo='pydantic' AND state='open' LIMIT 20;`\n"
            "• 读懂一行计划：`Index Scan using idx_repo_state on issues (cost=0.29..12.40 rows=18 width=64) (actual time=0.04..0.11 rows=20 loops=1)`。\n"
            "• **核心对照**：`Seq Scan` 扫完 5,800 行耗时 **14.2 ms**、`Buffers: shared read=310`；建索引走 `Index Only Scan` 耗时 **0.18 ms**、`Buffers: shared hit=4`（提速 **78 倍**！）。\n"
            "• 危险写 SQL 避雷：`EXPLAIN ANALYZE` 会**真实执行**语句！诊断 `DELETE/UPDATE` 务必包在 `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` 里！"
        ),
        "coreTakeaways": [
            "**`EXPLAIN` vs `EXPLAIN (ANALYZE, BUFFERS)`**：前者仅靠统计信息估算不真执行；后者**真实执行 SQL** 并给出真实耗时（`actual time`）、真实行数与 **`Buffers`（`shared hit` 内存命中 vs `shared read` 磁盘读取）**。",
            "**区分四大扫描算子**：**`Seq Scan`**（顺序全表扫）、**`Index Scan`**（查索引+回堆表）、**`Index Only Scan`**（覆盖索引免回表）、**`Bitmap Index Scan + Bitmap Heap Scan`**（先在位图汇总页号再顺序批量读堆表，介于全表与普通索引之间）。",
            "**抓出过时统计信息**：对比 **`rows`（预估行数）与 `actual rows`（实际行数）**——如果相差十倍甚至百倍，说明表统计信息陈旧，需运行 **`ANALYZE table_name`** 刷新直方图。",
            "**生产安全红线**：`EXPLAIN ANALYZE` 会真实修改数据，分析 `INSERT/UPDATE/DELETE` 必须包裹在 **`BEGIN ... ROLLBACK`** 事务中！",
        ],
        "deepSections": [
            {
                "title": "为什么绝不能靠「肉眼看 SQL」猜性能，必须用 `EXPLAIN (ANALYZE, BUFFERS)`？",
                "body": "同一条 SQL 在测试环境 100 条数据时 1 毫秒返回，上线遇到 100 万条数据可能突然飙到 8 秒；甚至表上明明有索引，查询优化器也可能因为表太小、过滤比例太高或统计信息过期而偷偷退回 `Seq Scan`。不看执行计划直接盲目加索引，就像不拍片直接动手术——越改越慢、索引越堆越臃肿。",
            },
            {
                "title": "核心机制：读懂执行计划树的 4 个算子与 4 项硬指标",
                "body": "PostgreSQL 执行计划是一棵**由内向外、自底向上执行**的算子树，重点盯死四个扫描算子和四个数值：",
                "bullets": [
                    "**四大核心扫描方式**：① **`Seq Scan`**（全表顺序扫描，适合小表或返回超过 20% 行的查询，大表点查出现它就是头号警报）；② **`Index Scan`**（走 B+Tree 定位后逐行回堆表取数据，适合高选择性小结果集）；③ **`Index Only Scan`**（覆盖索引，连堆表都不回读，配合 `Heap Fetches: 0` 达到极致性能）；④ **`Bitmap Index Scan → Bitmap Heap Scan`**（命中几百到几千行时，先扫描索引把目标物理页号标成内存位图并排序，再**按页号顺序批量读堆表**，化随机 I/O 为顺序 I/O！）。",
                    "**`cost` vs `actual time` 与 `loops`**：`cost=启动成本..总成本` 是规划器算出的无量纲相对估算值；**`actual time=首行耗时..末行耗时`（单位毫秒）** 才是真实执行时间，注意若 **`loops > 1`**（例如嵌套循环 `Nested Loop` 内层），该节点真实总耗时等于 `actual time × loops`！",
                    "**预估 `rows` vs 实际 `actual rows`**：规划器全靠 `pg_statistic` 里的抽样直方图决定走索引还是全表扫。如果执行计划里预估 `rows=10` 而实际 `rows=50000`，说明统计信息严重失真，立刻执行 **`ANALYZE table_name`** 更新统计信息往往就能药到病除。",
                    "**`BUFFERS`（`shared hit` vs `shared read`）**：加上 `BUFFERS` 参数后能直接看到 I/O 真相——`shared hit` 是命中共享内存缓存的 8KB 页数，**`shared read`** 是被迫读磁盘的页数。很多时候一条 SQL 首次跑 80ms、二次跑 1ms 只是因为缓存热了，看 `Buffers` 总页数才是衡量 SQL 真实工作量的金标准！",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：对写语句直接跑 `EXPLAIN ANALYZE` 误删生产数据 & 看见 `Seq Scan` 就盲目恐慌",
                "body": "① **直接在生产库跑 `EXPLAIN ANALYZE DELETE FROM ...`**：`EXPLAIN ANALYZE` 为了测真实耗时，会**真刀真枪把 `DELETE/UPDATE` 执行下去**！分析写 SQL 必须永远套 **`BEGIN; EXPLAIN (ANALYZE, BUFFERS) DELETE ...; ROLLBACK;`**！② **小表或宽过滤看见 `Seq Scan` 就硬逼着走索引**：如果表总共只有 200 行（只占 3 个磁盘页），或者 `WHERE state='closed'` 命中了全表 85% 的数据，顺序读 3 页比「先走索引再随机回表」快得多，此时优化器选 `Seq Scan` 反而是最聪明的！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "在 IssueLens W02–W03 调优阶段，我们对 `issues` 的列表分页、增量同步查询、全文 GIN 检索和向量检索全部执行了 `EXPLAIN (ANALYZE, BUFFERS)` 留档对比：清晰验证了加复合覆盖索引后从 `Seq Scan (14ms, 310 pages)` 降为 `Index Only Scan (0.18ms, 4 pages)`，也通过对比实测证明了 5.8k 行规模下部分高命中率查询 `Bitmap Heap Scan` 与精确扫的真实开销。",
            },
        ],
        "codeDiff": {
            "title": "只看 EXPLAIN / 裸跑 EXPLAIN ANALYZE DELETE vs BEGIN + EXPLAIN (ANALYZE, BUFFERS) + ROLLBACK",
            "lang": "sql",
            "badTitle": "裸跑 EXPLAIN 只看估测，或直接 EXPLAIN ANALYZE DELETE 误删线上数据",
            "badCode": "-- 坑 1：只跑 EXPLAIN，看不到真实耗时、loops 放大与 Buffers 磁盘页读量\nEXPLAIN SELECT id, title FROM issues WHERE repo = 'pydantic' AND state = 'open';\n\n-- 坑 2：直接对写语句跑 EXPLAIN ANALYZE -> 会真实把历史任务全部删光并提交！\nEXPLAIN ANALYZE DELETE FROM triage_jobs WHERE status = 'failed';",
            "badWhy": "普通 EXPLAIN 依赖可能过期的统计信息估算，无法暴露真实 I/O 与 loops 乘积；对 DELETE/UPDATE 裸跑 EXPLAIN ANALYZE 会真刀真枪修改生产数据。",
            "goodTitle": "用 EXPLAIN (ANALYZE, BUFFERS) 看真实页读 + 写语句强制套 BEGIN...ROLLBACK",
            "goodCode": "-- 1. 读诊断：加 (ANALYZE, BUFFERS) 核对 actual time × loops 与 shared hit/read\nEXPLAIN (ANALYZE, BUFFERS)\nSELECT id, title FROM issues WHERE repo = 'pydantic' AND state = 'open' LIMIT 20;\n-- 重点盯：Index Only Scan / Heap Fetches: 0 / Buffers: shared hit=4 read=0 / rows≈actual rows\n\n-- 2. 写诊断安全红线：永远包在事务里，看完真实计划立刻 ROLLBACK！\nBEGIN;\nEXPLAIN (ANALYZE, BUFFERS) DELETE FROM triage_jobs WHERE status = 'failed';\nROLLBACK;",
            "goodWhy": "BUFFERS 揭示真实的内存命中（shared hit）与磁盘读（shared read）页数，actual time × loops 精准揪出热点节点；BEGIN...ROLLBACK 保证诊断写语句 100% 零副作用。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`EXPLAIN` 和 `EXPLAIN (ANALYZE, BUFFERS)` 有什么区别？线上排查慢 SQL 时重点看执行计划里的哪些字段？",
                "keyPoints": ["EXPLAIN 只估算不执行，EXPLAIN ANALYZE 真实执行", "重点看扫描方式（Seq/Index/Index Only/Bitmap Scan）", "对比预估 rows 与实际 actual rows 及 loops 乘积", "看 Buffers 的 shared hit 与 shared read 衡量真实 I/O"],
                "a": "`EXPLAIN` 只基于统计信息估算计划，不真正跑 SQL；**`EXPLAIN (ANALYZE, BUFFERS)`** 会真实执行并返回实际耗时和磁盘/内存页读写量。看计划重点盯四处：① 扫描算子是不是意外退成了 **`Seq Scan`**；② **`actual time × loops`** 揪出真正最耗时的节点；③ **预估 `rows` 和实际 `actual rows`** 是否严重偏差（偏太多说明该跑 `ANALYZE`）；④ **`Buffers`** 里的 `shared hit / shared read` 总读取页数。",
            },
            {
                "tier": "二面深挖",
                "q": "执行计划里经常看到 `Index Scan`、`Index Only Scan` 和 `Bitmap Heap Scan` 三种走索引的方式，它们有什么区别？数据库什么时候会选 `Bitmap Heap Scan`？",
                "keyPoints": ["Index Scan 查索引后逐行随机回堆表", "Index Only Scan 覆盖索引无需回堆表", "Bitmap Scan 先扫索引建页位图再顺序批量读堆表", "中等结果集（几百至数千行）时用 Bitmap 化随机 I/O 为顺序 I/O"],
                "a": "**`Index Scan`** 是读一条索引项立刻随机回一次堆表，结果极少（几十行）时最快；**`Index Only Scan`** 是覆盖索引直接返回，完全免回表最快；当命中行数处于中等规模（比如几百到几千行，占表 1%–15%）时，逐行随机回表 I/O 太碎，PostgreSQL 就会自动选用 **`Bitmap Index Scan + Bitmap Heap Scan`**——先一口气扫索引把命中的物理页号标记在内存位图里并排好序，再按物理页顺序批量读堆表，把随机读变成顺序读！",
            },
            {
                "tier": "三面工程",
                "q": "线上发现一条大表查询明明有合适索引，执行计划却走了 `Seq Scan`，可能有哪些原因？如果要用 `EXPLAIN ANALYZE` 诊断一条慢 `DELETE` 语句，怎么确保不误删数据？",
                "keyPoints": ["过滤选择性过低（命中率高）致优化器选全表扫", "表统计信息过时导致预估行数失真需跑 ANALYZE", "索引列被函数包裹或类型隐式转换导致失效", "写语句必须包在 BEGIN ... ROLLBACK 中执行 EXPLAIN ANALYZE"],
                "a": "有索引却走 `Seq Scan` 常见三大原因：① 条件过滤性太差（例如命中全表 30%+ 行），顺序扫比随机回表更便宜；② 表刚大批量写入后统计信息陈旧，预估行数严重偏离实际，执行 **`ANALYZE table_name`** 刷新统计信息即可恢复；③ SQL 写法触发了索引失效（列套函数、左模糊等）。诊断 `DELETE/UPDATE` 时，因为 `EXPLAIN ANALYZE` 会**真实执行变更**，必须严格包在 **`BEGIN; EXPLAIN (ANALYZE, BUFFERS) DELETE ...; ROLLBACK;`** 里，看完计划立刻回滚！",
            },
        ],
        "interviewStandard": [
            "排查慢 SQL 我第一时间用 `EXPLAIN (ANALYZE, BUFFERS)` 看真实执行计划，重点核查扫描算子（`Seq / Index / Index Only / Bitmap Scan`）、`actual time × loops`、预估与实际 `rows` 偏差以及 `Buffers` 读写页数。",
            "如果预估行数严重失真会先执行 `ANALYZE` 更新统计信息；诊断 `UPDATE/DELETE` 写语句时一定严格包裹在 `BEGIN ... ROLLBACK` 中防止误改生产数据。",
        ],
    },

    "2.3.5": {
        "readingMin": 9,
        "intuition": "80% 的后端与数仓手写 SQL 面试题，本质都是把「**`JOIN` 关联 + `GROUP BY / HAVING` 聚合 + 窗口函数 `ROW_NUMBER()` 分组 Top-N**」这三把瑞士军刀组合起来用，拿本地真实的 `issues` 和 `issue_signals` 表写透就能闭眼 AC！",
        "kidAnalogy": (
            "假如你要帮学校从全校成绩单里做统计，手里有三件神器："
            "① **`LEFT JOIN`**：把「学生花名册」和「获奖表」按学号拼在一起，没获过奖的同学也要留着（右边空着），绝不能顺手把人家踢出名册；"
            "② **`GROUP BY + HAVING`**：先按班级分组算平均分，再把「平均分不到 80 分的班」挑出来；"
            "③ **窗口函数 `ROW_NUMBER() OVER (PARTITION BY 班级 ORDER BY 成绩 DESC)`**：不用把全班揉成一行，而是在保留每个同学明细的同时，在班内自动排好第 1、第 2、第 3 名，轻松筛出「每个班前三名」！"
        ),
        "tinyExample": (
            "• **逻辑执行顺序**：`FROM/JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT`（含窗口函数）→ `ORDER BY` → `LIMIT`。\n"
            "• **分组 Top-N 模板**：`WITH r AS (SELECT repo, github_number, comments_count, ROW_NUMBER() OVER (PARTITION BY repo ORDER BY comments_count DESC) AS rn FROM issues) SELECT * FROM r WHERE rn <= 3;`\n"
            "• **反直觉 `LEFT JOIN` 坑**：想留住无信号 Issue 时，右表过滤必须放 **`ON`**（`LEFT JOIN issue_signals s ON i.id = s.issue_id AND s.pydantic_version = '2.9'`），放 `WHERE` 会退化成 `INNER JOIN`！\n"
            "• **`GROUP BY + HAVING` 模板**：找报错超过 20 次的异常类：`SELECT exc, COUNT(*) cnt FROM ... GROUP BY exc HAVING COUNT(*) > 20 ORDER BY cnt DESC;`。"
        ),
        "coreTakeaways": [
            "**SQL 逻辑执行顺序**：`FROM/JOIN` → **`WHERE`（分组前筛行）** → `GROUP BY` → **`HAVING`（分组后筛组）** → `SELECT` / **窗口函数** → `ORDER BY` → `LIMIT`（因此 `WHERE` 中不能直接引用窗口函数或聚合别名，需用 **CTE `WITH`** 套一层！）。",
            "**`LEFT JOIN` 条件放置铁律**：右表过滤条件写在 **`ON`** 里才会保留左表未匹配行；写在 **`WHERE`** 里（除 `IS NULL` 判空反查外）会把右表 `NULL` 行全滤掉，导致退化成 **`INNER JOIN`**！",
            "**三大排名窗口函数区别**：并列成绩 `100, 100, 90` 时，**`ROW_NUMBER()`** 给 `1, 2, 3`（严格取前 N 行）；**`RANK()`** 给 `1, 1, 3`（并列跳号）；**`DENSE_RANK()`** 给 `1, 1, 2`（并列不跳号）。",
            "**`COUNT(*)` vs `COUNT(col)` 与高频真题模式**：`COUNT(*)` 统计含 `NULL` 的所有行，`COUNT(col)` 忽略 `NULL`；搭配条件聚合 `COUNT(*) FILTER (WHERE ...)`、自连接与 `LAG/LEAD` 覆盖绝大多数面试真题。",
        ],
        "deepSections": [
            {
                "title": "为什么平时 ORM 写得很溜，一到面试白板手写分组 Top-N 和复杂 `LEFT JOIN` 就卡壳？",
                "body": "日常业务 80% 都是简单的单表增删改查，ORM 帮我们藏掉了底层的 SQL 集合思维；可一到面试现场，面试官最爱直接丢给你两张表（比如 `issues` 和 `issue_signals` / `triage_jobs`），让你 5 分钟手写「每个版本评论数最高的 Top-3 Issue」「找出有 Issue 但还没提取过信号的记录」「统计近 7 天失败率超过 10% 的分诊模式」。只要摸清 SQL 执行顺序和 4 套标准模板，这类题全部是送分题。",
            },
            {
                "title": "核心机制：4 套必背高频 SQL 模式与底层逻辑顺序",
                "body": "牢记 **`FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT/窗口函数 → ORDER BY → LIMIT`**，四大高频考点全能从这条执行链直接推导出来：",
                "bullets": [
                    "**① `LEFT JOIN` 与 `ON` vs `WHERE` 的生死线**：`LEFT JOIN` 会先把左表每行与右表按 `ON` 条件匹配，配不上的右表列填 `NULL` 保留下来。如果你把右表条件 `s.pydantic_version = '2.9'` 错写到 `WHERE` 里，执行 `WHERE` 时 `NULL = '2.9'` 不成立，刚才好不容易保住的左表行全被杀掉了（静默退化成 **`INNER JOIN`**）！反之，要查「左表有、右表没有」（如未提取信号的 Issue），正是利用 **`LEFT JOIN ... WHERE s.issue_id IS NULL`**（或 `NOT EXISTS`）。",
                    "**② `WHERE` vs `HAVING` 与条件聚合**：`WHERE` 在分组**前**剔除原始行（减少分组计算量，且可走索引，不能写 `COUNT/SUM`）；**`HAVING`** 在 `GROUP BY` 分组**后**过滤聚合结果（如 `HAVING COUNT(*) >= 10`）。在 PostgreSQL 里算多维指标（如同时算总任务数与失败数），推荐用优雅的条件聚合 **`COUNT(*) FILTER (WHERE status = 'failed')`**（标准 SQL 用 `SUM(CASE WHEN ... THEN 1 ELSE 0 END)`）。",
                    "**③ 窗口函数 `ROW_NUMBER()` / `RANK()` / `DENSE_RANK()` 分组 Top-N**：`GROUP BY` 会把多行压成一行导致丢明细，而窗口函数 `OVER (PARTITION BY 分组列 ORDER BY 排序列 DESC)` **既保留原始每一行，又能在组内编号/累加/取前一行（`LAG`）**！因为窗口函数在 `WHERE` 之后执行，筛「每组前 N 名」必须包一层 **CTE (`WITH ranked AS (...) SELECT * FROM ranked WHERE rn <= N`)**。严格要固定条数选 **`ROW_NUMBER()`**，允许并列且跳号选 **`RANK()`**，允许并列且连续排名（如找第二高分）选 **`DENSE_RANK()`**。",
                    "**④ `COUNT(*)` vs `COUNT(col)` 与 `NULL` 陷阱**：`COUNT(*)` 数总行数（不管列是不是 `NULL`）；**`COUNT(col)` 只数该列非 `NULL` 的行**；在 `LEFT JOIN` 统计每个 Issue 有多少条分诊记录时，千万不能写 `COUNT(*)`（没记录的 Issue 会被错算成 `1`！），必须写 **`COUNT(j.id)`** 才会准确返回 `0`！",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：在 `WHERE` 里直接写 `WHERE rn <= 3` 报错 & `LEFT JOIN` 统计空子表错用 `COUNT(*)`",
                "body": "① **试图在同层 `WHERE` 过滤窗口函数结果**：写成 `SELECT ..., ROW_NUMBER() OVER (...) AS rn FROM issues WHERE rn <= 3` 会直接语法报错！因为 `WHERE` 比 `SELECT` 里的窗口函数早执行，**必须套一层 `WITH cte AS (...)` 再在外层 `WHERE rn <= 3`**。② **`LEFT JOIN` 后无脑 `COUNT(*)` 把 0 算成 1**：统计每个 Issue 被分诊的次数，`issues LEFT JOIN triage_jobs` 后如果 `issue #101` 从未被分诊过，连接结果依然有 1 行（右表全是 `NULL`），写 `COUNT(*)` 会算出 `1` 而不是 `0`，**必须写 `COUNT(triage_jobs.id)`**！",
            },
            {
                "title": "在 IssueLens 里的真实落地（8 道本地 `issues` 表实战真题）",
                "body": "我们在本地 5,800+ 条 `issues / issue_signals / triage_jobs` 真实数据上直接练透 8 道高频题：① 按 `state` 统计各状态数量与占比（`GROUP BY` + 窗口占比）；② 找出出现超过 20 次的高频异常类（`GROUP BY + HAVING`）；③ 每个 Pydantic 主版本评论数 Top-3 Issue（`CTE + ROW_NUMBER()`）；④ 找出第二高评论数的 Issue（`DENSE_RANK()`）；⑤ 统计每条 Issue 的分诊次数含 0 次（`LEFT JOIN + COUNT(j.id)`）；⑥ 找出尚未提取信号的漏网 Issue（`LEFT JOIN ... WHERE s.issue_id IS NULL`）；⑦ 计算每日新增 Issue 数及 7 日滚动累计（`SUM() OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`）；⑧ 计算同一用户连续两次分诊的时间间隔（`LAG(created_at) OVER (PARTITION BY ...)`）。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`WHERE` 和 `HAVING` 的区别是什么？在 `LEFT JOIN` 中，把右表的过滤条件写在 `ON` 后面和写在 `WHERE` 后面有什么区别？",
                "keyPoints": ["WHERE 在 GROUP BY 之前过滤原始行不能用聚合函数", "HAVING 在 GROUP BY 之后过滤分组结果", "LEFT JOIN 右表条件放 ON 才保留左表未匹配行", "右表非空条件放 WHERE 会导致退化为 INNER JOIN"],
                "a": "**`WHERE`** 在分组前筛选单行记录，能直接利用索引且不能写聚合函数；**`HAVING`** 在 `GROUP BY` 分组后对聚合结果（如 `COUNT(*) > 10`）进行筛选。在 **`LEFT JOIN`** 中，写在 **`ON`** 里的右表条件只决定「是否匹配上」，配不上依然会保留左表行并给右表补 `NULL`；一旦把右表条件（非 `IS NULL`）写进 **`WHERE`**，右表补出来的 `NULL` 行会被过滤掉，整个查询会悄悄退化成 **`INNER JOIN`**！",
            },
            {
                "tier": "二面深挖",
                "q": "手写「每个 Pydantic 版本下评论数 Top-3 的 Issue」时，`ROW_NUMBER()`、`RANK()` 和 `DENSE_RANK()` 怎么选？为什么不能直接在同一层 `WHERE` 里写 `rn <= 3`？",
                "keyPoints": ["ROW_NUMBER 严格 1,2,3 适合固定取前 N 条", "RANK 1,1,3 并列跳号，DENSE_RANK 1,1,2 并列连续", "SQL 执行顺序 WHERE 先于 SELECT 窗口函数", "必须用 CTE (WITH) 或子查询在外层过滤 rn <= 3"],
                "a": "当存在相同评论数（如 `100, 100, 90`）时：**`ROW_NUMBER()`** 编 `1, 2, 3`（每组严格只返回 3 条），**`RANK()`** 编 `1, 1, 3`（并列后跳过第 2 名），**`DENSE_RANK()`** 编 `1, 1, 2`（并列不跳号，最适合「求第二高」这类题）。由于 SQL 逻辑执行顺序是 `WHERE` 早于 `SELECT` 里的窗口函数，同一层 `WHERE` 根本看不见 `rn`，必须包一层 **CTE（`WITH ranked AS (...) SELECT * FROM ranked WHERE rn <= 3`）**。",
            },
            {
                "tier": "三面工程",
                "q": "用 `issues LEFT JOIN triage_jobs` 统计「每条 Issue 被分诊了多少次（包含 0 次）」，如果写了 `COUNT(*)` 会出什么 Bug？顺便问：`COUNT(*)`、`COUNT(1)`、`COUNT(col)` 性能与语义有什么差异？",
                "keyPoints": ["LEFT JOIN 未匹配行右表为 NULL，COUNT(*) 会错算成 1", "必须使用 COUNT(j.id) 忽略 NULL 才会返回 0", "COUNT(*) 与 COUNT(1) 语义等价统计全行数且现代优化器性能一致", "COUNT(col) 会跳过 col IS NULL 的行"],
                "a": "未分诊的 Issue 在 `LEFT JOIN` 后结果集里仍占 1 行（只是 `triage_jobs` 列全为 `NULL`），如果写 `COUNT(*)` 会把 0 次错算成 **`1` 次**！必须写 **`COUNT(j.id)`** 利用 `COUNT(col)` 自动忽略 `NULL` 的语义才能正确输出 `0`。语义上 `COUNT(*)` 和 `COUNT(1)` 在现代数据库（含 PostgreSQL）优化器里完全等价且都会统计全行数，优先写语义最清晰的 `COUNT(*)`，只有在刻意排除 `NULL` 时才写 `COUNT(col)`。",
            },
        ],
        "interviewStandard": [
            "写复杂 SQL 我牢记 `FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT/窗口函数 → ORDER BY → LIMIT` 的逻辑执行顺序，精准区分 `WHERE` 与 `HAVING`、保证 `LEFT JOIN` 右表过滤写在 `ON` 中、统计空子表必用 `COUNT(右表主键)` 而非 `COUNT(*)`。",
            "分组 Top-N 与排名统一用 `CTE + ROW_NUMBER()/RANK()/DENSE_RANK() OVER (PARTITION BY ... ORDER BY ...)`，并拿本地真实 `issues` 表把 8 类高频聚合与窗口题全部实跑验证过。",
        ],
    },

    # ==================== W03 (12) ====================
    "3.1.1": {
        "readingMin": 7,
        "intuition": "倒排索引把「逐篇文章翻找关键词（正排）」颠倒成了「先查词典再直接跳到文章编号列表（`Term → Posting List`）」，就像翻书末的关键词索引页，把 $O(N \\cdot L)$ 全文暴力扫瞬间压成毫秒级集合求交！",
        "kidAnalogy": (
            "假设桌上堆着 5,800 本日记，我想找出所有提到「ValidationError」和「alias」这两词的日记。"
            "`LIKE '%ValidationError%'` 就像一页一页把 5,800 本日记从头读到尾，读到天黑也找不完；"
            "倒排索引则是提前花一点功夫，在最前面做一本「关键词目录卡」：翻到 `validationerror` 卡片，上面直接写着 `[第 12 本, 第 88 本, 第 305 本]`；"
            "再翻到 `alias` 卡片，写着 `[第 88 本, 第 410 本]`——把两张卡上一对，1 秒钟锁定「第 88 本」，根本不用翻开其余 5,799 本日记！"
        ),
        "tinyExample": (
            "• 原始文档：Doc1=`'ValidationError in model alias'`，Doc2=`'Alias config bug'`，Doc3=`'ValidationError timeout'`。\n"
            "• 倒排索引（`Term → Posting List`）：`validationerror → [1, 3]`，`alias → [1, 2]`，`timeout → [3]`。\n"
            "• 查询 `ValidationError AND alias`：直接对有序列表 `[1, 3] ∩ [1, 2]` 双指针求交 → **命中 `[1]`**（零正文扫描）。\n"
            "• 复杂度碾压：`LIKE '%xxx%'` 无法走 B+Tree 前缀，耗时 $O(N \\cdot L)$ 扫全表；倒排索引仅需 $O(\\log V + |P_1| + |P_2|)$，**5.8k 到百万级均毫秒返回**！"
        ),
        "coreTakeaways": [
            "**正排 vs 倒排核心翻转**：正排索引是 `DocID → 文档词列表`；**倒排索引（Inverted Index）**是 **`Term（词项字典） → Posting List（有序倒排文档 ID 列表）`**。",
            "**标准文本预处理流水线**：**分词（Tokenization）→ 小写化（Lowercasing）→ 去停用词（Stopwords，如 `the`/`is`）→ 词干提取（Stemming，如 `running` → `run`）**。",
            "**为何碾压 `LIKE '%xxx%'`**：左模糊 `%xxx` 破坏 B+Tree 前缀有序性，只能逐行读取整篇长文本做字符串匹配（$O(N \\cdot L)$）；倒排索引通过词典定位 + **有序 Posting List 双指针/跳表求交集**直接定位目标文档。",
            "**位置信息支撑短语检索**：在 Posting List 中额外记录**词项位置（Positions）**，即可支持「相邻短语精确匹配」（如 `'schema generation'`）。",
        ],
        "deepSections": [
            {
                "title": "为什么 `WHERE body LIKE '%ValidationError%'` 在文本检索场景一上线就拖垮数据库？",
                "body": "B+Tree 索引只能按字符串**从左往右的字典序**做前缀匹配（`LIKE 'Validation%'`）；一旦左边加了百分号 `LIKE '%ValidationError%'`，B+Tree 完全无能为力，PostgreSQL 只能把整张表 5,800 条甚至 100 万条 Issue 的长正文全部从磁盘（含 TOAST 大对象存储区）一行行读进内存，逐字节做子串扫描，时间复杂度高达 $O(N \\cdot L)$，CPU 和磁盘 I/O 双双爆表！",
            },
            {
                "title": "核心机制：倒排索引内部结构与多词检索如何秒级求交？",
                "body": "无论是 Elasticsearch/Lucene 还是 PostgreSQL GIN，全文检索的底层心脏全部是同一套**倒排索引（Inverted Index）**结构：",
                "bullets": [
                    "**① 文本预处理（Analysis Pipeline）**：文档入库前先经过四步规范化——**分词（Tokenization）**切出单词、**小写化**统一大小写、**去停用词（Stopwords）**丢弃 `the`/`a`/`is` 等无区分度高频词、**词干提取（Stemming）**把 `validating`/`validated`/`validations` 归并为同一词根 `valid`，确保搜一种词形也能召回进行时、过去式与复数。",
                    "**② 词典（Term Dictionary）→ 倒排表（Posting List）**：把所有唯一词项按字典序组织成**词典（常用 B-Tree 或 FST 压缩前缀树）**，每个词项指向一条按 `DocID` **严格升序排列**的 **`Posting List`**，里面存着包含该词的文档 ID、词频 `TF` 和出现位置偏移量 `Positions`。",
                    "**③ 多词 `AND` 检索（有序表求交 + 跳表加速）**：搜 `ValidationError AND alias` 时，先在词典 $O(\\log V)$ 查出两条有序 `Posting List`，用**双指针归并求交**——更进一步，给长列表加上**跳表指针（Skip List）**，拿短列表里的 ID 去长列表里大步二分跳跃，几百万文档的交集也能微秒算完！",
                    "**④ 空间换时间的代价与缓冲合并**：倒排索引做到**零正文全量读取、毫秒级召回**，代价是**写入放大（每插一篇文档要拆分更新几十上百个词项的倒排表）**以及额外的索引存储空间；因此工程引擎普遍用缓冲队列批量合并刷盘——例如 **PostgreSQL GIN 默认开启 `fastupdate`**，先把新写入暂存进 **Pending List（待合并链表）**，攒够批量后再合并刷入主倒排树（Lucene 则通过段合并），大幅缓解写放大。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：停用词与词干提取误伤专业代码词 & 忘了更新倒排表导致写入放大",
                "body": "① **把自然语言词干提取无脑套在代码标识符上**：英文 `Stemming` 会把某些专业驼峰类名、短缩写（如 `to`、`as`、`is`、`in`）当停用词直接扔掉，或者切坏下划线函数名和版本号 `2.9.2`——这也是为什么光有词级倒排索引还不够，代码检索必须叠加字符级模糊或结构化信号！② **忽视高频更新大文本带来的倒排写入开销**：一篇 10KB 的文档如果频繁逐字改写，每次都要拆删几百条倒排表项，工程上应减少无意义的空更新并批量刷写。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 面对 5,800+ 条平均数千字符（含大段报错日志与评论）的 GitHub Issue，彻底禁用 `LIKE '%xxx%'` 暴力扫描，将标题和正文全部构建成倒排索引结构（落地于 PostgreSQL GIN 全文索引），把任意多关键词查询延迟稳稳压在个位数毫秒，作为整个混合检索架构的第一道高速召回防线。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "什么是倒排索引（Inverted Index）？为什么它在关键词搜索场景下比 `LIKE '%xxx%'` 快几个数量级？",
                "keyPoints": ["Term 到有序 Posting List 的映射翻转", "LIKE 左模糊破坏 B+Tree 前缀被迫 O(N*L) 全表扫", "倒排索引通过词典定位加有序列表求交集", "零正文全量读取实现毫秒级召回"],
                "a": "**倒排索引**把传统的「文档 → 词」翻转成「**词项（Term）→ 有序文档 ID 列表（Posting List）**」。`LIKE '%xxx%'` 因前导通配符无法使用 B+Tree，被迫读取每一行大正文逐字符扫描（$O(N \\cdot L)$）；而倒排索引只需在词典中 $O(\\log V)$ 定位查询词对应的 `Posting List`，再对多词列表做双指针/跳表求交集，直接锁定命中的少数文档，耗时从秒级降到毫秒级。",
            },
            {
                "tier": "二面深挖",
                "q": "倒排索引在建索引前为什么要做分词、去停用词和词干提取（Stemming）？如果用户搜「双引号精确短语」，倒排索引怎么支持？",
                "keyPoints": ["分词与小写化统一匹配粒度", "去停用词缩小索引体积并减少高频无效拉链", "词干提取归并词形变化提升召回率", "Posting List 中记录词项位置 Positions 校验相邻偏移"],
                "a": "分词和小写化统一检索粒度；**去停用词**过滤 `the`/`is` 等几乎每篇都出现的词，避免超大 `Posting List` 拖垮存储与求交；**词干提取（Stemming）**把 `validating`/`validated` 归并为同一词根提升召回。要支持精确短语检索（如 `\"schema generation\"`），只需在 `Posting List` 里额外保存每个词在文档中的**位置偏移（`Positions`）**，求交文档后再检查 `pos(generation) == pos(schema) + 1` 即可。",
            },
            {
                "tier": "三面工程",
                "q": "当用户同时搜索 1 个罕见词（Posting List 长度 50）和 1 个高频词（Posting List 长度 50 万）做 `AND` 查询时，倒排引擎怎么优化求交速度？倒排索引的代价是什么？",
                "keyPoints": ["按 Posting List 长度从小到大优先求交", "长列表使用跳表（Skip List）大步跳跃定位", "代价是空间换时间与索引写入放大", "工程上通过缓冲队列批量合并刷盘缓解写入开销"],
                "a": "引擎会先按 **`Posting List` 长度从短到长排序**：拿长度仅 50 的短列表逐个 `DocID` 作为锚点，去长度 50 万的长列表上借助**跳表（Skip List）**直接跳过大段小于目标 ID 的区块，几乎只需 50 次跳跃就完成求交，完全不用遍历 50 万项！倒排索引的核心代价是**空间换时间与写入放大**（单文档拆出上百个词项分别更新），因此工程引擎（如 Lucene 段合并、PG GIN `fastupdate` Pending List）都会先把写入攒进内存缓冲区再批量合并刷入主索引。",
            },
        ],
        "interviewStandard": [
            "倒排索引将「文档查词」翻转为「`Term → 有序 Posting List`」，经过分词、小写化、去停用词和词干提取建库后，多词查询通过短列表驱动跳表求交，把 `LIKE '%xxx%'` 的 $O(N \\cdot L)$ 全文扫压到毫秒级。",
            "通过在倒排表中附带 `Positions` 位置信息还可支持短语检索，工程上需注意它以写入放大和额外空间换取极致读性能，且自然语言词干提取可能误伤代码标识符。",
        ],
    },

    "3.1.2": {
        "readingMin": 8,
        "intuition": "不用单独搭 Elasticsearch，PostgreSQL 原生就自带整套全文检索兵器库：用 `to_tsvector` 把标题正文编成带权重的倒排词袋，建上 **GIN 索引**，查询时用 `plainto_tsquery` 安全接住用户输入、用 `ts_rank` 排出相关性！",
        "kidAnalogy": (
            "你不需要为了做一顿炒饭专门建一座食品加工厂（独立搜索引擎）——家里自带的多功能电饭煲（PostgreSQL）其实藏着一套专业快搜组件！"
            "`to_tsvector` 负责把每条 Issue 自动切词、标好「这是标题重点词（A 级）」「这是正文普通词（B 级）」存进专用格子；"
            "GIN 索引给所有词贴好速查标签；用户随便打一串搜索词，`plainto_tsquery` 先把奇奇怪怪的标点符号安全处理掉，再用 `@@` 一秒捞出匹配帖，最后让 `ts_rank` 按重点程度打分排队！"
        ),
        "tinyExample": (
            "• 持久化生成列免重复计算：`tsv tsvector GENERATED ALWAYS AS (setweight(to_tsvector('english', coalesce(title,'')), 'A') || setweight(to_tsvector('english', coalesce(body,'')), 'B')) STORED;`\n"
            "• 建 GIN 倒排索引：`CREATE INDEX idx_issues_tsv ON issues USING GIN (tsv);`\n"
            "• 安全检索 + 打分：`SELECT id, ts_rank_cd(tsv, q) AS score FROM issues, plainto_tsquery('english', $1) q WHERE tsv @@ q ORDER BY score DESC LIMIT 20;`\n"
            "• 安全差异：用户输 `'a & (b'` 时，`to_tsquery` 直接报错炸 500；**`plainto_tsquery` / `websearch_to_tsquery`** 自动转义永不崩！"
        ),
        "coreTakeaways": [
            "**`to_tsvector` + `setweight` 分级建词向量**：把文本规范化为 `(lexeme, 位置, 权重 A/B/C/D)` 结构，通过 **`GENERATED ALWAYS AS (...) STORED`** 预计算落列，避免查询时现算。",
            "**`plainto_tsquery` / `websearch_to_tsquery` 防注入报错**：面向真实用户输入**严禁直接调 `to_tsquery`**（含裸符号直接报语法错），优先用 `plainto_tsquery`（纯词 AND）或 `websearch_to_tsquery`（支持引号短语、`-排除`、`OR`）。",
            "**GIN 索引加速 `@@` 匹配**：GIN（Generalized Inverted Index）是 PostgreSQL 的倒排索引实现，查询极快；写密集表需关注 **`fastupdate`（Pending List）** 参数对写入毛刺的影响。",
            "**`ts_rank` vs `ts_rank_cd` 与局限性**：`ts_rank` 按词频与权重打分，`ts_rank_cd` 额外考虑**词项覆盖贴近度（Cover Density）**；但两者均**缺乏语料库级全局 IDF**，因此在多路融合中常配合向量或 RRF 补强。",
        ],
        "deepSections": [
            {
                "title": "为什么中小规模项目（数万到数十万文档）优先用 PostgreSQL 原生全文检索，而不是一上来就部署 Elasticsearch？",
                "body": "引入一套独立 Elasticsearch 集群意味着：多维护一套 JVM 吃内存大户、写一套双写/CDC 数据同步管道、还要天天处理「Postgres 提交成功但 ES 同步延迟或丢数据」的分布式一致性难题！对于 IssueLens 这种 5.8k 到几十万条文档的规模，PostgreSQL 原生内置的 **`tsvector` + `GIN` + `ts_rank`** 就在同一个事务里同步落库、零同步延迟、零额外运维成本，且查询速度同样是毫秒级。",
            },
            {
                "title": "核心机制：`tsvector`、`plainto_tsquery`、GIN 索引与 `ts_rank` 完整闭环",
                "body": "把 PostgreSQL 全文检索用到生产级，重点掌握四个关键组件：",
                "bullets": [
                    "**① `to_tsvector` + `setweight` + 生成列**：`to_tsvector('english', text)` 会自动分词、去英文停用词、词干还原并记录位置；用 **`setweight(..., 'A')`** 给 `title` 赋最高权重（默认 1.0），**`setweight(..., 'B')`** 给 `body` 赋次权重（默认 0.4），用 `||` 拼接。**最佳实践是存进 `GENERATED ALWAYS AS (...) STORED` 持久化生成列**，只在插入/更新时算一次，查询时零 CPU 重复分词！",
                    "**② `plainto_tsquery` vs `websearch_to_tsquery` vs `to_tsquery`**：原始 `to_tsquery` 要求严格布尔语法（`a & b`），用户只要多打一个括号、冒号或报错栈符号直接抛 `syntax error in tsquery`！生产接口面向用户输入必须用 **`plainto_tsquery`**（自动清洗标点并用 `&` 连接）或 PostgreSQL 11+ 的 **`websearch_to_tsquery`**（天然支持双引号短语、`-` 排除、`OR` 且永不报语法错），再通过 **`tsv @@ query`** 运算符触发索引匹配。",
                    "**③ GIN（Generalized Inverted Index）索引与 `fastupdate`**：B+Tree 无法索引多值词向量，必须建 **`USING GIN (tsv)`**。GIN 默认开启 `fastupdate = on`，新写入先暂存到一个无序的 **Pending List** 里批量刷回主树以加速单次写入；但如果高频写入攒出超过 **`gin_pending_list_limit`** 的超大 Pending List，会导致某次查询/写入触发同步合并出现 **P99 延迟毛刺**，需通过调优 `gin_pending_list_limit`、定期 **`VACUUM`** 或关 `fastupdate` 缓解。",
                    "**④ `ts_rank` vs `ts_rank_cd` 打分与短板**：`ts_rank(tsv, q)` 综合词频与 `A/B/C/D` 区域权重打分；**`ts_rank_cd`**（Cover Density）进一步奖励「查询中的多个词在文档里靠得很近」的记录，搜短语更准。可传归一化参数 `32`（`rank / (rank + 1)`）把分数压进 `(0, 1)`。注意：**PG 原生 `ts_rank` 仅看单篇文档，没有全局 IDF 逆文档频率**，需要靠后续 RRF 或 BM25 弥补！",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：索引和查询传了不同分词配置导致完全不走索引 & 在 `ORDER BY ts_rank` 上全表算分",
                "body": "① **建索引写了 `'english'`，查询却忘了传配置名走默认 `'simple'`**（或者反过来）：PostgreSQL 认为函数表达式不一致，**直接放弃 GIN 索引退化为全表扫描**！把 `tsvector` 固化为 `STORED` 生成列，查询统一只写 `tsv @@ plainto_tsquery('english', $1)` 可彻底根除。② **只写 `ORDER BY ts_rank(tsv, q)` 却漏写 `WHERE tsv @@ q`**：没有 `WHERE tsv @@ q` 先靠 GIN 索引把候选集缩到几十条，Postgres 会被迫给全表所有行逐一算 `ts_rank` 再全表排序，性能雪崩！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 在 `issues` 表中增加了持久化生成列 `search_tsv`（标题权重 `A` + 正文权重 `B`）并建立 `USING GIN (search_tsv)` 索引；关键词召回路使用 `websearch_to_tsquery / plainto_tsquery` 配合 `WHERE search_tsv @@ q ORDER BY ts_rank_cd(search_tsv, q, 32) DESC LIMIT 50` 作为核心词法召回源，5,800 条数据上单次查询稳定在 **3–8ms**。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "在 PostgreSQL 中实现全文检索，`to_tsvector`、`plainto_tsquery`、GIN 索引和 `ts_rank` 各自扮演什么角色？为什么不直接用 `to_tsquery` 接用户输入？",
                "keyPoints": ["to_tsvector 将文本规范化为带位置权重的词向量", "plainto_tsquery 自动清洗标点防止用户输入触发语法报错", "GIN 倒排索引加速 @@ 匹配运算", "ts_rank/ts_rank_cd 对命中结果按权重与贴近度排序"],
                "a": "**`to_tsvector`** 在入库/生成列阶段把文档切词、去停用词、还原词干并附带 `A/B/C/D` 区域权重；**`GIN` 索引**在底层建倒排表，让 `tsv @@ q` 毫秒筛出命中行；**`ts_rank` / `ts_rank_cd`** 负责给命中行按权重和词间距打分排序。不能把用户输入直接传给 `to_tsquery`，因为只要输入包含未闭合括号、引号或堆栈特殊符号就会直接报语法错崩掉接口，必须改用自动容错的 **`plainto_tsquery`** 或 **`websearch_to_tsquery`**。",
            },
            {
                "tier": "二面深挖",
                "q": "为什么推荐用 `GENERATED ALWAYS AS (...) STORED` 生成列来存 `tsvector`？PostgreSQL 原生的 `ts_rank` 在排序质量上和经典 BM25 相比有什么明显短板？",
                "keyPoints": ["STORED 生成列预计算避免查询期重复分词", "彻底杜绝建索引与查询分词配置名不一致导致索引失效", "ts_rank 仅看单文档词频权重缺乏全局 IDF", "ts_rank 默认也不像 BM25 具备完善的平均文档长度归一化"],
                "a": "把 `to_tsvector` 放进 **`GENERATED ALWAYS AS (...) STORED`** 持久化列有两大好处：① 只在写入/更新时分词一次，读查询和 `ts_rank` 算分零重复分词开销；② 直接在列上建 GIN 索引，杜绝函数索引表达式写法稍有出入就不走索引的坑。相比 BM25，PostgreSQL 原生 **`ts_rank`** 最大的短板是**缺乏全库级逆文档频率（IDF）**——它不知道 `pydantic` 在本库出现 5,000 次而 `PydanticSchemaGenerationError` 只出现 12 次，因此往往需要结合 `setweight`、BM25 或 RRF 混合检索来弥补。",
            },
            {
                "tier": "三面工程",
                "q": "PostgreSQL 的 GIN 索引有个默认参数 `fastupdate = on`，它是什么原理？在高并发读写线上库可能引发什么延迟抖动问题？",
                "keyPoints": ["GIN 更新单篇文档需改大量倒排项写入开销大", "fastupdate=on 先将变更写入无序 Pending List 缓冲", "Pending List 满时某次查询或写入会触发同步合并导致 P99 抖动", "可通过调优 gin_pending_list_limit、定期 VACUUM 或关 fastupdate 缓解"],
                "a": "因为一条文档包含上百个词，直接逐个插进 GIN 倒排 B-Tree 写入很慢，所以 PostgreSQL 默认开启 **`fastupdate = on`**，先把新写入塞进一块无序的 **`Pending List`** 缓冲区里。隐患在于：① 每次查询除了查主树还得额外顺序扫整个 Pending List；② 一旦 Pending List 超过 `gin_pending_list_limit`（默认 4MB），倒霉的那一次写/查请求会被迫停下来同步把整块缓冲区合并进主树，造成明显的 **P99 延迟毛刺**。工程上可通过定时 `VACUUM` 主动清理、调小缓冲上限，或在读极多写极少的表上设 `fastupdate = off` 根治。",
            },
        ],
        "interviewStandard": [
            "我在 PostgreSQL 内通过 `STORED` 生成列预计算 `setweight` 分级后的 `to_tsvector` 并建 `GIN` 索引，查询侧使用 `plainto_tsquery / websearch_to_tsquery` 防用户输入报错，并用 `ts_rank_cd` 按权重与词贴近度打分。",
            "同时清楚原生 `ts_rank` 缺乏全局 IDF 且 GIN `fastupdate` Pending List 可能引起长尾延迟抖动，因此在架构上配合 `pg_trgm`、向量检索和 RRF 融合补齐排序精度。",
        ],
    },

    "3.1.3": {
        "readingMin": 7,
        "intuition": "英文全文检索遇到 `PydanticSchemaGenerationError`、`model_validate_json` 或版本号 `2.9.2` 这种「连在一起没空格的代码硬词」和手滑拼错时经常哑火，而 **`pg_trgm` 把任意字符串滑窗切成 3 字符碎片（Trigram）**，专治精准代码标识符与模糊容错匹配！",
        "kidAnalogy": (
            "普通的英文词典查词要求你把完整单词拼对、且词之间有空格；但程序员搜的往往是 `ValidationError` 的一半 `ValidatErr`、函数名片段 `validate_json` 或者版本号 `2.9.2`！"
            "`pg_trgm` 就像一台「三字贴纸切割机」：不管你给它什么词，它一律切成每 3 个字母一小张的贴纸（比如 `cat` 切成 `'  c'`, `' ca'`, `'cat'`, `'at '`）。"
            "搜的时候，只要两个词共有足够多相同的三字贴纸，就算你只记得半截函数名、或者手滑打错一个字母，它照样能走索引一秒捞出来！"
        ),
        "tinyExample": (
            "• Trigram 切分示例：`'json'` 首尾补空格后切出 4 个三元组 → `{\"  j\", \" js\", \"jso\", \"son\"}`。\n"
            "• 相似度计算（Jaccard）：`similarity('pydantic', 'pydentic')` = 共同三元组数 / 并集总数 ≈ **0.58**（超过默认阈值 `0.3` 直接命中！）。\n"
            "• 建索引加速 `ILIKE '%xxx%'`：`CREATE INDEX idx_title_trgm ON issues USING GIN (title gin_trgm_ops);` → **左模糊 `%ValidationError%` 居然也能毫秒走索引！**\n"
            "• 长正文子串匹配：查短词在长正文里的匹配度必须用 **`word_similarity`（`<%` / `<<->`）**，而不是整篇算 `similarity`（`%`）！"
        ),
        "coreTakeaways": [
            "**Trigram 三元组原理**：忽略标点按 3 个连续字符滑窗切片，让 **PostgreSQL 直接支持走索引的 `LIKE/ILIKE '%xxx%'` 中间模糊、正则 `~` 以及拼写纠错匹配**。",
            "**专补 `tsvector` 的代码短板**：完美覆盖**驼峰异常类名**（如 `PydanticUserError`）、**下划线函数名**（`model_validate_json`）、**版本号碎片**（`2.9.2`）和 **Typo 容错**。",
            "**`similarity(%)` vs `word_similarity(<%)`**：长文本（如 2,000 字 Issue 正文）里找短异常类名，必须用 **`word_similarity`（`<%` 运算符）**，否则全文三元组并集太大把相似度稀释成 `0.01`！",
            "**`GIN (gin_trgm_ops)` vs `GiST (gist_trgm_ops)`**：**GIN 查 `ILIKE` 和精确包含更快**但建索引慢且不支持直接 KNN 排序；**GiST 索引更小、写入更快且原生支持 `ORDER BY col <-> $1 LIMIT 10` KNN 排序**。",
        ],
        "deepSections": [
            {
                "title": "已经有了 `to_tsvector` 全文索引，为什么还要多加一个 `pg_trgm` 扩展？",
                "body": "在 GitHub Issue 场景里，开发者输入的查询常常不是优美的英语句子，而是：① **半截驼峰异常类名**（比如只记得 `SchemaGeneration` 想搜 `PydanticSchemaGenerationError`）；② **带下划线或点号的符号**（`model_validate_json`、`pydantic_core`、`2.9.2`）；③ **手滑拼错一个字母**（`ValidaitonError`）。英文 `tsvector` 把整串当成单个未知词，不切内部驼峰、也不容忍 1 个拼写错误，直接返回 0 条结果！而 `pg_trgm` 按 3 字符碎片建倒排索引，正好把这块硬骨头吃干抹净。",
            },
            {
                "title": "核心机制：Trigram 切片、Jaccard 相似度、`word_similarity` 与 GIN/GiST 选型",
                "body": "启用 `CREATE EXTENSION IF NOT EXISTS pg_trgm;` 只需要一行，但真正用对需要吃透四个核心要点：",
                "bullets": [
                    "**① Trigram 切片与加速 `LIKE '%xxx%'`**：对每个词前面补 2 个空格、后面补 1 个空格后按长度 3 滑窗提取集合（如 `error` → `{\"  e\", \" er\", \"err\", \"rro\", \"ror\", \"or \"}`）。当你写 `WHERE title ILIKE '%Validation%'` 时，PostgreSQL 会把查询串切出三元组 `{\"val\", \"ali\", \"lid\", ...}`，直接去 Trigram 索引里求交集，**让原本必须全表扫的左右双通配符 `%xxx%` 变成毫秒级索引扫描**！（注意：查询串至少要有 **3 个连续有效字符**才能提取出三元组走索引）。",
                    "**② `similarity`（`%`） vs `word_similarity`（`<%`）**：`similarity(a, b)` 算两个完整字符串的 Jaccard 相似度（交集 / 并集）。如果拿 15 字异常名去和 2,000 字 Issue 正文算 `similarity`，分母（正文三元组总数）极大，分数会被稀释到 `0.008` 彻底漏召回！此时必须用 **`word_similarity(query, doc)`**（运算符 **`<%`** 与距离 **`<<->`**），它只在长文本里找与 `query` 最像的那一段连续词窗计算相似度，长短文本匹配极其精准！",
                    "**③ `GIN (gin_trgm_ops)` vs `GiST (gist_trgm_ops)` 选型**：**`GIN`** 是精确倒排表，查询 `ILIKE '%xxx%'` 速度快、误报率低，适合以读为主的标题/异常名检索；**`GiST`** 基于有损签名树（存在少量误报需回表重校验 Recheck），但索引体积小、更新快，而且**唯一支持直接走索引的 `ORDER BY title <-> $1 LIMIT 10` KNN 相似度 Top-K 排序**！",
                    "**④ 阈值可调（`pg_trgm.similarity_threshold`）**：`%` 运算符默认阈值 `0.3`，`<%` 默认 `0.6`，可根据代码检索精准度要求按会话微调，平衡召回率与噪音。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：搜 1–2 个字符短词索引失效 & 对长正文错用 `similarity` 导致 0 召回",
                "body": "① **搜索长度不足 3 个字符的短词（如 `ILIKE '%v2%'`）**：提取不出任何完整 3-gram，索引直接无法生效退化回全表扫！应用层对 `< 3` 字符查询应走精确词法或结构化字段过滤。② **给超长 `body` 建 `pg_trgm` 却用 `%` 算全局相似度**：一方面超长正文每条会产生上千个三元组导致 GIN 索引迅速膨胀，另一方面 `%` 会被正文长度稀释分数。最佳实践是**只在 `title`、异常名、函数名和堆栈摘要上建 `pg_trgm` 索引**，长正文交给 `tsvector` 和向量分块！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 专门在 `issues.title` 与 `issue_signals` 的规范化异常/堆栈文本列上启用了 `pg_trgm`（`gin_trgm_ops` 加速精确片段 `ILIKE` + `word_similarity` 容错排序）。当用户粘贴半截报错类名 `SchemaGenerationError`、带下划线的方法名 `model_validate_json` 或拼错的 `PydantcUserError` 时，`tsvector` 漏掉的精准技术标识全由 `pg_trgm` 稳稳捞回，显著抬高了混合检索的 Recall@5。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "PostgreSQL 的 `pg_trgm` 扩展底层是什么原理？为什么它能让通常索引失效的 `ILIKE '%xxx%'` 走上索引？",
                "keyPoints": ["将字符串滑窗拆分为 3 字符三元组集合", "为三元组建立 GIN 或 GiST 倒排索引", "查询时提取查询串的 3-gram 去索引求交集", "查询串需至少 3 个连续有效字符才能触发索引"],
                "a": "**`pg_trgm`** 将文本按 3 个连续字符滑窗切成三元组集合（Trigram），并把这些三元组存入 GIN/GiST 索引。执行 `ILIKE '%Validation%'` 时，数据库把 `'Validation'` 同样切出 `val/ali/lid/...` 三元组，直接去索引里求交集定位候选行再做精确复核，从而绕开了 B+Tree 不能左模糊的限制。注意查询词至少要有 **3 个连续有效字符**才能抽出三元组走索引。",
            },
            {
                "tier": "二面深挖",
                "q": "已经建了 `to_tsvector` 全文检索，为什么 IssueLens 还要引入 `pg_trgm`？在长文本中做模糊搜索时，`similarity(%)` 和 `word_similarity(<%)` 该选哪个？",
                "keyPoints": ["tsvector 按词干切分无法匹配驼峰类名子串与拼写错误", "pg_trgm 专治异常类名、下划线函数名、版本号片段与 Typo", "长文本用 similarity 会被大并集分母稀释成极低分", "必须使用 word_similarity (<%) 仅匹配最相似局部词窗"],
                "a": "`to_tsvector` 面向自然语言英文分词，遇到连在一起的驼峰异常类名（只搜半截 `SchemaGeneration`）、下划线函数名或手滑拼错（Typo）会直接 0 命中；**`pg_trgm`** 在字符级切片完美补齐这块技术硬词短板。当拿短关键词去搜长文本时，绝不能用整串 Jaccard **`similarity(%)`**（分母太大把分数稀释到趋近 0），必须改用 **`word_similarity(<%)`** 只对长文本中最相似的局部连续子串打分。",
            },
            {
                "tier": "三面工程",
                "q": "为 `pg_trgm` 建索引时，应该选 `GIN (gin_trgm_ops)` 还是 `GiST (gist_trgm_ops)`？为什么不建议直接给 20KB 的超长日志列建 `pg_trgm` 索引？",
                "keyPoints": ["GIN 精确倒排查 ILIKE 更快但索引大且不支持 KNN 排序", "GiST 索引小写入快且原生支持 <-> KNN Top-K 排序", "超长正文切出数千三元组导致索引剧烈膨胀且误报高", "工程上聚焦建在 title、异常名与堆栈摘要列上"],
                "a": "**`GIN (gin_trgm_ops)`** 查询 `ILIKE '%xxx%'` 速度最快、几乎零误报，但索引体积较大、更新稍慢且不能直接支持 `<->` 相似度排序；**`GiST (gist_trgm_ops)`** 索引更小、写入更快，而且支持直接走索引执行 `ORDER BY col <-> $1 LIMIT 10` 的 KNN 排序（代价是有损签名需回表复核）。工程上不要对几十 KB 的大日志正文建 `pg_trgm`（三元组爆炸导致索引比表还大且失去区分度），而是精准建在 **`title`、提取出的异常类名和核心堆栈帧摘要**上。",
            },
        ],
        "interviewStandard": [
            "针对 `tsvector` 对驼峰异常名、下划线函数名、版本号子串和拼写错误乏力的痛点，我引入 PostgreSQL `pg_trgm` 三元组扩展，让左右模糊 `ILIKE '%xxx%'` 和相似度匹配毫秒级走索引。",
            "实践中聚焦在 `title` 与提取出的技术信号列建 `gin_trgm_ops` / `gist_trgm_ops` 索引（按是否需要 KNN 排序权衡），长短文本匹配统一使用 `word_similarity(<%)` 防止分数被长文分母稀释。",
        ],
    },

    "3.1.4": {
        "readingMin": 8,
        "intuition": "BM25 是工业界全文检索打分的「不老王者」，它只靠三个极度符合人类直觉的机制碾压朴素词频统计：**词频会饱和（刷 100 遍不如真相关）**、**越稀有的词越值钱（IDF）**、**太长的注水文章要扣分（长度归一化）**！",
        "kidAnalogy": (
            "假设你是语文老师，要从 1,000 篇作文里挑出最切合「黑洞」主题的一篇，有三个非常公平的打分直觉："
            "① **词频饱和（TF）**：文章里提 5 次「黑洞」已经很切题了，某同学偷懒连抄 500 遍「黑洞黑洞黑洞……」绝对不能给他 100 倍高分，提到几次之后加分就该封顶！\n"
            "② **物以稀为贵（IDF）**：如果题目是「黑洞里的事件视界」，「的」「里」每篇都有不值钱，「事件视界」全年级只有 3 篇写到，猜中它直接加爆分！\n"
            "③ **篇幅公平（长度归一化）**：一篇 100 字短文提了 3 次「黑洞」含金量极高，一篇 2 万字流水账里顺带提了 3 次可能只是擦边——长文必须按平均字数做折算才公平！"
        ),
        "tinyExample": (
            "• **核心公式直觉**：$\\text{BM25}(D, Q) = \\sum_{t \\in Q} \\text{IDF}(t) \\cdot \\frac{\\text{TF} \\cdot (k_1 + 1)}{\\text{TF} + k_1 \\cdot (1 - b + b \\cdot \\frac{|D|}{\\text{avgdl}})}$。\n"
            "• **TF 饱和演示（$k_1=1.5$, 正常长度）**：词频 `TF=1` 得 **1.00**；`TF=5` 得 **1.92**；`TF=100` 得 **2.46**（逼近上限 $k_1+1=2.5$，刷词作弊无效！）。\n"
            "• **IDF 区分度演示（5,800 篇 Issue）**：`'pydantic'` 出现在 5,000 篇 → $\\text{IDF} \\approx 0.15$；`'PydanticSchemaGenerationError'` 仅 14 篇 → $\\text{IDF} \\approx 6.0$（权重相差 **40 倍**！）。\n"
            "• **长度惩罚（$b=0.75$）**：同为 `TF=2`，半长精炼 Issue（$|D|/\\text{avgdl}=0.5$）得分显著高于粘贴了万行日志的超长贴（$|D|/\\text{avgdl}=5.0$）。"
        ),
        "coreTakeaways": [
            "**词频饱和度（TF Saturation，参数 `k1`）**：克服传统 TF-IDF 词频线性增长的缺陷；`k1`（常用 **`1.2–2.0`**）控制饱和速度，词频越高边际收益越快趋近天花板 $k_1+1$，天然抗堆词作弊。",
            "**逆文档频率（IDF）**：衡量词项的全局稀有度与信息量——越是只在极少数文档出现的专业报错词权重越高，全库泛滥的通用词权重自动压低。",
            "**文档长度归一化（Length Normalization，参数 `b`）**：用 $|D|/\\text{avgdl}$ 校正篇幅差异，`b`（常用 **`0.75`**）决定对超长文档的惩罚力度（`b=0` 完全不归一化，`b=1` 完全按比例缩放）。",
            "**工程落地对比**：Elasticsearch/Lucene 默认打分算法正是 BM25；PostgreSQL 原生 `ts_rank` 缺全局 IDF，若需纯 PG 内 BM25 可用 `pg_search`（ParadeDB）或配合 RRF + 结构化信号弥补。",
        ],
        "deepSections": [
            {
                "title": "传统的 TF-IDF 哪里不够好，为什么要升级成 BM25？",
                "body": "经典的 TF-IDF 把「词频 TF × 逆文档频率 IDF」直接相乘，在真实 GitHub Issue 检索里很快暴露两个严重偏差：① **词频无上限**：一条把同一段 Traceback 重复粘贴了 30 遍的垃圾 Issue，TF 暴涨 30 倍，直接把真正精炼分析根因的官方 Issue 挤出 Top-10；② **长文档天然占便宜**：一篇贴了 3 万字无关日志的讨论贴，碰巧顺嘴提到查询词的概率远高于一篇 300 字直击要害的 Bug 报告。BM25（Best Matching 25）用两个简洁超参数 `k1` 和 `b` 完美修正了这两大问题。",
            },
            {
                "title": "核心机制：拆解 BM25 的三大支柱（`TF 饱和` + `IDF` + `长度归一化`）",
                "body": "不需要死背枯燥推导，把 BM25 拆成三块直觉零件，面试手写公式与调参都能对答如流：",
                "bullets": [
                    "**① 词频饱和度（超参数 `k1`，默认 `1.2`–`1.5`）**：分子分母设计为 $\\frac{\\text{TF} \\cdot (k_1 + 1)}{\\text{TF} + k_1 \\cdot K}$。当 `TF` 从 0 变到 1、从 1 变到 3 时分数涨得很快；但一旦超过 5 次，曲线迅速变平、永远不可能超过上限 `k1 + 1`！`k1` 越小越早饱和（`k1=0` 退化为只看出现与否的 0/1 布尔值），`k1` 越大越接近线性 TF。",
                    "**② 逆文档频率（IDF，信息量定权）**：$\\text{IDF}(t) = \\ln\\left(1 + \\frac{N - n(t) + 0.5}{n(t) + 0.5}\\right)$，其中 $N$ 是文档总数，$n(t)$ 是包含词 $t$ 的文档数。加 1 是 Lucene/ES 经典防负分改良。在 `pydantic/pydantic` 仓库里，几乎人人都会写 `pydantic` 和 `error`，它们的 IDF 自动趋近于 0；而高区分度的 **`ValidationError`、`alias`、`TypeAdapter`** 的 IDF 飙高，自动主宰排序！",
                    "**③ 文档长度归一化（超参数 `b`，默认 `0.75`）**：归一化因子 $K = 1 - b + b \\cdot \\frac{|D|}{\\text{avgdl}}$。当某篇文档长度 $|D|$ 远超全库平均长度 $\\text{avgdl}$ 时，分母变大、得分被合理压低；短小精悍、高密度命中关键词的 Issue 得分反而更高！若业务文档本身字数差不多（如短标题库），可以把 `b` 调小（如 `0.3`）。",
                    "**④ 多字段加权（BM25F）**：工程中给 `title`、`exception_types`、`body` 分别设字段权重（例如标题权重 3.0、正文 1.0），在算融合词频前先按字段加权，避免单字段饱和过早。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：不同查询之间的 BM25 原始分拿来做绝对阈值截断 & 忽略同义词零词法重叠",
                "body": "① **拿 BM25 原始分数设固定绝对阈值（如 `if bm25_score < 5.0: reject`）**：BM25 的总分是所有查询词得分的**累加和**，一个 10 个词的长查询轻轻松松拿到 25 分，一个 2 个词的精准查询满分可能才 4 分！**BM25 分数只在同一次查询内部有相对排序意义，绝不能跨查询当绝对置信度阈值！**② **迷信 BM25 能解决一切检索**：BM25 本质仍是**精确词袋（Lexical Bag-of-Words）**，只要用户换一种说法（如用「递归引用死循环」代替 `RecursionError / forward ref`），零词项重叠就会直接 0 分，必须和稠密向量检索互补。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "在 IssueLens 的词法召回设计中，我们明确理解 PostgreSQL 原生 `ts_rank` 与 BM25 在全局 IDF 和长度饱和上的差距：在纯 PG 架构下用 `setweight` + `ts_rank_cd` + `pg_trgm` 构成词法基线，并在进入 RRF 融合时只取其**排序名次（Rank）**而非不可比的原始分；同时在离线实验与进阶架构演进路线中明确对比了接入 `pg_search`（ParadeDB BM25）或 ES BM25 后的召回增益。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "BM25 相比传统 TF-IDF 做了哪两项核心改进？公式里的 `k1` 和 `b` 两个超参数分别控制什么？",
                "keyPoints": ["引入词频饱和度避免堆词刷分", "引入基于平均长度 avgdl 的文档长度归一化", "k1 控制词频饱和速度（通常 1.2-2.0）", "b 控制文档长度惩罚强度（通常 0.75）"],
                "a": "相比传统 TF-IDF，BM25 做了两大核心改良：① **词频饱和度（TF Saturation）**，由 **`k1`**（常用 `1.2–2.0`）控制，词频增加到一定程度后边际收益迅速趋近上限 $k_1+1$，防止重复贴日志刷高分；② **文档长度归一化**，由 **`b`**（常用 `0.75`）控制，用文档长度与全库平均长度的比值 $|D|/\\text{avgdl}$ 惩罚超长注水文档，保护短小精悍的高密度文档。",
            },
            {
                "tier": "二面深挖",
                "q": "为什么在 RAG 或混合检索里，不能把「BM25 原始分直接加上向量余弦相似度」或者「设 `bm25_score > 8.0` 当全局过滤阈值」？",
                "keyPoints": ["BM25 分数无上界且随查询词数量与 IDF 剧烈波动", "余弦相似度固定在 [-1, 1] 两者量纲完全不可比", "BM25 仅在单次查询内具备相对排名意义", "应采用基于排名的 RRF 融合或先做查询内归一化"],
                "a": "因为 **BM25 分数是无上界的累加值**，受查询词个数、词项 IDF 大小和文档库规模影响极大（2 个常见词可能最高 3 分，8 个罕见报错词能飙到 40 分），而向量余弦相似度固定落在 `[-1, 1]`，两者**量纲与分布完全不同**！既不能直接相加，也不能设固定全局绝对阈值截断；工程上要么只取各自排序名次用 **RRF 融合**，要么先做查询内分布归一化再交由 Cross-Encoder 精排。",
            },
            {
                "tier": "三面工程",
                "q": "在一个包含 5,800 条 `pydantic/pydantic` Issue 的库里搜 `pydantic ValidationError alias`，BM25 的 IDF 会怎样分配这三个词的权重？面对「文档短但重复词多」或「语义同义词」BM25 又有什么天然局限？",
                "keyPoints": ["pydantic 全库泛滥 IDF 极低权重被自动压制", "ValidationError 与 alias 区分度高获得高 IDF 权重", "BM25 仍是字面词袋模型存在词汇鸿沟无法捕捉同义语义", "需与稠密向量检索混合互补解决语义召回"],
                "a": "在 `pydantic/pydantic` 库里几乎每条 Issue 都有 `pydantic`，它的 $n(t)$ 接近 $N$，**IDF 自动趋近于 0**，几乎不干扰排序；而区分度更高的 `alias` 和 `ValidationError` 会获得高 IDF 主导相关性。BM25 最大的天然局限是**词汇鸿沟（Vocabulary Mismatch）**：它本质仍依赖精确字面词项重叠，一旦用户用自然语言描述症状而没写出代码里的准确术语，BM25 就会漏召回，因此现代 RAG 必须用 **BM25 + 向量检索**双路互补。",
            },
        ],
        "interviewStandard": [
            "BM25 用「词频饱和度（`k1` 防刷词）+ 逆文档频率（IDF 奖励稀有专有词）+ 文档长度归一化（`b` 惩治超长注水文）」三大直觉修正了传统 TF-IDF 的缺陷，是词法检索的工业黄金标准。",
            "实践中我牢记 BM25 分数无固定上界、仅在单次查询内有相对序意义，不拿它设全局绝对阈值或与余弦分裸加，而是通过排名融合与语义向量检索互补。",
        ],
    },

    "3.2.1": {
        "readingMin": 8,
        "intuition": "文本 Embedding 就是把一句话翻译成高维语义空间里的「经纬度坐标」——意思越像的两句话坐标靠得越近；而**余弦相似度、点积和 L2 欧氏距离**就是量坐标远近的三把尺子，一旦做了 **L2 单位归一化**，三把尺子排出的名次竟然完全等价！",
        "kidAnalogy": (
            "想象地球仪上每个城市都有一对经纬度：北京和天津虽然名字里没有一个相同的字，但坐标贴得很近；北京和纽约坐标隔着半个地球。"
            "文本 Embedding 就是让 AI 当地理测绘员，给每条 Issue 算出一个 1,024 维的「意思坐标」——哪怕一条写「递归模型死循环」、另一条写「self-referencing model RecursionError」，一个字都不重合，它们在意思地图上却紧挨在一起！"
            "量两个点有多近有三把尺子：**余弦**只看从原点出发指的方向夹角像不像、**L2 欧氏距离**直接拿直尺量两点的直线距离、**点积**则把方向和箭头长短一起乘起来！"
        ),
        "tinyExample": (
            "• 三个核心公式：余弦 $\\cos(\\mathbf{u},\\mathbf{v}) = \\frac{\\mathbf{u}\\cdot\\mathbf{v}}{\\|\\mathbf{u}\\|\\|\\mathbf{v}\\|}$；点积 $\\mathbf{u}\\cdot\\mathbf{v} = \\sum u_i v_i$；欧氏距离 $L_2 = \\sqrt{\\sum (u_i - v_i)^2}$。\n"
            "• **单位归一化等价魔法**：当 $\\|\\mathbf{u}\\| = \\|\\mathbf{v}\\| = 1$ 时，$\\mathbf{u}\\cdot\\mathbf{v} = \\cos(\\mathbf{u},\\mathbf{v})$，且 $L_2^2 = 2 - 2\\cos(\\mathbf{u},\\mathbf{v})$ → **三者排序 100% 一致**！\n"
            "• pgvector 运算符速查：余弦距离 **`<=>`**（`1 - cos`，越小越像）、负内积 **`<#>`**（`-dot`）、L2 距离 **`<->`**。\n"
            "• 维度与存储：5,800 条 × 1,024 维 `float32` 向量 ≈ `5800 × 4KB` ≈ **23 MB**（极度轻量，轻松全进内存！）。"
        ),
        "coreTakeaways": [
            "**稠密向量（Dense Embedding）核心价值**：把非结构化文本压缩为固定维度实数向量（如 768/1024/1536 维），彻底跨越关键词检索的**词汇鸿沟**，实现同义语义与跨语言召回。",
            "**三大距离度量本质**：**余弦相似度**只关心向量方向夹角（不受文本长度/模长影响，文本检索首选）；**点积（Inner Product）**同时受方向与模长影响、无开方除法算得最快；**L2 欧氏距离**测高维直线距离。",
            "**L2 单位归一化等价定理**：主流文本 Embedding（如 OpenAI `text-embedding-3`、BGE-M3）输出均已做 **L2 单位归一化（$\\|\\mathbf{v}\\|=1$）**，此时**点积 = 余弦相似度**，且与 L2 距离严格单调等价，直接用点积（`<#>`）最省算力！",
            "**pgvector 算子与模型一致性铁律**：① **索引 `ops` 类（如 `vector_cosine_ops`）必须与查询运算符（`<=>`）严格一致**，否则索引完全失效；② **换 Embedding 模型必须全库重算向量**，不同模型向量空间互不可比！",
        ],
        "deepSections": [
            {
                "title": "为什么有了倒排索引和 BM25，还要把文字变成一串看不懂的浮点数向量？",
                "body": "关键词检索永远受限于「字面必须重合」。在 IssueLens 的真实场景中，一位中文或英文开发者可能提问：「嵌套的自定义类在序列化成 JSON 时报循环引用错」，而历史已关闭的黄金 Issue 标题却是 `Self-referencing GenericModel raises RecursionError on model_dump_json`。两条文本几乎没有共同词项，BM25 毫无头绪；而 **Embedding 模型**在预训练和对比学习（Contrastive Learning）中见过海量技术语料，会把这两句话投影到高维语义空间的同一个街区，一搜即中！",
            },
            {
                "title": "核心机制：Embedding 如何训练出来？余弦、点积、L2 怎么选？",
                "body": "理解 Embedding 的空间几何直觉，就能彻底分清三大距离度量并避免生产踩坑：",
                "bullets": [
                    "**① 对比学习（Contrastive Learning）塑造语义空间**：现代检索 Embedding 模型（如 BGE、E5、OpenAI text-embedding）基于 Transformer 编码器 + **InfoNCE 对比损失**训练——不断把「相关问题与正例文档」的向量往一块拉近，把「不相关负样本」推远。部分模型还支持 **MRL（Matryoshka 套娃表征）**，可直接截取前 512/1024 维在几乎不掉精度的前提下把存储和计算砍半。",
                    "**② 三大距离度量精准对比**：\n  - **余弦相似度（Cosine Similarity）**：只看两个向量之间的夹角 $\\theta$，自动消除了向量模长差异，因此是**文本语义检索的默认首选**（pgvector 余弦距离运算符为 **`<=>`**，值域 `[0, 2]`，等于 `1 - cos`）；\n  - **点积 / 内积（Dot Product / IP）**：$\\sum u_i v_i = \\|\\mathbf{u}\\|\\|\\mathbf{v}\\|\\cos\\theta$，计算只有乘加（最适合 CPU SIMD 加速），若向量未归一化会偏向模长大的热点向量（推荐系统常用，pgvector 用 **`<#>` 负内积** 以保持「越小越近」统一习惯）；\n  - **L2 欧氏距离**：衡量空间绝对直线距离（pgvector 为 **`<->`**），在图像特征或坐标回归中常见。",
                    "**③ 单位归一化（Unit Normalization）的数学等价性**：只要在入库和查询前把每个向量除以自身 L2 范数（$\\hat{\\mathbf{v}} = \\mathbf{v}/\\|\\mathbf{v}\\|$），所有向量都落在单位超球面上（$\\|\\hat{\\mathbf{v}}\\| = 1$）。此时：$\\hat{\\mathbf{u}}\\cdot\\hat{\\mathbf{v}} = \\cos(\\hat{\\mathbf{u}},\\hat{\\mathbf{v}})$，且 $\\|\\hat{\\mathbf{u}}-\\hat{\\mathbf{v}}\\|_2^2 = 2 - 2\\cos(\\hat{\\mathbf{u}},\\hat{\\mathbf{v}})$！**三者排序结果 100% 一模一样，而点积省去了分母开方和除法，吞吐最高！**",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：建索引和查询用了不同距离运算符 & 混用两代 Embedding 模型",
                "body": "① **pgvector 索引操作符类与查询运算符不匹配**：建索引时写了 `vector_cosine_ops`（对应 `<=>`），写 SQL 查询时随手敲了个 `<->`（L2 距离）——PostgreSQL 不会报错，但会**静默放弃索引退回全表扫描**！务必一一严格配对：`vector_cosine_ops ↔ <=>`、`vector_ip_ops ↔ <#>`、`vector_l2_ops ↔ <->`。② **新数据换了新 Embedding 模型却没回刷老数据**：不同 Embedding 模型（甚至同模型的不同维度/版本）的坐标系完全独立、毫无几何对应关系，绝不能把两个模型算出的向量放进同一列比较，工程上建议在表或元数据里**显式记录 `embedding_model` 版本号**！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 为 5,800+ 条 Issue 的标题+正文分块生成 L2 单位归一化后的 1024/1536 维 Embedding 存入 PostgreSQL `vector(d)` 列，查询统一使用余弦距离运算符 **`<=>`**（对应 `1 - (embedding <=> $1)` 作为语义相似度），并强制把模型名称写入配置与表元数据防止版本混用；实测 5.8k 条数据总向量仅约 23–35MB，精准补齐了用户自然语言描述与底层报错术语之间的语义鸿沟。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "余弦相似度、点积（Inner Product）和 L2 欧氏距离有什么区别？文本检索一般首选哪一个？",
                "keyPoints": ["余弦只看方向夹角不受向量模长影响", "点积受方向和模长共同影响但计算最快", "L2 衡量高维空间绝对直线距离", "文本语义检索首选余弦相似度（归一化后等价于点积）"],
                "a": "**余弦相似度**只度量两个向量的方向夹角，天然免疫向量模长差异，因此是**文本语义检索默认首选**；**点积**同时包含方向与模长，只需乘加运算最快（常用于把热度编码进模长的推荐场景）；**L2 欧氏距离**测两点绝对直线距离。在 pgvector 中它们分别对应 `<=>`、`<#>`（负内积）和 `<->`。",
            },
            {
                "tier": "二面深挖",
                "q": "为什么很多 Embedding 模型文档里说「向量已做 L2 归一化，推荐直接用点积（Inner Product）替代余弦相似度」？背后的数学依据是什么？",
                "keyPoints": ["L2 归一化后所有向量模长恒为 1", "余弦公式分母为 1 故 cos 严格等于点积", "L2 距离平方等于 2 - 2*cos 严格单调等价", "点积省去求模开方与除法，SIMD 向量化计算更快"],
                "a": "当向量做过 **L2 单位归一化**（$\\|\\mathbf{u}\\| = \\|\\mathbf{v}\\| = 1$）后，余弦公式 $\\frac{\\mathbf{u}\\cdot\\mathbf{v}}{\\|\\mathbf{u}\\|\\|\\mathbf{v}\\|}$ 的分母恒等于 `1`，**余弦相似度在数学上就严格等于点积**；同时 $L_2^2 = \\|\\mathbf{u}\\|^2 + \\|\\mathbf{v}\\|^2 - 2\\mathbf{u}\\cdot\\mathbf{v} = 2 - 2\\cos\\theta$，说明 L2 距离与余弦也是严格单调反序等价的。既然排序 100% 一致，直接算**点积**省去了平方和、开方和除法运算，CPU/SIMD 吞吐最高！",
            },
            {
                "tier": "三面工程",
                "q": "在 PostgreSQL `pgvector` 里上线向量检索，有哪些容易静默踩坑的工程细节？如果业务要升级到新一代 Embedding 模型怎么平滑迁移？",
                "keyPoints": ["索引 ops 类（如 vector_cosine_ops）必须与查询算子（<=>）严格一致", "不同 Embedding 模型向量空间互不可比严禁混存", "表元数据记录 embedding_model 版本号防混用", "升级模型采用新增列/双表离线回填再原子切换零停机"],
                "a": "第一大坑是**算子不匹配**：建索引配 `vector_cosine_ops` 但 SQL 写了 `<->` 会静默退化为全表扫，必须一一对应。第二大坑是**跨模型混查**：不同模型甚至不同维度的向量坐标系毫无关系，必须全库统一模型并在配置/元数据记录版本。平滑升级模型采用**双列/蓝绿回填**：先加新列 `embedding_v2` 离线全量算完并建好索引，再把查询流量原子切到新列，验证无误后删旧列。",
            },
        ],
        "interviewStandard": [
            "文本 Embedding 通过对比学习把语义映射到高维空间弥补词汇鸿沟；在 L2 单位归一化下，余弦相似度、点积和 L2 距离排序完全等价，工程上常用余弦（`<=>`）或更省算力的点积（`<#>`）。",
            "落地 `pgvector` 时严守「索引 ops 与查询算子严格配对」和「记录 `embedding_model` 版本、换模型双列离线回填切换」两条纪律，防止静默失效或跨空间乱排。",
        ],
    },

    "3.2.3": {
        "readingMin": 8,
        "intuition": "不是所有向量库一上来都要建 HNSW 索引！在 IssueLens 5,800 条的轻量规模下，**精确扫描（Exact Scan）全在内存里只需几毫秒且 100% 召回**，比建 HNSW 更快更省内存；建 HNSW 索引的真正意义是应对**十万到百万级**时的延迟/召回/内存三角权衡！",
        "kidAnalogy": (
            "假如你要在一个 30 人的小班里找身高最接近 165cm 的 5 位同学，一眼扫完全班（精确扫描）只要 3 秒钟，而且 100% 不会漏人——根本没必要先花半小时在教室里拉绳子建一张立体交通图！"
            "但如果是全北京市 100 万名中学生，挨个量身高就得忙到明年；这时才需要建 **HNSW 高速路网**：先坐飞机从顶层大城市大跨步跳到目标区，再换地铁，最后在小区里步行微调——只需 1 秒就能找到几乎最像的 5 个人（98% 召回），代价是牺牲 2% 边缘漏网、并多占一倍内存存地图！"
        ),
        "tinyExample": (
            "• **5,800 条实测对比（1024 维 `float32`，共 ~23MB）**：Exact Scan 顺序暴力扫耗时 **4–9 ms**、**Recall = 100%**、**索引内存 0 MB**；建 HNSW 额外占 **~45 MB 内存**，且在如此小规模下延迟几乎无优势甚至可能丢掉 2% 边缘真结果！\n"
            "• **100 万条规模对比（1024 维，~4GB）**：Exact Scan 暴涨至 **800–2,000 ms** 不可用；HNSW 稳定在 **5–15 ms**（提速 **100 倍**），Recall@10 约 **95%–99%**。\n"
            "• **HNSW 三大核心参数**：`m=16`（单节点连边数）、`ef_construction=64`（建图搜索深度）、查询期动态调 **`SET hnsw.ef_search = 100`**（越大召回越高、耗时略增，**无需重建索引**）。\n"
            "• **工程结论**：IssueLens 默认 5.8k 规模跑 **Exact Scan 基线**，同时保留可选 HNSW 迁移与压测脚本用于演示十万/百万级扩展权衡！"
        ),
        "coreTakeaways": [
            "**Exact Scan（暴力精确扫描）基线**：逐条算距离，**100% 召回、零索引内存开销、零建图时间**；在 **< 5 万条**（如 IssueLens 5.8k）数据全驻内存时仅个位数毫秒，是最优选择！",
            "**HNSW（分层导航小世界图）原理**：类似「高维空间里的多级跳表」——顶层稀疏长跳快速逼近目标区域，逐层下沉到底层稠密图贪心细搜，把 $O(N)$ 压到近似 **$O(\\log N)$**。",
            "**三大核心超参调优**：建图期 **`m`**（每个节点的双向连边数，决定图连通度与内存开销）与 **`ef_construction`**（建图候选队列大小，决定建图耗时与图质量）；查询期 **`ef_search`**（动态控制查图广度，实时权衡延迟与 Recall）。",
            "**HNSW 的两大代价**：① **极度吃内存**（图结构 + 向量常驻 RAM，约为原始向量的 1.5–2.5 倍）；② **带 `WHERE` 过滤容易引发召回空洞（Post-filtering 问题）**，pgvector 0.8+ 引入 **`hnsw.iterative_scan`** 缓解。",
        ],
        "deepSections": [
            {
                "title": "为什么面试官一听你说「5,800 条数据我直接建了 HNSW 索引加速」反而会皱眉？",
                "body": "脱离数据规模谈优化是工程大忌！我们来算一笔小学算术账：5,800 条 1,024 维 `float32` 向量总共只有 **`5,800 × 4KB ≈ 23 MB`**——连一块现代 CPU 的 L3 缓存或 PostgreSQL `shared_buffers` 的零头都不到！现代 CPU 用 AVX2/NEON SIMD 指令线性扫完 23MB 只要 **几毫秒**，还能拿到 **100% 精确召回、零索引构建成本、零带 `WHERE` 过滤掉召回的坑**。在 5.8k 规模盲目上 HNSW，既浪费内存、又拉慢入库、还白白把召回率从 100% 降成 96%！",
            },
            {
                "title": "核心机制：HNSW 分层图原理、三大超参三角权衡与 `WHERE` 过滤陷阱",
                "body": "只有当数据跨过 **5 万–10 万条**向百万级迈进，Exact Scan 延迟突破 50–100ms 时，**ANN（近似最近邻）索引 HNSW** 才真正大放异彩：",
                "bullets": [
                    "**① HNSW（Hierarchical Navigable Small World）分层导航原理**：把所有向量组织成多层图（极像一维跳表 SkipList 的高维升级版）。最顶层只有寥寥几个「枢纽节点」，边很长，负责一两步大跨度空降到目标语义区域；每往下一层节点变密、边变短，直到第 0 层包含全部节点做局部贪心精搜。这样把全量 $O(N)$ 扫降为接近 **$O(\\log N)$**！",
                    "**② 建图与查询三大超参（召回 / 延迟 / 内存三角）**：\n  - **`m`（默认 16）**：每个节点在每层的最大连边数。`m` 越大，图越四通八达、**高维 Recall 越高**，但**内存占用和建图时间线性飙升**；\n  - **`ef_construction`（默认 64）**：插入新节点寻找近邻时的动态候选集宽度。调大（如 128/200）只增加建图时间、不增加内存，能显著提升图结构质量；\n  - **`ef_search`（默认 40）**：**查询期可实时修改**（`SET LOCAL hnsw.ef_search = 100;`），完全不用重建索引！调大 `ef_search` 就能多探索几个邻居，直接把 Recall 从 92% 拉到 99%，代价是查询耗时轻微增加。",
                    "**③ 内存占用与 `WHERE` 过滤召回不足问题**：HNSW 必须整张图常驻内存性能才稳（否则随机跳指针触发磁盘随机 I/O 惨不忍睹）。另一个高频线上坑是**后过滤（Post-filtering）**：比如 `WHERE state = 'open' ORDER BY embedding <=> $1 LIMIT 10`，如果 `open` 只占全表 5%，HNSW 按默认 `ef_search=40` 找出 40 个最近邻再过滤 `state='open'`，可能最后只剩 2 条连 Top-10 都凑不齐！pgvector 0.8+ 提供 **`SET hnsw.iterative_scan = relaxed_order`**，凑不够时自动继续扩展搜图直到凑满 `LIMIT`。",
                    "**④ 顺带区分 IVFFlat**：pgvector 另一种 ANN 索引 `IVFFlat` 先把向量 K-Means 聚成 `lists` 个桶，建索引快、内存小，但数据分布漂移需定期重建且召回不如 HNSW 稳，生产首选 HNSW。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：小规模迷信 HNSW 丢召回 & 建图时 `maintenance_work_mem` 太小导致建索引慢十倍",
                "body": "① **5.8k 规模不测基线直接上 HNSW**：既没有速度提升，还会在带 `WHERE` 过滤（如按版本号/状态过滤）时悄悄返回不足 Top-K 条结果。② **百万级建 HNSW 时忘了调大 `maintenance_work_mem`**：PostgreSQL 默认 `maintenance_work_mem` 只有 64MB，如果 HNSW 图放不下这个内存预算，建索引时会退化为疯狂刷盘，建 50 万条要跑几小时；建图前显式执行 **`SET maintenance_work_mem = '2GB'`** 可提速数十倍！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 在 W03 明确采取**「实测驱动、不盲目炫技」**的工程策略：在 5,800 条 `pydantic/pydantic` 数据集上，默认使用 **Exact Scan（精确扫描）**作为生产基线（实测 < 10ms、100% 精确召回、与任意 `WHERE` 过滤天然 100% 兼容）；同时在评测脚本中专门搭建了可选 HNSW 索引对比实验（测试 `m=16, ef_construction=64` 与不同 `ef_search` 下的 Recall/延迟/内存曲线），清晰展示十万至百万级扩容时的参数调优方法论。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "你的 IssueLens 项目里大约有 5,800 条 Issue，向量检索为什么默认用精确扫描（Exact Scan）而不强行上 HNSW 索引？什么规模才需要建 HNSW？",
                "keyPoints": ["5.8k 条 1024 维向量仅约 23MB 全驻内存", "Exact Scan 仅几毫秒、100% 召回且零索引内存开销", "小规模上 HNSW 反而丢召回、加写放大且易遇过滤不足", "数据跨过 5万-10万级暴力扫破 50-100ms 时再引入 HNSW"],
                "a": "5,800 条 1,024 维浮点向量总计只有约 **23MB**，全在内存里跑 SIMD **Exact Scan** 仅需个位数毫秒，不仅比查图还快，还享受 **100% 精确召回、零额外内存和任意 `WHERE` 过滤零损失**。只有当向量规模超过 **5 万–10 万条**向百万级增长、暴力扫延迟超过 50–100ms 成为瓶颈时，建 **HNSW** 才真正划算。我保留 HNSW 对比实验是为了验证十万/百万级扩展时的召回与延迟权衡。",
            },
            {
                "tier": "二面深挖",
                "q": "讲一下 HNSW 的核心检索原理，以及 `m`、`ef_construction`、`ef_search` 这三个参数分别如何影响召回率、延迟和内存？",
                "keyPoints": ["分层导航小世界图类似多级跳表从粗到细贪心逼近", "m 控制单节点连边数，增大提召回但内存和建图时间上涨", "ef_construction 控制建图搜索宽度，增大提图质量仅慢建图", "ef_search 查询期动态可调，增大提召回增延迟无需重建索引"],
                "a": "**HNSW** 构造多层近邻图（高维跳表思想）：顶层稀疏长边快速空降目标语义区，逐层向下进入稠密底层贪心细搜，复杂度近似 $O(\\log N)$。三大参数分工：**`m`** 决定每个节点的最大连边数，调大提升召回但内存占用与建图变慢；**`ef_construction`** 决定建图时的候选队列宽度，调大让图更优但不占额外内存；**`ef_search`** 在**查询时动态调整**（无需重建索引），调大就能用少量延迟换取更高 Recall。",
            },
            {
                "tier": "三面工程",
                "q": "在 pgvector 中使用 HNSW 索引并带有高选择性 `WHERE` 过滤条件（比如只查最近 7 天或某版本的 Issue）时，常出现「明明库里有 20 条却只返回 3 条」的怪现象，底层原因是什么？怎么解决？",
                "keyPoints": ["HNSW 默认采用后过滤（Post-filtering）先搜图再 WHERE 过滤", "ef_search 候选集内满足过滤条件的行不足导致截断", "pgvector 0.8+ 开启 hnsw.iterative_scan 迭代扩展补齐", "也可按高频过滤维度建局部索引或调大 ef_search"],
                "a": "这是经典的 **HNSW 后过滤（Post-filtering）召回空洞**：pgvector 先在全局 HNSW 图里搜出 `ef_search`（如 40）个最近邻，再用 `WHERE` 条件过滤——如果该过滤条件命中率只有 5%，40 个里刷完可能只剩 2 条，凑不够 `LIMIT 10`！三种解法：① 升级 pgvector 0.8+ 并开启 **`SET hnsw.iterative_scan = relaxed_order`**，不够 `LIMIT` 时自动沿图继续迭代扩搜；② 对固定枚举维度建 PostgreSQL **部分索引（Partial Index，如 `WHERE state = 'open'`）**；③ 针对该查询临时调大 `hnsw.ef_search`。",
            },
        ],
        "interviewStandard": [
            "在 IssueLens 5.8k 条规模（向量总计仅 ~23MB）下，我实测验证了 Exact Scan 只需个位数毫秒且 100% 召回，因此坚持以 Exact Scan 为生产基线，避免小规模盲目建索引带来内存开销与过滤掉召回。",
            "针对十万到百万级扩容，我做了 HNSW 压测对比，清晰掌握 `m`/`ef_construction`/`ef_search` 在召回-延迟-内存间的三角权衡，以及用 pgvector 0.8 `iterative_scan` 解决带 `WHERE` 后过滤召回不足的方案。",
        ],
    },

    "3.2.4": {
        "readingMin": 7,
        "intuition": "架构演进最忌讳「拿牛刀杀鸡」：在 **50 万–100 万向量以内**，单库 PostgreSQL + `pgvector` + `GIN/pg_trgm` 凭借 **ACID 强一致和零双写运维**完胜一切分布式组合；只有真正撞上内存天花板、高 QPS 或千万级水平扩展红线时，才顺理成章拆出独立向量库（Milvus/Qdrant）+ ES！",
        "kidAnalogy": (
            "开一家刚起步、每天 200 位客人的精品咖啡馆，老板把收银台、咖啡机和点心柜全放在一间店里（单库 PostgreSQL）最省钱、最快、永远不会出错账！"
            "如果刚开业就非要租三栋楼——一栋专门烤豆子（ES）、一栋专门做冷链仓库（Milvus）、一栋专门收银（PG），光每天派卡车在三栋楼之间来回运货对账（数据同步一致性）就能把老板累垮！"
            "只有当你发展成全国 500 家连锁店、一间店彻底塞不下机器和客流时，才是把烘焙厂和冷链仓拆出来的最佳时机！"
        ),
        "tinyExample": (
            "• **阶段 1（< 50 万向量、QPS < 100，如 IssueLens 5.8k）**：**单库 PostgreSQL（`pgvector` + `GIN` + `pg_trgm`）**——单事务强一致、原生任意 `JOIN/WHERE`、零数据同步管道、单机仅需几百 MB–几 GB 内存。\n"
            "• **阶段 2（50 万–500 万向量）**：升级 PostgreSQL（`halfvec` float16 内存砍半 / `bit` 二值量化 + `pgvectorscale` DiskANN + 读写分离），继续享受单库红利。\n"
            "• **阶段 3（> 500 万–千万级向量，或 QPS > 500 / 严苛多租户隔离）**：拆出 **Qdrant / Milvus（分布式分片、量化压缩、原生混合过滤）+ Elasticsearch（分布式 BM25 与复杂聚合）**。\n"
            "• **拆分同步机制**：PostgreSQL 仍作主事实库（Source of Truth），通过 **Outbox 模式或 Debezium CDC** 异步同步至 ES 与向量库，接受秒级最终一致性。"
        ),
        "coreTakeaways": [
            "**单库 `pgvector` 的压倒性优势（中小规模）**：业务数据、元数据、倒排索引与向量同在一库——享有 **ACID 事务强一致**（删一条 Issue 向量同时消失）、**任意复杂 SQL `JOIN/WHERE`**、**零双写同步运维负担**。",
            "**触发拆分的 4 条硬工程红线**：① **单机内存成本失控**（千万级 1536 维 HNSW 图需 100GB+ RAM）；② **读写资源争抢**（高频向量计算与重写入打满 PG 主库 CPU 拖垮核心 OLTP 交易）；③ **水平分片与高 QPS 瓶颈**；④ **极细粒度全文相关性调权与多维聚合**（需 ES 完整 BM25F/中文分词/聚合分析）。",
            "**独立向量库（Milvus / Qdrant）的核心不可替代能力**：**分布式水平分片与多副本高可用**、**高级量化压缩（SQ8/PQ/BQ）与磁盘索引（DiskANN）**、**专用 SIMD/GPU 加速与原生租户/标量融合过滤**。",
            "**平滑拆分架构（CDC / Outbox）**：拆分后始终坚持 **PostgreSQL 作为唯一事实源（Single Source of Truth）**，绝不在业务代码里裸写双库，而通过 **Transactional Outbox / Debezium CDC** 异步投递至向量库与 ES，并保留离线全量重建能力。",
        ],
        "deepSections": [
            {
                "title": "面试高频灵魂拷问：「你为什么只用了 PostgreSQL + pgvector，没上 Milvus 和 Elasticsearch？」",
                "body": "这是最容易区分「背简历堆组件」和「真懂架构权衡」的一道题！很多同学为了简历好看，5,000 条数据硬生生挂了一套 PG + Redis + Milvus + Elasticsearch 四件套，结果面试官追问一句「PG 提交成功但 Milvus 写入超时怎么保证一致性？」当场哑火。真正高级的架构回答永远是**以规模和约束为依据**：在 5,800 条到几十万条的规模下，引入独立向量库和 ES 带来的双写一致性、同步延迟和运维复杂度远大于收益；**单库 PG 是当前阶段综合 ROI 最高的架构**。",
            },
            {
                "title": "核心机制：清晰的三阶段规模演进分界与技术切换判据",
                "body": "把数据量、QPS、内存占用和一致性需求量化成三档演进路线，任何规模追问都能从容拆解：",
                "bullets": [
                    "**① 阶段一（< 50 万向量、QPS < 100）：单库 PostgreSQL + `pgvector` 全栈通吃**：例如 IssueLens 的 5.8k 条（甚至扩张到 50 万条，采用 `halfvec` 半精度仅 ~1GB 向量），同库事务原子更新 `issues`、`issue_signals`、`tsv` 和 `embedding`，彻底消灭分布式双写不一致，运维只需备份一个库！",
                    "**② 阶段二（50 万–500 万向量）：PG 内部压榨极限**：在急着拆系统前，PostgreSQL 还有三张底牌——将 `float32` 换成 **`halfvec`（float16，内存和磁盘直接砍半、精度几乎无损）** 或二值量化、挂**只读副本（Read Replica）**把检索流量和主库写入隔离、或引入基于磁盘的 `pgvectorscale`（StreamingDiskANN）突破纯内存上限。",
                    "**③ 阶段三（> 500 万–千万级向量 / 高并发 QPS / 复杂多租户）：正式拆分 Milvus/Qdrant + ES**：当撞上以下任意两条红线时启动拆分——(a) HNSW 纯内存成本飙升，需要 **Qdrant/Milvus 的分布式水平分片、标量/乘积量化（SQ8/PQ）与 DiskANN 磁盘检索**；(b) 检索 CPU 与核心 OLTP 写入互相拖死，需彻底计算存储隔离；(c) 业务需要极其精细的 **ES 分布式 BM25、自定义同义词典、中文分词及亿级日志聚合分析**；(d) 上千个 B2B 租户需要硬隔离的独立 Collection/分区。",
                    "**④ 拆分后的唯一事实源与同步架构**：拆出 Milvus/Qdrant + ES 后，切忌在业务接口里串行写三个库（一个失败全乱套）。标准解法是以 **PostgreSQL 为唯一事实源**，写库同时往同事务 **`outbox_events`** 表记一条变更事件（或直接监听 PG WAL 的 **Debezium CDC**），由异步消费者**按 `issue_id` 幂等 Upsert/Delete** 写入向量库和 ES，接受亚秒级最终一致性。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：小规模过度拆库自找分布式一致性噩梦 & 业务代码硬双写三库不加 Outbox",
                "body": "① **数据不到 1 万条就强上三套存储**：本地开发容器内存直接吃爆 8GB，CI 跑不起来，删一条 Issue 忘了删向量库导致搜索蹦出 404「幽灵文档」。② **拆分后直接在路由里顺序 `await pg.save(); await es.index(); await qdrant.upsert()`**：只要第三步网络抖动超时，三个库数据永久分裂且没法自动补偿！跨库同步必须走 **Transactional Outbox 或 CDC 异步事件流** + 幂等消费。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 面向 5,800+ 条 `pydantic/pydantic` Issue（即便扩展到 50 个热门开源仓库 ~30 万条），坚决选择 **PostgreSQL 单库一体化（业务表 + `tsvector` GIN + `pg_trgm` + `pgvector`）**，并在代码层把检索逻辑封装在统一的 **`RetrievalRepository` 抽象接口**之后——当前零成本享受 ACID 强一致，未来一旦演进到千万级全网 Issue 搜索，只需替换 Repository 后端实现对接 Qdrant + ES，上层 RRF、Rerank 和 Agent 零改动！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "为什么你的项目选择用 PostgreSQL + `pgvector`，而不是一上来就用 Milvus/Qdrant 和 Elasticsearch？",
                "keyPoints": ["当前 5.8k 到数十万规模单库 PG 性能与内存绰绰有余", "同库享受 ACID 事务强一致杜绝幽灵文档与双写延迟", "原生支持任意复杂 SQL JOIN 与结构化条件过滤", "大幅降低部署运维成本避免过早过度设计"],
                "a": "架构选型必须匹配数据规模。在 5.8k 到几十万条向量的区间内，单库 **PostgreSQL + `pgvector` + `GIN/pg_trgm`** 延迟在个位数毫秒，且最大优势是**单事务 ACID 强一致**（更新/删除 Issue 时向量与倒排索引原子同步、零同步延迟）、能直接做复杂 SQL `JOIN/WHERE` 过滤、且运维和资源成本极低，绝不为了堆砌简历名词而自找跨库一致性灾难。",
            },
            {
                "tier": "二面深挖",
                "q": "那到了什么规模或出现哪些具体信号时，你会决定把检索从 `pgvector` 拆出到独立的向量库（Milvus/Qdrant）和 Elasticsearch？",
                "keyPoints": ["向量规模突破数百万至千万级单机 HNSW 内存成本失控", "高 QPS 向量检索与主库 OLTP 写入争抢 CPU/IO", "需要分布式水平分片、高级量化（SQ8/PQ）与 DiskANN", "需要 ES 级分布式精细 BM25、自定义分词与海量多维聚合"],
                "a": "我盯四条硬信号触发拆分：① **规模与内存红线**：向量跨过数百万到千万级（即便用 `halfvec` 与读写分离仍逼近单机 RAM 上限），需要 **Milvus/Qdrant 的分布式分片、量化压缩（SQ8/PQ）和磁盘索引 DiskANN**；② **吞吐与资源隔离**：高 QPS 检索与高频主库写入互相打爆 CPU；③ **复杂多租户隔离**；④ **词法精排升级**：业务需要 **Elasticsearch** 的分布式 BM25、复杂同义词典与实时聚合分析。",
            },
            {
                "tier": "三面工程",
                "q": "如果真拆出了 PostgreSQL + Qdrant + Elasticsearch 三套存储，如何保证三者的数据一致性，避免「数据库删了但向量库还能搜出来」？",
                "keyPoints": ["PostgreSQL 保持唯一事实源（Single Source of Truth）", "严禁应用层直接裸三写，改用 Transactional Outbox 或 Debezium CDC", "消费端按 issue_id 幂等 Upsert/Delete 实现最终一致", "检索后以主库/元数据兜底校验并支持离线全量重建"],
                "a": "核心原则是把 **PostgreSQL 锁死为唯一事实源**，绝不在业务代码里同步裸写三库。标准工程架构是采用 **Transactional Outbox 模式**（或监听 PG WAL 的 **Debezium CDC**）：业务改表同时在同一事务写入变更事件，异步 Worker 订阅事件并按 `issue_id` 幂等同步（Upsert/Delete）到 Qdrant 和 ES，接受亚秒级最终一致性；同时配齐离线定时对账与一键全量重建流水线，彻底消除幽灵文档。",
            },
        ],
        "interviewStandard": [
            "我坚持按规模演进选型：在几十万向量以内用单库 PostgreSQL（`pgvector` + `GIN` + `pg_trgm`）吃透 ACID 强一致、零双写和低运维红利，并在代码层做好 `RetrievalRepository` 抽象。",
            "当未来触及千万级内存瓶颈、高 QPS 资源争抢或复杂分布式 BM25 需求时，再以 PG 为唯一事实源、通过 Outbox/CDC 异步同步平滑拆出 Milvus/Qdrant 与 Elasticsearch。",
        ],
    },

    "3.3.1": {
        "readingMin": 8,
        "intuition": "混合检索之所以是 RAG 必选项，是因为**关键词死守精确报错与版本号、向量兜底同义语义改写**，缺一不可；而在建索引前先**滤掉 Bot / `wontfix` 噪音**、把**长正文与高价值评论分块再映射回 `issue_id`**，才能让招回来的全是干货！",
        "kidAnalogy": (
            "假如你要帮同学找「全校哪道数学压轴题和眼前这道最像」，光靠「查题干里一模一样的数字和公式」（关键词）会漏掉换了字母的同类型题；光靠「凭感觉看大概讲什么章节」（向量）又会把「三角函数第 3 题」和「三角函数第 8 题」混成一团——两招合体才百发百中！"
            "更关键的是，翻题库前你得先把涂鸦页和老师批注「这题不考（`wontfix`）」的废页撕掉（**前置噪音过滤**）；"
            "而且如果一道题的精妙解法藏在后面 5 页同学讨论里，要把正文和每条高赞评论拆成小卡片分别建目录，找到卡片后再标明它们都属于「第 108 号题」，绝不让同一道题的 5 张卡片霸占全部前 5 名！"
        ),
        "tinyExample": (
            "• **双路互补实例**：搜 `'pydantic 2.9.2 TypeAdapter ValidationError'` → 关键词/`pg_trgm` 精准死锁 `2.9.2` 与 `TypeAdapter`；搜 `'递归模型序列化死循环'` → 向量精准召回 `'Self-referencing model RecursionError'`。\n"
            "• **前置噪音过滤清单**：入库/检索过滤掉 `author` 为 `github-actions[bot]`/`stale[bot]` 的水评，跳过标签含 `wontfix`、`invalid`、`design-discussion`、`question`（按模式可选）的非 Bug 噪音。\n"
            "• **评论与正文分块映射 `issue_id`**：Issue #4512 拆成 1 个标题+正文块 + 3 个高价值维护者评论块，均挂外键 `issue_id = 4512`。\n"
            "• **Issue 级去重聚合（Max-Score Pooling）**：检索命中 3 个块都属于 `#4512`（分值 `0.91, 0.85, 0.78`）→ 合并为 1 条 `#4512`（取最高分 `0.91` 并记录最佳证据块 ID），绝不占满 3 个坑位！"
        ),
        "coreTakeaways": [
            "**混合检索（Hybrid Search）不可替代性**：**关键词/Trigram 路**保住版本号、报错类名、函数名等精确符号零漂移；**稠密向量路**跨越词汇鸿沟捕捉同义症状与跨语言描述，两路天然正交互补。",
            "**前置噪音过滤（Garbage In, Garbage Out）**：在切片入库与召回前过滤 **Bot 自动消息**（`[bot]`/`dependabot`/`stale`）、**非技术解决类标签**（`wontfix`/`design-discussion`）与无意义 `+1` 水评，大幅提升语料信噪比。",
            "**正文与高价值评论分块映射 `issue_id`**：GitHub Issue 的真正根因与 Workaround 往往藏在维护者的**评论区**里；将正文和精选评论拆分为独立 Chunk 编码，全部绑定 **`issue_id`**。",
            "**Chunk → Issue 聚合去重**：召回后按 **`issue_id` 分组去重（取最高分 Max-Score 兼保留命中证据块）**，避免单条长 Issue 的多个分块霸占全部 Top-K 席位。",
        ],
        "deepSections": [
            {
                "title": "单用关键词或单用向量检索，在真实技术排障里为什么都会惨烈翻车？",
                "body": "在 GitHub Issue 分诊场景里，单路检索有两个无法克服的死穴：① **纯关键词检索遇到「描述方式不同」直接哑火**——用户写「JSON 导出时字段别名没生效」，而历史 Issue 写的是 `serialization_alias ignored in model_dump`，零关键词重叠导致漏召回；② **纯向量检索遇到「精确技术标识符」严重失真**——Embedding 模型眼里 `pydantic 2.8.1` 和 `pydantic 2.9.2`、`ValidationError` 和 `PydanticUserError` 在高维语义空间几乎贴在一起，根本分不清版本号和具体类名差异！只有**关键词 + 向量混合检索**才能双剑合璧。",
            },
            {
                "title": "核心机制：前置噪音过滤 + 正文/评论分块 + `issue_id` 映射归并",
                "body": "很多团队做混合检索效果不好，其实不是算法不行，而是**喂进索引的语料太脏、粒度不对**！IssueLens 在检索前加了三道硬核工程净化：",
                "bullets": [
                    "**① 前置噪音过滤（入库清洗 + 标签策略）**：真实 GitHub 仓库里至少有 20%–35% 的内容是检索毒药——包括 **`github-actions[bot]` / `stale[bot]`** 发的千篇一律提醒、用户刷屏的 `+1` / `same here` 水评，以及标着 **`wontfix`**（官方明确不修的预期行为）、**`design-discussion`**（漫长开放式设计讨论，不是可落地 Bug 解法）的长贴。在入库分块阶段直接跳过 Bot 评论与超短无信息评论，并支持按标签前置过滤 `wontfix` / `design-discussion`，让 Top-K 留给真正有根因与解法的 Issue！",
                    "**② 正文与评论分块（Chunking）映射 `issue_id`**：一条热门 Issue 正文可能有 4,000 字，后面还跟着 40 条评论——如果只索引标题和正文，就会**漏掉维护者在评论区给出的真正根因和临时 Workaround**；如果把正文和 40 条评论硬拼成一条超长向量，Embedding 窗口（512–8192 token）直接截断且语义被严重稀释！正确做法是建立 `issue_chunks(chunk_id, issue_id, source_type['body'|'comment'], content, embedding)`，把正文和精选高价值评论（优先维护者/带代码块评论）切分成独立 Chunk，全部挂载到 **`issue_id`**！",
                    "**③ 召回后按 `issue_id` 聚合去重（Issue-Level Deduplication）**：向量检索查出来的是 Chunk 级 Top-50，很可能前 4 名全都是同一条热门大贴 `#4512` 的 4 个不同段落。如果直接返回给用户，Top-5 里重复出现 4 次同一条 Issue 体验极差！必须按 **`issue_id` 分组聚合**，采用 **Max-Score Pooling**（取该 Issue 下命中分最高的 Chunk 分数作为该 Issue 的向量路得分，同时记下「最关键的那块证据 Chunk ID」用于后续高亮引用）！",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：把 Bot 评论当维护者解答喂进向量库 & 忘了按 `issue_id` 去重导致 Top-5 全是同一贴",
                "body": "① **全量评论无差别入库**：很多仓库的 Bot 会在每条 Issue 下贴一段包含 `pydantic`、`reproducible example`、`version` 的长模板提示，如果不剔除 Bot 账号，所有包含这些词的查询都会把 Bot 废话排进前十，彻底污染召回质量！② **Chunk 检索后不做 `issue_id` 归并**：一条 20 块的超长 `design-discussion` 讨论贴会轻松霸占 Top-5 里的 3–4 个坑位，把真正匹配的 4 条其他独立 Issue 全部挤掉。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 在入库管道设置了明确的前置过滤器：剔除 `*[bot]` 评论、`len < 30` 的 `+1` 水评，并在元数据标注 `labels`（检索默认过滤 `wontfix`、`design-discussion` 等非可操作噪音，同时保留可选参数）；将正文与高价值评论分块存入 `issue_chunks` 并绑定 `issue_id`，在多路召回阶段执行 **Chunk 级精准匹配 → `issue_id` 级 Max-Score 聚合去重**，既精准捞出藏在评论区的官方解法，又保证最终 Top-5 是 5 条高度相关的独立 Issue。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "为什么 IssueLens 必须做「关键词 + 向量」混合检索，而不能只用纯向量检索或纯全文检索？",
                "keyPoints": ["关键词/Trigram 精准锁定版本号、报错类名与函数名", "纯向量对版本号与专有代码符号易发生语义漂移", "向量检索跨越词汇鸿沟捕捉同义症状与跨语言描述", "两路能力天然互补显著提升综合召回率"],
                "a": "两者正好互补彼此的致命盲区：**纯关键词**面对「换一种说法描述相同症状」或中英跨语言查询时会因为零字面重合而漏召回；**纯向量**虽然懂同义语义，但对 `pydantic 2.9.2`、`TypeAdapter`、`ValidationError` 这类精确技术符号区分极差，极易把不同版本或相近异常混为一谈。把关键词路和向量路结合起来，就能同时保住精确硬匹配与语义泛化召回。",
            },
            {
                "tier": "二面深挖",
                "q": "在构建 GitHub Issue 知识库时，为什么要做前置噪音过滤？为什么要把「正文和评论」分块并映射到 `issue_id`？",
                "keyPoints": ["跳过 Bot 模板回复与 +1 水评防污染索引信噪比", "过滤 wontfix / design-discussion 聚焦可操作 Bug 解法", "维护者根因分析与 Workaround 常藏在评论区不可丢弃", "正文与评论分块编码防超长截断与语义稀释"],
                "a": "首先，GitHub 仓库里充斥着大量 **`[bot]` 自动模板、`+1` 水评以及 `wontfix` / `design-discussion`** 讨论，如果不前置过滤，这些高词频噪音会大举挤占 Top-K。其次，很多 Issue 的真正根因和临时解法并不在楼主正文里，而在后面的维护者评论里；把正文和高价值评论拆成独立 Chunk 各自生成 Embedding 并统一绑定 **`issue_id`**，既避免超长文本拼接导致截断和语义稀释，又能精准命中藏在评论里的关键解答。",
            },
            {
                "tier": "三面工程",
                "q": "把每条 Issue 拆成多个正文/评论 Chunk 建向量索引后，在线检索阶段会出现什么「坑位霸占」问题？你怎么把 Chunk 级结果归并回 Issue 级？",
                "keyPoints": ["同一条热门长 Issue 的多个 Chunk 可能霸占全部 Top-K", "召回时先多取 Chunk 候选（如 Top-50/100）", "按 issue_id 分组聚合去重（Max-Score Pooling）", "保留命中最高分的证据 Chunk ID 供后续展示与引用"],
                "a": "如果直接拿 Chunk 级 Top-5 返回，同一条长 Issue 的 4 个片段可能瞬间占满 4 个坑位，挤掉其他高价值候选！标准做法是**多召回 + 按 `issue_id` 聚合去重**：向量路先多捞 Chunk 级 Top-60，再按 **`issue_id`** 分组，用 **Max-Score Pooling** 取每条 Issue 下最高分 Chunk 作为该 Issue 的代表分（也可对多块同中加微弱奖励），同时把命中的最佳 **`chunk_id`** 保留下来作为证据片段，最终输出无重复的 Issue 级候选池进入融合排序。",
            },
        ],
        "interviewStandard": [
            "混合检索用关键词/`pg_trgm` 死守版本号和精确报错类名、用向量兜底同义语义与跨语言表达；在入库前先过滤 Bot 回复、`+1` 水评及 `wontfix`/`design-discussion` 噪音保证语料信噪比。",
            "同时将正文与高价值评论独立分块编码并绑定 `issue_id`，在线召回后按 `issue_id` 做 Max-Score 聚合去重并保留最佳证据块，兼顾评论区解法召回与 Top-K 多样性。",
        ],
    },

    "3.3.2": {
        "readingMin": 8,
        "intuition": "关键词得分动辄 15.6、向量相似度永远在 0.82 左右，硬把两路分数直接相加等于「把体重公斤数和身高厘米数瞎加」；**RRF（倒数排名融合）只看每路的名次**，天生无视量纲差异，再叠加**版本/异常等确定性结构化信号加权**，让最靠谱的历史 Issue 稳登第一！",
        "kidAnalogy": (
            "假如学校评「年度全能之星」，要综合「数学卷面分（满分 100）」和「跳绳个数（有人能跳 240 个）」两项成绩。"
            "如果直接把两数相加，跳绳多跳 30 个就直接碾压数学考满分，彻底失真！"
            "RRF 的绝招是**不管具体分数，只看排名**：每项的第 1 名拿 $\\frac{1}{60+1}$ 分，第 2 名拿 $\\frac{1}{60+2}$ 分，两项排名分一加——只在单项排第 1 但另一项垫底的选手，会被「两项都稳居前 5」的全面选手稳稳反超！"
            "最后如果这位同学还满足「同年级 + 同报错类型」（结构化硬信号），再给一张有封顶的小红花加分，稳准狠！"
        ),
        "tinyExample": (
            "• **RRF 核心公式**：$\\text{RRF}(d) = \\sum_{r \\in \\{\\text{kw}, \\text{trgm}, \\text{vec}\\}} \\frac{w_r}{k + \\text{rank}_r(d)}$，工业标准常数 **$k = 60$**（名次 `rank` 从 1 开始）。\n"
            "• **双路协同反超演示（$k=60, w=1$）**：\n"
            "  - Issue A 仅向量第 1（关键词未进榜）：$\\frac{1}{61} = 0.0164$；\n"
            "  - Issue B 关键词第 3 + 向量第 4：$\\frac{1}{63} + \\frac{1}{64} = 0.0159 + 0.0156 =$ **0.0315** → **强势反超单路第一！**\n"
            "• **有界结构化信号加权**：$\\text{Final}(d) = \\text{RRF}(d) + \\min(B_{\\max},\\; \\alpha \\cdot \\mathbb{I}_{\\text{exc}} + \\beta \\cdot \\mathbb{I}_{\\text{ver}} + \\gamma \\cdot \\text{frame\\_overlap})$（加分封顶防覆盖主排序）。"
        ),
        "coreTakeaways": [
            "**为什么不能直接加权原始分**：BM25/`ts_rank` 无固定上界且随查询词数剧烈变化，余弦相似度高度集中在 `[0.6, 0.9]`，量纲与方差不可比；Min-Max 归一化对极值异常点又极敏感。",
            "**RRF（Reciprocal Rank Fusion）四大优势**：公式 $\\sum \\frac{w_r}{k + \\text{rank}_r(d)}$，**完全量纲无关（Scale-Invariant）**、无需训练调参、**强烈奖励多路交叉共识（Consensus）**，且常数 **`k=60`** 有效平滑头部名次防止单路第 1 过度垄断。",
            "**结构化信号有界加权**：利用 W02 提取的**异常类名命中、主版本号匹配、归一化堆栈帧重合度**施加**小幅度有界加分（Bounded Boost）**，在语义相近的候选中把「同版本+同报错」精准推上榜首。",
            "**加权上限铁律**：结构化加权总上限 $B_{\\max}$ 必须**与 RRF 量级匹配并严格封顶**（通常不超过单路 RRF 满分的 ~50%–80%），防止「仅碰巧同版本号但症状完全无关」的噪音贴反向碾压语义高分贴！",
        ],
        "deepSections": [
            {
                "title": "为什么把「0.5 × 关键词分 + 0.5 × 向量分」写进代码上线后，排序经常乱成一锅粥？",
                "body": "初做混合检索最爱写 `score = 0.5 * ts_rank + 0.5 * cosine_sim`，结果跑两天发现全是坑：① `cosine_sim` 在不同查询里经常密密麻麻挤在 `0.78–0.85` 之间（区分幅度仅 `0.07`），而 BM25 或 `ts_rank` 有时候最高才 `0.2`、有时候飙到 `18.0`，直接线性相加等于**让量级大的一路彻底吞并另一路**！② 换成 Min-Max 归一化到 `[0, 1]` 也有坑：如果某路根本没搜到好结果（最高分其实很烂，比如最高余弦只有 `0.31`），Min-Max 照样会硬把它拉成满分 `1.0`，把垃圾硬抬上榜！",
            },
            {
                "title": "核心机制：RRF 数学直觉、`k=60` 的奥秘与结构化信号加权设计",
                "body": "2009 年滑铁卢大学提出的 **RRF（Reciprocal Rank Fusion）** 至今仍是 Elasticsearch、Azure AI Search、OpenSearch 和工业界 RAG 的融合默认标准，靠的就是极简而稳健的数学特性：",
                "bullets": [
                    "**① RRF 公式与多路共识效应**：$\\text{RRF}(d) = \\sum_{r \\in R} \\frac{w_r}{k + \\text{rank}_r(d)}$。假设有关键词、Trigram 和向量三路召回，各取 Top-50 进入融合。一个只在单路排第 1 的文档最多拿 $\\frac{1}{61} \\approx 0.0164$，而在三路都排第 5 的文档能拿到 $3 \\times \\frac{1}{65} \\approx 0.0462$！**多路互相印证的文档会被自然托举到最前面**，单路偶发误召回的噪音自动靠边站。",
                    "**② 为什么平滑常数经典取值 `k = 60`？**：如果设 **`k=0` 或 `1`（单路过度垄断）**，第 1 名 `1.0` 是第 2 名 `0.5` 的整整 2 倍、是第 5 名 `0.2` 的 5 倍——单路第 1 名权重太霸道，其他路根本推不动！当 **`k = 60`** 时，第 1 名 `1/61 = 0.0164` 与第 2 名 `1/62 = 0.0161` 差距温和，既保留头部排序敏感度，又给多路稳定进入前 10 的候选充分的翻盘空间（实测在各类基准集上 `k=60` 鲁棒性最好）。",
                    "**③ 加权 RRF（Weighted RRF）**：不同业务可微调各路权重 $w_r$，例如报错栈密集查询可设 $w_{\\text{kw}}=1.0, w_{\\text{trgm}}=0.8, w_{\\text{vec}}=1.2$。",
                    "**④ 结构化信号加权（版本 / 异常 / 堆栈帧）**：对于检索出的候选池，拿用户查询提取出的 `ExtractedSignals` 和库里 `issue_signals` 逐项比对——**根异常类名精确一致**（权重最高，如 `+0.008`）、**归一化堆栈帧重合**（如 `+0.006`）、**Pydantic 主次版本一致**（如 `+0.004`），并严格对齐 RRF 小数量级（~0.016）设**总加分上限 `B_max = 0.015`**！同时把每条命中理由记录到 `match_reasons` 列表，方便前端透出「为什么推荐这条 Issue」。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：结构化加分没封顶（量级错配）& 漏掉未上榜路的默认值处理",
                "body": "① **给版本号匹配加了 `+0.5` 而 RRF 分只有 `0.03`**：这是真实项目里最高频的「量级失衡」Bug！RRF 单路最高才 `1/61 ≈ 0.0164`，如果你随手写 `if same_version: score += 0.5`，瞬间就把整套关键词和向量检索彻底架空，变成「全库按版本号瞎排」！**结构化加权必须与 RRF 分处在同一小数数量级（如 `0.004–0.015`）并严格设总封顶！**② **某文档在某路未命中时错填了 `rank = 0`**：如果某路没召回该文档，该路贡献直接为 `0`（跳过累加），绝不能填 `rank = 0` 算出个超大异常分 `1/60`！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `service/fusion.py` 实现了「三路 RRF（`tsvector` + `pg_trgm` + `pgvector`，`k=60`）+ 有界结构化信号加权（根异常 `+0.008`、堆栈帧重合 `+0.006`、主次版本匹配 `+0.004`，总上限 `0.015`）」，在离线评测集上相比单路向量和单路关键词均带来显著的 Recall@5 与 MRR 提升，且每一条候选都附带透明可解释的各路名次与信号加分明细。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "混合检索融合多路结果时，为什么大家普遍用 RRF（Reciprocal Rank Fusion）而不是直接把 BM25 分数和向量余弦相似度加权相加？",
                "keyPoints": ["BM25 无上界且波动大，余弦分集中在窄区间量纲不可比", "Min-Max 归一化对极值敏感且会硬拉低质量查询成满分", "RRF 仅依赖排名天然量纲无关无需调参", "RRF 奖励多路同时命中的共识候选"],
                "a": "BM25/`ts_rank` 分数无固定上界且随查询词数和语料剧烈波动，而向量余弦相似度挤在窄区间里，两者**量纲与分布完全不可比**；即使做 Min-Max 归一化，也会把一路完全没搜到好结果的最高分硬拉成 `1.0` 引入噪音。**RRF** 只使用各路排序名次（$\\sum \\frac{w_r}{k + \\text{rank}_r}$），彻底做到**量纲无关、零训练调参**，并天然奖赏被多路共同看好的候选。",
            },
            {
                "tier": "二面深挖",
                "q": "RRF 公式 $\\frac{1}{k + \\text{rank}}$ 里，为什么常数 `k` 通常取 `60` 而不是 `0` 或 `1`？如果某条文档在关键词路排第 2、但向量路没召回，它的 RRF 怎么算？",
                "keyPoints": ["k=0/1 时第 1 名分数远压第 2-5 名导致单路过度垄断", "k=60 平滑头部衰减让多路共识候选能反超单路第一", "未召回的路贡献直接为 0 跳过累加", "严禁给未命中路填 rank=0 导致异常高分"],
                "a": "如果 `k` 太小（如 `0` 或 `1`），单路第 1 名分数是第 5 名的好几倍，某一路偶发排错的第一名就会彻底垄断榜首、多路融合失去意义；**`k=60`** 是大量检索实验得出的黄金平滑常数，既保留靠前优势，又让「多路都在前 10」的共识文档稳稳反超「仅单路第 1」。当文档在某一路未被召回时，**该路贡献直接记为 `0`（不参与累加）**，切忌误填 `rank=0`。",
            },
            {
                "tier": "三面工程",
                "q": "在 IssueLens 里怎么把提取出的版本号、异常类名和堆栈帧融合进 RRF 排序？设计加权系数时最容易踩什么量级陷阱？",
                "keyPoints": ["先用 RRF 汇总多路排名，再施加有界结构化信号加权", "按区分度分级赋权：根异常 > 堆栈帧重合 > 版本号匹配", "必须匹配 RRF 小数量级（~0.016）并设总加分上限 B_max", "防止结构化加分过大压倒语义/词法主排序导致同版本无关贴霸榜"],
                "a": "我在 RRF 得分之上叠加一层**有界结构化信号加权**：按区分度给根异常类名命中、归一化堆栈帧重合、主次版本号匹配分配递减权重，并保留命中明细用于前端解释。最容易踩的坑是**量级错配**——因为 `k=60` 时 RRF 单路满分仅 `0.0164`，如果随手给同版本加个 `+0.2`，就会彻底淹没语义和词法排序，让全库随便一条同版本无关 Issue 霸榜！因此所有结构化加分必须对齐到 **`0.004–0.008` 量级并设置严格总上限（如 `0.015`）**。",
            },
        ],
        "interviewStandard": [
            "针对关键词分与余弦分不可直接相加的量纲难题，我采用 `k=60` 的 RRF 倒数排名融合汇总多路候选，既做到尺度无关零调参，又天然放大多路交叉共识。",
            "在 RRF 之上叠加与 `0.016` 量级严格对齐的有界结构化信号加权（根异常 > 堆栈帧 > 版本号，设总封顶防喧宾夺主），并同步透出每条候选的匹配依据。",
        ],
    },

    "3.3.3": {
        "readingMin": 8,
        "intuition": "如果说双塔 Embedding 粗排是「看简历初筛 50 人」，那 **Cross-Encoder Rerank 重排（如 BGE-Reranker）就是「把问题和候选文档面对面放一起做全注意力深度面试」**——精度飙升但算力更贵，线上必须只重排 Top-20~50，且做好**超时熔断自动回退 RRF**！",
        "kidAnalogy": (
            "想象一场全国作文竞赛评委选前 5 名："
            "• **双塔粗排（Bi-Encoder）**为了快，把题目和 5,800 篇作文分开各自打成一个小标签，光对比标签挑出前 30 篇——快是真快，但细节早被压缩丢了不少；"
            "• **交叉编码精排（Cross-Encoder Reranker）**则是让特级评委把「题目」和这 30 篇入围作文**逐字逐句摊在同一张桌子上对照精读**，连「题目问的是不要做什么、作文刚好答反了」这种细微陷阱都能一眼识破！"
            "但如果特级评委突然堵车迟到了（API 超时/报错），比赛绝不能停摆——立刻**自动回退**用初筛综合排名（RRF）直接颁奖，保证服务 100% 稳定！"
        ),
        "tinyExample": (
            "• **架构对比**：双塔 **Bi-Encoder** 独立编码 `Enc(Q)` 与 `Enc(D)`（可离线预存，5.8k 条仅 **~5 ms**，零词级交互）；交叉 **Cross-Encoder** 拼接 `[CLS] Q [SEP] D [SEP]` 做全层 Cross-Attention（不可预存，重排 Top-30 约 **100–220 ms**）。\n"
            "• **经典漏斗链路**：5,800 条全库 → 三路混合召回 + RRF 粗排取 **Top-30**（~15 ms）→ **BGE-Reranker** 精排取 **Top-5**（~140 ms）。\n"
            "• **精度收益**：实测中常将 NDCG@5 / MRR 提升 **+8% ~ +15%**，精准识别否定逻辑、报错因果与代码细节。\n"
            "• **高可用降级兜底**：设严格 **`timeout=1.5s`** + 熔断，一旦 Rerank API 报 429/5xx/超时 → **0 报错自动回退 RRF Top-5**，日志记 `rerank_fallback=True`！"
        ),
        "coreTakeaways": [
            "**双塔（Bi-Encoder） vs 交叉编码器（Cross-Encoder）核心区别**：双塔各自独立编码成单向量（可预计算、信息压缩有损、**无 Token 级交互**）；**Cross-Encoder** 将 Query 与 Doc 拼接进同一 Transformer 做**逐 Token 全注意力交互（Full Cross-Attention）**，语义判别力远强于双塔。",
            "**精度/延迟两阶段漏斗权衡**：Cross-Encoder 无法离线预计算文档向量，对全库 5,800 条直算会耗时数十秒完全不可行；工业标准永远是「**多路粗排+RRF 缩至 Top-20~50 → Cross-Encoder 精排输出 Top-5**」。",
            "**主流模型选型**：开源首选 **`BGE-Reranker-v2-m3`**（轻量多语言、支持代码与中英混合，可本地或 API 部署），闭源 API 如 Cohere Rerank / Jina Reranker。",
            "**生产高可用铁律（自动回退 RRF）**：Rerank 是「锦上添花的精排层」而非「不可替代的强依赖」；必须配**严格超时控制（1–2s）+ 异常自动无缝回退 RRF**，并在响应/监控指标里打标 **`rerank_fallback`**！",
        ],
        "deepSections": [
            {
                "title": "既然 RRF 已经融合了关键词和向量，为什么工业级 RAG 还要再加一道 Rerank 重排？",
                "body": "双塔 Embedding 有一个无法根治的「信息瓶颈」：它被迫把一篇 1,000 字的 Issue（包含版本号、前提条件、报错代码、否定描述）硬生生压成一根固定长度的 1,024 维向量，压的过程中大量逻辑细节都丢失了——例如「启用 `strict=True` 报错」和「关闭 `strict=True` 报错」两句话的向量余弦相似度可能高达 `0.95`！而 **Cross-Encoder Reranker** 能把用户提问和候选 Issue 的每个词放在同一个自注意力矩阵里逐字比对，精准区分细微的逻辑反转与代码根因，把真正最匹配的第 12 名直接捞到第 1 名！",
            },
            {
                "title": "核心机制：Bi-Encoder vs Cross-Encoder、候选数权衡与无缝降级回退",
                "body": "把 Rerank 稳稳装进线上链路，必须同时吃透算法原理和稳定性设计：",
                "bullets": [
                    "**① 双塔 Bi-Encoder（粗排）**：Query 和 Doc 走两个共享参数的编码器，**互不见面**，最后只算一次点积/余弦。优点是所有文档向量可以**离线预计算**，在线检索只需算 1 次 Query 向量，毫秒扫全库；缺点是压缩有损、**无词级交互**。",
                    "**② 交叉编码器 Cross-Encoder（精排，如 `BGE-Reranker-v2-m3`）**：把 `[CLS] Query [SEP] Candidate_Doc [SEP]` 拼成一条序列送进 Transformer 编码器，Query 里的每个词都能通过 **Full Cross-Attention** 直接盯住 Doc 里的每个词（比如 Query 里的 `strict=True` 直接强烈注意 Doc 里的 `strict=False` 发现不匹配！），最后由分类头直接吐出一个精准相关性打分。缺点是必须把 Query 和每条候选两两配对在线前向推理，**计算量与候选数 `N` 成线性正比**。",
                    "**③ 候选池大小 `N` 的延迟/精度权衡**：把 RRF 的 **Top-20 ~ Top-50** 送给 Rerank 是最香的甜点区（Sweet Spot）——太少（如 Top-5）没法把排在 15 名的真答案捞上来，太多（如 Top-200）延迟直接飙破 1 秒且收益递减；同时每条候选只送「标题 + 关键信号 + 截断后的核心证据块（如 512 tokens）」以严控输入 Token 耗时，并通过**离线消融测试量化 `NDCG/MRR` 增益与 `P95` 延迟成本**定档。",
                    "**④ API 异常自动回退 RRF（Graceful Degradation）**：无论调外部 Rerank API 还是自建 GPU/CPU 推理服务，都有超时、限流（429）或重启风险。我们在调用层封装**硬超时（如 `1.5s`）+ 异常捕获 + 连续失败短时熔断**：一旦 Rerank 不可用，**零报错直接原样返回 RRF 排序好的 Top-5**，仅在 trace 和监控里记录 `rerank_status='fallback_rrf'`，保证核心分诊可用性 99.9%+！",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：把 200 条完整长正文塞进 Rerank 把延迟拉爆 & Rerank API 挂了导致整个接口报 500",
                "body": "① **不对 Rerank 输入做条数与长度截断**：把 100 条每条 3,000 字的 Issue 全丢给 Cross-Encoder，不仅触发模型 `512/1024` token 截断把关键堆栈切没了，还会把接口 P95 拖到 3 秒以上！正确做法是只传 **Top-20~30 的精炼摘要块（标题 + 异常信号 + 命中核心 Chunk）**。② **把 Rerank 写成强依赖不加降级**：Rerank 供应商偶发 502 或限流时，整个 `/triage` 接口直接给用户吐 `500 Internal Server Error`——这是严重的单点故障！必须把 RRF 作为天然的零成本热备降级层。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 检索管线在三路 RRF + 结构化加权输出 Top-25 候选后，调用可插拔的 `RerankService`（支持 BGE-Reranker API / 本地推理），将每条候选组装为「标题 + 信号摘要 + 最优命中 Chunk（<= 512 tokens）」送入精排取 Top-5；超时锁定 `1.5s`，任何网络超时、429 或 5xx 自动无感降级回退 RRF Top-5 并在前端证据卡片诚实标示当前排序引擎（`BGE-Reranker` 或 `RRF Fallback`）。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "双塔向量模型（Bi-Encoder）和重排模型（Cross-Encoder / BGE-Reranker）的底层结构有什么核心区别？为什么不能直接拿 Cross-Encoder 扫全库？",
                "keyPoints": ["双塔独立编码可离线预存向量但无 Token 级交互", "Cross-Encoder 拼接 Q 和 D 做全层 Cross-Attention 精度远高", "Cross-Encoder 无法离线预计算需在线逐对推理计算昂贵", "工程采用双塔+词法粗排 Top-20~50 再 Cross-Encoder 精排"],
                "a": "**双塔 Bi-Encoder** 把 Query 和 Doc 分开独立压成两个向量，可以离线预存文档向量实现毫秒级全库检索，但两者压缩前互不见面、**没有词级交互**；**Cross-Encoder（如 BGE-Reranker）**把 `[CLS] Q [SEP] D [SEP]` 拼在一起做**全注意力交互（Full Cross-Attention）**，能看懂细微逻辑和代码差异，精度远超双塔。但它无法预先算好文档分数，扫 5,800 条要前向推理 5,800 次耗时太长，所以只能做成**先粗排取 Top-20~50、再精排取 Top-5** 的两阶段漏斗。",
            },
            {
                "tier": "二面深挖",
                "q": "接入 Rerank 后，送多少条候选（Top-K）以及每条传多少文本最合适？如何在精度和 P95 延迟之间做权衡？",
                "keyPoints": ["粗排输入甜点区通常为 Top-20 到 Top-50", "条数过少漏捞真答案、过多延迟线性暴涨且收益递减", "单条候选截断至 ~512 tokens（标题+异常信号+最优 Chunk）", "通过离线消融测试量化 NDCG/MRR 增益与 P95 耗时成本"],
                "a": "工业实践的甜点区通常是把粗排 **Top-20 到 Top-50** 送进 Rerank：如果只送 Top-5，Rerank 根本看不到排在 15–25 名的潜在真解；如果送 Top-200，推理延迟线性翻倍且前 50 名之外召回增量极小。同时单条文本不能硬塞万字长文，而是拼装「标题 + 规则信号 + 最优命中 Chunk（控制在 `512` tokens 内）」，并用离线评测集对比 Top-15/30/50 各自的 MRR/NDCG@5 增益和 P95 延迟定档。",
            },
            {
                "tier": "三面工程",
                "q": "线上调用外部 Rerank API 时，如果遇到对方超时、限流（429）或 502 宕机，怎么设计容错机制保证整个分诊系统不跟着挂？",
                "keyPoints": ["将 Rerank 定位为可降级增强层而非强依赖", "设置严格单次超时（如 1.5s）防止拖垮主链路", "异常捕获后无缝自动回退至 RRF 粗排 Top-5", "记录 rerank_fallback 指标告警并配合短时熔断"],
                "a": "把 Rerank 明确定位为**可降级精排增强层**：调用层配置严格超时（例如 `1.5s`）与异常捕获，一旦发生超时、429 或 5xx，**立刻无感自动回退到上一阶段已经算好的 RRF Top-5 候选**，绝不向前端抛 500；同时在监控埋点和返回元数据里标记 **`rerank_fallback=True`** 触发告警，若连续失败达到阈值则短时熔断跳过 Rerank 请求，等恢复后再半开探测放量。",
            },
        ],
        "interviewStandard": [
            "我在三路 RRF 粗排取 Top-25 之后接入 Cross-Encoder（如 BGE-Reranker）做二阶段精排，利用全注意力词级交互弥补双塔无交互的信息损失，同时把单条输入裁剪为「标题+信号+最优 Chunk」严控延迟。",
            "高可用上坚持把 Rerank 设为可降级增强层：配置 1.5s 硬超时与短时熔断，API 异常时零报错自动回退 RRF Top-5 并打标 `rerank_fallback` 告警。",
        ],
    },

    "3.3.4": {
        "readingMin": 7,
        "intuition": "真正靠谱的 AI 工程系统绝不能「离开大模型就瘫痪」：设计 **`mode=hybrid_rules` 非 LLM 开关**，关掉大模型依然能在几十毫秒内、**零 Token 费用**地返回 Top-5 相似历史 Issue 与清晰匹配依据，既是线上终极降级救生艇，也是评测 LLM 到底有没有正收益的铁对照基线！",
        "kidAnalogy": (
            "一辆设计精良的混合动力汽车，绝不会因为电池没电（大模型宕机/超预算）就把你扔在高速公路上动弹不得！"
            "拨一下方向盘上的模式开关切到纯油模式（`mode=hybrid_rules`），哪怕彻底拔掉电池，车子照样稳稳跑起来——虽然少了自动驾驶语音播报（AI 综合总结），但核心导航、车速和路线图（Top-5 相似历史 Issue + 每一条为什么像的铁证据）一样不少，而且反应飞快、几乎不花电费！"
        ),
        "tinyExample": (
            "• **统一接口契约**：`POST /api/v1/triage` 入参 `mode: Literal['hybrid_rules', 'agent'] = 'hybrid_rules'`，两模式返回**同构响应 Schema**。\n"
            "• **`mode=hybrid_rules` 实测指标**：延迟 **30–120 ms**、LLM Token 成本 **$0.00**、100% 确定可复现、**零模型幻觉**。\n"
            "• **自动生成确定性匹配依据（Evidence）**：如 `['精确命中根异常 ValidationError', '主版本一致 pydantic 2.9.x', '关键词第 2 名 & 向量第 1 名双路共识']`。\n"
            "• **三大核心用途**：① 日常极速初筛；② LLM 宕机/预算熔断自动降级；③ W07 离线消融评测的 **No-LLM 硬基线**！"
        ),
        "coreTakeaways": [
            "**优雅降级与零成本独立运行**：`mode=hybrid_rules` 彻底不调用任何 LLM 推理接口，纯靠**确定性规则提取 + 三路混合检索 + RRF/结构化加权（+ 可选 Rerank）**独立完成分诊候选召回与排序。",
            "**结构化可解释匹配依据（Matched Evidence）**：哪怕没有大模型写自然语言长文，系统也会基于**提取出的共享异常、共享版本、堆栈重合帧与各路命中排名**，用确定性模板输出人一眼就能看懂的推荐理由与原文高亮证据片段。",
            "**API 契约同构与预算熔断自动切换**：`hybrid_rules` 与 `agent` 共享同一套响应结构（`candidates` 必有、`agent_synthesis` 在纯规则模式下置空或填模板摘要），当每日 LLM 预算触顶或模型 API 故障时可**自动无缝降级到 `hybrid_rules`**。",
            "**科学的消融评测基线（Ablation Baseline）**：只有先做出强悍的 `mode=hybrid_rules`，后续引入 Agent 做对比实验时才能用数据诚实证明「多花的 3 秒延迟和 Token 钱到底带来了多少真实准确率提升」！",
        ],
        "deepSections": [
            {
                "title": "既然是 AI Agent 项目，为什么还要花心思做一个「彻底关掉 LLM 也能跑」的 `mode=hybrid_rules`？",
                "body": "很多 AI Demo 一关掉 OpenAI/DeepSeek API Key 就直接 500 报错成了一块砖头，上线会遇到三大现实暴击：① **成本与延迟不可控**——并不是每次查历史相似 Issue 都需要花 3–5 秒调大模型，80% 的高频重复报错直接看 Top-5 相似历史 Issue 和匹配依据就能 0.1 秒解决；② **外部 LLM 脆弱性**——供应商限流、超时或月度预算超支时，系统需要一条不依赖 LLM 的救生通道；③ **工程与面试说服力**——没有无 LLM 基线作对照，你根本无法证明是「检索写得好」还是「大模型在瞎蒙」！（这就是消融实验的核心价值！）",
            },
            {
                "title": "核心机制：`mode=hybrid_rules` 全流程设计与可解释证据生成",
                "body": "把非 LLM 模式做到「单拎出来就是一个好用的开发者工具」，需要打通四个环环相扣的模块：",
                "bullets": [
                    "**① 显式模式开关与同构 DTO 契约**：入口请求通过强类型字段 `mode: Literal['hybrid_rules', 'agent']` 显式切换。两种模式返回**完全一致的顶层响应结构**：包含 `mode_used`、`extracted_signals`、`top_candidates[0..4]`（每条含 `issue_number`、`title`、`score`、`matched_evidence`、`best_chunk_snippet`）以及可选字段 **`agent_report: AgentReport | None`**（纯规则模式下为 `None`），前端一套 UI 无缝渲染，零特殊兼容代码。",
                    "**② 零 LLM 核心管线**：用户提交报错 → 确定性正则提取 `ExtractedSignals`（0.2ms）→ 三路混合召回（`tsvector` + `pg_trgm` + `pgvector`）→ `issue_id` 聚合去重 → RRF + 有界结构化信号加权（可选 Rerank，异常亦自动退回 RRF）→ 截取 **Top-5 候选**，全程可在 **< 100ms、$0 Token** 内完成。",
                    "**③ 确定性可解释匹配依据（Matched Evidence）**：不能只冷冰冰甩 5 个链接！系统根据真实命中的规则特征自动拼装结构化标签与证据——例如：命中相同异常 `ValidationError`、命中同主版本 `pydantic 2.9`、命中相同堆栈帧 `pydantic/main.py:__init__`、词法/向量双路共识进前 5，并附带直接可跳转的 GitHub 原文链接和命中的评论/正文证据片段。",
                    "**④ 作为熔断降级目标与消融基线**：当在线 `mode=agent` 遭遇 LLM API 连续失败、超时或触发每日 Token 预算熔断时，后端自动把请求无缝降级执行 `hybrid_rules`，返回 `degraded=True, mode_used='hybrid_rules'`，确保用户永远拿到高价值 Top-5 相似 Issue 而不是报错弹窗。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：纯规则模式偷偷还在调云端 Embedding API 导致断网仍挂 & 两种模式响应格式完全两套",
                "body": "① **号称「离线/非 LLM 降级」却在 Embedding 接口宕机时全线崩溃**：如果 `mode=hybrid_rules` 的向量路强依赖外部 Embedding HTTP API 且没做降级保护，外部 API 断网时依然会炸！正确做法是向量路超时/报错时自动退化为 **`tsvector + pg_trgm + 结构化信号` 纯本地数据库双路模式**，实现真正的 100% 本地独立存活！② **把 `hybrid_rules` 和 `agent` 做成两个互不兼容的接口和返回格式**：会导致前端判断逻辑写死、熔断自动降级时前端解析直接崩溃，务必保持 **Schema 严格同构**。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 把 `mode=hybrid_rules` 设为默认极速模式（同时支持一键切换 `mode=agent` 深度分诊）：在不花一分钱 LLM 费用的前提下就能毫秒级吐出 Top-5 历史候选、规则提取信号面板与可核验匹配依据；并在预算熔断或 LLM 异常时自动切换至此模式，同时直接作为后续消融评测（`hybrid_rules` vs `agent`）的黄金对照基线。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "你的 IssueLens 项目为什么专门设计了一个 `mode=hybrid_rules` 非 LLM 开关？关掉大模型后它具体能返回什么？",
                "keyPoints": ["零 LLM Token 成本与亚百毫秒低延迟极速初筛", "作为 LLM 宕机或预算超限时的在线熔断降级通道", "作为离线消融实验衡量 Agent 真实增益的硬基线", "独立返回 Top-5 候选、提取信号与确定性匹配依据"],
                "a": "设计 `mode=hybrid_rules` 有三大核心工程目的：① **降本提速**：80% 常规排障在 <100ms、$0 Token 下就能快速定位历史相似 Issue；② **高可用兜底**：当 LLM 供应商宕机、限流或每日预算触顶时自动无缝降级不让系统瘫痪；③ **科学评测基线**：用于消融实验量化 Agent 的真实增值。关掉 LLM 后它仍独立走完规则提取 + 混合检索 + RRF 加权，返回 **Top-5 候选 Issue、各路共识/版本/异常等确定性匹配依据及核心证据片段**。",
            },
            {
                "tier": "二面深挖",
                "q": "如何设计 `mode=hybrid_rules` 和 `mode=agent` 的接口契约，才能让系统在 LLM 故障时无缝自动降级而不让前端报错？",
                "keyPoints": ["双模式共用同一路由与严格同构的响应 Schema", "candidates 与 matched_evidence 为两模式必填基础字段", "agent_report 设为可选字段（纯规则模式为 None）", "附带 mode_used 与 degraded 元数据供前端温和提示"],
                "a": "关键是**接口契约严格同构**：两种模式共用同一个 `POST /triage` 入口和同一套 Pydantic 响应 DTO——`extracted_signals`、`top_candidates`（含 `matched_evidence` 与证据片段）在任何模式下都百分百保证返回，而大模型生成的综合报告 `agent_report` 设计为 `AgentReport | None`；同时响应头/体附带 `mode_used` 和 `degraded: bool`。这样后端触发熔断切到 `hybrid_rules` 时，前端无需任何分支崩溃，只需平滑渲染 Top-5 证据卡片并提示「当前为极速规则模式」。",
            },
            {
                "tier": "三面工程",
                "q": "如果连外部 Embedding API 也一起挂了，`mode=hybrid_rules` 还能独立存活吗？你会怎么设计多层降级？",
                "keyPoints": ["检索各路彼此解耦且对外部 Embedding 调用加短超时保护", "Embedding 异常时自动跳过向量路退化为纯本地 PG 双路（tsvector+pg_trgm+规则加权）", "Rerank 异常自动退化回 RRF", "实现从 Agent -> 混合规则 -> 纯本地词法规则的三级韧性阶梯"],
                "a": "可以做到 100% 存活！我们在检索管线里做了**三级韧性降级阶梯**：L1 完整模式（混合检索 + Rerank + Agent）→ 若 LLM 故障/超预算，自动降级到 L2 **`mode=hybrid_rules`**（三路混合检索 + RRF + 规则加权）→ 若外部 Embedding API 或 Rerank 也同时断网超时，向量路捕获异常跳过，自动降级到 L3 **纯本地 PostgreSQL 双路（`tsvector` + `pg_trgm` + 规则提取信号加权）**，只要本地数据库活着，核心分诊永不宕机！",
            },
        ],
        "interviewStandard": [
            "我专门为系统设计了同构契约的 `mode=hybrid_rules` 非 LLM 开关，在 $0 Token 成本、亚百毫秒延迟下独立返回 Top-5 候选、提取信号与可解释匹配依据，彻底打破「离了大模型系统就成砖」的脆弱性。",
            "它既支撑了「Agent → 混合规则 → 纯本地 PG 词法规则」的三级熔断降级韧性阶梯，也构成了后续消融评测验证 Agent 真实价值的客观对照基线。",
        ],
    },

    "3.3.5": {
        "readingMin": 9,
        "intuition": "把文档死板切成 500 字搜一次直接塞给大模型（Naive RAG）只是入门玩具；工业级 RAG 靠 **Parent-Child（小块精搜、大块精读）**解决切块两难，靠 **Query 改写 / HyDE** 弥合问法鸿沟，最终演进到能自己「判质量、补查、调工具」的 **Agentic RAG**！",
        "kidAnalogy": (
            "想象你在写一篇历史研究报告，去图书馆查资料经历了三次段位升级："
            "• **青铜（Naive RAG）**：把所有书机械撕成巴掌大的纸片，随便找 3 张碎纸片就开始硬编报告——结果前因后果全被撕断了！\n"
            "• **黄金（Parent-Child + HyDE）**：先用**小索引卡片（Child）**精准锁定哪本书哪一页，但真正看的时候把**整整一章（Parent）**抱回来看清来龙去脉；遇到模糊问题，先自己打个草稿猜标准答案长啥样再去书架找最像的书（**HyDE**）！\n"
            "• **王者（Agentic RAG）**：像真学者一样边查边反思——先查一轮发现证据不够，自己改关键词去查第二轮、顺手翻翻代码源码或版本发布日志，直到证据确凿才动笔写结论！"
        ),
        "tinyExample": (
            "• **Parent-Child（Small-to-Big）**：`Child` 仅 **150–250 tokens**（高纯度向量精准命中）→ 命中后按 `parent_id` 回取 **800–1,500 tokens** 的完整章节/整条 Issue+官方评论送入 LLM。\n"
            "• **Query 改写 / Multi-Query / HyDE**：用户口语问 `'为啥模型里套自己就爆栈'` → 改写生成 3 条技术查询，或 **HyDE** 生成一段假设性技术解答再用其向量去搜文档库（把「问句-文档」非对称匹配转为「文档-文档」对称匹配）。\n"
            "• **Self-RAG / CRAG 反思纠偏**：检索后先评判证据相关性——相关则生成、不足则重写 Query 二次检索、彻底无相关证据则诚实拒答！\n"
            "• **Agentic RAG 工程红线**：必须设**最大迭代步数（如 `max_steps=3`）与 Token 预算上限**，避免无限循环查库烧光账单！"
        ),
        "coreTakeaways": [
            "**Parent-Child（父子索引 / Small-to-Big）切块**：破解「切太小丢上下文、切太大语义被稀释」的死矛盾——**小块（Child）负责建向量精准检索，大块（Parent）负责拼完整上下文喂给 LLM 生成**。",
            "**Query 改写与 HyDE（Hypothetical Document Embeddings）**：口语/指代/短问句先经 **Query Rewrite / Multi-Query** 补全语义；**HyDE** 让 LLM 先生成「假设性答案文档」再编码检索，解决问答语义空间不对称，但代价是**额外一次 LLM 延迟且对精确版本号/罕见报错易引入幻觉漂移**！",
            "**Agentic RAG 演进范式**：打破固定单轮「Retrieve → Generate」流水线，赋予模型**路由选择（Router）、证据充分性自评（CRAG/Self-RAG）、多跳迭代补查（Iterative Retrieval）与动态工具调用**能力。",
            "**务实工程边界**：Agentic RAG 不是免费午餐（延迟翻倍、成本上涨、可能死循环）；高 ROI 策略永远是**「先走低成本确定性混合检索，仅在证据不足或复杂排障时按需升级 Agentic 多步补查，并严卡 `max_steps` 与预算」**！",
        ],
        "deepSections": [
            {
                "title": "Naive RAG（固定字数切块 + 单次向量检索）上线后最常遇到的 3 堵墙",
                "body": "照着教程 30 行写出来的 Naive RAG，在真实技术文档和 Issue 场景很快会撞上三堵墙：① **切块两难（Chunking Dilemma）**：切成 150 字小块搜得准但喂给 LLM 时缺头少尾看不懂；切成 2,000 字大块上下文全了，但整块压成一个向量语义被稀释成一锅粥，压根搜不到！② **问句与文档风格不对称**：用户发一句残缺口语提问，而知识库里存的是专业解答文档，直接算相似度常常偏低；③ **一条路走到黑**：哪怕第一轮召回的全是无关垃圾，死板的流水线也会硬喂给 LLM，逼着模型一本正经地胡说八道！",
            },
            {
                "title": "核心机制：工业级 RAG 三大跃迁（Parent-Child + Query 改写/HyDE + Agentic RAG）",
                "body": "现代工业界针对上述三堵墙，沉淀出了层层递进的三套成熟兵器：",
                "bullets": [
                    "**① Parent-Child（父子分块 / Small-to-Big）检索**：彻底把「**用来搜的粒度**」和「**用来给 LLM 读的粒度**」解耦！入库时先把完整文档/章节存为 **Parent 文档（如 1,000 tokens）**，再按段落/句子拆成多个 **Child 小块（如 200 tokens）** 绑定 `parent_id` 并为 Child 生成 Embedding。检索时拿高信噪比 Child 精准匹配，命中后再根据 `parent_id` 去重拉出完整 Parent 上下文送进 Prompt——**搜得极准、读得极全**！",
                    "**② Query 改写、Multi-Query 与 HyDE**：\n  - **Query 改写（Query Rewriting）**：针对多轮对话里的「它」「上面那个报错」做指代消解，并剥离寒暄废话；**Multi-Query** 把一个模糊问题改写成 3 个互补角度的技术子查询并行召回再 RRF 合并；\n  - **HyDE（Hypothetical Document Embeddings）**：先让轻量 LLM 根据用户问题凭印象写一段「假设性标准答案文档」，再把这段**假设文档**编码成向量去搜真实知识库——巧妙地把「短问句 ↔ 长解答」的非对称匹配转化为「解答 ↔ 解答」的同分布对称匹配！但必须警惕：**HyDE 会多一次 LLM 生成延迟，且在搜具体版本号、专有内部错误码时容易捏造假词带偏方向**，不适合纯精确代码排障。",
                    "**③ 从 CRAG/Self-RAG 到 Agentic RAG 演进**：\n  - **CRAG（Corrective RAG）/ Self-RAG**：在检索和生成之间加入「证据质检裁判」——如果召回文档高相关就直接生成；如果部分相关就剔除噪音段落；如果**证据不足或跑题，则自动触发 Query 重写进行二次补查**；\n  - **Agentic RAG**：彻底把检索变成 Agent 手里的工具集（混合检索工具、按 Issue 号精读工具、按版本查 Release Note 工具、查代码仓库工具）。Agent 自主规划：「先搜相似 Issue → 发现线索指向 `#7890` → 调工具精读 `#7890` 完整评论链 → 交叉验证版本差异 → 输出带铁证引用的最终诊断」。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：对精确报错盲目上 HyDE 引入幻觉漂移 & 无限制 Agentic 循环烧光延迟与成本",
                "body": "① **所有查询无脑套 HyDE**：用户明明已经贴了精准的 `PydanticSchemaGenerationError` 和真实堆栈，硬让 LLM 先编一篇假设文档再去搜，不仅凭空增加 1 秒延迟，LLM 编出来的假版本和假函数名反而会严重污染精准检索！**HyDE 只适合「极其模糊、缺乏专业术语的纯概念/症状提问」**。② **Agentic RAG 不设步数上限和早停条件**：放任 Agent 自由反复检索，遇到冷门真无解问题会死循环查 10 轮、耗时 30 秒烧光预算；必须硬配 **`max_steps`（如 3 步）、工具调用预算上限与「证据不足诚实拒答」兜底**。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 精准吸纳了这些工业思想而不盲从教条：① **落地 Parent-Child 思想**：用细粒度「正文/评论 Chunk（Child）」做精准混合匹配，命中后回取完整 Issue 元数据 + 关键上下文（Parent）喂给分诊推理；② **克制使用 HyDE**：因为用户大多已带报错日志，默认不走高延迟 HyDE，改用零延迟的确定性信号提取 + 混合检索，仅在纯模糊症状查询时支持 Query 改写；③ **务实可控 Agentic RAG**：先用低成本混合检索拿初筛证据，当切入 `mode=agent` 时，受控 Agent 在 `max_steps=3` 预算内可按需调工具深挖关联 Issue 详情并执行引用门禁校验，兼顾效果、延迟与成本！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "什么是 RAG 里的 **Parent-Child（父子索引 / Small-to-Big）** 切块策略？它解决了传统固定长度切块的什么痛点？",
                "keyPoints": ["传统切块存在小块丢上下文、大块语义被稀释的两难", "将检索粒度与生成阅读粒度彻底解耦", "Child 小块（~200 tokens）建向量保证高信噪比精准命中", "命中后按 parent_id 回取完整 Parent 上下文喂给 LLM"],
                "a": "传统固定长度切块陷入死矛盾：切太小（150 字）语义孤立、喂给 LLM 缺前因后果；切太大（2,000 字）整块压成一个向量语义被严重稀释、根本搜不准。**Parent-Child（Small-to-Big）**把「搜」和「读」拆开：用高纯度的 **Child 小块**编码建索引保证精准召回，命中后再按 `parent_id` 去重取出对应的完整 **Parent 大块（整节或整条 Issue+官方评论）**交给 LLM 生成，鱼与熊掌兼得。",
            },
            {
                "tier": "二面深挖",
                "q": "讲一下 **HyDE（Hypothetical Document Embeddings）** 的核心思想，它在什么场景有效，又在什么场景反而会起到反作用？",
                "keyPoints": ["让 LLM 先生成假设性答案文档再编码去搜知识库", "将短问句到长文档的非对称匹配转为文档到文档对称匹配", "适合模糊概念、术语缺失的自然语言提问", "增加额外 LLM 延迟且对精确报错/版本号/专有内部词易产生幻觉漂移"],
                "a": "**HyDE** 先让 LLM 针对用户提问生成一段「假设性标准答案文档」，再拿这段假设文档的向量去检索真实库，把「问句 ↔ 文档」的表达分布差异拉齐成「文档 ↔ 文档」对称匹配。它在用户表述非常模糊、不知道专业术语时效果拔群；但在**代码排障、精确版本号或私有冷门知识**场景反而有害——既额外增加一次 LLM 延迟，假设文档里捏造的假函数名和假版本号还会把检索带偏！",
            },
            {
                "tier": "三面工程",
                "q": "对比传统固定流水线 RAG，**Agentic RAG** 增加了哪些核心能力？在生产落地 Agentic RAG 时，你怎么控制延迟、成本和防死循环？",
                "keyPoints": ["增加路由决策、证据相关性自评（CRAG/Self-RAG）、多跳补查与工具调用", "分层按需触发：简单/高置信请求直接走低成本确定性混合检索", "硬性约束 max_steps（如 3 步）、单次工具超时与 Token 预算上限", "设定明确停止条件，证据不足时诚实拒答而非硬编"],
                "a": "**Agentic RAG** 把死板的「单轮检索→生成」升级为动态闭环：具备查询路由、**检索证据自评（CRAG/Self-RAG）**、证据不足时自动改写 Query 多跳补查以及动态调工具精读原文的能力。生产落地必须严防延迟与成本失控：① **分层按需升级**——默认先跑毫秒级混合检索，高置信度直接返回，只有复杂多跳问题才进入 Agentic 闭环；② **硬性护栏**——写死 `max_steps <= 3`、严格工具超时和 Token 预算上限；③ **诚实拒答策略**——达到步数仍无有效证据直接告知无法确认，绝不死循环硬编。",
            },
        ],
        "interviewStandard": [
            "工业级 RAG 升级靠三板斧：用 Parent-Child（Small-to-Big）解耦小块精准检索与大块完整阅读；按查询特征审慎使用 Query 改写与 HyDE（避开精确报错场景的假设幻觉与额外延迟）；用 CRAG/Agentic RAG 补齐证据自评与多跳补查。",
            "生产落地 Agentic RAG 我坚持「默认低成本混合检索 + 按需升级受控 Agent」，通过硬性 `max_steps`、Token 预算与诚实拒答护栏严控延迟和成本。",
        ],
    },
}
