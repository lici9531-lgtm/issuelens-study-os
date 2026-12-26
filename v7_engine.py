"""
IssueLens 研习手账 V7 Engine:
- Offline Markdown Chat -> Structured Study Card Parser
- Optional BYO-LLM OpenAI-Compatible Client (Chat Structuring + Mock Interviewer 2.0)
- Personal Interview Handbook Markdown Exporter
- Lightweight HMAC Cookie + Bearer Token Multi-Device Auth (active when ISSUELENS_PASSWORD/TOKEN set)
- Standalone Cloud Bundle Helper (read-only snapshot of Desktop/Downloads for Docker)
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
STORAGE_DIR = ROOT_DIR / "storage"
SECRETS_FILE = STORAGE_DIR / "secrets.json"
SESSION_KEY_FILE = STORAGE_DIR / ".session_secret"

DEFAULT_AI_BASE = "https://api.deepseek.com/v1"
DEFAULT_AI_MODEL = "deepseek-chat"


def _get_session_secret() -> bytes:
    env_sec = os.environ.get("ISSUELENS_SESSION_SECRET", "").strip()
    if env_sec:
        return env_sec.encode("utf-8")
    if SESSION_KEY_FILE.exists():
        raw = SESSION_KEY_FILE.read_text(encoding="utf-8").strip()
        if len(raw) >= 32:
            return raw.encode("utf-8")
    gen = secrets.token_hex(32)
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    SESSION_KEY_FILE.write_text(gen, encoding="utf-8")
    try:
        os.chmod(SESSION_KEY_FILE, 0o600)
    except OSError:
        pass
    return gen.encode("utf-8")


# ==================== Multi-Device Auth (Opt-In via Env Vars) ====================
def get_auth_config() -> tuple[str, str]:
    pwd = os.environ.get("ISSUELENS_PASSWORD", "").strip()
    tok = os.environ.get("ISSUELENS_TOKEN", "").strip()
    return pwd, tok


def is_auth_enabled() -> bool:
    pwd, tok = get_auth_config()
    return bool(pwd or tok)


def make_session_token(ttl_seconds: int = 86400 * 14) -> str:
    exp = str(int(time.time()) + ttl_seconds)
    sig = hmac.new(_get_session_secret(), exp.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{exp}.{sig}"


def verify_session_token(token: str) -> bool:
    if not token or "." not in token:
        return False
    exp_str, sig = token.split(".", 1)
    if not exp_str.isdigit():
        return False
    if int(exp_str) < int(time.time()):
        return False
    expected = hmac.new(_get_session_secret(), exp_str.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expected)


def verify_login_password(candidate: str) -> bool:
    pwd, tok = get_auth_config()
    if not isinstance(candidate, str) or not candidate:
        return False
    if pwd and hmac.compare_digest(candidate, pwd):
        return True
    if not pwd and tok and hmac.compare_digest(candidate, tok):
        return True
    return False


def check_request_auth(headers: Any) -> bool:
    """Return True if auth is disabled, or request carries valid Bearer token / signed cookie."""
    pwd, tok = get_auth_config()
    if not pwd and not tok:
        return True

    auth_hdr = str(headers.get("Authorization", "") or "").strip()
    if auth_hdr.lower().startswith("bearer "):
        supplied = auth_hdr[7:].strip()
        if tok and hmac.compare_digest(supplied, tok):
            return True
        if pwd and hmac.compare_digest(supplied, pwd):
            return True

    cookie_hdr = str(headers.get("Cookie", "") or "")
    for part in cookie_hdr.split(";"):
        k, _, v = part.strip().partition("=")
        if k == "issuelens_auth" and verify_session_token(v.strip()):
            return True
    return False


# ==================== Local Optional BYO-LLM Settings (Gitignored) ====================
def load_ai_settings() -> dict[str, str]:
    base = os.environ.get("ISSUELENS_AI_BASE", "").strip()
    key = os.environ.get("ISSUELENS_AI_KEY", "").strip()
    model = os.environ.get("ISSUELENS_AI_MODEL", "").strip()
    if SECRETS_FILE.exists():
        try:
            saved = json.loads(SECRETS_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                base = str(saved.get("apiBase", "") or base).strip()
                key = str(saved.get("apiKey", "") or key).strip()
                model = str(saved.get("model", "") or model).strip()
        except Exception:
            pass
    return {
        "apiBase": base or DEFAULT_AI_BASE,
        "apiKey": key,
        "model": model or DEFAULT_AI_MODEL,
    }


def mask_api_key(key: str) -> str:
    k = str(key or "").strip()
    if not k:
        return ""
    if len(k) <= 8:
        return "****"
    return f"{k[:4]}****{k[-4:]}"


def is_safe_llm_base_url(url: str) -> bool:
    try:
        p = urllib.parse.urlparse(url.strip())
    except Exception:
        return False
    if p.scheme not in ("https", "http"):
        return False
    host = (p.hostname or "").lower()
    if not host:
        return False
    # Allow localhost / 127.0.0.1 over http (e.g., local Ollama / vLLM); require https elsewhere
    if host in ("localhost", "127.0.0.1"):
        return True
    if p.scheme != "https":
        return False
    # Block link-local / cloud metadata IPs
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_private or ip.is_loopback:
            return False
    except ValueError:
        pass
    return True


def save_ai_settings(api_base: str, api_key: str | None, model: str) -> tuple[dict[str, Any], int]:
    cur = load_ai_settings()
    next_base = (api_base or cur["apiBase"] or DEFAULT_AI_BASE).strip().rstrip("/")
    if not is_safe_llm_base_url(next_base):
        return {"error": "API Base URL 必须为 https://（或本机 http://localhost / 127.0.0.1）"}, 400
    next_model = (model or cur["model"] or DEFAULT_AI_MODEL).strip()[:100]
    next_key = cur["apiKey"] if api_key is None else str(api_key).strip()
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    SECRETS_FILE.write_text(
        json.dumps({"apiBase": next_base, "apiKey": next_key, "model": next_model}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    try:
        os.chmod(SECRETS_FILE, 0o600)
    except OSError:
        pass
    return {
        "ok": True,
        "configured": bool(next_key),
        "apiBase": next_base,
        "model": next_model,
        "maskedKey": mask_api_key(next_key),
    }, 200


def call_user_llm(system_prompt: str, user_prompt: str, max_tokens: int = 1200) -> tuple[str | None, str | None]:
    cfg = load_ai_settings()
    if not cfg["apiKey"]:
        return None, "未配置可选 AI API Key（可直接点击「复制给反重力订阅」零费用使用）"
    if not is_safe_llm_base_url(cfg["apiBase"]):
        return None, "API Base URL 不合法"

    endpoint = cfg["apiBase"].rstrip("/")
    if not endpoint.endswith("/chat/completions"):
        endpoint = f"{endpoint}/chat/completions"

    payload = {
        "model": cfg["model"],
        "temperature": 0.25,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg['apiKey']}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=28) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        return str(content or "").strip(), None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")[:220]
        return None, f"模型接口 HTTP {exc.code}: {body}"
    except Exception as exc:
        return None, f"调用模型失败: {exc}"


# ==================== Offline Markdown Chat -> Structured Study Card Parser ====================
def parse_chat_markdown(raw_text: str, fallback_title: str = "") -> dict[str, Any]:
    """Deterministically parse a pasted Antigravity / Gemini chat reply into structured textbook fields."""
    text = str(raw_text or "").replace("\r\n", "\n").strip()
    if not text:
        return {"title": fallback_title or "未命名速记卡片", "intuition": "", "deepSections": [], "codeExample": "", "codeLang": "python", "extraQA": [], "extraImages": []}

    # Extract pasted local images ![alt](./assets/imported/...)
    extra_images: list[dict[str, str]] = []
    def _strip_img(m: re.Match[str]) -> str:
        alt = m.group(1).strip() or "聊天粘贴配图"
        url = m.group(2).strip()
        if url.startswith(("./assets/", "assets/", "/api/asset?path=")) and ".." not in url:
            extra_images.append({"type": "web", "path": url, "caption": alt})
            return ""
        return m.group(0)
    text_no_img = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _strip_img, text)

    # Extract first fenced code block as primary codeExample
    code_example = ""
    code_lang = "python"
    code_match = re.search(r"```([a-zA-Z0-9_-]*)\n([\s\S]*?)```", text_no_img)
    if code_match:
        code_lang = (code_match.group(1) or "python").strip().lower()
        code_example = code_match.group(2).strip()

    # Extract title from first heading or first non-empty line
    title = fallback_title.strip()
    lines = text_no_img.splitlines()
    if not title:
        for ln in lines:
            s = ln.strip()
            if not s or s.startswith("```"):
                continue
            m_h = re.match(r"^#{1,3}\s+(.+)$", s)
            if m_h:
                title = re.sub(r"[*_`]", "", m_h.group(1)).strip()[:80]
                break
            title = re.sub(r"[*_`]", "", s).strip()[:64]
            break
    title = title or "反重力对话速记"

    # Split by ## / ### headings into deepSections
    cleaned = re.sub(r"```[a-zA-Z0-9_-]*\n[\s\S]*?```", "", text_no_img).strip()
    parts = re.split(r"(?m)^#{2,3}\s+", cleaned)
    intuition = ""
    deep_sections: list[dict[str, Any]] = []
    extra_qa: list[dict[str, str]] = []

    if parts:
        lead = re.sub(r"(?m)^#\s+.*$", "", parts[0]).strip()
        lead_paras = [p.strip() for p in re.split(r"\n{2,}", lead) if p.strip()]
        if lead_paras:
            intuition = lead_paras[0][:360]
            if len(lead_paras) > 1:
                deep_sections.append({"title": "核心精要", "body": "\n\n".join(lead_paras[1:])[:1800]})

        for sec in parts[1:]:
            sec_lines = sec.splitlines()
            if not sec_lines:
                continue
            sec_title = re.sub(r"[*_`]", "", sec_lines[0]).strip()[:80]
            sec_body = "\n".join(sec_lines[1:]).strip()
            if not sec_body:
                continue
            # Detect Q&A style headings
            if any(k in sec_title for k in ("面试", "追问", "Q:", "？", "?")) and len(sec_body) < 800:
                extra_qa.append({"q": sec_title, "a": sec_body})
            else:
                bullets = [
                    re.sub(r"^[-*•]\s+", "", b.strip())
                    for b in sec_body.splitlines()
                    if re.match(r"^\s*[-*•]\s+", b)
                ]
                non_bullets = "\n".join(
                    b for b in sec_body.splitlines() if not re.match(r"^\s*[-*•]\s+", b)
                ).strip()
                item: dict[str, Any] = {"title": sec_title, "body": non_bullets or sec_body[:1600]}
                if bullets:
                    item["bullets"] = bullets[:8]
                deep_sections.append(item)

    if not deep_sections and cleaned:
        deep_sections.append({"title": "核心拆解与实战总结", "body": cleaned[:2400]})
    if not intuition and deep_sections:
        intuition = deep_sections[0]["body"].splitlines()[0][:240]

    return {
        "title": title,
        "intuition": intuition,
        "deepSections": deep_sections[:8],
        "codeExample": code_example,
        "codeLang": code_lang,
        "extraQA": extra_qa[:6],
        "extraImages": extra_images,
    }


def ai_structure_chat_note(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Use configured optional LLM to convert raw chat transcript into full textbook JSON."""
    sys_prompt = (
        "你是顶级后端与 AI Agent 技术教材主编。请把用户粘贴的学习对话整理为严格 JSON（不要输出 markdown 代码块包裹），字段如下：\n"
        '{"title":"简洁标题","interviewFreq":"S|A|B","storyIntro":"1段真实痛点/面试提问场景","intuition":"1句话5秒直觉",'
        '"deepSections":[{"title":"小节","body":"核心拆解","bullets":["要点1","要点2"]}],'
        '"codeDiff":{"title":"对比标题","lang":"python","badTitle":"翻车写法","badCode":"...","badWhy":"...","goodTitle":"生产写法","goodCode":"...","goodWhy":"..."},'
        '"blindDrill":{"title":"找出下面代码的隐患","prompt":"背景","buggyCode":"...","lang":"python","gentleHint":"不剧透提示","solution":"根因与修法","keyPoints":["采分点1","采分点2"]},'
        '"interviewTree":[{"tier":"一面基础","q":"问题","keyPoints":["采分点1","采分点2"],"a":"标准回答"}]}'
    )
    out, err = call_user_llm(sys_prompt, raw_text[:6000], max_tokens=1800)
    if err or not out:
        return None, err or "模型未返回内容"
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", out.strip())
    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            return None, "模型返回 JSON 格式异常"
        return parsed, None
    except Exception as exc:
        return None, f"解析模型 JSON 失败: {exc}"


def ai_grade_mock_answer(question: str, reference_answer: str, key_points: list[str], user_draft: str) -> tuple[dict[str, Any] | None, str | None]:
    """Optional real AI interviewer grading + sharp follow-up question."""
    sys_prompt = (
        "你是字节跳动/腾讯资深后端与 AI Agent 实习面试官。请严格基于参考采分点批改候选人的口述草稿，指出逻辑漏洞或遗漏，并给出 1 道直击薄弱点的二面反问。"
        '只返回严格 JSON（不要 markdown 代码块）：{"score":0到100整数,"verdict":"fluent|stumbled|failed","strengths":"答对亮点","gaps":"致命遗漏与扣分点","followupQuestion":"现场二面追问","followupHint":"满分回答方向"}'
    )
    user_msg = (
        f"【面试原题】{question}\n"
        f"【核心采分点】{', '.join(key_points)}\n"
        f"【参考解析】{reference_answer[:1200]}\n"
        f"【候选人口述草稿】{user_draft[:1800]}"
    )
    out, err = call_user_llm(sys_prompt, user_msg, max_tokens=800)
    if err or not out:
        return None, err or "模型未返回内容"
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", out.strip())
    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            return None, "面试官返回格式异常"
        return parsed, None
    except Exception as exc:
        return None, f"解析批改结果失败: {exc}"


# ==================== Personal Interview Cheat-Sheet Exporter ====================
def build_markdown_export(bootstrap: dict[str, Any]) -> str:
    nodes = bootstrap.get("nodes", [])
    weak_set = set(bootstrap.get("weakNodeIds", []))
    mastered = [n for n in nodes if n.get("status") == "mastered"]
    weak_nodes = [n for n in nodes if n.get("id") in weak_set]
    s_todo = [n for n in nodes if n.get("interviewFreq") == "S" and n.get("status") != "mastered"]
    noted = [n for n in nodes if (n.get("userNote") or "").strip() or n.get("isCustom")]

    lines = [
        f"# IssueLens 个人面试复盘手册（导出时间：{time.strftime('%Y-%m-%d %H:%M')}）",
        "",
        f"- 总知识节点：**{len(nodes)}**（含 16 篇 2025–2026 企业真实面经补漏）",
        f"- 真过关 `[x]`：**{len(mastered)}** · 待复测薄弱雷达：**{len(weak_nodes)}** · 尚未过关 S 级必考：**{len(s_todo)}**",
        "",
    ]

    if weak_nodes:
        lines.append("## 一、考前必看 · 薄弱复测雷达（优先清零）")
        lines.append("")
        for n in weak_nodes:
            lines.append(f"### [{n.get('week','')}] {n.get('code','')} {n.get('title','')}（{n.get('interviewFreq','A')} 级）")
            lines.append(f"- **5 秒直觉**：{n.get('rich', {}).get('intuition', '')}")
            if (n.get("userNote") or "").strip():
                lines.append(f"- **我的费曼复述**：{n['userNote'].strip()}")
            lines.append("")

    if noted:
        lines.append("## 二、我的费曼复述 & 反重力同步沉淀笔记")
        lines.append("")
        for n in noted:
            lines.append(f"### [{n.get('week','')}] {n.get('code','')} {n.get('title','')}")
            if n.get("rich", {}).get("intuition"):
                lines.append(f"> {n['rich']['intuition']}")
            if (n.get("userNote") or "").strip():
                lines.append("")
                lines.append(n["userNote"].strip())
            if (n.get("codeSnippet") or "").strip():
                lines.append("")
                lines.append("```" + str(n.get("rich", {}).get("codeLang") or "python"))
                lines.append(n["codeSnippet"].strip())
                lines.append("```")
            lines.append("")

    if s_todo:
        lines.append("## 三、剩余 S 级真实大厂高频必考清单（冲刺优先）")
        lines.append("")
        for n in s_todo[:30]:
            tag = "【真题补漏】" if n.get("isMarketGap") else ""
            lines.append(f"- [ ] **{n.get('week','')} {n.get('code','')}** {tag}{n.get('title','')}")
        lines.append("")

    return "\n".join(lines)


# ==================== Standalone Cloud Bundle Snapshot (Read-Only Source Copy) ====================
def create_standalone_bundle(study_dir: Path, downloads_dir: Path, pdf_entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Copy read-only snapshots of Desktop study docs & Downloads PDFs into storage/bundle/ for Docker deployment."""
    bundle_root = STORAGE_DIR / "bundle"
    study_dst = bundle_root / "study"
    dl_dst = bundle_root / "downloads"
    study_dst.mkdir(parents=True, exist_ok=True)
    dl_dst.mkdir(parents=True, exist_ok=True)

    copied_md = 0
    copied_assets = 0
    if study_dir.exists():
        for src in study_dir.rglob("*"):
            if src.is_dir():
                continue
            rel = src.relative_to(study_dir)
            if any(part.startswith(".") for part in rel.parts):
                continue
            if src.suffix.lower() in (".md", ".png", ".jpg", ".jpeg", ".webp", ".svg"):
                dst = study_dst / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                if src.suffix.lower() == ".md":
                    copied_md += 1
                else:
                    copied_assets += 1

    copied_pdfs = 0
    for entry in pdf_entries:
        fp = downloads_dir / entry["filename"]
        if fp.exists():
            shutil.copy2(fp, dl_dst / fp.name)
            copied_pdfs += 1

    return {
        "bundleRoot": str(bundle_root),
        "copiedMarkdown": copied_md,
        "copiedAssets": copied_assets,
        "copiedPdfs": copied_pdfs,
    }
