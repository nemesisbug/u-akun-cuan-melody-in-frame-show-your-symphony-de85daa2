#!/usr/bin/env python3
"""Melody in Frame v2 -- stdlib-only renderer.

Draws the entrant's "Your Melody" panel as a 1024x1024 PNG:
eight melody notes (C D E G A G E D) on a staff, with the
Melody No. 0007 shown clearly in the middle.

Standard library only: os, sys, zlib, struct, math.
No image libraries, no third-party packages. Writes /output/entry.png
(and ./output/entry.png for local verification).
"""

import math
import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

NAVY = (24, 30, 64)        # text / staff
NAVY_SOFT = (48, 56, 96)   # secondary navy
GOLD = (176, 141, 60)      # dark gold accent
GOLD_SOFT = (201, 168, 92)  # lighter gold for thin rules
CREAM = (251, 246, 236)    # card
CREAM_EDGE = (238, 230, 214)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font 5x7
# Each glyph is 7 rows of 5 bits, "1" = ink. Authored from scratch.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with tiny shape helpers."""

    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)
        self.fill(color)

    def fill(self, color):
        r, g, b = color
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, thick, color):
        half = thick // 2
        self.rect(x0, y - half, x1, y - half + thick, color)

    def vline(self, x, y0, y1, thick, color):
        half = thick // 2
        self.rect(x - half, y0, x - half + thick, y1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        """Filled ellipse, scanline by scanline."""
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def disc(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rounded_rect(self, x0, y0, x1, y1, radius, color):
        self.rect(x0 + radius, y0, x1 - radius, y1, color)
        self.rect(x0, y0 + radius, x1, y1 - radius, color)
        for cx, cy in ((x0 + radius, y0 + radius),
                       (x1 - radius, y0 + radius),
                       (x0 + radius, y1 - radius),
                       (x1 - radius, y1 - radius)):
            self.disc(cx, cy, radius, color)

    def diamond(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = r - abs(dy)
            self.rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)


def text_width(text, scale):
    """Pixel width of text drawn with draw_text at this scale."""
    return len(text) * 6 * scale - scale


def draw_text(cv, text, x, y, scale, color):
    """Draw uppercase text with the embedded 5x7 bitmap font.

    (x, y) is the top-left of the first glyph. Unknown chars -> blank.
    """
    for n, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        ox = x + n * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(ox + col * scale, y + row * scale,
                            ox + col * scale + scale,
                            y + row * scale + scale, color)


def draw_text_centered(cv, text, cx, y, scale, color):
    draw_text(cv, text, cx - text_width(text, scale) // 2, y, scale, color)


# ---------------------------------------------------------------- melody
MELODY = ["C", "D", "E", "G", "A", "G", "E", "D"]
# Diatonic steps above C; one step = half the staff-line gap.
STEPS = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}

STAFF_TOP = 452
STAFF_GAP = 26
STAFF_LINES = [STAFF_TOP + i * STAFF_GAP for i in range(5)]  # 452..556
STAFF_X0, STAFF_X1 = 150, 874
C_Y = 569  # baseline y of the C note head (bottom space, just below staff)
STEP_PX = STAFF_GAP // 2   # 13 px per diatonic step


def note_y(note):
    return C_Y - STEPS[note] * STEP_PX


def draw_note(cv, cx, cy, color):
    """One quarter note: filled elliptical head, stem rising on the right."""
    cv.ellipse(cx, cy, 17, 12, color)
    cv.vline(cx + 15, cy - 66, cy + 2, 4, color)


def draw_staff(cv):
    # Five staff lines.
    for y in STAFF_LINES:
        cv.hline(STAFF_X0, STAFF_X1, y, 3, NAVY)
    # Barlines: single at the start, thin+thick double at the end.
    cv.vline(STAFF_X0, STAFF_LINES[0], STAFF_LINES[-1], 3, NAVY)
    cv.vline(STAFF_X1 - 8, STAFF_LINES[0], STAFF_LINES[-1], 3, NAVY)
    cv.vline(STAFF_X1, STAFF_LINES[0], STAFF_LINES[-1], 8, NAVY)


def draw_melody(cv):
    draw_staff(cv)
    n = len(MELODY)
    span = STAFF_X1 - STAFF_X0 - 90
    for i, note in enumerate(MELODY):
        cx = STAFF_X0 + 45 + round(i * span / (n - 1))
        cy = note_y(note)
        draw_note(cv, cx, cy, NAVY)
        # Letter name under the note, gold, clearly legible.
        draw_text_centered(cv, note, cx, STAFF_LINES[-1] + 26, 3, GOLD)


# ---------------------------------------------------------------- layout
def render():
    cv = Canvas(WIDTH, HEIGHT, NAVY)

    # Thin gold frame on the navy field.
    cv.rect(26, 26, WIDTH - 26, 30, GOLD_SOFT)
    cv.rect(26, HEIGHT - 30, WIDTH - 26, HEIGHT - 26, GOLD_SOFT)
    cv.rect(26, 26, 30, HEIGHT - 26, GOLD_SOFT)
    cv.rect(WIDTH - 30, 26, WIDTH - 26, HEIGHT - 26, GOLD_SOFT)

    # Cream card.
    cv.rounded_rect(62, 62, WIDTH - 62, HEIGHT - 62, 26, CREAM)
    cv.rounded_rect(78, 78, WIDTH - 78, HEIGHT - 78, 18, CREAM_EDGE)
    cv.rounded_rect(82, 82, WIDTH - 82, HEIGHT - 82, 16, CREAM)

    # Gold corner diamonds on the card.
    for cx, cy in ((110, 110), (WIDTH - 110, 110),
                   (110, HEIGHT - 110), (WIDTH - 110, HEIGHT - 110)):
        cv.diamond(cx, cy, 7, GOLD)

    # Eyebrow with flanking rules.
    eyebrow = "SYMPHONY PRELUDE"
    ey = 122
    draw_text_centered(cv, eyebrow, WIDTH // 2, ey, 3, GOLD)
    ew = text_width(eyebrow, 3)
    rule_y = ey + 10
    cv.hline(150, WIDTH // 2 - ew // 2 - 24, rule_y, 2, GOLD_SOFT)
    cv.hline(WIDTH // 2 + ew // 2 + 24, WIDTH - 150, rule_y, 2, GOLD_SOFT)

    # Title.
    draw_text_centered(cv, "YOUR MELODY", WIDTH // 2, 178, 7, NAVY)
    # Thin navy rule under the title.
    cv.hline(392, WIDTH - 392, 268, 3, NAVY)
    cv.diamond(WIDTH // 2, 268, 6, GOLD)

    # Small caption above the staff.
    draw_text_centered(cv, "EIGHT NOTES", WIDTH // 2, 300, 3, NAVY_SOFT)
    draw_text_centered(cv, "PLAY THE PRELUDE", WIDTH // 2, 330, 2, GOLD)

    # Staff + eight notes + letter names.
    draw_melody(cv)

    # Melody No. -- the pass number, big and central.
    draw_text_centered(cv, "MELODY NO.", WIDTH // 2, 668, 4, NAVY)
    draw_text_centered(cv, "0007", WIDTH // 2, 716, 12, GOLD)
    num_w = text_width("0007", 12)
    cv.hline(WIDTH // 2 - num_w // 2 - 30, WIDTH // 2 + num_w // 2 + 30,
             716 + 7 * 12 + 16, 3, GOLD_SOFT)

    # Footer: the melody spelled out once more, tidy and secondary.
    draw_text_centered(cv, "C - D - E - G - A - G - E - D",
                       WIDTH // 2, 884, 3, NAVY_SOFT)
    draw_text_centered(cv, "SHOW YOUR SYMPHONY PRELUDE NOTES",
                       WIDTH // 2, 922, 2, GOLD)
    return cv


# ---------------------------------------------------------------- PNG out
def png_bytes(cv):
    """Encode the RGB buffer as a PNG (filter 0 rows, zlib, CRC chunks)."""
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    cv = render()
    data = png_bytes(cv)
    written = []
    for path in ("/output/entry.png", "./output/entry.png"):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
            written.append(path)
        except OSError as exc:  # e.g. /output not writable locally; keep going
            print("skip %s: %s" % (path, exc), file=sys.stderr)
    if not written:
        print("error: could not write entry.png anywhere", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d)" % (", ".join(written),
                                          len(data), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
