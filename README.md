# World news 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/niuyyuy/world-news-4-dec-2026/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/niuyyuy/world-news-4-dec-2026/reward.svg)](https://make.fun/bounty/news-image-20261204)

One dense newspaper front page — 45 stories from 7 regions, every one first
reported on Friday 4 December 2026 — rendered as a single 1024×1024 PNG.

## The image

`entry.png` (1024×1024, ~200 KB) is drawn by `draw.py` with Pillow at build
time and committed to this repo. It shows:

- **Lead — Ukraine war:** Kyiv hit for a third straight day, Germany summons
  the Russian envoy, the UN backs the return of Ukrainian children, and the
  EU plans €90bn for Ukraine from frozen Russian assets.
- **Europe, Middle East, Asia-Pacific, South Asia, Africa, The Americas:**
  six sections of dated, verifiable stories — from Gaza's floods and Kim
  Jong Un's state visit to China to India's parliament passing the women's
  reservation bills and Bitcoin sinking below $51,000.
- **Markets & Tech** and a **UTC timeline** of the day.

## How it runs

`main.py` is standard-library only (it never imports Pillow or `draw`): at
grade time it validates the committed `entry.png` — PNG magic, size at most
1 MiB, IHDR exactly 1024×1024, a valid CRC on every chunk — copies it to
`$MAKEFUN_OUTPUT_DIR` (default `/output`), verifies the copy by SHA-256,
and prints one confirmation line. It exits 0 on success and non-zero with a
clear message on failure. `python3 main.py --verify` re-checks a published
copy.

Re-render the image (needs Pillow, build time only):

```sh
python3 draw.py
```

## Licence

MIT — see `LICENSE`.
