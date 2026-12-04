# Arkan Labs website and film: the workflow

Status as of 4 December 2026. Nothing is pushed or deployed: that waits for the founders' go.

## 0. What is decided

| Area | Decision |
|---|---|
| Brand | The woven crescent (the Gather version) on obsidian black; ARKAN LABS in Michroma, on one line beside the mark. The name is never translated, on Arabic pages too. Reference: `brand/index.html`. |
| Mihak, Ameen AI | They have their own design references. On the Arkan site they appear only as members of the ecosystem, with their own pictures and links, never inside the Arkan logo or film. |
| Film | **Thread**: the hairline closes the circle, the nine rim threads are laid one after another, then the face is filled ring by ring. It builds in order and in place; the black middle of the crescent is never lit. |
| Film on the site | As on Mihak's site: it opens the front page full screen and starts with the page. It plays the build once a visit, then rests in a seamless loop (a soft current breathing once round the lit rim). |
| The opening | As on Mihak's site: the film has the screen, the moon large in the middle, only the bar and a cue over it. The first scroll, swipe, key or tap on the cue glides the moon to its place (beside the words on a computer, above them on a phone) and builds the words; at the top, a scroll up plays it back. Reduced motion or a link into the page: no opening. |
| Headings | **Rise** (founders' choice, 4 Dec 2026, of three: current, rise, signal): a hairline draws under the heading, each line rises out of its own edge, one after another, and the hairline fades. The front page's headline after the opening's move; every other heading as it is reached. |
| Site | Five pages (below) in the brand's design, English and Arabic, on the existing Node server and Neon contact form. |
| Layout | **The thread** (4 Dec 2026, replacing the template sections): every page reads as one line down the side. Each chapter hangs on it with a lit node and a small spaced label; the line lights as far as the reader has come. Products are full-width pillars with their picture melting into the black; the open sites rise as posts; the four steps light one after another along a line; the rules are numbered tenets. Inner pages open with a large crescent at the far side. Each section appears on one page only. |
| Colour of the site | **Deep navy with blue undertones** (#070C1D, as on Mihak's site, founders, 4 Dec 2026: pure black was "too black"), with soft blue lights behind the chapters. The film's black blends into the navy; its threads are unchanged. |
| Mihak on the site | **Mihak's own logo**, the seal with the tick (from the Mihak project, `server/static/seal-night.svg`), glowing; not a picture of a bill. |

## 1. The film (tools/film)

| Step | What | Status |
|---|---|---|
| 1.1 | Scene: `filmhero.py` (Blender 5.3, Cycles). All light lives in the shader, in polar coordinates round the moon's centre, so every sweep is smooth and exact. | done |
| 1.2 | Two parts: **build** (210 frames, 7 s) and **loop** (240 frames, 8 s, driven by the frame number so frame 241 is frame 1: no seam). The build's last frame is the loop's first. | done |
| 1.3 | Two frames: **wide** (master 2880×1216 → 1920×810) and **tall** (master 1620×2880 → 1080×1920). Rendered at 1.5× and scaled down (Lanczos) for clean thin strands; 32 samples; no denoiser (it smears hairlines). | done |
| 1.4 | Glow: `bloom.py` on every frame (blue highlights only). | done |
| 1.5 | Encode: `encode.sh` (below). Checked: the codec labels the page announces match the files; build end = loop start; the loop closes on itself. | done |

Render: `tools/film/render.sh`, then `tools/film/encode.sh MASTERS public/film`.

### Delivery for every device (`public/film/`)

| File | For |
|---|---|
| `thread-wide-build`, `thread-wide-loop` (`.hevc.mp4`, `.h264.mp4`) | Computers and tablets lying down: 1920×810, the moon in the middle of a wide frame |
| `thread-tall-build`, `thread-tall-loop` (`.hevc.mp4`, `.h264.mp4`) | Anything upright (phones, tablets standing): 1080×1920, the moon across the top |
| `thread-wide-lite.mp4`, `thread-tall-lite.mp4` | iPhone or iPad in Low Power Mode, which refuses video: Safari animates an MP4 given as an image |
| `thread-wide`, `thread-tall` (`.avif`, `.webp`, `.jpg`) | The still (finished crescent): reduced motion, Save-Data, and anything that cannot play video |

The rules behind it (from Mihak's site, which tested them on real devices, and current guidance):

- **Full HD at most**: the guidance for a full-screen looping video. No 4K.
- **HEVC first, H.264 second**, as two `<source>`s with exact `codecs`: Safari (iPhone, iPad, Mac) and hardware-HEVC Chrome or Edge take HEVC (smaller, 10-bit, no banding in the glow); every other browser takes H.264 High 4.1 within 3 Mbit/s, which every device decodes in hardware. **No AV1**: where the hardware has no AV1 decoder the browser decodes it in software, and the film lagged on Mihak.
- **muted, playsinline, autoplay, no sound track**: what every mobile browser requires before it will start a video by itself.
- **BT.709 tagged, fast start** (the index at the front), keyframe every 2 s.
- **Byte ranges**: Safari plays video only from a server that answers `Range` requests with `206 Partial Content`. The old server did not; `server.js` now does.
- **Cached a year** and asked for by version (`?v=`): a new film takes a new `V` in `public/assets/film-early.js`.
- **The film plays only when seen**: off screen or in a background tab it pauses.
- **The frame follows the screen**, not a guess about the device: upright screen → tall, otherwise wide. Turning a phone switches to the other frame and goes straight to the loop.
- **Preview**: `tools/site/preview.py OUT` makes a copy that runs from any folder (the shared preview page). It leaves out AVIF, which that host cannot review; the real site keeps it.
- **Placement**: the film's ground is pure black like the page, so the script sets the frame at an exact size and place: the moon beside the words on a wide screen (right of them in English, left in Arabic), above them on an upright one, never on them.
- **It starts with the page**: the script is written into the front page's `<head>`, so the film is asked for while the page is still arriving.

## 2. The website

### Pages and sections

| Page | Sections |
|---|---|
| **Home** `/` | The film and headline (*Building the region's AI capabilities.*) · Why we exist · The ecosystem (Mihak, Ameen AI, the four rising sites) · How we build (4 steps) · Contact call |
| **About** `/about` | Mission and Vision · Our story · Our mark · Where we are (DIFC) and Careers · Contact call |
| **Ecosystem** `/ecosystem` | What stands (Mihak, built by Arkan Labs; Ameen AI, in the ecosystem) · Open sites (government, financial services, health, energy: each seeking its founding partner) · Contact call |
| **Approach** `/approach` | The four steps (partner, build, prove, scale) · What we stand on · Who we work with (public, private, what we bring) · Contact call |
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
| 2.3 Film in the hero | done: all parts encoded; build then loop checked on desktop and phone (Chrome), turning the phone switches frame; Safari (HEVC) to be checked on real devices after deploy |
| 2.4 Contact form | unchanged from before (Neon); test on deploy |

## 3. Checks before going live

| Check | How |
|---|---|
| Every page, desktop and phone, English and Arabic | Playwright screenshots (done each round) |
| No horizontal scroll, no console errors | Playwright (done) |
| Film plays and loops without a seam | Chrome (H.264), and on a real iPhone, iPad and Mac in Safari (HEVC) |
| Low Power Mode on iPhone | the light loop animates as an image |
| Reduced motion, Save-Data | the still, nothing else downloads |
| `Range` answered with 206 on the live host | `curl -sI -H "Range: bytes=0-1" https://…/film/thread-wide-loop.h264.mp4` |
| Contact form stores a message | send one on the live site, read it in Neon (`arkan.contact_requests`) |
| Share card | the new `img/og.jpg` (logo on black) |

## 4. Going live (on the founders' go only)

1. Commit on `claude/sleepy-babbage-aocoaa` and push.
2. Render builds from the repository; `DATABASE_URL` stays set on Render only (never in the repository).
3. Run the checks in 3 on the live address.

## 5. Next, once the site is live

- Standalone versions of Thread with the logo end card (16:9 for presentations, 9:16 and 1:1 for social).
- Real photography or team section, once there is material: nothing invented in the meantime.
- News or insights, when there is something to publish.

## Open questions for the founders

- Read the copy, above all the new parts: *What we do*, *Our story*, *Our mark*, *Careers*.
- Is a team or leadership section wanted on About (names and photos needed)?
- A contact email to show besides the form?
