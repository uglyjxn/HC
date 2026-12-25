"""Baukasten der Domstadt: Boden, Wände, Fenster, Portal, Gräber, Kleinkram. Alles in Einheiten zu 100 Weltpixeln.

Raumachsen: x läuft die rechte Rückwand entlang (Bild rechts unten), -y die linke Rückwand (Bild links unten), z nach oben.
Die rechte Rückwand steht bei y = 0 und schaut nach -y, die linke bei x = 0 und schaut nach +x (yaw=-90 dreht sie dorthin).
Flags (letzte Ziffer der Objektnummer): 1 Stein, 2 leuchtet selbst, 3 schwarzer Deckel, 4 Boden mit Zeichnung.
"""
import math

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint

from mesh import TAU, Shape, arch

FLOOR = ['566068', '5e6a6e', '4d5862', '646c6c']
PATH = ['8e7c60', '7d6c56', '9a8a6a', '86745c']
WALL = ['5a6a6c', '4e5e64', '66726e', '535f5e']
TRIM = '8c989a'
DARK = '3c464e'
IRON = '20242c'
GOLD = 'c89a48'


def polys(g):
	return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']


def chip(s, p, gap, jit):
	"""Schrumpft einen Umriss um die Fuge und verwackelt ihn, wie von Hand gelegt."""
	out = []
	for q in polys(p.buffer(-gap, join_style=2)):
		if q.area < .012:
			continue
		c = np.array(q.exterior.coords)[:-1]
		r = []
		for i, a in enumerate(c):
			b, z = c[(i + 1) % len(c)], c[i - 1]
			k = min(.02 + s.u(0, .05), np.linalg.norm(b - a) * .3, np.linalg.norm(z - a) * .3)
			if s.rng.random() < .4:
				r += [a + (z - a) / (np.linalg.norm(z - a) + 1e-6) * k, a + (b - a) / (np.linalg.norm(b - a) + 1e-6) * k]
			else:
				r.append(a + s.rng.uniform(-jit, jit, 2))
		out.append(np.array(r))
	return out


def pave(s, area, cols, size=(.62, 1.05), row=.62, turn=False, gap=.012, z=0.0, thick=.22, tilt=.012):
	"""Pflaster im Verband. area = shapely-Fläche in x/y, die Platten enden sauber an ihrem Rand."""
	x0, y0, x1, y1 = area.bounds
	if turn:
		x0, y0, x1, y1 = y0, x0, y1, x1
	y = y0
	while y < y1:
		h = row * s.u(.82, 1.18)
		x = x0 - s.u(0, size[1])
		while x < x1:
			w = s.u(*size)
			q = box(y, x, y + h, x + w) if turn else box(x, y, x + w, y + h)
			for p in polys(q.intersection(area)):
				for c in chip(s, p, gap, .014):
					s.slab(c, z - thick, z + s.u(-tilt, tilt), cols[s.rng.integers(len(cols))], .16)
			x += w
		y += h


def dial(s, x, y, R=2.0):
	"""Bodenscheibe mit dreizehn Stunden: Steinkranz, Mosaikblätter aus Glas, zwei stehen gebliebene Zeiger."""
	with s.push((x, y, 0)):
		s.lathe([(R, -.1), (R, .07), (R * .97, .1), (R * .86, .1), (R * .85, .06), (.01, .06)], '4a545e', 90, close=False)
		for i in range(13):
			a = TAU * i / 13
			w = TAU / 13
			pt = lambda r, t: (math.cos(a + t * w) * r, math.sin(a + t * w) * r)
			s.slab([pt(R * .865, -.46), pt(R * .97, -.46), pt(R * .985, -.23), pt(R * .985, 0), pt(R * .985, .23), pt(R * .97, .46), pt(R * .865, .46), pt(R * .86, 0)], .06, .125, ['7c8890', '6c7880'][i % 2], .1)
			s.slab([pt(R * .885, -.06), pt(R * .955, -.09), pt(R * .955, .09), pt(R * .885, .06)], .1, .14, '181c22')
			# Blatt: Rand aus Stein, innen vier Glasfelder
			leaf = lambda k: [pt(R * (.30 + .53 * q), k * .47 * math.sin(math.pi * q ** .8) * (1 if k else 0)) for q in (0, .12, .3, .5, .7, .87, 1)]
			out = [pt(R * (.30 + .54 * q), .47 * math.sin(math.pi * q ** .75)) for q in np.linspace(0, 1, 9)] + [pt(R * (.30 + .54 * q), -.47 * math.sin(math.pi * q ** .75)) for q in np.linspace(1, 0, 9)[1:-1]]
			s.slab(out, .05, .085, '98a2a2', .06)
			P = Polygon(out).buffer(-.045)
			hue = [('2fd0b0', '1c8f9a', '8ff0c8', '15606e'), ('9a5ae0', '6a34b0', 'd08cff', '45207c')][i % 2] if i != 12 else ('ff8a4a', 'd0402c', 'ffc46a', '8a2030')
			for k, (r0, r1) in enumerate(((.3, .47), (.47, .6), (.6, .72), (.72, .86))):
				ring = Polygon([pt(R * r0, t) for t in np.linspace(-.7, .7, 7)] + [pt(R * r1, t) for t in np.linspace(.7, -.7, 7)])
				for q in polys(P.intersection(ring).buffer(-.008)):
					s.slab(np.array(q.exterior.coords)[:-1], .05, .1, hue[k], .1)
		s.lathe([(R * .29, .05), (R * .29, .13), (R * .24, .15), (R * .23, .11), (.01, .11)], '7c8890', 40, close=False)
		for i in range(8):
			a = TAU * i / 8
			s.slab([(math.cos(a + t) * R * r, math.sin(a + t) * R * r) for r, t in ((.05, 0), (.14, -.24), (.215, 0), (.14, .24))], .1, .15, ['c89a48', '8a6a3a'][i % 2])
		for a, L, w in ((2.2, .78, .035), (.72, .52, .05)):
			d = np.array((math.cos(a), math.sin(a)))
			n = np.array((-d[1], d[0]))
			s.slab([d * R * r + n * w * k for r, k in ((-.12, 1), (.3, 1), (L - .16, .9), (L - .14, 3), (L, 0), (L - .14, -3), (L - .16, -.9), (.3, -1), (-.12, -1))], .16, .2, '14171d')
		s.lathe([(.1, .1), (.1, .24), (.04, .28)], '14171d', 14)


def masonry(s, x0, x1, z0, z1, cols=WALL, holes=(), thick=.55, out=(.0, .13), row=(.36, .6), broken=0.0, blocks=0.0, lids=None):
	"""Bruchsteinwand mit Blick nach -y, Vorderkante bei y=0. holes: (x, w, h, base) Spitzbögen, die frei bleiben."""
	# Rückwand mit echten Öffnungen, damit Licht durch die Fenster fällt
	back = box(x0, z0, x1, z1 - .1)
	for hx, hw, hh, base in holes:
		back = back.difference(Polygon([(hx + a, b) for a, b in arch(hw + .02, hh, base=base)]))
	marks = sorted([x0, x1] + [q[0] for q in holes])
	for a, b in zip(marks, marks[1:]):
		for q in polys(back.intersection(box(a, z0, b, z1))):
			s.prism(np.array(q.exterior.coords)[:-1], .06, thick + .3, '1c2228')
	z = z0
	while z < z1 - .05:
		h = min(s.u(*row), z1 - z)
		if z1 - z - h < .2:
			h = z1 - z
		cuts = []
		for hx, hw, hh, base in holes:
			q = arch(hw + .10, hh, base=base - .1)
			lo = [abs(a) for a, b in q if b >= z - .01]
			if z + h > base - .1 and lo:
				# Breite der Öffnung an der Unterkante des Steins
				a = np.array(q[1:len(q) // 2 + 1])
				w = hw + .10 if z < hh else float(np.interp(z, a[:, 1], -a[:, 0]))
				cuts.append((hx - w, hx + w))
		x = x0 - s.u(0, .8)
		top = z + h
		while x < x1:
			w = s.u(.5, 1.25)
			seg = [(max(x, x0), min(x + w, x1))]
			for a, b in cuts:
				seg = [t for p, q in seg for t in ((p, min(q, a)), (max(p, b), q)) if t[1] - t[0] > .09]
			for a, b in seg:
				if top > z1 - .3 and s.rng.random() < broken:
					continue
				d = s.u(*out)
				if lids is not None and z > .5 and z1 - top > .3 and b - a > .45 and s.rng.random() < blocks:
					lids.stone((a + .01, -d - s.u(.3, .62), z + .02), (b - .01, .3, top - .02), cols[s.rng.integers(len(cols))], .05, .02, .3)
				else:
					s.stone((a + .012, -d, z + .012), (b - .012, .3, top - .012), cols[s.rng.integers(len(cols))], .035, .016, .3, .17)
			x += w
		z += h


def molding(s, x0, x1, z, depth=.2, h=.22, col=TRIM):
	pr = [(0, 0), (.0, .35), (.35, .5), (.45, .75), (1, .8), (1, 1), (-.4, 1), (-.4, 0)]
	x = x0
	while x < x1 - .05:
		w = min(s.u(.9, 1.6), x1 - x)
		v = [(-a * depth, z + b * h) for a, b in pr]
		n = len(v)
		p = [(x + .008, y, q) for y, q in v] + [(x + w - .008, y, q) for y, q in v]
		s.add(p, [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)], col, .1)
		x += w


def frame(s, x, w, h, base, y=0.0, r=.13, col=TRIM, k=1.25):
	"""Gewände eines Spitzbogens aus einzelnen Keilsteinen plus Rundstab."""
	p = np.array(arch(w, h, k, 9, base))
	for a, b in zip(p[:-1], p[1:]):
		L = np.linalg.norm(b - a)
		n = max(1, round(L / .42))
		for i in range(n):
			q0, q1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
			d = (b - a) / L
			o = np.array((-d[1], d[0]))
			t = r * (1.5 if (i % 2) else 1.15)
			c = [q0 + d * .008, q1 - d * .008, q1 - d * .008 + o * t, q0 + d * .008 + o * t]
			s.prism([(x + u, v) for u, v in c], y - .15 - s.u(0, .03), y + .3, col, .13)
	s.tube([(x + a, y - .14, b) for a, b in p], .035, '9aa6a6')


def glass(s, lead, dark, x, w, h, base, y=.12, hue='teal', seed=1):
	"""Buntglas: oben eine Rosette mit dreizehn Blättern, darunter Flammenzungen zwischen Bleiruten."""
	pal = {
		'teal': (['1fae8a', '2fe0a8', '0f6a62', '7affc8', '0b4a4e'], ['8a4ae0', 'c48cff'], ['ffb24a', 'ff7a3a']),
		'violet': (['6a34c0', '9a5af0', '3c1c80', 'd09cff', '2a1458'], ['1fc09a', '7affd0'], ['ff9a4a', 'ff5a4a']),
		'amber': (['e08a2a', 'ffbe54', 'a04a1c', 'ffe09a', '6a2a1a'], ['2fc0a0', '1a6a78'], ['e0343a', '8a1a3a']),
	}[hue]
	r = np.random.default_rng(seed)
	A = Polygon(arch(w, h, base=base, n=16)).buffer(-.02)
	top = A.bounds[3]
	cz, R = h + .02, w * .74
	rose = Polygon([(math.cos(t) * R, cz + math.sin(t) * R) for t in np.linspace(0, TAU, 40)[:-1]])
	cells = []
	for i in range(13):
		a0, a1 = TAU * i / 13, TAU * (i + 1) / 13
		m = (a0 + a1) / 2
		q = [(math.cos(a0) * R * .3, cz + math.sin(a0) * R * .3), (math.cos(a0) * R * .7, cz + math.sin(a0) * R * .7), (math.cos(m) * R * .97, cz + math.sin(m) * R * .97), (math.cos(a1) * R * .7, cz + math.sin(a1) * R * .7), (math.cos(a1) * R * .3, cz + math.sin(a1) * R * .3)]
		cells.append((Polygon(q), pal[1][i % 2]))
	disc = Polygon([(math.cos(t) * R * .27, cz + math.sin(t) * R * .27) for t in np.linspace(0, TAU, 14)[:-1]])
	cells.append((disc, pal[2][0]))
	used = disc
	for c, _ in cells:
		used = used.union(c)
	# Flammenzungen im unteren Teil
	for i, (fx, fh, c) in enumerate(((0, 1.0, pal[2][0]), (-.5, .72, pal[2][1]), (.5, .72, pal[2][1]), (0, .55, pal[1][1]))):
		H = (h - R - base) * .95 * fh
		t = np.linspace(0, 1, 12)
		wv = w * (.42 if i == 0 else .3 if i < 3 else .2) * np.sin(np.pi * t ** .7) * (1 - .25 * t)
		sw = .10 * np.sin(t * 5 + i)
		q = Polygon(np.r_[np.c_[fx * w + sw + wv, base + .06 + H * t], np.c_[fx * w + sw - wv, base + .06 + H * t][::-1]]).buffer(0)
		if i == 3:
			used_in = q
			cells = [(a.difference(q), b) for a, b in cells] + [(q, c)]
		else:
			q = q.difference(used)
			cells.append((q, c))
		used = used.union(q)
	for g, _ in cells:
		for q in polys(g.intersection(A)):
			lead.tube([(x + a, y - .01, b) for a, b in q.exterior.coords], .014, '07080c', 5)
	rest = A.difference(used)
	pts = [(r.uniform(-w, w), z) for z in np.arange(base, top, .16) for _ in range(max(2, int(w * 4)))]
	for v in voronoi_diagram(MultiPoint(pts), envelope=A).geoms:
		cells.append((v.intersection(rest), pal[0][r.integers(5)]))
	for g, c in cells:
		for q in polys(g.intersection(A).buffer(-.011)):
			e = np.array(q.exterior.coords)[:-1]
			if len(e) >= 3 and q.area > .0015:
				k = r.uniform(.75, 1.1)
				s.prism([(x + a, b) for a, b in e], y, y + .02, np.clip(np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]) * k, 0, 1), .0)
	P = np.array(arch(w, h, base=base))
	dark.prism([(x + a, b) for a, b in P], y + .03, y + .06, '05060a')
	for z in np.arange(base + .5, h, .62):
		lead.tube([(x - w, y - .02, z), (x + w, y - .02, z)], .018, '0a0c10', 5)


def column(s, x, y, z0, z1, r=.2, col=TRIM, ribs=0, base=True):
	"""Bündelpfeiler mit Fuß, Ring und Kelchkapitell."""
	with s.push((x, y, z0)):
		H = z1 - z0
		if base:
			s.stone((-r * 1.7, -r * 1.7, 0), (r * 1.7, r * 1.7, r * 1.2), col, .03)
			s.lathe([(r * 1.6, r * 1.2), (r * 1.65, r * 1.45), (r * 1.25, r * 1.75), (r * 1.35, r * 2.0), (r, r * 2.3)], col)
		s.lathe([(r * .92, r * 2), (r * .86, H - r * 2.6)], col)
		if ribs:
			for i in range(ribs):
				a = TAU * (i + .5) / ribs
				s.tube([(math.cos(a) * r * .95, math.sin(a) * r * .95, r * 2), (math.cos(a) * r * .9, math.sin(a) * r * .9, H - r * 2.4)], r * .24, col, 8, .08)
		s.lathe([(r * 1.1, H - r * 2.7), (r * 1.18, H - r * 2.5), (r * 1.0, H - r * 2.35), (r * 1.1, H - r * 1.6), (r * 1.6, H - r * .8), (r * 1.7, H - r * .55)], col)
		for i in range(8):
			a = TAU * i / 8
			c = np.array((math.cos(a), math.sin(a), 0))
			s.tube([c * r * 1.08 + (0, 0, H - r * 2.2), c * r * 1.4 + (0, 0, H - r * 1.4), c * r * 1.95 + (0, 0, H - r * 1.0), c * r * 1.9 + (0, 0, H - r * 1.25)], [r * .16, r * .2, r * .17, r * .08], col, 6, .1)
		s.stone((-r * 1.75, -r * 1.75, H - r * .6), (r * 1.75, r * 1.75, H), col, .025)


def portal(s, lids, glow, x, w=.95, h=2.3):
	"""Tor in der rechten Rückwand: gestufte Bögen, Wimperg mit Krabben, innen hängt der Lohn als Glocke."""
	with s.push((x, 0, 0)):
		s.prism(arch(w, h), .5, .56, '0a0d12')
		for i, (k, y) in enumerate(((0, .3), (.2, .08), (.4, -.16), (.6, -.42))):
			p = [(a, 0, b) for a, b in arch(w + k, h, base=.2)]
			s.sweep([(a, y, b) for a, _, b in p], [(-.02, .3), (-.02, 0), (.03, .05), (.1, .06), (.13, 0), (.2, 0), (.2, .3)], ['6c787c', '87949a', '74828a', '98a4a6'][i], n=(0, 1, 0))
			if i:
				for m in (-1, 1):
					column(s, m * (w + k - .06), y - .06, .18, h, .085, ['7c888e', '8c989c', 'a0acac'][i - 1])
		# Stufen
		for i, (d, z) in enumerate(((1.35, .10), (1.0, .2))):
			e = 1.95 - i * .2
			xs = np.linspace(-e, e, 5 - i)
			for a, b in zip(xs, xs[1:]):
				s.stone((a + .01, -d, -.05), (b - .01, .3, z), TRIM, .03, .01, .3, .12)
		# Wimperg
		R = arch(w + .75, h)
		tip = max(b for a, b in R)
		for m in (-1, 1):
			a, b = np.array((m * (w + 1.0), h + .15)), np.array((0, tip + 1.0))
			d = (b - a) / np.linalg.norm(b - a)
			o = np.array((d[1], -d[0])) * m
			o = o if o[1] > 0 else -o
			s.prism([a, b, b + o * .02 + (0, .22), a + o * .22], -.52, -.1, '98a4a6')
			for t in np.linspace(.12, .88, 5):
				c = a + (b - a) * t + o * .2
				q = np.array((c[0], -.32, c[1]))
				e = np.array((o[0], 0, o[1]))
				f = np.array((d[0], 0, d[1]))
				s.tube([q, q + e * .16, q + e * .27 + f * .08, q + e * .2 + f * .17], [.07, .06, .06, .02], '98a4a6', 7)
			# Fialen
			with s.push((m * (w + 1.12), -.3, 0)):
				lids.stone((-.24, -.24, 0), (.24, .4, h + .3), '7e8a8e', .03)
				for z in (.5, 1.4):
					lids.prism([(a * .8, b + z) for a, b in arch(.12, .5)], -.26, -.2, '39434a')
				lids.lathe([(.2, h + .3), (.21, h + .4), (.13, h + .5), (.02, h + 1.35)], '8c989c', sq=4)
				lids.lathe([(.02, h + 1.3), (.07, h + 1.4), (.02, h + 1.52)], '8c989c', 8)
		s.lathe([(.05, tip + 1.0), (.12, tip + 1.14), (.04, tip + 1.3), (.01, tip + 1.6)], '98a4a6', 10)
		# Feld im Wimperg: Uhrrosette mit dreizehn Speichen
		c = tip + .42
		s.ring((0, -.42, c), .27, .045, 'a8b2b0', 'y')
		for i in range(13):
			a = TAU * i / 13 + math.pi / 2
			s.tube([(math.cos(a) * .09, -.42, c + math.sin(a) * .09), (math.cos(a) * .25, -.42, c + math.sin(a) * .25)], .018, 'a8b2b0', 5)
		s.prism([(math.cos(t) * .26, c + math.sin(t) * .26) for t in np.linspace(0, TAU, 25)[:-1]], -.36, -.3, '0c1016')
	# Glocke am Joch
	with s.push((x, -.05, 0)):
		s.box((-w - .1, -.12, 2.42), (w + .1, .12, 2.64), '6a4a3c', .03)
		for m in (-.16, .16):
			s.box((m - .035, -.15, 2.1), (m + .035, .15, 2.7), 'b08a4a', .01)
	with glow.push((x, -.05, 0)):
		pr = [(.02, 2.12), (.13, 2.11), (.2, 2.05), (.235, 1.94), (.25, 1.75), (.27, 1.55), (.31, 1.38), (.38, 1.24), (.46, 1.14), (.475, 1.08), (.45, 1.05)]
		glow.lathe(pr, '7a34d8', 36)
		for z, r in ((1.98, .245), (1.90, .26), (1.36, .335), (1.17, .455)):
			glow.ring((0, 0, z), r, .016, 'f0c8ff', n=36)
		for i in range(13):
			a = TAU * i / 13
			c, d = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
			q = arch(.034, 1.72, base=1.5)
			glow.add([(*(c * .285 + d * u), v) for u, v in q] + [(*(c * .2 + d * u), v) for u, v in q], [list(range(len(q))), list(range(2 * len(q) - 1, len(q) - 1, -1))] + [[i, i + len(q), (i + 1) % len(q) + len(q), (i + 1) % len(q)] for i in range(len(q))], 'ffd8ff')
		glow.lathe([(.02, 1.1), (.07, 1.04), (.09, .97), (.02, .9)], 'ffe6b0', 12)


def tomb(s, lids, x, y, L=2.2, W=1.2, H=.75, yaw=0, spikes=True, col='6a7690', effigy=None):
	"""Hochgrab: schwarzer Deckel, an den Seiten Blendbögen, an den Ecken Eisendornen."""
	with s.push((x, y, 0), yaw), lids.push((x, y, 0), yaw):
		s.stone((-L / 2 - .12, -W / 2 - .12, 0), (L / 2 + .12, W / 2 + .12, .14), col, .03)
		s.box((-L / 2 + .05, -W / 2 + .05, .1), (L / 2 - .05, W / 2 - .05, H - .1), '323a4a')
		for ax, l, d in ((0, L, W), (1, W, L)):
			n = max(2, round(l / .42))
			for m in (-1, 1):
				with s.push(yaw=(0 if m < 0 else 180) + (90 if ax else 0)):
					for i in range(n):
						c = -l / 2 + l * (i + .5) / n
						w = l / n / 2
						p = arch(w * .62, H * .48, base=.14)
						s.sweep([(c + a, -d / 2 + .05, b) for a, b in p], [(-.03, .06), (-.03, 0), (.05, 0), (.05, .06)], '8a96b0', n=(0, 1, 0))
						s.tube([(c - w, -d / 2, .14), (c - w, -d / 2, H - .14)], .045, '8a96b0', 7)
					s.tube([(l / 2, -d / 2, .14), (l / 2, -d / 2, H - .14)], .06, '8a96b0', 7)
		s.stone((-L / 2 - .06, -W / 2 - .06, H - .2), (L / 2 + .06, W / 2 + .06, H - .08), '7c88a4', .025)
		lids.stone((-L / 2 - .14, -W / 2 - .14, H - .08), (L / 2 + .14, W / 2 + .14, H + .06), '7c88a4', .035)
		if spikes:
			for a in (-1, 1):
				for b in (-1, 1):
					with lids.push((a * (L / 2), b * (W / 2), 0)):
						lids.lathe([(.07, H + .02), (.045, H + .12), (.075, H + .17), (.012, H + .55)], '3a4454', 8)


def shrine(s, lids, glow, x, y, yaw=0):
	"""Totenleuchte: gemusterter Sockel, durchbrochenes Haus mit steilem Dach, innen brennt es."""
	with s.push((x, y, 0), yaw), lids.push((x, y, 0), yaw), glow.push((x, y, 0), yaw):
		s.stone((-.95, -.95, 0), (.95, .95, .22), '707c80', .04)
		s.stone((-.78, -.78, .22), (.78, .78, 1.0), 'a8b2ae', .03)
		s.stone((-.9, -.9, 1.0), (.9, .9, 1.16), '8c989a', .03)
		s.stone((-.84, -.84, .22), (.84, .84, .33), '8c989a', .03)
		for r in range(4):
			with s.push(yaw=90 * r):
				# Vierpässe auf dem Sockel, dunkel eingelegt
				for c in (-.5, 0, .5):
					for t in range(4):
						a = TAU * t / 4
						s.prism([(c + math.cos(a) * .085 + math.cos(q) * .075, .66 + math.sin(a) * .085 + math.sin(q) * .075) for q in np.linspace(0, TAU, 13)[:-1]], -.80, -.7, '161b22')
					s.prism([(c + math.cos(q) * .05, .66 + math.sin(q) * .05) for q in np.linspace(0, TAU, 9)[:-1]], -.812, -.7, 'c89a48')
				for c in np.linspace(-.72, .72, 9):
					s.prism([(c - .06, 1.0), (c + .06, 1.0), (c, .88)], -.81, -.7, '1a2028')
				# Haus: Eckpfeiler, Bogen mit Maßwerk, Giebel
				s.stone((-.72, -.72, 1.16), (-.52, -.52, 2.2), '7e8c8a', .03)
				p = arch(.25, 1.75, base=1.2)
				for c in (-.26, .26):
					q = arch(.2, 1.72, base=1.2)
					s.sweep([(c + a, -.62, b) for a, b in q], [(-.03, .1), (-.03, 0), (.05, 0), (.05, .1)], '93a19e', n=(0, 1, 0))
				s.prism([(-.7, 2.12), (.7, 2.12), (0, 2.95)], -.74, -.6, '84928f')
				s.ring((0, -.75, 2.4), .15, .035, 'a4b0ac', 'y')
				with lids.push((-.66, -.66, 2.18)):
					lids.lathe([(.12, 0), (.13, .08), (.09, .14), (.01, .72)], '6c7a7a', sq=4)
		for r in range(2):
			with lids.push(yaw=90 * r):
				lids.prism([(-.72, 2.18), (.72, 2.18), (0, 3.02)], -.66, .66, '4a5a58')
		lids.lathe([(.06, 2.9), (.12, 3.05), (.05, 3.18), (.01, 3.6)], '6c7a7a', 8)
		glow.box((-.45, -.45, 1.17), (.45, .45, 1.24), '7affd0')
		for a, r, h in ((.0, 0, .62), (2.1, .2, .42), (4.2, .22, .5)):
			with glow.push((math.cos(a) * r, math.sin(a) * r, 1.22)):
				glow.lathe([(.07, 0), (.13, .12), (.10, .28), (.02, h)], 'c8ffe8', 10)


def flame(g, x, y, z, h=.34, core='f4fff0', col='58ffb0'):
	with g.push((x, y, z)):
		g.lathe([(.02, 0), (h * .2, h * .16), (h * .24, h * .32), (h * .14, h * .62), (.005, h)], col, 10)


def candles(s, glow, x, y, n=9, r=.55, col='9ab09a', fl='7affc0'):
	pts = []
	for i in range(n):
		for _ in range(30):
			a, d = s.u(0, TAU), r * math.sqrt(s.u(0, 1))
			p = np.array((x + math.cos(a) * d, y + math.sin(a) * d))
			if all(np.linalg.norm(p - q[:2]) > .17 for q in pts):
				break
		h = s.u(.16, .62) * (1.2 - d / r * .5)
		w = s.u(.065, .1)
		with s.push((*p, 0)):
			s.lathe([(w * 1.9, 0), (w * 1.7, .03), (w * 1.05, .06), (w, h * .5), (w * 1.08, h * .8), (w * 1.05, h), (w * .6, h - .02)], col, 12, lump=.06)
			for k in range(3):
				a = s.u(0, TAU)
				s.tube([(math.cos(a) * w, math.sin(a) * w, h), (math.cos(a) * w * 1.15, math.sin(a) * w * 1.15, h - s.u(.08, .2))], [.022, .03], col, 5)
		pts.append((p[0], p[1], h))
	return pts


def urn(s, x, y, k=1.0, col='8a6c50', band='2a2630', tip=0, yaw=0):
	with s.push((x, y, .32 * k if tip else 0), yaw, tip, s=k):
		s.lathe([(.16, 0), (.18, .04), (.11, .1), (.2, .22)], col)
		s.lathe([(.2, .22), (.29, .38), (.315, .5)], band)
		s.lathe([(.315, .5), (.32, .6), (.29, .72)], col)
		s.lathe([(.29, .72), (.22, .83), (.13, .9)], band)
		s.lathe([(.13, .9), (.11, 1.0), (.17, 1.06), (.17, 1.09), (.09, 1.06)], col)
		for m in (0, math.pi):
			c = np.array((math.cos(m), math.sin(m), 0))
			s.tube([c * .27 + (0, 0, .7), c * .4 + (0, 0, .78), c * .36 + (0, 0, .97), c * .13 + (0, 0, .98)], .03, col, 6)


def bell(s, x, y, k=1.0, col='6e6a4a', yaw=0, tip=68):
	"""Gestürzte Glocke aus dem Turm, halb eingesunken."""
	with s.push((x, y, .38 * k), yaw, tip, s=k):
		s.lathe([(.02, 1.0), (.2, .98), (.32, .88), (.38, .68), (.43, .4), (.52, .16), (.66, 0), (.67, -.08), (.58, -.06), (.44, .2), (.3, .7), (.01, .8)], col, 36, close=False)
		for z, r in ((.12, .56), (.62, .4), (.8, .36)):
			s.ring((0, 0, z), r, .022, '8e8656')
		s.ring((0, 0, 1.08), .1, .04, col, 'y')
		s.tube([(0, 0, .7), (.12, 0, .1), (.16, 0, -.2)], [.03, .04, .1], IRON, 8)


def rubble(s, x, y, n=22, r=.8, cols=WALL, big=.2):
	for i in range(n):
		a, d = s.u(0, TAU), r * s.u(0, 1) ** .8
		k = s.u(.03, big) * (1.15 - d / r * .7)
		p = s.rng.normal(size=(9, 3))
		p /= np.linalg.norm(p, axis=1)[:, None]
		s.hull(p * k * [1, 1, .7] + (x + math.cos(a) * d, y + math.sin(a) * d, k * .4), cols[s.rng.integers(len(cols))], .15)


def fence(s, a, b, h=1.2, step=.26, col=IRON):
	a, b = np.array(a, float), np.array(b, float)
	L = np.linalg.norm(b - a)
	n = round(L / step)
	for i in range(n + 1):
		p = a + (b - a) * i / n
		k = i % 6 == 0
		q = h * (1.18 if k else 1) + s.u(-.02, .02)
		with s.push(p):
			s.tube([(0, 0, 0), (0, 0, q)], .045 if k else .024, col, 6)
			s.lathe([(.02, q - .02), (.065 if not k else .09, q + .07), (.05, q + .1), (.004, q + .28)], col, 6)
	for z in (.16, h * .78):
		s.tube([a + (0, 0, z), b + (0, 0, z)], .03, col, 5)


def chains(s, x0, x1, z0, z1, y=-.22, sag=.7, col='6a7472'):
	"""Kette zwischen zwei Wandringen."""
	for x, z in ((x0, z0), (x1, z1)):
		with s.push((x, 0, z)):
			s.stone((-.2, -.2, -.24), (.2, .1, .24), '4c585a', .04)
			s.ring((0, -.26, -.12), .17, .035, col, 'y')
	s.chain((x0, y, z0 - .3), (x1, y, z1 - .3), sag, 15, .045, col)


def balustrade(s, lids, a, b, h=.75, col='6c787c'):
	"""Brüstung mit Vierpassöffnungen."""
	a, b = np.array(a, float), np.array(b, float)
	L = np.linalg.norm(b - a)
	with s.push(a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), lids.push(a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
		n = max(1, round(L / .55))
		s.stone((0, -.14, 0), (L, .14, .13), col, .02)
		for i in range(n + 1):
			s.tube([(L * i / n, 0, .1), (L * i / n, 0, h)], .055, col, 7, .1)
		for i in range(n):
			c = L * (i + .5) / n
			for t in range(4):
				q = TAU * t / 4
				s.ring((c + math.cos(q) * .085, 0, h * .56 + math.sin(q) * .085), .1, .026, col, 'y', 14)
		lids.stone((-.08, -.17, h), (L + .08, .17, h + .12), col, .03)
