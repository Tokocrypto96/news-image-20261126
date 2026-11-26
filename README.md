# news-image-20261126 — THE WORLD TODAY

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Tokocrypto96/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Tokocrypto96/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

Entry for the [make.fun bounty **news-image-20261126**](https://make.fun/bounty/news-image-20261126) — "Sum up 26 November's world news in one image" (referral code: `zxv8k0jn`).

## What it does

`main.py` (stdlib + Pillow, no network) draws a newspaper front page —
**THE WORLD TODAY, Wednesday 26 November 2026** — and writes a
deterministic 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).

Lead story: the Iran-blamed drone strike in Kuwait that killed two Italian
technicians. Six briefs cover the rest of the day: the ECB leadership pick
(Spain's Pablo Hernández de Cos), the Houthi strike on Saudi Arabia's Red
Sea port of Jizan, Russia's overnight missile and drone strikes on Ukraine,
Israeli strikes in Gaza, the Giza fire toll rising to 31, and the US
proposal for new tariffs on 14 trading partners.

## Run

```bash
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

Run twice and the two PNGs are byte-identical (fixed seed, no timestamps).

## License

MIT — see [LICENSE](LICENSE).
