// The opening film (Thread): the hairline closes, the threads are laid, the crescent is built; then it rests in a
// seamless loop where a soft current breathes round the lit rim. Written into the front page's head (tools/site/build.py)
// so the film is asked for while the page is still arriving, as on Mihak's site.
//   - The frame follows the screen: wide (1920 x 810, the moon in the middle so the page can slide it beside the words)
//     for computers and tablets lying down, tall (1080 x 1920, the moon across the top) for anything upright.
//   - The format follows the browser: HEVC first (Safari on iPhone, iPad and Mac, and Chrome or Edge where the hardware
//     decodes it), then H.264 High 4.1 (everything else, always in hardware). No AV1: software decoding lags.
//   - The build plays once a visit; afterwards, and after a phone is turned, the loop plays straight away.
//   - Reduced motion or Save-Data: the still of the finished crescent, nothing else downloads.
//   - Low Power Mode on an iPhone or iPad refuses video: Safari then animates a light MP4 given as an image.
//   - Off screen or in a background tab, the film pauses.
(function () {
  if (window.arkanFilm) return;
  var DIR = "/film/", V = "1";
  var CODEC = { hevc: "hvc1.2.4.L120.B0", h264: "avc1.640029" };
  var url = function (f) { return DIR + f + "?v=" + V; };
  var shape = function () { return window.innerHeight > window.innerWidth ? "tall" : "wide"; };
  var quiet = function () {
    var c = navigator.connection;
    return !!(c && c.saveData) || window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  var seen = false;
  try { seen = sessionStorage.getItem("arkan-built") === "1"; } catch (e) { /* storage off */ }
  // The opening, as on Mihak's site: the film has the screen, the moon in the middle, nothing over it but the bar and
  // the cue. The first scroll, swipe or key down plays one move (site.js): the moon goes to its place beside or above
  // the words, and the words are built. Reduced motion, Save-Data, or a link into the page: no opening.
  var root = document.documentElement;
  if (quiet()) root.classList.add("quiet");
  else if (!location.hash || /^#(current|rise|signal)$/.test(location.hash)) {
    root.classList.add("opening");
    try { history.scrollRestoration = "manual"; } catch (e) { /* fine */ }
  }

  function video(name, loop) {
    var v = document.createElement("video");
    v.muted = true; v.defaultMuted = true; v.setAttribute("muted", "");
    v.playsInline = true; v.setAttribute("playsinline", ""); v.setAttribute("webkit-playsinline", "");
    v.disablePictureInPicture = true; v.setAttribute("aria-hidden", "true"); v.setAttribute("tabindex", "-1");
    v.loop = !!loop; v.preload = loop ? "metadata" : "auto";
    ["hevc", "h264"].forEach(function (k) {
      var s = document.createElement("source");
      s.src = url(name + "." + k + ".mp4"); s.type = 'video/mp4; codecs="' + CODEC[k] + '"'; v.appendChild(s);
    });
    return v;
  }
  function still(s, lite) {
    var p = document.createElement("picture");
    if (lite) { var m = document.createElement("source"); m.type = "video/mp4"; m.srcset = url("thread-" + s + "-lite.mp4"); p.appendChild(m); }
    [["avif", "image/avif"], ["webp", "image/webp"]].forEach(function (x) {
      var so = document.createElement("source"); so.type = x[1]; so.srcset = url("thread-" + s + "." + x[0]); p.appendChild(so);
    });
    var i = document.createElement("img"); i.alt = ""; i.src = url("thread-" + s + ".jpg"); i.decoding = "async"; p.appendChild(i);
    p.className = "still"; return p;
  }

  var box = document.createElement("div"); box.className = "filmbox";
  var cur = null;        // { s, build, loop, pic }
  var inView = true;

  function moving(v, cb) {
    var t0 = v.currentTime, n = 0;
    (function look() {
      if (v.currentTime > t0 + 0.04) return cb();
      if (++n < 240 && !v.paused) requestAnimationFrame(look);
    })();
  }
  function stuck(st) {
    // the browser would not play it: Safari animates the light loop as an image; others keep the still until a tap
    if (st.pic && st.pic.dataset.lite) return;
    var p = still(st.s, true); p.dataset.lite = "1"; p.classList.add("on");
    if (st.pic) box.replaceChild(p, st.pic); else box.appendChild(p);
    st.pic = p; place();
  }
  function start(s, skipBuild) {
    var st = { s: s, build: null, loop: null, pic: null };
    box.className = "filmbox " + s;
    while (box.firstChild) box.removeChild(box.firstChild);
    if (quiet()) { st.pic = still(s, false); st.pic.classList.add("on"); box.appendChild(st.pic); cur = st; place(); return; }
    st.pic = still(s, false); box.appendChild(st.pic);                 // under the film; shown if it cannot play
    st.loop = video("thread-" + s + "-loop", true); box.appendChild(st.loop);
    var loopOn = function () {
      st.loop.play().then(function () {
        moving(st.loop, function () { st.loop.classList.add("on"); if (st.build) st.build.classList.add("gone"); });
      }, function () { stuck(st); });
    };
    if (!skipBuild) {
      st.build = video("thread-" + s + "-build", false); box.appendChild(st.build);
      st.build.addEventListener("timeupdate", function () {
        // the loop is asked for once the build is well under way, so the two never compete at the start
        if (st.build.currentTime > 2 && st.loop.preload !== "auto") { st.loop.preload = "auto"; st.loop.load(); }
      });
      st.build.addEventListener("ended", function () {
        try { sessionStorage.setItem("arkan-built", "1"); } catch (e) { /* fine */ }
        loopOn();
      });
      st.build.play().then(function () { moving(st.build, function () { st.build.classList.add("on"); }); },
        function () { st.build.remove(); st.build = null; st.loop.preload = "auto"; loopOn(); });
    } else {
      st.loop.preload = "auto"; loopOn();
    }
    // a browser may refuse without saying so: nothing moving after 3 s counts as refused
    setTimeout(function () {
      var v = st.build && !st.build.ended ? st.build : st.loop;
      if (cur === st && inView && !document.hidden && (v.paused || v.currentTime < 0.05) && !(st.build && st.build.ended)) stuck(st);
    }, 3000);
    cur = st; place();
  }
  function active() { if (!cur) return null; return cur.build && !cur.build.ended && !cur.build.classList.contains("gone") ? cur.build : cur.loop; }
  function show() {
    var v = active(); if (!v) return;
    if (inView && !document.hidden) v.play().catch(function () { /* the still stays */ }); else v.pause();
  }
  // where the moon sits. The film's ground is pure black, like the page, so the frame can be set at any size and
  // place: the moon is sized to the screen and set beside the words (right of them; left in Arabic) on a wide screen,
  // and across the top, above the words, on an upright one.
  //   wide frame 1920 x 810: the moon (with its glow) is 0.69 of the frame's height, in the middle;
  //   tall frame 1080 x 1920: the moon is 0.86 of the frame's width, its centre 0.36 of the way down.
  function place() {
    if (!cur) return;
    var W = window.innerWidth, H = box.clientHeight || window.innerHeight, x, y, w, h;
    var rtl = document.documentElement.dir === "rtl";
    var words = document.querySelector(".htext"), kids = words ? words.children : [], lo = W, hi = 0, top = H;
    for (var k = 0; k < kids.length; k++) {
      var r = kids[k].getBoundingClientRect(); if (!r.width) continue;
      lo = Math.min(lo, r.left); hi = Math.max(hi, r.right); top = Math.min(top, r.top - (box.parentNode || box).getBoundingClientRect().top);   // the host: the frame itself may be scaled for the opening
    }
    if (cur.s === "wide") {
      // sized and centred to what the screen shows: on a phone lying down the hero runs below the screen
      var Hv = Math.min(H, window.innerHeight);
      var d = Math.min(0.62 * Hv, 0.37 * W), cx = (rtl ? 0.29 : 0.71) * W;
      // never on the words: beside them, with a margin, shrinking if the screen is too narrow
      if (hi > lo) {
        if (!rtl) { var left = hi + 40; d = Math.min(d, (W - 24 - left) / 0.95); cx = Math.max(cx, left + d / 2); }
        else { var right = lo - 40; d = Math.min(d, (right - 24) / 0.95); cx = Math.min(cx, right - d / 2); }
      }
      d = Math.max(d, 160);
      var cy = Math.max(Hv / 2, 64 + d / 2);
      h = d / 0.69; w = h * 1920 / 810; x = cx - w / 2; y = cy - h / 2;
    } else {
      // above the words: as large as the space between the bar and the words allows
      var room = (top < H ? top : 0.55 * H) - 72 - 28;
      var dt = Math.max(Math.min(0.86 * W, room), 140), cy = 72 + 10 + dt / 2;
      w = dt / 0.86; h = w * 1920 / 1080; x = W / 2 - w / 2; y = cy - 0.36 * h;
    }
    // the opening: the whole frame moved and scaled so the moon sits in the middle of the screen, larger; the move to
    // the words is this transform going to none (site.css), so the film never stops or jumps
    var fx = x + w / 2, fy = y + (cur.s === "wide" ? h / 2 : 0.36 * h), fd = cur.s === "wide" ? 0.69 * h : 0.86 * w;
    var Hs = Math.min(H, window.innerHeight);
    var d0 = cur.s === "wide" ? Math.min(0.74 * Hs, 0.56 * W) : Math.min(0.86 * W, 0.58 * Hs);
    var cy0 = Math.max(Hs / 2, 64 + d0 / 2);
    box.style.transition = "none";                 // a new size or place is taken at once; only the move itself glides
    box.style.transformOrigin = fx.toFixed(1) + "px " + fy.toFixed(1) + "px";
    box.style.setProperty("--open", "translate(" + (W / 2 - fx).toFixed(1) + "px, " + (cy0 - fy).toFixed(1) + "px) scale(" + (d0 / fd).toFixed(4) + ")");
    var els = box.querySelectorAll("video, img");
    for (var i = 0; i < els.length; i++) {
      var st = els[i].style;
      st.left = x.toFixed(1) + "px"; st.top = y.toFixed(1) + "px"; st.width = w.toFixed(1) + "px"; st.height = h.toFixed(1) + "px";
      st.right = "auto"; st.bottom = "auto"; st.objectFit = "fill";
    }
    void box.offsetWidth; box.style.transition = "";
  }
  var t = 0;
  function resized() {
    clearTimeout(t);
    t = setTimeout(function () { if (cur && shape() !== cur.s) start(shape(), true); else place(); }, 200);
  }
  ["pointerup", "touchend", "keydown"].forEach(function (e) {
    window.addEventListener(e, function () { var v = active(); if (v && v.paused && inView) v.play().then(function () { if (cur && cur.pic && cur.pic.dataset.lite) { cur.pic.classList.remove("on"); } v.classList.add("on"); }, function () {}); }, { passive: true });
  });
  window.arkanFilm = { place: place };

  start(shape(), seen);
  function attach() {
    var host = document.getElementById("film");
    if (!host) return false;
    host.appendChild(box);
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
