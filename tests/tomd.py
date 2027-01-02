"""Generate Markdown versions of the Beyond Light pages from their HTML.
Usage: python3 tomd.py <site-dir>   (writes index.md, privacy.md, ... next to each page)"""
import sys, re, os
from bs4 import BeautifulSoup, NavigableString, Comment, Tag
from urllib.parse import urljoin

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
SKIP_CLASSES = {"sr-only", "scroll-hint", "stars", "play", "play-lg", "tabs", "nav-toggle"}
BLOCK = {"p", "div", "section", "article", "aside", "header", "footer", "main", "figure", "figcaption",
         "ul", "ol", "li", "table", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "nav", "dl"}

def norm(t):
    return re.sub(r"\s+", " ", t)

class Conv:
    def __init__(self, page):
        self.page = page
        self.page_url = urljoin(BASE, page[:-len("index.html")] if page.endswith("index.html") else page)

    def url(self, href):
        if not href or href.startswith(("http://", "https://", "mailto:")):
            return href
        return urljoin(self.page_url, href)

    def inline(self, node):
        out = []
        for c in node.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                out.append(norm(str(c)))
                continue
            if not isinstance(c, Tag):
                continue
            cls = set(c.get("class", []))
            if c.name in ("svg", "script", "style", "video", "source", "picture", "button") or cls & SKIP_CLASSES or c.get("aria-hidden") == "true":
                continue
            if c.name == "br":
                out.append(", " if c.find_parent(class_="legal-card") else " ")
            elif c.name == "img":
                alt = c.get("alt", "").strip()
                if alt:
                    out.append(f" ![{alt}]({self.url(c.get('src'))}) ")
            elif c.name == "a":
                txt = self.inline(c).strip()
                href = self.url(c.get("href"))
                out.append((f" [{txt}]({href}) " if txt and href else " " + txt + " "))
            elif c.name in ("strong", "b"):
                t = self.inline(c).strip(); out.append(f"**{t}**" if t else "")
            elif c.name in ("em", "i"):
                t = self.inline(c).strip(); out.append(f"*{t}*" if t else "")
            elif c.name in BLOCK or "chip" in cls or "dot" in cls or c.name == "time":
                out.append(" " + self.inline(c).strip() + " ")
            else:
                out.append(self.inline(c))
        s = "".join(out)
        s = re.sub(r"\s+", " ", s)
        s = re.sub(r"\s+([,.;:!?])", r"\1", s)
        return s

    def blocks_image(self, img):
        return f"![{img.get('alt', '')}]({self.url(img.get('src'))})"

    def blocks(self, node, out, list_depth=0):
        for c in node.children:
            if isinstance(c, Comment) or not isinstance(c, Tag):
                continue
            cls = set(c.get("class", []))
            if c.name in ("svg", "script", "style", "video", "source", "picture", "button", "nav") or cls & SKIP_CLASSES or c.get("aria-hidden") == "true":
                continue
            if c.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
                lvl = int(c.name[1]); t = self.inline(c).strip()
                if t: out.append("#" * lvl + " " + t)
            elif c.name == "p":
                t = self.inline(c).strip()
                if t: out.append(t)
            elif c.name == "blockquote":
                inner = []
                has_block = any(isinstance(d, Tag) and (d.name in BLOCK or d.find(list(BLOCK))) for d in c.children)
                if has_block:
                    self.blocks(c, inner)
                else:
                    t = self.inline(c).strip()
                    cite = c.find("cite")
                    if cite:
                        ct = self.inline(cite).strip()
                        t = t[: t.rfind(ct)].strip() if ct and t.endswith(ct) else t
                        inner = [x for x in (t, "— " + ct if ct else "") if x]
                    elif t:
                        inner = [t]
                if inner: out.append("\n".join("> " + l for l in "\n\n".join(inner).split("\n")))
            elif c.name == "ol" and "archive-list" in cls:
                for li in c.find_all("li", recursive=False):
                    media = li.find(class_="archive-media")
                    body = li.find(class_="archive-body")
                    if media:
                        img = media.find("img")
                        if img:
                            out.append(self.blocks_image(img))
                    if body:
                        self.blocks(body, out)
            elif c.name in ("ul", "ol"):
                items = []
                n = 0
                for li in c.find_all("li", recursive=False):
                    n += 1
                    if "chapters" in (c.get("class") or []):
                        tm = li.find("time"); sp = li.find("span")
                        label = f"{tm.get_text(strip=True)} {sp.get_text(strip=True)}"
                        link = li.find("a")
                        items.append(f"- [{label}]({self.url(link.get('href'))})" if link else f"- {label}")
                        continue
                    t = self.inline(li).strip()
                    small = li.find("small")
                    if small:
                        st = small.get_text(" ", strip=True)
                        t = t.replace(st, "").strip() + f" ({st})"
                    if t:
                        items.append((f"{n}. " if c.name == "ol" else "- ") + t)
                if items: out.append("\n".join(items))
            elif c.name == "table":
                rows = []
                for tr in c.find_all("tr"):
                    rows.append([self.inline(x).strip() for x in tr.find_all(["th", "td"])])
                if rows:
                    md = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
                    md += ["| " + " | ".join(r) + " |" for r in rows[1:]]
                    out.append("\n".join(md))
            elif c.name == "a" and "card" in cls:
                start = len(out)
                self.blocks(c, out)
                if c.get("data-type") == "short":
                    label = "Watch Short on YouTube"
                elif (c.get("href") or "").startswith("http"):
                    label = "Watch on YouTube"
                else:
                    label = "View episode page"
                link = f"[{label}]({self.url(c.get('href'))})"
                for i in range(len(out) - 1, start - 1, -1):
                    if out[i] == label:
                        out[i] = link
                        break
                else:
                    out.append(link)
            elif c.name == "a" and "render-episode" in cls:
                out.append(f"[{self.inline(c).strip()}]({self.url(c.get('href'))})")
            elif c.name == "a" and "btn" in cls:
                t = self.inline(c).strip()
                if t: out.append(f"[{t}]({self.url(c.get('href'))})")
            elif c.name == "span" and cls & {"eyebrow", "kicker", "chip", "badge", "route", "legal-updated", "big"}:
                t = self.inline(c).strip()
                if t: out.append(t if "big" not in cls else f"**{t}**")
            elif c.name == "img":
                alt = c.get("alt", "").strip()
                if alt: out.append(f"![{alt}]({self.url(c.get('src'))})")
            else:
                # container: if it only holds inline content, emit as paragraph
                has_block = any(isinstance(d, Tag) and (d.name in BLOCK or d.find(list(BLOCK))) for d in c.children)
                if has_block:
                    self.blocks(c, out)
                else:
                    t = self.inline(c).strip()
                    if t: out.append(t)

def convert(site, page):
    with open(os.path.join(site, page), encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    conv = Conv(page)
    title = soup.title.get_text(strip=True)
    desc = soup.find("meta", attrs={"name": "description"})
    main = soup.find("main")
    out = []
    conv.blocks(main, out)
    # de-duplicate consecutive identical blocks
    dedup = []
    for b in out:
        if not dedup or dedup[-1] != b:
            dedup.append(b)
    md_url = urljoin(BASE, PAGES[page])
    head = []
    if not any(b.startswith("# ") for b in dedup[:3]):
        head.append("# " + title)
    if desc:
        head.append("> " + desc["content"].strip())
    head.append(f"Markdown version of {conv.page_url} · [llms.txt]({BASE}llms.txt) · [Sitemap]({BASE}sitemap.xml)")
    body = "\n\n".join(head + dedup)
    body += "\n\n---\n\nBeyond Light on YouTube: https://www.youtube.com/@BeyondLightSpace · [Home](" + BASE + ") · [Imprint](" + BASE + "imprint.md) · [Privacy](" + BASE + "privacy.md) · [Terms & Disclaimer](" + BASE + "terms.md)\n"
    return body

if __name__ == "__main__":
    site = sys.argv[1]
    for page, md in PAGES.items():
        txt = convert(site, page)
        open(os.path.join(site, md), "w", encoding="utf-8").write(txt)
        print(md, len(txt))
