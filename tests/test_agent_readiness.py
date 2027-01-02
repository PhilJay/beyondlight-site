"""Tests for the machine-readable parts of the Beyond Light site.

Run from the repository root:
    python3 -m unittest discover -s tests -v

Checks llms.txt (llmstxt.org v2 format), sitemap.xml, the Markdown versions of
each page and their <link rel="alternate"> discovery links, JSON-LD structured
data, and the custom 404 page.
"""
import json
import os
import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://beyond-light.space/"
PAGES = {
    "index.html": "index.md",
    "videos/ep01-speed-of-light.html": "videos/ep01-speed-of-light.md",
    "videos/ep02-time-dilation.html": "videos/ep02-time-dilation.md",
    "imprint.html": "imprint.md",
    "privacy.html": "privacy.md",
    "terms.html": "terms.md",
    "episodes/index.html": "episodes/index.md",
    "renders.html": "renders.md",
}


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


class HeadLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.metas = []
        self.html_attrs = {}
        self.jsonld = []
        self._in_ld = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_attrs = a
        elif tag == "link":
            self.links.append(a)
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True
            self.jsonld.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_ld = False

    def handle_data(self, data):
        if self._in_ld:
            self.jsonld[-1] += data


def parse_head(rel):
    p = HeadLinks()
    p.feed(read(rel))
    return p


class LlmsTxtTest(unittest.TestCase):
    def setUp(self):
        self.text = read("llms.txt")
        self.lines = self.text.lstrip("\ufeff").splitlines()

    def test_starts_with_h1(self):
        self.assertTrue(self.lines[0].startswith("# "), "llms.txt must start with an H1")
        self.assertIn("Beyond Light", self.lines[0])

    def test_summary_blockquote_follows_h1(self):
        rest = [l for l in self.lines[1:] if l.strip()]
        self.assertTrue(rest[0].startswith("> "), "a blockquote summary must follow the H1")

    def test_only_h1_and_h2_sections(self):
        h1 = [l for l in self.lines if l.startswith("# ")]
        self.assertEqual(len(h1), 1)

    def test_has_when_to_use_guidance(self):
        self.assertRegex(self.text, r"(?i)when to use")

    def test_file_lists_are_markdown_links(self):
        in_section = False
        count = 0
        for l in self.lines:
            if l.startswith("## "):
                in_section = True
                continue
            if in_section and l.startswith("- "):
                self.assertRegex(l, r"^- \[[^\]]+\]\([^)]+\)(: .*)?$", l)
                count += 1
        self.assertGreaterEqual(count, 5)

    def test_links_resolve_to_existing_files(self):
        for url in re.findall(r"\]\((https://beyond-light\.space/[^)]*)\)", self.text):
            rel = url[len(BASE):] or "index.html"
            self.assertTrue(os.path.exists(os.path.join(ROOT, rel)), f"missing {rel}")

    def test_links_markdown_versions(self):
        for md in PAGES.values():
            self.assertIn(BASE + md, self.text)


class SitemapTest(unittest.TestCase):
    def test_valid_sitemap_lists_all_pages(self):
        tree = ET.parse(os.path.join(ROOT, "sitemap.xml"))
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        self.assertTrue(tree.getroot().tag.endswith("urlset"))
        locs = [e.text for e in tree.findall("s:url/s:loc", ns)]
        expected = [BASE + (p[:-len("index.html")] if p.endswith("index.html") else p) for p in PAGES]
        self.assertEqual(sorted(locs), sorted(expected))
        for lm in tree.findall("s:url/s:lastmod", ns):
            self.assertRegex(lm.text, r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(len(tree.findall("s:url/s:lastmod", ns)), len(PAGES))


class MarkdownPagesTest(unittest.TestCase):
    def test_markdown_files_exist_and_have_heading(self):
        for page, md in PAGES.items():
            text = read(md)
            self.assertGreater(len(text), 500, md)
            self.assertRegex(text, r"(?m)^# ", md)
            self.assertNotIn("<div", text, md)
            self.assertNotIn("<script", text, md)

    def test_markdown_links_llms_and_sitemap(self):
        for md in PAGES.values():
            text = read(md)
            self.assertIn(BASE + "llms.txt", text)
            self.assertIn(BASE + "sitemap.xml", text)

    def test_pages_link_markdown_alternate_and_llms(self):
        for page, md in PAGES.items():
            head = parse_head(page)
            alts = [l for l in head.links if l.get("rel") == "alternate" and l.get("type") == "text/markdown"]
            self.assertEqual(len(alts), 1, page)
            target = os.path.normpath(os.path.join(os.path.dirname(page), alts[0]["href"]))
            self.assertEqual(target, md, page)
            desc = [l for l in head.links if l.get("rel") == "describedby"]
            self.assertEqual(len(desc), 1, page)
            self.assertTrue(os.path.exists(os.path.normpath(os.path.join(ROOT, os.path.dirname(page), desc[0]["href"]))), page)

    def test_markdown_is_in_sync_with_html(self):
        import sys
        sys.path.insert(0, os.path.join(ROOT, "tests"))
        try:
            import tomd
        except ImportError:
            self.skipTest("tomd generator not available")
        for page, md in PAGES.items():
            self.assertEqual(tomd.convert(ROOT, page), read(md), f"{md} is out of date; run python3 tests/tomd.py .")


class StructuredDataTest(unittest.TestCase):
    def graph(self, page):
        head = parse_head(page)
        self.assertTrue(head.jsonld, f"no JSON-LD on {page}")
        return [json.loads(x) for x in head.jsonld]

    def test_homepage_organization_and_website(self):
        data = self.graph("index.html")[0]
        nodes = {n["@type"]: n for n in data["@graph"]}
        org = nodes["Organization"]
        for key in ("name", "url", "email", "address", "contactPoint", "sameAs"):
            self.assertIn(key, org)
        self.assertIn("https://www.youtube.com/@BeyondLightSpace", org["sameAs"])
        site = nodes["WebSite"]
        self.assertEqual(site["name"], "Beyond Light")
        self.assertTrue(site["keywords"])

    def test_homepage_keywords_appear_on_page(self):
        data = self.graph("index.html")[0]
        site = [n for n in data["@graph"] if n["@type"] == "WebSite"][0]
        text = re.sub(r"<[^>]+>", " ", read("index.html")).lower()
        for kw in site["keywords"]:
            self.assertIn(kw.lower(), text, kw)

    def test_episode_video_object(self):
        v = self.graph("videos/ep01-speed-of-light.html")[0]
        self.assertEqual(v["@type"], "VideoObject")
        self.assertEqual(v["name"], "The Speed of Light Is Painfully Slow")
        self.assertEqual(v["duration"], "PT8M48S")
        self.assertIn("v0NwgYcitkQ", v["url"])

    def test_episode_02_video_object(self):
        v = self.graph("videos/ep02-time-dilation.html")[0]
        self.assertEqual(v["@type"], "VideoObject")
        self.assertEqual(v["name"], "Why Time Slows Down")
        self.assertEqual(v["duration"], "PT14M22S")

    def test_every_page_has_canonical_lang_and_description(self):
        for page in PAGES:
            head = parse_head(page)
            self.assertEqual(head.html_attrs.get("lang"), "en", page)
            self.assertTrue(any(l.get("rel") == "canonical" for l in head.links), page)
            self.assertTrue(any(m.get("name") == "description" for m in head.metas), page)


class NotFoundPageTest(unittest.TestCase):
    def test_custom_404_exists_and_links_recovery_resources(self):
        html = read("404.html")
        self.assertIn("llms.txt", html)
        self.assertIn("sitemap.xml", html)
        self.assertIn('content="noindex"', html)
        self.assertIn("Beyond Light", html)

    def test_404_uses_absolute_paths(self):
        html = read("404.html")
        rel = re.findall(r'(?:href|src|srcset)="(?!/|https?:|#|mailto:)[^"]*"', html)
        self.assertEqual(rel, [], "404 page is served at any depth, so paths must be absolute")


class ContentRulesTest(unittest.TestCase):
    def test_no_academic_title_for_host(self):
        for rel in list(PAGES) + list(PAGES.values()) + ["llms.txt", "404.html"]:
            self.assertNotRegex(read(rel), r"\bDr\.\s+Maya", rel)


if __name__ == "__main__":
    unittest.main()
