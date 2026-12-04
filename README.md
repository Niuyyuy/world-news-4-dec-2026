# World news 4 December 2026 — rebuild

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/niuyyuy/world-news-4-dec-2026/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/niuyyuy/world-news-4-dec-2026/reward.svg)](https://make.fun/bounty/news-image-20261204)

A dense one-image newspaper front page summing up Friday 4 December
2026: **59 stories across 8 sections**, every one first reported that
day, rendered as a single 1024×1024 PNG. This rebuild of the morning
floor entry (45 stories) adds the full day's news and corrects its
errors — see below.

## What the page shows

- **Top of the day:** Kyiv's day of mourning after three days of
  strikes, Edmundo González returning to Venezuela, Germany summoning
  Russia's envoy, and Rubio telling NATO that Moscow is not serious
  about a peace deal.
- **Europe:** the disputed Macron–Burnham tape, the EU split over
  €70bn more for Ukraine, asylum pledges cut, the Commission outage,
  Serbia's ruling party boycotting its own presidential race, Italy's
  general strike, and Gaia's sharpest Milky Way map.
- **Middle East:** Gaza's floods (22,500 tents), a 500-troop
  international force for Gaza within 60 days, Israel razing settler
  outposts, Iran's mine claims in Hormuz, and surging Gulf shipping
  attacks.
- **Asia-Pacific:** Kim's first state visit to China, Gukesh trailing
  5–3 as game 9 starts in Geneva, Sydney's 40°C heatwave, the Monash
  IVF hack, and Seoul's chip-led rally.
- **South Asia:** the RBI's surprise 50 bp hike to 6%, Modi hailing
  the women's quota passage, India's fastest growth in five months.
- **Africa:** the UN's $2.8bn hunger appeal, 15.4m Sudanese needing
  shelter, the Darfur drone strike, and Boko Haram killing nine.
- **The Americas:** Huang grilled in the Senate, Trump's permitting
  overhaul and 63 pardons, the Al Green impeachment articles, the
  Kushner suit, Bolton's sentencing, and Ford's 704,152-SUV recall.
- **Markets & Tech:** Bitcoin below $51,000, the post-quantum switch,
  Brent falling to $92.94, the DoorDash breach, and the rouble's new low.

## Corrections vs the floor entry

- **Kyiv toll:** the Obolon mall strike killed four, five across the
  capital that day, 13+ over three days — not "at least four" alone;
  Friday was the day of mourning.
- **Gukesh:** game 7 was drawn on 2 Dec and game 8 on 3 Dec; Sindarov
  leads 5–3 and game 9 is played on 4 Dec, not game 7.
- **RBI:** the decision is in — a 50 bp hike to 6.00%, 5–1 vote, with
  October inflation at 6.09% — not merely "decides rates today".
- **Brent:** crude *fell* $2.39 to $92.94 on rising inventories; it did
  not near $95.50.
- **EU funding:** the €90bn loan was agreed in December 2025; the
  4 Dec story is the failed November summit on €70bn more.
- **Nepal floods:** the 5,366 toll was announced on 3 Dec, so it is
  not a 4 Dec story and is dropped.
- **The leaked call:** Lavrov calls the Macron–Burnham tape authentic
  while London and Paris call it fabricated — both sides are named.

## How it runs

`entry.png` (1024×1024, ~200 KB) is drawn by `draw.py` with Pillow at
build time and committed to this repo. `main.py` is standard-library
only — it never imports Pillow or `draw`: at grade time it validates
the committed `entry.png` (PNG magic, size at most 1 MiB, IHDR exactly
1024×1024, a valid CRC on every chunk), copies it to
`$MAKEFUN_OUTPUT_DIR` (default `/output`), verifies the copy by
SHA-256, and prints one confirmation line. It exits 0 on success and
non-zero with a clear message on failure. `python3 main.py --verify`
re-checks a published copy.

Re-render the image (needs Pillow, build time only):

```sh
python3 draw.py
```

## Licence

MIT — see `LICENSE`.
