"""Arkan Labs website: writes the pages in public/ from one template, so every page shares the same header, footer,
film and language switch. Run: python3 tools/site/build.py

English is the page's own text; the Arabic for every data-i18n key is in public/assets/ar.js.
The brand name is never translated: ARKAN LABS (or Arkan Labs in running text) in both languages.
"""
import pathlib, html

ROOT = pathlib.Path(__file__).resolve().parents[2]
PUB = ROOT / "public"
V = "7"   # asset version: bump when site.css, site.js, ar.js or the film change (files are cached)


def t(key, text, tag="span", cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}"{attrs}>{html.escape(text, quote=False)}</{tag}>'


NAV = [("about", "/about", "About"), ("eco", "/ecosystem", "Ecosystem"), ("approach", "/approach", "Approach")]

MARK = '<img class="mk" src="/img/mark-128.webp" alt="" width="128" height="128">'


def header(page):
    links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if page == k else ""} data-i18n="nav.{k}">{label}</a>' for k, href, label in NAV)
    return f'''<header class="bar" id="bar">
  <div class="in">
    <a class="brand" href="/" aria-label="Arkan Labs, home">{MARK}<span class="word"><span class="wa">ARKAN</span><span class="wl">LABS</span></span></a>
    <nav class="links" id="links" aria-label="Main">
      {links}
      <button class="lang" id="lang" type="button" lang="ar">العربية</button>
      <a class="pill" href="/contact"{" aria-current=\"page\"" if page == "contact" else ""} data-i18n="nav.contact">Contact</a>
    </nav>
    <button class="menu" id="menu" type="button" aria-expanded="false" aria-controls="links" aria-label="Menu"><span></span></button>
  </div>
</header>'''


FOOTER = f'''<footer class="foot">
  <div class="in">
    <div class="ftop">
      <div class="fbrand">
        <a class="brand" href="/">{MARK}<span class="word"><span class="wa">ARKAN</span><span class="wl">LABS</span></span></a>
        {t("ft.line", "Building the region's AI capabilities.", "p")}
      </div>
      <div class="fcols">
        <div>{t("ft.co", "Company", "small")}<a href="/about" data-i18n="nav.about">About</a><a href="/approach" data-i18n="nav.approach">Approach</a><a href="/contact?door=join" data-i18n="ft.join">Careers</a></div>
        <div>{t("ft.eco", "Ecosystem", "small")}<a href="/ecosystem#mihak">Mihak</a><a href="/ecosystem#ameen">Ameen AI</a><a href="/ecosystem#open" data-i18n="ft.open">Open sites</a></div>
        <div>{t("ft.ct", "Contact", "small")}<a href="/contact?door=partner" data-i18n="ct.d1">Partner with us</a><a href="/contact?door=invest" data-i18n="ct.d2">Invest</a><a href="/contact?door=join" data-i18n="ct.d3">Join the team</a></div>
      </div>
    </div>
    <div class="legal">{t("ft.legal", "© 2026 Arkan Labs · Dubai International Financial Centre")}<span class="hair" aria-hidden="true"></span></div>
  </div>
</footer>'''


def page(name, title, desc, body, film=False):
    film_head = ""
    if film:
        film_head = (PUB / "assets" / "film-early.js").read_text()
        film_head = f"<script>{film_head}</script>\n"
    return f'''<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{film_head}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="/img/og.jpg">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="/img/icon-64.png" type="image/png">
<link rel="apple-touch-icon" href="/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Michroma&family=Inter:wght@300;400;500&family=IBM+Plex+Sans+Arabic:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={V}">
</head>
<body class="p-{name}">
<a class="skip" href="#main" data-i18n="skip">Skip to content</a>
{header(name)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="/assets/ar.js?v={V}" defer></script>
<script src="/assets/site.js?v={V}" defer></script>
</body>
</html>
'''


def label(key, text):
    return f'<span class="label">{t(key, text)}</span>'


def head(prefix, chip, h, p=None, cls=""):
    out = f'<header class="head {cls}">{label(prefix + ".chip", chip)}{t(prefix + ".h", h, "h2")}'
    if p:
        out += t(prefix + ".p", p, "p")
    return out + "</header>"


def pagehero(prefix, chip, h, p, extra=""):
    return f'''<section class="phero">
  <div class="in">
    <div class="ptext">{label(prefix + ".chip", chip)}{t(prefix + ".h", h, "h1")}{t(prefix + ".p", p, "p", "lead")}{extra}</div>
    <div class="pmark" aria-hidden="true"><img src="/img/crescent-640.webp" alt="" width="640" height="640"></div>
  </div>
</section>'''


STEPS = [("Partner", "An institution brings a problem it has today, and the people who know it best."),
         ("Build", "We build with those people, under their law, in Arabic and English, on their real records."),
         ("Prove", "It runs on live work and is measured against the partner's own results, not a demonstration."),
         ("Scale", "Once proven, it is opened to institutions across the UAE and the GCC.")]


def steps():
    li = "".join(f'<li><span class="node">0{i}</span>{t(f"ap.{i}.h", h, "h3")}{t(f"ap.{i}.p", p, "p")}</li>' for i, (h, p) in enumerate(STEPS, 1))
    return f'<ol class="steps"><span class="line" aria-hidden="true"></span>{li}</ol>'


RULES = [("Built in the region", "Hosted, governed and run where the partner's rules require. Its records stay under its control."),
         ("Arabic and English, from the first line", "Both languages are designed in from the start, not translated at the end."),
         ("Every answer shows its proof", "A finding comes with the evidence behind it, so anyone who answers for it can check it."),
         ("People decide", "Our systems read, check and work things out. The institution's own people make the call.")]


def rules():
    return '<div class="rules">' + "".join(
        f'<div class="rule"><span class="num">0{i}</span>{t(f"pr.{i}.h", h, "h3")}{t(f"pr.{i}.p", p, "p")}</div>' for i, (h, p) in enumerate(RULES, 1)) + "</div>"


def product(key, name, arname, img, alt, badge, line, p, pts, href, go, full=True):
    pts_html = "".join(t(f"eco.{key}.{i}", x, "li") for i, x in enumerate(pts, 1)) if full else ""
    return f'''<article class="prod" id="{key}">
  <div class="pic"><img src="/img/{img}" alt="{html.escape(alt)}" loading="lazy" width="1200" height="750"></div>
  <div class="body">
    <div class="name"><h3>{name}</h3><span lang="ar" class="arn">{arname}</span></div>
    {t(f"eco.{key}.badge", badge, "span", "badge")}
    {t(f"eco.{key}.line", line, "p", "line")}
    {t(f"eco.{key}.p", p, "p") if full else ""}
    {f'<ul class="pts">{pts_html}</ul>' if full else ""}
    <a class="go" href="{href}" target="_blank" rel="noopener">{t(f"eco.{key}.go", go)} <span aria-hidden="true" class="arr">↗</span></a>
  </div>
</article>'''


MIHAK = dict(key="mihak", name="Mihak", arname="مِحَك", img="mihak.webp", alt="Mihak's seal around a contractor bill, every line checked",
             badge="Built by Arkan Labs", line="Contractor bills, checked before they are paid.",
             p="Mihak checks every contractor's bill against the contract, against what was measured on site, and works every figure out again. Each finding shows its proof; the organisation's own reviewer decides.",
             pts=["Two audits and a recalculation", "Every finding with its proof", "For whoever pays contractors, public or private"],
             href="https://mihak-uae.onrender.com", go="Visit Mihak")
AMEEN = dict(key="ameen", name="Ameen AI", arname="أمين", img="ameen.webp", alt="Ameen AI's scales",
             badge="In the Arkan ecosystem", line="Case intelligence for litigation.",
             p="Ameen AI reads the whole record of a case and turns it into what counsel works from: the chronology, who dealt with whom, and the contradictions that matter, ranked by materiality. For litigation teams and funders across the UAE and the GCC.",
             pts=["The contradictions across the record", "A chronology kept current as disclosure arrives", "Each finding read against the law it engages"],
             href="https://ameen-ae.com", go="Visit Ameen AI")

CTA = f'''<section class="cta">
  <div class="in">
    <div class="ring" aria-hidden="true"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" pathLength="1"/></svg></div>
    {t("cta.h", "Bring us the problem that matters most.", "h2")}
    {t("cta.p", "A few lines are enough. We read every message, in Arabic or English.", "p")}
    <div class="row"><a class="pill lg" href="/contact" data-i18n="cta.go">Start a conversation</a></div>
  </div>
</section>'''

# ------------------------------------------------------------------------------------------------ home
HOME = f'''<section class="hero" id="top" aria-label="Arkan Labs">
  <div class="film" id="film" aria-hidden="true"></div>
  <div class="shade" aria-hidden="true"></div>
  <div class="in htext">
    {t("hero.h", "Building the region's AI capabilities.", "h1")}
    {t("hero.p", "Made here, with the institutions that run the region. Proven in their real work, then opened to everyone who needs them.", "p", "lead")}
    <div class="row"><a class="pill lg" href="/contact" data-i18n="hero.cta">Start a conversation</a><a class="ghost lg" href="/ecosystem" data-i18n="hero.more">See what we build</a></div>
  </div>
  <a class="cue" href="#why" aria-label="Scroll"><span></span></a>
</section>

<section class="sec why" id="why">
  <div class="in split">
    {label("why.chip", "Why we exist")}
    <div>{t("why.h", "Capability is built, not imported.", "h2", "big")}
    {t("why.p", "The region's hardest work, in ministries, regulators and the companies that build it, needs systems that read Arabic and English, follow its law, and are trusted by the people who answer for the result.", "p", "lead")}</div>
  </div>
</section>

<section class="sec">
  <div class="in">
    {head("do", "What we do", "One house for the region's AI capabilities.", "Each capability is built with the institution that uses it, proven in its own work, and keeps its own name. Arkan Labs builds, partners and runs them.")}
    <div class="tri">
      <a class="tile" href="/ecosystem"><span class="num">01</span>{t("do.1.h", "The ecosystem", "h3")}{t("do.1.p", "Mihak and Ameen AI stand today. More are rising, each waiting for its founding partner.", "p")}<span class="more" data-i18n="do.go">Read more</span></a>
      <a class="tile" href="/approach"><span class="num">02</span>{t("do.2.h", "How we build", "h3")}{t("do.2.p", "One partner and one real problem. Built with its people, proven on live work, then opened to the region.", "p")}<span class="more" data-i18n="do.go">Read more</span></a>
      <a class="tile" href="/about"><span class="num">03</span>{t("do.3.h", "Who we are", "h3")}{t("do.3.p", "A company in the Dubai International Financial Centre, named for the pillars a thing stands on.", "p")}<span class="more" data-i18n="do.go">Read more</span></a>
    </div>
  </div>
</section>

<section class="sec deep">
  <div class="in">
    {head("eco", "The ecosystem", "Two capabilities stand. More are rising.")}
    <div class="prods">{product(**MIHAK, full=False)}{product(**AMEEN, full=False)}</div>
  </div>
</section>

<section class="sec">
  <div class="in">
    {head("ap", "How we build", "Every capability starts with one partner and one real problem.")}
    {steps()}
  </div>
</section>

<section class="sec deep">
  <div class="in">
    {head("pr", "What we stand on", "Four rules under everything we build.")}
    {rules()}
  </div>
</section>
{CTA}'''

# ------------------------------------------------------------------------------------------------ about
ABOUT = pagehero("abh", "About Arkan Labs", "Arkān: the pillars.",
                 "In Arabic, the arkān of a thing are what it stands on: take one away and it falls. We chose the name as a standard to hold ourselves to. Everything we build should become one of those, a system an institution can no longer imagine working without.") + f'''
<section class="sec">
  <div class="in mv">
    <div class="mvc">{label("ab.m", "Mission")}{t("ab.m.p", "We build AI capabilities with the institutions that run the region: made here, proven in real work, then opened to everyone who needs them.", "p", "big")}</div>
    <div class="mvc">{label("ab.v", "Vision")}{t("ab.v.p", "A region that builds its own intelligence.", "p", "big")}</div>
  </div>
</section>

<section class="sec deep">
  <div class="in split">
    {label("st.chip", "Our story")}
    <div>{t("st.h", "Capability is built, not imported.", "h2", "big")}
    {t("st.p1", "The region's institutions carry some of its hardest work: large contracts, cases that run for years, records in two languages and under the region's own law. The tools to help were mostly made somewhere else, for someone else's work.", "p", "lead")}
    {t("st.p2", "Arkan Labs was founded to build them here instead, with the people who do the work, on their real records, and to stay with each capability long after it goes live.", "p", "lead")}</div>
  </div>
</section>

<section class="sec">
  <div class="in">
    {head("pr", "What we stand on", "Four rules under everything we build.", "They are the same under every capability, and they are why an institution can put its name to the result.")}
    {rules()}
  </div>
</section>

<section class="sec deep">
  <div class="in markstory">
    <div class="pic" aria-hidden="true"><img src="/img/crescent-640.webp" alt="" width="640" height="640" loading="lazy"></div>
    <div>
      {label("mk.chip", "Our mark")}
      {t("mk.h", "Many strands, woven into one.", "h2")}
      {t("mk.p", "Our mark is a moon woven from strands of light. The strands are the capabilities, woven into one. The crescent is the region's own sign. Where the light ends, the weave draws together into a single precise line.", "p", "lead")}
    </div>
  </div>
</section>

<section class="sec">
  <div class="in two">
    <div class="panel">{label("wh.chip", "Where we are")}{t("wh.h", "Dubai International Financial Centre.", "h3")}{t("wh.p", "Based in the DIFC. Working across the UAE and the GCC, in Arabic and English.", "p")}</div>
    <div class="panel">{label("jn.chip", "Careers")}{t("jn.h", "Build the region's capabilities with us.", "h3")}{t("jn.p", "We look for engineers, designers and specialists who want their work to run in production, under real law, for institutions that answer for the result.", "p")}<a class="go" href="/contact?door=join"><span data-i18n="jn.go">Tell us about yourself</span> <span aria-hidden="true" class="arr">→</span></a></div>
  </div>
</section>
{CTA}'''

# ------------------------------------------------------------------------------------------------ ecosystem
SITES = ["Government services", "Financial services", "Health", "Energy and utilities"]
ECO = pagehero("ech", "The ecosystem", "Two capabilities stand. More are rising.",
               "Arkan Labs brings the region's AI capabilities into one house. Each is built with the institutions that use it, proven in their own work, and keeps its own name.") + f'''
<section class="sec">
  <div class="in prods full">{product(**MIHAK)}{product(**AMEEN)}</div>
</section>

<section class="sec deep" id="open">
  <div class="in">
    {head("open", "Open sites", "Where the next pillars will stand.", "Each waits for the institution that will raise it with us, and be the first to use it.")}
    <div class="sites">{"".join(f'<div class="site"><span class="arc" aria-hidden="true"></span>{t(f"open.{i}", s, "b")}{t("open.seek", "Seeking its founding partner")}</div>' for i, s in enumerate(SITES, 1))}</div>
    <div class="row"><a class="pill" href="/contact?door=partner" data-i18n="open.go">Raise the next pillar with us</a></div>
  </div>
</section>
{CTA}'''

# ------------------------------------------------------------------------------------------------ approach
APPROACH = pagehero("aph", "How we build", "Every capability starts with one partner and one real problem.",
                    "Nothing is built on speculation. A capability earns its place in one institution's work before it is offered to anyone else.") + f'''
<section class="sec">
  <div class="in">
    {head("ap4", "The four steps", "Partner, build, prove, scale.")}
    {steps()}
  </div>
</section>

<section class="sec deep">
  <div class="in">
    {head("pr", "What we stand on", "Four rules under everything we build.", "They are the same under every capability, and they are why an institution can put its name to the result.")}
    {rules()}
  </div>
</section>

<section class="sec">
  <div class="in">
    {head("pa", "Who we work with", "The institutions that run the region, public and private.", "Both sides share the same problems: too much to read, too much to check, too few hands.")}
    <div class="two">
      <div class="panel">{t("pa.1.h", "Public sector", "h3")}{t("pa.1.p", "Ministries, authorities, regulators and government companies.", "p", "who")}<div class="k">{t("pa.bring", "What you bring", "small")}{t("pa.1.b", "A problem your teams carry today, the people who know it, and access to the real work.", "p")}</div></div>
      <div class="panel">{t("pa.2.h", "Private sector", "h3")}{t("pa.2.p", "Banks and insurers, developers and contractors, law firms, operators and the region's large enterprises.", "p", "who")}<div class="k">{t("pa.bring", "What you bring", "small")}{t("pa.2.b", "A problem that costs you today, its owner, and the will to see it solved for others too.", "p")}</div></div>
    </div>
    <div class="we">{t("pa.we", "What we bring", "small")}{t("pa.we.p", "The engineering team, the product, and the commitment to run it in production, not to hand over a report.", "p")}</div>
  </div>
</section>
{CTA}'''

# ------------------------------------------------------------------------------------------------ contact
CONTACT = f'''<section class="phero contact">
  <div class="in cgrid">
    <div class="ptext">
      {label("ct.chip", "Contact")}
      {t("ct.h", "Bring us the problem that matters most.", "h1")}
      {t("ct.p", "A few lines are enough. We read every message, in Arabic or English.", "p", "lead")}
      <dl class="facts">
        <div>{t("ct.w", "Where", "dt")}{t("ct.w.p", "Dubai International Financial Centre, Dubai", "dd")}</div>
        <div>{t("ct.l", "Languages", "dt")}{t("ct.l.p", "Arabic and English", "dd")}</div>
      </dl>
    </div>
    <form class="form" id="form" novalidate>
      <fieldset class="doors">
        <legend data-i18n="ct.door">I would like to</legend>
        <label><input type="radio" name="door" value="partner" checked><span data-i18n="ct.d1">Partner with us</span></label>
        <label><input type="radio" name="door" value="invest"><span data-i18n="ct.d2">Invest</span></label>
        <label><input type="radio" name="door" value="join"><span data-i18n="ct.d3">Join the team</span></label>
      </fieldset>
      <div class="grid">
        <label><span data-i18n="ct.name">Your name</span><input name="name" autocomplete="name" required></label>
        <label><span data-i18n="ct.org">Organisation</span><input name="organisation" autocomplete="organization"></label>
        <label><span data-i18n="ct.role">Role</span><input name="role" autocomplete="organization-title"></label>
        <label><span data-i18n="ct.email">Email</span><input name="email" type="email" autocomplete="email" required></label>
      </div>
      <label><span data-i18n="ct.msg">The problem, in a few lines</span><textarea name="message" rows="6" required></textarea></label>
      <label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
      <div class="send"><button class="pill lg" type="submit" id="sendbtn" data-i18n="ct.send">Send</button><p class="msg" id="msg" role="status" aria-live="polite"></p></div>
    </form>
  </div>
</section>'''

NOTFOUND = f'''<section class="phero nf">
  <div class="in">
    <div class="ptext">{label("nf.chip", "404")}{t("nf.h", "This page does not stand here.", "h1")}{t("nf.p", "The address may have changed. Everything we build starts from the front page.", "p", "lead")}<div class="row"><a class="pill lg" href="/" data-i18n="nf.go">Back to the front page</a></div></div>
    <div class="pmark" aria-hidden="true"><img src="/img/crescent-640.webp" alt="" width="640" height="640"></div>
  </div>
</section>'''

PAGES = [
    ("index", "home", "Arkan Labs · Building the region's AI capabilities",
     "Arkan Labs builds the region's AI capabilities with the institutions that run it: made here, proven in real work, then opened to everyone who needs them.", HOME, True),
    ("about", "about", "About · Arkan Labs", "Arkān: the pillars. Our mission, our vision, what we stand on, and where we are.", ABOUT, False),
    ("ecosystem", "eco", "Ecosystem · Arkan Labs", "Mihak and Ameen AI stand today. More capabilities are rising, each waiting for its founding partner.", ECO, False),
    ("approach", "approach", "How we build · Arkan Labs", "Every capability starts with one partner and one real problem: partner, build, prove, scale.", APPROACH, False),
    ("404", "nf", "Not found · Arkan Labs", "This page does not exist.", NOTFOUND, False),
    ("contact", "contact", "Contact · Arkan Labs", "Bring us the problem that matters most. Partner with us, invest, or join the team.", CONTACT, False),
]

if __name__ == "__main__":
    for fn, key, title, desc, body, film in PAGES:
        (PUB / f"{fn}.html").write_text(page(key, title, desc, body, film))
        print("wrote", fn)
