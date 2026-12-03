# Thursday 3 December 2026 — The World on One Page (v2)

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/azkamahvin88/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/azkamahvin88/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A resubmit (v2) for [make.fun's news-image-20261203](https://make.fun/bounty/news-image-20261203)
— "Sum up 3 December's world news in one image". v1 ranked #52/1,919 and
slipped out of the top-50 prize zone; v2 rebuilds the page from the
winners of this round.

![Thursday 3 December 2026 — The World on One Page](entry.png)

## What it is

A one-page newspaper front page, 1024×1024, drawn entirely in code:
46 stories from Thursday 3 December 2026 (9 regions, 11 fields), 3 large
hero scenes (Kim ends his Beijing visit after 44 years; the UN charges
war crimes in Lebanon; Kyiv is hit again — 24 dead across Ukraine), 10
more pictured stories, a world map with big numbered pins 1–13, a UTC
timeline strip, a global numbers strip, a DATE CHECK box and a HOW SURE
legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM). Every story carries
its source; multi-day stories are counted from their 3 December angle
and the framing is explained in the DATE CHECK box. See
[STUDY.md](STUDY.md) for the winner study, the candidates considered,
and the verification notes.

## How it runs

`main.ts` (Node 22, standard library only) copies the committed
`entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`) and
verifies the copy landed whole. It is deterministic: two runs write
byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`draw.py` is the program that drew `entry.png` (PIL + DejaVu fonts, no
network, no clock). Re-running it regenerates the same image.

## License

MIT — see [LICENSE](LICENSE).
