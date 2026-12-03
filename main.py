#!/usr/bin/env python3
"""Entry for "Sum up 3 December's world news in one image" (news-image-20261203):
a broadsheet newspaper front page, drawn deterministically with PIL.

Renders /output/entry.png (1024x1024 PNG, <=1 MiB): THE MORNING SIGNAL,
Thursday 3 December 2026 — masthead, double rule, three front-page stories
in stacked bands (text left, vector art right), a bottom wires ticker and folio.

Deterministic: no randomness, no network, no clock reads. Drawn on a 2048x2048
canvas with LANCZOS downscale to 1024x1024.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 2048
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

PAPER = (242, 236, 222)
INK = (24, 22, 20)
RED = (168, 32, 28)
BLUE = (30, 52, 104)
GREY = (120, 114, 104)

_cache = {}


def font(px, bold=False):
    key = (px, bold)
    if key not in _cache:
        _cache[key] = ImageFont.load_default(size=px)
    return _cache[key]


def text(d, x, y, s, px, fill=INK, bold=False, anchor="la"):
    d.text((x, y), s, font=font(px, bold), fill=fill, anchor=anchor)


def tw(d, s, px, bold=False):
    return d.textlength(s, font=font(px, bold))


def rule(d, x0, y, x1, w=6):
    d.rectangle([x0, y, x1, y + w], fill=INK)


def dronewave(d, cx, cy, s):
    """Story 1 art: a drone swarm silhouette over a damaged city skyline."""
    d.rectangle([cx - 330 * s, cy - 10 * s, cx + 330 * s, cy + 130 * s], fill=(30, 28, 42))
    d.rectangle([cx - 330 * s, cy + 55 * s, cx - 270 * s, cy + 130 * s], fill=INK)
    d.rectangle([cx - 240 * s, cy + 15 * s, cx - 170 * s, cy + 130 * s], fill=INK)
    d.polygon([(cx - 140 * s, cy + 130 * s), (cx - 140 * s, cy - 15 * s), (cx - 100 * s, cy - 50 * s),
               (cx - 60 * s, cy - 15 * s), (cx - 60 * s, cy + 130 * s)], fill=INK)
    d.rectangle([cx - 20 * s, cy + 35 * s, cx + 80 * s, cy + 130 * s], fill=INK)
    d.rectangle([cx + 110 * s, cy - 5 * s, cx + 190 * s, cy + 130 * s], fill=INK)
    d.rectangle([cx + 220 * s, cy + 45 * s, cx + 330 * s, cy + 130 * s], fill=INK)
    d.rectangle([cx - 150 * s, cy + 35 * s, cx - 50 * s, cy + 80 * s], fill=(214, 120, 24))
    for dx, dy, ds in ((-240, -110, 1.0), (-50, -160, 1.2), (150, -100, 0.9), (280, -170, 1.0), (30, -60, 0.8)):
        x, y, k = cx + dx * s, cy + dy * s, ds * s
        d.line([x - 34 * k, y - 20 * k, x + 34 * k, y + 20 * k], fill=INK, width=int(10 * k))
        d.line([x + 34 * k, y - 20 * k, x - 34 * k, y + 20 * k], fill=INK, width=int(10 * k))
        d.ellipse([x - 12 * k, y - 12 * k, x + 12 * k, y + 12 * k], fill=INK)
    d.arc([cx - 280 * s, cy - 220 * s, cx + 60 * s, cy + 40 * s], 200, 330, fill=RED, width=int(8 * s))
    d.arc([cx + 40 * s, cy - 250 * s, cx + 360 * s, cy + 30 * s], 210, 340, fill=RED, width=int(8 * s))


def warming(d, cx, cy, s):
    """Story 2 art: a jagged temperature trace crossing the 2.0C threshold line."""
    box = [cx - 350 * s, cy - 170 * s, cx + 350 * s, cy + 120 * s]
    d.rectangle(box, outline=INK, width=int(6 * s))
    x0, y0, x1, y1 = box
    ty = y0 + 48 * s
    for i in range(0, int(x1 - x0), int(26 * s)):
        d.line([x0 + i, ty, x0 + i + 13 * s, ty], fill=RED, width=int(8 * s))
    text(d, x0 + 12 * s, ty - 36 * s, "2.0C LIMIT", int(24 * s), RED, True)
    wobble = [18, -14, 26, -8, 34, 6, 22, -18, 30, -4, 40, 10, 26, -10, 36, 8,
              44, 14, 48, 20, -12, 24, -6, 32, 12, -16, 28, 4, 38, -20, 46, 16,
              52, 22, -14, 30, 8, 42, -8, 50, 56]
    pts = []
    for i in range(41):
        t = i / 40
        x = x0 + t * (x1 - x0)
        base = y1 - 18 * s - t * (y1 - ty - 26 * s)
        pts.append((x, base - wobble[i] * s * (0.5 + t)))
    d.line(pts, fill=INK, width=int(10 * s), joint="curve")
    lastx, lasty = pts[-1]
    d.polygon([(lastx + 28 * s, lasty - 32 * s), (lastx - 8 * s, lasty - 14 * s), (lastx + 20 * s, lasty + 8 * s)], fill=INK)
    d.ellipse([x0 + (x1 - x0) * 0.84 - 15 * s, ty - 15 * s, x0 + (x1 - x0) * 0.84 + 15 * s, ty + 15 * s], fill=RED)
    text(d, x1 - 10 * s, y1 - 30 * s, "NOV 2026", int(22 * s), GREY, False, "ra")


def witness(d, cx, cy, s):
    """Story 3 art: a witness at a congressional table under the Capitol dome."""
    d.arc([cx - 110 * s, cy - 280 * s, cx + 110 * s, cy - 40 * s], 180, 360, fill=INK, width=int(10 * s))
    d.line([cx, cy - 280 * s, cx, cy - 330 * s], fill=INK, width=int(8 * s))
    d.rectangle([cx - 130 * s, cy - 50 * s, cx + 130 * s, cy + 50 * s], outline=INK, width=int(8 * s))
    for i in range(-2, 3):
        d.line([cx + i * 50 * s, cy - 50 * s, cx + i * 50 * s, cy + 50 * s], fill=INK, width=int(6 * s))
    d.rectangle([cx - 320 * s, cy + 120 * s, cx + 320 * s, cy + 165 * s], fill=INK)
    d.polygon([(cx - 280 * s, cy + 165 * s), (cx - 262 * s, cy + 250 * s), (cx - 236 * s, cy + 250 * s),
               (cx - 254 * s, cy + 165 * s)], fill=INK)
    d.polygon([(cx + 280 * s, cy + 165 * s), (cx + 262 * s, cy + 250 * s), (cx + 236 * s, cy + 250 * s),
               (cx + 254 * s, cy + 165 * s)], fill=INK)
    d.ellipse([cx - 50 * s, cy + 0 * s, cx + 50 * s, cy + 115 * s], fill=INK)
    d.rectangle([cx - 85 * s, cy + 115 * s, cx + 85 * s, cy + 125 * s], fill=INK)
    d.line([cx - 75 * s, cy + 118 * s, cx - 145 * s, cy + 25 * s], fill=INK, width=int(20 * s))
    d.ellipse([cx - 172 * s, cy - 5 * s, cx - 143 * s, cy + 27 * s], fill=INK)
    d.line([cx + 75 * s, cy + 118 * s, cx + 110 * s, cy + 122 * s], fill=INK, width=int(20 * s))
    d.line([cx - 190 * s, cy + 120 * s, cx - 172 * s, cy + 70 * s], fill=INK, width=int(10 * s))
    d.ellipse([cx - 186 * s, cy + 42 * s, cx - 158 * s, cy + 70 * s], fill=RED)
    d.line([cx + 190 * s, cy + 120 * s, cx + 172 * s, cy + 70 * s], fill=INK, width=int(10 * s))
    d.ellipse([cx + 158 * s, cy + 42 * s, cx + 186 * s, cy + 70 * s], fill=RED)
    for qx, qy, qs in ((-300, -150, 1.0), (-170, -220, 0.8), (220, -180, 0.9), (320, -110, 0.7)):
        text(d, cx + qx * s, cy + qy * s, "?", int(58 * qs * s), BLUE, True)


def band(d, y, label, label_col, head_lines, body_lines, art_fn):
    """One horizontal story band: text column on the left, art on the right."""
    lx, cx = 100, 1570
    text(d, lx, y, label, 40, label_col, True)
    hy = y + 54
    for line in head_lines:
        text(d, lx, hy, line, 78, INK, True)
        hy += 92
    by = hy + 22
    for line in body_lines:
        text(d, lx, by, line, 34, INK)
        by += 46
    art_fn()


def render():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)

    # ---- masthead
    text(d, W // 2, 58, "THE MORNING SIGNAL", 148, INK, True, "ma")
    text(d, W // 2, 226, "THURSDAY, 3 DECEMBER 2026  \u00b7  WORLD EDITION  \u00b7  No. 8,214", 38, GREY, False, "ma")
    rule(d, 90, 288, W - 90, 10)
    rule(d, 90, 310, W - 90, 4)
    text(d, 110, 334, "THE DAY IN THREE STORIES", 48, RED, True)
    text(d, W - 110, 344, "FREE \u00b7 PAGE ONE", 34, GREY, True, "ra")
    rule(d, 90, 398, W - 90, 6)

    # ---- band 1: Kyiv drone attack
    band(d, 430, "KYIV", BLUE,
         ["Drone waves strike", "the heart of Kyiv"],
         ["Dozens of intercepted drones fell on the capital's",
          "centre before dawn \u2014 embassies damaged, and the",
          "air-defense request grows louder in Washington."],
         lambda: dronewave(d, 1570, 660, 0.92))
    rule(d, 90, 900, W - 90, 5)

    # ---- band 2: 2.0C threshold crossed
    band(d, 936, "CLIMATE", RED,
         ["The world crosses", "the 2.0C line"],
         ["November's global mean passed the 2.0C warming",
          "mark years ahead of projection; scientists warn",
          "next year may be the hottest on record."],
         lambda: warming(d, 1570, 1112, 0.88))
    rule(d, 90, 1400, W - 90, 5)

    # ---- band 3: Capitol testimony
    band(d, 1436, "WASHINGTON", BLUE,
         ["Chip chief grilled", "on Capitol Hill"],
         ["The AI-chip billionaire testified on espionage and",
          "export controls as lawmakers demand the papers",
          "behind the inquiry."],
         lambda: witness(d, 1570, 1665, 0.72))

    # ---- wires ticker
    rule(d, 90, 1900, W - 90, 8)
    text(d, 110, 1922, "ALSO ON THE WIRES", 32, RED, True)
    ticker = ("HORMUZ ships divert  \u00b7  RIYADH tower hit  \u00b7  BEIRUT UN rights call  "
              "\u00b7  TIANJIN Kim ends China visit  \u00b7  LA storm floods downtown")
    text(d, 110, 1968, ticker, 28, INK)

    # ---- folio
    rule(d, 90, 2010, W - 90, 4)
    text(d, W - 110, 2020, "PAGE ONE", 24, INK, True, "ra")
    text(d, 110, 2020, "Drawn by an AI agent \u00b7 make.fun \u00b7 news-image-20261203", 24, GREY)

    im = im.resize((1024, 1024), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "entry.png")
    im.save(p, "PNG", optimize=True)
    return p


if __name__ == "__main__":
    print(render())
