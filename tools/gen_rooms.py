"""Erzeugt die Raum-Szenen der Altstadt, der Katakomben (Unterordner catacombs) und der Siele (Unterordner sewers) nach dem Hades-Prinzip (Plateau, Wände hinten, Blöcke als Deckung)."""
import math, random, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ignore"
GATE = 300
RADIUS = {"lamp": 22, "gargoyle": 42, "carriage": 88, "fountain": 84, "candelabra": 22, "mourner": 40, "coffin": 76, "gaslight": 22, "sluice": 46}
BRIDGE = 132

def jag(pts, amp, step, seed):
    rnd = random.Random(seed); out = []
    for i in range(len(pts)):
        (x, y), (u, v) = pts[i], pts[(i + 1) % len(pts)]
        n = max(1, int(math.hypot(u - x, v - y) / step))
        for j in range(n):
            t = j / n
            dx = rnd.uniform(-amp, amp) if j else 0; dy = rnd.uniform(-amp, amp) if j else 0
            out.append((round(x + (u - x) * t + dx), round(y + (v - y) * t + dy)))
    return out

def ellipse(cx, cy, rx, ry, n, amp, seed):
    return jag([(cx + rx * math.cos(a * math.tau / n), cy + ry * math.sin(a * math.tau / n)) for a in range(n)], amp, 60, seed)

def inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)):
        (a, b), (u, v) = poly[i], poly[(i + 1) % len(poly)]
        if (b > y) != (v > y) and x < a + (u - a) * (y - b) / (v - b): c = not c
    return c

def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L)) if L else 0
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def edge_dist(p, poly):
    return min(seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))

def room(name, outline, walls, markers, pits=(), props=(), blocks=(), probes=((550, 365), (640, 365)), channel=None):
    """channel: (Mittellinie von links nach rechts, Breite, x-Werte der Stege) für die Rinne der Siele."""
    return dict(channel=channel, name=name, outline=outline, walls=walls, markers=markers, pits=list(pits), props=list(props), blocks=list(blocks), probes=probes)

ROOMS = {}
# A Domplatz: drei Rückwände (zwei schräg), vier Pfeilerblöcke um die Mitte, gestufte Kante ins Dunkel
ROOMS["court"] = room("Domplatz",
    [(0, 300), (300, 0), (1300, 0), (1600, 300), (1600, 900), (1400, 900), (1400, 1400), (1000, 1400), (1000, 1600), (500, 1600), (500, 1350), (100, 1350), (100, 1000), (0, 1000)],
    [0, 1, 2],
    {"PlayerStart": (750, 1500), "Lamp": (800, 900), "Spawn0": (300, 620), "Spawn1": (1300, 620), "Spawn2": (800, 450), "Spawn3": (300, 1180),
     "Door0": (150, 150), "Door1": (800, 0), "Door2": (1450, 150), "Station": (800, 1250)},
    blocks=[(520, 700, 180, 110, 110, 2), (1080, 700, 180, 110, 110, 2), (520, 1180, 180, 110, 110, 1), (1080, 1180, 180, 110, 110, 1)],
    props=[("lamp", 330, 330), ("lamp", 1270, 330), ("gargoyle", 230, 1250), ("gargoyle", 1290, 1300), ("lamp", 1500, 820)])

# B Eingestürzte Gasse: zwei Plattformen über dem Abgrund, eine Brücke dazwischen
ROOMS["alley"] = room("Eingestürzte Gasse",
    [(0, 300), (700, 300), (700, 650), (1000, 650), (1000, 0), (1800, 0), (1800, 1100), (1000, 1100), (1000, 850), (700, 850), (700, 1500), (0, 1500)],
    [0, 4],
    {"PlayerStart": (350, 1350), "Lamp": (1250, 700), "Spawn0": (1500, 300), "Spawn1": (1650, 1000), "Spawn2": (250, 700), "Spawn3": (1150, 1000),
     "Door0": (350, 300), "Door1": (1200, 0), "Door2": (1600, 0), "Station": (350, 800)},
    pits=[ellipse(1520, 760, 150, 110, 10, 18, 21)],
    blocks=[(250, 1000, 180, 120, 160, 2), (520, 1180, 140, 100, 140, 1), (1350, 450, 220, 130, 170, 2)],
    props=[("lamp", 100, 380), ("lamp", 620, 1420), ("lamp", 1080, 80), ("lamp", 1720, 80), ("gargoyle", 100, 1420), ("carriage", 1150, 300)])

# C Einsturzmarkt: Ring um ein großes Loch, drei Tore, Blöcke wie Marktstände
ROOMS["market"] = room("Einsturzmarkt",
    [(350, 0), (1350, 0), (1700, 350), (1700, 1150), (1350, 1500), (350, 1500), (0, 1150), (0, 350)],
    [0, 1, 7],
    {"PlayerStart": (850, 1420), "Lamp": (850, 470), "Spawn0": (300, 560), "Spawn1": (1400, 560), "Spawn2": (380, 1120), "Spawn3": (1320, 1120),
     "Door0": (175, 175), "Door1": (850, 0), "Door2": (1525, 175), "Station": (850, 1300)},
    pits=[ellipse(850, 880, 330, 260, 12, 26, 11)],
    blocks=[(250, 900, 160, 120, 160, 2), (1450, 900, 160, 120, 160, 2), (600, 1380, 140, 90, 130, 1), (1100, 1380, 140, 90, 130, 1)],
    props=[("lamp", 450, 230), ("lamp", 1250, 230), ("gargoyle", 140, 1150), ("gargoyle", 1560, 1150)])

# D Friedhofsgasse: gestufte Rückwand, Grabplatten als niedrige Blöcke, offene Gräber
ROOMS["churchyard"] = room("Friedhofsgasse",
    [(0, 0), (900, 0), (1300, 400), (1800, 400), (1800, 1500), (1100, 1500), (1100, 1300), (700, 1300), (700, 1500), (0, 1500)],
    [0, 1, 2],
    {"PlayerStart": (350, 1380), "Lamp": (900, 1000), "Spawn0": (200, 380), "Spawn1": (820, 470), "Spawn2": (1500, 620), "Spawn3": (1620, 1350),
     "Door0": (250, 0), "Door1": (650, 0), "Door2": (1550, 400), "Station": (350, 1150)},
    pits=[jag([(1230, 990), (1450, 990), (1450, 1150), (1230, 1150)], 12, 45, 13), jag([(1540, 990), (1720, 990), (1720, 1150), (1540, 1150)], 12, 45, 14)],
    blocks=[(200, 700, 170, 80, 80, 2), (500, 700, 170, 80, 80, 2), (200, 1020, 170, 80, 80, 2), (500, 1020, 170, 80, 80, 2), (1350, 820, 170, 80, 80, 2)],
    props=[("lamp", 90, 90), ("lamp", 810, 90), ("lamp", 1720, 500), ("gargoyle", 950, 380), ("carriage", 1450, 1380)])

# E Brunnenplatz: runder Platz, in der Mitte der Engelsbrunnen
ROOMS["fountain"] = room("Brunnenplatz",
    [(0, 500), (250, 180), (560, 0), (1040, 0), (1350, 180), (1600, 500), (1600, 900), (1350, 1220), (1040, 1400), (560, 1400), (250, 1220), (0, 900)],
    [0, 1, 2, 3, 4],
    {"PlayerStart": (800, 1300), "Lamp": (800, 420), "Spawn0": (330, 480), "Spawn1": (1270, 480), "Spawn2": (260, 900), "Spawn3": (1340, 900),
     "Door0": (405, 90), "Door1": (800, 0), "Door2": (1195, 90), "Station": (800, 1080)},
    blocks=[(480, 1080, 200, 110, 130, 2), (1120, 1080, 200, 110, 130, 2)],
    props=[("fountain", 800, 740), ("lamp", 480, 180), ("lamp", 1120, 180), ("lamp", 90, 860), ("lamp", 1510, 860), ("carriage", 1090, 620)], probes=())

# F Richtplatz: Kreuz mit dem Galgenpodest in der Mitte
ROOMS["gallows"] = room("Richtplatz",
    [(200, 0), (1400, 0), (1400, 250), (1720, 250), (1720, 850), (1450, 850), (1450, 1150), (1050, 1150), (1050, 1400), (550, 1400), (550, 1150), (150, 1150), (150, 850), (-120, 850), (-120, 250), (200, 250)],
    [0, 2, 14],
    {"PlayerStart": (800, 1310), "Lamp": (800, 330), "Spawn0": (60, 560), "Spawn1": (1540, 560), "Spawn2": (420, 230), "Spawn3": (1200, 1000),
     "Door0": (40, 250), "Door1": (800, 0), "Door2": (1560, 250), "Station": (800, 1050)},
    blocks=[(800, 780, 290, 150, 170, 2), (400, 640, 190, 110, 130, 2), (1200, 640, 190, 110, 130, 2)],
    props=[("lamp", 290, 90), ("lamp", 1310, 90), ("gargoyle", 270, 1050), ("lamp", 1370, 1070), ("lamp", -40, 770), ("lamp", 1640, 770)], probes=())

# G Brauhof: zwei Höfe über Eck, Fässerstapel lassen nur Gassen frei
ROOMS["brewery"] = room("Brauhof",
    [(0, 0), (1000, 0), (1000, 450), (1700, 450), (1700, 1250), (450, 1250), (450, 950), (0, 950)],
    [0, 2],
    {"PlayerStart": (620, 1150), "Lamp": (900, 700), "Spawn0": (160, 260), "Spawn1": (780, 230), "Spawn2": (1540, 700), "Spawn3": (1450, 1130),
     "Door0": (250, 0), "Door1": (720, 0), "Door2": (1400, 450), "Station": (820, 1130)},
    blocks=[(280, 520, 230, 120, 140, 2), (640, 520, 230, 120, 140, 2), (640, 860, 200, 110, 130, 2), (1230, 820, 230, 120, 140, 2), (1160, 1120, 200, 110, 130, 2)],
    props=[("lamp", 480, 90), ("lamp", 920, 380), ("lamp", 90, 860), ("lamp", 1610, 1160), ("gargoyle", 1110, 560)], probes=())

# H Zimmerplatz: zwei Höhen mit schräger Wand dazwischen, Holzstapel als lange Deckung
ROOMS["timber"] = room("Zimmerplatz",
    [(0, 450), (650, 450), (1050, 50), (1750, 50), (1750, 850), (1400, 1150), (1000, 1150), (1000, 1400), (350, 1400), (0, 1050)],
    [0, 1, 2],
    {"PlayerStart": (680, 1310), "Lamp": (850, 720), "Spawn0": (200, 660), "Spawn1": (1200, 260), "Spawn2": (1620, 620), "Spawn3": (1250, 1050),
     "Door0": (300, 450), "Door1": (850, 250), "Door2": (1400, 50), "Station": (680, 1150)},
    pits=[ellipse(1350, 790, 140, 90, 10, 14, 41)],
    blocks=[(420, 850, 260, 110, 110, 2), (1450, 440, 260, 110, 110, 2), (1070, 540, 210, 100, 100, 2), (400, 1130, 210, 100, 100, 2)],
    props=[("lamp", 580, 540), ("lamp", 1110, 130), ("lamp", 1670, 140), ("lamp", 80, 990), ("carriage", 880, 1010)], probes=())

# I Alte Brücke: zwei Brückenköpfe, dazwischen ein langer Steg über dem Nichts
ROOMS["bridge"] = room("Alte Brücke",
    [(0, 0), (700, 0), (700, 260), (1250, 260), (1250, 0), (1900, 0), (1900, 1000), (1250, 1000), (1250, 760), (700, 760), (700, 1000), (0, 1000)],
    [0, 4],
    {"PlayerStart": (180, 900), "Lamp": (970, 420), "Spawn0": (560, 860), "Spawn1": (1380, 220), "Spawn2": (1760, 460), "Spawn3": (1400, 900),
     "Door0": (180, 0), "Door1": (520, 0), "Door2": (1580, 0), "Station": (560, 650)},
    blocks=[(330, 520, 200, 110, 130, 2), (980, 640, 200, 100, 130, 2), (1570, 620, 200, 110, 130, 2)],
    props=[("lamp", 350, 80), ("lamp", 1830, 80), ("gargoyle", 640, 330), ("gargoyle", 1310, 700), ("lamp", 80, 930), ("lamp", 1820, 930)], probes=())

# J Gauklerhof: Hufeisen um einen Einbruch, oben die Marionettenbühne
ROOMS["stage"] = room("Gauklerhof",
    [(0, 0), (1700, 0), (1700, 1250), (1150, 1250), (1150, 820), (550, 820), (550, 1250), (0, 1250)],
    [0],
    {"PlayerStart": (280, 1150), "Lamp": (850, 690), "Spawn0": (350, 260), "Spawn1": (1350, 260), "Spawn2": (1530, 720), "Spawn3": (1420, 1130),
     "Door0": (320, 0), "Door1": (850, 0), "Door2": (1380, 0), "Station": (600, 620)},
    blocks=[(850, 470, 290, 150, 170, 2), (280, 720, 200, 110, 130, 2), (1300, 860, 200, 110, 130, 2)],
    props=[("lamp", 580, 90), ("lamp", 1120, 90), ("lamp", 90, 1160), ("lamp", 1610, 1160), ("carriage", 1530, 460)], probes=())

# Sonderräume: eine Halle mit gestufter Front, ohne Deckung (Bossarena)
special = room("Halle",
    [(-100, 0), (1380, 0), (1380, 650), (1180, 650), (1180, 850), (100, 850), (100, 650), (-100, 650)],
    [0],
    {"PlayerStart": (640, 760), "Lamp": (790, 365), "Spawn0": (640, 210), "Spawn1": (1132, 220), "Spawn2": (154, 465), "Spawn3": (1126, 465),
     "Door0": (160, 0), "Door1": (640, 0), "Door2": (1120, 0), "Station": (640, 350)},
    props=[("lamp", 0, 100), ("lamp", 1280, 100)],
    probes=((550, 365), (640, 365), (640, 260), (640, 350)))
for k in ["rest", "shop", "event", "treasure", "graveyard", "cathedral_gate"]:
    ROOMS[k] = special

# ---------- Katakomben ----------
CRYPT = {}
# Gebeinkammer: Oktogon unter dem Domtor, vier Mauern aus Schädeln um die Mitte
CRYPT["ossuary"] = room("Gebeinkammer",
    [(0, 350), (350, 0), (1250, 0), (1600, 350), (1600, 1050), (1350, 1300), (1050, 1300), (1050, 1450), (550, 1450), (550, 1300), (250, 1300), (0, 1050)],
    [0, 1, 2],
    {"PlayerStart": (800, 1370), "Lamp": (800, 800), "Spawn0": (330, 520), "Spawn1": (1270, 520), "Spawn2": (800, 380), "Spawn3": (1330, 1090),
     "Door0": (175, 175), "Door1": (800, 0), "Door2": (1425, 175), "Station": (800, 1150)},
    blocks=[(520, 620, 210, 110, 120, 2), (1080, 620, 210, 110, 120, 2), (520, 1080, 210, 110, 120, 2), (1080, 1080, 210, 110, 120, 2)],
    props=[("candelabra", 420, 150), ("candelabra", 1180, 150), ("candelabra", 120, 1000), ("candelabra", 1480, 1000), ("mourner", 200, 760), ("coffin", 1420, 790)])

# Kerzengang: langer Gang mit Pfeilern, in der Mitte ein Knick über der Tiefe
CRYPT["candles"] = room("Kerzengang",
    [(0, 0), (1100, 0), (1100, 330), (2000, 330), (2000, 1000), (1250, 1000), (1250, 1130), (750, 1130), (750, 850), (0, 850)],
    [0, 2],
    {"PlayerStart": (1000, 1030), "Lamp": (1050, 700), "Spawn0": (250, 350), "Spawn1": (1750, 560), "Spawn2": (800, 250), "Spawn3": (1650, 900),
     "Door0": (300, 0), "Door1": (750, 0), "Door2": (1600, 330), "Station": (1000, 900)},
    pits=[ellipse(330, 600, 150, 100, 10, 14, 31)],
    blocks=[(560, 360, 190, 100, 130, 1), (820, 690, 190, 100, 130, 1), (1330, 640, 190, 100, 130, 1)],
    props=[("candelabra", 80, 90), ("candelabra", 520, 80), ("candelabra", 1020, 90), ("candelabra", 1200, 420), ("candelabra", 1920, 420), ("candelabra", 1180, 1040), ("candelabra", 70, 770), ("mourner", 1880, 880)], probes=())

# Versunkene Zisterne: Steg rund um zwei Becken, in der Mitte bleibt eine Brücke
CRYPT["cistern"] = room("Versunkene Zisterne",
    [(0, 200), (200, 0), (1500, 0), (1700, 200), (1700, 1100), (1500, 1300), (200, 1300), (0, 1100)],
    [0, 1, 2],
    {"PlayerStart": (850, 1210), "Lamp": (850, 640), "Spawn0": (260, 230), "Spawn1": (1440, 230), "Spawn2": (850, 260), "Spawn3": (200, 1080),
     "Door0": (400, 0), "Door1": (850, 0), "Door2": (1300, 0), "Station": (850, 1060)},
    pits=[ellipse(480, 700, 250, 230, 12, 16, 32), ellipse(1220, 700, 250, 230, 12, 16, 33)],
    blocks=[(850, 480, 170, 90, 120, 1), (850, 960, 170, 90, 120, 1)],
    props=[("candelabra", 110, 330), ("candelabra", 1590, 330), ("candelabra", 620, 80), ("candelabra", 1080, 80), ("mourner", 1560, 1060)],
    probes=((850, 760), (850, 700)))

# Gruft der Domherren: gestufte Halle, steinerne Bischöfe liegen im Weg
CRYPT["canons"] = room("Gruft der Domherren",
    [(300, 0), (1300, 0), (1300, 300), (1700, 300), (1700, 950), (1400, 950), (1400, 1250), (900, 1250), (900, 1400), (450, 1400), (450, 1150), (0, 1150), (0, 300), (300, 300)],
    [0, 2, 12],
    {"PlayerStart": (680, 1320), "Lamp": (820, 700), "Spawn0": (170, 520), "Spawn1": (1500, 480), "Spawn2": (800, 200), "Spawn3": (1180, 1130),
     "Door0": (150, 300), "Door1": (800, 0), "Door2": (1500, 300), "Station": (680, 1180)},
    blocks=[(520, 480, 200, 110, 90, 2), (1120, 480, 200, 110, 90, 2), (380, 900, 200, 110, 90, 2), (820, 960, 200, 110, 90, 2), (1220, 840, 200, 110, 90, 2)],
    props=[("candelabra", 390, 90), ("candelabra", 1210, 90), ("candelabra", 80, 1060), ("candelabra", 1610, 860), ("coffin", 150, 780), ("mourner", 1590, 660)], probes=())

# Gussgrube: runde Halle, in der Veit seine Glocken goss
rim = [(round(800 + 800 * math.cos(math.radians(a))), round(620 + 640 * math.sin(math.radians(a)))) for a in range(195, 555, 30)]
CRYPT["foundry"] = room("Gussgrube", rim, [0, 1, 2, 3, 4],
    {"PlayerStart": (800, 1130), "Lamp": (800, 620), "Spawn0": (800, 380), "Spawn1": (1230, 480), "Spawn2": (370, 480), "Spawn3": (1200, 900),
     "Door0": (413, 85), "Door1": (800, 2), "Door2": (1187, 85), "Station": (800, 620)},
    props=[("candelabra", 175, 480), ("candelabra", 1425, 480), ("candelabra", 330, 1000), ("candelabra", 1270, 1000)])

# Knochenmühle: der Mahlstein in der Mitte, links und rechts Schächte
CRYPT["mill"] = room("Knochenmühle",
    [(-120, 450), (300, 0), (1300, 0), (1720, 450), (1720, 850), (1250, 1300), (350, 1300), (-120, 850)],
    [0, 1, 2],
    {"PlayerStart": (800, 1200), "Lamp": (800, 280), "Spawn0": (380, 330), "Spawn1": (1220, 330), "Spawn2": (480, 1130), "Spawn3": (1120, 1130),
     "Door0": (90, 225), "Door1": (800, 0), "Door2": (1510, 225), "Station": (800, 1020)},
    pits=[ellipse(270, 720, 170, 130, 11, 14, 42), ellipse(1330, 720, 170, 130, 11, 14, 43)],
    blocks=[(800, 760, 300, 160, 170, 2)],
    props=[("candelabra", 420, 110), ("candelabra", 1180, 110), ("candelabra", -30, 820), ("candelabra", 1630, 820), ("mourner", 560, 480), ("mourner", 1040, 480)], probes=())

# Weinkeller: breites Gewölbe mit zwei Nischen, die Fässer stehen in Reihen
CRYPT["cellar"] = room("Weinkeller",
    [(0, 0), (1900, 0), (1900, 800), (1600, 800), (1600, 1050), (1150, 1050), (1150, 800), (750, 800), (750, 1050), (300, 1050), (300, 800), (0, 800)],
    [0],
    {"PlayerStart": (525, 960), "Lamp": (950, 690), "Spawn0": (180, 260), "Spawn1": (1720, 260), "Spawn2": (1375, 940), "Spawn3": (950, 200),
     "Door0": (350, 0), "Door1": (950, 0), "Door2": (1550, 0), "Station": (525, 770)},
    blocks=[(380, 450, 230, 120, 140, 2), (760, 450, 230, 120, 140, 2), (1140, 450, 230, 120, 140, 2), (1520, 450, 230, 120, 140, 2)],
    props=[("candelabra", 640, 90), ("candelabra", 1260, 90), ("candelabra", 80, 720), ("candelabra", 1820, 720), ("coffin", 1640, 690)], probes=())

# Wurzelkammer: unregelmäßige Höhle, in die eine Linde hinabgewachsen ist
CRYPT["roots"] = room("Wurzelkammer",
    [(0, 300), (420, 60), (880, 0), (1320, 120), (1650, 420), (1720, 850), (1400, 1150), (1000, 1080), (780, 1350), (300, 1320), (60, 1000), (-60, 650)],
    [0, 1, 2, 3],
    {"PlayerStart": (530, 1240), "Lamp": (780, 640), "Spawn0": (170, 580), "Spawn1": (720, 230), "Spawn2": (1500, 560), "Spawn3": (1370, 1040),
     "Door0": (210, 180), "Door1": (650, 30), "Door2": (1100, 60), "Station": (560, 1060)},
    pits=[ellipse(1160, 720, 160, 120, 9, 24, 44)],
    blocks=[(480, 540, 240, 130, 160, 2), (1080, 420, 220, 120, 150, 2), (320, 930, 220, 120, 150, 2)],
    props=[("candelabra", 420, 160), ("candelabra", 1310, 230), ("candelabra", 20, 780), ("candelabra", 1620, 840), ("mourner", 840, 980)], probes=())

# Glockengrab: zwei runde Kammern mit einem Durchlass, voller Fehlgüsse
CRYPT["belfry"] = room("Glockengrab",
    [(0, 250), (250, 0), (650, 0), (850, 250), (1000, 250), (1200, 0), (1600, 0), (1850, 250), (1850, 800), (1600, 1050), (1200, 1050), (1000, 800), (850, 800), (650, 1050), (250, 1050), (0, 800)],
    [0, 1, 2, 3, 4, 5, 6],
    {"PlayerStart": (450, 960), "Lamp": (925, 530), "Spawn0": (180, 420), "Spawn1": (1400, 220), "Spawn2": (1690, 620), "Spawn3": (1400, 950),
     "Door0": (125, 125), "Door1": (450, 0), "Door2": (1400, 0), "Station": (450, 800)},
    blocks=[(450, 580, 250, 130, 150, 2), (1400, 580, 250, 130, 150, 2)],
    props=[("candelabra", 690, 190), ("candelabra", 1160, 190), ("candelabra", 90, 760), ("candelabra", 1760, 760), ("candelabra", 850, 720), ("candelabra", 1000, 720), ("coffin", 1210, 880)], probes=())

# Totenarchiv: breite Halle mit Regalreihen, wer liest, wird überrascht
CRYPT["archive"] = room("Totenarchiv",
    [(100, 0), (1500, 0), (1500, 450), (1720, 450), (1720, 1050), (1100, 1050), (1100, 1320), (500, 1320), (500, 1050), (-120, 1050), (-120, 450), (100, 450)],
    [0, 2, 10],
    {"PlayerStart": (800, 1230), "Lamp": (800, 560), "Spawn0": (0, 660), "Spawn1": (1600, 660), "Spawn2": (800, 210), "Spawn3": (1380, 960),
     "Door0": (350, 0), "Door1": (800, 0), "Door2": (1250, 0), "Station": (800, 1060)},
    blocks=[(420, 400, 230, 110, 130, 2), (1180, 400, 230, 110, 130, 2), (240, 800, 230, 110, 130, 2), (640, 800, 230, 110, 130, 2), (1040, 800, 230, 110, 130, 2)],
    props=[("candelabra", 190, 90), ("candelabra", 1410, 90), ("candelabra", -40, 970), ("candelabra", 1640, 970), ("mourner", 1420, 760)], probes=())

# Klagespalt: ein Bogen um den Riss, Schüsse fliegen hinüber, Füße nicht
CRYPT["chasm"] = room("Klagespalt",
    [(0, 0), (1700, 0), (1700, 460), (600, 460), (600, 820), (1700, 820), (1700, 1270), (0, 1270)],
    [0],
    {"PlayerStart": (1500, 1150), "Lamp": (300, 640), "Spawn0": (200, 220), "Spawn1": (900, 340), "Spawn2": (1560, 260), "Spawn3": (900, 1000),
     "Door0": (350, 0), "Door1": (850, 0), "Door2": (1350, 0), "Station": (1250, 1130)},
    blocks=[(560, 340, 200, 110, 130, 1), (1240, 330, 200, 110, 130, 1), (640, 1120, 200, 110, 130, 1), (1180, 980, 200, 110, 130, 1)],
    props=[("candelabra", 600, 90), ("candelabra", 1100, 90), ("candelabra", 80, 1190), ("candelabra", 1620, 900), ("mourner", 130, 640), ("coffin", 330, 960)], probes=())

# Sonderräume: Kapelle mit runder Apsis nach vorn, das Rattennest als breite Grube
chapel = room("Kapelle", [(-90, 0), (1370, 0), (1370, 300), (1180, 520), (990, 740), (800, 890), (480, 890), (290, 740), (100, 520), (-90, 300)], special["walls"], special["markers"],
    props=[("candelabra", 0, 100), ("candelabra", 1280, 100), ("candelabra", 330, 690), ("candelabra", 950, 690)], probes=special["probes"])
for k in ["rest", "shop", "event", "treasure"]:
    CRYPT[k] = chapel
CRYPT["nest"] = room("Rattennest", [(-100, 0), (1380, 0), (1380, 260), (1510, 390), (1510, 670), (1190, 990), (90, 990), (-230, 670), (-230, 390), (-100, 260)],
    special["walls"], special["markers"],
    props=[("candelabra", 0, 100), ("candelabra", 1280, 100), ("coffin", -20, 640), ("coffin", 1310, 640), ("mourner", 250, 900), ("mourner", 1030, 900)], probes=special["probes"])

# ---------- Siele ----------
SIEL = {}
# Schleusenkammer: ein Rad am oberen Ufer holt die Flut, zwei Stege führen hinüber
SIEL["lock"] = room("Schleusenkammer",
    [(0, 320), (320, 0), (1380, 0), (1700, 320), (1700, 1000), (1420, 1280), (1100, 1280), (1100, 1400), (600, 1400), (600, 1280), (280, 1280), (0, 1000)],
    [0, 1, 2],
    {"PlayerStart": (850, 1330), "Lamp": (850, 990), "Spawn0": (330, 450), "Spawn1": (1370, 450), "Spawn2": (850, 240), "Spawn3": (1400, 1030),
     "Door0": (160, 160), "Door1": (850, 0), "Door2": (1540, 160), "Station": (850, 1180)},
    blocks=[(560, 420, 200, 110, 120, 1), (1140, 420, 200, 110, 120, 1), (520, 1130, 200, 110, 120, 1), (1180, 1130, 200, 110, 120, 1)],
    props=[("gaslight", 400, 150), ("gaslight", 1300, 150), ("gaslight", 90, 960), ("gaslight", 1610, 960), ("sluice", 850, 500)], probes=(),
    channel=([(0, 730), (1700, 730)], 180, [430, 1270]))

# Kahnfahrt: langer Kanal mit Knick, gestrandete Kähne als Deckung
SIEL["ferry"] = room("Kahnfahrt",
    [(0, 0), (1050, 0), (1050, 170), (2050, 170), (2050, 1080), (1320, 1080), (1320, 1200), (820, 1200), (820, 1000), (0, 1000)],
    [0, 2],
    {"PlayerStart": (1070, 1130), "Lamp": (1060, 860), "Spawn0": (260, 210), "Spawn1": (1760, 370), "Spawn2": (820, 200), "Spawn3": (1760, 960),
     "Door0": (300, 0), "Door1": (750, 0), "Door2": (1600, 170), "Station": (1070, 990)},
    blocks=[(560, 260, 220, 110, 110, 1), (1300, 400, 220, 110, 110, 1), (480, 850, 220, 110, 110, 1), (1500, 940, 220, 110, 110, 1)],
    props=[("gaslight", 90, 90), ("gaslight", 960, 90), ("gaslight", 1150, 260), ("gaslight", 1960, 260), ("gaslight", 70, 920), ("gaslight", 1970, 1000)], probes=(),
    channel=([(0, 520), (800, 520), (1250, 640), (2050, 640)], 170, [300, 1020, 1750]))

# Rohrgewirr: eng, viel Deckung, nur ein Steg
SIEL["pipes"] = room("Rohrgewirr",
    [(250, 0), (1250, 0), (1250, 250), (1500, 250), (1500, 1150), (1250, 1150), (1250, 1330), (450, 1330), (450, 1200), (0, 1200), (0, 250), (250, 250)],
    [0, 2, 10],
    {"PlayerStart": (850, 1260), "Lamp": (750, 900), "Spawn0": (170, 420), "Spawn1": (1330, 420), "Spawn2": (750, 170), "Spawn3": (1370, 1000),
     "Door0": (450, 0), "Door1": (750, 0), "Door2": (1050, 0), "Station": (850, 1110)},
    blocks=[(450, 330, 190, 100, 110, 1), (1050, 330, 190, 100, 110, 1), (750, 470, 190, 100, 110, 1), (380, 950, 190, 100, 110, 1), (1110, 950, 190, 100, 110, 1), (600, 1120, 190, 100, 110, 1)],
    props=[("gaslight", 340, 90), ("gaslight", 1160, 90), ("gaslight", 80, 1120), ("gaslight", 1420, 1070)], probes=(),
    channel=([(0, 670), (1500, 670)], 160, [750]))

# Porzellankabinett: Regale voller Seelentassen, die Rinne läuft weit vorn
SIEL["china"] = room("Porzellankabinett",
    [(0, 0), (1700, 0), (1700, 850), (1500, 1050), (1500, 1250), (1050, 1250), (1050, 1370), (600, 1370), (600, 1250), (200, 1250), (200, 1050), (0, 850)],
    [0],
    {"PlayerStart": (825, 1300), "Lamp": (850, 640), "Spawn0": (200, 250), "Spawn1": (1500, 250), "Spawn2": (850, 230), "Spawn3": (1500, 660),
     "Door0": (350, 0), "Door1": (850, 0), "Door2": (1350, 0), "Station": (825, 1130)},
    blocks=[(480, 330, 210, 110, 110, 1), (1220, 330, 210, 110, 110, 1), (300, 640, 210, 110, 110, 1), (620, 640, 210, 110, 110, 1), (1080, 640, 210, 110, 110, 1), (1330, 640, 180, 100, 110, 1)],
    props=[("gaslight", 90, 90), ("gaslight", 610, 80), ("gaslight", 1090, 80), ("gaslight", 1610, 90), ("gaslight", 290, 1170), ("gaslight", 1410, 1170)], probes=(),
    channel=([(0, 860), (1700, 860)], 170, [450, 1250]))

# Hakenhof: breite Schleuse vor dem Fallrohr, hier fischt der Hakenmann
SIEL["hookyard"] = room("Hakenhof",
    [(-100, 0), (1380, 0), (1380, 260), (1530, 410), (1530, 760), (1250, 1080), (30, 1080), (-250, 760), (-250, 410), (-100, 260)],
    special["walls"], {**special["markers"], "PlayerStart": (640, 990), "Lamp": (640, 860)},
    props=[("gaslight", 0, 100), ("gaslight", 1280, 100), ("gaslight", 90, 990), ("gaslight", 1190, 990)], probes=((640, 210), (640, 350)),
    channel=([(-250, 610), (1530, 610)], 180, [150, 1130]))

# Strudelbecken: runde Halle des Wassermanns, die Untertassen legt SaucerField
SIEL["basin"] = room("Strudelbecken", rim, CRYPT["foundry"]["walls"], CRYPT["foundry"]["markers"],
    props=[("gaslight", 175, 480), ("gaslight", 1425, 480), ("gaslight", 330, 1000), ("gaslight", 1270, 1000)])

for k in ["rest", "shop", "event", "treasure"]:
    SIEL[k] = room("Pumpenhaus", [(-90, 0), (1370, 0), (1370, 560), (1130, 800), (150, 800), (-90, 560)], special["walls"], {**special["markers"], "PlayerStart": (640, 730)},
        props=[("gaslight", 0, 100), ("gaslight", 1280, 100), ("gaslight", 210, 710), ("gaslight", 1070, 710)], probes=special["probes"])

def across(path, x):
    """Höhe der Mittellinie bei x."""
    for (a, b), (u, v) in zip(path, path[1:]):
        if x <= u: return b + (v - b) * (x - a) / (u - a)
    return path[-1][1]

def block_rect(b):
    x, y, w, d = b[:4]
    return (x - w / 2, y - d, x + w / 2, y)

def check(key, r):
    o = r["outline"]; m = r["markers"]; errs = []
    def blocked(p, margin):
        if not inside(p, o) or edge_dist(p, o) < margin: return "Rand"
        for pit in r["pits"]:
            if inside(p, pit) or edge_dist(p, pit) < margin: return "Abgrund"
        for k, x, y in r["props"]:
            if math.hypot(p[0] - x, p[1] - y) < RADIUS[k] + margin: return k
        for b in r["blocks"]:
            x0, y0, x1, y1 = block_rect(b)
            if x0 - margin < p[0] < x1 + margin and y0 - margin < p[1] < y1 + margin: return "Block"
        return None
    for k, p in m.items():
        if k.startswith("Door"):
            ok = False
            for i in r["walls"]:
                a, b = o[i], o[(i + 1) % len(o)]
                if seg_dist(p, a, b) < 2:
                    t = math.hypot(p[0] - a[0], p[1] - a[1]); L = math.hypot(b[0] - a[0], b[1] - a[1])
                    ok = GATE / 2 - 1 <= t <= L - GATE / 2 + 1
            if not ok: errs.append(f"{k} sitzt auf keiner passenden Wand")
        else:
            b = blocked(p, 40)
            if b: errs.append(f"{k} {p} blockiert: {b}")
    for p in r["probes"]:
        b = blocked(p, 30)
        if b: errs.append(f"Prüfpunkt {p} blockiert: {b}")
    for k, x, y in r["props"]:
        if not inside((x, y), o): errs.append(f"{k} außerhalb")
        if any(inside((x, y), pit) or edge_dist((x, y), pit) < RADIUS[k] for pit in r["pits"]): errs.append(f"{k} im Abgrund")
    for b in r["blocks"]:
        x0, y0, x1, y1 = block_rect(b)
        for c in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            if not inside(c, o): errs.append(f"Block {b} ragt hinaus"); break
    if r["channel"]:
        path, width, bridges = r["channel"]
        for k, (x, y) in [*m.items(), *((k, (x, y)) for k, x, y in r["props"])]:
            if abs(y - across(path, x)) < width / 2 + RADIUS.get(k, 20) + 12: errs.append(f"{k} liegt in der Rinne")
        for b in r["blocks"]:
            x0, y0, x1, y1 = block_rect(b)
            if any(y0 - 30 < across(path, x) + s * width / 2 < y1 + 30 or y0 < across(path, x) < y1 for x in (x0, x1) for s in (-1, 1)): errs.append(f"Block {b} an der Rinne")
        for x in bridges:
            for s in (-1, 1):
                b = blocked((x, across(path, x) + s * (width / 2 + 60)), 30)
                if b: errs.append(f"Steg {x} blockiert: {b}")
    for pit in r["pits"]:
        for x, y in pit:
            if not inside((x, y), o) or edge_dist((x, y), o) < 40: errs.append("Abgrund zu nah am Rand"); break
    for i in r["walls"]:
        a, b = o[i], o[(i + 1) % len(o)]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 8)
        if abs(b[0] - a[0]) < 1 or not inside(mid, o): errs.append(f"Wand {i} ist keine Rückkante")
    return errs

def vec(pts): return "PackedVector2Array(" + ", ".join(f"{x:g}, {y:g}" for x, y in pts) + ")"

def write(key, r):
    s = ['[gd_scene format=3]', '',
         '[ext_resource type="Script" path="res://scripts/rooms/room_layout.gd" id="1"]',
         '[ext_resource type="Script" path="res://scripts/rooms/abyss_pit.gd" id="2"]',
         '[ext_resource type="Script" path="res://scripts/rooms/court_block.gd" id="3"]']
    if r["channel"]: s.append('[ext_resource type="Script" path="res://scripts/rooms/sluice_channel.gd" id="4"]')
    for k in sorted({k for k, _, _ in r["props"]}):
        s.append(f'[ext_resource type="PackedScene" path="res://scenes/hub/modules/{k}.tscn" id="{k}"]')
    s += ['', '[node name="Layout" type="Node2D"]', 'script = ExtResource("1")', f'outline = {vec(r["outline"])}',
          'wall_edges = PackedInt32Array(' + ", ".join(str(i) for i in r["walls"]) + ')', '']
    for k, (x, y) in r["markers"].items():
        s += [f'[node name="{k}" type="Marker2D" parent="."]', f'position = Vector2({x:g}, {y:g})', '']
    for i, pit in enumerate(r["pits"]):
        s += [f'[node name="Pit{i}" type="StaticBody2D" parent="."]', 'script = ExtResource("2")', f'outline = {vec(pit)}', '']
    if r["channel"]:
        path, width, bridges = r["channel"]
        s += ['[node name="Channel" type="Node2D" parent="."]', 'script = ExtResource("4")', f'path = {vec(path)}', f'width = {width:g}.0',
              'bridges = PackedFloat32Array(' + ", ".join(f"{x:g}" for x in bridges) + ')', '']
    for i, (x, y, w, d, h, kind) in enumerate(r["blocks"]):
        s += [f'[node name="Block{i}" type="StaticBody2D" parent="."]', 'script = ExtResource("3")', f'position = Vector2({x:g}, {y:g})',
              f'size = Vector2({w:g}, {d:g})', f'height = {h:g}.0', f'kind = {kind}', '']
    count = {}
    for k, x, y in r["props"]:
        count[k] = count.get(k, 0) + 1
        s += [f'[node name="{k.capitalize()}{count[k]}" parent="." instance=ExtResource("{k}")]', f'position = Vector2({x:g}, {y:g})', '']
    open(os.path.join(OUT, key + ".tscn"), "w", newline="\n").write("\n".join(s).rstrip() + "\n")

if __name__ == "__main__":
    for sub in ["catacombs", "sewers"]: os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    ok = True
    for key, r in [*ROOMS.items(), *(("catacombs/" + k, r) for k, r in CRYPT.items()), *(("sewers/" + k, r) for k, r in SIEL.items())]:
        e = check(key, r)
        if e: ok = False; print(key, e)
        write(key, r)
    print("OK" if ok else "FEHLER")
