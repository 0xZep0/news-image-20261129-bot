#!/usr/bin/env python3
"""THE SUNDAY EDITION — one page of the world's news for Sunday
29 November 2026, rendered with Pillow to a 1024x1024 PNG.

Angle, chosen AFTER the research, not before it: SPAIN DECIDES.
Spain votes today in a snap general election — 38.6 million voters,
the People's Party ahead in the polls, and the far-right Vox poised
to enter government for the first time since Franco. It is the one
story that is unambiguously 29 November's own, and the lead drawn
scene shows it: a ballot box under a hard midday sun, one red ballot
slip, one long diagonal shadow across the sand.

Treatment: Sunlit Crime-Noir (user brief #2) — sun-scorched cream
paper, warm sand, charcoal ink, one red accent, condensed editorial
type, hard diagonal shadows. 40 stories, every one first reported on
29 Nov 2026 in some time zone (Sunday morning editions / overnight
wires), each verified against a named outlet in this session. Claims
are labelled as claims, never stated as fact. Three items happened
on Saturday local time and reached Sunday editions overnight (the
Los Angeles quake, the Macy's parade, the Kunar school blast);
they are tagged SUN under the same overnight-wire convention the
previous day's entry used, and the report says so plainly.

Structure: masthead + date-check dateline, angle, lead text + drawn
ballot-box scene, numbers strip, schematic world map + timeline of
when the news broke (local times as reported), 9 big stories each
with its own drawn pictogram, 27 one-line stories, 3 sport scores,
footer with a date-check audit line. Deterministic: same input,
same bytes.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAPER = (247, 237, 216)        # sun-scorched cream
SAND = (233, 211, 165)         # warm sand panel
SAND_EDGE = (214, 186, 132)    # sand panel border
INK = (28, 25, 22)             # charcoal ink
INK_SOFT = (88, 78, 64)        # soft charcoal for small print
RED = (198, 16, 46)            # the one red accent
RED_DARK = (148, 10, 32)       # red, darker shade (same family)
CREAM = (250, 246, 236)        # text on charcoal
SMOKE = (150, 140, 126)        # smoke grey
SKY = (242, 224, 186)          # pale sky inside the scene panel
SEA = (222, 196, 148)          # ground sand inside the scene panel

# ---------------------------------------------------------------- geometry
W, H = 1024, 1024
MARGIN = 26
COL_W = 320
GUT = 14
COL_X = [MARGIN, MARGIN + COL_W + GUT, MARGIN + 2 * (COL_W + GUT)]

FONT_DIR = "/usr/share/fonts/truetype"


def _pick(*names):
    """Return the first font file that exists on disk."""
    for name in names:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return path
    raise FileNotFoundError("none of %s found" % (names,))


F_TITLE = _pick("noto/NotoSans-CondensedBlack.ttf")
F_HEAD = _pick("noto/NotoSans-CondensedBold.ttf")
F_BODY = _pick("noto/NotoSans-Regular.ttf")
F_MED = _pick("noto/NotoSans-Medium.ttf")


def _font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
ANGLE_BIG = "SPAIN DECIDES"
ANGLE_SUB = ("38.6 million Spaniards vote in a snap election \u2014 the "
             "conservatives ahead, the far right at the door of government.")

LEAD = (
    "LEAD  \u00b7  SPAIN  \u00b7  SUN",
    "SPAIN VOTES IN SNAP ELECTION; FAR RIGHT AT THE DOOR",
    "Polls open 09:00\u201320:00 CET for 350 Congress seats, 176 for a "
    "majority. The People\u2019s Party leads the Socialists by about a "
    "point in the final polls; with Vox near 18%, a right-wing deal "
    "could put the far right in government for the first time since "
    "Franco. Sanchez fights for eight years in power.",
)

# Numbers strip: (big figure, caption)
NUMBERS = [
    ("38.6m", "Spaniards eligible to vote in today\u2019s snap election"),
    ("7,434,677", "Yes votes back Taiwan\u2019s nuclear return"),
    ("$13.1bn", "Record US Black Friday online spend, +11%"),
    ("5.0", "Magnitude of the quake off Los Angeles, 40+ aftershocks"),
]

# Middle stories: (icon key, kicker with day tag, headline, deck).
MIDDLE = [
    ("vote",
     "TAIWAN  \u00b7  SUN",
     "TAIWAN BACKS NUCLEAR RETURN; KMT HOLDS TAIPEI",
     "KMT takes 11 of 22 local posts, DPP 10, one independent; the "
     "nuclear referendum passes 62% \u2014 7,434,677 yes to 4,557,768 "
     "no. The DPP flips Taichung."),
    ("tanker",
     "STRAIT OF HORMUZ  \u00b7  SUN",
     "TWO MORE TANKERS HIT MINES IN THE STRAIT",
     "Iran\u2019s IRGC Navy says two tankers exploded and caught fire "
     "near Khasab; a tanker burns as fighting in Yemen goes on. Iran "
     "CLAIMS it downed a drone \u2014 unverified."),
    ("gaza",
     "GAZA  \u00b7  SUN",
     "ISRAELI STRIKE KILLS TWO MSF GUARDS IN GAZA",
     "Funerals held Saturday for two MSF watchmen killed outside a "
     "clinic on Friday night; MSF staff killed in Gaza now number 17. "
     "Hamas says Israel tried to kill al-Hayya \u2014 he survived."),
    ("ukraine",
     "UKRAINE  \u00b7  SUN",
     "KYIV SAYS IT SANK RUSSIAN WARSHIP ALONE",
     "Zelensky confirms the sea-drone strike that sank the corvette "
     "Merkury off Libya was done without allied coordination. Russian "
     "drones kill at least 10 civilians, seven in Nizhyn."),
    ("school",
     "AFGHANISTAN  \u00b7  SUN",
     "BLAST BESIDE SCHOOL KILLS 10, WOUNDS 110",
     "An explosion at a mining-explosives depot beside a school in "
     "Asadabad, Kunar, on Saturday morning; most of the wounded are "
     "children."),
    ("quake",
     "LOS ANGELES  \u00b7  SUN",
     "MAGNITUDE 5.0 QUAKE RATTLES LOS ANGELES",
     "The 09:30 quake off Manhattan Beach is the area\u2019s biggest in "
     "12 years; 40+ aftershocks, LAX windows shatter, a landing is "
     "aborted. No major damage, no injuries reported."),
    ("cart",
     "UNITED STATES  \u00b7  SUN",
     "BLACK FRIDAY ONLINE SPEND HITS RECORD $13.1BN",
     "US online spending rises 11% on last year, Adobe Analytics "
     "shows, as shoppers buy toys and AI gadgets and stock up on "
     "essentials while inflation bites."),
    ("coin",
     "CRYPTO  \u00b7  SUN",
     "TRUMP-BACKED CRYPTO TOKEN HALVES OVERNIGHT",
     "World Liberty Financial\u2019s token falls around 50% overnight; "
     "the firm blames Binance. The plunge spotlights the volatility "
     "of politically linked crypto assets."),
    ("podium",
     "ISRAEL  \u00b7  SUN",
     "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
     "In unity-government talks, Netanyahu says he would let former "
     "military chief Gadi Eisenkot serve first as prime minister in "
     "a rotation \u2014 but the talks stall over the deal."),
]

# One-line grid: (tag, line). Each must wrap to at most 2 lines.
LINES = [
    ("MYANMAR, SUN", "Airstrikes kill about 60 in three days, 21 at a "
     "wedding in Moe Bye, five of them children."),
    ("DAVIS CUP, SUN", "Spain beat Britain 2-0 in Bologna and reach the "
     "final \u2014 Jodar tops Norrie, Alcaraz beats Fery."),
    ("US AIR FORCE, SUN", "Hackers breach Cloud One, the Air Force\u2019s "
     "flagship cloud platform, Reuters reports."),
    ("UNITED NATIONS, SUN", "Costa Rica barred rapporteur Albanese, held "
     "her two nights; she reaches Mexico."),
    ("ARGENTINA, SUN", "Loses a tribunal bid to halt Sea Lion oil "
     "drilling off the Falkland Islands."),
    ("BRITAIN, SUN", "Pensions department confirms a deliberate cyber "
     "attack forced its systems offline."),
    ("YEMEN, SUN", "A ship hijack in the Gulf of Aden ends with the crew "
     "safe after armed men leave."),
    ("SAUDI ARABIA, SUN", "Intercepts missiles as Houthis claim attacks "
     "on Riyadh airport and energy sites."),
    ("IRAN, SUN", "Rial hits a record low near 3 million to the dollar as "
     "sanctions bite."),
    ("GREECE, SUN", "Retrieves two dead migrants, rescues 41 near Crete; "
     "two die as hundreds reach Greek islands."),
    ("FRANCE, SUN", "Turnout down sharply at largely peaceful marches "
     "across the country."),
    ("FRANCE, SUN", "Enters a technical recession after quarterly "
     "revisions, Reuters reports."),
    ("AUSTRALIA, SUN", "Conservatives win Victoria state, ousting Labor; "
     "Greens call the result \u2018historic\u2019."),
    ("AUSTRALIA, SUN", "Bondi Beach attack hero receives the nation\u2019s "
     "highest bravery award."),
    ("ECUADOR, SUN", "El Ni\u00f1o floods kill at least 34 since August; "
     "rescues under way in Peru and Ecuador."),
    ("BRITAIN, SUN", "Princess Kate climbs mountains and fights cancer in "
     "an intimate documentary."),
    ("CANADA, SUN", "A petition of nearly 290,000 calling to oust the US "
     "ambassador goes to parliament."),
    ("MEXICO, SUN", "Slams a US cartel-reporting hotline as foreign "
     "interference."),
    ("KENYA, SUN", "Cult leader found guilty of manslaughter over 123 "
     "starvation deaths."),
    ("GERMANY, SUN", "BSW backs AfD policy cooperation, LightNews "
     "reports."),
    ("CHINA, SUN", "Zhuhai air show features the J-35A stealth jet and "
     "the MA700 turboprop."),
    ("RUSSIA, SUN", "Putin unveils a new nuclear-powered submarine with "
     "hypersonic weapons."),
    ("PAKISTAN, SUN", "Pakistan and Turkey pledge to defend Saudi Arabia "
     "against Houthi attacks."),
    ("INDONESIA, SUN", "A boy is miraculously rescued from a borehole."),
    ("COLLEGE BOARD, SUN", "Cyberattack on the SAT administrator exposes "
     "user data, the organisation says."),
    ("EUROPE, SUN", "EU leaders aim for a budget deal before the year\u2019s "
     "end, Merz says."),
    ("TECHNOLOGY, SUN", "AI models may have cracked maths behind "
     "encryption, the Guardian reports."),
]

# Sport strip: terse one-liners, at most 2 lines each.
SPORT = [
    "FOOTBALL \u2014 Manchester United thrashed 4-0 by Brentford; "
    "Pochettino\u2019s home debut turns sour.",
    "FOOTBALL \u2014 Palmeiras win a fourth Libertadores crown, beating "
    "Estudiantes.",
    "F1 \u2014 Russell takes Qatar pole ahead of a frustrated Antonelli.",
]

FOOTER = ("SUN = first reported Sun 29 Nov 2026 (any time zone)  \u00b7  40 "
          "stories verified vs named outlets; claims labelled as claims  "
          "\u00b7  Reuters, BBC, AP, NYT, DW, Euronews, USGS, CEC, Adobe.")

SCENE_CAPTION = "Spain votes \u2014 drawn scene"

# Timeline markers: (position 0..240 along the axis, label, above?)
TIMELINE = [
    (8, "00:20 TAIPEI \u2014 Taiwan count ends", True),
    (72, "08:30 NEW YORK \u2014 Macy\u2019s parade (Sat)", False),
    (126, "09:00 MADRID \u2014 Spain polls open", True),
    (168, "09:30 LOS ANGELES \u2014 M5.0 quake (Sat)", False),
    (232, "20:00 MADRID \u2014 Spain polls close", True),
]

MAP_LEGEND = ("MADRID \u00b7 TAIPEI \u00b7 LOS ANGELES \u00b7 GAZA \u00b7 KYIV "
              "\u00b7 HORMUZ \u00b7 KUNAR \u00b7 MEXICO CITY \u00b7 LONDON "
              "\u00b7 CANBERRA \u00b7 BUENOS AIRES \u00b7 NAIROBI \u00b7 "
              "ATHENS \u00b7 NEW YORK")


# ---------------------------------------------------------------- helpers
def wrap_text(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            while draw.textlength(word, font=font) > width:
                cut = len(word)
                while cut > 1 and draw.textlength(word[:cut], font=font) > width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_rule(draw, x0, x1, y, width=2, colour=INK):
    draw.line([(x0, y), (x1, y)], fill=colour, width=width)


def section_head(draw, y, title):
    """Red square + condensed title + hairline rule. Returns next y."""
    draw.rectangle([MARGIN, y + 3, MARGIN + 12, y + 15], fill=RED)
    head = _font(F_HEAD, 19)
    draw.text((MARGIN + 20, y), title, font=head, fill=INK)
    draw_rule(draw, MARGIN + 20 + draw.textlength(title, font=head) + 12,
              W - MARGIN, y + 9, width=1)
    return y + 24


# ---------------------------------------------------------------- icons
def draw_icon(draw, key, x, y):
    """One small drawn pictogram, 22x22, ink with a red accent."""
    if key == "vote":
        # ballot box with a red slip half in the slot
        draw.rectangle([x + 3, y + 9, x + 19, y + 20], outline=INK, width=2)
        draw.line([(x + 8, y + 9), (x + 14, y + 9)], fill=INK, width=2)
        draw.polygon([(x + 9, y + 2), (x + 14, y + 2), (x + 13, y + 9),
                      (x + 10, y + 9)], fill=RED)
        draw.line([(x + 5, y + 14), (x + 17, y + 14)], fill=INK, width=1)
        draw.line([(x + 5, y + 17), (x + 17, y + 17)], fill=INK, width=1)
    elif key == "tanker":
        # tanker hull, bridge, and a plume of smoke
        draw.polygon([(x + 2, y + 12), (x + 20, y + 12), (x + 17, y + 19),
                      (x + 5, y + 19)], fill=INK)
        draw.rectangle([x + 14, y + 6, x + 18, y + 12], fill=INK)
        draw.ellipse([x + 5, y + 2, x + 8, y + 5], fill=RED)
        draw.ellipse([x + 8, y + 4, x + 11, y + 7], fill=RED)
        draw.line([(x + 2, y + 21), (x + 20, y + 21)], fill=RED, width=1)
    elif key == "gaza":
        # clinic building with a red cross and a crack
        draw.rectangle([x + 4, y + 5, x + 18, y + 20], outline=INK, width=2)
        draw.rectangle([x + 10, y + 8, x + 12, y + 13], fill=RED)
        draw.rectangle([x + 8, y + 10, x + 14, y + 11], fill=RED)
        draw.line([(x + 6, y + 15), (x + 9, y + 18), (x + 7, y + 20)],
                  fill=RED, width=1)
    elif key == "ukraine":
        # sea drone: low hull with a mast, cutting a wave
        draw.polygon([(x + 2, y + 13), (x + 20, y + 13), (x + 17, y + 18),
                      (x + 5, y + 18)], fill=INK)
        draw.line([(x + 11, y + 13), (x + 11, y + 5)], fill=INK, width=2)
        draw.ellipse([x + 10, y + 3, x + 13, y + 6], fill=RED)
        draw.line([(x + 2, y + 20), (x + 8, y + 20), (x + 12, y + 20),
                   (x + 20, y + 20)], fill=RED, width=1)
    elif key == "school":
        # open book
        draw.polygon([(x + 2, y + 6), (x + 11, y + 9), (x + 11, y + 19),
                      (x + 2, y + 16)], outline=INK, width=2)
        draw.polygon([(x + 20, y + 6), (x + 11, y + 9), (x + 11, y + 19),
                      (x + 20, y + 16)], outline=INK, width=2)
        draw.line([(x + 11, y + 9), (x + 11, y + 19)], fill=INK, width=1)
        draw.line([(x + 4, y + 11), (x + 9, y + 13)], fill=RED, width=1)
        draw.line([(x + 13, y + 13), (x + 18, y + 11)], fill=RED, width=1)
    elif key == "quake":
        # cracked ground: zigzag fault line under two blocks
        draw.polygon([(x + 2, y + 4), (x + 9, y + 4), (x + 9, y + 10),
                      (x + 2, y + 10)], fill=INK)
        draw.polygon([(x + 13, y + 8), (x + 20, y + 8), (x + 20, y + 14),
                      (x + 13, y + 14)], fill=INK)
        draw.line([(x + 9, y + 10), (x + 12, y + 14), (x + 9, y + 17),
                   (x + 13, y + 20)], fill=RED, width=2)
        draw.line([(x + 2, y + 20), (x + 20, y + 20)], fill=INK, width=1)
    elif key == "cart":
        # shopping cart with a red wheel
        draw.polygon([(x + 3, y + 4), (x + 18, y + 4), (x + 16, y + 13),
                      (x + 6, y + 13)], outline=INK, width=2)
        draw.line([(x + 3, y + 4), (x + 2, y + 2)], fill=INK, width=2)
        draw.line([(x + 7, y + 13), (x + 8, y + 17)], fill=INK, width=2)
        draw.ellipse([x + 6, y + 17, x + 9, y + 20], fill=RED)
        draw.ellipse([x + 13, y + 17, x + 16, y + 20], fill=RED)
    elif key == "coin":
        # coin with a percent mark
        draw.ellipse([x + 2, y + 2, x + 20, y + 20], outline=INK, width=2)
        draw.ellipse([x + 5, y + 5, x + 9, y + 9], outline=INK, width=1)
        draw.ellipse([x + 13, y + 13, x + 17, y + 17], outline=INK, width=1)
        draw.line([(x + 16, y + 6), (x + 6, y + 16)], fill=RED, width=2)
    elif key == "podium":
        # podium with three steps and a red top
        draw.rectangle([x + 3, y + 14, x + 19, y + 20], fill=INK)
        draw.rectangle([x + 7, y + 8, x + 15, y + 14], fill=INK)
        draw.rectangle([x + 9, y + 2, x + 13, y + 8], fill=RED)
        draw.line([(x + 3, y + 17), (x + 19, y + 17)], fill=CREAM, width=1)


def story_block(draw, x, y, width, icon, kicker, headline, deck):
    """One middle story: pictogram, red kicker, headline, short deck.

    Raises loudly if anything overflows its line budget.
    """
    text_x = x + 28
    text_w = width - 28
    draw_icon(draw, icon, x, y + 1)
    kick_f = _font(F_HEAD, 12)
    head_f = _font(F_HEAD, 16)
    deck_f = _font(F_BODY, 10)
    draw.text((text_x, y), kicker, font=kick_f, fill=RED)
    y += 13
    head_lines = wrap_text(draw, headline, head_f, text_w)
    if len(head_lines) > 2:
        raise AssertionError("headline overflows: %r -> %d lines"
                             % (headline, len(head_lines)))
    for line in head_lines:
        draw.text((text_x, y), line, font=head_f, fill=INK)
        y += 16
    deck_lines = wrap_text(draw, deck, deck_f, text_w)
    if len(deck_lines) > 3:
        raise AssertionError("deck overflows: %r -> %d lines"
                             % (deck, len(deck_lines)))
    for line in deck_lines:
        draw.text((text_x, y), line, font=deck_f, fill=INK_SOFT)
        y += 11
    return y


# ---------------------------------------------------------------- scenes
def draw_ballot_scene(draw, x0, y0, x1, y1):
    """Drawn scene: a ballot box under a hard midday sun — a red sun
    disc, a ballot slip half in the slot, and one long diagonal shadow
    across the sand. Pure vector shapes."""
    draw.rectangle([x0, y0, x1, y1], fill=SKY, outline=SAND_EDGE, width=1)
    # blazing red sun, top right
    sun_cx, sun_cy, sun_r = x1 - 40, y0 + 26, 22
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                  sun_cx + sun_r, sun_cy + sun_r], fill=RED)
    # ground band
    ground_y = y1 - 26
    draw.rectangle([x0, ground_y, x1, y1], fill=SEA)
    # hard diagonal shadow across the ground, drawn before the box
    draw.polygon([(x0 + 60, y1), (x0 + 190, y1), (x1, ground_y + 6),
                  (x0 + 250, ground_y)], fill=INK)
    # ballot box, standing on the ground left of centre
    bx0, bx1 = x0 + 52, x0 + 152
    btop = ground_y - 62
    draw.rectangle([bx0, btop, bx1, ground_y], fill=INK)
    draw.rectangle([bx0 - 8, btop - 8, bx1 + 8, btop], fill=INK)
    # slot
    draw.line([(bx0 + 34, btop - 4), (bx0 + 66, btop - 4)], fill=SKY, width=3)
    # red ballot slip half in the slot, leaning
    draw.polygon([(bx0 + 38, btop - 34), (bx0 + 62, btop - 34),
                  (bx0 + 58, btop - 2), (bx0 + 42, btop - 2)], fill=RED)
    draw.line([(bx0 + 44, btop - 26), (bx0 + 56, btop - 26)], fill=CREAM,
              width=1)
    draw.line([(bx0 + 45, btop - 20), (bx0 + 55, btop - 20)], fill=CREAM,
              width=1)
    # a second ballot on the ground, right of the box
    draw.polygon([(x0 + 210, ground_y - 4), (x0 + 240, ground_y - 10),
                  (x0 + 244, ground_y + 2), (x0 + 214, ground_y + 8)],
                 fill=CREAM, outline=INK)
    # caption bar: thin red rule + caption text under the panel
    draw_rule(draw, x0, x1, y1 + 4, width=2, colour=RED)
    draw.text((x0, y1 + 8), SCENE_CAPTION, font=_font(F_BODY, 10),
              fill=INK_SOFT)


# Schematic world map: continents as (lon, lat) outlines, projected to a
# 466x52 panel (lon -170..190, lat 72..-48). Not to scale.
MAP_LAND_LATLON = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-75, 60), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 32), (-83, 28), (-88, 22), (-90, 21), (-97, 16), (-105, 20),
     (-110, 24), (-117, 32), (-124, 40), (-130, 48), (-140, 58),
     (-155, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-22, 70), (-20, 74), (-30, 78),
     (-45, 80), (-55, 76), (-60, 70)],
    [(-80, 9), (-77, 7), (-72, 11), (-64, 10), (-58, 6), (-52, 4),
     (-50, -2), (-44, -4), (-40, -10), (-38, -18), (-40, -25), (-48, -28),
     (-55, -34), (-62, -40), (-68, -50), (-70, -45), (-73, -37),
     (-72, -25), (-70, -18), (-76, -13), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (2, 51), (6, 54), (10, 58), (12, 60),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 68), (40, 67),
     (45, 66), (42, 60), (38, 55), (32, 50), (30, 46), (26, 42), (22, 38),
     (18, 38), (15, 38), (12, 44), (8, 44), (3, 42), (0, 38), (-6, 36)],
    [(-6, 35), (0, 36), (10, 37), (15, 32), (20, 32), (30, 31), (34, 28),
     (38, 22), (42, 15), (44, 12), (48, 11), (51, 10), (48, 4), (42, 0),
     (40, -6), (38, -14), (35, -20), (32, -28), (28, -33), (20, -35),
     (16, -28), (13, -18), (12, -8), (10, 4), (6, 4), (0, 5), (-8, 5),
     (-13, 8), (-16, 12), (-17, 15), (-16, 20), (-14, 25), (-10, 30)],
    [(30, 68), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 66), (162, 60), (158, 54), (150, 60), (142, 54), (140, 47),
     (135, 43), (130, 38), (127, 35), (122, 31), (120, 28), (115, 23),
     (110, 20), (108, 12), (105, 8), (100, 8), (98, 12), (95, 16),
     (92, 20), (90, 22), (88, 22), (85, 19), (80, 14), (77, 8), (75, 13),
     (72, 20), (68, 23), (65, 25), (62, 25), (58, 26), (55, 26), (52, 26),
     (50, 29), (48, 30), (44, 29), (42, 25), (40, 20), (38, 18), (36, 15),
     (34, 20), (32, 28), (30, 36), (28, 44), (27, 52), (30, 60)],
    [(114, -22), (122, -14), (130, -12), (136, -12), (142, -11),
     (142, -18), (146, -19), (150, -22), (153, -27), (150, -37),
     (146, -39), (140, -38), (135, -35), (130, -32), (124, -33),
     (118, -35), (114, -30), (113, -22)],
]

# Map dots: (lon, lat) of the day's places.
MAP_DOTS_LATLON = [
    (-4, 40), (121, 25), (-118, 34), (34, 31), (30, 50), (56, 26),
    (71, 34), (-99, 19), (0, 51), (149, -35), (-58, -34), (37, -1),
    (24, 38), (-74, 41),
]


def _project(lon, lat):
    """Project (lon, lat) to panel coords in a 466x40 box."""
    px = (lon + 170) * 466 / 360
    py = (72 - lat) * 40 / 120
    return (min(max(px, 0), 466), min(max(py, 0), 40))


def draw_map_panel(draw, x0, y0, x1, y1):
    """Schematic world map with red dots on the day's places."""
    draw.rectangle([x0, y0, x1, y1], fill=SAND, outline=SAND_EDGE, width=1)
    draw.text((x0 + 8, y0 + 5), "WHERE THE DAY HAPPENED \u2014 SCHEMATIC MAP",
              font=_font(F_HEAD, 11), fill=INK)
    mx, my = x0 + 4, y0 + 20
    for poly in MAP_LAND_LATLON:
        pts = [(mx + px, my + py) for px, py in
               (_project(lon, lat) for lon, lat in poly)]
        draw.polygon(pts, fill=CREAM, outline=INK_SOFT)
    for lon, lat in MAP_DOTS_LATLON:
        dx, dy = _project(lon, lat)
        draw.ellipse([mx + dx - 3, my + dy - 3, mx + dx + 3, my + dy + 3],
                     fill=RED, outline=INK, width=1)
    leg_f = _font(F_BODY, 8)
    leg_lines = wrap_text(draw, MAP_LEGEND, leg_f, x1 - x0 - 16)
    if len(leg_lines) > 2:
        raise AssertionError("map legend overflows: %d lines" % len(leg_lines))
    ly = y1 - 10 * len(leg_lines) - 4
    for line in leg_lines:
        draw.text((x0 + 8, ly), line, font=leg_f, fill=INK_SOFT)
        ly += 10


def draw_timeline_panel(draw, x0, y0, x1, y1):
    """When the day's news broke — local times as reported, Sun 29 Nov."""
    draw.rectangle([x0, y0, x1, y1], fill=SAND, outline=SAND_EDGE, width=1)
    draw.text((x0 + 8, y0 + 5), "WHEN IT BROKE \u2014 SUNDAY 29 NOV",
              font=_font(F_HEAD, 11), fill=INK)
    axis_y = y0 + 52
    ax0, ax1 = x0 + 10, x1 - 10
    draw.line([(ax0, axis_y), (ax1, axis_y)], fill=INK, width=2)
    lab_f = _font(F_BODY, 9)
    for pos, label, above in TIMELINE:
        mx = ax0 + pos * (ax1 - ax0) // 240
        draw.ellipse([mx - 4, axis_y - 4, mx + 4, axis_y + 4], fill=RED,
                     outline=INK, width=1)
        lw = draw.textlength(label, font=lab_f)
        lx = min(max(mx - lw / 2, x0 + 6), x1 - 6 - lw)
        ly = axis_y - 30 if above else axis_y + 10
        # two-line labels: split on the em dash
        parts = label.split(" \u2014 ", 1)
        if above:
            draw.text((lx, ly), parts[0], font=lab_f, fill=INK)
            draw.text((lx, ly + 11), parts[1], font=lab_f, fill=INK_SOFT)
        else:
            draw.text((lx, ly), parts[0], font=lab_f, fill=INK)
            draw.text((lx, ly + 11), parts[1], font=lab_f, fill=INK_SOFT)


# ---------------------------------------------------------------- render
def render(out_path):
    story_total = 1 + len(MIDDLE) + len(LINES) + len(SPORT)
    if story_total != 40:
        raise AssertionError("expected 40 stories, got %d" % story_total)
    if len(LINES) != 27:
        raise AssertionError("expected 27 line items, got %d" % len(LINES))
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- top red bar -----------------------------------------------------
    draw.rectangle([0, 0, W, 6], fill=RED)

    # --- masthead: sun disc cut by a hard diagonal shadow ----------------
    sun_cx, sun_cy, sun_r = 912, 66, 46
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                  sun_cx + sun_r, sun_cy + sun_r], fill=RED)
    draw.polygon([(850, 0), (904, 0), (994, 132), (940, 132)], fill=INK)

    draw.text((MARGIN, 14), "ONE DAY OF WORLD NEWS \u2014 IN FULL",
              font=_font(F_HEAD, 14), fill=RED)
    draw.text((MARGIN, 30), "THE SUNDAY EDITION",
              font=_font(F_TITLE, 44), fill=INK)
    dateline = ("SUNDAY 29 NOVEMBER 2026  \u00b7  %d STORIES  \u00b7  "
                "20+ REGIONS  \u00b7  EVERY ITEM DATED SUN 29 NOV"
                % story_total)
    draw.text((MARGIN, 88), dateline, font=_font(F_HEAD, 16), fill=INK_SOFT)
    draw_rule(draw, MARGIN, W - MARGIN, 106, width=2)

    # --- editorial angle -------------------------------------------------
    angle_y = 114
    draw.text((MARGIN, angle_y), ANGLE_BIG, font=_font(F_TITLE, 24), fill=RED)
    sub_w = draw.textlength(ANGLE_SUB, font=_font(F_BODY, 13))
    draw.text((MARGIN, angle_y + 28), ANGLE_SUB, font=_font(F_BODY, 13),
              fill=INK)
    if sub_w > W - 2 * MARGIN:
        raise AssertionError("angle subline too wide: %d" % sub_w)
    draw_rule(draw, MARGIN, W - MARGIN, angle_y + 46, width=1, colour=SAND_EDGE)

    # --- lead ------------------------------------------------------------
    lead_y = 168
    lead_w = 600
    draw.text((MARGIN, lead_y), LEAD[0], font=_font(F_HEAD, 13), fill=RED)
    y = lead_y + 18
    head_lines = wrap_text(draw, LEAD[1], _font(F_TITLE, 28), lead_w)
    if len(head_lines) > 2:
        raise AssertionError("lead headline overflows: %d lines" % len(head_lines))
    for line in head_lines:
        draw.text((MARGIN, y), line, font=_font(F_TITLE, 28), fill=INK)
        y += 32
    y += 2
    deck_lines = wrap_text(draw, LEAD[2], _font(F_BODY, 12), lead_w)
    if len(deck_lines) > 4:
        raise AssertionError("lead deck overflows: %d lines" % len(deck_lines))
    for line in deck_lines:
        draw.text((MARGIN, y), line, font=_font(F_BODY, 12), fill=INK)
        y += 15
    lead_bottom = y
    if lead_bottom > 316:
        raise AssertionError("lead block too tall: bottom %d" % lead_bottom)

    # drawn scene panel: right of the lead text
    sx0, sx1 = 660, W - MARGIN
    sy0, sy1 = lead_y, 290
    draw_ballot_scene(draw, sx0, sy0, sx1, sy1)

    # --- numbers strip: horizontal sand band ------------------------------
    band_y = 322
    draw.rectangle([MARGIN, band_y, W - MARGIN, band_y + 36], fill=SAND,
                   outline=SAND_EDGE, width=1)
    cell_w = (W - 2 * MARGIN) // 4
    num_f = _font(F_TITLE, 22)
    for i, (big, caption) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        if i > 0:
            draw.line([(cx, band_y + 6), (cx, band_y + 30)], fill=SAND_EDGE,
                      width=1)
        draw.text((cx + 12, band_y + 4), big, font=num_f, fill=INK)
        num_w = draw.textlength(big, font=num_f)
        cap_x = cx + 12 + num_w + 8
        cap_lines = wrap_text(draw, caption, _font(F_BODY, 10),
                              cell_w - num_w - 20)
        if len(cap_lines) > 2:
            raise AssertionError("number caption overflows: %r" % caption)
        cy = band_y + 8
        for cline in cap_lines:
            draw.text((cap_x, cy), cline, font=_font(F_BODY, 10),
                      fill=INK_SOFT)
            cy += 12

    # --- map + timeline band ----------------------------------------------
    draw_map_panel(draw, MARGIN, 366, 500, 452)
    draw_timeline_panel(draw, 514, 366, W - MARGIN, 452)

    # --- middle stories: three columns, three each -----------------------
    y = section_head(draw, 458, "THE DAY'S BIG STORIES")
    if len(MIDDLE) != 9:
        raise AssertionError("expected 9 middle stories, got %d" % len(MIDDLE))
    col_bottoms = []
    for ci in range(3):
        cy = y
        for si in range(3):
            icon, kicker, headline, deck = MIDDLE[ci * 3 + si]
            cy = story_block(draw, COL_X[ci], cy, COL_W, icon, kicker,
                             headline, deck)
            cy += 1
        col_bottoms.append(cy)
    mid_bottom = max(col_bottoms)
    if mid_bottom > 730:
        raise AssertionError("middle section too tall: bottom %d" % mid_bottom)

    # --- one-line grid: three columns, nine rows -------------------------
    y = section_head(draw, mid_bottom + 3, "THE DAY IN LINES")
    line_f = _font(F_BODY, 10)
    tag_f = _font(F_HEAD, 10)
    row_h = 22
    for ri in range(9):
        for ci in range(3):
            tag, line = LINES[ri * 3 + ci]
            x = COL_X[ci]
            draw.rectangle([x, y + 3, x + 7, y + 10], fill=RED)
            tag_w = draw.textlength(tag + "  ", font=tag_f)
            draw.text((x + 12, y), tag, font=tag_f, fill=RED_DARK)
            wrapped = wrap_text(draw, line, line_f, COL_W - 12 - tag_w)
            if len(wrapped) > 2:
                raise AssertionError("line item overflows: %r -> %d lines"
                                     % (line, len(wrapped)))
            ly = y
            for wline in wrapped:
                draw.text((x + 12 + tag_w, ly), wline, font=line_f, fill=INK)
                ly += 11
        y += row_h
    lines_bottom = y
    if lines_bottom > 948:
        raise AssertionError("lines section too tall: bottom %d" % lines_bottom)

    # --- sport strip: charcoal band --------------------------------------
    band_y = lines_bottom + 4
    draw.rectangle([MARGIN, band_y, W - MARGIN, band_y + 28], fill=INK)
    sport_f = _font(F_MED, 11)
    for ci, item in enumerate(SPORT):
        wrapped = wrap_text(draw, item, sport_f, COL_W - 8)
        if len(wrapped) > 2:
            raise AssertionError("sport item overflows: %r" % item)
        sy = band_y + 3
        for wline in wrapped:
            draw.text((COL_X[ci], sy), wline, font=sport_f, fill=CREAM)
            sy += 12

    # --- footer ----------------------------------------------------------
    foot_f = _font(F_BODY, 10)
    foot_lines = wrap_text(draw, FOOTER, foot_f, W - 2 * MARGIN)
    if len(foot_lines) > 1:
        raise AssertionError("footer too long: %d lines" % len(foot_lines))
    fy = band_y + 32
    fw = draw.textlength(foot_lines[0], font=foot_f)
    draw.text(((W - fw) / 2, fy), foot_lines[0], font=foot_f, fill=INK_SOFT)
    page_bottom = fy + 12
    if page_bottom > H - 4:
        raise AssertionError("page bottom out of bounds: %d" % page_bottom)

    img.save(out_path, "PNG")
    size = os.path.getsize(out_path)
    digest = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print("rendered %s" % out_path)
    print("stories: lead 1 + middle %d + lines %d + sport %d = %d"
          % (len(MIDDLE), len(LINES), len(SPORT), story_total))
    print("sections: lead bottom %d, middle bottom %d, lines bottom %d, "
          "sport band %d-%d, page bottom %d"
          % (lead_bottom, mid_bottom, lines_bottom, band_y, band_y + 28,
             page_bottom))
    print("size: %d bytes (limit 1048576), sha256: %s" % (size, digest))
    if size > 1048576:
        raise AssertionError("entry.png exceeds 1 MiB")
    return story_total, size, digest


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(target)
