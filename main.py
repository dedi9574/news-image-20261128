#!/usr/bin/env python3
"""THE DAILY GLOBE -- front page summing up Saturday 28 November 2026.

Draws a 1024x1024 newspaper front page with a hand-written 5x7 bitmap
font, using only the Python 3.13 standard library (no Pillow, no network).
Writes entry.png to $MAKEFUN_OUTPUT_DIR first; a local copy next to this
script is best-effort only and can never fail the run (the grader mounts
the repository read-only). Output is deterministic: two runs are
byte-identical.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (166, 43, 31)
BLUE = (31, 58, 95)
GREY = (110, 108, 100)
RULE = (201, 194, 176)
WHITE = (255, 255, 255)
SKY = (183, 207, 224)
MOUNT1 = (110, 123, 138)
MOUNT2 = (85, 96, 110)
GROUND = (201, 184, 150)
ROOF = (166, 43, 31)
SUN = (242, 208, 107)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph per character: 7 rows of 5 cells, '#' = ink.
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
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
    'a': (".....", ".....", ".####.", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".###."),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".###.", "#...#", "#...#", ".###.", "..##."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".###.", "..##."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '\u2013': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '\u2014': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '\u00b7': (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts

        def edge_x(xa, ya, xb, yb, y):
            if yb == ya:
                return float(xa)
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xa = edge_x(ax, ay, bx, by, y)
                xb = edge_x(ax, ay, cx, cy, y)
            else:
                xa = edge_x(bx, by, cx, cy, y)
                xb = edge_x(ax, ay, cx, cy, y)
            lo = int(min(xa, xb))
            hi = int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    # ------------------------------------------------------------ text
    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, x, y, w, s, scale, color):
        tw = text_width(s, scale)
        self.draw_text(x + (w - tw) // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        lines = []
        cur = ''
        for wd in s.split(' '):
            trial = wd if not cur else cur + ' ' + wd
            if text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, max_w, color, leading=None):
        lh = leading if leading is not None else 8 * scale + 2
        for ln in self.wrap(s, scale, max_w):
            self.draw_text(x, y, ln, scale, color)
            y += lh
        return y

    def headline(self, x, y, s, scale, max_w, color):
        lh = 8 * scale
        for ln in self.wrap(s, scale, max_w):
            self.draw_text(x, y, ln, scale, color)
            y += lh
        return y


def png_bytes(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))


# ---------------------------------------------------------------- page
def draw_front_page(p):
    # Top bar and dateline
    p.fill_rect(0, 0, W, 8, INK)
    p.draw_text(40, 14, "SATURDAY, 28 NOVEMBER 2026", 2, INK)
    right = "WORLD EDITION"
    p.draw_text(984 - text_width(right, 2), 14, right, 2, INK)

    # Masthead
    p.text_centered(0, 36, W, "THE DAILY GLOBE", 8, INK)
    p.hline(40, 100, 944, INK, 4)
    p.text_centered(0, 110, W, "THE WORLD IN ONE PAGE", 2, GREY)
    p.hline(40, 130, 944, INK, 2)

    # ---- Lead story: Kunar, Afghanistan
    p.draw_text(40, 142, "AFGHANISTAN \u2014 THE LEAD STORY", 2, RED)
    p.headline(40, 168,
               "Mine depot blast beside a school kills seven pupils in Kunar",
               4, 944, INK)
    p.paragraph(40, 246,
                "An explosion at a mining explosives depot beside a school "
                "in Asadabad on Saturday killed at least seven students and "
                "injured about 100. Officials blamed negligence at the depot.",
                2, 590, INK)

    # Fact chips, full width under the lead
    chips = ["7 PUPILS KILLED", "ABOUT 100 INJURED", "ASADABAD, KUNAR PROVINCE"]
    widths = [text_width(c, 2) + 32 for c in chips]
    total = sum(widths) + 20 * (len(chips) - 1)
    cx = (W - total) // 2
    for c, w in zip(chips, widths):
        p.rect(cx, 396, w, 32, RED, 2)
        p.fill_rect(cx + 2, 398, w - 4, 28, WHITE)
        p.text_centered(cx, 405, w, c, 2, RED)
        cx += w + 20

    # Illustration: mountains and a schoolhouse in Kunar
    ix, iy, iw, ih = 660, 246, 324, 118
    p.fill_rect(ix + 2, iy + 2, iw - 4, 70, SKY)
    p.fill_rect(ix + 2, iy + 72, iw - 4, ih - 74, GROUND)
    p.circle(940, 268, 12, SUN)
    p.triangle(ix + 2, iy + 72, 760, iy + 22, 830, iy + 72, MOUNT1)
    p.triangle(760, iy + 72, 880, iy + 12, ix + iw - 2, iy + 72, MOUNT2)
    # schoolhouse
    p.fill_rect(700, iy + 54, 90, 62, WHITE)
    p.triangle(695, iy + 54, 745, iy + 32, 795, iy + 54, ROOF)
    p.fill_rect(738, iy + 94, 14, 22, INK)
    p.fill_rect(710, iy + 66, 16, 14, BLUE)
    p.fill_rect(762, iy + 66, 16, 14, BLUE)
    p.line(745, iy + 32, 745, iy + 16, INK)
    p.triangle(745, iy + 16, 765, iy + 21, 745, iy + 26, RED)
    p.rect(ix, iy, iw, ih, INK, 2)
    p.text_centered(ix, 372, iw, "Asadabad, Kunar province", 2, GREY)

    p.hline(40, 440, 944, INK, 2)

    # ---- Middle stories: two columns, two rows
    p.vline(512, 454, 290, RULE, 1)
    mid = [
        (40, 454, "UKRAINE \u2014 DRONE WAR", BLUE,
         "Record drone night over Russia",
         "Moscow claims 1,246 drones downed overnight, 400-plus bound "
         "for Moscow. Kyiv: 162 launched, 141 downed."),
        (532, 454, "THE GULF", BLUE,
         "Saudi downs Houthi missile aimed at Riyadh",
         "Saudi air defence destroyed a Houthi cruise missile aimed at "
         "Riyadh \u2014 the third such weapon in 72 hours."),
        (40, 612, "GAZA", RED,
         "Israeli strike kills two MSF staff in Gaza",
         "An Israeli strike killed two MSF staff outside a Gaza City "
         "clinic. Seventeen MSF staff have now died."),
        (532, 612, "TAIWAN VOTES", BLUE,
         "Taiwan votes as China sends jets and ships",
         "Voting in 22 cities and counties; a referendum ended "
         "nuclear-free policy. China sent 33 jets and 8 warships."),
    ]
    for (x, y, kicker, kcolor, head, body) in mid:
        p.draw_text(x, y, kicker, 2, kcolor)
        p.headline(x, y + 22, head, 3, 452, INK)
        p.paragraph(x, y + 78, body, 2, 452, INK)
    p.hline(40, 598, 944, RULE, 1)
    p.hline(40, 756, 944, INK, 2)

    # ---- Bottom stories: three columns
    p.vline(351, 770, 156, RULE, 1)
    p.vline(672, 770, 156, RULE, 1)
    bot = [
        (40, "AUSTRALIA", BLUE,
         "Victoria turns blue after 12 years",
         "Jess Wilson set to become the state's premier."),
        (361, "GERMANY", BLUE,
         "Record EUR 556bn budget passed in Berlin",
         "EUR 210.4bn new borrowing; EUR 12bn for Ukraine."),
        (682, "KENYA", RED,
         "Cult leader guilty over Shakahola deaths",
         "Paul Mackenzie guilty over the deaths of 123 followers."),
    ]
    for (x, kicker, kcolor, head, body) in bot:
        p.draw_text(x, 770, kicker, 2, kcolor)
        p.headline(x, 792, head, 3, 301, INK)
        p.paragraph(x, 872, body, 2, 301, INK)

    # ---- Markets strip
    p.fill_rect(40, 934, 944, 46, BLUE)
    p.text_centered(40, 942, 944,
                    "MARKETS: S&P 500 7,297.49 +1.60% \u00b7 "
                    "Nasdaq 24,129.5 +2.31%", 2, WHITE)
    p.text_centered(40, 960, 944,
                    "Nikkei 58,711.11 +2.11% \u00b7 Gold $3,668.5 +3.75% "
                    "\u00b7 Brent $90.84 -3.98%", 2, WHITE)

    # ---- Footer
    p.text_centered(0, 986, W, "Sources: AP, Reuters and other news wires.",
                    2, GREY)


def main():
    page = Page()
    draw_front_page(page)
    data = png_bytes(page.px)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "entry.png"), "wb") as f:
            f.write(data)
    except Exception:
        pass


if __name__ == "__main__":
    main()
