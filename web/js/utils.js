/**
 * Shared frontend utilities for IssueLens 研习手账:
 * - HTML escaping & safe URL allowlist
 * - Chapter title formatting
 * - Client-side canvas image compression (keeps pasted screenshots < 550KB for Cloud Firestore persistence)
 * - Accessible modal keyboard focus trap
 */

export function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function isSafeUrl(url, allowHttp = true) {
  const u = String(url || "").trim();
  if (/^(\/api\/|\.\/assets\/|assets\/)/.test(u)) return true;
  if (allowHttp && /^https?:\/\//i.test(u)) return true;
  return false;
}

export function cleanChapterTitle(raw) {
  return String(raw || "").replace(/^(第\s*\d+\s*章)\s*/, "$1 ");
}

/**
 * Compress pasted image dataUrl via <canvas> into WebP/JPEG when oversized
 * so screenshots stay well below Firestore's 680 KB raw asset cap.
 */
export async function compressImageDataUrl(dataUrl, maxBytes = 550 * 1024, maxDim = 1800) {
  const src = String(dataUrl || "");
  if (!src.startsWith("data:image/")) return src;
  // Rough raw byte estimate from base64 payload
  const b64 = src.split(",", 2)[1] || "";
  const approxBytes = Math.floor((b64.length * 3) / 4);
  if (approxBytes <= maxBytes) return src;

  try {
    const img = await new Promise((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = () => reject(new Error("decode failed"));
      el.src = src;
    });
    let w = img.naturalWidth || img.width;
    let h = img.naturalHeight || img.height;
    if (!w || !h) return src;
    if (w > maxDim || h > maxDim) {
      const scale = Math.min(maxDim / w, maxDim / h);
      w = Math.max(1, Math.round(w * scale));
      h = Math.max(1, Math.round(h * scale));
    }
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) return src;
    ctx.drawImage(img, 0, 0, w, h);

    for (const mime of ["image/webp", "image/jpeg"]) {
      for (const q of [0.85, 0.72, 0.58]) {
        const out = canvas.toDataURL(mime, q);
        if (!out.startsWith(`data:${mime}`)) break;
        const outB64 = out.split(",", 2)[1] || "";
        if (Math.floor((outB64.length * 3) / 4) <= maxBytes) return out;
      }
    }
    return canvas.toDataURL("image/jpeg", 0.52);
  } catch {
    return src;
  }
}

const FOCUSABLE_SEL =
  'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), [tabindex]:not([tabindex="-1"])';

/**
 * Bind a Tab/Shift+Tab focus trap to a modal container so keyboard users
 * cannot tab behind an open overlay into occluded navigation items.
 */
export function bindModalFocusTrap(modalEl) {
  if (!modalEl || modalEl.dataset.focusTrapBound === "1") return;
  modalEl.dataset.focusTrapBound = "1";
  modalEl.addEventListener("keydown", (e) => {
    if (e.key !== "Tab" || modalEl.hidden) return;
    const focusables = Array.from(modalEl.querySelectorAll(FOCUSABLE_SEL)).filter(
      (el) => el.offsetParent !== null && !el.closest("[hidden]")
    );
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey) {
      if (document.activeElement === first || !modalEl.contains(document.activeElement)) {
        e.preventDefault();
        last.focus();
      }
    } else if (document.activeElement === last || !modalEl.contains(document.activeElement)) {
      e.preventDefault();
      first.focus();
    }
  });
}
