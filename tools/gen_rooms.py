"""Erzeugt die Raum-Szenen der Altstadt nach dem Hades-Prinzip (Plateau, Wände hinten, Blöcke als Deckung)."""
import math, random, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ignore"
GATE = 300
RADIUS = {"lamp": 22, "gargoyle": 42, "carriage": 88, "fountain": 84}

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

def room(name, outline, walls, markers, pits=(), props=(), blocks=(), probes=((550, 365), (640, 365))):
    return dict(name=name, outline=outline, walls=walls, markers=markers, pits=list(pits), props=list(props), blocks=list(blocks), probes=probes)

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
    for k in sorted({k for k, _, _ in r["props"]}):
        s.append(f'[ext_resource type="PackedScene" path="res://scenes/hub/modules/{k}.tscn" id="{k}"]')
    s += ['', '[node name="Layout" type="Node2D"]', 'script = ExtResource("1")', f'outline = {vec(r["outline"])}',
          'wall_edges = PackedInt32Array(' + ", ".join(str(i) for i in r["walls"]) + ')', '']
    for k, (x, y) in r["markers"].items():
        s += [f'[node name="{k}" type="Marker2D" parent="."]', f'position = Vector2({x:g}, {y:g})', '']
    for i, pit in enumerate(r["pits"]):
        s += [f'[node name="Pit{i}" type="StaticBody2D" parent="."]', 'script = ExtResource("2")', f'outline = {vec(pit)}', '']
    for i, (x, y, w, d, h, kind) in enumerate(r["blocks"]):
        s += [f'[node name="Block{i}" type="StaticBody2D" parent="."]', 'script = ExtResource("3")', f'position = Vector2({x:g}, {y:g})',
              f'size = Vector2({w:g}, {d:g})', f'height = {h:g}.0', f'kind = {kind}', '']
    count = {}
    for k, x, y in r["props"]:
        count[k] = count.get(k, 0) + 1
        s += [f'[node name="{k.capitalize()}{count[k]}" parent="." instance=ExtResource("{k}")]', f'position = Vector2({x:g}, {y:g})', '']
    open(os.path.join(OUT, key + ".tscn"), "w", newline="\n").write("\n".join(s).rstrip() + "\n")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ok = True
    for key, r in ROOMS.items():
        e = check(key, r)
        if e: ok = False; print(key, e)
        write(key, r)
    print("OK" if ok else "FEHLER")
