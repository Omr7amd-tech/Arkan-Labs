// Arkan Labs website: serves the site in public/ and keeps the contact form's messages in Postgres (Neon).
// No framework: Node's own http server. DATABASE_URL is set on the host (Render), never in the repository.
const http = require("http");
const fs = require("fs");
const path = require("path");
const { neon } = require("@neondatabase/serverless");

const PORT = process.env.PORT || 3000;
const ROOT = path.join(__dirname, "public");
const sql = process.env.DATABASE_URL ? neon(process.env.DATABASE_URL) : null;

const TYPES = {
  ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8", ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png",
  ".svg": "image/svg+xml", ".ico": "image/x-icon", ".txt": "text/plain; charset=utf-8", ".xml": "application/xml",
};

// Arkan's messages live in a schema of their own, apart from every other table in the database
let ready = null;
function prepare() {
  if (!sql) return Promise.reject(new Error("no database"));
  if (!ready) {
    ready = (async () => {
      await sql`create schema if not exists arkan`;
      await sql`create table if not exists arkan.contact_requests (
        id bigserial primary key,
        created_at timestamptz not null default now(),
        door text not null,
        name text not null,
        organisation text,
        role text,
        email text not null,
        message text not null,
        lang text,
        ip text,
        user_agent text
      )`;
    })().catch((e) => { ready = null; throw e; });
  }
  return ready;
}

// at most five messages a minute from one address
const recent = new Map();
function tooMany(ip) {
  const now = Date.now();
  const list = (recent.get(ip) || []).filter((t) => now - t < 60000);
  list.push(now); recent.set(ip, list);
  if (recent.size > 5000) recent.clear();
  return list.length > 5;
}

function send(res, status, body, type = "application/json; charset=utf-8", extra = {}) {
  res.writeHead(status, { "Content-Type": type, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin", ...extra });
  res.end(body);
}

const clean = (v, max) => (typeof v === "string" ? v.trim().slice(0, max) : "");

async function contact(req, res) {
  let raw = "";
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > 20000) return send(res, 413, JSON.stringify({ ok: false, error: "too_large" }));
  }
  let d;
  try { d = JSON.parse(raw); } catch { return send(res, 400, JSON.stringify({ ok: false, error: "bad_json" })); }
  if (d.website) return send(res, 200, JSON.stringify({ ok: true }));   // the hidden field only a robot fills
  const door = ["partner", "invest", "join"].includes(d.door) ? d.door : "partner";
  const name = clean(d.name, 200), email = clean(d.email, 254), message = clean(d.message, 5000);
  if (!name || !message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return send(res, 422, JSON.stringify({ ok: false, error: "missing" }));
  const ip = String(req.headers["x-forwarded-for"] || req.socket.remoteAddress || "").split(",")[0].trim();
  if (tooMany(ip)) return send(res, 429, JSON.stringify({ ok: false, error: "slow_down" }));
  try {
    await prepare();
    await sql`insert into arkan.contact_requests (door, name, organisation, role, email, message, lang, ip, user_agent)
      values (${door}, ${name}, ${clean(d.organisation, 300)}, ${clean(d.role, 200)}, ${email}, ${message},
              ${clean(d.lang, 5)}, ${ip}, ${clean(req.headers["user-agent"], 400)})`;
    send(res, 200, JSON.stringify({ ok: true }));
  } catch (e) {
    console.error("contact failed:", e.message);
    send(res, 503, JSON.stringify({ ok: false, error: "unavailable" }));
  }
}

function file(req, res) {
  let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
  if (p.endsWith("/")) p += "index.html";
  const full = path.normalize(path.join(ROOT, p));
  if (!full.startsWith(ROOT)) return send(res, 403, "Forbidden", "text/plain");
  fs.stat(full, (err, st) => {
    if (err || !st.isFile()) {
      // every unknown address shows the site, which routes itself
      return fs.readFile(path.join(ROOT, "index.html"), (e2, b) => (e2 ? send(res, 404, "Not found", "text/plain") : send(res, 200, b, TYPES[".html"], { "Cache-Control": "no-cache" })));
    }
    const ext = path.extname(full).toLowerCase();
    const cache = /\/(film|img|fonts)\//.test(full) ? "public, max-age=31536000, immutable" : ext === ".html" ? "no-cache" : "public, max-age=3600";
    res.writeHead(200, { "Content-Type": TYPES[ext] || "application/octet-stream", "Content-Length": st.size, "Cache-Control": cache, "X-Content-Type-Options": "nosniff" });
    if (req.method === "HEAD") return res.end();
    fs.createReadStream(full).pipe(res);
  });
}

http.createServer((req, res) => {
  if (req.url === "/healthz") return send(res, 200, "ok", "text/plain");
  if (req.url === "/api/contact" && req.method === "POST") return contact(req, res).catch(() => send(res, 500, JSON.stringify({ ok: false })));
  if (req.method !== "GET" && req.method !== "HEAD") return send(res, 405, "Method not allowed", "text/plain");
  file(req, res);
}).listen(PORT, () => console.log(`Arkan Labs on ${PORT}${sql ? "" : " (no database: the form will answer unavailable)"}`));
