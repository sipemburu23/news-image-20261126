#!/usr/bin/env python3
"""draw.py — news-image-20261126, DARK theme.

Renders entry.png (1024x1024): one dark newspaper page summing up
Thursday 26 November 2026. All facts come ONLY from
news-image-20261126-research.md. No network, no photos, all scenes drawn.
Deterministic: same input -> same bytes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MX = 10
CW = 1004

# ---------------------------------------------------------------- palette
BG      = (13, 27, 46)     # deep navy page
PANEL   = (18, 36, 60)     # slightly lighter navy panel
PANEL2  = (24, 46, 76)     # panel highlight
CARD    = (17, 33, 56)     # card background
CARDART = (28, 52, 84)     # card art sky
INK     = (242, 237, 227)  # off-white text
MUTED   = (170, 182, 198)  # grey-blue secondary text
GOLD    = (232, 184, 72)   # gold accent: headlines, numbers
AMBER   = (245, 200, 90)
TEAL    = (64, 196, 180)   # CONFIRMED tag
RED     = (232, 84, 72)    # REPORTED tag
ORANGE  = (240, 140, 60)
SEA     = (22, 48, 80)     # map sea (dark blue)
LAND    = (198, 186, 148)  # map land (light warm tan, reads solid)
LANDLN  = (13, 27, 46)
RULE    = (64, 86, 118)    # divider lines
WHITE   = (252, 250, 245)
NAVY_TXT = (13, 27, 46)    # dark text on gold chips
GREEN   = (96, 200, 120)

# ---------------------------------------------------------------- fonts
DJV = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DJVB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PF = os.path.join(HERE, "fonts", "PlayfairDisplay.ttf")

_font_cache = {}


def _font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def sans(size):
    return _font(DJV, size)


def sans_b(size):
    return _font(DJVB, size)


def playfair(size):
    return _font(PF, size)


def tw(text, font):
    return font.getlength(text)


def wrap(text, font, max_w):
    """Greedy word wrap. Returns list of lines (never empty)."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit_font(text, path, start, minimum, max_w):
    """Largest font size in [minimum, start] whose text fits max_w."""
    size = start
    while size > minimum and _font(path, size).getlength(text) > max_w:
        size -= 1
    return _font(path, size)


def tag_fill(tag):
    if tag == "CONFIRMED":
        return TEAL
    if tag == "OFFICIAL":
        return GOLD
    return RED  # REPORTED


def tag_text(tag):
    # dark text on gold, white text on teal/red
    return NAVY_TXT if tag == "OFFICIAL" else WHITE


def draw_tag(d, x, y, tag, font):
    """Draw a tag chip; returns its width."""
    w = int(tw(tag, font)) + 12
    h = font.size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=tag_fill(tag))
    d.text((x + 6, y + 3), tag, font=font, fill=tag_text(tag))
    return w

# ---------------------------------------------------------------- data
# All facts from news-image-20261126-research.md. Nothing added.

MASTHEAD = "THE WORLD TODAY"
MAST_DATE = "THURSDAY 26 NOVEMBER 2026"
MAST_META = "38 STORIES  ·  10 REGIONS"

REGIONS = [  # (label, count) — sums to 38
    ("EUROPE", 8), ("MIDEAST", 5), ("LATIN AM.", 5), ("AFRICA", 4),
    ("E. ASIA", 3), ("S. ASIA", 3), ("SE ASIA", 3), ("OCEANIA", 3),
    ("GLOBAL", 2), ("N. AMER.", 2),
]

UTC_POINTS = ["07:13", "07:45", "10:02", "11:00", "16:07", "17:19", "22:04"]

# (value, label, source) — value auto-fits its cell, min 28px
NUMBERS = [
    ("€1.582tn", "EU BUDGET", "AP / Reuters"),
    ("400,000", "JAZAN REFINERY · BPD", "Saudi Energy Min."),
    ("1,645,899", "RUSSIAN LOSSES", "Kyiv Independent"),
    ("973,000", "POWER OUTAGES", "PowerOutage.us"),
    ("$1.6bn", "SURINAME GAS", "Rio Times"),
    ("12,021", "DRC EBOLA CASES", "DRC Health Min."),
]

# Leads: (num, headline, deck, tag, location, chip, banner, scene)
LEADS = [
    (1, "FIRST SPANIARD TO LEAD ECB",
     "De Cos picked; Lagarde out 7 Feb.",
     "CONFIRMED", "FRANKFURT · ECB", "FIRST SPANIARD",
     "ECB · FRANKFURT", "ecb"),
    (2, "STRIKE ON JAZAN REFINERY",
     "Aramco plant hit; worker killed.",
     "CONFIRMED", "JAZAN · RED SEA", "400,000 BPD",
     "RED SEA · SAUDI ARABIA", "jazan"),
    (3, "DRONES HIT KUWAIT BASE",
     "Two Italians die; Tehran denies.",
     "CONFIRMED", "KUWAIT CITY", "2 ITALIANS KILLED",
     "KUWAIT · THE GULF", "kuwait"),
]

# Cards: (num, headline, deck, tag, location, chip, scene)
CARDS = [
    (4, "KATZ: DISPLACE 1 MILLION OR DISARM",
     "Israel threatens mass displacement; Hamas official killed.",
     "CONFIRMED", "GAZA · PALESTINE", "1 MILLION", "gaza"),
    (5, "MISSILES AND DRONES OVERNIGHT",
     "113 drones fired; Ukraine strikes Nevinnomyssk plant.",
     "CONFIRMED", "KYIV + KHARKIV", "113 DRONES", "ukraine"),
    (6, "NO DEAL ON €1.58 TRILLION BUDGET",
     "EU summit fails; Ukraine loan fused with budget fight.",
     "CONFIRMED", "BRUSSELS · BELGIUM", "€1.582TN", "eubudget"),
    (7, "ELECTIONS DELAYED TWO YEARS",
     "Vote moved to Nov 2028; coup marks first anniversary.",
     "OFFICIAL", "BISSAU", "NOV 2028", "guineabissau"),
    (8, "JUNTA REJECTS GENOCIDE RULING",
     "Min Aung Hlaing refuses ICJ verdict for first time.",
     "CONFIRMED", "NAYPYIDAW", "ICJ 9–6", "myanmar"),
    (9, "13 DEAD IN ILLEGAL GOLD MINE",
     "Flood traps miners in Pongkor; 13 missing.",
     "CONFIRMED", "PONGKOR · BOGOR", "13 DEAD", "pongkor"),
    (10, "COURT BLOCKS US EBOLA FACILITY",
     "Judge: quarantine base breached constitution.",
     "OFFICIAL", "NANYUKI · KENYA", "50 BEDS", "kenya"),
    (11, "KURDS PROTEST BAGHDAD TAKEOVER",
     "Protests in Erbil; border crossings closed.",
     "CONFIRMED", "ERBIL · KURDISTAN", "OIL TAKEOVER", "kurds"),
    (12, "BLAST AT BANGKOK OIL DEPOT",
     "Nine injured; fire at distillation tower.",
     "CONFIRMED", "BANGKOK · THAILAND", "9 INJURED", "bangkok"),
    (13, "DEPARDIEU TO STAND TRIAL FOR RAPE",
     "Court orders trial over 2018 assault allegation.",
     "OFFICIAL", "PARIS · FRANCE", "15–20 YEARS", "depardieu"),
]

# Briefs 14-38: (num, text, tag) — text verbatim from research file
BRIEFS = [
    (14, "Kim orders tactical nuclear weapons deployed across domains", "CONFIRMED"),
    (15, "Chinese coast guard boats enter Senkaku waters again", "CONFIRMED"),
    (16, "Japan formally protests proposed US tariffs up to 15%", "OFFICIAL"),
    (17, "Qatar emir, Sisi discuss Gaza ceasefire in Cairo", "CONFIRMED"),
    (18, "DRC Ebola outbreak passes 12,000 cases, 5,904 dead", "CONFIRMED"),
    (19, "Zambia bans protest against lifting presidential term limits", "CONFIRMED"),
    (20, "Fiji, Australia bring Vuvale Union and defence pact into force", "OFFICIAL"),
    (21, "Marape sets December 2 vote on Bougainville independence", "CONFIRMED"),
    (22, "Japan, Marshall Islands forge new maritime security partnership", "OFFICIAL"),
    (23, "Tanker capsizes off Ibiza; one crew member dies", "CONFIRMED"),
    (24, "UK-EU treaty texts reveal 10-year exit penalty clause", "CONFIRMED"),
    (25, "Romania charges top opposition leader Simion with incitement", "OFFICIAL"),
    (26, "India marks 18th anniversary of 26/11 Mumbai attacks", "CONFIRMED"),
    (27, "Jaishankar meets four Indian Ocean ministers in Delhi", "CONFIRMED"),
    (28, "Nepal, UNDP launch $50m Himalayan glacial flood project", "OFFICIAL"),
    (29, "Nvidia halts AI chip shipments to Southeast Asia", "REPORTED"),
    (30, "Ukraine puts Russian losses at 1,645,899 troops total", "REPORTED"),
    (31, "Thanksgiving nor'easter knocks out power for 973,000 customers", "CONFIRMED"),
    (32, "Trump: Iran war ends 'whenever I want it to'", "CONFIRMED"),
    (33, "Ukrainian drone strike kills five in Russian-held Zaporizhzhia", "REPORTED"),
    (34, "Brazil, China denounce new US tariffs as unacceptable", "CONFIRMED"),
    (35, "Argentina Senate votes 43-29 to suspend 2027 primaries", "OFFICIAL"),
    (36, "Suriname approves $1.6bn first offshore gas project with PETRONAS", "OFFICIAL"),
    (37, "Venezuela reveals public debt of $237.5 billion total", "REPORTED"),
    (38, "Costa Rica bars UN rapporteur Albanese from entry", "REPORTED"),
]

# DATE CHECK — discard items only (none of these is on the page).
# Header + prose; items use the research file's differentiated keys.
DATE_CHECK_HEAD = "EXCLUDED — NOT ON THIS PAGE"
DATE_CHECK_INTRO = ("Thrown out — NOT on this page. All from other days:")
DATE_CHECK_ITEMS = [
    "Shenzhou-24 launch (25 Nov)",
    "Hormuz mines claim (25 Nov)",
    "Ras Tanura smoke claim (25 Nov)",
    "Explosion kills 31 (25 Nov)",
    "Macy's parade postponed to Saturday (25 Nov)",
    "Huawei guilty verdict (24 Nov)",
    "Solomons pact signed (25 Nov)",
    "NATO AWACS deployment authorised (23 Nov)",
    "Sanctions on Houthi leaders (24 Nov)",
    "FedEx MD-11 overruns Miami runway (25 Nov)",
    "LUMA contract voided (25 Nov)",
    "Starmind approved (25 Nov)",
    "Birthright order blocked (25 Nov)",
    "Hasakah attack kills 2 (25 Nov)",
    "Chapo Isidro captured (20 Nov)",
    "Sea-Tac ICE arrests (21 Nov)",
    "Kaa village killings (21–22 Nov)",
    "K-ETA exemption extended, Korea (23 Nov)",
    "Lyon set to be dropped (27 Nov — not yet)",
    "Spain general election (29 Nov — not yet)",
]

LEGEND = ("CONFIRMED — two or more independent sources  ·  "
          "OFFICIAL — announced by an institution  ·  "
          "REPORTED — a single-source claim")
FOOT2 = "All 38 stories are news of Thursday 26 November 2026  ·  Entry for make.fun news-image-20261126"

# Map pins 1-13: (num, lat, lon)
PINS = [
    (1, 50.11, 8.68), (2, 16.89, 42.55), (3, 29.38, 47.98),
    (4, 31.50, 34.47), (5, 50.45, 30.52), (6, 50.85, 4.35),
    (7, 11.86, -15.60), (8, 19.75, 96.13), (9, -6.70, 106.55),
    (10, 0.02, 37.07), (11, 36.19, 44.01), (12, 13.76, 100.50),
    (13, 48.85, 2.35),
]

# Continent outlines (lon, lat) — geographic data, simplified.
LANDMASSES = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-60, 52), (-65, 45), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 26), (-105, 22),
     (-110, 24), (-115, 29), (-120, 34), (-125, 40), (-125, 49),
     (-130, 55), (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-30, 78),
     (-45, 80), (-58, 76), (-60, 70), (-55, 64), (-45, 60)],
    # South America
    [(-80, 9), (-75, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-68, -50), (-70, -54), (-73, -44), (-73, -32), (-72, -20),
     (-80, -12), (-81, -4), (-80, 9)],
    # Africa
    [(-17, 15), (-17, 21), (-10, 31), (0, 36), (10, 37), (20, 32),
     (32, 31), (35, 28), (40, 15), (44, 11), (51, 12), (48, 2),
     (40, -5), (40, -15), (35, -25), (28, -33), (20, -35), (15, -27),
     (12, -18), (9, -1), (-8, 4), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 56),
     (18, 56), (21, 59), (25, 60), (30, 62), (30, 70), (45, 68), (55, 69),
     (70, 72), (90, 75), (110, 74), (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (160, 60), (155, 52), (140, 45), (135, 43),
     (127, 40), (122, 38), (120, 32), (115, 22), (108, 18), (105, 9),
     (100, 8), (97, 16), (92, 21), (89, 22), (86, 20), (80, 13),
     (77, 8), (73, 16), (68, 22), (62, 25), (57, 26), (52, 27),
     (48, 29), (44, 29), (40, 36), (36, 36), (30, 36), (27, 37),
     (23, 36), (19, 40), (12, 44), (8, 44), (3, 42), (0, 38),
     (-2, 37), (-6, 36), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (1, 51), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38), (141, 42),
     (144, 44), (142, 45), (140, 40), (137, 37), (133, 35), (130, 31)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (124, -33), (130, -32),
     (135, -35), (140, -38), (147, -39), (150, -37), (153, -27),
     (153, -22), (146, -19), (142, -11), (136, -12), (132, -11),
     (126, -14), (122, -17), (114, -22)],
    # New Zealand
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -37),
     (172, -40), (168, -46), (167, -45)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (109, -3), (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (147, -6), (150, -10), (143, -8),
     (138, -8), (132, -4), (131, -1)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (48, -22), (45, -25), (43, -20),
     (44, -16)],
]

# ---------------------------------------------------------------- layout
# Vertical budget (1024 total, 10px margins):
MAST_Y = 10            # masthead block y10-88 (date is the hero: 48px)
MAST_H = 78
REGION_Y = 90          # region bar y90-108
REGION_H = 18
UTC_Y = 110            # UTC strip y110-134
UTC_H = 24
NUM_Y = 136            # numbers strip y136-216
NUM_H = 80
LEAD_Y = 218           # leads + map y218-396
LEAD_H = 178
CARD_Y = 398           # cards y398-698 (2 rows x 146 + gap)
CARD_H = 146
CARD_GAP = 8
BRIEF_HEAD_Y = 700     # briefs header y700-716
BRIEF_Y = 716          # briefs y716-898 (13px leading)
BRIEF_H = 196
DC_Y = 900             # DATE CHECK y900-988
DC_H = 88
FOOT_Y = 990           # footer y990-1012
FOOT_H = 22

LEAD_W = 236           # each lead column (24px headlines fit 2 lines)
LEAD_X0 = MX
LEAD_GAP = 10
MAP_X = 750
MAP_W = 264

CARD_W = (CW - 4 * CARD_GAP) // 5   # 194
CARD_ART_H = 62
CARD_LOCBAR_H = 16


def lonlat(lon, lat, x0, y0, w, h):
    """Equirectangular projection: lon -180..180, lat 85..-60."""
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (85.0 - lat) / 145.0 * h
    return px, py


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SEA)
    for poly in LANDMASSES:
        pts = [lonlat(lon, lat, x, y, w, h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLN)
    # equator (thin, light)
    _, ey = lonlat(0, 0, x, y, w, h)
    d.line([(x, ey), (x + w - 1, ey)], fill=(120, 150, 185), width=1)
    # title band
    d.rectangle([x, y, x + w - 1, y + 17], fill=(10, 20, 36))
    f = sans_b(12)
    d.text((x + 6, y + 2), "WORLD MAP · PINS 1–13", font=f, fill=GOLD)


def draw_pins(d, x, y, w, h, items):
    """Numbered pins, 20px circles, 12px digits. Displace clashes."""
    f = sans_b(12)
    used = []
    # wide fan so the Europe cluster (5 pins in ~37px) can spread out
    tries = [(30, -16), (-30, -16), (30, 16), (-30, 16),
             (0, -30), (0, 30), (44, 0), (-44, 0),
             (30, -30), (-30, -30), (30, 30), (-30, 30),
             (58, -10), (-58, -10), (58, 10), (-58, 10)]
    spots = []
    for num, lat, lon in items:
        px, py = lonlat(lon, lat, x, y, w, h)
        ox, oy = px, py
        clash = any((px - ux) ** 2 + (py - uy) ** 2 < 22 ** 2
                    for ux, uy in used)
        if clash:
            moved = False
            for dx, dy in tries:
                nx, ny = ox + dx, oy + dy
                if not (x + 11 <= nx <= x + w - 11 and
                        y + 22 <= ny <= y + h - 11):
                    continue
                if not any((nx - ux) ** 2 + (ny - uy) ** 2 < 22 ** 2
                           for ux, uy in used):
                    px, py = nx, ny
                    moved = True
                    break
            if not moved:
                px, py = ox + 30, oy - 16
            d.line([(ox, oy), (px, py)], fill=GOLD, width=2)
            d.ellipse([ox - 3, oy - 3, ox + 3, oy + 3], fill=GOLD)
        used.append((px, py))
        spots.append((num, px, py))
    for num, px, py in spots:
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED,
                  outline=WHITE, width=2)
        t = str(num)
        d.text((px - tw(t, f) / 2, py - 7), t, font=f, fill=WHITE)


# ---------------------------------------------------------------- top
def draw_masthead(d):
    # Date is the hero (48px bold gold); title is secondary (22px).
    f = playfair(22)
    adv = tw(MASTHEAD, f)
    assert adv <= CW, f"masthead {adv:.0f} > {CW}"
    d.text((MX + (CW - adv) / 2, MAST_Y), MASTHEAD, font=f, fill=INK)
    fm = sans_b(13)
    d.text((MX + CW - tw(MAST_META, fm), MAST_Y + 3),
           MAST_META, font=fm, fill=GOLD)
    fd = sans_b(48)
    dadv = tw(MAST_DATE, fd)
    assert dadv <= CW, f"date {dadv:.0f} > {CW}"
    d.text((MX + (CW - dadv) / 2, MAST_Y + 24), MAST_DATE, font=fd,
           fill=GOLD)
    d.line([(MX, MAST_Y + MAST_H - 2), (MX + CW - 1, MAST_Y + MAST_H - 2)],
           fill=RULE, width=2)


def draw_region_bar(d):
    d.rectangle([MX, REGION_Y, MX + CW - 1, REGION_Y + REGION_H - 1],
                fill=PANEL2)
    f = sans_b(12)
    seg = CW / len(REGIONS)
    for i, (name, n) in enumerate(REGIONS):
        label = f"{name} {n}"
        assert tw(label, f) <= seg - 4, f"region overflow: {label}"
        cx = MX + seg * i + seg / 2
        d.text((cx - tw(label, f) / 2, REGION_Y + 2), label, font=f,
               fill=INK)
    assert sum(n for _, n in REGIONS) == 38, "region total != 38"


def draw_utc(d):
    f = sans_b(14)
    n = len(UTC_POINTS)
    inset = 30
    span = CW - 2 * inset
    pts = [MX + inset + span * i / (n - 1) for i in range(n)]
    rule_y = UTC_Y + 17
    d.line([(MX, rule_y), (MX + CW - 1, rule_y)], fill=RULE, width=2)
    for px, hh in zip(pts, UTC_POINTS):
        d.text((px - tw(hh, f) / 2, UTC_Y + 1), hh, font=f, fill=INK)
        d.ellipse([px - 4, rule_y - 4, px + 4, rule_y + 4], fill=GOLD)


def draw_numbers(d):
    d.rectangle([MX, NUM_Y, MX + CW - 1, NUM_Y + NUM_H - 1], fill=PANEL)
    fh = sans_b(12)
    head = "THE DAY IN NUMBERS"
    d.text((MX + 8, NUM_Y + 3), head, font=fh, fill=GOLD)
    gap = 8
    cell = (CW - (len(NUMBERS) - 1) * gap) / len(NUMBERS)
    fl, fs = sans_b(12), sans(12)
    for i, (val, lab, src) in enumerate(NUMBERS):
        cx = MX + cell * i + gap * i
        fv = fit_font(val, DJVB, 36, 28, cell - 4)
        assert fv.size >= 28, f"number too small: {val}"
        d.text((cx + (cell - tw(val, fv)) / 2, NUM_Y + 16), val,
               font=fv, fill=INK)
        assert tw(lab, fl) <= cell, f"number label overflow: {lab}"
        assert tw(src, fs) <= cell, f"number source overflow: {src}"
        d.text((cx + (cell - tw(lab, fl)) / 2, NUM_Y + 53), lab,
               font=fl, fill=GOLD)
        d.text((cx + (cell - tw(src, fs)) / 2, NUM_Y + 67), src,
               font=fs, fill=MUTED)

# ---------------------------------------------------------------- art
# Flat drawn scenes. Every scene carries >=4 labelled elements in leads
# (2 place names + 1 chip + 1 bottom banner) and a location bar + data
# chip in cards. All text >= 12px.

def _banner(d, x, y, w, text):
    """Bottom banner: dark band, white bold caps 12px."""
    d.rectangle([x, y + 16, x + w - 1, y + 33], fill=(10, 20, 36))
    f = sans_b(12)
    d.text((x + w / 2 - tw(text, f) / 2, y + 20), text, font=f, fill=WHITE)


def _chip(d, x, y, text, fill=GOLD, fg=NAVY_TXT):
    f = sans_b(12)
    w = int(tw(text, f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 17], radius=3, fill=fill)
    d.text((x + 6, y + 2), text, font=f, fill=fg)
    return w


def _label(d, x, y, text, fill=WHITE):
    d.text((x, y), text, font=sans_b(12), fill=fill)


def _flame(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.3),
               (cx + s * 0.3, cy + s * 0.7), (cx, cy + s * 0.4),
               (cx - s * 0.3, cy + s * 0.7), (cx - s * 0.7, cy + s * 0.3)],
              fill=ORANGE)
    d.polygon([(cx, cy - s * 0.5), (cx + s * 0.35, cy + s * 0.3),
               (cx, cy + s * 0.55), (cx - s * 0.35, cy + s * 0.3)],
              fill=GOLD)


def _smoke(d, cx, cy, r):
    for dx, dy, rr in [(-r, 0, r * 0.55), (0, -r * 0.6, r * 0.7),
                       (r, 0, r * 0.55), (0, r * 0.4, r * 0.5)]:
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr],
                  fill=(150, 158, 170))


def _star_burst(d, cx, cy, r, fill=GOLD):
    pts = []
    import math
    for i in range(12):
        ang = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def _drone(d, cx, cy, s):
    d.ellipse([cx - s, cy - s * 0.25, cx + s, cy + s * 0.25], fill=MUTED)
    d.ellipse([cx - s * 0.3, cy - s * 0.5, cx + s * 0.3, cy + s * 0.5],
              fill=(200, 208, 220))
    for dx in (-1, 1):
        d.ellipse([cx + dx * s * 1.1 - s * 0.35, cy - s * 0.7,
                   cx + dx * s * 1.1 + s * 0.35, cy - s * 0.1],
                  outline=MUTED, width=2)
        d.line([(cx + dx * s * 0.6, cy), (cx + dx * s * 1.1, cy - s * 0.4)],
               fill=MUTED, width=2)


def _building(d, x, y, w, h, fill=(90, 110, 140)):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    for r in range(3):
        for c in range(max(1, w // 16)):
            wx = x + 5 + c * 16
            wy = y + 6 + r * (h // 3)
            if wx + 8 <= x + w - 3:
                d.rectangle([wx, wy, wx + 8, wy + 7], fill=GOLD)


def _flag_h(d, x, y, w, h, stripes):
    """Horizontal tricolour flag."""
    sh = h / len(stripes)
    for i, c in enumerate(stripes):
        d.rectangle([x, y + i * sh, x + w, y + (i + 1) * sh], fill=c)


def _courthouse(d, x, y, w, h):
    d.rectangle([x, y + h * 0.25, x + w, y + h], fill=(120, 135, 160))
    d.polygon([(x - 3, y + h * 0.25), (x + w / 2, y), (x + w + 3, y + h * 0.25)],
              fill=(150, 165, 190))
    for i in range(4):
        cx = x + w * (0.15 + 0.23 * i)
        d.rectangle([cx - 3, y + h * 0.3, cx + 3, y + h - 4], fill=INK)


def lead_scene(d, x, y, w, h, kind, banner):
    """Draw the lead art scene inside (x, y, w, h)."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARDART)
    if kind == "ecb":
        # ECB tower + Spanish flag + euro coin
        d.rectangle([x, y + h - 22, x + w - 1, y + h - 1], fill=(40, 60, 90))
        _building(d, x + 18, y + 12, 46, h - 34)
        d.rectangle([x + 18, y + 8, x + 64, y + 12], fill=GOLD)
        _flag_h(d, x + 122, y + 28, 56, 26,
                [(200, 40, 40), (240, 200, 60), (200, 40, 40)])
        d.line([(x + 122, y + 28), (x + 122, y + h - 22)], fill=MUTED, width=2)
        d.ellipse([x + 84, y + 34, x + 116, y + 66], fill=GOLD)
        d.text((x + 92, y + 38), "€", font=sans_b(24), fill=NAVY_TXT)
        _label(d, x + 8, y + 4, "FRANKFURT")
        _chip(d, x + w - 118, y + 4, "FIRST SPANIARD")
    elif kind == "jazan":
        # refinery + smoke + Red Sea
        d.rectangle([x, y + h - 18, x + w - 1, y + h - 1], fill=(20, 70, 110))
        for tx in (x + 14, x + 52, x + 90):
            d.rectangle([tx, y + 34, tx + 30, y + h - 18], fill=(110, 125, 150))
            d.rectangle([tx + 10, y + 22, tx + 20, y + 34], fill=(110, 125, 150))
        _smoke(d, x + 150, y + 22, 12)
        _flame(d, x + 170, y + h - 30, 10)
        _label(d, x + 8, y + 4, "JAZAN")
        _label(d, x + 8, y + h - 34, "RED SEA")
        _chip(d, x + w - 108, y + 4, "400,000 BPD")
    elif kind == "kuwait":
        # drone + radar dish + explosion
        d.rectangle([x, y + h - 20, x + w - 1, y + h - 1], fill=(35, 50, 75))
        _drone(d, x + 70, y + 30, 16)
        d.ellipse([x + 150, y + 18, x + 186, y + 54], fill=(120, 135, 160))
        d.line([(x + 168, y + 54), (x + 168, y + h - 20)], fill=MUTED, width=3)
        _star_burst(d, x + 195, y + 62, 10, fill=ORANGE)
        _label(d, x + 8, y + 4, "KUWAIT")
        _label(d, x + 8, y + h - 36, "SKYGUARD")
        _chip(d, x + w - 148, y + 4, "2 ITALIANS KILLED")
    _banner(d, x, y + h - 34, w, banner)


def draw_lead(d, idx, lx, kind):
    num, headline, deck, tag, loc, chip, banner, scene = LEADS[idx]
    y = LEAD_Y
    # art (88px)
    lead_scene(d, lx, y, LEAD_W, 88, scene, banner)
    # headline 24px bold, 2 lines
    fh = sans_b(24)
    lines = wrap(headline, fh, LEAD_W)
    assert len(lines) <= 2, f"lead headline {num} needs {len(lines)} lines"
    hy = y + 90
    for ln in lines:
        d.text((lx, hy), ln, font=fh, fill=INK)
        hy += 26
    # deck 12px
    fd = sans(12)
    assert tw(deck, fd) <= LEAD_W, f"lead deck {num} overflow"
    d.text((lx, y + 144), deck, font=fd, fill=MUTED)
    # tag (coloured bold text) + location
    ft = sans_b(12)
    d.text((lx, y + 158), tag, font=ft, fill=tag_fill(tag))
    d.text((lx + tw(tag, ft) + 8, y + 158), loc, font=ft, fill=MUTED)

# ---------------------------------------------------------------- cards
# Short 1-line decks (12px min, 194px card -> ~28 chars max). Facts stay
# in the headline + chip; these decks are terse by design.
CARD_DECKS = {
    4: "Displacement threatened.",
    5: "113 drones fired overnight.",
    6: "EU summit fails on budget.",
    7: "Vote moved to Nov 2028.",
    8: "Junta refuses ICJ verdict.",
    9: "Flood traps miners.",
    10: "Base ruled unconstitutional.",
    11: "Protests; crossings shut.",
    12: "Nine injured in depot fire.",
    13: "Trial over 2018 allegation.",
}


def card_scene(d, x, y, w, h, kind):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARDART)
    if kind == "gaza":
        for i in range(5):
            bx = x + 8 + i * 36
            bh = 18 + (i % 3) * 8
            d.rectangle([bx, y + h - bh, bx + 28, y + h], fill=(90, 110, 140))
        _flag_h(d, x + 120, y + 8, 52, 20,
                [(0, 122, 61), (255, 255, 255), (0, 0, 0)])
    elif kind == "ukraine":
        _drone(d, x + 40, y + 16, 10)
        _drone(d, x + 90, y + 26, 8)
        _star_burst(d, x + 150, y + 30, 9, fill=ORANGE)
        _star_burst(d, x + 170, y + 14, 6, fill=GOLD)
    elif kind == "eubudget":
        import math
        for i in range(8):
            ang = i * math.pi / 4
            sx = x + 42 + 16 * math.cos(ang)
            sy = y + 28 + 16 * math.sin(ang)
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
        d.text((x + 78, y + 12), "€", font=sans_b(30), fill=GOLD)
        d.rectangle([x + 130, y + 40, x + w - 8, y + h - 4], fill=(40, 60, 90))
    elif kind == "guineabissau":
        d.rectangle([x + 60, y + 22, x + 120, y + h - 6], fill=(140, 120, 80))
        d.rectangle([x + 52, y + 16, x + 128, y + 24], fill=(120, 100, 65))
        _flag_h(d, x + 140, y + 10, 44, 18,
                [(0, 122, 61), (255, 210, 0), (200, 40, 40)])
        d.ellipse([x + 158, y + 14, x + 166, y + 22], fill=(20, 20, 20))
    elif kind == "myanmar":
        _courthouse(d, x + 12, y + 10, 70, h - 16)
        _flag_h(d, x + 120, y + 12, 52, 20,
                [(255, 210, 0), (0, 140, 80), (200, 40, 40)])
    elif kind == "pongkor":
        d.polygon([(x, y + h), (x + 60, y + 8), (x + 120, y + h)],
                  fill=(70, 85, 100))
        d.polygon([(x + 110, y + h), (x + 160, y + 20), (x + w, y + h)],
                  fill=(55, 70, 85))
        d.pieslice([x + 78, y + h - 26, x + 108, y + h + 4], 180, 360,
                   fill=(10, 15, 25))
        d.rectangle([x, y + h - 8, x + w - 1, y + h - 1], fill=(30, 90, 130))
    elif kind == "kenya":
        d.polygon([(x + 20, y + h - 6), (x + 60, y + 14), (x + 100, y + h - 6)],
                  fill=(200, 190, 150))
        d.rectangle([x + 55, y + 30, x + 65, y + h - 6], fill=(120, 100, 70))
        _courthouse(d, x + 120, y + 14, 60, h - 20)
    elif kind == "kurds":
        d.line([(x + 30, y + h - 4), (x + 44, y + 10)], fill=MUTED, width=3)
        d.line([(x + 58, y + h - 4), (x + 44, y + 10)], fill=MUTED, width=3)
        d.rectangle([x + 38, y + 6, x + 50, y + 14], fill=MUTED)
        for i, sx in enumerate((x + 110, x + 145, x + 175)):
            d.rectangle([sx, y + 8, sx + 22, y + 22],
                        fill=[TEAL, GOLD, RED][i])
            d.line([(sx + 11, y + 22), (sx + 11, y + h - 4)], fill=MUTED,
                   width=2)
    elif kind == "bangkok":
        for tx in (x + 14, x + 58, x + 102):
            d.ellipse([tx, y + 18, tx + 36, y + h - 6], fill=(140, 150, 165))
        _flame(d, x + 160, y + 26, 12)
    elif kind == "depardieu":
        _courthouse(d, x + 10, y + 12, 66, h - 18)
        d.rectangle([x + 110, y + 20, x + 170, y + h - 8], fill=(60, 70, 90))
        d.ellipse([x + 128, y + 26, x + 152, y + 50], fill=(150, 165, 190))
        d.ellipse([x + 136, y + 34, x + 144, y + 42], fill=(20, 30, 45))


def draw_card(d, idx, cx, cy):
    num, headline, deck, tag, loc, chip, scene = CARDS[idx]
    deck = CARD_DECKS[num]
    # art (62px) + data chip top-right
    card_scene(d, cx, cy, CARD_W, 62, scene)
    _chip(d, cx + CARD_W - 4 - (int(tw(chip, sans_b(12))) + 12),
          cy + 4, chip, fill=(10, 20, 36), fg=GOLD)
    # location bar (16px)
    d.rectangle([cx, cy + 62, cx + CARD_W - 1, cy + 78], fill=(10, 20, 36))
    fl = sans_b(12)
    assert tw(loc, fl) <= CARD_W - 8, f"card loc overflow: {loc}"
    d.text((cx + 4, cy + 64), loc, font=fl, fill=WHITE)
    # headline 15px bold, 2 lines
    fh = sans_b(15)
    lines = wrap(headline, fh, CARD_W - 4)
    assert len(lines) <= 2, f"card headline {num} needs {len(lines)} lines"
    hy = cy + 80
    for ln in lines:
        d.text((cx, hy), ln, font=fh, fill=INK)
        hy += 17
    # deck 12px, 1 line
    fd = sans(12)
    assert tw(deck, fd) <= CARD_W - 4, f"card deck {num} overflow: {deck}"
    d.text((cx, cy + 116), deck, font=fd, fill=MUTED)
    # tag (coloured bold text)
    d.text((cx, cy + 130), tag, font=sans_b(12), fill=tag_fill(tag))


# ---------------------------------------------------------------- briefs
def draw_briefs(d):
    fh = sans_b(14)
    head = "ALSO ON 26 NOVEMBER — STORIES 14–38"
    d.text((MX, BRIEF_HEAD_Y), head, font=fh, fill=GOLD)
    d.line([(MX, BRIEF_HEAD_Y + 16), (MX + CW - 1, BRIEF_HEAD_Y + 16)],
           fill=RULE, width=1)
    fnum, ftx, ftag = sans_b(12), sans(12), sans_b(12)
    gap = 20
    col_w = (CW - gap) // 2
    left = BRIEFS[:13]
    right = BRIEFS[13:]
    # measure both columns; each brief is 1 line except long ones wrap to 2
    def col_height(items):
        total = 0
        for num, text, tag in items:
            avail = col_w - int(tw(f"{num} ", fnum)) - int(tw(tag, ftag)) - 8
            lines = wrap(text, ftx, avail)
            assert len(lines) <= 2, f"brief {num} needs {len(lines)} lines"
            total += 13 * len(lines)
        return total
    hl, hr = col_height(left), col_height(right)
    assert max(hl, hr) <= BRIEF_H, f"briefs need {max(hl, hr)} > {BRIEF_H}"
    for col, items in ((0, left), (1, right)):
        x0 = MX + col * (col_w + gap)
        y = BRIEF_Y
        for num, text, tag in items:
            avail = col_w - int(tw(f"{num} ", fnum)) - int(tw(tag, ftag)) - 8
            lines = wrap(text, ftx, avail)
            d.text((x0, y), f"{num} ", font=fnum, fill=GOLD)
            tx = x0 + tw(f"{num} ", fnum)
            for i, ln in enumerate(lines):
                d.text((tx, y + 13 * i), ln, font=ftx, fill=INK)
            d.text((x0 + col_w - tw(tag, ftag), y), tag, font=ftag,
                   fill=tag_fill(tag))
            y += 13 * len(lines)


# ---------------------------------------------------------------- DATE CHECK
def draw_datecheck(d):
    # thick gold separator above the box
    d.line([(MX, DC_Y - 2), (MX + CW - 1, DC_Y - 2)], fill=GOLD, width=3)
    d.rectangle([MX, DC_Y, MX + CW - 1, DC_Y + DC_H - 1], fill=(30, 20, 16))
    fh = sans_b(14)
    d.text((MX + 8, DC_Y + 5), DATE_CHECK_HEAD, font=fh, fill=(255, 120, 100))
    # prose: intro + items joined by " · "
    f = sans(12)
    body = DATE_CHECK_INTRO + " " + " · ".join(DATE_CHECK_ITEMS)
    lines = wrap(body, f, CW - 16)
    assert len(lines) <= 5, f"DATE CHECK needs {len(lines)} lines"
    y = DC_Y + 22
    for ln in lines:
        d.text((MX + 8, y), ln, font=f, fill=INK)
        y += 12


# ---------------------------------------------------------------- footer
def draw_footer(d):
    f = sans(12)
    assert tw(LEGEND, f) <= CW, "legend overflow"
    assert tw(FOOT2, f) <= CW, "footer line 2 overflow"
    d.text((MX + (CW - tw(LEGEND, f)) / 2, FOOT_Y), LEGEND, font=f,
           fill=MUTED)
    d.text((MX + (CW - tw(FOOT2, f)) / 2, FOOT_Y + 11), FOOT2, font=f,
           fill=MUTED)


# ---------------------------------------------------------------- main
def render():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_region_bar(d)
    draw_utc(d)
    draw_numbers(d)
    # leads
    for i in range(3):
        lx = LEAD_X0 + i * (LEAD_W + LEAD_GAP)
        draw_lead(d, i, lx, LEADS[i][7])
    # map
    draw_map(d, MAP_X, LEAD_Y, MAP_W, LEAD_H)
    draw_pins(d, MAP_X, LEAD_Y, MAP_W, LEAD_H, PINS)
    # cards (5+5)
    for idx in range(10):
        r, c = divmod(idx, 5)
        cx = MX + c * (CARD_W + CARD_GAP)
        cy = CARD_Y + r * (CARD_H + CARD_GAP)
        draw_card(d, idx, cx, cy)
    draw_briefs(d)
    draw_datecheck(d)
    draw_footer(d)
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "entry.png")
    render().save(out, "PNG")
    print("wrote", out)
