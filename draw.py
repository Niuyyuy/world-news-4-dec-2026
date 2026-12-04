#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page as a 1024x1024 PNG.

Every item below happened, or was first reported, on Friday 4 December
2026 in some time zone. The page is a newspaper front: masthead with a
drawn globe, a top-of-the-day block, seven region sections and a markets
strip. Rendering is fully deterministic.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
OUTFILE = "entry.png"

INK = (20, 20, 20)
PAPER = (247, 243, 232)
RULE = (118, 108, 92)
MUTED = (94, 88, 76)
CRIMSON = (158, 27, 27)
NAVY = (29, 58, 110)
TEAL = (14, 107, 92)
OCHRE = (154, 98, 0)
PLUM = (109, 42, 94)
LEAF = (34, 107, 51)
SLATE = (60, 74, 90)
CREAM = (238, 231, 214)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def split_lines(canvas, text, face, max_w):
    """Break text into lines no wider than max_w, keeping words whole."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if canvas.textlength(trial, font=face) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def capped_lines(canvas, text, face, max_w, limit):
    """Wrap text to at most `limit` lines, trimming the last with ellipsis."""
    lines = split_lines(canvas, text, face, max_w)
    if len(lines) <= limit:
        return lines
    kept = lines[:limit]
    tail = kept[-1]
    while tail and canvas.textlength(tail + " …", font=face) > max_w:
        tail = tail.rsplit(" ", 1)[0] if " " in tail else tail[:-1]
    kept[-1] = (tail + " …").strip()
    return kept


# (headline, deck) -- the day's biggest stories, first reported 4 Dec 2026.
TOP = [
    ("KYIV MOURNS AFTER THREE DAYS OF STRIKES",
     "Three days of strikes kill 13+ in Kyiv, four in the Obolon mall."),
    ("GONZÁLEZ RETURNS TO VENEZUELA",
     "Exiled leader lands after two years in Spain."),
    ("GERMANY SUMMONS RUSSIAN ENVOY",
     "Drone blast at its Kyiv embassy; more IRIS-T pledged."),
    ("RUBIO: MOSCOW NOT SERIOUS ON PEACE",
     "US secretary tells NATO allies Russia is not serious."),
]

SECTIONS = [
    ("EUROPE", NAVY, [
        ("LAVROV: LEAKED CALL “AUTHENTIC”",
         "Moscow vouches for the tape; allies call it fake."),
        ("RUSSIA SUMMONS UK, FRENCH ENVOYS",
         "Moscow protests over the disputed transcript."),
        ("EU SPLIT ON €70BN MORE FOR UKRAINE",
         "November summit fails to agree extra funds."),
        ("EU CUTS ASYLUM RELOCATION PLEDGES",
         "States agree 30,000 relocations or €600m for 2027."),
        ("EU COMMISSION HIT BY OUTAGE",
         "Thousands of staff locked out; cyberattack probed."),
        ("SERBIA RULING PARTY BOYCOTTS VOTE",
         "Vučić’s party pulls out of the 27 Dec race."),
        ("ITALY GENERAL STRIKE HALTS RAIL",
         "Rail, transit and schools stop in a walkout."),
        ("GAIA MAPS MILKY WAY IN DETAIL",
         "Sharpest map yet; 23 dormant black holes found."),
    ]),
    ("MIDDLE EAST", CRIMSON, [
        ("GAZA FLOODS SWAMP TENTS, WARDS",
         "Storm floods 22,500 tents; a boy, five, drowns."),
        ("500 TROOPS FOR GAZA IN 60 DAYS",
         "US general outlines a force deployment to Gaza."),
        ("ISRAEL BACKS LIMITED FORCE FOR GAZA",
         "Jerusalem approves a limited deployment."),
        ("ISRAEL RAZES SIX SETTLER OUTPOSTS",
         "Demolitions hit unauthorised outposts."),
        ("IRAN CLAIMS MORE TANKERS HIT MINES",
         "IRGC claims a tanker hit a mine; unverified."),
        ("GULF SHIPPING ATTACKS SURGE",
         "Strikes near Oman’s Musandam Peninsula surge."),
        ("UN: ISRAEL CRIMES IN LEBANON",
         "Report finds likely crimes against humanity."),
        ("HOUTHI DEBRIS HITS RIYADH TOWER",
         "Saudi Arabia says debris hit an office tower."),
    ]),
]

SECTIONS += [
    ("ASIA-PACIFIC", TEAL, [
        ("KIM WRAPS FIRST STATE VISIT TO CHINA",
         "Tours Tianjin, heads home by armoured train."),
        ("XI PLEDGES CLOSER TIES WITH PYONGYANG",
         "Beijing promises deeper political relations."),
        ("GUKESH TRAILS 5–3 AS GAME 9 STARTS",
         "Champion needs 4½ from six games in Geneva."),
        ("SYDNEY HEATWAVE TOPS 40°C",
         "Extreme heat bakes western Sydney past 40°."),
        ("MONASH IVF HACKED",
         "Patient data stolen in a cyberattack."),
        ("SEOUL SHARES JUMP ON CHIP GAINS",
         "Korean stocks open sharply higher on chips."),
        ("S. KOREA FINES FIVE FOREIGN AIRLINES",
         "Seoul’s regulator fines five foreign carriers."),
        ("NZ TO CHAIR UAE CPTPP TALKS",
         "New Zealand tapped to chair UAE trade talks."),
    ]),
    ("SOUTH ASIA", OCHRE, [
        ("RBI HIKES RATES 50 BPS TO 6%",
         "Surprise jumbo hike; inflation at 6.09%; 5–1 vote."),
        ("MODI HAILS WOMEN’S QUOTA PASSAGE",
         "Rajya Sabha clears bills 177–65; 33% quota for 2029."),
        ("INDIA GROWTH FASTEST IN FIVE MONTHS",
         "Composite PMI hits 56.6 as services expand."),
        ("INDIAN BOXERS REACH WORLD CUP FINALS",
         "Four Indian boxers reach title bouts in Tashkent."),
        ("ATIQA MIR WINS FIA RISING STARS HONOUR",
         "First Asian to take the junior Girls on Track award."),
        ("SENSEX TURNS GREEN AFTER HIKE",
         "Nifty and Sensex rise 0.3% after the hike."),
    ]),
    ("AFRICA", LEAF, [
        ("UN SEEKS $2.8BN TO FIGHT HUNGER",
         "Guterres appeals as famine risk grows in the Horn."),
        ("15.4M IN SUDAN NEED SHELTER, UN SAYS",
         "Refugee agency warns of a deepening crisis."),
        ("UN CONDEMNS DARFUR DRONE STRIKE",
         "UN condemns a drone strike on an aid house."),
        ("BOKO HARAM ATTACK KILLS NINE",
         "Nine travellers killed in an attack in Nigeria."),
        ("MIGRANT BOAT CAPSIZES OFF MAURITANIA",
         "A boat carrying migrants goes down off the coast."),
        ("KENYA COURT CLEARS POLL CHIEF CASE",
         "High Court lets the IEBC chairperson case proceed."),
        ("EGYPT FOILS DRUG AND ARMS SMUGGLING",
         "Border guards stop two drug and weapons attempts."),
        ("CEUTA CAMP CLOSURES INTENSIFY",
         "Spain steps up camp closures and returns."),
    ]),
    ("THE AMERICAS", PLUM, [
        ("HUANG GRILLED IN US SENATE",
         "Nvidia chief grilled on chips reaching China."),
        ("TRUMP SIGNS PERMITTING OVERHAUL",
         "Signs the bill; promotes Keystone XL."),
        ("TRUMP ISSUES 63 PARDONS",
         "63 pardons and commutations signed Thursday."),
        ("AL GREEN FILES IMPEACHMENT ARTICLES",
         "Texas Democrat moves against Trump over Iran."),
        ("KUSHNER SUES OVER BOOK CLAIMS",
         "Sues the author and Simon & Schuster."),
        ("BOLTON FACES SENTENCING TODAY",
         "Ex-NSA chief John Bolton is sentenced Friday."),
        ("SUPREME COURT WEIGHS AR-15 BAN",
         "Justices wrestle with a state assault-weapons ban."),
        ("FORD RECALLS 704,152 SUVS",
         "Toxic fumes may enter cabins; two deaths linked."),
        ("QUÉBEC TABLES EVICTION BILL",
         "Québec solidaire tables its own eviction bill."),
    ]),
]

MARKETS = ("MARKETS & TECH", SLATE, [
    ("BITCOIN SINKS BELOW $51,000",
     "Lowest since Aug 2024; down 12% as quantum fears trigger "
     "$1.73bn in liquidations."),
    ("TECH GIANTS URGE POST-QUANTUM SWITCH",
     "Apple, Google, Microsoft and others urge a quantum-safe switch."),
    ("BRENT FALLS TO $92.94",
     "Down $2.39 as inventories rise and record US output outweighs "
     "Gulf risks."),
    ("META EYES GOOGLE’S AI CHIPS",
     "Reports say Meta is moving closer to renting Google’s AI hardware."),
    ("DOORDASH BREACH EXPOSES CUSTOMER DATA",
     "AI-assisted intrusion exposed contact and delivery data."),
    ("TRUMP TOKEN CRASHES TO ONE CENT",
     "The president’s token collapses to a cent."),
    ("FALCON 9 TO FLY RADAR SATELLITE",
     "SpaceX launch due Friday."),
    ("ROUBLE HITS NEW LOW",
     "Russia’s currency slides to a fresh low."),
])

TOTAL_STORIES = 4 + sum(len(s[2]) for s in SECTIONS) + len(MARKETS[2])


def paint_globe(canvas, cx, cy, radius):
    """A small line-drawn globe for the masthead: circle, meridians, dots."""
    canvas.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                   outline=CREAM, width=2)
    canvas.ellipse([cx - radius // 3, cy - radius, cx + radius // 3,
                    cy + radius], outline=CREAM, width=1)
    canvas.line([cx - radius, cy, cx + radius, cy], fill=CREAM, width=1)
    canvas.line([cx, cy - radius, cx, cy + radius], fill=CREAM, width=1)
    canvas.ellipse([cx - radius + 8, cy - radius + 6, cx - radius + 14,
                    cy - radius + 12], fill=CRIMSON)
    canvas.ellipse([cx + 6, cy + radius - 16, cx + 12, cy + radius - 10],
                   fill=CREAM)


def paint_masthead(canvas):
    canvas.rectangle([0, 0, PAGE_W, 88], fill=INK)
    canvas.rectangle([0, 88, PAGE_W, 92], fill=CRIMSON)
    title = load_font(SERIF, 38)
    canvas.text((24, 8), "THE WORLD IN ONE DAY", font=title, fill=PAPER)
    canvas.text((24, 62), "FRIDAY, 4 DECEMBER 2026  •  ONE DAY, ONE PAGE",
                font=load_font(SANS_BOLD, 14), fill=(212, 203, 183))
    paint_globe(canvas, 950, 44, 26)
    canvas.text((900, 14), "%d STORIES" % TOTAL_STORIES,
                font=load_font(SANS_BOLD, 21), fill=PAPER, anchor="ra")
    canvas.text((900, 44), "8 SECTIONS  •  ALL FIRST REPORTED TODAY",
                font=load_font(SANS_BOLD, 12), fill=(212, 203, 183),
                anchor="ra")


def paint_top(canvas):
    x0, y0, x1, y1 = 20, 96, PAGE_W - 20, 206
    canvas.rectangle([x0, y0, x1, y1], outline=RULE, width=1)
    canvas.rectangle([x0, y0, x1, y0 + 26], fill=CRIMSON)
    canvas.text((x0 + 10, y0 + 4), "TOP OF THE DAY — UKRAINE, VENEZUELA, WASHINGTON",
                font=load_font(SANS_BOLD, 13), fill=PAPER)
    head, deck = TOP[0]
    hx, hw = x0 + 12, 580
    yy = y0 + 34
    for line in capped_lines(canvas, head, load_font(SANS_BOLD, 26), hw, 2):
        canvas.text((hx, yy), line, font=load_font(SANS_BOLD, 26), fill=INK)
        yy += 30
    for line in capped_lines(canvas, deck, load_font(SANS, 13), hw, 2):
        canvas.text((hx, yy), line, font=load_font(SANS, 13), fill=MUTED)
        yy += 17
    rx = x0 + 616
    canvas.line([rx - 10, y0 + 32, rx - 10, y1 - 8], fill=RULE, width=1)
    yy = y0 + 34
    for head, deck in TOP[1:]:
        for line in capped_lines(canvas, head, load_font(SANS_BOLD, 12),
                                 x1 - rx - 8, 1):
            canvas.text((rx, yy), line, font=load_font(SANS_BOLD, 12),
                        fill=INK)
            yy += 13
        for line in capped_lines(canvas, deck, load_font(SANS, 11),
                                 x1 - rx - 8, 1):
            canvas.text((rx, yy), line, font=load_font(SANS, 11), fill=MUTED)
            yy += 13
        yy += 2


def paint_section(canvas, x, y, w, h, name, colour, stories):
    canvas.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    canvas.rectangle([x, y, x + w, y + 26], fill=colour)
    canvas.text((x + 8, y + 4), name, font=load_font(SANS_BOLD, 14),
                fill=PAPER)
    canvas.text((x + w - 8, y + 5), "4 DEC", font=load_font(SANS_BOLD, 11),
                fill=CREAM, anchor="ra")
    yy = y + 34
    for head, deck in stories:
        for line in capped_lines(canvas, head, load_font(SANS_BOLD, 12),
                                 w - 16, 1):
            canvas.text((x + 8, yy), line, font=load_font(SANS_BOLD, 12),
                        fill=INK)
            yy += 13
        for line in capped_lines(canvas, deck, load_font(SANS, 11),
                                 w - 16, 1):
            canvas.text((x + 8, yy), line, font=load_font(SANS, 11),
                        fill=MUTED)
            yy += 13
        yy += 3


def paint_markets(canvas, y):
    name, colour, stories = MARKETS
    x0, x1 = 20, PAGE_W - 20
    h = 150
    canvas.rectangle([x0, y, x1, y + h], outline=RULE, width=1)
    canvas.rectangle([x0, y, x1, y + 26], fill=colour)
    canvas.text((x0 + 8, y + 4), name, font=load_font(SANS_BOLD, 14),
                fill=PAPER)
    canvas.text((x1 - 8, y + 5), "4 DEC", font=load_font(SANS_BOLD, 11),
                fill=CREAM, anchor="ra")
    # Tiny drawn chart: falling bars for the day's sell-off.
    bars = [18, 15, 16, 11, 13, 9, 6, 4]
    bx = x1 - 190
    for i, bh in enumerate(bars):
        canvas.rectangle([bx + i * 14, y + 24 - bh, bx + i * 14 + 9, y + 24],
                         fill=CRIMSON if i >= 5 else CREAM)
    col_w = (x1 - x0 - 32) // 2
    for i, (head, deck) in enumerate(stories):
        cx = x0 + 8 + (i % 2) * (col_w + 16)
        cy = y + 34 + (i // 2) * 29
        canvas.text((cx, cy), "▸ " + head, font=load_font(SANS_BOLD, 11),
                    fill=INK)
        for line in capped_lines(canvas, deck, load_font(SANS, 10),
                                 col_w - 4, 1):
            canvas.text((cx, cy + 13), "    " + line,
                        font=load_font(SANS, 10), fill=MUTED)
    return y + h


def paint_footer(canvas):
    canvas.rectangle([0, PAGE_H - 34, PAGE_W, PAGE_H], fill=INK)
    canvas.text((20, PAGE_H - 24),
                "Every story first reported Friday 4 December 2026  •  "
                "%d stories  •  8 sections  •  Wire and press reports of the day"
                % TOTAL_STORIES,
                font=load_font(SANS, 11), fill=PAPER)
    canvas.text((PAGE_W - 20, PAGE_H - 24), "4 DEC 2026",
                font=load_font(SANS_BOLD, 11), fill=PAPER, anchor="ra")


def main():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    canvas = ImageDraw.Draw(page)
    paint_masthead(canvas)
    paint_top(canvas)
    cols = [20, 352, 684]
    for (name, colour, stories), x in zip(SECTIONS[:3], cols):
        paint_section(canvas, x, 214, 320, 288, name, colour, stories)
    for (name, colour, stories), x in zip(SECTIONS[3:], cols):
        paint_section(canvas, x, 510, 320, 288, name, colour, stories)
    paint_markets(canvas, 806)
    paint_footer(canvas)
    page.save(OUTFILE, format="PNG", optimize=True)
    print("wrote", OUTFILE, "with", TOTAL_STORIES, "stories")


if __name__ == "__main__":
    main()
