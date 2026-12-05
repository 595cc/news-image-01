#!/usr/bin/env python3
"""Render the Dec 4 2026 world-news front page (1024x1024 PNG) — REDESIGN.

Not a copy of the Dec 3 winner's layout. Our own structure:
  * restyled masthead + separate "TOP LINES" ticker strip
  * story 1 as a full-width lead banner; stories 2-3 as two half-width features
  * stories 4-13 grouped by REGION in four labelled mini-sections
  * region colour system (Americas blue / Europe violet / Asia-Pacific teal /
    Africa & Middle East burnt orange) carried through badges, cards and map pins
  * "IN NUMBERS" as a 6-tile strip with region-coloured numerals
  * world map drawn from real lon/lat coastline outlines (Natural Earth style),
    with ocean labels and region-coloured pins 1-13

Deterministic: fixed fonts, fixed geometry, no randomness, no time,
no network. Run twice -> byte-identical output.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

# ---- palette: our own, not the winner's navy/red ----
INK = (16, 42, 58)          # deep slate-teal masthead / ink
INK2 = (24, 58, 76)
GOLD = (198, 158, 44)
CREAM = (247, 244, 237)
PAPER = (255, 255, 255)
LGREY = (238, 236, 230)
GREY = (96, 100, 104)
DARK = (24, 24, 24)
WHITE = (255, 255, 255)
SKY = (168, 205, 225)

# Region colour system
REGION = {
    "americas": {"name": "AMERICAS", "col": (28, 88, 158), "light": (226, 236, 248)},
    "europe": {"name": "EUROPE", "col": (108, 68, 158), "light": (236, 230, 247)},
    "apac": {"name": "ASIA-PACIFIC", "col": (0, 128, 118), "light": (222, 240, 238)},
    "africa": {"name": "AFRICA & MIDDLE EAST", "col": (188, 88, 28), "light": (249, 232, 220)},
}
STATUS_COL = {"CONFIRMED": (28, 120, 70), "OFFICIAL": (30, 90, 160),
              "REPORTED": (180, 120, 20), "CLAIM": (150, 150, 150)}

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, fnt, fill=DARK, anchor="la"):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def para(draw, x, y, s, fnt, max_w, fill=DARK, leading=None):
    if leading is None:
        leading = fnt.size + 3
    for ln in wrap(draw, s, fnt, max_w):
        text(draw, (x, y), ln, fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, s, fnt, bg, fg=WHITE):
    w = draw.textlength(s, font=fnt) + 10
    h = fnt.size + 6
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    text(draw, (x + 5, y + 3), s, fnt, fill=fg)
    return w


def status_badge(draw, x, y, s, fnt):
    return badge(draw, x, y, s, fnt, STATUS_COL.get(s, (28, 120, 70)))


def num_badge(draw, cx, cy, n, col):
    """Round region-coloured number badge, centred on (cx, cy)."""
    r = 11
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=WHITE, width=2)
    text(draw, (cx, cy - 6), str(n), font(SANS_B, 11), fill=WHITE, anchor="ma")


# ---------------- drawn editorial scenes (code shapes only) ----------------

def scene(draw, box, kind, accent):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    w, h = x1 - x0, y1 - y0
    if kind == "chart":
        base = y1 - 6
        vals = [0.25, 0.4, 0.35, 0.55, 0.5, 0.7, 0.65, 0.85]
        bw = w / 10
        for i, v in enumerate(vals):
            col = (200, 60, 40) if i >= 5 else (60, 120, 180)
            draw.rectangle([x0 + 8 + i * bw, base - v * (h - 18), x0 + 8 + (i + 0.7) * bw, base], fill=col)
        draw.line([x0 + 6, base, x1 - 6, base], fill=DARK, width=2)
    elif kind == "flood":
        draw.polygon([(x0 + w * 0.1, y0 + h * 0.7), (x0 + w * 0.25, y0 + h * 0.35),
                      (x0 + w * 0.4, y0 + h * 0.7)], fill=(240, 240, 230))
        draw.polygon([(x0 + w * 0.5, y0 + h * 0.7), (x0 + w * 0.65, y0 + h * 0.35),
                      (x0 + w * 0.8, y0 + h * 0.7)], fill=(220, 220, 210))
        draw.rectangle([x0, y0 + h * 0.7, x1, y1], fill=(70, 130, 180))
        for i in range(4):
            draw.arc([x0 + 10 + i * 22, y0 + h * 0.78, x0 + 30 + i * 22, y0 + h * 0.92], 0, 180, fill=WHITE, width=2)
    elif kind == "mountain":
        draw.polygon([(x0, y1), (x0 + w * 0.3, y0 + h * 0.2), (x0 + w * 0.55, y1)], fill=(140, 140, 150))
        draw.polygon([(x0 + w * 0.4, y1), (x0 + w * 0.7, y0 + h * 0.1), (x1, y1)], fill=(110, 110, 125))
        draw.polygon([(x0 + w * 0.62, y0 + h * 0.1), (x0 + w * 0.7, y0 + h * 0.1),
                      (x0 + w * 0.68, y0 + h * 0.28), (x0 + w * 0.64, y0 + h * 0.28)], fill=WHITE)
        draw.rectangle([x0, y0 + h * 0.8, x1, y1], fill=(90, 90, 95))
    elif kind == "ship":
        draw.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(50, 110, 160))
        draw.polygon([(x0 + w * 0.15, y0 + h * 0.62), (x0 + w * 0.85, y0 + h * 0.62),
                      (x0 + w * 0.75, y0 + h * 0.45), (x0 + w * 0.25, y0 + h * 0.45)], fill=(120, 120, 125))
        draw.rectangle([x0 + w * 0.42, y0 + h * 0.25, x0 + w * 0.58, y0 + h * 0.45], fill=(160, 160, 165))
        draw.line([x0 + w * 0.5, y0 + h * 0.08, x0 + w * 0.5, y0 + h * 0.25], fill=DARK, width=2)
        draw.polygon([(x0 + w * 0.5, y0 + h * 0.08), (x0 + w * 0.68, y0 + h * 0.15),
                      (x0 + w * 0.5, y0 + h * 0.22)], fill=(198, 32, 32))
    elif kind == "space":
        draw.rectangle(box, fill=(10, 15, 40))
        for (sx, sy) in [(0.15, 0.2), (0.3, 0.1), (0.7, 0.25), (0.85, 0.12), (0.5, 0.3), (0.2, 0.45)]:
            draw.ellipse([x0 + w * sx - 2, y0 + h * sy - 2, x0 + w * sx + 2, y0 + h * sy + 2], fill=WHITE)
        draw.ellipse([x0 + w * 0.68, y0 + h * 0.45, x0 + w * 0.95, y0 + h * 0.85], fill=(210, 170, 110))
        draw.ellipse([x0 + w * 0.62, y0 + h * 0.6, x0 + w * 0.78, y0 + h * 0.72], fill=(140, 140, 150))
        draw.polygon([(x0 + w * 0.1, y0 + h * 0.75), (x0 + w * 0.35, y0 + h * 0.55),
                      (x0 + w * 0.45, y0 + h * 0.75)], fill=(200, 200, 200))
    elif kind == "chip":
        draw.rectangle(box, fill=(30, 40, 70))
        draw.rectangle([x0 + w * 0.32, y0 + h * 0.25, x0 + w * 0.68, y0 + h * 0.75], fill=(20, 90, 60))
        draw.rectangle([x0 + w * 0.42, y0 + h * 0.38, x0 + w * 0.58, y0 + h * 0.62], fill=(120, 220, 160))
        for i in range(4):
            y = y0 + h * (0.3 + i * 0.14)
            draw.line([x0 + w * 0.15, y, x0 + w * 0.32, y], fill=GOLD, width=2)
            draw.line([x0 + w * 0.68, y, x0 + w * 0.85, y], fill=GOLD, width=2)
    elif kind == "crowd":
        draw.rectangle([x0, y0 + h * 0.65, x1, y1], fill=(200, 190, 170))
        for i in range(7):
            cx = x0 + w * (0.08 + i * 0.13)
            draw.ellipse([cx - 7, y0 + h * 0.35, cx + 7, y0 + h * 0.55], fill=(60 + i * 12, 60, 80))
            draw.rectangle([cx - 9, y0 + h * 0.55, cx + 9, y0 + h * 0.72], fill=(90 + i * 10, 60, 70))
        draw.rectangle([x0 + w * 0.3, y0 + h * 0.12, x0 + w * 0.7, y0 + h * 0.28], fill=WHITE)
        draw.line([x0 + w * 0.5, y0 + h * 0.28, x0 + w * 0.5, y0 + h * 0.4], fill=DARK, width=2)
    elif kind == "plane":
        draw.rectangle(box, fill=(140, 180, 210))
        draw.polygon([(x0 + w * 0.2, y0 + h * 0.5), (x0 + w * 0.8, y0 + h * 0.5),
                      (x0 + w * 0.7, y0 + h * 0.35), (x0 + w * 0.3, y0 + h * 0.35)], fill=WHITE)
        draw.polygon([(x0 + w * 0.45, y0 + h * 0.35), (x0 + w * 0.55, y0 + h * 0.35),
                      (x0 + w * 0.5, y0 + h * 0.15)], fill=WHITE)
        for i in range(3):
            draw.rectangle([x0 + w * (0.3 + i * 0.12), y0 + h * 0.68, x0 + w * (0.38 + i * 0.12), y0 + h * 0.82], fill=WHITE)
    elif kind == "court":
        draw.rectangle([x0, y0 + h * 0.6, x1, y1], fill=(210, 195, 170))
        for i in range(4):
            cx = x0 + w * (0.2 + i * 0.2)
            draw.rectangle([cx - 4, y0 + h * 0.3, cx + 4, y0 + h * 0.62], fill=(200, 185, 150))
        draw.rectangle([x0 + w * 0.1, y0 + h * 0.22, x0 + w * 0.9, y0 + h * 0.32], fill=(190, 170, 130))
        draw.polygon([(x0 + w * 0.35, y0 + h * 0.22), (x0 + w * 0.5, y0 + h * 0.05),
                      (x0 + w * 0.65, y0 + h * 0.22)], fill=(180, 155, 110))
    elif kind == "heat":
        draw.ellipse([x0 + w * 0.35, y0 + h * 0.15, x0 + w * 0.65, y0 + h * 0.55], fill=(250, 180, 40))
        for a in range(0, 360, 45):
            x = x0 + w * 0.5 + 0.32 * w * math.cos(math.radians(a))
            y = y0 + h * 0.35 + 0.32 * h * math.sin(math.radians(a))
            draw.line([x0 + w * 0.5, y0 + h * 0.35, x, y], fill=(250, 180, 40), width=3)
        draw.rectangle([x0, y0 + h * 0.7, x1, y1], fill=(220, 190, 130))
    else:  # generic skyline
        draw.rectangle([x0, y0 + h * 0.6, x1, y1], fill=(190, 190, 190))
        for i, bh in enumerate([0.35, 0.5, 0.3, 0.55, 0.4]):
            draw.rectangle([x0 + w * (0.06 + i * 0.18), y0 + h * (0.65 - bh),
                            x0 + w * (0.2 + i * 0.18), y0 + h * 0.65], fill=(120, 120, 130))


# ---------------- real world map: lon/lat outlines (Natural Earth style) ----------------
# Equirectangular: lon -180..180 -> map width, lat 78..-58 -> map height.

MAP_LAND = (206, 192, 168)
MAP_SEA = (223, 233, 240)

NORTH_AMERICA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
    (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
    (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-77, 7), (-79, 9),
    (-81, 13), (-84, 16), (-87, 15), (-88, 18), (-90, 21), (-91, 19), (-96, 19),
    (-97, 22), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32),
    (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52),
    (-60, 55), (-64, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-92, 66),
    (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
    (-25, 74), (-35, 76), (-55, 76), (-60, 74), (-58, 70)]
SOUTH_AMERICA = [(-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-52, 5),
    (-50, 0), (-44, -3), (-35, -8), (-35, -15), (-39, -20), (-41, -28), (-48, -28),
    (-52, -33), (-57, -38), (-62, -41), (-65, -45), (-68, -50), (-69, -55),
    (-70, -53), (-73, -50), (-73, -44), (-72, -37), (-71, -30), (-70, -22),
    (-70, -18), (-75, -15), (-79, -8), (-81, -4), (-80, 0), (-77, 4)]
AFRICA = [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37),
    (11, 34), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28), (36, 23), (37, 18),
    (39, 15), (41, 11), (44, 11), (48, 11), (51, 12), (46, 5), (41, 0), (40, -5),
    (39, -10), (40, -15), (36, -20), (35, -25), (32, -29), (28, -33), (20, -35),
    (17, -32), (15, -27), (13, -22), (12, -17), (13, -12), (12, -6), (9, -1),
    (9, 4), (-8, 5), (-13, 8), (-17, 12)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
    (43, -22), (43, -18)]
# Eurasia in one landmass: Iberia -> Arctic coast -> Pacific coast -> SE Asia
# -> India -> Arabia -> Levant/Turkey -> Greece/Italy -> France -> Iberia.
EURASIA = [(-9, 37), (-9, 43), (-2, 44), (-1, 48), (2, 51), (7, 54), (8, 57),
    (5, 60), (10, 62), (18, 64), (24, 69), (30, 70), (38, 68), (48, 69), (58, 69),
    (68, 72), (75, 73), (85, 75), (95, 76), (105, 77), (115, 74), (125, 73),
    (135, 72), (145, 72), (155, 70), (162, 69), (170, 67), (178, 65), (173, 63),
    (170, 60), (162, 59), (158, 53), (156, 51), (150, 59), (142, 52), (141, 50),
    (140, 45), (138, 40), (135, 35), (130, 33), (127, 35), (126, 38), (129, 42),
    (132, 43), (135, 44), (139, 41), (140, 38), (141, 35), (139, 32), (137, 34),
    (135, 34), (133, 34), (131, 33), (129, 32), (127, 31), (126, 28), (124, 30),
    (122, 31), (121, 28), (120, 25), (119, 23), (117, 22), (114, 22), (111, 21),
    (109, 20), (108, 18), (106, 10), (104, 9), (102, 8), (100, 6), (100, 8),
    (99, 10), (98, 13), (97, 16), (94, 17), (92, 21), (90, 22), (88, 22), (86, 20),
    (84, 18), (82, 17), (80, 15), (80, 12), (77, 8), (76, 10), (74, 14), (73, 18),
    (72, 20), (70, 21), (68, 22), (66, 25), (61, 25), (57, 26), (56, 27), (54, 26),
    (52, 26), (50, 29), (48, 30), (44, 29), (42, 27), (40, 25), (39, 21), (38, 17),
    (40, 15), (43, 12), (45, 12), (48, 14), (51, 14), (54, 16), (57, 19), (59, 22),
    (58, 24), (56, 26), (55, 17), (52, 16), (48, 14), (44, 13), (42, 15), (40, 17),
    (39, 20), (38, 22), (37, 24), (36, 26), (35, 28), (34, 29), (35, 31), (36, 36),
    (33, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37), (23, 40), (21, 40),
    (19, 42), (19, 44), (16, 44), (14, 45), (12, 44), (10, 44), (8, 44), (6, 43),
    (3, 43), (0, 40), (-2, 37), (-6, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36), (141, 39),
    (141, 41), (140, 44), (142, 45), (141, 42), (139, 40), (137, 38), (135, 36),
    (133, 34), (131, 32)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -5), (100, -1), (97, 3)]
JAVA = [(105, -6), (110, -7), (114, -8), (112, -7), (107, -7)]
BORNEO = [(109, 1), (113, 3), (117, 5), (119, 1), (117, -2), (114, -3), (110, -2)]
SULAWESI = [(119, -1), (121, -1), (123, 0), (121, -3), (120, -5)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
    (142, -8), (137, -7), (133, -4)]
PHILIPPINES = [(120, 18), (122, 18), (122, 14), (121, 13), (123, 10), (124, 9),
    (126, 7), (122, 7), (120, 10), (120, 14)]
AUSTRALIA = [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
    (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
    (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
    (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
    (122, -17), (118, -20)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (174, -41), (171, -44), (168, -46)]

LAND_POLYS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, MADAGASCAR,
              EURASIA, UK, JAPAN, SUMATRA, JAVA, BORNEO, SULAWESI, NEW_GUINEA,
              PHILIPPINES, AUSTRALIA, NEW_ZEALAND]

# Pin positions in lon/lat, by story number
PINS = {1: (141, -6), 2: (-98, 39), 3: (34.5, 31.5), 4: (37, 55), 5: (-122, 37),
        6: (2, 48), 7: (-82, 23), 8: (35.5, 33.9), 9: (25, -2), 10: (121, 14),
        11: (78, 21), 12: (-80.5, 28.5), 13: (151, -34)}

from data import FEATURED, BRIEF, NUMBERS, TICKER, EXCLUDED, NUM_REGIONS  # noqa: E402


def draw_map(d, box):
    """Real-outline world map with region-coloured pins and ocean labels."""
    mx, my, mw, mh = box
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_SEA)

    def proj(lon, lat):
        x = mx + (lon + 180.0) / 360.0 * mw
        y = my + (78.0 - lat) / 136.0 * mh
        return (x, y)

    for poly in LAND_POLYS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=MAP_LAND)
    # ocean labels (small caps, grey-blue)
    for lon, lat, s in [(-150, 12, "PACIFIC"), (-150, -28, "PACIFIC"),
                        (-30, 8, "ATLANTIC"), (75, -32, "INDIAN")]:
        x, y = proj(lon, lat)
        text(d, (x, y), s, font(SANS_B, 8), fill=(140, 158, 172), anchor="ma")
    # pins: region colour, white ring, number. Pins 8 (Beirut) and 7 (Cuba)
    # sit ~3px / ~9px from pins 3 (Gaza) and 12 (Florida) at this scale,
    # so their badges are offset with leader lines.
    by_n = {s["n"]: s for s in FEATURED}
    for n, (lon, lat) in PINS.items():
        x, y = proj(lon, lat)
        col = REGION[by_n[n]["region"]]["col"]
        if n in (7, 8):
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=col, outline=WHITE, width=1)
            bx, by = (x - 18, y + 16) if n == 7 else (x + 18, y - 16)
            d.line([x, y, bx, by], fill=col, width=1)
            d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=col, outline=WHITE, width=2)
            text(d, (bx, by - 5), str(n), font(SANS_B, 9), fill=WHITE, anchor="ma")
            continue
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col, outline=WHITE, width=2)
        text(d, (x, y - 5), str(n), font(SANS_B, 9), fill=WHITE, anchor="ma")


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    mx = 14

    # ---- masthead (restyled: title left, counts right, gold rule below) ----
    d.rectangle([0, 0, W, 64], fill=INK)
    d.rectangle([0, 64, W, 67], fill=GOLD)
    text(d, (mx, 7), "T H E   W O R L D   I N   O N E   D A Y", font(SANS_B, 12), fill=GOLD)
    text(d, (mx, 24), "Friday 4 December 2026", font(SERIF, 34), fill=WHITE)
    text(d, (W - mx, 10), "29 SOURCED STORIES  \u00b7  13 DRAWN SCENES", font(SANS_B, 10), fill=WHITE, anchor="ra")
    text(d, (W - mx, 26), "16 IN BRIEF  \u00b7  ALL TIMES UTC", font(SANS_B, 10), fill=WHITE, anchor="ra")
    text(d, (W - mx, 44), "FRIDAY  \u00b7  ONE DAY, ONE PAGE", font(SANS, 9), fill=(180, 195, 205), anchor="ra")

    # ---- ticker strip (separate from masthead, unlike the winner) ----
    d.rectangle([0, 67, W, 83], fill=LGREY)
    text(d, (mx, 71), "TOP LINES", font(SANS_B, 9), fill=REGION["africa"]["col"])
    text(d, (mx + 62, 71), TICKER, font(SANS, 10), fill=DARK)

    # ---- LEAD: story 1 full-width banner ----
    s1 = FEATURED[0]
    r1 = REGION[s1["region"]]
    y = 89
    lead_h = 158
    d.rectangle([mx, y, W - mx, y + lead_h], fill=PAPER, outline=r1["col"], width=2)
    d.rectangle([mx, y, W - mx, y + 4], fill=r1["col"])
    tx = mx + 16
    tw = 520
    yy = y + 14
    num_badge(d, tx + 11, yy + 10, 1, r1["col"])
    text(d, (tx + 28, yy + 2), s1["cat"], font(SANS_B, 11), fill=r1["col"])
    badge(d, tx + 28, yy + 18, s1["badge"], font(SANS_B, 10), r1["col"])
    yy += 40
    yy = para(d, tx, yy, s1["headline"], font(SERIF, 25), tw, leading=27)
    yy = para(d, tx, yy + 4, s1["summary"], font(SANS, 12), tw, fill=(40, 40, 40), leading=15)
    yy = para(d, tx, yy + 4, "WHY IT MATTERS: " + s1["why"], font(SANS, 11), tw, fill=GREY, leading=14)
    text(d, (tx, y + lead_h - 16), s1["source"], font(SANS, 10), fill=GREY)
    status_badge(d, tx + 120, y + lead_h - 19, s1["status"], font(SANS_B, 9))
    scene(d, (mx + 556, y + 8, W - mx - 4, y + lead_h - 4), s1["scene"], r1["col"])

    # ---- stories 2-3: two half-width features ----
    y = 253
    fh = 142
    cw2 = (W - 2 * mx - 10) // 2
    for i, s in enumerate(FEATURED[1:3]):
        r = REGION[s["region"]]
        x = mx + i * (cw2 + 10)
        d.rectangle([x, y, x + cw2, y + fh], fill=PAPER, outline=r["col"], width=1)
        d.rectangle([x, y, x + cw2, y + 3], fill=r["col"])
        scene(d, (x + 4, y + 7, x + cw2 - 4, y + 57), s["scene"], r["col"])
        num_badge(d, x + 16, y + 19, s["n"], r["col"])
        bw = d.textlength(s["badge"], font=font(SANS_B, 9)) + 10
        d.rounded_rectangle([x + cw2 - bw - 8, y + 11, x + cw2 - 8, y + 11 + 16], radius=3, fill=r["col"])
        text(d, (x + cw2 - bw - 3, y + 13), s["badge"], font(SANS_B, 9), fill=WHITE)
        yy = y + 62
        text(d, (x + 8, yy), s["cat"], font(SANS_B, 10), fill=r["col"])
        yy += 13
        yy = para(d, x + 8, yy, s["headline"], font(SANS_B, 15), cw2 - 16, leading=17)
        yy = para(d, x + 8, yy + 1, s["summary"], font(SANS, 10), cw2 - 16, fill=(40, 40, 40), leading=12)
        yy = para(d, x + 8, yy + 1, "WHY IT MATTERS: " + s["why"], font(SANS, 9), cw2 - 16, fill=GREY, leading=11)
        text(d, (x + 8, y + fh - 13), s["source"], font(SANS, 9), fill=GREY)
        status_badge(d, x + cw2 - 70, y + fh - 16, s["status"], font(SANS_B, 8))

    # ---- IN NUMBERS: 6-tile strip, numerals coloured by region ----
    y = 401
    nh = 48
    d.rectangle([mx, y, W - mx, y + nh], fill=PAPER)
    text(d, (mx + 8, y + 6), "IN", font(SANS_B, 10), fill=DARK)
    text(d, (mx + 8, y + 18), "NUMBERS", font(SANS_B, 10), fill=DARK)
    text(d, (mx + 8, y + 32), "FRIDAY", font(SANS_B, 8), fill=GREY)
    tile_w = (W - 2 * mx - 86) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = mx + 86 + i * tile_w
        if i:
            d.line([x - 5, y + 6, x - 5, y + nh - 6], fill=LGREY, width=1)
        col = REGION[NUM_REGIONS[i]]["col"]
        text(d, (x, y + 4), num, font(SANS_B, 21), fill=col)
        para(d, x, y + 28, lab, font(SANS, 9), tile_w - 8, fill=GREY, leading=10)

    # ---- stories 4-13: four REGION sections, 2x2 grid ----
    y = 455
    groups = [("americas", [5, 7, 12]), ("europe", [4, 6]),
              ("apac", [10, 11, 13]), ("africa", [8, 9])]
    by_n = {s["n"]: s for s in FEATURED}
    sec_w = (W - 2 * mx - 10) // 2
    sec_h = 118
    for gi, (reg, ns) in enumerate(groups):
        r = REGION[reg]
        gx = mx + (gi % 2) * (sec_w + 10)
        gy = y + (gi // 2) * (sec_h + 8)
        d.rectangle([gx, gy, gx + sec_w, gy + sec_h], fill=PAPER)
        d.rectangle([gx, gy, gx + sec_w, gy + 20], fill=r["col"])
        text(d, (gx + 8, gy + 5), r["name"], font(SANS_B, 10), fill=WHITE)
        text(d, (gx + sec_w - 8, gy + 5), "%d STORIES" % len(ns), font(SANS_B, 9), fill=WHITE, anchor="ra")
        ncards = len(ns)
        card_w = (sec_w - 8 - (ncards - 1) * 6) // ncards
        for ci, n in enumerate(ns):
            s = by_n[n]
            x = gx + 4 + ci * (card_w + 6)
            cy = gy + 24
            scene(d, (x, cy, x + card_w, cy + 28), s["scene"], r["col"])
            num_badge(d, x + 11, cy + 11, n, r["col"])
            yy = cy + 31
            text(d, (x, yy), s["cat"], font(SANS_B, 8), fill=r["col"])
            yy += 10
            yy = para(d, x, yy, s["headline"], font(SANS_B, 10), card_w, leading=11)
            yy = para(d, x, yy + 1, s["summary"], font(SANS, 8), card_w, fill=(40, 40, 40), leading=10)
            text(d, (x, gy + sec_h - 11), s["source"], font(SANS, 8), fill=GREY)

    # ---- map + also-on ----
    y = 707
    d.rectangle([0, y, W, y + 26], fill=INK)
    text(d, (mx, y + 6), "THE DAY ON THE MAP", font(SANS_B, 12), fill=WHITE)
    # region key in the map header
    kx = mx + 210
    for reg in ("americas", "europe", "apac", "africa"):
        r = REGION[reg]
        d.ellipse([kx, y + 9, kx + 8, y + 17], fill=r["col"])
        lab = r["name"].title() if reg != "africa" else "Africa & M.E."
        kx += 12
        text(d, (kx, y + 7), lab, font(SANS_B, 8), fill=WHITE)
        kx += d.textlength(lab, font=font(SANS_B, 8)) + 14
    text(d, (W - mx, y + 6), "ALSO ON FRIDAY 4 DECEMBER", font(SANS_B, 12), fill=WHITE, anchor="ra")
    y += 30
    mapx, mapy, mapw, maph = mx, y, 400, 200
    draw_map(d, (mapx, mapy, mapw, maph))
    text(d, (mapx, mapy + maph + 4), "Pins 1\u201313 match the numbered stories above.",
         font(SANS, 8), fill=GREY)
    # 16 in brief, two columns beside the map
    ax = mx + 420
    colw2 = (W - mx - ax - 10) // 2
    text(d, (ax, y - 2), "16 MORE STORIES  \u00b7  ALL SOURCED", font(SANS_B, 9), fill=GOLD)
    for i, b in enumerate(BRIEF):
        col = i % 2
        row = i // 2
        x = ax + col * (colw2 + 10)
        yy = y + 14 + row * 24
        text(d, (x, yy), b["cat"], font(SANS_B, 9), fill=REGION["europe"]["col"])
        xx = x + d.textlength(b["cat"] + " ", font=font(SANS_B, 9))
        hl = b["headline"]
        while d.textlength(hl, font=font(SANS, 9)) > colw2 - (xx - x) - 56 and len(hl) > 10:
            hl = hl[:-1]
        if hl != b["headline"]:
            hl = hl.rstrip() + "\u2026"
        text(d, (xx, yy), hl, font(SANS, 9), fill=DARK)
        text(d, (x + colw2, yy), b["source"], font(SANS, 8), fill=GREY, anchor="ra")

    # ---- footer: excluded + legend ----
    fy = 968
    d.rectangle([mx, fy, W - mx, fy + 22], fill=(245, 225, 225))
    text(d, (mx + 4, fy + 5), "EXCLUDED  \u00b7  NOT DEC 4", font(SANS_B, 9), fill=REGION["africa"]["col"])
    para(d, mx + 132, fy + 5, EXCLUDED, font(SANS, 9), W - 2 * mx - 136, fill=DARK, leading=11)
    text(d, (mx, 994), "All 29 stories occurred or broke on Friday 4 December 2026 (any time zone). Illustrations are drawn editorial artwork.",
         font(SANS, 9), fill=GREY)
    text(d, (W - mx, 1010), "CONFIRMED 2+ outlets  \u00b7  OFFICIAL agency/data  \u00b7  REPORTED aid/local tally  \u00b7  CLAIM unverified",
         font(SANS, 9), fill=GREY, anchor="ra")

    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
