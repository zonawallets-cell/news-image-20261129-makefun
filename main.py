#!/usr/bin/env python3
"""The World Today - Sunday 29 November 2026, in one image.

Pure-stdlib Python program (no third-party packages). Draws a 1024x1024
newspaper front page summing up the world news of Sunday 29 November 2026
- 33 dated stories across 6 continents - and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default: ./out/entry.png).

The program runs twice and writes identical bytes: no network, no clock,
no randomness. Every story on the page was reported on 29 November 2026
(sources: Reuters, BBC, The New York Times, The Hindu, EFE, ANSA,
AP, AFP, ABC, The Guardian).
"""

import os
import struct
import zlib
from binascii import crc32

WIDTH = 1024
HEIGHT = 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 232)   # newsprint off-white
INK = (20, 20, 20)        # near-black ink
RED = (176, 30, 36)       # headline red
BLUE = (29, 78, 137)      # steel blue
GOLD = (180, 138, 20)     # muted gold
GREY = (110, 108, 100)    # grey for rules and small print
LIGHT = (232, 226, 210)   # pale panel fill
SKY = (214, 231, 240)     # pale sky blue
GREEN = (46, 110, 62)     # dark green
WHITE = (255, 255, 255)

# --- 5x7 bitmap font (uppercase only; text is upper-cased before drawing) -
# Each glyph is 7 rows of 5 pixels, "#" on, "." off.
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
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# Characters the font lacks are folded to these before drawing.
NORMALISE = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2022": "*", "\u00b7": "*",
    "\u00d7": "X", "\u20ac": "E", "\u00a3": "L",
}


def normalise(text):
    out = []
    for ch in text.upper():
        ch = NORMALISE.get(ch, ch)
        out.append(ch if ch in FONT else " ")
    return "".join(out)


def text_width(text, scale):
    return len(normalise(text)) * 6 * scale - scale


# --- canvas ------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x, y, w, h, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)
        self.fill_rect(x, y + h - thick, w, thick, colour)
        self.fill_rect(x, y, thick, h, colour)
        self.fill_rect(x + w - thick, y, thick, h, colour)

    def hline(self, x, y, length, colour, thick=1):
        self.fill_rect(x, y, length, thick, colour)

    def vline(self, x, y, length, colour, thick=1):
        self.fill_rect(x, y, thick, length, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - thick // 2, y0 - thick // 2, thick, thick, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour):
        for yy in range(-r, r + 1):
            half = int((r * r - yy * yy) ** 0.5)
            self.fill_rect(cx - half, cy + yy, 2 * half + 1, 1, colour)

    def ring(self, cx, cy, r, colour, thick=2):
        for yy in range(-r, r + 1):
            half = int((r * r - yy * yy) ** 0.5)
            inner = int(((r - thick) ** 2 - yy * yy) ** 0.5) if abs(yy) < r - thick else 0
            self.fill_rect(cx - half, cy + yy, half - inner, 1, colour)
            self.fill_rect(cx + inner + 1, cy + yy, half - inner, 1, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        # Scanline fill of a triangle.
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for yy in range(-ry, ry + 1):
            half = int(rx * (1 - (yy / ry) ** 2) ** 0.5)
            self.fill_rect(cx - half, cy + yy, 2 * half + 1, 1, colour)

    # --- text ----------------------------------------------------------------
    def glyph(self, x, y, ch, scale, colour):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.fill_rect(x + c * scale, y + r * scale, scale, scale, colour)

    def text(self, x, y, s, scale, colour):
        s = normalise(s)
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, colour)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, colour):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, colour)

    def wrap(self, s, max_w, scale):
        """Word-wrap normalised text to lines fitting max_w pixels."""
        words = normalise(s).split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, max_w, scale, colour, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        cy = y
        for line in self.wrap(s, max_w, scale):
            self.text(x, cy, line, scale, colour)
            cy += leading
        return cy


# --- PNG writer (pure stdlib, deterministic) ---------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# --- small drawn icons (each fits in an s x s box) ----------------------------
def icon_ballot(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + u, y + 5 * u, 8 * u, 4 * u, ink)          # box
    c.fill_rect(x + 3 * u, y + 5 * u, 4 * u, u, PAPER)        # slot
    c.fill_rect(x + 4 * u, y + u, 3 * u, 4 * u, WHITE)       # ballot paper
    c.rect(x + 4 * u, y + u, 3 * u, 4 * u, ink)
    c.line(x + 4 * u + 1, y + 2 * u, x + 5 * u, y + 3 * u, accent, 2)
    c.line(x + 5 * u, y + 3 * u, x + 7 * u, y + u, accent, 2)


def icon_barrel(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + 2 * u, y + u, 6 * u, 8 * u, accent)       # barrel body
    c.fill_rect(x + 2 * u, y + 3 * u, 6 * u, u, ink)          # bands
    c.fill_rect(x + 2 * u, y + 6 * u, 6 * u, u, ink)
    c.fill_rect(x + u, y + 9 * u, 8 * u, u, ink)              # ground


def icon_atom(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.ring(cx, cy, 4 * u, ink, 2)                            # orbit
    c.line(cx - 4 * u, cy + 2 * u, cx + 4 * u, cy - 2 * u, ink, 2)
    c.line(cx - 4 * u, cy - 2 * u, cx + 4 * u, cy + 2 * u, ink, 2)
    c.circle(cx, cy, u, accent)                              # nucleus


def icon_ship(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + u, y + 4 * u, 8 * u, 2 * u, accent)       # hull
    c.triangle(x + u, y + 6 * u, x + 9 * u, y + 6 * u, x + 8 * u, y + 8 * u, accent)
    c.triangle(x + u, y + 6 * u, x + 2 * u, y + 8 * u, x + 8 * u, y + 8 * u, accent)
    c.fill_rect(x + 3 * u, y + 2 * u, 2 * u, 2 * u, ink)      # containers
    c.fill_rect(x + 5 * u, y + 2 * u, 2 * u, 2 * u, ink)
    c.line(x + 6 * u, y + u, x + 7 * u, y + 2 * u, GREY, 2)   # smoke
    c.line(x, y + 9 * u, x + 10 * u, y + 9 * u, BLUE, 2)      # sea


def icon_pin(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 4 * u
    c.circle(cx, cy, 3 * u, accent)
    c.circle(cx, cy, u, WHITE)
    c.triangle(cx - 3 * u, cy + 2 * u, cx + 3 * u, cy + 2 * u, cx, cy + 5 * u, accent)


def icon_cross(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + 4 * u, y + u, 2 * u, 8 * u, accent)
    c.fill_rect(x + u, y + 4 * u, 8 * u, 2 * u, accent)


def icon_drone(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.line(cx - 3 * u, cy - 3 * u, cx + 3 * u, cy + 3 * u, ink, 2)
    c.line(cx - 3 * u, cy + 3 * u, cx + 3 * u, cy - 3 * u, ink, 2)
    for px, py in ((cx - 3 * u, cy - 3 * u), (cx + 3 * u, cy - 3 * u),
                   (cx - 3 * u, cy + 3 * u), (cx + 3 * u, cy + 3 * u)):
        c.circle(px, py, u, accent)
    c.circle(cx, cy, u, ink)


def icon_blast(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        c.line(cx, cy, cx + dx * u, cy + dy * u, accent, 2)
    c.circle(cx, cy, 2 * u, ink)


def icon_quake(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + 2 * u, y + u, 6 * u, 6 * u, LIGHT)        # building
    c.rect(x + 2 * u, y + u, 6 * u, 6 * u, ink)
    c.line(x + 3 * u, y + u, x + 4 * u, y + 3 * u, accent, 2)  # crack
    c.line(x + 4 * u, y + 3 * u, x + 3 * u, y + 5 * u, accent, 2)
    c.line(x + 3 * u, y + 5 * u, x + 5 * u, y + 7 * u, accent, 2)
    c.line(x, y + 9 * u, x + 10 * u, y + 9 * u, ink, 2)       # ground


def icon_tennis(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.circle(cx, cy, 4 * u, GREEN)
    c.ring(cx, cy, 4 * u, ink, 2)
    c.line(cx - 3 * u, cy - 2 * u, cx - u, cy, WHITE, 2)      # seam
    c.line(cx - u, cy, cx + 2 * u, cy + 3 * u, WHITE, 2)


def icon_cloud(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.circle(cx - 2 * u, cy, 2 * u, BLUE)
    c.circle(cx + 1 * u, cy - u, 3 * u, BLUE)
    c.circle(cx + 3 * u, cy + u, 2 * u, BLUE)
    c.fill_rect(cx - 4 * u, cy, 8 * u, 3 * u, BLUE)
    c.line(cx - 3 * u, cy + 4 * u, cx + 3 * u, cy + 4 * u, accent, 2)


def icon_columns(c, x, y, s, ink, accent):
    u = s // 10
    c.fill_rect(x + u, y + 2 * u, 8 * u, u, ink)              # roof
    c.triangle(x + u, y + 2 * u, x + 9 * u, y + 2 * u, x + 5 * u, y, ink)
    for px in (2, 4, 6, 8):
        c.fill_rect(x + px * u - u // 2, y + 3 * u, u, 5 * u, ink)
    c.fill_rect(x + u, y + 8 * u, 8 * u, u, ink)              # base


def icon_balloon(c, x, y, s, ink, accent):
    u = s // 10
    cx = x + 5 * u
    c.ellipse(cx, y + 3 * u, 3 * u, 3 * u, accent)
    c.triangle(cx - u, y + 6 * u, cx + u, y + 6 * u, cx, y + 7 * u, accent)
    c.line(cx, y + 7 * u, cx + u, y + 9 * u, ink, 2)


def icon_chess(c, x, y, s, ink, accent):
    u = s // 10
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                c.fill_rect(x + col * 2 * u + u, y + r * 2 * u + u, 2 * u, 2 * u, ink)
    c.rect(x + u, y + u, 8 * u, 8 * u, ink)


def icon_coin(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.circle(cx, cy, 4 * u, GOLD)
    c.ring(cx, cy, 4 * u, ink, 2)
    c.fill_rect(cx - 2 * u, cy - 2 * u, 3 * u, u, ink)
    c.fill_rect(cx - 2 * u, cy, 3 * u, u, ink)
    c.fill_rect(cx - 2 * u, cy + 2 * u, 3 * u, u, ink)
    c.fill_rect(cx - 2 * u, cy - 2 * u, u, 5 * u, ink)


def icon_globe(c, x, y, s, ink, accent):
    u = s // 10
    cx, cy = x + 5 * u, y + 5 * u
    c.circle(cx, cy, 4 * u, BLUE)
    c.ring(cx, cy, 4 * u, ink, 2)
    c.ellipse(cx, cy, 2 * u, 4 * u, GREEN)
    c.fill_rect(cx - 4 * u, cy - u, 8 * u, u, GREEN)


# --- page layout ---------------------------------------------------------------
MARGIN = 28
CONTENT_W = WIDTH - 2 * MARGIN  # 968

# Every story below was reported on Sunday 29 November 2026.
LEAD_BODY = ("Snap election: 38.7m voters pick 350 seats; 176 for a majority. "
             "PP leads; Vox eyes first power since Franco.")
OPEC_BODY = ("Ministers set 2027 quotas as Hormuz mines rattle oil.")

ROW_A = [
    ("TAIPEI * REFERENDUM", "NUCLEAR YES IN TAIWAN",
     "62% back nuclear, 7.4m-4.6m. KMT wins 11 of 22.",
     icon_atom, BLUE),
    ("STRAIT OF HORMUZ", "TANKERS HIT MINES",
     "Tankers burn off Khasab. Strait strains.",
     icon_ship, RED),
    ("QUITO * LOCAL VOTE", "ECUADOR VOTES TODAY",
     "13.8m pick 5,749 posts. Correa barred.",
     icon_pin, GREEN),
]

ROW_B = [
    ("GAZA", "MSF BURIES TWO",
     "Two killed at Gaza clinic. 17 MSF staff dead.",
     icon_cross, RED),
    ("UKRAINE", "DRONE SANK SHIP",
     "Zelensky: Merkury strike had no allied sign-off.",
     icon_drone, BLUE),
    ("AFGHANISTAN", "BLAST AT SCHOOL",
     "School blast: 10 dead, 110 hurt, mostly children.",
     icon_blast, RED),
    ("CALIFORNIA", "QUAKE SHAKES LA",
     "5.0 quake. Smoke at Chevron El Segundo plant.",
     icon_quake, GOLD),
]

ROW_C = [
    ("SPORT", "SPAIN INTO FINAL",
     "Alcaraz beats Britain 2-0. Final awaits.",
     icon_tennis, GREEN),
    ("TECH", "CLOUD HACKED",
     "Hackers breach Air Force cloud. Key parts safe.",
     icon_cloud, BLUE),
    ("ISRAEL", "UNITY TALK STALLS",
     "Netanyahu offers Eisenkot PM first.",
     icon_columns, GOLD),
    ("NEW ZEALAND", "DEADLOCK: KINGMAKER",
     "Hung election. An outsider holds the balance.",
     icon_columns, BLUE),
]

# 20 more dated stories, 5 columns x 4 rows. Headlines wrap to at most
# two lines at scale 2 in 180 px (15 chars per line) - verified by test.
MORE_TODAY = [
    ("NEW YORK", "MACY'S PARADE, A DAY LATE", RED),
    ("CHESS", "GUKESH HELD TO 2-2 DRAW", BLUE),
    ("ECB", "DE COS TO LEAD ECB IN FEB", GOLD),
    ("INDIA", "97 MPS' SEATS CHANGE", GREEN),
    ("KUWAIT", "2 KILLED BY DRONE DEBRIS", RED),
    ("SAUDI ARABIA", "HOUTHI MISSILES AT RIYADH", BLUE),
    ("BRAZIL * NYT", "DUPED INTO RUSSIA WAR", GOLD),
    ("FRANCE", "VIGILANTES FUEL FRANCE UNREST", GREEN),
    ("UKRAINE", "UKRAINE DEEP STRIKES GROW", RED),
    ("VENEZUELA", "VENEZUELA BOWS TO THE US", BLUE),
    ("SYRIA * NYT", "FREED, STILL TRAPPED", GOLD),
    ("CRICKET", "PANT TOPS WTC SIXES LIST", GREEN),
    ("AI", "AI 'BOMBSHELL' ON ENCRYPTION", RED),
    ("TECH", "DUROV: OLD IPHONES HACKED", BLUE),
    ("SPACE", "HERA SEES DART CRATER UP CLOSE", GOLD),
    ("USA", "IOWA WATER: NO LEAD FOUND", GREEN),
    ("PAKISTAN", "LAHORE AQI TOPS 500 AGAIN", RED),
    ("MYANMAR", "MYANMAR STRIKES KILL 30+", BLUE),
    ("AUSTRALIA", "A$24M DEPOSITS VANISH", GOLD),
    ("CANADA", "CANADIANS SEEK ENVOY OUT", GREEN),
]


def story_box(c, x, y, w, h, kicker, headline, body, icon, accent):
    c.rect(x, y, w, h, INK)
    c.fill_rect(x, y, w, 4, accent)
    text_w = w - 24 - (76 if icon else 0)
    c.text(x + 12, y + 14, kicker, 2, accent)
    cy = c.paragraph(x + 12, y + 34, headline, text_w, 3, INK, leading=22)
    c.paragraph(x + 12, cy + 6, body, text_w, 2, INK, leading=16)
    if icon:
        icon(c, x + w - 66, y + 12, 54, INK, accent)


def draw_page():
    c = Canvas(WIDTH, HEIGHT, PAPER)
    c.rect(8, 8, WIDTH - 16, HEIGHT - 16, INK, 2)

    # Masthead.
    c.text_centred(WIDTH // 2, 18, "THE WORLD TODAY", 7, INK)
    c.hline(MARGIN, 72, CONTENT_W, INK, 3)
    c.hline(MARGIN, 78, CONTENT_W, INK)
    c.text_centred(WIDTH // 2, 88, "SUNDAY, 29 NOVEMBER 2026", 3, RED)
    c.text_centred(WIDTH // 2, 112,
                   "ALL THE WORLD'S NEWS * IN ONE PICTURE * SUNDAY EDITION",
                   2, GREY)
    c.hline(MARGIN, 134, CONTENT_W, INK, 2)

    # Lead story: Spain votes.
    lx, ly, lw, lh = MARGIN, 146, 600, 150
    c.rect(lx, ly, lw, lh, INK)
    c.fill_rect(lx, ly, lw, 4, RED)
    c.text(lx + 12, ly + 14, "SPAIN DECIDES * MADRID", 2, RED)
    c.text(lx + 12, ly + 38, "SPAIN VOTES", 6, INK)
    c.paragraph(lx + 12, ly + 92, LEAD_BODY, lw - 24 - 116, 2, INK, leading=16)
    icon_ballot(c, lx + lw - 128, ly + 48, 100, INK, RED)

    # Lead story 2: OPEC+ meets.
    rx, rw = 644, 352
    c.rect(rx, ly, rw, lh, INK)
    c.fill_rect(rx, ly, rw, 4, GOLD)
    c.text(rx + 12, ly + 14, "OIL * VIENNA", 2, GOLD)
    c.text(rx + 12, ly + 38, "OPEC+ MEETS", 4, INK)
    c.paragraph(rx + 12, ly + 76, OPEC_BODY, rw - 24 - 68, 2, INK, leading=16)
    icon_barrel(c, rx + rw - 70, ly + lh - 70, 58, INK, GOLD)

    # Rows of stories.
    c.hline(MARGIN, 304, CONTENT_W, INK)
    for i, (kicker, headline, body, icon, accent) in enumerate(ROW_A):
        story_box(c, MARGIN + i * 328, 312, 312, 140,
                  kicker, headline, body, icon, accent)
    c.hline(MARGIN, 460, CONTENT_W, INK)
    for i, (kicker, headline, body, icon, accent) in enumerate(ROW_B):
        story_box(c, MARGIN + i * 245, 468, 232, 140,
                  kicker, headline, body, None, accent)
    c.hline(MARGIN, 616, CONTENT_W, INK)
    for i, (kicker, headline, body, icon, accent) in enumerate(ROW_C):
        story_box(c, MARGIN + i * 245, 624, 232, 140,
                  kicker, headline, body, None, accent)

    # More today: 20 briefs, 5 columns x 4 rows, 48 px pitch so the
    # two-line headlines never touch the next row's kicker.
    c.hline(MARGIN, 772, CONTENT_W, INK)
    c.text(MARGIN, 782, "MORE TODAY", 2, RED)
    c.text(WIDTH - MARGIN - text_width("33 STORIES * 6 CONTINENTS", 2),
           782, "33 STORIES * 6 CONTINENTS", 2, GREY)
    for i, (kicker, headline, accent) in enumerate(MORE_TODAY):
        bx = MARGIN + (i % 5) * 195
        by = 804 + (i // 5) * 48
        c.text(bx + 4, by + 1, kicker, 1, accent)
        c.paragraph(bx + 4, by + 10, headline, 180, 2, INK, leading=16)

    # Footer.
    c.text_centred(WIDTH // 2, 996,
                   "ALL STORIES REPORTED 29 NOV 2026 * SOURCES: REUTERS, BBC, NYT, "
                   "THE HINDU, EFE, ANSA, AP, AFP, ABC",
                   1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw_page()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(canvas, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
