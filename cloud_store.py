"""
Zero-dependency Cloud Firestore REST persistence for Google Cloud Run / Antigravity Apps Starter Tier.

- Uses 100% Python standard library (`urllib.request` + `json`), requiring zero third-party wheels
  so `--no-build` Python 3.13/3.14 Cloud Run Starter Tier deployments start instantaneously.
- Inactive by default locally (zero network calls). Activates automatically only when
  `ISSUELENS_USE_FIRESTORE=1` (or `ISSUELENS_FIRESTORE_PROJECT` is explicitly set).
- Caches ADC access token & last document in memory for fast reads; writes through atomically.
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from typing import Any

_META_TOKEN_URL = (
    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
)
_META_PROJECT_URL = (
    "http://metadata.google.internal/computeMetadata/v1/project/project-id"
)
_LOCK = threading.Lock()
_CACHED_TOKEN: str = ""
_TOKEN_EXPIRES_AT: float = 0.0
_CACHED_PROJECT: str = ""
_CACHED_DOC: dict[str, Any] | None = None
_CACHED_DOC_AT: float = 0.0
_READ_CACHE_TTL = 5.0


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


def _doc_url() -> str:
    project = _get_project_id()
    database = os.environ.get("ISSUELENS_FIRESTORE_DATABASE", "(default)").strip() or "(default)"
    collection = os.environ.get("ISSUELENS_FIRESTORE_COLLECTION", "issuelens_state").strip() or "issuelens_state"
    doc_id = os.environ.get("ISSUELENS_FIRESTORE_DOC", "primary").strip() or "primary"
    return (
        f"https://firestore.googleapis.com/v1/projects/{project}"
        f"/databases/{database}/documents/{collection}/{doc_id}"
    )


def load_firestore_state() -> dict[str, Any] | None:
    """Return stored user_state dict from Firestore, or None if not created / unreachable."""
    global _CACHED_DOC, _CACHED_DOC_AT
    if not is_firestore_enabled():
        return None
    now = time.time()
    with _LOCK:
        if _CACHED_DOC is not None and (now - _CACHED_DOC_AT) < _READ_CACHE_TTL:
            return json.loads(json.dumps(_CACHED_DOC))
        try:
            tok = _get_access_token()
            req = urllib.request.Request(
                _doc_url(),
                headers={"Authorization": f"Bearer {tok}", "Accept": "application/json"},
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                doc = json.loads(resp.read().decode("utf-8"))
            raw_json = (doc.get("fields") or {}).get("payloadJson", {}).get("stringValue", "")
            if not raw_json:
                return None
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict):
                _CACHED_DOC = parsed
                _CACHED_DOC_AT = now
                return json.loads(json.dumps(parsed))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            print(f"[cloud_store] Firestore load HTTP {exc.code}", flush=True)
        except Exception as exc:
            print(f"[cloud_store] Firestore load fallback to local disk: {exc}", flush=True)
        return None


def save_firestore_state(state: dict[str, Any]) -> bool:
    """Persist user_state dict to Firestore REST v1. Returns True on success."""
    global _CACHED_DOC, _CACHED_DOC_AT
    if not is_firestore_enabled():
        return False
    payload_str = json.dumps(state, ensure_ascii=False)
    body = json.dumps({
        "fields": {
            "payloadJson": {"stringValue": payload_str},
            "updatedAt": {"stringValue": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
        }
    }).encode("utf-8")
    with _LOCK:
        try:
            tok = _get_access_token()
            url = _doc_url() + "?updateMask.fieldPaths=payloadJson&updateMask.fieldPaths=updatedAt"
            req = urllib.request.Request(
                url,
                data=body,
                headers={
                    "Authorization": f"Bearer {tok}",
                    "Content-Type": "application/json; charset=utf-8",
                },
                method="PATCH",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                resp.read()
            _CACHED_DOC = json.loads(payload_str)
            _CACHED_DOC_AT = time.time()
            return True
        except Exception as exc:
            print(f"[cloud_store] Firestore save failed: {exc}", flush=True)
            return False
