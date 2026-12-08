#!/usr/bin/env python3
"""Sweep edits for pngtoolbox A6/A7: byline prefix on page-meta lines,
Funding Choices placeholder before the AdSense loader, schema author rename
on revised pages, sitemap lastmod bumps for revised pages."""
import pathlib, re

ROOT = pathlib.Path.home() / "workspace/tool-sites/pngtoolbox"
REVISED = {
    "index.html", "convert-multiple-webp-to-png.html", "webp-to-jpg.html",
    "how-to-make-png-background-transparent.html", "png-transparent-background.html",
    "png-output-testing.html", "convert-webp-android.html", "convert-webp-iphone.html",
    "guides.html", "webp-compatibility-2026.html", "contact.html", "about.html",
    "privacy.html", "webp-to-png.html", "benchmark-2026.html",
    "alpha-transparency-guide.html", "png-compression-guide.html",
    "image-formats-compared.html",
}
CMP_COMMENT = ('<!-- Google Funding Choices CMP: paste the AdSense Privacy & messaging '
               'tag here once the GDPR message is published (see scripts/ADSENSE-CHECKLIST.md). '
               'Consent Mode v2 defaults above already deny ad/analytics storage until consent. -->\n    ')

for p in sorted(ROOT.glob("*.html")):
    html = p.read_text(encoding="utf-8")
    orig = html
    # A7: CMP placeholder before adsbygoogle loader (once)
    if "Funding Choices CMP" not in html and "adsbygoogle.js" in html:
        html = html.replace('<script\n      async\n      src="https://pagead2.googlesyndication.com',
                            CMP_COMMENT + '<script\n      async\n      src="https://pagead2.googlesyndication.com', 1)
        if "Funding Choices CMP" not in html:  # fallback pattern
            html = re.sub(r'(<script[^>]*adsbygoogle\.js)', CMP_COMMENT + r"\1", html, count=1)
    # A6: byline prefix on bare page-meta review lines (date unchanged unless revised)
    html = html.replace('<p class="page-meta">Last reviewed:',
                        '<p class="page-meta">By the <a href="./about.html">PNGToolbox Editorial Team</a> · Last reviewed:')
    # A6: schema author rename on revised pages
    if p.name in REVISED:
        html = html.replace('"author": {"@type": "Organization", "name": "PNGToolbox Editorial", "url": "https://www.pngtoolbox.com/editorial-standards.html"}',
                            '"author": {"@type": "Organization", "name": "PNGToolbox Editorial Team", "url": "https://www.pngtoolbox.com/about.html"}')
        html = html.replace('"author": {"@type": "Organization", "name": "PNGToolbox", "url": "https://www.pngtoolbox.com/"}',
                            '"author": {"@type": "Organization", "name": "PNGToolbox Editorial Team", "url": "https://www.pngtoolbox.com/about.html"}')
        html = html.replace('"dateModified": "2026-10-08"', '"dateModified": "2026-12-08"')
        html = html.replace('"dateModified": "2026-10-22"', '"dateModified": "2026-12-08"')
        html = html.replace('"dateModified": "2026-11-07"', '"dateModified": "2026-12-08"')
    if html != orig:
        p.write_text(html, encoding="utf-8")
        print("edited", p.name)

# sitemap lastmod bumps
sm = ROOT / "sitemap.xml"
s = sm.read_text(encoding="utf-8")
for name in REVISED:
    loc = "https://www.pngtoolbox.com/" if name == "index.html" else f"https://www.pngtoolbox.com/{name}"
    pat = re.compile(r"(<loc>" + re.escape(loc) + r"</loc>\s*<lastmod>)[^<]+(</lastmod>)")
    s2 = pat.sub(r"\g<1>2026-12-08\g<2>", s)
    if s2 != s:
        print("sitemap bumped", name)
        s = s2
sm.write_text(s, encoding="utf-8")
print("done")
