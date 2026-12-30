"""Tests for the published video catalogue on the homepage."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHORTS = [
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


if __name__ == "__main__":
    unittest.main()
