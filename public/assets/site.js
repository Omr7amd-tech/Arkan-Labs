// Arkan Labs: the film scrubbed by the scroll, its chapters and labels, the language, the form.
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };

  /* ------------------------------------------------------------------ language */
  const AR = {
    "skip": "تخطَّ الفيلم",
    "nav.eco": "المنظومة", "nav.approach": "كيف نبني", "nav.principles": "مبادئنا", "nav.about": "من نحن", "nav.lang": "English", "nav.cta": "تواصل معنا",
    "tag.mihak": "فواتير المقاولين، تُدقَّق قبل الدفع", "tag.ameen": "ذكاء القضايا للتقاضي",
    "b1.chip": "أركان لابز · مركز دبي المالي العالمي",
    "b1.h": "نبني قدرات المنطقة في الذكاء الاصطناعي.",
    "b1.p": "مع المؤسسات التي تديرها: تُصنع هنا، وتُثبت في العمل الحقيقي، ثم تُتاح لكل من يحتاجها.",
    "b2.chip": "لماذا وُجدنا", "b2.h": "القدرة تُبنى، ولا تُستورد.",
    "b2.p": "أصعب الأعمال في المنطقة، في الوزارات والجهات الرقابية والشركات التي تبنيها، تحتاج أنظمة تقرأ العربية والإنجليزية، وتلتزم بقوانينها، ويثق بها من يُسأل عن النتيجة.",
    "b3.chip": "المنظومة", "b3.h": "لكل قدرةٍ ركن.", "b3.p": "ركنان قائمان اليوم. بُني كلٌّ منهما مع من يستخدمه، ويحتفظ باسمه.",
    "b4.h": "أحضِر لنا المشكلة الأهم لديك.", "b4.cta": "ابدأ الحديث", "b4.more": "تعرّف على ما نبنيه",
    "eco.chip": "المنظومة", "eco.h": "قدرتان قائمتان، والمزيد قيد البناء.",
    "eco.p": "تجمع أركان لابز قدرات المنطقة في الذكاء الاصطناعي تحت سقف واحد. كل قدرة تُبنى مع المؤسسات التي تستخدمها، وتُثبت في عملها، وتحتفظ باسمها.",
    "eco.mihak.badge": "من بناء أركان لابز", "eco.mihak.line": "فواتير المقاولين، تُدقَّق قبل أن تُدفع.",
    "eco.mihak.p": "يدقق مِحَك كل فاتورة مقاول مقابل العقد، ومقابل ما قيس في الموقع، ويعيد احتساب كل رقم. كل ملاحظة تأتي مع دليلها، والقرار لمراجِع الجهة نفسها.",
    "eco.mihak.1": "تدقيقان وإعادة احتساب", "eco.mihak.2": "كل ملاحظة مع دليلها", "eco.mihak.3": "لكل من يدفع للمقاولين، عامًّا كان أو خاصًّا", "eco.mihak.go": "زُر مِحَك",
    "eco.ameen.badge": "ضمن منظومة أركان", "eco.ameen.line": "ذكاء القضايا للتقاضي.",
    "eco.ameen.p": "يقرأ أمين ملف القضية كاملًا ويحوّله إلى ما يعمل منه المحامي: التسلسل الزمني، ومن تعامل مع من، والتناقضات المؤثرة مرتّبةً بحسب جوهريتها. لفرق التقاضي وممولي الدعاوى في الإمارات ودول الخليج.",
    "eco.ameen.1": "التناقضات عبر ملف القضية", "eco.ameen.2": "تسلسل زمني يُحدَّث مع كل إفصاح جديد", "eco.ameen.3": "كل ملاحظة تُقرأ مقابل النص القانوني الذي تمسّه", "eco.ameen.go": "زُر أمين",
    "open.h": "مواقع مفتوحة", "open.p": "حيث ستقوم الأركان القادمة. كلٌّ منها ينتظر المؤسسة التي ستبنيه معنا، وتكون أول من يستخدمه.",
    "open.1": "الخدمات الحكومية", "open.2": "الخدمات المالية", "open.3": "الصحة", "open.4": "الطاقة والمرافق", "open.seek": "يبحث عن شريكه المؤسس",
    "ap.chip": "كيف نبني", "ap.h": "كل قدرة تبدأ بشريك واحد ومشكلة حقيقية واحدة.",
    "ap.p": "لا شيء يُبنى على التخمين. تكسب القدرة مكانها في عمل مؤسسة واحدة قبل أن تُعرض على أي جهة أخرى.",
    "ap.fig": "ركنٌ قائم، والبقية مرسومة وأساساتها موضوعة، تنتظر الشركاء الذين سيبنونها.",
    "ap.1.h": "الشراكة", "ap.1.p": "تأتي مؤسسة بمشكلة تواجهها اليوم، ومعها أكثر الناس معرفةً بها.",
    "ap.2.h": "البناء", "ap.2.p": "نبني مع هؤلاء الناس، وفق قوانينهم، بالعربية والإنجليزية، على سجلاتهم الحقيقية.",
    "ap.3.h": "الإثبات", "ap.3.p": "تعمل على العمل الفعلي، وتُقاس بنتائج الشريك نفسه، لا بعرضٍ تجريبي.",
    "ap.4.h": "التوسّع", "ap.4.p": "بعد إثباتها، تُتاح للمؤسسات في الإمارات ودول الخليج.",
    "pr.chip": "ما نقف عليه", "pr.h": "أربع قواعد تحت كل ما نبنيه.", "pr.p": "هي نفسها تحت كل قدرة، وهي ما يجعل المؤسسة قادرة على أن تضع اسمها على النتيجة.",
    "pr.1.h": "مبنيّة في المنطقة", "pr.1.p": "تُستضاف وتُدار حيث تقتضي قواعد الشريك، وتبقى سجلاته تحت سيطرته.",
    "pr.2.h": "العربية والإنجليزية من السطر الأول", "pr.2.p": "اللغتان مصمَّمتان من البداية، لا مترجَمتان في النهاية.",
    "pr.3.h": "كل إجابة تُظهر دليلها", "pr.3.p": "تأتي كل ملاحظة مع الدليل الذي تقوم عليه، ليتحقق منها كل من يُسأل عنها.",
    "pr.4.h": "القرار للناس", "pr.4.p": "أنظمتنا تقرأ وتدقق وتحتسب، والقرار لأهل المؤسسة أنفسهم.",
    "pa.chip": "مع من نعمل", "pa.h": "المؤسسات التي تدير المنطقة، في القطاعين العام والخاص.",
    "pa.p": "يتشارك القطاعان المشكلات نفسها: الكثير مما يجب قراءته، والكثير مما يجب تدقيقه، وأيدٍ قليلة.",
    "pa.1.h": "القطاع العام", "pa.1.p": "الوزارات والهيئات والجهات الرقابية والشركات الحكومية.",
    "pa.bring": "ما تقدّمه أنت", "pa.1.b": "مشكلة تحملها فرقك اليوم، والأشخاص الذين يعرفونها، والوصول إلى العمل الحقيقي.",
    "pa.2.h": "القطاع الخاص", "pa.2.p": "البنوك وشركات التأمين، والمطوّرون والمقاولون، ومكاتب المحاماة، والمشغّلون، والمؤسسات الكبرى في المنطقة.",
    "pa.2.b": "مشكلة تكلّفك اليوم، ومن يملكها، والرغبة في أن تُحل للآخرين أيضًا.",
    "pa.we": "ما نقدّمه نحن", "pa.we.p": "فريق الهندسة، والمنتج، والالتزام بتشغيله فعليًا، لا تسليم تقرير.",
    "ab.chip": "عن أركان لابز", "ab.h": "أركان: ما يقوم عليه البناء.",
    "ab.p": "أركان الشيء في العربية هي ما يقوم عليه: إن سقط أحدها سقط. اخترنا الاسم معيارًا نُلزم به أنفسنا: أن يصبح كل ما نبنيه ركنًا من هذه الأركان، نظامًا لا تتخيّل المؤسسة العمل من دونه.",
    "ab.m": "الرسالة", "ab.m.p": "نبني مع المؤسسات التي تدير المنطقة قدراتٍ في الذكاء الاصطناعي: تُصنع هنا، وتُثبت في العمل الحقيقي، ثم تُتاح لكل من يحتاجها.",
    "ab.v": "الرؤية", "ab.v.p": "منطقةٌ تبني ذكاءها بنفسها.",
    "ab.where": "مقرّنا مركز دبي المالي العالمي، ونعمل في الإمارات ودول الخليج.",
    "ct.chip": "تواصل", "ct.h": "أحضِر لنا المشكلة الأهم لديك.", "ct.p": "بضعة أسطر تكفي. نقرأ كل رسالة، بالعربية أو الإنجليزية.",
    "ct.door": "أرغب في", "ct.d1": "الشراكة مع أركان", "ct.d2": "الاستثمار", "ct.d3": "الانضمام إلى الفريق",
    "ct.name": "الاسم", "ct.org": "الجهة", "ct.role": "المنصب", "ct.email": "البريد الإلكتروني", "ct.msg": "المشكلة، في بضعة أسطر", "ct.send": "إرسال",
    "ft.line": "نبني قدرات المنطقة في الذكاء الاصطناعي.", "ft.eco": "المنظومة", "ft.co": "الشركة", "ft.ct": "تواصل", "ft.legal": "© 2026 أركان لابز · مركز دبي المالي العالمي",
  };
  const SAY = {
    en: { sending: "Sending…", ok: "Your message has arrived. Thank you: we will be in touch.", missing: "Please add your name, a valid email and the problem.", slow: "Too many messages at once. Please try again in a minute.", fail: "It could not be sent just now. Please try again shortly.", menu: "Menu" },
    ar: { sending: "جارٍ الإرسال…", ok: "وصلت رسالتك. شكرًا لك، وسنتواصل معك.", missing: "يرجى إضافة الاسم، وبريد إلكتروني صحيح، والمشكلة.", slow: "رسائل كثيرة في وقت قصير. يرجى المحاولة بعد دقيقة.", fail: "تعذّر الإرسال الآن. يرجى المحاولة بعد قليل.", menu: "القائمة" },
  };
  const EN = {};
  $$("[data-i18n]").forEach((el) => { EN[el.dataset.i18n] = el.textContent; });
  let lang = "en";
  try { if (localStorage.getItem("arkan-lang") === "ar") lang = "ar"; } catch (e) { /* storage may be off */ }
  function setLang(l) {
    lang = l;
    const html = document.documentElement;
    html.lang = l; html.dir = l === "ar" ? "rtl" : "ltr";
    $$("[data-i18n]").forEach((el) => {
      const k = el.dataset.i18n, t = l === "ar" ? AR[k] : EN[k];
      if (t != null) el.textContent = t;
    });
    $("#lang").setAttribute("lang", l === "ar" ? "en" : "ar");
    $("#menu").setAttribute("aria-label", SAY[l].menu);
    try { localStorage.setItem("arkan-lang", l); } catch (e) { /* fine */ }
    placeTags();
  }
  $("#lang").addEventListener("click", () => setLang(lang === "ar" ? "en" : "ar"));

  /* ------------------------------------------------------------------ the bar and its menu */
  const bar = $("#bar"), menu = $("#menu"), links = $("#links");
  menu.addEventListener("click", () => { const o = links.classList.toggle("open"); menu.setAttribute("aria-expanded", String(o)); });
  links.addEventListener("click", (e) => { if (e.target.closest("a")) { links.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); } });

  /* ------------------------------------------------------------------ the film */
  const N = 260, INTRO = 72;
  const film = $("#top"), stage = $("#stage"), cv = $("#cv"), ctx = cv.getContext("2d", { alpha: false });
  const frames = new Array(N), loaded = new Uint8Array(N);
  let got = 0, cur = 0, target = 0, introStart = 0, introDone = reduce, W = 0, H = 0, DPR = 1, drawn = -1;
  let labels = null;
  const src = (i) => `/film/f_${String(i).padStart(4, "0")}.webp`;

  function size() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = stage.clientWidth; H = stage.clientHeight;
    cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
    drawn = -1;
  }
  // the frame as it covers the screen: its scale and where it starts
  function cover() {
    const s = Math.max(W / 1600, H / 900);
    return { s, x: (W - 1600 * s) / 2, y: (H - 900 * s) / 2 };
  }
  function nearest(i) {
    if (loaded[i]) return i;
    for (let d = 1; d < N; d++) {
      if (i - d >= 0 && loaded[i - d]) return i - d;
      if (i + d < N && loaded[i + d]) return i + d;
    }
    return -1;
  }
  function paint(i) {
    const k = nearest(i);
    if (k < 0 || k === drawn) return;
    const c = cover();
    ctx.drawImage(frames[k], c.x * DPR, c.y * DPR, 1600 * c.s * DPR, 900 * c.s * DPR);
    drawn = k;
  }
  // load: the rise first, in order; then outward from wherever the viewer is
  const queue = [];
  for (let i = 0; i <= INTRO; i++) queue.push(i);
  let active = 0;
  function pump() {
    while (active < 6 && queue.length) {
      const i = queue.shift();
      if (loaded[i] || frames[i]) continue;
      active++;
      const img = new Image(); img.decoding = "async"; img.src = src(i); frames[i] = img;
      const done = (ok) => {
        active--;
        if (ok) { loaded[i] = 1; got++; $("#loadbar").style.width = `${(got / N) * 100}%`; if (got === N) $("#load").classList.add("done"); }
        else frames[i] = undefined;
        if (got > INTRO && !introStart && !introDone) startIntro();
        if (!queue.length && got < N) refill();
        pump();
      };
      (img.decode ? img.decode().then(() => done(true), () => done(img.complete && img.naturalWidth > 0)) : (img.onload = () => done(true), img.onerror = () => done(false)));
    }
  }
  function refill() {
    const c = Math.round(target);
    for (let d = 0; d < N; d++) for (const i of [c + d, c - d]) if (i >= 0 && i < N && !loaded[i] && !frames[i] && !queue.includes(i)) queue.push(i);
  }
  function startIntro() { introStart = performance.now(); }
  // if the film is slow to arrive, the rise begins anyway with what has come
  setTimeout(() => { if (!introStart && !introDone) startIntro(); }, 4000);

  // the scroll: the opening holds a moment, then the walk follows the scroll to the door
  function scrollFrame() {
    const r = film.getBoundingClientRect(), span = film.offsetHeight - H;
    if (!(span > 0)) return cur || INTRO;
    const p = clamp(-r.top / span);
    return INTRO + smooth(clamp((p - 0.05) / 0.9)) * (N - 1 - INTRO) ;
  }

  // the chapters over the film: [in from, in to, out from, out to], in frames
  const BEATS = [["#b1", 24, 60, 90, 104], ["#b2", 106, 116, 136, 146], ["#b3", 152, 166, 208, 220], ["#b4", 230, 246, 1e9, 1e9]];
  const beatEls = BEATS.map(([s]) => $(s));
  const MID = new Set(["#b2", "#b4"]);
  function beats(f) {
    BEATS.forEach(([s, a, b, c, d], k) => {
      const o = f < a ? 0 : f < b ? smooth((f - a) / (b - a)) : f < c ? 1 : f < d ? 1 - smooth((f - c) / (d - c)) : 0;
      const el = beatEls[k];
      el.style.opacity = o.toFixed(3);
      const dy = (1 - o) * (f < b ? 14 : -14);
      el.style.transform = MID.has(s) ? `translateY(calc(-50% + ${dy}px))` : `translateY(${dy}px)`;
      el.classList.toggle("on", o > 0.02);
    });
  }

  // the names that stand beside Mihak and Ameen, wherever the camera puts them
  const tags = [$("#t-mihak"), $("#t-ameen")];
  let tagF = 0;
  function placeTags(f = tagF) {
    tagF = f;
    if (!labels || !Number.isFinite(f)) return;
    const row = labels.frames[Math.max(0, Math.min(N - 1, Math.round(f)))];
    if (!row) return;
    const o = f < 150 ? 0 : f < 164 ? smooth((f - 150) / 14) : f < 210 ? 1 : f < 222 ? 1 - smooth((f - 210) / 12) : 0;
    const c = cover(), narrow = W < 700;
    tags.forEach((el, k) => {
      const a = row[narrow ? 2 + k : k];
      if (!a || !a[2]) { el.style.opacity = 0; return; }
      const x = c.x + a[0] * 1600 * c.s, y = c.y + a[1] * 900 * c.s;
      el.classList.toggle("mid", narrow);
      el.style.opacity = o.toFixed(3);
      // beside the pillar on a wide screen (Mihak's name to its left, Ameen's to its right); on a phone, on the pillar
      const shift = narrow ? "translate(-50%, -50%)" : k === 0 ? "translate(-100%, -50%)" : "translate(0, -50%)";
      el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) ${shift}`;
    });
  }
  fetch("/film/labels.json").then((r) => r.json()).then((j) => { labels = j; placeTags(); }).catch(() => {});

  function tick(now) {
    if (!introDone) {
      const t = introStart ? (now - introStart) / 3600 : 0;
      target = INTRO * (1 - Math.pow(1 - clamp(t), 3));
      if (t >= 1) introDone = true;
      const s = scrollFrame();
      if (s > INTRO + 2) introDone = true;   // the visitor scrolled on: the scroll leads now
    } else {
      target = scrollFrame();
    }
    if (!Number.isFinite(target)) target = INTRO;
    cur += (target - cur) * (reduce ? 1 : 0.14);
    if (Math.abs(target - cur) < 0.01) cur = target;
    paint(Math.round(cur));
    beats(cur); placeTags(cur);
    bar.classList.toggle("solid", window.scrollY > film.offsetHeight - H - 10 || links.classList.contains("open"));
    requestAnimationFrame(tick);
  }
  size();
  // whenever the film's frame changes size (a turned phone, a resized window), redraw at the new size
  if ("ResizeObserver" in window) new ResizeObserver(() => { size(); placeTags(); }).observe(stage);
  else window.addEventListener("resize", () => { size(); placeTags(); }, { passive: true });
  pump();
  requestAnimationFrame(tick);

  /* ------------------------------------------------------------------ the sections rise into place */
  const io = "IntersectionObserver" in window ? new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("seen"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -10% 0px" }) : null;
  if (io && !reduce) $$(".head, .cap, .open, .steps li, .rule, .panel, .we, .about > *, .form").forEach((el, i) => { el.classList.add("rv"); el.style.transitionDelay = `${(i % 4) * 70}ms`; io.observe(el); });

  /* ------------------------------------------------------------------ the form */
  const form = $("#form"), msg = $("#msg"), btn = $("#sendbtn");
  document.addEventListener("click", (e) => {
    const a = e.target.closest("[data-door]");
    if (a) { const r = form.querySelector(`input[value="${a.dataset.door}"]`); if (r) r.checked = true; }
  });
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

  if (lang === "ar") setLang("ar");
})();
