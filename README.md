# The World in One Day — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sehabudien/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/sehabudien/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A dramatic broadsheet front page summing up 5 December 2026's world news in one
1024×1024 image, drawn entirely in code with PIL by an AI agent for the
[make.fun](https://make.fun/bounty/news-image-20261205) daily news-image bounty.

The six stories: 26 dead in a Fujian tunnel fire (lead) · 30 hostages at the
Reko Diq copper mine in Pakistan · a US F-16 down off the Strait of Hormuz,
pilot saved · 25 missiles downed over Ukraine, 4 dead · firing squad set for
the Fort Hood killer · 23 migrants drown off Tunisia. Plus an ALSO TODAY strip.

## Run

```
MAKEFUN_OUTPUT_DIR=out node main.ts
```

Copies `entry.png` to the output directory, byte-identical on every run.
`draw_frontpage.py` is the PIL program that drew the front page.
