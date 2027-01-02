"""Tests for the published video catalogue on the homepage."""
import os
import re
import shutil
import subprocess
import tempfile
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHORTS = [
    "enJMOOukwMs",
    "VbYh00VLcgc", "DsZA4ft1j-Y", "6L9jc0HcD_g",
    "LtVWXm3yf_g", "-g_CZcfuJTw", "35u8c28iaAA",
]


class VideoCatalogueTest(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_shorts_links_and_vertical_lazy_images(self):
        md = (ROOT / "index.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        positions = []
        for vid in SHORTS:
            url = "https://www.youtube.com/shorts/" + vid
            self.assertIn(url, self.html)
            self.assertIn(url, md)
            self.assertIn(url, llms)
            pattern = r'<a class="card is-short" data-type="short" href="' + re.escape(url) + r'"([^>]*)>(.*?)</a>'
            match = re.search(pattern, self.html, re.S)
            self.assertIsNotNone(match, vid)
            positions.append(match.start())
            self.assertIn('target="_blank"', match.group(1))
            self.assertIn("noopener", match.group(1))
            image = re.search(r"<img[^>]+>", match.group(2)).group(0)
            self.assertIn('loading="lazy"', image)
            width = int(re.search(r'width="(\d+)"', image).group(1))
            height = int(re.search(r'height="(\d+)"', image).group(1))
            self.assertGreater(height, width)
        self.assertEqual(positions, sorted(positions))

    def test_initial_tabs(self):
        self.assertNotIn('data-filter="all"', self.html)
        self.assertEqual(re.findall(r'data-filter="([^"]+)"', self.html), ["episodes", "shorts"])
        episodes = re.search(r'<button[^>]+id="filter-episodes"[^>]*>', self.html).group(0)
        shorts = re.search(r'<button[^>]+id="filter-shorts"[^>]*>', self.html).group(0)
        self.assertIn('aria-selected="true"', episodes)
        self.assertIn('aria-controls="panel-episodes"', episodes)
        self.assertIn('aria-selected="false"', shorts)
        self.assertIn('aria-controls="panel-shorts"', shorts)
        panel = re.search(r'<div[^>]+id="panel-shorts"[^>]*>', self.html).group(0)
        self.assertIn(" hidden", panel)

    def test_episode_archive(self):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup((ROOT / "episodes/index.html").read_text(encoding="utf-8"), "html.parser")
        items = soup.select("#archive-list > .archive-item")
        ids = [item["data-video"] for item in items]
        home = BeautifulSoup(self.html, "html.parser")
        home_links = [a["href"] for a in home.select("#episodes-track a.card")]
        self.assertTrue(items)
        links = []
        for item in items:
            self.assertIsNotNone(item.select_one(".archive-media img"))
            self.assertTrue(item.select_one(".ep").get_text(strip=True))
            self.assertIn("Duration:", item.select_one(".meta-row").get_text())
            title = item.select_one("h2")
            self.assertIsNotNone(title)
            links.append(title.a["href"].removeprefix("../"))
            buttons = [a["href"] for a in item.select(".archive-actions a")]
            self.assertTrue(any(h.startswith("https://www.youtube.com/watch?v=") for h in buttons))
            self.assertEqual(len(buttons), 1)
            self.assertTrue(buttons[0].startswith("https://www.youtube.com/watch?v="))
            self.assertNotIn("View episode page", item.get_text())
            self.assertIsNone(item.select_one(".archive-media a"))
            self.assertEqual(item.select("a"), [title.a, item.select_one(".archive-actions a")])
        self.assertEqual(links, [h for h in home_links if h.startswith("videos/")])
        data = json.loads(soup.find("script", type="application/ld+json").string)
        self.assertEqual(data["@type"], "CollectionPage")
        self.assertEqual(data["mainEntity"]["numberOfItems"], len(items))
        self.assertEqual([e["name"] for e in data["mainEntity"]["itemListElement"]],
                         [item.h2.get_text() for item in items])

        for css in ((ROOT / "css/style.css").read_text(encoding="utf-8"), str(soup.style)):
            self.assertRegex(css, r"\.archive-body h2 a::after\{[^}]*position:absolute;inset:0")
            self.assertRegex(css, r"\.archive-body h2 a:focus-visible::after\{[^}]*outline:")
            self.assertIn(".archive-actions{position:relative;z-index:4}", css)
        md = (ROOT / "episodes/index.md").read_text(encoding="utf-8")
        self.assertNotIn("View episode page", md)
        for item in items:
            self.assertIn(item.select_one(".archive-media img")["alt"], md)

        view = home.select_one("#panel-episodes a.view-all")
        self.assertEqual(view["href"], "episodes/")
        self.assertEqual(view.find_previous_sibling().get("id"), "episodes-track-title")
        self.assertIn("video-group-title", view.parent.get("class", []))
        self.assertIsNone(view.find_parent(class_="video-group-actions"))
        from urllib.parse import urljoin
        base = "https://beyond-light.space/"
        for page in list(ROOT.glob("*.html")) + list((ROOT / "videos").glob("*.html")) + [ROOT / "episodes/index.html"]:
            rel = page.relative_to(ROOT).as_posix()
            doc = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
            for selector in ('header nav[aria-label="Primary"] a', "footer a"):
                urls = [urljoin(base + rel, a["href"]) for a in doc.select(selector)]
                self.assertIn(base + "episodes/", urls, (rel, selector))

        with tempfile.TemporaryDirectory() as tmp:
            for rel in ("index.html", "episodes/index.html", "js/main.js", "data/videos.js"):
                dest = Path(tmp) / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, dest)
            subprocess.run(["node", str(ROOT / "tests/sync_videos.js"), tmp],
                           check=True, capture_output=True, text=True)
            self.assertEqual((Path(tmp) / "episodes/index.html").read_text(encoding="utf-8"),
                             (ROOT / "episodes/index.html").read_text(encoding="utf-8"))

    def test_carousel_scrollbars_hidden(self):
        self.assertRegex(self.html, r"\.video-track\{[^}]*scrollbar-width:none")
        self.assertIn(".video-track::-webkit-scrollbar{display:none", self.html)
        home_tracks = re.findall(r'<div class="video-track [^>]*>', self.html)
        self.assertEqual(len(home_tracks), 2)
        self.assertTrue(all('tabindex="0"' in t for t in home_tracks))

    def test_episode_cards_are_equal(self):
        cards = re.findall(r'<a class="([^"]+)" data-type="episode"', self.html)
        self.assertGreaterEqual(len(cards), 2)
        self.assertTrue(all("featured" not in c.split() for c in cards))

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_static_homepage_matches_catalogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            for rel in ("index.html", "js/main.js", "data/videos.js"):
                dest = Path(tmp) / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, dest)
            subprocess.run(["node", str(ROOT / "tests/sync_videos.js"), tmp],
                           check=True, capture_output=True, text=True)
            self.assertEqual((Path(tmp) / "index.html").read_text(encoding="utf-8"),
                             self.html, "Run node tests/sync_videos.js .")


    def test_episode_chapters_link_to_timestamps(self):
        from bs4 import BeautifulSoup
        for page, vid in [("videos/ep01-speed-of-light.html", "v0NwgYcitkQ"),
                          ("videos/ep02-time-dilation.html", "xadeg187sJg")]:
            soup = BeautifulSoup((ROOT / page).read_text(encoding="utf-8"), "html.parser")
            self.assertEqual(soup.select_one("#showcase")["data-youtube-id"], vid)
            self.assertFalse(soup.find_all("iframe"), page)
            rows = soup.select("ol.chapters > li")
            self.assertTrue(rows, page)
            previous = -1
            for row in rows:
                link = row.find("a", recursive=False)
                self.assertIsNotNone(link, (page, str(row)))
                seconds = 0
                for part in link.time.get_text(strip=True).split(":"):
                    seconds = seconds * 60 + int(part)
                self.assertGreater(seconds, previous)
                previous = seconds
                self.assertEqual(link["data-chapter-start"], str(seconds))
                self.assertEqual(link["href"], f"https://www.youtube.com/watch?v={vid}&t={seconds}s")
                self.assertNotEqual(link.get("tabindex"), "-1")
                self.assertTrue(link.get_text(strip=True))
            for script in soup.find_all("script", src=True):
                self.assertNotIn("youtube", script["src"])


    def test_card_hover_effects(self):
        from bs4 import BeautifulSoup
        sheets = {"css/style.css": (ROOT / "css/style.css").read_text(encoding="utf-8")}
        for page in ("index.html", "episodes/index.html"):
            soup = BeautifulSoup((ROOT / page).read_text(encoding="utf-8"), "html.parser")
            sheets[page] = soup.style.get_text()
        for name, css in sheets.items():
            with self.subTest(file=name):
                effects = css.split("/* Card hover and keyboard focus effects */", 1)[1]
                hover = effects.split("@media (hover:hover) and (prefers-reduced-motion:no-preference){", 1)[1].split("@media", 1)[0]
                self.assertIn(".video-track:not(.is-dragging)>a.card:hover", hover)
                self.assertIn(".archive-item:hover", hover)
                self.assertIn("transform:translateY(-4px)", hover)
                self.assertIn("transform:scale(1.03)", hover)
                self.assertIn("transition:transform 220ms ease-out,box-shadow 220ms ease-out", effects)
                self.assertIn(".archive-item:focus-within:has(:focus-visible)", effects)
                self.assertIn(".video-track.is-dragging>a.card{transform:none;box-shadow:none;transition:none}", effects)
                reduced = effects.split("@media (prefers-reduced-motion:reduce){", 1)[1]
                self.assertIn("transform:none", reduced)
                for transition in re.findall(r"transition:([^;}]+)", effects):
                    if transition in ("none", "none!important"):
                        continue
                    for part in transition.split(","):
                        self.assertIn(part.split()[0], {"transform", "opacity", "box-shadow"})



class RenderQualityTest(unittest.TestCase):
    def setUp(self):
        from bs4 import BeautifulSoup
        self.parse = lambda rel: BeautifulSoup((ROOT / rel).read_text(encoding="utf-8"), "html.parser")

    def test_episode_quality_badges_and_descriptions(self):
        for path in sorted((ROOT / "videos").glob("ep*.html")):
            rel = path.relative_to(ROOT).as_posix()
            with self.subTest(page=rel):
                soup = self.parse(rel)
                chips = soup.select(".ep-meta .chip")
                self.assertNotIn("16:9", [c.get_text(strip=True) for c in chips])
                badges = soup.select(".ep-meta .chip-quality")
                self.assertEqual(len(badges), 1)
                badge = badges[0]
                self.assertEqual(badge.get("title"), "Rendered at 2560×1440")
                self.assertEqual(str(badge.contents[0]), "1440p")
                self.assertIn(".chip.chip-quality{", soup.style.get_text())
                self.assertIn("cinematic 1440p renders", soup.select_one(".ep-title .sub").get_text())
                self.assertIn("cinematic 1440p renders", soup.find("meta", attrs={"name": "description"})["content"])
                data = json.loads(soup.find("script", type="application/ld+json").string)
                self.assertIn("cinematic 1440p renders", data["description"])

    def test_homepage_render_quality(self):
        soup = self.parse("index.html")
        card = soup.select_one(".render-feature")
        self.assertIsNotNone(card)
        self.assertEqual(card.h2.get_text(), "Cinematic, high-quality renders")
        self.assertNotIn("1440p", card.h2.get_text())
        self.assertIn("earth-", card.img["src"])
        for source in card.select("source"):
            self.assertIn("earth-", source["srcset"])
            self.assertNotIn("black-hole", source["srcset"])
            for candidate in source["srcset"].split(","):
                self.assertTrue((ROOT / candidate.strip().split()[0]).is_file(), candidate)
        self.assertEqual((card.img["width"], card.img["height"]), ("2560", "1440"))
        link3d = card.select_one("a.render-feature-3d")
        self.assertEqual(link3d["href"], "renders.html#explore-3d")
        self.assertEqual(card.select_one("a.btn")["href"], "renders.html")
        self.assertEqual(card.img["loading"], "lazy")
        self.assertIn("Cinematic, high-quality renders", (ROOT / "index.md").read_text(encoding="utf-8"))

    def test_render_gallery(self):
        from PIL import Image
        soup = self.parse("renders.html")
        figures = soup.select(".render-item")
        self.assertGreaterEqual(len(figures), 8)
        self.assertLessEqual(len(figures), 12)
        for i, figure in enumerate(figures):
            with self.subTest(image=i):
                img = figure.img
                self.assertEqual((img["width"], img["height"]), ("2560", "1440"))
                self.assertTrue(img["alt"])
                if i == 0:
                    self.assertEqual(img.get("fetchpriority"), "high")
                    self.assertNotEqual(img.get("loading"), "lazy")
                else:
                    self.assertEqual(img.get("loading"), "lazy")
                self.assertTrue((ROOT / figure.select_one(".render-episode")["href"]).is_file())
                full = figure.select_one(".render-open")
                with Image.open(ROOT / full["href"]) as image:
                    self.assertEqual(image.size, (2560, 1440))
                for source in figure.select("source"):
                    for candidate in source["srcset"].split(","):
                        self.assertTrue((ROOT / candidate.strip().split()[0]).is_file(), candidate)

        for path in list(ROOT.glob("*.html")) + list((ROOT / "videos").glob("*.html")) + [ROOT / "episodes/index.html"]:
            doc = self.parse(path.relative_to(ROOT).as_posix())
            nav = doc.select_one('nav[aria-label="Primary"]')
            self.assertEqual([a.get_text(strip=True) for a in nav.select("a")], ["Episodes", "Renders", "About"], path.name)

    def test_no_unsupported_quality_claims(self):
        for path in list(ROOT.glob("*.html")) + list((ROOT / "videos").glob("*")) + list((ROOT / "episodes").glob("*")) + list(ROOT.glob("*.md")):
            with self.subTest(page=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"(?i)(?:WQHD|4K|Ultra HD)")

class GlobeTest(unittest.TestCase):
    def setUp(self):
        from bs4 import BeautifulSoup
        self.soup = BeautifulSoup((ROOT / "renders.html").read_text(encoding="utf-8"), "html.parser")

    def test_renders_headline_uses_high_quality(self):
        self.assertEqual(self.soup.h1.get_text(), "High-Quality Cinematic Renders")
        self.assertEqual(self.soup.h1.em.get_text(), "High-Quality")
        self.assertEqual(self.soup.title.get_text(), "High-Quality Cinematic Renders — Beyond Light")
        for prop in ("og:title", "twitter:title"):
            tag = self.soup.find("meta", attrs={"property": prop}) or self.soup.find("meta", attrs={"name": prop})
            self.assertNotIn("1440p", tag["content"])
        # The small badge keeps 1440p.
        self.assertEqual(str(self.soup.select_one(".renders-intro .chip-quality").contents[0]), "1440p")

    def test_globe_loads_only_on_demand(self):
        section = self.soup.select_one("section#explore-3d")
        self.assertIsNotNone(section)
        self.assertEqual(section.h2.get_text(), "Explore Earth in 3D")
        start = section.select_one("button#globe-start")
        self.assertIn("Tap to explore in 3D", start.get_text())
        poster = section.select_one("img.globe-poster")
        self.assertEqual(poster["loading"], "lazy")
        self.assertTrue(poster["alt"])
        for source in section.select("source"):
            for candidate in source["srcset"].split(","):
                self.assertTrue((ROOT / candidate.strip().split()[0]).is_file(), candidate)
        self.assertTrue(section.select_one(".globe-fallback") is not None)
        self.assertIn("NASA", section.select_one(".globe-credit").get_text())
        self.assertEqual(sorted(b["data-body"] for b in section.select("[data-body]")), ["earth", "moon"])
        html = (ROOT / "renders.html").read_text(encoding="utf-8")
        self.assertNotIn('globe3d.js"', html.replace("js/globe-loader.js", ""))
        self.assertNotRegex(html, r"<link[^>]+globe")
        loader = (ROOT / "js/globe-loader.js").read_text(encoding="utf-8")
        self.assertIn('import("./globe3d.js")', loader)
        self.assertNotIn("IntersectionObserver", loader)
        bundle = (ROOT / "js/globe3d.js").read_text(encoding="utf-8")
        self.assertIn("reducedMotion", bundle)
        for tex in ("earth-day", "earth-night", "earth-clouds", "earth-specular", "moon"):
            for size in ("2k", "4k"):
                self.assertTrue((ROOT / f"assets/globe/{tex}-{size}.webp").is_file(), f"{tex}-{size}")
        # No CDN: three.js is bundled locally.
        self.assertNotRegex(bundle, r"https?://(cdn|unpkg|cdnjs)")

if __name__ == "__main__":
    unittest.main()
