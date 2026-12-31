/**
 * IssueLens 研习手账 — Zero-Dependency Offline Inline LaTeX Math & Rich Text Renderer
 * - 100% offline & CSP-safe (no external CDN, no eval, all leaf text HTML-escaped)
 * - Supports fractions (\frac), nested groups, \sqrt, \sum, \log/\ln/\cos/\min/\max,
 *   \text, \mathbf, \mathbb, \hat, subscripts/superscripts, Greek letters, and operators.
 * - Protects inline code spans (`...`) and ignores currency amounts ($0.002).
 */

import { escapeHtml } from "./utils.js";

const SYMBOLS = {
  approx: "≈",
  cdot: "·",
  times: "×",
  in: "∈",
  notin: "∉",
  le: "≤",
  leq: "≤",
  ge: "≥",
  geq: "≥",
  neq: "≠",
  ne: "≠",
  pm: "±",
  to: "→",
  rightarrow: "→",
  leftarrow: "←",
  infty: "∞",
  theta: "θ",
  alpha: "α",
  beta: "β",
  gamma: "γ",
  delta: "δ",
  lambda: "λ",
  sigma: "σ",
  mu: "μ",
  pi: "π",
  epsilon: "ε",
  varepsilon: "ε",
  omega: "ω",
  Delta: "Δ",
  Sigma: "Σ",
  Omega: "Ω",
  sum: "∑",
  prod: "∏",
  "{": "{",
  "}": "}",
  "|": "‖",
  _: "_",
  ";": "\u2009",
  ",": "\u2009",
  "!": "",
  " ": "\u00A0",
  quad: "\u2003",
  qquad: "\u2003\u2003",
};

const OPERATORS = new Set(["log", "ln", "cos", "sin", "tan", "min", "max", "exp", "arg", "lim", "det"]);

const BLACKBOARD = {
  I: "𝕀",
  R: "ℝ",
  N: "ℕ",
  Z: "ℤ",
  Q: "ℚ",
  E: "𝔼",
  P: "ℙ",
};

function readGroup(src, idx) {
  let i = idx;
  while (i < src.length && src[i] === " ") i++;
  if (i >= src.length) return ["", i];
  if (src[i] === "{") {
    let depth = 0;
    const start = i + 1;
    for (let j = i; j < src.length; j++) {
      if (src[j] === "\\" && j + 1 < src.length) {
        j++;
        continue;
      }
      if (src[j] === "{") depth++;
      else if (src[j] === "}") {
        depth--;
        if (depth === 0) return [src.slice(start, j), j + 1];
      }
    }
    return [src.slice(start), src.length];
  }
  if (src[i] === "\\") {
    const m = src.slice(i).match(/^\\([A-Za-z]+|[^A-Za-z])/);
    if (m) return [m[0], i + m[0].length];
  }
  return [src[i], i + 1];
}

function parseMath(src) {
  let out = "";
  let i = 0;
  while (i < src.length) {
    const ch = src[i];

    if (ch === "{") {
      const [inner, next] = readGroup(src, i);
      out += parseMath(inner);
      i = next;
      continue;
    }
    if (ch === "}") {
      i++;
      continue;
    }

    if (ch === "_" || ch === "^") {
      const tag = ch === "_" ? "sub" : "sup";
      const [arg, next] = readGroup(src, i + 1);
      out += `<${tag} class="math-${tag}">${parseMath(arg)}</${tag}>`;
      i = next;
      continue;
    }

    if (ch === "\\") {
      const m = src.slice(i).match(/^\\([A-Za-z]+|[^A-Za-z])/);
      if (!m) {
        out += "\\";
        i++;
        continue;
      }
      const cmd = m[1];
      i += m[0].length;

      if (cmd === "left" || cmd === "right") {
        while (i < src.length && src[i] === " ") i++;
        if (i < src.length) {
          if (src[i] === "\\" && i + 1 < src.length) {
            const sym = SYMBOLS[src[i + 1]] ?? escapeHtml(src[i + 1]);
            out += `<span class="math-delim">${sym}</span>`;
            i += 2;
          } else if (src[i] === ".") {
            i++;
          } else {
            out += `<span class="math-delim">${escapeHtml(src[i])}</span>`;
            i++;
          }
        }
        continue;
      }

      if (cmd === "frac") {
        const [num, afterNum] = readGroup(src, i);
        const [den, afterDen] = readGroup(src, afterNum);
        out += `<span class="math-frac"><span class="math-num">${parseMath(num)}</span><span class="math-den">${parseMath(den)}</span></span>`;
        i = afterDen;
        continue;
      }

      if (cmd === "sqrt") {
        const [rad, next] = readGroup(src, i);
        out += `<span class="math-sqrt"><span class="math-rad">√</span><span class="math-rad-body">${parseMath(rad)}</span></span>`;
        i = next;
        continue;
      }

      if (cmd === "text" || cmd === "mathrm" || cmd === "operatorname") {
        const [txt, next] = readGroup(src, i);
        const clean = txt.replace(/\\_/g, "_");
        out += `<span class="math-rm">${escapeHtml(clean)}</span>`;
        i = next;
        continue;
      }

      if (cmd === "mathbf" || cmd === "boldsymbol") {
        const [inner, next] = readGroup(src, i);
        out += `<strong class="math-bf">${parseMath(inner)}</strong>`;
        i = next;
        continue;
      }

      if (cmd === "mathbb") {
        const [inner, next] = readGroup(src, i);
        const mapped = inner.replace(/[A-Z]/g, (c) => BLACKBOARD[c] || c);
        out += `<span class="math-bb">${escapeHtml(mapped)}</span>`;
        i = next;
        continue;
      }

      if (cmd === "hat") {
        const [inner, next] = readGroup(src, i);
        out += `<span class="math-hat">${parseMath(inner)}<span class="math-hat-mark" aria-hidden="true">^</span></span>`;
        i = next;
        continue;
      }

      if (cmd === "sum" || cmd === "prod") {
        const glyph = SYMBOLS[cmd];
        let subHtml = "";
        let supHtml = "";
        let j = i;
        while (j < src.length) {
          while (j < src.length && src[j] === " ") j++;
          if (src[j] === "_" && !subHtml) {
            const [arg, nxt] = readGroup(src, j + 1);
            subHtml = `<sub class="math-sub">${parseMath(arg)}</sub>`;
            j = nxt;
          } else if (src[j] === "^" && !supHtml) {
            const [arg, nxt] = readGroup(src, j + 1);
            supHtml = `<sup class="math-sup">${parseMath(arg)}</sup>`;
            j = nxt;
          } else {
            break;
          }
        }
        out += `<span class="math-bigop">${glyph}${subHtml}${supHtml}</span>`;
        i = j;
        continue;
      }

      if (OPERATORS.has(cmd)) {
        out += `<span class="math-op">${cmd}</span>`;
        continue;
      }

      if (Object.prototype.hasOwnProperty.call(SYMBOLS, cmd)) {
        out += SYMBOLS[cmd];
        continue;
      }

      out += `<span class="math-rm">${escapeHtml(cmd)}</span>`;
      continue;
    }

    if (ch === " ") {
      out += " ";
      i++;
      continue;
    }

    if (/[A-Za-z]/.test(ch)) {
      let j = i;
      while (j < src.length && /[A-Za-z]/.test(src[j])) j++;
      const word = src.slice(i, j);
      if (word.length === 1) {
        out += `<var class="math-var">${escapeHtml(word)}</var>`;
      } else {
        out += `<span class="math-rm">${escapeHtml(word)}</span>`;
      }
      i = j;
      continue;
    }

    if (ch === "-") {
      out += "−";
      i++;
      continue;
    }

    out += escapeHtml(ch);
    i++;
  }
  return out;
}

function isLikelyMathExpr(expr) {
  const t = String(expr || "").trim();
  if (!t || t.length > 260 || t.includes("\n")) return false;
  // Reject currency/price spans like "$0.002 ≈ **...**" or "$100 / month"
  if (/^\d+(?:\.\d+)?\s*(?:≈|~|元|美|美元|万|亿|\/|\*\*)/.test(t)) return false;
  // Reject shell prompts or multi-word Chinese prose accidentally caught between two '$'
  if (/[\u4e00-\u9fff]/.test(t)) return false;
  // Must contain clear math syntax or short algebraic token
  if (/[\\^_{}=<>|+]/.test(t)) return true;
  if (/^[A-Za-z](?:\([A-Za-z0-9, +\-*/]+\))?$/.test(t)) return true;
  return false;
}

export function renderMathHtml(expr) {
  return `<span class="math-inline">${parseMath(String(expr || "").trim())}</span>`;
}

/**
 * Format rich inline prose: protects `code` spans first, converts inline $...$ LaTeX
 * to semantic HTML math, converts **bold**, and restores code spans safely.
 */
export function fmtRichText(s) {
  const raw = String(s || "");
  const codeSpans = [];
  const mathSpans = [];

  // 1. Protect inline code spans BEFORE escaping or math scanning
  let work = raw.replace(/`([^`]+)`/g, (_, code) => {
    const token = `\u0000CODE${codeSpans.length}\u0000`;
    codeSpans.push(`<code>${escapeHtml(code)}</code>`);
    return token;
  });

  // 2. Render genuine inline LaTeX $...$ spans before HTML escaping (parseMath escapes all leaf text)
  work = work.replace(/\$([^\s$](?:[^$\n]*?[^\s$])?)\$(?!\d)/g, (full, expr) => {
    if (!isLikelyMathExpr(expr)) return full;
    const token = `\u0000MATH${mathSpans.length}\u0000`;
    mathSpans.push(renderMathHtml(expr));
    return token;
  });

  // 3. Escape remaining prose & apply **bold**
  let out = escapeHtml(work);
  out = out.replace(/\*\*([\s\S]+?)\*\*/g, "<strong>$1</strong>");

  // 4. Restore math & code placeholders
  out = out.replace(/\u0000MATH(\d+)\u0000/g, (_, idx) => mathSpans[Number(idx)] || "");
  out = out.replace(/\u0000CODE(\d+)\u0000/g, (_, idx) => codeSpans[Number(idx)] || "");
  return out;
}
