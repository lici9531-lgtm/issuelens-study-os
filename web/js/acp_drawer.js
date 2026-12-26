/**
 * IssueLens 研习手账 V8.2 — Official Local `agy acp` Slide-Over Study Coach & Interviewer Drawer
 * - Communicates exclusively with localhost `/api/acp/*` backed by the official unmodified `agy acp --stdio --sandbox` binary.
 * - Zero token extraction, read-only chat-safe mode, incremental SSE streaming, session/cancel on abort, model picker, voice input & 1-click harvest into ⌘J.
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderSafeMarkdown(raw) {
  let text = String(raw || "").replace(/\r\n/g, "\n").replaceAll("\u0000", "");
  // Auto-close an unclosed trailing code fence during live streaming to prevent flicker
  const fenceCount = (text.match(/```/g) || []).length;
  if (fenceCount % 2 === 1) text += "\n```";

  const codeBlocks = [];
  const withPlaceholders = text.replace(/```([a-zA-Z0-9_-]*)\n?([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length;
    codeBlocks.push(`<pre class="acp-code"><code>${escapeHtml(code.trimEnd())}</code></pre>`);
    return `\u0000BLK${idx}\u0000`;
  });

  const inlineSpans = [];
  let out = escapeHtml(withPlaceholders).replace(/`([^`\n]+)`/g, (_, code) => {
    const idx = inlineSpans.length;
    inlineSpans.push(`<code>${code}</code>`);
    return `\u0000INL${idx}\u0000`;
  });

  out = out
    .replace(/^####\s+(.+)$/gm, '<h5 class="acp-h">$1</h5>')
    .replace(/^###\s+(.+)$/gm, '<h4 class="acp-h">$1</h4>')
    .replace(/^##\s+(.+)$/gm, '<h3 class="acp-h">$1</h3>')
    .replace(/^&gt;\s?(.+)$/gm, '<blockquote class="acp-quote">$1</blockquote>')
    .replace(/\*\*([\s\S]+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[^\w*])\*([^*\n]+)\*(?=[^\w*]|$)/g, "$1<em>$2</em>")
    .replace(/^\s*[-*]\s+(.+)$/gm, '<div class="acp-li">• $1</div>')
    .replace(/\n{2,}/g, "<br/><br/>")
    .replace(/\n/g, "<br/>");

  out = out.replace(/\u0000INL(\d+)\u0000/g, (_, idx) => inlineSpans[Number(idx)] || "");
  out = out.replace(/\u0000BLK(\d+)\u0000/g, (_, idx) => codeBlocks[Number(idx)] || "");
  return out;
}

export function initAcpDrawer({ toast, openQuickCapture }) {
  const drawer = document.getElementById("acp-drawer");
  const topBtn = document.getElementById("btn-open-acp");
  const settingsStatusEl = document.getElementById("set-acp-status");

  let acpAvailable = false;
  let acpStatus = { available: false, reason: "" };
  let sessionId = null;
  let pendingSessionPromise = null;
  let models = [];
  let currentModel = localStorage.getItem("issuelens-acp-model") || "";
  let streaming = false;
  let streamEpoch = 0;
  let activeAbort = null;
  let activeNodeId = "";
  let activeTitle = "";
  let transcript = []; // [{ role: 'user'|'assistant', text: string, status?: string, isError?: boolean }]
  let lastFocus = null;
  let voiceRec = null;
  let voiceOn = false;

  const SpeechAPI = typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : null;

  const stopVoice = () => {
    if (voiceRec) {
      try {
        voiceRec.onresult = null;
        voiceRec.onerror = null;
        voiceRec.onend = null;
        voiceRec.abort();
      } catch { /* ignore */ }
      voiceRec = null;
    }
    voiceOn = false;
    const vb = drawer?.querySelector("#btn-acp-voice");
    if (vb) {
      vb.classList.remove("ok");
      vb.textContent = "🎙️";
    }
  };

  if (!drawer) {
    return {
      refreshStatus: async () => false,
      isAvailable: () => false,
      open: () => {},
      close: () => {},
      isOpen: () => false,
    };
  }

  const msgList = drawer.querySelector("#acp-messages");
  const inputEl = drawer.querySelector("#acp-input");
  const sendBtn = drawer.querySelector("#btn-acp-send");
  const stopBtn = drawer.querySelector("#btn-acp-stop");
  const modelSel = drawer.querySelector("#acp-model-select");
  const anchorEl = drawer.querySelector("#acp-anchor-bar");
  const tierEl = drawer.querySelector("#acp-tier-badge");
  const harvestBtn = drawer.querySelector("#btn-acp-harvest");
  const voiceBtn = drawer.querySelector("#btn-acp-voice");

  if (voiceBtn && !SpeechAPI) voiceBtn.hidden = true;

  const isNearBottom = () => {
    if (!msgList) return true;
    return msgList.scrollHeight - msgList.scrollTop - msgList.clientHeight < 84;
  };

  const scrollIfPinned = (wasNearBottom) => {
    if (msgList && wasNearBottom) msgList.scrollTop = msgList.scrollHeight;
  };

  const renderAnchor = () => {
    if (!anchorEl) return;
    if (activeTitle) {
      anchorEl.hidden = false;
      anchorEl.innerHTML = `<span class="mono" style="color:var(--cobalt);font-weight:700;">当前锚定</span><span>${escapeHtml(activeTitle)}</span>`;
    } else {
      anchorEl.hidden = true;
    }
  };

  const renderMessageBodyHtml = (m) => {
    if (m.role === "user") return escapeHtml(m.text).replace(/\n/g, "<br/>");
    if (m.text) return renderSafeMarkdown(m.text);
    return `<span class="acp-thinking mono">${escapeHtml(m.status || "反重力思考中...")}</span>`;
  };

  const renderMessages = (forceScroll = false) => {
    if (!msgList) return;
    const pinned = forceScroll || isNearBottom();
    if (!transcript.length) {
      msgList.innerHTML = `
        <div class="acp-welcome">
          <div class="mono" style="font-size:10.5px;color:var(--sage);font-weight:700;margin-bottom:6px;">OFFICIAL AGY ACP · LOCAL SANDBOX</div>
          <strong>已直连本机官方反重力（零 Token 提取 · 仅聊天只读安全模式）</strong>
          <p>每个专题默认开启全新干净会话，拒绝上下文污染。你可以直接让我做 3 轮大厂高压拷打、追问没看懂的底层细节，聊完点底部「⚡ 沉淀本轮收获到笔记」一键写回当前笔记！</p>
        </div>`;
      return;
    }
    msgList.innerHTML = transcript
      .map(
        (m, i) => `
      <div class="acp-msg ${m.role}" data-msg-idx="${i}">
        <div class="acp-msg-role mono">${m.role === "user" ? "YOU" : "ANTIGRAVITY · ACP"}</div>
        <div class="acp-msg-body">${renderMessageBodyHtml(m)}</div>
      </div>`
      )
      .join("");
    scrollIfPinned(pinned);
  };

  const updateActiveAssistantDom = (idx, m) => {
    if (!msgList) return;
    const pinned = isNearBottom();
    const bodyEl = msgList.querySelector(`[data-msg-idx="${idx}"] .acp-msg-body`);
    if (bodyEl) {
      bodyEl.innerHTML = renderMessageBodyHtml(m);
      scrollIfPinned(pinned);
    } else {
      renderMessages(pinned);
    }
  };

  const syncBusyUi = () => {
    if (sendBtn) sendBtn.hidden = streaming;
    if (stopBtn) stopBtn.hidden = !streaming;
    if (inputEl) inputEl.disabled = streaming;
    if (modelSel) modelSel.disabled = streaming;
    if (harvestBtn) {
      const hasHarvestable = transcript.some((m) => m.role === "assistant" && !m.isError && m.text.trim());
      harvestBtn.disabled = streaming || !hasHarvestable;
    }
  };

  const populateModels = (list, curId, tierName = "") => {
    if (Array.isArray(list) && list.length > 0) models = list;
    if (curId) currentModel = curId;
    if (tierEl && tierName) tierEl.textContent = tierName;
    if (!modelSel || !models.length) return;
    modelSel.innerHTML = models
      .map((m) => `<option value="${escapeHtml(m.id)}">${escapeHtml(m.name)}</option>`)
      .join("");
    if (currentModel && models.some((m) => m.id === currentModel)) {
      modelSel.value = currentModel;
    }
  };

  const cancelRemoteSession = (sid) => {
    if (!sid) return;
    fetch("/api/acp/session/cancel", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sessionId: sid }),
    }).catch(() => {});
  };

  const closeRemoteSession = (sid) => {
    if (!sid) return;
    fetch("/api/acp/session/close", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sessionId: sid }),
    }).catch(() => {});
  };

  const abortActiveStream = () => {
    streamEpoch += 1;
    if (activeAbort) {
      const ab = activeAbort;
      activeAbort = null;
      try { ab.abort(); } catch { /* ignore */ }
    }
    if (streaming && sessionId) cancelRemoteSession(sessionId);
    streaming = false;
    syncBusyUi();
  };

  const ensureSession = async (forceNew = false) => {
    if (sessionId && !forceNew) return sessionId;
    if (pendingSessionPromise && !forceNew) return pendingSessionPromise;
    if (sessionId && forceNew) {
      const oldId = sessionId;
      sessionId = null;
      closeRemoteSession(oldId);
    }
    const preferred = localStorage.getItem("issuelens-acp-model") || currentModel || "";
    const reqPromise = (async () => {
      const res = await fetch("/api/acp/session/new", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ modelId: preferred }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.sessionId) {
        throw new Error(data.error || `创建 ACP 会话失败 (HTTP ${res.status})`);
      }
      sessionId = data.sessionId;
      populateModels(data.models, data.currentModel, data.tier);
      return sessionId;
    })();
    pendingSessionPromise = reqPromise;
    try {
      return await reqPromise;
    } finally {
      if (pendingSessionPromise === reqPromise) pendingSessionPromise = null;
    }
  };

  const sendPrompt = async (rawText, displayText = null) => {
    const prompt = String(rawText || "").trim();
    if (!prompt || streaming) return;
    stopVoice();
    const myEpoch = ++streamEpoch;
    streaming = true;
    syncBusyUi();

    transcript.push({ role: "user", text: displayText || prompt });
    const assistantMsg = { role: "assistant", text: "", status: "正在连接本机官方 agy acp...", isError: false };
    const assistantIdx = transcript.length;
    transcript.push(assistantMsg);
    renderMessages(true);

    const controller = new AbortController();
    activeAbort = controller;

    const runStreamOnce = async (retryOnExpired) => {
      const sid = await ensureSession(false);
      if (myEpoch !== streamEpoch) return;
      assistantMsg.status = "反重力思考中...";
      updateActiveAssistantDom(assistantIdx, assistantMsg);

      const res = await fetch("/api/acp/prompt/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sessionId: sid, prompt }),
        signal: controller.signal,
      });

      if (!res.ok || !res.body) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || `ACP 请求失败 (HTTP ${res.status})`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buf = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done || myEpoch !== streamEpoch) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split("\n");
        buf = lines.pop() || "";
        for (const ln of lines) {
          const trimmed = ln.trim();
          if (!trimmed.startsWith("data:")) continue;
          const payloadStr = trimmed.slice(5).trim();
          if (!payloadStr) continue;
          let ev = null;
          try { ev = JSON.parse(payloadStr); } catch { continue; }
          if (myEpoch !== streamEpoch) return;
          if (ev.type === "session_expired") {
            sessionId = null;
            if (retryOnExpired) {
              try { reader.cancel(); } catch { /* ignore */ }
              await runStreamOnce(false);
              return;
            }
            throw new Error(ev.message || "会话已过期，请点「新对话」重试");
          } else if (ev.type === "chunk" && ev.text) {
            assistantMsg.text += ev.text;
            updateActiveAssistantDom(assistantIdx, assistantMsg);
          } else if (ev.type === "status" && ev.text && !assistantMsg.text) {
            assistantMsg.status = ev.text;
            updateActiveAssistantDom(assistantIdx, assistantMsg);
          } else if (ev.type === "error") {
            throw new Error(ev.message || "ACP 输出中断");
          }
        }
      }
    };

    try {
      await runStreamOnce(true);
      if (myEpoch !== streamEpoch) return;
      if (!assistantMsg.text.trim()) {
        assistantMsg.isError = true;
        assistantMsg.text = "（本轮未返回文本内容，请重试）";
      }
    } catch (err) {
      if (myEpoch !== streamEpoch) return;
      if (err.name === "AbortError") {
        if (assistantMsg.text.trim()) {
          assistantMsg.text = `${assistantMsg.text}\n\n*（已手动停止生成）*`;
        } else {
          assistantMsg.isError = true;
          assistantMsg.text = "*（已手动停止生成）*";
        }
      } else {
        assistantMsg.isError = true;
        assistantMsg.text = `**连接提示**：${err.message || "调用失败"}`;
      }
    } finally {
      if (myEpoch === streamEpoch) {
        activeAbort = null;
        streaming = false;
        updateActiveAssistantDom(assistantIdx, assistantMsg);
        syncBusyUi();
        setTimeout(() => inputEl?.focus(), 30);
      }
    }
  };

  const refreshStatus = async () => {
    try {
      const res = await fetch("/api/acp/status", { cache: "no-store" });
      if (!res.ok) throw new Error("unavailable");
      acpStatus = await res.json();
      acpAvailable = Boolean(acpStatus.available);
    } catch {
      acpAvailable = false;
      acpStatus = { available: false, reason: "当前环境未启用本机 agy acp" };
    }
    if (topBtn) topBtn.hidden = !acpAvailable;
    if (acpStatus.models?.length) populateModels(acpStatus.models, acpStatus.currentModel, acpStatus.tier);
    if (settingsStatusEl) {
      settingsStatusEl.innerHTML = acpAvailable
        ? `<strong style="color:var(--sage);">✓ 已就绪（官方本机 agy acp 协议）</strong> · 零 Token 提取，自动复用本机官方登录态（仅 localhost 可用，0 额外费用）`
        : `<strong style="color:var(--amber);">当前未启用本机 agy acp</strong> · ${escapeHtml(acpStatus.reason || "仅电脑本机 localhost 直连可用")}`;
    }
    return acpAvailable;
  };

  const open = async (opts = {}) => {
    if (!acpAvailable) {
      toast(acpStatus.reason || "本机 agy acp 不可用，请使用一键复制 Prompt 粘贴到反重力");
      return;
    }
    lastFocus = document.activeElement;
    drawer.hidden = false;

    const wantFresh = Boolean(opts.fresh) || (opts.nodeId && opts.nodeId !== activeNodeId);
    if (wantFresh) {
      stopVoice();
      abortActiveStream();
      if (sessionId) {
        const oldId = sessionId;
        sessionId = null;
        closeRemoteSession(oldId);
      }
      activeNodeId = opts.nodeId || "";
      activeTitle = opts.title || "";
      transcript = [];
    } else if (opts.title) {
      activeTitle = opts.title;
      activeNodeId = opts.nodeId || activeNodeId;
    }
    renderAnchor();
    renderMessages(true);
    syncBusyUi();

    if (opts.autoSend && opts.initialPrompt) {
      await sendPrompt(opts.initialPrompt, opts.displayPrompt || opts.initialPrompt);
    } else {
      setTimeout(() => inputEl?.focus(), 40);
      if (!sessionId) {
        ensureSession(false).catch(() => {});
      }
    }
  };

  const close = () => {
    stopVoice();
    abortActiveStream();
    if (!drawer.hidden) {
      drawer.hidden = true;
      lastFocus?.focus?.();
    }
  };

  const isOpen = () => !drawer.hidden;

  drawer.querySelector("#btn-close-acp")?.addEventListener("click", close);
  drawer.querySelector("#btn-acp-new")?.addEventListener("click", async () => {
    stopVoice();
    abortActiveStream();
    transcript = [];
    renderMessages(true);
    syncBusyUi();
    try {
      await ensureSession(true);
      toast("✓ 已开启全新的干净反重力会话");
    } catch (err) {
      toast(err.message || "新建会话失败");
    }
  });

  modelSel?.addEventListener("change", async () => {
    const nextModel = modelSel.value;
    if (!nextModel || streaming) return;
    const prevModel = currentModel;
    if (sessionId) {
      try {
        const res = await fetch("/api/acp/session/model", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ sessionId, modelId: nextModel }),
        });
        const out = await res.json().catch(() => ({}));
        if (!res.ok) {
          if (res.status === 410) {
            sessionId = null;
          } else {
            throw new Error(out.error || `HTTP ${res.status}`);
          }
        }
        currentModel = nextModel;
        localStorage.setItem("issuelens-acp-model", nextModel);
        toast(`✓ 已切换模型：${modelSel.options[modelSel.selectedIndex]?.text || nextModel}`);
      } catch (err) {
        modelSel.value = prevModel;
        toast(`切换模型失败：${err.message || "请重试"}`);
      }
    } else {
      currentModel = nextModel;
      localStorage.setItem("issuelens-acp-model", nextModel);
      toast(`✓ 下轮会话将使用：${modelSel.options[modelSel.selectedIndex]?.text || nextModel}`);
    }
  });

  stopBtn?.addEventListener("click", () => {
    if (!streaming) return;
    const lastIdx = transcript.length - 1;
    const lastMsg = transcript[lastIdx];
    abortActiveStream();
    if (lastMsg && lastMsg.role === "assistant") {
      if (lastMsg.text.trim()) {
        lastMsg.text = `${lastMsg.text}\n\n*（已手动停止生成）*`;
      } else {
        lastMsg.isError = true;
        lastMsg.text = "*（已手动停止生成）*";
      }
      updateActiveAssistantDom(lastIdx, lastMsg);
    }
    syncBusyUi();
  });

  drawer.querySelector("#acp-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = (inputEl?.value || "").trim();
    if (!val || streaming) return;
    if (inputEl) inputEl.value = "";
    sendPrompt(val);
  });

  inputEl?.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      const val = inputEl.value.trim();
      if (val && !streaming) {
        inputEl.value = "";
        sendPrompt(val);
      }
    }
  });

  voiceBtn?.addEventListener("click", () => {
    if (!SpeechAPI || streaming) return;
    if (voiceOn) {
      stopVoice();
      return;
    }
    try {
      const rec = new SpeechAPI();
      rec.lang = "zh-CN";
      rec.continuous = true;
      rec.interimResults = false;
      rec.onresult = (ev) => {
        let delta = "";
        for (let i = ev.resultIndex || 0; i < ev.results.length; i += 1) {
          if (ev.results[i].isFinal) delta += ev.results[i][0]?.transcript || "";
        }
        if (delta && inputEl) {
          inputEl.value = inputEl.value.trim() ? `${inputEl.value.trim()} ${delta}` : delta;
        }
      };
      rec.onerror = (ev) => {
        const errCode = ev?.error || "";
        stopVoice();
        if (errCode !== "aborted" && errCode !== "no-speech") {
          toast("语音识别不可用，请直接打字");
        }
      };
      rec.onend = () => stopVoice();
      voiceRec = rec;
      voiceOn = true;
      voiceBtn.classList.add("ok");
      voiceBtn.textContent = "⏹";
      rec.start();
    } catch {
      stopVoice();
    }
  });

  harvestBtn?.addEventListener("click", () => {
    const assistantReplies = transcript
      .filter((m) => m.role === "assistant" && !m.isError && m.text.trim())
      .map((m, idx) => `## 反重力拷打复盘 #${idx + 1}\n${m.text.trim()}`)
      .join("\n\n");
    if (!assistantReplies) return;
    openQuickCapture?.({
      tab: "capture",
      mode: activeNodeId ? "append" : "new",
      targetNodeId: activeNodeId || "",
      prefillTitle: activeTitle ? `${activeTitle} · 拷打复盘补充` : "",
      prefillText: assistantReplies,
    });
  });

  topBtn?.addEventListener("click", () => open({}));

  return {
    refreshStatus,
    isAvailable: () => acpAvailable,
    open,
    close,
    isOpen,
  };
}
