# Arkan Labs website and film: the workflow

Status as of 4 December 2026. Nothing is pushed or deployed: that waits for the founders' go.

## 0. What is decided

| Area | Decision |
|---|---|
| Brand | The woven crescent (the Gather version) on obsidian black; ARKAN LABS in Michroma, on one line beside the mark. The name is never translated, on Arabic pages too. Reference: `brand/index.html`. |
| Mihak, Ameen AI | They have their own design references. On the Arkan site they appear only as members of the ecosystem, with their own pictures and links, never inside the Arkan logo or film. |
| Film | **The eclipse** (founders' choice, 6 Dec 2026): a logo intro. A total eclipse, only a ring of light round the dark disc; the light breaks the lower left edge; the shadow slides off and the logo's own crescent is revealed; the crescent glides to its place; ARKAN LABS is revealed by a sweep of light; it stops on the logo. It plays once: not a loop. The mark is never redrawn: the light reveals the brand's own files. (Thread, the earlier film, is retired.) |
| Film on the site | Delivered as on Mihak's site (every device its version, HEVC then H.264, starting with the page), but not a loop: it covers the front page's hero, plays each time the page opens and holds on its last frame, the logo. |
| The opening | As on Mihak's site: the film has the screen, only the bar (its own logo held back) and, once the logo stands, a cue over it. The first scroll, swipe, key or tap on the cue raises the logo to its place above the words and builds the words; at the top, a scroll up plays it back. Reduced motion, Save-Data or a link into the page: no opening, the still (the logo). |
| Headings | **Rise** (founders' choice, 4 Dec 2026, of three: current, rise, signal): a hairline draws under the heading, each line rises out of its own edge, one after another, and the hairline fades. The front page's headline after the opening's move; every other heading as it is reached. |
| Site | Five pages (below) in the brand's design, English and Arabic, on the existing Node server and Neon contact form. |

## 1. The film (tools/film)

| Step | What | Status |
|---|---|---|
| 1.1 | `intro.py` draws every frame: 8 s, played once; the last frame is the logo. The crescent is `brand/arkan-mark.png` (the logo's mark at twice its resolution), the words `brand/arkan-logo.png`, at the logo's own positions; the shadow is fit to the mark's own pixels (radius 0.77, centre 0.39 up and right at 35 degrees). | done |
| 1.2 | Two frames: **wide** 2880×1216 (the logo across half the width, which a 4:3 tablet still shows whole) and **tall** 1440×2560 (the logo across 72%, which a 19.5:9 phone still shows whole). | done |
| 1.3 | `encode-intro.sh MASTERS`: every version below. | done |

Draw: `python3 tools/film/intro.py MASTERS/wide --shape wide` and `python3 tools/film/intro.py MASTERS/tall --shape tall`, then `tools/film/encode-intro.sh MASTERS`.

### Delivery for every device (`public/film/`), as on Mihak's site

| File | For |
|---|---|
| `eclipse-wide-2880-intro` (`.hevc.mp4`, `.h264.mp4`) | Computers and tablets lying down whose screen has more than Full HD's pixels (a Retina Mac) |
| `eclipse-wide-1920-intro` | Other computers and tablets lying down |
| `eclipse-tall-1440-intro` | Anything upright with more than Full HD's pixels (a recent iPhone) |
| `eclipse-tall-1080-intro` | Other upright screens |
| `eclipse-wide-lite.mp4`, `eclipse-tall-lite.mp4` | iPhone or iPad in Low Power Mode, which refuses video: Safari plays an MP4 given as an image, once; then the still |
| `eclipse-wide`, `eclipse-tall` (`.avif`, `.webp`, `.jpg`) | The still (the logo): reduced motion, Save-Data, and anything that cannot play video |

The rules behind it (from Mihak's site, which tested them on real devices):

- **Sharp where the screen is**: a screen with more than Full HD's pixels on its long side takes the film drawn at its size; every other, Full HD.
- **HEVC first, H.264 second**, as two `<source>`s with exact `codecs`. **No AV1**: where the hardware has no AV1 decoder the browser decodes it in software, and the film lagged on Mihak.
- **muted, playsinline, autoplay, no sound track**; **BT.709 tagged, fast start**, a keyframe every 2 s.
- **Byte ranges**: Safari plays video only from a server that answers `Range` with `206 Partial Content` (`server.js` does).
- **Cached a year** and asked for by version (`?v=`): a new film takes a new `V` in `public/assets/film-early.js`.
- **The film plays only when seen**; **the frame follows the screen** (upright: tall); turning a phone shows the logo.
- **It starts with the page**: the script is written into the front page's `<head>`.

## 2. The website

### Pages and sections

| Page | Sections |
|---|---|
| **Home** `/` | The film with the headline (*Building the region's AI capabilities.*) · Why we exist · What we do (Ecosystem, How we build, Who we are) · The ecosystem (Mihak, Ameen AI) · How we build (4 steps) · What we stand on (4 rules) · Contact call |
| **About** `/about` | Arkān: the pillars · Mission and Vision · Our story · What we stand on · Our mark · Where we are (DIFC) and Careers · Contact call |
| **Ecosystem** `/ecosystem` | Mihak (built by Arkan Labs) · Ameen AI (in the ecosystem) · Open sites (government, financial services, health, energy: each seeking its founding partner) · Contact call |
| **Approach** `/approach` | Partner, build, prove, scale · What we stand on · Who we work with (public, private, what we bring) · Contact call |
| **Contact** `/contact` | Partner with us, Invest, Join the team (`?door=` preselects) · the form (stored in Neon, schema `arkan`) · DIFC, languages |
| 404 | A page of its own, not the front page |

### How it is made

- `tools/site/build.py` writes every page from one template (shared header, footer, film, language switch). Edit text there, then run it.
- `public/assets/ar.js`: the Arabic for every text (the build checks that none is missing). The brand name stays in Latin letters.
- `public/assets/site.css`: the design (obsidian, hairlines, Michroma labels, Inter Light text, IBM Plex Sans Arabic; right-to-left by logical properties).
- `public/assets/site.js`: language, menu, sections arriving, the form.
- `public/assets/film-early.js`: the film (written into the front page's head).
- `server.js`: pages without `.html`, byte ranges, a real 404, a year's cache for the film and images.

### Status

| Step | Status |
|---|---|
| 2.1 Pages and content (English and Arabic) | done; copy to be read by the founders |
| 2.2 Design, desktop and phone, LTR and RTL | done; checked at 1920, 1440, 1024, iPad portrait and landscape, iPhone 13, iPhone SE, a phone lying down |
| 2.3 Film in the hero | done: every version encoded; plays once and stops on the logo, checked on desktop and phone (Chrome), on a slow connection, after a reload; live on https://arkan-labs.onrender.com; Safari (HEVC) to be checked on real devices |
| 2.4 Contact form | unchanged from before (Neon); test on deploy |

## 3. Checks before going live

| Check | How |
|---|---|
| Every page, desktop and phone, English and Arabic | Playwright screenshots (done each round) |
| No horizontal scroll, no console errors | Playwright (done) |
| Film plays once and stops on the logo | Chrome (H.264), and on a real iPhone, iPad and Mac in Safari (HEVC) |
| Low Power Mode on iPhone | the light version plays as an image once, then the logo |
| Reduced motion, Save-Data | the still, nothing else downloads |
| `Range` answered with 206 on the live host | `curl -sI -H "Range: bytes=0-1" https://arkan-labs.onrender.com/film/eclipse-wide-1920-intro.h264.mp4` |
| Contact form stores a message | send one on the live site, read it in Neon (`arkan.contact_requests`) |
| Share card | the new `img/og.jpg` (logo on black) |

## 4. Going live (on the founders' go only)

1. Commit on `claude/sleepy-babbage-aocoaa` and push.
2. Render builds from the repository; `DATABASE_URL` stays set on Render only (never in the repository).
3. Run the checks in 3 on the live address.

## 5. Next, once the site is live

- Standalone versions of the eclipse intro (16:9 for presentations, 9:16 and 1:1 for social).
- Real photography or team section, once there is material: nothing invented in the meantime.
- News or insights, when there is something to publish.

## Open questions for the founders

- Read the copy, above all the new parts: *What we do*, *Our story*, *Our mark*, *Careers*.
- Is a team or leadership section wanted on About (names and photos needed)?
- A contact email to show besides the form?
