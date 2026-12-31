# Contributing to WRAITH

Thanks for your interest. WRAITH is free and open on purpose — forks, issues
and pull requests are all welcome.

## Getting set up

```bash
git clone https://github.com/Amirzamani1l/WRAITH.git
cd WRAITH
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
python WRAITH.py
```

Drop a GitHub token (no scopes needed — it's only for the higher code-search
rate limit) into `.env`. **Never commit `.env`** or any real token, server
config, or credential, in code, issues, or pull requests.

First run downloads Xray-core automatically. Exit with `Ctrl+C`; WRAITH
restores your original proxy settings and shuts Xray-core down cleanly.

## Where things live

- `WRAITH.py` — entry point, supervisor loop, health checks
- `scraper.py` — GitHub code search + vmess decoding
- `prober.py` — async TCP ping engine, scoring/ranking
- `verifier.py` — real end-to-end tunnel verification
- `xray_manager.py` — Xray binary download/checksum, config, process control
- `system_proxy.py` — Windows system proxy auto on/off
- `ui.py` — terminal dashboard (rich)

## Directions that would genuinely help

- More scrape sources beyond GitHub code search
- Support for additional protocols (vless, trojan, shadowsocks)
- Smarter ranking (jitter and stability over raw latency)
- A native system-proxy toggle for Linux/macOS

## Ground rules

- Keep it free: no paywalls, accounts, or telemetry.
- Be honest about safety in docs and UI copy — these are anonymous,
  crowd-sourced servers; never imply a server is "verified safe."
- Keep changes focused, and describe how you tested them in the PR.
  Note your OS, since proxy behaviour differs between Windows and
  Linux/macOS.
- If you build something useful on top of it, keep it free.

By contributing, you agree your contributions are licensed under the
project's BSD 3-Clause license (see [LICENSE](LICENSE)).
