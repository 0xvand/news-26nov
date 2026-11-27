#!/usr/bin/env python3
"""Render the news-image-20261126 entry: one cream broadsheet page with
35 stories, all from Thursday 26 November 2026. Flat shapes drawn in code;
no photographs, no network, no randomness.

The page is rendered at 2048x2048 and downscaled to 1024x1024 (LANCZOS).
"""
import math
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

S = 2
W = H = 1024
MX = 30
CW = 964
RX = MX + CW

CREAM = (247, 241, 227)
PAPER = (253, 251, 243)
INK = (17, 17, 17)
RED = (200, 16, 46)
GREY = (90, 86, 76)
FAINT = (201, 191, 166)
TEAL = (14, 124, 123)
BLUE = (37, 99, 235)
NAVY = (30, 58, 95)
ORANGE = (234, 88, 12)
PURPLE = (124, 58, 237)
GREEN = (21, 128, 61)
GOLD = (201, 162, 39)
SEA = (46, 127, 168)
LAND = (169, 191, 168)
LANDLINE = (110, 127, 107)
WHITE = (255, 255, 255)

REGION_ORDER = [
    ("ASIA", TEAL),
    ("EUROPE", BLUE),
    ("MIDDLE EAST", ORANGE),
    ("AFRICA", PURPLE),
    ("AMERICAS", RED),
    ("OCEANIA", GREEN),
    ("GLOBAL", NAVY),
]
REGION_COLOUR = dict(REGION_ORDER)

LEADS = [
    dict(region="EUROPE", kick="BRUSSELS \u2014 EU BUDGET SUMMIT", scene="summit",
         head="EU BUDGET SUMMIT BREAKS UP EARLY WITH NO DEAL",
         body="Leaders quit a day early, split over the 2028-2034 budget and a big new loan for Ukraine; talks pushed to December.",
         src="DW / Reuters"),
    dict(region="MIDDLE EAST", kick="JAZAN \u2014 REFINERY HIT", scene="refinery",
         head="PROJECTILE HITS JAZAN REFINERY, KILLING ONE WORKER",
         body="Saudi Arabia halts the refinery after a hostile projectile kills a Nepali worker; the coalition blames the Houthis and strikes back in Yemen.",
         src="Al Jazeera"),
    dict(region="AMERICAS", kick="NEW YORK \u2014 THANKSGIVING STORM", scene="storm",
         head="STORM DARKENS 980,000 US HOMES, MACY'S PARADE POSTPONED",
         body="The 100th Macy's Thanksgiving Day Parade is moved to Saturday for the first time in its history as the East Coast storm knocks out power.",
         src="BBC"),
]

TILES = [
    dict(n=4, region="AFRICA", kick="CAIRO \u2014 TANKER FIRE", glyph="tanker",
         head="FUEL TANKER FIRE KILLS 31 ON CAIRO RING ROAD",
         body="A tanker overturns and burns in Giza, destroying 27 vehicles; the 21-year-old driver is detained.",
         src="Al Jazeera"),
    dict(n=5, region="EUROPE", kick="KYIV \u2014 MASS STRIKE", glyph="missile",
         head="RUSSIAN MISSILES AND 113 DRONES KILL AT LEAST THREE IN UKRAINE",
         body="Ballistic missiles hit Kyiv and Kharkiv; Zelenskyy warns a new mass strike is coming.",
         src="Al Jazeera"),
    dict(n=6, region="MIDDLE EAST", kick="GAZA \u2014 STRIKES CONTINUE", glyph="burst",
         head="ISRAELI STRIKES KILL 10 IN GAZA DESPITE CEASEFIRE",
         body="Five strikes and a shooting kill 10 Palestinians; Israel threatens to displace a million if Hamas keeps weapons.",
         src="France 24"),
    dict(n=7, region="GLOBAL", kick="WASHINGTON \u2014 TARIFFS", glyph="tag",
         head="US PROPOSES TARIFFS UP TO 20% ON 14 ECONOMIES",
         body="China, the EU, India and Brazil denounce the plan; China's 20% cap could stack to 45%.",
         src="Reuters"),
    dict(n=8, region="OCEANIA", kick="WELLINGTON \u2014 ELECTION COUNT", glyph="ballot",
         head="NEW ZEALAND COALITION FALLS ONE SEAT SHORT",
         body="Final count leaves Luxon's National-ACT-NZ First bloc on 65 of 130 seats after losing two on special votes.",
         src="BBC"),
    dict(n=9, region="EUROPE", kick="FRANKFURT \u2014 ECB CHIEF", glyph="bank",
         head="SPAIN'S DE COS CHOSEN AS NEXT ECB PRESIDENT",
         body="Eurozone leaders pick Pablo Hernandez de Cos to lead the European Central Bank.",
         src="France 24"),
    dict(n=10, region="ASIA", kick="BOGOR \u2014 GOLD MINE FLOOD", glyph="mine",
         head="13 DEAD, 13 MISSING IN FLOODED ILLEGAL GOLD MINE",
         body="Heavy rain floods the Pongkor mine in Bogor regency; rescuers battle narrow shafts.",
         src="AP"),
    dict(n=11, region="ASIA", kick="BANGKOK \u2014 OIL DEPOT BLAST", glyph="blast",
         head="EXPLOSION AT BANGKOK OIL DEPOT INJURES SEVEN",
         body="A fireball rises over the Bangchak refinery; residents evacuate as the fire is contained within an hour.",
         src="AP"),
    dict(n=12, region="AFRICA", kick="BISSAU \u2014 ELECTIONS DELAYED", glyph="clock",
         head="GUINEA-BISSAU JUNTA PUSHES ELECTIONS TO 2028",
         body="The military government extends its transition by two years, a year after ousting President Embalo.",
         src="Reuters"),
    dict(n=13, region="ASIA", kick="NAYPYIDAW \u2014 ICJ RULING", glyph="gavel",
         head="MYANMAR REFUSES PARTS OF ICJ GENOCIDE RULING",
         body="Min Aung Hlaing says Myanmar will not comply with parts of Rohingya genocide judgment it deems inappropriate.",
         src="Reuters"),
    dict(n=14, region="AFRICA", kick="KINSHASA \u2014 EBOLA", glyph="virus",
         head="CONGO EBOLA CASES PASS 12,000",
         body="Responders struggle to contain the outbreak as cases exceed 12,000.",
         src="AP"),
    dict(n=15, region="EUROPE", kick="MADRID \u2014 SNAP VOTE", glyph="vote",
         head="SPAIN HEADS TO SNAP ELECTION ON SUNDAY",
         body="Sanchez calls the vote eight months early; polls put the conservative People's Party narrowly ahead.",
         src="Reuters"),
]

BRIEFS = [
    ("EUROPE", "NATO deploys AWACS to monitor Polish airspace after missile crashes"),
    ("MIDDLE EAST", "Kurdish protests erupt as Iraq takes control of oil and borders"),
    ("MIDDLE EAST", "Qatari emir and Egypt's Sisi discuss Gaza ceasefire in Cairo"),
    ("EUROPE", "Depardieu ordered to stand trial over alleged 2018 rape"),
    ("MIDDLE EAST", "Two Italian technicians killed by drone shrapnel in Kuwait; Iran denies it"),
    ("MIDDLE EAST", "Iran says two tankers hit sea mines near Khasab in Strait of Hormuz"),
    ("EUROPE", "Diesel tanker sinks off Ibiza, killing one crew member"),
    ("AFRICA", "Kenya court rules US-backed Ebola facility violated constitution"),
    ("EUROPE", "Ukrainian drone attack kills five in Russian-occupied Zaporizhia"),
    ("EUROPE", "UK-EU treaty texts set to be published with 10-year termination clause"),
    ("MIDDLE EAST", "Iraq sentences eight French nationals to life for joining Islamic State"),
    ("GLOBAL", "UK sanctions Houthis as attacks target Saudi ports"),
    ("ASIA", "Kim says North Korea should widen deployment of tactical nukes"),
    ("EUROPE", "Ukraine says it damaged five aircraft at Savasleyka airbase"),
    ("AMERICAS", "Puerto Rico Supreme Court cancels power contract with Luma Energy, 5-4"),
    ("MIDDLE EAST", "ISIL suicide attack kills two security personnel in Hasakah"),
    ("AFRICA", "Zambia bans protest against push to remove term limits"),
    ("ASIA", "Bank of Korea raises rates to 3.25%"),
    ("ASIA", "Tokyo core inflation hits 16-month high, bolstering BOJ hike case"),
    ("AMERICAS", "Argentina bans central bank from printing money for government"),
]

STATS = [
    ("31", "dead in Cairo tanker fire"),
    ("980,000", "US homes left dark"),
    ("113", "drones over Ukraine"),
    ("20%", "US tariff cap on China"),
    ("65/130", "NZ coalition seats"),
    ("12,000", "Congo Ebola cases"),
    ("13+13", "Indonesia mine dead/missing"),
]

PINS = [
    (1, 4, 51, "Brussels"), (2, 42, 17, "Jazan"), (3, -74, 41, "New York"),
    (4, 31, 30, "Cairo"), (5, 30, 50, "Kyiv"), (6, 34, 31, "Gaza"),
    (7, -77, 39, "Washington"), (8, 175, -41, "Wellington"),
    (9, 8, 50, "Frankfurt"), (10, 107, -6, "Bogor"), (11, 100, 14, "Bangkok"),
    (12, -15, 12, "Bissau"), (13, 96, 20, "Naypyidaw"),
    (14, 15, -4, "Kinshasa"), (15, -4, 40, "Madrid"),
]

SUBHEAD = ("EU summit breaks up with no deal \u00b7 Projectile hits Jazan refinery "
           "\u00b7 Storm darkens 980,000 US homes")
MICROLINE = "PICTURES DRAWN IN CODE - NO PHOTOGRAPHS - EVERY STORY DATED THURSDAY 26 NOVEMBER 2026"

SERIF = "LiberationSerif"
SANS = "LiberationSans"
_font_cache = {}
NOTES = []


def _find_font(family, bold=False, italic=False):
    base = "/usr/share/fonts/truetype"
    if family == SERIF:
        suffix = "BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular"
        cands = [f"{base}/liberation/LiberationSerif-{suffix}.ttf",
                 f"{base}/dejavu/DejaVuSerif{'-Bold' if bold else ''}.ttf"]
    else:
        suffix = "BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular"
        cands = [f"{base}/liberation/LiberationSans-{suffix}.ttf",
                 f"{base}/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf"]
    for path in cands:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(cands)


def F(family, pt, bold=False, italic=False):
    key = (family, round(pt, 1), bold, italic)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(_find_font(family, bold, italic), int(round(pt * S)))
    return _font_cache[key]


class Canvas:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def rect(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(round(kw["width"] * S)))
        self.d.rectangle([int(round(x0 * S)), int(round(y0 * S)), int(round(x1 * S)), int(round(y1 * S))], **kw)

    def ellipse(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(round(kw["width"] * S)))
        self.d.ellipse([int(round(x0 * S)), int(round(y0 * S)), int(round(x1 * S)), int(round(y1 * S))], **kw)

    def poly(self, pts, **kw):
        self.d.polygon([(int(round(x * S)), int(round(y * S))) for x, y in pts], **kw)

    def line(self, pts, fill, w=1):
        self.d.line([(int(round(x * S)), int(round(y * S))) for x, y in pts], fill=fill, width=max(1, int(round(w * S))))

    def arc(self, box, a0, a1, fill, w=1):
        self.d.arc([int(round(v * S)) for v in box], a0, a1, fill=fill, width=max(1, int(round(w * S))))

    def text(self, x, y, s, font, fill):
        self.d.text((x * S, y * S), s, font=font, fill=fill)

    def text_c(self, cx, y, s, font, fill):
        self.d.text((cx * S - font.getlength(s) / 2, y * S), s, font=font, fill=fill)

    def text_r(self, rx, y, s, font, fill):
        self.d.text((rx * S - font.getlength(s), y * S), s, font=font, fill=fill)


def wrap_text(text, font, max_w):
    limit = max_w * S
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(family, text, start_pt, max_w, bold=False, italic=False, min_pt=8.0):
    pt = start_pt
    while pt > min_pt:
        f = F(family, pt, bold, italic)
        if f.getlength(text) <= max_w * S:
            break
        pt -= 0.5
    if pt < start_pt:
        NOTES.append(f"shrunk to {pt}pt: {text[:60]}")
    return F(family, pt, bold, italic), pt


def draw_wrapped(cv, x, y, text, family, pt, max_w, lh, fill, bold=False, italic=False, max_lines=None, min_pt=8.0):
    size = pt
    while True:
        font = F(family, size, bold, italic)
        lines = wrap_text(text, font, max_w)
        if max_lines is None or len(lines) <= max_lines or size <= min_pt:
            break
        size -= 0.5
    if size < pt:
        NOTES.append(f"shrunk to {size}pt: {text[:60]}")
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip() + "\u2026"
        NOTES.append(f"TRUNCATED to {max_lines} lines: {text[:60]}")
    for i, ln in enumerate(lines):
        cv.text(x, y + i * lh, ln, font, fill)
    return lines, y + len(lines) * lh


def scene_summit(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, fill=(220, 230, 242))
    # ring of EU stars
    cx, cy = x + 52, y + 30
    for i in range(12):
        a = math.radians(i * 30 - 90)
        px, py = cx + 19 * math.cos(a), cy + 15 * math.sin(a)
        cv.ellipse(px - 2.4, py - 2.4, px + 2.4, py + 2.4, fill=GOLD)
    # long table with empty chairs: a meeting that broke up
    cv.rect(x + 96, y + 48, x + 292, y + 58, fill=(120, 86, 52))
    for i in range(6):
        cx2 = x + 108 + i * 32
        cv.rect(cx2, y + 34, cx2 + 18, y + 48, fill=(70, 92, 130))
        cv.rect(cx2, y + 58, cx2 + 18, y + 68, fill=(70, 92, 130))
    cv.line([(x + 104, y + 26), (x + 286, y + 42)], RED, 2)
    cv.text(x + 196, y + 8, "NO DEAL", F(SANS, 13, bold=True), RED)


def scene_refinery(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, fill=(250, 225, 190))
    base = y + h
    # storage tanks and towers
    for tx, tw, th in ((18, 52, 34), (82, 42, 26), (210, 58, 38)):
        cv.rect(x + tx, base - th, x + tx + tw, base, fill=(235, 235, 230), outline=(120, 110, 95), width=1)
        cv.ellipse(x + tx, base - th - 7, x + tx + tw, base - th + 7, fill=(245, 245, 240), outline=(120, 110, 95), width=1)
    cv.rect(x + 150, base - 58, x + 164, base, fill=(150, 150, 150))
    cv.rect(x + 178, base - 46, x + 190, base, fill=(150, 150, 150))
    cv.line([(x + 150, base - 44), (x + 210, base - 44)], (120, 110, 95), 2)
    # incoming projectile and burst over the plant
    cv.line([(x + 286, y + 4), (x + 196, y + 34)], RED, 2.4)
    bx, by = x + 192, y + 36
    for k in range(10):
        a = math.radians(k * 36)
        cv.line([(bx, by), (bx + 15 * math.cos(a), by + 15 * math.sin(a))], (255, 150, 30), 2)
    cv.ellipse(bx - 5, by - 5, bx + 5, by + 5, fill=(255, 220, 90))
    cv.ellipse(x + 142, y + 6, x + 178, y + 22, fill=(120, 120, 120))


def scene_storm(cv, x, y, w, h):
    cv.rect(x, y, x + w, y + h, fill=(205, 219, 235))
    # storm cloud and rain
    for cx, cy, r in ((70, 20, 26), (112, 14, 32), (158, 22, 28), (210, 16, 24)):
        cv.ellipse(x + cx - r, y + cy - r * 0.55, x + cx + r, y + cy + r * 0.55, fill=(92, 104, 122))
    for i in range(12):
        rx = x + 28 + i * 24
        cv.line([(rx, y + 34), (rx - 7, y + 52)], BLUE, 1.6)
    # dark skyline: windows mostly out
    base = y + h
    for bx, bw, bh in ((8, 30, 34), (44, 24, 48), (74, 34, 28), (114, 26, 54), (146, 32, 36), (184, 26, 46), (216, 34, 30), (256, 28, 42)):
        cv.rect(x + bx, base - bh, x + bx + bw, base, fill=(28, 34, 48))
    for wx, wy in ((52, 42), (122, 34), (192, 40), (264, 48)):
        cv.rect(x + wx, y + wy, x + wx + 5, y + wy + 6, fill=GOLD)
    # parade balloon held down by a red postponement slash
    cv.ellipse(x + 238, y + 8, x + 292, y + 34, fill=RED)
    cv.line([(x + 250, y + 34), (x + 258, y + 50)], INK, 1.4)
    cv.line([(x + 280, y + 34), (x + 272, y + 50)], INK, 1.4)
    cv.line([(x + 232, y + 6), (x + 298, y + 38)], RED, 2.4)
    cv.text(x + 12, y + 6, "980,000 DARK", F(SANS, 11, bold=True), INK)


SCENES = {"summit": scene_summit, "refinery": scene_refinery, "storm": scene_storm}


def g_tanker(cv, cx, cy):
    cv.rect(cx - 12, cy - 4, cx + 7, cy + 5, fill=WHITE)
    cv.rect(cx + 7, cy - 1, cx + 13, cy + 5, fill=WHITE)
    cv.ellipse(cx - 8, cy + 5, cx - 3, cy + 10, fill=WHITE)
    cv.ellipse(cx + 5, cy + 5, cx + 10, cy + 10, fill=WHITE)
    cv.poly([(cx - 3, cy - 12), (cx + 2, cy - 5), (cx - 1, cy - 2), (cx - 5, cy - 5)], fill=(255, 220, 120))


def g_missile(cv, cx, cy):
    cv.line([(cx - 11, cy + 9), (cx + 7, cy - 7)], WHITE, 2.4)
    cv.poly([(cx + 7, cy - 12), (cx + 12, cy - 7), (cx + 7, cy - 2)], fill=WHITE)
    cv.line([(cx - 11, cy + 9), (cx - 13, cy + 3)], (255, 220, 120), 2)
    cv.line([(cx - 11, cy + 9), (cx - 5, cy + 12)], (255, 220, 120), 2)


def g_burst(cv, cx, cy):
    for k in range(8):
        a = math.radians(k * 45)
        cv.line([(cx, cy), (cx + 10 * math.cos(a), cy + 10 * math.sin(a))], WHITE, 1.8)
    cv.ellipse(cx - 3, cy - 3, cx + 3, cy + 3, fill=(255, 220, 120))


def g_tag(cv, cx, cy):
    cv.poly([(cx - 11, cy - 6), (cx + 4, cy - 6), (cx + 12, cy + 2), (cx + 4, cy + 10), (cx - 11, cy + 10)], fill=WHITE)
    cv.ellipse(cx - 7, cy - 2, cx - 3, cy + 2, fill=RED)
    cv.text(cx - 1, cy - 4, "%", F(SANS, 11, bold=True), RED)


def g_ballot(cv, cx, cy):
    cv.rect(cx - 11, cy - 1, cx + 11, cy + 10, outline=WHITE, width=2)
    cv.line([(cx - 6, cy - 1), (cx + 6, cy - 1)], WHITE, 2)
    cv.rect(cx - 5, cy - 11, cx + 5, cy - 1, fill=WHITE)
    cv.line([(cx - 3, cy - 7), (cx - 1, cy - 4)], RED, 1.8)
    cv.line([(cx - 1, cy - 4), (cx + 3, cy - 9)], RED, 1.8)


def g_bank(cv, cx, cy):
    cv.poly([(cx - 12, cy - 4), (cx, cy - 12), (cx + 12, cy - 4)], fill=WHITE)
    for dx in (-8, -3, 2, 7):
        cv.line([(cx + dx, cy - 2), (cx + dx, cy + 8)], WHITE, 2)
    cv.line([(cx - 12, cy + 10), (cx + 12, cy + 10)], WHITE, 2)


def g_mine(cv, cx, cy):
    cv.poly([(cx - 12, cy + 10), (cx - 4, cy - 8), (cx + 4, cy - 8), (cx + 12, cy + 10)], outline=WHITE, width=2)
    cv.line([(cx - 6, cy + 3), (cx + 6, cy + 3)], (140, 200, 255), 2)
    cv.line([(cx - 8, cy + 7), (cx + 8, cy + 7)], (140, 200, 255), 2)


def g_blast(cv, cx, cy):
    cv.poly([(cx, cy - 12), (cx + 5, cy - 4), (cx + 11, cy - 5), (cx + 6, cy + 1), (cx + 10, cy + 8), (cx + 2, cy + 5), (cx, cy + 12), (cx - 2, cy + 5), (cx - 10, cy + 8), (cx - 6, cy + 1), (cx - 11, cy - 5), (cx - 5, cy - 4)], fill=(255, 220, 120))


def g_clock(cv, cx, cy):
    cv.ellipse(cx - 10, cy - 10, cx + 10, cy + 10, outline=WHITE, width=2)
    cv.line([(cx, cy), (cx, cy - 7)], WHITE, 2)
    cv.line([(cx, cy), (cx + 6, cy + 3)], WHITE, 2)


def g_gavel(cv, cx, cy):
    cv.rect(cx - 10, cy - 8, cx + 2, cy - 2, fill=WHITE)
    cv.line([(cx - 4, cy - 5), (cx + 9, cy + 8)], WHITE, 2.4)
    cv.line([(cx - 9, cy + 11), (cx + 4, cy + 11)], WHITE, 2)


def g_virus(cv, cx, cy):
    cv.ellipse(cx - 6, cy - 6, cx + 6, cy + 6, fill=WHITE)
    for k in range(8):
        a = math.radians(k * 45)
        cv.line([(cx + 5 * math.cos(a), cy + 5 * math.sin(a)), (cx + 11 * math.cos(a), cy + 11 * math.sin(a))], WHITE, 1.8)
        cv.ellipse(cx + 11 * math.cos(a) - 1.6, cy + 11 * math.sin(a) - 1.6, cx + 11 * math.cos(a) + 1.6, cy + 11 * math.sin(a) + 1.6, fill=WHITE)


def g_vote(cv, cx, cy):
    cv.rect(cx - 10, cy - 10, cx + 10, cy + 10, outline=WHITE, width=2)
    cv.line([(cx - 5, cy), (cx - 1, cy + 5)], WHITE, 2.2)
    cv.line([(cx - 1, cy + 5), (cx + 6, cy - 5)], WHITE, 2.2)


GLYPHS = {"tanker": g_tanker, "missile": g_missile, "burst": g_burst, "tag": g_tag,
          "ballot": g_ballot, "bank": g_bank, "mine": g_mine, "blast": g_blast,
          "clock": g_clock, "gavel": g_gavel, "virus": g_virus, "vote": g_vote}

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-114, 29), (-120, 34), (-125, 40), (-124, 48), (-130, 55), (-145, 60), (-158, 58), (-165, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-30, 76), (-45, 76), (-55, 74), (-58, 68), (-55, 60)],
    [(-80, 10), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-45, -3), (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-52, -33), (-58, -38), (-65, -42), (-68, -50), (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -18), (-75, -15), (-80, -6), (-81, 0), (-80, 10)],
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15), (43, 11), (48, 11), (51, 10), (44, 0), (40, -5), (36, -18), (32, -28), (26, -34), (20, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57), (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (35, 68), (45, 68), (55, 68), (65, 69), (75, 72), (85, 73), (95, 76), (105, 77), (115, 73), (125, 72), (135, 71), (145, 72), (155, 70), (162, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 60), (158, 55), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40), (122, 38), (120, 32), (115, 28), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12), (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23), (62, 25), (58, 25), (55, 26), (52, 28), (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-10, 36)],
    [(95, 5), (105, -2), (115, -8), (125, -9), (132, -4), (138, -8), (141, -8), (141, -2), (132, 0), (120, 0), (110, 2), (100, 5), (95, 5)],
    [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(167, -45), (170, -43), (174, -41), (178, -38), (175, -37), (172, -40), (167, -45)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-5, 50)],
]


def region_counts():
    regions = [lead["region"] for lead in LEADS]
    regions += [tile["region"] for tile in TILES]
    regions += [region for region, _ in BRIEFS]
    counts = Counter(regions)
    assert len(regions) == 35, f"story count {len(regions)} != 35"
    assert set(counts) == set(REGION_COLOUR), counts
    return counts


def draw_masthead(cv):
    cv.text(MX, 11, "THE WORLD IN ONE DAY", F(SANS, 12, bold=True), RED)
    cv.text_r(RX, 12, "35 STORIES \u00b7 EVERY CONTINENT \u00b7 ALL FROM THIS ONE DAY", F(SANS, 10.5, bold=True), INK)
    date_font, date_pt = fit_font(SERIF, "Thursday 26 November 2026", 92, CW, bold=True, min_pt=40)
    cv.text_c(MX + CW / 2, 36, "Thursday 26 November 2026", date_font, INK)
    sub_font, _ = fit_font(SERIF, SUBHEAD, 20, CW, italic=True, min_pt=12)
    cv.text_c(MX + CW / 2, 122, SUBHEAD, sub_font, RED)
    return date_pt


def draw_region_bar(cv, counts):
    y, h = 150, 22
    total = sum(counts.values())
    x = MX
    for name, colour in REGION_ORDER:
        n = counts[name]
        w = CW * n / total
        cv.rect(x, y, x + w, y + h, fill=colour)
        label = f"{name} {n}"
        font = F(SANS, 7, bold=True)
        if font.getlength(label) <= (w - 4) * S:
            font, _ = fit_font(SANS, label, 10, w - 6, bold=True, min_pt=7)
            cv.text_c(x + w / 2, y + 5, label, font, WHITE)
        else:
            cv.text_c(x + w / 2, y + 5, str(n), F(SANS, 9, bold=True), WHITE)
            cv.text_c(x + w / 2, y + h + 2, name, F(SANS, 7, bold=True), colour)
        x += w


def draw_stats(cv):
    y = 188
    col_w = CW / len(STATS)
    for i, (num, cap) in enumerate(STATS):
        cx = MX + col_w * i + col_w / 2
        if i > 0:
            bx = MX + col_w * i
            cv.line([(bx, y + 4), (bx, y + 48)], FAINT, 1)
        num_font, _ = fit_font(SERIF, num, 29, col_w - 10, bold=True, min_pt=17)
        cv.text_c(cx, y + 1, num, num_font, RED)
        lines = wrap_text(cap, F(SANS, 8.5), col_w - 8)
        for j, ln in enumerate(lines[:2]):
            cv.text_c(cx, y + 32 + j * 10.5, ln, F(SANS, 8.5), GREY)


def draw_leads(cv):
    xs = [MX, 355, 680]
    w = 313
    for lead, x in zip(LEADS, xs):
        SCENES[lead["scene"]](cv, x, 248, w, 76)
        cv.text(x, 332, lead["kick"], F(SANS, 9.5, bold=True), RED)
        _, head_end = draw_wrapped(cv, x, 346, lead["head"], SERIF, 18, w, 22, INK, bold=True, max_lines=2, min_pt=15)
        _, body_end = draw_wrapped(cv, x, head_end + 4, lead["body"], SANS, 10, w, 12.5, INK, max_lines=3, min_pt=8.5)
        cv.text(x, body_end + 3, lead["src"], F(SANS, 9, italic=True), GREY)


def draw_tiles(cv):
    tw, th, gap = 233.5, 106, 10
    for idx, tile in enumerate(TILES):
        row, col = divmod(idx, 4)
        x = MX + col * (tw + gap)
        y = 446 + row * (th + 8)
        colour = REGION_COLOUR[tile["region"]]
        cv.rect(x, y, x + tw, y + th, fill=PAPER, outline=FAINT, width=1)
        cv.rect(x, y, x + tw, y + 24, fill=colour)
        cv.text(x + 7, y + 5, str(tile["n"]), F(SANS, 13, bold=True), WHITE)
        kick_font, _ = fit_font(SANS, tile["kick"], 8.5, tw - 58, bold=True, min_pt=7)
        cv.text(x + 30, y + 7, tile["kick"], kick_font, WHITE)
        GLYPHS[tile["glyph"]](cv, x + tw - 20, y + 12)
        draw_wrapped(cv, x + 7, y + 29, tile["head"], SERIF, 11, tw - 14, 13, INK, bold=True, max_lines=3, min_pt=9.5)
        draw_wrapped(cv, x + 7, y + 70, tile["body"], SANS, 8.5, tw - 14, 10.5, INK, max_lines=2, min_pt=7.5)
        cv.text(x + 7, y + th - 12, tile["src"], F(SANS, 8.5, italic=True), GREY)


def map_xy(lon, lat, mx0, my0, mw, mh):
    return (mx0 + (lon + 180) / 360 * mw, my0 + (90 - lat) / 180 * mh)


def draw_map(cv):
    px, py, pw, ph = MX, 788, 318, 122
    cv.rect(px, py, px + pw, py + ph, fill=PAPER, outline=FAINT, width=1)
    cv.text(px + 10, py + 5, "WHERE IT HAPPENED", F(SANS, 11, bold=True), INK)
    mx0, my0, mw, mh = px, py + 22, pw, 68
    for lon in range(-180, 181, 60):
        gx, _ = map_xy(lon, 0, mx0, my0, mw, mh)
        cv.line([(gx, my0), (gx, my0 + mh)], (221, 213, 192), 0.8)
    for lat in range(-60, 91, 30):
        _, gy = map_xy(0, lat, mx0, my0, mw, mh)
        cv.line([(mx0, gy), (mx0 + mw, gy)], (221, 213, 192), 0.8)
    for poly in CONTINENTS:
        cv.poly([map_xy(lon, lat, mx0, my0, mw, mh) for lon, lat in poly], fill=LAND, outline=LANDLINE)
    pts = []
    for n, lon, lat, _ in PINS:
        x, y = map_xy(lon, lat, mx0, my0, mw, mh)
        pts.append([n, x, y])
    for _ in range(5):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][1] - pts[i][1]
                dy = pts[j][2] - pts[i][2]
                d = math.hypot(dx, dy)
                if d < 13 and d > 0:
                    push = (13 - d) / 2
                    ux, uy = dx / d, dy / d
                    pts[i][1] -= ux * push
                    pts[i][2] -= uy * push
                    pts[j][1] += ux * push
                    pts[j][2] += uy * push
    for n, x, y in pts:
        x = min(max(x, mx0 + 8), mx0 + mw - 8)
        y = min(max(y, my0 + 8), my0 + mh - 8)
        cv.ellipse(x - 6.5, y - 6.5, x + 6.5, y + 6.5, fill=RED, outline=WHITE, width=1.5)
        cv.text_c(x, y - 4.5, str(n), F(SANS, 7.5 if n < 10 else 7, bold=True), WHITE)
    key_lines = [
        "1 Brussels \u00b7 2 Jazan \u00b7 3 New York \u00b7 4 Cairo \u00b7 5 Kyiv",
        "6 Gaza \u00b7 7 Washington \u00b7 8 Wellington \u00b7 9 Frankfurt \u00b7 10 Bogor",
        "11 Bangkok \u00b7 12 Bissau \u00b7 13 Naypyidaw \u00b7 14 Kinshasa \u00b7 15 Madrid",
    ]
    for i, ln in enumerate(key_lines):
        cv.text(px + 10, py + 94 + i * 9.5, ln, F(SANS, 7), GREY)


def draw_brief(cv, x, y, n, text, max_w):
    size = 9.0
    while size >= 7.0:
        fnum = F(SANS, size, bold=True)
        ftxt = F(SANS, size)
        num_s = f"{n}  "
        if fnum.getlength(num_s) + ftxt.getlength(text) <= max_w * S:
            break
        size -= 0.5
    if size < 9.0:
        NOTES.append(f"brief {n} shrunk to {size}pt")
    cv.text(x, y, num_s, fnum, RED)
    cv.text(x + fnum.getlength(num_s) / S, y, text, ftxt, INK)


def draw_briefs(cv):
    bx = 366
    cv.text(bx, 788, "ALSO ON THURSDAY \u2014 20 MORE STORIES", F(SANS, 11.5, bold=True), INK)
    cv.line([(bx, 805), (RX, 805)], RED, 1.5)
    cols = [(366, 306), (680, 314)]
    for ci, (cx, cw) in enumerate(cols):
        for ri in range(10):
            k = ci * 10 + ri
            _, text = BRIEFS[k]
            draw_brief(cv, cx, 813 + ri * 10.8, 16 + k, text, cw)


def draw_footer(cv):
    cv.rect(MX, 920, RX, 956, fill=PAPER, outline=RED, width=2)
    fcheck = F(SANS, 13, bold=True)
    label = "DATE CHECK "
    lx = MX + 14
    cv.text(lx, 929, label, fcheck, RED)
    cx = lx + fcheck.getlength(label) / S + 2
    cy = 937
    cv.line([(cx, cy + 2), (cx + 4, cy + 6), (cx + 11, cy - 4)], RED, 2.2)
    sentence = "Every story on this page happened, or was first reported, on Thursday 26 November 2026"
    cv.text(cx + 15, 929, sentence, F(SERIF, 13), INK)
    cv.text_c(MX + CW / 2, 964, MICROLINE, F(SANS, 8), GREY)


def build():
    counts = region_counts()
    img = Image.new("RGB", (W * S, H * S), CREAM)
    cv = Canvas(img)
    date_pt = draw_masthead(cv)
    draw_region_bar(cv, counts)
    draw_stats(cv)
    draw_leads(cv)
    draw_tiles(cv)
    draw_map(cv)
    draw_briefs(cv)
    draw_footer(cv)
    small = img.resize((W, H), Image.LANCZOS)
    small.save(OUT_PATH, "PNG", optimize=True)
    size = os.path.getsize(OUT_PATH)
    assert small.size == (1024, 1024), small.size
    assert size < 1024 * 1024, f"entry.png {size} bytes >= 1 MiB"
    print("stories: 35 (leads 3, tiles 12, briefs 20)")
    print(f"regions: {dict(counts)}")
    print(f"date masthead size: {date_pt}pt")
    print(f"entry.png: {size} bytes, 1024x1024")
    for note in NOTES:
        print(f"NOTE: {note}")
    if not NOTES:
        print("NOTE: no headlines needed shrinking")
    return OUT_PATH


if __name__ == "__main__":
    build()
