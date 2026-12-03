# Arkan Labs

The Arkan Labs website: an opening film rendered in Blender and played by the scroll, then the ecosystem
(Mihak, Ameen), how capabilities are built, principles, who we work with, about, and a contact form.

- `public/`: the site (HTML, CSS, JS, images and the film's frames in `public/film/`).
- `server.js`: a small Node server that serves `public/` and stores contact messages in Postgres (Neon),
  in a schema of its own (`arkan.contact_requests`).
- `render.yaml`: the Render service.

Run it: `npm install`, then `DATABASE_URL=... node server.js` (without `DATABASE_URL` the form answers that it is unavailable).
