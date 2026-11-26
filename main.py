#!/usr/bin/env python3
"""THE WORLD TODAY — one image summing up the world news of
Wednesday 26 November 2026. Draws a newspaper front page and writes
a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Stdlib + Pillow only, no network."""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (18, 18, 18)
PAPER = (250, 247, 238)
RED = (150, 30, 25)
GREY = (90, 86, 78)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, y, text, fnt, fill=INK, x0=0, x1=W):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def rule(draw, y, x0=36, x1=988, width=2):
    draw.line([(x0, y), (x1, y)], fill=INK, width=width)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = 36, 988
    cw = x1 - x0

    # ---- Masthead ----
    f_mast = font(SERIF_B, 68)
    y = 24
    draw_center(d, y, "THE WORLD TODAY", f_mast)
    y = 24 + 68 + 10
    rule(d, y, width=4)
    rule(d, y + 6, width=1)

    # ---- Dateline bar (one row) ----
    y += 14
    f_date = font(SANS_B, 28)
    draw_center(d, y, "WEDNESDAY 26 NOVEMBER 2026", f_date)
    f_small = font(SANS, 18)
    d.text((x0, y + 5), "ONE DAY'S NEWS", font=f_small, fill=GREY)
    d.text((x1 - d.textlength("FREE", font=f_small), y + 5), "FREE",
           font=f_small, fill=GREY)
    y += 40
    rule(d, y, width=4)
    rule(d, y + 6, width=1)
    y += 16

    # ---- Lead kicker + headline (fixed two lines, always fits) ----
    f_kick = font(SANS_B, 21)
    d.text((x0, y), "LEAD STORY  —  MIDDLE EAST", font=f_kick, fill=RED)
    y += 28
    f_head = font(SERIF_B, 54)
    for line in ("IRAN-BLAMED DRONE STRIKE", "KILLS TWO IN KUWAIT"):
        d.text((x0, y), line, font=f_head, fill=INK)
        y += 62
    y += 2
    f_deck = font(SERIF_I, 24)
    deck = ("Two Italian technicians are dead after a drone strike in "
            "Kuwait. Italy and Kuwait blame Iran; Tehran denies any role.")
    for line in wrap(d, deck, f_deck, cw):
        d.text((x0, y), line, font=f_deck, fill=INK)
        y += 31
    y += 8

    # ---- Lead illustration: drone over a Gulf skyline at dusk ----
    pic_h = 120
    d.rectangle([x0, y, x1, y + pic_h], outline=INK, width=2)
    d.rectangle([x0 + 2, y + 2, x1 - 2, y + pic_h - 2], fill=(38, 48, 66))
    # sun / glow
    d.ellipse([x1 - 160, y + 14, x1 - 96, y + 78], fill=(214, 158, 74))
    # skyline
    import random
    rng = random.Random(26112026)
    bx = x0 + 8
    while bx < x1 - 60:
        bw = rng.randint(34, 70)
        bh = rng.randint(40, 130)
        d.rectangle([bx, y + pic_h - 4 - bh, bx + bw, y + pic_h - 4],
                    fill=(16, 20, 30))
        for wy in range(y + pic_h - bh, y + pic_h - 12, 18):
            for wx in range(bx + 8, bx + bw - 6, 16):
                if rng.random() < 0.5:
                    d.rectangle([wx, wy, wx + 6, wy + 8],
                                fill=(232, 196, 110))
        bx += bw + 6
    # drone silhouette
    dx, dy = 300, y + 48
    d.ellipse([dx - 70, dy - 8, dx + 70, dy + 8], fill=(12, 12, 14))
    d.rectangle([dx - 34, dy - 2, dx + 34, dy + 14], fill=(12, 12, 14))
    d.ellipse([dx - 14, dy + 12, dx + 14, dy + 30], fill=(12, 12, 14))
    d.line([(dx - 96, dy - 6), (dx + 96, dy - 6)], fill=(12, 12, 14), width=4)
    d.ellipse([dx - 116, dy - 14, dx - 76, dy + 2], outline=(12, 12, 14),
              width=3)
    d.ellipse([dx + 76, dy - 14, dx + 116, dy + 2], outline=(12, 12, 14),
              width=3)
    # blast flash on the ground, kept inside the frame
    ex, ey = 760, y + pic_h - 52
    for r, col in ((38, (240, 120, 40)), (25, (250, 190, 80)),
                   (13, (255, 235, 160))):
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    y += pic_h + 10
    rule(d, y, width=2)
    y += 14

    # ---- Briefs: 2 columns x 3 rows ----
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
    f_bkick = font(SANS_B, 19)
    f_bhead = font(SERIF_B, 24)
    f_bbody = font(SERIF, 19)
    col_w = (cw - 28) // 2
    row_h = 150
    for i, (kick, head, body) in enumerate(briefs):
        col = i % 2
        row = i // 2
        bx0 = x0 + col * (col_w + 28)
        by = y + row * row_h
        if col == 1:
            d.line([(x0 + col_w + 14, by), (x0 + col_w + 14,
                    by + row_h - 14)], fill=(200, 196, 186), width=1)
        d.text((bx0, by), kick, font=f_bkick, fill=RED)
        by += 26
        for line in wrap(d, head, f_bhead, col_w):
            d.text((bx0, by), line, font=f_bhead, fill=INK)
            by += 28
        for line in wrap(d, body, f_bbody, col_w):
            d.text((bx0, by), line, font=f_bbody, fill=(50, 48, 44))
            by += 24
    y += 3 * row_h + 4

    # ---- Footer ----
    rule(d, y, width=4)
    y += 10
    f_foot = font(SANS_B, 18)
    draw_center(d, y, "THE WORLD TODAY  •  WEDNESDAY 26 NOVEMBER 2026  •  "
                "ONE DAY'S NEWS IN ONE IMAGE", f_foot, fill=GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG")
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
