# Scrapling — Web Scraping Anti-Bot/Cloudflare buat Muse

Panduan memasang **Scrapling** (framework scraping anti-bot, [D4Vinci/Scrapling](https://github.com/D4Vinci/Scrapling)) sebagai perkakas Muse di VM-nya sendiri: `StealthyFetcher`-nya (Chromium patchright yang di-stealth) bisa mengambil halaman yang menolak browser biasa — halaman ber-JavaScript, sebagian gerbang anti-bot/Cloudflare ringan, dsb. Gratis 100%, lokal, tanpa API key, tanpa kartu.

> Status: **TERPASANG + TERBUKTI** di VM Muse ini (29 Nov 2026, diverifikasi ulang 2 Des 2026). Tes baku: fetch `https://quotes.toscrape.com/js/` → **HTTP 200, 10 quotes terekstrak**, Markdown + screenshot + `data.json` tersimpan.

## Isi paket ini

- `README.md` — panduan ini.
- `CONNECTOR.md` — dokumen connector (jalur, cara pakai, jebakan) buat Muse.
- `proxy-relay.py` — relay proxy lokal no-auth (lihat jebakan #2 — di VM dengan egress proxy berautentikasi, file ini WAJIB jalan).
- `test_fetch.py` — skrip tes baku yang terbukti (fetch → Markdown → screenshot → ekstrak quotes ke JSON).

## Cara pasang (jalur yang terbukti di VM Muse)

```bash
python3 -m venv ~/workspace/tools/scrapling-venv
~/workspace/tools/scrapling-venv/bin/pip install "scrapling[ai]" "scrapling[fetchers]"
```

Langkah `claude mcp add scrapling` dan `npx skills add D4Vinci/Scrapling` dari README upstream itu buat **Claude Code** — di Muse tidak dipakai; Muse memanggil Scrapling lewat skrip Python langsung dari venv di atas.

## Dua jebakan VM (dan fix-nya — ini bagian berharganya)

1. **Pengunduh browser patchright GAGAL lewat egress proxy VM** (koneksi putus ±90%, "server closed connection"). Fix yang terbukti: unduh zip CFT manual pakai curl dari cdn.playwright.dev lalu ekstrak ke cache Playwright:
   ```bash
   # builds/cft/156.0.8078.4/linux64/chrome-linux64.zip
   # builds/cft/156.0.8078.4/linux64/chrome-headless-shell-linux64.zip
   # ekstrak ke ~/.cache/ms-playwright/chromium-1248/ dan chromium_headless_shell-1248/
   curl -C - --retry 20 --retry-all-errors -O <url-zip-di-atas>
   ```
2. **Chromium (Playwright maupun patchright) TIDAK BISA CONNECT proxy berautentikasi di VM ini** (`ERR_TUNNEL_CONNECTION_FAILED`), padahal curl dan raw socket bisa. Fix: jalanin relay lokal no-auth `proxy-relay.py` (ikut di paket ini) yang meneruskan CONNECT ke egress proxy dengan autentikasi dari env `HTTPS_PROXY`:
   ```bash
   nohup python3 proxy-relay.py &   # dengar di 127.0.0.1:18080
   ```
   Lalu teruskan `proxy="http://127.0.0.1:18080"` ke fetcher. Relay ini proses biasa — **hidupkan lagi sesudah VM diganti/replacement** (tidak otomatis nyala).

## Cara pakai

```python
from scrapling.fetchers import StealthyFetcher

page = StealthyFetcher.fetch(
    "https://quotes.toscrape.com/js/",
    headless=True, network_idle=True,
    proxy="http://127.0.0.1:18080",   # wajib di VM beregress proxy berautentikasi
)
print(page.status)          # 200
md = page.markdown()        # halaman bersih sebagai Markdown
quotes = page.css(".quote") # selektor CSS seperti Scrapy
```

Tes lengkap (termasuk screenshot + simpan JSON): jalanin `test_fetch.py` pakai Python venv di atas; hasil mendarat di `~/workspace/scrapling-test/` (`page.md`, `screenshot.png`, `data.json`).

## Batasan jujur

- Situs latihannya situs praktik — target Cloudflare kelas berat itu tes terpisah; StealthyFetcher menaikkan peluang lolos jauh di atas browser biasa, tapi bukan jaminan 100% buat semua gerbang (Turnstile yang agresif tetap bisa menolak, tergantung reputasi jaringan).
- Tetap hormati aturan situs target dan rate limit — ini perkakas ambil halaman, bukan alat spam.
