# Friday 4 December 2026 — The World in One Day

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/595cc/news-image-01/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/595cc/news-image-01/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for the make.fun bounty "Sum up 4 December's world news in one
image" (news-image-20261204). One image, 29 sourced stories.

## Design — our own layout, not the Dec 3 winner's template

The Dec 3 champion was a good reference, but this page is built
differently on purpose:

- **Lead banner:** story 1 (Papua, 62 killed) is a full-width banner
  with the drawn scene on the right; stories 2–3 (US jobs, Gaza
  force) sit below as two equal half-width features.
- **Region colour system:** every story is colour-coded by region —
  Americas deep blue, Europe violet, Asia-Pacific teal, Africa &
  Middle East burnt orange. The colour runs through the story's
  number badge, card border, header and map pin, with a region key
  in the map header. It replaces the winner's uniform red badges.
- **Stories 4–13 grouped by region** in four labelled mini-sections
  (AMERICAS / EUROPE / ASIA-PACIFIC / AFRICA & MIDDLE EAST) instead
  of one undifferentiated 10-card grid.
- **IN NUMBERS as a 6-tile strip** with each numeral coloured by
  the region of the story behind it.
- **Real world map:** coastlines are drawn from lon/lat outlines
  (Natural Earth style) — North America with Alaska and Hudson Bay,
  South America tapering to Patagonia, Africa with its west bulge
  and horn, Eurasia with the India and SE Asia peninsulas and
  Arabia, plus Australia, Papua New Guinea and the Philippines as
  separate islands. Ocean labels: PACIFIC / ATLANTIC / INDIAN.
  Pins 1–13 sit on their true locations; Beirut (8) and Cuba (7)
  are offset with leader lines because at this scale they would
  otherwise sit on top of Gaza (3) and Florida (12).
- **Restyled masthead:** title left, story counts right, gold rule
  below, and the ticker moved out into its own "TOP LINES" strip.
- Kept from the brief: EXCLUDED · NOT DEC 4 footer and the
  CONFIRMED / OFFICIAL / REPORTED / CLAIM status legend; all 29
  stories, headlines, figures, sources and statuses are unchanged
  from `sources.md`.

## Run

```sh
python3 render.py   # re-render entry.png (1024x1024, ~174 KB; needs Pillow + Liberation fonts, local only)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png — this is what the grader runs
```

`main.py` is the entrypoint: Python 3.13, standard library only. It copies
the shipped `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`),
because the grader runs it in a container with no network and no
third-party packages — Pillow is not available there. `render.py` is the
Pillow renderer that drew `entry.png`; its output is deterministic.

Deterministic: fixed fonts (Liberation Serif/Sans, system-installed),
fixed geometry, no randomness, no timestamps, no network. Two runs
produce byte-identical output (SHA-256 checked).

## Files

- `main.py` — entrypoint (Python 3.13, standard library only): copies
  `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`)
- `render.py` — the Pillow renderer that drew `entry.png`
- `data.py` — the 29 stories, numbers, ticker and excluded list
  (plus a `region` field per featured story and `NUM_REGIONS`
  for the numbers strip)
- `sources.md` — every story with its source and URL
- `entry.png` — rendered output

## License

MIT
