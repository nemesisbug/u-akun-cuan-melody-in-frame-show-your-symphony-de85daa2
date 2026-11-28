#!/usr/bin/env python3
"""Melody in Frame — render the 'Your Melody' section as a 1024x1024 PNG.

Deterministic, offline, stdlib + Pillow only. Writes /output/entry.png
(and ./output/entry.png next to this script for local verification).

The panel shows the entrant's eight-note melody on a staff, with the
Melody No. (Prelude Pass number) front and centre. Melody: C D E G A G E D.
Melody No.: 0007.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---- palette ---------------------------------------------------------------
NAVY = (24, 30, 64)        # deep indigo, text + staff
NAVY_SOFT = (43, 52, 96)
GOLD = (154, 123, 30)      # dark gold, accents
GOLD_LIGHT = (198, 160, 64)
CREAM = (251, 246, 236)    # card
CREAM_EDGE = (238, 228, 205)
INK_SOFT = (90, 96, 120)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_center(draw, cx, y, s, fnt, fill):
    """Draw text centred on cx, top at y; return its width."""
    box = draw.textbbox((0, 0), s, font=fnt)
    w = box[2] - box[0]
    draw.text((cx - w / 2 - box[0], y), s, font=fnt, fill=fill)
    return w


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (size[0], y)], fill=c)
    return img


def draw_note_head(base, cx, cy, w=46, h=32, angle=-18):
    """A filled, tilted note head pasted onto base at (cx, cy)."""
    pad = 8
    tile = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([pad, pad, pad + w, pad + h], fill=NAVY + (255,))
    tile = tile.rotate(angle, resample=Image.BICUBIC, center=(tile.width / 2, tile.height / 2))
    base.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)))


def main():
    # ---- background: deep indigo gradient --------------------------------
    img = vertical_gradient((W, H), (18, 22, 52), (38, 46, 96)).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # faint oversized music glyphs in the background corners (subtle)
    big = font(SANS_B, 260)
    for (gx, gy, alpha) in [(48, 700, 26), (820, 40, 22)]:
        ghost = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
        gd = ImageDraw.Draw(ghost)
        gd.text((0, 0), "\u266a", font=big, fill=(255, 255, 255, alpha))
        img.alpha_composite(ghost, (gx, gy))
    draw = ImageDraw.Draw(img)

    # ---- cream card --------------------------------------------------------
    # soft drop shadow, then the card itself
    draw.rounded_rectangle([52, 52, 988, 988], radius=28, fill=(10, 13, 32, 255))
    draw.rounded_rectangle([44, 44, 980, 980], radius=28, fill=CREAM + (255,))
    draw.rounded_rectangle([56, 56, 968, 968], radius=22, outline=GOLD_LIGHT + (255,), width=2)

    # ---- header ------------------------------------------------------------
    f_kicker = font(SANS_B, 30)
    text_center(draw, 512, 96, "S Y M P H O N Y   \u00b7   P R E L U D E", f_kicker, GOLD)
    draw.line([(232, 152), (792, 152)], fill=GOLD_LIGHT + (255,), width=2)

    # ---- title ---------------------------------------------------------------
    f_title = font(SERIF_B, 92)
    text_center(draw, 512, 168, "Your Melody", f_title, NAVY)

    # ---- Melody No. ----------------------------------------------------------
    f_label = font(SANS_B, 34)
    text_center(draw, 512, 292, "M E L O D Y   N o .", f_label, NAVY_SOFT)
    f_num = font(SANS_B, 148)
    text_center(draw, 512, 326, "0007", f_num, GOLD)
    draw.line([(392, 486), (632, 486)], fill=GOLD_LIGHT + (255,), width=2)
    f_pass = font(SANS_B, 26)
    text_center(draw, 512, 496, "P R E L U D E   P A S S", f_pass, INK_SOFT)

    # ---- staff ---------------------------------------------------------------
    # Treble staff: lines E4 G4 B4 D5 F5 (diatonic steps 0,2,4,6,8).
    # Step height 13 px; top line (F5, step 8) at y = 600.
    top_line = 600
    line_gap = 26
    step_px = 13
    staff_left, staff_right = 110, 914
    for i in range(5):
        y = top_line + i * line_gap
        draw.line([(staff_left, y), (staff_right, y)], fill=NAVY + (255,), width=3)

    # small quaver glyph opening the staff, like a clef mark
    f_clef = font(SANS_B, 64)
    draw.text((staff_left - 4, top_line + 8), "\u266a", font=f_clef, fill=GOLD + (255,))

    # Melody: C5 D5 E5 G5 A5 G5 E5 D5  (diatonic steps from E4)
    melody = [("C", 5), ("D", 6), ("E", 7), ("G", 9), ("A", 10),
              ("G", 9), ("E", 7), ("D", 6)]
    n = len(melody)
    xs = [168 + i * 100 for i in range(n)]  # 168 .. 868
    f_idx = font(SANS_B, 26)
    f_letter = font(SANS_B, 38)

    for i, (letter, step) in enumerate(melody):
        cx = xs[i]
        cy = top_line + (8 - step) * step_px
        # ledger line for A5 (step 10 sits on a ledger line above the staff)
        if step >= 10:
            ly = top_line + (8 - 10) * step_px
            draw.line([(cx - 38, ly), (cx + 38, ly)], fill=NAVY + (255,), width=3)
        # index number above the staff
        text_center(draw, cx, 528, str(i + 1), f_idx, GOLD)
        # note head + stem down (all notes sit above the middle line)
        draw_note_head(img, cx, cy)
        draw = ImageDraw.Draw(img)
        draw.line([(cx - 20, cy + 4), (cx - 20, cy + 82)], fill=NAVY + (255,), width=5)
        # letter name below the staff
        text_center(draw, cx, 724, letter, f_letter, NAVY)

    # ---- footer --------------------------------------------------------------
    draw.line([(232, 806), (792, 806)], fill=GOLD_LIGHT + (255,), width=2)
    f_foot = font(SANS, 30)
    text_center(draw, 512, 830, "Eight notes \u00b7 One melody", f_foot, NAVY_SOFT)
    f_sub = font(SANS, 24)
    text_center(draw, 512, 876, "SYMPHONY Prelude  \u00b7  BNB Chain", f_sub, INK_SOFT)
    f_tiny = font(SANS_B, 40)
    draw.text((120, 838), "\u266a", font=f_tiny, fill=GOLD + (255,))
    draw.text((880, 838), "\u266a", font=f_tiny, fill=GOLD + (255,))

    # ---- save ----------------------------------------------------------------
    out = img.convert("RGB")
    here = os.path.dirname(os.path.abspath(__file__))
    targets = []
    for cand in ("/output/entry.png", os.path.join(here, "output", "entry.png")):
        try:
            os.makedirs(os.path.dirname(cand), exist_ok=True)
            out.save(cand, format="PNG", optimize=True)
            targets.append(cand)
        except OSError as exc:  # e.g. /output not writable locally
            print("skip", cand, exc)
    for cand in targets:
        print("wrote", cand, os.path.getsize(cand), "bytes")


if __name__ == "__main__":
    main()
