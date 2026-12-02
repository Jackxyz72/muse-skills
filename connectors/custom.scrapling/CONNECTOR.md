# Scrapling (custom.scrapling)

Anti-bot web scraping for Muse: Scrapling 0.5.1 (StealthyFetcher = stealth-patched patchright Chromium) installed in a persistent venv on the Muse VM. Free, local, no API key. Installed and proven 2026-11-29; re-verified 2026-12-02 (fetch of https://quotes.toscrape.com/js/ → 200, 10 quotes, Markdown + screenshot + JSON saved).

## Paths

- venv: `~/workspace/tools/scrapling-venv/` (python: `~/workspace/tools/scrapling-venv/bin/python`)
- Proven test: `~/workspace/scrapling-test/test_fetch.py` → outputs in `~/workspace/scrapling-test/` (`page.md`, `screenshot.png`, `data.json`)
- Proxy relay: `~/workspace/tools/proxy-relay.py`, listens on `127.0.0.1:18080`

## Operating rules

1. **Relay first.** Chromium cannot do authenticated proxy CONNECT in this VM (`ERR_TUNNEL_CONNECTION_FAILED`). Before any fetch, check the relay: `ss -ltn | grep 18080`. If it is not listening, start it: `nohup python3 ~/workspace/tools/proxy-relay.py &`. The relay is a plain background process — it dies on VM replacement; always re-check.
2. **Always pass the proxy.** Every fetcher call needs `proxy="http://127.0.0.1:18080"`.
3. **Do not re-run patchright's browser installer** through the egress proxy — it fails mid-download. Chromium binaries were fetched manually with `curl -C - --retry 20 --retry-all-errors` from cdn.playwright.dev (builds/cft/156.0.8078.4/linux64/) and unzipped into `~/.cache/ms-playwright/chromium-1248/` and `chromium_headless_shell-1248/`. They persist in the home directory.
4. The upstream `claude mcp add` / `npx skills add` steps are Claude-Code-only — not used here. Muse calls the venv's Python directly.
5. Respect target sites' rules and rate limits. Stealth fetching raises the pass rate against JS-heavy and lightly bot-gated pages; aggressive Turnstile setups can still refuse depending on network reputation — report that honestly instead of looping.
