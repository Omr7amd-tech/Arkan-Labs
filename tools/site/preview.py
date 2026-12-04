"""A copy of the site that works from any folder (relative links, pages as .html), for a preview page.
python3 tools/site/preview.py OUT_DIR"""
import pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PUB = ROOT / "public"
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
PAGES = ["index", "about", "ecosystem", "approach", "contact", "404"]


def rel(html):
    html = re.sub(r'(href|src)="/(assets|img|film)/', r'\1="\2/', html)
    html = re.sub(r'href="/"', 'href="index.html"', html)
    html = re.sub(r'href="/(about|ecosystem|approach|contact)(\?[^"#]*)?(#[^"]*)?"', lambda m: f'href="{m.group(1)}.html{m.group(2) or ""}{m.group(3) or ""}"', html)
    html = html.replace('var DIR = "/film/"', 'var DIR = "film/"')
    # the preview host cannot review AVIF for sharing: the preview gives WebP (the real site keeps AVIF)
    html = html.replace('[["avif", "image/avif"], ["webp", "image/webp"]]', '[["webp", "image/webp"]]')
    return html


for p in PAGES:
    (out / f"{p}.html").write_text(rel((PUB / f"{p}.html").read_text()))
for d in ("assets", "img", "film"):
    shutil.copytree(PUB / d, out / d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.avif"))
print("preview in", out)
