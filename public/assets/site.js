// Arkan Labs: the language, the bar and its menu, sections arriving, the contact form. The film is film-early.js.
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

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

  /* ------------------------------------------------------------------ sections arrive */
  const io = "IntersectionObserver" in window ? new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("seen"); io.unobserve(e.target); }
  }), { rootMargin: "0px 0px -12% 0px" }) : null;
  if (io && !reduce) {
    $$(".head, .tile, .prod, .rule, .panel, .we, .site, .mvc, .split > *, .markstory > *, .ptext, .form").forEach((el, i) => {
      el.classList.add("rv"); el.style.transitionDelay = `${(i % 3) * 90}ms`; io.observe(el);
    });
    $$(".steps, .cta").forEach((el) => io.observe(el));
  } else {
    document.documentElement.classList.add("no-js");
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
