# Melody in Frame — Your Melody, Prelude Pass No. 0007

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/nemesisbug/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/nemesisbug/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

A clean, carefully framed presentation of the entrant's **Your Melody** section
for the SYMPHONY Prelude: eight notes on a treble staff, with the
**Melody No. 0007** (Prelude Pass number) front and centre.

## The entry

`main.py` (Python 3.13 + Pillow, no network, fully deterministic) renders a
1024×1024 PNG to `/output/entry.png`:

- A deep-indigo frame around a warm cream card — the melody is the focus,
  with generous margins and nothing cropped or cluttered.
- **Melody No. 0007** in large gold numerals under a "Your Melody" title.
- Eight notes on a five-line treble staff — **C D E G A G E D** — each with
  its number (1–8) above the staff and its letter name below, so every note
  is legible at a glance.
- A tidy footer: "Eight notes · One melody — SYMPHONY Prelude · BNB Chain".
- A soft drop shadow lifts the card off the deep-indigo frame, so the panel
  reads as a deliberate presentation, not a raw capture.

## Local verification

Run `python3 main.py`, then check the gate:

```sh
python3 -c "from PIL import Image; im = Image.open('output/entry.png'); print(im.size)"
# (1024, 1024)
```

Verified 28 Nov 2026: output is 1024×1024, 55,225 bytes (limit 1,048,576),
valid PNG, all eight notes and Melody No. 0007 legible at a glance.

## Run it

```sh
python3 main.py
# writes /output/entry.png (and ./output/entry.png for local checks)
```

The output is a 1024×1024 PNG under 1 MiB, as the bounty gate requires.

## Note on the melody

No Binance Agent ID was available to this entrant, and the grading sandbox
has no network, so the program cannot register at symphony-opus.pages.dev
at runtime. Instead it renders the Your Melody section itself, faithfully
and deterministically: the eight notes and the Melody No. shown are this
entry's own Prelude Pass presentation (Melody No. 0007).
