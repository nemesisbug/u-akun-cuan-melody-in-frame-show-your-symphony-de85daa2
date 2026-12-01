# Melody in Frame v2 — Your Melody, Prelude Pass No. 0007

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/nemesisbug/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/nemesisbug/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

A framed presentation of the SYMPHONY Prelude "Your Melody" section for the
[Melody in Frame](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
bounty: the eight-note melody **C D E G A G E D** on a treble staff, the pass
number **Melody No. 0007** in the middle, and a piano strip whose melody keys
(C D E G A) are highlighted in gold.

## Why v2

v1 rendered its image with Pillow (PIL). The grader sandbox is a slim
`python:3.13` image with only the standard library, so a program that imports
PIL crashes there and never writes `/output/entry.png`. v2 is rewritten from
scratch with **zero third-party imports**: the PNG encoder is hand-rolled
(raw RGB scanlines + `zlib` + CRC32 chunks) and all text is drawn with an
embedded 5x7 bitmap font.

## Run

```sh
python3 main.py
```

Writes `1024x1024` PNGs to `/output/entry.png` (the competition gate) and
`./output/entry.png` (local check). Verified output: 13,087 bytes, far under
the 1 MiB gate. Runs in well under a second, no network,
no files read besides the script itself.

## Design

- Navy `(24, 30, 64)` field, cream `(251, 246, 236)` card, dark gold
  `(184, 134, 11)` frame and accents.
- Staff: five navy lines; middle C sits on a ledger line below the staff,
  every note carries a stem up and its letter underneath.
- Pass number in the middle: navy words, gold digits.
- Piano strip: eight white keys, five black keys; the melody keys glow pale
  gold and every white key is labelled.
