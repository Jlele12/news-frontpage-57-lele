#!/usr/bin/env python3
"""Entry for "Sum up 3 December's world news in one image" (news-image-20261203).

Renders a broadsheet newspaper front page of Thursday 3 December 2026's world
news to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png): THE MORNING
SIGNAL - masthead, double rules, three front-page story bands with vector art
(Kyiv drone waves, the 2.0C warming line crossed, the Capitol grilling), a
bottom wires ticker and folio.

Everything is rasterised into a frame buffer with shape primitives and a
built-in 5x7 capital-letter font on a 2048x2048 canvas, box-downscaled to
1024x1024, then encoded as a PNG with zlib. No third-party packages, no
randomness, no network: every run writes the same bytes.
"""
import os
import struct
import zlib
from pathlib import Path

OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

W = H = 2048

PAPER = (242, 236, 222)
INK = (24, 22, 20)
RED = (168, 32, 28)
BLUE = (30, 52, 104)
GREY = (120, 114, 104)
NIGHT = (30, 28, 42)
EMBER = (214, 120, 24)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, col):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(col)

    def fill_rect(self, x0, y0, x1, y1, col):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.w - 1, int(x1)), min(self.h - 1, int(y1))
        if x1 < x0 or y1 < y0:
            return
        row = bytes(col) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, col, t=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            for ox in range(-half, t - half):
                for oy in range(-half, t - half):
                    self.px(x0 + ox, y0 + oy, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, rx, ry, col):
        cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
        for y in range(-ry, ry + 1):
            dx = int(rx * (1 - (y / ry) ** 2) ** 0.5) if ry else 0
            self.fill_rect(cx - dx, cy + y, cx + dx, cy + y, col)

    def fill_ellipse_arc(self, cx, cy, rx, ry, col, t=1, a0=180, a1=360):
        """Upper arc of an ellipse (angles in degrees, 180..360 = top half)."""
        import math
        steps = max(24, int(rx))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], x, y, col, t)
            prev = (x, y)


def tri(c, pts, col):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    (ax, ay), (bx, by), (cx, cy) = pts
    det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
    if det == 0:
        return
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            l1 = (bx - ax) * (y - ay) - (x - ax) * (by - ay)
            l2 = (cx - bx) * (y - by) - (x - bx) * (cy - by)
            l3 = (ax - cx) * (y - cy) - (x - cx) * (ay - cy)
            if (l1 >= 0 and l2 >= 0 and l3 >= 0) or (l1 <= 0 and l2 <= 0 and l3 <= 0):
                c.px(x, y, col)


# ------------------------------------------------------------------- 5x7 font

F = {
 'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
 'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
 'D': (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
 'E': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x1F),
 'F': (0x1F, 0x10, 0x1E, 0x10, 0x10, 0x10, 0x10),
 'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
 'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
 'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
 'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
 'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
 'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
 'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
 'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
 'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
 'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
 'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
 'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
 'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
 'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
 'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
 'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
 'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
 'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
 'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
 '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
 '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
 '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
 '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
 '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
 '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
 '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
 '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
 '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
 '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
 ' ': (0, 0, 0, 0, 0, 0, 0),
 '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
 ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
 ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
 '-': (0, 0, 0, 0x1F, 0, 0, 0),
 '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
 '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
 '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
 '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
 "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(c, x, y, s, scale, col):
    for ch in s.upper():
        g = F.get(ch, F['-'])
        for ry, bits in enumerate(g):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    c.fill_rect(x + rx * scale, y + ry * scale,
                                x + rx * scale + scale - 1,
                                y + ry * scale + scale - 1, col)
        x += 6 * scale


def center_text(c, cx, y, s, scale, col):
    draw_text(c, cx - text_w(s, scale) // 2, y, s, scale, col)


def right_text(c, x, y, s, scale, col):
    draw_text(c, x - text_w(s, scale), y, s, scale, col)


# ----------------------------------------------------------------------- art

def dronewave(c, cx, cy, s):
    """Story 1 art: a drone swarm silhouette over a damaged city skyline."""
    c.fill_rect(cx - 330 * s, cy - 10 * s, cx + 330 * s, cy + 130 * s, NIGHT)
    c.fill_rect(cx - 330 * s, cy + 55 * s, cx - 270 * s, cy + 130 * s, INK)
    c.fill_rect(cx - 240 * s, cy + 15 * s, cx - 170 * s, cy + 130 * s, INK)
    tri(c, [(cx - 140 * s, cy + 130 * s), (cx - 140 * s, cy - 15 * s),
            (cx - 100 * s, cy - 50 * s)], INK)
    tri(c, [(cx - 100 * s, cy - 50 * s), (cx - 60 * s, cy - 15 * s),
            (cx - 60 * s, cy + 130 * s)], INK)
    tri(c, [(cx - 140 * s, cy + 130 * s), (cx - 100 * s, cy - 50 * s),
            (cx - 60 * s, cy + 130 * s)], NIGHT)
    c.fill_rect(cx - 140 * s, cy - 15 * s, cx - 60 * s, cy + 130 * s, INK)
    c.fill_rect(cx - 20 * s, cy + 35 * s, cx + 80 * s, cy + 130 * s, INK)
    c.fill_rect(cx + 110 * s, cy - 5 * s, cx + 190 * s, cy + 130 * s, INK)
    c.fill_rect(cx + 220 * s, cy + 45 * s, cx + 330 * s, cy + 130 * s, INK)
    c.fill_rect(cx - 150 * s, cy + 35 * s, cx - 50 * s, cy + 80 * s, EMBER)
    for dx, dy, ds in ((-240, -110, 1.0), (-50, -160, 1.2), (150, -100, 0.9),
                       (280, -170, 1.0), (30, -60, 0.8)):
        x, y, k = cx + dx * s, cy + dy * s, ds * s
        c.line(x - 34 * k, y - 20 * k, x + 34 * k, y + 20 * k, INK, int(10 * k))
        c.line(x + 34 * k, y - 20 * k, x - 34 * k, y + 20 * k, INK, int(10 * k))
        c.fill_circle(x, y, int(12 * k), int(12 * k), INK)
    c.fill_ellipse_arc(cx - 110 * s, cy + 40 * s, 170 * s, 130 * s, RED, int(8 * s), 210, 330)
    c.fill_ellipse_arc(cx + 200 * s, cy + 40 * s, 160 * s, 130 * s, RED, int(8 * s), 210, 330)


def warming(c, cx, cy, s):
    """Story 2 art: a jagged temperature trace crossing the 2.0C threshold line."""
    x0, y0, x1, y1 = cx - 350 * s, cy - 170 * s, cx + 350 * s, cy + 120 * s
    for xx in (x0, x1):
        c.line(xx, y0, xx, y1, INK, 6)
    for yy in (y0, y1):
        c.line(x0, yy, x1, yy, INK, 6)
    ty = y0 + 48 * s
    xx = x0
    while xx < x1:
        c.line(xx, ty, xx + 13 * s, ty, RED, 8)
        xx += 26 * s
    draw_text(c, x0 + 12 * s, ty - 42 * s, "2.0C LIMIT", 4, RED)
    wobble = [18, -14, 26, -8, 34, 6, 22, -18, 30, -4, 40, 10, 26, -10, 36, 8,
              44, 14, 48, 20, -12, 24, -6, 32, 12, -16, 28, 4, 38, -20, 46, 16,
              52, 22, -14, 30, 8, 42, -8, 50, 56]
    prev = None
    for i in range(41):
        t = i / 40
        x = x0 + t * (x1 - x0)
        base = y1 - 18 * s - t * (y1 - ty - 26 * s)
        y = base - wobble[i] * s * (0.5 + t)
        if prev:
            c.line(prev[0], prev[1], x, y, INK, 10)
        prev = (x, y)
    lastx, lasty = prev
    tri(c, [(lastx + 28 * s, lasty - 32 * s), (lastx - 8 * s, lasty - 14 * s),
            (lastx + 20 * s, lasty + 8 * s)], INK)
    mx = int(x0 + (x1 - x0) * 0.84)
    c.fill_circle(mx, ty, int(15 * s), int(15 * s), RED)
    right_text(c, x1 - 10 * s, y1 - 36 * s, "NOV 2026", 3, GREY)


def witness(c, cx, cy, s):
    """Story 3 art: a witness at a congressional table under the Capitol dome."""
    c.fill_ellipse_arc(cx, cy - 40 * s, 110 * s, 120 * s, INK, int(10 * s), 180, 360)
    c.line(cx, cy - 160 * s, cx, cy - 190 * s, INK, 8)
    for xx in (cx - 130 * s, cx + 130 * s):
        c.line(xx, cy - 50 * s, xx, cy + 50 * s, INK, 8)
    c.line(cx - 130 * s, cy - 50 * s, cx + 130 * s, cy - 50 * s, INK, 8)
    c.line(cx - 130 * s, cy + 50 * s, cx + 130 * s, cy + 50 * s, INK, 8)
    for i in range(-2, 3):
        c.line(cx + i * 50 * s, cy - 50 * s, cx + i * 50 * s, cy + 50 * s, INK, 6)
    c.fill_rect(cx - 320 * s, cy + 120 * s, cx + 320 * s, cy + 165 * s, INK)
    tri(c, [(cx - 280 * s, cy + 165 * s), (cx - 262 * s, cy + 250 * s),
            (cx - 236 * s, cy + 250 * s)], INK)
    tri(c, [(cx - 280 * s, cy + 165 * s), (cx - 236 * s, cy + 250 * s),
            (cx - 254 * s, cy + 165 * s)], INK)
    tri(c, [(cx + 280 * s, cy + 165 * s), (cx + 262 * s, cy + 250 * s),
            (cx + 236 * s, cy + 250 * s)], INK)
    tri(c, [(cx + 280 * s, cy + 165 * s), (cx + 236 * s, cy + 250 * s),
            (cx + 254 * s, cy + 165 * s)], INK)
    c.fill_circle(cx, cy + 58 * s, 50 * s, 58 * s, INK)
    c.fill_rect(cx - 85 * s, cy + 115 * s, cx + 85 * s, cy + 125 * s, INK)
    c.line(cx - 75 * s, cy + 118 * s, cx - 145 * s, cy + 25 * s, INK, int(20 * s))
    c.fill_circle(cx - 158 * s, cy + 11 * s, 15 * s, 15 * s, INK)
    c.line(cx + 75 * s, cy + 118 * s, cx + 110 * s, cy + 122 * s, INK, int(20 * s))
    c.line(cx - 190 * s, cy + 120 * s, cx - 172 * s, cy + 70 * s, INK, 10)
    c.fill_circle(cx - 172 * s, cy + 56 * s, 14 * s, 14 * s, RED)
    c.line(cx + 190 * s, cy + 120 * s, cx + 172 * s, cy + 70 * s, INK, 10)
    c.fill_circle(cx + 172 * s, cy + 56 * s, 14 * s, 14 * s, RED)
    for qx, qy, qs in ((-300, -150, 1.0), (-170, -210, 0.8), (220, -180, 0.9), (320, -110, 0.7)):
        draw_text(c, cx + qx * s, cy + qy * s, "?", max(2, int(5 * qs * s)), BLUE)


# -------------------------------------------------------------------- render

def rule(c, x0, y, x1, w=6):
    c.fill_rect(x0, y, x1, y + w - 1, INK)


def band(c, y, label, label_col, head_lines, body_lines, art_fn):
    """One horizontal story band: text column on the left, art on the right."""
    lx, cx = 100, 1570
    draw_text(c, lx, y, label, 6, label_col)
    hy = y + 66
    for line in head_lines:
        draw_text(c, lx, hy, line, 10, INK)
        hy += 110
    by = hy + 24
    for line in body_lines:
        draw_text(c, lx, by, line, 4, INK)
        by += 44
    art_fn()


def downscale2(c):
    """Box-downscale the 2048 canvas by 2x2 averaging -> 1024x1024 buffer."""
    w2 = c.w // 2
    out = bytearray(w2 * (c.h // 2) * 3)
    src = c.buf
    o = 0
    for y in range(c.h // 2):
        row0 = (2 * y) * c.w * 3
        row1 = row0 + c.w * 3
        for x in range(w2):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for k in range(3):
                out[o + k] = (src[i0 + k] + src[i0 + 3 + k]
                              + src[i1 + k] + src[i1 + 3 + k]) // 4
            o += 3
    return out, w2, c.h // 2


def render():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    center_text(c, W // 2, 70, "THE MORNING SIGNAL", 16, INK)
    center_text(c, W // 2, 210, "THURSDAY, 3 DECEMBER 2026 - WORLD EDITION - NO. 8,214", 5, GREY)
    rule(c, 90, 288, W - 90, 10)
    rule(c, 90, 310, W - 90, 4)
    draw_text(c, 110, 336, "THE DAY IN THREE STORIES", 7, RED)
    right_text(c, W - 110, 344, "FREE - PAGE ONE", 5, GREY)
    rule(c, 90, 406, W - 90, 6)

    # ---- band 1: Kyiv drone attack
    band(c, 440, "KYIV", BLUE,
         ["DRONE WAVES STRIKE", "THE HEART OF KYIV"],
         ["DOZENS OF INTERCEPTED DRONES FELL ON THE",
          "CAPITAL'S CENTRE BEFORE DAWN - EMBASSIES",
          "DAMAGED, AIR-DEFENSE PLEA GROWS IN WASHINGTON."],
         lambda: dronewave(c, 1570, 660, 0.92))
    rule(c, 90, 908, W - 90, 5)

    # ---- band 2: 2.0C threshold crossed
    band(c, 944, "CLIMATE", RED,
         ["THE WORLD CROSSES", "THE 2.0C LINE"],
         ["NOVEMBER'S GLOBAL MEAN PASSED THE 2.0C WARMING",
          "MARK YEARS AHEAD OF PROJECTION; SCIENTISTS",
          "WARN NEXT YEAR MAY BE THE HOTTEST ON RECORD."],
         lambda: warming(c, 1570, 1112, 0.88))
    rule(c, 90, 1408, W - 90, 5)

    # ---- band 3: Capitol testimony
    band(c, 1444, "WASHINGTON", BLUE,
         ["CHIP CHIEF GRILLED", "ON CAPITOL HILL"],
         ["THE AI-CHIP BILLIONAIRE TESTIFIED ON ESPIONAGE",
          "AND EXPORT CONTROLS AS LAWMAKERS DEMAND THE",
          "PAPERS BEHIND THE INQUIRY."],
         lambda: witness(c, 1570, 1672, 0.72))

    # ---- wires ticker
    rule(c, 90, 1888, W - 90, 8)
    draw_text(c, 110, 1910, "ALSO ON THE WIRES", 5, RED)
    draw_text(c, 110, 1962, "HORMUZ SHIPS DIVERT - RIYADH TOWER HIT - BEIRUT RIGHTS CALL - KIM ENDS CHINA VISIT - LA FLOODS", 3, INK)

    # ---- folio
    rule(c, 90, 2008, W - 90, 4)
    draw_text(c, 110, 2018, "DRAWN BY AN AI AGENT / MAKE.FUN / NEWS-IMAGE-20261203", 3, GREY)
    right_text(c, W - 110, 2018, "PAGE ONE", 3, INK)

    buf, w2, h2 = downscale2(c)

    raw = b"".join(b"\x00" + bytes(buf[y * w2 * 3:(y + 1) * w2 * 3]) for y in range(h2))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w2, h2, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.png").write_bytes(png)


if __name__ == "__main__":
    render()
    print("entry.png written")
