# Baut scenes/hub/clock_tower.tscn aus den Hof-Modulen nach dem Grundriss in court.js (Laternenhof).
# Aufruf aus dem Projektordner:  python tools/build_court.py
# Die Module selbst liegen unter scenes/hub/modules/ und können im Editor frei umgesetzt werden.
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "scenes" / "hub" / "modules"
MOD.mkdir(parents=True, exist_ok=True)

def module(name, script, root_type, props, ext=None):
	lines = ['[gd_scene format=3]', '', f'[ext_resource type="Script" path="res://scripts/hub/{script}.gd" id="1"]']
	if ext:
		lines.append(f'[ext_resource type="Texture2D" path="{ext}" id="2"]')
	lines += ['', f'[node name="{name}" type="{root_type}"]', 'script = ExtResource("1")']
	lines += [f'{k} = {v}' for k, v in props.items()]
	(MOD / f"{name.lower()}.tscn").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

module("Wall_Gate", "court_wall", "StaticBody2D", {"kind": 0})
module("Wall_Window", "court_wall", "StaticBody2D", {"kind": 1})
module("Wall_Niche", "court_wall", "StaticBody2D", {"kind": 2})
module("Wall_Corner", "court_pillar", "Node2D", {})
module("Fence", "court_fence", "StaticBody2D", {})
module("Dial", "court_dial", "Node2D", {})
module("Floor", "court_floor", "Node2D", {})
module("Lamp", "court_prop", "StaticBody2D", {"art": 'ExtResource("2")', "height": 184.0, "radius": 22.0, "plinth": 4, "lantern": "true"}, "res://assets/hub/lamp.tres")
module("Gargoyle", "court_prop", "StaticBody2D", {"art": 'ExtResource("2")', "height": 180.0, "radius": 42.0, "plinth": 4}, "res://assets/hub/gargoyle.tres")
module("Carriage", "court_prop", "StaticBody2D", {"art": 'ExtResource("2")', "height": 216.0, "radius": 88.0, "plinth": 0}, "res://assets/hub/carriage.tres")
module("Fountain", "court_prop", "StaticBody2D", {"art": 'ExtResource("2")', "height": 228.0, "radius": 84.0, "plinth": 8}, "res://assets/hub/fountain.tres")

# Grundriss Laternenhof (court.js layouts[0]), Weltkoordinaten, Mittelpunkt im Zifferblatt.
poly = [(-1160,-170),(-440,-890),(-160,-890),(0,-730),(160,-890),(440,-890),(1160,-170),(1160,210),(860,510),(650,510),(270,890),(-270,890),(-650,510),(-860,510),(-1160,210)]
props = [(-565,-150,"Carriage",216),(522,-121,"Fountain",228),(-348,-471,"Lamp",184),(348,-471,"Lamp",184),(365,236,"Gargoyle",179),(-365,236,"Gargoyle",179),(0,-575,"Gargoyle",160),(-746,80,"Lamp",170),(746,80,"Lamp",170),(221,628,"Lamp",178),(-221,628,"Lamp",178)]
kinds = {0: "Wall_Gate", 1: "Wall_Window", 2: "Wall_Niche"}

def v(x, y):
	return f"Vector2({x:g}, {y:g})"

ext = ['[ext_resource type="Script" path="res://scripts/hub/clock_tower.gd" id="1"]', '[ext_resource type="PackedScene" path="res://scenes/player/player.tscn" id="2"]']
ids = {}
for i, name in enumerate(["Floor","Dial","Wall_Gate","Wall_Window","Wall_Niche","Wall_Corner","Fence","Lamp","Gargoyle","Carriage","Fountain"]):
	ids[name] = f"m{i}"
	ext.append(f'[ext_resource type="PackedScene" path="res://scenes/hub/modules/{name.lower()}.tscn" id="m{i}"]')

nodes = ['[node name="ClockTower" type="Node2D"]', 'script = ExtResource("1")', '']
nodes += ['[node name="Ground" type="Node2D" parent="."]', 'z_index = -10', '']
outline = ", ".join(f"{x:g}, {y:g}" for x, y in poly)
nodes += ['[node name="Floor" parent="Ground" instance=ExtResource("m0")]', f'outline = PackedVector2Array({outline})', '']
nodes += ['[node name="Dial" parent="Ground" instance=ExtResource("m1")]', '']
nodes += ['[node name="Walls" type="Node2D" parent="."]', 'z_index = -3', '']
counts = {}
for k in range(len(poly)):
	(x, y), (u, w) = poly[k], poly[(k + 1) % len(poly)]
	dx, dy = u - x, w - y
	n = max(1, round(math.hypot(dx, dy) / 295))
	for j in range(n):
		cx, cy = x + dx * (j + .5) / n, y + dy * (j + .5) / n
		length = math.hypot(dx, dy) / n
		angle = math.atan2(dy, dx)
		if dx > 0:
			gate = (k == 0 or k == 5) and j == n // 2
			kind = kinds[0 if gate else (j + k) % 2 + 1]
			parent = "Walls"
		else:
			kind, parent = "Fence", "Fences"
		counts[kind] = counts.get(kind, 0) + 1
		if parent == "Fences" and "fences" not in counts:
			counts["fences"] = 1
			nodes += ['[node name="Fences" type="Node2D" parent="."]', 'z_index = 5', '']
		nodes += [f'[node name="{kind}{counts[kind]}" parent="{parent}" instance=ExtResource("{ids[kind]}")]', f'position = {v(round(cx,1), round(cy,1))}', f'rotation = {angle:.6f}', f'length = {length:.1f}', '']
	if dx > 0 or (k > 0 and poly[k-1][0] < poly[k][0]):
		counts["Wall_Corner"] = counts.get("Wall_Corner", 0) + 1
		nodes += [f'[node name="Wall_Corner{counts["Wall_Corner"]}" parent="Walls" instance=ExtResource("{ids["Wall_Corner"]}")]', f'position = {v(x, y)}', '']
nodes += ['[node name="World" type="Node2D" parent="."]', 'y_sort_enabled = true', '']
for x, y, kind, h in props:
	counts[kind] = counts.get(kind, 0) + 1
	nodes += [f'[node name="{kind}{counts[kind]}" parent="World" instance=ExtResource("{ids[kind]}")]', f'position = {v(x, y)}', f'height = {h:.1f}', '']
nodes += ['[node name="Hunter" parent="World" instance=ExtResource("2")]', 'position = Vector2(0, -260)', '']
# Stationen: Uhr im Zifferblatt, Waffen am Westtor, Glocken unter dem Nordwasserspeier, Aufbruch am Osttor.
for name, (x, y) in {"Clock": (0, 0), "Rack": (-725, -455), "Bells": (0, -470), "Gate": (725, -455)}.items():
	nodes += [f'[node name="{name}" type="Marker2D" parent="."]', f'position = {v(x, y)}', '']
nodes += ['[node name="Interface" type="CanvasLayer" parent="."]', '']
text = "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(nodes)
(ROOT / "scenes" / "hub" / "clock_tower.tscn").write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")
print("Hof gebaut:", {k: c for k, c in counts.items() if k != "fences"})
