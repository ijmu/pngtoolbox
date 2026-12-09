#!/usr/bin/env python3
"""Verify the 2026-12-09 UI/content optimization: JSON-LD parses, no duplicate
ids, descriptions within budget, markers present, tool JS hooks untouched."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
fail = 0

for page in sorted(ROOT.glob("*.html")):
    html = page.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            json.loads(m.group(1))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {page.name}: JSON-LD parse error: {e}")
            fail += 1
    ids = re.findall(r'\bid="([^"]+)"', html)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        print(f"FAIL {page.name}: duplicate ids {dupes}")
        fail += 1
    m = re.search(r'name="description"\s+content="(.*?)"', html, re.S)
    if m and len(m.group(1)) > 160 and page.name not in ("404.html",):
        print(f"FAIL {page.name}: description {len(m.group(1))} chars")
        fail += 1

markers = {
    "index.html": ["hp-cta", "hp-steps", '"@type": "HowTo"', "convert-webp-iphone.html"],
    "png-to-jpg.html": ["webp-steps", "related-tools", '"@type": "FAQPage"'],
    "png-to-webp.html": ["webp-steps", "study-c-resize.csv", '"@type": "FAQPage"'],
    "png-white-background.html": ["webp-steps", '"@type": "FAQPage"'],
    "webp-to-png.html": ["webp-steps", '"@type": "WebApplication"', '"@type": "FAQPage"'],
    "how-to-make-png-background-transparent.html": ['"@type": "FAQPage"', '"@type": "BreadcrumbList"'],
    "webp-to-jpg.html": ["webp-to-jpg-faq", "0.8921"],
    "styles.css": ["main.page.webp-page", ".webp-trust", "min-height: 44px"],
    "homepage.css": [".hp-cta", ".hp-steps"],
}
for name, needles in markers.items():
    html = (ROOT / name).read_text(encoding="utf-8")
    for n in needles:
        if n not in html:
            print(f"FAIL {name}: marker missing: {n}")
            fail += 1

hooks = {
    "index.html": ["webpPageDropzone", "webpPageInput", "webpPageConvert", "webpPageResults", "webpPageZip"],
    "png-to-jpg.html": ["webpPageDropzone", "webpPageInput", "webpPageConvert", "webpPageResults", "webpPageZip"],
    "png-to-webp.html": ["webpPageDropzone", "webpPageInput", "webpPageConvert", "webpPageResults", "webpPageZip"],
    "png-white-background.html": ["bgPageDropzone", "bgPageInput", "bgPageConvert", "bgPageResults", "bgPageZip"],
    "webp-to-png.html": ["webpPageDropzone", "webpPageInput", "webpPageConvert", "webpPageResults", "webpPageZip"],
}
for name, page_hooks in hooks.items():
    html = (ROOT / name).read_text(encoding="utf-8")
    for h in page_hooks:
        if f'id="{h}"' not in html:
            print(f"FAIL {name}: tool hook missing: {h}")
            fail += 1

print("VERIFY", "FAILED" if fail else "OK", f"({fail} failures)")
sys.exit(1 if fail else 0)
