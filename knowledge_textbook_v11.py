"""
IssueLens 研习手账 V11.0 — 考教一致 × 12 岁小白到高级工程师深度教材库
解决核心痛点：
1. 彻底消灭 W01–W04 节点共用 1 句话模板 & 面试题串台到兄弟节点的问题；
2. 严格遵守「考教一致」铁律：下方 interviewTree 追问的每一个概念，正文 deepSections 必须先用通俗大白话 + 底层机制 + 避坑反例讲透；
3. 纯 Python 标准库，零第三方依赖（100% 兼容 Cloud Run Starter Tier）。
"""

from __future__ import annotations

import copy
from typing import Any


V11_MASTER_NOTES: dict[str, dict[str, Any]] = {
    # ==================== W01 ====================
    "1.1.2": {
        "readingMin": 7,
        "intuition": "类型注解就是给 Python 代码贴上的「食材标签」：虽然 Python 运行时默认不拦你，但它能让 IDE 提前抓出拼写和空指针 Bug，更能直接驱动 FastAPI 和 Pydantic 自动做接口校验。",
        "deepSections": [
            {
                "title": "为什么 Python 动态语言反而更需要类型注解？",
                "body": "写小脚本时，变量随便传看起来很省事；可一旦项目超过 20 个文件，你根本记不住 `get_issue()` 返回的是字典、对象还是 `None`！加上 `str | None` 这种明确标注后，编辑器在你少判空的那一秒就会标红提醒，把线上 `AttributeError: 'NoneType' object has no attribute ...` 扼杀在写代码阶段。",
                "bullets": [
                    "**Python 3.10+ 现代写法**：直接写 `list[str]`、`dict[str, int]`、`str | None`，不再需要旧版 `from typing import List, Dict, Optional`。",
                    "**运行期零开销**：函数参数上的普通注解默认只存进 `__annotations__`，不会拖慢循环速度。",
                ],
            },
            {
                "title": "`Literal` 与 `Enum`：把「魔法字符串」关进笼子",
                "body": "如果你在代码里到处手写 `status == \"pendding\"`（不小心多打了一个 `d`），Python 根本不会报错，只会悄悄走错分支！用 `Literal[\"pending\", \"running\", \"done\"]` 或 `class JobStatus(str, Enum)` 把合法值限定死，拼错一个字母就会在静态检查和 Pydantic 接口入口立刻报错。",
                "bullets": [
                    "**选 `Literal`**：只有 2–4 个固定字符串开关（如 `mode: Literal[\"hybrid_rules\", \"agent\"]`）时最轻便。",
                    "**选 `str, Enum`**：需要在数据库、API、日志多个模块复用的核心状态机枚举（如任务状态）时，方便统一改名和自动补全。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：默认可变参数 & 运行时不强校验",
                "body": "① **类型注解默认不会在运行时拦人**：如果你只写 `def add(x: int)` 却传了字符串 `\"1\"`，纯 Python 函数照样执行不报错；**只有接入 Pydantic / FastAPI 才会把注解变成真正的运行时安检门**！② 千万别把注解和可变默认值混写错成 `def f(tags: list[str] = [])`——列表对象会在所有调用之间共享，正确写法是 `tags: list[str] | None = None`。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 用 `Literal[\"hybrid_rules\", \"agent\"]` 锁定分诊模式，用 `JobStatus(str, Enum)` 锁定 `pending → retrieving → agent_running → done/failed` 状态机，确保前端、FastAPI 路由、ARQ Worker 和数据库四端字段零拼写漂移。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Python 加了 `def foo(x: int) -> str:` 类型注解之后，运行时传一个浮点数或字符串会自动报错吗？",
                "keyPoints": ["Python 默认运行时不强校验", "注解仅存于 __annotations__", "借助 mypy/pyright 静态检查", "Pydantic/FastAPI 利用注解做运行时校验"],
                "a": "默认不会报错！CPython 解释器只把注解当作元数据存在函数的 `__annotations__` 里，运行时不做类型拦截。真正让它生效靠两条路：开发期用 `mypy/pyright` 静态扫描，以及在接口边界用 Pydantic/FastAPI 读取 `__annotations__` 做运行时强校验与类型转换。",
            },
            {
                "tier": "二面深挖",
                "q": "什么时候用 `Literal`，什么时候用 `class Status(str, Enum)`？`str, Enum` 继承 `str` 有什么好处？",
                "keyPoints": ["Literal 轻量无命名空间", "Enum 适合跨模块复用与防硬编码", "继承 str 可直接 JSON 序列化与字符串比较"],
                "a": "局部 2–3 个固定开关（比如查询模式）用 `Literal` 最简洁；跨路由、数据库、Worker 复用的状态机用 `Enum` 避免到处手写字符串。让 `Enum` 同时继承 `str`（Python 3.11+ 可直接用 `StrEnum`），这样 `JobStatus.DONE == 'done'` 为 True，且 FastAPI/JSON 序列化时直接输出字符串而不用手动 `.value`。",
            },
            {
                "tier": "三面工程",
                "q": "为什么 Python 里 `def append_item(x, items: list[int] = []):` 是经典线上隐患？底层原因是什么？",
                "keyPoints": ["函数默认参数在 def 定义期求值一次", "存放在 __defaults__ 中跨调用共享", "用 None + 函数内初始化修复"],
                "a": "因为 Python 的函数默认参数只在模块加载执行 `def` 语句时计算一次，并挂在函数对象的 `__defaults__` 上。每次不传 `items` 都会复用同一个 `list` 内存对象，导致不同请求之间串数据！正确写法是用 `items: list[int] | None = None`，在函数体内 `if items is None: items = []`。",
            },
        ],
        "interviewStandard": [
            "Python 类型注解本身不在解释器运行时拦截错误，而是服务于静态检查（mypy/IDE）以及 FastAPI/Pydantic 的运行时自动校验。",
            "工程中我用 Python 3.11+ 原生泛型与 `StrEnum`/`Literal` 消除魔法字符串，并用 `None` 替代可变默认参数防止请求间状态串扰。",
        ],
    },

    "1.1.3": {
        "readingMin": 7,
        "intuition": "把后端拆成 `api / service / db / core` 四层，就像餐馆分「前台点单、后厨炒菜、冷库取货、水电总闸」——谁干什么一目了然，换掉前台或加个外卖窗口时，后厨一行菜谱都不用重写。",
        "deepSections": [
            {
                "title": "为什么不能把 SQL 和业务逻辑全写进 FastAPI 路由函数？",
                "body": "刚开始写 Demo 时，把校验、SQL、调大模型全堆在 `@app.post('/triage')` 里确实只要 30 行。但只要项目进入第二周，马上会撞上 3 面墙：① 你的 **ARQ 后台 Worker** 和 **离线评测脚本**也要调用「混合检索」，它们没有 HTTP 请求，根本没法调用路由函数；② 写单元测试时，你想测 RRF 排序算法却被迫启动整套 HTTP 服务和真实数据库；③ 改一张表字段，要去十几个路由文件里大海捞针。",
            },
            {
                "title": "四层各自的唯一职责（边界铁律）",
                "body": "每一层只干一件事，而且**依赖方向严格单向向下（`api → service → db`，大家都可读 `core`）**，绝不允许 `db` 反向导入 `api`：",
                "bullets": [
                    "**`api/`（前台接待）**：只管 HTTP 协议——收参数、触发 Pydantic 校验、调 `service`、把结果包装成 JSON 或 HTTP 状态码，**严禁出现 `SELECT`/`INSERT` SQL**。",
                    "**`service/`（后厨主厨）**：编排核心业务——比如「规则提取 → 三路召回 → RRF 融合 → 调 Agent → 引用门禁」，不关心自己是 HTTP 调来的还是 Worker 调来的。",
                    "**`db/`（冷库仓管）**：只管数据库表模型（ORM）、连接池会话和纯数据读写查询。",
                    "**`core/`（水电总闸）**：放全局配置（`pydantic-settings`）、日志格式、自定义异常类，不依赖任何具体业务。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：循环导入 & 事务边界错位",
                "body": "① **循环导入（Circular Import）**：如果 `service` 导入了 `api` 里的 Schema，而 `api` 又导入了 `service`，启动直接炸 `ImportError`——解法是把共享数据模型独立放进 `schemas/` 目录；② **事务边界太碎**：千万别在 `db/` 的每个单表 insert 函数里直接 `await db.commit()`！如果一个业务要同时写 `issues` 和 `issue_signals`，前一条 commit 了后一条崩了就会产生半截脏数据，**`commit/rollback` 必须由外层 `service` 或请求级 `Depends(get_db)` 统一控制**。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 的 `hybrid_search()` 写在 `service/retrieval.py` 里，结果 FastAPI 实时接口、ARQ 异步 Worker、以及 W07 的离线消融评测脚本 `eval_ablation.py` 全部复用同一份代码，保证线上效果和离线评测 100% 同源。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "为什么后端项目要拆成 `api / service / db / core` 四层？都写进 FastAPI 路由函数有什么问题？",
                "keyPoints": ["多入口复用（API/Worker/评测）", "单测可 Mock 解耦", "协议层与业务/存储边界清晰", "单向依赖防循环导入"],
                "a": "把所有逻辑塞进路由函数会导致三个问题：无法被异步 Worker 和离线评测脚本复用、单测强耦合 HTTP 与真实数据库、表结构改动波及面失控。拆成四层后，`api` 专注 HTTP 协议，`service` 封装可复用业务编排，`db` 专注数据存取，`core` 管理配置与通用设施。",
            },
            {
                "tier": "二面深挖",
                "q": "分层架构里，数据库事务的 `commit()` 应该放在 `db` 层还是 `service` 层？为什么？",
                "keyPoints": ["放在 service 层或单元工作边界", "单业务常跨多张表", "db 层用 flush 拿自增 ID 而不 commit", "保障原子性"],
                "a": "必须放在 `service` 层（或请求级 Unit of Work 边界），绝不能放在 `db` 层的单个方法里！因为一个业务操作经常要同时写多张表（比如插 `issues` 再写 `issue_signals`）。如果 `db` 层各自 commit，第二步失败就无法回滚第一步；正确做法是 `db` 层只 `add/flush`，等整个业务成功后再由 `service` 统一 `commit()`。",
            },
            {
                "tier": "三面工程",
                "q": "如果模块越来越多出现 `ImportError: cannot import name ... (circular import)`，怎么从架构上根治？",
                "keyPoints": ["严守单向依赖 DAG", "抽离 schemas/models 公共层", "用 TYPE_CHECKING 做纯类型注解导入"],
                "a": "根治循环导入靠三条纪律：① 依赖方向必须构成无环图（`api → service → db → core`），底层绝不反向依赖上层；② 把跨层共用的 Pydantic DTO 单独抽到 `schemas/` 层；③ 如果仅为了写类型注解而互相引用，使用 `from __future__ import annotations` + `if TYPE_CHECKING:` 延迟解析。",
            },
        ],
        "interviewStandard": [
            "我将后端按 `api / service / db / core` 单向分层，让核心混合检索和分诊逻辑同时被 FastAPI、ARQ Worker 和离线评测脚本零重复复用。",
            "数据层只做 `flush` 不擅自 `commit`，事务提交边界统一收敛在 `service` 业务单元，避免跨表写入出现半截脏数据。",
        ],
    },

    "1.1.4": {
        "readingMin": 6,
        "intuition": "把数据库密码和 API Key 写死在代码里，就像把家门钥匙贴在小区公告栏上；用 `pydantic-settings` 从 `.env` 或环境变量读取，既让密钥永不进 Git，又能在启动第 1 秒检查有没有漏配。",
        "deepSections": [
            {
                "title": "为什么不用 `os.getenv()` 到处乱读，而要用 `pydantic-settings`？",
                "body": "如果项目里有 10 个文件各写一遍 `os.getenv(\"REDIS_PORT\")`，会出两个大糗事：① `os.getenv` 拿出来的永远是字符串 `\"6379\"` 而不是整数 `6379`，忘了转 `int()` 跑着跑着就报错；② 漏配了 `OPENAI_API_KEY`，程序启动时好好的，直到半夜第一个真实用户发请求才当场 500 崩溃！用 `BaseSettings` 定义好字段类型，程序**一启动就全量校验（Fail-Fast）**，缺哪个变量立刻打印清晰报错拒绝启动。",
            },
            {
                "title": "环境变量覆盖优先级：本地 `.env` vs 线上 Cloud Run",
                "body": "`pydantic-settings` 天生支持一套黄金优先级：**操作系统真实环境变量 > `.env` 文件 > 代码里的默认值**。这让同一份代码零修改就能跑在两个环境：",
                "bullets": [
                    "**本地开发**：把真实密钥写在 `.env`（已加入 `.gitignore`），同时在 Git 里提交一份只留空壳的 `.env.example` 给协作者参考。",
                    "**线上部署（Docker / Cloud Run）**：根本不需要把 `.env` 打包进镜像，直接由云平台通过环境变量注入，容器里不留明文密钥文件。",
                ],
            },
            {
                "title": "万一不小心把密钥 `git push` 上去了怎么办？（面试高频！）",
                "body": "很多人以为「删掉那行再 `git commit && git push`」就安全了——**大错特错！** Git 会永久保留每一次历史提交，黑客的自动化爬虫 30 秒内就会扫遍 GitHub 公开仓库的 `git log` 盗刷你的余额！正确应急顺序永远是 **① 第一时间去平台吊销/轮换泄露的旧 Key（最紧急！）** → ② 用 `git filter-repo` 或 BFG 清洗历史并强制推送（如果是公开仓，仍必须视为旧 Key 已彻底作废）。",
            },
            {
                "title": "在 IssueLens 里的真实落地与 `SecretStr` 日志脱敏",
                "body": "IssueLens 通过 `core/config.py` 中的 `Settings(BaseSettings)` 统一管理 `DATABASE_URL`、`REDIS_URL`、`GITHUB_TOKEN` 与 `LLM_API_KEY`，并用 `@lru_cache` 单例缓存避免每个请求重复读磁盘 `.env`。**生产脱敏细节**：所有密钥字段统一声明为 Pydantic **`SecretStr`**，这样在 `str()`、`repr()`、日志打印或 `model_dump()` 时会自动脱敏成 `**********`，只有业务显式调用 `.get_secret_value()` 才会取出明文！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "用 `pydantic-settings` 管理配置相比直接写 `os.getenv()` 有哪些优势？",
                "keyPoints": ["启动期 Fail-Fast 强校验", "自动类型转换（str->int/bool）", "环境变量优先于 .env", "集中管理单一配置源"],
                "a": "三大核心优势：① 启动即校验（Fail-Fast），漏配必填密钥立刻报错而不是等线上请求打过来才崩；② 自动把字符串环境变量转为 `int/bool/SecretStr`；③ 内置「系统环境变量 > `.env` > 默认值」优先级，本地开发与云端部署无缝切换。",
            },
            {
                "tier": "二面深挖",
                "q": "如果不小心把 `.env` 里的 API Key 已经 commit 并 push 到 GitHub 公开仓库，只做一次新 commit 删除它够吗？",
                "keyPoints": ["绝对不够，Git 历史永久可见", "第一步立刻吊销并轮换密钥", "第二步清洗历史并检查 .gitignore"],
                "a": "完全不够！新 commit 只是在最新快照里隐藏了它，任何人翻 `git log -p` 都能看到明文，且 GitHub 上有大量自动扫描机器人秒级盗刷。正确处理是：① 立刻去对应平台吊销并重新生成 Key；② 检查是否有异常调用账单；③ 将 `.env` 加入 `.gitignore`，必要时用 `git filter-repo` 清理提交历史。",
            },
            {
                "tier": "三面工程",
                "q": "为什么在日志或调试接口打印 `Settings` 对象时，敏感字段建议用 Pydantic 的 `SecretStr`？",
                "keyPoints": ["防止 repr/str/日志意外打印明文", "显示为 **********", "显式 .get_secret_value() 取值"],
                "a": "很多时候排查线上问题会顺手打一行 `logger.info(settings)` 或把报错栈上报监控平台，普通 `str` 会把数据库密码和 Token 原样写进日志系统。用 `SecretStr` 后，`str()/repr()/model_dump()` 默认输出 `**********`，只有业务显式调用 `.get_secret_value()` 才会拿到明文。",
            },
        ],
        "interviewStandard": [
            "我用 `pydantic-settings` 实现配置启动期强校验与类型转换，遵循系统环境变量优先于 `.env` 的原则，绝不把明文密钥打包进镜像或提交到 Git。",
            "一旦发生密钥误推仓库，第一时间吊销并轮换密钥，而不是仅靠新增删除提交掩耳盗铃。",
        ],
    },

    "1.2.1": {
        "readingMin": 8,
        "intuition": "FastAPI 就像一座自带「智能安检门 + 自动说明书」的写字楼：`APIRouter` 按部门分楼层，函数参数类型注解既是安检规则又是 OpenAPI 文档，`response_model` 则是出门时的防泄密安检员。",
        "deepSections": [
            {
                "title": "路径参数、查询参数、请求体——FastAPI 是怎么一眼分清的？",
                "body": "FastAPI 在路由注册期利用 Python 标准库 **`inspect`** 反射扫描函数签名与类型注解，并调用 Pydantic 的 **`model_json_schema()`** 自动组装标准 OpenAPI JSON（供 `/docs` 渲染），只看 **3 条极简规则**：",
                "bullets": [
                    "**① 路径参数（Path）**：参数名出现在路由花括号里，如 `@router.get('/issues/{issue_id}')` 中的 `issue_id: int`——用来定位「哪一条资源」。",
                    "**② 请求体（Body）**：参数类型继承自 Pydantic `BaseModel`（如 `req: SearchReq`）——自动从 HTTP JSON Body 解析并做强校验，不合规直接返 `422`。",
                    "**③ 查询参数（Query）**：既不在路径 `{}` 里，又是 `int/str/bool` 等基础类型（如 `limit: int = 20`）——自动从 `?limit=20` 读取，常用于分页和筛选。",
                ],
            },
            {
                "title": "`APIRouter` + `Depends`：模块化拆分与依赖注入",
                "body": "千万别把 30 个接口全塞进一个 `main.py`！按业务域拆成 `issues_router`、`search_router`、`triage_router`，统一用 `app.include_router(..., prefix='/api/v1')` 挂载。更爽的是 `Depends(get_db)` 依赖注入：用 `try ... yield session ... except: await session.rollback(); raise ... finally: await session.close()` 写生成器，请求结束（哪怕中途抛异常）一定自动回滚并归还连接池！**进阶避坑**：如果接口返回 `StreamingResponse`（如 SSE 长连接），不要把整个流式过程绑死在一个 `Depends(get_db)` 连接上（旧版还会提前关闭会话），应在流内按需短借短还！",
            },
            {
                "title": "`response_model` 的隐藏安全作用（面试极爱问！）",
                "body": "很多人以为 `response_model=UserPublic` 只是用来给 `/docs` 生成漂亮文档的——错！它是一道**输出脱敏防火墙**（配合 Pydantic `from_attributes=True` 可直接转换 ORM 对象）。假设你从数据库查出了整行 `User` ORM 对象（里面装着 `password_hash`、`internal_notes`），直接 `return user` 时，FastAPI 会严格按 `response_model` 声明的字段列表裁剪过滤，把没声明的内部敏感字段全部丢掉，防止意外泄密！",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 将检索、分诊任务提交、SSE 进度流拆成独立 `APIRouter`，请求入口由 Pydantic DTO 挡住超长文本和非法模式（返 `422`），数据库会话通过 `async def get_db(): async with AsyncSessionLocal() as s: yield s` 自动托管生命周期。",
            },
        ],
        "codeDiff": {
            "title": "裸返回数据库对象 vs response_model 脱敏 + Depends 自动还连接",
            "lang": "python",
            "badTitle": "直接返回全表字段 + 手动开关会话易漏连接",
            "badCode": "@app.get('/users/{uid}')\nasync def get_user(uid: int):\n    db = AsyncSessionLocal()\n    user = await db.get(UserORM, uid)  # 若下面抛异常，db 永远没 close！\n    return user  # 危险：password_hash 也一起吐给前端了！",
            "badWhy": "一旦中途抛异常连接就泄漏直至拖垮连接池；且直接吐 ORM 对象极易把内部敏感字段暴露到公网响应中。",
            "goodTitle": "Depends(get_db) 托管连接 + response_model 严格裁剪输出",
            "goodCode": "router = APIRouter(prefix='/api/v1/users', tags=['users'])\n\n@router.get('/{uid}', response_model=UserPublicResp)\nasync def get_user(uid: int, db: AsyncSession = Depends(get_db)):\n    user = await db.get(UserORM, uid)\n    if not user:\n        raise HTTPException(status_code=404, detail='user not found')\n    return user  # FastAPI 按 UserPublicResp 自动剥离 password_hash",
            "goodWhy": "yield 依赖确保无论正常还是异常都自动关闭会话归还连接池；response_model 在序列化边界强制过滤敏感字段。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "FastAPI 的路径参数、查询参数和请求体在底层是怎么区分的？为什么它能自动生成 Swagger/OpenAPI 文档？",
                "keyPoints": ["inspect 读取函数签名", "路径模板匹配为 Path", "BaseModel 子类为 Body", "其余标量为 Query", "基于 JSON Schema 自动出文档"],
                "a": "FastAPI 在路由注册时通过 Python `inspect` 扫描处理函数的参数名和类型注解：出现在路径 `{}` 里的判为路径参数，继承自 Pydantic `BaseModel` 的判为 JSON 请求体，其余基础类型判为 URL 查询参数；同时利用 Pydantic 的 `model_json_schema()` 自动组装标准 OpenAPI JSON 供 `/docs` 渲染。",
            },
            {
                "tier": "二面深挖",
                "q": "FastAPI 声明 `response_model` 除了生成文档，还有哪两个关键工程价值？",
                "keyPoints": ["输出字段白名单脱敏裁剪", "响应契约校验防后端吐脏数据", "支持 ORM 对象自动转换 (from_attributes)"],
                "a": "① **防数据泄漏**：按白名单裁剪掉未声明字段（比如 ORM 对象上的 `password_hash` 或内部审计字段）；② **响应契约兜底**：保证返回给前端的数据结构、类型严格符合约定，若内部 Bug 吐了非法结构能在测试期立刻暴露。",
            },
            {
                "tier": "三面工程",
                "q": "FastAPI 的 `Depends(get_db)` 里用 `yield` 提供数据库会话时，如果路由函数里抛了异常，`yield` 后面的清理代码还会执行吗？",
                "keyPoints": ["会执行（finally 块必走）", "可在 except 里回滚事务", "注意 StreamingResponse 下 yield 会话生命周期坑"],
                "a": "只要把清理写在 `try ... yield session ... except: await session.rollback(); raise ... finally: await session.close()` 中，异常发生时 FastAPI 会向生成器 throw 异常，确保先回滚再关闭会话绝不泄漏连接。但要注意一个经典坑：如果接口返回 `StreamingResponse`（如 SSE），在旧版 FastAPI 中依赖可能在流完全结束前关闭会话，因此流式接口里需要按步骤独立获取短会话，不要把整个流式过程绑死在一个 DB 连接上。",
            },
        ],
        "interviewStandard": [
            "FastAPI 通过函数签名反射自动区分 Path/Query/Body，并在入口用 Pydantic 做 422 强校验、出口用 `response_model` 做白名单脱敏。",
            "我用 `APIRouter` 按域拆分接口，并用 `Depends` + `yield` 托管异步数据库会话，确保异常路径下连接也能零泄漏归还。",
        ],
    },

    "1.2.3": {
        "readingMin": 6,
        "intuition": "Git 不是「网盘备份」，而是代码的「时间机器 + 病历本」：写清楚 `feat:/fix:` 让你三个月后一眼看出改了啥，写好 `.gitignore` 让虚拟环境和密钥永远不污染仓库。",
        "deepSections": [
            {
                "title": "工作区 → 暂存区 → 本地仓库 → 远程仓库（30 秒分清四块地）",
                "body": "新手最怕用 Git 是因为没分清文件待在哪一层：你平时编辑代码在**工作区**；`git add` 是把准备打包的改动放进**暂存区（购物车）**；`git commit` 是给购物车结账拍下一张永久快照存进**本地仓库**；`git push` 才是把本地快照同步到 GitHub **远程仓库**。",
            },
            {
                "title": "面试官翻你 GitHub 时最看重的 3 个专业习惯",
                "body": "面试官点进你的项目仓库，30 秒就能判断你是真正做过工程，还是一次性把代码打包上传：",
                "bullets": [
                    "**小步原子提交 + Conventional Commits**：每次只解决一个清晰目标，前缀用 `feat:`（新功能）、`fix:`（修 Bug）、`refactor:`（重构）、`test:`（补测试）、`docs:`（文档），杜绝全仓库都是 `update` / `111`。",
                    "**干净的 `.gitignore`**：把 `.env`、`.venv/`、`__pycache__/`、`.pytest_cache/`、大体积模型权重和本地临时数据库文件统统忽略，绝不把上百 MB 垃圾推上去。",
                    "**分支隔离 + 安全回退**：开新特性拉 `git checkout -b feat/xxx`；线上改坏了优先用 `git revert <hash>`（新增一条反向提交安全撤回，不篡改公共历史），只有纯本地未推送的提交才用 `git reset`。",
                ],
            },
            {
                "title": "`git merge` vs `git rebase`、`git reset` vs `git revert` 怎么选？",
                "body": "这两对是面试高频送分题：① `merge` 保留真实分叉并产生合并节点，适合团队协作合并 PR；`rebase` 把你的本地提交「移植」到最新 `main` 后面，提交线干净笔直，但**绝不对已经推送到公共分支且别人基于它开发的提交做 force-push rebase**。② `revert` 会生成一条新提交去抵消旧改动，最安全、适合已 push 的主干；`reset --hard` 直接把指针往回拨并丢弃改动，只适合本地清理草稿。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "当前研习手账与 IssueLens 主仓都严格执行语义化提交和 Tag 里程碑（如 `v9.0-clarity`、`v10.0-feynman-os`），任何一次大改前都有干净快照，随时可一键回滚到稳定版本。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`git revert` 和 `git reset` 有什么本质区别？线上主干分支代码合错了应该用哪个？",
                "keyPoints": ["revert 新增反向提交不改历史", "reset 回拨指针会重写历史", "公共主干必须用 revert"],
                "a": "`git revert` 是新生成一条「反向抵消」的提交，完整保留历史记录；`git reset` 是把分支指针往回退，会改写提交历史。线上主干分支一旦已经推到远端，必须用 `git revert`，避免强制覆盖导致同事本地仓库历史分叉冲突。",
            },
            {
                "tier": "二面深挖",
                "q": "`git merge` 和 `git rebase` 的区别是什么？为什么大家都说“不要对公共分支做 rebase”？",
                "keyPoints": ["merge 保留分叉拓扑", "rebase 重放生成新 commit hash", "公共分支 rebase 会导致协作者历史分裂与重复冲突"],
                "a": "`merge` 会创建一个合并提交并保留原始分支图；`rebase` 会把当前分支的提交按顺序在目标分支顶端重新生成（**每个提交的 SHA-1 Hash 都会改变**）。如果对公共分支 rebase 并强推，其他同事拉代码时会发现历史完全对不上，引发大面积重复提交和合并冲突。",
            },
            {
                "tier": "三面工程",
                "q": "如果刚才不小心执行了 `git reset --hard` 丢了本地提交，还能救回来吗？",
                "keyPoints": ["git reflog 查看 HEAD 移动记录", "对象在 GC 前仍在 .git/objects", "reset 或 checkout 找回对应 hash"],
                "a": "能救！只要改动曾经 `git commit` 过，Git 底层对象在垃圾回收（默认 30–90 天）前并没有真正从磁盘删掉。执行 `git reflog` 找到 `reset` 之前的那个 commit hash，再用 `git checkout -b rescue <hash>` 或 `git reset --hard <hash>` 就能原地复活。",
            },
        ],
        "interviewStandard": [
            "我习惯按 Conventional Commits 小步原子提交，并在公共主干回滚时坚持用 `git revert` 而不是 `git reset --hard` 重写历史。",
            "通过严格的 `.gitignore` 隔离 `.env` 与虚拟环境，并用语义化版本 Tag 给关键里程碑留档，确保随时可追踪和回退。",
        ],
    },

    "1.3.1": {
        "readingMin": 8,
        "intuition": "HTTP 请求就像寄快递：快递单抬头写着「做什么动作（GET/POST/PUT/DELETE）+ 寄给谁（URL）+ 暗号标签（Header）」，箱子里装着具体货物（Body）；而「幂等」的意思就是——同一个快递不小心被快递员按了 3 次门铃，屋里结果还是一样，不会平白多扣 3 次钱！",
        "deepSections": [
            {
                "title": "HTTP 请求与响应报文的 4 个组成部分",
                "body": "不管你用浏览器、curl 还是 `httpx`，发出去的 HTTP/1.1 报文其实都是纯文本四段结构：**① 起始行**（请求行 `POST /api/v1/triage HTTP/1.1` / 响应状态行 `HTTP/1.1 200 OK`）→ **② 头部 Headers**（`Authorization`、`Content-Type: application/json`、`Idempotency-Key` 等键值对）→ **③ 空行**（分隔头和体）→ **④ 消息体 Body**（实际传输的 JSON/二进制内容）。",
            },
            {
                "title": "GET / POST / PUT / PATCH / DELETE 的核心语义与幂等表",
                "body": "面试官最常抓着「安全性」和「幂等性」两概念拷打：**安全（Safe）**指不修改服务器状态（只读）；**幂等（Idempotent）**指「发 1 次和发 N 次，服务器端产生的最终状态完全相同」（注意：幂等看的是**服务器状态**，不是每次返回的状态码都必须一样！）。",
                "bullets": [
                    "**`GET`（查）**：安全 ✅ + 幂等 ✅。绝不能在 GET 里做扣钱/删库，因为浏览器预加载、搜索引擎爬虫和代理缓存随时会重放 GET。",
                    "**`POST`（增/触发动作）**：不安全 ❌ + **默认不幂等 ❌**。发 2 次 `POST /orders` 会生成 2 笔订单！想让 POST 幂等，必须业务层自己加 `Idempotency-Key` 或唯一约束。",
                    "**`PUT`（全量覆盖更新）**：不安全 ❌ + 幂等 ✅。把 `title` 改成 `'A'` 覆盖 1 遍和覆盖 10 遍，数据库里最终结果都是 `'A'`。",
                    "**`DELETE`（删）**：不安全 ❌ + 幂等 ✅。删 1 次记录没了（返 200/204），再删 1 次记录依然没了（可能返 404），但数据库最终状态相同。",
                ],
            },
            {
                "title": "最容易踩的 2 个坑：把 GET 传参当成加密 & 以为 POST 绝对不能放 URL 参数",
                "body": "① 有人背老八股说“POST 比 GET 安全因为参数在 Body 里看不到”——**大错特错！** 在明文 HTTP 下，抓包工具看 Body 和看 URL 一样赤裸；真正的加密靠的是 **HTTPS (TLS)**，而非用 POST 代替 GET！② 另一个坑是把 `POST` 和 `PUT` 的区别说成“一个新增一个修改”——精准区别在于 `PUT` 是**客户端指定完整资源位置的全量幂等替换**，而 `POST` 是由服务端生成新资源或触发非幂等动作。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 严格区分动词：查 Issue 详情走 `GET`（可安全重试）；提交分诊任务走 `POST /api/v1/triage` 但强制绑定请求指纹 `sha256(repo+issue+mode)`，把原本非幂等的 POST 改造成**工程级幂等接口**（重复点击直接返 `202` 复用已有 `job_id`）。",
            },
        ],
        "comparison": {
            "headers": ["方法", "典型语义", "是否只读(安全)", "是否幂等", "超时后能否无脑重试"],
            "rows": [
                ["GET", "查询资源", "是", "是", "可以（配合退避）"],
                ["PUT", "全量覆盖更新", "否", "是", "可以（前提是全量替换）"],
                ["DELETE", "删除指定资源", "否", "是", "可以"],
                ["POST", "新建资源 / 触发任务", "否", "**否（默认）**", "**严禁无脑重试**（除非带幂等键）"],
            ],
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "HTTP 里 GET、POST、PUT、DELETE 的本质区别是什么？什么叫「幂等性」？",
                "keyPoints": ["幂等指发1次与发N次服务端最终状态一致", "GET安全且幂等", "PUT全量覆盖幂等", "POST默认非幂等"],
                "a": "幂等性指的是同一个请求执行 1 次和重复执行 N 次，对服务端数据产生的最终状态完全一致。`GET` 只读且幂等；`PUT` 全量替换资源、`DELETE` 删除指定资源，按协议语义都是幂等的；而 `POST` 用于创建新资源或触发动作，默认**不幂等**，重复发送会制造重复记录。",
            },
            {
                "tier": "二面深挖",
                "q": "面试常见陷阱：“用 POST 提交密码比用 GET 更安全”，这句话对吗？",
                "keyPoints": ["传输层同样明文不更安全", "加密靠 HTTPS/TLS", "GET 的真实风险是 URL 落入浏览器历史/网关访问日志"],
                "a": "不准确！在未加密的 HTTP 上，POST 的 Body 和 GET 的 URL 都能被中间人直接抓包看到，真正防窃听靠的是 HTTPS（TLS 加密）。之所以密码/Token 绝不能放 GET Query 里，是因为 URL 会被明文记录在浏览器历史、Nginx 访问日志和代理服务器日志里，造成旁路泄露。",
            },
            {
                "tier": "三面工程",
                "q": "既然 `POST` 默认非幂等，那前端用户在弱网下狂点「提交分诊」或网关心跳超时重试了 `POST`，后端怎么保证绝不重复建任务或重复烧 LLM Token？",
                "keyPoints": ["客户端/服务端生成幂等键或业务指纹", "Redis SET NX EX 拦截并发窗口", "数据库 UNIQUE 约束做最终防线"],
                "a": "靠「业务指纹/Idempotency-Key + 两道防线」：入口计算请求指纹 `sha256(repo + issue_id + mode)`，第一道用 Redis `SET key job_id NX EX` 拦住秒级并发重复提交并直接返回同一个 `job_id`；第二道在数据库建唯一索引做持久层兜底，把非幂等的 POST 变成严格幂等。",
            },
        ],
        "interviewStandard": [
            "幂等性衡量的是「重复请求对服务端最终状态是否一致」：`GET/PUT/DELETE` 语义幂等，`POST` 默认非幂等，超时后绝不能盲目重试。",
            "在 IssueLens 中，我通过 `POST` + 请求指纹幂等键 + 数据库唯一约束，把长耗时 AI 分诊改造成了防重复提交的幂等接口。",
        ],
    },

    "1.3.2": {
        "readingMin": 8,
        "intuition": "HTTP 状态码就是服务器递回来的一张「三位数字诊断书」：2 开头代表办妥了，4 开头代表「你传的不对/没权限/太快了」（重试也没用，除了 429），5 开头代表「服务器或半路网关出毛病了」（多数可以退避重试，但得先看幂等！）。",
        "deepSections": [
            {
                "title": "先记住 5 大阵营，再背 11 个面试必考码",
                "body": "不要死记硬背数字！先按首位分清责任方：**`2xx` 成功、`3xx` 跳转、`4xx` 客户端背锅、`5xx` 服务端背锅**。面试真正天天问的只有下面这 11 个：",
                "bullets": [
                    "**`200 OK` vs `201 Created` vs `202 Accepted`**：`200` 同步办完给结果；`201` 新资源创建成功；`202` **已接单正在后台异步跑**（AI 分诊提交任务返回 `job_id` 最标准的码！）。",
                    "**`400 Bad Request` vs `422 Unprocessable Entity`**：`400` 是请求语法烂了（比如 JSON 少了个大括号）；`422` 是 JSON 语法没错，但**业务字段校验不通过**（比如年龄填 `-5`、必填字段缺失——FastAPI/Pydantic 默认返回的就是 `422`！）。",
                    "**`401 Unauthorized` vs `403 Forbidden`（必考区分！）**：`401` 是「**你是谁？没登录或 Token 过期**」（未认证）；`403` 是「**我知道你是谁，但你不配进这扇门**」（已认证但无权限——注意 GitHub 触发限流时也会返回 `403` + `X-RateLimit-Remaining: 0`！）。",
                    "**`404 Not Found` vs `429 Too Many Requests`**：`404` 查无此人；`429` 刷太快被限流了，必须老实读取响应头 **`Retry-After`** 等待后再试。",
                ],
            },
            {
                "title": "`500` / `502` / `503` / `504` 四兄弟到底谁坏了？",
                "body": "很多人一看到 5 开头就全说「服务器挂了」，面试官一追问就露馅！想象你（客户端）通过前台（Nginx 网关）联系后厨（FastAPI 后端）：",
                "bullets": [
                    "**`500 Internal Server Error`**：后厨自己写的代码抛了未捕获异常（比如空指针 `TypeError`、除以零）。",
                    "**`502 Bad Gateway`**：前台去喊后厨，结果后厨进程崩了/重启中，或者吐回了一堆前台看不懂的乱码响应。",
                    "**`503 Service Unavailable`**：后厨太忙或正在维护，主动挂出「暂停营业」牌子（通常附带 `Retry-After`）。",
                    "**`504 Gateway Timeout`**：前台把单子递给后厨了，苦等了 60 秒后厨还没出菜，前台不等了直接退单报错！",
                ],
            },
            {
                "title": "最致命的重试陷阱：哪些码能重试？遇到 `504` 为什么不能无脑重试？",
                "body": "① **不能重试的码**：`400 / 401 / 403(无权限) / 404 / 422`——你原样重发 100 遍还是错，纯浪费资源，必须快速失败（Fast-Fail）！**唯一例外是带限流头的 `403` 和 `429`**，它们需要按 `Retry-After` / `X-RateLimit-Reset` 休眠后重试。② **`502/503/504` 的隐藏地雷**：遇到 `504` 只代表**网关等超时了，并不代表后端没执行成功！** 如果是只读 `GET`，放心重试；但如果是 `POST` 写评论/扣款/发邮件，盲目重试会直接制造重复数据！必须先确认接口具备幂等键。",
            },
            {
                "title": "在 IssueLens 里的真实落地",
                "body": "IssueLens 把 HTTP 状态码彻底工程化：Pydantic 校验异常统一返 `422`；异步分诊提交返 `202 Accepted`；上游 GitHub/LLM 客户端只对「幂等请求 + `429/502/503/504` 或限流 `403`」执行带随机抖动的指数退避。",
            },
        ],
        "comparison": {
            "headers": ["状态码", "白话含义", "责任方", "客户端该如何处理"],
            "rows": [
                ["401 vs 403", "401 没登录 / 403 没权限（或 GitHub 限流）", "客户端", "401 跳登录/刷 Token；403 检查是否含限流头，否则报错"],
                ["422", "JSON 合法但字段规则校验失败（FastAPI 标配）", "客户端", "立即报错，绝不重试"],
                ["429", "请求频率超限", "限流策略", "读 `Retry-After` 休眠后退避重试"],
                ["502 / 503 / 504", "502 坏网关 / 503 过载维护 / 504 网关等超时", "服务端/网关", "**仅对幂等操作**做指数退避 + Jitter 重试"],
            ],
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`401` 和 `403` 有什么区别？`400` 和 `422` 在 FastAPI 里有什么区别？",
                "keyPoints": ["401 未认证(你是谁)", "403 无权限(不能进)", "400 语法/格式坏", "422 语义/Schema校验失败"],
                "a": "`401` 是未认证（没带凭证或 Token 过期，系统不知道你是谁）；`403` 是已认证但权限不足（系统知道你是谁，但禁止访问，GitHub 限流也会返回 403）。`400` 表示请求报文语法本身损坏（如非法 JSON），而 `422` 表示报文语法合法但字段内容违反 Pydantic 业务约束。",
            },
            {
                "tier": "二面深挖",
                "q": "线上监控告警出现大量 `502` 和 `504`，你在排障时怎么第一时间判断分别该查哪里？",
                "keyPoints": ["502 上游进程崩溃/连接被拒/协议错误", "504 上游活着但响应超时", "查 OOM/重启日志 vs 查慢 SQL/外部阻塞"],
                "a": "`502 Bad Gateway` 说明网关连不上后端或后端中途断连，第一时间查后端容器是否 OOMKilled、崩溃重启或端口监听异常；`504 Gateway Timeout` 说明后端活着但处理太慢超过网关超时阈值，第一时间查慢 SQL、外部 LLM/HTTP 同步阻塞或连接池耗尽。",
            },
            {
                "tier": "三面工程",
                "q": "调用第三方接口时遇到 `504 Gateway Timeout`，为什么 `GET` 可以直接退避重试，而 `POST` 绝对不能盲目重试？",
                "keyPoints": ["504 不等于服务端未执行", "后端可能已经落库/写评论成功", "POST 非幂等盲重试造脏数据", "需靠 Idempotency-Key 解决"],
                "a": "因为 `504` 只是中间网关等不及掐断了响应，**后端可能早已处理完并提交了事务**！只读 `GET` 是幂等的，重拉一遍没副作用；但非幂等 `POST`（比如给 GitHub 写评论、创建订单）如果盲目重试，就会在对方系统里造出重复数据。想安全重试写接口，必须先做查重核对或使用 `Idempotency-Key`。",
            },
        ],
        "interviewStandard": [
            "我将状态码清晰分为两类处理：400/401/403(非限流)/404/422 立即快速失败，429 与 502/503/504 在**确保操作幂等**的前提下按 `Retry-After` 与指数退避重试。",
            "`502` 优先查后端进程崩溃或 OOM，`504` 优先查慢查询与外部超时阻塞，并且绝不对非幂等 `POST` 的 `504` 做盲目重试。",
        ],
    },

    "1.3.3": {
        "readingMin": 11,
        "intuition": "用 `httpx.AsyncClient` 调外部 API，绝不只是「发个请求拿 JSON」——你必须管好 **4 个闹钟（四维超时）**、**1 个电话总机（连接池复用）**、**1 张重试红绿灯（状态码 + 幂等）**、以及 **1 把防漂移书签（Link 游标分页 + 增量同步）**。",
        "deepSections": [
            {
                "title": "① 为什么必须拆清 4 个超时？`connect` 和 `pool` 到底差在哪？（高频易错！）",
                "body": "把调 GitHub API 想象成公司员工借用前台的「2 部公司座机」给外卖店打电话，你必须设齐 4 个闹钟（`httpx.Timeout(connect=5.0, read=15.0, write=5.0, pool=5.0)`）：",
                "bullets": [
                    "**`pool` 超时（等公司空座机）**：你的连接池上限只有 2 条连接，现在 5 个协程同时要发请求，后 3 个得在公司内部排队等别人挂电话。**等不到空闲连接报的是 `PoolTimeout`，不是 `ConnectTimeout`！**",
                    "**`connect` 超时（拨号等对方接通）**：抢到座机开始拨号（TCP 三次握手 + TLS 握手），响铃 5 秒对方压根没人接或防火墙丢包，报 `ConnectTimeout`。",
                    "**`write` 超时（我说的话对方收不到）**：接通后你往对方发大请求体，发了 5 秒对方网络卡死收不进去，报 `WriteTimeout`。",
                    "**`read` 超时（对方接通了但不说话）**：对方接通后处理太慢，连续 15 秒没吐一个字节回来，报 `ReadTimeout`。",
                ],
            },
            {
                "title": "② 为什么必须全局复用同一个 `AsyncClient`，绝不在循环里每次 `async with` 新建？",
                "body": "新手常误以为「不复用就不能异步」——**错！哪怕每次新建也能异步跑，真正要命的是底层网络和操作系统资源会被瞬间榨干！** 每新建并关闭一个 `AsyncClient`，都会经历一次完整的 TCP 三次握手 + TLS 加密握手（白白多花几十到上百毫秒），而且主动关闭的一端会在操作系统里留下 **`TIME_WAIT` 状态套接字**（默认停留 60 秒不释放）。高并发循环里疯狂开关客户端，很快就会把本机临时端口和文件描述符（`fd`，`Too many open files`）全部打爆！复用同一个 `AsyncClient` 就能开启 **HTTP Keep-Alive 长连接复用**，省去反复握手并保住系统资源。",
            },
            {
                "title": "③ 状态码分级、GitHub 二级限流与「POST 504 幂等陷阱」",
                "body": "拿到响应码后，重试逻辑必须严守边界，绝不能写一个粗暴的 `if status != 200: retry()`：",
                "bullets": [
                    "**快速失败（绝不重试）**：`400`、`401`（Token 失效）、`403`（真无权限）、`404`、`422`（参数校验错，GitHub 翻页超限也会报 `422`）。",
                    "**读头等待后重试**：`429` 和 GitHub 特有的**限流 `403`**——必须同时检查 `X-RateLimit-Remaining == '0'`（读 `X-RateLimit-Reset` 睡到重置时间）以及**二级防滥用限流头 `Retry-After`**！",
                    "**瞬时网关错 + 幂等前提**：`502 / 503 / 504` 可以退避重试，**但前提是当前请求是幂等的（如 `GET` 拉取 Issue）**！如果是 `POST` 写评论/打标签遇到 `504`，对方其实可能已经写进去了，盲目重试会发两条一模一样的评论！",
                    "**防重试风暴（Retry Storm）**：1000 个协程同时遇到上游抖动，如果大家都在整 2s、4s、8s 齐步重试，会把刚恢复的上游再次一浪打死；必须在指数退避上叠**随机抖动（Full Jitter：`random.uniform(0, base * 2**attempt)`）**把重试波峰打散！",
                ],
            },
            {
                "title": "④ 同步 5,856 条 Issue 的分页大坑：为什么不用 `?page=N` 而用 `Link` 游标 + `since`？",
                "body": "假设你按「最新更新倒序」用 `?page=1&per_page=100` 一页页往后翻（本质是 `OFFSET` 偏移量分页），在同步的几分钟里仓库还在不断变化，页边界就会疯狂漂移：",
                "bullets": [
                    "**前面新增 2 条 → 重复数据**：原来第 1 页末尾的 2 条被往后挤进第 2 页，你翻第 2 页时会把它们再抓一遍。",
                    "**前面删除/关闭 2 条 → 静默漏数据（最隐蔽！）**：前面少了 2 条，后面数据整体往前缩 2 格，你翻到第 2 页时，原本第 2 页最前面的 2 条已经被拉进了第 1 页，你会**神不知鬼不觉永久漏掉它们**！",
                    "**深分页硬上限**：GitHub Search API 最多只给返回 **1,000 条（10 页 × 100）**，REST 深翻页不仅慢还会直接报 `422`。",
                    "**IssueLens 生产级三板斧**：① **全量初抓**严格跟随响应头 **`Link: <...>; rel=\"next\"`**（GitHub 官方底层游标分页，绝不自己手拼 `page+1`）+ `sort=created&direction=asc` 稳定锚点；② **每日增量同步**只带 **`since=<上次最大 updated_at ISO8601>&sort=updated`** 拉变更过的 Issue；③ **本地落库**用 PostgreSQL **`INSERT ... ON CONFLICT (repo, issue_number) DO UPDATE`** 幂等 Upsert，彻底不怕重复！",
                ],
            },
        ],
        "comparison": {
            "headers": ["超时/机制维度", "生活类比", "对应异常 / 头", "工程正确做法"],
            "rows": [
                ["`pool` 超时", "等公司空闲座机", "`httpx.PoolTimeout`", "合理设 `Limits(max_connections)` 与信号量并发上限"],
                ["`connect` 超时", "拨号响铃没人接", "`httpx.ConnectTimeout`", "设短值 `5s`，快速发现网络不通"],
                ["`read` 超时", "接通后对方不说话", "`httpx.ReadTimeout`", "按上游 P99 设 `15s`，防协程永久挂死"],
                ["`Link` 游标 + `since`", "用书签夹住上次读的那条", "`Link: rel=\"next\"`", "消除增删导致的重复与漏数据，配合 Upsert 落库"],
            ],
        },
        "codeDiff": {
            "title": "循环内新建无超时客户端 + 手拼 page vs 复用连接池 + 四维超时 + Link 游标",
            "lang": "python",
            "badTitle": "每次新建客户端 + 无超时 + 手拼 ?page=N",
            "badCode": "async def sync_bad(repo: str):\n    for page in range(1, 60):\n        # 坑1：每次新建 AsyncClient，反复握手 + TIME_WAIT/fd 泄漏！\n        # 坑2：未配四维超时，网络抖动永久卡死协程！\n        # 坑3：手拼 page=N 遇增删会重复+漏数据，深分页还会 422！\n        async with httpx.AsyncClient() as client:\n            r = await client.get(f'https://api.github.com/repos/{repo}/issues?page={page}')\n            if r.status_code != 200:\n                continue  # 坑4：吞掉 403/429 限流与 Retry-After",
            "badWhy": "同时踩中四大生产事故：连接池未复用耗尽 fd/端口、无超时挂死协程、偏移分页数据漂移漏抓、忽视限流头导致账号被封。",
            "goodTitle": "复用 AsyncClient + 四维超时 + Link 游标 + 退避 Jitter + Upsert",
            "goodCode": "timeout = httpx.Timeout(connect=5.0, read=15.0, write=5.0, pool=5.0)\nlimits = httpx.Limits(max_connections=20, max_keepalive_connections=10)\n\nasync def sync_issues(client: httpx.AsyncClient, url: str, since_iso: str | None = None):\n    params = {'state': 'all', 'per_page': 100, 'sort': 'updated', 'direction': 'asc'}\n    if since_iso:\n        params['since'] = since_iso  # 每日增量只拉变更\n    while url:\n        r = await request_with_jitter_backoff(client, 'GET', url, params=params)\n        await upsert_issues_batch(r.json())  # ON CONFLICT DO UPDATE 幂等落库\n        url = r.links.get('next', {}).get('url')  # 跟随官方 Link 游标\n        params = None  # next URL 已自带游标参数",
            "goodWhy": "长连接复用零端口浪费、四维超时精准隔离故障、Link 游标 + since 增量 + Upsert 保证不重不漏不触发深分页上限。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`httpx.Timeout` 里的 `connect`、`read`、`pool` 超时分别指什么？为什么必须复用同一个 `AsyncClient`？",
                "keyPoints": ["pool 等连接池空位", "connect 等 TCP/TLS 握手", "read 等服务端吐字节", "复用开启 Keep-Alive 防 TIME_WAIT 与 fd 耗尽"],
                "a": "`pool` 是并发数超出 `max_connections` 时在本地排队等空闲连接的超时；`connect` 是建立 TCP+TLS 握手的超时；`read` 是连接建立后等待对方返回数据的间隔超时。必须全局复用 `AsyncClient` 是为了启用 HTTP Keep-Alive 长连接池，避免每次请求反复 TCP/TLS 握手，防止大量短连接堆积 `TIME_WAIT` 和耗尽系统文件描述符（fd）。",
            },
            {
                "tier": "二面深挖",
                "q": "同步抓 5,856 条 GitHub Issue 时，为什么不能靠手拼 `?page=N` 翻页？生产级怎么做到不重不漏且支持每日增量？",
                "keyPoints": ["新增导致重复、删除/关闭导致漏数据", "Search API 1000条上限与深分页 422", "跟随响应头 Link: rel=next 游标", "增量用 since=<ISO8601> + ON CONFLICT DO UPDATE"],
                "a": "偏移量分页 `?page=N` 在动态数据上会发生页边界漂移：前面新增会把旧数据挤到下一页造成**重复**，前面删除/关闭会把后面数据往前拉导致**静默漏数据**，且深翻页性能骤降甚至触发 `422`（Search API 更有 1,000 条硬上限）。生产做法是：全量跟随响应头 `Link: <...>; rel=\"next\"` 游标拉取，每日增量传 `since=<ISO8601>&sort=updated`，落库统一用 `ON CONFLICT (repo, issue_number) DO UPDATE` 幂等 Upsert。",
            },
            {
                "tier": "三面工程",
                "q": "如果调用外部 API 时遇到 `403/429/502/504`，你的重试策略怎么设计？为什么 `POST` 遇 `504` 不能盲目重试？如何防重试风暴？",
                "keyPoints": ["400/401/404/422 快速失败", "429 与限流 403 读 Retry-After / X-RateLimit-Reset", "504 下 POST 可能已执行成功不可盲重试", "指数退避 + Full Jitter 打散并发波峰"],
                "a": "① `400/401/404/422` 及真无权限 `403` 直接失败不重试；② `429` 和带 `X-RateLimit-Remaining: 0` 或 `Retry-After` 的 `403` 严格按头休眠；③ `502/503/504` 仅对**幂等请求**重试，非幂等 `POST` 遇 `504` 时对方可能已成功落库，盲重试会制造重复写操作；④ 重试延迟采用「指数退避 + Full Jitter 随机抖动」，把成百上千个同时失败的并发请求错峰打散，避免重试风暴二次打垮上游。",
            },
        ],
        "interviewStandard": [
            "我在 `httpx.AsyncClient` 上全局复用连接池保 Keep-Alive（防 `TIME_WAIT` 和 fd 耗尽），拆齐 `connect/read/write/pool` 四维超时，并对幂等请求的瞬时错采用指数退避 + 随机抖动，严格遵守 `Retry-After` 且绝不对非幂等 `POST 504` 盲重试。",
            "抓取 GitHub 数据时抛弃易发生增删漂移和深分页上限的 `?page=N`，改用官方 `Link: rel=\"next\"` 游标全量 + `since` 增量 + 数据库 `ON CONFLICT DO UPDATE` 幂等落库。",
        ],
    },

    "1.4.1": {
        "readingMin": 7,
        "intuition": "哈希表就像查字典的「姓名→座位号花名册」：只要把「以前见过的数」记在字典里，原本需要两层循环 O(n²) 挨个配对的问题，瞬间就能降到 O(n) 一趟扫完！",
        "deepSections": [
            {
                "title": "什么时候第一反应就该掏出哈希表？",
                "body": "只要题目里出现**「快速判断某个值之前有没有出现过」「统计每个元素出现次数」「按某种特征把元素分组」**这三类信号，90% 都是哈希表（`dict` / `set`）的主场！核心思想只有一个：**用 O(n) 的额外空间，把 O(n) 的线性查找压成 O(1)**。",
            },
            {
                "title": "三道母题的精确破题钥匙（不要混背！）",
                "body": "这三道 Hot 100 高频题各自练的其实是哈希表的三种用法：",
                "bullets": [
                    "**LC 1 两数之和（查补数）**：遍历到 `x` 时，不往后找 `target - x`，而是回头查 `seen` 字典里有没有 `target - x`；有就立刻返回 `[seen[target - x], i]`，没有再把 `seen[x] = i` 存进去（先查后存，天然避免自己和自己配对！）。",
                    "**LC 49 字母异位词分组（造分组 Key）**：`\"eat\"` 和 `\"tea\"` 排序后都是 `\"aet\"`，或者统计 26 字母频次转成不可变元组 `tuple(cnt)` 作为字典 Key——**记住 Python 里 `list` 不能做 dict 的 Key，必须转 `tuple` 或 `str`！**",
                    "**LC 128 最长连续序列（只从起点数！）**：先把数组扔进 `set`。关键技巧：**只有当 `x - 1` 不在 `set` 里时，`x` 才是一段连续序列的真正起点**，此时才 `while` 往后数 `x+1, x+2...`！这样每个数字最多被访问 2 次，严格 O(n)（千万别先排序，排序是 O(n log n) 会被面试官扣分！）。",
                ],
            },
            {
                "title": "面试官最爱追问的底层坑：为什么哈希表查是 O(1)，什么时候会退化？",
                "body": "哈希表通过哈希函数把 Key 直接算出数组下标，所以平均 O(1)。但如果大量不同 Key 算出了同一个下标（**哈希冲突**），退化到最坏情况查找会变成 O(n)。Python `dict` 底层用的是**开放寻址法（Open Addressing）+ 紧凑数组**（Python 3.7+ 还保证了**插入有序**！），装载因子超过 `2/3` 时自动扩容重哈希。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 128「最长连续序列」要求 O(n) 时间复杂度，代码里明明套了一个 `for` 和一个 `while`，为什么它依然是 O(n) 而不是 O(n²)？",
                "keyPoints": ["if (x - 1) not in num_set 剪枝", "只有序列起点才进入 while", "每个元素最多被访问两次", "需遍历 set 而非原数组防重复元素"],
                "a": "因为有 `if x - 1 not in num_set:` 这道剪枝！只有真正连续段的起点才会进入内层 `while` 循环，中间元素全部直接跳过，因此每个数字在整个算法里最多被外层摸 1 次、被内层数 1 次，总操作数 ≤ 2n，严格 O(n)。注意外层一定要遍历去重后的 `num_set`，否则原数组里如果有 10 万个重复起点就会退化成 O(n²)！",
            },
            {
                "tier": "二面深挖",
                "q": "LC 49「字母异位词分组」用 `tuple(sorted(s))` 和用「26 位频次计数元组」作为 Key，时间复杂度有什么区别？",
                "keyPoints": ["排序 Key 是 O(N * K log K)", "26 字母计数 Key 是 O(N * (K + 26))", "字符串很长时计数法更优"],
                "a": "设 N 个字符串、平均长度 K：排序做 Key 的复杂度是 O(N · K log K)；用长度为 26 的频次数组转 `tuple` 做 Key，只需扫一遍字符，复杂度是 O(N · (K + 26))，在单词很长时更快。但如果是包含 Unicode 字符的通用场景，排序法反而更简洁通用。",
            },
            {
                "tier": "三面工程",
                "q": "Python 的 `dict` 为什么在 3.7+ 能保持插入顺序？为什么 `list` 不能做字典 Key 而 `tuple` 可以？",
                "keyPoints": ["紧凑 entries 数组 + 稀疏 indices 索引表", "Key 必须不可变/可哈希 (__hash__)", "可变对象修改后哈希值变化会找不到槽位"],
                "a": "Python 3.7+ 将 `dict` 拆成了「稀疏哈希索引表 `indices`」+「按插入顺序紧密排列的键值对数组 `entries`」，既省内存又天然保序。字典 Key 必须可哈希且哈希值在生命周期内不变，`list` 是可变的，若允许做 Key 一旦 `append` 就会导致哈希值改变再也查不到，所以禁止；只含不可变元素的 `tuple` 才可做 Key。",
            },
        ],
        "interviewStandard": [
            "遇到查补数、分组和去重判存优先用哈希表把查找降到 O(1)；LC 128 必须遍历去重后的 `set` 并通过 `x-1 not in s` 保证每个起点只展开一次。",
            "Python `dict` 底层基于开放寻址 + 紧凑 `entries` 数组实现平均 O(1) 查找与插入保序，Key 必须是不可变可哈希对象。",
        ],
    },

    "1.4.2": {
        "readingMin": 7,
        "intuition": "双指针分两派：**「快慢指针」**像推土机原地筛出好元素（LC 283），**「左右对撞指针」**像两头夹逼的钳子，每一步都凭单调性直接枪毙掉一整批不可能更优的组合（LC 11 / 15）。",
        "deepSections": [
            {
                "title": "快慢双指针（同向）：LC 283 移动零的不变量",
                "body": "设定一条死规矩（循环不变量）：**`slow` 左边全是非零好元素，`[slow, fast)` 之间全是零**。`fast` 从左到右探路，只要遇到非零数，就和 `nums[slow]` 交换并让 `slow += 1`。全程原地操作 O(1) 额外空间，且非零元素相对顺序丝毫不乱！",
            },
            {
                "title": "对撞双指针（相向）：LC 11 盛水容器为什么一定移动「较短的那根板」？",
                "body": "容器水量 = `min(height[L], height[R]) × (R - L)`。每向内走一步，宽度 `(R - L)` 必然变小 1。如果移动**较长的那根板**，新的短板高度**只会 ≤ 原来的短板**，高不增、宽变小，面积 100% 变小！所以**只有放弃当前短板向内缩，才有可能撞见更高的板子让面积反超**——这就是贪心正确性的数学证明！",
            },
            {
                "title": "LC 15 三数之和：面试官专盯你的「两层去重」细节",
                "body": "先排序，固定第一个数 `nums[i]`，再用左右指针 `L, R` 找和为 `-nums[i]` 的两个数。90% 挂在这题的同学都死在去重时机写反了：",
                "bullets": [
                    "**第 1 层去重（固定位 `i`）**：`if i > 0 and nums[i] == nums[i - 1]: continue`——注意是跟**前一个**比（`i-1`），绝不能跟 `i+1` 比，否则会把 `[-1, -1, 2]` 这种合法解误杀！",
                    "**第 2 层去重（找到一组解之后再缩 `L` 和 `R`）**：收集完答案后，`while L < R and nums[L] == nums[L+1]: L += 1`、`while L < R and nums[R] == nums[R-1]: R -= 1`，最后再 `L += 1; R -= 1`。",
                    "**顺手剪枝**：因为排过序，只要 `nums[i] > 0`，后面全正数不可能凑出 0，直接 `break`！",
                ],
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 11「盛最多水的容器」为什么每次只移动较短的一侧指针，不会错过真正的最大面积吗？",
                "keyPoints": ["面积由短板和宽度共同决定", "移长板宽度减1且高度受限于原短板必变小", "等价于一次剪掉短板与其余所有板子的组合"],
                "a": "不会错过！假设 `height[L] <= height[R]`，此时以 `L` 为边界的所有更窄组合，宽度都比 `(R-L)` 小，而短板高度绝不会超过 `height[L]`，所以它们全都不可能大于当前面积。因此可以安全淘汰 `L`（`L += 1`），把 O(n²) 降成 O(n)。",
            },
            {
                "tier": "二面深挖",
                "q": "LC 15「三数之和」外层去重为什么必须写 `nums[i] == nums[i-1]` 而不能写 `nums[i] == nums[i+1]`？",
                "keyPoints": ["允许同一个三元组内出现相同数字如 [-1,-1,2]", "不允许不同三元组起点重复", "比 i-1 保证首次出现时被充分搜索"],
                "a": "因为题目禁止的是「结果集里出现重复的三元组」，但允许单个三元组内部包含两个相同数字（例如 `[-1, -1, 2]`）。如果写 `nums[i] == nums[i+1]` 跳过，遇到第一个 `-1` 就直接跳了，永远凑不出 `[-1, -1, 2]`；写 `nums[i] == nums[i-1]` 则是让第一个 `-1` 把所有含 `-1` 的解找全，第二个 `-1` 再跳过。",
            },
            {
                "tier": "三面工程",
                "q": "如果把三数之和改成「四数之和 / k 数之和」，你会怎么抽象，时间复杂度是多少？",
                "keyPoints": ["先排序", "递归固定前 k-2 个数并做同样去重与极值剪枝", "最内层退化为双指针 O(n)", "总复杂度 O(n^(k-1))"],
                "a": "排序后写成通用递归 `kSum(start, k, target)`：当 `k == 2` 时退化为 O(n) 对撞双指针；当 `k > 2` 时循环枚举当前位（同样执行 `i > start and nums[i] == nums[i-1]` 去重），加上最小和 > target / 最大和 < target 剪枝，总时间复杂度为 O(n^(k-1))。",
            },
        ],
        "interviewStandard": [
            "快慢双指针靠维护「已处理区间不变量」实现 O(1) 原地整理；对撞双指针靠单调性每步淘汰一整片劣解，将 O(n²) 降为 O(n)。",
            "三数之和核心是「排序 + 外层 `i-1` 去重 + 命中后内层左右去重 + `nums[i] > 0` 提前剪枝」。",
        ],
    },

    "1.4.3": {
        "readingMin": 7,
        "intuition": "前缀和就像「记总账本」：只要每天记下从年初到今天的累计支出，想知道任意两天之间花了多少钱，只需做**一次减法**，不用重新把中间几十天再加一遍！",
        "deepSections": [
            {
                "title": "前缀和 + 哈希表（LC 560 和为 K 的子数组）：为什么不能用滑动窗口？",
                "body": "这是面试官最喜欢挖的坑！如果数组里有**负数或 0**，窗口变宽和不一定变大、窗口变窄和不一定变小，**单调性彻底破坏，滑动窗口直接失效！** 正确解法是前缀和变形：子数组 `[j+1..i]` 的和为 `k`，等价于 `pre[i] - pre[j] == k`，也就是在遍历到 `i` 时，去哈希表里查**「之前出现过几次前缀和等于 `pre[i] - k`」**！",
                "bullets": [
                    "**生死初始化 `cnt = {0: 1}`**：表示「还没开始遍历时，前缀和 0 已经出现过 1 次」。如果忘了这行，所有从下标 `0` 开始正好等于 `k` 的子数组都会漏算！",
                    "**先查再加**：先 `ans += cnt[pre - k]`，再 `cnt[pre] += 1`——防止 `k == 0` 时把自己算进去。",
                ],
            },
            {
                "title": "LC 189 轮转数组（三次翻转）& LC 238 除自身以外数组的乘积（左右缀滚雪球）",
                "body": "这两道是考察数组原地空间 O(1) 思维的经典题：",
                "bullets": [
                    "**LC 189 轮转数组**：先 `k %= n`（防 `k > n` 越界！），然后**① 整段翻转 → ② 翻转前 k 个 → ③ 翻转后 n-k 个**，O(n) 时间 O(1) 空间搞定！",
                    "**LC 238 除自身以外的乘积（禁止用除法！）**：第 `i` 个位置的答案 = **它左边所有数的乘积 × 它右边所有数的乘积**。第一趟从左往右把「左积」直接填进结果数组 `ans[i]`；第二趟从右往左用一个滚动变量 `right_prod` 边乘边更新 `ans[i] *= right_prod`，无需开额外的左/右数组（返回数组不计入额外空间即 O(1)）。",
                ],
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 560「和为 K 的子数组」为什么必须初始化 `prefix_cnt = {0: 1}`？而且为什么不能直接用滑动窗口？",
                "keyPoints": ["数组含负数/0 破坏窗口单调性", "初始化 {0:1} 覆盖从下标0开始的合法前缀", "先查询 pre-k 再更新 cnt[pre]"],
                "a": "数组可能包含负数和 0，导致窗口扩大时子数组和可能反而变小，失去了滑动窗口依赖的单调性。用前缀和 + 哈希表时，初始化 `{0: 1}` 代表空前缀和为 0 出现 1 次，这样当 `pre[i] == k` 时查 `pre[i] - k = 0` 才能正确统计到从下标 0 开始的整段子数组。",
            },
            {
                "tier": "二面深挖",
                "q": "LC 238「除自身以外数组的乘积」为什么题目禁止用「总乘积除以 `nums[i]`」？如果用左右前缀积怎么做到 O(1) 额外空间？",
                "keyPoints": ["数组含 0 会触发除零异常", "含 2 个及以上 0 结果全 0", "第一趟把左积存进 ans，第二趟用标量 right 累乘"],
                "a": "如果数组里存在 `0`，直接用总乘积除以 `nums[i]` 会除以零报错，还需要分「0 个零 / 1 个零 / 多个零」写一堆分支。用左右前缀积完全避开除法：先从左到右在输出数组 `ans` 里算出每个位置左侧所有数的乘积，再从右到左用一个变量 `suffix = 1` 滚动累乘到 `ans[i]` 上，O(n) 时间、O(1) 额外空间。",
            },
            {
                "tier": "三面工程",
                "q": "在工程里「前缀和」思想有什么实际用途？如果要频繁修改数组元素又要查区间和，前缀和还适用吗？",
                "keyPoints": ["静态区间统计/时间窗口计数/图像积分图", "频繁单点修改会让前缀和 O(n) 重建", "改用树状数组(BIT)或线段树做到 O(log n)"],
                "a": "前缀和非常适合「一次构建、高频区间查询」的只读场景（比如离线日志分桶统计、图像积分图）。但如果既要高频单点修改又要查区间和，普通前缀和每次修改要 O(n) 重算后面所有值，此时应升级为**树状数组（Fenwick Tree）或线段树**，把修改和查询都压到 O(log n)。",
            },
        ],
        "interviewStandard": [
            "含负数的连续子数组求和题不能用滑动窗口，一律转化为「前缀和 + 哈希表查 `pre - k`」，并牢记 `{0: 1}` 初始化和先查后存。",
            "数组原地技巧记住两个模板：轮转数组用 `k %= n` 加三次翻转；除自身外乘积用左右缀两趟滚动累乘彻底避开除零。",
        ],
    },

    # ==================== W02 UNFINISHED / KEY ====================
    "2.3.6": {
        "readingMin": 12,
        "intuition": "**PostgreSQL 16（你的项目主场）** 靠唯一一份统一日志 **`pg_wal`**（`Shared Buffers → WAL Buffer → pg_wal`）配合 **`LSN / Page LSN`**、**`Checkpoint`**、**`FPW`（全页写防半页撕裂）** 与堆表 `xmin/xmax` + `CLOG (pg_xact)` + **`Autovacuum`**，一套日志同时搞定崩溃恢复与物理/逻辑复制；而大厂高频考的 **MySQL InnoDB** 因引擎层（Redo/Undo）与 Server 层（Binlog）割裂，必须用 **两阶段提交（2PC）** 保主从一致、用 **Doublewrite Buffer** 防半页写！",
        "kidAnalogy": "把数据库想象成一家怕停电的连锁超市收银台：\n• **PostgreSQL（一账统管）**：只维护一本防停电的**总流水草稿本（`pg_wal`）**，先在手边写字台（`Shared Buffers`）改账，同时把流水先写进暂存便签（`WAL Buffer`）再顺序刻盘。每逢结账存档（`Checkpoint`）后第一次动某页账本，干脆把**整页复印进草稿本（FPW 全页写）**，哪怕写到一半断电撕坏半页，照复印件一整页贴回去一字不差！而且总店恢复和分店抄账看的是同一本草稿本，天然对得上；\n• **MySQL InnoDB（三本账本 + 两步盖章）**：**Undo Log** 是后悔药本（回滚 + MVCC），**Redo Log** 是总店防停电速记本，**Binlog** 是寄给分店的流水本。为防总店和分店半路停电对不上账，必须用**两阶段提交（2PC）**：先写 Redo 标 `Prepare` → 写完 Binlog → 再给 Redo 盖 `Commit` 章！",
        "tinyExample": "• **PG 写入链路**：修改 `Shared Buffers` 脏页 → 顺序写 `WAL Buffer` → 提交时 `fsync` 落盘 `pg_wal`（生成递增 **`LSN`**）→ 后台 `bgwriter` / `checkpointer` 异步刷脏页并推进 **`Checkpoint`**；\n• **防半页撕裂（Torn Page）**：OS 扇区 4KB vs 数据页 8KB/16KB → PG 靠 **FPW（Checkpoint 后首次改页写整页映像进 WAL）**，InnoDB 靠 **Doublewrite Buffer**；\n• **MySQL 2PC 断电裁决**：`Redo=Prepare` + `Binlog` 无完整 `XID` → 回滚；`Redo=Prepare` + `Binlog` 有完整 `XID` → **自动补提交（Commit）**！",
        "deepSections": [
            {
                "title": "① PostgreSQL 统一 WAL 核心链路：`Shared Buffers → WAL Buffer → pg_wal` 与 `Checkpoint / LSN`",
                "body": "在 IssueLens 使用的 **PostgreSQL 16** 中，修改表数据绝不是立刻随机改磁盘上的 8KB 堆表文件（随机写比顺序写慢几十倍），而是严格遵循 **WAL（Write-Ahead Logging，预写日志）** 铁律：**脏页刷盘前，对应 WAL 必须先落盘！** 完整生命周期如下：",
                "bullets": [
                    "**写入三段链路**：① 事务先在共享内存 **`Shared Buffers`** 中修改目标 8KB 数据页（标为脏页）；② 同时生成 WAL 记录顺序写入 **`WAL Buffer`**；③ 事务 `COMMIT` 时，将 `WAL Buffer` 顺序 `fsync` 持久化到磁盘 **`pg_wal`** 目录（每个 WAL 段默认 16MB），事务即可返回成功——后台 **`bgwriter`** 和 **`checkpointer`** 进程再异步把脏页刷回数据文件。",
                    "**`LSN` + `Page LSN` 与 `Checkpoint` 幂等恢复**：每条 WAL 记录都有全局单调递增的字节偏移量 **`LSN`（Log Sequence Number）**，每个 8KB 数据页头部也都记录着最后一次改写它的 **`Page LSN`**。定期 **`Checkpoint`** 会把脏页刷盘并记录安全检查点（`Redo Point`）写入 `pg_control`。一旦突然断电，PG 重启只需从最近 `Checkpoint` 的 `LSN` 开始顺序扫描 `pg_wal`：若某条日志的 `WAL LSN > Page LSN` 就重放，若 `≤ Page LSN` 说明早已落盘直接跳过——实现 **100% 幂等崩溃恢复**！",
                    "**PG 无独立 Undo Log：堆表多版本 + `CLOG (pg_xact)` + `Autovacuum`**：与 InnoDB 不同，PostgreSQL 没有独立 Undo Log！`UPDATE` 是把旧行标 `xmax`、追加新行标 `xmin`，并把事务提交/中止状态记在极小的 **`CLOG`（`pg_xact`）** 2-bit 状态位图里。因此 PG 事务回滚是 **O(1) 瞬间完成**（只需在 `pg_xact` 把事务标为 `aborted`），代价是必须依赖后台 **`Autovacuum`** 清理死元组与冻结旧 `xmin`。",
                ],
            },
            {
                "title": "② 面试高分杀手锏：FPW（全页写）防半页撕裂 vs InnoDB Doublewrite Buffer",
                "body": "这是区分「背八股」和「真懂存储引擎」的分水岭！操作系统磁盘写原子粒度通常是 **4KB**，而 PostgreSQL 数据页是 **8KB**（InnoDB 是 **16KB**）。当后台刷脏页只写了前 4KB 突然断电，磁盘上就会留下「前半新、后半旧」的 **半页撕裂（Torn Page）**——此时普通增量物理 WAL 根本无法在残页上正确重放！两大数据库给出了截然不同的优雅解法：",
                "bullets": [
                    "**PostgreSQL · `Full Page Writes (FPW)`**：生产必须保持 **`full_page_writes = on`**。每次 `Checkpoint` 之后，**第一次修改某个 8KB 数据页时，PG 会把整张 8KB 干净页的完整镜像（Full Page Image）写进 `pg_wal`**；同一 Checkpoint 周期内后续再改该页只记轻量增量。重启恢复时先用 FPW 整页镜像直接覆写撕裂页，再重放后续 LSN 增量！副作用是 Checkpoint 刚过时 WAL 写放大略高（可通过 `wal_compression = lz4/zstd` 压缩与拉长 `checkpoint_timeout` / 调大 `max_wal_size` 显著缓解）。",
                    "**MySQL InnoDB · `Doublewrite Buffer`（双写缓冲）**：刷脏页回磁盘表空间前，先把脏页整页顺序写进一块独立的 **Doublewrite Buffer** 区域并 `fsync` 落盘，再写实际数据页。重启若发现原数据页校验和损坏（撕裂），就从 Doublewrite 拷贝完整副本覆盖，再重放 Redo Log。",
                ],
            },
            {
                "title": "③ PostgreSQL 核心 WAL 调优参数：`synchronous_commit` 与 `wal_level`",
                "body": "面试官追问「PG 如何在吞吐与零丢数间权衡、如何支撑逻辑复制 CDC」时，直接报出这两个核心参数：",
                "bullets": [
                    "**`synchronous_commit`（提交刷盘级别）**：`on`（默认，本地 WAL 落盘且同步备库确认后才返成功，核心业务零丢数）；`local`（只等本地 WAL 落盘，不等备库）；`remote_apply`（等备库重放可见，保证读写分离强一致）；`off`（异步提交，后台按 `wal_writer_delay` 批量刷盘，吞吐大涨但宕机最多丢几百毫秒已提交事务——注意**绝不会破坏数据库完整性**，且支持单事务局部 `SET LOCAL synchronous_commit = off` 给非关键审计日志加速！）。",
                    "**`wal_level`（WAL 记录详略度）**：`minimal`（仅够单机崩溃恢复，不支持流复制）；`replica`（默认，支持物理流复制与 PITR 按时间点恢复）；**`logical`**（额外记录行级逻辑变更，支持**逻辑复制与 Debezium CDC 删缓存/同步 ES**）。",
                ],
            },
            {
                "title": "④ 横向必考：MySQL InnoDB 三大日志（Redo / Undo / Binlog）与两阶段提交（2PC）",
                "body": "大厂后端一面即使看你简历写 PostgreSQL，仍有 70%+ 概率顺手考 MySQL 日志体系，彻底分清**引擎层**与**Server 层**就能双杀：",
                "bullets": [
                    "**Redo Log（InnoDB 物理循环写）**：保 **D（持久性）**，对应双 1 参数 `innodb_flush_log_at_trx_commit = 1`；**Undo Log（InnoDB 逻辑逆操作）**：保 **A（原子回滚）+ MVCC 版本链**；**Binlog（Server 层逻辑追加写）**：负责**主从复制与 PITR**，对应 `sync_binlog = 1` 与 `binlog_format = 'ROW'`。",
                    "**为什么必须 2PC（`Prepare → Binlog → Commit`）？**：MySQL 历史架构把 Redo 和 Binlog 拆成两本独立账本，任一先落盘后断电都会导致主从数据永久分裂。2PC 用同一 **`XID`** 串联两步：重启发现 Redo 处于 `PREPARE` 时，**只看 Binlog 完不完整**——Binlog 含完整 `XID` 就**自动补提交（Commit）**，不完整就拿 Undo Log **回滚**！",
                    "**架构降维对比**：PostgreSQL 只有唯一一份统一 **`pg_wal`**，崩溃恢复、物理流复制和逻辑解码（CDC）全部同源读取 WAL，**天然不需要 Redo + Binlog 两阶段提交**！",
                ],
            },
        ],
        "comparison": {
            "headers": ["对比维度", "PostgreSQL 16（IssueLens 主场）", "MySQL InnoDB（大厂横向对比）"],
            "rows": [
                ["崩溃恢复日志", "统一 `pg_wal`（`Shared Buffers → WAL Buffer → pg_wal`）", "引擎层 Redo Log（固定大小循环写 WAL）"],
                ["回滚与 MVCC 机制", "无独立 Undo：堆表 `xmin/xmax` + `CLOG (pg_xact)` + `Autovacuum`", "引擎层独立 Undo Log（逻辑逆操作 + MVCC 版本链 + Purge）"],
                ["主从复制与 PITR", "同源复用 `pg_wal`（物理流复制 / `wal_level=logical` 逻辑解码）", "Server 层独立 Binlog（逻辑追加写，`binlog_format=ROW`）"],
                ["双日志 2PC 需求", "不需要！单日志同源无分裂风险", "必须 2PC（`Redo Prepare → Binlog → Redo Commit`，按 `XID` 裁决）"],
                ["防半页撕裂（Torn Page）", "`Full Page Writes (FPW)`：Checkpoint 后首改整页写 WAL", "`Doublewrite Buffer`：刷脏页前先顺序写双写区备份"],
                ["核心持久化参数", "`synchronous_commit=on`、`full_page_writes=on`、`wal_level`", "双 1：`innodb_flush_log_at_trx_commit=1`、`sync_binlog=1`"],
            ],
        },
        "codeDiff": {
            "title": "PostgreSQL WAL & MySQL 双 1 持久化配置对照",
            "lang": "sql",
            "badTitle": "❌ 翻车配置：关闭防撕裂保护与安全刷盘（断电丢事务甚至毁页）",
            "badCode": "-- PostgreSQL 危险配置：\nALTER SYSTEM SET synchronous_commit = 'off'; -- 全局异步提交，宕机丢近期已返回事务\nALTER SYSTEM SET full_page_writes = 'off';   -- 断电半页撕裂直接毁库！\n\n-- MySQL 危险配置：\nSET GLOBAL innodb_flush_log_at_trx_commit = 0;\nSET GLOBAL sync_binlog = 0;",
            "badWhy": "PG 关 `full_page_writes` 遇到刷盘半路断电会留下无法修复的 8KB 撕裂页；MySQL 关双 1 会在断电时丢失最近 1 秒已提交数据并引发主从分叉。",
            "goodTitle": "✅ 生产稳健配置：PG 16 WAL 零损坏参数 + MySQL 双 1 组提交",
            "goodCode": "-- PostgreSQL 16（IssueLens 主场）：\nSHOW wal_level;             -- replica / logical（逻辑复制与 CDC 必开）\nSHOW full_page_writes;      -- 保持 on 防 8KB 半页撕裂（可配 wal_compression='lz4'）\nSHOW synchronous_commit;    -- 默认 on 保核心零丢数；非关键日志可局部 SET LOCAL off\nSELECT pg_current_wal_lsn();\n\n-- MySQL InnoDB（横向对比标准双 1）：\nSET GLOBAL innodb_flush_log_at_trx_commit = 1;\nSET GLOBAL sync_binlog = 1;\nSET GLOBAL binlog_format = 'ROW';",
            "goodWhy": "PG 借助 Group Commit 合并并发 WAL fsync 并以 FPW 兜底页完整；MySQL 双 1 + Group Commit 在零丢数与主从强一致下保持高吞吐。",
        },
        "codeLang": "sql",
        "codeExample": "-- 1. PostgreSQL 16 现场查看 WAL / LSN / Checkpoint 与持久化状态\nSELECT pg_current_wal_lsn() AS current_lsn;\nSHOW wal_level;           -- replica 或 logical\nSHOW synchronous_commit;  -- on (核心强一致)\nSHOW full_page_writes;    -- on (防 8KB 半页撕裂)\n\n-- 局部事务提速（如非关键日志表），不牺牲全局持久化：\nBEGIN;\nSET LOCAL synchronous_commit = off;\nINSERT INTO agent_traces (...) VALUES (...);\nCOMMIT;\n\n-- 2. MySQL InnoDB 横向对照（双 1 配置）\nSET GLOBAL innodb_flush_log_at_trx_commit = 1;\nSET GLOBAL sync_binlog = 1;\nSET GLOBAL binlog_format = 'ROW';",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "你项目用的 PostgreSQL 是怎么靠 WAL 保证掉电不丢数据的？顺便对比一下 MySQL InnoDB 的 Redo / Undo / Binlog 分工。",
                "keyPoints": ["Shared Buffers -> WAL Buffer -> pg_wal 顺序落盘", "LSN 与 Page LSN + Checkpoint 幂等重放", "PG 无独立 Undo 靠堆表 xmin/xmax + CLOG + Autovacuum", "MySQL Redo(D)/Undo(A+MVCC)/Binlog(复制+PITR) 分层"],
                "a": "PostgreSQL 修改数据时先改内存 `Shared Buffers` 脏页，再把变更顺序写进 `WAL Buffer` 并在提交时 `fsync` 进统一 `pg_wal`；每条 WAL 带递增 `LSN`、每个数据页头记 `Page LSN`，重启只需从最近 `Checkpoint` 向后扫，对 `WAL LSN > Page LSN` 的记录重放即可幂等恢复。PG 没有独立 Undo Log，而是靠堆表 `xmin/xmax` + `CLOG (pg_xact)` 实现 O(1) 回滚并由 `Autovacuum` 回收死元组。对比 MySQL，因为引擎与 Server 分层，分成 InnoDB 的 Redo（物理恢复 D）、Undo（逻辑回滚 A + MVCC）和 Server 层的 Binlog（主从复制与 PITR）。",
            },
            {
                "tier": "二面深挖",
                "q": "什么是「半页写（Torn Page）」？PostgreSQL 的 **FPW（Full Page Writes）** 和 InnoDB 的 **Doublewrite Buffer** 分别是怎么解决的？为什么 MySQL 还需要两阶段提交（2PC）？",
                "keyPoints": ["4KB 磁盘写与 8KB/16KB 数据页不对齐导致半页撕裂", "PG FPW 在 Checkpoint 后首改写整页映像进 WAL", "InnoDB Doublewrite Buffer 先顺序双写备份", "MySQL 2PC (Redo Prepare -> Binlog -> Redo Commit) 按 XID 裁决防主从分裂"],
                "a": "OS 磁盘写原子单位是 4KB，而 PG 页 8KB（InnoDB 16KB），刷脏页中途断电会出现半页新半页旧的撕裂页，增量物理日志无法直接重放。**PG 用 FPW**：每次 `Checkpoint` 后首次修改某页时把完整 8KB 干净页映像写入 `pg_wal`，崩溃重启先整页覆盖再重放增量；**InnoDB 用 Doublewrite Buffer**：脏页落原位前先顺序写双写区并 fsync，损坏时从双写区恢复。至于 **2PC**，是因为 MySQL 拆成了 Redo 和 Binlog 两份日志，通过 `Redo Prepare → 写 Binlog → Redo Commit` 并用同一 `XID` 关联——若 Binlog 已完整落盘但 Redo 停在 Prepare 断电，重启会**自动补提交**保证主从严格一致。",
            },
            {
                "tier": "三面工程",
                "q": "PostgreSQL 既然统一了 WAL 免除了 2PC，那线上怎么调优 `synchronous_commit`、`wal_level` 和 `Checkpoint` 来平衡写入吞吐、WAL 写放大与崩溃恢复时长？",
                "keyPoints": ["PG 统一 pg_wal 同源支撑恢复/物理流复制/逻辑解码免 2PC", "synchronous_commit (on/local/off/remote_apply) 可按事务局部调整", "wal_level (minimal/replica/logical) 按复制与 CDC 选型", "调大 max_wal_size / 拉长 checkpoint_timeout / 开 wal_compression 缓解 FPW 写放大"],
                "a": "PostgreSQL 崩溃恢复、物理流复制和逻辑解码全部同源读取 `pg_wal`，没有双日志 2PC 开销。工程调优抓三点：① **`wal_level`** 单机同步用 `replica`，需要逻辑复制或 Debezium CDC 删缓存时开 `logical`；② **`synchronous_commit`** 全局保持 `on` 保核心表零丢数，对可容忍百毫秒丢失的高频轨迹/审计表可在事务内局部 `SET LOCAL synchronous_commit = off` 降延迟；③ **`Checkpoint` 与 FPW 权衡**：`checkpoint_timeout` 太短会导致频繁触发整页 FPW 造成 WAL 写放大，太长则崩溃重放耗时变长，生产常适当调大 `max_wal_size`、开启 `wal_compression = lz4` 压低 FPW 体积。",
            },
        ],
        "interviewStandard": [
            "我项目使用的 PostgreSQL 16 基于统一 `pg_wal`（`Shared Buffers → WAL Buffer → pg_wal`）配合 `LSN/Page LSN` 与 `Checkpoint` 实现幂等恢复，靠 **FPW（全页写）** 防 8KB 半页撕裂，无独立 Undo（靠堆表 `xmin/xmax` + `CLOG` + `Autovacuum`），且恢复与物理/逻辑复制同源，天然免除双日志 2PC。",
            "横向对比 MySQL InnoDB：因引擎层（Redo/Undo + Doublewrite Buffer）与 Server 层（Binlog）分离，必须通过 2PC（`Prepare → Binlog → Commit` 按 `XID` 裁决）及双 1 配置保障零丢数与主从强一致。",
        ],
    },

    "2.4.1": {
        "readingMin": 7,
        "intuition": "滑动窗口就像「一边往右吃糖、一边把超标的糖从左边吐出去」的伸缩相框：左右两个指针都只往右走绝不回头，所以总步数最多 2n，轻松把 O(n²) 降成 O(n)。",
        "deepSections": [
            {
                "title": "① 万能 4 步模板：背熟这个框架，所有滑窗题 3 分钟写完",
                "body": "不管变长窗口（LC 3）还是定长窗口（LC 438），本质都是同一个四步循环：**① `right` 进窗口更新状态 → ② 判断什么时候窗口非法（或达到固定长度）→ ③ `left` 出窗口收缩并同步撤销状态 → ④ 在合法时机更新答案**。",
            },
            {
                "title": "② LC 3 无重复字符的最长子串：90% 人会漏掉的 `max` 陷阱！",
                "body": "优化写法是用哈希表 `last_pos[ch] = idx` 记录每个字符上次出现的下标，遇到重复字符直接把 `left` 跳到 `last_pos[ch] + 1`。**致命坑来了**：以 `\"abba\"` 为例——当 `right=2` 遇到第二个 `b` 时，`left` 已经跳到 `2`；当 `right=3` 遇到第二个 `a` 时，`last_pos['a']` 还是 `0`！如果你傻傻写 `left = last_pos['a'] + 1 = 1`，**左指针就倒退回去了，把重复的 `bb` 又包回窗口里！** 所以必须写 **`left = max(left, last_pos[ch] + 1)`**，铁律：**左指针绝不能倒车！**",
            },
            {
                "title": "③ LC 438 找到字符串中所有字母异位词：定长滑窗 + 26 数组比较",
                "body": "目标串 `p` 长度固定为 `m`，所以窗口长度永远锁死为 `m`！准备两个长度为 26 的数组 `need` 和 `win`，每次 `right` 吃进一个字符、当 `right >= m` 时把 `s[right - m]` 吐出去；只要 `win == need`（比较 26 个整数仅 O(1)！），当前起点 `right - m + 1` 就是一个答案！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 3「无重复字符的最长子串」用 `last_pos` 字典直接跳左指针时，为什么要写 `left = max(left, last_pos[ch] + 1)`？举一个会出错的反例。",
                "keyPoints": ["反例 abba", "旧重复字符可能在当前 left 左侧", "不取 max 会导致 left 回退", "左指针必须单调不减"],
                "a": "反例是 `\"abba\"`：扫到第二个 `b` 时 `left` 已经推进到下标 2；接着扫到末尾的 `a`，字典里 `last_pos['a'] = 0`，如果不取 `max`，`left` 会倒退回 1，把已经排除的重复 `\"bb\"` 重新放进窗口导致算错。取 `max` 确保 `left` 只进不退。",
            },
            {
                "tier": "二面深挖",
                "q": "什么特征的题能用滑动窗口，什么题绝对不能用滑动窗口？",
                "keyPoints": ["必须是连续子数组/子串", "必须满足单调性（扩窗状态单调变坏、缩窗单调变好）", "含负数的子数组求和破坏单调性不能用"],
                "a": "滑动窗口必须同时满足两个前提：① 目标是**连续**子串或子数组；② 窗口合法性具备**单调性**（右边扩窗只会让冲突增多/和增大，左边缩窗只会让冲突减少/和减小）。如果数组存在负数（如 LC 560），单调性被打破，就必须改用前缀和 + 哈希表。",
            },
            {
                "tier": "三面工程",
                "q": "如果在做 LC 76「最小覆盖子串」这种变长覆盖题，怎么避免每次移动窗口都去 O(26) 或 O(K) 对比整个哈希表？",
                "keyPoints": ["维护 valid 计数器", "某字符频次刚好达到 need[c] 时 valid += 1", "出窗刚好跌破时 valid -= 1", "O(1) 判定是否全覆盖"],
                "a": "用一个整型计数器 `valid` 记录「已经满足目标数量要求的字符种类数」：入窗时仅当 `win[c] == need[c]` 让 `valid += 1`；出窗前仅当 `win[c] == need[c]` 让 `valid -= 1`。只要 `valid == len(need)` 就是 O(1) 判定窗口已覆盖全部字符。",
            },
        ],
        "interviewStandard": [
            "滑动窗口靠左右指针单调右移做到 O(n)；写 LC 3 跳跃法必写 `left = max(left, last_pos[ch] + 1)` 防止 `\"abba\"` 场景下左指针倒车。",
            "使用滑动窗口的前提是连续区间且具备单调性；进阶覆盖类滑窗用 `valid` 达标计数器把状态判断压到 O(1)。",
        ],
    },

    "2.4.2": {
        "readingMin": 8,
        "intuition": "链表题 90% 的 bug 都出在两件事：**① 动了头节点忘处理边界**（请一个 `dummy = ListNode(0, head)` 假排头瞬间统一！）和 **② 改 `.next` 前忘了先拿临时变量存下原来的下家**（链子断了就再也找不回后面了！）。",
        "deepSections": [
            {
                "title": "① 虚拟头节点 `dummy`：消灭一切头节点特判",
                "body": "只要题目可能**删除头节点、合并两条链表、或者往链表最前面插节点**，第一行无脑写 `dummy = ListNode(0, head)`，最后 `return dummy.next`。这样哪怕原来的头节点被删了、换了，代码里永远只有一个统一的前驱指针，一行 `if head is None` 特判都不用多写！",
            },
            {
                "title": "② 反转链表（LC 206）与快慢找中点（LC 234 回文链表）",
                "body": "反转链表记住 4 句口诀：**`nxt = cur.next`（先保命存下家）→ `cur.next = prev`（掉头牵前任）→ `prev = cur`（前任前移）→ `cur = nxt`（当前前移）**。把反转和「快指针走 2 步、慢指针走 1 步找中点」拼在一起，就能 O(1) 空间秒杀 LC 234 回文链表！",
            },
            {
                "title": "③ 相交链表（LC 160）& 环形链表 II 找入环点（LC 142 Floyd 判圈）",
                "body": "这两道是面试官最爱考数学直觉的链表双子星：",
                "bullets": [
                    "**LC 160 相交链表（浪漫双指针）**：指针 `A` 走完链表 A 就去走链表 B，指针 `B` 走完链表 B 就去走链表 A。两边走的总路程都是 `a + c + b`，如果有交点一定会在第一个交点相遇；如果没交点，也会同时走到 `None` 退出循环（绝不会死循环！）。",
                    "**LC 142 环形链表 II（找入环口）**：快慢指针先在环内相遇；接着把其中一个指针**放回 `head`**，两个指针都改为**每次走 1 步**，它们再次相遇的点**必定是入环口**！原因：设头到环口距离 `a`，环口到相遇点 `b`，相遇点回环口 `c`，快指针路程是慢指针 2 倍：`a + b + k(b+c) = 2(a + b)` → 化简得 `a = c + (k-1)(b+c)`，刚好一步步撞在环口！",
                ],
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "反转链表迭代写法里，为什么必须先写 `nxt = cur.next`？如果改成递归反转，空间复杂度是多少？",
                "keyPoints": ["改写 cur.next 会丢失原后继节点引用", "迭代 O(1) 空间", "递归依赖调用栈 O(n) 空间且长链表会爆栈"],
                "a": "因为下一步要把 `cur.next` 改成指向 `prev`，如果不先用 `nxt` 记住原来的后继，后半截链表就会直接断链丢失。迭代写法只用三个指针是 O(1) 空间；递归写法虽然简短，但需要 O(n) 的函数调用栈空间，在 Python 里链表超过 1000 节点还会触发 `RecursionError`。",
            },
            {
                "tier": "二面深挖",
                "q": "LC 142 环形链表 II 中，快慢指针相遇后，为什么把一个指针放回 `head`、两者同速走就一定会在入环口相遇？",
                "keyPoints": ["快指针速度是慢指针 2 倍", "2(a+b) = a+b+k(b+c)", "化简得 a = c + (k-1)*环长"],
                "a": "设起点到环口距离为 `a`，环口到首次相遇点距离为 `b`，相遇点沿环回到环口距离为 `c`。相遇时快指针比慢指针多走了 `k` 圈：`a + b + k(b+c) = 2(a + b)`，化简得到 `a = c + (k-1)(b+c)`。所以一个从头走 `a` 步、一个从相遇点继续绕圈走，必然恰好在环口碰面。",
            },
            {
                "tier": "三面工程",
                "q": "LC 160「相交链表」如果两条链表**不相交**，浪漫双指针 `pA = pA.next if pA else headB` 会不会陷入死循环？",
                "keyPoints": ["不会死循环", "两指针走完 lenA + lenB 后同时变成 None", "None == None 跳出 while"],
                "a": "绝对不会！因为指针走到末尾 `None` 才切换，而不是在最后一个非空节点切换。假设两链长度分别为 `m` 和 `n` 且不相交，走了 `m + n` 步后，`pA` 和 `pB` 会同时到达 `None`，满足 `pA == pB` 退出循环并返回 `None`。",
            },
        ],
        "interviewStandard": [
            "链表操作坚持三板斧：可能改动头节点就挂 `dummy`、改指针前先存 `nxt`、找中点/判环/相交统一用快慢与双指针。",
            "LC 142 靠路程公式 `a = c + (k-1)L` 证明复位同速必遇环口；LC 160 靠走完 `None` 再换道保证不相交时同步退出不死循环。",
        ],
    },

    "2.4.3": {
        "readingMin": 9,
        "intuition": "LRU 缓存就是一张「最多放 K 本书的书桌」：为了**查找书在哪 O(1)**，放一张「书名 → 书节点」的哈希表；为了**把刚翻过的书抽出来放到最左边 + 把最右边最旧的书丢出去都是 O(1)**，把书连成一条「头尾有假哨兵的双向链表」！",
        "deepSections": [
            {
                "title": "① 为什么必须「双向链表 + 哈希表」，少一个不行吗？",
                "body": "面试官几乎必问这句「为什么不用单链表 / 数组？」：",
                "bullets": [
                    "**只用哈希表不行**：哈希表没有「最近使用先后顺序」，满了不知道谁最久没用过。",
                    "**单链表 + 哈希表不行**：删除某个中间节点 `node` 时，你必须修改**前驱节点 `node.prev.next`**！单链表拿到 `node` 找不到前驱，只能从头 O(n) 遍历，退化失败；**双向链表自带 `prev` 和 `next`，O(1) 就能把自己摘下来！**",
                    "**加两个假哨兵 `head` 和 `tail`**：初始化 `head.next = tail; tail.prev = head`，以后任何插入头部、删除节点、淘汰尾部都**零 `None` 空指针判断**，白板写一遍直接过！",
                ],
            },
            {
                "title": "② 最容易翻车的致命细节：节点里为什么必须同时存 `key` 和 `val`？",
                "body": "90% 现场手撕翻车的人只给 `Node` 存了 `val`！等你容量满了、准备把链表最末尾那个最老的节点 `oldest = self.tail.prev` 踢出去时，你傻眼了：**你还得同步执行 `del self.cache[oldest.key]` 把它从哈希表里删掉！** 如果节点里没存 `key`，你根本不知道要删哈希表里的哪个键！",
            },
            {
                "title": "③ 写好 2 个极简原子操作，整个 LRU 只剩 20 行",
                "body": "千万别在 `get` 和 `put` 里重复写一堆指针赋值，直接抽成两个 4 行小函数：① `_remove(node)`：`node.prev.next = node.next; node.next.prev = node.prev`；② `_add_front(node)`：插到 `head` 后面。然后：`get(k)` 就是「找到 → `_remove` + `_add_front` → 返回 val」；`put(k, v)` 就是「若已存在则改值并移到头；若不存在则新建插到头，超容量时摘掉 `tail.prev` 并 **`del cache[oldest.key]`**」！",
            },
            {
                "title": "④ 面试加分延伸：Python `OrderedDict` 与 Redis 近似 LRU",
                "body": "面试时先说「我可以不用 `OrderedDict`，直接手写双向链表 + 哈希表」最加分；同时补充两点工业认知：① `collections.OrderedDict` 底层就是 C 实现的双向链表 + 哈希表；② **Redis 为什么不用严格 LRU？** 因为千万级 Key 维护全局双向链表太耗内存且锁竞争大，Redis 改用**随机抽样 5 个 Key 淘汰最旧的近似 LRU**，省大量内存且效果几乎一样！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "实现 O(1) 的 LRU 缓存为什么要用「双向链表 + 哈希表」？换成单链表行不行？",
                "keyPoints": ["哈希表提供 O(1) 定位节点", "双向链表支持拿到节点后 O(1) 删除与移头", "单链表无法 O(1) 找到前驱节点"],
                "a": "不行！哈希表负责 O(1) 通过 key 直接定位到链表节点，但当 `get` 命中需要把该节点从链表中间摘下来放到队头时，必须修改它前驱节点的 `next` 指针。单链表没有 `prev` 指针，找前驱要退化成 O(n)；只有双向链表才能 O(1) 完成摘除与插头。",
            },
            {
                "tier": "二面深挖",
                "q": "双向链表的节点里除了存 `val`、`prev`、`next`，为什么还必须多存一个 `key`？",
                "keyPoints": ["淘汰尾节点 tail.prev 时必须同步删除哈希表记录", "不存 key 无法反查哈希表键", "否则引发内存泄漏和脏命中"],
                "a": "当缓存超过容量需要淘汰链表末尾最久未使用的节点 `oldest = tail.prev` 时，除了把它从链表摘除，还必须执行 `del self.cache[oldest.key]` 同步清理哈希表。如果节点里没存 `key`，就无法在 O(1) 内从哈希表删除对应条目，会导致哈希表无限膨胀并读到已淘汰数据。",
            },
            {
                "tier": "三面工程",
                "q": "如果要把这个 LRU 改造成高并发多线程安全，且支持每个 Key 独立的 TTL 过期时间，你会怎么设计？",
                "keyPoints": ["加锁(RLock)或按 key 哈希分片降锁粒度(Segmented LRU)", "节点增加 expire_at 字段", "惰性删除(get 时判过期) + 定期/小顶堆清理防内存泄漏"],
                "a": "并发安全方面，单把全局锁在高并发读（因为 `get` 也要改链表！）下会成热点瓶颈，工程上按 `hash(key) % shards` 分片拆成多把分段锁（如 16/32 分片）。TTL 方面，节点增设 `expire_at`：访问时先判过期做惰性删除，再配后台定期随机抽样淘汰，避免冷门过期 Key 永远占坑。",
            },
        ],
        "interviewStandard": [
            "LRU 用哈希表做 O(1) 定位、带虚拟头尾哨兵的双向链表做 O(1) 摘除与提头；节点必须同时存 `key` 和 `val`，以便淘汰尾节点时同步从哈希表删除。",
            "高并发场景下可按 Key 哈希分片拆小锁粒度（Segmented LRU），并对比 Redis 随机抽样近似 LRU 节省指针内存的工程权衡。",
        ],
    },

    # ==================== W03 UNFINISHED / SHARED ====================
    "3.2.2": {
        "readingMin": 9,
        "intuition": "`pgvector` 让你不用单独买一套专业向量数据库，直接在已经装好的 PostgreSQL 表里加一列 `vector(1024)`，就能把「普通 SQL 过滤（`WHERE repo_id=1`）」和「语义相似度排序（`<=>`）」在一条 SQL 里一次查完！",
        "deepSections": [
            {
                "title": "① `<=>`、`<->`、`<#>` 三个奇怪符号到底谁是谁？（别再搞混！）",
                "body": "在 `pgvector` 里，排序永远是 `ORDER BY embedding <操作符> :q LIMIT 10`（越小越近！），三个符号对应三种距离：",
                "bullets": [
                    "**`<=>` 余弦距离（`1 - 余弦相似度`）**：文本 Embedding **最常用**！只看两个向量夹角方向，不怕长短向量干扰，范围 `[0, 2]`，越小越像（`0` 代表完全同向）。",
                    "**`<->` 欧氏距离（L2）**：两点直线距离，适合已经做过 L2 归一化的向量或图像特征。",
                    "**`<#>` 负内积（`-点积`）**：因为 PostgreSQL 索引只支持升序找最小，所以给点积加了个负号；**如果 Embedding 模型已经把向量归一化为单位长度，`<#>` 算得最快且排序结果和 `<=>` 完全等价！**",
                ],
            },
            {
                "title": "② 最隐蔽的生产事故：同维度换 Embedding 模型「不报错却直接变乱码」！",
                "body": "假设你一开始用 `bge-m3`（1024 维）算了 5,856 条向量存在 `vector(1024)` 列里；下周你觉得 `text-embedding-v3`（也是 1024 维！）效果更好，直接把查询端换成了新模型！**PostgreSQL 根本不会报错**（因为维度都是 1024），但不同模型的向量坐标系完全风马牛不相及，算出来的余弦距离全是无意义噪声！",
                "bullets": [
                    "**防呆铁律**：表里必须同时存 `embedding_model` 版本列；更换模型走 **4 步无痛切流**：① 新建 `embedding_v2` 列 → ② 离线脚本全量重算回填 → ③ 流量切到 `v2` 并跑离线 Recall@5 验收 → ④ 确认无误后删除旧列。",
                ],
            },
            {
                "title": "③ 写 SQL 时的参数类型坑（`asyncpg` 实测踩坑！）",
                "body": "在 SQLAlchemy + `asyncpg` 里传向量和排除自身 ID 时，如果参数可能为 `None`（比如新提交的 Issue 还没入库没有 `exclude_num`），`asyncpg` 无法推断类型会报 `AmbiguousParameterError`，必须显式写 `CAST(:exclude_num AS INTEGER)`；向量参数则注册 `pgvector.asyncpg` 编解码器或显式 `CAST(:qvec AS vector)`。",
            },
            {
                "title": "④ 5.8k 规模 Exact Scan vs HNSW 与 Post-filtering（`iterative_scan`）陷阱",
                "body": "5,856 条 × 1024 维 × 4 字节（float32）≈ **22.9 MiB**，整张向量表轻松常驻 PG 内存缓存，精确全扫（Exact Scan）只要几毫秒且是 **100% 精确召回**！等数据涨到十万级以上再建 `HNSW` 近似索引（ANN），但切记一个经典生产坑：**HNSW + 高选择性 `WHERE` 后过滤（Post-filtering）**——例如 `WHERE repo_id = 1 ORDER BY embedding <=> :q LIMIT 10`，传统 HNSW 会先在全图按距离搜出 `ef_search` 个候选再做 `WHERE` 过滤，如果满足条件的行只占 0.5%，候选可能全被筛光导致返回不足 10 条！解法是升级 **`pgvector 0.8+`** 开启 **`SET LOCAL hnsw.iterative_scan = relaxed_order`** 让图搜索自动继续向外迭代直到凑满 K 条，或按高区分度租户（如 `repo_id`）建表分区/部分索引。",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "`pgvector` 里的 `<=>`、`<->`、`<#>` 分别代表什么距离？为什么余弦距离在文本检索里最常用？",
                "keyPoints": ["<=> 余弦距离(1-cos)", "<-> L2 欧氏距离", "<#> 负内积", "余弦只看语义方向不受向量模长干扰"],
                "a": "`<=>` 是余弦距离（`1 - cosine_similarity`），`<->` 是欧氏距离，`<#>` 是负内积（取负号是为了适配升序 Top-K）。文本语义检索最常用余弦距离，因为它只衡量方向夹角，不受未归一化向量模长差异的影响；若向量已严格单位归一化，三者排序等价且负内积计算开销最低。",
            },
            {
                "tier": "二面深挖",
                "q": "如果把项目里的 Embedding 模型从 1024 维的 A 模型换成同样是 1024 维的 B 模型，直接改查询代码会报错吗？生产怎么平滑升级？",
                "keyPoints": ["同维度不会报 SQL 错但语义空间不对齐变噪声", "记录 model_version 字段", "双列回填 -> 灰切验证 -> 下线旧列"],
                "a": "数据库不会报错，但会酿成更隐蔽的静默召回崩盘——因为两个模型的向量空间坐标系完全不同，跨模型算距离毫无意义。生产必须采用「新增版本列 + 离线重算回填 + 跑离线评测集验证 Recall@5 + 切流后删旧列」的四步无痛迁移。",
            },
            {
                "tier": "三面工程",
                "q": "在 `pgvector` 里用 `WHERE repo_id = 1 ORDER BY embedding <=> :q LIMIT 10` 时，如果建了 HNSW 索引但过滤条件非常严格（比如只剩 0.5% 的行），会出现什么经典问题？",
                "keyPoints": ["Post-filtering 导致返回条数不足 10 条", "HNSW 仅搜出 ef_search 个候选再过滤被筛光", "pgvector 0.8+ 开启 iterative_scan 或按租户分区"],
                "a": "会出现「过滤后结果不足甚至为空」的经典 ANN Post-filtering 坑：HNSW 索引按全局相似度只先捞 `ef_search` 个候选再做 `WHERE` 过滤，如果满足 `WHERE` 的行占比极低，候选全被筛掉导致不满 10 条。解法是升级 `pgvector 0.8+` 开启 `hnsw.iterative_scan = relaxed_order`，或按高区分度字段（如 `repo_id`）做表分区/部分索引。",
            },
        ],
        "interviewStandard": [
            "我在 PostgreSQL 中通过 `pgvector` 用 `<=>` 余弦距离在同一条 SQL 内融合结构化过滤与语义检索，5.8k 条仅占 22.9 MiB 内存，前期直接用 Exact Scan 保 100% 精确召回。",
            "生产维护中严格绑定 `embedding_model` 版本，换模型必须双列回填再切流；未来数据量级上 HNSW 时，使用 `pgvector 0.8+` `hnsw.iterative_scan = relaxed_order` 或按 `repo_id` 分区化解高选择性过滤掉条数问题。",
        ],
    },

    "3.4.1": {
        "readingMin": 11,
        "intuition": "以前数据库为了防止你读数据时被别人改乱，干脆「你在看书时锁门，别人都不能写」。**MVCC（多版本并发控制）**的绝招是**复印机思维**：别人改数据时不覆盖你正在看的那一页，而是另起一页写新版本并打上编号，你手里的书页永远稳如泰山——**读不阻塞写，写也不阻塞读！**",
        "deepSections": [
            {
                "title": "① MVCC 到底靠什么判断「哪一版数据我能看见」？",
                "body": "不管是 PostgreSQL 还是 MySQL，核心思想一模一样，都是两件套：**① 给每一行数据贴上「出生证号（创建它的事务 ID）」和「死亡证号（删改它的事务 ID）」**；**② 你的事务开始查数据时，拍一张「当时谁还在干活的现场照片（快照 Snapshot / ReadView）」**。",
                "bullets": [
                    "**能看见**：数据行的创建事务在拍照前**已经提交了**（或是我自己刚改的），且还没有被拍照前已提交的事务删掉。",
                    "**看不见**：创建它的事务还在运行（未提交），或者是我拍完照之后才新启动的事务创建的。",
                ],
            },
            {
                "title": "② 面试必考核心对比：PostgreSQL（主场）vs MySQL InnoDB 的 MVCC 底层实现！",
                "body": "简历写了 PostgreSQL 却只会背 MySQL 的 Undo Log，面试一问就穿帮！把两者的差异彻底看透：",
                "bullets": [
                    "**PostgreSQL（堆表多版本 + `xmin/xmax` + `CLOG` + `Autovacuum`）**：PG 没有独立 Undo Log！每次 `UPDATE` 是**把旧元组标上 `xmax`（死亡证），再在堆表里插一条新元组标上 `xmin`（出生证）**，事务状态记在极小的 **`CLOG (pg_xact)`** 位图里（若只改非索引列且同页有空位，会触发 **`HOT`（Heap-Only Tuples）** 免改索引！）。**优点**：回滚瞬间 O(1) 完成；**缺点**：高频更新会产生大量死元组（Dead Tuples），必须靠后台 **`Autovacuum`** 清理空间、更新 **Visibility Map** 并冻结老旧 `xmin` 防 **32 位 Transaction ID Wraparound（事务 ID 回卷）**！",
                    "**MySQL InnoDB（原地更新 + Undo Log 版本链）**：数据页里只留**最新版本**，旧版本串成一条链表挂在 **Undo Log** 里，靠隐藏列 `trx_id` 和 `roll_pointer` 顺着链条往前翻；**优点**：不需要频繁清表膨胀，读最新行极快；**缺点**：大事务回滚慢、长事务会拖住 Undo Log 无法 purge 导致磁盘暴涨。",
                ],
            },
            {
                "title": "③ RC（读已提交）和 RR（可重复读）在 MVCC 里到底只差哪一行代码？",
                "body": "理解了快照，RC 和 RR 一秒就懂！它们用的算法完全相同，**唯一的区别是「什么时候拍那张快照照片」**：",
                "bullets": [
                    "**RC（Read Committed，PostgreSQL 默认）**：**每执行一条 `SELECT` 语句都重新拍一张新照片**——所以别人刚提交的新数据，你下一条 SELECT 立刻就能看见（会“不可重复读”，但看到的总是最新的）。",
                    "**RR（Repeatable Read，MySQL 默认）**：**只在整个事务的第一条 `SELECT` 时拍一次照片，后面一直复用这张老照片**——所以整个事务期间怎么读结果都不变！",
                ],
            },
            {
                "title": "④ 千万别被「当前读」与「空闲长事务」阴了！",
                "body": "普通的 `SELECT` 是**快照读**（走 MVCC 不加锁）；但 `SELECT ... FOR UPDATE`、`UPDATE`、`DELETE` 是**当前读**（必须读**最新已提交版本**并加行锁！），绝不能拿旧快照去改余额或抢任务。同时，哪怕是一个只跑了 `SELECT` 却忘了 `COMMIT` 的空闲长事务（`idle in transaction`），也会钉死最老的快照水位，让 PG `Autovacuum` 完全无法清理死元组导致表极速膨胀——生产务必配置 **`idle_in_transaction_session_timeout`** 强杀僵尸事务！",
            },
        ],
        "comparison": {
            "headers": ["对比维度", "PostgreSQL 16（IssueLens 主场）", "MySQL InnoDB（横向对比）"],
            "rows": [
                ["旧版本存哪", "直接留在原表堆页（UPDATE = 标旧 `xmax` + 插新 `xmin`，同页非索引列走 `HOT`）", "独立 Undo Log 链表（原地改最新行，靠 `trx_id`/`roll_pointer` 回溯）"],
                ["默认隔离级别", "RC（读已提交，每条 SQL 拍新快照）", "RR（可重复读，首条 SELECT 拍 ReadView）"],
                ["回滚速度", "极快 O(1)（仅在 `CLOG (pg_xact)` 标记事务 aborted）", "慢（需按 Undo Log 逆向还原每一行）"],
                ["空间回收与长事务隐患", "`Autovacuum` 清理死元组 + 刷新 VM + 冻结旧 `xmin` 防 ID 回卷；长事务致表膨胀", "Purge 线程清理 Undo Log；长事务致 Undo 膨胀磁盘"],
            ],
        },
        "codeDiff": {
            "title": "MVCC 长事务表膨胀 + 快照读改写灾难 vs 短事务原子 CAS + 超时兜底",
            "lang": "sql",
            "badTitle": "❌ 翻车写法：事务内长时间挂起（idle in transaction）且先快照读再写",
            "badCode": "-- 1. 开事务查完数据后去调 10 秒外部 LLM API，不提交！\n--    PG 最老快照被钉死，Autovacuum 彻底停摆，triage_jobs 疯狂表膨胀！\nBEGIN;\nSELECT status FROM triage_jobs WHERE id = 42; -- 无锁快照读\n-- (外部 LLM 耗时 10s...) -> 期间另一 Worker 也读到 pending!\nUPDATE triage_jobs SET status = 'running' WHERE id = 42;\nCOMMIT;",
            "badWhy": "① 快照读不加锁导致并发双抢任务；② 长事务钉死全局 `xmin` 水位线，让 `Autovacuum` 无法回收死元组引发严重表膨胀。",
            "goodTitle": "✅ 生产级写法：单条原子状态机 CAS + 配置 idle_in_transaction_session_timeout",
            "goodCode": "-- 1. 全局防呆：超过 15 秒空闲未提交事务自动掐断\nALTER DATABASE issuelens SET idle_in_transaction_session_timeout = '15s';\n\n-- 2. 单条短事务原子 CAS 抢单（读完即释放连接，绝不把 LLM 放进事务！）\nUPDATE triage_jobs SET status = 'running', updated_at = NOW()\nWHERE id = 42 AND status = 'pending'\nRETURNING id;",
            "goodWhy": "写操作走当前读并加行排他锁，并发只有一个 Worker 能命中 `rowcount=1`；同时超时兜底彻底杜绝僵尸长事务卡死 `Autovacuum`。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "MVCC 解决了什么问题？RC 和 RR 两个隔离级别在 MVCC 底层到底差在哪里？",
                "keyPoints": ["实现读不阻塞写、写不阻塞读", "核心是版本链 + ReadView 快照", "RC 每条 SELECT 生成新快照", "RR 整个事务复用首次 SELECT 快照"],
                "a": "MVCC 通过为数据保留多版本并配合快照可见性判断，实现了普通读与写互不阻塞的高并发能力。RC 和 RR 的底层机制完全一致，唯一差异在于**拍快照（ReadView / Snapshot）的时机**：RC 每次执行 `SELECT` 都重拍快照，因此能读到其他事务刚提交的修改；RR 只在事务首次快照读时拍一次并全程复用，从而保证可重复读。",
            },
            {
                "tier": "二面深挖",
                "q": "PostgreSQL 和 MySQL InnoDB 的 MVCC 底层实现有什么本质区别？各自有什么工程隐患？",
                "keyPoints": ["MySQL 原地更新 + Undo Log 版本链", "PG 堆表多版本(xmin/xmax) UPDATE 等价标旧插新", "PG 需 autovacuum 防表膨胀与 32 位 XID 回卷", "MySQL 长事务拖垮 Undo purge"],
                "a": "MySQL InnoDB 原地覆盖最新行，旧版本链存在 Undo Log 里；PostgreSQL 没有独立 Undo Log，每次 `UPDATE` 是把旧元组标记 `xmax` 并在数据页新插一条带 `xmin` 的新元组（只改非索引列可走 `HOT` 优化）。因此 PG 回滚极快（改 `CLOG` 即可），但高频更新会引发死元组表膨胀和 32 位事务 ID 回卷风险，必须调优 `Autovacuum`；而 MySQL 的典型坑是长事务导致 Undo Log 无法清理。",
            },
            {
                "tier": "三面工程",
                "q": "在 PG 或 MySQL 中，为什么一个「只执行了 `SELECT` 却忘了 `COMMIT` 的空闲长事务（`idle in transaction`）」能把整个线上库拖垮？",
                "keyPoints": ["长事务钉死最老的快照水位(xmin/ReadView)", "PG autovacuum 无法清理任何比它新的死元组导致表极速膨胀", "MySQL Undo Log 无法 purge", "配置 idle_in_transaction_session_timeout 强杀"],
                "a": "只要还有一个事务没结束，数据库就必须为它保留它拍快照之后产生的所有历史版本！在 PG 中这会直接卡死 `Autovacuum` 的安全水位线，所有高频更新的表会疯狂膨胀、索引扫描变慢十倍；在 MySQL 中会拖死 Undo purge。工程上必配 `idle_in_transaction_session_timeout` 自动掐断忘记提交的僵尸事务，且绝不把慢 HTTP/LLM 调用包在数据库事务里面！",
            },
        ],
        "interviewStandard": [
            "MVCC 通过多版本与快照视图实现读写无锁并发，RC 与 RR 的唯一区别在于每条语句重拍快照还是整个事务复用首次快照。",
            "PostgreSQL 直接在堆表保留 `xmin/xmax` 多版本并靠 `CLOG` 实现 O(1) 回滚（对比 InnoDB Undo Log），因此 PG 工程调优必须重视 `Autovacuum`、`idle_in_transaction_session_timeout` 并严禁把长耗时外部调用包进数据库事务。",
        ],
    },

    "3.4.2": {
        "readingMin": 10,
        "intuition": "**悲观锁**就像进厕所先把门反锁再上（`SELECT ... FOR UPDATE`，冲突多时最稳）；**乐观锁**就像先不锁门，出门前核对一下门牌号版本号变没变，变了说明有人抢先改过，重来一遍（`WHERE id=1 AND version=3`，读多写少时性能炸裂）！",
        "deepSections": [
            {
                "title": "① 悲观锁 vs 乐观锁：什么时候选谁？",
                "body": "不要空背定义，看**并发冲突概率**做决定：",
                "bullets": [
                    "**悲观锁（`SELECT ... FOR UPDATE`）**：一查就先把这行锁住，别人必须排队等我 `COMMIT`。**适合写冲突极高的场景**（如热门库存扣减、抢单），否则乐观锁会疯狂重试把 CPU 烧冒烟。",
                    "**乐观锁（版本号 `version` / CAS）**：读的时候不加锁，更新时写 `UPDATE jobs SET status='running', version=version+1 WHERE id=:id AND version=:old_ver`，看 `rowcount == 1` 就抢成功，`== 0` 说明被别人抢先改了！**适合读多写少、偶发冲突的场景**，完全不占数据库长锁。",
                    "**进阶妙招 `FOR UPDATE SKIP LOCKED`**：多个 Worker 同时去数据库任务表领任务时，加上 `SKIP LOCKED` 会直接跳过别人已经锁住的行去领下一行，零阻塞排队！",
                ],
            },
            {
                "title": "② 面试必踩坑：行锁粒度对比（PostgreSQL 堆元组锁 vs InnoDB 索引锁退化锁全表）",
                "body": "大厂常考「行锁什么时候会升级成锁全表」，回答时把 **MySQL InnoDB** 和你项目用的 **PostgreSQL** 并排对比直接封神：",
                "bullets": [
                    "**MySQL InnoDB（行锁加在索引记录上）**：如果执行 `SELECT * FROM issues WHERE title = 'abc' FOR UPDATE`，而 `title` 列**没有索引**（或索引失效退化全表扫描），InnoDB 会对扫描过的**全部聚簇索引记录逐一加锁**，表现上等价于**锁整张表**（务必先用 `EXPLAIN` 确认走索引）！",
                    "**PostgreSQL（行锁直接存在堆表元组头的 `xmax` + `MultiXact` 中）**：PG 的行锁既**不占宝贵的共享内存锁表**（因此没有行锁数量上限、绝不会因锁太多自动升级为表锁），而且即使全表扫描 `FOR UPDATE`，PG 也**只锁定最终真正满足 `WHERE` 条件的匹配行**，不会误锁无关行（当然大表缺索引依然会导致全表扫描变慢，仍需建索引）！",
                ],
            },
            {
                "title": "③ 死锁是怎么产生的？4 步现场排查与 3 招根治",
                "body": "**死锁经典画面**：事务 A 锁了 1 号行、等着抢 2 号行；同时事务 B 锁了 2 号行、等着抢 1 号行，俩人互相大眼瞪小眼永远不撒手！数据库（PG/InnoDB）自带死锁检测，会在毫秒级选一个代价小的事务强行回滚并抛出 `DeadlockDetected`。",
                "bullets": [
                    "**根治铁律 1（按固定顺序加锁）**：批量更新多行前，先把 ID **升序排序**（或一条 `WHERE id IN (...) ORDER BY id FOR UPDATE`），大家都按 `1 → 2 → 3` 顺序锁，永远不可能形成环！",
                    "**根治铁律 2（缩小事务范围）**：只把纯 SQL 放进事务，绝不在事务里发 HTTP 或调大模型，把持锁时间压到毫秒级。",
                    "**现场排查命令**：PostgreSQL 查 `pg_locks` 关联 `pg_stat_activity` 看谁阻塞了谁；MySQL 查 `SHOW ENGINE INNODB STATUS` 的 `LATEST DETECTED DEADLOCK` 段。",
                ],
            },
        ],
        "comparison": {
            "headers": ["对比维度", "乐观锁（version CAS）", "悲观锁（FOR UPDATE）"],
            "rows": [
                ["实现方式", "`UPDATE ... SET ver=ver+1 WHERE id=? AND ver=?`", "`SELECT ... FROM ... WHERE id=? FOR UPDATE`（队列加 `SKIP LOCKED`）"],
                ["加锁开销", "无长锁等待，读多写少吞吐极高", "持有行排他锁直到 COMMIT，并发等待高"],
                ["适用场景", "任务状态机抢单、低冲突业务更新", "高竞争核心账务扣款、库存扣减"],
            ],
        },
        "codeDiff": {
            "title": "多行加锁防死锁：乱序逐行锁（Deadlock）vs 主键升序批量锁 + SKIP LOCKED",
            "lang": "sql",
            "badTitle": "❌ 翻车写法：按入参任意顺序分步锁两行（高并发必爆 DeadlockDetected）",
            "badCode": "-- 请求 A 合并 (10 -> 20)，请求 B 同时合并 (20 -> 10)\nBEGIN;\nSELECT id FROM issues WHERE id = :src_id FOR UPDATE; -- A 持 10 等 20\nSELECT id FROM issues WHERE id = :dst_id FOR UPDATE; -- B 持 20 等 10 -> 死锁！\nCOMMIT;",
            "badWhy": "不同请求加锁顺序相反构成循环等待环路，触发数据库死锁检测并强行回滚一方。",
            "goodTitle": "✅ 生产级写法：按主键升序统一加锁顺序 + 队列消费用 SKIP LOCKED",
            "goodCode": "-- 1. 批量锁多行：强制 ORDER BY id ASC 打破环路等待\nBEGIN;\nSELECT id FROM issues WHERE id IN (:a, :b) ORDER BY id ASC FOR UPDATE;\nUPDATE issues SET duplicate_of = :dst_id WHERE id = :src_id;\nCOMMIT;\n\n-- 2. 多 Worker 领任务：零阻塞跳过已锁行\nSELECT id FROM triage_jobs WHERE status = 'pending'\nORDER BY created_at ASC LIMIT 1 FOR UPDATE SKIP LOCKED;",
            "goodWhy": "统一按主键升序加锁从数学上杜绝环形等待；任务队列配 `SKIP LOCKED` 让多 Worker 并行领单零锁争用。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "乐观锁和悲观锁的区别是什么？各自怎么在 SQL 里写，分别适用什么场景？",
                "keyPoints": ["悲观锁 SELECT FOR UPDATE 先锁后改", "乐观锁 WHERE version=old 校验 rowcount", "写冲突高用悲观，读多写少用乐观"],
                "a": "悲观锁假定冲突一定会发生，用 `SELECT ... FOR UPDATE` 提前占锁（队列消费加 `SKIP LOCKED`），适合高频争抢写（如扣库存）；乐观锁假定冲突很少，不提前加锁，更新时带 `WHERE version = :old` 检查受影响行数，若为 0 则重试或报错，适合读多写少场景减少锁开销。",
            },
            {
                "tier": "二面深挖",
                "q": "InnoDB 声称支持行级锁，为什么有时候执行一条 `UPDATE ... WHERE col = 'x'` 会把整张表其他不相关的行也阻塞死？PostgreSQL 也是这样吗？",
                "keyPoints": ["InnoDB 行锁加在索引上，无索引或索引失效退化全表扫会锁全部扫描记录", "PG 行锁存在堆元组头 xmax/MultiXact 且只锁实际匹配行", "仍需用 EXPLAIN 确认走索引避免全表扫变慢"],
                "a": "因为 InnoDB 的行锁本质是加在索引记录上的：如果 `WHERE` 条件列没有建索引（或因函数包裹/隐式转换失效），引擎被迫全表扫描，会对扫描到的所有聚簇索引记录逐一加锁，等价锁全表（务必先 `EXPLAIN` 确认走索引）。而 PostgreSQL 的行锁直接写在堆表元组头的 `xmax`/`MultiXact` 里，没有锁升级且全表扫也只锁满足 `WHERE` 条件的实际匹配行，但缺索引依然会拖慢扫描耗时。",
            },
            {
                "tier": "三面工程",
                "q": "线上频发数据库死锁，你怎么定位根因并从代码层面彻底根治？",
                "keyPoints": ["查 pg_locks + pg_stat_activity / INNODB STATUS 定位环路 SQL", "统一按主键升序加锁打破循环等待", "拆分大事务、消除间隙锁范围扫描", "捕获 Deadlock 异常做有限重试"],
                "a": "先通过 PG `pg_locks + pg_stat_activity` 或 MySQL `SHOW ENGINE INNODB STATUS` 抓出构成环路的两条 SQL 与持有/等待的锁类型。代码侧根治靠三招：① 批量锁多行时统一按主键 `ORDER BY id ASC` 排序，打破循环等待条件；② 绝不把外部网络调用包进事务，压缩持锁时长；③ 配合 `FOR UPDATE SKIP LOCKED`（队列消费）并在业务层对偶发 `Deadlock` 错误做幂等重试。",
            },
        ],
        "interviewStandard": [
            "冲突密集场景用 `SELECT ... FOR UPDATE`（任务领取用 `SKIP LOCKED`），读多写少用 `version` 乐观锁查 `rowcount`；并清楚区分 InnoDB 索引行锁退化锁表与 PostgreSQL 堆元组行锁不锁无关行的底层差异。",
            "根治死锁最有效的一招是对批量操作的资源按固定主键顺序加锁，打破循环等待，并将持锁事务压缩到纯本地毫秒级 SQL。",
        ],
    },

    "3.4.3": {
        "readingMin": 11,
        "intuition": "「幻读」是你数完教室有 5 个人、转头却冒出第 6 个新人；「写偏斜」是两个值班医生同时看到对方在岗，各自请假回家结果无人值班！**PostgreSQL 主场**用真正的**快照隔离（SI）**免间隙锁屏幻读、用 **SSI（`SIRead` 谓词锁）** 防写偏斜；**MySQL InnoDB 横向对比**用 **MVCC + Next-Key Lock（行锁+间隙锁）** 防幻读，但暗藏「快照读+当前读混用」与间隙锁死锁双坑！",
        "kidAnalogy": "两个图书管理员要保证「5 号到 10 号书架至少留 1 本工具书」：\n• **PostgreSQL（快照隔离 SI + 侦探 SSI）**：PG 在 RR 下给每人拍一张死死的进门照片，**根本不拉间隙警戒线（无 Gap Lock）**，所以不会出现看照片又塞书的幻影漏洞；但如果 A 借走 6 号书、B 同时借走 8 号书（互不碰同一本书，却让书架空了！），这就叫**写偏斜（Write Skew）**，只有升级 `SERIALIZABLE` 让 **SSI 侦探**盯住双方读写环路才能当场拦下！\n• **MySQL InnoDB（快照 + Next-Key Lock 警戒线）**：普通看书只看老照片（快照读），加锁借书就拉警戒线封死整段书架缝隙（**行锁 + 间隙锁**）。但有个神坑：如果先看老照片没拉线，别人塞进 8 号书后你又顺手给 8 号书盖了章（`UPDATE` 当前读），再看照片时 8 号书就会凭空冒出来！",
        "tinyExample": "• **PG RR (SI)**：无间隙锁；两事务并发改**同一行** → 后者直接抛 `could not serialize access due to concurrent update`；但改**不同行**破坏跨行总约束（写偏斜）→ 需升 `SERIALIZABLE`（SSI 抛 `SQLSTATE 40001` 重试）！\n• **MySQL InnoDB RR**：表已有 `id=5, 15`，`SELECT ... WHERE id BETWEEN 5 AND 15 FOR UPDATE` 加 Next-Key Lock `(5, 15]` 阻塞 `INSERT id=12`；高并发写常降级 **`RC` + `binlog_format=ROW`** 彻底关掉间隙锁！",
        "deepSections": [
            {
                "title": "① PostgreSQL 主场：真正快照隔离（SI）、写偏斜（Write Skew）与 SSI 原理",
                "body": "简历写 PostgreSQL 16，面试官一问「PG 没有间隙锁怎么防幻读？那为什么还需要 `SERIALIZABLE`？」必须把 **SI → Write Skew → SSI** 三步讲透：",
                "bullets": [
                    "**PG `Repeatable Read`（真正 SI 快照隔离，无间隙锁）**：整个事务冻结在第一条 SQL 的 MVCC 快照，**天然不会出现普通幻读，也完全没有 MySQL 的 Gap Lock 间隙锁**！如果两个 PG RR 事务并发更新**同一行**，后提交者不会像 MySQL 那样覆盖，而是直接抛 **`ERROR: could not serialize access due to concurrent update`** 要求应用层重试，因此 PG 绝不会出现「快照读+当前读混用复活幻读」漏洞。",
                    "**SI 防不住的杀手：写偏斜（Write Skew）**：假设医院规定「至少留 1 名值班医生」，当前 A、B 均在岗。事务 1（A 请假）和事务 2（B 请假）在 PG RR 下同时读到 `在岗人数 = 2 ≥ 2`，接着事务 1 `UPDATE A = 休假`、事务 2 `UPDATE B = 休假` 并双双提交！因为两者修改的是**两张互不重叠的行**，SI 觉得没冲突全部放行，最终 0 人值班——全局跨行约束被击穿！",
                    "**PG `SERIALIZABLE`（SSI，Serializable Snapshot Isolation）**：PostgreSQL 并非靠粗暴锁整张表实现串行化，而是采用 **SSI**——用轻量的 **`SIRead` 谓词锁**（不阻塞读写！）追踪事务间的读写反依赖（`rw-antidependency`），一旦检测到两个并发事务形成危险依赖环，立即中止其中一方抛出 **`SQLSTATE 40001`**，由应用层重试即可完美防住写偏斜！",
                ],
            },
            {
                "title": "② 横向必考：InnoDB RR 如何防幻读？为什么说未 100% 解决？",
                "body": "先分清：**不可重复读**盯「同一行值变了（`UPDATE`）」，**幻读**盯「同条件行数凭空多/少了（`INSERT/DELETE`）」。InnoDB RR 分两路防守：① **快照读（普通 `SELECT`）**靠 MVCC 复用首个 ReadView；② **当前读（`FOR UPDATE` / `UPDATE`）**靠 **Next-Key Lock = 记录锁（Record Lock）+ 间隙锁（Gap Lock）** 封死区间禁止插入。",
                "bullets": [
                    "**经典未解决漏洞（快照读 + 当前读混用！）**：Tx A 先普通 `SELECT` 看到 5 行 → Tx B 插入第 6 行并提交 → Tx A 执行范围 `UPDATE`（**当前读！** 会把第 6 行的 `trx_id` 改成 Tx A 自己！）→ Tx A 再普通 `SELECT`，系统认出是自己改的行，**第 6 行凭空冒出——幻读复活！**",
                    "**规避办法**：只要事务后续要改这批数据，入口第一句就直接 `SELECT ... FOR UPDATE` 走当前读，或用唯一约束 + Upsert 原子一步完成。",
                ],
            },
            {
                "title": "③ 间隙锁为什么容易死锁？为什么 MySQL 降级 RC 必须配 `binlog_format = ROW`？",
                "body": "**间隙锁和间隙锁之间互相兼容（互不阻塞）！** 假设 Tx A 和 Tx B 同时查一条不存在的 `id=5`（落在 `(3, 8)` 间隙）加 `FOR UPDATE`，**两人会同时拿到 `(3, 8)` 的间隙锁**；接着 A 想 `INSERT id=5`（申请插入意向锁，被 B 的间隙锁卡住），B 也想 `INSERT id=5`（被 A 的间隙锁卡住）——**瞬间死锁！**",
                "bullets": [
                    "**大厂降级 RC + `binlog_format=ROW` 真相**：为消灭间隙锁死锁，高并发互联网业务常把 MySQL 降为 **RC（Read Committed，关闭间隙锁）**。但历史上 MySQL 默认 RR 是因为早期 `binlog_format=STATEMENT` 只记录原始 SQL，RC 下没有间隙锁会导致并发 `DELETE`/`INSERT` 在主库提交顺序与 Binlog 记录顺序颠倒，从库重放后主从数据永久不一致！改成 **`binlog_format = ROW`**（直接记行变更结果）后，RC 就能安全用于生产！",
                ],
            },
        ],
        "comparison": {
            "headers": ["对比维度", "PostgreSQL 16（IssueLens 主场）", "MySQL InnoDB（大厂横向对比）"],
            "rows": [
                ["默认隔离级别", "RC（Read Committed）", "RR（Repeatable Read）"],
                ["RR 防幻读机制", "真正快照隔离（SI），无间隙锁，天然无混用幻读", "快照读 MVCC + 当前读 Next-Key Lock（混用仍可幻读）"],
                ["并发改同行冲突", "PG RR 直接抛 `serialization failure` 拒绝覆盖", "等待行锁后按当前读最新值覆盖（可能丢更新）"],
                ["跨行写偏斜（Write Skew）", "RR 防不住 → 升 `SERIALIZABLE`（SSI + `SIRead` 检环抛 `40001`）", "RR 防不住 → 靠 `SELECT ... FOR UPDATE` 显式加锁或串行化"],
                ["间隙锁死锁问题", "无间隙锁，绝不发生 Gap Lock 死锁", "高发！常降级 `RC + binlog_format=ROW` 或唯一索引点查规避"],
            ],
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "MySQL InnoDB 的 RR 隔离级别是怎么解决幻读的？它 100% 彻底解决了吗？对比 PostgreSQL 的 RR 有什么区别？",
                "keyPoints": ["InnoDB 快照读靠 MVCC，当前读靠 Next-Key Lock(行锁+间隙锁)", "混用快照读与当前读更新仍会暴露幻读", "PG RR 为真正快照隔离(SI)无间隙锁，冲突直接报 serialization error"],
                "a": "InnoDB 在 RR 下双管齐下：普通快照读靠 MVCC 复用首个 ReadView，当前读靠 Next-Key Lock（行锁 + 间隙锁）阻断插入；但未 100% 消灭——若先快照读再对别事务新插的行做 `UPDATE`（把 `trx_id` 改成自己），再次快照读就会看见幽灵行。而 PostgreSQL 的 RR 是真正的快照隔离（SI）、没有间隙锁，并发改同一行直接抛串行化错误拒绝覆盖，从根源避免了混用幻读。",
            },
            {
                "tier": "二面深挖",
                "q": "InnoDB 间隙锁（Gap Lock）为什么在并发插入场景下特别容易死锁？为什么很多大厂把 MySQL 降级到 RC 时必须确认 `binlog_format=ROW`？",
                "keyPoints": ["间隙锁之间互相兼容不阻塞", "两事务同持间隙锁后各自申请插入意向锁互等死锁", "降级 RC 关闭间隙锁必须配 binlog_format=ROW 防止 STATEMENT 主从重放乱序", "可用唯一索引等值命中或 Upsert 规避"],
                "a": "间隙锁只阻塞插入意向锁、不阻塞别的事务也来拿同一块间隙锁；两个事务同时查不存在记录拿到同一间隙锁后各自 `INSERT` 立刻互等死锁。大厂常改用 RC 关掉间隙锁，而 RC 下必须开启 **`binlog_format=ROW`**——因为 `STATEMENT` 格式只记原始 SQL，没有间隙锁保护时并发事务写入 Binlog 的顺序可能和真实锁执行顺序相反，导致从库重放后主从数据分裂。",
            },
            {
                "tier": "三面工程",
                "q": "既然 PostgreSQL 的 RR 已经屏蔽了普通幻读，为什么还存在「写偏斜（Write Skew）」？PostgreSQL 的 `SERIALIZABLE`（SSI）是怎么在不锁全表的情况下防住它的？",
                "keyPoints": ["Write Skew 两事务读同一快照各自改不同行破坏跨行不变量", "PG Serializable 底层采用 SSI(可串行化快照隔离)", "SIRead 谓词锁不阻塞读写仅追踪读写反依赖环", "检测到环抛 SQLSTATE 40001 由应用层重试"],
                "a": "写偏斜指两个并发事务在 RR 快照下各自看到满足全局条件（如 2 名值班医生在岗），然后分别修改**互不重叠的两行**（A 改自己休假、B 改自己休假）并双双提交，最终 0 人在岗击穿全局约束。PG 的 `SERIALIZABLE` 用 **SSI（可串行化快照隔离）** 解决：它通过不阻塞读写的 **`SIRead` 谓词锁**追踪事务间读写依赖，一旦发现形成危险依赖环，立即中止其中一方并抛 **`SQLSTATE 40001`**，业务层捕获重试即可兼顾高并发与严格可串行化。",
            },
        ],
        "interviewStandard": [
            "PostgreSQL 16 的 RR 基于真正快照隔离（SI）且无间隙锁，天生杜绝混用幻读，遇到跨行写偏斜（Write Skew）则升级 `SERIALIZABLE` 靠 **SSI（`SIRead` 谓词锁检测依赖环，抛 `40001` 重试）** 根治。",
            "横向对比 MySQL InnoDB：RR 靠 MVCC + Next-Key Lock 分治幻读，但混用快照读与当前读仍会漏出幻影行，且间隙锁互兼易死锁，因此高并发写常降级 `RC + binlog_format=ROW` 或用唯一索引 Upsert 替代先查后插。",
        ],
    },

    "3.4.4": {
        "readingMin": 11,
        "intuition": "`EXPLAIN` 是慢查询的「X 光片」：**PostgreSQL 主场**必敲 `EXPLAIN (ANALYZE, BUFFERS)` 看真实耗时、算子（`Seq / Index / Index Only / Bitmap Heap Scan`）、`Buffers: shared hit/read` 与 `Heap Fetches`；**MySQL 横向对比**盯 `type`（`const/ref/range` vs `ALL`）与 `Extra`（`Using index` / `ICP` / `Using filesort`）。深分页 `OFFSET 10万` 慢在回表扫完十万行全扔掉，用**游标分页（Keyset）**或**延迟关联**秒杀！",
        "kidAnalogy": "快递送慢了要查「物流轨迹单（`EXPLAIN`）」：\n• **PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)`**：像给快递员戴运动相机实跑一趟，直接报出花了多少毫秒、翻了几页内存（`shared hit`）还是跑去硬盘翻仓（`shared read`），以及走覆盖索引时有没有因为 `Visibility Map` 没更新而被迫多跑堆表（`Heap Fetches`）；\n• **MySQL `EXPLAIN` 索引下推（ICP）**：快递员在分拣站就提前把不合条件的包裹筛掉，少扛冤枉路；\n• **深分页提速**：`OFFSET 100000` 就像翻过前 10 万张快递单才拿第 100001 张；用**游标分页**直接凭上次书签一步跳达，必须跳页就用**延迟关联**先在薄目录里找那 20 个单号再去大仓库取货！",
        "tinyExample": "• **PG 实战诊断**：`EXPLAIN (ANALYZE, BUFFERS)` 查出 `Index Only Scan` 的 `Heap Fetches: 0`、`Buffers: shared hit=4`（0.18ms）；若见 `Sort Method: external merge Disk` 说明 `work_mem` 不够落盘排序！\n• **深分页对比（查第 10000 页 20 条）**：`OFFSET 200000` 回表 20 万行丢弃耗时 **1,800ms** → 游标分页 `WHERE (created_at, id) < (:ts, :id)` **1ms** / 延迟关联回表 20 次 **25ms**（快 70 倍）！",
        "deepSections": [
            {
                "title": "① PostgreSQL 主场：`EXPLAIN (ANALYZE, BUFFERS)` 必盯 5 大硬指标",
                "body": "在 IssueLens 使用的 PostgreSQL 16 中，单看 `EXPLAIN` 只有估算代价，生产排查（读语句）一律敲 **`EXPLAIN (ANALYZE, BUFFERS)`**（写语句必包 `BEGIN; ... ROLLBACK;`）：",
                "bullets": [
                    "**四大扫描算子**：`Seq Scan`（全表扫，大表点查亮红灯）vs `Index Scan`（索引+逐行回堆表）vs **`Index Only Scan`**（覆盖索引，盯 **`Heap Fetches`**——若不为 0 说明 **Visibility Map** 未被 `VACUUM/Autovacuum` 刷新，仍被迫回堆表验 MVCC！）vs **`Bitmap Index Scan + Bitmap Heap Scan`**（中等结果集先标页位图再按物理页顺序批量读堆表，化随机 I/O 为顺序 I/O）。",
                    "**真实耗时与循环放大**：盯 `actual time=首行..末行` 与 **`loops`**，真实耗时等于 `actual time × loops`（`Nested Loop` 内层极易被放大百倍）。",
                    "**真实 I/O（`Buffers`）与磁盘排序**：`shared hit`（命中 `Shared Buffers` 内存页）vs **`shared read`**（真读磁盘页）；若 `Sort` 节点出现 **`Sort Method: external merge Disk`** 说明内存排序不够落盘了，应靠索引有序性消除排序或局部调大 `work_mem`。",
                    "**统计信息校准**：预估 `rows` 与实际 `actual rows` 差十倍以上，立刻跑 **`VACUUM ANALYZE table_name`** 刷新 `pg_statistic` 直方图与 Visibility Map！",
                ],
            },
            {
                "title": "② 横向必考：MySQL `EXPLAIN` 四大核心列与索引下推（ICP）",
                "body": "字节/美团一面极高频考 MySQL `EXPLAIN` 字段，与 PG 对照记忆毫不混淆：",
                "bullets": [
                    "**`type`（从优到劣）**：`const`（主键/唯一等值）> `ref`（普通索引等值）> `range`（范围）> `index`（全索引树扫）> **`ALL`（全表扫，亮红灯！）**，至少优化到 `range/ref`。",
                    "**`key` & `rows`**：确认实际命中的索引（别只看 `possible_keys`）与预估扫描行数。",
                    "**`Extra` 隐藏杀手**：**`Using index`**（覆盖索引零回表，对应 PG `Index Only Scan`）；**`Using index condition`**（**ICP 索引下推**，引擎在二级索引扫描阶段就提前过滤联合索引内其他 `WHERE` 条件，大幅减少回表）；**`Using filesort`**（对应 PG `Sort`，无法利用索引顺序被迫额外排序）与 **`Using temporary`**（临时表，高危！）。",
                ],
            },
            {
                "title": "③ 为什么建了索引优化器（CBO）仍走全表扫？以及 `IN` 多值排序失效",
                "body": "PG 和 MySQL 都使用**基于成本的优化器（CBO）**。除了违反最左前缀、索引列套函数（如 `YEAR(created_at)`）、隐式类型转换、`LIKE '%xxx'` 左模糊外，最常被追问的是 **低选择性回表成本反超**——当 `WHERE` 条件预计命中全表 **> 20%–30%** 时，大量随机回表 I/O 比一次性顺序全表扫描更慢，优化器就会主动放弃索引（若统计过期，PG 跑 `VACUUM ANALYZE`、MySQL 跑 `ANALYZE TABLE`）。另外在联合索引 `(status, created_at, author_id)` 上写 `WHERE status IN ('open', 'closed') ORDER BY created_at DESC`，两个分区各自有序但合并后**全局无序**，会触发 PG `Sort` / MySQL `Using filesort`，需拆为两条 **`UNION ALL`** 各取 Top-20 再归并！",
            },
            {
                "title": "④ 深分页 `LIMIT 20 OFFSET 1000000` 为什么极慢？两招秒杀！",
                "body": "执行深分页时，数据库不是直接跳到第 100 万行，而是老老实实扫描并回表取出前 1,000,020 条完整大行，再把前 100 万条全扔掉！",
                "bullets": [
                    "**招式 1 · 游标分页（Keyset / Seek，首选）**：记住上一页末行的 `(created_at, id)`，下一页写 `WHERE repo_id = 1 AND (created_at, id) < (:last_ts, :last_id) ORDER BY created_at DESC, id DESC LIMIT 20`，直接 B+Tree 定位 O(log N)，第 1 页和第 10 万页同样 **1ms**（适合瀑布流/同步任务，不支持随机跳页）。",
                    "**招式 2 · 延迟关联（Deferred Join，需随机跳第 N 页时）**：子查询在**覆盖索引**里只捞那 20 个主键 `id`（零回表），外层再拿 20 个 ID `JOIN` 原表取详情，把 100 万次回表压成 **20 次**！",
                ],
            },
        ],
        "comparison": {
            "headers": ["诊断维度", "PostgreSQL 16（`EXPLAIN (ANALYZE, BUFFERS)`）", "MySQL InnoDB（`EXPLAIN`）"],
            "rows": [
                ["全表扫描警报", "`Seq Scan` / `Parallel Seq Scan`", "`type = ALL`"],
                ["索引回表扫描", "`Index Scan` / `Bitmap Heap Scan`（批量化顺序读）", "`type = ref / range`"],
                ["覆盖索引免回表", "`Index Only Scan`（盯 `Heap Fetches = 0` + VM）", "`Extra: Using index`"],
                ["索引层提前过滤", "索引 Filter / Index Cond", "`Extra: Using index condition`（ICP 索引下推）"],
                ["额外排序警报", "`Sort`（警惕 `Sort Method: external merge Disk`）", "`Extra: Using filesort`"],
                ["刷新表统计信息", "`VACUUM ANALYZE table_name;`（同时刷 VM）", "`ANALYZE TABLE table_name;`"],
            ],
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "线上出现慢 SQL，你在 PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)` 和 MySQL `EXPLAIN` 里分别重点看哪些字段？`Using index` 和 `Using index condition` 有什么区别？",
                "keyPoints": ["PG 看扫描算子/actual time×loops/Buffers(shared hit/read)/Heap Fetches/Sort Method", "MySQL 看 type(const/ref/range vs ALL)/key/rows/Extra", "Using index 是覆盖索引无回表，Using index condition 是 ICP 索引下推减少回表", "警惕 PG external merge Disk 与 MySQL filesort/temporary"],
                "a": "在 PG 中我用 `EXPLAIN (ANALYZE, BUFFERS)` 重点盯 4 处：扫描算子（消灭大表 `Seq Scan`，善用 `Index Only Scan` 并检查 `Heap Fetches`）、`actual time × loops`、`Buffers` 的 `shared hit/read` 页数以及是否出现落盘排序 `external merge Disk`。横向对比 MySQL `EXPLAIN`，重点看 `type`（至少达 `range/ref`，消灭 `ALL`）、`key`/`rows` 和 `Extra`：`Using index` 是覆盖索引完全免回表，`Using index condition` 是索引下推（ICP），引擎在二级索引阶段顺手过滤掉不满足条件的条目大幅减少回表。",
            },
            {
                "tier": "二面深挖",
                "q": "深分页 `LIMIT 20 OFFSET 1000000` 为什么极慢？什么时候选游标分页（Keyset），什么时候选延迟关联？",
                "keyPoints": ["OFFSET 会先回表扫完前 100 万行再丢弃", "游标分页 WHERE (created_at, id) < (:ts, :id) 恒定 O(log N) 但不支持跳页", "延迟关联先覆盖索引捞 20 个 ID 再回表，支持任意跳页"],
                "a": "因为数据库必须按排序扫描并回表取出前 1,000,020 行再抛弃前 100 万行，随机 I/O 极重。无限下拉流、API 增量同步等只需“下一页”的场景首选**游标分页（Keyset）**（性能恒定毫秒级）；后台管理系统必须允许用户点击“跳到第 500 页”时，用**延迟关联**让子查询走覆盖索引只取 20 个 ID 再 JOIN 回表，把百万次回表缩减为 20 次。",
            },
            {
                "tier": "三面工程",
                "q": "为什么字段明明建了索引、写法也没套函数，PG/MySQL 优化器还是固执地走全表扫描？PG 走了 `Index Only Scan` 为什么有时 `Heap Fetches` 依然很高？",
                "keyPoints": ["基于成本的优化器 CBO", "命中比例过高(如 >20%-30%)时随机回表成本高于顺序全表扫", "统计信息过期可跑 PG VACUUM ANALYZE / MySQL ANALYZE TABLE", "PG Visibility Map 未及时更新导致 Index Only Scan 仍回堆表验 MVCC"],
                "a": "PG 和 MySQL 均采用基于成本的优化器（CBO）：当条件区分度低、预计命中超过 20%–30% 数据时，走索引需要大量随机回表 I/O，成本反而高于一次顺序全表扫描；统计信息陈旧也会导致误判（PG 执行 `VACUUM ANALYZE`，MySQL 执行 `ANALYZE TABLE`）。另外 PG 的 `Index Only Scan` 依赖 **Visibility Map（VM）** 确认堆页全可见，若表刚经历大批量写改而 `Autovacuum` 尚未刷完 VM，`Heap Fetches` 就会偏高被迫回堆表检查 `xmin/xmax` 可见性。",
            },
        ],
        "interviewStandard": [
            "在 PostgreSQL 主场排查慢 SQL，我第一时间用 `EXPLAIN (ANALYZE, BUFFERS)` 核查扫描算子、`actual time × loops`、`Buffers: shared hit/read`、`Heap Fetches`（Visibility Map）与 `Sort Method`，并用 `VACUUM ANALYZE` 校准统计信息；横向也熟练对照 MySQL `EXPLAIN` 的 `type`、`key`、`ICP` 与 `Using filesort`。",
            "深分页场景里，顺序翻页一律用 `(created_at, id)` 游标分页（Keyset）消除 `OFFSET`，必须支持随机跳页的后台列表用覆盖索引子查询做延迟关联把百万次回表压到 20 次。",
        ],
    },

    "3.5.1": {
        "readingMin": 7,
        "intuition": "栈（Stack）是「只能从最上面放盘子、拿盘子」的弹匣（后进先出 LIFO），专治**括号匹配、撤销回退、递归嵌套解码**；队列（Queue）是「先来先买奶茶」的队伍（先进先出 FIFO），专治**按层扩散 BFS 和消息缓冲**。",
        "deepSections": [
            {
                "title": "① 为什么这 4 道经典题都离不开栈？",
                "body": "只要问题里出现**「最近打开的必须最先关上」**或者**「嵌套结构一层套一层」**，脑子里直接弹出栈：",
                "bullets": [
                    "**LC 20 有效括号**：遇到左括号就把「它期待的右括号」压栈；遇到右括号就弹出栈顶比对，栈空或不匹配直接 `False`，遍历结束还得检查**栈必须为空**（防 `\"(((\"` 漏判！）。",
                    "**LC 155 最小栈（O(1) 查最小值）**：开一个同步**辅助栈 `min_stack`**，每次压栈 `x` 时，辅助栈同步压入 `min(x, min_stack[-1])`；弹栈时两个栈一起弹，任何时候 `min_stack[-1]` 都是当前 O(1) 最小值！",
                    "**LC 394 字符串解码（`3[a2[c]]`）**：遇到 `[` 时，把当前的 `(已拼字符串, 重复次数)` 压栈保存现场并清零；遇到 `]` 时弹栈恢复现场并拼接 `prev_str + cur_str * repeat`！",
                    "**LC 232 用两个栈实现队列**：准备 `in_stack`（只管进）和 `out_stack`（只管出）；出队时如果 `out_stack` 空了，才一次性把 `in_stack` 全部倒进 `out_stack`——每个元素最多进出各 2 次，**均摊时间复杂度严格 O(1)**！",
                ],
            },
            {
                "title": "② Python 写队列的致命性能坑：绝不用 `list.pop(0)`！",
                "body": "Python 里的普通 `list` 底层是动态数组：用 `list.append()` / `list.pop()` 模拟**栈**是 O(1) 飞快；但如果拿 `list.pop(0)` 当**队列**出队，每次弹出第 0 个元素都会把后面几万个元素整体左移一格，退化成 **O(n)**！写队列必须一律用 **`from collections import deque`**，它的 `append()` 和 `popleft()` 都是严格 O(1)！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 232「用两个栈实现队列」中，把 `in_stack` 倒进 `out_stack` 需要 O(n)，为什么说 `pop` 的时间复杂度依然是均摊 O(1)？",
                "keyPoints": ["只有 out_stack 为空时才触发倾倒", "每个元素一生最多入 in、出 in、入 out、出 out 共 4 次 O(1) 操作", "总操作 4N / N = 均摊 O(1)"],
                "a": "虽然某单次 `pop` 遇到 `out_stack` 为空时最坏要搬运 n 个元素，但每个元素从入队到出队整个生命周期内，只会被搬运这一次（最多经历 2 次 push + 2 次 pop = 4 次 O(1) 操作）。把这 4N 次操作均摊到 N 次调用上，单次操作均摊复杂度严格为 O(1)。",
            },
            {
                "tier": "二面深挖",
                "q": "LC 155「最小栈」如果面试官追问“能不能不用辅助栈、只用一个栈做到 O(1) 取最小值”？",
                "keyPoints": ["栈里存 (val, cur_min) 元组最易写", "进阶差值法存 val - cur_min 省空间但需注意整数语义"],
                "a": "最稳妥的是单栈存元组 `(val, cur_min)`；如果想极限省空间，可以只维护一个变量 `cur_min`，栈里存差值 `diff = val - cur_min`：当 `diff < 0` 时说明刚压入了新的更小值并更新 `cur_min = val`，弹出遇到负数时用 `cur_min - diff` 就能还原之前的旧最小值。",
            },
            {
                "tier": "三面工程",
                "q": "Python 中为什么写 BFS/队列必须用 `collections.deque` 而不是普通 `list`？`deque` 底层是什么结构？",
                "keyPoints": ["list.pop(0) 是 O(n) 数组整体搬移", "deque 底层是定长块组成的双向链表", "两端 append/popleft 均严格 O(1)"],
                "a": "Python `list` 底层是连续指针数组，`pop(0)` 会触发所有剩余元素前移，复杂度 O(n)。`collections.deque` 底层是「固定大小内存块组成的双向链表（doubly-linked list of blocks）」，兼顾缓存局部性与头尾 O(1) 增删，且在 CPython 下单次 `append`/`popleft` 具备原子线程安全特性。",
            },
        ],
        "interviewStandard": [
            "栈用 `list` 末尾操作即可，队列必须用 `collections.deque` 的 `popleft()` 避免 O(n) 数组搬移。",
            "双栈实现队列靠「仅 `out_stack` 空时批量倾倒」实现均摊 O(1)；嵌套解码与最小栈分别利用栈保存现场状态与同步历史最值。",
        ],
    },

    "3.5.2": {
        "readingMin": 8,
        "intuition": "单调栈就像一排按身高站队的小朋友：每次来个高个子，前面所有比他矮的人都「终于等到右边第一个比自己高的人了」，挨个结算离队！因为每人最多进栈 1 次、出栈 1 次，所以总复杂度神奇地只有 O(n)！",
        "deepSections": [
            {
                "title": "① 识别信号：一句话秒判「这就是单调栈题！」",
                "body": "只要题目里出现**「找每个元素左边/右边第一个比它大（或小）的元素」**，无脑上单调栈！记住一条核心口诀：**找右边第一个更大的 → 维护栈底到栈顶「单调递减」栈，栈里存下标（别存值，存下标既能算距离 `i - prev_idx` 又能用 `nums[idx]` 取值！）**。",
                "bullets": [
                    "**LC 739 每日温度**：遍历到第 `i` 天温度 `T[i]`，只要栈不空且 `T[i] > T[stack[-1]]`，就把栈顶 `j` 弹出，它的等待天数直接结算为 `ans[j] = i - j`！",
                    "**LC 42 接雨水（单调递减栈按行接水）**：一旦出现右墙 `h[i] > h[stack[-1]]`，弹出的栈顶 `mid` 就是**凹槽底部**，弹完后新的栈顶 `left = stack[-1]` 就是**左墙**！这一层能接的水 = `(min(h[left], h[i]) - h[mid]) × (i - left - 1)`！（也可用双指针按列接水做到 O(1) 空间。）",
                ],
            },
            {
                "title": "② 单调队列（LC 239 滑动窗口最大值）：两边都能踢人的双向队列",
                "body": "单调栈只管一头，而窗口一边进人一边老员工到期退休，所以需要 **`deque` 双向单调递减队列**（同样存下标！）：",
                "bullets": [
                    "**① 队尾踢弱者**：新人 `nums[i]` 进队前，把队尾所有 `<= nums[i]` 的旧人全部 `pop()` 踢掉——因为他们既比新人老、又比新人弱，这辈子再也没机会当窗口老大！",
                    "**② 新人入队尾**：`dq.append(i)`。",
                    "**③ 队头踢过期**：如果队头下标 `dq[0] <= i - k`（已经滑出窗口左边），`dq.popleft()` 请出去。",
                    "**④ 队头即老大**：当 `i >= k - 1` 时，`nums[dq[0]]` 就是当前窗口最大值，严格 O(n)！",
                ],
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "LC 739「每日温度」为什么栈里要存数组下标而不是直接存温度值？如何保证复杂度是 O(n)？",
                "keyPoints": ["需要计算间隔天数 i - j", "下标可 O(1) 反查温度值", "每个下标最多入栈一次、出栈一次"],
                "a": "因为题目要的是「等几天（下标差 `i - j`）」，存下标既能算出距离又能随时通过 `temperatures[j]` 拿到温度。虽然外层 `for` 套了内层 `while`，但每个元素一生最多进栈 1 次、弹栈 1 次，总操作 ≤ 2n，严格 O(n)。",
            },
            {
                "tier": "二面深挖",
                "q": "LC 42「接雨水」单调栈解法和对撞双指针解法，思路和空间复杂度有什么区别？",
                "keyPoints": ["单调栈按横向凹槽分层算水 O(n) 空间", "双指针按纵向逐列算水 O(1) 空间", "双指针核心是左最大小于右最大时当前左列蓄水只由左最大决定"],
                "a": "单调递减栈是在遇到更高右墙时「按横向一层一层」算凹槽水量，需要 O(n) 栈空间；对撞双指针维护 `left_max` 和 `right_max`，一旦 `left_max < right_max`，左边当前列的水位瓶颈 100% 确定就是 `left_max`（右边无论更高多少都挡不住左边漏水），直接「按纵向逐列」结算，空间压到 O(1)。",
            },
            {
                "tier": "三面工程",
                "q": "LC 239「滑动窗口最大值」为什么不用大顶堆（`heapq`）而推荐单调队列？两者时间复杂度差在哪？",
                "keyPoints": ["堆做法 O(n log n) 且需懒删除过期元素", "单调队列严格 O(n)", "窗口极大或流式实时监控场景单调队列吞吐更高"],
                "a": "用堆（配合懒删除堆顶过期下标）每次插入弹出是 O(log n)，总复杂度 O(n log n)；而单调队列通过队尾淘汰永无出头之日的弱者、队头淘汰过期下标，每个元素进出队列各一次，总复杂度严格 O(n)。在实时流监控（如计算过去 60 秒 Pmax 延迟）场景下性能更稳。",
            },
        ],
        "interviewStandard": [
            "找左右首个更大/更小值用单调栈存下标；求滑动窗口极值用 `deque` 维护单调递减队列，队尾去弱、队头去过期，实现严格 O(n)。",
            "接雨水我掌握单调栈按行算水和双指针 O(1) 空间按列算水两种写法，并能讲清双指针瓶颈单调性的证明。",
        ],
    },

    "3.5.3": {
        "readingMin": 7,
        "intuition": "从 100 万条日志里找访问量最高的 Top 10 IP，没必要把 100 万条全部排好序！只需维护一个**只有 10 个座位的「小顶堆」**（门槛就是第 10 名）：来一个比门槛高的就把门槛踢走换他进来，空间只要 O(K)，时间直接从 O(N log N) 降到 O(N log K)！",
        "deepSections": [
            {
                "title": "① 面试高频大反直觉：找「前 K 大」为什么要用「小顶堆」而不是大顶堆？",
                "body": "很多人凭感觉觉得找最大就该用大顶堆——**想反了！** 如果你把 100 万个数全塞进大顶堆，内存要 O(N) 且每次调整是 O(log N)。而用容量为 K 的**小顶堆**，堆顶坐着的永远是「目前前 K 名里**最弱的守门员**」：每来一个新数，只要比守门员大，就一脚把守门员踢出去换新人进来！扫完后堆里剩下的刚好就是真正的 Top-K，内存只占 O(K)（流式数据也能跑！）。",
            },
            {
                "title": "② Python `heapq` 必背的 3 个踩坑点",
                "body": "Python 标准库 `heapq` 极其好用，但有 3 个面试白板高频坑：",
                "bullets": [
                    "**坑 1：Python 只有小顶堆！** 想用大顶堆，一律把数值**取负号**存进去（如 `heapq.heappush(h, -x)`），取出时再加负号还原。",
                    "**坑 2：元组比较炸 `TypeError`！** 堆里放 `(freq, obj)` 时，一旦两个元素 `freq` 相等，Python 会去比较后面的 `obj < obj2`！如果 `obj` 是自定义类（如 `ListNode`）没实现 `__lt__`，直接崩！务必塞一个唯一下标做 tie-breaker：`(freq, idx, obj)`。",
                    "**坑 3：`heapify(arr)` 建堆是 O(N) 而不是 O(N log N)！** 从下往上筛（Floyd 建堆算法）底层大部分节点在叶子层几乎不用下沉，数学求和收敛到严格 O(N)。",
                ],
            },
            {
                "title": "③ LC 215 第 K 大元素 vs LC 347 前 K 个高频元素",
                "body": "**LC 215**：法 1 用大小 K 的小顶堆 O(N log K)；法 2 用**快速选择（Quickselect，随机选 pivot）**均摊 O(N)（注意遇到大量重复元素时需用三路划分防退化 O(N²)）。**LC 347**：先用 `Counter(nums)` 统计频次，再用大小 K 的小顶堆 O(N log K)，或者用**桶排序**（以频次为桶下标，从高桶往低桶凑满 K 个）做到严格 O(N)！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "从海量数据中找 Top-K 最大元素，为什么用大小为 K 的「小顶堆」而不是大顶堆？时间与空间复杂度分别是多少？",
                "keyPoints": ["小顶堆堆顶是当前前 K 名的最低门槛", "新元素大于堆顶才替换", "时间 O(N log K)，空间仅 O(K) 支持流式海量数据"],
                "a": "因为大小为 K 的小顶堆堆顶永远是当前 Top-K 里的最小门槛：新数据只要比堆顶小直接丢弃，比堆顶大才弹出旧门槛插入新人。这样内存只需 O(K)（哪怕数据有 100GB 放不下内存也能流式算），时间复杂度 O(N log K)，远优于全排序的 O(N log N)。",
            },
            {
                "tier": "二面深挖",
                "q": "把一个长度为 N 的无序数组用 `heapq.heapify(nums)` 原地建成堆，时间复杂度是 O(N log N) 还是 O(N)？为什么？",
                "keyPoints": ["严格 O(N)", "自底向上下沉(sift-down)", "一半节点在底层无需下沉，错位相减级数收敛到 2N"],
                "a": "是严格 **O(N)**！因为 `heapify` 采用自底向上的下沉建堆：占总数一半的叶子节点高度为 0（不用动），倒数第二层最多下沉 1 步，只有根节点下沉 log N 步，总步数求和 `Σ (N / 2^(h+1)) * h ≤ N`，而逐个 `heappush` 上浮建堆才是 O(N log N)。",
            },
            {
                "tier": "三面工程",
                "q": "LC 215「第 K 大元素」如果用快速选择（Quickselect），遇到全数组几乎全是同一个数字（如 10 万个 `1`）怎么防止退化成 O(N²)？",
                "keyPoints": ["随机选 pivot 仍无法解决全等元素偏斜", "改用荷兰国旗三路划分(< / == / >)", "落入中间等于区间直接返回 pivot"],
                "a": "仅仅随机选 pivot 只能防有序数组，防不住大量重复值（全等元素都会偏到一侧导致每次只缩减 1 个）。工程标准解法是采用**三路划分（小于、等于、大于 pivot）**：只要第 K 大的目标落进「等于区间」，直接命中返回，最坏重复场景也能稳在 O(N)。",
            },
        ],
        "interviewStandard": [
            "海量数据求 Top-K 最大值用容量 K 的小顶堆，堆顶充当动态门槛，实现 O(N log K) 时间与 O(K) 流式空间。",
            "使用 Python `heapq` 时牢记小顶堆取负模拟大顶堆、元组加序号防不可比较对象报错、以及 `heapify` 自底向上建堆是严格 O(N)。",
        ],
    },
}


V11_W04_NOTES: dict[str, dict[str, Any]] = {
    # ==================== W04: REDIS CORE ====================
    "4.1.1": {
        "readingMin": 10,
        "intuition": "Redis 就像一张贴在 CPU 旁边的「超高速便利贴墙」，除了基础五件套——普通纸条（String）、表格（Hash）、排队筒（List）、去重袋（Set）、排行榜（ZSet），还有现代消息流（**Stream**）——选对容器，代码少写一半、性能快十倍！",
        "deepSections": [
            {
                "title": "① 五大基础数据类型 + Stream & 各自最拿手的真实业务场景",
                "body": "面试官最讨厌背书式回答，必须把「类型 → 底层亮点 → IssueLens / 大厂真实场景」一一挂钩：",
                "bullets": [
                    "**String（字符串/计数器）**：底层是 **SDS（Simple Dynamic String）**，头部保存已用长度 **`len`**（O(1) 取长度，克服 C 字符串 `O(n)` 遍历与 `\\0` 截断）和总容量 **`alloc`**，具备**二进制安全**、**空间预分配（减少高频 `realloc` 抖动）**、**惰性空间释放**与杜绝缓冲区溢出四大优势。**场景**：缓存序列化 JSON、分布式锁（`SET key token NX EX 30`）、API 限流计数器（`INCR`）。",
                    "**Hash（对象字段表）**：像一个大 Key 里装了一张小字典（`HSET job:123 status running progress 60`）。**场景**：存分诊任务状态、用户资料——最大优势是可以**只改单个字段**，不用把整个大 JSON 读出来反序列化再塞回去！",
                    "**List（双向队列）& Stream（持久化消息流）**：`List` 底层是 `quicklist`（压缩节点串成的双向链表），适合 `LPUSH`/`BRPOP` 轻量队列；需要**消费组（Consumer Group）、消息持久化 ID 与 ACK 确认**（例如 `4.2.4` SSE 断线按 `Last-Event-ID` 补发事件！）时，直接用 **Redis Stream（`XADD` / `XREADGROUP` / `XACK`）**！",
                    "**Set（无序去重集合）**：支持 O(1) 判存以及交集/并集/差集运算。**场景**：去重池（已抓取的 Issue ID 集合）、共同标签（`SINTER`）。",
                    "**ZSet（有序集合，面试最爱考！）**：每个成员带 `score` 自动排序，小数据用 `listpack`、大数据自动切成 **跳表（SkipList）+ 哈希表**。**场景**：延迟队列（ARQ 底层即用 ZSet）、实时排行榜、**滑动窗口限流**（用 **Lua 脚本**把 `ZREMRANGEBYSCORE` 清理过期成员 + `ZCARD` 校验 + `ZADD` 写入 `uuid` 防同毫秒覆盖 + `EXPIRE` 设 TTL 原子打包！）。",
                ],
            },
            {
                "title": "② 实战避坑：千万警惕「BigKey（大 Key）」和「热 Key（HotKey）」",
                "body": "Redis 核心命令执行是单线程的，这两类异常 Key 最容易把线上主线程打爆：",
                "bullets": [
                    "**BigKey 排查与安全清理**：往一个 Hash/ZSet 塞进 50 万元素后，一条 `HGETALL` 或 `DEL` 会阻塞主线程几百毫秒！排查优先在**从库**用 `redis-cli --bigkeys -i 0.1`（限速防打垮线上）、`MEMORY USAGE key` 与慢查询日志 **`SLOWLOG GET`** 定位；清理时**严禁直接 `DEL`**，应先用 **`HSCAN` / `ZSCAN` / `SSCAN`** 游标分批小步删，或用 Redis 4.0+ 异步命令 **`UNLINK`** 把实际内存回收交给后台 **BIO（Background I/O）线程**异步执行！",
                    "**热 Key（HotKey）治理**：某个爆款 Key 每秒承受几万 QPS 打爆单分片网卡/CPU 时，可用**本地内存缓存（多级缓存）**拦截 90% 流量、把热 Key 加后缀分片（`hotkey:0..15`）打散到多节点，或配读写分离分摊读压力。",
                ],
            },
            {
                "title": "③ 在 IssueLens 里的真实落地",
                "body": "IssueLens 用 `String` 做请求指纹幂等缓存与 `SET NX EX` 并发锁，用 `Hash` 存任务实时状态，用 `ZSet`（配合 Lua 脚本做单 IP 滑动窗口限流，同时也是 ARQ 延迟调度底座），并在跨进程 SSE 断线续传场景结合 `Stream` 持久化事件流。",
            },
        ],
        "codeDiff": {
            "title": "ZSet 滑动窗口限流：裸分步命令（竞态+无 TTL 泄漏）vs Lua 原子脚本",
            "lang": "lua",
            "badTitle": "❌ 翻车写法：应用层分开执行 ZCOUNT + ZADD（并发超发 + 永不过期内存泄漏）",
            "badCode": "-- 应用层分步调用：\n-- 1. ZCOUNT rl:ip:1.2.3.4 (now-60) now  --> 并发 20 个请求同时读到 9!\n-- 2. ZADD   rl:ip:1.2.3.4 now str(now)  --> 全放行 + 同毫秒覆盖 + 没清过期成员 + 没设 EXPIRE!",
            "badWhy": "分步执行非原子会瞬间放行超额请求；旧时间戳不清理且无 TTL 会把键撑成 BigKey 泄漏内存；同毫秒 `str(now)` 冲突会丢计数。",
            "goodTitle": "✅ 生产级写法：Redis Lua 原子执行「清理 + 计数 + UUID 写入 + EXPIRE」",
            "goodCode": "-- KEYS[1]=rl:ip:1.2.3.4  ARGV[1]=now  ARGV[2]=window(60)  ARGV[3]=limit(10)  ARGV[4]=uuid\nredis.call('ZREMRANGEBYSCORE', KEYS[1], 0, tonumber(ARGV[1]) - tonumber(ARGV[2]))\nif redis.call('ZCARD', KEYS[1]) >= tonumber(ARGV[3]) then return 0 end\nredis.call('ZADD', KEYS[1], ARGV[1], ARGV[1] .. ':' .. ARGV[4])\nredis.call('EXPIRE', KEYS[1], tonumber(ARGV[2]) + 5)\nreturn 1",
            "goodWhy": "单条 Lua 在 Redis 单线程内原子完成全部四步：零并发竞态、自动修剪窗口、UUID 防覆盖、`EXPIRE` 防内存泄漏。",
        },
        "codeLang": "bash",
        "codeExample": "# 1. Hash 局部更新任务进度（免整块 JSON 读写）\nHSET job:8f2a status agent_running step 2\nHGET job:8f2a status\n\n# 2. Redis Stream 持久化事件流（支撑 SSE Last-Event-ID 断线续传）\nXADD job:8f2a:events * step retrieving ms 42\nXRANGE job:8f2a:events - +\n\n# 3. 线上安全排查与清理 BigKey（绝不用 KEYS * 和 DEL！）\nredis-cli --bigkeys -i 0.1\nSLOWLOG GET 10\nUNLINK big_obsolete_hash   # 交给后台 BIO 线程异步释放内存",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis 五种基本数据类型（及 Stream）各自适合什么业务场景？为什么存对象属性时常用 Hash 而不是把整个 JSON 塞进 String？",
                "keyPoints": ["String 锁/计数/整块缓存", "Hash 支持单字段局部读写省带宽与序列化", "List 轻量队列 / Stream 持久化消费组消息流", "Set 去重/交集", "ZSet 排行/延迟队列/滑动窗口限流"],
                "a": "String 适合计数器、分布式锁和整体读写的缓存；Hash 适合频繁只修改其中一两个属性的对象（比如更新任务状态字段），避免把整个 JSON 完整拉下来反序列化再写回；List 做轻量队列，需消费组与 ACK 持久化时用 Stream；Set 做去重与交并差；ZSet 靠 score 排序做排行榜、延迟队列与 Lua 滑动窗口限流。",
            },
            {
                "tier": "二面深挖",
                "q": "Redis 的 String 底层为什么不直接用 C 语言原生字符串，而要自己造一个 SDS（Simple Dynamic String）？",
                "keyPoints": ["记录 len 实现 O(1) 获取长度", "二进制安全(可存图片/含\\0字节)", "alloc 预分配空间与惰性释放减少 realloc 抖动", "杜绝缓冲区溢出"],
                "a": "C 原生字符串以 `\\0` 结尾，算长度要 O(n) 遍历，不能存含 `\\0` 的二进制数据，拼接还容易缓冲区溢出。SDS 在头部保存了 `len`（已用长度）和 `alloc`（总容量），既能 O(1) 拿长度、安全存任意二进制字节，又能通过空间预分配大幅减少频繁 `realloc` 带来的性能抖动，并支持惰性空间释放。",
            },
            {
                "tier": "三面工程",
                "q": "线上监控发现 Redis 出现周期性尖刺抖动，怀疑有 BigKey，你怎么安全排查并无痛清理它？",
                "keyPoints": ["redis-cli --bigkeys -i 0.1 或 MEMORY USAGE 排查（优先在从库跑）", "配合 SLOWLOG GET 定位慢命令", "严禁直接 DEL 阻塞主线程", "用 UNLINK(BIO 后台线程)或 HSCAN/ZSCAN/SSCAN 分批小步删除"],
                "a": "优先在从库或低峰期运行 `redis-cli --bigkeys -i 0.1`（限速）或结合慢日志 `SLOWLOG GET` 与 `MEMORY USAGE` 定位 BigKey。清理时**绝不能直接 `DEL`**（会阻塞主线程毫秒到秒级）：Redis 4.0+ 对大集合先用 `HSCAN/ZSCAN/SSCAN` 每次删几百条或直接用 `UNLINK` 把实际内存释放丢给后台 BIO 线程异步执行。",
            },
        ],
        "interviewStandard": [
            "我会按访问模式选 Redis 结构：并发锁与计数用 String（SDS）、需局部更新的任务状态用 Hash、持久化事件流用 Stream、去重用 Set、延迟队列与 Lua 滑动窗口限流用 ZSet。",
            "线上严防 BigKey 阻塞单线程：禁用 `KEYS *` 与全量 `HGETALL`，优先从库 `--bigkeys` + `SLOWLOG` 排查，改用 `SCAN` 分批或 `UNLINK`（BIO 后台线程）异步释放。",
        ],
    },

    "4.1.2": {
        "readingMin": 8,
        "intuition": "为什么 1 个超级厨师（Redis 单线程）炒菜能比 100 个普通厨师还快？因为：① 食材全摆在手边案板上（**纯内存操作**，纳秒级）；② 前台有个眼观六路的服务员（**epoll I/O 多路复用**），谁点好菜立刻端进来，厨师一秒都不空等；③ 不用跟其他厨师抢锅抢铲子（**零多线程锁竞争与上下文切换**）！",
        "deepSections": [
            {
                "title": "① Redis 单线程能跑 10 万 QPS 的 4 根支柱",
                "body": "记住：Redis 的瓶颈通常**不在 CPU**，而在**内存大小和网络带宽**！它之所以快得离谱，靠 4 点合力：",
                "bullets": [
                    "**纯内存读写**：内存访问约 100 纳秒，磁盘寻道约 10 毫秒，天然快了 **10 万倍**。",
                    "**epoll I/O 多路复用（核心！）**：哪怕同时连着 1 万个客户端，单线程靠操作系统的 `epoll` 事件通知机制，只处理「真有数据发过来」的连接，绝不在空闲连接上傻等。",
                    "**零锁零切换**：单线程执行命令，彻底免除了多线程加锁/解锁的开销、死锁风险和 CPU 线程上下文切换损耗。",
                    "**精挑细选的底层结构**：SDS、紧凑 `listpack`、**渐进式 rehash**（扩容时同时维护双哈希表 `ht[0]/ht[1]`，把搬迁分摊到每次命令与定时任务里，避免一次性全表拷贝卡顿）与跳表。",
                ],
            },
            {
                "title": "② 面试纠偏：Redis 真的是「从头到尾只有一个线程」吗？",
                "body": "千万别说“Redis 绝对只有一个线程”——精准说法是：**「核心命令执行始终是单线程（保证天然原子性），但耗时后台活和 6.0+ 网络收发早已多线程化！」**",
                "bullets": [
                    "**后台线程（BIO）**：从 Redis 4.0 起，关闭大文件、AOF 每秒刷盘、`UNLINK` 异步释放 BigKey 内存全交给后台线程干。",
                    "**Redis 6.0+ 多线程 I/O**：高并发下「从网卡读字节、解析 **RESP（Redis Serialization Protocol）** 文本协议」和「把结果写回网卡」成了新瓶颈，所以 6.0 引入了多线程专门**并行读/写网络 Socket 与解析 RESP 协议**，但把解析好的命令交给内存执行的那一步，**依然严格保持单线程顺序执行**，零锁安全！",
                ],
            },
            {
                "title": "③ 批量读写提速：`MGET` vs `Pipeline` vs `Lua` 原子性边界",
                "body": "单线程最怕「单条慢命令卡死 CPU（如 `KEYS *`、`SMEMBERS`）」或「客户端循环发 500 次串行 `GET` 浪费 500 个网络 RTT」：",
                "bullets": [
                    "**`MGET` / `MSET`**：单条命令批量读写多个 String 键，1 次 RTT 且单命令天然原子。",
                    "**Pipeline（管道）**：把 500 条任意不同命令打包成 1 次网络往返发给服务端，吞吐暴涨 10 倍；但**Pipeline 不是原子操作**——服务端执行队列里可能穿插其他客户端的命令！",
                    "**Lua 脚本**：既享受 1 次 RTT，又在 Redis 单线程内作为**不可分割的整体原子执行**（中间绝不插队），用于「先判断再修改」的分布式锁解锁、令牌桶/滑动窗口限流！",
                ],
            },
        ],
        "codeDiff": {
            "title": "批量读取 500 个缓存键：串行循环 500 次 RTT vs MGET / Pipeline 合并 1 次 RTT",
            "lang": "python",
            "badTitle": "❌ 翻车写法：for 循环串行 await redis.get()（500 次网络往返！）",
            "badCode": "async def load_statuses_bad(redis, job_ids: list[str]):\n    res = {}\n    for jid in job_ids:  # 500 次独立 RTT，每次 0.5ms -> 白白耗掉 250ms!\n        res[jid] = await redis.get(f'job:{jid}')\n    return res",
            "badWhy": "即使 Redis 单次内存读只需几微秒，500 次串行网络往返（RTT）也会把总延迟拖慢上百倍。",
            "goodTitle": "✅ 生产级写法：纯 String 用 MGET，多命令批处理用 Pipeline（强原子则用 Lua）",
            "goodCode": "async def load_statuses_fast(redis, job_ids: list[str]):\n    # 1. 同类 String 批量读：首选单命令 MGET（1 次 RTT）\n    vals = await redis.mget([f'job:{jid}' for jid in job_ids])\n    return dict(zip(job_ids, vals))\n\nasync def batch_hget_pipeline(redis, job_ids: list[str]):\n    # 2. 异构多命令批处理：Pipeline 打包 1 次 RTT（注意：Pipeline 非原子！）\n    async with redis.pipeline(transaction=False) as pipe:\n        for jid in job_ids:\n            pipe.hget(f'job:{jid}', 'status')\n        return await pipe.execute()",
            "goodWhy": "把 N 次网络往返压缩为 1 次 RTT，吞吐提升一个数量级；同时清晰区分 Pipeline（非原子）与 Lua（强原子）的边界。",
        },
        "codeLang": "python",
        "codeExample": "# 批量读用 MGET / Pipeline 省 RTT；强原子「先读后改」必须用 Lua 脚本\nvals = await redis.mget(['issue:101', 'issue:102', 'issue:103'])\n\nasync with redis.pipeline(transaction=False) as pipe:\n    pipe.hget('job:1', 'status')\n    pipe.hget('job:2', 'status')\n    statuses = await pipe.execute()",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis 核心执行命令是单线程的，为什么还能轻松跑到 10 万 QPS？",
                "keyPoints": ["纯内存操作极快", "epoll I/O 多路复用同时监听海量连接", "无多线程锁竞争与上下文切换", "高效数据结构与渐进式 rehash"],
                "a": "四大原因：① 数据全在内存里，纳秒级读写；② 借助 `epoll` I/O 多路复用，单线程高效监听数万并发连接，只响应就绪事件；③ 单线程执行避免了多线程加锁、死锁与 CPU 上下文切换损耗；④ 底层采用 SDS、跳表、双表渐进式 rehash 等高效率数据结构。",
            },
            {
                "tier": "二面深挖",
                "q": "Redis 6.0 为什么又引入了多线程？引入之后命令执行需要加锁吗？",
                "keyPoints": ["高并发下瓶颈转移到网络 I/O 读写与 RESP 协议解析", "6.0 多线程只负责网络 Socket 读写与解析", "核心内存命令执行仍是单线程，无需加锁"],
                "a": "因为单机百万级请求下，单线程在「读取网络字节、解析 RESP 协议、写回响应」上吃满 CPU 成了瓶颈。Redis 6.0 让 I/O 线程池并行处理网络读写与协议解析，但**真正操作内存数据结构的命令执行阶段依然严格单线程串行**，因此完全不需要加锁，也依然保持单条命令的原子性。",
            },
            {
                "tier": "三面工程",
                "q": "你的服务需要一口气从 Redis 查 500 个 Issue 的缓存状态，循环 `await redis.get()` 很慢，怎么优化？Pipeline 和 Lua 脚本有什么区别？",
                "keyPoints": ["用 MGET 或 Pipeline 合并成 1 次网络 RTT", "Pipeline 不是原子操作（命令间可能插队）", "Lua 脚本在单线程中作为一个整体原子执行"],
                "a": "循环 500 次 `get` 会浪费 500 次网络往返（RTT），改用 `MGET` 或 **Pipeline** 一次打包发送、一次收齐，耗时可压低一个数量级。注意 **Pipeline 不保证原子性**（打包命令在服务端执行时可能被其他客户端命令穿插），如果需要「先判断再修改」的严格原子性（比如分布式锁解锁或令牌桶限流），必须用 **Lua 脚本**。",
            },
        ],
        "interviewStandard": [
            "Redis 高性能源于「纯内存 + epoll 多路复用 + 零锁单线程执行」，而 Redis 6.0 引入的多线程仅用于并行网络 I/O 读写与 RESP 解析，核心命令执行仍保持单线程无锁原子性。",
            "批量读写用 `MGET`/Pipeline 省 RTT，需要多步强原子逻辑（如删锁验主）用 Lua 脚本，线上严禁 `KEYS *` 等慢命令阻塞主线程。",
        ],
    },

    "4.1.3": {
        "readingMin": 9,
        "intuition": "给 Redis 里的牛奶贴了「3 天过期」标签，Redis 既不能每秒盯紧 1000 万瓶牛奶，也不能彻底不管——所以发明了**「惰性删除 + 限时定期抽样删除」**；真塞满 `maxmemory` 就按 **`maxmemory-policy`**（近似 LRU / 带衰减的 LFU）腾位置，且**缓存和 ARQ 队列必须拆独立 Redis 实例**！",
        "deepSections": [
            {
                "title": "① 过期删除策略（针对设置了 TTL 的 Key）：惰性 + 定期黄金组合",
                "body": "如果一个 Key 的过期时间到了，它并不会在那一毫秒立刻从内存消失！Redis 把过期时间单独存进 `expires` 字典，采用两招配合：",
                "bullets": [
                    "**惰性删除（Lazy）**：平时不管它，**只有下次有人 `GET` 访问它时**，顺手看一眼过期没——过期了就当场删掉返回 `nil`。优点：对 CPU 最友好；缺点：如果冷门过期 Key 再也没人查，就会赖在内存里不走。",
                    "**定期删除（Periodic）**：每隔 100ms（默认 10 次/秒），随机从带过期时间的字典里**抽 20 个 Key** 检查，删掉其中过期的；如果这批里过期比例 > 25%，就继续再抽下一批（并设时间上限如 25ms，绝不把主线程卡死！）。",
                ],
            },
            {
                "title": "② 内存淘汰策略（`maxmemory-policy`）与 LFU 时间衰减原理",
                "body": "当内存撞上 `maxmemory` 上限时，Redis 根据 **`maxmemory-policy`** 决定怎么保命（共 8 种策略，核心掌握 4 种）：",
                "bullets": [
                    "**`noeviction`（默认）**：不淘汰任何数据，新写命令直接报错 **`OOM command not allowed when used memory > 'maxmemory'`**——**ARQ 队列 / 分布式锁实例必须选它，宁可告警也绝不静默丢任务！**",
                    "**`allkeys-lru`（纯缓存常用）**：从所有 Key 按**近似 LRU（最久没被访问）**淘汰，但遇到离线爬虫/大扫表容易把真正热 Key 挤走（缓存污染）。",
                    "**`allkeys-lfu`（热点明显时最强！）**：按**访问频率**淘汰，天然免疫突发冷扫污染！底层把 24-bit 对象头拆成「高 16 位分钟级时间戳 + 低 8 位对数频次计数器」，并按 **`lfu-decay-time`**（默认 1 分钟）随时间衰减频次，**防止历史上火过一次的「老热 Key」永远霸榜占坑**！",
                    "**`volatile-lru` / `volatile-ttl`**：仅从设置了 TTL 的 Key 中淘汰。",
                ],
            },
            {
                "title": "③ 生产架构红线：缓存与 ARQ 队列/分布式锁必须拆「独立 Redis 实例」",
                "body": "Redis 的 `maxmemory` 和 `maxmemory-policy` 是**整个实例全局生效**的（切 `SELECT 1` 独立 DB 根本无法隔离！）。如果 IssueLens 把普通缓存和 ARQ 队列/分布式锁混在同一个实例里：配 `noeviction` 会被缓存写满连累业务全 OOM；配 `allkeys-lru` 又会在内存满时把**正在排队的 ARQ 任务或分布式锁静默淘汰掉**！正确架构是**按职责拆两个独立 Redis 实例**：缓存实例配 `allkeys-lfu`，队列与锁实例配 `noeviction` + 内存告警！另外，Redis 近似 LRU/LFU 不维护全局双向链表，而是每次随机抽 `maxmemory-samples`（默认 5）个键比出最旧/最冷的踢掉，极大省内存。",
            },
        ],
        "codeDiff": {
            "title": "Redis 内存淘汰配置：缓存与队列混用单实例 vs 按职责拆分独立实例",
            "lang": "bash",
            "badTitle": "❌ 翻车配置：缓存与 ARQ 队列共用 1 个实例（无论配 noeviction 还是 allkeys-lru 都翻车）",
            "badCode": "# 单实例混用：DB 0 放缓存，DB 1 放 ARQ 队列\nmaxmemory 256mb\nmaxmemory-policy allkeys-lru  # 缓存写满时，DB 1 里的 ARQ 任务和锁照样被静默淘汰！",
            "badWhy": "`maxmemory-policy` 是实例级全局策略，切不同 DB 无法隔离；混用必然在「OOM 全挂」与「静默丢任务/丢锁」之间两难。",
            "goodTitle": "✅ 生产级配置：缓存实例与队列/锁实例物理隔离",
            "goodCode": "# 实例 1（redis-cache · 纯缓存）：免疫冷扫污染\nmaxmemory 512mb\nmaxmemory-policy allkeys-lfu\nlfu-decay-time 1\n\n# 实例 2（redis-queue · ARQ 队列 + 分布式锁）：严禁静默丢数据\nmaxmemory 256mb\nmaxmemory-policy noeviction",
            "goodWhy": "缓存实例大胆淘汰保命中率，队列/锁实例靠 `noeviction` + 监控告警严守零静默丢失底线。",
        },
        "codeLang": "bash",
        "codeExample": "# 查看当前实例淘汰策略与内存水位\nredis-cli CONFIG GET maxmemory\nredis-cli CONFIG GET maxmemory-policy\nredis-cli INFO memory | grep -E 'used_memory_human|maxmemory_human|evicted_keys'",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis 里一个 Key 的 TTL 到期了，内存会立刻释放吗？它的过期删除策略是怎么工作的？",
                "keyPoints": ["不会立刻释放", "惰性删除(访问时校验删除)", "定期删除(周期随机抽样删除并控时长)", "触顶 maxmemory 后由 maxmemory-policy 兜底"],
                "a": "不会在到期瞬间立刻释放！因为给几千万个 Key 建独立定时器会把 CPU 拖垮。Redis 采用「惰性删除 + 定期删除」组合：平时靠周期性随机抽样清理（每次限时防阻塞主线程），访问某个 Key 时再顺手检查过期做惰性兜底；若内存依然打满，则由 `maxmemory-policy` 内存淘汰策略兜底（`noeviction` 会直接报 `OOM command not allowed`）。",
            },
            {
                "tier": "二面深挖",
                "q": "内存淘汰策略里，LRU 和 LFU 有什么区别？什么业务场景下 LFU 明显优于 LRU？",
                "keyPoints": ["LRU 看最近一次访问时间", "LFU 看历史访问频次(带 lfu-decay-time 时间衰减防老热 Key 霸榜)", "突发扫描/一次性爬虫冷数据会污染 LRU 挤走真热 Key，LFU 免疫"],
                "a": "LRU 只看「多久没被访问」，LFU 看「近期被访问了多少次（底层通过 24-bit 头的分钟时间戳与 `lfu-decay-time` 做时间衰减，防止老热 Key 永久霸榜）」。如果线上突然跑了一个离线扫描任务，把 10 万条冷数据顺序读了一遍，LRU 会误以为这些冷数据最新而把真正的高频热 Key 全挤掉（缓存污染）；而 LFU 因为冷数据频次只有 1，能牢牢保护高频热 Key。",
            },
            {
                "tier": "三面工程",
                "q": "IssueLens 里同时把 Redis 用作了「缓存」和「ARQ 任务队列」，如果共用一个 Redis 实例且配了 `allkeys-lru`，会出什么线上事故？切 `SELECT 1` 独立 DB 能解决吗？",
                "keyPoints": ["内存满时 allkeys-lru 可能把 ARQ 队列里的任务 Key 或分布式锁误淘汰", "maxmemory-policy 是实例级全局生效，切独立 DB 无法隔离", "解法：缓存与队列/锁拆独立 Redis 实例（队列 noeviction，缓存 allkeys-lfu/lru）"],
                "a": "极其危险！一旦缓存把内存打满，`allkeys-lru` 不区分业务，可能把**正在排队的 ARQ 任务 Key 甚至分布式锁 Key 直接淘汰掉**，导致任务静默丢失或锁失效！并且 `maxmemory-policy` 是整个 Redis 实例全局生效，切 `SELECT 1` 根本隔离不了。生产必须拆独立实例：缓存实例配 `allkeys-lfu/lru` 允许淘汰，队列与分布式锁实例配 `noeviction` 并配内存告警。",
            },
        ],
        "interviewStandard": [
            "Redis 靠「惰性删除 + 限时随机定期删除」平衡 CPU 与内存回收，并在触顶 `maxmemory` 时按 `maxmemory-policy`（近似 LRU / 带衰减的 LFU）淘汰兜底。",
            "由于 `maxmemory-policy` 是实例级全局生效（独立 DB 无法隔离），生产架构必须将普通缓存（`allkeys-lfu`）与 ARQ 队列/分布式锁（`noeviction`）拆分为独立 Redis 实例。",
        ],
    },

    "4.1.4": {
        "readingMin": 9,
        "intuition": "Redis 数据全在内存里，一断电全没了！所以它备了两套存盘办法：**RDB 像给整个教室「咔嚓拍一张全景合影」**（恢复极快，但两次拍照之间来的人会丢）；**AOF 像在门口放一本「流水记事本」**（每改一次记一条命令，丢得极少，但记事本会越来越厚）；现代 Redis 直接开启 **`aof-use-rdb-preamble yes` 混合持久化**——底子用合影，尾巴接最新记事本！",
        "deepSections": [
            {
                "title": "① RDB 快照 vs AOF 日志 vs 混合持久化（`aof-use-rdb-preamble yes`）",
                "body": "把三套机制的本质差异与 IssueLens 持久化分级记牢：",
                "bullets": [
                    "**RDB（二进制内存快照）**：执行 **`bgsave`** 时 `fork()` 子进程把全量内存压缩写成紧凑二进制文件 `dump.rdb`。**优点**：文件极小、重启恢复极快、适合冷备；**缺点**：无法实时持久化，宕机可能丢几分钟数据。",
                    "**AOF（追加写命令日志）**：按 `appendfsync` 策略刷盘：**`always`**（每条都刷，最安全但最慢）、**`everysec`**（默认！每秒后台刷一次，最多丢 1 秒数据）、**`no`**（交给 OS）。文件膨胀时用 **`bgrewriteaof`**（同样会 `fork()` 子进程！）重写瘦身。",
                    "**混合持久化（`aof-use-rdb-preamble yes`，生产首选！）**：AOF 重写时，前半段写入紧凑 **RDB 二进制快照**，重写期间新来的写命令以 **AOF 文本**追加在末尾——既有 RDB 秒级重启，又有 AOF 最多丢 1 秒的高安全！",
                    "**IssueLens 分级落地**：纯缓存 Redis 实例可关持久化保极限性能；ARQ 队列实例开启 AOF `everysec` + 混合持久化（同时核心业务真源仍落在 PostgreSQL `triage_jobs`）。",
                ],
            },
            {
                "title": "② 操作系统底层深挖：`fork()` + COW 缺页中断 & 单实例 ≤ 10GB 红线",
                "body": "无论是 `bgsave` 还是 `bgrewriteaof`，都会调用操作系统 `fork()` 创建子进程，底层依靠 **COW（Copy-On-Write，写时复制）** 避免立刻拷贝全部内存：",
                "bullets": [
                    "**COW 精确流程**：`fork()` 时只拷贝父进程的**页表**，并将父子进程共享的物理内存页全部**标为只读**；子进程顺序读物理页落盘，一旦主进程要修改某条数据，就会触发 CPU **缺页中断（Page Fault）**，内核此时才把那一个 4KB 物理页复制出新副本给主进程改，子进程看到的仍是拍照瞬间的原样！",
                    "**为什么单实例严控 ≤ 10GB–16GB？**：① **大页表阻塞主线程**：10GB+ 内存的页表本身就会膨胀到几十 MB，`bgsave`/`bgrewriteaof` 执行 `fork()` 拷贝页表的瞬间会直接阻塞单线程主进程几十到上百毫秒；② **COW 内存翻倍 OOM 风险**：写高峰期大量页触发复制，内存占用最高飙升至 **2 倍**；③ **重启与主从全量同步过慢**：大实例重启加载与主从同步拖垮网卡，超规模应采用 **Redis Cluster 多实例分片**！",
                ],
            },
        ],
        "comparison": {
            "headers": ["对比维度", "RDB 快照", "AOF 日志 (everysec)", "混合持久化 (推荐)"],
            "rows": [
                ["文件格式", "紧凑二进制全量快照", "可读文本写命令流水", "前半 RDB + 后半增量 AOF"],
                ["宕机最多丢多少", "几分钟（两次快照间隔）", "最多约 1 秒", "最多约 1 秒"],
                ["重启恢复速度", "**极快**", "慢（需逐条重放命令）", "**极快**"],
                ["核心注意事项", "`fork` 页表卡顿 + COW 翻倍风险", "文件膨胀需 `bgrewriteaof`", "`aof-use-rdb-preamble yes` 兼取所长"],
            ],
        },
        "codeDiff": {
            "title": "Redis 持久化配置：易丢数/卡顿配置 vs 生产混合持久化标准",
            "lang": "bash",
            "badTitle": "❌ 翻车配置：纯 RDB 丢数窗口大，或 AOF always 把 QPS 拖垮十倍",
            "badCode": "# 反例 A：只开 RDB，宕机直接丢最近 5 分钟 ARQ 排队任务\nsave 300 100\nappendonly no\n\n# 反例 B：每条写命令同步 fsync，磁盘随机 I/O 把 QPS 从 10 万拖成几百\nappendonly yes\nappendfsync always",
            "badWhy": "纯 RDB 丢数窗口过长；`appendfsync always` 每条命令强刷盘直接毁掉 Redis 内存吞吐优势。",
            "goodTitle": "✅ 生产级配置：AOF everysec + 混合持久化（纯缓存实例则直接关持久化）",
            "goodCode": "# ARQ 队列实例推荐配置（最多丢 1 秒 + 秒级重启恢复）\nappendonly yes\nappendfsync everysec\naof-use-rdb-preamble yes\nauto-aof-rewrite-percentage 100\nauto-aof-rewrite-min-size 64mb",
            "goodWhy": "兼顾「最多丢 1 秒」的数据安全与「RDB 二进制打底」的秒级重启速度，并严控单实例内存 ≤ 10GB 避开大页表 `fork` 停顿。",
        },
        "codeLang": "bash",
        "codeExample": "# redis.conf 混合持久化核心配置 + 运行时状态核验\nappendonly yes\nappendfsync everysec\naof-use-rdb-preamble yes\n\n# 排查最近一次 fork() 耗时（微秒），超 50ms 就要警惕单实例过大！\nredis-cli INFO stats | grep latest_fork_usec",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis 的 RDB 和 AOF 持久化各自有什么优缺点？生产环境推荐怎么配？",
                "keyPoints": ["RDB 紧凑恢复快但丢数据多", "AOF everysec 最多丢 1 秒但文件大恢复慢", "生产开启 RDB+AOF 混合持久化(aof-use-rdb-preamble yes)"],
                "a": "RDB 是全量二进制快照，文件小、重启恢复极快，但两次快照之间宕机可能丢失几分钟数据；AOF 记录每条写命令，配 `appendfsync everysec` 最多只丢 1 秒数据，但文件大且重放慢。生产推荐使用 Redis 4.0+ 的**混合持久化**（`aof-use-rdb-preamble yes`），重写时用 RDB 打底、增量用 AOF 追加，兼得快恢复和低丢失。",
            },
            {
                "tier": "二面深挖",
                "q": "执行 `bgsave` 拍快照期间，主进程还在疯狂处理写请求，为什么子进程写出来的 RDB 文件不会串进新数据？底层靠什么机制？",
                "keyPoints": ["fork() 创建子进程共享物理页表并将共享页标为只读", "操作系统写时复制 COW(Copy-On-Write)", "主进程修改某页时触发缺页中断(Page Fault)才复制 4KB 页副本"],
                "a": "靠操作系统的 `fork()` + **写时复制（COW）**机制！`fork` 瞬间父子进程共享同一批物理内存页（标为只读）；子进程顺序读物理页写 RDB，而主进程一旦要修改某条数据，触发**缺页中断（Page Fault）**把对应 4KB 内存页拷贝出一份新副本去改，子进程视野里的旧页纹丝不动，天然保证拍照瞬间的数据一致性。",
            },
            {
                "tier": "三面工程",
                "q": "为什么说单个 Redis 实例内存不要超过 10GB–16GB？跟持久化有什么直接关系？",
                "keyPoints": ["内存越大页表越大，bgsave/bgrewriteaof 调用 fork() 拷贝页表会阻塞主线程几十到上百毫秒", "写高峰期 COW 可能导致内存翻倍触发 OOM", "大实例重启加载与主从全量同步耗时过长，应切 Cluster 分片"],
                "a": "单实例内存过大时，操作系统页表本身就会膨胀到几十 MB，`bgsave`/`bgrewriteaof` 调用 `fork()` 拷贝页表的那一下就会直接阻塞单线程主进程造成线上超时；而且写高峰叠加 COW 极易把机器内存打爆 OOM，主从全量同步也会拖垮网卡。因此工程上更倾向多实例/Cluster 分片，把单实例控制在 10GB 以内。",
            },
        ],
        "interviewStandard": [
            "RDB 快照紧凑恢复快但丢数窗口大，AOF `everysec` 最多丢 1 秒但重放慢，生产默认开启 `aof-use-rdb-preamble yes` 混合持久化兼顾恢复速度与数据安全。",
            "`bgsave`/`bgrewriteaof` 靠 `fork` + COW（只读页触发缺页中断复制）实现边服务边落盘；为防大页表 `fork` 阻塞、COW 内存翻倍与主从全量同步过慢，单实例应控制在 10GB 内并按需做 Cluster 分片。",
        ],
    },

    "4.1.5": {
        "readingMin": 10,
        "intuition": "缓存三兄弟用开奶茶店 10 秒记一辈子：**穿透**是点菜单根本没有的「空气奶茶」（次次直击 DB）；**击穿**是唯一镇店爆款过期，千人同时砸库重建；**雪崩**是整张菜单同秒过期（或 Redis 挂了），全店流量砸垮数据库！双写一致则牢记 **Cache-Aside 先更库再删缓存 + PG WAL 逻辑复制（对比 MySQL Binlog）异步补偿**！",
        "deepSections": [
            {
                "title": "① 穿透 vs 击穿 vs 雪崩：成因与精准防线对照",
                "body": "面试时绝不能把三者混为一谈，每个故障有专属特效药：",
                "bullets": [
                    "**缓存穿透（查根本不存在的 Key，如 `id = -1` 恶意攻击）**：每次缓存未命中、查库也为空，次次打穿 PostgreSQL！**防线**：① 入口参数强校验；② **缓存空对象**（查不到也存短 TTL 如 60s 的空标记）；③ **布隆过滤器（Bloom Filter）**挡在最前面 100% 拦回不存在 ID！",
                    "**缓存击穿（单个超高并发热点 Key 突然过期）**：千人同时发现缓存失效冲向 DB 重建同一条记录！**防线**：① **互斥锁 / `Singleflight` 单飞合并回源**——只放 1 个协程查库回填，其余请求复用结果或短暂等待；② 热点数据设为**逻辑过期**（不设物理 TTL，值里带过期时间戳，发现过期先返回旧值并异步触发 1 个协程刷新）。",
                    "**缓存雪崩（大批 Key 同秒过期，或 Redis 宕机）**：**防线**：① 给 TTL 加**随机抖动（`base_ttl + random(60, 300)`）**打散过期时间；② Redis 搭 **哨兵（Sentinel）/ Cluster** 高可用主从自动切主；③ 本地内存缓存 + 限流熔断降级（异常率超标直接返兜底数据保护数据库）！",
                ],
            },
            {
                "title": "② Cache-Aside（旁路缓存）铁律与删缓存失败的最终一致闭环（PG 主场 + MySQL 对比）",
                "body": "后端一面最高频必答题——为什么推荐**「先更新数据库，再删除缓存」**，以及**第二步删缓存失败怎么办**？",
                "bullets": [
                    "**为什么是“删”缓存而非“更新”缓存？**：写多读少时白算半天没人读（懒加载更省）；且并发写 A 和 B 容易乱序（A 先改库、B 后改库，但 B 先改缓存、A 后改缓存 → 永久脏数据！）。",
                    "**为什么是“先改 DB，再删缓存”，而非“先删缓存，再改 DB”？**：先删缓存后若在改库前插进一个读请求，立刻会把**旧值**重填回缓存造成长期脏读（所谓“延迟双删”靠 `sleep(500ms)` 再删一次，但休眠时长极难精准估算！）。而「先改 DB 再删缓存」撞车概率低几个数量级，再叠合理 TTL 即可兜底。",
                    "**第二步「删缓存因网络抖动失败」的两种可靠补偿**：① **MQ 异步重试**：删缓存失败时发消息进队列指数退避重试直到成功；② **CDC 订阅数据库变更日志（业务零侵入！）**：在 IssueLens 的 **PostgreSQL 16 主场**，可开启 `wal_level = logical`，通过 **PG 逻辑复制（Logical Replication / `pgoutput` + Debezium）** 订阅 WAL 变更异步删缓存；横向对比 **MySQL** 则用 **Canal 订阅 Binlog** 异步删缓存！",
                ],
            },
        ],
        "comparison": {
            "headers": ["缓存故障", "核心特征", "一句话记法", "标准工程防线"],
            "rows": [
                ["缓存穿透", "查**不存在**的 Key", "买菜单没有的菜", "参数校验 + 缓存短 TTL 空值 + 布隆过滤器"],
                ["缓存击穿", "**单个热 Key** 过期", "唯一爆款断货", "互斥锁单飞重建（Singleflight） / 逻辑过期异步刷新"],
                ["缓存雪崩", "**大量 Key 同过期**或 Redis 宕机", "整张菜单同时过期", "TTL 加随机抖动 + 哨兵/Cluster + 限流熔断"],
            ],
        },
        "codeDiff": {
            "title": "Cache-Aside 双写一致：先删缓存再更 DB（脏数据！）vs 先更 DB 再删缓存 + 异步补偿",
            "lang": "python",
            "badTitle": "❌ 翻车写法：先删缓存再更新 PostgreSQL（并发读立刻把旧值填回缓存！）",
            "badCode": "async def update_issue_bad(redis, db, issue_id: int, title: str):\n    await redis.delete(f'issue:{issue_id}')       # 1. 先删缓存\n    # <-- 并发读 B 在此刻未命中缓存，立刻查 DB 拿到旧 title 重新写回 Redis!\n    await db.update_title(issue_id, title)        # 2. 后更 DB -> 缓存永久脏数据!",
            "badWhy": "删缓存与改库之间的毫秒窗口极易被高并发读请求击穿，把旧数据重新写回缓存直到 TTL 过期。",
            "goodTitle": "✅ 生产级写法：先更 PostgreSQL 再删缓存 + 随机 TTL + PG 逻辑复制/MQ 兜底",
            "goodCode": "async def update_issue_safe(redis, db, mq, issue_id: int, title: str):\n    await db.update_title(issue_id, title)        # 1. 先原子更新 PostgreSQL\n    try:\n        await redis.delete(f'issue:{issue_id}')   # 2. 再删除缓存\n    except Exception:\n        # 3. 删缓存网络抖动失败 -> 丢入异步重试队列（或由 PG Logical Replication/Debezium 异步删）\n        await mq.enqueue_delete_cache(f'issue:{issue_id}')",
            "goodWhy": "先更 DB 再删缓存将并发脏读窗口压缩至极低，结合随机 TTL 与 PG WAL 逻辑复制/MQ 异步补偿实现最终一致。",
        },
        "codeLang": "python",
        "codeExample": "import json, random\n\nasync def get_issue_cached(redis, db, issue_id: int):\n    key = f'issue:{issue_id}'\n    raw = await redis.get(key)\n    if raw is not None:\n        return None if raw == '__NULL__' else json.loads(raw)\n    row = await db.get_issue(issue_id)\n    if row is None:\n        await redis.set(key, '__NULL__', ex=60)  # 短空值防穿透\n        return None\n    await redis.set(key, json.dumps(row), ex=3600 + random.randint(0, 300))  # 随机抖动防雪崩\n    return row",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "缓存穿透、缓存击穿和缓存雪崩分别是什么？怎么一一防范？",
                "keyPoints": ["穿透=查不存在(空值+布隆)", "击穿=单热Key过期(互斥锁/Singleflight/逻辑过期)", "雪崩=大面积过期或宕机(随机TTL+哨兵/Cluster+熔断)"],
                "a": "穿透是高频查询不存在的数据，用入口校验、短 TTL 缓存空对象和布隆过滤器拦截；击穿是单个超级热 Key 过期引发并发回源，用互斥锁/Singleflight（只放一人重建）或逻辑过期异步刷新解决；雪崩是大批 Key 同时过期或 Redis 故障，用基础 TTL + 随机抖动打散、哨兵/Cluster 高可用与熔断降级兜底。",
            },
            {
                "tier": "二面深挖",
                "q": "Cache-Aside 模式下，为什么推荐「先更新数据库，再删除缓存」，而不是「先删缓存再更新库」或「直接更新缓存」？",
                "keyPoints": ["不直接更新缓存：避免并发写乱序脏数据与冷数据白算", "先删缓存再改库：中间读请求极易把旧值重填进缓存", "先改库再删缓存并发撞车窗口极小，再加 TTL 兜底"],
                "a": "不用「更新缓存」是因为两次并发写容易出现 DB 顺序和缓存顺序相反造成永久脏数据，且冷数据白算。不用「先删缓存再改库」是因为删完缓存到写完库之间只要插进一个读请求，就会把旧值重新加载回缓存。而「先更新 DB 再删缓存」只有在缓存刚好失效、且一次读库回写比整次写库还慢的极极端时序下才可能脏，加上合理 TTL 即可兜底。",
            },
            {
                "tier": "三面工程",
                "q": "如果「先更新数据库，再删除缓存」的第二步——删缓存——因为网络抖动失败了，缓存里留着旧数据怎么办？",
                "keyPoints": ["方案1：消息队列异步退避重试删缓存", "方案2：订阅 PG WAL 逻辑复制(pgoutput+Debezium) 或 MySQL Binlog(Canal) 异步删缓存", "解耦业务代码且保证最终一致"],
                "a": "核心原则是把「删缓存」做成**可靠重试的最终一致**：轻量方案是在异常时发一条异步消息到队列做退避重试直到成功；更优雅的业务零侵入方案是走 CDC——在 IssueLens 的 PostgreSQL 16 栈中开启 `wal_level=logical`，用 **Debezium 订阅 PG WAL 逻辑复制**异步删对应 Redis Key（横向对比 MySQL 则用 **Canal 订阅 Binlog**），失败自动重试直到删除成功。",
            },
        ],
        "interviewStandard": [
            "穿透防不存在（布隆+短空值）、击穿防单热点（互斥锁/Singleflight/逻辑过期）、雪崩防集体失效（随机 TTL+高可用+熔断降级）。",
            "缓存双写遵循 Cache-Aside「先更 PostgreSQL 再删缓存」加随机 TTL 兜底；删缓存失败通过 MQ 异步退避重试或订阅 PG WAL 逻辑复制（对比 MySQL Canal/Binlog）保障最终一致。",
        ],
    },

    "4.1.6": {
        "readingMin": 9,
        "intuition": "这节专攻大厂二面加分三件套：**跳表**就像给慢车加几层「高铁快线」实现 O(log N) 跳跃查找；**布隆过滤器**像一张用几个比特位打孔的「门卫黑名单」，说“不在”就 100% 绝不在；**LLM 语义缓存**则是用向量相似度拦住“换种问法但意思一样”的重复大模型调用，直接把延迟从 5 秒打到 30 毫秒！",
        "tinyExample": "• **跳表**：100 万元素层高约 $\\log_4(10^6) \\approx 10$ 层，查 `ZRANGE` 定位起点后沿底层双向链表顺扫！\n• **布隆过滤器**：说「不存在」→ **100% 绝不存在**；说「存在」→ 极低误判率（如 1%）。\n• **LLM Semantic Cache**：L1 Redis 指纹精确缓存（`<1ms`）→ L2 向量语义缓存（必须先按 `repo_id`/租户前置过滤 + 阈值 `≥ 0.96` + 版本号硬校验）！",
        "deepSections": [
            {
                "title": "① Redis ZSet 为什么用「跳表（SkipList）」而不用红黑树或 B+Tree？",
                "body": "Redis 作者 Antirez 亲自回答过这个经典问题，3 个硬理由记牢：",
                "bullets": [
                    "**范围查询天然顺滑**：ZSet 天天执行 `ZRANGEBYSCORE`（取某分数区间），跳表最底层本身就是一条**双向有序链表**，定位起点后往右顺着指针一路扫就行；红黑树做范围查找还得做复杂的中序遍历回溯！",
                    "**实现极简 + 内存可控**：红黑树插入删除要写一大堆左旋/右旋变色代码极易出 Bug；跳表只需抛硬币随机决定新节点层高，几十行搞定，且调节概率 `p=0.25` 就能让每个节点平均只占 **1.33 个指针**（比红黑树每节点固定 2 个左右子指针还省内存！）。",
                    "**为何不用 B+Tree？**：B+Tree 是为了**减少磁盘页 I/O** 才把单节点做得极大；Redis 是**纯内存**的，没有磁盘寻道烦恼，无需 B+Tree 的页分裂与合并复杂度。",
                ],
            },
            {
                "title": "② 布隆过滤器（Bloom Filter）：省下 99% 内存的「防穿透门卫」",
                "body": "它本质是一个超长二进制 `0/1` 位数组 + `k` 个独立哈希函数：存元素时，把 `k` 个哈希算出的位置都置 `1`；查元素时，如果**有任意 1 位是 `0`，说明它 100% 绝对不存在**！如果全是 `1`，则「大概率存在」（可能有极小误判率，因为别的词可能恰好凑齐了这几位）。**重要限制：标准布隆过滤器不支持直接删除**（把某位改回 `0` 会误伤别人破坏零漏报！支持删除需改用计数布隆过滤器 Counting BF，或工程上更常用的**双缓冲定期重建**：后台全量构建新过滤器，建好后原子切换指针并释放旧过滤器！）。",
            },
            {
                "title": "③ 传统 Redis 精确缓存 vs LLM Semantic Cache（语义缓存）安全治理",
                "body": "在 AI Agent 项目里，缓存要分两层搭才既省钱又不翻车：",
                "bullets": [
                    "**L1 精确缓存（Redis String / 请求指纹 `sha256`）**：耗时 `< 1ms`。拦截完全一模一样的重复提交或重试请求，零误差。",
                    "**L2 语义缓存（Embedding + 向量相似度，严卡阈值 `≥ 0.96`）**：耗时 `~20ms`。拦截换了措辞但本质完全相同的查询。但线上有**两大高危杀手**必须硬防御：① **跨租户/跨仓隐私泄露**——向量检索前必须按 **`tenant_id` / `repo_id` / 权限做前置过滤（Pre-filtering）**，绝不能把 A 仓库私有回答返回给 B 仓库！② **版本号/否定词陷阱**——「Pydantic `v2.14.3` 报错」和「`v2.14.4` 报错」、或「开启 strict 模式」与「**未**开启 strict 模式」余弦相似度往往高达 `0.94+`，但答案截然相反！因此阈值必须严卡 **`≥ 0.96`**，且必须**拼接结构化元数据（`repo_id`、`pydantic_version`、否定词/模式开关）做精确硬校验**！",
                ],
            },
        ],
        "codeDiff": {
            "title": "LLM Semantic Cache：裸向量低阈值（越权泄露+版本串台）vs 多租户前置过滤 + 高阈值硬校验",
            "lang": "python",
            "badTitle": "❌ 翻车写法：无租户/仓库过滤 + 阈值 0.82 过松（跨用户泄密 + v2.14.3/v2.14.4 串台！）",
            "badCode": "async def check_semantic_cache_bad(vec_db, query_emb):\n    # 坑1：没传 repo_id / tenant_id 过滤 -> 私有仓库历史答案直接泄给陌生用户！\n    # 坑2：0.82 阈值太低且没校验版本号 -> v2.14.3 命中 v2.14.4 的过期结论！\n    hit = await vec_db.search(query_emb, top_k=1)\n    if hit and hit[0].cosine_sim >= 0.82:\n        return hit[0].cached_answer\n    return None",
            "badWhy": "缺乏多租户隔离会引发严重隐私安全事故；代码报错和版本号高度敏感，0.82 阈值极易张冠李戴。",
            "goodTitle": "✅ 生产级写法：L1 精确指纹 + L2 租户/仓库/版本强过滤 + 阈值 ≥ 0.96",
            "goodCode": "async def check_semantic_cache_safe(vec_db, query_emb, *, repo_id: int, version: str | None):\n    # 1. 强制多租户与结构化元数据前置过滤（Pre-filtering）\n    hits = await vec_db.search(\n        query_emb,\n        filters={'repo_id': repo_id, 'pydantic_version': version or 'any'},\n        top_k=1,\n    )\n    # 2. 宁高勿低的相似度门槛（>= 0.96）防否定词与细节偏移误命中\n    if hits and hits[0].cosine_sim >= 0.96:\n        return hits[0].cached_answer\n    return None",
            "goodWhy": "先按 `repo_id`/租户与版本号硬隔离，再以 `≥ 0.96` 高门槛兜底，既省 90% LLM 成本又守住隐私与准确性底线。",
        },
        "codeLang": "python",
        "codeExample": "# L1 精确指纹 (<1ms) + L2 多租户安全语义缓存 (~20ms)\nfp_key = f'triage:l1:{repo_id}:{sha256(norm_text)}'\nif cached := await redis.get(fp_key):\n    return json.loads(cached)\nif sem_hit := await check_semantic_cache_safe(vec_db, q_emb, repo_id=repo_id, version=ver):\n    return sem_hit",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis ZSet 为什么选用「跳表（SkipList）」而不是红黑树或 B+Tree？",
                "keyPoints": ["范围查询(ZRANGE)底层双向链表顺序扫描极快", "实现简单无复杂旋转调平衡", "p=0.25 时平均指针数少于红黑树", "纯内存无磁盘页 IO 无需 B+Tree"],
                "a": "核心原因有四：① ZSet 高频执行范围查询，跳表底层有序链表定位起点后直接顺序遍历，比红黑树中序回溯更简单高效；② 跳表靠随机层高平衡，无需红黑树复杂的左右旋；③ 调节晋升概率 `p=0.25` 后，平均指针开销比红黑树更低；④ Redis 纯内存运行，无需为磁盘页 I/O 设计的 B+Tree。",
            },
            {
                "tier": "二面深挖",
                "q": "布隆过滤器有什么核心特性（会不会漏报？会不会误报？）为什么标准布隆过滤器不能直接做删除操作？",
                "keyPoints": ["说不存在 100% 绝不存在(零漏报)", "说存在有极小误判率", "多个键共享同一比特位，清零会误删其他键导致漏报", "可用计数布隆过滤器或双缓冲定期重建化解"],
                "a": "布隆过滤器保证「说不存在就 **100% 不存在**」，但「说存在可能有极低概率误判」。不能直接删除是因为不同元素的哈希位会重叠，把某一位从 `1` 改回 `0` 会把其他恰好也映射到该位的真实元素误伤成“不存在”，破坏零漏报底线。支持删除需用计数布隆过滤器（Counting BF）或**双缓冲定期重建**。",
            },
            {
                "tier": "三面工程",
                "q": "在你的 IssueLens AI Agent 项目里，传统 Redis 精确缓存和 LLM 语义缓存（Semantic Cache）分别放在哪一层？语义缓存有什么风险？",
                "keyPoints": ["L1 放入口 Redis 指纹精确缓存(<1ms)", "L2 放向量相似度语义缓存(~20ms)", "风险：缺租户/repo_id 前置过滤会隐私泄露，版本号/否定词不同易答非所问", "治理：前置过滤 + 严卡阈值(>=0.96) + 拼接结构化版本号硬校验"],
                "a": "L1 放 API 入口用 Redis `sha256` 请求指纹精确去重（`<1ms` 零误差）；L2 放检索/Agent 之前，通过 Embedding 检索高相似度历史问答。语义缓存两大高危风险是① 没做多租户/`repo_id` 前置过滤导致跨用户隐私泄露；② 两句话语序极像但**版本号或否定词不同**（如 `v2.9` vs `v2.14`），因此必须强制前置过滤 + 严卡阈值（`>= 0.96`）+ 叠加版本号等结构化字段硬校验。",
            },
        ],
        "interviewStandard": [
            "Redis ZSet 选跳表是因为范围查询天然顺滑、实现简洁且纯内存下内存开销可控；布隆过滤器以极小空间保证「说不存在就 100% 不存在」，适合前置防穿透（双缓冲定期重建化解删除限制）。",
            "在 AI 应用中采用「L1 Redis 指纹精确缓存 + L2 多租户前置过滤 + 高阈值（≥0.96）+ 版本号硬校验的语义缓存」双层架构，兼顾毫秒级命中与防越权/防张冠李戴。",
        ],
    },

    # ==================== W04: ASYNC / ARQ / SSE ====================
    "4.2.0": {
        "readingMin": 10,
        "intuition": "`asyncio` 就像一个手速飞快的单人茶馆老板：烧水（等网络/查数据库/调 LLM）时不用干站在水壶前傻看，而是贴个 `await` 纸条立刻转身给下一桌客人倒茶！但如果他在烧水时突然跑去埋头算 10 秒钟数学题或用了同步 `time.sleep(5)`，整个茶馆 1000 桌客人都得干坐着等他——这就是**阻塞事件循环**！",
        "deepSections": [
            {
                "title": "① 协程（Coroutine）、事件循环（Event Loop）与 GIL 边界",
                "body": "别被高大上的词唬住，拆成 4 句大白话：",
                "bullets": [
                    "**事件循环（Event Loop）**：单线程里永不停歇的「总调度台」，盯着 `epoll` 看哪个网络请求或数据库查询回来了，就唤醒对应协程继续往下跑。",
                    "**`async def`（协程函数）**：调用它不会立刻跑完，而是返回一个可暂停、可恢复的协程对象。",
                    "**`await`（主动交出控制权！）**：意思是「我这步在等外部 I/O（如查 PG、调 GitHub/LLM），**先挂起我自己，请调度台马上切去服务别的请求！** 等数据回来了再从下一行接着跑！」",
                    "**Python 有 GIL 为什么 `asyncio` 依然高并发？**：**GIL（全局解释器锁）**只限制多线程并行执行纯 Python CPU 字节码；而 Web / AI Agent 服务 95% 时间都在等网络/DB/LLM 等外部 I/O。`asyncio` 在**单线程**内用 `epoll + await` 协作切换协程，既无线程上下文切换与栈开销，又彻底避开了多线程 GIL 争抢！",
                ],
            },
            {
                "title": "② FastAPI 里 `async def` 严禁写同步阻塞代码！（新手头号事故！）",
                "body": "在 `async def` 路由里，只要你写了一行 **`requests.get()`**、**`time.sleep(2)`**、**同步 `psycopg2` 查库**、或**大段纯 Python CPU 计算**，由于它没有 `await` 让出控制权，**整条单线程 Event Loop 会彻底冰冻**，哪怕另外 500 个请求只是查个健康检查 `/health` 也会跟着一起卡死！",
                "bullets": [
                    "**铁律 1（换异步库）**：网络用 `httpx.AsyncClient`，数据库用 `asyncpg` / `SQLAlchemy AsyncSession`，Redis 用 `redis.asyncio`，休眠用 `await asyncio.sleep()`。",
                    "**铁律 2（同步 I/O vs 纯 Python CPU 卸载边界！）**：如果第三方 SDK 只有同步阻塞 I/O（或底层释放 GIL 的 C/Rust 扩展如 `numpy`/`tiktoken`），用 **`await asyncio.to_thread(sync_fn, ...)`** 扔进线程池；但如果是**纯 Python 重 CPU 计算**（受 GIL 限制，扔进线程池仍抢同一把 GIL！），必须用 **`ProcessPoolExecutor` 多进程池**或直接甩给独立 **ARQ Worker** 进程！",
                    "**铁律 3（FastAPI `def` vs `async def` 底层差异！）**：在 FastAPI 里写普通 **`def route()`**（不加 `async`），FastAPI 会自动把它扔进 AnyIO 线程池（默认 40 线程）跑，不会卡主事件循环；而写了 **`async def route()`**，FastAPI 相信你绝不阻塞，**直接在主事件循环线程上裸跑**！所以「里面有同步阻塞库却偏偏加了 `async def`」反而比不加 `async` 慢 40 倍！",
                ],
            },
            {
                "title": "③ 并发加速神器：`asyncio.gather` + `asyncio.Semaphore` + `TaskGroup` 护栏",
                "body": "三路混合检索（FTS + `pg_trgm` + `pgvector`）如果串行 `await` 3 次要 30ms；用 `await asyncio.gather(t1, t2, t3)` 并发跑只要 12ms！但绝不能无脑 `gather(*1000_tasks)`——瞬间就会打爆本机 `httpx` 连接池、耗尽系统文件描述符（`fd`），并直接触发上游 API **`429 Too Many Requests`** 限流！生产必须配齐三件套：",
                "bullets": [
                    "**并发度限流**：套一层 **`sem = asyncio.Semaphore(10)`**，控制同一刻最多只有 10 个在途请求。",
                    "**单任务独立超时**：每个子协程外包 **`asyncio.wait_for(coro, timeout=10.0)`**，防止某一条慢请求把整批拖死。",
                    "**异常收口（`return_exceptions=True` vs `asyncio.TaskGroup`）**：允许部分子任务失败降级（如批量拉取 100 条 Issue）时用 `asyncio.gather(..., return_exceptions=True)` 逐个检查结果；要求「只要一个失败就立刻取消同组其余任务」的结构化并发场景，用 Python 3.11+ 的 **`async with asyncio.TaskGroup() as tg:`**！",
                ],
            },
        ],
        "codeDiff": {
            "title": "无界 gather + 同步阻塞 I/O 冻死事件循环 vs Semaphore + wait_for + return_exceptions",
            "lang": "python",
            "badTitle": "❌ 翻车写法：async def 里用 requests + 裸 gather 1000 个任务",
            "badCode": "@app.post('/sync')\nasync def sync_bad(urls: list[str]):\n    # 坑1：同步 requests 直接冻死整个 FastAPI Event Loop！\n    # 坑2：裸 gather 1000 个任务打爆连接池/fd 与上游 429 限流！\n    return await asyncio.gather(*(fetch_one(u) for u in urls))",
            "badWhy": "同步 I/O 阻塞单线程事件循环拖垮全站 `/health`；无界并发瞬间耗尽 fd/连接池并引发上游 429 雪崩。",
            "goodTitle": "✅ 生产级写法：httpx.AsyncClient + Semaphore 控并发 + wait_for 超时 + return_exceptions",
            "goodCode": "sem = asyncio.Semaphore(10)\n\nasync def fetch_safe(client: httpx.AsyncClient, url: str):\n    async with sem:\n        return await asyncio.wait_for(client.get(url), timeout=10.0)\n\nresults = await asyncio.gather(\n    *(fetch_safe(client, u) for u in urls),\n    return_exceptions=True,\n)",
            "goodWhy": "全程非阻塞异步 I/O，Semaphore 控死并发上限，单任务超时不拖垮全局，异常可精准捕获与降级。",
        },
        "codeLang": "python",
        "codeExample": "# Python 3.11+ 结构化并发（任一子路失败自动取消同组）\nasync with asyncio.TaskGroup() as tg:\n    t_fts = tg.create_task(search_fts(db, q))\n    t_trgm = tg.create_task(search_trgm(db, q))\n    t_vec = tg.create_task(search_vector(db, q))\nfused = rrf_fuse([t_fts.result(), t_trgm.result(), t_vec.result()])",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Python 有 GIL（全局解释器锁），为什么 FastAPI 配合 `asyncio` 依然能跑出极高的高并发吞吐？",
                "keyPoints": ["GIL 只限制多线程并行跑 CPU 字节码", "Web/Agent 服务 95% 时间在等网络/DB/LLM 等 I/O", "asyncio 在单线程内靠 epoll+await 切换协程，零线程切换且完美避开 GIL 争抢"],
                "a": "GIL 只影响 CPU 密集型多线程并行计算，而后端和 AI Agent 接口绝大部分时间都在等外部 I/O（数据库、Redis、大模型 HTTP 流）。`asyncio` 在单个线程里利用 `epoll` 和 `await` 协作式调度：一个请求等 I/O 时立刻切去处理别的请求，既不触发多线程 GIL 争抢，又省掉了线程切换和栈内存开销，单进程就能稳扛数千并发 I/O。",
            },
            {
                "tier": "二面深挖",
                "q": "FastAPI 里定义 `def route()` 和 `async def route()` 有什么底层调度区别？如果在 `async def` 里误用了 `requests.get()` 会怎样？",
                "keyPoints": ["def 路由会被 FastAPI 自动放进线程池运行", "async def 路由直接在主事件循环线程运行", "async def 里跑同步阻塞 IO 会把整个事件循环卡死，拖垮全站所有请求"],
                "a": "FastAPI 对普通 `def` 路由会自动调度到内置线程池（默认上限 40）执行，而对 `async def` 路由则直接在主事件循环线程中执行。如果在 `async def` 中误用了 `requests.get()` 或 `time.sleep()` 等同步阻塞调用，整个事件循环会被彻底冻住，期间连 `/health` 探针都无法响应！必须换异步库（`httpx`）或包一层 `await asyncio.to_thread(...)`（纯 Python CPU 密集任务则用 `ProcessPoolExecutor` 或独立 Worker 进程）。",
            },
            {
                "tier": "三面工程",
                "q": "批量并发调用外部 API 时，直接 `asyncio.gather(*1000_tasks)` 会有什么隐患？怎么写更稳健？",
                "keyPoints": ["瞬间打爆本机连接池/fd 与上游 429 限流", "用 asyncio.Semaphore 控制最大并发度", "加 return_exceptions=True 或 TaskGroup 管控异常与超时"],
                "a": "无限制 `gather` 1000 个任务会瞬间打爆本机 `httpx` 连接池、耗尽 fd，并直接触发上游 API 限流（429）或内存暴涨。稳健写法是：用 `asyncio.Semaphore(max_concurrency)` 限制在途并发数，每个子任务加 `asyncio.wait_for(..., timeout=...)` 独立超时，并配 `return_exceptions=True`（或按需用 `asyncio.TaskGroup`）确保单个失败不会静默丢失或失控。",
            },
        ],
        "interviewStandard": [
            "后端与 AI Agent 属于典型 I/O 密集型场景，`asyncio` 在单线程事件循环中用 `await` 挂起等待 I/O 的协程，完美绕开 GIL 瓶颈与线程切换开销。",
            "在 FastAPI 中严守铁律：`async def` 路由内绝不出现任何同步阻塞调用（阻塞 I/O 用 `asyncio.to_thread`，纯 Python 重计算用 `ProcessPoolExecutor`/独立 Worker），批量并发必加 `Semaphore` 与超时护栏。",
        ],
    },

    "4.2.1": {
        "readingMin": 7,
        "intuition": "用户在网页点「开始 AI 深度分诊」，后面要查数据库 + 调大模型跑 15 秒。如果你让 HTTP 接口一直干等 15 秒才返回，就像去医院拍 CT 非要护士把你堵在挂号窗口站 15 分钟——后面排队的 100 个病人全堵死了！正确做法是：**挂号窗口 20ms 立刻发你一张「排队号 `job_id`（HTTP 202）」**，检查室（Worker）在后台慢慢做，你拿着号去大屏（SSE/轮询）看进度！",
        "deepSections": [
            {
                "title": "① 为什么长耗时 AI 任务绝不能在 HTTP 请求里同步硬等？4 大硬伤！",
                "body": "把同步接口硬跑 15–30 秒 Agent 推理上线，不出一天就会爆出 4 个经典事故：",
                "bullets": [
                    "**网关与浏览器强掐连接（`504 Gateway Timeout`）**：Caddy/Nginx、Cloudflare、移动网络通常 30–60 秒强制断连，客户端报错以为失败了、狂点重试，结果后端其实还在偷偷烧你的 LLM Token！",
                    "**占死 Web Worker 吞吐骤降**：FastAPI 网关连接槽位被几十个长耗时大模型请求占满，连普通 5ms 的列表查询接口都跟着一起排队超时。",
                    "**无法断点观测与精准重试**：同步请求一旦中途断网，之前跑了 3 步的结果全丢，前端只能干盯着转圈，也不知道卡在检索还是卡在 LLM。",
                    "**突发流量削峰能力为零**：突然涌进 200 个分诊请求，同步模式直接 200 并发把上游 LLM API 干到 429 崩溃；异步队列可以把流量温柔地留在 Redis 里，Worker 按稳定速率匀速消费！",
                ],
            },
            {
                "title": "② 异步解耦的标准 3 步交互协议（面试标准答案！）",
                "body": "① **提交（`POST /api/v1/triage`）**：校验参数 + 算请求指纹去重 + 在 PostgreSQL `triage_jobs` 表创建 `pending` 记录 + 推 `job_id` 进 Redis/ARQ 队列 → **50ms 内立刻返回 `HTTP 202 Accepted`**，响应体至少包含 `job_id`、初始 `status: \"pending\"` 以及进度地址 **`stream_url`**（SSE）与 **`poll_url`**（轮询兜底）；如果请求指纹命中已有任务，同样返回 **`202`** 并直接**幂等复用原 `job_id`**！② **后台执行（ARQ Worker）**：独立进程消费队列、驱动显式状态机、写 `agent_traces`；③ **断网/刷新无感恢复**：因为任务真源持久化在 PostgreSQL **`triage_jobs`** 表（不依赖临时 HTTP 连接），前端把 `job_id` 存在 URL 参数或本地存储里——用户刷新或重连后，**已完成任务直接查库返回最终 JSON 快照，进行中任务则无缝接续 SSE 实时流**！",
            },
        ],
        "codeDiff": {
            "title": "HTTP 路由内同步硬等 20s Agent vs 50ms 返回 HTTP 202 + job_id 异步解耦",
            "lang": "python",
            "badTitle": "❌ 翻车写法：在 POST 接口里同步等 LLM 跑完再返回 200",
            "badCode": "@router.post('/api/v1/triage')\nasync def triage_sync_bad(req: TriageRequest, db: AsyncSession = Depends(get_db)):\n    # 坑：耗时 18s，网关 504 超时后前端狂重试，重复烧 3 份 Token！\n    result = await run_full_agent_pipeline(db, req)\n    return result",
            "badWhy": "易触发代理/移动网络 504 超时、占满 Web 并发槽位、且无法展示分步进度或断网恢复。",
            "goodTitle": "✅ 生产级写法：指纹幂等 + 写 PG pending + ARQ 入队 + 立刻返回 202 Accepted",
            "goodCode": "@router.post('/api/v1/triage', status_code=202)\nasync def submit_triage(req: TriageRequest, db: AsyncSession = Depends(get_db), arq=Depends(get_arq)):\n    job_id, created = await create_or_reuse_triage_job(db, req)\n    if created:\n        await arq.enqueue_job('run_triage_job', job_id)\n    return JSONResponse(\n        status_code=202,\n        content={\n            'job_id': job_id,\n            'status': 'pending',\n            'stream_url': f'/api/v1/jobs/{job_id}/stream',\n            'poll_url': f'/api/v1/jobs/{job_id}',\n        },\n    )",
            "goodWhy": "50ms 内秒回 202 释放 Web 槽位，重复提交自动幂等复用原 job_id，前端刷新后凭 PG 状态无缝恢复。",
        },
        "codeLang": "python",
        "codeExample": "# 断网/刷新恢复端点：已完成直接返 PG 快照，进行中由前端接续 stream_url\n@router.get('/api/v1/jobs/{job_id}')\nasync def get_job_snapshot(job_id: str, db: AsyncSession = Depends(get_db)):\n    job = await db.get(TriageJob, job_id)\n    if not job:\n        raise HTTPException(status_code=404, detail='job_not_found')\n    return {'job_id': job.id, 'status': job.status, 'result': job.result_json}",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "为什么 AI Agent 分诊这类 10–30 秒的长耗时任务必须做成异步，而不能直接在 FastAPI 接口里同步等待返回？",
                "keyPoints": ["防网关/代理 504 超时导致客户端盲目重试烧 Token", "避免占满 Web 连接拖垮轻接口", "队列削峰填谷防打爆上游 LLM 限流", "支持状态追踪与失败局部重试"],
                "a": "四个核心原因：① 防止 Nginx/Caddy 网关或弱网超时（504）导致用户重复提交白烧 Token；② 解放 Web 进程，避免慢请求拖垮普通查询接口；③ 队列起到削峰填谷作用，Worker 按可控并发匀速调 LLM 防 429；④ 任务落库有独立 `job_id`，支持实时进度推送、幂等去重与故障重试。",
            },
            {
                "tier": "二面深挖",
                "q": "异步接口提交任务后应该返回什么 HTTP 状态码？返回体里至少包含哪些关键字段？",
                "keyPoints": ["返回 202 Accepted 而非 200", "包含 job_id、初始 status(pending)、状态查询 URL / SSE 流地址", "幂等命中时复用原 job_id"],
                "a": "按 REST 规范应返回 **`202 Accepted`**（表示已受理正在后台处理，而非已完成），响应体返回 `job_id`、`status: 'pending'` 以及进度订阅地址（如 `stream_url` / `poll_url`）。如果请求指纹命中已存在的同款任务，同样返回 202 并直接复用原 `job_id` 实现幂等合并。",
            },
            {
                "tier": "三面工程",
                "q": "把长任务改成异步后，客户端提交成功后如果立刻刷掉页面或断网重连，怎么保证用户还能无缝看到结果且不丢进度？",
                "keyPoints": ["任务状态与最终结果持久化在 PostgreSQL", "前端 URL 或本地存 job_id 重连重新订阅", "已完成任务直接查库返回快照，进行中任务接续 SSE 流"],
                "a": "因为任务的真源状态持久化在 PostgreSQL `triage_jobs` 表里，不依赖那条临时的 HTTP 连接。用户刷新或重连时带上 `job_id`：如果任务已完成，接口直接从数据库返回最终 JSON 结果；如果还在跑，则从当前状态继续接上 SSE 进度流。",
            },
        ],
        "interviewStandard": [
            "长耗时 AI 分诊必须通过「`POST` 50ms 返 `202 + job_id` → Redis/ARQ 队列削峰 → 独立 Worker 执行 → SSE 推进度」异步解耦，彻底避免 504 超时、Web 阻塞与上游限流雪崩。",
            "任务状态与结果统一持久化在数据库，配合请求指纹去重，确保断网刷新或重复点击都能无缝复用同一任务结果。",
        ],
    },

    "4.2.2": {
        "readingMin": 8,
        "intuition": "如果 FastAPI 是餐馆前台，**ARQ Worker** 就是独立一间房间的「全异步后厨」——它们之间只靠一块公共叫号黑板（Redis）传单子：前台写下 `job_id` 扭头继续接待下一位，后厨 Worker 原生跑在 Python `asyncio` 上，一个进程就能同时炒 10 锅 AI 分诊菜，而且后厨重启完全不影响前台营业！",
        "deepSections": [
            {
                "title": "① 为什么选 ARQ 而不是 FastAPI `BackgroundTasks` 或老牌 Celery？",
                "body": "三者定位完全不同：FastAPI 自带的 **`BackgroundTasks`** 挂在 Web 同进程内存里——进程重启任务全丢、无失败重试、无法独立扩容，只适合发通知/写审计等极轻操作；**Celery** 是同步时代王者，但天生不原生支持 `async/await`（在 Celery 里调异步 `SQLAlchemy/httpx` 得手动折腾事件循环，坑极多！）。**ARQ** 专为 Python `asyncio` + Redis 打造：",
                "bullets": [
                    "**全链路原生 `async/await`**：Web 端用 `create_pool(RedisSettings(...))` 入队，Worker 端通过 **`WorkerSettings`** 直接复用 `service/` 里的异步混合检索、异步 PG 连接池和 `httpx.AsyncClient`！",
                    "**生命周期与连接池核算**：在 `on_startup(ctx)` 一次性创建 DB/HTTP 连接池存入 `ctx` 共享，在 `on_shutdown(ctx)` 中统一 `await engine.dispose()` 与 `await client.aclose()`。**容量铁律**：`PostgreSQL max_connections > (Web 进程数 + Worker 进程数) × 单池上限`，绝不每次任务新建连接！",
                    "**并发护栏、重试与优雅停机**：在 `WorkerSettings` 一行配齐 `max_jobs=10`、`job_timeout=60`、`max_tries=3` 及延迟重试 **`raise Retry(defer=attempt * 5)`**；发版收到 `SIGTERM` 时停止拉新任务并等在途任务落库——Docker Compose 必须配置 **`stop_grace_period` 略大于 `job_timeout`**（如 75s > 60s），防止容器引擎超时提前发 **`SIGKILL`** 腰斩在途任务！",
                ],
            },
            {
                "title": "② 工程必防的两个大坑：只传 `job_id` 别传大对象 & Worker 幂等消费",
                "body": "① **队列消息瘦身铁律**：往 Redis 塞任务参数时，**只传一个几十字节的 `job_id`**，绝不要把几十 KB 的 Issue 全文和评论塞进 Redis 队列！Worker 拿到 `job_id` 后去 PostgreSQL 读最新数据即可（Web 端也支持 `GET /api/v1/jobs/{job_id}` 查状态），省内存且防数据过期。② **At-Least-Once 至少一次投递**：任何队列在网络抖动或 Worker 崩溃重启后都可能把同一个任务投递两次，所以 Worker 函数开头必须检查数据库状态（若已是终态 `completed/needs_human` 直接跳过），保证**重复消费绝对安全**！",
            },
        ],
        "codeDiff": {
            "title": "任务函数内反复建连 + 塞 50KB 原文进 Redis vs on_startup 复用 ctx 连接池 + 只传 job_id",
            "lang": "python",
            "badTitle": "❌ 翻车写法：每次任务新建连接池 + 把 Issue 全文塞进 Redis 队列",
            "badCode": "async def run_triage_bad(ctx, issue_full_payload: dict):\n    # 坑1：几十 KB 原文撑爆 Redis 内存且数据易过期！\n    # 坑2：每次任务新建 engine & AsyncClient，瞬间打爆 PG max_connections 与 fd！\n    engine = create_async_engine(DB_URL)\n    async with httpx.AsyncClient() as client:\n        await do_work(engine, client, issue_full_payload)",
            "badWhy": "大载荷阻塞 Redis 带宽、连接池失控打满 PG 连接数、且缺少优雅关闭释放连接。",
            "goodTitle": "✅ 生产级写法：WorkerSettings + on_startup/on_shutdown 复用 ctx + 只传 job_id + Retry(defer=...)",
            "goodCode": "from arq import Retry\n\nasync def on_startup(ctx):\n    ctx['engine'] = create_async_engine(DB_URL, pool_size=5, max_overflow=5)\n    ctx['http'] = httpx.AsyncClient(timeout=httpx.Timeout(5.0, read=15.0))\n\nasync def on_shutdown(ctx):\n    await ctx['http'].aclose()\n    await ctx['engine'].dispose()\n\nasync def run_triage_job(ctx, job_id: str):\n    try:\n        await execute_triage(ctx['engine'], ctx['http'], job_id)\n    except UpstreamRateLimitError:\n        raise Retry(defer=ctx['job_try'] * 5)\n\nclass WorkerSettings:\n    functions = [run_triage_job]\n    on_startup = on_startup\n    on_shutdown = on_shutdown\n    max_jobs = 10\n    job_timeout = 60\n    max_tries = 3",
            "goodWhy": "全进程共享连接池零泄漏，只传 job_id 瘦身，优雅停机配 stop_grace_period > job_timeout 防止任务被 SIGKILL 腰斩。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "你在 IssueLens 里为什么选用 ARQ 作为异步任务队列，而没有直接用 FastAPI 自带的 `BackgroundTasks` 或 Celery？",
                "keyPoints": ["BackgroundTasks 跑在 Web 同进程，重启即丢且无重试与跨机扩容", "Celery 对原生 asyncio 支持差且重", "ARQ 原生 asyncio + Redis 持久化队列 + 优雅停机 + 重试与并发控制"],
                "a": "FastAPI `BackgroundTasks` 只是挂在 Web 进程内存里，进程一重启任务全丢、没法做失败重试和独立扩容，只适合发邮件/打日志这类极轻任务。Celery 偏重且原生不支持 `async/await`，复用异步 SQLAlchemy/httpx 很别扭。ARQ 轻量、原生 `asyncio`、基于 Redis 持久化队列，自带 `max_jobs` 并发限流、超时熔断与重试，最契合 IssueLens。",
            },
            {
                "tier": "二面深挖",
                "q": "ARQ Worker 进程里的数据库连接池和 `httpx.AsyncClient` 应该在每次执行任务函数时创建，还是怎么管理生命周期？",
                "keyPoints": ["在 on_startup 钩子中一次性创建并存入 ctx 共享", "在 on_shutdown 中统一优雅关闭", "避免每次任务反复建连耗尽 DB 连接数与 fd"],
                "a": "必须放在 Worker 的 `on_startup(ctx)` 生命周期钩子里一次性初始化并存入 `ctx` 上下文字典，所有任务复用同一个连接池；进程退出时在 `on_shutdown(ctx)` 中统一 `await engine.dispose()` 和 `await client.aclose()`。同时计算好 `DB 最大连接数 > (Web 进程数 + Worker 进程数) × 单池上限` 防止把 PostgreSQL 连接打满。",
            },
            {
                "tier": "三面工程",
                "q": "发布新版本需要重启 ARQ Worker 容器时，怎么保证手里正在跑到一半的 AI 分诊任务不会被一刀切死？",
                "keyPoints": ["捕获 SIGTERM 停止拉取新任务", "等待在途任务在宽限期内完成落库", "Docker 配置 stop_grace_period 大于单任务超时"],
                "a": "依靠「优雅停机（Graceful Shutdown）」：部署发 `SIGTERM` 信号后，ARQ 立刻停止从 Redis 认领新任务，但会继续把当前正在运行的在途协程跑完落库再退出；同时在 `docker-compose.yml` 里把 `stop_grace_period` 设得略大于单任务超时时间（如 75s > 60s），避免容器引擎提前发 `SIGKILL` 强杀。",
            },
        ],
        "interviewStandard": [
            "相比无持久化且耦合 Web 进程的 `BackgroundTasks` 和偏同步的 Celery，我选用原生 `asyncio` 的 ARQ 独立 Worker 进程，通过 `on_startup/on_shutdown` 复用连接池并支持优雅停机。",
            "队列载荷坚持只传 `job_id` 轻量瘦身，且 Worker 入口按数据库状态做幂等校验，安全应对至少一次投递。",
        ],
    },

    "4.2.3": {
        "readingMin": 8,
        "intuition": "如果一个任务只有「成功/失败」两种状态，出事时就像黑匣子根本不知道死在哪一步！**显式状态机**就是给任务画一张清晰地铁图：`pending(排队) → retrieving(三路检索) → agent_running(核验推理) → verifying(引用门禁) → completed / needs_human / failed`，每进一站打卡记时间戳，卡死在哪一眼抓现行！",
        "deepSections": [
            {
                "title": "① 显式状态机的 3 条黄金纪律（统一状态枚举，杜绝命名漂移！）",
                "body": "在 PostgreSQL `triage_jobs` 表里维护统一显式状态机（`pending → retrieving → agent_running → verifying → completed / needs_human / failed`），必须守住 3 条工程铁律：",
                "bullets": [
                    "**合法迁移白名单（禁止乱跳！）**：代码里定义 `ALLOWED_TRANSITIONS`，只允许按阶段单向推进，且三个终态（`completed / needs_human / failed`）出度为 `0`——**绝对禁止 `completed → agent_running` 或 `completed → failed`**（防止乱序重放把已成功任务覆盖掉！）。",
                    "**条件原子更新（CAS 状态机 + PG 行锁）**：更新状态时 SQL 必须带上当前前置状态条件：`UPDATE triage_jobs SET status='retrieving', started_at=NOW() WHERE id=:id AND status='pending'`——PostgreSQL 行锁保证多 Worker 并发抢单时**只有一个能拿到 `rowcount == 1`**，其余拿到 `0` 立刻幂等退出，天然防并发脑裂！",
                    "**全链路审计时间戳**：记录 `created_at`、`started_at`、`finished_at`、`heartbeat_at`、`lease_expires_at` 和 `error_code/error_message`，让你随时能算出「排队耗时 vs 检索耗时 vs Agent 耗时」。",
                ],
            },
            {
                "title": "② 面试三面必考：如果 Worker 跑到 `agent_running` 时突然被 OOM 强杀（`SIGKILL`），任务永远卡在「运行中」怎么办？",
                "body": "这是极经典的「僵尸任务（Stuck/Zombie Job）」排查题！因为 `SIGKILL` 根本不给进程执行 `except/finally` 的机会，数据库里就会永远留下一条 `status = 'agent_running'` 的僵尸单！生产解法是**「心跳租约 + 定时巡检看门狗（Reaper）」**：",
                "bullets": [
                    "Worker 每执行完一个子阶段（或每隔 10 秒）刷新一次 `heartbeat_at = NOW(), lease_expires_at = NOW() + INTERVAL '90 seconds'`；",
                    "后台定时巡检任务（Reaper）每隔 30 秒扫一次：`WHERE status IN ('retrieving','agent_running','verifying') AND lease_expires_at < NOW()`；",
                    "发现超期僵尸任务：若 `retry_count < max_retries`，用 **CAS 条件更新**把 `retry_count + 1` 并原子重置回 `pending` 重新入队；若已达重试上限，标为 `failed` 落盘告警，或降级输出 **`needs_human`**（走非 LLM 规则检索兜底 `mode=hybrid_rules`）！",
                ],
            },
        ],
        "codeDiff": {
            "title": "无条件 UPDATE 覆盖终态 vs CAS 前置状态校验 + lease_expires_at 看门狗回收",
            "lang": "python",
            "badTitle": "❌ 翻车写法：不校验前置状态直接覆盖，并发重投把 completed 改回 failed",
            "badCode": "# 坑：Worker B 延迟醒来无条件覆盖，把 Worker A 早已 completed 的任务改坏！\nawait db.execute(\n    text(\"UPDATE triage_jobs SET status = :s WHERE id = :id\"),\n    {'s': new_status, 'id': job_id},\n)",
            "badWhy": "缺乏 CAS 前置状态条件，队列重投时两个 Worker 会并发重复跑并互相乱序覆盖终态。",
            "goodTitle": "✅ 生产级写法：PG 行锁 CAS 条件更新 + 校验 rowcount == 1 + 续约 lease_expires_at",
            "goodCode": "res = await db.execute(\n    text(\n        \"UPDATE triage_jobs \"\n        \"SET status = :next_s, heartbeat_at = NOW(), lease_expires_at = NOW() + INTERVAL '90 seconds' \"\n        \"WHERE id = :id AND status = :expected_prev\"\n    ),\n    {'next_s': 'retrieving', 'expected_prev': 'pending', 'id': job_id},\n)\nif res.rowcount != 1:\n    return  # 已被其他 Worker 认领或已进入终态，幂等退出！",
            "goodWhy": "借助 PostgreSQL 行级锁实现原子 CAS 迁移，终态出度为 0 永不被反向覆盖，租约超时可被 Reaper 自动自愈。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "为什么不直接用一个简单的布尔值 `is_done` 标记异步任务，而要设计显式的 5–6 态状态机？",
                "keyPoints": ["区分排队/检索/推理/校验/终态，前端可精准展示进度", "故障定位一眼看清死在哪个阶段", "明确终态不可逆，配合 CAS 防止并发重复执行"],
                "a": "布尔值无法区分「还在排队」「正在检索」「正在调 LLM」「正在引用门禁」等中间状态，既没法给前端做实时进度反馈，线上卡慢时也无从定位瓶颈。显式状态机（`pending → retrieving → agent_running → verifying → completed / needs_human / failed`）把每个关键阶段外化落盘并约束合法迁移，让系统可观测、可恢复、可统计各段耗时。",
            },
            {
                "tier": "二面深挖",
                "q": "如果两个 Worker 因为队列重投同时拿到了同一个 `job_id`，状态机层面怎么防止它俩同时跑、或者慢的那个覆盖掉已经 `completed` 的结果？",
                "keyPoints": ["条件原子更新 CAS：WHERE id=:id AND status='pending'", "检查受影响行数 rowcount == 1 才继续", "终态(completed/needs_human/failed)在合法迁移表中出度为 0，拒绝反向覆盖"],
                "a": "靠数据库层条件原子更新（CAS）：认领任务时执行 `UPDATE triage_jobs SET status='retrieving' WHERE id=:id AND status='pending'`，PostgreSQL 行锁保证了只有一个 Worker 能拿到 `rowcount == 1`；另一个拿到 `0` 直接幂等退出。写终态时也严格校验非终态前提，终态出度为 0，杜绝乱序覆盖。",
            },
            {
                "tier": "三面工程",
                "q": "ARQ Worker 正在执行一个分诊任务时突然被操作系统 OOM 强杀（`SIGKILL`），没机会进 `finally`，数据库里的任务永远卡在 `agent_running` 怎么办？",
                "keyPoints": ["维护 heartbeat_at / lease_expires_at 心跳租约", "独立定时巡检任务(Reaper)扫描心跳超期僵尸单", "未达上限则 CAS 重置入队重试，超上限则标 failed 或降级 hybrid_rules"],
                "a": "靠「心跳租约 + 定时巡检看门狗（Reaper）」自愈：Worker 执行期间定期续约 `heartbeat_at` 与 `lease_expires_at`；独立的定时巡检任务每分钟扫描处于中间态且租约超期（如 >90s）的僵尸任务，用 CAS 条件更新将其重试计数 +1 并重置为 `pending` 重新入队；超过最大重试次数则标为 `failed` 告警，或降级输出 `needs_human`（`mode=hybrid_rules` 无 LLM 规则兜底）。",
            },
        ],
        "interviewStandard": [
            "我在 `triage_jobs` 中设计了显式有限状态机（`pending → retrieving → agent_running → verifying → completed / needs_human / failed`），所有状态迁移走 `WHERE id=? AND status=?` 原子 CAS 更新且终态不可逆，天然防止并发重投覆盖。",
            "针对 Worker 遭遇 OOM `SIGKILL` 遗留的僵尸任务，通过 `heartbeat_at` / `lease_expires_at` 心跳租约与定时巡检看门狗自动回收重试或降级 `mode=hybrid_rules` 兜底。",
        ],
    },

    "4.2.4": {
        "readingMin": 9,
        "intuition": "如果普通 HTTP 是一问一答发短信、WebSocket 是双向打视频电话，那 **SSE（Server-Sent Events）** 就是「**单向直播间**」：客户端建立一次普通 HTTP 长连接，服务器就像主播一样，每跑完一步（检索完成 → 核验中 → 打字机输出）就实时推一条 `data: {...}\\n\\n` 过来，协议极简、天生支持自动重连，是 AI 流式输出的绝对标配！",
        "deepSections": [
            {
                "title": "① SSE vs WebSocket vs 轮询：为什么 AI 应用普遍选 SSE？以及 `EventSource` 的鉴权盲区！",
                "body": "面试官几乎必问「为什么不用 WebSocket？」——答案极其干脆：",
                "bullets": [
                    "**方向刚好匹配**：AI 对话/分诊进度 99% 是「客户端发 1 次请求，服务端源源不断流式推送回来」的**单向流**，根本用不到 WebSocket 的全双工复杂度。",
                    "**纯 HTTP 协议零改造成本**：SSE 走标准 HTTP/HTTPS，天然穿透企业防火墙、无需协议升级握手；浏览器原生 `EventSource` 还自带 **`Last-Event-ID` 断线自动重连**！",
                    "**前端工程踩坑提醒（面试加分点！）**：浏览器原生 `new EventSource(url)` **只支持 `GET` 请求，且不支持自定义 `Authorization` 请求头**！如果你的流式接口需要带 `Bearer Token` 或用 `POST` 传长 JSON Body（如 ChatGPT），前端必须改用 **`fetch() + response.body.getReader()`（`ReadableStream`）** 手动解析 `data: ...\\n\\n`！",
                    "**什么时候才换 WebSocket？**：只有需要**高频双向实时交互**（如语音实时对讲、多人协同白板、在线游戏）时才上 WebSocket。",
                ],
            },
            {
                "title": "② FastAPI `StreamingResponse` 跨进程推流 + 反代防攒包 4 大血坑！",
                "body": "IssueLens 中 FastAPI 用 **`StreamingResponse(event_gen(), media_type=\"text/event-stream\", headers=...)`** 推流：P0 阶段可在生成器内按短间隔读取 PG 事件或直连流式产出，P1 独立 Worker 架构下由 Worker 把递增事件写入 **Redis Stream（或 `job_events` 表）** + Redis Pub/Sub 跨进程推送给 Web 网关。一上线却变成「憋 15 秒一次性全吐出来」，99% 踩了下面 4 个坑：",
                "bullets": [
                    "**坑 1：反代缓冲与压缩攒包（Caddy 主场 + Nginx 横向对比！）**：IssueLens 生产网关 **Caddy** 必须在 `reverse_proxy` 块显式配 **`flush_interval -1`**（禁止缓冲、收到即刷）；横向对比 **Nginx** 默认开启 `proxy_buffering` 且 `gzip` 压缩也会攒包，必须同时由后端返回 **`Cache-Control: no-cache`** + **`X-Accel-Buffering: no`**，并在 Nginx 对应 `location` 关闭 `proxy_buffering off; gzip off;`！",
                    "**坑 2：格式差一个换行就解析失败！** SSE 协议严格规定每条事件必须以 **`\\n\\n`（两个连续换行）** 结尾，例如：`f\"id: {seq}\\nevent: step\\ndata: {json_str}\\n\\n\"`。",
                    "**坑 3：断线重连与终态收尾！** 每条事件带递增 `id` 持久化到 Redis Stream / DB 事件表，重连时读取请求头 **`Last-Event-ID`** 补发错过的历史事件再切实时流；收到 `completed / needs_human / failed` 终态事件后**必须主动 `break` 结束生成器**，否则浏览器关了还占死连接！",
                    "**坑 4：僵尸连接与空闲掐断！** 生成器里要检查 `await request.is_disconnected()`（并在 `try ... finally` 释放订阅），同时每隔 15 秒发一条心跳注释 `: keep-alive\\n\\n` 防止中间网关误判连接空闲掐断！",
                ],
            },
        ],
        "comparison": {
            "headers": ["方案", "通信方向", "协议基础", "断线重连与鉴权", "最佳场景"],
            "rows": [
                ["短轮询 Polling", "客户端定时拉", "普通 HTTP", "无状态，支持任意 Header", "极简单低频状态查询 / SSE 降级兜底"],
                ["**SSE（推荐）**", "**服务端单向推送**", "**纯 HTTP 长连接**", "**EventSource 自带 Last-Event-ID（需自定义头时用 fetch 流）**", "**AI Token 流式输出、分诊任务进度广播**"],
                ["WebSocket", "全双工双向", "独立 ws/wss 握手", "需自己写心跳与重连", "IM 聊天室、实时协同编辑、语音对讲"],
            ],
        },
        "codeDiff": {
            "title": "无防缓冲头 + 永不退出死循环 vs StreamingResponse + X-Accel-Buffering + 终态 break + 心跳",
            "lang": "python",
            "badTitle": "❌ 翻车写法：没设防缓冲头、不检断连、不读 Last-Event-ID、终态不退出",
            "badCode": "@router.get('/jobs/{job_id}/stream')\nasync def stream_bad(job_id: str):\n    async def gen():\n        while True:  # 坑：终态不 break、不检断连、缺 \\n\\n、无防缓冲头！\n            ev = await get_next_event(job_id)\n            yield f'data: {ev}\\n'\n    return StreamingResponse(gen(), media_type='text/event-stream')",
            "badWhy": "单换行违反 SSE 规范解析失败；缺防缓冲头导致代理攒包；无断连检测和终态退出会泄漏海量僵尸协程。",
            "goodTitle": "✅ 生产级写法：Last-Event-ID 断点续推 + 心跳保活 + 终态 break + 防攒包头",
            "goodCode": "@router.get('/api/v1/jobs/{job_id}/stream')\nasync def stream_job(job_id: str, request: Request):\n    last_id = request.headers.get('Last-Event-ID', '0-0')\n    async def gen():\n        cursor = last_id\n        while not await request.is_disconnected():\n            events = await read_redis_stream(job_id, after_id=cursor, block_ms=15000)\n            if not events:\n                yield ': keep-alive\\n\\n'  # 15s 心跳防代理掐断\n                continue\n            for ev_id, payload in events:\n                cursor = ev_id\n                yield f\"id: {ev_id}\\nevent: step\\ndata: {json.dumps(payload)}\\n\\n\"\n                if payload.get('status') in {'completed', 'needs_human', 'failed'}:\n                    return  # 终态主动结束流！\n    return StreamingResponse(\n        gen(),\n        media_type='text/event-stream',\n        headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'},\n    )",
            "goodWhy": "兼顾 Caddy `flush_interval -1` 与 Nginx `X-Accel-Buffering: no`，支持 `Last-Event-ID` 断线续推、心跳保活与终态优雅关闭。",
        },
        "codeLang": "caddyfile",
        "codeExample": "# Caddyfile 主场配置（IssueLens 生产） vs Nginx 横向对照\n# Caddy: reverse_proxy api:8000 { flush_interval -1 }\n# Nginx: location /api/v1/jobs/ { proxy_buffering off; gzip off; proxy_read_timeout 300s; }",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "AI 应用流式输出为什么普遍选用 SSE 而不是 WebSocket？SSE 报文格式有什么要求？",
                "keyPoints": ["AI 流式本质是服务端单向推送", "SSE 基于纯 HTTP 易穿透代理且原生支持自动重连", "格式要求 text/event-stream 与每条事件 \\n\\n 结尾"],
                "a": "因为 AI 对话和进度推送本质是「单次请求 + 服务端单向持续吐数据」，SSE 直接跑在标准 HTTP 上，无需 WebSocket 的协议升级和有状态维护，天然过网关代理且自带断线重连（若需带自定义 `Authorization` 头或 `POST` 体，前端改用 `fetch + ReadableStream`）。报文头需设 `Content-Type: text/event-stream`，每条消息按 `data: ...\\n\\n` 双换行分隔。",
            },
            {
                "tier": "二面深挖",
                "q": "本地测 FastAPI SSE 一字一字流式吐得很丝滑，结果部署到 Caddy/Nginx 公网后却卡 15 秒才一次性全吐出来，最可能是什么原因？怎么修？",
                "keyPoints": ["反代默认响应缓冲攒满才下发(Caddy flush_interval / Nginx proxy_buffering)", "开启 gzip 压缩也会攒包", "后端加 X-Accel-Buffering: no + Cache-Control: no-cache，Caddy 配 flush_interval -1，Nginx 关 proxy_buffering/gzip"],
                "a": "头号元凶是反向代理的**响应缓冲或 gzip 压缩**把小块事件全攒在缓冲区里等凑够几 KB 才发！修复方法：后端返回头显式加上 `X-Accel-Buffering: no` 和 `Cache-Control: no-cache`；IssueLens 的 **Caddy** 在 `reverse_proxy` 配 `flush_interval -1`；若用 **Nginx** 则在对应 `location` 关闭 `proxy_buffering off` 和 `gzip off`。",
            },
            {
                "tier": "三面工程",
                "q": "如果前端看 SSE 进度流看到一半突然断网重连，怎么做到不丢中间步骤也不从头重跑任务？",
                "keyPoints": ["每条事件带递增 id 序号并持久化在 Redis Stream 或 DB 事件表", "重连自动携带 Last-Event-ID 头", "服务端从 Last-Event-ID 之后补发增量事件再无缝衔接实时流"],
                "a": "把任务执行过程解耦到独立 Worker，每个进度事件赋予递增 `id` 并写入 Redis Stream（或 DB `job_events` 表）。前端断线重连时通过 `Last-Event-ID` 告知服务端上次收到的序号，服务端先从该序号之后补发错过的历史事件，再无缝切回实时监听，终态收到后主动结束流，绝不重跑任务。",
            },
        ],
        "interviewStandard": [
            "AI 流式输出与任务进度推送优先采用基于纯 HTTP 的 FastAPI `StreamingResponse` SSE 而非 WebSocket，契合单向流且免去协议升级成本（需要自定义鉴权头或 POST 时前端用 `fetch + ReadableStream`）。",
            "生产部署 SSE 必配 Caddy `flush_interval -1`（Nginx 侧 `proxy_buffering off; gzip off` + `X-Accel-Buffering: no`）防攒包，同时加 15s 心跳、终态主动断开并基于 `Last-Event-ID` 支持断点续推。",
        ],
    },

    "4.2.5": {
        "readingMin": 8,
        "intuition": "选消息队列就像选交通工具：去楼下买菜骑电瓶车（**Redis/ARQ**）最快最省心；跨城送贵重快递找顺丰（**RabbitMQ**，路由和确认机制严密）；拉十万吨矿石上高铁专列（**Kafka**，吞吐百万级且支持反复回放）——**绝不是越重越高级，匹配业务规模才是顶级工程师！**",
        "deepSections": [
            {
                "title": "① 三代队列核心能力与适用边界（先分清任务框架 vs 消息中间件！）",
                "body": "面试官问「你为什么用 Redis/ARQ 没用 Kafka？」其实是在考你有没有**过度设计（Over-Engineering）**以及知不知道**什么时候该升级**（注意：**Celery** 是 Python 异步任务框架，底层常配 RabbitMQ/Redis 作为 Broker；**RabbitMQ** 本身是 AMQP 消息中间件，别把两者概念混为一谈！）：",
                "bullets": [
                    "**Redis + ARQ（轻量异步首选，中小规模 `< 1,000 QPS`）**：零新增中间件（IssueLens 本来就有 Redis！），原生 `asyncio`，延迟毫秒级。**短板**：不适合海量消息长期堆积回放，极端宕机可能丢秒级未刷盘任务。",
                    "**RabbitMQ（复杂业务路由 + 强可靠投递，常与 Celery 搭配）**：基于 AMQP 协议，支持精细 Exchange 路由、死信队列（DLQ）、消息级 ACK 确认与持久化，消费完即删除，适合订单、支付等「一条都不能丢」的传统交易消息。",
                    "**Kafka（超高吞吐日志/事件流，`10万~百万 QPS`）**：最大王牌是**消息持久化落盘可按 Offset 反复回放**，且多组消费者（Consumer Group）互不干扰！",
                ],
            },
            {
                "title": "② Kafka 写磁盘为什么还能跑百万 QPS？（四大支柱 + 局部有序法则！）",
                "body": "这是大厂二面必问的底层原理，记牢 4 大杀手锏与 1 条有序铁律：",
                "bullets": [
                    "**1. 磁盘顺序追加写**：Partition 日志只做末尾 Append 顺序写，免去磁头随机寻道，吞吐比随机写快上百倍、接近内存写入速度。",
                    "**2. OS Page Cache（页缓存）**：Kafka 不自己在 JVM 堆里做大缓存，而是直接依赖 Linux 内核 **Page Cache** 缓存热读写页，避免 GC 停顿。",
                    "**3. 零拷贝（`sendfile`）**：传统读取文件发往网卡要经过 4 次拷贝（磁盘→内核→用户态→Socket 缓冲→网卡）；`sendfile` 直接把内核 Page Cache 数据送往网卡，**省去内核态/用户态往返拷贝与上下文切换**！",
                    "**4. 批量压缩 + Partition 并行 + 局部有序铁律**：生产消费批量打包压缩，多分区水平扩容。**注意**：Kafka 不保证全局有序，但严格保证**单个 Partition 内部 FIFO 有序**——发送时把 `f\"{repo_id}:{issue_number}\"` 设为 **Partition Key** 做哈希路由，就能让**同一条 Issue 的创建/编辑/关闭 100% 落入同一分区按序消费**，同时不同 Issue 跨分区高并发并行！",
                ],
            },
            {
                "title": "③ 面试高分演进话术（IssueLens 视角）",
                "body": "「在当前单仓/多仓 MVP 阶段，并发在几十 QPS 内，IssueLens 已经引入了 Redis 做缓存和锁，直接用原生异步的 ARQ 零新增运维组件最务实；如果未来扩展到 1,000 个开源仓库、日均百万级 Webhook 事件且下游同时要接分诊、评测、数据仓库三个独立消费组，我就会把入口事件总线演进到 **Kafka**（按 `repo_id:issue_number` 作为 Partition Key 保单 Issue 有序，多消费组互不影响）！」",
            },
        ],
        "comparison": {
            "headers": ["队列方案", "吞吐量级", "消息持久化与回放", "运维复杂度", "最佳定位"],
            "rows": [
                ["Redis + ARQ", "万级以内", "弱（偏内存，无长期回放）", "**极低（复用 Redis）**", "Python 异步任务、AI 分诊 MVP"],
                ["RabbitMQ（常配 Celery）", "万级", "强 ACK + 死信队列（消费即删）", "中等", "订单/支付等强可靠、复杂路由"],
                ["Kafka", "**十万~百万级**", "**强落盘 + Offset 任意回放**", "较高（集群/分区）", "海量日志、事件总线、多消费组"],
            ],
        },
        "codeDiff": {
            "title": "Kafka 不设 Partition Key 乱序消费 vs 按 repo:issue_number 哈希路由保局部有序",
            "lang": "python",
            "badTitle": "❌ 翻车写法：不传 key 轮询发往随机分区，同一 Issue 的 close 先于 open 被消费！",
            "badCode": "# 坑：key=None 时默认粘性/轮询分到不同 Partition，并发消费导致状态乱序！\nawait producer.send('github-issues', value=event_bytes)",
            "badWhy": "Kafka 仅保证单分区内有序，同一 Issue 的多条事件散落不同分区后会被并发乱序消费。",
            "goodTitle": "✅ 生产级写法：实体 ID 作 Partition Key 保证同 Issue 严序 + 跨 Issue 高并发",
            "goodCode": "partition_key = f\"{event['repo_id']}:{event['issue_number']}\".encode()\nawait producer.send(\n    topic='github-issues',\n    key=partition_key,  # 同一 Issue 100% 哈希到同一 Partition 内 FIFO 顺序消费\n    value=json.dumps(event).encode(),\n)",
            "goodWhy": "兼顾同一实体的严格时间序与多实体的分区水平并发吞吐。",
        },
        "codeLang": "python",
        "codeExample": "# IssueLens 当前 MVP 务实选型：复用 Redis + 原生 asyncio ARQ 入队\nredis_pool = await create_pool(RedisSettings.from_dsn(settings.REDIS_URL))\nawait redis_pool.enqueue_job('run_triage_job', job_id)",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "Redis 队列（ARQ）、RabbitMQ 和 Kafka 的核心区别是什么？你为什么在 IssueLens 里选 ARQ？",
                "keyPoints": ["不搞过度设计，复用已有 Redis 降低运维复杂度", "ARQ 原生 asyncio 与 FastAPI 同栈", "明确知道三者吞吐、可靠性与回放能力边界"],
                "a": "选型核心是匹配规模不搞过度设计：IssueLens 已有 Redis 且当前并发远不需要维护 Kafka 集群，ARQ 原生支持 `asyncio`、上手与运维成本极低；RabbitMQ（AMQP 中间件，常与 Python 任务框架 Celery 搭配）强在消息级 ACK 与复杂路由；Kafka 强在顺序写+零拷贝带来的十万级吞吐以及落盘 Offset 回放（偏海量事件流）。",
            },
            {
                "tier": "二面深挖",
                "q": "Kafka 为什么把消息全写在磁盘上，吞吐量反而能吊打很多内存队列，轻松跑到十万甚至百万 QPS？",
                "keyPoints": ["磁盘顺序追加写(比随机写快百倍，接近内存)", "Page Cache 操作系统页缓存", "零拷贝 sendfile 减少内核态/用户态拷贝", "批量压缩与 Partition 并行"],
                "a": "四大杀手锏：① Partition 日志严格**磁盘顺序追加写**，免去磁盘随机寻道；② 深度利用操作系统 **Page Cache** 缓存热数据；③ 发送消费数据时用 **`sendfile` 零拷贝**直接从内核页缓存发往网卡，省去多次 CPU 拷贝与上下文切换；④ 生产消费端批量打包压缩 + 多分区并行扩容。",
            },
            {
                "tier": "三面工程",
                "q": "如果要用 Kafka 承接 1,000 个 GitHub 仓库的 Issue 更新事件，怎么保证**同一个 Issue 的多次更新严格按时间先后顺序消费**，同时又保持高并发？",
                "keyPoints": ["Kafka 只保证单个 Partition 内部有序", "发送时以 repo_id 或 issue_id 做 Partition Key 哈希路由", "同一 Issue 永远落入同一分区顺序消费，不同 Issue 跨分区并行"],
                "a": "Kafka 不保证全局有序，但严格保证**单个 Partition 内部 FIFO 有序**。因此生产者在发消息时把 `f\"{repo}:{issue_number}\"` 设为消息 Key，哈希路由后同一条 Issue 的创建、编辑、关闭事件 100% 落入同一个分区按序处理，而不同 Issue 均匀分散在几十个分区里高并发消费！",
            },
        ],
        "interviewStandard": [
            "技术选型拒绝过度设计：MVP 阶段复用 Redis + 原生异步 ARQ 最低成本落地；当规模演进至高并发多消费组事件流时，再平滑迁入 Kafka。",
            "Kafka 靠顺序写、Page Cache、零拷贝与分区并行实现超高吞吐，并以实体 ID 作为 Partition Key 兼顾局部有序与高并发。",
        ],
    },

    # ==================== W04: IDEMPOTENCY / LOCK / BACKOFF ====================
    "4.3.1": {
        "readingMin": 8,
        "intuition": "用户在网速卡的时候疯狂连点 5 下「AI 分诊」，如果后端没做幂等去重，就会同时启动 5 个一模一样的 Agent，白烧 5 倍大模型钱还插 5 条重复记录！**请求指纹幂等**就是给每次请求算一个唯一身份证号（`sha256`），相同身份证号来了直接把正在跑的那单号递给它——**5 次点击，只算 1 次账！**",
        "deepSections": [
            {
                "title": "① 幂等指纹 vs 客户端 `Idempotency-Key`：分别用在哪？",
                "body": "算 `sha256` 请求指纹时，**绝对不能把 `timestamp` 或随机 `request_id` 算进去**（不然每次点击指纹都不同，等于白做！），而要把「决定本次分诊语义完全相同」的核心字段按固定顺序拼起来哈希：`sha256(f\"{repo}|{issue_number}|{mode}|{content_hash}\")`。",
                "bullets": [
                    "**内容指纹（适合 IssueLens 分诊去重）**：同一条 Issue 在内容未变时重复点击，本身就应该复用同一次分诊结果。",
                    "**客户端 `Idempotency-Key`（支付/下单等强业务意图必备！）**：如果用户真想连买两杯一模一样的 15 元奶茶，两次请求体内容 100% 相同——后端仅凭内容哈希会把第二杯误杀！因此强资金/下单场景必须由**客户端在发起单笔业务意图时生成唯一 `Idempotency-Key` 并透传**（弱网重试带同一 Key 合并，重新下单换新 Key 放行）！",
                ],
            },
            {
                "title": "② 双层幂等防线（根治 TOCTOU 竞态）+ 失败释放与强刷策略",
                "body": "只靠代码里写 `if not exists_in_db(): insert()` 在并发下 **100% 存在 TOCTOU（先查后用 Check-Then-Act）竞态窗口**——两个并发请求同时 `SELECT` 查到空，接着双双 `INSERT` 造出脏数据！生产级幂等必须上双保险并处理好失败重试：",
                "bullets": [
                    "**第 1 道门（Redis 并发合并盾）**：`SET idem:{fp} {new_job_id} NX EX 600`。`NX` 是原子操作（只有不存在时才写入成功）：抢到的第 1 个请求去建任务入队；同一毫秒涌进来的另外 4 个请求 `NX` 返回失败，直接 `GET idem:{fp}` 拿到第 1 个请求的 `job_id`，**返回 `202` 复用同一个任务！**",
                    "**第 2 道门（PostgreSQL 唯一索引 + `ON CONFLICT` 兜底）**：万一 Redis 重启或 Key 过期，PG 表上的部分唯一索引 `CREATE UNIQUE INDEX uq_active_fp ON triage_jobs(fingerprint) WHERE status NOT IN ('failed')` 配合 `INSERT ... ON CONFLICT DO NOTHING` 确保数据库绝不插出两份脏记录！",
                    "**失败放行与显式强刷（关键细节！）**：任务进入 `failed` 终态时必须**主动 `DEL idem:{fp}` 释放幂等键**（配合 PG 部分唯一索引自动放行 `failed`），确保用户 1 分钟后点重试不被拦死；同时提供显式 `force_refresh=true` / `force_retry=true` 参数跳过历史缓存重新分诊！",
                ],
            },
        ],
        "codeDiff": {
            "title": "非原子 SELECT 再 INSERT（TOCTOU 竞态）vs Redis SET NX + PG ON CONFLICT + 失败释放",
            "lang": "python",
            "badTitle": "❌ 翻车写法：先 SELECT 判空再 INSERT（并发双双穿透！）",
            "badCode": "async def submit_bad(db, fp: str):\n    # 坑1：并发两请求同时查到 None，双双 INSERT 烧两份 Token！\n    # 坑2：失败后不释放指纹，用户无法重试！\n    existing = await db.scalar(select(TriageJob).where(TriageJob.fp == fp))\n    if not existing:\n        db.add(TriageJob(fp=fp))",
            "badWhy": "存在明显 TOCTOU 并发竞态窗口，且未区分 failed 终态会导致合法重试被误拦。",
            "goodTitle": "✅ 生产级写法：Redis SET NX EX 秒级合并 + PG 部分唯一索引 ON CONFLICT + failed 主动释放",
            "goodCode": "if not req.force_refresh:\n    locked = await redis.set(f'idem:{fp}', new_job_id, nx=True, ex=600)\n    if not locked:\n        return await redis.get(f'idem:{fp}'), False  # 并发命中，直接复用原 job_id\n# 终极兜底：PostgreSQL 部分唯一索引 (WHERE status != 'failed') + ON CONFLICT DO NOTHING\nstmt = pg_insert(TriageJob).values(id=new_job_id, fp=fp, status='pending').on_conflict_do_nothing()\nawait db.execute(stmt)\n# 任务若失败进入 failed 终态：await redis.delete(f'idem:{fp}') 允许用户重新提交",
            "goodWhy": "Redis 与 PG 双重原子防线彻底消灭 TOCTOU；失败终态主动释放键且支持 force_refresh，既防重又不挡重试。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "后端接口怎么做幂等？为什么不能只用「先 `SELECT` 查有没有，没有再 `INSERT`」来实现？",
                "keyPoints": ["先查再插不是原子操作，存在 TOCTOU 竞态窗口", "并发两请求同时查到空后双双插入产生重复数据", "必须靠原子唯一约束(DB UNIQUE)或 Redis SET NX 实现"],
                "a": "「先查再插」在并发场景下存在竞态窗口（TOCTOU / Check-Then-Act）：两个相同请求在同一毫秒先后 `SELECT` 都查到不存在，接着就会同时执行 `INSERT` 造出重复任务或重复扣款。真正的幂等必须依赖底层原子操作：数据库唯一索引（`UNIQUE` + `ON CONFLICT`）或 Redis `SET NX`。",
            },
            {
                "tier": "二面深挖",
                "q": "如果一个分诊任务第一次提交因为上游网络故障 `failed` 了，用户过了 1 分钟重新点「重试」，结果因为 Redis 幂等指纹还没过期把重试也给拦住了，怎么设计才合理？",
                "keyPoints": ["失败终态应主动释放幂等键，允许用户重新提交", "PostgreSQL 可用部分唯一索引仅限制进行中任务", "也可由前端/客户端区分显式 force_retry 参数"],
                "a": "极其关键的细节！幂等去重应该拦截的是「重复并发提交」和「已成功的重复提交」，而不是拦死失败后的重试！做法：① 任务进入 `failed` 终态时主动 `DEL` 掉 Redis 幂等指纹（或在 PG 用部分唯一索引只锁 `status NOT IN ('failed')`）；② 支持显式 `force_refresh=true` / `force_retry=true` 跳过已成功缓存重新分析。",
            },
            {
                "tier": "三面工程",
                "q": "支付/扣款这类强资金场景的幂等键（`Idempotency-Key`），是由前端生成还是后端生成？为什么？",
                "keyPoints": ["由客户端在用户发起该笔业务意图时生成并透传", "同一笔支付因弱网重试携带相同 Key，用户重新发起新的一笔买第二杯奶茶则生成新 Key", "后端仅凭内容哈希无法区分“超时重试”和“真想连买两杯”"],
                "a": "必须由**客户端/调用方**在进入结算页（单次业务意图）时生成唯一 `Idempotency-Key`！因为如果用户真想连续买两杯一模一样的 15 元奶茶，两次请求体内容完全相同——后端按内容哈希会把第二杯误杀！而让客户端给单次意图发唯一 Key，弱网重试带同一个 Key 合并去重，重新下单换新 Key 正常扣款。",
            },
        ],
        "interviewStandard": [
            "绝不用非原子的「先查再插」做幂等，而是采用「Redis `SET NX EX` 原子合并秒级并发 + PostgreSQL 部分唯一索引 `ON CONFLICT` 兜底」双层防线。",
            "任务失败终态需主动释放幂等锁允许重试；在类似连买两杯的强业务场景中，由调用方按单次业务意图生成 `Idempotency-Key` 透传给后端。",
        ],
    },

    "4.3.2": {
        "readingMin": 10,
        "intuition": "分布式锁就像多台服务器抢用一间「公用卫生间」：进门必须**一口气锁门+定好 30 秒自动弹开闹钟（`SET key unique_token NX EX 30`）**，防晕倒在里面把门永远锁死；出门必须**核对门上的名字确实是自己才开门（Lua 脚本原子验主删除）**，绝不能把后面刚进去的新人门给强行撬开了！",
        "deepSections": [
            {
                "title": "① 手写 Redis 分布式锁的 4 个生死大坑 + 锁粒度控制（面试官逐个拷打！）",
                "body": "几乎每个后端面试都会让你现场分析 Redis 分布式锁是怎么一步步写错的（同时牢记工程铁律：**把锁的持有时间压到毫秒级**，如只锁「创建任务入队」，绝不要拿着分布式锁去等 20 秒 LLM 返回，并把解锁放进 **`try / finally`** 确保异常也释放！）：",
                "bullets": [
                    "**坑 1：`SETNX` 和 `EXPIRE` 分两条命令写！** 刚执行完 `SETNX` 还没来得及设 `EXPIRE`，进程突然崩了 → **死锁永久不释放！** 👉 **正解**：合并成单条原子命令 **`SET lock:k <uuid_token> NX EX 30`**。",
                    "**坑 2：直接 `DEL lock:k` 误删别人的锁！** 线程 A 锁超时 30s 自动释放了，线程 B 刚拿到锁正在干活，结果卡顿完的线程 A 醒过来顺手执行 `DEL lock:k`，**把线程 B 的锁给删了！** 👉 **正解**：加锁时 value 存全局唯一的 `uuid`；解锁时先比对 `GET(key) == my_token` 再 `DEL`。",
                    "**坑 3：先 `GET` 比对、再 `DEL` 依然不是原子的！** 线程 A 刚 `GET` 看到是自己的 token，还没发出 `DEL`，锁刚好到期、线程 B 抢到新锁，下一毫秒线程 A 的 `DEL` 还是把 B 的锁删了！ 👉 **正解**：用 **Lua 脚本**把「比对 token + 删除 key」打包成单条原子操作在 Redis 单线程里一口气执行完！",
                    "**坑 4：业务还没干完，锁 30 秒提前过期了怎么办？** 👉 **正解**：引入类似 **Redisson 的看门狗（Watchdog）自动续期**——后台协程每隔 `TTL / 3`（如 10 秒）通过 **Lua 验主后执行 `PEXPIRE`** 把过期时间续回 30 秒！如果我宕机了，后台协程一起死，30 秒后锁自然释放不会死锁！",
                ],
            },
            {
                "title": "② 三面必杀追问：Redis 主从切换导致「锁丢失」怎么看？（AP 模型、Redlock 与 Fencing Token）",
                "body": "因为 Redis 属于 **AP（可用性优先、弱一致）** 模型且主从复制默认**异步**：线程 A 刚在 Master 抢到锁，还没同步给 Slave，Master 突然断电，Slave 被提拔成新 Master（它不知道这把锁存在！），线程 B 就能在新 Master 上同时抢到同一把锁！工程上的务实回答（极加分！）：",
                "bullets": [
                    "**99% 业务场景（如防重复提交/缓存击穿）**：单 Redis 规范锁 + **Fencing Token（单调递增栅栏令牌）** / 数据库 `UNIQUE` 约束或乐观锁兜底——客户端每拿锁获一个递增 `token`（如 33、34），下游存储只接受 `token > last_token`、**直接拒绝 `token <= last_token` 的迟到旧锁写入**！",
                    "**强一致性金融/协调场景**：不要迷信争议颇大的 **Redlock**（Martin Kleppmann 指出进程长时间 **GC STW 停顿**或**系统时钟漂移/回拨**依然会破坏其互斥性），直接改用基于 Raft/Paxos 强一致协议的 **etcd / ZooKeeper**，或直接依赖 PostgreSQL 行锁 + 唯一键！",
                ],
            },
        ],
        "codeDiff": {
            "title": "分步 SETNX+EXPIRE + 直接 DEL 误删他人锁 vs SET NX EX + Lua 验主删除 + try/finally",
            "lang": "python",
            "badTitle": "❌ 翻车写法：非原子加锁 + 不验 owner 直接 DEL（死锁+误删双重炸弹）",
            "badCode": "if await redis.setnx('lock:job', '1'):\n    await redis.expire('lock:job', 30)  # 坑1：崩溃则永久死锁！\n    await do_work()\n    await redis.delete('lock:job')      # 坑2：异常漏删、超时后误删别人的锁！",
            "badWhy": "SETNX 与 EXPIRE 拆开会死锁；无 UUID 校验与 Lua 原子删锁会在锁过期后把别人刚拿的锁误删。",
            "goodTitle": "✅ 生产级写法：SET NX EX + UUID + Lua 原子验主解锁 + try/finally（超长任务配 Watchdog）",
            "goodCode": "UNLOCK_LUA = \"if redis.call('get', KEYS[1]) == ARGV[1] then return redis.call('del', KEYS[1]) else return 0 end\"\ntoken = str(uuid.uuid4())\nif await redis.set(key, token, nx=True, ex=30):\n    try:\n        await create_job_fast()  # 锁粒度压到毫秒级，绝不包住 20s LLM 调用！\n    finally:\n        await redis.eval(UNLOCK_LUA, 1, key, token)",
            "goodWhy": "原子占锁防死锁，Lua 验主防误删他人锁，try/finally 保必释，配合 PG 唯一约束/Fencing Token 彻底保安全。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "用 Redis 实现分布式锁时，为什么加锁要用 `SET key val NX EX`，解锁为什么必须用 Lua 脚本？",
                "keyPoints": ["SET NX EX 原子完成占坑与设过期防死锁", "val 存唯一 UUID 标记锁归属", "Lua 保证「校验归属 + 删除锁」两步原子执行，防误删他人锁"],
                "a": "加锁用 `SET key uuid NX EX 30` 是把占锁和设超时合并为单条原子命令，防止刚占锁进程崩溃导致永久死锁。解锁时必须验证 `value == 自己的 uuid` 防止超时醒来误删别人的锁；而把 `GET` 校验和 `DEL` 写进 **Lua 脚本**，借助 Redis 单线程执行保证两步中间绝不会被其他客户端插队。",
            },
            {
                "tier": "二面深挖",
                "q": "如果锁的过期时间设了 30 秒，但业务偶发跑了 40 秒，锁提前过期导致并发冲进来怎么办？",
                "keyPoints": ["看门狗(Watchdog)定时续期机制", "后台守护任务每隔 TTL/3 检查并 PEXPIRE 续命", "进程崩溃时看门狗同步消失，保证仍能到期释放不死锁"],
                "a": "引入类似 Redisson 的**看门狗（Watchdog）自动续期**：加锁成功后起一个后台异步续期协程，每隔 `TTL/3`（如 10 秒）通过 Lua 校验锁仍属于自己就把 TTL 用 `PEXPIRE` 重置为 30 秒，直到业务结束在 `finally` 中显式解锁并取消续期；一旦进程意外宕机，续期协程随之消亡，锁 30 秒后自动释放绝不死锁。",
            },
            {
                "tier": "三面工程",
                "q": "Redis 主从异步复制切换时，分布式锁可能会丢锁导致两个客户端同时持有锁，工程上怎么真正保住数据安全？",
                "keyPoints": ["承认 Redis 锁属 AP 弱一致模型（Redlock 仍有 GC/时钟漂移问题）", "高危场景靠 Fencing Token(单调递增令牌) + 数据库唯一约束/乐观锁兜底", "强一致分布式锁改用 etcd/ZooKeeper"],
                "a": "坦诚说明 Redis 属于 AP 模型、异步主从复制决定了它的分布式锁只能提供“尽最大努力的互斥”，即便 Redlock 在发生长时间 GC STW 或时钟回拨时也有安全漏洞。工程上真正的解法是「锁只用来降并发冲突，数据安全靠底层存储保底」：结合**单调递增的 Fencing Token（下游存储直接拒绝 `token <= last_token`）**或数据库 `version` 乐观锁 / `UNIQUE` 约束拦截迟到旧锁写入；如果确实需要强一致锁，换用基于 Raft 的 etcd。",
            },
        ],
        "interviewStandard": [
            "规范 Redis 分布式锁需四件套齐备：`SET key uuid NX EX` 原子加锁、Lua 脚本原子验主解锁、Watchdog 自动续期（Lua+`PEXPIRE`）、以及 `try/finally` 必释放且严控锁粒度。",
            "同时清楚 Redis 异步主从切换存在极小概率丢锁，因此关键写操作一定会叠加数据库唯一约束或 Fencing Token 做最终一致性兜底。",
        ],
    },

    "4.3.3": {
        "readingMin": 8,
        "intuition": "如果对方网站暂时打嗝（503），你立刻 1 秒钟狂敲 100 下门，只会把刚缓过劲的对方彻底敲晕！**指数退避（1s → 2s → 4s → 8s）**是礼貌地越等越久；**随机抖动（Jitter）**则是让 1000 个同时挨拒的人各自随机错开几秒再敲，彻底消灭「齐步冲锋把服务器再次打死」的**重试风暴**！",
        "deepSections": [
            {
                "title": "① 第一关：先做「可重试 vs 不可重试」黑白分流（别做傻重试！）",
                "body": "在写任何重试装饰器之前，先把异常分成黑白两派：",
                "bullets": [
                    "**绝对不重试（Fast-Fail）**：参数错（`400/422`）、没权限（`401` / 非限流 `403`）、资源不存在（`404`）、代码逻辑错（`ValueError/KeyError`）、以及**非幂等写接口的 `504` 超时**！重试只会白烧机器和制造重复数据。",
                    "**应当重试（Transient Faults）**：网络瞬断（`ConnectTimeout/ReadTimeout`）、限流（`429` 和带限流头的 `403`，**优先尊重 `Retry-After` 头！**）、服务端瞬时抖动（`502/503/504`，前提是请求幂等）。",
                ],
            },
            {
                "title": "② 为什么纯指数退避（2s, 4s, 8s）还不够？必须加随机抖动（Full Jitter）！",
                "body": "想象上游 LLM API 在 `12:00:00` 闪断了 1 秒，当时在途的 **1,000 个并发请求**同时收到 `503`！如果大家全用纯指数退避：它们会在 `12:00:02` 像军训踢正步一样**同时砸过来 1,000 个重试**，把刚恢复的上游再次一拳干趴；接着 `12:00:06` 又齐刷刷砸 1,000 个……这就是臭名昭著的**惊群/重试风暴（Retry Storm）**！",
                "bullets": [
                    "**AWS 推荐的 Full Jitter 公式**：`sleep_sec = random.uniform(0, min(cap, base * (2 ** attempt)))`——直接把 1,000 个并发均匀打散在整个时间窗口里，波峰瞬间削平！",
                ],
            },
            {
                "title": "③ 生产级重试防雪崩 4 道护栏（算清重试放大倍率！）",
                "body": "假设微服务链路 `A → B → C` 每层都配了「失败重试 3 次」（即每层共发 `1 初试 + 3 重试 = 4` 次）：只要 C 稍微抖动，经过 2 跳就会放大 **`4 × 4 = 16` 倍**，经过 3 跳更是放大到 **`4³ = 64` 倍**（即使仅算额外重试也是 `3³ = 27` 倍）——这就是经典的**重试放大效应（Retry Amplification）**！必须配齐 4 道护栏：",
                "bullets": [
                    "**1. 单层收敛重试**：整条调用链只在**最靠近上游或最外层边缘**那一层重试，中间层绝不叠加重试！",
                    "**2. 最大重试次数 + 全链路 Deadline 透传**：限死 `max_attempts = 3`，并透传剩余总截止时间（如总预算 15s，剩 1s 就别再发起需要 10s 的重试）。",
                    "**3. 重试预算（Retry Budget）**：限制全站额外重试流量占正常流量的比例上限（如 **≤ 10%**），超过预算直接停试，防止故障期越重试越雪崩。",
                    "**4. 熔断器（Circuit Breaker）**：与 Retry Budget 不同，熔断器按上游连续失败率/错误阈值直接“跳闸断开”（Closed → Open → Half-Open），瞬间切到 `mode=hybrid_rules` 无 LLM 降级兜底，不让上游继续雪上加霜！",
                ],
            },
        ],
        "codeDiff": {
            "title": "无脑固定间隔死循环重试 vs 状态码分级 + Full Jitter + Deadline 护栏",
            "lang": "python",
            "badTitle": "固定 sleep(1) 盲目重试所有报错",
            "badCode": "async def call_llm_bad(client, payload):\n    for _ in range(10):  # 坑1：10 次重试放大 10 倍流量！\n        r = await client.post(URL, json=payload)\n        if r.status_code == 200:\n            return r.json()\n        await asyncio.sleep(1.0)  # 坑2：401/422 也狂重试，且无 Jitter 齐步风暴！",
            "badWhy": "把 401/422 永久错误白试 10 遍、无随机抖动导致并发重试齐步打死上游、且没有总超时限制。",
            "goodTitle": "黑白分流 + 尊重 Retry-After + Full Jitter + 次数与总耗时封顶",
            "goodCode": "RETRYABLE = {429, 502, 503, 504}\n\nasync def fetch_with_backoff(client, method, url, *, is_idempotent=True, max_tries=3):\n    for attempt in range(max_tries):\n        try:\n            r = await client.request(method, url)\n            if r.status_code < 400:\n                return r\n            if r.status_code not in RETRYABLE or not is_idempotent:\n                r.raise_for_status()  # 400/401/404/422 或非幂等立刻失败！\n            retry_after = float(r.headers.get('Retry-After', 0))\n        except (httpx.ConnectTimeout, httpx.ReadTimeout) as exc:\n            if not is_idempotent or attempt == max_tries - 1:\n                raise exc\n            retry_after = 0\n        cap_wait = min(16.0, 0.5 * (2 ** attempt))\n        await asyncio.sleep(max(retry_after, random.uniform(0, cap_wait)))",
            "goodWhy": "严格区分可重试错误与幂等前提，优先遵守上游 Retry-After，用 Full Jitter 打散并发波峰并限制重试放大倍率。",
        },
        "codeLang": "python",
        "codeExample": "# AWS Full Jitter + Retry-After + Deadline 预算守卫\ndeadline = time.monotonic() + 15.0\nfor attempt in range(3):\n    wait = max(retry_after, random.uniform(0, min(16.0, 0.5 * (2 ** attempt))))\n    if time.monotonic() + wait >= deadline:\n        raise TimeoutError('deadline_exceeded')\n    await asyncio.sleep(wait)",
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "调用外部 API 失败时，哪些错误应该重试，哪些绝对不能重试？为什么重试一定要有幂等前提？",
                "keyPoints": ["429/502/503/504 与网络超时可重试", "400/401/404/422 快速失败", "非幂等写操作超时可能对方已成功，盲重试造脏数据"],
                "a": "只有瞬时故障（`429`、`502/503/504`、连接/读超时）才值得重试；`400/401/404/422` 属于客户端永久性错误，必须快速失败。并且重试写操作必须具备幂等性（如带 `Idempotency-Key`），因为超时不代表服务端没执行，非幂等盲重试会制造重复订单或重复评论。",
            },
            {
                "tier": "二面深挖",
                "q": "为什么已经用了指数退避（2s、4s、8s），生产环境还必须在等待时间里加上随机抖动（Jitter）？",
                "keyPoints": ["避免惊群效应与重试风暴(Retry Storm)", "同一时刻失败的千级请求若同步退避会齐步再次打垮刚恢复的上游", "Full Jitter = random(0, min(cap, base*2^n)) 均匀打散波峰"],
                "a": "当上游服务发生 1 秒闪断，同时失败的上千个请求如果都用完全相同的 2s、4s、8s 等待时间，会在 2 秒后像齐步走一样同时涌回来二次击垮刚恢复的上游（重试风暴）。叠加 Full Jitter（在 `[0, min(cap, base * 2^attempt)]` 内均匀随机）能把尖峰流量平滑摊开，大幅提升系统恢复成功率。",
            },
            {
                "tier": "三面工程",
                "q": "微服务链路有 A → B → C 三层调用，如果每一层都各自配置了「失败重试 3 次」，当 C 出现卡顿时会发生什么灾难？怎么治理？",
                "keyPoints": ["重试放大效应：每层 1+3=4 次，2 跳 4×4=16 倍，3 跳 4³=64 倍（仅重试也达 3³=27 倍）雪崩", "只在最外层边缘或单层收敛重试", "透传统一 Deadline + 配置重试预算(如额外流量 ≤ 10%) + 熔断降级"],
                "a": "会发生灾难性的**重试放大（Retry Amplification）**：每层「1 次初试 + 3 次重试 = 4 倍请求」，A→B→C 两跳即放大 **4×4 = 16 倍**，三跳叠加高达 **4³ = 64 倍**（仅算额外重试也有 3³ = 27 倍），瞬间把整个集群雪崩干死！治理方案：① 收敛重试层（只在单层重试，外层不叠重试）；② 全链路透传剩余 Deadline；③ 配 **Retry Budget（限制额外重试流量 ≤ 10%）** 与 **Circuit Breaker 熔断器**，错误率超标立刻停止重试切 `mode=hybrid_rules` 降级。",
            },
        ],
        "interviewStandard": [
            "重试机制必须严守「黑白分流 + 幂等前提 + 尊重 `Retry-After` + Full Jitter 指数退避」，既不白试 4xx 永久错误，也绝不制造并发重试风暴。",
            "在多层调用链路中需防范重试放大雪崩（单层收敛重试），并结合 Deadline 透传、Retry Budget（≤10%）与熔断降级保护脆弱上游。",
        ],
    },

    # ==================== W04: TREES & ENGINEERING HAND-CODING ====================
    "4.4.1": {
        "readingMin": 8,
        "intuition": "二叉树遍历其实就两大家族：**DFS（前/中/后序递归）**像「一条胡同走到黑再回头」，三者的唯一区别只是**你什么时候把当前节点的值记到本子上**（进门记=前序、左屋逛完记=中序、左右全逛完出门记=后序）；**BFS（层序遍历）**像「水波一圈圈往外荡」，靠队列每次记住「这一层有几个节点」就能一层层精准打包！",
        "deepSections": [
            {
                "title": "① 递归 DFS 前/中/后序：3 行代码秒通，顺便记住 BST 的大招！",
                "body": "写递归遍历别在脑子里硬人肉展开 10 层调用栈，只需相信递归函数定义：`dfs(node)` 会帮你按规则走完以 `node` 为根的整棵子树！",
                "bullets": [
                    "**前序（根-左-右）**：适合「先处理自己、再把信息往下传」（如路径总和、复制树）。",
                    "**中序（左-根-右）**：**二叉搜索树（BST）的中序遍历结果一定是严格递增有序数组！** 这条性质能直接秒杀 LC 98 验证 BST、LC 230 第 K 小元素！",
                    "**后序（左-右-根）**：适合「必须先收集完左右孩子的汇报，才能算出自己答案」（如树的最大深度、直径、最近公共祖先 LCA！）。",
                ],
            },
            {
                "title": "② BFS 层序遍历（LC 102）：`for _ in range(len(q)):` 是灵魂！",
                "body": "用 `q = deque([root])` 装节点。新手最常困惑「队列里上一层和下一层混在一起，怎么分开打包？」答案就一行代码：在每轮 `while q:` 开头**立刻锁死本层人数 `level_size = len(q)`**，然后写一个 `for _ in range(level_size):` 只弹出这 `level_size` 个人（顺手把它们的孩子追加到队尾），这轮循环结束刚好收齐完整的一层！",
            },
            {
                "title": "③ 面试进阶：不用递归，用显式栈写迭代中序遍历（LC 94）",
                "body": "如果面试官说「不许用递归，怕树太深爆栈」，记住迭代中序 6 行模板：**① `while cur:` 一路向左压栈到底 → ② 弹出栈顶 `cur` 访问 → ③ `cur = cur.right` 转向右子树重复**！这套写法时间 O(n)、空间 O(h)，彻底免疫 Python 1000 层递归上限！",
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "二叉树层序遍历（BFS）里，怎么把每一层的节点准确放进不同的子列表？为什么必须用 `collections.deque`？",
                "keyPoints": ["每轮循环开头先记录 size = len(q)", "内层循环严格弹出 size 个节点即当前一整层", "deque.popleft() 为 O(1)，避免 list.pop(0) 退化 O(n)"],
                "a": "在 `while q:` 外层循环刚开始时，队列里恰好只装着当前这一层的全部节点，所以先锁死 `size = len(q)`，内层 `for _ in range(size):` 精确弹出本层节点并把它们的左右孩子入队尾即可自然分层。队列必须用 `deque` 保证 `popleft()` O(1)，避免 `list.pop(0)` 退化。",
            },
            {
                "tier": "二面深挖",
                "q": "如果不允许用递归，你怎么用显式栈手写二叉树的中序遍历（LC 94）？前序和后序迭代又怎么变？",
                "keyPoints": ["中序：一路向左压栈 -> 弹栈访问 -> 转向右子树", "前序：弹栈即访问，先压右孩子再压左孩子", "后序：按「根-右-左」跑完反转结果，或记录 prev_visited 指针"],
                "a": "迭代中序：维护指针 `cur` 与栈 `st`，只要 `cur` 非空就一路压栈并 `cur = cur.left`；触底后弹栈访问该节点，再让 `cur = node.right`。迭代前序更简单，弹栈即访问，压栈时**先压右再压左**（后进先出保证先出左）。后序可复用前序改为「根-右-左」再整体反转，或用 `prev` 指针标记右子树已访问避免重复压栈。",
            },
            {
                "tier": "三面工程",
                "q": "在 Python 里如果遇到一棵退化成单链表的 5 万个节点的偏斜二叉树，递归遍历会发生什么？怎么处理？",
                "keyPoints": ["触发 RecursionError（Python 默认递归栈深 1000）", "最好改写成显式栈迭代 DFS 或 BFS", "仅在笔试临时救急可用 sys.setrecursionlimit"],
                "a": "Python 默认最大递归深度仅 1,000，退化成单链表的 5 万节点树会直接炸 `RecursionError`。工程上绝不靠盲目调大 `sys.setrecursionlimit`（仍可能把进程 C 栈打爆段错误），而是改写为**堆内存上的显式栈迭代遍历**，内存弹性大且安全可控。",
            },
        ],
        "interviewStandard": [
            "DFS 前/中/后序本质是访问当前节点的时机不同，其中 BST 中序严格递增、需要汇总子树信息优先用后序；BFS 层序靠锁定每轮 `len(q)` 精准分层。",
            "面对超深偏斜树，Python 递归会撞 1,000 层栈限，应掌握「一路向左压栈 + 弹栈转右」的显式栈迭代模板。",
        ],
    },

    "4.4.2": {
        "readingMin": 9,
        "intuition": "刷透所有树形递归题只需掌握**一套万能老板思维**：你（当前节点）什么脏活累活都别自己从头算，只问左助手要一个汇报 `L = dfs(left)`，问右助手要一个汇报 `R = dfs(right)`，然后把 `L`、`R` 和你自己合起来算两件事：**① 顺手更新一下全局答案（比如直径）；② 按约定向上级老板汇报你自己的高度/结果！**",
        "deepSections": [
            {
                "title": "① 6 道高频母题一套递归思维全打穿！",
                "body": "别一题背一个代码，看清它们全是同一个套路的变形：",
                "bullets": [
                    "**最大深度（LC 104）**：`1 + max(depth(left), depth(right))`（后序汇总）。",
                    "**翻转二叉树（LC 226）**：交换左右孩子，再递归翻转左右子树。",
                    "**对称二叉树（LC 101）**：写双指针辅助函数 `is_mirror(p, q)`——要求 `p.val == q.val` 且 **外侧对等 `is_mirror(p.left, q.right)`** 且 **内侧对等 `is_mirror(p.right, q.left)`**！",
                    "**二叉树直径（LC 543，极易错！）**：经过当前节点的最长路径 = **`左子树最大深度 + 右子树最大深度`**（注意可能根本不经过总根节点！），所以在后序求深度的同时用 `ans = max(ans, L + R)` 更新全局最大直径，而函数返回值依然向上汇报 **`1 + max(L, R)`**！",
                    "**右视图（LC 199）**：BFS 层序取每层最后一个节点，或 DFS 按「**根 → 右 → 左**」先走右边，第一次到达新深度 `depth == len(res)` 时立刻记下它！",
                ],
            },
            {
                "title": "② 面试头号经典坑：验证二叉搜索树（LC 98）为什么只比父子直接报错？",
                "body": "90% 新手顺手写出 `if root.left.val < root.val < root.right.val`——**直接挂掉！** 看反例：根节点是 `5`，右孩子是 `6`，但 `6` 的左孩子是 **`3`**！虽然 `3 < 6` 满足局部父子关系，但 `3` 落在了 `5` 的右子树里（必须全部 `> 5`），整棵树根本不是合法 BST！",
                "bullets": [
                    "**正确写法 1（区间上下界递归）**：给每个节点传合法范围 `(low, high)`：往左走收紧上界 `(low, node.val)`，往右走收紧下界 `(node.val, high)`！",
                    "**正确写法 2（中序严格递增）**：跑中序遍历，记住上一个访问的值 `prev`，只要发现 `node.val <= prev` 立刻判 `False`！（注意是 `<=`，BST 不允许相等！）",
                ],
            },
        ],
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "验证二叉搜索树（LC 98）时，为什么只判断 `root.left.val < root.val < root.right.val` 是错的？怎么正确写？",
                "keyPoints": ["BST 要求整棵左子树全部小于根、整棵右子树全部大于根", "反例：根5 -> 右6 -> 左3 局部合法但全局非法", "解法1 传递区间 (low, high)；解法2 中序遍历严格递增"],
                "a": "因为 BST 约束的是**整棵子树**而不是仅限直属左右孩子（例如根 5、右孩子 6、6 的左孩子是 3，局部看 3<6 合法，但 3 在 5 的右子树里违背了 >5！）。正确解法一是自顶向下传递合法上下界 `(low, high)`；解法二是利用「BST 中序遍历严格递增」，只需比较当前值必须严格大于前驱 `prev`。",
            },
            {
                "tier": "二面深挖",
                "q": "求二叉树直径（LC 543）和二叉树最大路径和（LC 124）有什么共同套路？为什么返回值和全局答案更新不是同一个表达式？",
                "keyPoints": ["最优路径可以在任意节点拐弯(左+根+右)", "但返回给父节点时只能挑单边(max(左,右)+自己)不能分叉", "最大路径和还需用 max(0, gain) 丢弃负贡献子树"],
                "a": "两题共用「后序汇报单边、顺手结算双边拐弯」的套路：经过当前节点的完整路径可以同时连接左右两支（`L + R` 或 `L + R + node.val`），用来更新全局最大值；但向父节点汇报时路径不能分叉，只能返回更优的那一条单边（`max(L, R) + 1` 或 `max(L, R) + node.val`）。LC 124 只需额外对负值子树取 `max(0, dfs(child))` 即可舍弃拖后腿分支。",
            },
            {
                "tier": "三面工程",
                "q": "求二叉树的最近公共祖先（LC 236 LCA），递归函数返回值的精确语义是什么？如果节点很大且查询百万次，怎么优化？",
                "keyPoints": ["返回子树中发现的 p/q 或它们的 LCA，都没找到返 None", "左右子树各找到一个时当前 root 就是 LCA", "海量高频查询可预处理父指针倍增(Binary Lifting)做到 O(log N) 单次查询"],
                "a": "`lca(root, p, q)` 的定义是「在这棵子树里寻找 p 或 q，若两边都找到了就返回最近的交汇点 root，只找到一边就向上透传那一侧结果，都没找到返 None」。如果静态树面临百万次 LCA 查询，可通过欧拉序 + RMQ 或**树上倍增（Binary Lifting）**预处理，将单次查询从 O(N) 降到 O(log N)。",
            },
        ],
        "interviewStandard": [
            "树形递归分清「自顶向下传约束（如 LC 98 上下界、路径和）」与「自底向上后序汇报（如深度、直径、LCA）」两大范式。",
            "LC 98 牢记不能只判直属父子而必须传 `(low, high)` 或查中序严格递增；直径/最大路径和牢记「全局算双边、返回只挑单边」。",
        ],
    },

    "4.4.3": {
        "readingMin": 10,
        "intuition": "这两道是 2026 大厂后端一面**比 LeetCode 更爱考的「真实工程手撕」**：**令牌桶限流器**就像游乐园检票口——后台按固定速率往桶里放票（最多囤 `capacity` 张防无限积攒），来一个请求摸一张票，没票就拒，既控平均速率又允许合理突发；**带 TTL 的 LRU** 就是在 LC 146 每个节点上贴张保质期标签！",
        "deepSections": [
            {
                "title": "① 令牌桶限流器（Token Bucket）：面试手写 20 行核心公式（不用起后台线程！）",
                "body": "新手最大的误区就是「写个后台线程每秒往桶里塞令牌」——**大错特错！** 线程调度既不准又浪费资源！工业级写法是**惰性按需补票（Lazy Refill）**：只在请求到来那一刻，用 `now = time.monotonic()`（**一定要用单调时钟 `monotonic`，别用 `time.time()` 防 NTP 校时回拨算出负时间差！**）算出距上次过了多久，瞬间补齐应得的令牌：",
                "bullets": [
                    "**核心 3 行**：① `elapsed = now - self.last_ts` → ② `self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)` → ③ `self.last_ts = now`；如果 `self.tokens >= cost`，扣减返回 `True`，否则拒绝返回 `False`！",
                    "**令牌桶 vs 漏桶 vs 滑动窗口**：**令牌桶**允许一定程度的突发流量（把桶里囤好的票一口气花掉）；**漏桶**强行按恒定水滴流速整形（完全抹平突发，适合保护脆弱下游）；**滑动窗口**统计最近 T 秒请求数（Redis ZSet 可实现），消除固定窗口临界点双倍突发漏洞。",
                ],
            },
            {
                "title": "② 怎么把单机令牌桶改造成「分布式集群限流」？高并发单锁瓶颈怎么破？",
                "body": "① **分布式升级**：把 `tokens` 和 `last_ts` 存进 Redis Hash，上面那 3 行「读取 → 按时间补票 → 扣减写回」打包成一个 **Redis Lua 脚本**原子执行，所有网关节点共享同一把精确令牌桶！② **高并发锁竞争三招优化**：",
                "bullets": [
                    "**按租户哈希分段锁（Striped / Sharded Lock）**：把单把全局 `threading.Lock` 按 `tenant_id / api_key` 拆成 64/128 把互不干扰的小锁，分散竞争。",
                    "**超热 Key 本地批量预支（Local Batch Quota）**：分布式热点 Key 下，本地节点每次向 Redis 批量预支 **50–100 张令牌**并在本地原子扣减，扣完再领，直接把 Redis QPS 压低 50–100 倍！",
                    "**单线程 `asyncio` 天然免锁边界**：在单线程 `asyncio` 事件循环里，只要 `allow()` 内部是纯内存算术、**中间没有任何 `await` 让出控制权**，本身就不会发生协程交错切换，天然免线程锁！",
                ],
            },
            {
                "title": "③ 带 TTL 过期的 LRU 缓存：为什么不能只靠 `get()` 时顺手删？",
                "body": "在 LC 146 双向链表（或 Python `OrderedDict`）节点上多加一个 `expire_at = time.monotonic() + ttl` 字段：`get(k)` 时如果发现 `now >= node.expire_at`，立刻摘除节点、删哈希表并返回 `-1`（**惰性删除**；**避坑**：用 `OrderedDict` 手写时，**必须先判过期再决定要不要 `move_to_end(k)`**，别把已过期 Key 误刷成最新活跃！）。**面试官必追问**：如果写入了 10 万个过期键以后再也没人 `get` 它们，内存会不会一直被占着涨爆？**双管齐下解法**：① `put` 触发淘汰时，先优先清理过期节点；② 维护一个按 `expire_at` 排序的小顶堆（或参考 Redis 每次随机抽样几个 Key），后台/写入时顺手批量清理最先到期的冷门过期键！",
            },
        ],
        "codeDiff": {
            "title": "后台定时线程 + time.time() 易漂移 vs 单调时钟 Lazy Refill 令牌桶",
            "lang": "python",
            "badTitle": "用 time.time() 且无锁并发超发",
            "badCode": "class BadBucket:\n    def allow(self):\n        now = time.time()  # 坑1：NTP 校时回拨导致 elapsed 变负数！\n        # 坑2：无线程锁保护，多线程并发读到 tokens=1 双双放行超发！\n        self.tokens = min(self.cap, self.tokens + (now - self.last) * self.rate)\n        self.last = now\n        if self.tokens >= 1:\n            self.tokens -= 1\n            return True\n        return False",
            "badWhy": "系统时钟回拨会让令牌数倒扣；多线程无锁并发读改写会导致竞态超发；分布式多节点间无法共享配额。",
            "goodTitle": "time.monotonic() 惰性补票 + 锁保护（分布式则平移进 Redis Lua）",
            "goodCode": "import threading, time\n\nclass TokenBucket:\n    def __init__(self, rate: float, capacity: float):\n        self.rate = rate\n        self.capacity = capacity\n        self.tokens = capacity\n        self.last_ts = time.monotonic()\n        self._lock = threading.Lock()\n\n    def allow(self, cost: float = 1.0) -> bool:\n        with self._lock:\n            now = time.monotonic()\n            self.tokens = min(self.capacity, self.tokens + (now - self.last_ts) * self.rate)\n            self.last_ts = now\n            if self.tokens >= cost:\n                self.tokens -= cost\n                return True\n            return False",
            "goodWhy": "零后台线程开销，time.monotonic() 免疫时钟回拨，锁保并发原子性，且同样逻辑可无缝迁移到 Redis Lua 实现分布式限流。",
        },
        "interviewTree": [
            {
                "tier": "一面基础",
                "q": "令牌桶、漏桶和滑动窗口限流有什么区别？单机令牌桶为什么要用 `time.monotonic()` 而不是 `time.time()`？怎么改成分布式？",
                "keyPoints": ["令牌桶允许桶容量内突发；漏桶严格匀速整形；滑动窗口消除固定窗口边界突发", "monotonic 单调递增免疫 NTP 时钟回拨", "分布式把状态存 Redis 并用 Lua 原子执行补票+扣减"],
                "a": "令牌桶允许在平均速率受控下承受一定的突发流量（消费积攒的令牌），漏桶则强制按恒定速率流出彻底平滑突发，滑动窗口用于精确统计最近 T 秒请求数防固定窗口边界双倍冲击。单机必须用单调递增的 `time.monotonic()` 防止 NTP 校时回拨算出负时间差；改分布式时将 `(tokens, last_ts)` 存 Redis，用 **Lua 脚本**原子执行补票与扣减。",
            },
            {
                "tier": "二面深挖",
                "q": "带 TTL 过期的 LRU 如果写入了大量过期 Key 之后一直没人 `get` 访问，内存会不会被它们白白占满？怎么优化？",
                "keyPoints": ["纯惰性删除无法清理永不访问的冷过期键", "优化1：配按 expire_at 排序的小顶堆在写入/后台定时弹掉到期键", "优化2：参考 Redis 定期随机抽样清理，并在容量满淘汰前优先清过期键"],
                "a": "如果只做 `get` 时的惰性删除，永远不再被访问的过期键就会一直赖在内存里直到被 LRU 挤出去。工程优化是「惰性 + 主动清理」结合：可以维护一个按 `expire_at` 排序的小顶堆（或学 Redis 定时随机抽样），在每次 `put` 顺手清理堆顶已过期元素，或由轻量后台定时任务回收，兼顾内存与延迟。",
            },
            {
                "tier": "三面工程",
                "q": "高并发下 `TokenBucket` 的单把全局 `Lock` 成了热点瓶颈，怎么进一步优化吞吐？",
                "keyPoints": ["按租户/接口 Key 哈希分片(Striped Lock)分散锁竞争", "热 Key 场景采用本地批量预支令牌(每次向中心申请 100 张本地扣完再申请)", "异步单线程事件循环下协程内无 await 的同步代码块天然免锁"],
                "a": "三招递进优化：① 按 `tenant_id / route` 做**分段锁（Sharded Lock）**把单把大锁拆成 64/128 把互不干扰的小锁；② 分布式超热 Key 场景采用**本地批量预支（Local Batch Quota）**——本地节点一次向 Redis 预领 50 个令牌，本地原子扣减完再去领，把 Redis QPS 压低 50 倍；③ 若运行在单线程 `asyncio` 内且 `allow()` 全内存无 `await`，天然无并发切换无需线程锁。",
            },
        ],
        "interviewStandard": [
            "手写令牌桶采用 `time.monotonic()` 惰性按需补票（零后台线程、防时钟回拨），分布式场景直接将补票与扣减放进 Redis Lua 脚本保证原子性。",
            "带 TTL 的 LRU 需结合「`get` 惰性过期 + 堆/抽样定期回收」防止冷过期键泄漏内存，高并发锁竞争通过分片锁与本地批量预支令牌化解。",
        ],
    },
}

V11_MASTER_NOTES.update(V11_W04_NOTES)

from knowledge_textbook_v12_takeaways_v11 import V11_CORE_TAKEAWAYS
from knowledge_textbook_v12_w1_w3 import V12_W1_W3_NOTES
from knowledge_textbook_v12_w5 import V12_W5_NOTES
from knowledge_textbook_v12_w6_w8 import V12_W6_W8_NOTES
from knowledge_textbook_v12_w9_w13 import V12_W9_W13_NOTES

for _code, _takeaways in V11_CORE_TAKEAWAYS.items():
    if _code in V11_MASTER_NOTES and not V11_MASTER_NOTES[_code].get("coreTakeaways"):
        V11_MASTER_NOTES[_code]["coreTakeaways"] = _takeaways

V11_MASTER_NOTES.update(V12_W1_W3_NOTES)
V11_MASTER_NOTES.update(V12_W5_NOTES)
V11_MASTER_NOTES.update(V12_W6_W8_NOTES)
V11_MASTER_NOTES.update(V12_W9_W13_NOTES)


def apply_v11_master_textbook(node: dict[str, Any], rich: dict[str, Any]) -> dict[str, Any]:
    """Overlay V11+V12 exam-aligned, zero-duplication master textbook notes across all 158 catalog nodes."""
    code = str(node.get("code") or "").strip()
    override = V11_MASTER_NOTES.get(code)
    if not override:
        return rich

    out = copy.deepcopy(rich)
    for key in (
        "readingMin",
        "intuition",
        "kidAnalogy",
        "tinyExample",
        "coreTakeaways",
        "deepSections",
        "comparison",
        "codeDiff",
        "codeLang",
        "codeExample",
        "codeOutput",
        "blindDrill",
        "mathBox",
        "projectAnchor",
        "interviewTree",
        "interviewStandard",
    ):
        if key in override and override[key] is not None:
            out[key] = copy.deepcopy(override[key])

    # Keep interviewQA in sync so no stale sibling QAs leak beneath the aligned interviewTree
    if "interviewTree" in override:
        out["interviewQA"] = [
            {"q": t["q"], "a": t["a"]}
            for t in override["interviewTree"]
            if t.get("q") and t.get("a")
        ]
    out["v11Aligned"] = True
    return out
