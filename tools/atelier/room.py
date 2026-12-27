"""Rendert einen Raum aus seinem Bauplan in plan.py und schreibt Bilder, Maße und Szene fürs Spiel.

python tools/atelier/room.py old_town/market [halb] [rendern | malen] [szene]
halb: halbe Größe zum Ansehen. rendern: nur Blender. malen: Blender überspringen, nur neu zeichnen. szene: nur die .tscn schreiben.
Braucht: pip install bpy OpenEXR numpy numba scipy opencv-python shapely.

Raumachsen: a läuft im Bild nach rechts unten, b nach links unten. Einheit = 100 Weltpixel.
Hinterkanten des Grundrisses werden Wände, Vorderkanten Bruchkanten über der Tiefe.
"""
import json
import math
import pickle
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
sys.path.append(str(HERE))
import plan  # noqa: E402

ROOT = HERE.parent.parent
C45 = math.sqrt(.5)
WALL_H = 5.4
DOOR = (.72, 1.72)	# halbe Breite und Kämpferhöhe der Tore
STEP = 16
INSET = .14
SOFT = {'candles', 'urns', 'bonepile', 'bookpile', 'cups', 'kegs'}


def world(r, a, b):
	ox, oy = r.get('shift', (0, 0))
	return (round((a - b) * C45 * 100 + ox, 1), round((a + b) * C45 * 100 + oy, 1))


# ------------------------------------------------------------------ Grundriss
def ground(r):
	return Polygon(r['floor'], r['voids'])


def edges(r):
	"""Kanten als (Art, fest, von, bis, Nummer): R = rechte Rückwand (b fest), L = linke (a fest), r / l Vorderkanten,
	Q / K hintere Kanten, hinter denen noch Boden liegt: Eine Mauer würde ihn verdecken, dort bleibt es offen.
	Nummer ist der Index im Außenrand, an eingeschlossenen Löchern None."""
	F = ground(r)
	out = []
	for ring, outer in [(r['floor'], True)] + [(v, False) for v in r['voids']]:
		for i, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
			m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
			flat = p[1] == q[1]
			lo, hi = sorted((p[0], q[0]) if flat else (p[1], q[1]))
			kind = 'r' if flat else 'l'
			if F.contains(Point(m[0], m[1] + .05) if flat else Point(m[0] + .05, m[1])):
				d = WALL_H * .76 / .65 / math.sqrt(2)
				hidden = Polygon([(lo, p[1]), (hi, p[1]), (hi - d, p[1] - d), (lo - d, p[1] - d)] if flat else [(p[0], lo), (p[0], hi), (p[0] - d, hi - d), (p[0] - d, lo - d)])
				kind = kind.upper() if hidden.intersection(F).area < .4 else 'QK'[not flat]
			out.append((kind, p[1] if flat else p[0], lo, hi, i if outer else None))
	return out


def door_spots(r):
	"""Tore: (Kante, Stelle) nach (a, b) auf der Wandlinie. Seite wie R oder L, mit Zahl für die Wand auf dieser Linie."""
	res = []
	for side, at in r['doors']:
		for k, fix, lo, hi, i in edges(r):
			if k == side[0] and (len(side) == 1 or abs(fix - float(side[1:])) < .01) and lo + 1.4 < at < hi - 1.4:
				res.append((k, fix, at))
				break
		else:
			raise SystemExit(f'{r["key"]}: Tor {side} {at} liegt an keiner Wand')
	return res


def place(foot, a, b, yaw):
	"""Grundriss einer Requisite (y nach hinten) in Raumachsen (b nach vorne)."""
	t = math.radians(yaw)
	return [(a + x * math.cos(t) - y * math.sin(t), b - (x * math.sin(t) + y * math.cos(t))) for x, y in foot]


def body(r, name, foot):
	"""Was von einem Grundriss wirklich sperrt. INSET bleibt unter dem Radius der Figuren (16 Weltpixel): Ihre Mitte
	kommt nie auf den Grundriss, die Reihenfolge beim Zeichnen stimmt also weiter. Kleinkram aus SOFT sperrt gar nicht."""
	if not r.get('free'):
		return foot
	if name in SOFT:
		return []
	q = Polygon(foot).buffer(-INSET)
	return list(q.exterior.coords)[:-1] if not q.is_empty else []


def footprints(r):
	"""Ohne Blender: Grundrisse aller Requisiten. props.py braucht dafür nur einen Zuhörer ohne Wirkung."""
	import props

	class Dummy:
		def __getattr__(self, _):
			return self

		def __call__(self, *_, **__):
			return self

		def __enter__(self):
			return self

		def __exit__(self, *_):
			return False

		def __getitem__(self, _):
			return self

		def __iter__(self):
			return iter(())
	import pieces
	from mesh import Shape
	res = []
	for i, (name, a, b, yaw, kw) in enumerate(plan.items(r)):
		c = Ctx(r, Shape(i), Shape(i), Shape(i), a, b, yaw)
		res.append((name, a, b, yaw, getattr(props, name)(c, **kw)))
	return res


def check(r, feet):
	"""Prüft wie tests/content/rooms.gd, ob alles frei und erreichbar ist."""
	F = ground(r)
	free = F.buffer(-.21, join_style=2)
	for p in pits(r):
		free = free.difference(p.buffer(.22))
	bad = []
	for name, a, b, yaw, f in feet:
		if f:
			q = Polygon(place(f, a, b, yaw))
			if name != 'sluice' and q.difference(F.buffer(.12)).area > .02:
				bad.append(f'{r["key"]}: {name} {a, b} ragt über den Grundriss')
			free = free.difference(q.buffer(.22))
	lamp = r['lamp']
	walk = free.difference(Point(lamp).buffer(.52))
	start = Point(r['start'])
	area = max((g for g in getattr(walk, 'geoms', [walk]) if g.buffer(.05).contains(start)), key=lambda g: g.area, default=None)
	if area is None:
		return [f'{r["key"]}: Start liegt nicht frei']
	d = 56 / 100 * C45
	spots = {'lamp': (lamp[0] + d, lamp[1] + d), 'station': r['station']}
	if 'station2' in r:
		spots['station2'] = r['station2']
	spots |= {f'spawn{i}': s for i, s in enumerate(r['spawns'])}
	for i, (k, fix, at) in enumerate(door_spots(r)):
		p = (at, fix) if k == 'R' else (fix, at)
		spots[f'tor{i}'] = (p[0] + .425, p[1] + .425)
	for n, p in spots.items():
		if not area.buffer(-.03).contains(Point(p)):
			bad.append(f'{r["key"]}: {n} {p} nicht erreichbar')
		if 'channel' in r and n not in ('tor',) and trench(r).buffer(.1).contains(Point(p)):
			bad.append(f'{r["key"]}: {n} steht in der Rinne')
		if n.startswith('spawn') and math.dist(p, r['start']) < 3.1:
			bad.append(f'{r["key"]}: {n} zu nah am Start')
	if 'channel' in r:
		c = r['channel']
		for a in c['bridges']:
			for q in (0, c['w'] / 2 + .32, -c['w'] / 2 - .32):
				if not area.contains(Point(a + q, c['b'] + q)):
					bad.append(f'{r["key"]}: Steg {a} ist zugestellt')
	return bad


def pits(r):
	return [Point(a, b).buffer(rad, 6) if len(q) == 0 else box(a, b, rad, q[0]) for a, b, rad, *q in r.get('pits', [])]


def trench(r):
	"""Rinne der Siele als Fläche in Raumachsen."""
	if 'channel' not in r:
		return None
	c = r['channel']
	a0, a1 = c.get('a', (-1, 90))
	return box(a0, c['b'] - c['w'] / 2, a1, c['b'] + c['w'] / 2).intersection(ground(r))


# ------------------------------------------------------------------ Bauen
class Ctx:
	"""Was eine Requisite beim Bauen kennt: drei Formen und die Anmeldung von Licht."""
	lights, flames, halos = [], [], []

	def __init__(self, r, q, l, g, a, b, yaw):
		self.r, self.q, self.l, self.g = r, q, l, g
		self.at = a, b, math.radians(yaw)
		self.warm = r['hue']['A'][0] in 'ef'
		for s in (q, l, g):
			s.push((a, -b, 0), yaw)

	def spot(self, x, y):
		a, b, t = self.at
		return a + x * math.cos(t) - y * math.sin(t), b - (x * math.sin(t) + y * math.cos(t))

	def core(self, group, k=.75):
		"""Farbe der Lichtgruppe, k = 0 dunkel bis 1 fast weiß."""
		h = np.array([int(self.r['hue'][group][i:i + 2], 16) / 255 for i in (0, 2, 4)])
		return h * k / .6 if k < .6 else h + (1 - h) * (k - .5)

	def light(self, group, x, y, z, e):
		self.lights.append((group, *self.spot(x, y), z, e))

	def flame(self, x, y, z, group='A', size=1.0):
		self.flames.append((*self.spot(x, y), z, group, size))

	def halo(self, x, y, z, rad, group='A'):
		self.halos.append((*self.spot(x, y), z, rad, group))


def fill(lo, hi, taken, cycle, widths, start):
	"""Verteilt Wandfelder gleichmäßig auf die Lücken zwischen den Toren."""
	res, n = [], start
	marks = sorted(taken)
	cur = lo
	for a, b in marks + [(hi, hi)]:
		room_ = a - cur
		pick = []
		while True:
			f = cycle[n % len(cycle)]
			if sum(widths[q] for q in pick) + widths[f] > room_ - .15:
				# kleineres Feld versuchen
				f = min(cycle, key=lambda q: widths[q])
				if sum(widths[q] for q in pick) + widths[f] > room_ - .15 or (pick and pick[-1] == f):
					break
			pick.append(f)
			n += 1
		gap = (room_ - sum(widths[q] for q in pick)) / (len(pick) + 1)
		x = cur + gap
		for q in pick:
			res.append((q, x + widths[q] / 2))
			x += widths[q] + gap
		cur = b
	return res, n


WIDE = {'fenster': 1.9, 'pfeiler': .95, 'nische': 2.1, 'grab': 2.2, 'schacht': 1.8, 'gitter': 1.9, 'haus': 1.6, 'leiter': .9, 'fackel': .7}


def build(r):
	import bpy
	from mathutils import Matrix

	import pieces as p
	import props
	import stage
	import walls
	from mesh import Shape
	scene = stage.reset()
	R45 = Matrix.Rotation(math.radians(-45), 4, 'Z')
	Ctx.lights, Ctx.flames, Ctx.halos = [], [], []
	seed = zlib.crc32(r.get('seed', r['key']).encode()) % 1000

	def out(shape, name, idx, shadow=True):
		if not shape.f:
			return
		o = shape.build(name, idx)
		o.data.materials.append(stage.material())
		o.matrix_world = R45
		o.visible_shadow = shadow

	T = r['_style']
	F = ground(r)
	flip = lambda g: Polygon([(x, -y) for x, y in g.exterior.coords], [[(x, -y) for x, y in i.coords] for i in g.interiors]) if g.geom_type == 'Polygon' else unary_union([flip(q) for q in getattr(g, 'geoms', [])])
	doors = door_spots(r)
	holes = pits(r)
	canal = trench(r)
	centre = r.get('centre')
	keep = F
	for h in holes:
		keep = keep.difference(h)
	if canal is not None:
		keep = keep.difference(canal)
	# ---- Boden: von jedem Tor läuft ein Weg in den Raum
	w = .6
	lanes = []
	for k, fix, at in doors:
		lanes.append(box(at - w, fix, at + w, 90) if k == 'R' else box(fix, at - w, 90, at + w))
	for q in r.get('lanes', []):
		lanes.append(box(*q))
	lane = unary_union(lanes).intersection(keep)
	body = keep
	if centre:
		kind, ca, cb, rad = centre
		body = body.difference(Point(ca, cb).buffer(rad, 24))
		lane = lane.difference(Point(ca, cb).buffer(rad, 24))
	f = Shape(seed)
	rim = lane.buffer(.16, join_style=2).difference(lane).intersection(body)
	stone = T['stone']
	p.pave(f, flip(body.difference(lane.buffer(.16, join_style=2))), T['floor'], *stone)
	long = [q for q, (k, _, _) in zip(lanes, doors) if k == 'R']
	up = unary_union(long).intersection(lane) if long else Polygon()
	p.pave(f, flip(up), T['path'], (.38, .74), .42, True)
	p.pave(f, flip(lane.difference(up)), T['path'], (.38, .74), .42)
	p.pave(f, flip(rim), T['rim'], (.7, 1.3), .9, z=.012)
	for g in p.polys(flip(keep.buffer(-.03, join_style=2))):
		# Unterlage in Streifen, damit Löcher offen bleiben
		x0, y0, x1, y1 = g.bounds
		for x in np.arange(x0, x1, 1.0):
			for q in p.polys(g.intersection(box(x, y0, x + 1.0, y1))):
				if not q.interiors:
					f.slab(np.array(q.exterior.coords)[:-1], -.4, -.17, '15191e')
				else:
					for y in np.arange(y0, y1, .5):
						for t in p.polys(q.intersection(box(x, y, x + 1, y + .5))):
							if not t.interiors:
								f.slab(np.array(t.exterior.coords)[:-1], -.4, -.17, '15191e')
	out(f, 'boden', 4)
	if centre:
		d, dg = Shape(seed + 1), Shape(seed + 2)
		c = Ctx(r, d, Shape(0), dg, ca, cb, 0)
		getattr(walls, kind)(c, rad)
		out(d, 'mitte', 11)
		out(dg, 'mitte_g', 12, False)

	# ---- Wände
	st, lids, glow, lead, dark = (Shape(seed + k) for k in range(5, 10))
	kit = (st, lids, glow, lead, dark)
	turn = seed
	windows = []
	E = edges(r)
	for k, fix, lo, hi, _ in E:
		if k not in 'RL':
			continue
		right = k == 'R'
		for s in kit:
			s.push((0, -fix, 0) if right else (fix, 0, 0), 0 if right else 90)
		x0, x1 = (lo, hi) if right else (-hi, -lo)
		gates = [(q if right else -q) for kk, ff, q in doors if kk == k and ff == fix]
		half = 2.05 if T['rich'] else 1.5
		marks = [(g - half, g + half) for g in gates]
		feats, turn = fill(x0 + .1, x1 - .1, marks, r.get('walls', T['walls']), WIDE, turn)
		for kind, x in feats:
			if kind in ('fenster', 'gitter'):
				windows.append((right, fix, x if right else -x, kind))
		c = Ctx(r, Shape(0), Shape(0), Shape(0), 0, 0, 0)
		c.q, c.l, c.g = st, lids, glow
		c.lead, c.dark = lead, dark
		c.spot = (lambda fix: lambda x, y: (x, fix - y))(fix) if right else (lambda fix: lambda x, y: (fix - y, -x))(fix)
		walls.wall(c, T, x0, x1, WALL_H, feats, gates, DOOR, r)
		for s in kit:
			s.at.pop()
	out(st, 'wand', 1)
	out(lids, 'wanddeckel', 3)
	out(glow, 'glas', 2, False)
	out(lead, 'blei', 1)
	out(dark, 'nacht', 1, False)

	# ---- Unterbau, Schächte, Rinne
	u, ul, ug = Shape(seed + 11), Shape(seed + 12), Shape(seed + 13)
	for k, fix, lo, hi, _ in E:
		if k == 'r':
			walls.under(u, ul, T, (lo, -fix, 0), 0, hi - lo)
		elif k == 'l':
			walls.under(u, ul, T, (fix, -hi, 0), 90, hi - lo)
	for h in holes:
		walls.shaft(u, ul, T, h)
	c = Ctx(r, u, ul, ug, 0, 0, 0)
	if canal is not None:
		walls.canal(c, r, canal)
	giants = walls.depth(c, r, F, seed)
	if r['region'] == 'sewers':
		lake = Shape(seed + 14)
		walls.lake(lake, F, canal, seed)
		out(lake, 'see', 25)
	out(u, 'unterbau', 21)
	out(ul, 'unterdeckel', 23)
	out(ug, 'untergrund_g', 22, False)

	# ---- Requisiten
	info = []

	def prop(key, a, b, yaw, fn, solid=True, **kw):
		n = 5 + len(info)
		q, l, g = Shape(seed + 40 + n), Shape(seed + 80 + n), Shape(seed + 120 + n)
		c = Ctx(r, q, l, g, a, b, yaw)
		foot = fn(c, **kw)
		for s in (q, l, g):
			s.at.pop()
		out(q, key, n * 10 + 1)
		out(l, key + '_l', n * 10 + 3)
		out(g, key + '_g', n * 10 + 2, False)
		if foot:
			info.append({'name': f'{key}{n}', 'id': n, 'foot': list(place(foot, a, b, yaw)), 'solid': solid})
		else:
			info.append(None)
	for name, a, b, yaw, kw in plan.items(r):
		prop(name, a, b, yaw, getattr(props, name), **kw)
	for a, b, yaw, name, z, k in giants:
		def giant(c, name=name, z=z, k=k):
			with c.q.push((0, 0, z), s=k):
				c.q.cached(HERE / 'cache' / f'{name}.npz', T['giant'])
			return [(-.8, -.8), (.8, -.8), (.8, .8), (-.8, .8)]
		prop('riese', a, b, yaw, giant, False)
	for k, fix, lo, hi, _ in E:
		if k in 'rl':
			for s0, s1 in walls.rails(seed, lo, hi, canal, k):
				def rail(c, L=s1 - s0):
					walls.rail(c, T, L)
					return [(0, -.12), (L, -.12), (L, .12), (0, .12)]
				if k == 'r':
					prop('rand', s0, fix - .18, 0, rail, False)
				else:
					prop('rand', fix - .18, s1, 90, rail, False)
		elif k in 'QK':
			def low(c, L=hi - lo):
				walls.rail(c, T, L)
				return [(0, -.12), (L, -.12), (L, .12), (0, .12)]
			if hi - lo > .8:
				prop('rand', *((lo, fix + .16, 0) if k == 'Q' else (fix + .16, hi, 90)), low, False)
	if canal is not None:
		# Stege liegen flach im Boden und kommen als eigenes Bild über das Wasser
		for a in r['channel']['bridges']:
			prop('steg', a, r['channel']['b'], 90, walls.deck, False, L=r['channel']['w'] + .52)
			info[-1]['flat'] = True
	rb = Shape(seed + 200)
	rng = np.random.default_rng(seed)
	walkway = F.buffer(-.5)
	solid = unary_union([Polygon(place(ft, a, b, y)).buffer(.1) for _, a, b, y, ft in footprints_cache(r) if ft] + holes + ([canal] if canal is not None else []))
	for _ in range(round(F.area / 16)):
		a, b = rng.uniform(*F.bounds[::2]), rng.uniform(*F.bounds[1::2])
		if walkway.contains(Point(a, b)) and not solid.contains(Point(a, b)):
			(walls.litter if rng.random() < .55 else walls.scree)(rb, T, a, -b, rng)
	out(rb, 'schutt', 31)

	# ---- Licht
	def L(kind, group, e, pos, aim=None, **kw):
		stage.lamp(kind, group, e, pos, aim, frame=R45, **kw)
	L('SUN', 'mond', 2.6, (-3.2, 2.2, 7), (0, 0, 0), size=.02)
	for right, fix, at, kind in windows:
		# Steht hinter der Mauer schon die nächste Kammer, rückt der Strahler näher heran, sonst trifft er deren Mauerkrone.
		d = 7.5
		while d > 2.4 and (LineString([(at, fix - 1.6), (at, fix - d)]) if right else LineString([(fix - 1.6, at), (fix - d, at)])).buffer(1.3).intersects(F.buffer(.8).difference(box(at - 4, fix - 1.6, at + 4, fix + 9) if right else box(fix - 1.6, at - 4, fix + 9, at + 4))):
			d -= .3
		near = d / 7.5
		pos = (at, -fix + d, 3 + 5.6 * near) if right else (fix - d, -at, 3 + 5.6 * near)
		aim = (at, -fix, 3.0) if right else (fix, -at, 3.0)
		L('SPOT', 'fenster', 9000 * near ** 2, pos, aim, size=.05, angle=2 * math.degrees(math.atan(math.tan(math.radians(9.5)) / near)), blend=.05)
		if near < 1:
			print(r['key'], 'Fensterlicht näher', round(at, 1), round(d, 1))
	for k, fix, at in doors:
		for y, z, e in ((-.1, 1.2, 150), (-1.2, 1.4, 80)):
			L('POINT', 'tor', e, (at, -fix + y, z) if k == 'R' else (fix - y, -at, z), size=.2)
	for group, a, b, z, e in Ctx.lights:
		L('POINT', group, e, (a, -b, z), size=.12)
	x0, y0, x1, y1 = F.bounds
	for a, b, yaw, name, z, k in giants:
		side = 1 if a > (x0 + x1) / 2 else -1
		L('SPOT', 'rot', 4200, (a + 4 * side + .6, -b + 4 * side, 1.0 + z), (a, -b, z + 1.8), size=.3, angle=50, blend=.7)
	k = max(1, (x1 + y1) / 27)
	L('AREA', 'fuell', 420 * k * k, (x1 + 2 * k, -y1 - 3.5 * k, 9 * k), ((x0 + x1) / 2, -(y0 + y1) / 2, 0), size=8 * k)
	L('AREA', 'tiefe', 900 * k * k, (x1 + 3, -y1 - 4.5, -9), ((x0 + x1) / 2, -(y0 + y1) / 2, -5), size=9 * k)
	return scene, info, windows, list(Ctx.flames), list(Ctx.halos)


_feet = {}


def footprints_cache(r):
	if r['key'] not in _feet:
		keep = Ctx.lights, Ctx.flames, Ctx.halos
		Ctx.lights, Ctx.flames, Ctx.halos = [], [], []
		_feet[r['key']] = footprints(r)
		Ctx.lights, Ctx.flames, Ctx.halos = keep
	return _feet[r['key']]


def frame(r):
	"""Bildausschnitt in Einheiten der Spielwelt ohne Versatz."""
	xs = [(a - b) * C45 for a, b in r['floor']]
	ys = [(a + b) * C45 for a, b in r['floor']]
	return min(xs) - 1.3, min(ys) * .65 - WALL_H * .76 - .8, max(xs) + 1.3, max(ys) * .65 + 5.2


CACHE = '%s/atelier_%s_%d.pickle'


def render(r, half):
	import stage
	stage.PPU = 60 if half else 112.5
	_, info, windows, flames, halos = build(r)
	v = stage.View(*frame(r))
	L = stage.layers(v, r['key'].replace('/', '_') + ('h' if half else ''), 6, 1.0 if half else .66)
	L['n'] = L['n'].astype(np.float16)
	L['col'], L['id'] = L['col'].astype(np.float16), L['id'].astype(np.int16)
	name = CACHE % (stage.TMP, r['key'].replace('/', '_'), half)
	pickle.dump((L, info, windows, flames, halos, v.box, stage.PPU), open(name, 'wb'), 4)
	return name


def paint(r, half):
	import ink
	import stage
	L, info, windows, flames, halos, view, ppu = pickle.load(open(CACHE % (stage.TMP, r['key'].replace('/', '_'), half), 'rb'))
	L['id'] = L['id'].astype(np.int32)
	T = r['_style']
	F = ground(r)
	tex, k = floor_drawing(r, T)
	a0, b0 = F.bounds[0], F.bounds[1]

	def decal(P):
		x, y = P[..., 0] * C45 - P[..., 1] * C45, -(P[..., 0] * C45 + P[..., 1] * C45)
		m = cv2.remap(tex, ((x - a0) * k).astype(np.float32), ((y - b0) * k).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32) / 255
		return m, np.zeros(3, np.float32) + .1, m * .0
	P = L['p'][::2, ::2]
	h, w = L['light']['mond'].shape
	P = P[:h, :w]
	x, y, z = P[..., 0] * C45 - P[..., 1] * C45, -(P[..., 0] * C45 + P[..., 1] * C45), P[..., 2]
	pool = np.full((h, w), .10, np.float32)
	for a, b, rad, e in r.get('pools') or auto_pools(r):
		pool += e * np.exp(-((x - a) ** 2 + (y - b) ** 2) / rad ** 2)
	Q = L['light']
	Q['mond'] = Q['mond'] * np.clip(pool, 0, 1.3) * np.exp(-np.maximum(z - 1.2, 0) * .55)
	fall = np.exp(np.minimum(z, 0) * .55)
	for q in Q:
		if q not in ('tiefe', 'rot'):
			Q[q] = Q[q] * fall
	Q['fuell'] = Q['fuell'] * np.exp(-np.maximum(z - 1.5, 0) * .45)
	Q['tiefe'] = Q['tiefe'] * np.clip((-z - 1.5) / 5, 0, 1) * (z > -8.8)
	if 'rot' in Q:
		giants = [q['id'] for q in info if q and q['name'].startswith('riese')]
		ids = L['id'][::2, ::2][:h, :w] // 10
		Q['rot'] = Q['rot'] * (.5 * np.clip(.25 - z, 0, 1) + .5 * np.isin(ids, giants))
	hue = r['hue']
	power = dict(mond=.46, fenster=.75, A=.55, B=.55, tor=.24, rot=.5, fuell=.4, tiefe=.7) | r['power']
	base = {'fuell': '4a58a8', 'tiefe': '2a9a9a', 'rot': 'ff2f4a', 'tor': 'a45cff', 'fenster': '8a5cff'} | hue
	colors = {g: (base[g], power[g]) for g in Q}
	img, cov, ex = ink.draw(L, colors, decal, weight=.62 if half else 1.0, snow=r.get('snow', T['snow']), exposure=r.get('exposure', 1.12))
	# Belichtung: ein Drittel des Bodens soll klar lesbar sein, egal wie dunkel die Farben des Raums sind
	on = L['id'][::2, ::2][:h, :w] % 10 == 4
	lum = img[on].max(-1)
	img *= np.clip(.115 / np.percentile(lum, 68), .85, 1.75)
	cv2.imwrite(f'{stage.TMP}/atelier_{r["key"].replace("/", "_")}.png', ink.grade(img)[..., ::-1])
	if not half:
		export(r, L, img, ex, info, windows, flames, halos, view, ppu, colors)
		tscn(r)
	m = ink.grade(img).max(-1)
	print(r['key'], img.shape, 'Boden unter 90:', round(float((m[on] < 90).mean()) * 100), '%, Belichtung', round(float(.115 / np.percentile(lum, 68)), 2), flush=True)


def auto_pools(r):
	F = ground(r)
	c = F.representative_point() if not F.contains(F.centroid) else F.centroid
	k = math.sqrt(max(1, F.area / 160))
	res = [(c.x, c.y, 3.2 * k, .95)]
	for s in r['spawns']:
		res.append((s[0], s[1], 2.1 * k, .5))
	return res


def floor_drawing(r, T):
	"""Eingelegte Linien in den Feldern zwischen den Wegen, dazu Tuschespritzer."""
	F = ground(r)
	x0, y0, x1, y1 = F.bounds
	k = 140
	im = np.zeros((int((y1 - y0) * k) + 2, int((x1 - x0) * k) + 2), np.uint8)
	pt = lambda a, b: (int((a - x0) * k * 16), int((b - y0) * k * 16))
	A = lambda *q: dict(lineType=cv2.LINE_AA, shift=4)
	free = F
	for h in pits(r):
		free = free.difference(h.buffer(.3))
	if 'channel' in r:
		free = free.difference(trench(r).buffer(.3))
	if r.get('centre'):
		_, ca, cb, rad = r['centre']
		free = free.difference(Point(ca, cb).buffer(rad + .05))
	xs, ys = {x for x, _ in r['floor']}, {y for _, y in r['floor']}
	for kk, fix, at in door_spots(r):
		(xs if kk == 'R' else ys).update((at - .78, at + .78))
	for q in pits(r) + ([trench(r)] if 'channel' in r else []):
		xs.update((q.bounds[0] - .3, q.bounds[2] + .3)) if 'channel' not in r else None
		ys.update((q.bounds[1] - .3, q.bounds[3] + .3))
	xs, ys = sorted(xs), sorted(ys)
	lanes = [(kk, at) for kk, _, at in door_spots(r)]
	for a0, a1 in zip(xs, xs[1:]):
		for b0, b1 in zip(ys, ys[1:]):
			m = (a0 + a1) / 2, (b0 + b1) / 2
			if any(abs((m[0] if kk == 'R' else m[1]) - at) < .7 for kk, at in lanes) or a1 - a0 < 1.1 or b1 - b0 < 1.1:
				continue
			cell = box(a0 + .22, b0 + .22, a1 - .22, b1 - .22)
			if not free.contains(cell):
				if not r.get('centre') or not F.contains(cell):
					continue
			clip = np.zeros_like(im)
			cv2.rectangle(clip, pt(a0 + .3, b0 + .3), pt(a1 - .3, b1 - .3), 255, -1, cv2.LINE_AA, 4)
			new = np.zeros_like(im)
			cx, cy = (a0 + a1) / 2, (b0 + b1) / 2
			style = T['inlay']
			for i in np.arange(-int((a1 - a0) / 2) - 1, int((a1 - a0) / 2) + 2):
				for j in np.arange(-int((b1 - b0) / 2) - 1, int((b1 - b0) / 2) + 2):
					u, v = cx + i * 1.02, cy + j * 1.02
					circ = lambda a, b, rad, t, s=0, e=360: cv2.ellipse(new, pt(a, b), (int(rad * k * 16),) * 2, 0, s, e, 255, t, cv2.LINE_AA, 4)
					line = lambda *q: cv2.line(new, pt(*q[:2]), pt(*q[2:4]), 255, q[4], cv2.LINE_AA, 4)
					if style == 'pass':
						for q in range(4):
							circ(u + math.cos(q * math.pi / 2) * .23, v + math.sin(q * math.pi / 2) * .23, .23, 3)
						circ(u, v, .49, 2)
						circ(u + .51, v + .51, .13, 2)
					elif style == 'raute':
						for d in (.5, .34):
							for q in range(4):
								e0, e1 = q * math.pi / 2, (q + 1) * math.pi / 2
								line(u + math.cos(e0) * d, v + math.sin(e0) * d, u + math.cos(e1) * d, v + math.sin(e1) * d, 3 if d > .4 else 2)
						circ(u, v, .12, 3)
						circ(u + .51, v + .51, .16, 2)
					else:
						for n, rad in enumerate((.5, .36, .22)):
							circ(u, v, rad, 3 - n // 2, 180, 360)
							circ(u + .51, v + .51, rad, 3 - n // 2, 180, 360)
			for t, q in ((4, .22), (2, .3)):
				cv2.rectangle(new, pt(a0 + q, b0 + q), pt(a1 - q, b1 - q), 255, t, cv2.LINE_AA, 4) if q < .25 else None
			new = np.where(clip > 0, new, 0)
			cv2.rectangle(new, pt(a0 + .22, b0 + .22), pt(a1 - .22, b1 - .22), 255, 4, cv2.LINE_AA, 4)
			im = np.maximum(im, new)
	rng = np.random.default_rng(zlib.crc32(r['key'].encode()))
	for _ in range(5):
		a, b = rng.uniform(x0 + 1, x1 - 1), rng.uniform(y0 + 1, y1 - 1)
		q, w = rng.uniform(0, math.tau), rng.uniform(.4, .8)
		for i in range(40):
			d = abs(rng.normal()) * w
			e = q + rng.normal() * .7
			cv2.ellipse(im, pt(a + math.cos(e) * d, b + math.sin(e) * d), (int(k * 16 * rng.uniform(.01, .11) * (1.2 - min(d / w, 1.9) * .5)), int(k * 16 * rng.uniform(.008, .05))), math.degrees(e), 0, 360, 255, -1, cv2.LINE_AA, 4)
	return im, k


# ------------------------------------------------------------------ Ausgabe
FLICKER = {'A': ('A',), 'B': ('B',), 'fenster': ('fenster',)}


def webp(path, a, q):
	from PIL import Image
	a = a[..., ::-1] if a.ndim == 3 and a.shape[2] == 3 else a[..., [2, 1, 0, 3]] if a.ndim == 3 else a
	Image.fromarray(a).save(path, quality=q, method=4, exact=False)


def export(r, L, img, ex, info, windows, flames, halos, view, ppu, colors):
	import ink
	import stage
	out = ROOT / 'art/raeume' / r['key']
	out.mkdir(parents=True, exist_ok=True)
	for old in out.glob('*.webp'):
		old.unlink()
	h, w = img.shape[:2]
	ids = L['id'][:h * 2, :w * 2]
	small = ids[::2, ::2]
	low = lambda a, k: cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA)
	rgb = ink.grade(img)
	webp(out / 'raum.webp', rgb[..., ::-1], 90)
	glows = []

	def glow(name, mask, groups, k=.9):
		e = sum(ex['part'][g][..., None] * ink.hexa(colors[g][0]) for g in groups if g in ex['part'])
		if isinstance(e, int):
			return
		more = img * np.clip(e / (ex['light'] + 1e-4), 0, 1) * ~ex['flat'][..., None]
		if mask is not None:
			more = more * mask[..., None]
		d = low(cv2.subtract(ink.grade(img + more * k), rgb), 2)
		ys, xs = np.nonzero(d.max(-1) > 5)
		if len(ys) < 50:
			return
		x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
		webp(out / f'licht_{name}.webp', d[y0:y1, x0:x1, ::-1], 84)
		glows.append({'name': name, 'at': [int(x0) * 2, int(y0) * 2]})
	for name, groups in FLICKER.items():
		glow(name, None, groups)
	P = ex['p']
	a, b = P[..., 0] * C45 - P[..., 1] * C45, -(P[..., 0] * C45 + P[..., 1] * C45)
	doors = [(at, fix) if k == 'R' else (fix, at) for k, fix, at in door_spots(r)]
	dist = np.stack([(a - x) ** 2 + (b - y) ** 2 for x, y in doors])
	near = dist.argmin(0)
	for i in range(3):
		glow(f'tor{i}', (near == i).astype(np.float32), ('tor',), 3.0)
	z = P[..., 2]
	ok = ((np.abs(z) < .3) & (small > 0)).astype(np.float32)
	m, c = low(ok, 9), low(ex['light'] * ok[..., None], 9)
	c = cv2.GaussianBlur(c, (0, 0), 5) / (cv2.GaussianBlur(m, (0, 0), 5)[..., None] + 1e-3)
	cv2.imwrite(str(out / 'lichtkarte.png'), (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1])
	deep = (small == 0) | (z < (-.8 if r['region'] == 'sewers' else -1.2))
	cv2.imwrite(str(out / 'tiefe.png'), cv2.GaussianBlur(low(deep.astype(np.uint8) * 255, 4), (0, 0), 6))
	covers = []
	for q in info:
		if not q:
			continue
		m = low((ids // 10 == q['id']).astype(np.uint8) * 255, 1)
		ys, xs = np.nonzero(m)
		if len(ys) < 30:
			continue
		x0, x1, y0, y1 = max(xs.min() - 3, 0), xs.max() + 4, max(ys.min() - 3, 0), ys.max() + 4
		m = cv2.dilate(m, np.ones((3, 3), np.uint8))[y0:y1, x0:x1]
		webp(out / f'v_{q["name"]}.webp', np.dstack([rgb[y0:y1, x0:x1, ::-1], m]), 90)
		covers.append({'name': q['name'], 'at': [int(x0), int(y0)], 'foot': [world(r, *t) for t in q['foot']], 'solid': q['solid'], 'flat': q.get('flat', False)} | ({'body': [world(r, *t) for t in body(r, q['name'].rstrip('0123456789'), q['foot'])]} if q['solid'] else {}))
	ox, oy = r.get('shift', (0, 0))
	lift = 100 * stage.UP / stage.PROJ
	num = lambda v: [round(float(x), 1) for x in v]
	flat = lambda a, b, z: num([world(r, a, b)[0], world(r, a, b)[1] - z * lift])
	hue = {'fenster': '8a5cff'} | r['hue']
	info = {
		'origin': [view[0] * 100 + ox, view[1] * 100 / stage.PROJ + oy], 'ppu': ppu / 100, 'region': r['region'],
		'glows': glows, 'props': covers,
		'flames': [[*num(world(r, a, b)), round(z * lift, 1), hue[g], s] for a, b, z, g, s in flames],
		'halos': [[*flat(a, b, z), rad, hue[g]] for a, b, z, rad, g in halos],
		'shafts': [], 'tor': hue.get('tor', 'a45cff'), 'water': r['hue']['A'],
	}
	for right, fix, at, kind in windows:
		q = []
		d = lambda z: 7.5 * z / (8.6 - z)
		for s, z in ((-.5, 1.75), (-.5, 4.2), (.5, 4.2), (.5, 1.75)):
			n = 1 + d(z) / 7.5
			pair = []
			for along, dep, zz in ((at + s, 0, z), (at + s * n, d(z), 0)):
				pair.append(flat(along, fix + dep, zz) if right else flat(fix + dep, along, zz))
			q.append(pair)
		info['shafts'].append({'hue': hue['fenster'], 'rays': q})
	(out / 'raum.json').write_text(json.dumps(info, separators=(',', ':')))


def tscn(r):
	"""Schreibt die Szene. Marker heißen wie in den alten Räumen, damit old_town.gd nichts merkt."""
	vec = lambda ps: ', '.join(f'{x:g}, {y:g}' for x, y in ps)
	out = [('Script', 'res://district/painted_room.gd', '1')]
	if r.get('pits') or r['voids']:
		out.append(('Script', 'res://scripts/rooms/abyss_pit.gd', '2'))
	if 'channel' in r:
		out.append(('Script', 'res://scripts/rooms/sluice_channel.gd', '3'))
	if 'sluice' in r:
		out.append(('PackedScene', 'res://scenes/hub/modules/sluice.tscn', 'sluice'))
	t = '[gd_scene format=3]\n\n' + ''.join(f'[ext_resource type="{a}" path="{b}" id="{c}"]\n' for a, b, c in out)
	walls = ', '.join(str(i) for k, _, _, _, i in edges(r) if k in 'RL' and i is not None)
	t += f'\n[node name="Layout" type="Node2D"]\nscript = ExtResource("1")\nfolder = "res://art/raeume/{r["key"]}"\noutline = PackedVector2Array({vec(world(r, *q) for q in r["floor"])})\nwall_edges = PackedInt32Array({walls})\n'
	marks = {'PlayerStart': r['start'], 'Lamp': r['lamp']} | {f'Spawn{i}': s for i, s in enumerate(r['spawns'])}
	marks |= {f'Door{i}': (at, fix) if k == 'R' else (fix, at) for i, (k, fix, at) in enumerate(door_spots(r))}
	marks['Station'] = r['station']
	if 'station2' in r:
		marks['Station2'] = r['station2']
	for n, q in marks.items():
		t += f'\n[node name="{n}" type="Marker2D" parent="."]\nposition = Vector2({vec([world(r, *q)])})\n'
	for i, h in enumerate([list(q.exterior.coords)[:-1] for q in pits(r)] + r['voids']):
		t += f'\n[node name="Pit{i}" type="StaticBody2D" parent="."]\nvisible = false\nscript = ExtResource("2")\noutline = PackedVector2Array({vec(world(r, *q) for q in h)})\n'
	if 'channel' in r:
		c = r['channel']
		lo, hi = trench(r).bounds[0], trench(r).bounds[2]
		w = c['w'] * 100 / C45
		t += f'\n[node name="Channel" type="Node2D" parent="."]\nscript = ExtResource("3")\npath = PackedVector2Array({vec([world(r, lo, c["b"]), world(r, hi, c["b"])])})\nwidth = {w:.1f}\nbridges = PackedFloat32Array({", ".join(str(world(r, a, c["b"])[0]) for a in c["bridges"])})\n'
	if 'sluice' in r:
		t += f'\n[node name="Sluice1" parent="." instance=ExtResource("sluice")]\nposition = Vector2({vec([world(r, *r["sluice"])])})\n'
	(ROOT / f'scenes/rooms/{r["key"]}.tscn').write_text(t)


if __name__ == '__main__':
	flags = {'halb', 'malen', 'rendern', 'szene', 'pruefen'}
	keys = [a for a in sys.argv[1:] if a not in flags] or list(plan.ROOMS)
	half = 'halb' in sys.argv
	trouble = [t for k in keys for t in check(plan.ROOMS[k], footprints_cache(plan.ROOMS[k]))]
	print('\n'.join(trouble) or f'{len(keys)} Grundrisse geprüft', flush=True)
	if 'pruefen' in sys.argv or trouble:
		sys.exit(bool(trouble))
	for key in keys:
		if 'szene' in sys.argv:
			tscn(plan.ROOMS[key])
			continue
		if 'malen' not in sys.argv:
			render(plan.ROOMS[key], half)
		if 'rendern' not in sys.argv:
			paint(plan.ROOMS[key], half)
