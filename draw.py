#!/usr/bin/env python3
"""Render the 4 December 2026 world-news front page as a 1024x1024 PNG.

Every headline below was first reported on Friday 4 December 2026 (in some
time zone). The script draws one dense newspaper front page: a masthead, a
lead block, seven region sections, a UTC timeline and a date-check footer.
Output is fully deterministic: same input, same bytes.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

INK = (18, 18, 18)
PAPER = (250, 247, 238)
RULE = (120, 110, 95)
MUTED = (96, 90, 78)
ACCENT = (148, 24, 24)
NAVY = (24, 52, 96)
TEAL = (14, 92, 84)
OCHRE = (150, 96, 12)
PLUM = (110, 40, 88)
SLATE = (52, 68, 84)
GREEN = (34, 96, 44)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Split text into lines that fit `width` pixels, never breaking words."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines):
    """Wrap text, keeping at most max_lines; ellipsize the last line."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    keep = lines[:max_lines]
    last = keep[-1]
    while last and draw.textlength(last + " …", font=fnt) > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    keep[-1] = (last + " …").strip()
    return keep


# (headline, one-line deck) -- every item first reported 4 Dec 2026.
LEAD = [
    ("KYIV HIT FOR A THIRD STRAIGHT DAY",
     "Russian strikes hit a shopping centre in the Obolon district, killing at "
     "least four; the city declares Friday a day of mourning."),
    ("GERMANY SUMMONS RUSSIAN ENVOY",
     "Berlin protests a drone blast at its Kyiv embassy."),
    ("UN: 91 NATIONS BACK RETURN OF CHILDREN",
     "Assembly: return children taken since 2022."),
    ("EU PLANS €90BN FOR UKRAINE, FROZEN ASSETS",
     "Brussels eyes frozen funds or joint borrowing."),
]

SECTIONS = [
    ("EUROPE", NAVY, [
        ("RUBIO WARNS OF WAR SPILLOVER",
         "US secretary of state tells allies in Brussels the war could widen "
         "with 'unimaginable' dangers."),
        ("COURT BLAMES RUSSIA FOR CHILDREN",
         "Judges rule Moscow responsible for 10 Ukrainian children who vanished "
         "from Crimean care homes."),
        ("GERMANY FIRST TO DEPLOY ARROW SHIELD",
         "Berlin fields the Israeli-built system against ballistic missiles "
         "such as Russia's Oreshnik."),
        ("EU TO END RUSSIAN GAS BY 2027",
         "Bloc agrees a phase-out to break decades of dependence on Russian "
         "energy."),
        ("EU COMMISSION HIT BY OUTAGE",
         "Thousands of staff locked out as officials probe a possible "
         "cyberattack."),
        ("RUSSIA SUMMONS UK AND FRENCH ENVOYS",
         "Moscow protests over a disputed transcript of a call said to involve "
         "Macron."),
    ]),
    ("MIDDLE EAST", ACCENT, [
        ("GAZA FLOODS SWAMP TENTS, WARDS",
         "Heavy rain and wind drive thousands from shelters; a five-year-old "
         "boy dies in the flooding."),
        ("UNRWA SACKS 70 GAZA STAFF",
         "Aid agency dismisses workers it says pose a security risk as pressure "
         "on its operations grows."),
        ("ISRAEL BACKS LIMITED FORCE FOR GAZA",
         "Jerusalem approves a limited international deployment to the strip."),
        ("SETTLERS TORCH CHURCHES IN W. BANK",
         "Israeli settlers torch churches in the occupied territory, reports "
         "say."),
        ("UN: ISRAEL CRIMES IN LEBANON",
         "Report finds likely crimes against humanity in Lebanon."),
        ("HOUTHI DEBRIS HITS RIYADH TOWER",
         "Saudi Arabia says debris from an intercepted cruise missile struck "
         "an office tower."),
    ]),
    ("ASIA-PACIFIC", TEAL, [
        ("KIM WRAPS FIRST STATE VISIT TO CHINA",
         "North Korea's leader tours Tianjin and heads home by armoured train "
         "after talks with Xi."),
        ("XI PLEDGES CLOSER TIES WITH PYONGYANG",
         "China's president promises deeper political relations after the "
         "summit in Beijing."),
        ("STRONGEST EL NIÑO EVER TO PEAK",
         "The record event is expected to peak in December and January."),
        ("SOUTH KOREA UNVEILS EV PLAN TO 2030",
         "Seoul targets 2 million electric cars, tax credits and battery "
         "subscriptions."),
        ("AI RIEMANN PROOF STIRS $1M PRIZE ROW",
         "An AI-assisted proof raises questions over the $1m Clay prize and "
         "the future of maths."),
        ("MYANMAR BUS CRASH KILLS AT LEAST 24",
         "A bus carrying students and staff plunges into a ravine on a "
         "mountain road."),
    ]),
    ("SOUTH ASIA", OCHRE, [
        ("INDIA PASSES WOMEN'S RESERVATION BILLS",
         "Parliament clears the constitution amendment and delimitation bills "
         "after a special session."),
        ("GUKESH DRAWS GAME SEVEN IN GENEVA",
         "The defending world champion holds Sindarov but still trails in "
         "the title match."),
        ("RESERVE BANK DECIDES RATES TODAY",
         "Investors await the RBI's monetary policy call as inflation and "
         "oil prices weigh."),
        ("NEPAL FLOOD TOLL JUMPS TO 5,366",
         "Disaster authority revises the August flood death toll sharply "
         "upward."),
        ("INDIAN BOXERS REACH WORLD CUP FINALS",
         "Jyoti Gulia, Poonam, Saneh and Alfia Pathan all reach title bouts "
         "in Tashkent."),
        ("ATIQA MIR WINS FIA RISING STARS HONOUR",
         "The Indian racer is the first Asian to take the junior Girls on "
         "Track award."),
    ]),
    ("AFRICA", GREEN, [
        ("UN SEEKS $2.8BN TO FIGHT HUNGER",
         "Guterres appeals for funds as famine risk grows across the Horn."),
        ("15.4M IN SUDAN NEED SHELTER, UN SAYS",
         "The refugee agency warns of a deepening humanitarian crisis as "
         "war grinds on."),
        ("MIGRANT BOAT CAPSIZES OFF MAURITANIA",
         "A boat carrying migrants goes down off the West African coast."),
        ("KENYA COURT CLEARS POLL CHIEF CASE",
         "High Court allows a case against the IEBC chairperson to proceed."),
        ("EGYPT FOILS DRUG AND ARMS SMUGGLING",
         "Border guards say they stopped two attempts to move drugs and "
         "weapons into the country."),
    ]),
    ("THE AMERICAS", PLUM, [
        ("NVIDIA CHIEF GRILLED IN US SENATE",
         "Jensen Huang faces public questioning over advanced AI chips "
         "reaching China."),
        ("FORD RECALLS 700,000 VEHICLES",
         "Carmaker acts over a possible toxic gas leak into cabins."),
        ("QUÉBEC TABLES EVICTION BILL",
         "Québec solidaire puts forward its own bill as the government "
         "extends the moratorium."),
        ("ECUADOR REVIEWS 397 DISPUTED BALLOTS",
         "Electoral board re-examines contested votes in the Guayaquil "
         "mayoral race."),
        ("ECUADOR REPORTER MURDER DENOUNCED",
         "Rights body denounces the killing of Tomás Beltrán."),
        ("FORT HOOD GUNMAN EXECUTION CLEARED",
         "US appeals court clears the way for the execution of Nidal Hasan."),
    ]),
]

MARKETS = ("MARKETS & TECH", SLATE, [
    ("BITCOIN SINKS BELOW $51,000",
     "Lowest in over two years as AI and quantum fears shake digital assets."),
    ("TECH GIANTS URGE POST-QUANTUM SWITCH",
     "Apple, Google, Microsoft and others urge a quantum-safe switch."),
    ("GERMAN EVS OUTSELL HYBRIDS",
     "Pure electrics pass hybrids in November as combustion sales fall."),
    ("BRENT NEARS $95.50 ON HORMUZ FEARS",
     "Shipping disruption around the strait lifts crude prices."),
    ("INDIA GROWTH FASTEST IN FIVE MONTHS",
     "Composite PMI hits 56.6 as services and manufacturing both expand."),
    ("META EYES GOOGLE'S AI CHIPS",
     "Reports say Meta is moving closer to renting Google's AI hardware."),
])

TIMELINE = [
    ("00:00", "Kyiv mourning day"),
    ("04:00", "Bitcoin slides"),
    ("08:00", "RBI decision due"),
    ("12:00", "NATO meets"),
    ("16:00", "Huang grilled"),
    ("20:00", "Chess game 7 drawn"),
]


def draw_masthead(d):
    d.rectangle([0, 0, W, 92], fill=INK)
    d.rectangle([0, 92, W, 96], fill=ACCENT)
    title = font(SERIF_B, 54)
    d.text((24, 12), "THE WORLD", font=title, fill=PAPER)
    d.text((24, 66), "FRIDAY, 4 DECEMBER 2026  •  ONE DAY, ONE PAGE",
           font=font(SANS_B, 15), fill=(214, 205, 185))
    d.text((W - 24, 20), "45 STORIES", font=font(SANS_B, 22),
           fill=PAPER, anchor="ra")
    d.text((W - 24, 50), "7 REGIONS  •  ALL FIRST REPORTED TODAY",
           font=font(SANS_B, 13), fill=(214, 205, 185), anchor="ra")


def draw_lead(d):
    x0, y0, x1, y1 = 24, 108, 1024 - 24, 224
    d.rectangle([x0, y0, x1, y1], outline=RULE, width=1)
    d.rectangle([x0, y0, x1, y0 + 26], fill=ACCENT)
    d.text((x0 + 10, y0 + 4), "LEAD — UKRAINE WAR",
           font=font(SANS_B, 14), fill=PAPER)
    # Big headline, left two-thirds.
    head, deck = LEAD[0]
    hx, hw = x0 + 12, 600
    lines = fit_lines(d, head, font(SANS_B, 27), hw, 2)
    yy = y0 + 34
    for ln in lines:
        d.text((hx, yy), ln, font=font(SANS_B, 27), fill=INK)
        yy += 31
    for ln in fit_lines(d, deck, font(SANS, 13), hw, 2):
        d.text((hx, yy), ln, font=font(SANS, 13), fill=MUTED)
        yy += 17
    # Right column: the other three lead stories.
    rx = x0 + 636
    d.line([rx - 10, y0 + 32, rx - 10, y1 - 8], fill=RULE, width=1)
    yy = y0 + 34
    for head, deck in LEAD[1:]:
        for ln in fit_lines(d, head, font(SANS_B, 12), x1 - rx - 10, 1):
            d.text((rx, yy), ln, font=font(SANS_B, 12), fill=INK)
            yy += 13
        for ln in fit_lines(d, deck, font(SANS, 11), x1 - rx - 10, 1):
            d.text((rx, yy), ln, font=font(SANS, 11), fill=MUTED)
            yy += 13
        yy += 1


def draw_section(d, x, y, w, h, name, colour, stories):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    d.rectangle([x, y, x + w, y + 26], fill=colour)
    d.text((x + 8, y + 4), name, font=font(SANS_B, 14), fill=PAPER)
    d.text((x + w - 8, y + 5), "4 DEC", font=font(SANS_B, 11),
           fill=(235, 228, 214), anchor="ra")
    yy = y + 34
    for head, deck in stories:
        for ln in fit_lines(d, head, font(SANS_B, 12), w - 16, 1):
            d.text((x + 8, yy), ln, font=font(SANS_B, 12), fill=INK)
            yy += 13
        for ln in fit_lines(d, deck, font(SANS, 11), w - 16, 2):
            d.text((x + 8, yy), ln, font=font(SANS, 11), fill=MUTED)
            yy += 13
        yy += 1
    return y + h


def draw_markets(d, y):
    name, colour, stories = MARKETS
    x0, x1 = 24, 1024 - 24
    h = 118
    d.rectangle([x0, y, x1, y + h], outline=RULE, width=1)
    d.rectangle([x0, y, x1, y + 26], fill=colour)
    d.text((x0 + 8, y + 4), name, font=font(SANS_B, 14), fill=PAPER)
    d.text((x1 - 8, y + 5), "4 DEC", font=font(SANS_B, 11),
           fill=(235, 228, 214), anchor="ra")
    col_w = (x1 - x0 - 32) // 2
    for i, (head, deck) in enumerate(stories):
        cx = x0 + 8 + (i % 2) * (col_w + 16)
        cy = y + 34 + (i // 2) * 28
        d.text((cx, cy), "▸ " + head, font=font(SANS_B, 11), fill=INK)
        for ln in fit_lines(d, deck, font(SANS, 10), col_w, 1):
            d.text((cx, cy + 13), "    " + ln, font=font(SANS, 10), fill=MUTED)
    return y + h


def draw_timeline(d, y):
    x0, x1 = 24, 1024 - 24
    d.text((x0, y), "THE DAY IN UTC", font=font(SANS_B, 13), fill=INK)
    d.line([x0, y + 26, x1, y + 26], fill=RULE, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = x0 + i * (x1 - x0) // (n - 1)
        d.ellipse([cx - 4, y + 22, cx + 4, y + 30], fill=ACCENT)
        anchor = "la" if i == 0 else ("ra" if i == n - 1 else "ma")
        d.text((cx, y + 34), t, font=font(SANS_B, 11), fill=INK, anchor=anchor)
        d.text((cx, y + 48), label, font=font(SANS, 10), fill=MUTED,
               anchor=anchor)
    return y + 66


def draw_footer(d):
    d.rectangle([0, H - 26, W, H], fill=INK)
    d.text((24, H - 20),
           "Every story first reported Friday 4 December 2026  •  45 stories  •  "
           "7 regions  •  Sources: wire and press reports of the day",
           font=font(SANS, 11), fill=PAPER)
    d.text((W - 24, H - 20), "4 DEC 2026", font=font(SANS_B, 11),
           fill=PAPER, anchor="ra")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_lead(d)
    col_w = 320
    xs = [24, 360, 696]
    row1 = [SECTIONS[0], SECTIONS[1], SECTIONS[2]]
    row2 = [SECTIONS[3], SECTIONS[4], SECTIONS[5]]
    y = 232
    for (name, colour, stories), x in zip(row1, xs):
        draw_section(d, x, y, col_w, 276, name, colour, stories)
    y = 516
    for (name, colour, stories), x in zip(row2, xs):
        draw_section(d, x, y, col_w, 276, name, colour, stories)
    y = draw_markets(d, 800)
    y = draw_timeline(d, y + 8)
    draw_footer(d)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
