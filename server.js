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
  ".mp4": "video/mp4", ".avif": "image/avif", ".woff2": "font/woff2",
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

// the pages: /about is about.html; anything unknown is a 404 page, not the front page
function resolve(p) {
  if (p.endsWith("/")) p += "index.html";
  if (!path.extname(p)) p += ".html";
  return path.normalize(path.join(ROOT, p));
}

function file(req, res) {
  let p;
  try { p = decodeURIComponent(new URL(req.url, "http://x").pathname); } catch { return send(res, 400, "Bad request", "text/plain"); }
  const full = resolve(p);
  if (!full.startsWith(ROOT)) return send(res, 403, "Forbidden", "text/plain");
  fs.stat(full, (err, st) => {
    if (err || !st.isFile()) {
      return fs.readFile(path.join(ROOT, "404.html"), (e2, b) => (e2 ? send(res, 404, "Not found", "text/plain") : send(res, 404, b, TYPES[".html"], { "Cache-Control": "no-cache" })));
    }
    const ext = path.extname(full).toLowerCase();
    // the film and images are asked for by version (?v=), so they are kept a year
    const cache = /[\/](film|img|fonts)[\/]/.test(full) ? "public, max-age=31536000, immutable" : ext === ".html" ? "no-cache" : "public, max-age=3600";
    const head = { "Content-Type": TYPES[ext] || "application/octet-stream", "Cache-Control": cache, "X-Content-Type-Options": "nosniff", "Accept-Ranges": "bytes" };
    // byte ranges: Safari on iPhone, iPad and Mac plays a video only from a server that answers them (206, Content-Range)
    const range = req.headers.range && /^bytes=(\d*)-(\d*)$/.exec(req.headers.range.trim());
    if (range) {
      let a = range[1] === "" ? null : Number(range[1]), b = range[2] === "" ? null : Number(range[2]);
      if (a === null) { a = Math.max(0, st.size - b); b = st.size - 1; }        // the last b bytes
      if (b === null || b >= st.size) b = st.size - 1;
      if (a > b || a >= st.size) { res.writeHead(416, { "Content-Range": `bytes */${st.size}` }); return res.end(); }
      res.writeHead(206, { ...head, "Content-Range": `bytes ${a}-${b}/${st.size}`, "Content-Length": b - a + 1 });
      if (req.method === "HEAD") return res.end();
      return fs.createReadStream(full, { start: a, end: b }).pipe(res);
    }
    res.writeHead(200, { ...head, "Content-Length": st.size });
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
