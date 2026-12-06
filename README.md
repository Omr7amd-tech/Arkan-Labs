# Arkan Labs

The Arkan Labs website: five pages (Home, About, Ecosystem, Approach, Contact) in English and Arabic, opened by the
film **the eclipse** (a logo intro: an eclipse rises into the crescent and resolves into the logo), and a contact form stored in Postgres.

- `public/`: the site. The pages are written by `tools/site/build.py`; the Arabic is `public/assets/ar.js`.
- `public/film/`: the film for every device (wide and tall, HEVC and H.264, a light version, the still).
- `tools/film/`: how the film is made (`intro.py`, then `encode-intro.sh`; the earlier experiments beside them).
- `brand/`: the design reference and the logo files.
- `docs/WORKFLOW.md`: the plan, the decisions, the checks, and what is left.
- `server.js`: a small Node server: the pages, byte ranges for the film (Safari needs them), and the contact form
  (Neon, schema `arkan`).
- `render.yaml`: the Render service.

Run it: `npm install`, then `DATABASE_URL=... node server.js` (without `DATABASE_URL` the form answers that it is
unavailable). After editing text: `python3 tools/site/build.py`.
