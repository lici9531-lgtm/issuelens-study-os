"""
Zero-dependency Cloud Firestore REST persistence for Google Cloud Run / Antigravity Apps Starter Tier.

- Uses 100% Python standard library (`urllib.request` + `json`), requiring zero third-party wheels
  so `--no-build` Python 3.13/3.14 Cloud Run Starter Tier deployments start instantaneously.
- Inactive by default locally (zero network calls). Activates automatically only when
  `ISSUELENS_USE_FIRESTORE=1` (or `ISSUELENS_FIRESTORE_PROJECT` is explicitly set).
- Shards state across multiple Firestore documents (schema v2) so growth never hits Firestore's
  1 MiB single-document limit:
    * `{collection}/{doc}`: lightweight metadata + ordered IDs + schemaVersion=2
    * `{collection}_custom_nodes/{nodeId}`: 1 doc per custom node
    * `{collection}_node_overrides/{nodeId}`: 1 doc per overridden node
    * `{collection}_imported_texts/{docId}`: cloud-persisted imported .md/.txt text
    * `{collection}_assets/{assetName}`: cloud-persisted pasted images (<= 680 KB raw)
- Fail-closed writes: raises `FirestorePersistenceError` if cloud persistence fails so callers
  never falsely report HTTP 200 on failed saves.
- Seamlessly reads legacy schema v1 (`payloadJson`) and upgrades to v2 on next save.
"""

from __future__ import annotations

import base64
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

_META_TOKEN_URL = (
    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
)
_META_PROJECT_URL = (
    "http://metadata.google.internal/computeMetadata/v1/project/project-id"
)
_LOCK = threading.RLock()
_CACHED_TOKEN: str = ""
_TOKEN_EXPIRES_AT: float = 0.0
_CACHED_PROJECT: str = ""
_CACHED_DOC: dict[str, Any] | None = None
_CACHED_DOC_AT: float = 0.0
_READ_CACHE_TTL = 5.0

# Differential write caches (avoid rewriting unchanged sharded docs on every save)
_SAVED_CUSTOM_JSON: dict[str, str] = {}
_SAVED_OVERRIDE_JSON: dict[str, str] = {}
_SAVED_SHARDS_INITIALIZED: bool = False

# Small in-memory caches for cloud-backed imported texts & pasted images
_TEXT_CACHE: dict[str, str] = {}
_ASSET_CACHE: dict[str, tuple[bytes, str]] = {}
_MAX_ASSET_CACHE_ITEMS = 64

MAX_FIRESTORE_DOC_BYTES = 900_000  # Safety margin under Firestore's 1 MiB (1,048,576 B) limit
MAX_FIRESTORE_TEXT_BYTES = 750_000
MAX_FIRESTORE_ASSET_RAW_BYTES = 680_000  # ~907 KB base64 + JSON envelope < 1 MiB


class FirestorePersistenceError(RuntimeError):
    """Raised when a required Cloud Firestore write fails."""


def is_firestore_enabled() -> bool:
    if os.environ.get("ISSUELENS_FIRESTORE_PROJECT", "").strip():
        return True
    flag = os.environ.get("ISSUELENS_USE_FIRESTORE", "").strip().lower()
    return flag in ("1", "true", "yes")


def _get_project_id() -> str:
    global _CACHED_PROJECT
    for env_key in ("ISSUELENS_FIRESTORE_PROJECT", "GOOGLE_CLOUD_PROJECT", "GCLOUD_PROJECT"):
        val = os.environ.get(env_key, "").strip()
        if val:
            return val
    if _CACHED_PROJECT:
        return _CACHED_PROJECT
    req = urllib.request.Request(_META_PROJECT_URL, headers={"Metadata-Flavor": "Google"})
    with urllib.request.urlopen(req, timeout=3) as resp:
        _CACHED_PROJECT = resp.read().decode("utf-8").strip()
        return _CACHED_PROJECT


def _get_access_token() -> str:
    global _CACHED_TOKEN, _TOKEN_EXPIRES_AT
    now = time.time()
    if _CACHED_TOKEN and now < _TOKEN_EXPIRES_AT - 60:
        return _CACHED_TOKEN
    req = urllib.request.Request(_META_TOKEN_URL, headers={"Metadata-Flavor": "Google"})
    with urllib.request.urlopen(req, timeout=4) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    tok = str(data.get("access_token", "")).strip()
    expires_in = int(data.get("expires_in", 1800))
    if not tok:
        raise RuntimeError("Empty ADC access_token from metadata server")
    _CACHED_TOKEN = tok
    _TOKEN_EXPIRES_AT = now + max(120, expires_in)
    return tok


def _base_documents_url() -> str:
    project = _get_project_id()
    database = os.environ.get("ISSUELENS_FIRESTORE_DATABASE", "(default)").strip() or "(default)"
    return f"https://firestore.googleapis.com/v1/projects/{project}/databases/{database}/documents"


def _root_collection() -> str:
    return os.environ.get("ISSUELENS_FIRESTORE_COLLECTION", "issuelens_state").strip() or "issuelens_state"


def _root_doc_id() -> str:
    return os.environ.get("ISSUELENS_FIRESTORE_DOC", "primary").strip() or "primary"


def _doc_url(collection: str | None = None, doc_id: str | None = None) -> str:
    col = collection or _root_collection()
    did = doc_id or _root_doc_id()
    return f"{_base_documents_url()}/{urllib.parse.quote(col, safe='')}/{urllib.parse.quote(did, safe='')}"


def _collection_url(collection: str) -> str:
    return f"{_base_documents_url()}/{urllib.parse.quote(collection, safe='')}"


def _firestore_request(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    timeout: float = 8.0,
) -> dict[str, Any] | None:
    tok = _get_access_token()
    headers = {"Authorization": f"Bearer {tok}", "Accept": "application/json"}
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))


def _list_collection_docs(collection: str) -> dict[str, dict[str, Any]]:
    """Fetch all documents in a sharded collection, handling pagination."""
    docs_by_id: dict[str, dict[str, Any]] = {}
    page_token = ""
    base = _collection_url(collection)
    while True:
        qs = "pageSize=300"
        if page_token:
            qs += f"&pageToken={urllib.parse.quote(page_token, safe='')}"
        try:
            resp = _firestore_request(f"{base}?{qs}", method="GET", timeout=8.0) or {}
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return docs_by_id
            raise
        for doc in resp.get("documents", []) or []:
            name = str(doc.get("name", ""))
            doc_id = name.rsplit("/", 1)[-1] if "/" in name else name
            if doc_id:
                docs_by_id[doc_id] = doc.get("fields") or {}
        page_token = str(resp.get("nextPageToken", "") or "")
        if not page_token:
            break
    return docs_by_id


def _patch_doc(collection: str, doc_id: str, fields: dict[str, Any]) -> None:
    mask = "&".join(f"updateMask.fieldPaths={urllib.parse.quote(k, safe='')}" for k in fields.keys())
    url = f"{_doc_url(collection, doc_id)}?{mask}"
    _firestore_request(url, method="PATCH", payload={"fields": fields}, timeout=8.0)


def _delete_doc(collection: str, doc_id: str) -> None:
    try:
        _firestore_request(_doc_url(collection, doc_id), method="DELETE", timeout=6.0)
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise


def invalidate_state_cache() -> None:
    global _CACHED_DOC, _CACHED_DOC_AT
    with _LOCK:
        _CACHED_DOC = None
        _CACHED_DOC_AT = 0.0


def load_firestore_state(*, force_refresh: bool = False) -> dict[str, Any] | None:
    """Return stored user_state dict from Firestore (v2 sharded or v1 legacy), or None if absent."""
    global _CACHED_DOC, _CACHED_DOC_AT, _SAVED_CUSTOM_JSON, _SAVED_OVERRIDE_JSON, _SAVED_SHARDS_INITIALIZED
    if not is_firestore_enabled():
        return None
    now = time.time()
    with _LOCK:
        if not force_refresh and _CACHED_DOC is not None and (now - _CACHED_DOC_AT) < _READ_CACHE_TTL:
            return json.loads(json.dumps(_CACHED_DOC))
        try:
            doc = _firestore_request(_doc_url(), method="GET", timeout=6.0) or {}
            fields = doc.get("fields") or {}

            # Schema v2: sharded collections
            schema_ver = int(fields.get("schemaVersion", {}).get("integerValue", "0") or 0)
            if schema_ver >= 2:
                meta_str = fields.get("metaJson", {}).get("stringValue", "{}")
                state = json.loads(meta_str) if meta_str else {}
                if not isinstance(state, dict):
                    state = {}

                custom_ids = json.loads(fields.get("customNodeIds", {}).get("stringValue", "[]") or "[]")
                override_ids = json.loads(fields.get("overrideNodeIds", {}).get("stringValue", "[]") or "[]")

                root_col = _root_collection()
                custom_col = f"{root_col}_custom_nodes"
                override_col = f"{root_col}_node_overrides"

                custom_nodes: list[dict[str, Any]] = []
                new_custom_cache: dict[str, str] = {}
                if custom_ids:
                    raw_custom_docs = _list_collection_docs(custom_col)
                    seen: set[str] = set()
                    for cid in custom_ids:
                        f = raw_custom_docs.get(cid)
                        if f and f.get("payloadJson", {}).get("stringValue"):
                            raw_s = f["payloadJson"]["stringValue"]
                            custom_nodes.append(json.loads(raw_s))
                            new_custom_cache[cid] = raw_s
                            seen.add(cid)
                    for cid, f in raw_custom_docs.items():
                        if cid not in seen and f.get("payloadJson", {}).get("stringValue"):
                            raw_s = f["payloadJson"]["stringValue"]
                            custom_nodes.append(json.loads(raw_s))
                            new_custom_cache[cid] = raw_s

                node_overrides: dict[str, Any] = {}
                new_override_cache: dict[str, str] = {}
                if override_ids:
                    raw_ov_docs = _list_collection_docs(override_col)
                    for oid, f in raw_ov_docs.items():
                        if f.get("payloadJson", {}).get("stringValue"):
                            raw_s = f["payloadJson"]["stringValue"]
                            node_overrides[oid] = json.loads(raw_s)
                            new_override_cache[oid] = raw_s

                state["customNodes"] = custom_nodes
                state["nodeOverrides"] = node_overrides
                _SAVED_CUSTOM_JSON = new_custom_cache
                _SAVED_OVERRIDE_JSON = new_override_cache
                _SAVED_SHARDS_INITIALIZED = True
                _CACHED_DOC = json.loads(json.dumps(state))
                _CACHED_DOC_AT = now
                return state

            # Schema v1 legacy fallback: monolithic payloadJson
            raw_json = fields.get("payloadJson", {}).get("stringValue", "")
            if not raw_json:
                return None
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict):
                _SAVED_SHARDS_INITIALIZED = False
                _CACHED_DOC = parsed
                _CACHED_DOC_AT = now
                return json.loads(json.dumps(parsed))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                _SAVED_CUSTOM_JSON = {}
                _SAVED_OVERRIDE_JSON = {}
                _SAVED_SHARDS_INITIALIZED = True
                return None
            print(f"[cloud_store] Firestore load HTTP {exc.code}", flush=True)
            raise FirestorePersistenceError(f"云端 Firestore 读取失败（HTTP {exc.code}），已拒绝回退以防覆盖学习进度") from exc
        except FirestorePersistenceError:
            raise
        except Exception as exc:
            print(f"[cloud_store] Firestore load error: {exc}", flush=True)
            raise FirestorePersistenceError(f"云端 Firestore 读取异常，已拒绝回退以防覆盖学习进度：{exc}") from exc
        return None


def save_firestore_state(state: dict[str, Any]) -> bool:
    """Persist user_state dict across sharded Firestore v2 documents. Raises FirestorePersistenceError on failure."""
    global _CACHED_DOC, _CACHED_DOC_AT, _SAVED_CUSTOM_JSON, _SAVED_OVERRIDE_JSON, _SAVED_SHARDS_INITIALIZED
    if not is_firestore_enabled():
        return False

    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    root_col = _root_collection()
    custom_col = f"{root_col}_custom_nodes"
    override_col = f"{root_col}_node_overrides"

    custom_nodes = state.get("customNodes") if isinstance(state.get("customNodes"), list) else []
    node_overrides = state.get("nodeOverrides") if isinstance(state.get("nodeOverrides"), dict) else {}

    meta_state = {k: v for k, v in state.items() if k not in ("customNodes", "nodeOverrides")}
    meta_json = json.dumps(meta_state, ensure_ascii=False)
    if len(meta_json.encode("utf-8")) > MAX_FIRESTORE_DOC_BYTES:
        raise FirestorePersistenceError("学习进度元数据超过单文档安全上限，无法写入 Firestore")

    next_custom_map: dict[str, str] = {}
    custom_ids: list[str] = []
    for cn in custom_nodes:
        if isinstance(cn, dict) and str(cn.get("id", "")).strip():
            cid = str(cn["id"]).strip()
            s = json.dumps(cn, ensure_ascii=False)
            if len(s.encode("utf-8")) > MAX_FIRESTORE_DOC_BYTES:
                raise FirestorePersistenceError(f"自定义节点 {cid} 体积超过 900 KB 上限，无法写入 Firestore")
            next_custom_map[cid] = s
            custom_ids.append(cid)

    next_override_map: dict[str, str] = {}
    override_ids: list[str] = []
    for oid, ov in node_overrides.items():
        oid_s = str(oid).strip()
        if not oid_s or not isinstance(ov, dict):
            continue
        s = json.dumps(ov, ensure_ascii=False)
        if len(s.encode("utf-8")) > MAX_FIRESTORE_DOC_BYTES:
            raise FirestorePersistenceError(f"节点补充内容 {oid_s} 体积超过 900 KB 上限，无法写入 Firestore")
        next_override_map[oid_s] = s
        override_ids.append(oid_s)

    with _LOCK:
        try:
            # 1. Upsert changed custom nodes & delete removed ones
            for cid, s in next_custom_map.items():
                if not _SAVED_SHARDS_INITIALIZED or _SAVED_CUSTOM_JSON.get(cid) != s:
                    _patch_doc(custom_col, cid, {
                        "payloadJson": {"stringValue": s},
                        "updatedAt": {"stringValue": now_iso},
                    })
            if _SAVED_SHARDS_INITIALIZED:
                for removed_cid in set(_SAVED_CUSTOM_JSON.keys()) - set(next_custom_map.keys()):
                    _delete_doc(custom_col, removed_cid)

            # 2. Upsert changed node overrides & delete removed ones
            for oid, s in next_override_map.items():
                if not _SAVED_SHARDS_INITIALIZED or _SAVED_OVERRIDE_JSON.get(oid) != s:
                    _patch_doc(override_col, oid, {
                        "payloadJson": {"stringValue": s},
                        "updatedAt": {"stringValue": now_iso},
                    })
            if _SAVED_SHARDS_INITIALIZED:
                for removed_oid in set(_SAVED_OVERRIDE_JSON.keys()) - set(next_override_map.keys()):
                    _delete_doc(override_col, removed_oid)

            # 3. Update primary index/meta document (also clears legacy payloadJson to empty)
            _patch_doc(root_col, _root_doc_id(), {
                "schemaVersion": {"integerValue": "2"},
                "metaJson": {"stringValue": meta_json},
                "customNodeIds": {"stringValue": json.dumps(custom_ids, ensure_ascii=False)},
                "overrideNodeIds": {"stringValue": json.dumps(override_ids, ensure_ascii=False)},
                "payloadJson": {"stringValue": ""},
                "updatedAt": {"stringValue": now_iso},
            })

            _SAVED_CUSTOM_JSON = next_custom_map
            _SAVED_OVERRIDE_JSON = next_override_map
            _SAVED_SHARDS_INITIALIZED = True
            _CACHED_DOC = json.loads(json.dumps(state))
            _CACHED_DOC_AT = time.time()
            return True
        except FirestorePersistenceError:
            raise
        except Exception as exc:
            print(f"[cloud_store] Firestore save failed: {exc}", flush=True)
            raise FirestorePersistenceError(f"云端 Firestore 持久化失败: {exc}") from exc


def save_firestore_imported_text(doc_id: str, filename: str, text: str) -> None:
    """Persist imported .md/.txt body in Firestore so it survives Cloud Run scale-to-zero."""
    if not is_firestore_enabled():
        return
    raw_bytes = text.encode("utf-8")
    if len(raw_bytes) > MAX_FIRESTORE_TEXT_BYTES:
        raise FirestorePersistenceError("云端导入文本超过 750 KB 单文档持久化上限，请拆分后导入")
    col = f"{_root_collection()}_imported_texts"
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with _LOCK:
        try:
            _patch_doc(col, doc_id, {
                "filename": {"stringValue": filename},
                "content": {"stringValue": text},
                "updatedAt": {"stringValue": now_iso},
            })
            _TEXT_CACHE[doc_id] = text
        except Exception as exc:
            print(f"[cloud_store] Firestore save imported text failed: {exc}", flush=True)
            raise FirestorePersistenceError(f"云端保存导入文档正文失败: {exc}") from exc


def load_firestore_imported_text(doc_id: str) -> str | None:
    """Load imported .md/.txt body from Firestore (cached in memory)."""
    if not is_firestore_enabled():
        return None
    with _LOCK:
        if doc_id in _TEXT_CACHE:
            return _TEXT_CACHE[doc_id]
        col = f"{_root_collection()}_imported_texts"
        try:
            doc = _firestore_request(_doc_url(col, doc_id), method="GET", timeout=6.0) or {}
            content = (doc.get("fields") or {}).get("content", {}).get("stringValue")
            if isinstance(content, str):
                _TEXT_CACHE[doc_id] = content
                return content
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            print(f"[cloud_store] Firestore load imported text HTTP {exc.code}", flush=True)
        except Exception as exc:
            print(f"[cloud_store] Firestore load imported text error: {exc}", flush=True)
        return None


def save_firestore_asset(fname: str, raw_bytes: bytes, content_type: str) -> None:
    """Persist pasted screenshot bytes in Firestore so screenshots survive Cloud Run restarts."""
    if not is_firestore_enabled():
        return
    if len(raw_bytes) > MAX_FIRESTORE_ASSET_RAW_BYTES:
        raise FirestorePersistenceError("云端截图超过 680 KB 持久化上限，请压缩后再粘贴")
    col = f"{_root_collection()}_assets"
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    b64 = base64.b64encode(raw_bytes).decode("ascii")
    with _LOCK:
        try:
            _patch_doc(col, fname, {
                "contentBase64": {"stringValue": b64},
                "contentType": {"stringValue": content_type},
                "updatedAt": {"stringValue": now_iso},
            })
            if len(_ASSET_CACHE) >= _MAX_ASSET_CACHE_ITEMS:
                _ASSET_CACHE.pop(next(iter(_ASSET_CACHE)))
            _ASSET_CACHE[fname] = (raw_bytes, content_type)
        except Exception as exc:
            print(f"[cloud_store] Firestore save asset failed: {exc}", flush=True)
            raise FirestorePersistenceError(f"云端保存粘贴截图失败: {exc}") from exc


def load_firestore_asset(fname: str) -> tuple[bytes, str] | None:
    """Load pasted screenshot bytes + content_type from Firestore (cached in memory)."""
    if not is_firestore_enabled():
        return None
    with _LOCK:
        if fname in _ASSET_CACHE:
            return _ASSET_CACHE[fname]
        col = f"{_root_collection()}_assets"
        try:
            doc = _firestore_request(_doc_url(col, fname), method="GET", timeout=6.0) or {}
            fields = doc.get("fields") or {}
            b64 = fields.get("contentBase64", {}).get("stringValue", "")
            ct = fields.get("contentType", {}).get("stringValue", "application/octet-stream")
            if b64:
                raw = base64.b64decode(b64)
                if len(_ASSET_CACHE) >= _MAX_ASSET_CACHE_ITEMS:
                    _ASSET_CACHE.pop(next(iter(_ASSET_CACHE)))
                _ASSET_CACHE[fname] = (raw, ct)
                return raw, ct
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            print(f"[cloud_store] Firestore load asset HTTP {exc.code}", flush=True)
        except Exception as exc:
            print(f"[cloud_store] Firestore load asset error: {exc}", flush=True)
        return None
