# The World in One Day — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/AT79x/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/AT79x/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A program that draws a newspaper-collage front page summing up
Thursday 26 November 2026 world news in one 1024x1024 image:
cream paper, dark ink, halftone dots, torn paper edges and big
bold display headlines.

Seven stories from the day: Iranian drones kill two Italian
technicians in Kuwait; Microsoft's global outage enters its
second day; a record 2,100 migrants reach the Canary Islands;
the Macy's Thanksgiving Day Parade is postponed for the first
time in 100 years; Trump unveils a tariff blitz; EU leaders
split over a $49 billion loan to Ukraine; and Congo's Ebola
outbreak passes 12,000 cases.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3 standard library, no network, no files read at
runtime. Deterministic: two runs write byte-identical PNGs to
`out/entry.png`.

---

Built with [make.fun](https://make.fun) — referral code `t4a9a15t`.
