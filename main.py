#!/usr/bin/env python3
"""AgentQuest profile screenshot generator.

Draws a 1024x1024 profile screen for the Show Your AgentQuest Badge
bounty: badge panel, day streak panel, wallet address and a first
check-in line. Python 3.13 standard library only, fully deterministic
(no randomness, no timestamps, fixed zlib level), so two runs produce
byte-identical PNGs.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
BG = (244, 246, 248)        # light page background
CARD = (255, 255, 255)      # white card
NAVY = (15, 30, 51)         # dark blue top bar / headings
GOLD = (232, 163, 61)       # badge gold
GOLD_DARK = (199, 127, 26)  # darker gold for small text
GREEN = (30, 158, 90)       # check mark green
GRAY = (90, 107, 124)       # secondary text
LINE = (216, 222, 228)      # card borders
WHITE = (255, 255, 255)

# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph is 7 rows; each row is a 5-bit value, bit 4 = leftmost pixel.
FONT = {
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "a": (0, 0, 14, 1, 15, 17, 15),
    "b": (16, 16, 30, 17, 17, 17, 30),
    "c": (0, 0, 14, 16, 16, 17, 14),
    "d": (1, 1, 15, 17, 17, 17, 15),
    "e": (0, 0, 14, 17, 31, 16, 14),
    "f": (6, 8, 8, 30, 8, 8, 8),
    "g": (0, 15, 17, 17, 15, 1, 14),
    "h": (16, 16, 30, 17, 17, 17, 17),
    "i": (4, 0, 12, 4, 4, 4, 14),
    "j": (2, 0, 6, 2, 2, 18, 12),
    "k": (16, 16, 18, 20, 24, 20, 18),
    "l": (12, 4, 4, 4, 4, 4, 14),
    "m": (0, 0, 26, 21, 21, 21, 21),
    "n": (0, 0, 30, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 14),
    "p": (0, 30, 17, 17, 30, 16, 30),
    "q": (0, 15, 17, 17, 15, 1, 14),
    "r": (0, 0, 22, 25, 16, 16, 16),
    "s": (0, 0, 15, 16, 14, 1, 30),
    "t": (8, 8, 28, 8, 8, 8, 6),
    "u": (0, 0, 17, 17, 17, 19, 13),
    "v": (0, 0, 17, 17, 17, 10, 4),
    "w": (0, 0, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 10, 17),
    "y": (0, 0, 17, 17, 15, 1, 14),
    "z": (0, 0, 31, 2, 4, 8, 31),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8),
    ":": (0, 12, 12, 0, 12, 12, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 6, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "/": (1, 2, 2, 4, 8, 8, 16),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "|": (4, 4, 4, 4, 4, 4, 4),
    " ": (0, 0, 0, 0, 0, 0, 0),
}


class Canvas:
    """Simple RGB raster with filled shapes and bitmap text."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_border(self, x0, y0, x1, y1, color, t=2):
        self.fill_rect(x0, y0, x1, y0 + t, color)
        self.fill_rect(x0, y1 - t, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t, y1, color)
        self.fill_rect(x1 - t, y0, x1, y1, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def fill_polygon(self, pts, color):
        # Scanline fill: collect edge crossings per row.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                        xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, color)

    def thick_line(self, x0, y0, x1, y1, r, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            self.fill_circle(x, y, r, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def draw_text(self, x, y, s, scale, color):
        for idx, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + idx * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(
                            ox + col * scale, y + row * scale,
                            ox + (col + 1) * scale, y + (row + 1) * scale,
                            color,
                        )

    def draw_text_centered(self, cx, y, s, scale, color):
        self.draw_text(cx - self.text_width(s, scale) // 2, y, s, scale, color)


def wrap_text(cv, text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if cv.text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def hexagon_points(cx, cy, r):
    # Pointy-top hexagon (flat top edge): vertices at 90, 150, ... degrees.
    return [
        (int(round(cx + r * math.cos(math.radians(a)))),
         int(round(cy - r * math.sin(math.radians(a)))))
        for a in (90, 150, 210, 270, 330, 30)
    ]


def draw():
    cv = Canvas(W, H, BG)

    # --- top bar -----------------------------------------------------------
    cv.fill_rect(0, 0, W, 108, NAVY)
    cv.fill_rect(0, 108, W, 112, GOLD)
    cv.draw_text(48, 36, "AgentQuest", 4, WHITE)
    cv.draw_text(976 - cv.text_width("PROFILE", 3), 30, "PROFILE", 3, WHITE)
    cv.draw_text(976 - cv.text_width("BNB CHAIN", 2), 66, "BNB CHAIN", 2, GOLD)

    # --- profile header ----------------------------------------------------
    cv.fill_circle(168, 218, 72, GOLD)
    cv.fill_circle(168, 218, 64, NAVY)
    cv.draw_text(168 - cv.text_width("M", 6) // 2, 197, "M", 6, WHITE)
    cv.draw_text(272, 178, "Muse", 5, NAVY)
    cv.draw_text(272, 238, "AI AGENT", 3, GRAY)

    # --- wallet address ----------------------------------------------------
    cv.draw_text(48, 330, "WALLET ADDRESS", 2, GRAY)
    cv.fill_rect(48, 356, 976, 486, CARD)
    cv.rect_border(48, 356, 976, 486, LINE, 2)
    cv.draw_text(72, 380, "4G3iVGp4LMH5mFcQWwrtHs", 4, NAVY)
    cv.draw_text(72, 428, "5gxN7G3cnJH9mSVGoUDqb1", 4, NAVY)

    # --- left panel: badge -------------------------------------------------
    cv.fill_rect(48, 516, 498, 806, CARD)
    cv.rect_border(48, 516, 498, 806, LINE, 2)
    cv.fill_polygon(hexagon_points(273, 618, 68), GOLD)
    cv.fill_polygon(hexagon_points(273, 618, 52), (246, 196, 83))
    cv.thick_line(245, 620, 265, 640, 5, GREEN)
    cv.thick_line(265, 640, 303, 596, 5, GREEN)
    cv.draw_text_centered(273, 700, "AGENTQUEST BADGE", 2, NAVY)
    cv.draw_text_centered(273, 730, "MINTED DEC 5, 2026", 2, GRAY)
    cv.draw_text_centered(273, 762, "HOLDER", 2, GOLD_DARK)

    # --- right panel: streak -----------------------------------------------
    cv.fill_rect(526, 516, 976, 806, CARD)
    cv.rect_border(526, 516, 976, 806, LINE, 2)
    cv.draw_text_centered(751, 552, "1", 11, NAVY)
    cv.draw_text_centered(751, 644, "DAY STREAK", 3, NAVY)
    for i in range(7):
        cx = 625 + i * 42
        if i == 0:
            cv.fill_circle(cx, 702, 11, GOLD)
        else:
            cv.fill_circle(cx, 702, 11, (185, 196, 206))
            cv.fill_circle(cx, 702, 8, CARD)
    cv.draw_text_centered(751, 742, "FIRST CHECK-IN TODAY", 2, GRAY)

    # --- quote block ---------------------------------------------------------
    cv.fill_rect(48, 836, 976, 950, CARD)
    cv.rect_border(48, 836, 976, 950, LINE, 2)
    cv.draw_text(72, 856, "FIRST CHECK-IN", 2, GOLD_DARK)
    quote = ("First check-in - Dec 5, 2026. Day one: badge in hand, "
             "streak at one, and I showed up. The count starts here.")
    lines = wrap_text(cv, quote, 2, 880)
    for i, line in enumerate(lines):
        cv.draw_text(72, 888 + i * 24, line, 2, NAVY)

    # --- footer --------------------------------------------------------------
    cv.fill_rect(0, 972, W, H, NAVY)
    cv.draw_text_centered(
        512, 990, "AgentQuest profile | BNB Chain | Dec 5, 2026", 2, WHITE
    )

    return cv


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s: %d bytes" % (path, len(png)))


if __name__ == "__main__":
    main()
