#!/usr/bin/env python3
"""Render the b848 charcoal map-right news page for Friday 4 December 2026."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (18, 20, 24)
PANEL = (29, 32, 40)
PANEL2 = (36, 39, 49)
INK = (243, 236, 220)
MUT = (178, 182, 194)
AMBER = (245, 185, 66)
RED = (228, 87, 46)
TEAL = (46, 196, 182)
BLUE = (86, 164, 255)
GREEN = (122, 199, 79)
PINK = (240, 120, 170)
FD = "/usr/share/fonts/truetype/noto/"

def font(size, bold=False, cond=True):
    if cond:
        name = "NotoSans-CondensedBold.ttf" if bold else "NotoSans-Condensed.ttf"
    else:
        name = "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"
    return ImageFont.truetype(FD + name, size)

HEROES = [
    (1, "INDONESIA · PAPUA", "62 dead in Papua, 2 in Kendari",
     "Police said Friday: 69 injured and 11,111 displaced; Wamena recorded 39 dead. The main unrest was 1-2 Dec.",
     "Reuters · AP", "OFFICIAL", (62, 104, 74), GREEN),
    (5, "IRAN · STRAIT OF HORMUZ", "IRGC claims 3 tankers hit mines",
     "Claimed overnight fires: two north of Khasab, one near Musandam. Not independently verified.",
     "AP · Arab News", "CLAIM", (46, 78, 118), RED),
    (9, "MARKETS · CRYPTO", "Bitcoin tests the $50,000 line",
     "Near $51,100 on Friday, lowest since Aug 2024. US spot Bitcoin ETFs lost $715.6m on Thursday.",
     "CoinDesk · Reuters", "FRIDAY SNAPSHOT", (118, 88, 38), AMBER),
]

SCENES = [
    (2, "RUSSIA · SAROV", "5 workers die at nuclear site",
     "Thu-night conventional ammo blast; radiation normal Fri. Reuters · AP", "Reuters · AP", RED),
    (3, "UKRAINE · WAR", "Explosives plant struck",
     "Sverdlov plant hit overnight; two industrial sites damaged. Reuters", "Reuters · Ukraine GS", AMBER),
    (4, "GAZA · AID", "Camps called 'disaster zones'",
     "Fri call to move higher; 22,500 tents flooded/damaged Thu. Anadolu", "Anadolu · ANTARA", BLUE),
    (6, "RUSSIA · UK / FRANCE", "Transcript row escalates",
     "UK envoy: transcript fake; Paris summoned Russian official. Reuters", "Reuters · AP", PINK),
    (7, "UNITED STATES · JOBS", "Payrolls fall 6,000 in Nov",
     "Forecast +90,000; jobless 4.0%. Oct revised +144,000. Reuters · BLS", "Reuters · BLS", TEAL),
    (8, "INDIA · RATES", "RBI hikes repo rate to 6.00%",
     "Up 50bp, MPC 5-1; Oct inflation 6.09%, above 6% cap. RBI · Reuters", "RBI · Reuters", GREEN),
    (10, "TECH · OPENAI", "Revenue flat near $50 billion",
     "WSJ annualised to Nov, ~20% under Q4 target; Nvidia -4%. WSJ", "WSJ · Investopedia", BLUE),
    (11, "SOUTH KOREA · COURTS", "Yoon sentence cut to 23 years",
     "Seoul appeal Fri; Kim also 23 years, Yeo 10 years. Reuters · Yonhap", "Reuters · Yonhap", AMBER),
    (12, "NORTH KOREA · SUBMARINE", "Nuclear sub in final stage",
     "8,700-ton exterior late-stage; reactor status unclear. Reuters", "Reuters · Yonhap", TEAL),
    (13, "SAUDI ARABIA · HOUTHI", "Riyadh missile intercepted",
     "2nd straight night Fri; debris injuries were Thu. Al Jazeera · SPA", "Al Jazeera · SPA", RED),
]

ALSO = [
    "OECD: world growth 3.2% in 2026 - Reuters",
    "EU: China tyre duties 23.89-24.01% - Reuters",
    "Mercosur summit amid Milei-Lula tension - Reuters",
    "Abby Choi ex-husband, 2 ex-in-laws: life - AP",
    "Paris: ~40 nations on Russia shadow fleet - Reuters",
    "Estonia: would close Baltic if attacked - DW",
    "Kyiv mourning; power 700MW of 1,600MW - Reuters",
    "Trump: Putin not expected at G20 - AP",
    "Japan: 70tn yen ($439bn) defence plan - Reuters",
    "Six EU banks: 500m+ euro defence funds - Reuters",
    "Kioxia US listing, 2.2tn yen buyback - Reuters",
    "AirAsia carbon fee RM2-RM15 from 15 Jan - AFP",
    "Sensex +0.52% to 83,796.94 - BusinessLine",
    "Verstappen FP1 1:26.381, Abu Dhabi - BBC",
    "Valverde extends Madrid deal to 2031 - Reuters",
    "Andhra reach first Syed Mushtaq final - IANS",
    "M5.3 quake NW of Lata, Solomon Is. - USGS",
]

def wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def put(d, xy, text, fnt, fill=INK, anchor="la"):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)

def panel(d, box, fill=PANEL, outline=(62, 66, 80), width=1, radius=8):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def pin_badge(d, cx, cy, num, colour, r=13):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour, outline=(10, 10, 12), width=2)
    put(d, (cx, cy + 1), str(num), font(15 if num < 10 else 13, True), (12, 13, 16), "mm")

def hero_art(d, box, num):
    x0, y0, x1, y1 = box
    if num == 1:  # Papua highlands and village
        d.rectangle(box, fill=(24, 48, 38))
        d.ellipse([x0 + 128, y0 + 8, x0 + 162, y0 + 42], fill=(250, 214, 120))
        d.polygon([(x0, y1), (x0 + 62, y0 + 34), (x0 + 118, y1)], fill=(44, 92, 62))
        d.polygon([(x0 + 62, y1), (x0 + 128, y0 + 20), (x1, y1)], fill=(58, 118, 76))
        d.polygon([(x0 + 112, y0 + 36), (x0 + 128, y0 + 20), (x0 + 144, y0 + 36)], fill=(235, 240, 230))
        for hx in (x0 + 26, x0 + 66, x0 + 106):
            d.rectangle([hx, y1 - 24, hx + 26, y1 - 8], fill=(214, 178, 128))
            d.polygon([(hx - 4, y1 - 24), (hx + 13, y1 - 38), (hx + 30, y1 - 24)], fill=(120, 72, 40))
    elif num == 5:  # tanker in the strait
        d.rectangle(box, fill=(18, 38, 62))
        for wy in range(y0 + 62, y1 - 6, 13):
            d.arc([x0 + 6, wy, x0 + 52, wy + 14], 0, 180, fill=(70, 140, 190), width=2)
            d.arc([x0 + 96, wy, x0 + 142, wy + 14], 0, 180, fill=(70, 140, 190), width=2)
        d.polygon([(x0 + 22, y0 + 58), (x0 + 148, y0 + 58), (x0 + 132, y0 + 78), (x0 + 38, y0 + 78)], fill=(38, 40, 48))
        d.rectangle([x0 + 34, y0 + 40, x0 + 138, y0 + 58], fill=(150, 52, 40))
        d.rectangle([x0 + 116, y0 + 22, x0 + 140, y0 + 42], fill=(225, 228, 232))
        for fx, fh in ((52, 34), (76, 46), (98, 30)):
            d.polygon([(x0 + fx, y0 + 42), (x0 + fx + 9, y0 + 42 - fh), (x0 + fx + 18, y0 + 42)], fill=(245, 140, 40))
            d.polygon([(x0 + fx + 5, y0 + 42), (x0 + fx + 9, y0 + 52 - fh), (x0 + fx + 13, y0 + 42)], fill=(252, 210, 90))
        d.ellipse([x0 + 138, y0 + 76, x0 + 154, y0 + 92], fill=(20, 20, 24), outline=RED, width=2)
    else:  # Bitcoin chart plunge
        d.rectangle(box, fill=(34, 28, 18))
        for gy in range(y0 + 16, y1 - 8, 22):
            d.line([x0 + 8, gy, x1 - 8, gy], fill=(84, 70, 42), width=1)
        pts = [(x0 + 12, y0 + 26), (x0 + 48, y0 + 18), (x0 + 82, y0 + 44), (x0 + 112, y0 + 40), (x0 + 148, y0 + 82)]
        d.line(pts, fill=AMBER, width=5, joint="curve")
        for px, py in pts:
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 224, 130))
        d.polygon([(x0 + 148, y0 + 92), (x0 + 136, y0 + 74), (x0 + 156, y0 + 72)], fill=RED)
        d.ellipse([x0 + 14, y0 + 58, x0 + 52, y0 + 96], fill=(247, 183, 49), outline=(160, 110, 20), width=3)
        put(d, (x0 + 33, y0 + 78), "B", font(26, True, False), (90, 60, 8), "mm")

def mini_art(d, box, num, colour):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle(box, fill=(24, 26, 34))
    if num in (2, 3):  # plant / blast
        d.rectangle([x0 + 10, cy + 4, x1 - 10, y1 - 10], fill=(90, 96, 112))
        d.rectangle([cx - 4, y0 + 22, cx + 6, cy + 6], fill=(120, 126, 142))
        for a in range(0, 360, 45):
            ex = cx + int(17 * math.cos(math.radians(a)))
            ey = y0 + 18 + int(13 * math.sin(math.radians(a)))
            d.line([cx, y0 + 18, ex, ey], fill=colour, width=3)
    elif num == 4:  # tents
        for tx in (x0 + 8, cx - 4):
            d.polygon([(tx, y1 - 12), (tx + 18, cy - 8), (tx + 36, y1 - 12)], fill=colour)
            d.polygon([(tx + 13, y1 - 12), (tx + 18, cy + 2), (tx + 23, y1 - 12)], fill=(20, 22, 28))
        d.line([x0 + 6, y1 - 10, x1 - 6, y1 - 10], fill=BLUE, width=3)
    elif num in (6, 11):  # columns / court
        d.polygon([(x0 + 8, y0 + 20), (cx, y0 + 8), (x1 - 8, y0 + 20)], fill=colour)
        for px in (x0 + 14, cx - 4, x1 - 22):
            d.rectangle([px, y0 + 24, px + 8, y1 - 16], fill=(220, 222, 228))
        d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 8], fill=colour)
    elif num in (7, 8, 10):  # chart / chip
        pts = [(x0 + 10, y0 + 18), (cx - 8, cy), (cx + 8, cy - 8), (x1 - 12, y1 - 18)]
        if num == 7:
            pts = [(x0 + 10, y0 + 16), (cx - 8, cy - 6), (cx + 8, cy + 4), (x1 - 12, y1 - 16)]
        d.line(pts, fill=colour, width=4, joint="curve")
        d.line([x0 + 8, y1 - 10, x1 - 8, y1 - 10], fill=(110, 116, 132), width=2)
    elif num == 12:  # submarine
        d.rounded_rectangle([x0 + 8, cy - 8, x1 - 8, cy + 14], radius=11, fill=(70, 88, 104))
        d.rectangle([cx - 8, cy - 22, cx + 10, cy - 6], fill=(70, 88, 104))
        d.line([cx + 2, cy - 22, cx + 2, cy - 32], fill=colour, width=3)
        for wx in (x0 + 22, cx - 2, x1 - 26):
            d.ellipse([wx, cy, wx + 7, cy + 7], fill=colour)
    else:  # 13 missile defence arc
        d.arc([x0 + 8, y0 + 14, x1 - 8, y1 + 22], 180, 360, fill=colour, width=3)
        d.line([x0 + 14, y1 - 14, cx + 14, y0 + 18], fill=(230, 232, 238), width=4)
        d.polygon([(cx + 20, y0 + 12), (cx + 8, y0 + 16), (cx + 16, y0 + 28)], fill=RED)
        d.rectangle([cx - 14, y1 - 18, cx + 14, y1 - 10], fill=(120, 126, 142))

LAND = [
    [(-168,66),(-140,70),(-125,72),(-110,68),(-95,70),(-85,66),(-80,73),(-70,62),(-65,50),(-70,44),(-74,40),(-76,35),(-81,31),(-81,26),(-84,30),(-89,30),(-94,29),(-97,26),(-97,22),(-94,18),(-90,21),(-87,21),(-88,16),(-83,9),(-79,9),(-83,15),(-92,15),(-105,20),(-110,24),(-114,29),(-117,33),(-122,37),(-124,46),(-130,55),(-150,60),(-165,60)],
    [(-79,9),(-72,12),(-64,10),(-52,5),(-44,-3),(-35,-8),(-39,-15),(-40,-22),(-48,-28),(-57,-35),(-62,-39),(-65,-45),(-68,-52),(-71,-54),(-74,-50),(-73,-40),(-72,-30),(-70,-20),(-75,-15),(-80,-5),(-80,1)],
    [(-17,15),(-10,31),(0,36),(10,37),(20,32),(32,31),(35,28),(38,22),(43,12),(51,12),(48,5),(42,-2),(40,-10),(36,-20),(33,-27),(26,-34),(19,-35),(16,-29),(12,-18),(13,-10),(9,-1),(9,4),(-8,5),(-13,8)],
    [(-9,37),(-9,43),(-2,44),(0,46),(-5,48),(0,50),(5,53),(8,57),(12,56),(18,56),(24,59),(30,60),(28,66),(32,70),(50,69),(70,72),(90,75),(110,74),(130,72),(150,70),(170,66),(178,65),(162,60),(156,52),(142,50),(141,45),(135,35),(129,33),(122,31),(120,25),(110,20),(108,12),(104,6),(100,7),(98,14),(92,16),(89,22),(86,20),(80,15),(77,8),(72,20),(66,25),(57,26),(52,29),(48,30),(50,25),(55,24),(59,22),(55,17),(45,12),(43,12),(38,20),(35,28),(36,36),(30,36),(27,37),(22,37),(19,42),(12,44),(7,44),(3,43),(0,39),(-2,37)],
    [(113,-22),(114,-28),(115,-34),(124,-33),(130,-32),(136,-35),(140,-38),(147,-38),(150,-37),(153,-30),(153,-25),(146,-19),(142,-11),(142,-14),(136,-12),(132,-11),(126,-14),(122,-17),(118,-20)],
    [(-5,50),(-3,53),(-5,56),(-8,55),(-6,52),(-3,51)],
    [(130,31),(133,34),(137,35),(140,36),(141,40),(142,44),(140,42),(139,38),(136,35),(132,33)],
]
PINS = {1:(138,-4,4,-14),2:(43,55,-2,-27),3:(44,56,26,-15),4:(34,31,-24,8),5:(56,26,8,27),
        6:(15,50,-25,-11),7:(-98,39,0,-4),8:(78,21,16,20),9:(-74,40,20,18),10:(-122,37,-12,-18),
        11:(127,37,18,14),12:(127,40,20,-16),13:(47,25,-22,20)}
PIN_COL = {1:GREEN,2:RED,3:AMBER,4:BLUE,5:RED,6:PINK,7:TEAL,8:GREEN,9:AMBER,10:BLUE,11:AMBER,12:TEAL,13:RED}

def draw_map(d, box):
    x0, y0, x1, y1 = box
    panel(d, box, (238, 230, 214), (180, 168, 140), 1, 10)
    put(d, (x0 + 14, y0 + 8), "WORLD MAP", font(21, True), (20, 20, 24))
    put(d, (x1 - 14, y0 + 11), "PINS 1-13", font(16, True), (178, 52, 28), "ra")
    mx0, my0, mx1, my1 = x0 + 12, y0 + 42, x1 - 12, y1 - 30
    d.rounded_rectangle([mx0, my0, mx1, my1], radius=8, fill=(154, 194, 224))
    def proj(lon, lat):
        return (mx0 + (lon + 170) / 352 * (mx1 - mx0), my0 + (80 - lat) / 142 * (my1 - my0))
    for gy in range(my0 + 36, my1 - 8, 36):
        d.line([mx0 + 6, gy, mx1 - 6, gy], fill=(126, 168, 202), width=1)
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(74, 96, 78), outline=(126, 158, 124))
    for lon, lat in ((102, 0), (113, -2), (124, -3), (136, -4), (146, -6)):
        cx, cy = proj(lon, lat)
        d.ellipse([cx - 11, cy - 5, cx + 11, cy + 5], fill=(74, 96, 78), outline=(126, 158, 124))
    for num, (lon, lat, dx, dy) in PINS.items():
        tx, ty = proj(lon, lat)
        px, py = tx + dx, ty + dy
        d.line([tx, ty, px, py], fill=(30, 40, 60), width=1)
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(20, 20, 24))
        pin_badge(d, int(px), int(py), num, PIN_COL[num], 11)
    put(d, (x0 + 14, y1 - 24), "Pin numbers match the 13 lead stories.", font(15), (92, 92, 102))

def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 74], fill=(20, 21, 26))
    d.rectangle([0, 74, W, 78], fill=RED)
    put(d, (20, 8), "FRIDAY 4 DECEMBER 2026", font(42, True), INK)
    put(d, (22, 50), "The world in one page - verified developments of the day", font(17), MUT)
    put(d, (1004, 10), "30 STORIES", font(30, True), AMBER, "ra")
    put(d, (1004, 44), "13 PINNED LEADS", font(16, True), TEAL, "ra")
    d.rectangle([0, 78, W, 104], fill=AMBER)
    put(d, (512, 81), "PAPUA 64 DEAD IN SERIES  ·  HORMUZ CLAIM: 3 TANKERS  ·  US PAYROLLS -6,000  ·  RBI 6.00%  ·  BITCOIN ~$51,100",
        font(17, True), (40, 28, 4), "ma")
    # Heroes, left column
    y = 112
    for num, tag, head, deck, src, status, fill, colour in (HEROES[2], HEROES[0], HEROES[1]):
        panel(d, [18, y, 650, y + 114], fill, colour, 2, 10)
        hero_art(d, [26, y + 8, 196, y + 104], num)
        pin_badge(d, 42, y + 24, num, colour, 14)
        put(d, (210, y + 8), tag, font(16, True), colour)
        sw = d.textlength(status, font(14, True)) + 16
        d.rounded_rectangle([642 - sw, y + 7, 642, y + 29], radius=6, fill=colour)
        put(d, (642 - sw / 2, y + 18), status, font(14, True), (14, 14, 16), "mm")
        put(d, (210, y + 27), head, font(30, True), INK)
        ly = y + 60
        for line in wrap(d, deck, font(17), 424)[:2]:
            put(d, (210, ly), line, font(17), (226, 228, 234))
            ly += 19
        put(d, (210, y + 97), src, font(13, True), MUT)
        y += 120
    # Scene cards 2 x 5 under heroes
    sy = 472
    for i, (num, tag, head, deck, src, colour) in enumerate(SCENES):
        cx = 18 + (i % 2) * 320
        cy = sy + (i // 2) * 76
        panel(d, [cx, cy, cx + 312, cy + 70], PANEL if i % 2 == 0 else (56, 62, 80), (58, 62, 76), 1, 8)
        mini_art(d, [cx + 6, cy + 6, cx + 66, cy + 64], num, colour)
        pin_badge(d, cx + 80, cy + 15, num, colour, 11)
        put(d, (cx + 96, cy + 5), tag, font(13, True), colour)
        put(d, (cx + 74, cy + 22), head, font(19, True), INK)
        ly = cy + 43
        for line in wrap(d, deck, font(13), 232)[:2]:
            put(d, (cx + 74, ly), line, font(13), (214, 217, 226))
            ly += 14
    # Map and right rail
    draw_map(d, [662, 112, 1006, 470])
    panel(d, [662, 478, 1006, 580], (250, 220, 150), AMBER, 2, 10)
    put(d, (676, 486), "DATE CHECK - NOT FRIDAY NEWS", font(18, True), (150, 60, 10))
    checks = ["Thu 3 Dec: Kyiv mall 4 dead; Nepal 3,915 dead.",
              "Thu 3 Dec: Hormuz 1-tanker claim; Riyadh debris."]
    ly = 520
    for line in checks:
        put(d, (676, ly), line, font(16), (60, 44, 16))
        ly += 26
    panel(d, [662, 588, 1006, 852], (238, 230, 214), (180, 168, 140), 1, 10)
    put(d, (676, 596), "THE DAY IN NUMBERS", font(19, True), (20, 20, 24))
    stats = [("64", "dead in the Papua-Kendari series"), ("-6,000", "US November payroll change"),
             ("6.00%", "India repo rate after +50bp"), ("~$51,100", "Bitcoin, Friday snapshot"),
             ("23 yrs", "Yoon sentence after appeal"), ("8,700t", "N. Korea nuclear submarine")]
    ly = 626
    for value, label in stats:
        put(d, (676, ly), value, font(27, True), (178, 52, 28))
        put(d, (792, ly + 7), label, font(16), (70, 70, 80))
        ly += 37
    # ALSO strip, 17 more stories in three columns
    panel(d, [18, 860, 1006, 1008], (238, 230, 214), (180, 168, 140), 1, 10)
    put(d, (30, 866), "ALSO ON FRIDAY - STORIES 14-30", font(18, True), (0, 110, 100))
    put(d, (994, 868), "Every lead dated Fri 4 Dec; earlier events labelled.", font(14), (92, 92, 102), "ra")
    for i, item in enumerate(ALSO):
        col, row = i // 6, i % 6
        x = 30 + col * 330
        yy = 892 + row * 19
        put(d, (x, yy), str(14 + i), font(14, True), (178, 52, 28))
        put(d, (x + 26, yy), item, font(14), (32, 32, 38))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out))

if __name__ == "__main__":
    main()
