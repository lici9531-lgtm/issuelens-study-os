/**
 * IssueLens 研习手账 — Zero-Dependency Single-Pass Editorial Syntax Highlighter
 * Supports Python, SQL (PostgreSQL), Bash/Shell, YAML, Lua, JSON, and plain text.
 * Safe single-pass tokenization: escapes HTML entities (including quotes) and never mutates emitted spans.
 */

function escapeHtml(s) {
  return String(s || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const PY_KW = new Set([
  "async", "await", "def", "class", "return", "yield", "if", "elif", "else",
  "for", "while", "break", "continue", "try", "except", "finally", "raise",
  "with", "as", "import", "from", "pass", "lambda", "and", "or", "not", "in",
  "is", "None", "True", "False", "assert", "del", "global", "nonlocal", "match", "case",
]);

const PY_BUILTIN = new Set([
  "dict", "list", "set", "tuple", "str", "int", "float", "bool", "bytes",
  "len", "range", "enumerate", "zip", "min", "max", "sum", "sorted", "abs", "print",
  "deque", "heapq", "defaultdict", "Counter", "inf", "ord", "chr", "reversed",
  "isinstance", "ValueError", "TypeError", "RuntimeError", "Exception",
  "Annotated", "Literal", "BaseModel", "Field", "Depends", "AsyncGenerator",
]);

const SQL_KW = new Set([
  "SELECT", "FROM", "WHERE", "JOIN", "LEFT", "RIGHT", "INNER", "OUTER", "ON",
  "GROUP", "BY", "HAVING", "ORDER", "ASC", "DESC", "LIMIT", "OFFSET", "AS",
  "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE", "CREATE", "TABLE",
  "INDEX", "USING", "UNIQUE", "PRIMARY", "KEY", "FOREIGN", "REFERENCES",
  "WITH", "RECURSIVE", "UNION", "ALL", "DISTINCT", "AND", "OR", "NOT", "IN",
  "IS", "NULL", "CASE", "WHEN", "THEN", "ELSE", "END", "OVER", "PARTITION",
  "BEGIN", "COMMIT", "ROLLBACK", "TRANSACTION", "ISOLATION", "LEVEL",
  "REPEATABLE", "READ", "COMMITTED", "SERIALIZABLE", "FOR", "SHARE", "NOWAIT",
  "SKIP", "LOCKED", "EXPLAIN", "ANALYZE", "BUFFERS", "CAST", "CONFLICT", "DO",
  "NOTHING", "RETURNING", "GENERATED", "ALWAYS", "STORED", "EXTENSION", "EXISTS",
  "ALTER", "ADD", "COLUMN", "DROP", "CONCURRENTLY", "SETWEIGHT", "TO_TSVECTOR",
  "PLAINTO_TSQUERY", "TS_RANK", "SIMILARITY", "COALESCE", "COUNT", "SUM", "AVG",
  "MIN", "MAX", "ROW_NUMBER", "RANK", "DENSE_RANK", "LAG", "LEAD", "FILTER",
  "TRUE", "FALSE", "BIGINT", "INTEGER", "INT", "TEXT", "VARCHAR", "TIMESTAMPTZ",
  "JSONB", "VECTOR", "TSVECTOR", "ILIKE", "LIKE", "VACUUM", "TRIGGER", "HNSW",
  "GIN", "BTREE", "IVFFLAT", "ENABLE", "DISABLE", "DEFAULT", "CHECK", "CONSTRAINT",
]);

const BASH_KW = new Set([
  "if", "then", "else", "fi", "for", "do", "done", "while", "case", "esac",
  "export", "local", "echo", "curl", "docker", "pytest", "alembic", "uvicorn",
  "psql", "redis-cli", "git", "python", "python3", "uv", "pip", "ss", "lsof",
  "systemctl", "caddy", "nginx", "grep", "awk", "sed", "cat", "tail", "head",
]);

const LUA_KW = new Set([
  "local", "if", "then", "elseif", "else", "end", "for", "while", "do",
  "return", "function", "nil", "true", "false", "and", "or", "not", "tonumber",
]);

function span(cls, text) {
  return `<span class="tok-${cls}">${escapeHtml(text)}</span>`;
}

function tokenizePython(src) {
  const rx = /((?:[fFrRbBuU]{0,2})(?:"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|#[^\n]*|@[A-Za-z_][\w.]*|\b0[xXoObB][0-9a-fA-F_]+\b|\b\d[\d_]*(?:\.[\d_]+)?\b|\b[A-Za-z_]\w*\b)/g;
  let out = "";
  let last = 0;
  let m;
  while ((m = rx.exec(src)) !== null) {
    if (m.index > last) out += escapeHtml(src.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("#")) out += span("comment", tok);
    else if (tok.startsWith("@")) out += span("deco", tok);
    else if (/^(?:[fFrRbBuU]{0,2})["']/.test(tok)) out += span("string", tok);
    else if (/^\d/.test(tok)) out += span("number", tok);
    else if (PY_KW.has(tok)) out += span("kw", tok);
    else if (PY_BUILTIN.has(tok)) out += span("type", tok);
    else if (src[rx.lastIndex] === "(") out += span("fn", tok);
    else out += escapeHtml(tok);
    last = rx.lastIndex;
  }
  if (last < src.length) out += escapeHtml(src.slice(last));
  return out;
}

function tokenizeSql(src) {
  const rx = /(--[^\n]*|\/\*[\s\S]*?\*\/|\$\$[\s\S]*?\$\$|'(?:''|[^'])*'|"(?:""|[^"])*"|\b\d[\d_]*(?:\.\d+)?\b|:[A-Za-z_]\w*|\b[A-Za-z_]\w*\b|<=>|<->|->>|->|@>|@@|%>|\|\||::)/g;
  let out = "";
  let last = 0;
  let m;
  while ((m = rx.exec(src)) !== null) {
    if (m.index > last) out += escapeHtml(src.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("--") || tok.startsWith("/*")) out += span("comment", tok);
    else if (tok.startsWith("'") || tok.startsWith("$$")) out += span("string", tok);
    else if (tok.startsWith('"')) out += span("type", tok);
    else if (tok.startsWith(":")) out += span("deco", tok);
    else if (["<=>", "<->", "->>", "->", "@>", "@@", "%>", "||", "::"].includes(tok)) out += span("op", tok);
    else if (/^\d/.test(tok)) out += span("number", tok);
    else if (SQL_KW.has(tok.toUpperCase())) out += span("kw", tok);
    else if (src[rx.lastIndex] === "(") out += span("fn", tok);
    else out += escapeHtml(tok);
    last = rx.lastIndex;
  }
  if (last < src.length) out += escapeHtml(src.slice(last));
  return out;
}

function tokenizeBash(src) {
  const rx = /(#[^\n]*|"(?:\\.|[^"\\])*"|'[^']*'|\$[A-Za-z_]\w*|\$\{[^}]+\}|(?:^|[\s(])(--?[A-Za-z][A-Za-z0-9_-]*)|\b[A-Za-z_][\w-]*\b)/gm;
  let out = "";
  let last = 0;
  let m;
  while ((m = rx.exec(src)) !== null) {
    if (m.index > last) out += escapeHtml(src.slice(last, m.index));
    const tok = m[0];
    if (m[1]) {
      const lead = tok.slice(0, tok.length - m[1].length);
      out += escapeHtml(lead) + span("type", m[1]);
    } else if (tok.startsWith("#")) out += span("comment", tok);
    else if (tok.startsWith('"') || tok.startsWith("'")) out += span("string", tok);
    else if (tok.startsWith("$")) out += span("deco", tok);
    else if (BASH_KW.has(tok)) out += span("kw", tok);
    else out += escapeHtml(tok);
    last = rx.lastIndex;
  }
  if (last < src.length) out += escapeHtml(src.slice(last));
  return out;
}

function tokenizeLua(src) {
  const rx = /(--[^\n]*|"(?:\\.|[^"\\])*"|'[^']*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_]\w*\b)/g;
  let out = "";
  let last = 0;
  let m;
  while ((m = rx.exec(src)) !== null) {
    if (m.index > last) out += escapeHtml(src.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("--")) out += span("comment", tok);
    else if (tok.startsWith('"') || tok.startsWith("'")) out += span("string", tok);
    else if (/^\d/.test(tok)) out += span("number", tok);
    else if (LUA_KW.has(tok)) out += span("kw", tok);
    else if (src[rx.lastIndex] === "(") out += span("fn", tok);
    else out += escapeHtml(tok);
    last = rx.lastIndex;
  }
  if (last < src.length) out += escapeHtml(src.slice(last));
  return out;
}

function tokenizeYamlOrJson(src) {
  const rx = /(#[^\n]*|"(?:\\.|[^"\\])*"(?=\s*:)|"(?:\\.|[^"\\])*"|'[^']*'|(?:^[\t ]*(?:-\s+)?)([A-Za-z0-9_.-]+)(?=\s*:)|\b(?:true|false|null)\b|\b\d+(?:\.\d+)?\b)/gm;
  let out = "";
  let last = 0;
  let m;
  while ((m = rx.exec(src)) !== null) {
    if (m.index > last) out += escapeHtml(src.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("#")) out += span("comment", tok);
    else if (tok.startsWith('"') && src.slice(rx.lastIndex).match(/^\s*:/)) out += span("fn", tok);
    else if (tok.startsWith('"') || tok.startsWith("'")) out += span("string", tok);
    else if (m[1]) {
      const lead = tok.slice(0, tok.length - m[1].length);
      out += escapeHtml(lead) + span("fn", m[1]);
    } else if (/^(?:true|false|null)$/.test(tok)) out += span("kw", tok);
    else if (/^\d/.test(tok)) out += span("number", tok);
    else out += escapeHtml(tok);
    last = rx.lastIndex;
  }
  if (last < src.length) out += escapeHtml(src.slice(last));
  return out;
}

export function highlightCode(code, lang = "python") {
  const src = String(code || "");
  const l = String(lang || "text").toLowerCase().trim();
  if (l === "py" || l === "python") return tokenizePython(src);
  if (l === "sql" || l === "postgres" || l === "postgresql") return tokenizeSql(src);
  if (l === "bash" || l === "sh" || l === "shell" || l === "zsh") return tokenizeBash(src);
  if (l === "lua") return tokenizeLua(src);
  if (l === "yaml" || l === "yml" || l === "json") return tokenizeYamlOrJson(src);
  return escapeHtml(src);
}
