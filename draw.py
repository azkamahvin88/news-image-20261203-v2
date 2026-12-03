# Thursday 3 December 2026 — The World on One Page (v2).
#
# Draws the whole front page by hand with PIL: masthead, timeline strip,
# numbers strip, 3 big hero scenes, 10 pictured stories, a pin map, the
# AND ALSO list (stories 14-46), a DATE CHECK box and a HOW SURE legend.
# No photographs, no copied image, no network, no clock: the same run
# always writes the same bytes. Run: python3 draw.py  -> entry.png
#
# News window: stories that happened, or were first reported, on
# Thursday 3 December 2026 (any time zone), verified from Reuters, AP,
# BBC, AFP, UN/OHCHR, KCNA, UKMTO, CNN, NASA and FIDE up to ~02:00 UTC
# on 3 Dec 2026. See STUDY.md for the verification notes.

from PIL import Image, ImageDraw, ImageFont
import textwrap

W, H = 1024, 1024
M = 10                      # outer margin
INK = (18, 18, 18)
RED = (178, 34, 34)
DARKRED = (140, 20, 20)
NAVY = (16, 42, 74)
PAPER = (252, 250, 244)
PANEL = (255, 255, 255)
LINE = (120, 120, 120)
LIGHT = (238, 236, 228)
SKY = (176, 208, 232)
NIGHT = (13, 24, 46)
GOLD = (214, 164, 32)

def font(name, size):
    if name == "serif":
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    elif name == "serif-bold":
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    elif name == "bold":
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    else:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)

F_TITLE = font("serif-bold", 40)
F_SUB = font("serif", 17)
F_KICK = font("bold", 10)
F_HEAD = font("serif-bold", 15)
F_HEAD_SM = font("serif-bold", 13)
F_BODY = font("sans", 11)
F_BODY_SM = font("sans", 10)
F_SRC = font("sans", 9)
F_BADGE = font("bold", 9)
F_STAT = font("bold", 15)
F_NUM = font("bold", 22)
F_NUM_SM = font("bold", 17)
F_CHIP = font("bold", 15)
F_TINY = font("sans", 9)
F_FOOT = font("sans", 9)

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real text widths."""
    words, lines, cur = text.split(), [], ""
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
    """Wrap text, then shrink by dropping trailing words if too long."""
    lines = wrap(draw, text, fnt, max_w)
    while len(lines) > max_lines and len(lines) > 1:
        words = " ".join(lines).split()
        words = words[:-1]
        lines = wrap(draw, " ".join(words), fnt, max_w)
    return lines

def badge(draw, x, y, label, fill):
    """Small rounded certainty badge; returns width used."""
    w = int(draw.textlength(label, font=F_BADGE)) + 12
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    draw.text((x + 6, y + 2), label, font=F_BADGE, fill=(255, 255, 255))
    return w

BADGE_FILL = {
    "OFFICIAL": (16, 110, 60),
    "CONFIRMED": (16, 110, 60),
    "REPORTED": (150, 110, 10),
    "CLAIM": (178, 34, 34),
    "TODAY": (16, 42, 74),
}

def panel_border(draw, box):
    draw.rectangle(box, outline=INK, width=1)

# ---------------------------------------------------------------- stories
# Each pictured story: (num, region, field, kicker, headline, body, source,
# certainty, scene, chip)
# Chip is an optional big number/label drawn on the scene, or None.

HEROES = [
    dict(num=1, region="E. ASIA", field="DIPLOMACY",
         kicker="1 · EAST ASIA · CHINA — DIPLOMACY",
         head="Kim ends his Beijing visit, heads home",
         body="First state visit by a North Korean leader in 44 years ends in talks, tea with Xi and a banquet; KCNA says China ties are his top task.",
         why="WHY IT MATTERS: Beijing's red carpet pulls Pyongyang back from Moscow — and leaves Washington waiting.",
         src="KCNA / BBC", cert="CONFIRMED", scene="kim", chip="44 YEARS"),
    dict(num=2, region="MIDDLE EAST", field="LAW",
         kicker="2 · MIDDLE EAST · LEBANON — WAR",
         head="UN: war crimes in Lebanon, both sides",
         body="UN rights report finds reasonable grounds: Israel committed war crimes and may have committed crimes against humanity; Hezbollah attacks on civilians also war crimes.",
         why="WHY IT MATTERS: The first UN verdict on the March–June war — and a call to tie arms to the law.",
         src="UN / OHCHR", cert="OFFICIAL", scene="un", chip="4,000+ TOLL"),
    dict(num=3, region="EUROPE", field="WAR",
         kicker="3 · EUROPE · UKRAINE — WAR",
         head="Kyiv hit again: 24 dead across Ukraine",
         body="Russian drones strike the capital's centre by day: 8 dead in Kyiv, the German embassy damaged by the Opera; Kharkiv bus station hit too.",
         why="WHY IT MATTERS: Embassies are no longer safe — Berlin and London count the damage.",
         src="Reuters / BBC", cert="CONFIRMED", scene="kyiv", chip="24 DEAD"),
]

MEDIUM = [
    dict(num=4, region="AFRICA", field="MIGRATION",
         kicker="4 · AFRICA · MAURITANIA",
         head="Mauritania boat toll put at 224",
         body="171 of 395 aboard survived; IOM still verifying the toll.",
         src="BBC", cert="REPORTED", scene="boat", chip="224"),
    dict(num=5, region="MIDDLE EAST", field="ENERGY",
         kicker="5 · MIDDLE EAST · HORMUZ",
         head="Tanker hit; oil tops $96",
         body="Glasgow hit by a projectile in the Strait; crew safe.",
         src="UKMTO / Reuters", cert="CONFIRMED", scene="tanker", chip="$96"),
    dict(num=6, region="N. AMERICA", field="LAW",
         kicker="6 · N. AMERICA · U.S.",
         head="Epstein files bill goes to Trump's desk",
         body="Senate passes it unanimously; House voted 419–4.",
         src="AP / CNN", cert="CONFIRMED", scene="capitol", chip="419–4"),
    dict(num=7, region="EUROPE", field="SECURITY",
         kicker="7 · EUROPE · ESTONIA",
         head="Estonia shuts its Russia border",
         body="All road crossings shut over sabotage plots blamed on Moscow.",
         src="AP", cert="CONFIRMED", scene="border", chip="CLOSED"),
    dict(num=8, region="S. ASIA", field="POLITICS",
         kicker="8 · SOUTH ASIA · INDIA",
         head="India votes today on new map",
         body="Rajya Sabha takes up the package; Lok Sabha passed 363–166.",
         src="The Hindu", cert="CONFIRMED", scene="parliament", chip="363–166"),
    dict(num=9, region="OCEANIA", field="POLITICS",
         kicker="9 · OCEANIA · BOUGAINVILLE",
         head="Bougainville's 'no' stands",
         body="PNG votes 81–25 against ratifying the 2019 vote.",
         src="Reuters", cert="CONFIRMED", scene="mountain", chip="97.7%"),
    dict(num=10, region="S.E. ASIA", field="DISASTER",
         kicker="10 · S.E. ASIA · MYANMAR",
         head="Myanmar bus crash kills at least 24",
         body="Bus plunges into a ravine near Mandalay; 10 students dead.",
         src="AP", cert="CONFIRMED", scene="bus", chip="24", datetag="29 NOV"),
    dict(num=11, region="MIDDLE EAST", field="WEATHER",
         kicker="11 · MIDDLE EAST · GAZA",
         head="Storm floods 20,000 Gaza tents",
         body="Second storm swamps camps and hospitals; two MSF staff killed.",
         src="MSF / AJ", cert="REPORTED", scene="tent", chip="20,000"),
    dict(num=12, region="WORLD", field="SPACE",
         kicker="12 · WORLD · SPACE",
         head="Clipper flies by Earth tonight",
         body="Clipper slingshots past at 20:14 UTC, 3,200 km up west of Africa.",
         src="NASA", cert="OFFICIAL", scene="clipper", chip="20:14 UTC"),
    dict(num=13, region="EUROPE", field="CHESS",
         kicker="13 · EUROPE · GENEVA",
         head="Gukesh must win: Game 8 today",
         body="Draw in Game 7 leaves Sindarov ahead 4.5–2.5; Gukesh has White.",
         src="FIDE", cert="CONFIRMED", scene="chess", chip="4.5–2.5"),
]

# AND ALSO — stories 14–46. Each: (region, text, source)
ALSO = [
    ("EUROPE", "Spain turns right: Feijóo to govern; PP 132 + Vox 52 = 184", "AP"),
    ("EUROPE", "UK Parliament bans smart glasses on its grounds", "Reuters"),
    ("EUROPE", "Lagarde speaks in Berlin; US ISM services due 15:00 UTC", "ECB / ISM"),
    ("EUROPE", "NATO aid to Ukraine totals €67bn, Rutte says", "NATO"),
    ("EUROPE", "Tribunal rejects Argentina bid on Falklands oil", "Reuters"),
    ("EUROPE", "Tusk accuses predecessors of Pegasus wiretap", "AP"),
    ("EUROPE", "Gazprom raises gas shipments on path to Europe", "Reuters"),
    ("EUROPE", "Michael Caine dies at 93; 130+ films, 2 Oscars", "CNN"),
    ("MIDDLE EAST", "Pope condemns West Bank church fires as 'racist'", "CNN"),
    ("MIDDLE EAST", "Israel says Arrow-4 missile defence tests pass", "Israel"),
    ("MIDDLE EAST", "Iran warns states helping the US blockade", "Reuters"),
    ("AFRICA", "DR Congo halts cobalt exports; prices firm", "Reuters"),
    ("AFRICA", "Uganda mourns singer Jose Chameleone, dead at 47", "BBC"),
    ("AFRICA", "122 bodies found in Cape Town, police probe", "BBC"),
    ("AFRICA", "Canary route: 16,000 arrivals in Nov", "IOM"),
    ("AFRICA", "South Africa beat Bangladesh by 6 wickets", "ESPN"),
    ("N. AMERICA", "Buffett tributes: 'Oracle' dies at 96", "Berkshire"),
    ("N. AMERICA", "California storm: 10.37in rain, 1 presumed dead", "NWS"),
    ("N. AMERICA", "ADP: US adds 76,000 private jobs in Nov", "ADP"),
    ("N. AMERICA", "Huang faces Senate today on chip smuggling", "Senate"),
    ("N. AMERICA", "Salesforce sinks 10% on soft outlook", "CNBC"),
    ("N. AMERICA", "Rubio: Ukraine spillover risk 'growing'", "AP"),
    ("S. ASIA", "India–NZ T20I: India win by 8 wickets", "ESPN"),
    ("S. ASIA", "Four Indian women boxers reach World Cup finals", "TOI"),
    ("S. ASIA", "Rupee falls to near two-week low vs dollar", "Reuters"),
    ("S. ASIA", "RBI policy decision in focus amid inflation", "Reuters"),
    ("E. ASIA", "Shenzhou-23 lands; 1st Pakistani in orbit", "Xinhua"),
    ("E. ASIA", "Kim: China ties are the 'first strategic task'", "KCNA"),
    ("E. ASIA", "South Korea exports pass $1.05tr", "FXStreet"),
    ("S.E. ASIA", "Malaysia launches first Shariah Bitcoin ETF", "Bursa"),
    ("OCEANIA", "Australia GDP slows to 1.9%", "ABS"),
    ("WORLD", "NASA grows strawberries, melons in space-like chambers", "NASA"),
    ("WORLD", "'Slopaganda' is Oxford Word of the Year 2026", "OUP"),
]

REGION_ORDER = ["E. ASIA", "MIDDLE EAST", "EUROPE", "AFRICA", "N. AMERICA",
                "S. ASIA", "S.E. ASIA", "OCEANIA", "WORLD"]

def region_counts():
    counts = {r: 0 for r in REGION_ORDER}
    for s in HEROES + MEDIUM:
        counts[s["region"]] += 1
    for r, _, _ in ALSO:
        counts[r] += 1
    return counts

def source_count():
    srcs = set()
    for s in HEROES + MEDIUM:
        for part in s["src"].split(" / "):
            srcs.add(part.strip())
    for _, _, src in ALSO:
        for part in src.split(" / "):
            srcs.add(part.strip())
    return len(srcs)

def field_count():
    fields = set()
    for s in HEROES + MEDIUM:
        fields.add(s["field"])
    return len(fields)

# ---------------------------------------------------------------- scenes
# Every scene is drawn with flat shapes only, inside the box (x, y, w, h).

def draw_scene(draw, scene_fn, box):
    """Render one scene onto a temp image and paste it, so any shape that
    runs past the scene box is clipped instead of painting over the text
    below it."""
    x, y, w, h = box
    tmp = Image.new("RGB", (w, h), PAPER)
    td = ImageDraw.Draw(tmp)
    scene_fn(td, (0, 0, w, h))
    draw._image.paste(tmp, (x, y))

def scene_sky(draw, box, top=(176, 208, 232), bottom=(226, 238, 246)):
    x, y, w, h = box
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)

def sun(draw, cx, cy, r=14, color=(250, 204, 60)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color,
                 outline=(230, 170, 30), width=2)

def flag(draw, x, y, w, h, colors):
    """A little flag on a pole: colors = vertical stripes."""
    draw.line([(x, y), (x, y + h + 12)], fill=(60, 60, 60), width=2)
    n = len(colors)
    for i, c in enumerate(colors):
        draw.rectangle([x + 2, y, x + 2 + (w * (i + 1)) // n,
                        y + h], fill=c)

def chip_on_scene(draw, box, text, fill=NAVY):
    """Big-number chip anchored bottom-right inside a scene."""
    x, y, w, h = box
    tw = int(draw.textlength(text, font=F_CHIP)) + 16
    th = 24
    bx, by = x + w - tw - 6, y + h - th - 6
    draw.rounded_rectangle([bx, by, bx + tw, by + th], radius=4, fill=fill)
    draw.text((bx + 8, by + 4), text, font=F_CHIP, fill=(255, 255, 255))

def scene_kim(draw, box):
    x, y, w, h = box
    scene_sky(draw, box)
    sun(draw, x + w - 34, y + 26, 15)
    # Great Hall: beige block, red roof, columns, red flag
    bx, by, bw, bh = x + w - 150, y + 34, 138, 78
    draw.rectangle([bx, by + 16, bx + bw, by + bh], fill=(214, 186, 138))
    draw.polygon([(bx - 6, by + 18), (bx + bw + 6, by + 18),
                  (bx + bw - 18, by - 2), (bx + 18, by - 2)],
                 fill=(178, 34, 34))
    for i in range(5):
        cx = bx + 14 + i * 26
        draw.rectangle([cx, by + 26, cx + 8, by + bh - 8], fill=(240, 226, 190))
    draw.rectangle([bx + bw // 2 - 14, by + bh - 26, bx + bw // 2 + 14, by + bh],
                   fill=(90, 50, 30))
    flag(draw, bx + bw // 2 - 2, by - 26, 22, 12, [(222, 0, 0)])
    # red carpet running down to the train
    draw.polygon([(bx + 8, by + bh), (bx + 44, by + bh),
                  (x + 96, y + h), (x + 46, y + h)], fill=(178, 34, 34))
    # green armoured train
    tx, ty, tw, th = x + 8, y + h - 46, 150, 34
    draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=6,
                           fill=(24, 96, 52))
    draw.rectangle([tx, ty, tx + tw, ty + 8], fill=(18, 70, 38))
    for i in range(5):
        wx = tx + 12 + i * 28
        draw.rectangle([wx, ty + 13, wx + 18, ty + 24], fill=(250, 238, 180))
    draw.ellipse([tx + 10, ty + th - 6, tx + 22, ty + th + 6], fill=(20, 20, 20))
    draw.ellipse([tx + tw - 22, ty + th - 6, tx + tw - 10, ty + th + 6],
                 fill=(20, 20, 20))
    draw.line([(x, y + h - 2), (x + w, y + h - 2)], fill=(90, 90, 90), width=3)

def scene_un(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(190, 214, 232), bottom=(236, 240, 244))
    # UN Secretariat slab
    bx, by, bw, bh = x + 26, y + 12, 92, h - 34
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(148, 168, 186))
    draw.rectangle([bx, by, bx + bw, by + bh], outline=(90, 110, 130), width=2)
    for r in range(9):
        for c in range(4):
            wx = bx + 10 + c * 21
            wy = by + 10 + r * (bh - 20) // 9
            draw.rectangle([wx, wy, wx + 13, wy + 7], fill=(210, 226, 238))
    # General Assembly hall beside it
    hx, hy, hw, hh = bx + bw + 14, y + h - 58, 118, 44
    draw.rectangle([hx, hy, hx + hw, hy + hh], fill=(214, 186, 138))
    draw.polygon([(hx - 4, hy), (hx + hw + 4, hy), (hx + hw - 14, hy - 14),
                  (hx + 14, hy - 14)], fill=(120, 120, 120))
    for i in range(5):
        cx = hx + 10 + i * 22
        draw.rectangle([cx, hy + 10, cx + 7, hy + hh - 6], fill=(240, 226, 190))
    # row of flags
    cols = [(0, 90, 160), (222, 0, 0), (0, 120, 60), (250, 204, 60),
            (120, 40, 140), (0, 140, 200)]
    for i, c in enumerate(cols):
        fx = x + w - 150 + i * 24
        flag(draw, fx, y + h - 40, 16, 10, [c])
    draw.line([(x, y + h - 4), (x + w, y + h - 4)], fill=(120, 140, 120), width=4)

def scene_kyiv(draw, box):
    x, y, w, h = box
    draw.rectangle([x, y, x + w, y + h], fill=NIGHT)
    for sx, sy in [(x + 30, y + 18), (x + 120, y + 30), (x + 250, y + 14),
                   (x + 300, y + 40), (x + 70, y + 46)]:
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # skyline silhouettes with lit windows
    builds = [(x + 6, 62, 52, 96), (x + 62, 40, 46, 118), (x + 112, 70, 58, 88),
              (x + 250, 52, 50, 106), (x + 304, 74, 40, 84)]
    for bx, by, bw, bh in builds:
        draw.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(28, 40, 62))
        for r in range(4):
            for c in range(3):
                if (r * 3 + c) % 2 == 0:
                    wx = bx + 8 + c * (bw - 16) // 3
                    wy = y + h - bh + 10 + r * 20
                    draw.rectangle([wx, wy, wx + 8, wy + 9], fill=(250, 204, 60))
    # golden dome (St Sophia style) centre-left
    dx, dy = x + 190, y + h - 92
    draw.rectangle([dx - 22, dy + 18, dx + 22, dy + 62], fill=(40, 56, 84))
    draw.ellipse([dx - 18, dy, dx + 18, dy + 30], fill=(214, 164, 32))
    draw.line([(dx, dy - 10), (dx, dy)], fill=(214, 164, 32), width=2)
    # explosion burst right
    ex, ey = x + w - 78, y + 66
    for r, col in [(34, (255, 120, 20)), (24, (255, 170, 40)), (14, (255, 230, 120))]:
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    for a in range(8):
        import math
        ang = a * 3.14159 / 4
        x2 = ex + int(44 * math.cos(ang))
        y2 = ey + int(44 * math.sin(ang))
        draw.line([(ex, ey), (x2, y2)], fill=(255, 170, 40), width=3)
    # smoke
    draw.ellipse([ex - 44, ey - 58, ex - 8, ey - 22], fill=(70, 70, 78))
    draw.ellipse([ex + 2, ey - 66, ex + 38, ey - 30], fill=(90, 90, 100))
    # fire glow at street level
    draw.ellipse([x + w - 110, y + h - 26, x + w - 40, y + h - 6],
                 fill=(255, 120, 20))

def scene_boat(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(200, 222, 238), bottom=(240, 242, 244))
    sun(draw, x + w - 30, y + 22, 12)
    # sea
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 110, 160))
    for wy in (0.62, 0.74, 0.86):
        for i in range(3):
            wx = x + 12 + i * 62 + (10 if wy > 0.7 else 0)
            draw.arc([wx, y + h * wy, wx + 34, y + h * wy + 12],
                     180, 360, fill=(200, 225, 240), width=2)
    # wooden pirogue, listing
    draw.polygon([(x + 26, y + h * 0.52), (x + 150, y + h * 0.60),
                  (x + 138, y + h * 0.74), (x + 40, y + h * 0.68)],
                 fill=(150, 96, 52))
    draw.polygon([(x + 26, y + h * 0.52), (x + 150, y + h * 0.60),
                  (x + 146, y + h * 0.64), (x + 30, y + h * 0.56)],
                 fill=(110, 66, 34))
    for i in range(4):
        px = x + 52 + i * 24
        py = y + h * 0.56 + i * 3
        draw.ellipse([px, py, px + 7, py + 9], fill=(240, 200, 160))
    # lifebuoy
    draw.ellipse([x + w - 44, y + 12, x + w - 12, y + 44], fill=(255, 255, 255),
                 outline=(200, 40, 40), width=4)
    draw.ellipse([x + w - 34, y + 22, x + w - 22, y + 34], fill=(200, 222, 238))

def scene_tanker(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(200, 218, 236), bottom=(238, 240, 242))
    sun(draw, x + w - 30, y + 22, 12)
    draw.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 96, 140))
    for wy in (0.72, 0.85):
        for i in range(3):
            wx = x + 10 + i * 60
            draw.arc([wx, y + h * wy, wx + 36, y + h * wy + 12],
                     180, 360, fill=(190, 220, 238), width=2)
    # hull + deck + bridge
    draw.rectangle([x + 12, y + h * 0.52, x + w - 12, y + h * 0.68],
                   fill=(150, 40, 36))
    draw.rectangle([x + 12, y + h * 0.52, x + w - 12, y + h * 0.56],
                   fill=(90, 26, 24))
    draw.rectangle([x + w - 58, y + h * 0.30, x + w - 20, y + h * 0.52],
                   fill=(240, 240, 240))
    for r in range(2):
        for c in range(2):
            draw.rectangle([x + w - 52 + c * 16, y + h * 0.33 + r * 10,
                            x + w - 42 + c * 16, y + h * 0.33 + r * 10 + 6],
                           fill=(40, 90, 130))
    # spherical LNG tanks
    for cx in (x + 48, x + 92):
        draw.ellipse([cx - 20, y + h * 0.30, cx + 20, y + h * 0.56],
                     fill=(226, 226, 226), outline=(150, 150, 150))
    # flames mid-deck, scaled to the box
    for fx, fscale in [(x + 120, 1.0), (x + 136, 1.3), (x + 152, 0.9)]:
        fh = h * 0.42 * fscale
        draw.polygon([(fx - 10, y + h * 0.52), (fx, y + h * 0.52 - fh),
                      (fx + 10, y + h * 0.52)], fill=(255, 120, 20))
        draw.polygon([(fx - 5, y + h * 0.52), (fx, y + h * 0.52 - fh + 12),
                      (fx + 5, y + h * 0.52)], fill=(255, 210, 60))
    # smoke
    draw.ellipse([x + 112, y + 6, x + 146, y + 30], fill=(80, 80, 88))

def scene_capitol(draw, box):
    x, y, w, h = box
    scene_sky(draw, box)
    # dome
    cx = x + w // 2
    top = y + h * 0.10
    base = y + h * 0.92
    draw.rectangle([cx - w * 0.24, base - h * 0.28, cx + w * 0.24, base],
                   fill=(240, 240, 236))
    draw.ellipse([cx - w * 0.20, top + h * 0.10, cx + w * 0.20,
                  top + h * 0.52], fill=(250, 250, 246),
                 outline=(180, 180, 175))
    draw.rectangle([cx - 3, top, cx + 3, top + h * 0.10], fill=(120, 120, 115))
    draw.ellipse([cx - 6, top - h * 0.08, cx + 6, top + h * 0.02],
                 fill=(200, 200, 195))
    for i in range(5):
        px = cx - w * 0.20 + i * (w * 0.40) / 5
        draw.rectangle([px, base - h * 0.24, px + 5, base - h * 0.04],
                       fill=(210, 210, 205))
    # wings
    draw.rectangle([x + 6, base - h * 0.20, cx - w * 0.24, base],
                   fill=(236, 236, 232))
    draw.rectangle([cx + w * 0.24, base - h * 0.20, x + w - 6, base],
                   fill=(236, 236, 232))
    # document with seal, front
    dx, dy = x + w - 46, base - h * 0.30
    dw, dh = 36, 26
    draw.rectangle([dx, dy, dx + dw, dy + dh], fill=(255, 255, 255),
                   outline=(90, 90, 90))
    for i in range(3):
        draw.line([(dx + 5, dy + 6 + i * 6), (dx + dw - 5, dy + 6 + i * 6)],
                  fill=(120, 120, 120), width=2)
    draw.ellipse([dx + dw - 12, dy + dh - 10, dx + dw - 2, dy + dh],
                 fill=(178, 34, 34))

def scene_border(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(198, 214, 230), bottom=(238, 240, 242))
    # ground + road
    draw.rectangle([x, y + h * 0.66, x + w, y + h], fill=(150, 160, 140))
    draw.polygon([(x + 60, y + h), (x + 110, y + h * 0.66),
                  (x + w - 40, y + h * 0.66), (x + w - 10, y + h)],
                 fill=(90, 90, 90))
    # fence
    for fx in range(x + 8, x + w - 8, 22):
        draw.line([(fx, y + h * 0.42), (fx, y + h * 0.66)], fill=(70, 70, 70),
                  width=2)
    draw.line([(x + 8, y + h * 0.46), (x + w - 8, y + h * 0.46)],
              fill=(70, 70, 70), width=2)
    draw.line([(x + 8, y + h * 0.56), (x + w - 8, y + h * 0.56)],
              fill=(70, 70, 70), width=2)
    # striped barrier gate, closed
    gy = y + h * 0.50
    for i in range(8):
        col = (220, 220, 220) if i % 2 == 0 else (200, 30, 30)
        draw.rectangle([x + 14 + i * 20, gy, x + 34 + i * 20, gy + 10], fill=col)
    draw.rectangle([x + 14, gy - 4, x + 18, gy + 26], fill=(60, 60, 60))
    draw.rectangle([x + w - 32, gy - 4, x + w - 28, gy + 26], fill=(60, 60, 60))
    # Estonian flag on a post
    flag(draw, x + w - 46, y + 8, 30, 16, [(0, 114, 206), (0, 0, 0),
                                           (255, 255, 255)])
    # no-entry sign
    draw.ellipse([x + 16, y + 10, x + 44, y + 38], fill=(255, 255, 255),
                 outline=(200, 30, 30), width=4)
    draw.line([(x + 20, y + 24), (x + 40, y + 24)], fill=(200, 30, 30), width=4)

def scene_parliament(draw, box):
    x, y, w, h = box
    scene_sky(draw, box)
    # red sandstone parliament block, all proportions of the box
    bx, by, bw, bh = x + 10, y + h * 0.22, w - 20, h * 0.70
    draw.rectangle([bx, by + bh * 0.15, bx + bw, by + bh], fill=(176, 96, 64))
    draw.polygon([(bx - 4, by + bh * 0.17), (bx + bw + 4, by + bh * 0.17),
                  (bx + bw - 16, by - 4), (bx + 16, by - 4)], fill=(140, 70, 46))
    for i in range(6):
        cx = bx + 12 + i * (bw - 24) // 6
        draw.rectangle([cx, by + bh * 0.28, cx + 8, by + bh * 0.88],
                       fill=(226, 190, 150))
    draw.rectangle([bx + bw // 2 - 16, by + bh * 0.70, bx + bw // 2 + 16,
                    by + bh], fill=(90, 50, 30))
    # ballot box front
    draw.rectangle([x + w - 52, y + h - 30, x + w - 16, y + h - 8],
                   fill=(40, 90, 140))
    draw.rectangle([x + w - 50, y + h - 36, x + w - 18, y + h - 30],
                   fill=(30, 70, 110))
    draw.rectangle([x + w - 38, y + h - 40, x + w - 30, y + h - 36],
                   fill=(255, 255, 255))

def scene_mountain(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(190, 216, 236), bottom=(238, 240, 242))
    sun(draw, x + w - 32, y + 20, 12)
    # mountain
    draw.polygon([(x + 6, y + h), (x + w // 2 - 20, y + 14),
                  (x + w - 30, y + h)], fill=(46, 120, 66))
    draw.polygon([(x + w // 2 - 34, y + 26), (x + w // 2 - 20, y + 14),
                  (x + w // 2 - 6, y + 26)], fill=(255, 255, 255))
    draw.polygon([(x + w - 60, y + h), (x + w - 20, y + 40),
                  (x + w - 2, y + h)], fill=(30, 96, 52))
    # ballot box at the foot
    draw.rectangle([x + 14, y + h - 34, x + 54, y + h - 8], fill=(40, 90, 140))
    draw.rectangle([x + 16, y + h - 40, x + 52, y + h - 34], fill=(30, 70, 110))
    draw.line([(x + 30, y + h - 46), (x + 38, y + h - 40)], fill=(255, 255, 255),
              width=3)
    # palm
    draw.line([(x + w - 74, y + h - 6), (x + w - 74, y + h - 34)],
              fill=(110, 70, 40), width=3)
    for a, (dx, dy) in enumerate([( -14, -6), (-8, -12), (0, -14), (10, -10), (14, -4)]):
        draw.line([(x + w - 74, y + h - 34),
                   (x + w - 74 + dx, y + h - 34 + dy)], fill=(30, 110, 50), width=2)

def scene_bus(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(196, 216, 234), bottom=(238, 240, 242))
    # steep green slope
    draw.polygon([(x, y + 20), (x + w, y + h * 0.55), (x + w, y + h),
                  (x, y + h)], fill=(60, 130, 70))
    draw.polygon([(x, y + 20), (x + w * 0.45, y + 20), (x + w, y + h * 0.55),
                  (x + w, y + h), (x, y + h)], fill=(44, 110, 56))
    # switchback road
    draw.line([(x + 8, y + 26), (x + w - 20, y + h * 0.52)], fill=(230, 230, 230),
              width=5)
    draw.line([(x + 8, y + 26), (x + w - 20, y + h * 0.52)], fill=(120, 120, 120),
              width=1)
    # red bus, tilted, at the edge — scaled to the box
    bx, by = x + w - 96, y + h * 0.52
    bh = h * 0.34
    draw.polygon([(bx, by), (bx + 74, by + bh * 0.2), (bx + 70, by + bh),
                  (bx - 4, by + bh * 0.8)], fill=(200, 40, 40))
    for i in range(3):
        wx = bx + 10 + i * 22
        draw.polygon([(wx, by + bh * 0.12), (wx + 16, by + bh * 0.15),
                      (wx + 15, by + bh * 0.45), (wx - 1, by + bh * 0.42)],
                     fill=(180, 220, 240))
    draw.ellipse([bx + 8, by + bh * 0.72, bx + 20, by + bh * 0.95],
                 fill=(20, 20, 20))
    draw.ellipse([bx + 52, by + bh * 0.78, bx + 64, by + bh],
                 fill=(20, 20, 20))

def scene_tent(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(150, 168, 190), bottom=(200, 208, 220))
    # rain streaks
    for i in range(14):
        rx = x + 8 + i * 13
        ry = y + 6 + (i % 3) * 8
        draw.line([(rx, ry), (rx - 4, ry + 12)], fill=(120, 150, 190), width=2)
    # flooded ground
    draw.rectangle([x, y + h * 0.68, x + w, y + h], fill=(90, 130, 170))
    for i in range(3):
        wx = x + 16 + i * 56
        draw.arc([wx, y + h * 0.78, wx + 34, y + h * 0.78 + 10],
                 180, 360, fill=(210, 230, 245), width=2)
    # tent
    tx = x + w // 2
    draw.polygon([(tx - 52, y + h * 0.72), (tx, y + h * 0.30),
                  (tx + 52, y + h * 0.72)], fill=(226, 214, 178))
    draw.polygon([(tx - 52, y + h * 0.72), (tx, y + h * 0.30),
                  (tx, y + h * 0.72)], fill=(200, 186, 148))
    draw.polygon([(tx - 12, y + h * 0.72), (tx, y + h * 0.48),
                  (tx + 12, y + h * 0.72)], fill=(90, 70, 50))
    # second tent, smaller, left
    draw.polygon([(x + 6, y + h * 0.72), (x + 34, y + h * 0.46),
                  (x + 62, y + h * 0.72)], fill=(190, 200, 210))

def scene_clipper(draw, box):
    x, y, w, h = box
    draw.rectangle([x, y, x + w, y + h], fill=(8, 12, 28))
    for sx, sy in [(x + 20, y + 14), (x + 60, y + 30), (x + 150, y + 12),
                   (x + 180, y + 40), (x + 100, y + 48), (x + 30, y + 52)]:
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    # Earth arc bottom-left
    draw.ellipse([x - 60, y + h - 30, x + 110, y + h + 90], fill=(30, 110, 190))
    draw.ellipse([x - 40, y + h - 18, x + 90, y + h + 70], fill=(46, 140, 210))
    draw.ellipse([x - 10, y + h - 6, x + 40, y + h + 30], fill=(60, 160, 90))
    # spacecraft with solar wings
    cx, cy = x + w - 62, y + 34
    draw.rectangle([cx - 34, cy - 4, cx - 8, cy + 4], fill=(40, 90, 180))
    draw.rectangle([cx + 8, cy - 4, cx + 34, cy + 4], fill=(40, 90, 180))
    for i in range(3):
        draw.line([(cx - 30 + i * 10, cy - 4), (cx - 30 + i * 10, cy + 4)],
                  fill=(120, 170, 240), width=1)
        draw.line([(cx + 12 + i * 10, cy - 4), (cx + 12 + i * 10, cy + 4)],
                  fill=(120, 170, 240), width=1)
    draw.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(200, 200, 200))
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(250, 204, 60))
    # dashed trajectory
    for i in range(6):
        t = i / 5
        px = int(x + 20 + (cx - x - 30) * t)
        py = int(y + h - 20 - (y + h - 20 - cy) * t * t)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))

def scene_chess(draw, box):
    x, y, w, h = box
    scene_sky(draw, box, top=(210, 210, 205), bottom=(240, 238, 232))
    # board
    bs = min(w - 70, h - 14)
    bx, by = x + 8, y + (h - bs) // 2
    cell = bs // 4
    for r in range(4):
        for c in range(4):
            col = (240, 230, 210) if (r + c) % 2 == 0 else (60, 50, 40)
            draw.rectangle([bx + c * cell, by + r * cell,
                            bx + (c + 1) * cell, by + (r + 1) * cell], fill=col)
    draw.rectangle([bx, by, bx + bs, by + bs], outline=(40, 30, 20), width=2)
    # king + queen pieces
    def piece(px, py, s, col):
        draw.ellipse([px - s // 2, py - s // 2, px + s // 2, py + s // 2],
                     fill=col, outline=(20, 20, 20), width=1)
        draw.rectangle([px - s // 3, py - s // 2 - 4, px + s // 3, py - s // 2],
                       fill=col, outline=(20, 20, 20), width=1)
    piece(bx + cell // 2, by + cell // 2, cell - 6, (255, 255, 255))
    piece(bx + 2 * cell + cell // 2, by + cell + cell // 2, cell - 6, (30, 30, 30))
    piece(bx + 3 * cell + cell // 2, by + 3 * cell + cell // 2, cell - 8,
          (255, 255, 255))
    # clock
    cx, cy = x + w - 34, y + h // 2
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 255, 255),
                 outline=(40, 40, 40), width=3)
    draw.line([(cx, cy), (cx, cy - 16)], fill=(40, 40, 40), width=2)
    draw.line([(cx, cy), (cx + 12, cy + 6)], fill=(40, 40, 40), width=2)
    draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(178, 34, 34))

SCENES = {
    "kim": scene_kim, "un": scene_un, "kyiv": scene_kyiv, "boat": scene_boat,
    "tanker": scene_tanker, "capitol": scene_capitol, "border": scene_border,
    "parliament": scene_parliament, "mountain": scene_mountain,
    "bus": scene_bus, "tent": scene_tent, "clipper": scene_clipper,
    "chess": scene_chess,
}

# ---------------------------------------------------------------- layout

def draw_masthead(draw):
    draw.text((M, 4), "THE WORLD IN ONE DAY", font=F_KICK, fill=RED)
    right = "46 STORIES · 9 REGIONS · THU 3 DEC 2026"
    draw.text((W - M - draw.textlength(right, font=F_KICK), 4), right,
              font=F_KICK, fill=INK)
    draw.line([(M, 20), (W - M, 20)], fill=INK, width=2)
    draw.text((M, 24), "Thursday 3 December 2026", font=F_TITLE, fill=INK)
    draw.text((M, 68),
              "Kim ends his Beijing visit; the UN charges war crimes in Lebanon; "
              "Kyiv is hit again.",
              font=F_SUB, fill=DARKRED)
    draw.line([(M, 92), (W - M, 92)], fill=INK, width=1)

def draw_statbar(draw):
    counts = region_counts()
    y0, y1 = 96, 118
    x0 = M
    cells = [
        ("46", "STORIES"),
        ("9", "REGIONS"),
        (str(source_count()), "SOURCES"),
        (str(field_count()), "FIELDS"),
    ]
    cw = (W - 2 * M) // len(cells)
    for i, (num, lab) in enumerate(cells):
        x = x0 + i * cw
        draw.rectangle([x, y0, x + cw - 4, y1], outline=INK, width=1)
        draw.text((x + 8, y0 + 3), num, font=F_STAT, fill=RED)
        draw.text((x + 8 + draw.textlength(num, font=F_STAT) + 8, y0 + 5),
                  lab, font=F_KICK, fill=INK)
    # region breakdown line
    parts = [f"{r} {counts[r]}" for r in REGION_ORDER]
    line = " · ".join(parts)
    draw.text((M, 122), line, font=F_KICK, fill=RED)

TIMELINE = [
    ("OVERNIGHT", "Kim ends Beijing visit"),
    ("MORNING", "Kyiv hit, 8 dead"),
    ("MIDDAY", "Glasgow hit, oil $96"),
    ("AFTERNOON", "Epstein bill to Trump"),
    ("EVENING", "Estonia border shut"),
    ("TONIGHT", "Gukesh Game 8 today"),
]

def draw_timeline(draw):
    y0, y1 = 140, 162
    cw = (W - 2 * M) // len(TIMELINE)
    for i, (lab, txt) in enumerate(TIMELINE):
        x = M + i * cw
        draw.rectangle([x, y0, x + cw - 2, y1], outline=INK, width=1)
        draw.text((x + 5, y0 + 2), lab, font=F_KICK, fill=RED)
        small = fit_lines(draw, txt, F_TINY, cw - 12, 1)
        if small:
            draw.text((x + 5, y0 + 13), small[0], font=F_TINY, fill=INK)

NUMBERS = [
    ("24", "killed across Ukraine"),
    ("224", "feared dead off Mauritania"),
    ("4,000+", "Lebanon toll since March"),
    ("$96", "Brent crude"),
    ("363–166", "Delhi lower-house vote"),
    ("20:14 UTC", "Clipper closest approach"),
]

def draw_numbers(draw):
    y0, y1 = 166, 200
    cw = (W - 2 * M) // len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        x = M + i * cw
        draw.rectangle([x, y0, x + cw - 2, y1], fill=NAVY)
        fnt = F_NUM if draw.textlength(num, font=F_NUM) <= cw - 14 else F_NUM_SM
        draw.text((x + (cw - 2 - draw.textlength(num, font=fnt)) // 2, y0 + 4),
                  num, font=fnt, fill=(255, 255, 255))
        lines = fit_lines(draw, lab, F_TINY, cw - 12, 1)
        if lines:
            draw.text((x + (cw - 2 - draw.textlength(lines[0], font=F_TINY)) // 2,
                       y0 + 26), lines[0], font=F_TINY, fill=(200, 215, 235))

def draw_hero(draw, story, box):
    x, y, w, h = box
    panel_border(draw, (x, y, x + w, y + h))
    # scene
    sx, sy, sw, sh = x + 1, y + 1, w - 2, 132
    draw.rectangle([sx, sy, sx + sw, sy + sh], fill=SKY)
    draw_scene(draw, SCENES[story["scene"]], (sx, sy, sw, sh))
    if story.get("chip"):
        chip_on_scene(draw, (sx, sy, sw, sh), story["chip"])
    cy = sy + sh + 4
    draw.text((x + 6, cy), story["kicker"], font=F_KICK, fill=RED)
    cy += 13
    for ln in fit_lines(draw, story["head"], F_HEAD, w - 12, 2):
        draw.text((x + 6, cy), ln, font=F_HEAD, fill=INK)
        cy += 17
    for ln in fit_lines(draw, story["body"], F_BODY, w - 12, 3):
        draw.text((x + 6, cy), ln, font=F_BODY, fill=INK)
        cy += 13
    cy += 1
    for ln in fit_lines(draw, story["why"], F_BODY_SM, w - 12, 2):
        draw.text((x + 6, cy), ln, font=F_BODY_SM, fill=(60, 60, 60))
        cy += 12
    # source + badge pinned to the bottom
    draw.text((x + 6, y + h - 16), "SOURCE: " + story["src"], font=F_SRC,
              fill=(80, 80, 80))
    bw = int(draw.textlength(story["cert"], font=F_BADGE)) + 12
    badge(draw, x + w - bw - 6, y + h - 17, story["cert"],
          BADGE_FILL[story["cert"]])

def draw_medium(draw, story, box):
    x, y, w, h = box
    panel_border(draw, (x, y, x + w, y + h))
    # Scene 50px; kicker 11; head 2 lines at 14; body 2 lines at 11;
    # source pinned at the bottom. Worst case ends at 50+2+11+28+22 = 113,
    # source sits at y+h-14 = 118, so nothing ever collides.
    sx, sy, sw, sh = x + 1, y + 1, w - 2, 50
    draw.rectangle([sx, sy, sx + sw, sy + sh], fill=SKY)
    draw_scene(draw, SCENES[story["scene"]], (sx, sy, sw, sh))
    if story.get("chip"):
        chip_on_scene(draw, (sx, sy, sw, sh), story["chip"])
    if story.get("datetag"):
        tag = story["datetag"]
        tw = int(draw.textlength(tag, font=F_BADGE)) + 10
        draw.rounded_rectangle([sx + 4, sy + 4, sx + 4 + tw, sy + 18], radius=3,
                               fill=(178, 34, 34))
        draw.text((sx + 9, sy + 6), tag, font=F_BADGE, fill=(255, 255, 255))
    cy = sy + sh + 2
    draw.text((x + 5, cy), story["kicker"], font=F_KICK, fill=RED)
    cy += 11
    for ln in fit_lines(draw, story["head"], F_HEAD_SM, w - 10, 2):
        draw.text((x + 5, cy), ln, font=F_HEAD_SM, fill=INK)
        cy += 14
    for ln in fit_lines(draw, story["body"], F_BODY_SM, w - 10, 2):
        draw.text((x + 5, cy), ln, font=F_BODY_SM, fill=INK)
        cy += 11
    draw.text((x + 5, y + h - 14), "SOURCE: " + story["src"], font=F_SRC,
              fill=(80, 80, 80))
    bw = int(draw.textlength(story["cert"], font=F_BADGE)) + 12
    badge(draw, x + w - bw - 5, y + h - 15, story["cert"],
          BADGE_FILL[story["cert"]])

# ---------------------------------------------------------------- bottom

# Rough continent outlines, in fractions of the map box.
CONTINENTS = [
    [(0.02, 0.18), (0.10, 0.08), (0.24, 0.10), (0.30, 0.20), (0.26, 0.32),
     (0.16, 0.38), (0.08, 0.34), (0.02, 0.26)],
    [(0.24, 0.48), (0.32, 0.46), (0.36, 0.58), (0.30, 0.74), (0.26, 0.62)],
    [(0.46, 0.10), (0.56, 0.08), (0.60, 0.16), (0.56, 0.24), (0.48, 0.22),
     (0.44, 0.16)],
    [(0.44, 0.34), (0.56, 0.32), (0.62, 0.42), (0.58, 0.58), (0.50, 0.64),
     (0.44, 0.50)],
    [(0.60, 0.10), (0.86, 0.08), (0.95, 0.20), (0.88, 0.36), (0.78, 0.44),
     (0.68, 0.38), (0.60, 0.26)],
    [(0.82, 0.58), (0.92, 0.56), (0.94, 0.64), (0.86, 0.68), (0.80, 0.62)],
]

# (number, x-fraction, y-fraction) of each pictured story's pin.
PINS = [
    (1, 0.80, 0.28), (2, 0.575, 0.35), (3, 0.56, 0.20), (4, 0.43, 0.46),
    (5, 0.65, 0.42), (6, 0.18, 0.30), (7, 0.575, 0.13), (8, 0.70, 0.44),
    (9, 0.88, 0.64), (10, 0.76, 0.45), (11, 0.55, 0.42), (12, 0.40, 0.55),
    (13, 0.485, 0.26),
]

PIN_LEGEND = ("1 Beijing · 2 Lebanon · 3 Kyiv · 4 Mauritania · 5 Hormuz · "
              "6 Washington · 7 Estonia · 8 Delhi · 9 Bougainville · "
              "10 Myanmar · 11 Gaza · 12 W. Africa · 13 Geneva")

def draw_map(draw, box):
    x, y, w, h = box
    panel_border(draw, (x, y, x + w, y + h))
    draw.text((x + 6, y + 4), "WHERE IT HAPPENED — PINS 1–13", font=F_KICK,
              fill=RED)
    mx, my, mw, mh = x + 4, y + 18, w - 8, h - 54
    draw.rectangle([mx, my, mx + mw, my + mh], fill=(214, 226, 232))
    for poly in CONTINENTS:
        pts = [(mx + fx * mw, my + fy * mh) for fx, fy in poly]
        draw.polygon(pts, fill=(206, 192, 158), outline=(160, 148, 118))
    for num, fx, fy in PINS:
        px, py = mx + fx * mw, my + fy * mh
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(200, 30, 30),
                     outline=(255, 255, 255), width=1)
        label = str(num)
        draw.text((px - draw.textlength(label, font=F_BADGE) / 2, py - 6),
                  label, font=F_BADGE, fill=(255, 255, 255))
    ly = my + mh + 4
    for ln in fit_lines(draw, PIN_LEGEND, F_TINY, w - 12, 3):
        draw.text((x + 6, ly), ln, font=F_TINY, fill=INK)
        ly += 10

def draw_also(draw, box):
    x, y, w, h = box
    panel_border(draw, (x, y, x + w, y + h))
    draw.text((x + 6, y + 4), "AND ALSO — STORIES 14–46", font=F_KICK, fill=RED)
    col_w = (w - 12) // 2
    half = (len(ALSO) + 1) // 2
    for col in range(2):
        cx = x + 6 + col * col_w
        items = ALSO[col * half:(col + 1) * half]
        cy = y + 18
        for i, (region, text, src) in enumerate(items):
            n = 14 + col * half + i
            line = f"{n} {text} — {src}"
            lines = fit_lines(draw, line, F_TINY, col_w - 6, 1)
            if lines:
                draw.text((cx, cy), lines[0], font=F_TINY, fill=INK)
            cy += 10

DATE_CHECK_EXCLUDED = (
    "× Alaska 7.5 quake, tsunami warning — 29–30 Nov · × Mexico 6.8 quake, "
    "Chiapas — 30 Nov · × China space-weapon test — first reported 1 Dec · "
    "× Gaia Data Release 4 unveiled — 2 Dec")
DATE_CHECK_FRAMING = (
    "COUNTED FROM THEIR 3 DECEMBER ANGLE: Buffett died 1 Dec — today is the "
    "tributes · Kyiv was struck 2 Dec — today Kyiv counts the dead · UN "
    "Lebanon report Tue 1 Dec — Türk urged action Wed · West Bank churches "
    "attacked 1 Dec — Pope spoke Wed 2 Dec · Myanmar bus crash 29 Nov — "
    "toll confirmed 30 Nov")

def draw_datecheck(draw, box):
    x, y, w, h = box
    draw.rectangle([x, y, x + w, y + h], outline=RED, width=2)
    draw.text((x + 6, y + 3), "DATE CHECK — THESE ARE NOT 3 DECEMBER",
              font=F_KICK, fill=RED)
    cy = y + 16
    for ln in fit_lines(draw, DATE_CHECK_EXCLUDED, F_TINY, w - 12, 2):
        draw.text((x + 6, cy), ln, font=F_TINY, fill=INK)
        cy += 11
    for ln in fit_lines(draw, DATE_CHECK_FRAMING, F_TINY, w - 12, 2):
        draw.text((x + 6, cy), ln, font=F_TINY, fill=INK)
        cy += 11

def draw_footer(draw, y):
    draw.text((M, y),
              "Every story happened or was first reported on Thursday 3 December "
              "2026 unless date-noted. Sources are named on each story.",
              font=F_FOOT, fill=INK)
    draw.text((M, y + 11),
              "HOW SURE: OFFICIAL = authority's word · CONFIRMED = 2+ major "
              "outlets · REPORTED = one outlet · CLAIM = one side, unverified · "
              "TODAY = happening today. Scenes are drawn, not photographs.",
              font=F_FOOT, fill=INK)
    draw.text((M, y + 22), "Times UTC.", font=F_FOOT, fill=(100, 100, 100))

# ---------------------------------------------------------------- build

def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_statbar(draw)
    draw_timeline(draw)
    draw_numbers(draw)
    # heroes: 3 columns
    hw = (W - 2 * M - 8) // 3
    hy, hh = 204, 264
    for i, story in enumerate(HEROES):
        hx = M + i * (hw + 4)
        draw_hero(draw, story, (hx, hy, hw, hh))
    # medium: two rows of five
    mw = (W - 2 * M - 16) // 5
    mh = 132
    for row in range(2):
        for col in range(5):
            story = MEDIUM[row * 5 + col]
            mx = M + col * (mw + 4)
            my = 472 + row * (mh + 4)
            draw_medium(draw, story, (mx, my, mw, mh))
    # bottom: map + ALSO list
    draw_map(draw, (M, 744, 330, 186))
    draw_also(draw, (M + 334, 744, W - 2 * M - 334, 186))
    draw_datecheck(draw, (M, 934, W - 2 * M, 52))
    draw_footer(draw, 990)
    return img

if __name__ == "__main__":
    build().save("entry.png", optimize=True)
    print("wrote entry.png")
