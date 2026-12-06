// The opening film, delivered as on Mihak's site, but not a loop: an eclipse rises into the crescent and resolves into
// the logo (tools/film/intro.py), plays once and stops on the logo, its last frame. Written into the front page's head
// (tools/site/build.py), so the film is asked for while the page is still arriving.
//   - The frame follows the screen: wide (2.37:1) for computers and tablets lying down, tall (9:16) for anything
//     upright. The page covers the hero with it; the logo stays inside the part every screen keeps.
//   - The size follows the screen: a screen with more than Full HD's pixels on its long side (a Retina Mac, a recent
//     iPhone) takes the film drawn at its size (2880 x 1216, 1440 x 2560); every other, Full HD (1920 x 810, 1080 x 1920).
//   - The format follows the browser: HEVC first (Safari on iPhone, iPad and Mac, and Chrome or Edge where the hardware
//     decodes it), then H.264 (everything else, always in hardware). No AV1: software decoding lags.
//   - It plays each time the front page opens and holds on its last frame, the logo; a turned phone shows the logo.
//   - Reduced motion or Save-Data: the still (the logo), nothing else downloads.
//   - Low Power Mode on an iPhone or iPad refuses video: Safari then plays a light MP4 given as an image, once (then
//     the still: an image would loop).
//   - Off screen or in a background tab, the film pauses.
(function () {
  if (window.arkanFilm) return;
  var DIR = "/film/", V = "4";
  // each file's codecs, as the encoder wrote them (ffprobe): HEVC Main10, then H.264 High
  var FILES = {
    wide: { hd: { name: "eclipse-wide-1920", hevc: "hvc1.2.4.L120.B0", h264: "avc1.640029" },
            sharp: { name: "eclipse-wide-2880", hevc: "hvc1.2.4.L150.B0", h264: "avc1.640033" } },
    tall: { hd: { name: "eclipse-tall-1080", hevc: "hvc1.2.4.L120.B0", h264: "avc1.640029" },
            sharp: { name: "eclipse-tall-1440", hevc: "hvc1.2.4.L150.B0", h264: "avc1.640033" } }
  };
  var url = function (f) { return DIR + f + "?v=" + V; };
  var shape = function () { return window.innerHeight > window.innerWidth ? "tall" : "wide"; };
  var sharp = function () { var r = window.devicePixelRatio || 1, s = window.screen || {}; return Math.max(s.width || 0, s.height || 0) * r > 2000; };
  var quiet = function () {
    var c = navigator.connection;
    return !!(c && c.saveData) || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  // the film plays every time the front page opens (it is the opening); a link into the page (no opening) and a turned
  // phone show the logo
  var seen = !!location.hash;
  // The opening: the film has the screen, nothing over it but the bar and, once the logo stands, the cue. The first
  // scroll, swipe, key or tap on the cue (site.js) moves the logo up to its place and builds the words under it.
  // Reduced motion, Save-Data, or a link into the page: no opening.
  var root = document.documentElement;
  if (quiet()) root.classList.add("quiet");
  else if (!location.hash) {
    root.classList.add("opening");
    root.style.setProperty("--cue", "6.6s");
    try { history.scrollRestoration = "manual"; } catch (e) { /* fine */ }
  }

  function video(file, codecs) {
    var v = document.createElement("video");
    v.muted = true; v.defaultMuted = true; v.setAttribute("muted", "");
    v.playsInline = true; v.setAttribute("playsinline", ""); v.setAttribute("webkit-playsinline", "");
    v.disablePictureInPicture = true; v.setAttribute("aria-hidden", "true"); v.setAttribute("tabindex", "-1");
    v.loop = false; v.preload = "auto";
    v.autoplay = true; v.setAttribute("autoplay", "");   // as on Mihak: the browser starts it once it is in the page
    ["hevc", "h264"].forEach(function (k) {
      var s = document.createElement("source");
      s.src = url(file + "." + k + ".mp4"); s.type = 'video/mp4; codecs="' + codecs[k] + '"'; v.appendChild(s);
    });
    return v;
  }
  function still(s, lite) {
    var p = document.createElement("picture");
    if (lite) { var m = document.createElement("source"); m.type = "video/mp4"; m.srcset = url("eclipse-" + s + "-lite.mp4"); p.appendChild(m); }
    [["avif", "image/avif"], ["webp", "image/webp"]].forEach(function (x) {
      var so = document.createElement("source"); so.type = x[1]; so.srcset = url("eclipse-" + s + "." + x[0]); p.appendChild(so);
    });
    var i = document.createElement("img"); i.alt = ""; i.src = url("eclipse-" + s + ".jpg"); i.decoding = "async"; p.appendChild(i);
    p.className = "still"; return p;
  }

  var box = document.createElement("div"); box.className = "filmbox";
  var cur = null;        // { s, intro, pic }
  var inView = true;

  // cb once the video's time moves, however long it takes to start (a phone on a slow connection)
  function moving(v, cb) {
    var t0 = v.currentTime, done = false;
    var go = function () { if (done || v.currentTime <= t0 + 0.04) return; done = true; v.removeEventListener("timeupdate", go); cb(); };
    v.addEventListener("timeupdate", go);
    (function look() { if (done) return; go(); if (!done) requestAnimationFrame(look); })();
  }
  // the logo: the film's last frame, as a still
  function rest(st) {
    if (st.pic.dataset.lite) { var p = still(st.s, false); box.replaceChild(p, st.pic); st.pic = p; }
    st.pic.classList.add("on");
  }
  // a video that does play after all takes over from the light version
  function shown(st) { st.intro.classList.add("on"); if (st.pic.dataset.lite) st.pic.classList.remove("on"); }
  function stuck(st) {
    // the browser would not play it: Safari plays the light version as an image, once, then the logo; other browsers
    // keep the logo until a tap
    if (st.pic.dataset.lite || st.done) return;
    var p = still(st.s, true); p.dataset.lite = "1"; p.classList.add("on");
    box.replaceChild(p, st.pic); st.pic = p;
    setTimeout(function () { if (cur === st && st.pic === p && !st.intro.classList.contains("on")) rest(st); }, 8300);
  }
  function start(s, skip) {
    var f = FILES[s][sharp() ? "sharp" : "hd"];
    var st = { s: s, intro: null, pic: null, done: false };
    box.className = "filmbox " + s;
    while (box.firstChild) box.removeChild(box.firstChild);
    st.pic = still(s, false); box.appendChild(st.pic);
    cur = st;
    if (quiet() || skip) { rest(st); place(); st.kick = function () {}; return; }
    st.intro = video(f.name + "-intro", f); box.appendChild(st.intro);
    st.intro.addEventListener("ended", function () { st.done = true; rest(st); });   // it stops on the logo
    moving(st.intro, function () { shown(st); });
    // asked to play only once it is in the page (Safari on an iPhone refuses a video that is not); refused (Low Power
    // Mode): the light version, until a tap
    st.kick = function () { if (!st.done) st.intro.play().catch(function () { stuck(st); }); };
    // a browser may refuse without saying so: a video with its data in hand that still does not move after 8 s
    setTimeout(function () {
      var v = st.intro;
      if (cur === st && inView && !document.hidden && !st.done && v.readyState >= 3 && (v.paused || v.currentTime < 0.05)) stuck(st);
    }, 8000);
    place();
    if (box.isConnected) st.kick();
  }
  function active() { return cur && cur.intro && !cur.done ? cur.intro : null; }
  function show() {
    var v = active(); if (!v) return;
    if (inView && !document.hidden) v.play().catch(function () { /* the still stays */ }); else v.pause();
  }
  // where the logo rests once the words are built: the film covers the hero with the logo in its middle; the frame is
  // then scaled about the middle and raised so the logo sits between the bar and the words, never on them
  var FRAME = { wide: { w: 2880, h: 1216, lw: 0.50, lh: 0.1065 }, tall: { w: 1440, h: 2560, lw: 0.72, lh: 0.1534 } };
  function place() {
    if (!cur) return;
    var host = box.parentNode; if (!host) return;
    var W = host.clientWidth || window.innerWidth, H = host.clientHeight || window.innerHeight, F = FRAME[cur.s];
    var c = Math.max(W / F.w, H / F.h), lw = F.lw * F.w * c, lh = F.lh * F.w * c * 1.15;
    var words = document.querySelector(".htext"), top = H;
    if (words) {
      var hr = host.getBoundingClientRect(), kids = words.children;
      for (var k = 0; k < kids.length; k++) { var r = kids[k].getBoundingClientRect(); if (r.height) top = Math.min(top, r.top - hr.top); }
    }
    var a0 = 72 + 16, a1 = Math.max(a0 + 80, top - 32), room = a1 - a0;
    var s = Math.min(cur.s === "wide" ? 0.82 : 1, (0.78 * room) / lh, (0.86 * W) / lw);
    var dy = (a0 + a1) / 2 - H / 2;
    box.style.setProperty("--rest", "translate3d(0," + dy.toFixed(1) + "px,0) scale(" + s.toFixed(4) + ")");
  }
  var t = 0;
  function resized() {
    clearTimeout(t);
    t = setTimeout(function () { if (cur && shape() !== cur.s) start(shape(), true); else place(); }, 200);
  }
  ["pointerup", "touchend", "keydown"].forEach(function (e) {
    window.addEventListener(e, function () { var v = active(); if (v && v.paused && inView) v.play().then(function () { moving(v, function () { if (cur && cur.intro === v) shown(cur); }); }, function () {}); }, { passive: true });
  });
  window.arkanFilm = { place: place };

  start(shape(), seen);
  function attach() {
    var host = document.getElementById("film");
    if (!host) return false;
    host.appendChild(box);
    if (cur && cur.kick) cur.kick();
    if ("IntersectionObserver" in window) new IntersectionObserver(function (e) { inView = e[0].isIntersecting; show(); }).observe(host);
    document.addEventListener("visibilitychange", show);
    window.addEventListener("resize", resized); window.addEventListener("orientationchange", resized);
    new MutationObserver(function () { setTimeout(place, 30); }).observe(document.documentElement, { attributes: true, attributeFilter: ["dir", "lang"] });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
    window.addEventListener("load", place);
    place();
    return true;
  }
  if (!attach()) {
    var mo = new MutationObserver(function () { if (attach()) mo.disconnect(); });
    mo.observe(document.documentElement, { childList: true, subtree: true });
  }
})();
