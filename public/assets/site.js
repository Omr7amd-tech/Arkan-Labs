// Arkan Labs: the language, the bar and its menu, sections arriving, the contact form. The film is film-early.js.
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const root = document.documentElement;

  /* ------------------------------------------------------------------ the words are built (site.css, .bt)
     The way is chosen in data-build on <html>; while the founders choose, ?build=current|rise|signal in the address. */
  const BUILDS = { current: "1.7s", rise: "1.55s", signal: "1.45s" };
  const asked = new URLSearchParams(location.search).get("build") || location.hash.slice(1);
  root.dataset.build = BUILDS[asked] ? asked : "current";
  root.style.setProperty("--after", BUILDS[root.dataset.build]);
  const esc = (x) => x.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function split(el) {
    const text = el.textContent.trim();
    el.setAttribute("aria-label", text);
    if (root.dataset.build === "current") {
      el.innerHTML = `<span class="sw" aria-hidden="true">${esc(text)}</span>`;
      el.style.setProperty("--dur", `${Math.min(2.6, Math.max(1.4, text.length * 0.045)).toFixed(2)}s`);
      return;
    }
    el.innerHTML = text.split(/\s+/).map((w, i) => `<span class="w" aria-hidden="true" style="--i:${i}"><span>${esc(w)}</span></span>`).join(" ");
    lines(el);
  }
  function lines(el) { // each word's line, for the rise: words on one line rise together
    let top = null, l = -1;
    el.querySelectorAll(".w").forEach((w) => { if (w.offsetTop !== top) { top = w.offsetTop; l++; } w.style.setProperty("--l", l); });
  }
  const play = (el) => { el.classList.remove("play"); void el.offsetWidth; el.classList.add("play"); };
  const BT = ".hero h1, .head h2, h2.big, .phero h1, .mvc .big, .cta h2";

  /* ------------------------------------------------------------------ language: English is the page, Arabic in ar.js */
  const AR = window.ARKAN_AR || {};
  const SAY = {
    en: { sending: "Sending…", ok: "Your message has arrived. Thank you: we will be in touch.", missing: "Please add your name, a valid email and the problem.", slow: "Too many messages at once. Please try again in a minute.", fail: "It could not be sent just now. Please try again shortly.", menu: "Menu", lang: "العربية" },
    ar: { sending: "جارٍ الإرسال…", ok: "وصلت رسالتك. شكرًا لك، وسنتواصل معك.", missing: "يرجى إضافة الاسم، وبريد إلكتروني صحيح، والمشكلة.", slow: "رسائل كثيرة في وقت قصير. يرجى المحاولة بعد دقيقة.", fail: "تعذّر الإرسال الآن. يرجى المحاولة بعد قليل.", menu: "القائمة", lang: "English" },
  };
  const EN = new Map();
  $$("[data-i18n]").forEach((el) => EN.set(el, el.textContent));
  const enTitle = document.title;
  let lang = "en";
  try { if (localStorage.getItem("arkan-lang") === "ar") lang = "ar"; } catch (e) { /* storage may be off */ }
  function setLang(l) {
    lang = l;
    const html = document.documentElement;
    html.lang = l; html.dir = l === "ar" ? "rtl" : "ltr";
    $$("[data-i18n]").forEach((el) => {
      const t = l === "ar" ? AR[el.dataset.i18n] : EN.get(el);
      if (t != null) el.textContent = t;
    });
    document.title = l === "ar" && AR["title." + document.body.className.replace("p-", "")] ? AR["title." + document.body.className.replace("p-", "")] : enTitle;
    const b = $("#lang");
    b.textContent = SAY[l].lang; b.setAttribute("lang", l === "ar" ? "en" : "ar");
    $("#menu").setAttribute("aria-label", SAY[l].menu);
    try { localStorage.setItem("arkan-lang", l); } catch (e) { /* fine */ }
    if (!reduce) $$(BT).forEach((el) => { split(el); if (el.classList.contains("play") || el.dataset.seen) play(el); });
  }
    if (lang === "ar") setLang("ar");

  /* ------------------------------------------------------------------ the bar */
  const bar = $("#bar"), menu = $("#menu"), links = $("#links"), hero = $(".hero");
  const close = () => { links.classList.remove("open"); bar.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); };
  menu.addEventListener("click", () => { const o = links.classList.toggle("open"); bar.classList.toggle("open", o); menu.setAttribute("aria-expanded", String(o)); });
  links.addEventListener("click", (e) => { if (e.target.closest("a")) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
  const solid = () => bar.classList.toggle("solid", window.scrollY > (hero ? hero.offsetHeight - 80 : 12));
  window.addEventListener("scroll", solid, { passive: true }); solid();
  $("#lang").addEventListener("click", () => { setLang(lang === "ar" ? "en" : "ar"); close(); });

  /* ------------------------------------------------------------------ the words, and the opening (as on Mihak's site)
     While the film has the screen (html.opening, set in film-early.js) the page holds still: the first scroll, swipe or
     key down, or the cue, plays one move instead (site.css): the moon to its place, the shade, then the words built.
     From there the page scrolls as any page; at its top, a scroll up plays the move back. */
  if (!reduce) {
    $$(BT).forEach((el) => { el.classList.add("bt"); split(el); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => $$(".bt").forEach(lines));
  }
  const h1 = $(".hero h1");
  if (h1 && !reduce) h1.style.setProperty("--t0", ".6s");
  if (hero && root.classList.contains("opening")) {
    window.scrollTo(0, 0);
    let busy = false, y0 = 0;
    const isOpen = () => root.classList.contains("opening");
    const go = (to) => {
      if (busy || to === isOpen()) return;
      busy = true;
      root.classList.toggle("opening", to);
      if (!to) { root.classList.add("hold"); if (h1) play(h1); }   // held through the move, so a flick does not ride past the words
      setTimeout(() => { busy = false; root.classList.remove("hold"); }, 1600);
    };
    const top = () => window.scrollY <= 2;
    window.addEventListener("wheel", (e) => {
      if (isOpen() || busy) { e.preventDefault(); if (isOpen() && e.deltaY > 2) go(false); }
      else if (top() && e.deltaY < -2) { e.preventDefault(); go(true); }
    }, { passive: false });
    window.addEventListener("touchstart", (e) => { y0 = e.touches[0].clientY; }, { passive: true });
    window.addEventListener("touchmove", (e) => {
      if (e.target.closest && e.target.closest(".bar")) return;
      const dy = y0 - e.touches[0].clientY;
      if (isOpen() || busy) { if (e.cancelable) e.preventDefault(); if (isOpen() && dy > 24) go(false); }
      else if (top() && dy < -24) { if (e.cancelable) e.preventDefault(); go(true); }
    }, { passive: false });
    document.addEventListener("keydown", (e) => {
      if (e.target.closest && e.target.closest("input, textarea, select")) return;
      const down = ["ArrowDown", "PageDown", " ", "Spacebar"].includes(e.key), up = ["ArrowUp", "PageUp", "Home"].includes(e.key);
      if (isOpen() && down) { e.preventDefault(); go(false); }
      else if (!isOpen() && top() && up && !busy) { e.preventDefault(); go(true); }
    });
    const cue = $(".cue");
    if (cue) cue.addEventListener("click", (e) => { if (isOpen()) { e.preventDefault(); go(false); } });
    $(".htext").addEventListener("focusin", () => go(false));      // a keyboard reaching the words opens them
  } else if (h1 && !reduce) {
    play(h1);
  }

  /* ------------------------------------------------------------------ sections arrive */
  const io = "IntersectionObserver" in window ? new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("seen"); io.unobserve(e.target); }
  }), { rootMargin: "0px 0px -12% 0px" }) : null;
  if (io && !reduce) {
    $$(".head, .tile, .prod, .rule, .panel, .we, .site, .mvc, .split > *, .markstory > *, .ptext, .form").forEach((el, i) => {
      el.classList.add("rv"); el.style.transitionDelay = `${(i % 3) * 90}ms`; io.observe(el);
    });
    $$(".steps, .cta").forEach((el) => io.observe(el));
    const hio = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.dataset.seen = "1"; e.target.style.setProperty("--t0", ".15s"); play(e.target); hio.unobserve(e.target); }
    }), { rootMargin: "0px 0px -18% 0px" });
    $$(".bt").forEach((el) => { if (!el.closest(".hero")) hio.observe(el); });
  } else {
    document.documentElement.classList.add("no-js");
    $$(".bt").forEach((el) => el.classList.add("play"));
  }

  /* ------------------------------------------------------------------ the form */
  const form = $("#form");
  if (form) {
    const msg = $("#msg"), btn = $("#sendbtn");
    const door = new URLSearchParams(location.search).get("door");
    if (door) { const r = form.querySelector(`input[value="${CSS.escape(door)}"]`); if (r) r.checked = true; }
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const d = Object.fromEntries(new FormData(form).entries());
      d.lang = lang;
      const say = (k, cls = "") => { msg.textContent = SAY[lang][k]; msg.className = `msg ${cls}`; };
      if (!d.name.trim() || !d.message.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email.trim())) return say("missing", "err");
      btn.disabled = true; say("sending");
      try {
        const r = await fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(d) });
        if (r.ok) { say("ok", "ok"); form.reset(); }
        else say(r.status === 422 ? "missing" : r.status === 429 ? "slow" : "fail", "err");
      } catch (err) { say("fail", "err"); }
      btn.disabled = false;
    });
  }
})();
