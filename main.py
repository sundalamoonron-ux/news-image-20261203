#!/usr/bin/env python3
"""news-image-20261203: sum up Thursday 3 December 2026's world news in one
image. Pure Python 3.13 standard library: draws a one-page newspaper front
page (1024x1024) with a hand-rolled 5x7 bitmap font and writes it as a PNG
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png). No network, no
clock, no randomness: the same bytes come out on every run.

Stories (all first reported on 3 December 2026, or happening that day):
  * Kim Jong Un wraps up his first state visit to China and heads home.
  * Maria Ressa testifies at the ICC about the Duterte drug war.
  * France's PM Lecornu moves to pass the 2027 budget without a vote.
  * Lithuania sends troops to its border with Kaliningrad.
  * The UAE quits the Sudan Quad mediation group.
  * US envoys brief the Senate on the Russia-Ukraine peace talks.
  * A Thai court upholds Thaksin Shinawatra's acquittal.
Markets strip: Brent crude above $96; Sensex down 852.
Also noted, honestly dated: tributes continue for Warren Buffett and
Sir Michael Caine, who both died on Tuesday 1 December.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font -----
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = ink.
# Uppercase, lowercase, digits and punctuation are all hand-drawn here.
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
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10001", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# -------------------------------------------------------------- colours ----
PAPER = (247, 243, 232)   # newsprint off-white
INK = (20, 20, 20)        # near-black ink
RED = (172, 32, 32)       # headline red
BLUE = (28, 68, 128)      # kicker blue
GREY = (110, 105, 95)     # rules and small print
LIGHT = (233, 227, 212)   # light panel
GOLD = (176, 132, 40)     # thin gold rule


# -------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def circle(self, cx, cy, r, c, t=1):
        for k in range(t):
            rr = r - k
            for a in range(360):
                import math
                x = cx + int(rr * math.cos(math.radians(a)))
                y = cy + int(rr * math.sin(math.radians(a)))
                self.set(x, y, c)

    # -- text -------------------------------------------------------------
    def char(self, x, y, ch, s, c):
        g = FONT.get(ch)
        if g is None:
            return
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "1":
                    self.rect(x + col * s, y + row * s, s, s, c)

    def text(self, x, y, s, c, txt):
        cx = x
        for ch in txt:
            self.char(cx, y, ch, s, c)
            cx += 6 * s
        return cx

    def text_w(self, s, txt):
        return len(txt) * 6 * s - s

    def centre(self, y, s, c, txt, x0=0, x1=W):
        w = self.text_w(s, txt)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, c, txt)

    def wrap(self, txt, width, s):
        """Greedy word wrap; returns list of lines fitting width px."""
        max_chars = max(1, width // (6 * s))
        words, lines, cur = txt.split(" "), [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
                while len(cur) > max_chars:  # one very long word
                    lines.append(cur[:max_chars])
                    cur = cur[max_chars:]
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, txt, width, s, c, leading=None):
        if leading is None:
            leading = 7 * s + 4
        for ln in self.wrap(txt, width, s):
            self.text(x, y, s, c, ln)
            y += leading
        return y


# -------------------------------------------------------------- png --------
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- drawing -----
def draw_globe(cv, cx, cy, r):
    """A simple wireframe globe with dots marking the day's datelines."""
    cv.circle(cx, cy, r, INK, 3)
    # meridians and parallels (ellipses approximated by dots)
    import math
    for k in range(-2, 3):
        rx = max(4, int(r * abs(math.cos(k * 0.5))))
        for a in range(0, 360, 4):
            x = cx + int(rx * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            cv.set(x, y, INK)
    for k in (-1, 0, 1):
        yy = cy + int(r * 0.55 * k)
        half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        for x in range(cx - half, cx + half + 1, 3):
            cv.set(x, yy, INK)
    # story dots: Beijing, The Hague, Paris, Vilnius, Abu Dhabi, Washington
    for dx, dy, col in ((-18, -34, RED), (38, -52, BLUE), (30, -18, RED),
                        (52, -58, BLUE), (-58, 26, RED), (-64, -6, BLUE)):
        cv.disc(cx + dx, cy + dy, 5, col)
        cv.circle(cx + dx, cy + dy, 8, col, 1)


def draw_story(cv, x, y, w, kicker, headline, body):
    """One grid story: red kicker, bold headline, wrapped body."""
    cv.text(x, y, 2, RED, kicker)
    y += 22
    cv.hline(x, y, 34, RED, 3)
    y += 10
    y = cv.para(x, y, headline, w, 2, INK, leading=18)
    y += 4
    y = cv.para(x, y, body, w, 2, (60, 58, 52), leading=17)
    return y


def draw_front_page():
    cv = Canvas(W, H, PAPER)
    M = 30  # margin
    # frame
    cv.frame(14, 14, W - 28, H - 28, INK, 2)

    # ---- masthead ----
    cv.centre(34, 7, INK, "THE WORLD TODAY")
    cv.centre(92, 2, RED, "T H U R S D A Y ,  3  D E C E M B E R  2 0 2 6")
    cv.hline(M, 122, W - 2 * M, INK, 3)
    cv.hline(M, 127, W - 2 * M, GOLD, 1)
    cv.centre(136, 1, GREY, "THE WHOLE WORLD, ON ONE PAGE  -  ONE DAY, SEVEN STORIES")

    # ---- main story: Kim's visit ends ----
    y = 168
    cv.text(M, y, 2, RED, "CHINA  •  NORTH KOREA")
    y += 24
    cv.text(M, y, 5, INK, "KIM HEADS HOME")
    y += 40
    cv.text(M, y, 5, INK, "AS BEIJING VISIT ENDS")
    y += 44
    cv.hline(M, y, 620, RED, 3)
    y += 12
    main_body = (
        "North Korea's Kim Jong Un wraps up his first state visit to China "
        "and heads home today, after two days of ceremony and talks with "
        "President Xi Jinping, who pledged Beijing's \"unwavering support\". "
        "The first state visit by a North Korean leader in 44 years."
    )
    y = cv.para(M, y, main_body, 620, 2, INK, leading=18)
    # globe at the right of the main story
    draw_globe(cv, 838, 268, 92)
    cv.centre(372, 1, GREY, "BEIJING  •  PYONGYANG  •  THE WORLD", 700, 976)

    # ---- divider ----
    cv.hline(M, 408, W - 2 * M, INK, 3)
    cv.hline(M, 413, W - 2 * M, GOLD, 1)

    # ---- six stories, two columns x three rows ----
    col_w = 464
    x0, x1 = M, M + col_w + 36
    rows = [430, 588, 746]
    stories = [
        (x0, rows[0], "PHILIPPINES  •  THE HAGUE",
         "Ressa tells war-crimes court: killings began within hours",
         "Nobel Peace Prize winner Maria Ressa testifies at the "
         "International Criminal Court that the killings in Rodrigo "
         "Duterte's drug war began within hours of his inauguration."),
        (x1, rows[0], "FRANCE  •  PARIS",
         "Lecornu moves to pass budget without a vote",
         "Prime Minister Sebastien Lecornu takes a step towards forcing "
         "the 2027 budget through with Article 49.3, bypassing "
         "parliament as opponents threaten to topple him."),
        (x0, rows[1], "BALTICS  •  VILNIUS",
         "Lithuania sends troops to Kaliningrad border",
         "Lithuania deploys extra troops to its border with Russia's "
         "Kaliningrad exclave, citing frequent provocations and "
         "hybrid threats from Moscow."),
        (x1, rows[1], "SUDAN  •  ABU DHABI",
         "UAE quits Sudan mediation group",
         "The United Arab Emirates withdraws from the Quad group "
         "mediating Sudan's war, saying the talks lack consensus "
         "as the fighting grinds on."),
        (x0, rows[2], "UKRAINE  •  WASHINGTON",
         "Senate hears peace envoys on Ukraine",
         "US envoys Steve Witkoff and Jared Kushner brief senators "
         "on the Russia-Ukraine peace talks for the first time, "
         "as diplomacy goes on behind closed doors."),
        (x1, rows[2], "THAILAND  •  BANGKOK",
         "Thaksin acquittal upheld on appeal",
         "A Thai appeals court upholds former prime minister Thaksin "
         "Shinawatra's acquittal on a royal defamation charge, "
         "ending one of his longest-running cases."),
    ]
    for sx, sy, kick, head, body in stories:
        draw_story(cv, sx, sy, col_w, kick, head, body)
    cv.vline(M + col_w + 18, 430, 470, GREY, 1)

    # ---- markets strip ----
    y = 912
    cv.hline(M, y, W - 2 * M, INK, 2)
    y += 10
    cv.text(M, y + 4, 2, RED, "MARKETS")
    cv.text(M + 120, y + 4, 2, INK, "Brent crude above $96")
    cv.text(M + 420, y + 4, 2, INK, "Sensex -852 to 83,630")
    cv.text(M + 730, y + 4, 2, INK, "Nifty 25,670")
    y += 34
    cv.hline(M, y, W - 2 * M, INK, 2)

    # ---- footer ----
    y += 10
    cv.para(M, y,
            "Also: tributes continue for Warren Buffett, 96, and Sir Michael "
            "Caine, 93, who both died on Tuesday. Reported 3 December 2026.",
            W - 2 * M, 1, GREY, leading=12)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(draw_front_page(), path)
    print(f"wrote {path}: {size} bytes, 1024x1024")


if __name__ == "__main__":
    main()
