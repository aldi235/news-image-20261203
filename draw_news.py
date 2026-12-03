#!/usr/bin/env python3
"""Render entry.png: world news of Thursday 3 December 2026 in one image.

Early edition built on the morning of 3 Dec 2026 (UTC). Every story is
either reported on 3 Dec 2026 or scheduled to happen on 3 Dec 2026
(worded as "today / due / opens"); each carries its source tag.
"""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = H = 1024
PAPER = (247, 243, 234)
INK = (20, 33, 61)
NAVY = (13, 27, 56)
MUTED = (92, 98, 110)
GOLD = (232, 178, 60)
CARD = (255, 253, 247)
LINE = (214, 207, 190)

REGIONS = [
    ("ASIA", (198, 40, 40), [
        ("India upper house votes today on delimitation + women's reservation",
         "33% women's seats proposed", "Daily Jagran"),
        ("Kim Jong Un expected home today, ending Beijing state visit",
         "First such state visit in 44 years", "AEI / Yonhap"),
        ("New Asia Forum opens in Bali today, Prabowo hosts",
         "Aims at up to $30bn commitments", "IndonesiaNow"),
        ("China November services PMI due 01:45 UTC today",
         "RatingDog services survey", "GO Markets"),
        ("Philippine coast guard defends West Philippine Sea transparency",
         "Rebuts Chinese academic's video", "Philippines News"),
        ("Thailand celebrates UNESCO listing of national costume",
         "Traditional dress celebrations", "News Thai"),
    ]),
    ("EUROPE", (25, 90, 170), [
        ("NATO allies call for stronger security after Russian actions",
         "Security across NATO territory", "Agence Europe"),
        ("EU home-affairs ministers meet in Brussels today",
         "Migration, Schengen, Russian visas", "Agence Europe"),
        ("EU competitiveness council debates procurement reform",
         "Simpler rules, help for SMEs", "EuropeSays"),
        ("Commission revises EU energy-security framework",
         "Grid rules also agreed", "Agence Europe"),
        ("Education ministers open Podgorica meeting today",
         "Teaching + academic freedom", "Council of Europe"),
        ("Trafalgar Square tree lights switch on at 18:00",
         "London + Oslo mayors lead", "Westminster Council"),
    ]),
    ("NORTH AMERICA", (20, 130, 110), [
        ("Nvidia chief Jensen Huang faces public Senate hearing",
         "15:00 UTC today", "Semafor"),
        ("Canada limits debate on major-projects bill C-39",
         "More study was demanded", "Canada Issue"),
        ("Canada export-control cyberattack hit 4,600 people",
         "125,000 documents affected", "Canada Issue"),
        ("SpaceX NROL-132 launch window opens at Vandenberg",
         "Falcon 9, 20:16 UTC", "The Space Road"),
        ("Fort Hood firing-squad execution scheduled today",
         "Stay sought by Hasan", "NBC News reports"),
        ("Rams host Chiefs in Thursday-night NFL at SoFi",
         "Week 13, Inglewood", "Sportradar"),
    ]),
    ("LATIN AMERICA", (230, 120, 20), [
        ("Mercosur summit opens in Montevideo today",
         "69th summit, 3-4 Dec", "MercoPress"),
        ("Lula pushes joint Mercosur trade talks",
         "Solo deals by neighbours", "EFE / MercoPress"),
        ("Brazil rules out Lula-Milei bilateral at summit",
         "Ties remain downgraded", "Particle"),
        ("Mercosur courts Caribbean and Central America",
         "Panama deal aimed 2027", "Particle"),
        ("Chile women face USA U23 in friendly today",
         "Thursday friendly", "Rotascore"),
        ("Guadalajara 50 Best week hosts chef nights tonight",
         "Trescha + Celele tonight", "Visit Jalisco"),
    ]),
    ("AFRICA", (140, 90, 20), [
        ("Gambia campaigning ends today ahead of Saturday vote",
         "Barrow seeks third term", "Reuters via EuropeSays"),
        ("Bank of Botswana rate decision due today",
         "Last 2026 policy meeting", "EuropeSays"),
        ("South Africa Q3 current-account data due today",
         "Balance-of-payments data", "SARB via EuropeSays"),
        ("EU and EIB mobilise \u20ac433m for African telecoms",
         "Telecom support package", "Agence Europe"),
        ("EU grants Tanzania \u20ac100,000 for flood preparedness",
         "Heavy-rain flood aid", "Agence Europe"),
        ("Nairobi migrant-children protection meeting closes",
         "IGAD/EAC stocktake ends", "IGAD"),
    ]),
    ("MIDDLE EAST", (150, 40, 120), [
        ("Aid group: 23 Gaza children dead in two months",
         "Major storm approaching", "Arab News"),
        ("Hezbollah supporters block Beirut roads, day two",
         "Clashes over prosecutions", "Arab News"),
        ("Syrian embassy reopens in Ankara after 15 years",
         "Diplomatic return", "Arab News"),
        ("Saudi Arabia vows firm response to Houthi attacks",
         "UN 'terrorist' label urged", "Arab News"),
        ("Iraq prime minister and Iran president discuss stability",
         "Reported by Baghdad", "Reuters"),
        ("ECO summit opens in Tehran today",
         "Meets 3-4 Dec", "Iran Wire"),
    ]),
    ("OCEANIA", (0, 140, 170), [
        ("Australia Q3 GDP growth slows to 1.9%",
         "Misses expectations", "Australia Issue"),
        ("Sydney heatwave peaks this afternoon",
         "Heat into weekend", "Sydney Morning Herald"),
        ("NSW police blitz as Bondi memorial services begin",
         "Anniversary security", "The West"),
        ("NZ gas decline could cost $2bn and 10,000 jobs",
         "Warning for 2035", "New Zealand News"),
        ("Australia v NZ U15 women seeding game in Auckland",
         "Oceania Cup clash", "FIBA"),
        ("Lyon returns for NSW v Western Australia at SCG",
         "After Test omission", "CricXtra"),
    ]),
]

LEADS = [
    ("INDIA VOTES TODAY", "Upper house decides delimitation + 33% women's reservation bills",
     "Daily Jagran \u00b7 3 Dec", (198, 40, 40)),
    ("GAZA STORM WARNING", "Aid group: 23 children dead in 2 months as major storm nears",
     "Arab News \u00b7 3 Dec", (150, 40, 120)),
    ("EUROPA CLIPPER 20:14 UTC", "NASA craft slingshots past Earth, ~3,200 km up, bound for Jupiter",
     "NASA / SciTechDaily \u00b7 3 Dec", (25, 90, 170)),
    ("MERCOSUR SUMMIT", "Lula and Milei in Montevideo as bloc argues over solo trade deals",
     "MercoPress \u00b7 3 Dec", (230, 120, 20)),
]

TIMELINE = [
    ("01:45", "China PMI due"),
    ("08:10", "WBBL Challenger"),
    ("11:30", "Wildlife Photo entries close"),
    ("15:00", "Huang Senate hearing"),
    ("18:00", "Trafalgar lights"),
    ("20:14", "Europa Clipper flyby"),
    ("ALL DAY", "Disability Day: CRPD at 20"),
]


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_globe(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(120, 170, 230), width=2)
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        d.ellipse([cx - r * (1 - abs(k)) - 1, cy - r, cx + r * (1 - abs(k)) + 1, cy + r],
                  outline=(70, 110, 170), width=1)
    for k in (-0.55, 0.0, 0.55):
        y = cy + r * k
        half = r * (1 - k * k) ** 0.5
        d.line([cx - half, y, cx + half, y], fill=(70, 110, 170), width=1)
    # dotted continent hints + story pins
    pins = [(-0.55, -0.35), (-0.35, 0.35), (0.05, -0.45), (0.18, 0.15),
            (0.55, -0.3), (0.62, 0.45), (0.35, -0.05)]
    for px, py in pins:
        x, y = cx + px * r, cy + py * r
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=GOLD)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 112], fill=NAVY)
    d.rectangle([0, 112, W, 117], fill=GOLD)
    d.text((26, 14), "3 DECEMBER 2026", font=font(52, True), fill=(255, 255, 255))
    d.text((28, 74), "WORLD NEWS IN ONE IMAGE  \u00b7  Thursday  \u00b7  early edition",
           font=font(19, True), fill=GOLD)
    d.text((700, 78), "43 stories \u00b7 7 regions", font=font(15, True), fill=(200, 215, 240))
    draw_globe(d, 935, 56, 44)

    # Lead cards
    y0, card_h, gap, x0 = 128, 112, 10, 18
    card_w = (W - 2 * x0 - 3 * gap) // 4
    for i, (kicker, head, src, color) in enumerate(LEADS):
        x = x0 + i * (card_w + gap)
        d.rounded_rectangle([x, y0, x + card_w, y0 + card_h], 8, fill=CARD, outline=LINE)
        d.rectangle([x, y0, x + card_w, y0 + 7], fill=color)
        d.text((x + 10, y0 + 13), kicker, font=font(13, True), fill=color)
        ly = y0 + 36
        for line in wrap(d, head, font(15, True), card_w - 20)[:3]:
            d.text((x + 10, ly), line, font=font(15, True), fill=INK)
            ly += 19
        d.text((x + 10, y0 + card_h - 20), src, font=font(11), fill=MUTED)

    # UTC timeline strip
    ty = 252
    d.rounded_rectangle([18, ty, W - 18, ty + 44], 8, fill=INK)
    d.text((30, ty + 13), "TODAY (UTC)", font=font(13, True), fill=GOLD)
    tx = 138
    for when, what in TIMELINE:
        label = f"{when} {what}"
        d.text((tx, ty + 6), when, font=font(12, True), fill=(255, 255, 255))
        for j, line in enumerate(wrap(d, what, font(10), 104)[:2]):
            d.text((tx, ty + 22 + j * 11), line, font=font(10), fill=(200, 215, 240))
        tx += 124
        if when != TIMELINE[-1][0]:
            d.line([tx - 8, ty + 8, tx - 8, ty + 36], fill=(70, 90, 130), width=1)

    # Region stories flow column-major: 42 stories, 14 per column,
    # with a coloured region header whenever the region changes.
    flat = [(name, color, head, sub, src)
            for name, color, stories in REGIONS
            for head, sub, src in stories]
    assert len(flat) == 42, len(flat)
    col_x = [18, 352, 686]
    col_w = 320
    top = 302
    per_col = 14
    for ci in range(3):
        y = top
        last_region = None
        for name, color, head, sub, src in flat[ci * per_col:(ci + 1) * per_col]:
            if name != last_region:
                d.rectangle([col_x[ci], y, col_x[ci] + col_w, y + 23], fill=color)
                d.text((col_x[ci] + 9, y + 4), name, font=font(14, True),
                       fill=(255, 255, 255))
                d.text((col_x[ci] + col_w - 50, y + 5), "3 DEC", font=font(11, True),
                       fill=(255, 255, 255))
                y += 27
                last_region = name
            d.ellipse([col_x[ci] + 2, y + 4, col_x[ci] + 9, y + 11], fill=color)
            lines = wrap(d, head, font(12, True), col_w - 18)[:2]
            for line in lines:
                d.text((col_x[ci] + 15, y), line, font=font(12, True), fill=INK)
                y += 14
            if len(lines) == 1:
                y += 14
            meta = f"{src} \u00b7 3 Dec \u2014 {sub}"
            while d.textlength(meta, font=font(10)) > col_w - 18 and len(meta) > 10:
                meta = meta[:-2].rstrip() + "\u2026"
            d.text((col_x[ci] + 15, y), meta, font=font(10), fill=MUTED)
            y += 15
        print(f"column {ci} ends at y={y}")

    d.text((18, H - 24), "Early edition: stories reported on, or scheduled for, Thursday 3 December 2026. "
                         "Scheduled items worded as due/opens/today.",
           font=font(10), fill=MUTED)
    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
