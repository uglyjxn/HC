"""Rendert Wände, Mauerkrone und Unterbau aller drei Gebiete im kantigen Stil.

python tools/scenery/walls.py [town crypt siele] [wall crown vault]     ohne Namen alle, rund 20 Sekunden
Drei Felder je 24 Einheiten wie CourtWall.Kind (Tor, Fenster, Nische). An jeder Naht steht ein halber Pfeiler.
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

import kit
from kit import *  # noqa: F403
from build import ROOT, save
from sewer import SIEL, TIDE
from under import SAND, femur

W = 24.0
TOWN = {
	'stone': '160a24 341a44 5a3460 805074 b48494 f4d0bc',
	'dark': '0e081a 221230 3e2448 5c3a5a 885e74 c8a09c',
	'pale': '1e1030 4a2c56 7e5272 b0828c e0bcac fff0d8',
	'statue': '1a1230 42345c 746488 ac9cac e0d4cc fffaec',
	'lead': '0c0614 1c0e24 3a1c30 6c3a38 b07848 f0c880',
}
kit.GLOW.update({
	'g1': 'ffffff ffffff ffffff ffffff ff9c24', 'g2': 'ffffff ffffff ffffff ffffff f06c1c', 'g3': 'ffffff ffffff ffffff ffffff ffd048',
	'g4': 'ffffff ffffff ffffff ffffff c83418', 'gw': 'ffffff ffffff ffffff ffffff fff0a0',
	'e1': 'ffffff ffffff ffffff ffffff ff8c30', 'e2': 'ffffff ffffff ffffff ffffff c04818', 'e3': 'ffffff ffffff ffffff ffffff ffc860', 'e4': 'ffffff ffffff ffffff ffffff 6c2418',
	's1': 'ffffff ffffff ffffff ffffff 64f0a0', 's2': 'ffffff ffffff ffffff ffffff 24b88c', 's3': 'ffffff ffffff ffffff ffffff d0ffc8', 's4': 'ffffff ffffff ffffff ffffff 0c6c64',
})


def pointed(x, z0, w, h, k=1.3):
	"""Umriss eines Spitzbogens aus fünf Geraden. h = Höhe des Kämpfers."""
	return [(x - w, z0), (x + w, z0), (x + w, h), (x + w * .74, h + w * .62 * k / 1.3), (x, h + w * k), (x - w * .74, h + w * .62 * k / 1.3), (x - w, h)]


def inside(o, x, z, m=0.0):
	c = np.mean(o, 0)
	q = c + (np.array(o) - c) * (1 + m)
	return cv2.pointPolygonTest(q.astype(np.float32).reshape(-1, 1, 2), (float(x), float(z)), False) >= 0


def band(outline, grow, y0, y1, legs=True):
	"""Rahmen um einen Umriss: außen um grow breiter."""
	c = np.mean(outline, 0)
	o = np.array(outline)
	e = o.copy()
	for i, (x, z) in enumerate(o):
		d = unit((x - c[0], (z - c[1]) * (1 if z > c[1] else 0)))
		e[i] = o[i] + d[:2] * grow * (1.12 if z > o[:, 1].max() - .1 else 1)
	lo = o.copy()
	lo[:, 1] = np.where(o[:, 1] < o[:, 1].min() + .01, o[:, 1] - 2, o[:, 1])
	return [prism(e, y0, y1), prism(lo, y0 - 1, y1 + 1).cut()]


def shards(p, o, y, mats, dx=1.5, dz=2.6):
	"""Glas aus großen Rauten hinter einer Öffnung."""
	lo, hi = np.min(o, 0), np.max(o, 0)
	hole = prism(o, y - .1, y + .1)
	k, z = 0, lo[1] - dz
	while z < hi[1] + dz:
		x = lo[0] - dx + (k % 2) * dx / 2
		while x < hi[0] + dx:
			q = prism([(x - dx / 2 + .07, z), (x, z - dz / 2 + .1), (x + dx / 2 - .07, z), (x, z + dz / 2 - .1)], y - .1, y + .1)
			m = q.m ^ hole.m
			if not m.is_empty():
				t = (z - lo[1]) / (hi[1] - lo[1])
				pick = mats[0] if p.rng.random() < .45 else mats[1] if t < .35 or p.rng.random() < .3 else mats[2]
				p.fuse(pick if p.rng.random() > .1 else mats[3], [Solid(m)])
			x += dx
		z += dz / 2
		k += 1


def masonry(p, H, holes, mat='stone', alt='dark', course=3.3, brick=6.2, y=1.8, z0=0.0, rough=.32):
	p.each('void', [box((0, 6.4, H / 2), (13, .3, H / 2 + 1), bevel=0)])
	cuts = [prism(o, -4, 6) for o in holes]
	z, row = z0, 0
	while z < H - .3:
		h = course * p.u(.86, 1.14)
		if H - z - h < 1.6:
			h = H - z
		x = -12 - (brick * .5 if row % 2 else 0)
		while x < 12:
			w = brick * p.u(.7, 1.3)
			a, b = max(x, -12.4), min(x + w, 12.4)
			if b - a > .8:
				q = rock(((a + b) / 2, y + 1.6 + p.u(-.3, .2), z + h / 2), ((b - a) / 2 - .07, 1.6, h / 2 - .07), (0, p.u(-1, 1), p.u(-2, 2)), rough)
				m = q.m
				for c in cuts:
					m = m - c.m
				if not m.is_empty():
					p.fuse(alt if p.rng.random() < .28 else mat, [Solid(m)])
			x += w
		z += h
		row += 1


def fold(p, x, z, w, l, y=-.6, mat='red', trim='gold'):
	"""Banner aus drei Falten mit Schwalbenschwanz."""
	for i, (a, b) in enumerate(((-1, -.3), (-.3, .35), (.35, 1))):
		o = [(x + a * w, z), (x + b * w, z), (x + b * w, z - l + 1.5 * (1 - abs(b))), (x + a * w, z - l + 1.5 * (1 - abs(a)))]
		p.fuse(mat, [hull([(q[0], y + (.5 if (j in (0, 3)) == (i % 2 == 0) else -.25), q[1]) for j, q in enumerate(o)] + [(q[0], y + .8, q[1]) for q in o])])
	p.fuse(trim, [sweep([(x - w - .5, y, z + .1), (x + w + .5, y, z + .1)], [.3, .3], 4)])
	c = z - l * .44
	p.fuse(trim, [prism([(x, c + 1.7), (x + .75, c), (x, c - 1.7), (x - .75, c)], y - .7, y - .4), prism([(x - 1.3, c), (x, c + .4), (x + 1.3, c), (x, c - .4)], y - .8, y - .4)])


def icicles(p, x0, x1, y, z, n):
	for i in range(n):
		x = p.u(x0, x1)
		p.fuse('snow', [spike((x, y, z + .2), (x + p.u(-.1, .1), y, z - p.u(.7, 1.9)), p.u(.2, .36), n=4)])


def ledge(p, x, z, w, y=-.7, t=.5):
	"""Schnee auf einem Absatz: Platte mit gebrochener Unterkante."""
	n = max(3, int(w * 1.5))
	low = [(x - w + 2 * w * i / n, z - (p.u(.35, 1.0) if i % 2 else -.05)) for i in range(n + 1)]
	p.fuse('snow', [prism([(x - w * .96, z + t), (x + w * .9, z + t * 1.1)] + low[::-1], y, y + 1.6)])


# ------------------------------------------------------------------ Altstadt
HT = 20.4


def buttress(p):
	for s in (-1, 1):
		x = s * W / 2
		p.each('stone', [box((x, .4, 1.6), (2.4, 2.4, 1.6), bevel=.4), box((x, .7, 7.2), (1.75, 2.0, 4.0), bevel=.35), box((x, 1.1, 14.6), (1.35, 1.7, 3.2), bevel=.3)])
		p.each('pale', [hull([(x + a * 1.95, b, 11.2) for a in (-1, 1) for b in (-1.7, 2)] + [(x + a * 1.4, b, 12.6) for a in (-1, 1) for b in (-.7, 2)]), box((x, .5, 3.4), (2.1, 2.2, .35), bevel=.2), box((x, .9, 18.2), (1.7, 2.0, .5), bevel=.25)])
		ledge(p, x, 12.0, 1.7, -1.9)
		ledge(p, x, 3.7, 2.0, -2.2, .4)
	p.each('pale', [box((-9 + i * 6, 1.4, 19.8), (2.95, 1.9, .6), bevel=.3) for i in range(4)])


def town_gate():
	p = Prop(301, rim='5f8fe0', height=60)
	o = pointed(0, -1, 5.9, 8.4)
	masonry(p, HT, [o])
	buttress(p)
	p.fuse('stone', band(pointed(0, 0, 5.8, 8.4), 2.3, -.4, 2.2))
	p.fuse('pale', band(pointed(0, 0, 5.5, 8.4), 1.1, -1.0, 2.6))
	p.fuse('gold', band(pointed(0, 0, 5.2, 8.4), .4, .6, 3.0))
	shards(p, pointed(0, 9.3, 5.4, 9.6, 1.1), 3.6, ('g1', 'g2', 'g3', 'g4'), 1.9, 2.9)
	inner = prism(pointed(0, -1, 5.3, 8.4), 0, 6)
	for s in (-1, 1):
		for i in range(3):
			p.each('plank' if i % 2 else 'wood', [Solid(box((s * (.95 + i * 1.75), 3.2 + .1 * (i % 2), 4.6), (.84, .4, 4.7), bevel=.22).m ^ inner.m)])
		for z in (2.2, 7.0):
			p.fuse('iron', [prism([(s * 5.2, z - .55), (s * 1.5, z - .3), (s * .7, z), (s * 1.5, z + .3), (s * 5.2, z + .55)], 2.2, 2.7)])
			p.each('gold', [cyl((s * a, 1.9, z), (s * a, 2.3, z), .3, .36, 0, 4) for a in (2.0, 3.4, 4.7)])
		p.fuse('gold', [ring((s * 1.15, 2.0, 4.6), (0, 1, 0), .75, .2)])
		p.each('pale', [box((s * 6.5, -.2, 8.6), (1.5, 1.8, .5), bevel=.3), box((s * 6.5, -.2, 1.0), (1.5, 1.9, 1.0), bevel=.35)])
	p.each('iron', [box((0, 2.4, 9.3), (5.4, .6, .5), bevel=.2)])
	p.fuse('pale', [prism([(-1.1, 16.4), (1.1, 16.4), (1.6, 19.4), (-1.6, 19.4)], -1.6, 1)])
	p.fuse('gold', [prism([(0, 19.0), (.7, 17.8), (0, 16.6), (-.7, 17.8)], -2.0, -1.5)])
	for s in (-1, 1):
		p.fuse('gold', [sweep([(s * 9.6, 1, 11.2), (s * 9.6, -1.4, 11.8), (s * 9.6, -1.6, 10.6)], [.28] * 3, 4)])
		p.lantern(s * 9.6, -1.6, 5.4, 1.35, 'gw', 'gold')
		ledge(p, s * 6.5, 9.1, 1.3, -2.2, .4)
	icicles(p, -9, 9, -.7, 19.3, 9)
	return p


def town_window():
	p = Prop(302, rim='5f8fe0', height=60)
	L = [pointed(x, 3.8, 2.5, 9.6) for x in (-3.0, 3.0)]
	masonry(p, HT, L + [[(math.cos(TAU * i / 12) * 2.1, 16.6 + math.sin(TAU * i / 12) * 2.1) for i in range(12)]])
	buttress(p)
	for x, o in zip((-3.0, 3.0), L):
		shards(p, o, 3.4, ('g1', 'g2', 'g3', 'g4'), 1.6, 2.7)
		p.fuse('pale', band(o, 1.0, -.6, 2.4))
		p.fuse('lead', [box((x, 2.9, 8.2), (.2, .3, 5), bevel=0), box((x, 2.9, 7.0), (2.5, .3, .2), bevel=0)])
	p.fuse('pale', [box((0, .3, 3.1), (6.8, 2.2, .7), bevel=.35)])
	p.fuse('stone', [prism([(-5.4, 2.4), (-4.2, 2.4), (-4.8, .6)], -.8, 2), prism([(5.4, 2.4), (4.2, 2.4), (4.8, .6)], -.8, 2)])
	c = (0, 1.6, 16.6)
	for i in range(8):
		a, b = TAU * i / 8, TAU * (i + 1) / 8
		p.fuse('g3' if i % 2 else 'g1', [prism([(0, 16.6), (math.cos(a) * 2.3, 16.6 + math.sin(a) * 2.3), (math.cos(b) * 2.3, 16.6 + math.sin(b) * 2.3)], 3.4, 3.6)])
	p.fuse('lead', [sweep([(-math.cos(a) * 2.1, 2.6, 16.6 - math.sin(a) * 2.1), (math.cos(a) * 2.1, 2.6, 16.6 + math.sin(a) * 2.1)], [.16, .16], 4) for a in np.arange(4) * TAU / 8] + [cyl((0, 2.2, 16.6), (0, 2.8, 16.6), .5, .6, 0, 8)])
	p.fuse('pale', [ring(c, (0, 1, 0), 2.2, .42, 1, 8)])
	ledge(p, 0, 3.8, 6.2, -2.2, .5)
	for s in (-1, 1):
		fold(p, s * 8.0, 16.6, 1.5, 10.6)
	icicles(p, -9, 9, -.7, 19.3, 9)
	return p


def town_niche():
	p = Prop(303, rim='5f8fe0', height=60)
	o = pointed(0, 2.6, 5.0, 9.6)
	masonry(p, HT, [o])
	buttress(p)
	p.each('dark', [prism(o, 4.6, 5.0)])
	p.fuse('pale', band(o, 1.2, -.7, 2.6))
	p.fuse('stone', band(pointed(0, 2.6, 6.2, 9.6), .8, -.2, 2.4))
	p.each('stone', [box((0, .6, 2.0), (6.8, 2.8, .8), bevel=.4), box((0, 1.4, 3.6), (2.6, 1.8, .9), bevel=.35)])
	# Trauernder Engel, aus wenigen Flächen
	for s in (-1, 1):
		for i, (a, l) in enumerate(((62, 7.4), (38, 7.0), (14, 6.0), (-12, 5.0), (-36, 4.4))):
			d = V(s * math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
			e = V(-d[2], 0, d[0])
			k = V(s * .8, 3.2 - i * .12, 10.4)
			p.each('statue', [hull([k, k + d * l * .62 + e * .95, k + d * l * .62 - e * .95, k + d * l, k + d * l * .5 + V(0, -.5, 0), k + d * l * .5 + V(0, .3, 0)])])
	p.fuse('statue', [hull([(a * 2.3, b, 4.5) for a in (-1, 1) for b in (.2, 2.6)] + [(a * 1.5, b, 9.6) for a in (-1, 1) for b in (.6, 2.4)] + [(0, -.6, 4.5), (0, .1, 9.0)]), hull([(a * 1.9, b, 11.2) for a in (-1, 1) for b in (.8, 2.4)] + [(a * 1.2, b, 9.0) for a in (-1, 1) for b in (.4, 2.4)] + [(0, .2, 10.6)])])
	p.each('statue', [sweep([(s * 1.9, 1.0, 11), (s * 2.0, -.6, 9.0), (s * .3, -1.2, 9.9)], [.75, .65, .45], 5) for s in (-1, 1)])
	p.fuse('statue', [hull([(a * 1.25, b, z) for a in (-1, 1) for b, z in ((.2, 11.0), (1.8, 11.0), (1.8, 13.0), (.3, 13.4))] + [(0, 1.0, 14.4), (0, -.5, 13.2), (0, .1, 10.6)])])
	p.fuse('dark', [hull([(a * .72, -.3, z) for a in (-1, 1) for z in (11.7, 12.7)] + [(0, -.62, 12.9), (0, -.3, 11.1), (0, .6, 12)])])
	p.fuse('statue', [hull([(a * .42, -.55, 11.7) for a in (-1, 1)] + [(a * .5, -.5, 12.2) for a in (-1, 1)] + [(0, -.8, 11.9), (0, -.5, 11.0), (0, .3, 11.8)])])
	p.fuse('gold', [ring((0, 1.4, 14.2), (0, 1, .2), 1.8, .2, 1, 10)])
	for s in (-1, 1):
		p.candles(s * 4.4, -1.0, 2.8, (2.0, 3.2, 1.5), 1.35)
		ledge(p, s * 5.4, 2.8, 1.1, -2.4, .3)
		p.each('pale', [prism([(s * 9.0 - 1.3, 5), (s * 9.0 + 1.3, 5), (s * 9.0 + 1.3, 11), (s * 9.0, 13.4), (s * 9.0 - 1.3, 11)], .8, 2)])
		p.each('dark', [prism([(s * 9.0 - .8, 5.6), (s * 9.0 + .8, 5.6), (s * 9.0 + .8, 10.8), (s * 9.0, 12.3), (s * 9.0 - .8, 10.8)], .5, 1)])
	icicles(p, -9, 9, -.7, 19.3, 9)
	return p


def town_crown():
	p = Prop(304, rim='5f8fe0', height=60)
	p.each('stone', [box((-9 + i * 6, 1.5, .5), (2.95, 1.6, .55), bevel=.25) for i in range(4)])
	for i in range(5):
		x = -9.6 + i * 4.8
		p.each('stone' if i % 2 else 'dark', [rock((x, 1.6, 1.8), (1.35, 1.3, 1.0), (0, 0, 0), .3)])
		p.each('pale', [box((x, 1.4, 2.7), (1.6, 1.6, .28), bevel=.18)])
		ledge(p, x, 2.9, 1.5, -.6, .45)
	return p


def town_vault():
	"""Unterbau: hohe Bögen, dahinter glüht die Stadt darunter."""
	p = Prop(305, rim='4f8fe0', height=60)
	L = [pointed(x, 1, 3.4, 9.5) for x in (-6.75, 6.75)]
	masonry(p, 20.4, L, 'dark', 'stone', 3.6, 6.4)
	p.each('pale', [box((-10.1 + i * 6.75, 1.0, 21.0), (3.3, 2.4, .95), bevel=.4) for i in range(4)])
	for x, o in zip((-6.75, 6.75), L):
		p.fuse('stone', band(o, 1.2, -.4, 2.2))
		p.each('g4', [prism(pointed(x, 1, 3.3, 9.5), 5.6, 5.8)])
		p.each('iron', [box((x + a, 3.6, 7), (.24, .3, 7.4), bevel=0) for a in (-2.2, -.75, .75, 2.2)] + [box((x, 3.4, 8.4), (3.4, .3, .3), bevel=0)])
		p.fuse('gold', [prism([(x, 15.9), (x + .9, 14.5), (x, 13.1), (x - .9, 14.5)], -1.2, 0)])
	for x in (0, 13.5, -13.5):
		p.each('stone', [box((x, .6, 9.6), (1.5, 2.0, 10.4), bevel=.4)])
		p.chain((x, -1.8, 18.4), (x, -1.8, 9.6), 9, .62)
	for i in range(5):
		ledge(p, -11 + i * 5.4 + p.u(-1, 1), 21.8, p.u(1.2, 2.2), -1.8, .4)
	return p


# ------------------------------------------------------------------ Katakomben
HC = 24.0


def crypt_frame(p):
	for s in (-1, 1):
		x = s * W / 2
		p.each('stone', [box((x, .8, 1.5), (2.2, 2.4, 1.5), bevel=.4), box((x, 1.2, 9.0), (1.5, 1.9, 6.0), bevel=.4), box((x, 1.2, 20.2), (1.5, 1.9, 3.4), bevel=.4)])
		p.each('pale', [box((x, .7, 15.8), (2.1, 2.3, .8), bevel=.4)])
		p.skull(x, -1.0, 5.0, 1.9, 0)
	p.each('dark', [box((-9 + i * 6, 1.0, HC - .9), (2.95, 2.0, .9), bevel=.35) for i in range(4)])


def crypt_gate():
	p = Prop(311, rim='ff9a48', height=60)
	o = pointed(0, -1, 6.0, 9.6)
	masonry(p, HC, [o], course=3.4, brick=6)
	crypt_frame(p)
	p.each('e4', [prism(o, 5.6, 5.8)])
	p.each('e2', [prism([(-5, 0), (5, 0), (3.4, 3.6), (1.2, 2.6), (-.6, 4.6), (-3, 3.0)], 5.3, 5.5)])
	inner = prism(o, 0, 7)
	for i in range(6):
		p.each('plank' if i % 2 else 'wood', [Solid(box((-5 + i * 2, 3.8, 8), (.92, .4, 9), bevel=.25).m ^ inner.m)])
	for z in (3.2, 9.4):
		p.each('iron', [box((0, 3.0, z), (5.8, .4, .6), bevel=.25)])
		p.each('gold', [cyl((x, 2.4, z), (x, 2.8, z), .34, .4, 0, 4) for x in (-5, -3, -1, 1, 3, 5)])
	p.each('void', [box((0, 2.9, 8), (.13, .8, 9), bevel=0)])
	for s in (-1, 1):
		p.fuse('iron', [ring((s * 1.8, 2.2, 6.2), (0, 1, 0), 1.0, .28)])
		# Rahmen aus Schenkelknochen und Schädeln
		for i in range(4):
			femur(p, (s * 6.1, -.2, 1.2 + i * 2.5), (s * 8.8, -.2, 1.5 + i * 2.5), .62)
		for a, r in ((.32, 8.6), (.80, 8.9)):
			p.skull(s * math.cos(a) * r, -.6, 9.6 + math.sin(a) * r * 1.0, 1.55, s * -8)
		p.each('iron', [cyl((s * 9.9, -1.4, 8.2), (s * 9.9, -1.4, 8.8), 1.1, 1.4, 0, 6)])
		p.candle(s * 9.9, -1.4, 8.8, 3.0, .75)
	p.skull(0, -1.6, 16.6, 2.9, 0)
	for s in (-1, 1):
		femur(p, (s * 1.8, -.4, 17), (s * 5.4, -.2, 21.0), .7)
	return p


def bones_in(p, cx, cz, s):
	p.skull(cx - s * 2.6, 1.6, cz + .1, 1.7, -s * 18)
	femur(p, (cx - s * .6, 1.4, cz + .6), (cx + s * 3.6, 1.2, cz + .6), .5)
	femur(p, (cx - s * .8, 2.0, cz + 1.3), (cx + s * 2.6, 2.2, cz + 1.9), .46)


def crypt_loculi():
	p = Prop(312, rim='ff9a48', height=60)
	cells = [(-5.2, 2.4), (5.2, 2.4), (-5.2, 12.0), (5.2, 12.0)]
	L = [[(x - 4.0, z), (x + 4.0, z), (x + 4.0, z + 4.6), (x + 2.6, z + 6.8), (x - 2.6, z + 6.8), (x - 4.0, z + 4.6)] for x, z in cells]
	masonry(p, HC, L, course=3.2, brick=5.6)
	crypt_frame(p)
	for i, ((x, z), o) in enumerate(zip(cells, L)):
		m = 'e1' if i in (0, 3) else 'e2'
		p.each('e4', [prism(o, 5.8, 6.0)])
		p.each(m, [prism([(x - 3.6, z + .2), (x + 3.6, z + .2), (x + 2.8, z + 3.2), (x + .8, z + 5.6), (x - 1.2, z + 4.4), (x - 3.0, z + 5.0)], 5.4, 5.6)])
		if i in (0, 3):
			p.each('e3', [prism([(x - 2.0, z + .2), (x + 2.2, z + .2), (x + 1.2, z + 2.4), (x + .2, z + 4.0), (x - 1.0, z + 2.8)], 5.0, 5.2)])
		p.fuse('pale', band(o, .9, -.2, 2.2))
		p.each('stone', [box((x, .4, z - .3), (4.8, 2.0, .6), bevel=.3)])
	bones_in(p, -5.2, 2.6, 1)
	bones_in(p, 5.2, 12.2, -1)
	p.each('wood', [hull([(5.4 + a, b, 3.0 + c) for a, c in ((-3.2, 0), (-3.6, 1.6), (-2.6, 2.6), (2.6, 2.6), (3.6, 1.6), (3.2, 0)) for b in (.8, 3)])])
	p.fuse('gold', [prism([(5.2, 5.4), (5.7, 4.4), (5.2, 3.2), (4.7, 4.4)], .3, .8), prism([(4.0, 4.6), (5.2, 4.9), (6.4, 4.6), (5.2, 4.3)], .3, .8)])
	for x, m, r in ((-7.0, 'brick', 1.4), (-3.8, 'red', 1.6)):
		p.fuse(m, [lathe([(r * .6, 0), (r, r * .8), (r * .8, r * 1.7), (r * .45, r * 2.1), (r * .62, r * 2.6)], (x, 1.4, 12.2), 7)])
	for x, z, hs in ((-1.9, 2.4, (2.0,)), (8.2, 2.4, (3.2, 1.8)), (8.0, 12.0, (2.0,)), (-1.8, 12.0, (3.0, 1.6)), (1.9, 12.0, (2.4,))):
		p.candles(x, -.6, z, hs, 1.4)
	return p


def crypt_skulls():
	p = Prop(313, rim='6fae9a', height=60)
	masonry(p, HC, [], 'dark', 'stone', 3.4, 6, y=2.6)
	crypt_frame(p)
	c = V(0, 1.0, 12.4)
	n = 9
	for i in range(n):
		a = TAU * i / n
		p.skull(math.sin(a) * 6.9, .6, 10.9 + math.cos(a) * 6.9, 1.75, math.sin(a) * -14)
	for i in range(8):
		a = TAU * (i + .5) / 8
		d = V(math.sin(a), 0, math.cos(a))
		femur(p, c + d * 2.2, c + d * 5.4, .56)
	p.each('e2', [cyl(c + V(0, .8, 0), c + V(0, 1.0, 0), 3.4, 3.4, 0, 9)])
	p.skull(0, -.4, 9.4, 3.2, 0)
	for s in (-1, 1):
		p.each('stone', [box((s * 9.2, -.2, 2.2), (1.6, 1.6, .5), bevel=.3)])
		p.candles(s * 9.2, -.8, 2.7, (2.0, 3.4), 1.5)
		p.skull(s * 9.4, .8, 19.2, 1.5, s * -20)
	return p


def crypt_vault():
	p = Prop(314, rim='4fd8c0', height=60)
	L = [pointed(x, 1, 3.8, 9.0) for x in (-6.75, 6.75)]
	masonry(p, 20.4, L, 'dark', 'stone', 3.6, 6.6)
	p.each('stone', [box((-10.1 + i * 6.75, 1.0, 21.0), (3.3, 2.4, .95), bevel=.4) for i in range(4)])
	for x, o in zip((-6.75, 6.75), L):
		p.fuse('stone', band(o, 1.2, -.4, 2.2))
		p.skull(x, -.9, 12.6, 2.0, 0)
		p.each('stone', [box((x, 2.0, 5.2), (3.9, 2, .6), bevel=.3)])
		for i, s in enumerate((1.5, 1.8, 1.4)):
			p.skull(x - 2.4 + i * 2.2, 1.6, 5.8, s, (i - 1) * -20)
		p.candle(x + 2.9, 1.0, 5.8, 2.6, .5, 'ghost')
	for x, l in ((-13.2, 9), (-.8, 14), (1.2, 8), (12.4, 10)):
		p.fuse('plank', [sweep([(x, -.6, 20.6), (x + .9, -.8, 20.6 - l * .35), (x - .5, -.7, 20.6 - l * .7), (x + .4, -.6, 20.6 - l)], [.8, .62, .42, .05], 5)])
	return p


# ------------------------------------------------------------------ Siele
def fern(p, x, z, n=6, size=1.3):
	for i in range(n):
		a = p.u(-1.0, 1.0)
		q = V(x + p.u(-1.1, 1.1), -.9 - p.u(0, .4), z - i * size * .55)
		d, e = V(math.sin(a), 0, -math.cos(a)), V(math.cos(a), 0, math.sin(a))
		s = size * p.u(.7, 1.1)
		p.each('algae', [hull([q - d * s * .5, q + d * s * 1.2, q + e * s * .6, q - e * s * .6, q + V(0, -.4, 0), q + V(0, .2, 0)])])


def fall(p, x, z0, z1, w, y):
	"""Wasserfall aus senkrechten Bahnen, unten Gischt aus Splittern."""
	n = 4
	for i in range(n):
		a, b = x + (i / n * 2 - 1) * w, x + ((i + 1) / n * 2 - 1) * w
		k = p.u(-.2, .3)
		p.fuse('nass', [hull([(a, y + k, z0), (b, y + k, z0), (a - .2, y - .5 + k, z1), (b + .2, y - .5 + k, z1), ((a + b) / 2, y - .9 + k, (z0 + z1) / 2), (a, y + 1, z0), (b, y + 1, z1)])])
	for _ in range(5):
		q = x + p.u(-w, w) * 1.3
		p.fuse('snow', [hull([(q - .8, y - 1.2, z1), (q + .8, y - 1.2, z1), (q + p.u(-.5, .5), y - 1.3, z1 + p.u(.9, 2.0)), (q, y - .8, z1)])])


def siel_frame(p):
	for s in (-1, 1):
		x = s * W / 2
		p.each('sims', [box((x, .8, 1.4), (2.3, 2.4, 1.4), bevel=.4), box((x, 1.1, 7.0), (1.6, 1.9, 4.2), bevel=.4), box((x, 1.1, 15.2), (1.6, 1.9, 3.6), bevel=.4)])
		p.each('klinker', [box((x, .8, 11.3), (1.9, 2.2, .4), bevel=.2)])
	p.each('sims', [box((-9 + i * 6, .7, HC - 4.0), (2.95, 2.2, .9), bevel=.4) for i in range(4)])
	p.each('klinkerd', [box((-9 + i * 6, 1.4, HC - 1.4), (2.95, 1.8, 1.7), bevel=.35) for i in range(4)])
	p.fuse('rohr', [cyl((-13, -.8, HC - 6.0), (13, -.8, HC - 6.0), .85, .85, 0, 8)])
	p.each('rohr', [cyl((x - .4, -.8, HC - 6.0), (x + .4, -.8, HC - 6.0), 1.25, 1.25, .15, 8) for x in (-7, 0, 7)])


def valve(p, x, y, z, r):
	p.fuse('red', [ring((x, y, z), (0, 1, 0), r, .34, 1, 10)])
	p.fuse('red', [sweep([(x - math.cos(a) * r, y, z - math.sin(a) * r), (x + math.cos(a) * r, y, z + math.sin(a) * r)], [.3, .3], 4) for a in np.arange(3) * TAU / 6 + .3])
	p.fuse('rohr', [cyl((x, y - .6, z), (x, y + .5, z), .5, .7, 0, 6)])


def gaslamp(p, x, y, z, s=1.0):
	p.fuse('rohr', [sweep([(x, y + 2, z - 1.4 * s), (x, y, z - 1.2 * s), (x, y, z)], [.3 * s] * 3, 4)])
	p.lantern(x, y, z, s, 's3', 'iron')


def siel_gate():
	p = Prop(321, rim=TIDE, height=60)
	o = pointed(0, -1, 6.2, 8.4, .95)
	masonry(p, HC - 4, [o], 'klinker', 'klinkerd', 2.8, 5.4)
	siel_frame(p)
	p.fuse('sims', band(o, 1.9, -.6, 2.4))
	p.each('s4', [prism(o, 5.6, 5.8)])
	inner = prism(o, 0, 7)
	for i in range(4):
		p.each('iron', [Solid(box((-4.65 + i * 3.1, 3.8, 7), (1.45, .5, 8), bevel=.35).m ^ inner.m)])
	for z in (2.4, 9.2):
		p.each('rohr', [box((0, 2.9, z), (5.9, .5, .7), bevel=.3)])
		p.each('gold', [cyl((x, 2.2, z), (x, 2.6, z), .36, .44, 0, 4) for x in (-4.6, -1.5, 1.5, 4.6)])
	for s in (-1, 1):
		valve(p, s * 3.0, 1.9, 5.8, 2.1)
		gaslamp(p, s * 9.7, -1.4, 7.4, 1.4)
		fern(p, s * 7.6, 19.4, 6)
	p.fuse('sims', [prism([(-1.2, 13.2), (1.2, 13.2), (1.7, 16.2), (-1.7, 16.2)], -1.6, 1)])
	return p


def siel_outfall():
	p = Prop(322, rim=TIDE, height=60)
	oct_ = lambda x, r: [(x + math.cos(TAU * (i + .5) / 8) * r, 8.6 + math.sin(TAU * (i + .5) / 8) * r) for i in range(8)]
	L = [oct_(-5.4, 4.4), oct_(5.4, 4.4)]
	masonry(p, HC - 4, L, 'klinker', 'klinkerd', 2.8, 5.4)
	siel_frame(p)
	for x in (-5.4, 5.4):
		p.each('tief', [prism(oct_(x, 4.3), 5.4, 5.6)])
		p.fuse('rohr', [prism(oct_(x, 5.0), -.8, 2.4), prism(oct_(x, 3.9), -2, 3).cut()])
		p.each('gold', [cyl((x + math.cos(a) * 4.3, -1.1, 8.6 + math.sin(a) * 4.3), (x + math.cos(a) * 4.3, -.7, 8.6 + math.sin(a) * 4.3), .34, .42, 0, 4) for a in np.arange(8) * TAU / 8])
	p.each('s4', [prism([(x, z) for x, z in oct_(-5.4, 4.3) if z < 7.6], 3.0, 3.2)])
	fall(p, -5.4, 5.6, .2, 2.3, -1.2)
	p.each('s2', [prism([(2.6, 5.4), (8.2, 5.4), (7.4, 8.4), (5.2, 10.2), (3.4, 8.0)], 5.0, 5.2)])
	p.each('iron', [box((5.4 + a, 1.0, 8.6), (.3, .3, 4.0 if abs(a) < 2 else 2.9), bevel=0) for a in (-2.7, -.9, .9, 2.7)] + [box((5.4, .9, 8.6), (3.9, .3, .34), bevel=0)])
	p.fuse('rohr', [cyl((0, -.9, 0), (0, -.9, 18), .95, .95, 0, 8)])
	valve(p, 0, -2.4, 9.0, 2.3)
	for s in (-1, 1):
		fern(p, s * 9.4, 19.4, 7)
	gaslamp(p, 0, -1.8, 13.2, 1.15)
	return p


def siel_station():
	p = Prop(323, rim=TIDE, height=60)
	door = pointed(0, -1, 3.6, 8.2, .9)
	win = [[(x - 1.9, 7.4), (x + 1.9, 7.4), (x + 1.9, 13.0), (x - 1.9, 13.0)] for x in (-7.3, 7.3)]
	masonry(p, HC - 4, [door] + win, 'klinker', 'klinkerd', 2.8, 5.4)
	siel_frame(p)
	p.fuse('sims', band(door, 1.4, -.6, 2.4))
	inner = prism(door, 0, 7)
	for i in range(4):
		p.each('plank' if i % 2 else 'wood', [Solid(box((-2.6 + i * 1.75, 3.4, 5), (.82, .4, 7), bevel=.22).m ^ inner.m)])
	for z in (2.2, 7.6):
		p.each('rohr', [box((0, 2.7, z), (3.4, .4, .5), bevel=.2)])
	p.fuse('gold', [ring((1.6, 2.2, 5), (0, 1, 0), .7, .2)])
	for x, o in zip((-7.3, 7.3), win):
		shards(p, o, 4.0, ('s1', 's2', 's3', 's4'), 1.5, 2.4)
		p.fuse('iron', [box((x, 2.6, 10.2), (.22, .3, 3), bevel=0), box((x, 2.6, 10.2), (2, .3, .22), bevel=0)])
		p.each('sims', [box((x, .3, 6.9), (2.8, 1.9, .6), bevel=.3), box((x, .5, 13.6), (2.8, 1.6, .7), bevel=.3)])
		p.fuse('cream', [lathe([(1.1, 0), (.75, 1.5), (.55, 1.6), (.7, 2.1)], (x, -.7, 7.5), 7)])
	gaslamp(p, 0, -2.0, 13.2, 1.4)
	fern(p, -3.6, 19.4, 4)
	fern(p, 9.8, 19.4, 7)
	return p


def siel_vault():
	p = Prop(324, rim=TIDE, height=60)
	L = [pointed(x, 1, 3.7, 9.4, .95) for x in (-6.75, 6.75)]
	masonry(p, 20.4, L, 'klinkerd', 'klinker', 3.0, 5.8)
	p.each('sims', [box((-10.1 + i * 6.75, 1.0, 21.0), (3.3, 2.4, .95), bevel=.4) for i in range(4)])
	for i, (x, o) in enumerate(zip((-6.75, 6.75), L)):
		p.fuse('klinker', band(o, 1.3, -.4, 2.2))
		p.each('s4', [prism(o, 5.6, 5.8)])
		fall(p, x, 8.4, -1, 2.7, .4)
		p.each('sims', [box((x, 1.4, 8.6), (3.7, 1.8, .5), bevel=.25)])
	for x, n in ((-12.6, 6), (-.6, 8), (1.0, 5), (12.8, 6)):
		fern(p, x, 20.2, n, 1.6)
	return p


# ------------------------------------------------------------------ Ausgabe
AREAS = {
	'town': (TOWN, 'assets/hub', HT, (town_gate, town_window, town_niche), town_vault, (12, 14, 30)),
	'crypt': (SAND, 'assets/crypt', HC, (crypt_gate, crypt_loculi, crypt_skulls), crypt_vault, (13, 11, 18)),
	'siele': (SIEL, 'assets/siele', HC, (siel_gate, siel_outfall, siel_station), siel_vault, (5, 13, 17)),
}


def one(job):
	area, make, half, top = job
	kit.MATS.update(AREAS[area][0])
	p = make()
	p.foot = 0
	s = (724 if half == 181 else 800) / (W if half == 181 else 27.0) / DENSITY
	return p.image(s, half, top * s, 0, 0, FRONT, half != 181 or False)


def flat(im, back):
	a = im[..., 3:].astype(np.float32) / 255
	return im[..., :3] * a + np.array(back, np.float32) * (1 - a)


def jagged(w, h, y, amp, step, seed):
	"""Maske unterhalb einer gezackten Linie."""
	r = np.random.default_rng(seed)
	n = w // step
	ys = [y + (amp if i % 2 else -amp) * r.uniform(.3, 1) for i in range(n)]
	pts = [(round(i * w / n), round(ys[i % n])) for i in range(n + 1)]
	m = np.zeros((h * 2, w * 2), np.uint8)
	cv2.fillPoly(m, [np.array(pts + [(w, h + 9), (0, h + 9)]) * 2], 255)
	return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255


def run(area, kinds):
	mats, folder, H, fields, under, deep = AREAS[area]
	jobs = []
	if 'wall' in kinds:
		jobs += [(area, f, 181, H) for f in fields]
	if 'crown' in kinds and area == 'town':
		jobs.append((area, town_crown, 181, 3.6))
	if 'vault' in kinds:
		jobs.append((area, under, 200, 22))
	with Pool(4) as pool:
		ims = pool.map(one, jobs, 1)
	if 'wall' in kinds:
		parts = [flat(i, (8, 7, 16)) for i in ims[:3]]
		for q in parts:	# Die Randlinie des Bilds gehört nicht an die Naht.
			q[:, :4], q[:, -4:] = q[:, 4:5], q[:, -5:-4]
		im = np.concatenate(parts, 1)
		im = cv2.resize(im, (2172, 724), interpolation=cv2.INTER_AREA) if im.shape[0] != 724 else im
		if area != 'town':
			# Nach oben verschwindet die Wand in zwei harten Schattenstufen im Gewölbe.
			for y, k, a, seed in ((210, .72, 26, 5), (96, .62, 22, 6)):
				one_ = 1 - jagged(724, 724, y, a, 90, seed)
				im = im * (1 - np.tile(one_, (1, 3, 1)) * (1 - k))
		save(im.round().clip(0, 255).astype(np.uint8), ROOT / folder / 'wall.png')
		ims = ims[3:]
	if 'crown' in kinds and area == 'town':
		save(np.tile(cv2.resize(ims[0], (724, 109), interpolation=cv2.INTER_AREA), (1, 3, 1)), ROOT / folder / 'crown.png')
		ims = ims[1:]
	if 'vault' in kinds:
		im = np.zeros((648, 800, 4), np.uint8)
		ims[0][:, :4], ims[0][:, -4:] = ims[0][:, 4:5], ims[0][:, -5:-4]
		h = min(648, ims[0].shape[0])
		im[:h] = ims[0][:h]
		c = flat(im, (6, 5, 14))
		alpha = np.ones((648, 800, 1), np.float32)
		for i, (y, k) in enumerate(((190, .70), (310, .58), (420, .5))):
			m = jagged(800, 648, y, 34, 66, 11 + i)
			c = c * (1 - m * (1 - k)) + np.array(deep, np.float32) * m * (1 - k)
		for i, y in enumerate((470, 540, 596)):
			alpha = alpha * (1 - jagged(800, 648, y, 26, 60, 21 + i) * (.45 if i < 2 else 1))
		out = np.dstack([c, alpha * 255]).round().clip(0, 255).astype(np.uint8)
		save(out, ROOT / ('art/vault400.png' if area == 'town' else folder + '/vault.png'))
	print(area, *kinds, flush=True)


if __name__ == '__main__':
	cv2.setNumThreads(1)
	a = [x for x in sys.argv[1:] if x in AREAS] or list(AREAS)
	k = [x for x in sys.argv[1:] if x in ('wall', 'crown', 'vault')] or ['wall', 'crown', 'vault']
	for area in a:
		run(area, k)
