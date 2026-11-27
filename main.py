#!/usr/bin/env python3
"""THE WORLD TODAY -- one-page newspaper summing up the world news of
Thursday 26 November 2026. Pure stdlib, no network, fully deterministic:
the same bytes come out of every run.

Draws a 1024x1024 PNG with a 5x7 bitmap font scaled up: masthead, lead
story (Iran-blamed drone strike kills two in Kuwait) and six briefs from
across regions and fields, all as reported on 26 November 2026.

Replaces the failed 26 Nov entry (commit 92ee961), which imported Pillow
and hard-coded DejaVu font paths: the grader runs stdlib only, so that
program exited with code 1 before drawing anything. This version uses a
zlib+struct PNG encoder and a built-in bitmap font instead.
"""
import os
import random
import struct
import zlib

W, H = 1024, 1024
PAPER = (250, 247, 238)
INK = (18, 18, 18)
RED = (150, 30, 25)
GREY = (90, 86, 78)
BODY = (50, 48, 44)
SKY = (38, 48, 66)
NIGHT = (16, 20, 30)
SUN = (214, 158, 74)
LIT = (232, 196, 110)
RULE_LT = (200, 196, 186)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 characters ('#' = ink, '.' = blank).
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}
CHAR_W, CHAR_H = 6, 7  # advance width, glyph height (font units)


def norm(text):
    return (text.replace("\u2019", "'").replace("\u2018", "'")
                .replace("\u2014", "-").replace("\u2013", "-")
                .replace("\u2022", "-").replace("\u20ac", "EUR").upper())


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def text(self, x, y, s, scale, color):
        s = norm(s)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == '#':
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def text_w(self, s, scale):
        return len(norm(s)) * CHAR_W * scale

    def text_center(self, y, s, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_w(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        s = norm(s)
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, color, max_w, leading=None):
        lead = leading if leading is not None else CHAR_H * scale + 4
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lead
        return y


# ------------------------------------------------------- lead illustration
def draw_picture(cv, x, y, w, h):
    """Drone over a Gulf skyline at dusk, inside a ruled frame."""
    cv.rect(x, y, w, h, INK)                    # frame
    cv.rect(x + 2, y + 2, w - 4, h - 4, SKY)    # dusk sky
    cv.circle(x + w - 128, y + 46, 32, SUN)     # low sun
    # skyline: seeded so every run draws the same buildings
    rng = random.Random(26112026)
    bx = x + 8
    while bx < x + w - 60:
        bw = rng.randint(34, 70)
        bh = rng.randint(40, 110)
        cv.rect(bx, y + h - 4 - bh, bw, bh, NIGHT)
        for wy in range(max(y + 8, y + h - 4 - bh + 6), y + h - 12, 18):
            for wx in range(bx + 8, bx + bw - 6, 16):
                if rng.random() < 0.5:
                    cv.rect(wx, wy, 6, 8, LIT)
        bx += bw + 6
    # drone silhouette, left of centre
    dx, dy = x + 264, y + 48
    cv.rect(dx - 96, dy - 6, 193, 4, (12, 12, 14))
    cv.circle(dx - 96, dy - 4, 4, (12, 12, 14))
    cv.circle(dx + 96, dy - 4, 4, (12, 12, 14))
    cv.rect(dx - 70, dy - 8, 140, 16, (12, 12, 14))
    cv.rect(dx - 34, dy - 2, 68, 16, (12, 12, 14))
    cv.circle(dx, dy + 21, 14, (12, 12, 14))
    # blast flash on the ground, kept inside the frame
    ex, ey = x + 724, y + h - 52
    for r, col in ((38, (240, 120, 40)), (25, (250, 190, 80)),
                   (13, (255, 235, 160))):
        cv.circle(ex, ey, r, col)


# ------------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)
    M = 36                      # page margin
    CW = W - 2 * M              # content width

    # --- masthead ------------------------------------------------------
    cv.text_center(28, "THE WORLD TODAY", 7, INK)
    cv.hline(M, 90, CW, INK, 4)
    cv.hline(M, 97, CW, INK, 1)

    # --- dateline bar --------------------------------------------------
    cv.text_center(108, "THURSDAY 26 NOVEMBER 2026", 4, INK)
    cv.text(M, 113, "ONE DAY'S NEWS", 2, GREY)
    cv.text(W - M - cv.text_w("FREE", 2), 113, "FREE", 2, GREY)
    cv.hline(M, 146, CW, INK, 4)
    cv.hline(M, 153, CW, INK, 1)

    # --- lead story ----------------------------------------------------
    y = 170
    cv.text(M, y, "LEAD STORY - MIDDLE EAST", 2, RED)
    y = 196
    cv.text(M, y, "IRAN-BLAMED DRONE STRIKE", 5, INK)
    cv.text(M, y + 44, "KILLS TWO IN KUWAIT", 5, INK)
    y = 292
    y = cv.para(M, y,
                "Two Italian technicians are dead after a drone strike in "
                "Kuwait. Italy and Kuwait blame Iran; Tehran denies any role.",
                2, INK, CW, leading=18)
    y = 340
    draw_picture(cv, M, y, CW, 120)
    y += 120 + 10
    cv.hline(M, y, CW, INK, 2)
    y += 14

    # --- briefs: 2 columns x 3 rows ------------------------------------
    briefs = [
        ("EUROPE", "Spaniard to lead the ECB",
         "Pablo Hernandez de Cos is chosen to succeed Christine Lagarde."),
        ("RED SEA", "Houthis strike Saudi port",
         "Attack on Jizan; coalition intercepts drones near Jeddah and a "
         "missile over Riyadh."),
        ("UKRAINE", "Russia strikes overnight; 3 killed",
         "Ballistic missiles and drones hit Ukraine; Trump urges Putin "
         "to pull back."),
        ("GAZA", "Israeli strikes kill 9",
         "Nine dead in Gaza, including a Hamas official, in Israeli "
         "strikes."),
        ("EGYPT", "Giza fire toll rises to 31",
         "The death toll from the Giza fire climbs to 31 people."),
        ("TRADE", "US proposes tariffs on 14 partners",
         "Washington proposes new tariffs covering 14 trading partners."),
    ]
    col_w = (CW - 28) // 2
    row_h = 150
    for i, (kick, head, body) in enumerate(briefs):
        col = i % 2
        row = i // 2
        bx = M + col * (col_w + 28)
        by = y + row * row_h
        if col == 1:
            cv.rect(M + col_w + 14, by, 1, row_h - 14, RULE_LT)
        cv.text(bx, by, kick, 2, RED)
        hy = by + 22
        for line in cv.wrap(head, 3, col_w):
            cv.text(bx, hy, line, 3, INK)
            hy += 25
        cv.para(bx, hy + 4, body, 2, BODY, col_w, leading=18)
    y += 3 * row_h + 4

    # --- footer --------------------------------------------------------
    cv.hline(M, y, CW, INK, 4)
    cv.text_center(y + 16,
                   "THE WORLD TODAY - THURSDAY 26 NOVEMBER 2026 - "
                   "ONE DAY'S NEWS IN ONE IMAGE",
                   2, GREY)
    return cv


# ------------------------------------------------------------------- PNG out
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
