#!/usr/bin/env python3
"""Draw the 29 November 2026 news poster (1024x1024, PNG).

Build-time renderer for the make.fun news-image-20261129 entry.
Run: python3 draw_poster.py [output_path]
Writes a deterministic PNG: no timestamps, no randomness.
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = sys.argv[1] if len(sys.argv) > 1 else "entry.png"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"

PAPER = (246, 241, 231)
NAVY = (18, 38, 63)
NAVY_LIGHT = (201, 212, 227)
INK = (24, 28, 34)
MUTED = (90, 96, 104)
RULE = (216, 208, 189)
WHITE = (255, 255, 255)
BLUE = (29, 78, 216)
RED = (185, 28, 28)
GREEN = (21, 128, 61)
AMBER = (180, 83, 9)
SLATE = (71, 85, 105)

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    """Word-wrap text to fit max_w; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text, cap at max_lines, ellipsis on the last line if cut."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and draw.textlength(last + "...", font=fnt) > max_w:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[-1] = last + "..."
    return lines

def one_line(draw, text, fnt, max_w):
    """Single line, truncated with ellipsis if it does not fit."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    t = text
    while t and draw.textlength(t + "...", font=fnt) > max_w:
        t = t.rsplit(" ", 1)[0] if " " in t else t[:-1]
    return t + "..."

# ---------------------------------------------------------------- stories
FEATURES = [
    {
        "tag": "POLITICS", "color": BLUE,
        "headline": "Spain votes in a snap election",
        "caption": "Spaniards cast ballots in a general election called early - the day's biggest vote.",
        "icon": "ballot",
    },
    {
        "tag": "MIDDLE EAST", "color": BLUE,
        "headline": "Pakistan sends troops to Saudi Arabia",
        "caption": "Islamabad deploys forces under the new Saudi-Pakistan defence pact, a first.",
        "icon": "shield",
    },
    {
        "tag": "SPORT", "color": GREEN,
        "headline": "Antonelli wins the Qatar Grand Prix",
        "caption": "The new champion leads a Mercedes one-two; debris wrecks pole-sitter Russell's race.",
        "icon": "flag",
    },
]

# (number, category colour, headline, caption)
GRID = [
    (RED, "Houthis claim missile aimed at Jeddah",
     "Yemeni rebels say they fired on the Saudi port city."),
    (RED, "Sunday strikes kill at least six",
     "Five dead in Ukraine, one in Belgorod; Moscow says it downed 1,017 drones."),
    (BLUE, "Zelenskyy open to a ceasefire on current lines",
     "In an interview aired Sunday, he rejects a US deal that 'makes Ukraine pay'."),
    (BLUE, "Israel backs a Gaza stabilisation force",
     "Jerusalem signals support for a post-war force to secure Gaza."),
    (BLUE, "Netanyahu unity talks fizzle",
     "Efforts to bring Eisenkot into a unity government stall."),
    (AMBER, "MSF pressed on accountability",
     "The medical charity faces new scrutiny of its work in conflict zones."),
    (RED, "Myanmar airstrike toll climbs",
     "More dead reported after the junta's strikes in Kayah state."),
    (AMBER, "Iran's rial hits a record low",
     "The currency slides to another milestone as economic pressure mounts."),
    (SLATE, "SpaceX denies Starlink cutoff",
     "SpaceX and the Pentagon call a report of a Ukraine cutoff 'patently false'."),
    (BLUE, "Swiss vote in national referendums",
     "Voters decide a slate of questions in Sunday ballots."),
    (AMBER, "Migrant boat reaches Crete",
     "A new boat of migrants lands on the Greek island."),
    (BLUE, "Libya recalls its ambassador",
     "Tripoli pulls its envoy for consultations after the Benghazi port attack."),
    (RED, "Gunmen ambush coal miners in Pakistan",
     "Miners attacked in a restive province; casualties reported Sunday."),
    (AMBER, "Kenya conservancy chief arrested",
     "Ol Pejeta CEO held after police find tusks, guns and a lion skin."),
    (AMBER, "Beach Boys co-founder Mike Love dies",
     "Announced Sunday; the singer died on Saturday."),
    (BLUE, "Congress returns to a funding deadline",
     "Lawmakers are back Monday facing a Dec 11 deadline to fund the government."),
    (AMBER, "Thanksgiving travel peaks",
     "Airports and roads pack out as the holiday weekend ends."),
    (GREEN, "Dunne wins the F2 feature in Qatar",
     "The Irish driver leads the title race by six points into the finale."),
    (GREEN, "Raiders edge Browns 16-13 on Sunday night",
     "Matt Gay's 43-yard field goal seals it; ten Sunday finals in all."),
    (GREEN, "Arsenal 2-2 Man City in the big one",
     "City held at the Emirates; seven European matches on Sunday."),
    (GREEN, "Warriors hold off Clippers 105-103",
     "Ten NBA finals Sunday; Dosunmu scores 34 as the Wolves rout the Kings."),
    (GREEN, "Canada beats Argentina in FIBA play",
     "Canada tops Argentina in Sunday's international basketball."),
    (AMBER, "Aftershocks rattle Southern California",
     "More tremors follow the week's quake in the region."),
    (AMBER, "Truck driver extradited to Wyoming",
     "He faces homicide charges over the 2025 tunnel pileup that killed three."),
    (BLUE, "Israel seeks death penalty in first such case",
     "Prosecutors move to indict the accused killer of Netanel Shukrun."),
    (GREEN, "Bournemouth's win streak hits 11",
     "Cherries beat Fulham 2-1 at Craven Cottage; Kluivert nets the winner."),
    (GREEN, "Newcastle end Brighton's home run",
     "Barnes' early penalty earns a 1-0 win at the Amex."),
]

# ---------------------------------------------------------------- drawing
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# Masthead
d.rectangle([0, 0, W, 88], fill=NAVY)
d.text((20, 22), "THE WORLD IN ONE DAY", font=font(BOLD, 38), fill=WHITE)
date_txt = "SUNDAY, 29 NOVEMBER 2026"
d.text((W - 20 - d.textlength(date_txt, font=font(BOLD, 19)), 20),
       date_txt, font=font(BOLD, 19), fill=WHITE)
sub_txt = "30 STORIES  ·  ONE DAY"
d.text((W - 20 - d.textlength(sub_txt, font=font(BOLD, 12)), 48),
       sub_txt, font=font(BOLD, 12), fill=NAVY_LIGHT)

def draw_ballot(cx, cy, s):
    # small ballot box with a check mark above it
    d.rectangle([cx - 10, cy + 2, cx + 10, cy + 13], fill=WHITE, outline=NAVY, width=2)
    d.rectangle([cx - 5, cy + 2, cx + 5, cy + 5], fill=NAVY)
    d.line([cx - 8, cy - 2, cx - 2, cy + 3, cx + 10, cy - 9], fill=NAVY, width=3)

def draw_shield(cx, cy, s):
    pts = [(cx, cy - 14), (cx + 11, cy - 8), (cx + 11, cy + 3),
           (cx, cy + 14), (cx - 11, cy + 3), (cx - 11, cy - 8)]
    d.polygon(pts, fill=BLUE, outline=NAVY)
    import math
    star = []
    for k in range(10):
        r = 7 if k % 2 == 0 else 3
        a = -math.pi / 2 + k * math.pi / 5
        star.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(star, fill=WHITE)

def draw_flag(cx, cy, s):
    # checkered flag on a pole
    d.line([cx - 12, cy - 11, cx - 12, cy + 13], fill=NAVY, width=3)
    cell = 6
    for r in range(3):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([cx - 9 + c * cell, cy - 11 + r * cell,
                             cx - 9 + (c + 1) * cell, cy - 11 + (r + 1) * cell],
                            fill=INK)
    d.rectangle([cx - 9, cy - 11, cx - 9 + 4 * cell, cy - 11 + 3 * cell],
                outline=NAVY, width=1)

ICONS = {"ballot": draw_ballot, "shield": draw_shield, "flag": draw_flag}

# Feature row
FX = [14, 350, 686]
FW = [325, 325, 324]
FY, FH = 100, 220
for i, feat in enumerate(FEATURES):
    x, y, w = FX[i], FY, FW[i]
    d.rectangle([x, y, x + w, y + FH], fill=WHITE, outline=RULE, width=1)
    d.rectangle([x, y, x + w, y + 6], fill=feat["color"])
    d.text((x + 14, y + 16), feat["tag"], font=font(BOLD, 13), fill=feat["color"])
    ICONS[feat["icon"]](x + w - 30, y + 28, 30)
    head_lines = fit_lines(d, feat["headline"], font(BOLD, 22), w - 28, 3)
    hy = y + 52
    for ln in head_lines:
        d.text((x + 14, hy), ln, font=font(BOLD, 22), fill=INK)
        hy += 27
    cap_lines = fit_lines(d, feat["caption"], font(REG, 14), w - 28, 3)
    cy = y + 140
    for ln in cap_lines:
        d.text((x + 14, cy), ln, font=font(REG, 14), fill=MUTED)
        cy += 18

# Grid: 3 columns x 9 rows
GY, GH = 332, 650
ROW_H = GH // 9
for idx, (color, headline, caption) in enumerate(GRID):
    col, row = idx % 3, idx // 3
    x, y = FX[col], GY + row * ROW_H
    w = FW[col]
    if row > 0:
        d.line([x, y, x + w, y], fill=RULE, width=1)
    # number badge
    bx, by = x + 2, y + 10
    d.ellipse([bx, by, bx + 26, by + 26], fill=color)
    num = str(idx + 1)
    nw = d.textlength(num, font=font(BOLD, 13))
    d.text((bx + 13 - nw / 2, by + 5), num, font=font(BOLD, 13), fill=WHITE)
    tx = x + 36
    tw = w - 36 - 4
    head_lines = fit_lines(d, headline, font(BOLD, 14), tw, 2)
    hy = y + 7
    for ln in head_lines:
        d.text((tx, hy), ln, font=font(BOLD, 14), fill=INK)
        hy += 17
    cap_lines = fit_lines(d, caption, font(REG, 11), tw, 2)
    cy = hy + 4
    for ln in cap_lines:
        d.text((tx, cy), ln, font=font(REG, 11), fill=MUTED)
        cy += 13

# Footer
d.rectangle([0, 994, W, H], fill=NAVY)
foot = "Every story above happened or was first reported on 29 November 2026  ·  make.fun"
fw = d.textlength(foot, font=font(REG, 13))
d.text(((W - fw) / 2, 1003), foot, font=font(REG, 13), fill=NAVY_LIGHT)

img.save(OUT, "PNG", optimize=True)
print("wrote", OUT)
