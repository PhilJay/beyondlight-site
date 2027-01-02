"""Tests for favicons, app icons, the web manifest, and sharing metadata."""
import glob
import json
import os
import re
import struct
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://beyond-light.space/"
PAGES = [
    "index.html",
    "videos/ep01-speed-of-light.html",
    "videos/ep02-time-dilation.html",
    "imprint.html",
    "privacy.html",
    "terms.html",
    "episodes/index.html",
    "renders.html",
    "404.html",
]
EPISODES = {
    "videos/ep01-speed-of-light.html": ("ep01", "v0NwgYcitkQ", 528),
    "videos/ep02-time-dilation.html": ("ep02", "xadeg187sJg", 862),
}


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def binary(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read()


def page_url(page):
    return BASE + (page[:-len("index.html")] if page.endswith("index.html") else page)


def local(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != urlsplit(BASE).netloc:
        raise AssertionError(f"not a site URL: {url}")
    rel = unquote(parts.path).lstrip("/")
    if not rel or rel.endswith("/"):
        return rel + "index.html"
    return rel


def png_info(rel):
    data = binary(rel)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"{rel} is not a PNG")
    width, height, depth, color = struct.unpack(">IIBB", data[16:26])
    transparent = color in (4, 6)
    pos = 8
    while pos < len(data):
        size = struct.unpack(">I", data[pos:pos + 4])[0]
        if data[pos + 4:pos + 8] == b"tRNS":
            transparent = True
        pos += size + 12
    return width, height, transparent


def jpeg_size(rel):
    data = binary(rel)
    if data[:2] != b"\xff\xd8":
        raise AssertionError(f"{rel} is not a JPEG")
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            raise AssertionError(f"invalid JPEG marker in {rel}")
        marker = data[pos + 1]
        pos += 2
        if marker == 0xFF:
            pos -= 1
            continue
        size = struct.unpack(">H", data[pos:pos + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = struct.unpack(">HH", data[pos + 3:pos + 7])
            return width, height
        pos += size
    raise AssertionError(f"no JPEG dimensions in {rel}")


class Page(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.meta = {}
        self.links = []
        self.resources = []
        self.nav_text = []
        self.titles = []
        self.jsonld = []
        self.in_head = False
        self.in_title = False
        self.in_ld = False
        self.in_nav = False
        self.feed(read(page))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self.in_head = True
        if self.in_head:
            if tag == "meta":
                key = a.get("property") or a.get("name")
                if key:
                    self.meta.setdefault(key, []).append(a.get("content", ""))
            elif tag == "link":
                self.links.append(a)
            elif tag == "title":
                self.in_title = True
                self.titles.append("")
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
            self.jsonld.append("")
        if tag == "nav" and a.get("aria-label") == "Primary":
            self.in_nav = True
        for attr in ("href", "src"):
            if tag in ("a", "link", "script", "img", "source") and a.get(attr):
                self.resources.append(a[attr])
        for attr in ("srcset", "imagesrcset"):
            if a.get(attr):
                self.resources.extend(x.strip().split()[0] for x in a[attr].split(",") if x.strip())

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        elif tag == "title":
            self.in_title = False
        elif tag == "script":
            self.in_ld = False
        elif tag == "nav":
            self.in_nav = False

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data
        if self.in_ld:
            self.jsonld[-1] += data
        if self.in_nav:
            self.nav_text.append(data)

    def one(self, key):
        values = self.meta.get(key, [])
        if len(values) != 1 or not values[0].strip():
            raise AssertionError(f"expected one non-empty {key}, got {values}")
        return values[0]

    def rel(self, rel):
        return [l for l in self.links if rel in l.get("rel", "").split()]


def nodes(value):
    if isinstance(value, dict):
        yield value
        for v in value.values():
            yield from nodes(v)
    elif isinstance(value, list):
        for v in value:
            yield from nodes(v)


class IconsAndManifestTest(unittest.TestCase):
    def test_every_html_page_is_covered(self):
        found = [os.path.relpath(p, ROOT) for p in
                 glob.glob(os.path.join(ROOT, "*.html")) +
                 glob.glob(os.path.join(ROOT, "videos", "*.html")) +
                 glob.glob(os.path.join(ROOT, "episodes", "*.html"))]
        self.assertEqual(sorted(found), sorted(PAGES))

    def test_multi_size_favicon(self):
        data = binary("favicon.ico")
        reserved, kind, count = struct.unpack("<HHH", data[:6])
        self.assertEqual((reserved, kind), (0, 1))
        sizes = set()
        for i in range(count):
            w, h = data[6 + 16 * i], data[7 + 16 * i]
            sizes.add((w or 256, h or 256))
        self.assertEqual(sizes, {(16, 16), (32, 32), (48, 48)})

    def test_icons_linked_on_every_page(self):
        for page in PAGES:
            with self.subTest(page=page):
                p = Page(page)
                icons = {}
                for link in p.rel("icon"):
                    icons[link.get("type")] = icons.get(link.get("type"), []) + [link]
                self.assertEqual(set(icons), {"image/x-icon", "image/png", "image/svg+xml"})
                ico = local(urljoin(page_url(page), icons["image/x-icon"][0]["href"]))
                self.assertEqual(ico, "favicon.ico")
                svg = local(urljoin(page_url(page), icons["image/svg+xml"][0]["href"]))
                self.assertEqual(ET.parse(os.path.join(ROOT, svg)).getroot().tag,
                                 "{http://www.w3.org/2000/svg}svg")
                png_sizes = set()
                for link in icons["image/png"]:
                    w, h, _ = png_info(local(urljoin(page_url(page), link["href"])))
                    self.assertEqual(link["sizes"], f"{w}x{h}")
                    png_sizes.add((w, h))
                self.assertIn((32, 32), png_sizes)

                apple = p.rel("apple-touch-icon")
                self.assertEqual(len(apple), 1)
                target = local(urljoin(page_url(page), apple[0]["href"]))
                self.assertEqual(png_info(target), (180, 180, False))
                self.assertEqual(apple[0]["sizes"], "180x180")

                manifests = p.rel("manifest")
                self.assertEqual(len(manifests), 1)
                self.assertEqual(local(urljoin(page_url(page), manifests[0]["href"])),
                                 "site.webmanifest")
                self.assertEqual(p.one("theme-color"), "#04070f")

                for link in p.rel("icon") + apple + manifests:
                    href = link["href"]
                    if page == "404.html":
                        # GitHub Pages serves the 404 page at arbitrary depths.
                        self.assertTrue(href.startswith("/") and not href.startswith("//"), href)
                    else:
                        self.assertFalse(urlsplit(href).scheme or href.startswith("/"), href)

    def test_manifest(self):
        m = json.loads(read("site.webmanifest"))
        self.assertEqual(m["name"], "Beyond Light")
        self.assertTrue(m["short_name"])
        self.assertEqual(m["display"], "standalone")
        self.assertEqual(m["theme_color"], "#04070f")
        self.assertEqual(m["background_color"], "#04070f")
        manifest_url = BASE + "site.webmanifest"
        for key in ("start_url", "scope", "id"):
            self.assertEqual(urljoin(manifest_url, m[key]), BASE)
        found = set()
        for icon in m["icons"]:
            target = local(urljoin(manifest_url, icon["src"]))
            w, h, transparent = png_info(target)
            self.assertEqual(icon["sizes"], f"{w}x{h}")
            self.assertEqual(icon["type"], "image/png")
            found.add((icon["sizes"], icon["purpose"]))
            if icon["purpose"] == "maskable":
                self.assertFalse(transparent)
        self.assertTrue({
            ("192x192", "any"), ("512x512", "any"), ("512x512", "maskable")
        }.issubset(found))


class SharingTest(unittest.TestCase):
    def test_share_metadata_on_every_page(self):
        titles = set()
        for page in PAGES:
            with self.subTest(page=page):
                p = Page(page)
                self.assertEqual(len(p.titles), 1)
                title = p.titles[0]
                self.assertTrue(title)
                titles.add(title)
                desc = p.one("description")
                self.assertEqual(p.one("og:site_name"), "Beyond Light")
                self.assertEqual(p.one("og:locale"), "en_US")
                self.assertEqual(p.one("og:title"), title)
                expected_type = "video.other" if page in EPISODES else "website"
                self.assertEqual(p.one("og:type"), expected_type)
                if page != "index.html":
                    self.assertEqual(p.one("og:description"), desc)

                canonical = p.rel("canonical")
                if page == "404.html":
                    self.assertIn("noindex", p.one("robots"))
                    self.assertEqual(canonical, [])
                    self.assertNotIn("og:url", p.meta)
                else:
                    self.assertEqual([l["href"] for l in canonical], [page_url(page)])
                    self.assertEqual(p.one("og:url"), page_url(page))
                    self.assertNotIn("noindex", p.one("robots"))

                image = p.one("og:image")
                expected = (f"assets/og-{EPISODES[page][0]}.jpg" if page in EPISODES
                            else "assets/og-beyond-light.jpg")
                self.assertEqual(image, BASE + expected)
                self.assertEqual(jpeg_size(local(image)), (1200, 630))
                self.assertEqual(p.one("og:image:secure_url"), image)
                self.assertEqual(p.one("og:image:type"), "image/jpeg")
                self.assertEqual(p.one("og:image:width"), "1200")
                self.assertEqual(p.one("og:image:height"), "630")
                self.assertTrue(p.one("og:image:alt"))
                self.assertLess(len(binary(local(image))), 300_000)

                self.assertEqual(p.one("twitter:card"), "summary_large_image")
                self.assertEqual(p.one("twitter:title"), p.one("og:title"))
                self.assertEqual(p.one("twitter:description"), p.one("og:description"))
                self.assertEqual(p.one("twitter:image"), image)
                self.assertEqual(p.one("twitter:image:alt"), p.one("og:image:alt"))

                keys = list(p.meta)
                start = keys.index("og:image")
                self.assertEqual(keys[start:start + 6], [
                    "og:image", "og:image:secure_url", "og:image:type",
                    "og:image:width", "og:image:height", "og:image:alt"])
                if page in EPISODES:
                    _, vid, duration = EPISODES[page]
                    embed = f"https://www.youtube-nocookie.com/embed/{vid}"
                    self.assertEqual(p.one("og:video"), embed)
                    self.assertEqual(p.one("og:video:secure_url"), embed)
                    self.assertEqual(p.one("og:video:type"), "text/html")
                    self.assertEqual(int(p.one("video:duration")), duration)
        self.assertEqual(len(titles), len(PAGES))

    def test_structured_data_matches_metadata(self):
        for page in PAGES:
            with self.subTest(page=page):
                p = Page(page)
                self.assertTrue(p.jsonld)
                data = [json.loads(x) for x in p.jsonld]
                all_nodes = list(nodes(data))
                urls = []
                for node in all_nodes:
                    for key in ("url", "image", "logo", "@id"):
                        value = node.get(key)
                        if isinstance(value, str) and value.startswith(BASE):
                            urls.append(value)
                    if node.get("@type") == "ImageObject":
                        self.assertTrue(os.path.isfile(os.path.join(ROOT, local(node["url"]))))
                for url in urls:
                    path = local(url)
                    self.assertTrue(os.path.exists(os.path.join(ROOT, path)), url)

                main_type = "VideoObject" if page in EPISODES else ("CollectionPage" if page in ("episodes/index.html", "renders.html") else "WebPage")
                main = [n for n in all_nodes if n.get("@type") == main_type]
                self.assertEqual(len(main), 1)
                main = main[0]
                self.assertEqual(main["description"], p.one("description"))
                if page in EPISODES:
                    self.assertEqual(main["mainEntityOfPage"], p.one("og:url"))
                    self.assertEqual(main["image"]["url"], p.one("og:image"))
                    self.assertEqual(main["embedUrl"], p.one("og:video"))
                    self.assertEqual(main["url"],
                                     "https://www.youtube.com/watch?v=" + EPISODES[page][1])
                else:
                    self.assertEqual(main["name"], p.titles[0])
                    self.assertEqual(main["primaryImageOfPage"]["url"], p.one("og:image"))
                    if page != "404.html":
                        self.assertEqual(main["url"], p.one("og:url"))


class DomainAndContentTest(unittest.TestCase):
    def test_custom_domain_is_consistent(self):
        self.assertEqual(read("CNAME").strip(), urlsplit(BASE).netloc)
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
            for name in files:
                if not name.endswith((".html", ".md", ".txt", ".xml", ".css", ".js",
                                      ".webmanifest", ".svg")):
                    continue
                rel = os.path.relpath(os.path.join(folder, name), ROOT)
                text = read(rel)
                self.assertNotIn("philjay.github.io/beyondlight-site", text, rel)
                self.assertNotRegex(text, r"""["'( ]/beyondlight-site/""", rel)
        self.assertIn("Sitemap: " + BASE + "sitemap.xml", read("robots.txt"))
        self.assertNotIn("404.html", read("sitemap.xml"))

    def test_internal_links_and_assets_resolve(self):
        for page in PAGES:
            p = Page(page)
            resources = list(p.resources)
            resources += re.findall(r'url\(["\']?([^"\')]+)', read(page))
            for ref in resources:
                with self.subTest(page=page, ref=ref):
                    target = urljoin(page_url(page), ref)
                    if urlsplit(target).netloc != urlsplit(BASE).netloc:
                        continue
                    path = local(target)
                    self.assertTrue(os.path.exists(os.path.join(ROOT, path)), f"{page}: {ref}")

    def test_channel_rules(self):
        for page in PAGES:
            with self.subTest(page=page):
                text = read(page)
                self.assertNotRegex(text, r"(?i)\b(?:Dr\.?|Doctor)\s+Maya")
                p = Page(page)
                self.assertTrue(p.nav_text)
                self.assertNotRegex(" ".join(p.nav_text), r"(?i)\b(?:Maya|Shorts)\b")


if __name__ == "__main__":
    unittest.main()
