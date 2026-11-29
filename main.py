#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026. A make.fun entry.

Slug: news-image-20261129
Prize: $100, top 50 paid; closes Tue 1 Dec 2026 00:00 UTC (07:00 WIB).

A 1024x1024 broadsheet drawn with the Python standard library alone
(struct, zlib, binascii, math; no Pillow, no fonts on disk, no network,
no randomness, no clock). The embedded 5x7 bitmap font and the PNG
writer are written fresh here, from scratch, for this entry.

Thirty real stories from Sun 29 Nov 2026, researched Sun 29 Nov ~10:40 WIB
from live news roundups dated 29 Nov 2026 (Ungated morning briefing,
ODN evening watch, wires via news aggregators): Taiwan's nuclear
referendum passes 62% and the KMT takes 11 of 22 local races; Spain
votes in a snap election; Trump says he urged Putin to pull back in
Europe; a blast by a school in Kunar kills 10 and wounds 110; Ukraine
launches a 460-drone raid on Moscow; an Israeli strike on a Gaza clinic
kills two MSF staff; a 6.7 quake rocks Kamchatka; the FCC clears SpaceX
for up to a million satellites; the 100th Macy's parade marches.

Layout: masthead + date-check strip, hero lead (Taiwan) with a drawn
atom and ballot box, two more leads (Spain, Trump-Putin), a dotted world
map with 10 numbered places, a UTC timeline of the day, and a 3-column
grid of 27 more stories. 30 stories, 10 regions.

Writes /output/entry.png (override with ENTRY_OUTPUT for local testing,
or pass a path as argv[1]). Deterministic: identical bytes every run.
"""

import binascii
import math
import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH, HEIGHT = 1024, 1024
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PAPER = (250, 247, 238)
INK = (18, 18, 18)
GREY = (110, 108, 100)
LIGHT = (226, 222, 210)
RED = (178, 34, 28)
BLUE = (28, 68, 140)
TEAL = (14, 110, 105)
GOLD = (176, 124, 20)
NAVY = (22, 42, 84)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits ("1" = ink).
# Written fresh here; lowercase folds to uppercase in draw_text.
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
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# Sanity: every glyph is 7 rows of 5 bits.
for _g in FONT.values():
    assert len(_g) == 7 and all(len(_r) == 5 for _r in _g)


class Page:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            at = (y * self.w + x) * 3
            self.px[at:at + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        for yy in range(max(0, y0), min(self.h, y1)):
            for xx in range(max(0, x0), min(self.w, x1)):
                self.put(xx, yy, colour)

    def hline(self, x0, x1, y, colour, thick=1):
        self.rect(x0, y, x1, y + thick, colour)

    def vline(self, x, y0, y1, colour, thick=1):
        self.rect(x, y0, x + thick, y1, colour)

    def line(self, x0, y0, x1, y1, colour):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.put(x, y, colour)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, colour, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.put(xx, yy, colour)
                elif r * r - 2 * r <= d <= r * r:
                    self.put(xx, yy, colour)

    def ellipse(self, cx, cy, a, b, angle_deg, colour):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        for t in range(360):
            th = math.radians(t)
            ex, ey = a * math.cos(th), b * math.sin(th)
            x = int(cx + ex * ca - ey * sa)
            y = int(cy + ex * sa + ey * ca)
            self.put(x, y, colour)
            self.put(x + 1, y, colour)

    def draw_text(self, x, y, s, scale, colour):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale,
                                  y + (row + 1) * scale, colour)
            cx += 6 * scale

    def measure(self, s, scale):
        return (6 * len(s) - 1) * scale

    def centred(self, y, s, scale, colour):
        self.draw_text((self.w - self.measure(s, scale)) // 2, y, s, scale, colour)


def wrap_lines(page, text, scale, max_w):
    """Greedy word wrap measured with the bitmap font. Returns lines."""
    words = text.split()
    lines, line = [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if page.measure(trial, scale) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def encode_png(page):
    def piece(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(HEIGHT):
        raw.append(0)  # filter: none
        raw += page.px[yy * WIDTH * 3:(yy + 1) * WIDTH * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + piece(b"IHDR", ihdr)
            + piece(b"IDAT", idat) + piece(b"IEND", b""))


# --- World map: a 72x26 coarse land mask, drawn as dots. ---
# Rough equirectangular sketch: North America left, Europe/Africa centre,
# Asia right, Australia lower right. Readable with the region labels.
WORLD_MAP = [
    "                                                                        ",
    "                   ###                                                    ",
    "   ############     #            ###  #################################  ",
    "  ##############              ######  ################################## ",
    "  ###############              #####  ################################## ",
    "   #############               ####   #################################  ",
    "    ###########                 ##     ###############################   ",
    "     #########                 ###      ############################     ",
    "      #######                   ###      #########################       ",
    "       #####                    ########  ######################        ",
    "        ###                      ######    ##################           ",
    "        ##                        ####     ###############              ",
    "               #                   ##       ##########   ##             ",
    "              ###                  ##        ########    ####           ",
    "              #####                ###         ####                     ",
    "               #####               ####        ###       ########       ",
    "                ####               #####                 #########      ",
    "                ###                 ####                  #######       ",
    "                 ##                 ###                   #####        ",
    "                 #                  ##                     ###          ",
    "                                       #                               ",
    "                                                                        ",
    "                                                                        ",
    "                                                                        ",
    "                                                                        ",
]

# (number, label, map column, map row)
PLACES = [
    (1, "TAIWAN", 63, 7),
    (2, "SPAIN", 33, 6),
    (3, "MOSCOW", 42, 3),
    (4, "GAZA", 41, 8),
    (5, "KUNAR", 50, 6),
    (6, "KAMCHATKA", 68, 3),
    (7, "CALIFORNIA", 5, 8),
    (8, "FALKLANDS", 20, 21),
    (9, "VICTORIA", 64, 19),
    (10, "RIYADH", 45, 10),
]

# Hero lead and the two right-hand leads: (kicker, headline lines, summary)
HERO = (
    "LEAD STORY - TAIWAN",
    ["TAIWAN VOTES", "NUCLEAR BACK"],
    "REFERENDUM PASSES 62% TO 38%: 7.43M YES, "
    "4.56M NO. THE NUCLEAR-FREE POLICY ENDS. "
    "KMT WINS 11 OF 22 RACES.",
)
LEADS = [
    ("SPAIN - ELECTION DAY",
     "SPAIN VOTES TODAY",
     "POLLS 09:00-20:00 CET. 38.7M VOTERS. PP LEADS."),
    ("USA - TO MOSCOW",
     "PULL BACK, PUTIN",
     "TRUMP URGED PUTIN TO HALT ACTION IN EUROPE."),
]

# The day in UTC bands: (band, event)
TIMELINE = [
    ("OVERNIGHT", "TAIWAN COUNT DONE - NUCLEAR YES 62%"),
    ("MORNING", "KUNAR BLAST: 10 DEAD, 110 HURT"),
    ("MORNING", "460 UKRAINIAN DRONES HIT MOSCOW"),
    ("MIDDAY", "GAZA CLINIC STRIKE KILLS 2 MSF STAFF"),
    ("AFTERNOON", "SPAIN VOTES - POLLS OPEN 09:00 CET"),
    ("EVENING", "MACY'S 100TH PARADE MARCHES IN NY"),
]

# Grid stories: (headline, summary). 27 stories, 9 per column.
STORIES = [
    ("UKRAINE: 460 DRONES HIT MOSCOW",
     "UKRAINE'S BIGGEST DRONE RAID SHUTS MOSCOW AIRPORTS."),
    ("UKRAINE: 10 CIVILIANS KILLED",
     "RUSSIAN DRONE STRIKES KILL 10, SEVEN IN NIZHYN."),
    ("GAZA: 2 MSF STAFF KILLED",
     "ISRAELI STRIKE ON A CLINIC KILLS TWO AID WORKERS."),
    ("GAZA: HAMAS LEADER SURVIVES",
     "HAMAS SAYS ISRAEL TRIED TO KILL AL-HAYYA. HE LIVED."),
    ("RIYADH: MISSILES STOPPED",
     "SAUDI COALITION INTERCEPTS 2 HOUTHI MISSILES."),
    ("GULF: US DOWNS DRONES",
     "US FORCES DOWN IRAN-LINKED DRONES NEAR A UK BASE."),
    ("ALBANIA: PROTESTS TURN VIOLENT",
     "8 HURT, 3 HELD AS PROTESTERS DEMAND PM QUITS."),
    ("POLAND: BORDER BUFFER EXTENDED",
     "POLAND EXTENDS ITS BELARUS BUFFER ZONE 3 MONTHS."),
    ("KAMCHATKA: QUAKE 6.7",
     "MAGNITUDE 6.7 QUAKE ROCKS RUSSIA'S FAR EAST."),
    ("TAIWAN: KMT 11, DPP 10",
     "KMT TAKES 11 OF 22 RACES. TAIPEI STAYS KMT."),
    ("TAIWAN: YUNLIN BY 173 VOTES",
     "ONE COUNTY DECIDED BY 173 VOTES. RECOUNT LIKELY."),
    ("MYANMAR: STRIKES KILL 60",
     "THREE DAYS OF AIRSTRIKES KILL 60, 21 AT A WEDDING."),
    ("KUNAR: SCHOOL BLAST KILLS 10",
     "BLAST BY A SCHOOL KILLS 10, WOUNDS 110 CHILDREN."),
    ("AFGHANISTAN: WOMEN RENAMED",
     "TALIBAN ORDERS WOMEN'S NAMES CHANGED TO 'BIBI'."),
    ("TURKEY: TV CHANNEL SHUT",
     "TURKEY DISMANTLES A PRO-OPPOSITION TV CHANNEL."),
    ("SYRIA: 2 OFFICERS KILLED",
     "TWO SECURITY OFFICERS KILLED IN DEIR EZ-ZOR."),
    ("AUSTRALIA: VICTORIA FLIPS",
     "VICTORIA FLIPS AFTER 12 YEARS OF LABOR RULE."),
    ("NEW ZEALAND: 65-65 DEADLOCK",
     "SPLIT 65-65 OF 130 SEATS. NOBODY HAS 66."),
    ("CALIFORNIA: QUAKE 5.0",
     "MAGNITUDE 5.0 QUAKE FELT IN LOS ANGELES."),
    ("NEW YORK: MACY'S 100TH PARADE",
     "THE 100TH PARADE MARCHES, TWO DAYS LATE."),
    ("COSTA RICA: UN ENVOY BARRED",
     "COSTA RICA BARS UN RAPPORTEUR ALBANESE AT AIRPORT."),
    ("USA: GROWTH UP TO 4.3%",
     "US Q3 GROWTH REVISED UP TO 4.3%. TRUMP OBJECTS."),
    ("UK: PENSIONS CYBER ATTACK",
     "UK PENSIONS DEPT HIT BY DELIBERATE CYBER ATTACK."),
    ("SUDAN: ARMY TAKES VILLAGE",
     "SUDANESE ARMY SEIZES SAMSOUR VILLAGE IN BLUE NILE."),
    ("FALKLANDS: ARGENTINA LOSES BID",
     "TRIBUNAL REJECTS BID TO HALT SEA LION OIL DRILLING."),
    ("SPACE: SPACEX GETS 1M SATELLITES",
     "FCC APPROVES UP TO 1M SATELLITES FOR AI IN ORBIT."),
    ("SPACE: MUSK PLEDGES SHARES",
     "MUSK AND SPACEX PLEDGE SHARES TO US CHILDREN."),
]


TAG_COLOURS = [RED, BLUE, TEAL, GOLD, NAVY]


def render_page():
    page = Page(WIDTH, HEIGHT, PAPER)

    # --- Masthead. ---
    page.rect(0, 0, WIDTH, 88, BLACK)
    page.centred(12, "THE WORLD IN ONE DAY", 7, WHITE)
    page.centred(64, "SUNDAY 29 NOVEMBER 2026", 3, WHITE)

    # --- Date-check strip. ---
    page.centred(96, "SUNDAY 29 NOVEMBER 2026 - 30 STORIES - "
                 "10 REGIONS - ONE DAY, ONE PAGE", 2, INK)
    page.hline(0, WIDTH, 112, BLACK, 2)

    # --- Hero lead: Taiwan. ---
    page.rect(24, 114, 640, 292, WHITE)
    page.rect(24, 114, 640, 116, BLACK)
    page.rect(24, 290, 640, 292, BLACK)
    page.rect(24, 114, 26, 292, BLACK)
    page.rect(638, 114, 640, 292, BLACK)
    page.rect(40, 122, 340, 142, RED)
    page.draw_text(48, 127, HERO[0], 2, WHITE)
    y = 152
    for ln in HERO[1]:
        page.draw_text(40, y, ln, 5, INK)
        y += 38
    y = 230
    for ln in wrap_lines(page, HERO[2], 2, 400):
        page.draw_text(40, y, ln, 2, (60, 60, 60))
        y += 15
    # Drawn atom + ballot box on the hero's right.
    page.ellipse(545, 185, 46, 17, 0, BLUE)
    page.ellipse(545, 185, 46, 17, 60, BLUE)
    page.ellipse(545, 185, 46, 17, 120, BLUE)
    page.circle(545, 185, 5, RED, fill=True)
    page.circle(591, 185, 3, RED, fill=True)
    page.rect(525, 218, 565, 246, WHITE)
    page.rect(525, 218, 565, 220, BLACK)
    page.rect(525, 244, 565, 246, BLACK)
    page.rect(525, 218, 527, 246, BLACK)
    page.rect(563, 218, 565, 246, BLACK)
    page.draw_text(533, 228, "YES", 1, INK)
    page.rect(495, 246, 600, 288, WHITE)
    for xx in range(495, 600):
        page.put(xx, 246, BLACK)
        page.put(xx, 287, BLACK)
    for yy in range(246, 288):
        page.put(495, yy, BLACK)
        page.put(599, yy, BLACK)
    page.hline(515, 580, 256, BLACK, 2)

    # --- Right-hand leads: Spain, Trump-Putin. ---
    for i, (kick, head, summ) in enumerate(LEADS):
        y0 = 114 + i * 89
        y1 = y0 + 89
        page.rect(656, y0, 1000, y1, WHITE)
        page.rect(656, y0, 1000, y0 + 2, BLACK)
        page.rect(656, y1 - 2, 1000, y1, BLACK)
        page.rect(656, y0, 658, y1, BLACK)
        page.rect(998, y0, 1000, y1, BLACK)
        page.draw_text(672, y0 + 8, kick, 2, RED)
        hy = y0 + 30
        for ln in wrap_lines(page, head, 3, 312):
            page.draw_text(672, hy, ln, 3, INK)
            hy += 23
        sy = hy + 2
        for ln in wrap_lines(page, summ, 2, 312)[:2]:
            page.draw_text(672, sy, ln, 2, (60, 60, 60))
            sy += 15

    # --- World map + legend. ---
    page.draw_text(24, 298, "THE WORLD AT A GLANCE - "
                 "10 PLACES THAT MADE THE NEWS", 2, INK)
    for r, row in enumerate(WORLD_MAP):
        for c, ch in enumerate(row):
            if ch == "#":
                page.rect(28 + int(c * 7.39), 316 + int(r * 4.55),
                          28 + int(c * 7.39) + 5, 316 + int(r * 4.55) + 4,
                          NAVY)
    for num, label, mc, mr in PLACES:
        px = 28 + int(mc * 7.39) + 2
        py = 316 + int(mr * 4.55) + 2
        page.circle(px, py, 7, RED, fill=True)
        page.circle(px, py, 7, WHITE)
        txt = str(num)
        page.draw_text(px - (3 * len(txt)) - 1, py - 3, txt, 1, WHITE)
    for i, (num, label, _mc, _mr) in enumerate(PLACES):
        lx = 576 + (i // 5) * 224
        ly = 318 + (i % 5) * 22
        page.circle(lx + 6, ly + 6, 6, RED, fill=True)
        txt = str(num)
        page.draw_text(lx + 6 - (3 * len(txt)) - 1, ly + 3, txt, 1, WHITE)
        page.draw_text(lx + 18, ly, label, 2, INK)

    # --- UTC timeline. ---
    page.draw_text(24, 438, "29 NOVEMBER IN UTC - "
                 "THE DAY AS IT UNFOLDED", 2, INK)
    timeline_rows = [
        "OVERNIGHT: TAIWAN COUNT DONE",
        "MORNING: KUNAR BLAST: 10 DEAD",
        "MORNING: 460 DRONES HIT MOSCOW",
        "MIDDAY: GAZA CLINIC STRIKE",
        "AFTERNOON: SPAIN VOTES",
        "EVENING: MACY'S 100TH PARADE",
    ]
    for i, row in enumerate(timeline_rows):
        tx = 24 + (i % 2) * 488
        ty = 454 + (i // 2) * 13
        page.rect(tx, ty + 3, tx + 8, ty + 11, RED)
        page.draw_text(tx + 14, ty, row, 2, INK)

    # --- Story grid: 3 columns x 9. ---
    col_w = 314
    for i, (head, summ) in enumerate(STORIES):
        col, row = i // 9, i % 9
        x0 = 24 + col * 330
        y0 = 502 + row * 51
        colour = TAG_COLOURS[i % len(TAG_COLOURS)]
        page.rect(x0, y0 + 3, x0 + 8, y0 + 11, colour)
        hy = y0
        head_lines = wrap_lines(page, head, 2, col_w - 14)[:2]
        for ln in head_lines:
            page.draw_text(x0 + 14, hy, ln, 2, INK)
            hy += 15
        sy = hy + 2
        for ln in wrap_lines(page, summ, 1, col_w)[:2]:
            page.draw_text(x0, sy, ln, 1, (70, 70, 70))
            sy += 9
        page.hline(x0, x0 + col_w, y0 + 48, LIGHT, 1)
    page.vline(346, 502, 961, LIGHT, 1)
    page.vline(676, 502, 961, LIGHT, 1)

    # --- Footer. ---
    page.rect(0, 968, WIDTH, HEIGHT, BLACK)
    page.centred(980, "30 STORIES. ONE DAY. SUNDAY 29 NOVEMBER 2026.",
                 3, WHITE)
    page.centred(1006, "DRAWN FROM THE DAY'S REPORTS - "
                 "NO PHOTOGRAPHS", 2, WHITE)
    return page


def main() -> None:
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        target = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_png(render_page()))


if __name__ == "__main__":
    main()
