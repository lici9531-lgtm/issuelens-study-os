#!/usr/bin/env python3
"""
IssueLens 研习手账 — Local Backend Server (Milestone 1 Hardened)
All Critic C1–C4 & M1–M4 fixes applied:
- Thread-safe STATE_LOCK + unique temp-file atomic persistence
- Strict POST /api/import validation (extension allowlist, 30MB cap, base64 data-URI strip,
  30s subprocess timeouts, PIL image dimension & alpha-mask filtering, clean text pagination,
  works seamlessly for both catalog nodes AND customNodes)
- Live auto-discovery of Desktop root *.md AND new study *.pdf files in /home/peng/Downloads
- Imported .md served as Markdown; imported .pdf gets rawPdfUrl download/preview
- Proper 404 on missing /api/ or /assets/ files (never silent 200 index.html)
- Accurate MVCC lab mapping (2.3.3 & 3.4.* only)
"""

from __future__ import annotations

import base64
import binascii
import contextlib
import copy
import fcntl
import gzip
import hashlib
import io
import ipaddress
import json
import math
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError:
    Image = None  # Pure-stdlib Cloud Run Starter Tier fallback

from acp_bridge import ACP_BRIDGE, is_local_acp_allowed
from cloud_store import (
    FirestorePersistenceError,
    MAX_FIRESTORE_ASSET_RAW_BYTES,
    invalidate_state_cache,
    is_firestore_enabled,
    load_firestore_asset,
    load_firestore_imported_text,
    load_firestore_state,
    save_firestore_asset,
    save_firestore_imported_text,
    save_firestore_state,
)
from knowledge_content import get_rich_note, pick_svg_diagram
from knowledge_deep_v3 import ARCHITECTURE_LAYERS, ensure_v3_defaults_for_custom
from knowledge_feynman import get_feynman_pack
from knowledge_market_gaps import get_market_gap_nodes, infer_interview_freq
from v7_engine import (
    ai_grade_mock_answer,
    ai_structure_chat_note,
    build_markdown_export,
    check_login_rate_limit,
    check_request_auth,
    clear_login_failures,
    extract_session_cookie,
    is_auth_enabled,
    is_safe_web_image_path,
    load_ai_settings,
    make_session_token,
    mask_api_key,
    now_local,
    parse_chat_markdown,
    record_login_failure,
    revoke_session_token,
    sanitize_blind_drill,
    sanitize_code_diff,
    save_ai_settings,
    verify_login_password,
)

ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "web"
STORAGE_DIR = ROOT_DIR / "storage"
STATE_FILE = STORAGE_DIR / "user_state.json"
IMPORTED_DOCS_DIR = STORAGE_DIR / "imported_docs"
IMPORTED_ASSETS_DIR = WEB_DIR / "assets" / "imported"

_DEFAULT_STUDY = Path("/home/peng/Desktop/学习规划")
_BUNDLE_STUDY = STORAGE_DIR / "bundle" / "study"
_DEFAULT_DL = Path("/home/peng/Downloads")
_BUNDLE_DL = STORAGE_DIR / "bundle" / "downloads"

STUDY_DIR = Path(os.environ.get("ISSUELENS_STUDY_DIR", "")) if os.environ.get("ISSUELENS_STUDY_DIR") else (_DEFAULT_STUDY if _DEFAULT_STUDY.exists() else _BUNDLE_STUDY)
DOWNLOADS_DIR = Path(os.environ.get("ISSUELENS_DOWNLOADS_DIR", "")) if os.environ.get("ISSUELENS_DOWNLOADS_DIR") else (_DEFAULT_DL if _DEFAULT_DL.exists() else _BUNDLE_DL)

STORAGE_DIR.mkdir(parents=True, exist_ok=True)
IMPORTED_DOCS_DIR.mkdir(parents=True, exist_ok=True)
IMPORTED_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

STATE_LOCK = threading.RLock()
STATE_LOCK_FILE = STORAGE_DIR / ".user_state.lock"


@contextlib.contextmanager
def _cross_process_state_lock():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    with STATE_LOCK:
        with open(STATE_LOCK_FILE, "a+", encoding="utf-8") as lock_fh:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
ALLOWED_IMPORT_EXTS = {".pdf", ".md", ".markdown", ".txt"}
MAX_IMPORT_BYTES = 30 * 1024 * 1024  # 30 MB
MAX_PASTE_BYTES = 8 * 1024 * 1024  # 8 MB for clipboard screenshot paste

# Pre-indexed 3 flagship Gemini Textbook PDFs in Downloads
DOWNLOADS_TEXTBOOK_PDFS = [
    {
        "id": "pdf-w02-w03",
        "filename": "W02-W03 核心精讲：数据库底层原理、高频手写 SQL 与混合检索地基.pdf",
        "title": "W02–W03 核心精讲：数据库底层原理、高频手写 SQL 与混合检索地基（19 页详版）",
        "badge": "Downloads PDF · 19页",
        "extractText": STORAGE_DIR / "pdf_extract" / "pdf1" / "text.txt",
        "figures": [
            {"src": "./assets/pdf_figs/btree-backtable.webp", "caption": "图 1：B+Tree 矮胖三层结构与同表回表 vs 覆盖索引"},
            {"src": "./assets/pdf_figs/sql-exec-order.webp", "caption": "图 2：SQL 逻辑执行顺序 7 步流水线与 Top-N 避坑"},
            {"src": "./assets/pdf_figs/pg-fts-trgm-arch.webp", "caption": "图 3：PostgreSQL 全文检索（FTS+GIN）与 pg_trgm 协同架构"},
            {"src": "./assets/pdf_figs/embedding-hybrid-pipeline.webp", "caption": "图 4：文本 Embedding 语义距离度量与混合检索演进链路"},
        ],
    },
    {
        "id": "pdf-bm25-pgvector",
        "filename": "后端理论与八股学习笔记（BM25 验收与向量检索 pgvector · 教材级详版）.pdf",
        "title": "BM25 验收与向量检索 pgvector · 教材级详版（8 页）",
        "badge": "Downloads PDF · 8页",
        "extractText": STORAGE_DIR / "pdf_extract" / "pdf2" / "text.txt",
        "figures": [
            {"src": "./assets/pdf_figs/bm25-vs-tsrank.webp", "caption": "图 1：BM25 三大维度与 PG 原生 ts_rank 三大短板对比"},
            {"src": "./assets/pdf_figs/vector-metrics-2d.webp", "caption": "图 2：2D 手算示例 —— 未归一化点积翻车 vs 余弦/L2"},
            {"src": "./assets/pdf_figs/pgvector-model-upgrade.webp", "caption": "图 3：同维度换 Embedding 模型风险与 4 步无痛升级"},
            {"src": "./assets/pdf_figs/exact-vs-hnsw.webp", "caption": "图 4：5.8k Exact Scan (22.9 MiB) vs 100万 HNSW (3.81 GiB)"},
        ],
    },
    {
        "id": "pdf-db-inverted",
        "filename": "后端理论与八股学习笔记（数据库底层与倒排索引 · 教材级详版）.pdf",
        "title": "数据库底层原理与倒排索引 · 教材级详版（9 页）",
        "badge": "Downloads PDF · 9页",
        "extractText": STORAGE_DIR / "pdf_extract" / "pdf3" / "text.txt",
        "figures": [
            {"src": "./assets/pdf_figs/btree-3layer.webp", "caption": "图 1：B+Tree 三层矮胖结构与叶子双向链表"},
            {"src": "./assets/pdf_figs/inverted-index-merge.webp", "caption": "图 2：倒排索引 Term → Posting List 与双指针归并求交集"},
            {"src": "./assets/pdf_figs/fts-vs-trgm-flow.webp", "caption": "图 3：PostgreSQL 全文检索 vs pg_trgm 流程对比"},
            {"src": "./assets/pdf_figs/bm25-3-dims.webp", "caption": "图 4：BM25 词频饱和度、全库 IDF 与文档长度归一化"},
        ],
    },
]

STUDY_PDF_KEYWORDS = (
    "学习笔记", "核心精讲", "教材级详版", "八股", "后端", "Agent", "IssueLens",
    "PostgreSQL", "Redis", "FastAPI", "pgvector", "BM25", "RAG", "MCP", "Docker",
    "W01", "W02", "W03", "W04", "W05", "W06", "W07", "W08", "W09", "W10", "W11", "W12",
)


def _detect_image_header(data: bytes) -> tuple[str, int, int] | None:
    """Pure-stdlib image format & dimension detector for PNG/JPEG/GIF/WEBP when Pillow is unavailable."""
    if len(data) < 24:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w = int.from_bytes(data[16:20], "big")
        h = int.from_bytes(data[20:24], "big")
        return ("png", w, h)
    if data[:6] in (b"GIF87a", b"GIF89a"):
        w = int.from_bytes(data[6:8], "little")
        h = int.from_bytes(data[8:10], "little")
        return ("gif", w, h)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ("webp", 800, 600)
    if data[:3] == b"\xff\xd8\xff":
        return ("jpg", 800, 600)
    return None


_CACHE_LOCK = threading.RLock()
_CATALOG_CACHE: tuple[tuple[str, int], dict[str, Any]] | None = None
_BOOTSTRAP_CACHE: tuple[bytes, bytes, str] | None = None  # (raw_json, gzip_json, etag)
_BOOTSTRAP_CACHE_AT: float = 0.0
_BOOTSTRAP_CACHE_TTL: float = 8.0  # seconds in Firestore mode


def is_cloud_run() -> bool:
    return bool(os.environ.get("K_SERVICE", "").strip())


def is_pdf_extract_available() -> bool:
    return bool(shutil.which("pdftotext"))


def get_runtime_capabilities() -> dict[str, Any]:
    return {
        "cloudMode": is_cloud_run(),
        "firestoreEnabled": is_firestore_enabled(),
        "pdfExtractAvailable": is_pdf_extract_available(),
        "maxCloudPasteKb": MAX_FIRESTORE_ASSET_RAW_BYTES // 1024,
    }


def invalidate_bootstrap_cache() -> None:
    global _BOOTSTRAP_CACHE, _BOOTSTRAP_CACHE_AT
    with _CACHE_LOCK:
        _BOOTSTRAP_CACHE = None
        _BOOTSTRAP_CACHE_AT = 0.0


def load_user_state(*, force_refresh: bool = False) -> dict[str, Any]:
    default = {
        "nodeOverrides": {},
        "customNodes": [],
        "importedDocs": [],
        "hot100": {},
        "resolvedBlindspots": [],
        "weakNodeIds": [],
        "mockHistory": [],
        "studyActivity": {},
        "srsReviews": {},
    }
    with STATE_LOCK:
        data: dict[str, Any] | None = None
        if is_firestore_enabled():
            data = load_firestore_state(force_refresh=force_refresh)
        if data is None and STATE_FILE.exists():
            try:
                loaded = json.loads(STATE_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data = loaded
            except Exception:
                data = None
        if not isinstance(data, dict):
            return default
        for k, v in default.items():
            if not isinstance(data.get(k), type(v)):
                data[k] = copy.deepcopy(v)
        return data


def _bump_activity(state: dict[str, Any], amount: int = 1) -> None:
    day = now_local().strftime("%Y-%m-%d")
    act = state.setdefault("studyActivity", {})
    prev = act.get(day, 0)
    act[day] = (prev if isinstance(prev, int) else 0) + max(1, amount)


def _schedule_srs(
    state: dict[str, Any],
    item_id: str,
    interval_hours: int,
    kind: str = "node",
    streak: int = 0,
) -> None:
    now = int(time.time())
    state.setdefault("srsReviews", {})[item_id] = {
        "id": item_id,
        "kind": kind,
        "intervalHours": interval_hours,
        "streak": streak,
        "lastReviewedAt": now,
        "nextDueAt": now + interval_hours * 3600,
    }


def collect_real_activity_heatmap(user_activity: dict[str, Any]) -> dict[str, int]:
    """Merge genuine Desktop daily-note dates + Downloads PDF dates with live user actions (zero fabrication)."""
    merged: dict[str, int] = {}
    daily_root = STUDY_DIR / "每日学习笔记"
    if daily_root.exists():
        for md in daily_root.rglob("*.md"):
            m = re.search(r"(20\d{2}-\d{2}-\d{2})", md.name)
            if m:
                day = m.group(1)
                merged[day] = merged.get(day, 0) + 3
            else:
                day = now_local().fromtimestamp(md.stat().st_mtime, tz=now_local().tzinfo).strftime("%Y-%m-%d")
                merged[day] = merged.get(day, 0) + 1
    if DOWNLOADS_DIR.exists():
        for pdf in DOWNLOADS_TEXTBOOK_PDFS:
            fp = DOWNLOADS_DIR / pdf["filename"]
            if fp.exists():
                day = now_local().fromtimestamp(fp.stat().st_mtime, tz=now_local().tzinfo).strftime("%Y-%m-%d")
                merged[day] = merged.get(day, 0) + 2
    for day, cnt in (user_activity or {}).items():
        if isinstance(day, str) and re.fullmatch(r"20\d{2}-\d{2}-\d{2}", day) and isinstance(cnt, int) and cnt > 0:
            merged[day] = merged.get(day, 0) + cnt
    return merged


def save_user_state(state: dict[str, Any]) -> None:
    payload = json.dumps(state, ensure_ascii=False, indent=2)
    with STATE_LOCK:
        if is_firestore_enabled():
            ok = save_firestore_state(state)
            if not ok:
                raise FirestorePersistenceError("云端 Firestore 写入未确认，请稍后重试")
        invalidate_bootstrap_cache()
        fd, tmp_name = tempfile.mkstemp(prefix="user_state_", suffix=".tmp", dir=str(STORAGE_DIR))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
            os.replace(tmp_name, STATE_FILE)
        except Exception:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise


def clean_pdf_text(raw: str) -> str:
    txt = raw.replace("\x0c", "\n\n---\n\n")
    txt = re.sub(r"[ \t]{3,}", "  ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def filter_extracted_pngs(img_dir: Path, slug: str, filename: str) -> list[dict[str, str]]:
    """Keep only meaningful content diagrams; drop tiny UI icons and 1-channel B/W alpha masks."""
    figures: list[dict[str, str]] = []
    for img_path in sorted(img_dir.glob("fig-*.png")):
        try:
            if img_path.stat().st_size < 12 * 1024:
                img_path.unlink(missing_ok=True)
                continue
            if Image is not None:
                with Image.open(img_path) as im:
                    w, h = im.size
                    if w < 220 or h < 140 or im.mode in ("1", "L", "LA"):
                        img_path.unlink(missing_ok=True)
                        continue
            else:
                meta = _detect_image_header(img_path.read_bytes()[:32])
                if not meta or meta[1] < 220 or meta[2] < 140:
                    img_path.unlink(missing_ok=True)
                    continue
        except Exception:
            continue
        figures.append({
            "type": "static",
            "path": f"./assets/imported/{slug}/{img_path.name}",
            "src": f"./assets/imported/{slug}/{img_path.name}",
            "caption": f"自动提取自 {filename}（{img_path.stem}）",
        })
    return figures


def split_text_into_sections(title: str, text: str, max_sections: int = 6) -> list[dict[str, str]]:
    cleaned = clean_pdf_text(text)
    if not cleaned:
        return []
    if "\n## " in cleaned:
        chunks = [p.strip() for p in re.split(r"\n(?=##\s+)", cleaned) if p.strip()]
    else:
        chunks = [p.strip() for p in re.split(r"\n---\n", cleaned) if p.strip()]
    sections: list[dict[str, str]] = []
    for i, chunk in enumerate(chunks[:max_sections], start=1):
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        sec_title = re.sub(r"^#+\s*", "", lines[0])[:56] if lines else f"{title}（第 {i} 部分）"
        body = "\n".join(lines[1:]) if len(lines) > 1 else chunk
        sections.append({"title": f"导入精要 {i}：{sec_title}", "body": body[:2400]})
    return sections


def parse_master_catalog() -> dict[str, Any]:
    global _CATALOG_CACHE
    catalog_path = STUDY_DIR / "知识点目录" / "00-知识点总目录.md"
    if not catalog_path.exists():
        return {"parts": [], "chapters": [], "nodes": []}

    cache_key = (str(catalog_path.resolve()), catalog_path.stat().st_mtime_ns)
    with _CACHE_LOCK:
        if _CATALOG_CACHE is not None and _CATALOG_CACHE[0] == cache_key:
            return copy.deepcopy(_CATALOG_CACHE[1])

    text = catalog_path.read_text(encoding="utf-8")
    parts: list[dict[str, Any]] = []
    chapters: list[dict[str, Any]] = []
    nodes: list[dict[str, Any]] = []

    current_part: dict[str, Any] | None = None
    current_chapter: dict[str, Any] | None = None
    current_section: str = ""

    part_meta = [
        {"color": "#1A7A5C", "tint": "#ECF7F3", "cover": "./assets/chapter-search.jpg", "subtitle": "Python 工程 · PostgreSQL 建模 · 混合检索基线"},
        {"color": "#285DC8", "tint": "#EEF4FE", "cover": "./assets/chapter-agent.jpg", "subtitle": "Redis 异步状态机 · 受控 Agent · MCP · 引用强校验"},
        {"color": "#624FD4", "tint": "#F3F1FE", "cover": "./assets/chapter-systems.jpg", "subtitle": "防泄露消融评测 · 极简工作台 · 线上 HTTPS 部署"},
        {"color": "#B86A14", "tint": "#FDF5E7", "cover": "./assets/chapter-career.jpg", "subtitle": "高密度简历收口 · 高频八股串联 · 梯度开投冲刺"},
    ]

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        m_part = re.match(r"^##\s+(第[一二三四]篇[：:].+)$", line)
        if m_part:
            idx = len(parts)
            pm = part_meta[idx % len(part_meta)]
            current_part = {
                "id": f"part-{idx + 1}",
                "index": idx + 1,
                "title": m_part.group(1).strip(),
                "shortTitle": m_part.group(1).split("：")[-1].split("（")[0].strip(),
                "color": pm["color"],
                "tint": pm["tint"],
                "cover": pm["cover"],
                "subtitle": pm["subtitle"],
            }
            parts.append(current_part)
            continue

        m_chap = re.match(r"^###\s+(.+)$", line)
        if m_chap and current_part:
            raw_title = m_chap.group(1).strip()
            m_week = re.search(r"(W\d+)", raw_title)
            week_code = m_week.group(1) if m_week else f"W{len(chapters) + 1:02d}"
            m_dates = re.search(r"`([^`]+)`", raw_title)
            dates = m_dates.group(1) if m_dates else ""
            clean_title = re.sub(r"（[^）]+）", "", raw_title).strip()
            current_chapter = {
                "id": f"chap-{len(chapters) + 1}",
                "index": len(chapters) + 1,
                "partId": current_part["id"],
                "partTitle": current_part["title"],
                "color": current_part["color"],
                "week": week_code,
                "dates": dates,
                "title": clean_title,
                "rawTitle": raw_title,
            }
            chapters.append(current_chapter)
            current_section = ""
            continue

        m_sec = re.match(r"^####\s+(.+)$", line)
        if m_sec:
            current_section = m_sec.group(1).strip()
            continue

        m_item = re.match(r"^-\s+\[([ x~])\]\s+([\d.]+)\s+`\[([^\]]+)\]`\s+(.+)$", line)
        if m_item and current_chapter and current_part:
            raw_status = m_item.group(1)
            status = "mastered" if raw_status == "x" else ("partial" if raw_status == "~" else "todo")
            code = m_item.group(2).strip()
            priority = m_item.group(3).strip()
            rest = m_item.group(4).strip()

            note = ""
            m_note = re.search(r"\*\((.+)\)\*$", rest)
            if m_note:
                note = m_note.group(1).strip()
                rest = rest[: m_note.start()].strip()

            # Accurate interactive lab mapping (fixes M4!)
            lab_id = None
            if code.startswith(("3.1", "3.2", "3.3")):
                lab_id = "hybrid-rrf"
            elif code == "2.3.3" or code.startswith("3.4"):
                lab_id = "mvcc"
            elif code.startswith(("4.2.0", "5.3", "1.3.3")):
                lab_id = "asyncio-loop"
            elif code == "2.4.3":
                lab_id = "lru-cache"

            node_obj = {
                "id": f"kp-{code}",
                "code": code,
                "title": re.sub(r"\*\*(.+?)\*\*", r"\1", rest).replace("`", ""),
                "status": status,
                "priority": priority,
                "partId": current_part["id"],
                "chapterId": current_chapter["id"],
                "chapterTitle": current_chapter["title"],
                "week": current_chapter["week"],
                "section": current_section,
                "color": current_part["color"],
                "sourceNote": note,
                "userNote": "",
                "codeSnippet": "",
                "labId": lab_id,
                "isCustom": False,
            }
            node_obj["interviewFreq"] = infer_interview_freq(node_obj)
            node_obj["rich"] = get_rich_note(node_obj)
            nodes.append(node_obj)

    # Inject 16 real 2025-2026 enterprise interview blindspot nodes (strictly read-only on Desktop!)
    existing_ids = {n["id"] for n in nodes}
    for gap in get_market_gap_nodes():
        if gap["id"] not in existing_ids:
            nodes.append(gap)
            existing_ids.add(gap["id"])

    result = {"parts": parts, "chapters": chapters, "nodes": nodes}
    with _CACHE_LOCK:
        _CATALOG_CACHE = (cache_key, result)
    return copy.deepcopy(result)


def parse_progress_status() -> dict[str, Any]:
    path = STUDY_DIR / "学习进度状态.md"
    info: dict[str, Any] = {
        "lastUpdated": "2026-12-25 17:48",
        "currentWeek": "W03 核心检索全通！（2026-12-25 周五收官）",
        "nextEntry": "明日（2026-12-26 周六）：① 3.4 MVCC 多版本并发控制与锁/死锁；② 算法清账（LC 3/438 盲敲 + 链表剩 3 题 + LC 146 LRU）",
        "blindspots": [
            {
                "id": "bs-badcase-1",
                "tag": "真实 Bad Case #1",
                "severity": "high",
                "title": '查询含 "2.14.4" 时 plainto_tsquery 强绑版本号导致 FTS 漏召回',
                "detail": "plainto_tsquery 用 & 连接所有词，用户贴新版本号 2.14.4 时老版本同款报错帖被 FTS 误杀，全靠 pg_trgm 路兜底。",
                "relatedNodeId": "kp-3.3.2",
            },
            {
                "id": "bs-val-vs-type",
                "tag": "W02 模面复测",
                "severity": "medium",
                "title": "Pydantic 校验异常：ValueError → 422 vs TypeError → 500",
                "detail": "主动抛 ValueError 会被包装为 ValidationError 返 422；naive/aware datetime 相减抛 TypeError 会直接穿透变 500。",
                "relatedNodeId": "kp-2.1.2",
            },
            {
                "id": "bs-alembic-stamp",
                "tag": "W02 模面复测",
                "severity": "medium",
                "title": "alembic stamp head 只改记账表，不执行任何 DDL",
                "detail": "存量库 5,856 条数据首次接入 Alembic 必须用 stamp head 认领基线，空库才直接 upgrade head。",
                "relatedNodeId": "kp-2.2.4",
            },
            {
                "id": "bs-back-table",
                "tag": "W02 模面复测",
                "severity": "medium",
                "title": "回表是二级索引树 → 同一张表的主键聚簇索引树（非跨表）",
                "detail": "覆盖索引（Index Only Scan）把查询列全放进二级索引叶子节点，省掉按主键二次随机 IO。",
                "relatedNodeId": "kp-2.3.2",
            },
            {
                "id": "bs-algo-48h",
                "tag": "W02 算法欠账",
                "severity": "high",
                "title": "LC 3 / LC 438 盲敲升 [x] + 手撕 LC 146 LRU",
                "detail": "LC 3 盯防 max(last_pos[ch]+1, left)；LC 146 牢记节点里必须同时存 key 和 val 才能同步删哈希表。",
                "relatedNodeId": "kp-2.4.3",
            },
        ],
        "deadlines": [
            {"id": "dl-1", "name": "死线 1 · 无 LLM 后端基线", "date": "2027-01-03", "target": "混合检索 + Redis 异步幂等 + SSE 可演示"},
            {"id": "dl-2", "name": "死线 2 · 四版本消融出数", "date": "2027-01-24", "target": "Recall@5 / MRR / 误判率 / P95 / 成本跑分表"},
            {"id": "dl-3", "name": "死线 3 · v1.0 功能冻结", "date": "2027-02-07", "target": "Docker 一键复现 + pytest 离线单测封版"},
        ],
    }

    if path.exists():
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            if "**最后更新时间**" in line:
                m = re.search(r"`([^`]+)`", line)
                if m:
                    info["lastUpdated"] = m.group(1)
            elif "**当前周次与日期**" in line:
                m = re.search(r"`([^`]+)`", line)
                if m:
                    info["currentWeek"] = m.group(1)
            elif "**下一小节精确切入点**" in line:
                m = re.search(r"`([^`]+)`", line)
                if m:
                    info["nextEntry"] = m.group(1)
    return info


def parse_hot100_and_interviews() -> dict[str, Any]:
    path = STUDY_DIR / "03-算法与八股12周打卡清单.md"
    weeks: list[dict[str, Any]] = []
    stress_tests: list[dict[str, Any]] = []
    if not path.exists():
        return {"weeks": weeks, "stressTests": stress_tests}

    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("| **W"):
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 5:
                week = cols[0].replace("**", "").strip()
                topic = cols[1].replace("**", "").strip()
                raw_probs = re.sub(r"（选做：[^）]+）", "", cols[3].strip())
                problems = []
                for p in re.split(r"[,，]", raw_probs):
                    clean = p.replace("**", "").replace("`", "").strip()
                    if clean:
                        problems.append({"id": f"{week}-{clean}", "label": clean})
                weeks.append({
                    "week": week,
                    "topic": topic,
                    "problems": problems,
                    "goal": cols[4].replace("**", "").replace("`", "").strip(),
                })

    sec = text.split("## 三、面试官必问的 8 个“项目压测题”")
    if len(sec) > 1:
        block = sec[1].split("## 四、")[0]
        for m in re.finditer(r"^\d+\.\s+\*\*(.+?)\*\*[：:]\s*(.+)$", block, re.MULTILINE):
            stress_tests.append({
                "title": m.group(1).strip(),
                "question": m.group(2).replace("**", "").replace("`", "").strip(),
            })
    return {"weeks": weeks, "stressTests": stress_tests}


def discover_extra_downloads_pdfs() -> list[dict[str, Any]]:
    """Live scan /home/peng/Downloads for any NEW study PDFs added by the user (fixes M2)."""
    known_names = {p["filename"] for p in DOWNLOADS_TEXTBOOK_PDFS}
    extras: list[dict[str, Any]] = []
    if not DOWNLOADS_DIR.exists():
        return extras
    for pdf_path in sorted(DOWNLOADS_DIR.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True):
        if pdf_path.name in known_names:
            continue
        if any(kw.lower() in pdf_path.name.lower() for kw in STUDY_PDF_KEYWORDS):
            extras.append({
                "id": f"dl-auto-{pdf_path.name}",
                "kind": "downloads_auto_pdf",
                "path": f"dl-auto-{pdf_path.name}",
                "title": pdf_path.stem,
                "group": "Gemini 教材级详版 PDF（Downloads 融合）",
                "badge": "Downloads 新发现 PDF",
                "sizeKb": round(pdf_path.stat().st_size / 1024, 1),
                "imgCount": 0,
                "mtime": time.strftime("%Y-%m-%d", time.localtime(pdf_path.stat().st_mtime)),
            })
    return extras


def index_all_library_docs(user_state: dict[str, Any]) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []

    # 1. Pre-extracted 3 Downloads Textbook PDFs + auto-discovered new study PDFs
    for pdf in DOWNLOADS_TEXTBOOK_PDFS:
        full_pdf = DOWNLOADS_DIR / pdf["filename"]
        size_kb = round(full_pdf.stat().st_size / 1024, 1) if full_pdf.exists() else 0
        mtime = time.strftime("%Y-%m-%d", time.localtime(full_pdf.stat().st_mtime)) if full_pdf.exists() else "2026-12-25"
        docs.append({
            "id": pdf["id"],
            "kind": "downloads_pdf",
            "path": pdf["id"],
            "title": pdf["title"],
            "group": "Gemini 教材级详版 PDF（Downloads 融合）",
            "badge": pdf["badge"],
            "sizeKb": size_kb,
            "imgCount": len(pdf["figures"]),
            "mtime": mtime,
        })
    docs.extend(discover_extra_downloads_pdfs())

    # 2. User-imported future PDFs / Markdown notes
    for imp in user_state.get("importedDocs", []):
        docs.append({
            "id": imp["id"],
            "kind": "imported",
            "path": imp["id"],
            "title": imp["title"],
            "group": "网页导入的新笔记（随时拖入新增）",
            "badge": imp.get("badge", "已导入"),
            "sizeKb": imp.get("sizeKb", 0),
            "imgCount": len(imp.get("figures", [])),
            "mtime": imp.get("mtime", ""),
        })

    # 3. Desktop study notes (dynamically scanning all daily, topic, and root *.md!)
    if STUDY_DIR.exists():
        def add_md(rel: Path, group: str, badge: str) -> None:
            full = STUDY_DIR / rel
            if not full.exists():
                return
            content = full.read_text(encoding="utf-8", errors="ignore")
            m_h1 = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
            title = m_h1.group(1).strip() if m_h1 else rel.stem
            img_count = len(re.findall(r"!\[[^\]]*\]\([^)]+\)", content))
            docs.append({
                "id": rel.as_posix(),
                "kind": "desktop_md",
                "path": rel.as_posix(),
                "title": title,
                "group": group,
                "badge": badge,
                "sizeKb": round(full.stat().st_size / 1024, 1),
                "imgCount": img_count,
                "mtime": time.strftime("%Y-%m-%d", time.localtime(full.stat().st_mtime)),
            })

        daily_root = STUDY_DIR / "每日学习笔记"
        if daily_root.exists():
            for md in sorted(daily_root.rglob("*.md"), reverse=True):
                if md.name.startswith("00-"):
                    continue
                rel = md.relative_to(STUDY_DIR)
                week_tag = rel.parts[1] if len(rel.parts) > 2 else "Daily"
                add_md(rel, "桌面每日图文讲义与复盘", week_tag)

        topic_root = STUDY_DIR / "知识点目录"
        if topic_root.exists():
            for md in sorted(topic_root.glob("*.md")):
                if md.name.startswith("00-"):
                    continue
                add_md(md.relative_to(STUDY_DIR), "六大专题分册", "专题")

        root_badges = {
            "01-求职总规划与12周日程表.md": "总纲",
            "02-核心项目蓝图-Issue查重与分诊工作台.md": "蓝图",
            "03-算法与八股12周打卡清单.md": "打卡",
            "06-各大厂AI后端实习JD汇总与能力重要性排行.md": "JD 调研",
            "学习进度状态.md": "进度状态",
        }
        for md in sorted(STUDY_DIR.glob("*.md")):
            if "提示词" in md.name:
                continue
            add_md(Path(md.name), "规划与蓝图文档", root_badges.get(md.name, "文档"))

    return docs


def safe_study_path(rel_str: str) -> Path | None:
    try:
        candidate = (STUDY_DIR / rel_str).resolve()
        if STUDY_DIR.resolve() in candidate.parents and candidate.exists():
            return candidate
    except Exception:
        return None
    return None


def safe_confined_path(base_dir: Path, target_str: str) -> Path | None:
    try:
        candidate = Path(target_str).resolve()
        if base_dir.resolve() in candidate.parents and candidate.exists():
            return candidate
    except Exception:
        return None
    return None


def apply_overrides_to_node(node: dict[str, Any], ov: dict[str, Any]) -> None:
    for k in ("status", "userNote", "codeSnippet"):
        if k in ov:
            node[k] = ov[k]
    if ov.get("interviewFreq") in ("S", "A", "B"):
        node["interviewFreq"] = ov["interviewFreq"]
    if "extraImages" in ov:
        node["rich"]["realImages"] = list(node["rich"].get("realImages", [])) + list(ov["extraImages"])
    if "extraSections" in ov and ov["extraSections"]:
        node["rich"]["deepSections"] = list(node["rich"].get("deepSections", [])) + list(ov["extraSections"])
        node["hasAppendedNotes"] = True
        node["appendedSections"] = list(ov["extraSections"])
    if "extraQA" in ov:
        node["rich"]["interviewQA"] = list(node["rich"].get("interviewQA", [])) + list(ov["extraQA"])
    if "extraTree" in ov:
        node["rich"]["interviewTree"] = list(node["rich"].get("interviewTree", [])) + list(ov["extraTree"])
    if isinstance(ov.get("extraDiff"), dict) and ov["extraDiff"].get("badCode"):
        node["rich"]["codeDiff"] = ov["extraDiff"]
    if isinstance(ov.get("extraDrill"), dict) and ov["extraDrill"].get("buggyCode"):
        node["rich"]["blindDrill"] = ov["extraDrill"]


_DEFAULT_HOT100_BASELINE = {
    "W01-1 两数之和": "blind_ac",
    "W01-49 字母异位词分组": "blind_ac",
    "W01-128 最长连续序列": "blind_ac",
    "W01-283 移动零": "blind_ac",
    "W01-11 盛最多水的容器": "blind_ac",
    "W01-15 三数之和": "blind_ac",
    "W01-560 和为 K 的子数组": "blind_ac",
    "W01-189 轮转数组": "blind_ac",
    "W01-238 除自身以外数组的乘积": "blind_ac",
    "W02-3 无重复字符的最长子串": "reviewed",
    "W02-438 字母异位词": "reviewed",
    "W02-160 相交链表": "blind_ac",
    "W02-206 反转链表": "blind_ac",
    "W02-21 合并有序链表": "blind_ac",
    "W02-141/142 环形链表 I/II": "reviewed",
}


def build_bootstrap_payload(*, force_refresh: bool = False) -> dict[str, Any]:
    with STATE_LOCK:
        state = load_user_state(force_refresh=force_refresh)
        state_snap = copy.deepcopy(state)

    # Pure read path (no GET write side-effects): populate Hot 100 baseline in memory only
    hot100_state = state_snap.get("hot100", {})
    if not hot100_state:
        hot100_state = dict(_DEFAULT_HOT100_BASELINE)
        state_snap["hot100"] = hot100_state
    elif "W02-141/142 环形链表 I/I" in hot100_state and "W02-141/142 环形链表 I/II" not in hot100_state:
        hot100_state["W02-141/142 环形链表 I/II"] = hot100_state.pop("W02-141/142 环形链表 I/I")

    catalog = parse_master_catalog()
    overrides = state_snap.get("nodeOverrides", {})

    for node in catalog["nodes"]:
        ov = overrides.get(node["id"])
        if ov:
            apply_overrides_to_node(node, ov)

    custom_nodes = copy.deepcopy(state_snap.get("customNodes", []))
    for cn in custom_nodes:
        cn["interviewFreq"] = infer_interview_freq(cn)
        if "rich" not in cn:
            cn["rich"] = get_rich_note(cn)
        ensure_v3_defaults_for_custom(cn)
        ov = overrides.get(cn["id"])
        if ov:
            apply_overrides_to_node(cn, ov)

    all_nodes = catalog["nodes"] + custom_nodes
    node_by_id = {n["id"]: n for n in all_nodes}
    for n in all_nodes:
        fpack = get_feynman_pack(n)
        rich_obj = n.setdefault("rich", {})
        has_v12_feynman = bool(rich_obj.get("kidAnalogy"))
        if not rich_obj.get("kidAnalogy"):
            rich_obj["kidAnalogy"] = fpack["kidAnalogy"]
        if not rich_obj.get("tinyExample"):
            rich_obj["tinyExample"] = fpack["tinyExample"]
        n["isBespokeFeynman"] = bool(has_v12_feynman or fpack.get("isBespokeFeynman"))
        resolved_prereqs = []
        for pid in fpack.get("prereqIds", []):
            pnode = node_by_id.get(pid)
            if pnode:
                resolved_prereqs.append({
                    "id": pnode["id"],
                    "code": pnode.get("code", ""),
                    "title": pnode.get("title", ""),
                    "week": pnode.get("week", ""),
                    "status": pnode.get("status", "todo"),
                })
        n["prerequisites"] = resolved_prereqs

    progress = parse_progress_status()
    hot100_data = parse_hot100_and_interviews()
    notes_index = index_all_library_docs(state_snap)

    # Filter out ghost SRS entries (unstarted `todo` nodes or deleted custom nodes!)
    hot100_status_map = state_snap.get("hot100", {})
    clean_srs: dict[str, Any] = {}
    for srs_id, rec in (state_snap.get("srsReviews", {}) or {}).items():
        if not isinstance(rec, dict):
            continue
        if rec.get("kind") == "hot100":
            if hot100_status_map.get(srs_id, "none") != "none":
                clean_srs[srs_id] = rec
        else:
            tnode = node_by_id.get(srs_id)
            if tnode and tnode.get("status") != "todo":
                clean_srs[srs_id] = rec

    return {
        "sourceMode": "cloud" if is_cloud_run() else "local",
        "capabilities": get_runtime_capabilities(),
        "parts": catalog["parts"],
        "chapters": catalog["chapters"],
        "nodes": all_nodes,
        "progress": progress,
        "hot100": {
            "weeks": hot100_data["weeks"],
            "stressTests": hot100_data["stressTests"],
            "statusMap": hot100_status_map,
        },
        "notes": notes_index,
        "resolvedBlindspots": state_snap.get("resolvedBlindspots", []),
        "architectureLayers": copy.deepcopy(ARCHITECTURE_LAYERS),
        "weakNodeIds": state_snap.get("weakNodeIds", []),
        "mockHistory": state_snap.get("mockHistory", [])[:20],
        "studyActivity": collect_real_activity_heatmap(state_snap.get("studyActivity", {})),
        "srsReviews": clean_srs,
    }


def get_cached_bootstrap_response(*, force_refresh: bool = False) -> tuple[bytes, bytes, str]:
    """Return (raw_json_bytes, gzip_json_bytes, etag) with fast in-memory caching."""
    global _BOOTSTRAP_CACHE, _BOOTSTRAP_CACHE_AT
    if force_refresh:
        invalidate_state_cache()
        invalidate_bootstrap_cache()
    now = time.time()
    with _CACHE_LOCK:
        cache_fresh = (
            _BOOTSTRAP_CACHE is not None
            and not force_refresh
            and (not is_firestore_enabled() or (now - _BOOTSTRAP_CACHE_AT) < _BOOTSTRAP_CACHE_TTL)
        )
        if cache_fresh:
            return _BOOTSTRAP_CACHE
    payload = build_bootstrap_payload(force_refresh=force_refresh)
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    gz = gzip.compress(raw, compresslevel=5)
    etag = f'"{hashlib.sha256(raw).hexdigest()[:24]}"'
    with _CACHE_LOCK:
        _BOOTSTRAP_CACHE = (raw, gz, etag)
        _BOOTSTRAP_CACHE_AT = time.time()
    return raw, gz, etag


def default_chapter_fallback() -> dict[str, Any]:
    return {"id": "chap-1", "partId": "part-1", "week": "W01", "title": "通用学习笔记", "color": "#1A7A5C"}


def infer_diagram_for_chapter(chap: dict[str, Any]) -> str:
    week = str(chap.get("week", "W03"))
    mapping = {
        "W01": "python-engineering", "W02": "btree-index", "W03": "hybrid-rrf",
        "W04": "async-arq-sse", "W05": "agent-fsm-mcp", "W06": "citation-gate",
        "W07": "eval-temporal", "W08": "network-tcp-sse", "W09": "deploy-testing",
        "W10": "deploy-testing",
    }
    return mapping.get(week, pick_svg_diagram("5.2"))


def ingest_uploaded_file(body: dict[str, Any], state: dict[str, Any]) -> tuple[dict[str, Any], int]:
    filename = Path(str(body.get("filename", "")).strip()).name
    suffix = Path(filename).suffix.lower()
    if not filename or suffix not in ALLOWED_IMPORT_EXTS:
        return {"error": f"仅支持导入 {', '.join(sorted(ALLOWED_IMPORT_EXTS))} 文件"}, 400

    if suffix == ".pdf" and not is_pdf_extract_available():
        return {
            "error": "当前云端轻量运行时不含 PDF 解析引擎（poppler-utils），请导入 .md / .markdown / .txt；教材 PDF 请在本机运行 scripts/bundle_for_cloud.py 后同步部署"
        }, 400

    content_b64 = str(body.get("contentBase64", "")).strip()
    if "," in content_b64 and content_b64.startswith("data:"):
        content_b64 = content_b64.split(",", 1)[1]
    content_b64 = re.sub(r"\s+", "", content_b64)
    if not content_b64:
        return {"error": "文件内容为空"}, 400

    try:
        raw_bytes = base64.b64decode(content_b64, validate=True)
    except (binascii.Error, ValueError):
        return {"error": "无效的 Base64 文件编码"}, 400

    if not raw_bytes or len(raw_bytes) > MAX_IMPORT_BYTES:
        return {"error": "文件体积超出限制（最大 30 MB）"}, 400

    target_node_id = str(body.get("targetNodeId", "")).strip()
    chapter_id = str(body.get("chapterId", "chap-3")).strip()

    slug = f"imp-{int(time.time() * 1000)}"
    saved_file = IMPORTED_DOCS_DIR / f"{slug}{suffix}"
    saved_file.write_bytes(raw_bytes)

    extracted_text = ""
    figures: list[dict[str, str]] = []
    doc_format = "pdf" if suffix == ".pdf" else "markdown"

    if suffix == ".pdf":
        txt_out = IMPORTED_DOCS_DIR / f"{slug}.txt"
        img_dir = IMPORTED_ASSETS_DIR / slug
        img_dir.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(["pdftotext", "-layout", str(saved_file), str(txt_out)], timeout=30, check=False)
            subprocess.run(["pdfimages", "-png", str(saved_file), str(img_dir / "fig")], timeout=30, check=False)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
        if txt_out.exists():
            extracted_text = clean_pdf_text(txt_out.read_text(encoding="utf-8", errors="ignore"))
            txt_out.write_text(extracted_text, encoding="utf-8")
        figures = filter_extracted_pngs(img_dir, slug, filename)
    else:
        extracted_text = raw_bytes.decode("utf-8", errors="ignore")
        if is_firestore_enabled():
            save_firestore_imported_text(slug, filename, extracted_text)

    title = Path(filename).stem
    doc_entry = {
        "id": slug,
        "filename": filename,
        "title": title,
        "format": doc_format,
        "badge": "导入 PDF" if suffix == ".pdf" else "导入 MD",
        "sizeKb": round(len(raw_bytes) / 1024, 1),
        "textFile": str(IMPORTED_DOCS_DIR / f"{slug}.txt") if suffix == ".pdf" else str(saved_file),
        "rawFile": str(saved_file),
        "cloudText": bool(is_firestore_enabled() and suffix != ".pdf"),
        "figures": figures,
        "mtime": now_local().strftime("%Y-%m-%d"),
    }
    state.setdefault("importedDocs", []).insert(0, doc_entry)

    sections = split_text_into_sections(title, extracted_text)
    created_node = None

    if target_node_id:
        ov = state.setdefault("nodeOverrides", {}).setdefault(target_node_id, {})
        if figures:
            ov.setdefault("extraImages", []).extend(figures)
        if sections:
            ov.setdefault("extraSections", []).extend(sections[:3])
    else:
        catalog = parse_master_catalog()
        chapters = catalog["chapters"] or [default_chapter_fallback()]
        chap = next((c for c in chapters if c["id"] == chapter_id), chapters[0])
        custom_idx = len(state.get("customNodes", [])) + 1
        created_node = {
            "id": f"custom-{int(time.time() * 1000)}",
            "code": f"导入.{custom_idx:02d}",
            "title": title,
            "status": "partial",
            "priority": "必会",
            "partId": chap["partId"],
            "chapterId": chap["id"],
            "chapterTitle": chap["title"],
            "week": chap["week"],
            "section": "自动导入笔记",
            "color": chap["color"],
            "sourceNote": f"自动提取自 {filename}（含 {len(figures)} 张配图）",
            "userNote": "",
            "codeSnippet": "",
            "labId": None,
            "isCustom": True,
            "rich": {
                "stars": "★★★ 导入精讲",
                "readingMin": max(3, min(18, len(extracted_text) // 850)),
                "sourceBadge": f"导入自 {filename}",
                "intuition": f"已自动从「{filename}」抽取 {len(extracted_text)} 字正文与 {len(figures)} 张高清插图，完整原文已同步归档至「原稿与 PDF 资料馆」。",
                "realImages": figures,
                "svgDiagram": infer_diagram_for_chapter(chap),
                "deepSections": sections or [{"title": "导入正文", "body": extracted_text[:2400]}],
                "comparison": None,
                "projectAnchor": f"归档于 {chap['week']} · {chap['title']}，随时可在 ⌘K 检索复盘。",
                "codeLang": "text",
                "codeExample": "",
                "codeOutput": "",
                "blindDrill": None,
                "interviewStandard": [],
                "interviewQA": [],
            },
        }
        ensure_v3_defaults_for_custom(created_node)
        state.setdefault("customNodes", []).append(created_node)

    save_user_state(state)
    return {
        "ok": True,
        "doc": doc_entry,
        "createdNode": created_node,
        "attachedTo": target_node_id or None,
        "figureCount": len(figures),
    }, 200


_TAILSCALE_ALLOWED_NETS = (
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("fd7a:115c:a1e0::/48"),
)


def _is_tailscale_only_enabled() -> bool:
    return os.environ.get("ISSUELENS_TAILSCALE_ONLY", "").strip().lower() in ("1", "true", "yes")


def _is_peer_allowed_tailscale_only(peer_ip: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address((peer_ip or "").split("%", 1)[0].strip())
        if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped:
            ip_obj = ip_obj.ipv4_mapped
        return any(ip_obj in net for net in _TAILSCALE_ALLOWED_NETS)
    except ValueError:
        return False


class StudyHandbookHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    _COMPRESSIBLE_PREFIXES = (
        "application/json",
        "application/javascript",
        "text/",
        "image/svg+xml",
    )

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _accepts_gzip(self) -> bool:
        ae = str(self.headers.get("Accept-Encoding", "") or "").lower()
        return "gzip" in ae

    def _matches_etag(self, etag: str) -> bool:
        inm = str(self.headers.get("If-None-Match", "") or "").strip()
        if not inm:
            return False
        if inm == "*":
            return True
        candidates = [c.strip() for c in inm.split(",")]
        return etag in candidates or f"W/{etag}" in candidates or etag.removeprefix("W/") in [c.removeprefix("W/") for c in candidates]

    def _send_security_headers(self, *, is_html: bool = False, is_svg: bool = False) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), geolocation=(), payment=(), usb=(), microphone=(self)")
        if self._is_https_request():
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        if is_svg:
            self.send_header("Content-Security-Policy", "default-src 'none'; sandbox")
        elif is_html:
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; "
                "frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
            )

    def _send_bytes(
        self,
        raw: bytes,
        content_type: str,
        status: int = 200,
        cache_control: str = "no-store",
        etag: str | None = None,
        extra_headers: dict[str, str] | None = None,
        precompressed_gzip: bytes | None = None,
    ) -> None:
        is_html = content_type.lower().startswith("text/html")
        is_svg = content_type.lower().startswith("image/svg+xml")
        if status == 200 and etag and self._matches_etag(etag):
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache_control)
            self.send_header("Vary", "Accept-Encoding")
            self._send_security_headers(is_html=is_html, is_svg=is_svg)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        compressible = any(content_type.lower().startswith(p) for p in self._COMPRESSIBLE_PREFIXES)
        use_gzip = compressible and (precompressed_gzip is not None or len(raw) >= 512) and self._accepts_gzip()
        if use_gzip:
            payload = precompressed_gzip if precompressed_gzip is not None else gzip.compress(raw, compresslevel=5)
        else:
            payload = raw

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", cache_control)
        if etag:
            self.send_header("ETag", etag)
        if compressible:
            self.send_header("Vary", "Accept-Encoding")
        if use_gzip:
            self.send_header("Content-Encoding", "gzip")
        self._send_security_headers(is_html=is_html, is_svg=is_svg)
        for k, v in (extra_headers or {}).items():
            if k.lower() != "x-content-type-options":
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _enforce_network_guard(self) -> bool:
        if not _is_tailscale_only_enabled():
            return True
        peer_ip = str(self.client_address[0]) if self.client_address else ""
        if _is_peer_allowed_tailscale_only(peer_ip):
            return True
        self._send_json(
            {"error": "仅允许本机 localhost 或 Tailscale 私人内网设备访问"},
            403,
        )
        return False

    def _is_https_request(self) -> bool:
        xfp = str(self.headers.get("X-Forwarded-Proto", "") or "")
        first_proto = xfp.split(",")[0].strip().lower()
        if first_proto == "https":
            return True
        cfv = str(self.headers.get("CF-Visitor", "") or "").lower()
        return '"https"' in cfv

    def _client_ip(self) -> str:
        xff = str(self.headers.get("X-Forwarded-For", "") or "")
        if xff:
            parts = [p.strip() for p in xff.split(",") if p.strip()]
            if parts:
                # Google Cloud Run GFE appends the real client IP on the right; taking parts[-1] prevents XFF spoofing
                return (parts[-1] if is_cloud_run() else parts[0])[:64]
        return str(self.client_address[0]) if self.client_address else "unknown"

    def _enforce_post_csrf(self) -> bool:
        ct_hdr = str(self.headers.get("Content-Type", "") or "").lower()
        if not ct_hdr.startswith("application/json"):
            self._send_json({"error": "Content-Type must be application/json"}, 415)
            return False
        origin = str(self.headers.get("Origin", "") or "").strip()
        host = str(self.headers.get("Host", "") or "").strip().lower()
        if origin and host:
            origin_host = (urllib.parse.urlparse(origin).netloc or "").lower()
            if origin_host and origin_host != host:
                self._send_json({"error": "Cross-origin POST rejected"}, 403)
                return False
        return True

    def _send_json(self, data: Any, status: int = 200, cache_control: str = "no-store", use_etag: bool = False) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        etag = f'"{hashlib.sha256(raw).hexdigest()[:24]}"' if (use_etag and status == 200) else None
        self._send_bytes(
            raw,
            "application/json; charset=utf-8",
            status=status,
            cache_control=cache_control,
            etag=etag,
        )

    def _read_json_body(self) -> tuple[dict[str, Any] | None, int]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None, 400
        if length <= 0:
            return {}, 200
        if length > MAX_IMPORT_BYTES + 12 * 1024 * 1024:  # allow base64 overhead
            return None, 413
        try:
            raw = self.rfile.read(length)
            parsed = json.loads(raw.decode("utf-8"))
            if not isinstance(parsed, dict):
                return None, 400
            return parsed, 200
        except Exception:
            return None, 400

    def do_GET(self) -> None:
        if not self._enforce_network_guard():
            return
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if route == "/api/auth/status":
            self._send_json({
                "authRequired": is_auth_enabled(),
                "authenticated": check_request_auth(self.headers),
                "capabilities": get_runtime_capabilities(),
            })
            return

        if route.startswith("/api/") and not check_request_auth(self.headers):
            self._send_json({"error": "unauthorized", "authRequired": True}, 401)
            return

        if route == "/api/acp/status":
            peer_ip = str(self.client_address[0]) if self.client_address else ""
            self._send_json(ACP_BRIDGE.status(self.headers, peer_ip))
            return

        if route == "/api/settings":
            cfg = load_ai_settings()
            self._send_json({
                "configured": bool(cfg["apiKey"]),
                "apiBase": cfg["apiBase"],
                "model": cfg["model"],
                "maskedKey": mask_api_key(cfg["apiKey"]),
                "authRequired": is_auth_enabled(),
                "cloudMode": is_cloud_run(),
                "envConfigured": bool(os.environ.get("ISSUELENS_AI_KEY", "").strip()),
            })
            return

        if route == "/api/export/handbook":
            raw_week = (qs.get("week", ["all"])[0] or "all").strip().upper()
            m_short = re.fullmatch(r"W(\d)", raw_week)
            if m_short:
                raw_week = f"W0{m_short.group(1)}"
            bootstrap = build_bootstrap_payload()
            valid_weeks = {str(c.get("week", "")).upper() for c in bootstrap.get("chapters", []) if c.get("week")}
            if raw_week != "ALL" and raw_week not in valid_weeks:
                self._send_json({"error": f"无效周次参数: {raw_week}（可选 all 或 {', '.join(sorted(valid_weeks))}）"}, 400)
                return
            week_filter = None if raw_week == "ALL" else raw_week
            md = build_markdown_export(bootstrap, week=week_filter).encode("utf-8")
            date_tag = now_local().strftime("%Y%m%d")
            fname = f"IssueLens-{week_filter}-weekly-review-{date_tag}.md" if week_filter else f"IssueLens-interview-handbook-{date_tag}.md"
            self._send_bytes(
                md,
                "text/markdown; charset=utf-8",
                status=200,
                cache_control="no-store",
                extra_headers={"Content-Disposition": f'attachment; filename="{fname}"'},
            )
            return

        if route in ("/api/bootstrap", "/api/sync"):
            is_sync = route == "/api/sync"
            try:
                raw, gz, etag = get_cached_bootstrap_response(force_refresh=is_sync)
            except FirestorePersistenceError as exc:
                self._send_json({"error": str(exc)}, 503)
                return
            cc = "no-store" if is_sync else "private, no-cache"
            self._send_bytes(
                raw,
                "application/json; charset=utf-8",
                status=200,
                cache_control=cc,
                etag=None if is_sync else etag,
                precompressed_gzip=gz,
            )
            return

        if route == "/api/note":
            rel_path = qs.get("path", [""])[0]
            kind = qs.get("kind", ["desktop_md"])[0]

            # 1. Pre-extracted Downloads Textbook PDF
            if kind == "downloads_pdf" or any(p["id"] == rel_path for p in DOWNLOADS_TEXTBOOK_PDFS):
                pdf = next((p for p in DOWNLOADS_TEXTBOOK_PDFS if p["id"] == rel_path), None)
                if not pdf:
                    self._send_json({"error": "PDF not found"}, 404)
                    return
                txt = clean_pdf_text(pdf["extractText"].read_text(encoding="utf-8", errors="ignore")) if pdf["extractText"].exists() else ""
                fp = DOWNLOADS_DIR / pdf["filename"]
                mtime = time.strftime("%Y-%m-%d %H:%M", time.localtime(fp.stat().st_mtime)) if fp.exists() else "2026-12-25"
                self._send_json({
                    "kind": "downloads_pdf",
                    "path": pdf["filename"],
                    "title": pdf["title"],
                    "rawPdfUrl": f"/api/download_pdf?id={urllib.parse.quote(pdf['id'])}",
                    "figures": pdf["figures"],
                    "text": txt,
                    "mtime": mtime,
                })
                return

            # 2. Auto-discovered new study PDF in Downloads
            if rel_path.startswith("dl-auto-"):
                fname = Path(rel_path[len("dl-auto-"):]).name
                fp = safe_confined_path(DOWNLOADS_DIR, str(DOWNLOADS_DIR / fname))
                if not fp or fp.suffix.lower() != ".pdf":
                    self._send_json({"error": "PDF not found"}, 404)
                    return
                txt = ""
                try:
                    proc = subprocess.run(["pdftotext", "-layout", str(fp), "-"], capture_output=True, text=True, timeout=20, check=False)
                    txt = clean_pdf_text(proc.stdout or "")
                except Exception:
                    pass
                self._send_json({
                    "kind": "downloads_pdf",
                    "path": fp.name,
                    "title": fp.stem,
                    "rawPdfUrl": f"/api/download_pdf?id={urllib.parse.quote(rel_path)}",
                    "figures": [],
                    "text": txt,
                    "mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(fp.stat().st_mtime)),
                })
                return

            # 3. Imported doc (MD returns markdown; PDF returns text + rawPdfUrl!)
            state = load_user_state()
            imp = next((d for d in state.get("importedDocs", []) if d["id"] == rel_path), None)
            if imp:
                tf = safe_confined_path(IMPORTED_DOCS_DIR, imp.get("textFile", ""))
                txt = tf.read_text(encoding="utf-8", errors="ignore") if tf else ""
                if not txt and is_firestore_enabled():
                    cloud_txt = load_firestore_imported_text(imp["id"])
                    if cloud_txt is not None:
                        txt = cloud_txt
                fmt = imp.get("format", "markdown" if imp.get("filename", "").endswith((".md", ".markdown")) else "pdf")
                if fmt == "markdown":
                    self._send_json({
                        "kind": "desktop_md",
                        "path": imp["filename"],
                        "title": imp["title"],
                        "markdown": txt,
                        "mtime": imp.get("mtime", ""),
                    })
                else:
                    self._send_json({
                        "kind": "imported_pdf",
                        "path": imp["filename"],
                        "title": imp["title"],
                        "rawPdfUrl": f"/api/download_pdf?id={urllib.parse.quote(imp['id'])}",
                        "figures": imp.get("figures", []),
                        "text": txt,
                        "mtime": imp.get("mtime", ""),
                    })
                return

            # 4. Desktop Markdown
            target = safe_study_path(rel_path)
            if not target or target.suffix.lower() != ".md":
                self._send_json({"error": "Note not found"}, 404)
                return
            content = target.read_text(encoding="utf-8", errors="ignore")
            base_rel = target.parent.relative_to(STUDY_DIR)

            def repl_img(m: re.Match[str]) -> str:
                alt = m.group(1)
                img_ref = m.group(2).strip()
                if img_ref.startswith(("http://", "https://", "/")):
                    return m.group(0)
                resolved_rel = os.path.normpath((base_rel / img_ref).as_posix())
                return f"![{alt}](/api/asset?path={urllib.parse.quote(resolved_rel)})"

            rewritten = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, content)
            self._send_json({
                "kind": "desktop_md",
                "path": rel_path,
                "markdown": rewritten,
                "mtime": now_local().fromtimestamp(target.stat().st_mtime, tz=now_local().tzinfo).strftime("%Y-%m-%d %H:%M"),
            })
            return

        if route == "/api/hot100/guide":
            pid = qs.get("id", [""])[0].strip()
            if not pid or len(pid) > 160:
                self._send_json({"error": "missing or invalid problem id"}, 400)
                return
            from hot100_guides import get_hot100_guide

            hot_weeks = parse_hot100_and_interviews().get("weeks", [])
            guide = get_hot100_guide(pid, hot_weeks)
            if not guide:
                self._send_json({"error": "guide not found"}, 404)
                return
            self._send_json({"ok": True, "guide": guide})
            return

        if route == "/api/download_pdf":
            pid = qs.get("id", [""])[0]
            fp: Path | None = None
            pdf = next((p for p in DOWNLOADS_TEXTBOOK_PDFS if p["id"] == pid), None)
            if pdf:
                fp = safe_confined_path(DOWNLOADS_DIR, str(DOWNLOADS_DIR / pdf["filename"]))
            elif pid.startswith("dl-auto-"):
                fname = Path(pid[len("dl-auto-"):]).name
                fp = safe_confined_path(DOWNLOADS_DIR, str(DOWNLOADS_DIR / fname))
            else:
                state = load_user_state()
                imp = next((d for d in state.get("importedDocs", []) if d["id"] == pid), None)
                if imp:
                    fp = safe_confined_path(IMPORTED_DOCS_DIR, imp.get("rawFile", ""))
            if not fp or fp.suffix.lower() != ".pdf":
                self.send_error(404)
                return
            data = fp.read_bytes()
            self._send_bytes(
                data,
                "application/pdf",
                status=200,
                cache_control="private, max-age=3600" if is_auth_enabled() else "public, max-age=3600",
            )
            return

        if route == "/api/asset":
            rel_path = qs.get("path", [""])[0]
            target = safe_study_path(rel_path)
            if not target or target.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"):
                self.send_error(404, "Asset not found")
                return
            ctype, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self._send_bytes(
                data,
                ctype or "application/octet-stream",
                status=200,
                cache_control="private, max-age=3600" if is_auth_enabled() else "public, max-age=3600",
            )
            return

        if route.startswith("/api/"):
            self._send_json({"error": "Not found"}, 404)
            return

        # Gate private pasted/extracted/studio assets behind auth when multi-device auth is enabled
        if (
            route.startswith("/assets/imported/")
            or route.startswith("/assets/pdf_figs/")
            or route.startswith("/assets/studio_figs/")
        ) and not check_request_auth(self.headers):
            self.send_error(401, "Unauthorized")
            return

        # Static web files (proper 404 for missing assets/files, SPA fallback only for extensionless routes!)
        rel_file = "index.html" if route in ("/", "") else route.lstrip("/")
        file_path = (WEB_DIR / rel_file).resolve()
        if WEB_DIR.resolve() not in file_path.parents and file_path != WEB_DIR.resolve():
            self.send_error(403)
            return
        if not file_path.exists() or file_path.is_dir():
            # Fallback to Firestore for pasted screenshots after Cloud Run scale-to-zero
            if route.startswith("/assets/imported/") and is_firestore_enabled():
                fname = Path(route).name
                if fname and "/" not in fname and ".." not in fname:
                    asset = load_firestore_asset(fname)
                    if asset is not None:
                        raw_img, img_ct = asset
                        etag = f'"{hashlib.sha256(raw_img).hexdigest()[:16]}"'
                        self._send_bytes(
                            raw_img,
                            img_ct,
                            status=200,
                            cache_control="private, max-age=86400",
                            etag=etag,
                        )
                        return
            if route.startswith("/assets/") or Path(rel_file).suffix != "":
                self.send_error(404, "File not found")
                return
            file_path = WEB_DIR / "index.html"

        ctype, _ = mimetypes.guess_type(str(file_path))
        if file_path.suffix == ".js": ctype = "application/javascript; charset=utf-8"
        elif file_path.suffix == ".css": ctype = "text/css; charset=utf-8"
        elif file_path.suffix == ".html": ctype = "text/html; charset=utf-8"
        elif file_path.suffix == ".json": ctype = "application/json; charset=utf-8"

        st = file_path.stat()
        etag = f'"{st.st_mtime_ns:x}-{st.st_size:x}"'
        is_private_asset = (
            route.startswith("/assets/imported/")
            or route.startswith("/assets/pdf_figs/")
            or route.startswith("/assets/studio_figs/")
        )
        is_versioned_fig = route.startswith("/assets/pdf_figs/") or route.startswith("/assets/studio_figs/")
        is_static_image = file_path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".ico")
        if is_versioned_fig:
            cc = "private, no-cache"
        elif is_private_asset:
            cc = "private, max-age=86400" if is_auth_enabled() else "private, max-age=3600"
        elif is_static_image:
            cc = "public, max-age=604800"
        else:
            cc = "public, max-age=0, must-revalidate"

        if self._matches_etag(etag):
            self._send_bytes(b"", ctype or "application/octet-stream", status=200, cache_control=cc, etag=etag)
            return

        data = file_path.read_bytes()
        self._send_bytes(
            data,
            ctype or "application/octet-stream",
            status=200,
            cache_control=cc,
            etag=etag,
        )

    def do_POST(self) -> None:
        if not self._enforce_network_guard():
            return
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        if route.startswith("/api/") and not self._enforce_post_csrf():
            return
        body, status = self._read_json_body()
        if body is None:
            self._send_json({"error": "请求体无效或过大"}, status)
            return

        if route == "/api/auth/login":
            if not is_auth_enabled():
                self._send_json({"ok": True, "authRequired": False})
                return
            cip = self._client_ip()
            if not check_login_rate_limit(cip):
                self._send_json({"error": "登录尝试过于频繁，请 5 分钟后再试"}, 429)
                return
            password = str(body.get("password", "") or "")
            if not verify_login_password(password):
                record_login_failure(cip)
                self._send_json({"error": "密码错误，请重试"}, 401)
                return
            clear_login_failures(cip)
            tok = make_session_token()
            secure_attr = "; Secure" if self._is_https_request() else ""
            raw = json.dumps({"ok": True, "authenticated": True}).encode("utf-8")
            self._send_bytes(
                raw,
                "application/json; charset=utf-8",
                status=200,
                cache_control="no-store",
                extra_headers={
                    "Set-Cookie": f"issuelens_auth={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age=1209600{secure_attr}",
                },
            )
            return

        if route == "/api/auth/logout":
            existing_tok = extract_session_cookie(self.headers)
            if existing_tok:
                revoke_session_token(existing_tok)
            secure_attr = "; Secure" if self._is_https_request() else ""
            raw = json.dumps({"ok": True}).encode("utf-8")
            self._send_bytes(
                raw,
                "application/json; charset=utf-8",
                status=200,
                cache_control="no-store",
                extra_headers={
                    "Set-Cookie": f"issuelens_auth=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0{secure_attr}",
                },
            )
            return

        if route.startswith("/api/") and not check_request_auth(self.headers):
            self._send_json({"error": "unauthorized", "authRequired": True}, 401)
            return

        if route.startswith("/api/acp/"):
            ct_hdr = str(self.headers.get("Content-Type", "") or "").lower()
            if not ct_hdr.startswith("application/json"):
                self._send_json({"error": "Content-Type must be application/json"}, 415)
                return
            peer_ip = str(self.client_address[0]) if self.client_address else ""
            allowed, reason = is_local_acp_allowed(self.headers, peer_ip)
            if not allowed:
                self._send_json({"error": reason, "available": False}, 403)
                return

            if route == "/api/acp/session/new":
                model_id = str(body.get("modelId", "") or "").strip()[:80] or None
                try:
                    info = ACP_BRIDGE.create_session(model_id=model_id)
                    self._send_json({"ok": True, **info})
                except Exception as exc:
                    self._send_json({"error": f"启动本机 agy acp 会话失败: {exc}"}, 500)
                return

            if route == "/api/acp/session/model":
                sid = str(body.get("sessionId", "") or "").strip()
                mid = str(body.get("modelId", "") or "").strip()
                if not sid or not mid:
                    self._send_json({"error": "missing sessionId or modelId"}, 400)
                    return
                try:
                    self._send_json(ACP_BRIDGE.set_model(sid, mid))
                except LookupError:
                    self._send_json({"error": "session_expired"}, 410)
                except Exception as exc:
                    self._send_json({"error": str(exc)}, 500)
                return

            if route == "/api/acp/session/cancel":
                sid = str(body.get("sessionId", "") or "").strip()
                if sid:
                    ACP_BRIDGE.cancel_session(sid)
                self._send_json({"ok": True})
                return

            if route == "/api/acp/session/close":
                sid = str(body.get("sessionId", "") or "").strip()
                if sid:
                    ACP_BRIDGE.close_session(sid)
                self._send_json({"ok": True})
                return

            if route == "/api/acp/prompt/stream":
                sid = str(body.get("sessionId", "") or "").strip()
                prompt_text = str(body.get("prompt", "") or "").strip()
                if not sid or not prompt_text:
                    self._send_json({"error": "missing sessionId or prompt"}, 400)
                    return
                if len(prompt_text) > 16000:
                    prompt_text = prompt_text[:16000]
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "close")
                self.send_header("X-Accel-Buffering", "no")
                self.end_headers()
                try:
                    for ev in ACP_BRIDGE.stream_prompt(sid, prompt_text):
                        chunk = f"data: {json.dumps(ev, ensure_ascii=False)}\n\n".encode("utf-8")
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                except Exception as exc:
                    try:
                        err_ev = f"data: {json.dumps({'type': 'error', 'message': str(exc)}, ensure_ascii=False)}\n\n".encode("utf-8")
                        self.wfile.write(err_ev)
                        self.wfile.flush()
                    except Exception:
                        pass
                return

            self._send_json({"error": "Unknown ACP route"}, 404)
            return

        if route == "/api/settings":
            api_base = str(body.get("apiBase", "") or "")
            model = str(body.get("model", "") or "")
            api_key = body.get("apiKey", None)
            if api_key is not None and not isinstance(api_key, str):
                self._send_json({"error": "invalid apiKey"}, 400)
                return
            res, code = save_ai_settings(api_base, api_key, model)
            self._send_json(res, code)
            return

        if route == "/api/chat/parse":
            raw_text = body.get("rawText", "")
            if not isinstance(raw_text, str) or not raw_text.strip():
                self._send_json({"error": "请输入或粘贴聊天内容"}, 400)
                return
            use_ai = bool(body.get("useAI", False))
            if use_ai:
                parsed_ai, err = ai_structure_chat_note(raw_text)
                if err:
                    self._send_json({"error": err}, 400)
                    return
                self._send_json({"ok": True, "mode": "ai", "structured": parsed_ai})
                return
            parsed_md = parse_chat_markdown(raw_text, str(body.get("title", "") or ""))
            self._send_json({"ok": True, "mode": "offline", "structured": parsed_md})
            return

        if route == "/api/mock/ai-grade":
            q = str(body.get("question", "") or "").strip()
            ref = str(body.get("answer", "") or "").strip()
            draft = str(body.get("draft", "") or "").strip()
            kps = body.get("keyPoints", [])
            if not q or not draft:
                self._send_json({"error": "请先在速记框输入你的口述要点，再请 AI 面试官批改追问"}, 400)
                return
            if not isinstance(kps, list):
                kps = []
            res, err = ai_grade_mock_answer(q, ref, [str(x) for x in kps[:8]], draft)
            if err:
                self._send_json({"error": err}, 400)
                return
            self._send_json({"ok": True, "grade": res})
            return

        with _cross_process_state_lock():
            try:
                self._handle_post_locked(route, body)
            except FirestorePersistenceError as exc:
                self._send_json({"error": str(exc)}, 503)

    def _handle_post_locked(self, route: str, body: dict[str, Any]) -> None:
        state = load_user_state(force_refresh=is_firestore_enabled())

        if route == "/api/ingest/rich":
            mode = str(body.get("mode", "new") or "new").strip().lower()
            if mode not in ("new", "append"):
                self._send_json({"error": "mode must be 'new' or 'append'"}, 400)
                return

            # Allow rawMarkdown shortcut for quick copy-paste ingestion
            raw_md = body.get("rawMarkdown", "")
            if isinstance(raw_md, str) and raw_md.strip() and not body.get("deepSections"):
                parsed_md = parse_chat_markdown(raw_md, str(body.get("title", "") or ""))
                for k, v in parsed_md.items():
                    if not body.get(k):
                        body[k] = v

            catalog = parse_master_catalog()
            if mode == "append":
                target_id = str(body.get("targetNodeId", "") or "").strip()
                all_ids = {n["id"] for n in catalog["nodes"]} | {c["id"] for c in state.get("customNodes", [])}
                if not target_id or target_id not in all_ids:
                    self._send_json({"error": f"targetNodeId 不存在: {target_id!r}"}, 400)
                    return

                new_secs = []
                for sec in body.get("deepSections", []) or []:
                    if isinstance(sec, dict) and str(sec.get("title", "")).strip():
                        item = {"title": str(sec["title"]).strip()[:120], "body": str(sec.get("body", "")).strip()[:4000]}
                        if isinstance(sec.get("bullets"), list) and sec["bullets"]:
                            item["bullets"] = [str(b).strip()[:300] for b in sec["bullets"][:10] if str(b).strip()]
                        new_secs.append(item)
                if not new_secs and str(body.get("intuition", "")).strip():
                    new_secs.append({
                        "title": str(body.get("title", "") or "反重力对话补充精要").strip()[:100],
                        "body": str(body["intuition"]).strip()[:3000],
                    })

                new_qa = [
                    {"q": str(x.get("q", "")).strip()[:300], "a": str(x.get("a", "")).strip()[:2000]}
                    for x in (body.get("extraQA", []) or [])
                    if isinstance(x, dict) and str(x.get("q", "")).strip() and str(x.get("a", "")).strip()
                ]
                new_tree = [
                    {
                        "tier": str(x.get("tier", "补充追问")).strip()[:30],
                        "q": str(x.get("q", "")).strip()[:300],
                        "keyPoints": [str(kp).strip()[:80] for kp in (x.get("keyPoints") or [])[:6] if str(kp).strip()],
                        "a": str(x.get("a", "")).strip()[:2000],
                    }
                    for x in (body.get("interviewTree", []) or [])
                    if isinstance(x, dict) and str(x.get("q", "")).strip() and str(x.get("a", "")).strip()
                ]
                new_imgs = [
                    {"type": "web", "path": str(im["path"]).strip(), "caption": str(im.get("caption", "补充配图")).strip()[:160]}
                    for im in (body.get("extraImages", []) or [])
                    if isinstance(im, dict) and is_safe_web_image_path(str(im.get("path", "")))
                ]
                clean_diff = sanitize_code_diff(body.get("codeDiff"))
                clean_drill = sanitize_blind_drill(body.get("blindDrill"))

                custom_hit = next((cn for cn in state.get("customNodes", []) if cn["id"] == target_id), None)
                if custom_hit is not None:
                    rich = custom_hit.setdefault("rich", {})
                    if new_secs:
                        rich["deepSections"] = list(rich.get("deepSections", [])) + new_secs
                    if new_qa:
                        rich["interviewQA"] = list(rich.get("interviewQA", [])) + new_qa
                    if new_tree:
                        rich["interviewTree"] = list(rich.get("interviewTree", [])) + new_tree
                    if new_imgs:
                        rich["realImages"] = list(rich.get("realImages", [])) + new_imgs
                    if clean_diff:
                        rich["codeDiff"] = clean_diff
                    if clean_drill:
                        rich["blindDrill"] = clean_drill
                else:
                    ov = state.setdefault("nodeOverrides", {}).setdefault(target_id, {})
                    if new_secs:
                        ov["extraSections"] = list(ov.get("extraSections", [])) + new_secs
                    if new_qa:
                        ov["extraQA"] = list(ov.get("extraQA", [])) + new_qa
                    if new_tree:
                        ov["extraTree"] = list(ov.get("extraTree", [])) + new_tree
                    if new_imgs:
                        ov["extraImages"] = list(ov.get("extraImages", [])) + new_imgs
                    if clean_diff:
                        ov["extraDiff"] = clean_diff
                    if clean_drill:
                        ov["extraDrill"] = clean_drill

                _schedule_srs(state, target_id, 48, kind="node", streak=0)
                _bump_activity(state, 2)
                save_user_state(state)
                self._send_json({
                    "ok": True,
                    "mode": "append",
                    "nodeId": target_id,
                    "message": f"已无损追加到节点 {target_id} 并加入 48h 复习队列",
                })
                return

            # mode == "new"
            title = str(body.get("title", "") or "").strip()[:140]
            if not title:
                self._send_json({"error": "title required"}, 400)
                return
            chapters = catalog["chapters"] or [default_chapter_fallback()]
            chapter_id = str(body.get("chapterId", "chap-4") or "chap-4")
            chap = next((c for c in chapters if c["id"] == chapter_id), chapters[0])
            custom_idx = len(state.get("customNodes", [])) + 1
            freq = str(body.get("interviewFreq", "A") or "A").upper()
            if freq not in ("S", "A", "B"):
                freq = "A"
            status_val = str(body.get("status", "partial") or "partial")
            if status_val not in ("todo", "partial", "mastered"):
                status_val = "partial"
            prio = str(body.get("priority", "必会" if freq == "S" else "加分") or "必会")
            intuition = str(body.get("intuition", "") or "").strip() or f"围绕「{title}」整理的反重力高密度笔记。"
            story = str(body.get("storyIntro", "") or "").strip()
            code_lang = str(body.get("codeLang", "python") or "python").strip()[:24]
            code_example = str(body.get("codeExample", "") or body.get("codeSnippet", "") or "").strip()
            deep_secs = [
                {
                    "title": str(s.get("title", "核心拆解")).strip()[:120],
                    "body": str(s.get("body", "")).strip()[:4000],
                    **({"bullets": [str(b).strip()[:300] for b in s["bullets"][:10] if str(b).strip()]} if isinstance(s.get("bullets"), list) and s["bullets"] else {}),
                }
                for s in (body.get("deepSections", []) or [])
                if isinstance(s, dict) and (str(s.get("body", "")).strip() or s.get("bullets"))
            ] or [{"title": "核心拆解与实战总结", "body": intuition}]
            extra_imgs = [
                {"type": "web", "path": str(im["path"]).strip(), "caption": str(im.get("caption", "笔记配图")).strip()[:160]}
                for im in (body.get("extraImages", []) or [])
                if isinstance(im, dict) and is_safe_web_image_path(str(im.get("path", "")))
            ]
            tree = [
                {
                    "tier": str(t.get("tier", "一面追问")).strip()[:30],
                    "q": str(t.get("q", "")).strip()[:300],
                    "keyPoints": [str(kp).strip()[:80] for kp in (t.get("keyPoints") or [])[:6] if str(kp).strip()],
                    "a": str(t.get("a", "")).strip()[:2000],
                }
                for t in (body.get("interviewTree", []) or [])
                if isinstance(t, dict) and str(t.get("q", "")).strip() and str(t.get("a", "")).strip()
            ]
            qa_list = [
                {"q": str(x.get("q", "")).strip()[:300], "a": str(x.get("a", "")).strip()[:2000]}
                for x in (body.get("extraQA", []) or [])
                if isinstance(x, dict) and str(x.get("q", "")).strip() and str(x.get("a", "")).strip()
            ]
            if not qa_list and not tree:
                qa_list = [{"q": f"请 60 秒讲清「{title}」的底层机制与工程边界？", "a": intuition}]
            clean_diff = sanitize_code_diff(body.get("codeDiff"))
            clean_drill = sanitize_blind_drill(body.get("blindDrill"))

            new_node = {
                "id": f"sync-{int(time.time() * 1000)}",
                "code": f"同步.{custom_idx:02d}",
                "title": title,
                "status": status_val,
                "priority": prio,
                "interviewFreq": freq,
                "partId": chap["partId"],
                "chapterId": chap["id"],
                "chapterTitle": chap["title"],
                "week": chap["week"],
                "section": "反重力同步与速记沉淀",
                "color": chap["color"],
                "sourceNote": str(body.get("sourceNote", "反重力对话结构化同步")).strip()[:120],
                "userNote": str(body.get("userNote", "") or "").strip(),
                "codeSnippet": code_example,
                "labId": None,
                "isCustom": True,
                "rich": {
                    "stars": f"★★★ {freq} 级同步精编",
                    "readingMin": max(4, min(15, len(deep_secs) * 2 + 2)),
                    "sourceBadge": "反重力同步精编",
                    "storyIntro": story,
                    "intuition": intuition,
                    "realImages": extra_imgs,
                    "svgDiagram": str(body.get("svgDiagram", "") or "").strip() or infer_diagram_for_chapter(chap),
                    "deepSections": deep_secs,
                    "comparison": None,
                    "projectAnchor": f"沉淀自反重力学习会话 · 归档于 {chap['week']}，已自动排入 48h 间隔复习队列。",
                    "codeLang": code_lang,
                    "codeExample": code_example,
                    "codeOutput": "",
                    "codeDiff": clean_diff,
                    "blindDrill": clean_drill,
                    "interviewStandard": [intuition],
                    "interviewTree": tree,
                    "interviewQA": qa_list,
                },
            }
            ensure_v3_defaults_for_custom(new_node)
            state.setdefault("customNodes", []).append(new_node)
            _schedule_srs(state, new_node["id"], 48, kind="node", streak=0)
            _bump_activity(state, 2)
            save_user_state(state)
            self._send_json({
                "ok": True,
                "mode": "new",
                "nodeId": new_node["id"],
                "node": new_node,
                "message": f"已创建图解卡片「{title}」并加入 48h 复习队列",
            })
            return

        if route == "/api/asset/paste":
            raw_b64 = body.get("contentBase64", "")
            if not isinstance(raw_b64, str) or not raw_b64.strip():
                self._send_json({"error": "missing image payload"}, 400)
                return
            payload_str = raw_b64.strip()
            if "," in payload_str and payload_str.lower().startswith("data:"):
                payload_str = payload_str.split(",", 1)[1]
            payload_str = re.sub(r"\s+", "", payload_str)
            try:
                img_bytes = base64.b64decode(payload_str, validate=True)
            except (binascii.Error, ValueError):
                self._send_json({"error": "invalid base64 image"}, 400)
                return
            if len(img_bytes) == 0 or len(img_bytes) > MAX_PASTE_BYTES:
                self._send_json({"error": "image size must be between 1B and 8MB"}, 413 if len(img_bytes) > MAX_PASTE_BYTES else 400)
                return
            try:
                if Image is not None:
                    with Image.open(io.BytesIO(img_bytes)) as im:
                        fmt = (im.format or "").upper()
                        if fmt not in ("PNG", "JPEG", "WEBP", "GIF"):
                            self._send_json({"error": "unsupported image format (PNG/JPEG/WEBP/GIF only)"}, 400)
                            return
                        w, h = im.size
                        if w < 4 or h < 4 or w > 8000 or h > 8000:
                            self._send_json({"error": "invalid image dimensions"}, 400)
                            return
                        im.verify()
                        ext = "jpg" if fmt == "JPEG" else fmt.lower()
                else:
                    meta = _detect_image_header(img_bytes)
                    if not meta:
                        self._send_json({"error": "unsupported image format (PNG/JPEG/WEBP/GIF only)"}, 400)
                        return
                    ext, w, h = meta
                    if w < 4 or h < 4 or w > 8000 or h > 8000:
                        self._send_json({"error": "invalid image dimensions"}, 400)
                        return
            except Exception:
                self._send_json({"error": "corrupted or invalid image file"}, 400)
                return

            if is_firestore_enabled() and len(img_bytes) > MAX_FIRESTORE_ASSET_RAW_BYTES:
                self._send_json(
                    {"error": f"云端持久化截图需 <= {MAX_FIRESTORE_ASSET_RAW_BYTES // 1024} KB（前端已自动压缩，如仍超限请裁切后粘贴）"},
                    413,
                )
                return

            digest = hashlib.sha256(img_bytes).hexdigest()[:10]
            fname = f"paste_{int(time.time() * 1000)}_{digest}.{ext}"
            img_ctype = {
                "png": "image/png",
                "jpg": "image/jpeg",
                "webp": "image/webp",
                "gif": "image/gif",
            }.get(ext, "application/octet-stream")
            if is_firestore_enabled():
                save_firestore_asset(fname, img_bytes, img_ctype)
            out_path = IMPORTED_ASSETS_DIR / fname
            out_path.write_bytes(img_bytes)
            _bump_activity(state, 1)
            save_user_state(state)
            self._send_json({
                "ok": True,
                "url": f"./assets/imported/{fname}",
                "width": w,
                "height": h,
            })
            return

        if route == "/api/srs/complete":
            item_id = body.get("id", "")
            outcome = body.get("outcome", "pass")
            if not isinstance(item_id, str) or not item_id.strip() or len(item_id.strip()) > 120:
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            if outcome not in ("pass", "again"):
                self._send_json({"error": "outcome must be 'pass' or 'again'"}, 400)
                return
            item_id = item_id.strip()
            catalog = parse_master_catalog()
            valid_node_ids = {n["id"] for n in catalog.get("nodes", [])} | {
                cn.get("id", "") for cn in state.get("customNodes", [])
            }
            hot100_ids = {
                p["id"]
                for w in parse_hot100_and_interviews().get("weeks", [])
                for p in w.get("problems", [])
            }
            if item_id not in valid_node_ids and item_id not in hot100_ids:
                self._send_json({"error": "unknown item id"}, 400)
                return
            existing = state.setdefault("srsReviews", {}).get(item_id, {})
            kind = "hot100" if item_id in hot100_ids else "node"
            prev_streak = int(existing.get("streak", 0)) if isinstance(existing.get("streak"), int) else 0
            promoted_node_id: str | None = None
            if outcome == "pass":
                next_streak = prev_streak + 1
                # Evidence-based 3-month interview prep spacing: 48h -> 7d (168h) -> 15d (360h) -> 30d (720h)
                next_hours = 168 if next_streak == 1 else 360 if next_streak == 2 else 720
                _schedule_srs(state, item_id, next_hours, kind=kind, streak=next_streak)
                if kind == "hot100":
                    state.setdefault("hot100", {})[item_id] = "blind_ac"
                else:
                    # Auto-promote partial -> mastered once the 48h blind recall passes!
                    updated_custom = False
                    for cn in state.get("customNodes", []):
                        if cn.get("id") == item_id:
                            if cn.get("status") != "mastered":
                                cn["status"] = "mastered"
                                promoted_node_id = item_id
                            updated_custom = True
                            break
                    if not updated_custom:
                        ov = state.setdefault("nodeOverrides", {}).setdefault(item_id, {})
                        base_node = next((n for n in catalog.get("nodes", []) if n.get("id") == item_id), None)
                        cur_status = ov.get("status") or (base_node.get("status") if base_node else "todo")
                        if cur_status != "mastered":
                            ov["status"] = "mastered"
                            promoted_node_id = item_id
            else:
                # Forgotten on recall -> 24h rapid rescue review
                next_hours = 24
                _schedule_srs(state, item_id, next_hours, kind=kind, streak=0)
            _bump_activity(state, 2)
            save_user_state(state)
            self._send_json({
                "ok": True,
                "nextIntervalHours": next_hours,
                "promotedNodeId": promoted_node_id,
                "srsReviews": state["srsReviews"],
                "hot100StatusMap": state.get("hot100", {}),
                "studyActivity": collect_real_activity_heatmap(state.get("studyActivity", {})),
            })
            return

        if route == "/api/import":
            res, code = ingest_uploaded_file(body, state)
            self._send_json(res, code)
            return

        if route == "/api/node/state":
            node_id = body.get("id", "")
            if not isinstance(node_id, str) or not node_id.strip():
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            node_id = node_id.strip()
            if "status" in body and body["status"] not in ("todo", "partial", "mastered"):
                self._send_json({"error": "invalid status"}, 400)
                return
            updated_custom = False
            for cn in state.get("customNodes", []):
                if cn["id"] == node_id:
                    for field in ("status", "userNote", "codeSnippet"):
                        if field in body and isinstance(body[field], str):
                            cn[field] = body[field]
                    updated_custom = True
                    break
            if not updated_custom:
                ov = state.setdefault("nodeOverrides", {}).setdefault(node_id, {})
                for field in ("status", "userNote", "codeSnippet"):
                    if field in body and isinstance(body[field], str):
                        ov[field] = body[field]
            if body.get("status") == "partial":
                _schedule_srs(state, node_id, 48, kind="node", streak=0)
            elif body.get("status") == "mastered":
                _schedule_srs(state, node_id, 168, kind="node", streak=1)
            elif body.get("status") == "todo":
                state.get("srsReviews", {}).pop(node_id, None)
            _bump_activity(state, 1)
            save_user_state(state)
            self._send_json({
                "ok": True,
                "id": node_id,
                "srsReviews": state.get("srsReviews", {}),
                "studyActivity": collect_real_activity_heatmap(state.get("studyActivity", {})),
            })
            return

        if route == "/api/node/create":
            title = str(body.get("title", "")).strip()
            chapter_id = str(body.get("chapterId", "chap-3"))
            if not title:
                self._send_json({"error": "title required"}, 400)
                return
            catalog = parse_master_catalog()
            chapters = catalog["chapters"] or [default_chapter_fallback()]
            chap = next((c for c in chapters if c["id"] == chapter_id), chapters[0])
            custom_idx = len(state.get("customNodes", [])) + 1
            intuition = str(body.get("intuition", "")).strip() or f"围绕「{title}」整理的个人深度实战笔记。"
            user_note = str(body.get("userNote", "")).strip()
            code_snip = str(body.get("codeSnippet", "")).strip()
            svg_choice = str(body.get("svgDiagram", "")).strip() or infer_diagram_for_chapter(chap)

            new_node = {
                "id": f"custom-{int(time.time() * 1000)}",
                "code": f"笔记.{custom_idx:02d}",
                "title": title,
                "status": body.get("status", "partial"),
                "priority": body.get("priority", "必会"),
                "partId": chap["partId"],
                "chapterId": chap["id"],
                "chapterTitle": chap["title"],
                "week": chap["week"],
                "section": "个人沉淀笔记",
                "color": chap["color"],
                "sourceNote": "手动录入的个人知识卡片",
                "userNote": user_note,
                "codeSnippet": code_snip,
                "labId": None,
                "isCustom": True,
                "rich": {
                    "stars": "★★★ 个人精编",
                    "readingMin": 4,
                    "sourceBadge": "个人沉淀笔记",
                    "intuition": intuition,
                    "realImages": [],
                    "svgDiagram": svg_choice,
                    "deepSections": [{"title": "核心拆解与实战总结", "body": user_note or intuition}],
                    "comparison": None,
                    "projectAnchor": f"归档于 {chap['week']} · {chap['title']}，随时可在 ⌘K 检索复盘。",
                    "codeLang": "python",
                    "codeExample": code_snip,
                    "codeOutput": "",
                    "blindDrill": None,
                    "interviewStandard": [],
                    "interviewQA": [{"q": f"请用 60 秒向面试官讲清「{title}」的核心原理与工程边界？", "a": user_note or intuition}],
                },
            }
            ensure_v3_defaults_for_custom(new_node)
            state.setdefault("customNodes", []).append(new_node)
            save_user_state(state)
            self._send_json({"ok": True, "node": new_node})
            return

        if route == "/api/node/delete":
            node_id = body.get("id", "")
            if not isinstance(node_id, str) or not node_id.strip():
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            node_id = node_id.strip()
            before = len(state.get("customNodes", []))
            state["customNodes"] = [c for c in state.get("customNodes", []) if c["id"] != node_id]
            state["weakNodeIds"] = [w for w in state.get("weakNodeIds", []) if w != node_id]
            state.get("nodeOverrides", {}).pop(node_id, None)
            state.get("srsReviews", {}).pop(node_id, None)
            save_user_state(state)
            self._send_json({"ok": True, "deleted": before - len(state["customNodes"])})
            return

        if route == "/api/hot100/toggle":
            prob_id = body.get("id", "")
            next_status = body.get("status", "none")
            if not isinstance(prob_id, str) or not prob_id.strip() or len(prob_id.strip()) > 120:
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            if next_status not in ("none", "reviewed", "blind_ac"):
                self._send_json({"error": "status must be 'none', 'reviewed', or 'blind_ac'"}, 400)
                return
            prob_id = prob_id.strip()
            state.setdefault("hot100", {})[prob_id] = next_status
            if next_status == "reviewed":
                _schedule_srs(state, prob_id, 48, kind="hot100", streak=0)
            elif next_status == "blind_ac":
                _schedule_srs(state, prob_id, 168, kind="hot100", streak=1)
            else:
                state.get("srsReviews", {}).pop(prob_id, None)
            _bump_activity(state, 1)
            save_user_state(state)
            self._send_json({
                "ok": True,
                "id": prob_id,
                "status": next_status,
                "srsReviews": state.get("srsReviews", {}),
                "studyActivity": collect_real_activity_heatmap(state.get("studyActivity", {})),
            })
            return

        if route == "/api/blindspot/toggle":
            bs_id = body.get("id", "")
            if not isinstance(bs_id, str) or not bs_id.strip() or len(bs_id.strip()) > 120:
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            bs_id = bs_id.strip()
            resolved = set(state.get("resolvedBlindspots", []))
            if bs_id in resolved:
                resolved.remove(bs_id)
            else:
                resolved.add(bs_id)
            state["resolvedBlindspots"] = sorted(resolved)
            save_user_state(state)
            self._send_json({"ok": True, "resolvedBlindspots": state["resolvedBlindspots"]})
            return

        if route == "/api/mock/save":
            results = body.get("results")
            if not isinstance(results, list) or not (1 <= len(results) <= 50):
                self._send_json({"error": "results must be a non-empty list (1..50)"}, 400)
                return
            raw_score = body.get("score", 0)
            raw_dur = body.get("durationSeconds", 0)
            if isinstance(raw_score, bool) or not isinstance(raw_score, (int, float)) or not math.isfinite(raw_score):
                self._send_json({"error": "invalid score"}, 400)
                return
            if isinstance(raw_dur, bool) or not isinstance(raw_dur, (int, float)) or not math.isfinite(raw_dur):
                self._send_json({"error": "invalid durationSeconds"}, 400)
                return

            catalog = parse_master_catalog()
            valid_ids = {n["id"] for n in catalog["nodes"]} | {c["id"] for c in state.get("customNodes", [])}
            rank_order = {"failed": 0, "stumbled": 1, "fluent": 2}
            deduped: dict[str, str] = {}
            fluent_cnt = 0
            stumbled_cnt = 0
            failed_cnt = 0
            for item in results:
                if not isinstance(item, dict):
                    self._send_json({"error": "each result item must be an object"}, 400)
                    return
                nid = item.get("nodeId")
                rating = item.get("rating")
                if not isinstance(nid, str) or not nid.strip() or len(nid.strip()) > 80 or nid.strip() not in valid_ids:
                    self._send_json({"error": f"invalid nodeId: {nid!r}"}, 400)
                    return
                if rating not in ("fluent", "stumbled", "failed"):
                    self._send_json({"error": f"invalid rating: {rating!r}"}, 400)
                    return
                clean_nid = nid.strip()
                if rating == "fluent":
                    fluent_cnt += 1
                elif rating == "stumbled":
                    stumbled_cnt += 1
                else:
                    failed_cnt += 1
                prev_r = deduped.get(clean_nid)
                if prev_r is None or rank_order[rating] < rank_order[prev_r]:
                    deduped[clean_nid] = rating

            weak = set(state.get("weakNodeIds", []))
            for nid, rating in deduped.items():
                if rating == "fluent":
                    weak.discard(nid)
                    _schedule_srs(state, nid, 168, kind="node", streak=1)
                elif rating == "stumbled":
                    weak.add(nid)
                    _schedule_srs(state, nid, 48, kind="node", streak=0)
                else:
                    weak.add(nid)
                    _schedule_srs(state, nid, 24, kind="node", streak=0)
            _bump_activity(state, 3)

            scope_raw = body.get("scope", "mastered")
            scope = scope_raw.strip()[:40] if isinstance(scope_raw, str) and scope_raw.strip() else "mastered"
            entry = {
                "id": f"mock-{int(time.time() * 1000)}",
                "at": now_local().strftime("%Y-%m-%d %H:%M"),
                "scope": scope,
                "score": max(0, min(100, int(round(raw_score)))),
                "durationSeconds": max(0, min(3600, int(round(raw_dur)))),
                "total": len(results),
                "fluent": fluent_cnt,
                "stumbled": stumbled_cnt,
                "failed": failed_cnt,
            }
            state["weakNodeIds"] = sorted(weak)
            state.setdefault("mockHistory", []).insert(0, entry)
            state["mockHistory"] = state["mockHistory"][:30]
            save_user_state(state)
            self._send_json({
                "ok": True,
                "entry": entry,
                "weakNodeIds": state["weakNodeIds"],
                "mockHistory": state["mockHistory"][:20],
                "srsReviews": state.get("srsReviews", {}),
                "studyActivity": collect_real_activity_heatmap(state.get("studyActivity", {})),
            })
            return

        if route == "/api/weak/remove":
            nid = body.get("id")
            if not isinstance(nid, str) or not nid.strip():
                self._send_json({"error": "missing or invalid id"}, 400)
                return
            nid = nid.strip()
            before = state.get("weakNodeIds", [])
            weak = [w for w in before if w != nid]
            removed = len(weak) < len(before)
            if removed:
                state["weakNodeIds"] = weak
                save_user_state(state)
            self._send_json({"ok": True, "removed": removed, "weakNodeIds": weak})
            return

        self._send_json({"error": "Not found"}, 404)


def main() -> None:
    bind_host = os.environ.get("BIND_HOST", "0.0.0.0").strip() or "0.0.0.0"
    port = int(os.environ.get("PORT", "8765"))
    server = ThreadingHTTPServer((bind_host, port), StudyHandbookHandler)
    server.daemon_threads = True
    print(f"IssueLens 研习手账 running at http://{bind_host}:{port} (Desktop + Downloads PDFs synced)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        ACP_BRIDGE.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
