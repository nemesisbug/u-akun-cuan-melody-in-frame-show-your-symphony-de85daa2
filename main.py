#!/usr/bin/env python3
"""Melody in Frame v2 -- "Your Melody" panel, pure Python standard library.

Draws a 1024x1024 PNG with no Pillow and no third-party code: a navy-framed
cream card showing the eight-note melody C D E G A G E D on a treble staff,
the pass number "Melody No. 0007" in the middle, and a piano strip whose
melody keys (C D E G A) are highlighted in gold.

Only the standard library is used: os, sys, zlib, struct, math.
The PNG encoder is hand-rolled (raw RGB scanlines + zlib + CRC32 chunks).
All text is rendered with an embedded 5x7 bitmap font -- there is no font
file, no image library and no network access involved.

Writes /output/entry.png (the competition gate) and ./output/entry.png
(for local verification).
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

NAVY = (24, 30, 64)
CREAM = (251, 246, 236)
GOLD = (184, 134, 11)
GOLD_LIGHT = (212, 175, 55)
GOLD_PALE = (233, 209, 130)
WHITE = (255, 255, 255)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings so the
# shapes stay readable. Space is blank; "." and "-" are included.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    """An RGB framebuffer with small drawing primitives."""

    def __init__(self):
        row = bytes(NAVY) * W
        self.buf = bytearray(row * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            o = (y * W + x) * 3
            self.buf[o:o + 3] = bytes(c)

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(W, x1)
        y1 = min(H, y1)
        if x0 >= x1 or y0 >= y1:
            return
        span = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            o = (y * W + x0) * 3
            self.buf[o:o + len(span)] = span

    def hline(self, x0, x1, y, thick, c):
        self.fill_rect(x0, y - thick // 2, x1, y - thick // 2 + thick, c)

    def vline(self, x, y0, y1, thick, c):
        self.fill_rect(x - thick // 2, y0, x - thick // 2 + thick, y1, c)

    def fill_circle(self, cx, cy, r, c):
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r2 - dy * dy)))
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def arc(self, cx, cy, r, a0, a1, c, thick):
        for deg in range(a0, a1 + 1):
            t = math.radians(deg)
            x = int(round(cx + r * math.cos(t)))
            y = int(round(cy + r * math.sin(t)))
            self.fill_rect(x - thick // 2, y - thick // 2,
                           x - thick // 2 + thick, y - thick // 2 + thick, c)

    def rounded_rect_fill(self, x0, y0, x1, y1, r, c):
        self.fill_rect(x0 + r, y0, x1 - r, y1, c)
        self.fill_rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.fill_circle(cx, cy, r, c)

    def rounded_rect_outline(self, x0, y0, x1, y1, r, c, thick):
        self.hline(x0 + r, x1 - r, y0, thick, c)
        self.hline(x0 + r, x1 - r, y1, thick, c)
        self.vline(x0, y0 + r, y1 - r, thick, c)
        self.vline(x1, y0 + r, y1 - r, thick, c)
        self.arc(x0 + r, y0 + r, r, 180, 270, c, thick)
        self.arc(x1 - r, y0 + r, r, 270, 360, c, thick)
        self.arc(x0 + r, y1 - r, r, 90, 180, c, thick)
        self.arc(x1 - r, y1 - r, r, 0, 90, c, thick)

    def diamond(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            half = int(round(rx * (1 - abs(dy) / ry)))
            self.fill_rect(cx - half, cy + dy, cx + half + 1, cy + dy + 1, c)

    def ellipse(self, cx, cy, rx, ry, tilt_deg, c):
        t = math.radians(tilt_deg)
        ct, st = math.cos(t), math.sin(t)
        rad = max(rx, ry)
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                dx, dy = x - cx, y - cy
                u = dx * ct + dy * st
                v = -dx * st + dy * ct
                if (u * u) / (rx * rx) + (v * v) / (ry * ry) <= 1.0:
                    self.set(x, y, c)

    @staticmethod
    def text_width(s, text):
        if not text:
            return 0
        return len(text) * 6 * s - s

    def draw_text(self, x, y, s, c, text):
        cx = x
        for ch in text:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * s
                continue
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * s, y + row * s,
                                       cx + col * s + s, y + row * s + s, c)
            cx += 6 * s
        return self.text_width(s, text)

    def draw_text_center(self, cx, y, s, c, text):
        w = self.text_width(s, text)
        self.draw_text(cx - w // 2, y, s, c, text)


def draw(cv):
    # Cream card on the navy field, gold inner frame, gold corner diamonds.
    cv.rounded_rect_fill(64, 64, 960, 960, 36, CREAM)
    cv.rounded_rect_outline(88, 88, 936, 936, 28, GOLD, 3)
    for cx, cy in ((88, 88), (936, 88), (88, 936), (936, 936)):
        cv.diamond(cx, cy, 8, 8, GOLD)

    # Title block.
    cv.draw_text_center(512, 132, 8, NAVY, "YOUR MELODY")
    cv.draw_text_center(512, 196, 4, GOLD, "SYMPHONY PRELUDE")
    cv.hline(312, 712, 238, 3, GOLD)
    cv.diamond(512, 238, 7, 7, GOLD)

    # Treble staff: five lines, gold barline on the left, navy end barline.
    for y in (300, 330, 360, 390, 420):
        cv.hline(140, 884, y, 3, NAVY)
    cv.vline(140, 300, 420, 4, GOLD)
    cv.vline(884, 300, 420, 3, NAVY)

    # The eight notes C D E G A G E D. In treble clef the bottom line is E4,
    # one diatonic step is 15 px, so C4 (middle C) sits on a ledger line
    # below the staff. All stems go up: every note is on or below the
    # middle line.
    notes = [("C", 450), ("D", 435), ("E", 420), ("G", 390),
             ("A", 375), ("G", 390), ("E", 420), ("D", 435)]
    for i, (name, ny) in enumerate(notes):
        nx = 190 + i * 92
        if ny == 450:
            cv.hline(nx - 26, nx + 26, 450, 3, NAVY)
        cv.ellipse(nx, ny, 17, 12, -20, NAVY)
        cv.fill_rect(nx + 11, ny - 76, nx + 15, ny + 2, NAVY)
        cv.draw_text_center(nx, 480, 3, NAVY, name)

    # The pass number, in the middle of the card: navy words, gold digits.
    cv.hline(372, 652, 528, 2, GOLD)
    w1 = Canvas.text_width(6, "MELODY NO.")
    w2 = Canvas.text_width(6, " 0007")
    x0 = 512 - (w1 + w2) // 2
    cv.draw_text(x0, 558, 6, NAVY, "MELODY NO.")
    cv.draw_text(x0 + w1, 558, 6, GOLD, " 0007")
    cv.hline(312, 712, 628, 2, GOLD)

    # Piano strip: eight white keys, black keys after C D F G A. The five
    # keys the melody uses (C D E G A) are highlighted in pale gold.
    px0, py0, py1 = 140, 660, 800
    key_w = 93
    melody_keys = {0, 1, 2, 4, 5}
    letters = "CDEFGABC"
    for i in range(8):
        kx0 = px0 + i * key_w
        kx1 = kx0 + key_w
        fill = GOLD_PALE if i in melody_keys else WHITE
        cv.fill_rect(kx0, py0, kx1, py1, fill)
        cv.draw_text_center((kx0 + kx1) // 2, 772, 2, NAVY, letters[i])
    for i in range(9):
        cv.vline(px0 + i * key_w, py0, py1, 2, NAVY)
    cv.hline(px0, px0 + 8 * key_w, py0, 2, NAVY)
    cv.hline(px0, px0 + 8 * key_w, py1, 2, NAVY)
    for i in (0, 1, 3, 4, 5):
        bx = px0 + (i + 1) * key_w
        cv.fill_rect(bx - 28, py0, bx + 28, py0 + 88, NAVY)

    # Footer and a last gold diamond.
    cv.draw_text_center(512, 832, 3, NAVY, "EIGHT NOTES - C MAJOR PENTATONIC")
    cv.diamond(512, 892, 8, 8, GOLD)


def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas()
    draw(cv)
    written = []
    for path in ("/output/entry.png", os.path.join("output", "entry.png")):
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            n = write_png(cv, path)
            written.append((path, n))
        except OSError as exc:
            print("warn: could not write %s: %s" % (path, exc), file=sys.stderr)
    if not written:
        print("error: no output written", file=sys.stderr)
        return 1
    for path, n in written:
        print("wrote %s: %dx%d, %d bytes" % (path, W, H, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
