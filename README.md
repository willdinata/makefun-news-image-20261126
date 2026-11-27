# The World's News in One Picture — 26 November 2026

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.13](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/willdinata/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/willdinata/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A one-page newspaper broadsheet summarizing global news across six continents on Thursday, 26 November 2026, rendered into a single deterministic 1024×1024 PNG image using Python 3 and Pillow.

## Running

Requires Python 3.13 and Pillow.

```bash
python3 main.py
```

The script generates the broadsheet and writes `entry.png` to `/output/entry.png` (falling back to `./output/entry.png` if `/output` is not writable, or respecting `MAKEFUN_OUTPUT_DIR`).

## Layout Anatomy

1. **Masthead**: Publication banner and day summary.
2. **Date Headline**: "Thursday 26 November 2026" with structured rule pairing.
3. **Stat Strip**: Key numerical indicators from the day's events.
4. **Timeline Ribbon**: Chronological thread of major breaking developments.
5. **Leads Row**: Three columns featuring major lead stories with illustration panels, continent color-coding, and confidence indicators.
6. **Tiles Grid**: Ten news tiles (stories 4–13) in a 5×2 grid with visual panels and metadata.
7. **Bottom Band**: Equirectangular world map with numbered location pins (1–13) and secondary news items ("Also on Thursday") across two columns.
8. **Date Check Box**: Verification note separating 26 November events from adjacent dates.
9. **Footer**: Source attributions and legal notes.

## Sources

Reuters, AP, AFP, BBC, Euronews, Yonhap, CNA, France 24, ONS, FIDE.

## License

MIT License — Copyright (c) 2026 Will Dinata.
