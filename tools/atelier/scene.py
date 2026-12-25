"""Probeszene "Lichthaus": ein neuer, diagonal gelegter Raum. Rendert Hintergrund und Verdecker.

python tools/atelier/scene.py [halb] [malen]
"halb" rendert in halber Größe zum Ansehen, "malen" überspringt Blender und zeichnet nur neu.
Braucht: pip install bpy OpenEXR numpy numba scipy opencv-python shapely. Einmal vorher: python tools/atelier/shroud.py
"""
import json
import math
import pickle
import sys
from pathlib import Path

import bpy
import cv2
import numpy as np
from mathutils import Matrix
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).parent
sys.path.append(str(HERE))
import ink  # noqa: E402
import pieces as p  # noqa: E402
import stage  # noqa: E402
from mesh import TAU, Shape, arch  # noqa: E402

A, B = 14.0, 11.5	# Raumtiefe an der rechten und linken Rückwand
R45 = Matrix.Rotation(math.radians(-45), 4, 'Z')
WALL_H = 5.6
OUT = HERE.parent.parent / 'art/atelier/lichthaus'
FLOOR = [(0, 0), (A, 0), (A, -7.6), (11.2, -7.6), (11.2, -B), (0, -B)]
FLICKER = {'teal': ('kerze', 'leuchte'), 'amber': ('flamme',), 'fenster': ('fenster', 'bernstein'), 'lohn': ('lohn',)}
CACHE = stage.TMP + '/atelier_%d.pickle'	# Bildebenen, damit "malen" Farben ohne neues Rendern ändert


def room(a, b, z=0):
	"""Raumachsen nach Spielwelt (Pixel): x rechts, y nach unten."""
	return ((a - b) * math.sqrt(.5) * 100, (a + b) * math.sqrt(.5) * 100)


def build():
	s = stage.reset()
	objs = []

	def out(shape, name, idx, smooth=False, shadow=True):
		if not shape.f:
			return None
		o = shape.build(name, idx, smooth)
		o.data.materials.append(stage.material())
		o.matrix_world = R45
		o.visible_shadow = shadow
		objs.append(o)
		return o

	F = Polygon(FLOOR)
	dial_at = (7.0, -5.9)
	disc = Point(dial_at).buffer(2.0, 24)
	w = .62
	lane = unary_union([
		box(3.3 - w, -B, 3.3 + w, 0), box(10.35 - w, -B, 10.35 + w, 0),
		box(0, -3.0 - w, A, -3.0 + w), box(0, -9.0 - w, 11.2, -9.0 + w)]).intersection(F)
	hole = disc.buffer(.02)
	f = Shape(3)
	edge = lane.buffer(.17, join_style=2).difference(lane).intersection(F).difference(hole)
	p.pave(f, F.difference(lane.buffer(.17, join_style=2)).difference(hole), p.FLOOR, (.6, 1.15), .66)
	for x in (3.3, 10.35):
		p.pave(f, box(x - w, -B, x + w, 0).intersection(F).difference(hole), p.PATH, (.38, .74), .42, True)
	for y in (-3.0, -9.0):
		p.pave(f, box(0, y - w, A, y + w).intersection(F).difference(hole).difference(unary_union([box(3.3 - w, -B, 3.3 + w, 0), box(10.35 - w, -B, 10.35 + w, 0)])), p.PATH, (.38, .74), .42)
	p.pave(f, edge, ['6e6656', '5c5a52'], (.7, 1.3), .9, z=.012)
	f.slab(np.array(F.buffer(-.03, join_style=2).exterior.coords)[:-1], -.4, -.16, '15191e')
	out(f, 'boden', 4)
	d = Shape(4)
	p.dial(d, *dial_at)
	out(d, 'scheibe', 11)

	# ---- Wände
	st, lids, glow, lead, dark = Shape(5), Shape(6), Shape(7), Shape(8), Shape(9)
	win_r = [(1.75, .62, 3.6, 1.6), (12.35, .62, 3.6, 1.6)]
	gate = 7.0
	p.masonry(st, -.2, A + .3, 0, WALL_H, holes=win_r + [(gate, 1.55, 2.3, 0)], broken=.3, blocks=.07, lids=lids)
	for x, W, H, base in win_r:
		p.frame(st, x, W, H, base)
		p.molding(st, x - W - .3, x + W + .3, base - .3, .34, .22)
	p.glass(glow, lead, dark, *win_r[0], hue='violet', seed=3)
	p.glass(glow, lead, dark, *win_r[1], hue='teal', seed=5)
	p.portal(st, lids, glow, gate)
	for x in (3.55, 10.45):
		lids.stone((x - .42, -.62, 0), (x + .42, .3, .7), '66747a', .05)
		lids.stone((x - .34, -.5, .7), (x + .34, .3, 3.7), '5c6a70', .04)
		lids.prism([(x - .34, 3.7), (x + .34, 3.7), (x, 4.3)], -.55, .3, '6c7a80')
		p.column(st, x, -.62, .7, 3.5, .15, '8a969a', 4)
	p.molding(st, -.1, gate - 2.4, .42, .2, .16)
	p.molding(st, gate + 2.4, A + .2, .42, .2, .16)
	p.molding(st, -.1, A + .3, WALL_H - .1, .34, .3)
	p.chains(st, 8.95, 9.9, 3.3, 2.9, sag=.75)
	# linke Rückwand: yaw 90 legt sie an x = 0
	win_l = [(2.6, .62, 3.6, 1.6), (9.7, .62, 3.6, 1.6)]
	for q in (st, lids, glow, lead, dark):
		q.push((0, 0, 0), 90)
	wl = [(-b, W, H, z) for b, W, H, z in win_l]
	p.masonry(st, -B - .3, .2, 0, WALL_H, holes=wl + [(-6.15, 1.0, 2.5, .3)], broken=.3, blocks=.07, lids=lids)
	for (x, W, H, base), hue in zip(wl, ('amber', 'teal')):
		p.frame(st, x, W, H, base)
		p.molding(st, x - W - .3, x + W + .3, base - .3, .34, .22)
		p.glass(glow, lead, dark, x, W, H, base, hue=hue, seed=9)
	p.frame(st, -6.15, 1.0, 2.5, .3, r=.2)
	st.prism([(-6.15 + a, b) for a, b in arch(1.0, 2.5, base=.3)], .5, .6, '0c1014')
	for x in (-4.35, -8.0):
		lids.stone((x - .42, -.62, 0), (x + .42, .3, .7), '66747a', .05)
		lids.stone((x - .34, -.5, .7), (x + .34, .3, 3.7), '5c6a70', .04)
		lids.prism([(x - .34, 3.7), (x + .34, 3.7), (x, 4.3)], -.55, .3, '6c7a80')
		p.column(st, x, -.62, .7, 3.5, .15, '8a969a', 4)
	p.molding(st, -B - .2, -7.2, .42, .2, .16)
	p.molding(st, -5.1, 0, .42, .2, .16)
	p.molding(st, -B - .3, .1, WALL_H - .1, .34, .3)
	for q in (st, lids, glow, lead, dark):
		q.at.pop()
	st.stone((.1, -7.0, 0), (1.15, -5.3, .32), '7c888c', .04)
	out(st, 'wand', 1)
	out(lids, 'wanddeckel', 3)

	# ---- Unterbau: Bögen unter der Bruchkante, darunter ferne Pfeiler
	u, ul = Shape(11), Shape(12)
	runs = [((0, -B), 0, 11.2), ((11.2, -B), 90, B - 7.6), ((11.2, -7.6), 0, A - 11.2), ((A, -7.6), 90, 7.6)]
	for (x, y), yaw, L in runs:
		with u.push((x, y, 0), yaw), ul.push((x, y, 0), yaw):
			n = max(1, round(L / 2.4))
			hs = [(L * (i + .5) / n, .78, -2.6, -6.5) for i in range(n)]
			p.masonry(u, 0, L, -7, -.3, holes=hs, row=(.4, .62))
			for h in hs:
				p.frame(u, *h, r=.18, col='66727a')
			p.molding(u, -.1, L + .1, -.38, .22, .3, '7a868a')
			for i in range(n + 1):
				u.stone((L * i / n - .22, -.34, -7), (L * i / n + .22, .2, -1.0), '4e5a60', .04)
				ul.prism([(L * i / n - .22, -1.0), (L * i / n + .22, -1.0), (L * i / n, -.6)], -.36, .2, '5e6a70')
	for a, b, z, r in ((13.2, 9.6, -1.6, .5), (15.6, 8.4, -2.6, .55), (12.4, 13.2, -3.0, .5), (8.0, 13.8, -2.2, .55), (3.4, 13.6, -3.2, .5), (16.6, 4.6, -2.0, .55), (15.4, 11.6, -4.0, .6)):
		p.column(u, a, -b, -9, z, r, '56646c', 6, False)
		ul.stone((a - r * 1.3, -b - r * 1.3, z), (a + r * 1.3, -b + r * 1.3, z + .7 * r), '56646c', .08, .05, .6)
	# Verhüllte Riesen auf den Pfeilern vor der Bruchkante, schwarz gegen das Licht
	giants = Shape(13)
	for name, a, b, z, k, yaw in (('bearer', 13.2, 9.6, -1.25, 1.25, 30), ('mourner', 3.4, 13.6, -2.85, 1.2, 62)):
		with giants.push((a, -b, z), yaw, s=k):
			giants.cached(HERE / 'cache' / f'{name}.npz', '6a767c')
	out(giants, 'riesen', 201)
	out(u, 'unterbau', 21)
	out(ul, 'unterdeckel', 23)

	# ---- Requisiten: jede mit eigener Nummer, damit scene.py sie als Verdecker ausschneiden kann
	props = {}

	def prop(key, a, b, foot, fn):
		k = 5 + len(props)
		q, l, g = Shape(40 + k), Shape(60 + k), Shape(80 + k)
		fn(q, l, g)
		props[key] = {'id': k, 'at': room(a, b), 'foot': [room(*c) for c in foot], 'solid': key not in ('bruestung', 'gitter')}
		out(q, key, k * 10 + 1)
		out(l, key + '_l', k * 10 + 3)
		out(g, key + '_g', k * 10 + 2, shadow=False)

	sq = lambda a0, b0, a1, b1: [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
	cache = HERE / 'cache'

	# Leuchte und Winkelgrab stehen in der Mitte links, wie ein kleiner Friedhof im Raum
	prop('leuchte', 5.1, 8.05, sq(4.15, 7.1, 6.05, 9.0), lambda q, l, g: p.shrine(q, l, g, 5.1, -8.05))
	prop('grab', 1.9, 8.3, sq(1.2, 7.0, 2.6, 9.6), lambda q, l, g: p.tomb(q, l, 1.9, -8.3, 2.4, 1.2, yaw=90))

	def bruch(q, l, g):
		p.tomb(q, l, 12.2, -4.9, 2.2, 1.2, .55, spikes=False)
		q.push((12.35, -5.0, .62), 14, 7)
		for x0, x1 in ((-1.25, -.2), (-.14, 1.2)):
			q.stone((x0, -.72, 0), (x1, .7, .16), '7e8c84', .06, .05, .6)
		q.at.pop()
	prop('bruchgrab', 12.2, 4.9, sq(11.0, 4.2, 13.4, 5.6), bruch)

	def trauernde(q, l, g):
		q.stone((.15, -6.95, .3), (1.1, -5.35, .62), '76848a', .04)
		q.push((.62, -6.15, .6), 78, s=.86)
		q.cached(cache / 'mourner.npz', '92a0a2')
		q.at.pop()
	prop('trauernde', .6, 6.15, sq(0, 5.2, 1.2, 7.1), trauernde)

	def kniende(q, l, g):
		q.stone((9.5, -10.75, 0), (11.0, -9.45, .4), '6e7a80', .05)
		q.push((10.25, -10.1, .4), 30, s=.8)
		q.cached(cache / 'kneeler.npz', '8e9ca0')
		q.at.pop()
	prop('kniende', 10.25, 10.1, sq(9.45, 9.4, 11.05, 10.8), kniende)

	pts = []

	def kerzen(q, l, g):
		pts.extend(p.candles(q, g, 1.15, -1.35, 12, .62))
	prop('kerzen', 1.15, 1.35, sq(.5, .7, 1.8, 2.0), kerzen)

	def kerzen2(q, l, g):
		pts.extend(p.candles(q, g, 10.0, -1.15, 7, .4, 'b09a7a', 'ffb04a'))
	prop('kerzen2', 10.0, 1.15, sq(9.6, .75, 10.4, 1.55), kerzen2)

	def urnen(q, l, g):
		p.urn(q, .75, -4.25, 1.25)
		p.urn(q, 1.35, -4.65, .95, '7c5a48')
		p.urn(q, .7, -4.95, .8, '9a7c58')
	prop('urnen', .95, 4.6, sq(.3, 3.9, 1.7, 5.2), urnen)
	prop('glocke', 13.1, 1.6, sq(12.4, .9, 13.8, 2.2), lambda q, l, g: (p.bell(q, 13.1, -1.5, 1.15, yaw=25), p.rubble(q, 12.6, -2.3, 16, .7)))

	def rand(q, l, g):
		p.balustrade(q, l, (.2, -B + .2, 0), (3.6, -B + .2, 0))
		p.balustrade(q, l, (7.9, -B + .2, 0), (11.0, -B + .2, 0))
	prop('bruestung', 5.5, 11.35, sq(0, 11.2, 11.2, 11.5), rand)

	def rand2(q, l, g):
		p.fence(q, (A - .18, -7.4, 0), (A - .18, -3.2, 0), 1.0)
	prop('gitter', 13.85, 7.3, sq(13.7, 3.2, 14, 7.6), rand2)

	for key, a, b in (('riesen', 13.2, 9.6),):
		props[key] = {'id': 20, 'at': room(a, b), 'foot': [room(*c) for c in sq(a - .9, b - .9, a + .9, b + .9)], 'solid': False}
	r = Shape(90)
	for a, b, n, k in ((3.9, 1.0, 24, .8), (.8, 10.4, 26, .9), (8.6, 10.4, 20, .8), (13.2, 6.7, 24, .8), (5.9, 1.1, 14, .5), (6.6, 8.6, 14, .6), (11.0, 6.9, 18, .7)):
		p.rubble(r, a, -b, n, k, big=.13)
	out(r, 'schutt', 31)
	out(glow, 'glas', 2, shadow=False)
	out(lead, 'blei', 1)
	out(dark, 'nacht', 1, shadow=False)

	# ---- Licht
	L = lambda *a, **k: stage.lamp(*a, frame=R45, **k)
	L('SUN', 'mond', 2.6, (-3.2, 2.2, 7), (0, 0, 0), size=.02)
	for x, W, H, base in win_r:
		L('SPOT', 'fenster', 9000, (x, 7.5, 8.6), (x + .1, 0, 3.05), size=.05, angle=19, blend=.05)
	for (x, W, H, base), g in zip(win_l, ('bernstein', 'fenster')):
		L('SPOT', g, 9000, (-7.5, -x, 8.6), (0, -x - .1, 3.05), size=.05, angle=19, blend=.05)
	for q in ((1.15, -1.35, 1.1),):
		L('POINT', 'kerze', 330, q, size=.12)
	L('POINT', 'leuchte', 330, (5.1, -8.05, 1.6), size=.1)
	L('POINT', 'leuchte', 90, (3.7, -9.4, 1.5), size=.4)
	L('POINT', 'leuchte', 90, (6.4, -6.7, 1.5), size=.4)
	L('POINT', 'flamme', 160, (10.0, -1.15, 1.0), size=.12)
	L('POINT', 'lohn', 170, (gate, -.1, 1.35), size=.2)
	L('POINT', 'lohn', 90, (gate, -1.2, 1.5), size=.3)
	L('SPOT', 'rot', 4200, (18.2, -5.6, -.2), (13.2, -9.6, .6), size=.3, angle=50, blend=.7)
	L('SPOT', 'rot', 2600, (-1.5, -17.6, -1), (3.4, -13.6, -.8), size=.3, angle=50, blend=.7)
	L('AREA', 'fuell', 420, (16, -15, 9), (6, -5, 0), size=8)
	L('AREA', 'tiefe', 900, (17, -16, -9), (9, -9, -5), size=9)
	return s, props, pts


# Farbe und Stärke der Lichtgruppen
COLORS = {
	'mond': ('38c884', .46), 'fenster': ('8a5cff', .75), 'bernstein': ('ff9440', .55), 'kerze': ('3cff8a', .5),
	'leuchte': ('34f0b4', .7), 'flamme': ('ff8a34', .55), 'lohn': ('a45cff', .9), 'rot': ('ff2f4a', .5), 'fuell': ('4a58a8', .4), 'tiefe': ('2a9a9a', .7),
}


def tracery():
	"""Eingelegte Linien im Boden: Dreipass-Netz, liegt zwischen den Wegen."""
	k = 160
	im = np.zeros((int(B * k), int(A * k)), np.uint8)
	pt = lambda a, b: (int(a * k * 16), int(b * k * 16))

	def ring(a, b, r, t=3):
		cv2.circle(im, pt(a, b), int(r * k * 16), 255, t, cv2.LINE_AA, 4)
	for (a0, b0, a1, b1) in ((4.3, 4.0, 9.35, 8.0), (4.3, .4, 9.35, 2.0), (.4, .4, 2.3, 2.0), (.4, 4.0, 2.3, 8.0), (11.4, 4.0, 13.7, 7.3), (11.4, .4, 13.7, 2.0), (4.3, 10.0, 9.35, 11.2), (.4, 10.0, 2.3, 11.2)):
		for t, q in ((4, 0), (2, .09)):
			cv2.rectangle(im, pt(a0 + q, b0 + q), pt(a1 - q, b1 - q), 255, t, cv2.LINE_AA, 4)
		clip = np.zeros_like(im)
		cv2.rectangle(clip, pt(a0 + .1, b0 + .1), pt(a1 - .1, b1 - .1), 255, -1, cv2.LINE_AA, 4)
		keep = im.copy()
		st = 1.02
		for i in np.arange(a0 + .5, a1, st):
			for j in np.arange(b0 + .5, b1, st):
				for q in range(4):
					e = TAU * q / 4
					ring(i + math.cos(e) * .23, j + math.sin(e) * .23, .23, 3)
				ring(i, j, .49, 2)
				ring(i + st / 2, j + st / 2, .13, 2)
		im = np.where(clip > 0, im, keep)
	# Tuschespritzer
	r = np.random.default_rng(12)
	for a, b, n, w in ((8.9, 7.7, 60, .8), (4.0, 5.2, 34, .5), (12.6, 3.3, 40, .6), (6.0, 10.2, 40, .6), (2.6, 2.6, 24, .4)):
		q = r.uniform(0, TAU)
		for i in range(n):
			d = abs(r.normal()) * w
			e = q + r.normal() * .7
			cv2.ellipse(im, pt(a + math.cos(e) * d, b + math.sin(e) * d), (int(k * 16 * r.uniform(.01, .11) * (1.2 - min(d / w, 1.9) * .5)), int(k * 16 * r.uniform(.008, .05))), math.degrees(e), 0, 360, 255, -1, cv2.LINE_AA, 4)
	return im, k


def render(half):
	s, props, pts = build()
	stage.PPU = 60 if half else 112.5
	v = stage.View(-9.6, -5.2, 13.2, 16.4)
	L = stage.layers(v, 'raum', 10)
	pickle.dump((L, props, pts, v.box, stage.PPU), open(CACHE % half, 'wb'), 4)


def paint(half=False):
	L, props, pts, view, ppu = pickle.load(open(CACHE % half, 'rb'))
	tex, k = tracery()
	c = math.sqrt(.5)

	def decal(P):
		# Blender-Welt zurück in Raumachsen
		x, y = P[..., 0] * c - P[..., 1] * c, P[..., 0] * c + P[..., 1] * c
		m = cv2.remap(tex, (x * k).astype(np.float32), (-y * k).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32) / 255
		return m, np.zeros(3, np.float32) + .1, m * .0

	# Mondlicht nur in großen, weichen Flecken, die Tiefe versinkt
	P = L['p'][::2, ::2]
	h, w = L['light']['mond'].shape
	P = P[:h, :w]
	x, y, z = P[..., 0] * c - P[..., 1] * c, -(P[..., 0] * c + P[..., 1] * c), P[..., 2]
	g = lambda a, b, r, q=1: np.exp(-(((x - a) ** 2 + ((y - b) * q) ** 2) / r ** 2))
	pool = .10 + 1.1 * g(8.2, 4.4, 3.4) + .8 * g(3.2, 9.3, 2.4) + .55 * g(3.0, 3.0, 2.2) + .5 * g(12.6, 5.6, 1.8)
	L['light']['mond'] = L['light']['mond'] * np.clip(pool, 0, 1.3) * np.exp(-np.maximum(z - 1.2, 0) * .55)
	fall = np.exp(np.minimum(z, 0) * .55)
	for q in L['light']:
		if q not in ('tiefe', 'rot'):
			L['light'][q] = L['light'][q] * fall
	L['light']['rot'] *= np.clip(.25 - z, 0, 1) * .5 + .5 * ((x > 12.3) & (y > 8.4) | (y > 12))
	L['light']['fuell'] *= np.exp(-np.maximum(z - 1.5, 0) * .45)
	L['light']['tiefe'] *= np.clip((-z - 1.5) / 5, 0, 1) * (z > -8.8)
	img, cov, ex = ink.draw(L, COLORS, decal, weight=.62 if half else 1.0)
	cv2.imwrite(stage.TMP + '/atelier.png', ink.grade(img)[..., ::-1])
	if not half:
		export(L, img, ex, props, pts, view, ppu)
	print('fertig', img.shape)


def export(L, img, ex, props, pts, view, ppu):
	"""Schreibt alles für district/painted_room.gd: Bild, Verdecker, Flackerlicht, Lichtkarte, Nebelmaske."""
	OUT.mkdir(parents=True, exist_ok=True)
	h, w = img.shape[:2]
	save = lambda n, a: cv2.imwrite(str(OUT / f'{n}.png'), a)
	low = lambda a, k: cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA)
	rgb = ink.grade(img)
	save('raum', rgb[..., ::-1])
	# Flackern: was ein stärkeres Licht dieser Gruppe zum Bild dazugeben würde
	for name, groups in FLICKER.items():
		e = sum(ex['part'][g][..., None] * ink.hexa(COLORS[g][0]) for g in groups)
		more = img * np.clip(e / (ex['light'] + 1e-4), 0, 1) * ~ex['flat'][..., None]
		d = cv2.subtract(ink.grade(img + more * .9), rgb)
		save('licht_' + name, low(d, 2)[..., ::-1])
	# Lichtkarte: Farbe des Lichts auf dem Boden, damit Figuren sie annehmen
	z = ex['p'][..., 2]
	ok = ((np.abs(z) < .3) & (L['id'][::2, ::2][:h, :w] > 0)).astype(np.float32)
	m = low(ok, 9)
	c = low(ex['light'] * ok[..., None], 9)
	k = (0, 0), 5
	c = cv2.GaussianBlur(c, *k) / (cv2.GaussianBlur(m, *k)[..., None] + 1e-3)
	save('lichtkarte', (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1])
	deep = (L['id'][::2, ::2][:h, :w] == 0) | (z < -1.2)
	save('tiefe', cv2.GaussianBlur(low(deep.astype(np.uint8) * 255, 4), (0, 0), 6))
	info = {'origin': [view[0] * 100, view[1] * 100 / stage.PROJ], 'ppu': ppu / 100, 'floor': [room(a, -b) for a, b in FLOOR], 'walls': [0, 5], 'props': []}
	for key, q in props.items():
		a = low((L['id'] // 10 == q['id']).astype(np.uint8)[:h * 2, :w * 2] * 255, 1)
		ys, xs = np.nonzero(a)
		x0, x1, y0, y1 = max(xs.min() - 3, 0), xs.max() + 4, max(ys.min() - 3, 0), ys.max() + 4
		a = cv2.dilate(a, np.ones((3, 3), np.uint8))[y0:y1, x0:x1]
		save('v_' + key, np.dstack([rgb[y0:y1, x0:x1, ::-1], a]))
		info['props'].append({'name': key, 'at': [int(x0), int(y0)], 'foot': q['foot'], 'solid': q['solid']})
	c = math.sqrt(.5)
	info['flames'] = [[*room(a, -b), z * 100 * stage.UP / stage.PROJ, 'amber' if a > 6 else 'teal'] for a, b, z in pts]
	# Lichtstrahlen: Fensterfläche und ihr Fleck am Boden, in Weltpixeln (Höhe schon eingerechnet)
	flat = lambda a, b, z: [room(a, b)[0], room(a, b)[1] - z * 100 * stage.UP / stage.PROJ]
	info['halos'] = [[*flat(7.0, .05, 1.5), 210, '9a4dff', 1.6], [*flat(5.1, 8.05, 1.45), 95, '2ff0b0', 5.3]]
	info['shafts'] = []
	for along, right, hue in ((1.75, 1, 'violet'), (12.35, 1, 'violet'), (2.6, 0, 'amber'), (9.7, 0, 'violet')):
		top, low_, W = 4.35, 1.75, .5
		d = lambda z: 7.5 * z / (8.6 - z)
		q = []
		for s, z in ((-W, low_), (-W, top), (W, top), (W, low_)):
			k = 1 + d(z) / 7.5
			at = (along + s, 0, z), (along + s * k, d(z), 0)
			q.append([flat(*(p if right else (p[1], p[0], p[2]))) for p in at])
		info['shafts'].append({'hue': hue, 'rays': q})
	(OUT / 'raum.json').write_text(json.dumps(info))


if __name__ == '__main__':
	h = 'halb' in sys.argv
	if 'malen' not in sys.argv:
		render(h)
	paint(h)
