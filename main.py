#!/usr/bin/env python3
"""The World in One Day - 26 November 2026.

Draws a newspaper-collage front page summing up Thursday
26 November 2026 world news, in pure Python 3 standard library.

Writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). Deterministic: two runs write identical bytes.
No network, no files read at runtime. Every letter is drawn from
a small bitmap font defined below, so no font files are needed.

Layout: a cream paper sheet with an ink frame, a big masthead,
the date line, a halftone band, a dark hero block for the Kuwait
story with a drawn drone scene, and six collage news boxes with
torn paper edges, halftone fills and generous letter spacing.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# --- palette: cream paper, dark ink, burnt-orange accent ------------
PAPER = (243, 236, 219)
PAPER2 = (231, 221, 196)
INK = (30, 26, 22)
INK2 = (84, 74, 62)
ACCENT = (198, 72, 38)
CREAM = (246, 240, 226)
FAINT = (211, 200, 177)
SHADOW = (198, 188, 164)
SCENE = (52, 46, 40)

# --- bitmap font: 5 wide, 7 tall, "#" = ink, "." = empty ------------
# Uppercase letters and digits. Lowercase and punctuation follow.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}

# Lowercase letters (x-height rows 2-6, ascenders to row 0,
# descenders to row 6) and punctuation.
FONT.update({
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
})

# Fix descenders that spill past the 7-row grid: "g" and "y" need a
# second descender row, so draw them with their tail tucked in.
FONT["g"] = (".....", ".....", ".####", "#...#", "#...#", ".####", "....#")
FONT["j"] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##..")
FONT["y"] = (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#")


class Rng:
    """Tiny deterministic generator (fixed seed, no randomness)."""

    def __init__(self, seed):
        self.s = seed & 0x7FFFFFFF

    def next(self, n):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s % n


class Canvas:
    """RGB image held as one bytearray; all drawing is clipped."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set_px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        """Bresenham line, t pixels thick."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.fill_rect(x, y, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        """Filled circle."""
        if r <= 0:
            return
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, c, t=2):
        """Circle outline, t pixels thick."""
        if r <= 1:
            return
        steps = max(24, 8 * r)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            x = int(round(cx + r * math.cos(a)))
            y = int(round(cy + r * math.sin(a)))
            self.fill_rect(x, y, t, t, c)

    def halftone(self, x, y, w, h, step, r0, r1, c):
        """Rows of dots growing from r0 to r1 down the block."""
        rows = max(1, h // step)
        for j in range(rows + 1):
            t = j / rows
            r = int(round(r0 + (r1 - r0) * t))
            cy = y + j * step
            if cy > y + h:
                break
            for i in range(w // step + 1):
                cx = x + i * step + (step // 2 if j % 2 else 0)
                if cx > x + w:
                    break
                if r > 0:
                    self.disc(cx, cy, r, c)


# --- text ------------------------------------------------------------
def glyph_rows(ch):
    return FONT.get(ch, FONT[" "])


def text_width(s, scale, tracking):
    if not s:
        return 0
    return len(s) * (5 * scale + tracking) - tracking


def draw_text(cv, s, x, y, scale, color, tracking=0, bold=False):
    """Draw left-aligned text; returns the x just past the last glyph."""
    cx = x
    adv = 5 * scale + tracking
    extra = max(1, scale // 3) if bold else 0
    for ch in s:
        rows = glyph_rows(ch)
        for gy, row in enumerate(rows):
            for gx, bit in enumerate(row):
                if bit == "#":
                    px = cx + gx * scale
                    py = y + gy * scale
                    cv.fill_rect(px, py, scale, scale, color)
                    if extra:
                        cv.fill_rect(px + scale, py, extra, scale, color)
        cx += adv
    return cx


def draw_text_centered(cv, s, cx, y, scale, color, tracking=0, bold=False):
    w = text_width(s, scale, tracking)
    draw_text(cv, s, cx - w // 2, y, scale, color, tracking, bold)


def wrap_text(s, scale, tracking, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale, tracking) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(cv, s, x, y, scale, color, tracking, max_w, line_h):
    lines = wrap_text(s, scale, tracking, max_w)
    for i, ln in enumerate(lines):
        draw_text(cv, ln, x, y + i * line_h, scale, color, tracking)
    return lines


# --- paper blocks ----------------------------------------------------
def paper_block(cv, x, y, w, h, fill, border, seed):
    """A layered paper card: soft shadow, torn top edge, ink border."""
    cv.fill_rect(x + 5, y + 5, w, h, SHADOW)
    cv.fill_rect(x, y, w, h, fill)
    rng = Rng(seed)
    # torn top edge: paper-coloured notches biting into the card
    for _ in range(7):
        nx = x + 8 + rng.next(max(1, w - 24))
        nw = 4 + rng.next(10)
        nh = 2 + rng.next(3)
        cv.fill_rect(nx, y, nw, nh, PAPER)
    # jittered top rule, straight other sides
    seg = 7
    for sx in range(x, x + w, seg):
        jy = rng.next(5) - 2
        cv.fill_rect(sx, y + jy, min(seg, x + w - sx), 2, border)
    cv.fill_rect(x, y + h - 2, w, 2, border)
    cv.fill_rect(x, y, 2, h, border)
    cv.fill_rect(x + w - 2, y, 2, h, border)


# --- stories: Thursday 26 November 2026 ------------------------------
# Headlines are ALL CAPS; body text is sentence case.
STORIES = [
    {
        "kicker": "TECHNOLOGY - GLOBAL OUTAGE",
        "headline": "MICROSOFT OUTAGE\nENTERS DAY TWO",
        "body": "Hospitals, schools and courts strain in more than "
                "70 countries as the outage drags into a second day.",
    },
    {
        "kicker": "SPAIN - MIGRATION",
        "headline": "RECORD DAY ON THE\nCANARY ISLANDS",
        "body": "More than 2,100 migrants arrive on at least 15 boats, "
                "mostly on El Hierro. One dies; a baby is born at sea.",
    },
    {
        "kicker": "NEW YORK - THANKSGIVING",
        "headline": "MACY'S PARADE\nPOSTPONED",
        "body": "The nor'easter grounds the balloons and postpones "
                "the parade for the first time in 100 years.",
    },
    {
        "kicker": "WASHINGTON - TRADE",
        "headline": "TRUMP UNVEILS\nTARIFF BLITZ",
        "body": "Sweeping new tariffs target excess industrial capacity; "
                "Beijing and Brasilia push back.",
    },
    {
        "kicker": "BRUSSELS - EUROPE",
        "headline": "EU SPLIT OVER $49BN\nUKRAINE LOAN",
        "body": "Leaders split over budget spending and a $49 billion "
                "loan to Ukraine at a two-day budget summit in Brussels.",
    },
    {
        "kicker": "CONGO - HEALTH",
        "headline": "EBOLA PASSES\n12,000 CASES",
        "body": "Congo's outbreak passes 12,000 cases; nearly half of "
                "the 12,021 people with the virus have died.",
    },
]

HERO_BODY = ("An Iranian drone strike hits an air-defence site in Kuwait "
             "and kills two Italian technicians working for Rheinmetall "
             "Italia.")


def draw_masthead(cv):
    # masthead, big and wide-tracked, with rules above and below
    draw_text_centered(cv, "THE WORLD IN ONE DAY", W // 2, 34,
                       7, INK, tracking=9, bold=True)
    cv.hline(28, 96, 968, INK, 3)
    cv.hline(28, 101, 968, INK, 1)
    draw_text(cv, "VOL. I - NO. 26", 28, 112, 2, INK2, tracking=2)
    draw_text_centered(cv, "THURSDAY, 26 NOVEMBER 2026", W // 2, 112,
                       2, INK, tracking=4, bold=True)
    right = "PRICE: ONE DAY"
    draw_text(cv, right, 996 - text_width(right, 2, 2), 112,
              2, INK2, tracking=2)
    cv.hline(28, 132, 968, INK, 1)
    # halftone band under the date line
    cv.halftone(28, 140, 968, 12, 6, 1, 2, INK2)


def draw_drone_scene(cv, x0, y0, w, h):
    """Drawn scene inside the hero: halftone sky, a drone, a burst
    over a small skyline. Everything is code-drawn shapes."""
    # halftone sky, dots growing denser towards the horizon
    cv.halftone(x0, y0, w, 120, 9, 1, 2, CREAM)
    # dashed flight path of the drone
    for i in range(9):
        cv.fill_rect(x0 + 8 + i * 30, y0 + 118 - i * 7, 14, 3, CREAM)
    # the drone: body, four arms, four rotor rings
    cx, cy = x0 + w // 2, y0 + 62
    cv.fill_rect(cx - 24, cy - 7, 48, 14, CREAM)
    cv.fill_rect(cx - 6, cy - 16, 12, 32, CREAM)
    for ax, ay in ((-52, -26), (52, -26), (-52, 26), (52, 26)):
        cv.line(cx, cy, cx + ax, cy + ay, CREAM, 3)
        cv.ring(cx + ax, cy + ay, 11, CREAM, 2)
        cv.disc(cx + ax, cy + ay, 2, ACCENT)
    cv.disc(cx, cy, 3, ACCENT)
    # burst below the drone: radiating ink-orange lines
    bx, by = cx, y0 + 140
    for i in range(12):
        a = 2.0 * math.pi * i / 12.0
        ln = 18 + (i % 3) * 7
        cv.line(bx, by,
                int(round(bx + ln * math.cos(a))),
                int(round(by + ln * math.sin(a))), ACCENT, 3)
    cv.disc(bx, by, 7, ACCENT)
    cv.disc(bx, by, 3, CREAM)
    # skyline along the bottom of the scene
    base = y0 + h
    heights = [46, 60, 38, 64, 52, 58, 42]
    bw = w // len(heights)
    for i, hh in enumerate(heights):
        bx0 = x0 + i * bw + 3
        cv.fill_rect(bx0, base - hh, bw - 6, hh, PAPER2)
        for wy in range(base - hh + 8, base - 6, 12):
            for wx in range(bx0 + 5, bx0 + bw - 9, 10):
                cv.fill_rect(wx, wy, 3, 4, INK)


def draw_hero(cv):
    x, y, w, h = 28, 164, 968, 282
    cv.fill_rect(x + 6, y + 6, w, h, SHADOW)
    cv.fill_rect(x, y, w, h, INK)
    # torn top edge: cream notches biting into the dark block
    rng = Rng(77)
    for _ in range(9):
        nx = x + 10 + rng.next(w - 30)
        cv.fill_rect(nx, y, 5 + rng.next(12), 2 + rng.next(3), PAPER)
    cv.hline(x, y, w, INK, 2)
    # kicker in accent orange
    draw_text(cv, "KUWAIT - THE IRAN WAR REACHES KUWAIT", x + 24, y + 22,
              2, ACCENT, tracking=3)
    # hero headline, three big lines
    hx, hy = x + 24, y + 50
    for ln in ("IRANIAN DRONES", "KILL TWO ITALIANS", "IN KUWAIT"):
        draw_text(cv, ln, hx, hy, 5, CREAM, tracking=7, bold=True)
        hy += 44
    cv.fill_rect(hx, hy + 6, 120, 4, ACCENT)
    draw_wrapped(cv, HERO_BODY, hx, hy + 20, 2, CREAM, 2, 560, 19)
    # scene on the right, behind a dashed divider
    sx = 668
    for dy in range(y + 16, y + h - 12, 14):
        cv.fill_rect(sx, dy, 2, 7, CREAM)
    draw_drone_scene(cv, sx + 16, y + 18, 996 - sx - 40, h - 40)


def draw_box(cv, story, x, y, w, h, fill, seed):
    paper_block(cv, x, y, w, h, fill, INK, seed)
    px = x + 14
    draw_text(cv, story["kicker"], px, y + 12, 2, ACCENT, tracking=2)
    cv.fill_rect(px, y + 32, 44, 3, ACCENT)
    hy = y + 42
    for ln in story["headline"].split("\n"):
        draw_text(cv, ln, px, hy, 3, INK, tracking=4, bold=True)
        hy += 29
    draw_wrapped(cv, story["body"], px, hy + 8, 2, INK2, 2, w - 28, 19)


def draw_page(cv):
    # paper grain: sparse deterministic speckle
    rng = Rng(20261126)
    for _ in range(2600):
        gx = rng.next(W)
        gy = rng.next(H)
        cv.set_px(gx, gy, FAINT if rng.next(2) else PAPER2)
    # double ink frame
    cv.fill_rect(14, 14, 996, 2, INK)
    cv.fill_rect(14, 1008, 996, 2, INK)
    cv.fill_rect(14, 14, 2, 996, INK)
    cv.fill_rect(1008, 14, 2, 996, INK)
    cv.fill_rect(20, 20, 984, 1, INK2)
    cv.fill_rect(20, 1003, 984, 1, INK2)
    cv.fill_rect(20, 20, 1, 984, INK2)
    cv.fill_rect(1003, 20, 1, 984, INK2)
    draw_masthead(cv)
    draw_hero(cv)
    # six collage boxes, 2 columns x 3 rows, alternating paper tones
    cols = (28, 524)
    rows = (460, 641, 822)
    for i, story in enumerate(STORIES):
        fill = PAPER2 if i % 2 == 0 else PAPER
        draw_box(cv, story, cols[i % 2], rows[i // 2],
                 472, 170, fill, seed=1000 + i * 37)


def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.buf[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    path = os.path.join(out_dir, "entry.png")
    n = write_png(cv, path)
    print("wrote %s %dx%d %d bytes" % (path, W, H, n))


if __name__ == "__main__":
    main()
