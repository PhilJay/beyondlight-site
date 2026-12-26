# Beyond Light — Website

Official static website for the **Beyond Light** space YouTube channel ([@BeyondLightSpace](https://www.youtube.com/@BeyondLightSpace)).

- **Live site (GitHub Pages):** https://philjay.github.io/beyondlight-site/
- **Stack:** Pure static HTML, CSS, and vanilla JS — no build step required.

## Structure
- `index.html` — Channel homepage (hero, Episodes & Shorts grid, channel pillars, Maya Solis intro)
- `videos/` — Individual episode landing pages (e.g. `videos/ep01-speed-of-light.html`)
- `data/videos.js` — Central episode/Shorts metadata (add new entries here to update the homepage grid)
- `css/style.css` & `js/main.js` — Theme styles and filter/UI interactions
- `assets/` — Official Beyond Light logos, hero imagery, thumbnails, and self-hosted fonts
- `.nojekyll` — Tells GitHub Pages to serve files as-is

## Custom Domain
To attach a custom domain, add a `CNAME` file in the repo root with the domain name and point your DNS records to GitHub Pages.
