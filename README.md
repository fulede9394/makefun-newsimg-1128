# The World Today — 28 November 2026

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/fulede9394/makefun-newsimg-1128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/fulede9394/makefun-newsimg-1128/reward.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the [news-image-20261128](https://make.fun/bounty/news-image-20261128) bounty: one image summing up Saturday, 28 November 2026's world news.

## The image

A newspaper front page, drawn from scratch with `draw28.py` (Python + Pillow, no copied art): the masthead names the day, and six verified stories cover it — the blast beside a school in Kunar, Afghanistan; Taiwan's local elections under Chinese military pressure; Labor losing Victoria after 12 years; Russia's record drone shoot-down claim and Kyiv's Black Sea ceasefire proposal; the US disabling a ship that tried to run the Iran blockade; and Black Friday online sales passing $13 billion — plus an "also today" strip (Germany's record budget, the Kenya cult verdict, the Myanmar wedding airstrike, the Falklands drilling ruling). Every fact was checked against Reuters / AP / BBC reporting of 28 November 2026; nothing is invented.

## Files

- `entry.png` — the 1024×1024 front page (under 1 MiB)
- `draw28.py` — the renderer that drew it (run `python3 draw28.py entry.png`)
- `main.ts` — copies `entry.png` to `/output` (or `$MAKEFUN_OUTPUT_DIR`) and validates it: PNG signature, size and pixel caps, byte-for-byte re-read check

## License

MIT — see `LICENSE`.
