import json, os
from scrapling.fetchers import StealthyFetcher

OUT = os.path.expanduser("~/workspace/scrapling-test")
os.makedirs(OUT, exist_ok=True)
URL = "https://quotes.toscrape.com/js/"

def shoot(page):
    page.wait_for_timeout(1500)
    page.screenshot(path=os.path.join(OUT, "screenshot.png"))

from urllib.parse import urlparse
# Chromium di VM ini gagal CONNECT proxy berautentikasi; pakai relay lokal no-auth.
kw = dict(headless=True, network_idle=True, page_action=shoot)
kw["proxy"] = "http://127.0.0.1:18080"
try:
    page = StealthyFetcher.fetch(URL, ignore_https_errors=True, **kw)
except TypeError:
    page = StealthyFetcher.fetch(URL, **kw)
print("STATUS:", page.status)
print("URL final:", page.url)

# Markdown: page.markdown() if available, else markdownify fallback
md = None
if hasattr(page, "markdown"):
    try:
        md = page.markdown() if callable(page.markdown) else page.markdown
    except Exception as e:
        print("markdown() gagal:", e)
if not md:
    from markdownify import markdownify as mdify
    md = mdify(page.html_content)
with open(os.path.join(OUT, "page.md"), "w") as f:
    f.write(md)
print("MARKDOWN chars:", len(md))

quotes = []
for q in page.css(".quote"):
    text = q.css(".text::text").get()
    author = q.css(".author::text").get()
    if text:
        quotes.append({"text": text.strip(), "author": (author or "").strip()})
print("QUOTES ditemukan:", len(quotes))

with open(os.path.join(OUT, "data.json"), "w") as f:
    json.dump({"source": URL, "status": page.status, "count": len(quotes), "quotes": quotes}, f, ensure_ascii=False, indent=2)
print("DONE ->", OUT)
