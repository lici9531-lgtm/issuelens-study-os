"""
IssueLens 研习手账 V8.2 — Official Local `agy acp` Bridge (Agent Client Protocol)
- Strictly compliant: spawns the official unmodified `agy acp --stdio --sandbox` binary locally.
- Zero credential/token extraction, zero proxying, zero external network exposure.
- HARD LOCALHOST-ONLY GATE: validates loopback peer IP, Host, Origin, Sec-Fetch-Site, and rejects all proxy headers.
- Isolated empty sandbox cwd (`storage/acp_sandbox/`) so secrets/source files are never exposed to the subprocess.
- Chat-only safety: any server-initiated tool `session/request_permission` is automatically cancelled.
"""

from __future__ import annotations

import atexit
import json
import os
import queue
import shutil
import subprocess
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any, Generator

from v7_engine import is_auth_enabled

ROOT_DIR = Path(__file__).resolve().parent
ACP_SANDBOX_DIR = ROOT_DIR / "storage" / "acp_sandbox"
MAX_ACTIVE_SESSIONS = 12
PROMPT_TIMEOUT_SECONDS = 90.0

_LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}
_LOOPBACK_IPS = {"127.0.0.1", "::1", "::ffff:127.0.0.1"}

_PROXY_HEADERS = (
    "x-forwarded-for",
    "x-forwarded-host",
    "x-forwarded-proto",
    "x-forwarded-port",
    "x-real-ip",
    "cf-connecting-ip",
    "true-client-ip",
    "x-client-ip",
    "cdn-loop",
    "via",
    "forwarded",
)


def find_agy_binary() -> str | None:
    found = shutil.which("agy")
    if found:
        return found
    candidate = Path.home() / ".local" / "bin" / "agy"
    if candidate.exists() and os.access(candidate, os.X_OK):
        return str(candidate)
    return None


def _parse_host_header(raw_host: str) -> tuple[str, int | None]:
    h = str(raw_host or "").strip()
    if not h:
        return "", None
    parsed = urllib.parse.urlparse(f"http://{h}")
    return (parsed.hostname or "").lower().strip("[]"), parsed.port


def is_local_acp_allowed(headers: Any, client_ip: str) -> tuple[bool, str]:
    """Strict compliance & CSRF/DNS-rebinding boundary: official local `agy acp` is localhost-only."""
    if is_auth_enabled():
        return False, "云端/多端鉴权模式下已自动禁用本机 agy acp（合规边界：不可将个人 OAuth 登录态暴露至公网，请使用一键复制 Prompt 或可选 API Key）"

    ip_clean = str(client_ip or "").strip()
    if ip_clean not in _LOOPBACK_IPS:
        return False, "本机 agy acp 仅允许电脑本机 localhost 直接访问"

    if headers is not None:
        for hdr in _PROXY_HEADERS:
            if headers.get(hdr) is not None:
                return False, "检测到反向代理/隧道转发头，为遵守合规边界已自动禁用本机 agy acp"

        # Anti-DNS-rebinding: Host header MUST be loopback
        host_hdr = str(headers.get("Host", "") or "").strip()
        if host_hdr:
            host_name, host_port = _parse_host_header(host_hdr)
            if host_name not in _LOOPBACK_HOSTS:
                return False, "Host 头非本机回环地址，已拒绝访问本机 agy acp"
        else:
            host_name, host_port = "localhost", None

        # Anti-CSRF: validate Origin and Sec-Fetch-Site when present
        origin_hdr = str(headers.get("Origin", "") or "").strip()
        if origin_hdr:
            try:
                po = urllib.parse.urlparse(origin_hdr)
                o_host = (po.hostname or "").lower().strip("[]")
                if po.scheme not in ("http", "https") or o_host not in _LOOPBACK_HOSTS:
                    return False, "跨站 Origin 被拒绝访问本机 agy acp"
                if host_port is not None and po.port is not None and po.port != host_port:
                    return False, "跨端口 Origin 被拒绝访问本机 agy acp"
            except Exception:
                return False, "Origin 头格式非法"

        sfs = str(headers.get("Sec-Fetch-Site", "") or "").strip().lower()
        if sfs and sfs not in ("same-origin", "none"):
            return False, "跨站请求（Sec-Fetch-Site）被拒绝访问本机 agy acp"

    if not find_agy_binary():
        return False, "未检测到本机官方 agy CLI（安装并登录官方 agy 后即可自动启用）"

    return True, ""


class LocalAcpBridge:
    """Thread-safe singleton managing one official `agy acp --stdio --sandbox` subprocess."""

    def __init__(self) -> None:
        self._startup_lock = threading.Lock()
        self._lock = threading.RLock()
        self._write_lock = threading.Lock()
        self._proc: subprocess.Popen[str] | None = None
        self._reader_thread: threading.Thread | None = None
        self._stderr_thread: threading.Thread | None = None
        self._next_id = 1
        self._pending: dict[int, queue.Queue[dict[str, Any]]] = {}
        self._session_streams: dict[str, queue.Queue[dict[str, Any]]] = {}
        self._session_order: list[str] = []
        self._cached_models: list[dict[str, str]] = []
        self._cached_current_model: str = ""
        self._cached_tier: str = ""
        self._initialized = False

    def status(self, headers: Any, client_ip: str) -> dict[str, Any]:
        allowed, reason = is_local_acp_allowed(headers, client_ip)
        binary = find_agy_binary()
        with self._lock:
            running = self._proc is not None and self._proc.poll() is None and self._initialized
            return {
                "available": allowed,
                "running": running,
                "localOnly": True,
                "binary": Path(binary).name if binary else "",
                "models": list(self._cached_models),
                "currentModel": self._cached_current_model,
                "tier": self._cached_tier,
                "activeSessions": len(self._session_order),
                "reason": "" if allowed else reason,
            }

    def _ensure_started(self) -> None:
        with self._lock:
            if self._proc is not None and self._proc.poll() is None and self._initialized:
                return
        with self._startup_lock:
            with self._lock:
                if self._proc is not None and self._proc.poll() is None and self._initialized:
                    return
                self._stop_locked()
                binary = find_agy_binary()
                if not binary:
                    raise RuntimeError("未找到本机官方 agy CLI")

                ACP_SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
                self._proc = subprocess.Popen(
                    [binary, "acp", "--stdio", "--sandbox"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    cwd=str(ACP_SANDBOX_DIR),
                )
                self._next_id = 1
                self._pending.clear()
                self._session_streams.clear()
                self._session_order.clear()
                self._initialized = False

                proc_ref = self._proc
                self._reader_thread = threading.Thread(
                    target=self._reader_loop, args=(proc_ref,), daemon=True, name="agy-acp-reader"
                )
                self._reader_thread.start()
                self._stderr_thread = threading.Thread(
                    target=self._drain_stderr, args=(proc_ref,), daemon=True, name="agy-acp-stderr"
                )
                self._stderr_thread.start()

            # Perform ACP initialize handshake under _startup_lock (while _lock stays free for _reader_loop)
            res = self._rpc_call(
                "initialize",
                {
                    "protocolVersion": 1,
                    "clientCapabilities": {},
                    "clientInfo": {"name": "issuelens-study-os", "version": "8.2"},
                },
                timeout=20.0,
            )
            if "error" in res:
                self.shutdown()
                raise RuntimeError(f"ACP initialize 失败: {res['error']}")
            with self._lock:
                self._initialized = True

    def _drain_stderr(self, proc: subprocess.Popen[str]) -> None:
        if not proc.stderr:
            return
        try:
            for _ in proc.stderr:
                pass
        except Exception:
            pass

    def _send_json(self, obj: dict[str, Any]) -> None:
        with self._write_lock:
            proc = self._proc
            if not proc or proc.poll() is not None or not proc.stdin:
                raise RuntimeError("agy acp 进程未运行")
            proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
            proc.stdin.flush()

    def _reader_loop(self, proc: subprocess.Popen[str]) -> None:
        if not proc.stdout:
            return
        try:
            for raw_line in proc.stdout:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except Exception:
                    continue
                if not isinstance(msg, dict):
                    continue

                # 1. Server-to-client RPC request (e.g. session/request_permission) -> strictly deny for chat-only safety!
                if "method" in msg and "id" in msg:
                    req_id = msg["id"]
                    method = msg.get("method", "")
                    if method == "session/request_permission":
                        opts = (msg.get("params") or {}).get("options") or []
                        reject_id = next(
                            (o.get("optionId") for o in opts if isinstance(o, dict) and o.get("kind") in ("reject_once", "reject_always")),
                            None,
                        )
                        outcome = (
                            {"outcome": "selected", "optionId": reject_id}
                            if reject_id
                            else {"outcome": "cancelled"}
                        )
                        try:
                            self._send_json({"jsonrpc": "2.0", "id": req_id, "result": {"outcome": outcome}})
                        except Exception:
                            pass
                    else:
                        try:
                            self._send_json({
                                "jsonrpc": "2.0",
                                "id": req_id,
                                "error": {"code": -32601, "message": "Chat-only client does not expose host tool RPCs"},
                            })
                        except Exception:
                            pass
                    continue

                # 2. RPC Response matching a pending call (or unified turn queue)
                if "id" in msg and ("result" in msg or "error" in msg):
                    rid = msg["id"]
                    with self._lock:
                        q = self._pending.pop(rid, None)
                    if q is not None:
                        q.put({"type": "rpc_result", "msg": msg})
                    continue

                # 3. Streaming notification (`session/update`)
                if msg.get("method") == "session/update":
                    params = msg.get("params") or {}
                    sid = str(params.get("sessionId") or "")
                    update = params.get("update") or {}
                    with self._lock:
                        sq = self._session_streams.get(sid)
                    if sq is not None:
                        sq.put({"type": "update", "update": update})
        finally:
            # Only wipe shared state if THIS proc is still the active subprocess!
            with self._lock:
                if self._proc is proc:
                    for q in self._pending.values():
                        q.put({"type": "rpc_result", "msg": {"error": {"message": "agy acp 进程意外退出"}}})
                    self._pending.clear()
                    for sq in self._session_streams.values():
                        sq.put({"type": "eof"})
                    self._session_streams.clear()
                    self._session_order.clear()
                    self._initialized = False

    def _rpc_call(self, method: str, params: dict[str, Any], timeout: float = 30.0) -> dict[str, Any]:
        with self._lock:
            rid = self._next_id
            self._next_id += 1
            q: queue.Queue[dict[str, Any]] = queue.Queue()
            self._pending[rid] = q
        try:
            self._send_json({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
            item = q.get(timeout=timeout)
            return item.get("msg", item)
        except queue.Empty:
            raise TimeoutError(f"ACP {method} 响应超时")
        finally:
            with self._lock:
                self._pending.pop(rid, None)

    def create_session(self, model_id: str | None = None) -> dict[str, Any]:
        self._ensure_started()
        ACP_SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
        res = self._rpc_call("session/new", {"cwd": str(ACP_SANDBOX_DIR), "mcpServers": []}, timeout=25.0)
        if "error" in res:
            raise RuntimeError(f"创建 ACP 会话失败: {res['error']}")
        result = res.get("result") or {}
        sid = str(result.get("sessionId") or "")
        if not sid:
            raise RuntimeError("ACP 未返回 sessionId")

        models_info = result.get("models") or {}
        avail = [
            {"id": str(m.get("modelId", "")), "name": str(m.get("name", m.get("modelId", "")))}
            for m in (models_info.get("availableModels") or [])
            if isinstance(m, dict) and m.get("modelId")
        ]
        cur_model = str(models_info.get("currentModelId") or "")
        tier_name = str(((result.get("_meta") or {}).get("antigravity") or {}).get("tier", {}).get("name") or "")

        if model_id and any(m["id"] == model_id for m in avail) and model_id != cur_model:
            try:
                m_res = self._rpc_call("session/set_model", {"sessionId": sid, "modelId": model_id}, timeout=10.0)
                if "error" not in m_res:
                    cur_model = model_id
            except Exception:
                pass

        # Evict oldest idle session if exceeding cap (never evict actively streaming sessions!)
        evict_sid = None
        with self._lock:
            self._cached_models = avail
            self._cached_current_model = cur_model
            self._cached_tier = tier_name
            self._session_order.append(sid)
            if len(self._session_order) > MAX_ACTIVE_SESSIONS:
                for cand in list(self._session_order):
                    if cand != sid and cand not in self._session_streams:
                        self._session_order.remove(cand)
                        evict_sid = cand
                        break
        if evict_sid:
            self.close_session(evict_sid)

        return {
            "sessionId": sid,
            "models": avail,
            "currentModel": cur_model,
            "tier": tier_name,
        }

    def set_model(self, session_id: str, model_id: str) -> dict[str, Any]:
        self._ensure_started()
        with self._lock:
            if session_id not in self._session_order:
                raise LookupError("session_expired")
        res = self._rpc_call("session/set_model", {"sessionId": session_id, "modelId": model_id}, timeout=10.0)
        if "error" in res:
            raise RuntimeError(f"切换模型失败: {res['error']}")
        with self._lock:
            self._cached_current_model = model_id
        return {"ok": True, "currentModel": model_id}

    def cancel_session(self, session_id: str) -> None:
        if not session_id:
            return
        with self._lock:
            running = self._proc is not None and self._proc.poll() is None and self._initialized
        if running:
            try:
                self._send_json({
                    "jsonrpc": "2.0",
                    "method": "session/cancel",
                    "params": {"sessionId": session_id},
                })
            except Exception:
                pass

    def close_session(self, session_id: str) -> None:
        if not session_id:
            return
        with self._lock:
            sq = self._session_streams.pop(session_id, None)
            if session_id in self._session_order:
                self._session_order.remove(session_id)
            running = self._proc is not None and self._proc.poll() is None and self._initialized
        if sq is not None:
            sq.put({"type": "eof"})
        if running:
            try:
                self._rpc_call("session/close", {"sessionId": session_id}, timeout=5.0)
            except Exception:
                pass

    def stream_prompt(self, session_id: str, prompt_text: str) -> Generator[dict[str, Any], None, None]:
        """Send a turn to an existing ACP session using ONE unified FIFO queue (strictly ordered!)."""
        self._ensure_started()
        turn_q: queue.Queue[dict[str, Any]] = queue.Queue()

        with self._lock:
            if session_id not in self._session_order:
                yield {"type": "session_expired", "message": "会话已过期或服务已重启，正在自动重建会话..."}
                return
            if session_id in self._session_streams:
                raise RuntimeError("当前会话正在回答上一轮，请等待本轮输出完成或点击停止")
            self._session_streams[session_id] = turn_q
            rid = self._next_id
            self._next_id += 1
            self._pending[rid] = turn_q

        completed = False
        try:
            self._send_json({
                "jsonrpc": "2.0",
                "id": rid,
                "method": "session/prompt",
                "params": {
                    "sessionId": session_id,
                    "prompt": [{"type": "text", "text": prompt_text}],
                },
            })

            deadline = time.monotonic() + PROMPT_TIMEOUT_SECONDS
            thinking_sent = False
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    yield {"type": "error", "message": "本轮响应超时（90s），可重试或切换更轻快的模型（如 Gemini Hydrogen）"}
                    return
                try:
                    ev = turn_q.get(timeout=min(0.5, remaining))
                except queue.Empty:
                    continue

                ev_type = ev.get("type")
                if ev_type == "eof":
                    completed = True
                    yield {"type": "error", "message": "agy acp 进程已断开，请重试"}
                    return
                if ev_type == "update":
                    upd = ev.get("update") or {}
                    kind = upd.get("sessionUpdate", "")
                    if kind == "agent_message_chunk":
                        content = upd.get("content") or {}
                        if content.get("type") == "text" and content.get("text"):
                            yield {"type": "chunk", "text": str(content["text"])}
                    elif kind == "agent_thought_chunk" and not thinking_sent:
                        thinking_sent = True
                        yield {"type": "status", "text": "反重力深度思考中..."}
                elif ev_type == "rpc_result":
                    completed = True
                    final = ev.get("msg") or {}
                    if "error" in final:
                        err_msg = final["error"].get("message", str(final["error"])) if isinstance(final["error"], dict) else str(final["error"])
                        yield {"type": "error", "message": err_msg}
                    else:
                        result = final.get("result") or {}
                        yield {
                            "type": "done",
                            "stopReason": result.get("stopReason", "end_turn"),
                            "usage": result.get("usage") or {},
                        }
                    return
        finally:
            if not completed:
                self.cancel_session(session_id)
            with self._lock:
                if self._session_streams.get(session_id) is turn_q:
                    self._session_streams.pop(session_id, None)
                self._pending.pop(rid, None)

    def _stop_locked(self) -> None:
        proc = self._proc
        self._proc = None
        self._initialized = False
        for q in self._pending.values():
            q.put({"type": "rpc_result", "msg": {"error": {"message": "agy acp 进程已重启或关闭"}}})
        self._pending.clear()
        for sq in self._session_streams.values():
            sq.put({"type": "eof"})
        self._session_streams.clear()
        self._session_order.clear()
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=2.5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
            for pipe in (proc.stdin, proc.stdout, proc.stderr):
                if pipe is not None:
                    try:
                        pipe.close()
                    except Exception:
                        pass

    def shutdown(self) -> None:
        with self._lock:
            self._stop_locked()


ACP_BRIDGE = LocalAcpBridge()
atexit.register(ACP_BRIDGE.shutdown)
