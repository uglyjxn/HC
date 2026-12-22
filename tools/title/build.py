"""Rendert das Titelbild des Hauptmenüs in Ebenen nach assets/title/.

python tools/title/build.py [name ...]     z. B. tower ledge, ohne Namen alle
Nutzt die Figurenschmiede (tools/bestiary/forge.py) und den Baukasten der Requisiten (tools/props/kit.py):
gleiche Tusche, gleiche Farbstufen, gleiches Licht. Nur die Kamera schaut hier fast waagerecht.
Braucht: numpy numba scikit-image opencv-python-headless pillow imagequant
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/props'), str(ROOT / 'tools/bestiary')]

import forge  # noqa: E402

# Kamera für das Titelbild: Blick fast von vorn, senkrechte Flächen unverzerrt (runde Uhr).
forge.GROUND, forge.UP = .22, 1.0
forge.VIEW = forge.unit((0, -1, .22)).astype(np.float32)

from kit import TAU, Prop, V, ball, box, cyl, ring, spike, tube  # noqa: E402
from models import arch, gable, gargoyle  # noqa: E402

OUT = ROOT / 'assets/title'
_solid = forge.solid


def solid(prims, k, res):
	"""Sehr dünne Teile fallen sonst durchs Raster."""
	try:
		return _solid(prims, k, res)
	except ValueError:
		return _solid(prims, k, res * .4)


forge.solid = solid
S = 2   # Bildpunkte je Spielpixel


def save(img, name):
	im = Image.fromarray(img)
	try:
		import imagequant
		im = imagequant.quantize_pil_image(im, dithering_level=.3, max_colors=256, min_quality=0, max_quality=98)
	except ImportError:
		pass
	OUT.mkdir(parents=True, exist_ok=True)
	im.save(OUT / f'{name}.png')


# ------------------------------------------------------------------ Uhrturm
DIAL_Z = 0.0
DIAL_R = 6.2
STROKES = {
	'I': ([[(0, 0), (0, 1)]], .30),
	'V': ([[(-.32, 1), (0, 0)], [(0, 0), (.32, 1)]], .78),
	'X': ([[(-.32, 1), (.32, 0)], [(-.32, 0), (.32, 1)]], .78),
}
ROMAN = ['XIII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']


def numeral(text, angle, r, size, y):
	"""Römische Ziffer aus Strichen, Kopf nach außen."""
	d = V(math.sin(angle), 0, math.cos(angle))
	a = V(math.cos(angle), 0, -math.sin(angle))
	c = d * r + V(0, y, DIAL_Z)
	widths = [STROKES[t][1] * size for t in text]
	x = -sum(widths) / 2
	parts = []
	for t, w in zip(text, widths):
		for (x0, z0), (x1, z1) in STROKES[t][0]:
			p = lambda u, v: c + a * (x + w / 2 + u * size) + d * ((v - .5) * size)
			parts.append(tube([p(x0, z0), p(x1, z1)], .105 * size))
		x += w
	return parts


def pinnacle(p, x, y, z, w, h, mat='stone'):
	"""Fiale mit Knauf."""
	p.each(mat, [box((x, y, z + h * .25), (w, w, h * .25), bevel=.08), box((x, y, z + h * .5), (w * 1.35, w * 1.35, .16), bevel=.05)], .13)
	p.fuse('dark', [cyl((x, y, z + h * .5), (x, y, z + h), w * 1.15, .06, .02, 4)], 0, .12)
	p.each('gold', [ball((x, y, z + h + .12), .2)], .07)


def window(p, x, z, w, h, y, light='lamp', bars=1):
	"""Leuchtendes Spitzbogenfenster mit Maßwerk."""
	p.each(light, [arch(x, z, w, h, y, .12)], .11)
	top = z + h + w * 1.25
	p.fuse('pale', [tube([(x - w, y - .25, z), (x - w, y - .25, z + h), (x - w * .62, y - .25, z + h + w * .85), (x, y - .25, top + .1), (x + w * .62, y - .25, z + h + w * .85), (x + w, y - .25, z + h), (x + w, y - .25, z)], .17), box((x, y - .3, z - .1), (w + .35, .35, .15), bevel=.05)], .05, .09)
	p.each('void', [tube([(x + w * (2 * (i + 1) / (bars + 1) - 1), y - .15, z), (x + w * (2 * (i + 1) / (bars + 1) - 1), y - .15, top - .3)], .085) for i in range(bars)] + [tube([(x - w, y - .15, q), (x + w, y - .15, q)], .07) for q in np.arange(z + .9, z + h + .4, 1.0)], .07)


def tower():
	"""Uhrturm des Doms. Ursprung = Mitte des Zifferblatts."""
	p = Prop(7, rim='58b8e0', height=30)
	w = 7.6
	# Schaft aus Quadern, darunter und darüber Gesimse
	p.wall(-w, w, 1.2, 6, lambda x: 9, 'stone', 1.55, 3.1, z0=-26, alt='dark')
	for z, g, h in ((-9.0, .9, .45), (-9.9, .5, .4), (8.4, .7, .4), (9.2, 1.1, .45), (-19.4, .7, .4)):
		p.each('pale', [box((0, 3.4, z), (w + g, 3.4 + g, h), bevel=.12)], .19)
	# Strebepfeiler
	for s in (-1, 1):
		for x, q, top in ((s * (w + .2), 1.05, 9.8),):
			for z0, z1, d in ((-26, -14, .5), (-14, -4, .25), (-4, top, 0)):
				zz = z0
				while zz < z1 - .1:
					h = min(1.7, z1 - zz)
					p.each('stone', [box((x + s * d * .5, .6 - d, zz + h / 2), (q + d * .5, 1.2, h / 2 - .04), (0, 0, p.u(-.8, .8)), .16)], .17)
					zz += h
			p.each('pale', [box((x + s * .2, .1, -4), (q + .5, 1.6, .22), bevel=.08), box((x + s * .35, -.1, -14), (q + .75, 1.9, .24), bevel=.08)], .15)
			p.snow(x + s * .25, -.7, -3.75, 1.3, .7, .35)
			p.snow(x + s * .4, -.9, -13.7, 1.5, .8, .4)
			pinnacle(p, x + s * .3, .8, 9.6, .85, 6.4)
	# Maßwerk über und unter der Uhr
	for i in range(9):
		x = -6.0 + i * 1.5
		p.each('dark', [arch(x, 9.7, .5, .9, .1, .3)], .1)
	# Zifferblatt
	p.each('iron', [cyl((0, .9, DIAL_Z), (0, -.35, DIAL_Z), DIAL_R + 1.15)], .19)
	p.fuse('gold', [ring((0, -.4, DIAL_Z), (0, 1, 0), DIAL_R + .85, .34)], 0, .13)
	p.fuse('gold', [ring((0, -.55, DIAL_Z), (0, 1, 0), DIAL_R - 0.05, .15)], 0, .09)
	p.each('moon', [cyl((0, 0, DIAL_Z), (0, -.45, DIAL_Z), DIAL_R)], .17)
	for i in range(13):
		a = TAU * i / 13
		if i == 0:
			p.each('wine', [cyl((0, -.45, DIAL_Z + DIAL_R - 1.35), (0, -.62, DIAL_Z + DIAL_R - 1.35), 1.28, sides=0)], .09)
			p.fuse('gold', [ring((0, -.62, DIAL_Z + DIAL_R - 1.35), (0, 1, 0), 1.28, .12)], 0, .07)
			p.each('cream', numeral(ROMAN[i], a, DIAL_R - 1.35, 1.02, -.75), .055)
		else:
			p.each('void', numeral(ROMAN[i], a, DIAL_R - 1.35, 1.25, -.5), .06)
	for i in range(65):
		a = TAU * i / 65
		d = V(math.sin(a), 0, math.cos(a))
		if i % 5 == 0:
			p.each('gold', [ball(d * (DIAL_R + .42) + V(0, -.42, DIAL_Z), .19)], .07)
		else:
			p.each('void', [tube([d * (DIAL_R - .42) + V(0, -.5, DIAL_Z), d * (DIAL_R - .18) + V(0, -.5, DIAL_Z)], .05)], .06)
	p.fuse('gold', [ring((0, -.5, DIAL_Z), (0, 1, 0), 3.15, .07)], 0, .06)
	# Strahlenkranz in der Mitte, wie auf der Uhr im Hof
	for i in range(13):
		a = TAU * (i + .5) / 13
		d = V(math.sin(a), 0, math.cos(a))
		p.each('gold', [spike(d * .5 + V(0, -.45, DIAL_Z), d * 2.9 + V(0, -.45, DIAL_Z), .22)], .07)
	# Eckrosetten
	for sx in (-1, 1):
		for sz in (-1, 1):
			p.rose((sx * 6.1, .55, sz * 6.3), 1.15, mat='gold', petals=6, t=.1)
	# Schallfenster unter der Uhr
	for x in (-4.1, 0, 4.1):
		window(p, x, -17.6, 1.35, 5.2, 1.0, 'lamp', 1)
	p.each('dark', [box((x, .7, -14.4), (.42, .5, 4.4), bevel=.1) for x in (-2.05, 2.05)], .14)
	# Balustrade
	p.each('pale', [box((-6.6 + i * 1.2, .0, 10.4), (.2, .2, .8), bevel=.06) for i in range(12)], .1)
	p.each('pale', [box((0, 0, 11.3), (7.6, .45, .22), bevel=.08)], .13)
	# Helm: Giebel, Glockenstube, Spitze
	p.fuse('stone', [box((0, 3.6, 13.0), (5.2, 2.6, 3.6), bevel=.15)] + [arch(x, 10.8, 1.05, 2.7, .8, 1.6).cut() for x in (-2.7, 0, 2.7)], 0, .15)
	p.each('ember', [arch(x, 10.8, 1.0, 2.7, 2.0, .2) for x in (-2.7, 0, 2.7)], .12)
	p.fuse('gold', [cyl((0, 1.3, 12.2), (0, 1.3, 13.9), .85, .42), ball((0, 1.3, 13.9), .45), cyl((0, 1.3, 12.0), (0, 1.3, 12.3), .98)], .08, .08)
	p.each('pale', [box((0, 3.6, 16.7), (5.8, 3.2, .3), bevel=.1)], .15)
	for s in (-1, 1):
		pinnacle(p, s * 5.2, .9, 16.6, .55, 4.4)
	p.fuse('slate', [cyl((0, 3.4, 16.9), (0, 3.4, 36.0), 5.0, .12, .03, 8)], 0, .17)
	for i in range(1, 9):
		z = 16.9 + i * 2.0
		r = 5.0 * (1 - (z - 16.9) / 19.1)
		p.fuse('dark', [ring((0, 3.4, z), (0, 0, 1), r + .02, .1)], 0, .09)
	p.fuse('stone', [gable(0, .9, 17.0, 2.0, 4.4, 1.2)], 0, .14)
	window(p, 0, 17.4, .62, 1.0, -.3, 'lamp', 0)
	p.fuse('pale', [tube([(-2.2, -.35, 16.9), (0, -.35, 21.6), (2.2, -.35, 16.9)], .22)], 0, .1)
	p.fuse('gold', [cyl((0, 3.4, 35.6), (0, 3.4, 39), .13, .06), ball((0, 3.4, 36.2), .42), box((0, 3.4, 38), (.9, .1, .12), bevel=.03)], .05, .07)
	# Schnee
	for x, r in ((-5.4, 1.5), (-1.7, 1.2), (3.2, 2.0), (6.2, 1.0)):
		p.snow(x, -.35, 11.5, r, .5, .32)
	for x, r in ((-4.6, 2.2), (2.6, 2.6)):
		p.snow(x, -.4, 9.65, r, .5, .3)
	for x, r in ((-5.6, 1.6), (-2.0, 1.5), (4.6, 2.2)):
		p.snow(x, -.6, -8.55, r, .5, .34)
	p.snow(-2.2, 1.0, 17.0, 1.2, .5, .4)
	p.snow(3.3, 1.0, 17.0, 1.3, .5, .4)
	return p


def hand(length, tail, width, tip):
	"""Uhrzeiger, zeigt nach oben. Ursprung = Achse."""
	p = Prop(3, rim='58b8e0', height=8)
	p.fuse('ink', [tube([(0, 0, -tail), (0, 0, length * .72)], [width * 1.3, width]), ball((0, 0, 0), (.62, .3, .62)), ring((0, 0, length * .60), (0, 1, 0), tip * .85, width * .8), box((0, 0, length * .60), (tip * .5, .3, tip * .5)).cut(), tube([(0, 0, length * .66), (0, 0, length * .78), (0, 0, length)], [width * .8, tip * .7, .02], ((0, 1, 0), .4)), ball((0, 0, -tail), (tip * .6, .22, tip * .6))], .05, .06)
	p.each('gold', [ball((0, -.3, 0), .3)], .06)
	return p


# ------------------------------------------------------------------ Häuser
def house(seed, w, h, roof, light=.6, tower_=False):
	"""Giebelhaus mit Fenstern, Schornstein und Schnee. Grundlinie z = 0."""
	p = Prop(seed, rim='4a86c0', height=h + roof)
	wall = ['stone', 'dark', 'plaster', 'plaster2'][seed % 4]
	p.each(wall, [box((0, 3, h / 2), (w, 3, h / 2), bevel=.12)], .2)
	if wall.startswith('plaster'):
		q = [box((s * (w - .3), -.1, h / 2), (.3, .22, h / 2), bevel=.05) for s in (-1, 1)]
		q += [box((0, -.1, z), (w, .22, .26), bevel=.05) for z in np.arange(3.4, h + .1, 3.4)]
		q += [tube([(s * (w - .4), -.05, h - 3.2), (s * w * .42, -.05, h - .2)], .22) for s in (-1, 1)]
		p.each('wood', q, .13)
	n = max(1, int(w / 1.55))
	for j, z in enumerate(np.arange(1.0, h - 2.2, 3.4)):
		for i in range(n):
			x = (i - (n - 1) / 2) * (2 * w / n) * .92
			on = p.rng.random() < light
			p.each('pale' if not wall.startswith('pl') else 'wood', [box((x, -.12, z + .85), (.68, .16, 1.05), bevel=.05)], .11)
			p.each('lamp' if on else 'pane', [box((x, -.3, z + .85), (.5, .1, .86), bevel=.03)], .08)
			p.each('void', [box((x, -.42, z + .85), (.055, .06, .86), bevel=.02), box((x, -.42, z + 1.05), (.5, .06, .055), bevel=.02)], .05)
			p.snow(x, -.35, z - .15, .7, .3, .2)
	kind = seed % 3
	if tower_:
		p.fuse('slate', [cyl((0, 3, h), (0, 3, h + roof), w * 1.3, .08, .03, 4 if seed % 2 else 8)], 0, .2)
		p.fuse('gold', [cyl((0, 3, h + roof - .4), (0, 3, h + roof + 2), .13, .05), ball((0, 3, h + roof), .35)], .04, .08)
	elif kind != 2:
		p.fuse('slate', [gable(0, 3, h, w + .7, roof, 3.6)], 0, .2)
		p.fuse(wall, [gable(0, -.55, h, w - .35, roof - .75, .25)], 0, .16)
		p.fuse('snow', [tube([(-w - .8, -.6, h - .05), (0, -.6, h + roof + .12), (w + .8, -.6, h - .05)], [.3, .42, .3])], 0, .12)
		p.each('lamp' if p.rng.random() < light else 'pane', [arch(0, h + roof * .18, .5, .8, -.85, .1)], .08)
	else:
		# Traufseite: Dachfläche mit Gaube
		p.fuse('slate', [box((0, 3, h + roof * .38), (w + .5, 3.4, roof * .38), bevel=.1, taper=-.16)], 0, .2)
		for s in (-1, 1):
			x = s * w * .45
			p.fuse(wall, [box((x, -.6, h + 1.1), (.85, .8, 1.1), bevel=.08)], 0, .13)
			p.fuse('slate', [gable(x, -.7, h + 2.1, 1.25, 1.5, 1.0)], 0, .12)
			p.each('lamp' if p.rng.random() < light else 'pane', [box((x, -1.45, h + 1.15), (.45, .08, .7), bevel=.03)], .08)
			p.fuse('snow', [tube([(x - 1.35, -1.7, h + 2.1), (x, -1.7, h + 3.7), (x + 1.35, -1.7, h + 2.1)], [.16, .24, .16])], 0, .09)
		p.snow(0, .3, h + roof * .76, w * .85, 1.2, .5, 7)
	if not tower_:
		x = w * p.u(.4, .62) * (1 if seed % 2 else -1)
		p.each('brick', [box((x, 3.5, h + roof * .72), (.65, .65, roof * .5), bevel=.08), box((x, 3.5, h + roof * 1.24), (.85, .85, .18), bevel=.05)], .14)
		p.snow(x, 3.4, h + roof * 1.24 + .2, .75, .7, .3)
	return p


def nave():
	"""Domschiff mit Rosenfenster und Strebebögen, steht hinter dem Turm."""
	p = Prop(31, rim='4a86c0', height=26)
	p.wall(-15, 15, 3, 3, lambda x: 11.5, 'stone', 1.7, 3.2, alt='dark')
	p.each('pale', [box((0, 3.6, 11.6), (15.4, 1.6, .35), bevel=.1)], .19)
	for i in range(5):
		x = -12 + i * 6
		window(p, x, 2.0, 1.35, 5.2, 2.8, 'lamp', 1)
		p.each('stone', [box((x + 3, 2.2, 6), (.6, 1.0, 6.2), bevel=.12)], .16)
		pinnacle(p, x + 3, 1.6, 12.0, .5, 3.6)
	p.fuse('slate', [box((0, 5, 15.6), (15.2, 3.6, 3.9), bevel=.1, taper=-.05)], 0, .2)
	for x, r in ((-11, 3), (-3, 4), (7.5, 5)):
		p.snow(x, 1.7, 12.0, r * .7, .6, .35)
		p.snow(x, 2.8, 19.4, r, 1.2, .5)
	return p


# ------------------------------------------------------------------ Vordergrund
def ledge():
	"""Dachbrüstung des Glockenturms im Vordergrund. Oberkante z = 0."""
	p = Prop(44, rim='58b8e0', height=8)
	p.wall(-14.4, 17, .3, 4, lambda x: -1.0, 'dark', 1.6, 3.4, z0=-9, alt='stone')
	for i in range(8):
		x = -13.2 + i * 4.06
		p.each('stone', [box((x, 0, -.55), (1.98, 2.3, .5), (0, p.u(-.5, .5), p.u(-.6, .6)), .18)], .15)
		p.each('stone', [box((x + 2, -.6, -2.0), (.42, .9, .95), bevel=.15)], .14)
	for x, r in ((-6.6, 1.8), (4.6, 2.8), (8.5, 1.5), (13.8, 3.0)):
		p.snow(x, .3, -.1, r, 1.4, .42, 7)
		p.snow(x + .6, -1.9, -.12, r * .8, .5, .34, 6)
	p.ivy([(-9, -.3, -1.2), (-7.6, -.3, -3.4), (-8.4, -.3, -6), (-7, -.3, -8.4)], 60, spread=1.0, size=.4)
	p.ivy([(8.2, -.3, -1.2), (9.4, -.3, -2.8), (8.8, -.3, -5), (10, -.3, -7.4)], 54, spread=.9, size=.38)
	# Eckpfeiler für den Wasserspeier
	p.wall(-15.4, -10.2, -2.2, 6, lambda x: -1.0, 'stone', 1.6, 2.6, z0=-9)
	p.each('pale', [box((-12.8, .6, -.45), (3.2, 3.4, .5), bevel=.15)], .15)
	return p


# ------------------------------------------------------------------ Bild
def extra(p):
	"""Farben nur für das Titelbild."""
	import kit
	kit.MATS.update({
		'slate': ('0a0d1e 1a2440 2c3c5e 465c80 7490ae b4cce0', .5, .4, 1.0, .5, 0),
		'plaster': ('1c1424 423040 6c5258 94786e bc9f8a e0c8ac', .3, .4, 1.1, 0, 0),
		'plaster2': ('14162a 2c3450 4a5674 6e7c94 98a6b4 c8d4d8', .3, .4, 1.1, 0, 0),
		'brick': ('1c0c18 44202a 6c3438 94504a b87a68 dcb098', .6, .4, 1.1, 0, 0),
		'pane': ('0c1024 141c38 20304e 34506c 5c84a0 a0d0e0', 0, .3, .8, 1.2, 0),
		'moon': ('c8a868 ecd08c fae8b4 fff4d0 fffbe8 ffffff', 0, 1, .55, 0, .9),
		'wine': ('3a0814 6a0e20 9c1a2a c02c34 d84a44 ffa088', 0, .3, .5, 0, 0),
		'ink': ('05040c 0a0914 14121f 24213a 4a4668 9a98b8', 0, .3, .4, 1.2, 0),
	})


def shot(make, args, scale, half, top, bottom):
	return make(*args).image(scale, half, top, bottom)


HOUSES = [((1, 4.2, 10, 6), {}), ((2, 5.2, 9, 5), {}), ((3, 3.6, 13, 6.4), {}), ((4, 4.6, 12, 6.6), {}), ((5, 6.0, 8, 6), {}), ((6, 3.4, 11, 7), {}), ((7, 2.6, 19, 13, .4, True), {}), ((8, 2.2, 15, 10, .4, True), {}), ((9, 4.0, 14, 7), {}), ((11, 4.4, 10.5, 5.6), {})]


def one_house(i):
	extra(None)
	a = HOUSES[i][0]
	return house(*a).image(11, 105, 395, 12)


def over(dst, src, x, y):
	"""src mittig bei x auf dst legen, y = Oberkante (Bildpunkte)."""
	h, w = src.shape[:2]
	x0 = int(x - w / 2)
	a, b = max(0, x0), min(dst.shape[1], x0 + w)
	c, d = max(0, y), min(dst.shape[0], y + h)
	if a >= b or c >= d:
		return
	s = src[c - y:d - y, a - x0:b - x0].astype(np.float32) / 255
	t = dst[c:d, a:b]
	sa, ta = s[..., 3:], t[..., 3:]
	oa = sa + ta * (1 - sa)
	t[..., :3] = (s[..., :3] * sa + t[..., :3] * ta * (1 - sa)) / np.maximum(oa, 1e-4)
	t[..., 3:] = oa


def grade(img, haze, amount, base, dark=1.0):
	"""Ebene in die Ferne rücken: Schatten zur Dunstfarbe, Fenster bleiben hell. base = Dunst am unteren Rand."""
	c = img[..., :3]
	l = c.max(-1, keepdims=True)
	warm = np.clip((c[..., :1] - c[..., 2:]) * 2.2 - .35, 0, 1) * np.clip((l - .72) * 5, 0, 1)
	y = np.linspace(0, 1, img.shape[0])[:, None, None]
	k = np.clip(amount + base * y ** 2, 0, 1) * (1 - .55 * warm)
	img[..., :3] = c * dark * (1 - k) + np.array(haze) * k + c * (1 - dark) * warm * (1 - k)


def strip(tiles, width, height, order, size, seed):
	"""Häuserzeile. order = Nummern der Häuser, size = Maßstab."""
	rng = np.random.default_rng(seed)
	img = np.zeros((height * S, width * S, 4), np.float32)
	x = -20.0
	i = 0
	jobs = []
	while x < width + 60:
		k = order[i % len(order)]
		w = HOUSES[k][0][1] * 11 * size
		jobs.append((x + w, k, rng.uniform(-14, 26) * size))
		x += 2 * w * rng.uniform(.84, .97)
		i += 1
	for x, k, dy in sorted(jobs, key=lambda j: (j[0] * 7919) % 13):
		t = tiles[k]
		if rng.random() < .5:
			t = t[:, ::-1]
		if size != 1:
			t = cv2.resize(t, None, fx=size, fy=size, interpolation=cv2.INTER_AREA)
		over(img, t, x * S, int(height * S - t.shape[0] + dy * S + 24 * size))
	return img


def noise2(h, w, cell, seed):
	rng = np.random.default_rng(seed)
	out = np.zeros((h, w), np.float32)
	amp = 1.0
	for o in range(5):
		cy, cx = cell[1] / 2 ** o, cell[0] / 2 ** o
		g = rng.random((int(h / cy) + 4, int(w / cx) + 4)).astype(np.float32)
		big = cv2.resize(g, (int(g.shape[1] * cx), int(g.shape[0] * cy)), interpolation=cv2.INTER_CUBIC)
		out += big[int(cy):int(cy) + h, int(cx):int(cx) + w] * amp
		amp *= .5
	return (out - out.min()) / (out.max() - out.min())


def sky():
	"""Nachthimmel in Farbstufen mit Wolkenbänken, Sternen und dem Schein der Uhr."""
	w, h = 1360 * S, 760 * S
	y, x = np.mgrid[0:h, 0:w].astype(np.float32)
	u, v = x / w, y / h
	stops = [(0, '0b0a1e'), (.3, '161538'), (.55, '26285a'), (.78, '3c4a7c'), (1, '5a7a9c')]
	at = [s[0] for s in stops]
	cols = np.array([forge.rgb(s[1]) for s in stops])
	img = np.dstack([np.interp(v, at, cols[:, i]) for i in range(3)]).astype(np.float32)
	d = np.hypot((x - 900 * S) / (520 * S), (y - 290 * S) / (470 * S))
	glow = np.clip(1 - d, 0, 1)
	img += np.dstack([glow ** 1.6 * c for c in (.30, .27, .22)])
	rng = np.random.default_rng(5)
	for _ in range(230):
		sx, sy = rng.integers(8, w - 8), int(rng.random() ** 1.5 * h * .55)
		r = rng.choice([1, 1, 1, 2, 3])
		b = rng.uniform(.35, .95)
		cv2.circle(img, (int(sx), sy + 4), int(r), (float(.75 * b + .2), float(.85 * b + .15), float(b)), -1, cv2.LINE_AA)
	n = noise2(h, w, (900, 250), 11)
	for lvl, col, a in ((.47, '1c1d44', .55), (.55, '2c3060', .6), (.63, '46507e', .6), (.71, '7283a4', .55)):
		edge = n + (.10 * (v - .45))
		m = np.clip((edge - lvl) * 95, 0, 1)
		c = np.array(forge.rgb(col), np.float32) + np.dstack([glow * k for k in (.26, .2, .1)])
		k = (m * a * np.clip(1.15 - v * .4, 0, 1))[..., None]
		img = img * (1 - k) + c * k
	# Tuschekante an den Wolken
	e = np.abs(n + .10 * (v - .45) - .55) < .0011
	img[e] *= .72
	return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def job(name):
	extra(None)
	if name == 'sky':
		OUT.mkdir(parents=True, exist_ok=True)
		Image.fromarray(sky()).save(OUT / 'sky.webp', quality=92, method=5)
	elif name == 'tower':
		save(tower().image(17, 185, 360, 380), name)
	elif name == 'hand_hour':
		save(hand(3.5, 1.1, .2, .62).image(17, 24, 80, 40), name)
	elif name == 'hand_minute':
		save(hand(5.1, 1.5, .15, .45).image(17, 24, 108, 46), name)
	elif name == 'nave':
		img = nave().image(13, 215, 340, 8).astype(np.float32) / 255
		grade(img, forge.rgb('2e3a68'), .18, .30, .8)
		save((img * 255).astype(np.uint8), name)
	elif name == 'ledge':
		save(ledge().image(28, 500, 44, 190), name)
	elif name == 'gargoyle':
		save(gargoyle().image(8.6, 115, 275, 16, 24), name)
	return name


def city(tiles):
	far = strip(tiles, 1360, 330, [6, 0, 3, 5, 7, 2, 8, 1, 6, 9], .46, 3)
	grade(far, forge.rgb('3e4c80'), .60, .35, .8)
	mid = strip(tiles, 1360, 340, [2, 4, 5, 9, 7, 3, 1, 8, 0], .74, 8)
	grade(mid, forge.rgb('2c3668'), .30, .45, .74)
	near = strip(tiles, 1360, 360, [1, 8, 4, 0, 3, 9, 5, 2], 1.0, 21)
	grade(near, forge.rgb('141a3c'), .22, .35, .62)
	for n, i in (('city_far', far), ('city_mid', mid), ('city_near', near)):
		save((np.clip(i, 0, 1) * 255).astype(np.uint8), n)
		print(n, flush=True)


if __name__ == '__main__':
	names = ['tower', 'nave', 'ledge', 'gargoyle', 'sky', 'hand_hour', 'hand_minute', 'city']
	wanted = [n for n in names if not sys.argv[1:] or n in sys.argv[1:]]
	with Pool(4) as pool:
		tiles = pool.map_async(one_house, range(len(HOUSES)), 1) if 'city' in wanted else None
		for done in pool.imap_unordered(job, [n for n in wanted if n != 'city'], 1):
			print(done, flush=True)
		if tiles:
			city(tiles.get())
