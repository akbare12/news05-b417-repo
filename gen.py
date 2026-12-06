#!/usr/bin/env python3
"""Render the 5 December 2026 news-image entry (1024x1024)."""
from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W = H = 1024
INK = (24, 28, 38); CREAM = (246, 238, 218); PAPER = (252, 248, 236)
NAVY = (13, 34, 64); TEAL = (0, 105, 110); RED = (190, 32, 38)
GOLD = (232, 164, 32); GREEN = (28, 128, 74); AMBER = (196, 116, 10)
GREY = (92, 98, 110); WHITE = (255, 255, 255)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(path, size): return ImageFont.truetype(path, size)
def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines
def text(d, x, y, s, font, fill=INK, width=None, lh=None, max_lines=9):
    lh = lh or int(font.size * 1.18)
    lines = wrap(d, s, font, width) if width else [s]
    for line in lines[:max_lines]:
        d.text((x, y), line, font=font, fill=fill); y += lh
    return y
def pill(d, x, y, label):
    col = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED}[label]
    f = F(SANSB, 10); w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 17], 8, fill=col)
    d.text((x + 7, y + 3), label, font=f, fill=WHITE)
    return x + w
def num(d, x, y, n, col=RED, r=15):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=col)
    f = F(SANSB, 15 if n < 10 else 13)
    s = str(n); tw = d.textlength(s, font=f)
    d.text((x + r - tw / 2, y + r - 9), s, font=f, fill=WHITE)

def scene(d, kind, x, y, w, h, sky, ground):
    d.rectangle([x, y, x + w, y + h], fill=sky)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=ground)
    d.ellipse([x + w * 0.78, y + 8, x + w * 0.78 + 30, y + 38], fill=(250, 205, 80))
    if kind in ("drones", "clock", "ballot"):
        for i in range(5):  # distant blocks / hills
            bx = x + 6 + i * w / 5
            d.rectangle([bx, y + h * (0.42 + 0.06 * (i % 2)), bx + w / 7, y + h * 0.74], fill=(40, 52, 72))
    cx, cy = x + w / 2, y + h * 0.52
    if kind in ("jet", "missile"):
        d.polygon([(x+18, cy+16), (cx, cy-22), (x+w-16, cy+10), (cx+8, cy+18)], fill=(235,240,245), outline=INK)
        d.polygon([(cx-8, cy-4), (cx+22, cy-30), (cx+30, cy-2)], fill=RED)
        d.line([x+14, cy+30, cx-20, cy+8], fill=WHITE, width=4)
    elif kind in ("fire", "blast"):
        for dx, s, c in [(-34,44,RED),(-8,62,(240,120,20)),(20,48,GOLD)]:
            d.polygon([(cx+dx, y+h*0.78),(cx+dx+s/2, y+h*0.78-s),(cx+dx+s, y+h*0.78)], fill=c)
        d.ellipse([cx-46, y+10, cx+52, y+44], fill=(70,70,78))
    elif kind == "ballot":
        d.rounded_rectangle([cx-52, cy-6, cx+52, y+h*0.86], 6, fill=WHITE, outline=INK, width=3)
        d.rectangle([cx-34, cy+8, cx+34, cy+16], fill=INK)
        d.ellipse([cx-16, cy-42, cx+16, cy-10], fill=(245,245,245), outline=INK, width=3)
        d.polygon([(cx-60, y+h*0.86),(cx, cy+18),(cx+60, y+h*0.86)], fill=TEAL)
    elif kind == "chart":
        pts = [(x+14+i*(w-28)/6, y+h*0.30+((i*i*7) % 34)) for i in range(7)]
        d.line(pts, fill=RED, width=5)
        d.ellipse([cx-27, cy-27, cx+27, cy+27], fill=GOLD, outline=INK, width=3)
        d.text((cx-10, cy-17), "B", font=F(SANSB, 30), fill=INK)
    elif kind == "ship":
        d.polygon([(x+18, y+h*0.72),(x+w-18, y+h*0.72),(x+w-44, y+h*0.88),(x+44, y+h*0.88)], fill=(30,44,66))
        d.rectangle([cx-42, cy-8, cx+42, y+h*0.72], fill=(210,80,40))
        d.rectangle([cx+24, cy-34, cx+48, cy-6], fill=WHITE, outline=INK)
        for i in range(4): d.arc([x+16+i*w/4, y+h*0.84, x+56+i*w/4, y+h*0.98], 0, 180, fill=WHITE, width=3)
    elif kind == "pylon":
        d.line([cx, y+12, cx-42, y+h*0.88], fill=INK, width=5); d.line([cx, y+12, cx+42, y+h*0.88], fill=INK, width=5)
        d.line([x+16, y+26, x+w-16, y+26], fill=INK, width=4); d.line([x+16, y+44, x+w-16, y+44], fill=INK, width=3)
        d.polygon([(cx+18, cy-24),(cx+2, cy+12),(cx+16, cy+12),(cx-4, cy+38),(cx+34, cy-2),(cx+18, cy-2)], fill=GOLD, outline=INK)
    elif kind == "mine":
        d.polygon([(x+10, y+h*0.82),(cx-20, y+18),(cx+56, y+h*0.82)], fill=(122,84,52))
        d.ellipse([cx-24, cy+8, cx+24, y+h*0.86], fill=(28,24,22))
        d.line([cx-24, cy+8, cx+24, cy+8], fill=GOLD, width=5)
    elif kind == "podium":
        d.rectangle([cx-58, cy+8, cx+58, y+h*0.88], fill=NAVY)
        d.ellipse([cx-17, cy-40, cx+17, cy-6], fill=(238,196,160), outline=INK, width=2)
        d.polygon([(cx-30, cy+10),(cx, cy-10),(cx+30, cy+10)], fill=(40,40,52))
        d.line([cx+34, cy-22, cx+58, cy+8], fill=INK, width=4)
    elif kind == "clock":
        d.ellipse([cx-38, cy-40, cx+38, cy+36], fill=WHITE, outline=INK, width=5)
        d.line([cx, cy-2, cx, cy-30], fill=INK, width=5); d.line([cx, cy-2, cx+24, cy+8], fill=RED, width=5)
        d.rectangle([x+18, y+h*0.80, x+w-18, y+h*0.90], fill=(52,58,70))
    elif kind == "forum":
        for i in range(4): d.rectangle([x+22+i*(w-44)/4, cy-18, x+38+i*(w-44)/4, y+h*0.86], fill=WHITE)
        d.polygon([(x+12, cy-18),(cx, y+10),(x+w-12, cy-18)], fill=GOLD, outline=INK)
        d.rectangle([x+14, y+h*0.84, x+w-14, y+h*0.92], fill=NAVY)
    else:  # skyline / drones
        for i in range(6):
            dx, dy = x + 22 + i * (w - 44) / 5, y + 18 + (i % 3) * 15
            d.line([dx-11, dy, dx+11, dy], fill=INK, width=3); d.line([dx, dy-8, dx, dy+8], fill=INK, width=3)
            d.ellipse([dx-4, dy-4, dx+4, dy+4], fill=RED)

def hero(d, x, y, w, h, n, kicker, head, subs, status, kind, sky, ground):
    d.rounded_rectangle([x, y, x+w, y+h], 10, fill=PAPER, outline=(190,178,150), width=2)
    scene(d, kind, x+8, y+8, 196, h-16, sky, ground)
    tx = x + 216
    num(d, tx, y+10, n)
    d.text((tx+40, y+14), kicker, font=F(SANSB, 12), fill=TEAL)
    pill(d, x+w-118, y+10, status)
    yy = text(d, tx, y+42, head, F(SERIF, 24), INK, w-228, 28, 2)
    for sn, s in subs:
        d.text((tx, yy+2), f"{sn}.", font=F(SANSB, 14), fill=RED)
        yy = text(d, tx+34, yy+2, s, F(SANS, 14), (52,56,66), w-262, 17, 1)

def card(d, x, y, w, h, n, kicker, head, sub, status, kind, sky, ground):
    d.rounded_rectangle([x, y, x+w, y+h], 8, fill=PAPER, outline=(190,178,150), width=2)
    scene(d, kind, x+5, y+5, w-10, 40, sky, ground)
    num(d, x+7, y+49, n, TEAL, 12)
    d.text((x+36, y+52), kicker, font=F(SANSB, 10), fill=GREY)
    pill(d, x+w-92, y+50, status)
    yy = text(d, x+8, y+76, head, F(SANSB, 15), INK, w-16, 17, 2)
    if sub:
        for line in sub.split("\n"):
            yy = text(d, x+8, yy+1, line, F(SANS, 11), (62,66,76), w-16, 13, 1)

def world_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x+w, y+h], 10, fill=(16, 62, 96), outline=NAVY, width=2)
    d.text((x+12, y+8), "WHERE IT HAPPENED  •  pins = story numbers", font=F(SANSB, 12), fill=WHITE)
    # stylised continents (lon/lat-ish blobs inside the panel)
    land = (222, 205, 158)
    blobs = [
        [(28,70),(86,52),(118,74),(104,108),(72,104),(58,132),(38,112)],          # N America
        [(76,138),(104,132),(112,168),(92,208),(78,176)],                            # S America
        [(150,58),(196,48),(224,66),(210,92),(168,94),(148,78)],                     # Europe/Russia
        [(158,104),(196,98),(214,128),(198,178),(176,196),(160,150)],                # Africa
        [(222,76),(282,62),(306,92),(282,122),(244,116),(224,100)],                  # Asia
        [(262,150),(300,146),(308,172),(278,184),(260,170)],                         # SE Asia/Oceania
    ]
    for b in blobs:
        d.polygon([(x+px*w/328, y+26+py*(h-40)/230) for px, py in b], fill=land)
    pins = [(1,186,86),(5,152,128),(9,66,96),(12,252,122),(15,294,102),(16,222,124),
            (17,266,92),(21,206,66),(23,236,136),(25,262,112),(26,240,58),(27,94,80),(33,212,100)]
    for n, px, py in pins:
        cx, cy = x+px*w/328, y+26+py*(h-40)/230
        d.ellipse([cx-10, cy-10, cx+10, cy+10], fill=RED, outline=WHITE, width=2)
        f = F(SANSB, 11 if n < 10 else 9); s = str(n)
        d.text((cx-d.textlength(s, font=f)/2, cy-7), s, font=f, fill=WHITE)

def render(path="entry.png"):
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    # masthead: navy slab, red spine, cream date block (distinct macro geometry)
    d.rectangle([0, 0, W, 112], fill=NAVY); d.rectangle([0, 0, 18, 112], fill=RED)
    d.text((34, 12), "THE WORLD TODAY", font=F(SERIF, 46), fill=WHITE)
    d.text((36, 68), "36 stories  •  13 pictured  •  every number checked against the day", font=F(SANSB, 16), fill=(190, 214, 235))
    d.rounded_rectangle([716, 10, 1010, 102], 8, fill=CREAM)
    d.text((736, 16), "Saturday", font=F(SERIF, 34), fill=RED)
    d.text((736, 56), "5 December 2026", font=F(SERIF, 27), fill=NAVY)
    # ticker
    d.rectangle([0, 112, W, 138], fill=RED)
    d.text((14, 117), "KYIV BARRAGE  •  GAMBIA VOTES  •  FORT HOOD 1PM CST  •  F-16 CLAIM  •  FUJIAN 26  •  BTC BELOW $50K",
           font=F(SANSB, 15), fill=WHITE)
    # KPI strip, shuffled order
    kpis = [("26", "Fujian deaths"), ("1.15M", "Gambia voters"), ("1961", "last US execution"),
            ("123", "drones over Kyiv"), ("3rd", "night over Riyadh"), ("4", "killed Kyiv / Kaniv"),
            ("25", "cruise missiles")]
    kw = W / 7
    for i, (big, lab) in enumerate(kpis):
        x = i * kw
        d.rectangle([x, 138, x+kw-2, 194], fill=TEAL if i % 2 else (255, 251, 238))
        col = WHITE if i % 2 else NAVY
        d.text((x+10, 142), big, font=F(SERIF, 28), fill=col)
        text(d, x+10, 174, lab, F(SANSB, 10.5), col, kw-18, 12, 1)
    # heroes (left) + map / ALSO (right)
    hero(d, 10, 202, 668, 132, 1, "UKRAINE • WAR", "Kyiv hit by Russian barrage",
         [(2, "25 cruise missiles in the same attack"), (3, "4 killed across Kyiv and Kaniv"),
          (4, "Kaniv dam hit, traffic closed — CLAIM")], "CONFIRMED", "drones", (150,180,215), (70,86,70))
    hero(d, 10, 342, 668, 132, 5, "GAMBIA • ELECTION", "Gambia votes for president",
         [(6, "President Barrow seeks 3rd term"), (7, "1.15M voters registered"),
          (8, "7 candidates on the ballot")], "CONFIRMED", "ballot", (250,220,150), (64,140,84))
    hero(d, 10, 482, 668, 132, 9, "USA • MILITARY JUSTICE", "Fort Hood firing squad 1pm",
         [(10, "First US military execution since 1961"),
          (11, "Hasan, 1pm CST scheduled; 2009 killed 13")], "CONFIRMED", "clock", (205,190,170), (92,84,72))
    world_map(d, 686, 202, 328, 238)
    d.rounded_rectangle([686, 448, 1014, 614], 10, fill=NAVY)
    d.text((700, 456), "ALSO TODAY", font=F(SERIF, 20), fill=GOLD)
    also = [(28, "Farasan pier hit, limited", "REPORTED"), (29, "Reko Diq: ~24-30 hostages", "REPORTED"),
            (30, "Bitcoin ~$41-45k intraday", "REPORTED"), (31, "Doha: Iran / US stalemate", "REPORTED"),
            (32, "Sarov radiation normal", "REPORTED"), (33, "Hezbollah protest campaign", "REPORTED"),
            (34, "Artex hack claim", "CLAIM"), (35, "China denies the Artex claim", "CLAIM"),
            (36, "Gambia votes by marbles", "CONFIRMED")]
    yy = 486
    for n, s, st in also:
        d.text((700, yy), f"{n}.", font=F(SANSB, 12.5), fill=GOLD)
        text(d, 730, yy, s, F(SANS, 12), WHITE, 196, 15, 1)
        d.text((934, yy+1), st, font=F(SANSB, 9), fill=(170,220,190) if st == "CONFIRMED" else (250,200,120) if st == "REPORTED" else (255,150,150))
        yy += 14
    # ten pictured cards = 13 pictured with heroes
    cards = [
        (12, "HORMUZ", "F-16 down off Oman", "13. Pilot rescued by drone boat\n14. Cause disputed — CLAIM", "CLAIM", "jet", (170,210,235), (30,90,130)),
        (15, "FUJIAN", "Tunnel fire kills 26", "Truck fire in tunnel", "CONFIRMED", "fire", (90,80,90), (50,44,48)),
        (16, "RIYADH", "Missile downed", "3rd night over Riyadh", "REPORTED", "missile", (250,205,160), (150,110,70)),
        (17, "REKO DIQ", "Mine attack kills 5", "18. 950+ people secured", "REPORTED", "mine", (235,205,165), (130,92,58)),
        (19, "MARKETS", "Bitcoin below $50k", "20. Quantum/AI fears", "REPORTED", "chart", (250,240,210), (210,190,150)),
        (21, "UKRAINE", "All-day power cuts", "22. After strikes on the grid", "CONFIRMED", "pylon", (190,205,225), (80,96,84)),
        (23, "DOHA", "Doha Forum opens", "24. Araghchi among speakers", "REPORTED", "forum", (215,230,240), (120,140,150)),
        (25, "FUJAIRAH", "Tankers hit, on fire", "Off Fujairah, near Hormuz", "REPORTED", "ship", (165,205,230), (28,96,140)),
        (26, "SAROV", "Explosion kills 5", "Radiation reported normal (#32)", "REPORTED", "blast", (200,200,210), (90,92,100)),
        (27, "USA", "Waltz press secretary", "Named to the role", "REPORTED", "podium", (220,225,240), (90,100,130)),
    ]
    for i, c in enumerate(cards):
        card(d, 10 + (i % 5) * 202, 622 + (i // 5) * 136, 196, 130, *c)
    # footer: DATE CHECK + legend
    d.rounded_rectangle([10, 892, 610, 1014], 10, fill=(255, 244, 214), outline=GOLD, width=2)
    d.text((24, 900), "DATE CHECK — not 5 December leads", font=F(SANSB, 16), fill=RED)
    text(d, 24, 926, "Bolton 6 months, US jobs −6,000 and Tunisia 23 dead are 4 Dec finals, kept out of today's leads.",
         F(SANS, 14.5), INK, 572, 18, 2)
    text(d, 24, 966, "Hormuz cause and Kaniv dam stay CLAIM until settled. Fort Hood is scheduled, not yet carried out.",
         F(SANS, 14.5), INK, 572, 18, 2)
    d.rounded_rectangle([618, 892, 1014, 1014], 10, fill=PAPER, outline=(190,178,150), width=2)
    d.text((632, 900), "HOW TO READ", font=F(SANSB, 16), fill=NAVY)
    xx = 632
    for lab in ("CONFIRMED", "REPORTED", "CLAIM"): xx = pill(d, xx, 926, lab) + 8
    text(d, 632, 950, "Status on every story. Pins match numbers. Sources: wire and official reports, cross-checked.",
         F(SANS, 13.5), (62,66,76), 368, 17, 3)
    img.save(path)
    return path

if __name__ == "__main__":
    render(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    print("entry.png written")
