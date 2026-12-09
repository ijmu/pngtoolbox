#!/usr/bin/env python3
"""Apply the 2026-12-09 UI/content optimization to pngtoolbox HTML pages.

Every replacement asserts its anchor exists, so a drifted page fails loudly
instead of silently skipping. Numbers cited come from assets/bench CSVs.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = "2026-12-09"
CHANGED = []


def load(name):
    return (ROOT / name).read_text(encoding="utf-8")


def save(name, text):
    (ROOT / name).write_text(text, encoding="utf-8")
    if name not in CHANGED:
        CHANGED.append(name)


def rep(name, old, new, count=1):
    text = load(name)
    assert old in text, f"{name}: anchor not found: {old[:80]!r}"
    save(name, text.replace(old, new, count))


def strip_tags(html):
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return (text.replace("&amp;", "&").replace("&rarr;", "→")
            .replace("&times;", "×").replace("&lt;", "<").replace("&gt;", ">"))


def faq_schema(pairs):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in pairs]}
    return ('<script type="application/ld+json">\n      '
            + json.dumps(data, ensure_ascii=False) + "\n    </script>\n    ")


def inject_schema(name, schema_html, marker='"@type": "FAQPage"'):
    text = load(name)
    assert marker not in text.replace(" ", ""), f"{name}: schema already present"
    anchor = '<script async src="https://www.googletagmanager.com/gtag/js'
    assert anchor in text, f"{name}: gtag anchor missing"
    save(name, text.replace(anchor, schema_html + anchor, 1))


def details_pairs(name):
    text = load(name)
    pairs = []
    for m in re.finditer(r"<details[^>]*>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>", text, re.S):
        pairs.append((strip_tags(m.group(1)), strip_tags(m.group(2))))
    assert pairs, f"{name}: no details Q&A found"
    return pairs


# ---------------------------------------------------------------- site-wide
for page in sorted(ROOT.glob("*.html")):
    text = page.read_text(encoding="utf-8")
    orig = text
    text = text.replace('<img class="brand-icon" src="./site-icon.svg" alt="" aria-hidden="true" />',
                        '<img class="brand-icon" src="./site-icon.svg" width="34" height="34" alt="" aria-hidden="true" />')
    og = '<meta property="og:image" content="https://www.pngtoolbox.com/og-image.png" />'
    if og in text and "og:image:width" not in text:
        text = text.replace(og, og + '\n    <meta property="og:image:width" content="1200" />'
                                     '\n    <meta property="og:image:height" content="630" />'
                                     '\n    <meta property="og:image:alt" content="PNGToolbox — free browser-local WebP and PNG tools" />', 1)
    if text != orig:
        page.write_text(text, encoding="utf-8")
        CHANGED.append(page.name)

# ------------------------------------------------- meta descriptions (<=160)
DESCS = {
    "index.html": "Convert WebP to PNG, JPG, or WebP free in your browser — batch ZIP download, resizing, adjustable quality, transparency preserved. No upload, no account.",
    "alpha-transparency-guide.html": "How PNG stores transparency, why straight alpha beats premultiplied for editing, and where the white fringe on a cutout comes from — with checks that catch it.",
    "benchmark-2026.html": "We encoded six image types as PNG, JPG, and WebP and recorded every size, quality metric, and alpha pixel. See how much bigger PNG gets, and when it pays.",
    "convert-multiple-webp-to-png.html": "Convert a whole batch of WebP files to PNG in your browser: one queue, per-file measured sizes, and a single ZIP download. No upload, no account.",
    "convert-webp-android.html": "Convert WebP to PNG or JPG on Android without an app: what the built-in tools can do, where they stop, and how to finish the job locally in the browser.",
    "convert-webp-iphone.html": "Convert WebP to PNG or JPG on iPhone without an app: what Photos, Files, and Safari can do, and how to finish the job locally in the browser.",
    "guides.html": "Every PNGToolbox guide in one place: format comparisons, measured benchmarks, compression mechanics, transparency, and workflow advice for mobile and ecommerce.",
    "png-compression-guide.html": "PNG is filters plus DEFLATE over raw pixels. The two-stage pipeline, the colour-type matrix that fixes your file size, and what to do when a PNG is huge.",
    "png-for-ecommerce.html": "Product listings are where PNG is most often misused. Which images should stay lossless, and which ones pay ten times the bytes for nothing.",
    "png-to-jpg.html": "Convert PNG to JPG in your browser with a batch queue, ZIP download, and your choice of fill colour for transparent pixels. Measured results, nothing uploaded.",
    "png-to-webp.html": "Convert PNG to WebP in your browser with adjustable quality, batch processing, and ZIP export. Transparency preserved, every result measured, no upload.",
    "png-white-background.html": "Give transparent PNGs a pure white or custom background in your browser — batch processing, measured sizes, ZIP export. Built for marketplace product images.",
    "png8-vs-png24-vs-png32.html": "PNG-8, PNG-24, and PNG-32 without jargon: what the terms mean, measured size differences on our corpus, and which export your logo, screenshot, or photo needs.",
    "webp-to-jpg.html": "JPG is the format every tool accepts. Converting WebP to JPG costs transparency and a little quality — and the quality slider costs more bytes than expected.",
    "webp-vs-png.html": "WebP compresses lossily, PNG does not. Measured on six image types, the same picture is 7.3x to 18.2x larger as PNG — sometimes wrong, sometimes right.",
}
for name, desc in DESCS.items():
    assert len(desc) <= 160, f"{name}: description {len(desc)} chars"
    text = load(name)
    new, n = re.subn(r'(<meta\s+name="description"\s+content=").*?(")',
                     lambda m: m.group(1) + desc + m.group(2), text, count=1, flags=re.S)
    assert n == 1, f"{name}: description tag not found"
    save(name, new)

# ------------------------------------------------------------ homepage
rep("index.html", '''          <ul class="hp-chips" aria-label="Converter highlights">
            <li>Batch-ready</li>
            <li>Measured output</li>
            <li>Files stay local</li>
          </ul>''',
    '''          <div class="hp-cta-row">
            <a class="primary-button hp-cta" href="#tool">Convert WebP files</a>
            <a class="hp-cta-secondary" href="#how">How local conversion works &darr;</a>
          </div>
          <ul class="hp-chips" aria-label="Converter highlights">
            <li>Batch-ready</li>
            <li>Measured output</li>
            <li>Files stay local</li>
          </ul>
          <ol class="hp-steps" aria-label="How conversion works">
            <li><strong>Choose your files</strong>Drop one WebP or a whole batch — up to 20 MB each, nothing is uploaded.</li>
            <li><strong>Convert in this tab</strong>Pick PNG, JPG, or WebP, adjust quality or size, and convert locally.</li>
            <li><strong>Download measured results</strong>Every output shows its real dimensions and bytes before you save it.</li>
          </ol>''')

rep("index.html", '''            <a class="tool-link" href="./image-formats-compared.html"><span>Compare</span><strong>Compare image formats</strong><small>See measured trade-offs across common formats.</small></a>''',
    '''            <a class="tool-link" href="./image-formats-compared.html"><span>Compare</span><strong>Compare image formats</strong><small>See measured trade-offs across common formats.</small></a>
            <a class="tool-link" href="./webp-to-jpg.html"><span>Convert</span><strong>WebP to JPG</strong><small>The compatible output when a destination rejects WebP.</small></a>
            <a class="tool-link" href="./convert-multiple-webp-to-png.html"><span>Batch</span><strong>Batch WebP to PNG</strong><small>Queue a whole folder and download one ZIP.</small></a>
            <a class="tool-link" href="./png-transparent-background.html"><span>Transparency</span><strong>Transparent PNG guide</strong><small>When a background can be made transparent — and when it cannot.</small></a>''')

rep("index.html", '<section class="hp-section" aria-labelledby="how-title">',
    '<section id="how" class="hp-section" aria-labelledby="how-title">')

rep("index.html", "so you can verify the file before it goes anywhere important.</p>",
    "so you can verify the file before it goes anywhere important. Converting on a phone instead? The <a href=\"./convert-webp-iphone.html\">iPhone guide</a> and <a href=\"./convert-webp-android.html\">Android guide</a> cover what the built-in tools can do and where this converter takes over.</p>")

rep("index.html", '"dateModified": "2026-12-08"}', '"dateModified": "2026-12-09"}')

howto = ('<script type="application/ld+json">\n      '
         + json.dumps({"@context": "https://schema.org", "@type": "HowTo",
                       "name": "Convert WebP files to PNG, JPG, or WebP in your browser",
                       "description": "Batch-convert WebP images locally with measured results and ZIP download.",
                       "totalTime": "PT1M",
                       "step": [
                           {"@type": "HowToStep", "position": 1, "name": "Choose your files",
                            "text": "Drop one WebP file or a whole batch into the converter. Files up to 20 MB each are decoded locally; nothing is uploaded."},
                           {"@type": "HowToStep", "position": 2, "name": "Convert in this tab",
                            "text": "Pick PNG, JPG, or WebP output, adjust quality or output size if needed, then run the conversion in the browser."},
                           {"@type": "HowToStep", "position": 3, "name": "Download measured results",
                            "text": "Check each output's real dimensions and byte size, then download files individually or as one ZIP."}]},
                      ensure_ascii=False)
         + "\n    </script>\n    ")
inject_schema("index.html", howto, marker='"@type": "HowTo"')

# ------------------------------------------------- tool-page shared blocks
def steps_block(title, items):
    lis = "".join(f"<li><strong>{t}</strong>{b}</li>" for t, b in items)
    return (f'<section class="webp-steps" aria-labelledby="steps-title">'
            f'<div class="section-head"><p class="eyebrow">Step by step</p>'
            f'<h2 id="steps-title">{title}</h2></div><ol>{lis}</ol></section>\n      ')


def related_block(cards):
    links = "".join(f'<a href="./{href}"><span>{tag}</span><strong>{name}</strong><small>{blurb}</small></a>'
                    for href, tag, name, blurb in cards)
    return (f'<section class="webp-related" aria-labelledby="related-title">'
            f'<div class="section-head"><p class="eyebrow">Related tools</p>'
            f'<h2 id="related-title">Continue with a focused task</h2></div>'
            f'<div class="related-tools">{links}</div></section>\n      ')


def insert_before_cta(name, block):
    rep(name, '<section class="guide-cta-band">', block + '<section class="guide-cta-band">', count=1)


# png-to-jpg
inject_schema("png-to-jpg.html", faq_schema(details_pairs("png-to-jpg.html")))
insert_before_cta("png-to-jpg.html", steps_block("PNG to JPG in three steps", [
    ("Choose PNG files", "Drop one file or a batch — up to 20 MB each. The queue reads real pixels and dimensions, never the filename."),
    ("Pick the fill colour and quality", "White, black, or custom for transparent pixels; quality 85 is the measured sweet spot for photos."),
    ("Convert, compare, download", "Use Show original on any row to catch a wrong matte, then download files or one ZIP."),
]) + related_block([
    ("png-to-webp.html", "Convert", "PNG to WebP", "Keep transparency and shrink photographic files for the web."),
    ("png-white-background.html", "Background", "Add a white background", "Flatten onto white while staying in PNG format."),
    ("webp-to-jpg.html", "Convert", "WebP to JPG", "The same compatible output, starting from WebP files."),
]))

# png-to-webp
inject_schema("png-to-webp.html", faq_schema(details_pairs("png-to-webp.html")))
rep("png-to-webp.html", '<section class="webp-faq" aria-labelledby="faq-title">',
    '''<section class="webp-guide" aria-labelledby="resize-title">
        <div class="section-head"><p class="eyebrow">Resize + alpha</p><h2 id="resize-title">Resizing while you convert, and what happens to alpha</h2></div>
        <p>Setting a width or height resamples every queued file with a high-quality filter before encoding. In our published resize study (assets/bench/study-c-resize.csv), shrinking a photo from 1600 to 800 pixels kept structural similarity at 0.994 with bicubic resampling and 0.990 with bilinear, against 0.917 for nearest-neighbour — the difference between a clean thumbnail and a crunchy one. Upscaling is the opposite trade: no filter invents detail, so enlarged output is smoother, never sharper.</p>
        <p>Transparency survives the trip. In the format study, the product-cutout test image carried 1,056,057 fully transparent pixels, and the WebP output kept every one of them within one alpha step of the source (100.0% in study-a-format.csv); the logo kept its 229,211 transparent pixels the same way. That is why the queue report can state the transparent-pixel count of the file you are about to download instead of asking you to trust the format name.</p>
      </section>
      <section class="webp-faq" aria-labelledby="faq-title">''')
insert_before_cta("png-to-webp.html", steps_block("PNG to WebP in three steps", [
    ("Choose PNG files", "Drop one file or a batch — up to 20 MB each, decoded locally in this tab."),
    ("Set quality, resize if needed", "Quality 80 measured 58.1x smaller than PNG on our photo test; resize uses high-quality resampling."),
    ("Convert and verify", "Check the measured size drop per file, keep graphics as PNG, then download or export one ZIP."),
]) + related_block([
    ("webp-to-png.html", "Convert", "WebP to PNG", "Go back to lossless PNG with transparency intact."),
    ("png-to-jpg.html", "Convert", "PNG to JPG", "Maximum compatibility when a destination rejects WebP."),
    ("webp-compatibility-2026.html", "Guide", "When apps still fail to open WebP", "Legacy software and upload portals, with a local fix for each."),
]))

# png-white-background
inject_schema("png-white-background.html", faq_schema(details_pairs("png-white-background.html")))
insert_before_cta("png-white-background.html", steps_block("White background in three steps", [
    ("Choose transparent PNGs", "Drop the cutouts you need flattened — batches welcome, up to 20 MB each."),
    ("Pick the background", "Pure white for marketplace listings, or a custom colour matched to your page."),
    ("Flatten, verify, download", "Every row reports the measured output size before you download the PNG or the ZIP."),
]) + related_block([
    ("how-to-make-png-background-transparent.html", "Transparency", "Make a background transparent", "The reverse trip: remove a solid background from a photo."),
    ("png-for-ecommerce.html", "Guide", "PNG for product images", "Marketplace requirements and the cutout workflow end to end."),
    ("png-to-jpg.html", "Convert", "PNG to JPG", "Flatten and convert in one step when JPG is required."),
]))

# webp-to-png
inject_schema("webp-to-png.html", faq_schema(details_pairs("webp-to-png.html")))
webapp = ('<script type="application/ld+json">\n      '
          + json.dumps({"@context": "https://schema.org", "@type": "WebApplication",
                        "name": "PNGToolbox WebP to PNG Converter",
                        "url": "https://www.pngtoolbox.com/webp-to-png.html",
                        "applicationCategory": "MultimediaApplication",
                        "operatingSystem": "Any modern web browser",
                        "description": "A free browser tool that batch-converts WebP files to PNG with optional resizing, measured per-file results, and ZIP export.",
                        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                        "featureList": ["WebP to PNG conversion", "Batch queue with ZIP export",
                                        "Optional resize with ratio lock", "Transparency preservation",
                                        "Measured conversion report", "Local browser processing"],
                        "dateModified": TODAY}, ensure_ascii=False)
          + "\n    </script>\n    ")
inject_schema("webp-to-png.html", webapp, marker='"@type": "WebApplication"')
insert_before_cta("webp-to-png.html", steps_block("WebP to PNG in three steps", [
    ("Choose WebP files", "Drop one file or a batch — up to 20 MB each, decoded locally, never uploaded."),
    ("Resize if needed", "Set a width or height and the batch follows, each file keeping its own ratio."),
    ("Convert and inspect", "Compare decoded dimensions and measured bytes per file, then download PNGs or one ZIP."),
]) + related_block([
    ("convert-multiple-webp-to-png.html", "Batch", "Batch WebP conversion", "Queue handling and ZIP export for large batches."),
    ("convert-webp-iphone.html", "Workflow", "Convert WebP on iPhone", "What Photos, Files, and Safari can do — and their limits."),
    ("convert-webp-android.html", "Workflow", "Convert WebP on Android", "Built-in options first, then the browser finish."),
    ("webp-to-jpg.html", "Convert", "WebP to JPG", "Smaller lossy output when PNG is more than you need."),
    ("png-to-webp.html", "Convert", "PNG to WebP", "The reverse trip for web delivery."),
    ("webp-compatibility-2026.html", "Guide", "When apps still fail to open WebP", "Why some tools still reject WebP, and the local fix."),
]))

# convert-multiple: steps + related (FAQ schema already present)
insert_before_cta("convert-multiple-webp-to-png.html", steps_block("Batch conversion in three steps", [
    ("Queue the batch", "Drop every WebP at once; files are processed one at a time so memory stays flat."),
    ("Convert with one setting", "One output format, quality, and size rule applies to the whole queue."),
    ("Download one ZIP", "Successful files are packaged together, with per-file measured sizes in the report."),
]) + related_block([
    ("webp-to-png.html", "Convert", "WebP to PNG", "Single-file conversion with the same measured report."),
    ("webp-to-jpg.html", "Convert", "WebP to JPG", "Batch to the compatible format instead."),
    ("convert-webp-android.html", "Workflow", "Convert WebP on Android", "Batch-convert from a phone browser."),
]))

# how-to-make-png-background-transparent: FAQ + Breadcrumb schema, related
text = load("how-to-make-png-background-transparent.html")
qa = []
for m in re.finditer(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", text, re.S):
    q = strip_tags(m.group(1))
    if q.endswith("?"):
        qa.append((q, strip_tags(m.group(2))))
assert len(qa) >= 3, f"how-to-make: only {len(qa)} Q&A pairs"
inject_schema("how-to-make-png-background-transparent.html", faq_schema(qa))
crumb = ('<script type="application/ld+json">\n      '
         + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                       "itemListElement": [
                           {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.pngtoolbox.com/"},
                           {"@type": "ListItem", "position": 2, "name": "Make a PNG Background Transparent",
                            "item": "https://www.pngtoolbox.com/how-to-make-png-background-transparent.html"}]},
                      ensure_ascii=False)
         + "\n    </script>\n    ")
inject_schema("how-to-make-png-background-transparent.html", crumb, marker='"@type": "BreadcrumbList"')
rep("how-to-make-png-background-transparent.html", '''            <h2>Related PNG help</h2>
            <p><a href="./png-transparent-background.html">Learn how PNG transparency and alpha pixels work</a>.</p>
            <p><a href="./png-for-ecommerce.html">Prepare transparent product images for stores and catalogs</a>.</p>''',
    '''            <h2>Related PNG help</h2>
            <p><a href="./png-transparent-background.html">Learn how PNG transparency and alpha pixels work</a>.</p>
            <p><a href="./png-for-ecommerce.html">Prepare transparent product images for stores and catalogs</a>.</p>
            <p><a href="./png-white-background.html">Flatten a cutout onto white for a marketplace listing</a>.</p>
            <p><a href="./alpha-transparency-guide.html">Why cutout edges fringe, and how feathering fixes it</a>.</p>''')

# webp-to-jpg: visible FAQ + schema + related tools
WJ_FAQ = [
    ("Does WebP to JPG keep transparency?",
     "No. JPG has no alpha channel, so transparent pixels are blended with a background colour before encoding. If the cutout must stay a cutout, convert to PNG instead — in our benchmark the product-cutout test image kept all 1,056,057 transparent pixels as PNG."),
    ("What JPG quality should I choose?",
     "Quality 80–85 is the measured sweet spot. On our photo test, structural similarity (SSIM) was 0.8898 at quality 80, 0.8921 at 85, and 0.8926 at 90, while the file grew from 193.5 KB to 414.7 KB between 80 and 90 — bytes above 85 buy almost nothing the eye can see."),
    ("When is JPG the wrong output?",
     "For screenshots, logos, and flat graphics. In our format study the logo measured 31.1 KB as JPG against 6.3 KB as its PNG source, and the gradient 72.9 KB against 6.9 KB — JPG pays more bytes to lose sharpness and transparency on exactly that content."),
    ("Are my WebP files uploaded?",
     "No. Decoding, conversion, measurement, and ZIP packaging run locally in your browser. Your image files are not sent to a PNGToolbox server."),
]
faq_html = ('<h2 id="webp-to-jpg-faq">WebP to JPG questions</h2>\n'
            + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>\n" for q, a in WJ_FAQ))
rep("webp-to-jpg.html", '<div class="cta-band">', faq_html + '<div class="cta-band">', count=1)
inject_schema("webp-to-jpg.html", faq_schema(WJ_FAQ))

# webp-compatibility: FAQ + Breadcrumb schema from visible details
inject_schema("webp-compatibility-2026.html", faq_schema(details_pairs("webp-compatibility-2026.html")))
crumb2 = ('<script type="application/ld+json">\n      '
          + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                        "itemListElement": [
                            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.pngtoolbox.com/"},
                            {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://www.pngtoolbox.com/guides.html"},
                            {"@type": "ListItem", "position": 3, "name": "WebP Compatibility in 2026",
                             "item": "https://www.pngtoolbox.com/webp-compatibility-2026.html"}]},
                       ensure_ascii=False)
          + "\n    </script>\n    ")
inject_schema("webp-compatibility-2026.html", crumb2, marker='"@type": "BreadcrumbList"')

# guides hub: tools strip for the conversion path
rep("guides.html", '<h2 id="choose-a-format">Choose a format</h2>',
    '''<h2 id="tools">Start with a tool</h2>
<div class="hub-list"><a class="hub-item" href="./webp-to-png.html"><span class="tag">Tool</span><div><h3>WebP to PNG converter</h3><p>Batch conversion with measured results and ZIP download, locally in your browser</p></div></a><a class="hub-item" href="./png-to-jpg.html"><span class="tag">Tool</span><div><h3>PNG to JPG converter</h3><p>Choose exactly what colour transparent pixels become</p></div></a><a class="hub-item" href="./png-to-webp.html"><span class="tag">Tool</span><div><h3>PNG to WebP converter</h3><p>Web-ready output with transparency kept and sizes measured</p></div></a><a class="hub-item" href="./how-to-make-png-background-transparent.html"><span class="tag">Tool</span><div><h3>Make a background transparent</h3><p>Remove a solid background and verify the transparent-pixel count</p></div></a></div>
<h2 id="choose-a-format">Choose a format</h2>''')

# 404: description + tool links + 48px targets
rep("404.html", '<meta name="robots" content="noindex" />',
    '<meta name="robots" content="noindex" />\n  <meta name="description" content="This page could not be found. Open the free browser-local WebP and PNG converters instead — no upload, no account." />')
rep("404.html", 'a { display: inline-block; text-decoration: none; font-weight: 700; padding: 13px 26px; border-radius: 999px; margin: 4px; }',
    'a { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; text-decoration: none; font-weight: 700; padding: 13px 26px; border-radius: 999px; margin: 4px; }')
rep("404.html", '''    <a class="primary" href="/#tool">Open the converter</a>
    <a class="ghost" href="/">Go to homepage</a>''',
    '''    <a class="primary" href="/#tool">Open the converter</a>
    <a class="ghost" href="/">Go to homepage</a>
    <p style="margin-top:26px">Popular tools: <a href="/webp-to-png.html" style="min-height:44px;padding:10px 14px">WebP to PNG</a><a href="/png-to-jpg.html" style="min-height:44px;padding:10px 14px">PNG to JPG</a><a href="/guides.html" style="min-height:44px;padding:10px 14px">Guides</a></p>''')

# freshness stamps on substantively changed pages
for name in ["png-to-jpg.html", "png-to-webp.html", "png-white-background.html", "webp-to-png.html",
             "convert-multiple-webp-to-png.html", "how-to-make-png-background-transparent.html",
             "webp-to-jpg.html", "webp-compatibility-2026.html"]:
    text = load(name)
    new = re.sub(r'"dateModified": "\d{4}-\d{2}-\d{2}"', f'"dateModified": "{TODAY}"', text)
    new = re.sub(r"Last reviewed: [^<]+", "Last reviewed: 9 December 2026", new)
    if new != text:
        save(name, new)

# sitemap lastmod for changed pages
sm = load("sitemap.xml")
for name in set(CHANGED):
    if name.endswith(".html") and name != "404.html":
        url = "https://www.pngtoolbox.com/" if name == "index.html" else f"https://www.pngtoolbox.com/{name}"
        sm, n = re.subn(rf"(<loc>{re.escape(url)}</loc>\s*<lastmod>)[^<]+(</lastmod>)",
                        rf"\g<1>{TODAY}\g<2>", sm)
        if n == 0:
            print(f"WARN sitemap: no lastmod updated for {url}", file=sys.stderr)
save("sitemap.xml", sm)

print("changed:", ", ".join(sorted(set(CHANGED))))
