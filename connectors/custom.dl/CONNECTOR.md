# dl / Autopilot — Companion (DeepSeek)

## What this is

A companion ("third brain") for the main Muse: **dl (Directionally Local) + Autopilot 3.22.0**, npm package `directionallylocal@0.34.0`, used on its **free tier** (provider `directionally-local`, 50M tokens/week, no card, resets Monday 07:00). Default model for the companion role: **`deepseek/deepseek-v4.1-flash-1017`**. Other free-tier models: `gpt-6-luna`, `gpt-6.1-sol`, `gpt-6-astra`.

Full Indonesian install guide (including the owner's invite link and the free-tier signup flow): see `README.md` in this folder.

## How the main agent calls it

One-shot mode only, stdin from /dev/null (mandatory — otherwise it waits on stdin forever):

```bash
~/workspace/tools/dl/node_modules/.bin/autopilot -p "<prompt>" [-m <model>] < /dev/null
```

On VMs whose egress goes through a TLS proxy with a custom CA bundle, launch with `NODE_EXTRA_CA_CERTS=<ca-bundle-path>` and `NODE_USE_ENV_PROXY=1` in the environment.

Verified timings (short prompts): DeepSeek V4.1 Flash ±8–11 s; gpt-6-luna ±5 s.

## Rules

- Companion only: second opinions and coding sparring. The main agent decides and executes.
- **Never send sensitive data** through this route: no credentials, API keys, wallet data, personal data, or account contents.
- Login is per-user via GitHub device code (`autopilot auth directionally-local`). Credentials live in `~/.config/autopilot/config.json` — never read its values into chat, files, or commits.
- Install via npm only. Do not run third-party shell installers for this tool without verifying them first.
