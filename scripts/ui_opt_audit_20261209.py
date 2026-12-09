#!/usr/bin/env python3
"""UI/content audit for pngtoolbox: meta, JSON-LD, internal links, touch-target hints."""
import pathlib, re, sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
pages = sorted(p for p in root.glob("*.html"))
names = {p.name for p in pages}
inlinks = {n: 0 for n in names}

def grab(pat, html, flags=re.I | re.S):
    m = re.search(pat, html, flags)
    return m.group(1).strip() if m else None

for p in pages:
    html = p.read_text(encoding="utf-8", errors="ignore")
    title = grab(r"<title>(.*?)</title>", html)
    desc = grab(r'name="description"\s+content="(.*?)"', html)
    og_img = grab(r'property="og:image"\s+content="(.*?)"', html)
    tw = grab(r'name="twitter:card"\s+content="(.*?)"', html)
    canon = grab(r'rel="canonical"\s+href="(.*?)"', html)
    ld = re.findall(r'application/ld\+json', html)
    ld_types = re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', html)
    h1 = re.findall(r"<h1\b", html)
    imgs = re.findall(r"<img\b[^>]*>", html)
    noalt = [i for i in imgs if "alt=" not in i]
    nodim = [i for i in imgs if "width=" not in i]
    lazy = [i for i in imgs if 'loading="lazy"' in i]
    links = re.findall(r'href="\.?/?([a-z0-9\-]+\.html)', html)
    for l in links:
        if l in inlinks and l != p.name:
            inlinks[l] += 1
    details = len(re.findall(r"<details\b", html))
    steps = len(re.findall(r"<ol\b", html))
    issues = []
    if not desc: issues.append("NO-DESC")
    elif len(desc) < 70: issues.append(f"SHORT-DESC({len(desc)})")
    elif len(desc) > 165: issues.append(f"LONG-DESC({len(desc)})")
    if not og_img: issues.append("NO-OGIMG")
    if not tw: issues.append("NO-TWCARD")
    if not canon: issues.append("NO-CANON")
    if not ld: issues.append("NO-JSONLD")
    if len(h1) != 1: issues.append(f"H1x{len(h1)}")
    if noalt: issues.append(f"IMG-NOALT x{len(noalt)}")
    if nodim: issues.append(f"IMG-NODIM x{len(nodim)}")
    print(f"{p.name:52s} ld={','.join(sorted(set(ld_types))) or '-':40s} det={details} ol={steps} links_out={len(links)} {' '.join(issues)}")

print("\n--- internal inlinks (orphan/low) ---")
for n, c in sorted(inlinks.items(), key=lambda kv: kv[1]):
    print(f"{n:52s} inlinks={c}")
