#!/usr/bin/env python3
"""Read-only production discovery audit; no search-result scraping or credential access."""
import argparse
import concurrent.futures
import json
import re
import time
import urllib.request
import urllib.parse
import urllib.robotparser
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website-v5"
BASE = "https://bydotcom.com"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
IMAGE_NS = "{http://www.google.com/schemas/sitemap-image/1.1}"
AGENT = "DOTCOM-PublicDiscoveryAudit/1.0"

def require(condition, message):
    if not condition:
        raise ValueError(message)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.robots = []
        self.links = []
        self.lang = ""
        self.title = ""
        self.in_title = False
        self.jsonld = []
        self.in_jsonld = False
        self.json_buffer = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        if tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot", "bingbot"):
            self.robots.append(a.get("content", ""))
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "title":
            self.in_title = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_jsonld = True
            self.json_buffer = ""
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script" and self.in_jsonld:
            self.jsonld.append(json.loads(self.json_buffer))
            self.in_jsonld = False
    def handle_data(self, text):
        if self.in_title:
            self.title += text
        if self.in_jsonld:
            self.json_buffer += text

def fetch(url, limit=2_000_000, agent=AGENT):
    request = urllib.request.Request(url, headers={"User-Agent": agent, "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.geturl(), response.status, response.headers, response.read(limit)

def noindex(text):
    return bool(re.search(r"(?i)(?:^|[\\s,:;])(?:noindex|none)(?:$|[\\s,;])", text))

def page_check(url):
    final, status, headers, data = fetch(url)
    require(status == 200 and final == url, "unexpected redirect or HTTP status: " + final)
    require("text/html" in headers.get("Content-Type", "").lower(), "non-HTML content")
    p = Page()
    p.feed(data.decode("utf-8"))
    require(p.canonicals == [url], "canonical mismatch: " + repr(p.canonicals))
    require(not any(noindex(t) for t in p.robots), "meta noindex")
    require(not noindex(" ".join(headers.get_all("X-Robots-Tag", []))), "header noindex")
    require(bool(p.title.strip()) and bool(p.lang), "missing title or language")
    require(bool(p.jsonld), "missing structured data")
    require(bool(p.links), "no crawlable links")
    return url, p

def image_check(url):
    final, status, headers, data = fetch(url, 64)
    require(status == 200 and final == url, "unexpected image response")
    require(headers.get("Content-Type", "").lower().startswith("image/") and bool(data), "invalid image response")
    return url

def self_test():
    p = Page()
    p.feed('<html lang="es"><head><title>DOTCOM</title><link rel="canonical" href="https://bydotcom.com/"><meta name="robots" content="index,follow"><script type="application/ld+json">{"@type":"Organization"}</script></head><body><a href="/products/">Products</a></body></html>')
    require(p.title == "DOTCOM" and p.canonicals == [BASE + "/"] and len(p.jsonld) == 1 and len(p.links) == 1, "HTML parser self-test")
    require(noindex("Googlebot: noindex, nofollow") and noindex("none") and not noindex("index, follow, max-snippet:-1"), "robots self-test")
    print("AUDIT_SELFTEST=PASS")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    self_test()
    if args.self_test:
        return
    expected_release = json.loads((SITE / "release.json").read_text())
    expected_sitemap = (SITE / "sitemap.xml").read_bytes()
    for attempt in range(6):
        try:
            final, status, _, data = fetch(BASE + "/release.json")
            require(status == 200 and final == BASE + "/release.json" and json.loads(data) == expected_release, "release not yet live")
            final, status, _, sitemap = fetch(BASE + "/sitemap.xml")
            require(status == 200 and final == BASE + "/sitemap.xml" and sitemap == expected_sitemap, "sitemap not yet live")
            break
        except (OSError, ValueError) as exc:
            print("LIVE_GATE_RETRY", attempt+1, str(exc), flush=True)
            if attempt == 5:
                raise
            time.sleep(15)
    print("LIVE_RELEASE_GATE=PASS", flush=True)
    tree = ET.fromstring(sitemap)
    urls = [n.text for n in tree.iter(SITEMAP_NS + "loc")]
    images = sorted({n.text for n in tree.iter(IMAGE_NS + "loc")})
    require(len(urls) == expected_release["route_count"] and len(urls) == len(set(urls)), "URL count or duplicate mismatch")
    for u in urls + images:
        require(u and urllib.parse.urlsplit(u).netloc == "bydotcom.com" and u.startswith(BASE + "/"), "noncanonical sitemap host")
    final, status, headers, body = fetch(BASE + "/robots.txt")
    require(status == 200 and final == BASE + "/robots.txt", "robots unavailable")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(body.decode("utf-8").splitlines())
    require(BASE + "/sitemap.xml" in (rp.site_maps() or []), "sitemap missing from robots")
    for bot in ("Googlebot", "bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot"):
        blocked = [u for u in urls if not rp.can_fetch(bot, u)]
        require(not blocked, bot + " robots exclusion: " + repr(blocked))
    print("ROBOTS_PUBLIC_RULES=PASS (not verified crawler IP/WAF access)", flush=True)
    pages = {}
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {pool.submit(page_check, u): u for u in urls}
        for job in concurrent.futures.as_completed(jobs):
            u = jobs[job]
            try:
                _, pages[u] = job.result()
            except Exception as exc:
                errors.append((u, str(exc)))
        jobs = {pool.submit(image_check, u): u for u in images}
        good_images = 0
        for job in concurrent.futures.as_completed(jobs):
            try:
                job.result()
                good_images += 1
            except Exception as exc:
                errors.append((jobs[job], str(exc)))
    print(f"PUBLIC_HTML={len(pages)}/{len(urls)}", flush=True)
    print(f"PUBLIC_IMAGES={good_images}/{len(images)}", flush=True)
    titles = [p.title.strip() for p in pages.values()]
    require(len(set(titles)) == len(titles), "duplicate HTML titles")
    # Evaluate discovery through actual HTML anchors rather than JavaScript-only navigation.
    known = set(urls)
    reachable = {BASE + "/"}
    while True:
        next_set = reachable.copy()
        for u in reachable:
            if u in pages:
                for link in pages[u].links:
                    parsed = urllib.parse.urlsplit(urllib.parse.urljoin(u, link))
                    v = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
                    if v in known:
                        next_set.add(v)
        if next_set == reachable:
            break
        reachable = next_set
    orphan = sorted(known - reachable)
    print(f"HTML_LINK_DISCOVERY={len(known)-len(orphan)}/{len(known)}", flush=True)
    for u in orphan:
        print("HTML_LINK_UNREACHABLE", u, flush=True)
    for u, e in errors:
        print("PUBLIC_ERROR", u, e, flush=True)
    require(not errors, "public page or image errors")
    require(not orphan, "some sitemap routes are not reachable through HTML links")
    final, status, _, _ = fetch("https://www.bydotcom.com/", 1024)
    print("WWW_REDIRECT", status, final, flush=True)
    require(status == 200 and final == BASE + "/", "www does not redirect to apex")
    print("PUBLIC_DISCOVERY_AUDIT=PASS", flush=True)

if __name__ == "__main__":
    main()
