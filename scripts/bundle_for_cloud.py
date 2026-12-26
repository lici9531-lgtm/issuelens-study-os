#!/usr/bin/env python3
"""
将桌面「学习规划」与 Downloads 教材级 PDF（含自动发现的学习 PDF）以只读方式打包快照到 storage/bundle/，
用于 Docker / 2C2G 云服务器完全独立部署（绝不修改桌面与 Downloads 任何原文件）。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from server import DOWNLOADS_DIR, DOWNLOADS_TEXTBOOK_PDFS, STUDY_DIR, discover_extra_downloads_pdfs  # noqa: E402
from v7_engine import create_standalone_bundle  # noqa: E402


def main() -> int:
    extra_entries = discover_extra_downloads_pdfs()
    extra_paths = [DOWNLOADS_DIR / e["filename"] for e in extra_entries if e.get("filename")]
    res = create_standalone_bundle(STUDY_DIR, DOWNLOADS_DIR, DOWNLOADS_TEXTBOOK_PDFS, extra_pdf_paths=extra_paths)
    print(json.dumps({"ok": True, **res}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
