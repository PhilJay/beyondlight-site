# Beyond Light — Website

Official static website for the **Beyond Light** space YouTube channel ([@BeyondLightSpace](https://www.youtube.com/@BeyondLightSpace)).

- **Live site (GitHub Pages):** https://beyond-light.space/
- **Stack:** Pure static HTML, CSS, and vanilla JS — no build step required.

## Structure
- `index.html` — Channel homepage (hero, Episodes & Shorts grid, channel pillars, Maya Solis intro)
- `videos/` — Individual episode landing pages (e.g. `videos/ep01-speed-of-light.html`)
- `data/videos.js` — Central episode/Shorts metadata (add new entries here to update the homepage grid)
- `css/style.css` & `js/main.js` — Theme styles and filter/UI interactions
- `assets/` — Official Beyond Light logos, hero imagery, thumbnails, and self-hosted fonts
- `.nojekyll` — Tells GitHub Pages to serve files as-is

## Adding a Short or an episode

1. Save an optimized thumbnail in `assets/`: a 9:16 WebP for a Short (for example `assets/shorts/my-short.webp`, 480 × 853), or a 16:9 image for an episode. A single WebP works on its own. For responsive sizes, add `thumbWidths` and matching files named like `my-short-240.webp` and `my-short-480.webp`.
2. Add one object to `window.BL_VIDEOS` in `data/videos.js`, copying an existing entry as a template. Set `type` to `"short"` or `"episode"`, `status` to `"published"`, and `published` to its publication time. Set `youtube` to the YouTube URL. For an episode with its own page, also set `page`. The home page and the all-episodes page at /episodes/ automatically use this list, with the newest published videos first; unpublished placeholders appear last.
3. To refresh the no-JavaScript homepage, the all-episodes page and its structured data, and the Markdown versions, run `node tests/sync_videos.js .` followed by `python3 tests/tomd.py .`. Add the new video link to `llms.txt`. If you create a new episode page, add it to `sitemap.xml` and copy the sharing metadata from an existing episode page, using a 1200 × 630 share image.
4. Run `python3 -m unittest discover -s tests`.

## Episode chapters

On an episode page, add each timestamp to the chapters list by copying an existing chapter. The link's href is https://www.youtube.com/watch?v=<id>&t=<seconds>s, and its data-chapter-start attribute contains the same time in seconds. With JavaScript, selecting a chapter starts or seeks the embedded player; without JavaScript, it opens YouTube at that time.

## Custom Domain
To attach a custom domain, add a `CNAME` file in the repo root with the domain name and point your DNS records to GitHub Pages.
