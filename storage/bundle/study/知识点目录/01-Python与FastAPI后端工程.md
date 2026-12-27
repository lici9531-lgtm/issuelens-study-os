# 01. Python 与 FastAPI 后端工程

> **对应周次**：W01–W02（主学实战），W05（补异步底层与 GIL 原理）  
> **学习底线**：不要去背所有框架 API，会搭清晰的分层工程、理解异步 IO 不阻塞、能讲清 Pydantic 校验与 FastAPI 生命周期即可。

---

## 1. 现代 Python 工程规范（W01）
- [ ] `[P0]` **包与虚拟环境管理**：使用 `uv` 初始化项目、`pyproject.toml` 依赖管理与锁文件。
- [ ] `[P0]` **类型注解（Type Hints）**：`list[str]`、`dict[str, Any]`、`str | None`、`Literal`、`TypedDict`、`Enum`。
- [ ] `[P0]` **模块化分层**：路由层（api） / 业务服务层（service） / 数据访问层（db/repo） / 配置层（core）解耦，不把所有代码塞进 `main.py`。
- [ ] `[P1]` **环境变量与配置管理**：使用 `pydantic-settings` 从 `.env` 读取 API Key、数据库连接串（严禁硬编码密钥进 Git）。

## 2. Pydantic v2 数据校验（W01–W02，项目核心优势）
- [ ] `[P0]` `BaseModel` 定义请求体、响应体与内部 DTO。
- [ ] `[P0]` `Field` 约束（长度、数值范围、默认值）与自定义校验器（`@field_validator` / `@model_validator`）。
- [ ] `[P0]` 序列化与反序列化：`model_validate`、`model_validate_json`、`model_dump(mode="json")`。
- [ ] `[P1]` 用 Pydantic 校验 LLM 输出 JSON 并捕获 `ValidationError` 触发纠错重试。

## 3. FastAPI 实战核心（W01–W04）
- [ ] `[P0]` 路由组织（`APIRouter`）、路径参数、查询参数、请求体与响应模型（`response_model`）。
- [ ] `[P0]` 依赖注入（`Depends`）：注入异步数据库 Session、Redis 客户端、限流检查。
- [ ] `[P0]` 生命周期管理（`lifespan`）：应用启动时初始化连接池，退出时优雅关闭连接。
- [ ] `[P0]` 全局异常处理与统一错误码返回结构（不向前端直接抛 500 堆栈）。
- [ ] `[P1]` 异步 HTTP 客户端 `httpx.AsyncClient`（用于调 GitHub API 与 LLM API，设置连接超时与读超时）。
- [ ] `[P2]` 中间件（Middleware）：给每个请求自动注入 `trace_id` 并记录接口耗时。

## 4. Python 并发与语言底层（W05，面试必问）
- [ ] `[P0]` **进程 vs 线程 vs 协程**的本质区别与适用场景（CPU 密集 vs IO 密集）。
- [ ] `[P0]` **GIL（全局解释器锁）**：为什么存在？为什么多线程在 IO 密集场景仍有效、在 CPU 密集场景受限？
- [ ] `[P0]` **`asyncio` 事件循环原理**：`async/await` 协程切换机制，底层如何依赖操作系统的 IO 多路复用（`epoll/kqueue`）。
- [ ] `[P0]` **FastAPI 异步避坑必考题**：在 `async def` 里调用同步阻塞库（如 `requests.get` 或 `time.sleep`）为什么会卡死整个服务？如何正确处理？
- [ ] `[P1]` Python 内存管理：引用计数 + 标记清除/分代垃圾回收（解决循环引用）。
- [ ] `[P1]` 常用进阶语法：装饰器、上下文管理器（`with / async with`）、生成器（`yield` 节省内存）、浅拷贝与深拷贝。
