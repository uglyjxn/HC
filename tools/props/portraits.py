"""Brustbilder der Sprecher für die Begegnungen (ui/encounter_talk.gd).

python tools/props/portraits.py [name ...]     schreibt assets/portraits/<name>.png
Gleiche Schmiede wie Gegner und Requisiten, nur mit fast waagerechter Kamera.
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

import kit
from kit import *
import forge

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets' / 'portraits'
kit.MATS.update({
	'coal': ('06060f 10101e 1f2034 34364f 565a78 9298b8', .4, .5, .9, .5, 0),
	'cloak': ('061c26 0f3c48 1a6470 2a8a8e 5cb8b0 b0e8d8', .4, .5, 1.0, 0, 0),
	'scarf': ('24040e 640c1c b01624 e4303a ff7060 ffc0a0', .4, .5, 1.0, 0, 0),
	'skin': ('6e4444 b47a62 d49a74 ecbc90 f8d4a8 fff0d4', .15, .7, .6, 0, 0),
	'ashen': ('241a36 5e4e70 a090a8 dccfd4 fff4ec ffffff', .15, .7, .6, 0, 0),
	'gaze': ('b8a890 e8dcc0 fff6e0 ffffff ffffff ffffff', 0, 1, .2, 0, .6),
	'glare': ('d00828 ff1c3c ff4c5a ff9a90 ffffff ffffff', 0, 1, .5, 0, 1.0),
	'wig': ('3a3450 716a8a aca6b8 dcd8dc f8f4f0 ffffff', .2, .5, .7, 0, 0),
})
R = .1


def flat(k=.17):
	"""Kamera auf Augenhöhe statt 40 Grad von oben."""
	forge.GROUND, forge.UP = k, math.sqrt(1 - k * k)
	forge.VIEW = V(0, -forge.UP, k).astype(np.float32)


def shoulders(p, mat, w=6.4, z=6.4, depth=2.6):
	p.fuse(mat, [tube([(-w, .6, z - .9), (-w * .5, .2, z + .5), (w * .5, .2, z + .5), (w, .6, z - .9)], [2.0, 2.3, 2.3, 2.0]), cyl((0, .3, -6), (0, .3, z + .4), w * .86, w * .74, .8, flat=depth / w * 1.5)], 1.6, .15)
	for s in (-1, 1):
		p.fuse(mat, [tube([(s * w, .6, z - .8), (s * (w + 1.5), .3, z - 5.5), (s * (w + 1.2), -1.2, -6)], [2.0, 1.75, 1.7])], .3, .14)


def elias():
	p = Prop(71, rim='5ad0c0', height=19)
	shoulders(p, 'cloak', 6.2, 5.6)
	p.fuse('wig', [box((0, -2.6, 2.6), (2.7, 1.2, 4), bevel=.8)], 0, R)
	p.fuse('coal', [box((0, -2.9, -3.4), (3.0, 1.3, 5.0), bevel=.6), box((0, -4.2, 2.2), (1.5, 1.2, 1.5), (0, 45, 0), .1).cut()], 0, R)
	p.each('gold', [ball((-.35, -4.25, -.6 - i * 2.0), .34) for i in range(3)], .07)
	for s in (-1, 1):		# Mantelrevers mit Goldkante
		a = [(s * 2.6, -2.9, 6.6), (s * 4.0, -3.5, 1.6), (s * 3.4, -3.6, -5)]
		p.fuse('cloak', [tube(a, [1.3, 1.5, 1.4], ((0, 1, 0), .4))], 0, R)
		p.each('gold', [tube([(x - s * 1.1, y - .45, z) for x, y, z in a], .17)], .07)
		p.fuse('coal', [ball((s * 6.4, .2, 6.2), (2.5, 2.4, 1.6))], 0, .12)
		p.each('gold', [ring((s * 6.4, .1, 5.7), (s * .3, 0, 1), 2.4, .2)], .08)
	p.each('plank', [tube([(-5.8, -2.4, 5.4), (0, -4.5, .2), (4.2, -4.0, -5)], .6, ((0, 1, 0), .5))], R)
	# Kopf im Schatten der Krempe
	z = 11.6
	p.fuse('skin', [ball((0, -.2, z), (2.35, 2.5, 2.8)), spike((0, -2.4, z + .5), (0, -3.5, z - .5), .6), cyl((0, 0, 6), (0, 0, z - 1), 1.4)], .5, R)
	p.fuse('coal', [tube([(s * .4, -2.66, z + .52), (s * 1.8, -2.25, z + .82)], [.26, .2]) for s in (-1, 1)], 0, .06)
	for s in (-1, 1):
		p.each('gaze', [ball((s * 1.05, -2.4, z + .25), (.6, .34, .2), (0, s * -10, 0))], .05)
		p.each('cloak', [ball((s * 1.0, -2.74, z + .25), (.23, .12, .21))], .04)
	p.fuse('coal', [tube([(s * 2.3, -.6, z + 1.6), (s * 2.55, -.3, z - .8)], [.7, .35]) for s in (-1, 1)] + [ball((0, 1, z + .6), (2.6, 2.3, 2.6))], .2, R)
	# Schal über Mund und Hals
	p.fuse('scarf', [ball((0, -.5, z - 1.9), (2.65, 2.85, 1.5)), ring((0, -.1, z - 3.6), (0, -.12, 1), 2.7, 1.15), ring((0, 0, z - 4.7), (.1, -.1, 1), 3.2, 1.0)], .35, R)
	p.fuse('scarf', [tube([(2.6, -2.2, z - 4.2), (5.2, -1.2, z - 3.0), (8.6, .4, z - 3.6), (11.6, 1, z - 1.6)], [1.1, 1.3, 1.35, .5], ((0, 1, 0), .35))], 0, R)
	p.fuse('scarf', [tube([(2.0, -3.0, z - 4.9), (2.9, -4.4, z - 8), (2.3, -4.7, z - 12)], [.95, 1.2, .8], ((0, 1, 0), .35))], 0, R)
	# Hut
	brim = lambda u, v: (math.cos(TAU * u) * (2.2 + 4.0 * v), math.sin(TAU * u) * (2.2 + 2.6 * v) - .2, z + 2.0 + .95 * v * v * abs(math.cos(TAU * u)) ** 2 * 1.6 - .55 * v * (math.sin(TAU * u) < 0) * abs(math.sin(TAU * u)))
	p.sheet('coal', brim, 90, 12)
	p.each('coal', [tube([brim(u, 1) for u in np.linspace(0, 1, 61)], .22)], .08)
	p.fuse('coal', [cyl((0, 0, z + 1.8), (0, .2, z + 5.4), 2.75, 2.2, .7), ball((0, -.6, z + 5.9), (.7, 2.4, .8)).cut()], .3, R)
	p.fuse('scarf', [cyl((0, 0, z + 2.1), (0, .02, z + 2.95), 2.86, 2.78, .15)], 0, .08)
	p.each('gold', [ball((-1.7, -2.4, z + 2.55), (.5, .3, .5))], .06)
	p.fuse('scarf', [tube([(-2.1, -1.8, z + 2.6), (-3.6, -1.2, z + 5.2), (-3.3, -.2, z + 8.2), (-1.9, .4, z + 9.6)], [.2, .75, .7, .06], ((0, 1, 0), .3))], 0, .08)
	return p, dict(yaw=12, z=7.6)


def kutscher():
	p = Prop(72, rim='ff9a4a', height=22)
	shoulders(p, 'coal', 6.6, 5.4)
	# Schulterkragen in drei Lagen
	for i, (r, h) in enumerate(((8.4, 1.2), (7.0, 3.0), (5.4, 4.8))):
		def cape(u, v, r=r, h=h):
			a = TAU * u
			q = 2.6 + (r - 2.6) * v ** .75
			return (math.cos(a) * q, math.sin(a) * q * .62 - .1 - .1 * (3 - i), 8.2 - (8.2 - h) * v ** 1.7 + .22 * math.sin(a * 9) * v)
		p.sheet('coal', cape, 80, 16)
		p.each('gold', [tube([cape(u, 1) for u in np.linspace(.5, 1, 41)], .14)], .07)
	p.each('gold', [ball((s * .95, -4.4 - .1 * i, 3.6 - i * 2.4), .38) for i in range(4) for s in (-1, 1)], .07)
	# Halstuch, hochgeschlagener Kragen
	p.fuse('cream', [ball((0, -2.0, 8.0), (1.7, 1.3, 1.6)), spike((0, -2.9, 8), (0, -3.9, 4.6), 1.2, flat=((0, 1, 0), .5))], .3, R)
	p.each('apple', [ball((0, -3.35, 7.9), (.5, .35, .6))], .06)
	collar = lambda u, v: (math.sin((u - .5) * 4.6) * (2.7 + 1.1 * v), .4 + math.cos((u - .5) * 4.6) * (2.3 + .8 * v), 7.2 + 4.2 * v - 1.0 * v * math.cos((u - .5) * 6.2))
	p.sheet('coal', collar, 60, 12)
	z = 12.4
	# Kein Gesicht: nur Dunkelheit, ein Haarkranz und Manieren
	p.fuse('void', [ball((0, -.3, z), (2.3, 2.4, 2.9))], 0, R)
	p.fuse('wig', [tube([(s * 2.25, -.7, z + 1.4), (s * 2.7, -.8, z - .6), (s * 2.3, -1.4, z - 2.4)], [.65, .85, .25]) for s in (-1, 1)], .1, R)
	# Zylinder
	brim = lambda u, v: (math.cos(TAU * u) * (2.3 + 2.0 * v), math.sin(TAU * u) * (2.3 + 1.5 * v) - .2, z + 1.8 + .75 * v * v * math.cos(TAU * u) ** 2)
	p.sheet('coal', brim, 80, 8)
	p.each('coal', [tube([brim(u, 1) for u in np.linspace(0, 1, 61)], .2)], .07)
	p.fuse('coal', [cyl((0, 0, z + 1.6), (0, .3, z + 8.6), 2.6, 3.0, .25)], 0, R)
	p.fuse('red', [cyl((0, 0, z + 2.0), (0, .06, z + 3.3), 2.72, 2.78, .1)], 0, .08)
	p.each('gold', [box((.9, -2.75, z + 2.7), (.62, .12, .5), bevel=.1)], .06)
	# Behandschuhte Hand am Hutrand
	w = V(6.3, -3.4, z + 1.2)
	p.fuse('coal', [tube([(8.2, -.6, 3), (9.4, -2.6, 6.6), w + V(1.2, .2, -1.8)], [1.9, 1.6, 1.15])], .2, R)
	p.each('gold', [ring(w + V(.9, .1, -1.4), (-.5, -.1, 1), 1.12, .16)], .07)
	p.fuse('cream', [ball(w, (1.0, .65, 1.15), (0, -28, 0))] + [tube([w + V(-.2 + .1 * i, -.25 + .1 * i, .5 - .42 * i), w + V(-1.4, -.35 + .1 * i, 1.0 - .45 * i), w + V(-2.3, .1 + .1 * i, .95 - .42 * i)], [.38, .34, .26]) for i in range(4)] + [tube([w + V(-.3, -.5, -.6), w + V(-1.5, -.8, -.1)], [.4, .28])], .1, .07)
	# Kutschlaterne
	p.each('iron', [tube([(-8.6, -2.6, -6), (-8.6, -2.6, 2.4)], .32)], .09)
	p.lantern(-8.6, -2.6, 2.4, 1.25, 'lamp', 'gold')
	return p, dict(yaw=-10, z=9.2)


def engel():
	p = Prop(73, rim='5ce0e8', height=20)
	p.fuse('statue', [tube([(-4.4, .5, 4.4), (-2, .1, 6), (2, .1, 6), (4.4, .5, 4.4)], [1.5, 1.7, 1.7, 1.5]), cyl((0, .3, -6), (0, .3, 5.6), 4.6, 3.7, .8, flat=.7), cyl((0, 0, 6), (0, -.4, 9.6), 1.25, 1.1)], 1.2, .13)
	for i in range(7):		# Gewandfalten
		x = -3 + i
		p.each('statue', [tube([(x * .55, -2.7, 5.0 - abs(x) * .2), (x * .95, -3.2, .4), (x * 1.25, -3.3, -6)], [.22, .42, .55])], R)
	z = 11.6
	p.fuse('statue', [ball((0, -.9, z), (2.1, 2.2, 2.6)), ball((0, -1.8, z - 1.6), (1.2, 1.2, 1.0)), spike((0, -2.9, z + .7), (0, -3.75, z - .55), .5), tube([(-.62, -2.75, z - 1.35), (0, -2.98, z - 1.25), (.62, -2.75, z - 1.35)], .22), ball((.95, -3.15, z + .25), (.62, .4, .42)).cut(), ball((-.95, -3.15, z + .25), (.62, .4, .42)).cut()], .35, .08)
	p.each('statue', [ball((s * .92, -2.62, z + .12), (.6, .4, .36)) for s in (-1, 1)], .05)
	p.each('dark', [tube([(s * .38, -3.02, z - .02), (s * .9, -3.08, z - .16), (s * 1.45, -2.75, z - .02)], .08) for s in (-1, 1)], .04)
	p.fuse('statue', [tube([(s * .35, -3.0, z + .95), (s * 1.0, -2.95, z + 1.15), (s * 1.75, -2.4, z + .85)], .16) for s in (-1, 1)], .1, .05)
	hs = [ball((0, .1, z + .7), (2.5, 2.5, 2.5)), ball((0, -2.7, z - .4), (1.9, 1.7, 2.5)).cut()]
	for s in (-1, 1):
		for i in range(5):
			hs.append(tube([(s * .2, -2.0 + i * .5, z + 3.0), (s * (1.7 + .2 * i), -2.3 + i * .7, z + 2.0), (s * (2.4 + .12 * i), -1.7 + i * .7, z - .6), (s * (2.1 + .3 * i), -1.4 + i * .6, z - 3.4 - .3 * i)], [.4, .55, .6, .25]))
	p.fuse('statue', hs, .12, R)
	# Tränen aus warmem Wasser
	for s in (-1, 1):
		p.fuse('water', [tube([(s * .95, -3.05, z - .2), (s * 1.12, -2.98, z - 1.2), (s * .95, -2.75, z - 2.4), (s * .8, -2.5, z - 3.2)], [.14, .2, .22, .28]), ball((s * .8, -2.6, z - 3.5), (.32, .3, .45))], .1, .05)
	p.each('gold', [ring((0, .5, z + 4.6), (0, -.3, 1), 2.7, .24)], .08)
	# Hände, die das Wasser auffangen
	for s in (-1, 1):
		p.fuse('statue', [tube([(s * 5.2, .4, 4.2), (s * 5.4, -2.6, .2), (s * 1.9, -5.0, 1.2)], [1.4, 1.2, .8]), ball((s * 1.2, -5.4, 1.5), (1.1, .9, .5), (0, s * 20, 0))] + [tube([(s * (1.6 - .5 * i), -5.8, 1.5), (s * (1.2 - .45 * i), -6.6, 2.0), (s * (.9 - .4 * i), -6.8, 2.7)], [.3, .27, .16]) for i in range(4)], .15, .09)
	p.fuse('water', [ball((0, -5.6, 1.95), (1.5, 1.0, .35))] + [tube([(x, -6.3, 1.7), (x * 1.2, -6.8, 0), (x * 1.25, -6.8, -5.5)], [.2, .26, .3]) for x in (-.7, .1, .9)], .2, .08)
	for s in (-1, 1):
		k = V(s * 2.6, 2.2, 5.2)
		for n, long, r, y0 in ((10, 13.0, 1.15, 1.4), (8, 7.4, 1.15, .7)):
			for i in range(n):
				q = i / (n - 1)
				a = math.radians(76 - q * 120)
				L = long * (1 - .35 * q ** 1.5)
				e = k + V(s * (1.4 + math.cos(a) * L * .62), y0, math.sin(a) * L + 1.8 * (1 - q))
				m = k + (e - k) * .55 + V(s * 1.0 * (1 - q), y0 - 1.1, .6)
				p.each('pale', [tube([k, m, e], [.6, r, .35], ((0, 1, 0), .35))], .13)
	p.snow(0, .3, z + 3.0, 1.5, 1.4, .5)
	p.snow(-4.8, .2, 6.0, 1.3, 1.1, .5)
	return p, dict(yaw=-14, z=8.2)


def judge(p, x, y, z, s, yaw, eye='ghost', tilt=0):
	"""Schädel mit Richterperücke."""
	Q = euler(0, tilt, yaw)
	w = lambda *a: V(x, y, z) + Q @ (V(a) * s)
	p.fuse('bone', [ball(w(0, 0, 1.45), 1.2 * s), ball(w(0, -.55, .55), (.82 * s, .72 * s, .62 * s)), ball(w(.46, -1.02, 1.2), .4 * s).cut(), ball(w(-.46, -1.02, 1.2), .4 * s).cut(), spike(w(0, -1.4, 1.0), w(0, -1.1, .5), .2 * s).cut()], .22 * s, .07 * s)
	p.fuse('bone', [ball(w(0, -.5, -.15), (.7 * s, .62 * s, .42 * s)), tube([w(-.85, .1, .5), w(-.62, -.4, -.1)], .2 * s), tube([w(.85, .1, .5), w(.62, -.4, -.1)], .2 * s)], .15 * s, .07 * s)
	p.each('void', [box(w(0, -1.14, .14), (.56 * s, .1 * s, .06 * s), (0, tilt, yaw), .02), ball(w(0, -.35, 1.15), (.8 * s, .55 * s, .45 * s))], .06 * s)
	p.each('bone', [box(w(i * .2, -1.2, .27 - .26 * j), (.085 * s, .07 * s, .11 * s), (0, tilt, yaw), .03) for i in range(-2, 3) for j in (0, 1)], .035 * s)
	p.each(eye, [ball(w(q * .46, -.86, 1.2), .17 * s) for q in (-1, 1)], .04 * s)
	hs = [ball(w(0, .25, 1.75), (1.42 * s, 1.35 * s, 1.15 * s)), ball(w(0, -1.2, 1.2), (1.05 * s, .9 * s, 1.0 * s)).cut()]
	p.fuse('wig', hs, 0, .08 * s)
	for q in (-1, 1):		# Lockenrollen
		for i in range(6):
			c = w(q * (1.38 + .1 * (i > 2)), -.25 - .06 * i, 1.75 - i * .56)
			ax = Q @ V(1, .15 * q, 0)
			p.each('wig', [cyl(c - ax * .42 * s, c + ax * .42 * s, .33 * s, None, .1)], .06 * s)
	p.each('wig', [tube([w(-1.0 + .4 * i, -.72 + .1 * abs(i - 2.5), 2.35 + .22 * math.sin(i * .63)), w(-1.0 + .4 * i, .4, 2.95)], .27 * s) for i in range(6)], .06 * s)


def schaedel():
	p = Prop(74, rim='58e0b0', height=20)
	p.fuse('wood', [box((0, 0, -3.4), (10.4, 4.2, 2.6), bevel=.3)], 0, .14)
	p.each('plank', [box((0, -.4, -.5), (11.2, 4.8, .55), bevel=.25), box((0, -4.3, -3.6), (3.4, .3, 1.8), bevel=.15), box((-6.8, -4.3, -3.6), (2.4, .3, 1.8), bevel=.15), box((6.8, -4.3, -3.6), (2.4, .3, 1.8), bevel=.15)], .12)
	p.rose((0, -4.75, -3.6), 1.45, t=.14)
	p.fuse('wood', [box((0, 2.2, 2.2), (3.6, 2.2, 2.4), bevel=.3)], 0, .13)
	p.each('gold', [box((0, -.1, 4.3), (3.5, .15, .18))], .07)
	for x, y, z in ((0, 1.6, 5.0), (-6.6, 0, .6), (6.6, 0, .6)):
		p.fuse('red', [box((x, y, z), (2.7, 2.3, .55), bevel=.5)], 0, R)
		p.each('gold', [ball((x + s * 2.6, y - 2.1, z), .4) for s in (-1, 1)], .07)
	judge(p, 0, 1.4, 6.0, 2.35, 0)
	judge(p, -6.6, -.2, 1.5, 1.95, 16, tilt=-5)
	judge(p, 6.6, -.2, 1.5, 1.95, -18, tilt=7)
	# Barett des Vorsitzenden
	p.each('red', [box((0, 1.9, 13.1), (2.3, 2.0, .32), (4, 5, 0), .12), cyl((0, 1.9, 12.0), (0, 1.9, 13.1), 1.7, 1.8)], .09)
	p.each('gold', [tube([(0, 1.6, 13.5), (2.4, -.1, 13.3), (2.7, -.4, 11.4)], .1), cyl((2.7, -.4, 11.5), (2.7, -.4, 10.4), .22, .4)], .06)
	# Richterhammer und Siegelbrief
	p.each('wood', [cyl((-1.8, -3.6, .9), (.6, -3.9, .9), .75, None, .12), tube([(-.5, -3.7, .9), (2.9, -4.6, .3)], .22)], .08)
	p.each('gold', [cyl((-1.3, -3.66, .9), (-1.0, -3.7, .9), .82), cyl((-.2, -3.8, .9), (.1, -3.84, .9), .82)], .07)
	p.candle(-10.0, -2.2, .1, 3.6, .55, 'ghost')
	p.candle(10.0, -2.2, .1, 2.6, .55, 'ghost')
	return p, dict(yaw=0, z=5.4)


def brunnen():
	p = Prop(75, rim='c04060', height=22)
	for row in range(5):
		n = 14
		for i in range(n):
			a = TAU * (i + .5 * (row % 2)) / n
			p.each('dark' if (i * 7 + row * 5) % 6 == 0 else 'stone', [box((math.cos(a) * 7.2, math.sin(a) * 5.2, -5 + row * 1.9), (1.5, 1.1, .88), (0, 0, math.degrees(math.atan2(math.sin(a) * 7.2, math.cos(a) * 5.2)) + 90), .3)], .14)
	rim = [(math.cos(a) * 7.5, math.sin(a) * 5.4, 4.2) for a in np.linspace(0, TAU, 49)]
	p.each('pale', [tube(rim, 1.0, ((0, 0, 1), .75))], .14)
	p.each('void', [cyl((0, 0, 3.0), (0, 0, 4.3), 6.6, None, .1, flat=.72)], .15)
	# Es schaut heraus
	p.fuse('void', [ball((0, .4, 5.0), (4.2, 2.8, 4.4)), ball((0, .2, 9.2), (3.0, 2.4, 2.6))], 1.2, .14)
	p.each('glare', [ball((s * 1.15, -2.0, 9.3), (.75, .3, .34), (0, s * 16, 0)) for s in (-1, 1)] + [ball((s * 1.7, -1.9, 10.6), (.3, .2, .18), (0, s * 20, 0)) for s in (-1, 1)], .05)
	p.fuse('glare', [tube([(-1.6, -2.25, 7.75), (-.7, -2.5, 7.3), (.7, -2.5, 7.3), (1.6, -2.25, 7.75)], [.05, .13, .13, .05])], .05, .04)
	for s in (-1, 1):		# lange Finger auf dem Rand
		for i in range(4):
			x = s * (3.0 + i * .95)
			p.fuse('coal', [tube([(x * .85, -2.4, 5.2), (x, -4.6, 6.0), (x * 1.03, -5.9 + .16 * i, 4.9), (x * 1.04, -6.0 + .16 * i, 3.4)], [.42, .38, .3, .06])], .1, .07)
	for s in (-1, 1):
		p.each('wood', [box((s * 7.6, .6, 9), (.62, .7, 7), bevel=.15)], R)
	p.each('wood', [tube([(-8.6, .6, 14.2), (8.6, .6, 14.2)], .75)], .12)
	p.fuse('plank', [tube([(-1.5, .6, 14.2), (1.5, .6, 14.2)], 1.15)], 0, R)
	p.chain((3.9, -.6, 13.6), (3.9, -.6, 10.4), 9, .3)
	p.fuse('wood', [cyl((3.9, -.6, 7.4), (3.9, -.6, 9.7), 1.05, 1.35, .1, 12), cyl((3.9, -.6, 9.2), (3.9, -.6, 10.4), 1.1).cut()], 0, .09)
	p.each('iron', [ring((3.9, -.6, z), (0, 0, 1), r, .13) for z, r in ((7.9, 1.16), (9.2, 1.32))] + [ring((3.9, -.6, 9.6), (0, 1, 0), 1.2, .1)], .07)
	p.snow(-5, -2.6, 5.0, 2.0, 1.0, .5)
	p.snow(6.6, 1.4, 5.0, 1.4, 1.3, .5)
	p.snow(-5.4, .6, 15.0, 2.2, .7, .5)
	p.ivy([(-7.4, -2.2, -5), (-6.6, -3.4, -1), (-7.4, -1.8, 3), (-7.9, -.2, 8)], 34)
	return p, dict(yaw=0, z=5.6)


def muenzerin():
	p = Prop(76, rim='ffc060', height=20)
	shoulders(p, 'violet', 5.4, 5.0)
	z = 11.4
	p.fuse('ashen', [ball((0, -.5, z), (2.1, 2.2, 2.7)), spike((0, -2.5, z + .3), (0, -3.45, z - .85), .5), ball((0, -1.4, z - 1.7), (1.2, 1.1, .9)), cyl((0, 0, 5), (0, 0, z - 1), 1.2)], .4, .08)
	p.fuse('red', [tube([(-.85, -2.45, z - 1.5), (-.3, -2.68, z - 1.36), (.3, -2.68, z - 1.36), (.95, -2.35, z - 1.3)], [.08, .17, .17, .07])], .05, .04)
	# Augenbinde mit Münzen auf den Lidern
	p.fuse('cream', [ring((0, -.45, z + .55), (0, .05, 1), 2.12, .52, .55)], 0, .08)
	p.each('gold', [cyl((s * 1.0, -2.45, z + .55), (s * 1.08, -2.95, z + .55), .72, None, .08) for s in (-1, 1)], .06)
	p.each('ember', [ring((s * 1.09, -2.98, z + .55), (s * .16, -1, 0), .46, .07) for s in (-1, 1)], .04)
	p.fuse('wig', [tube([(s * .3, -2.2, z + 2.5), (s * 2.0, -1.9, z + 1.4), (s * 2.35, -1.6, z - 2), (s * 2.9, -2.4, z - 6.4)], [.4, .6, .55, .1]) for s in (-1, 1)] + [ball((0, .2, z + 1.3), (2.35, 2.2, 2.0)), ball((0, -2.4, z), (1.7, 1.2, 2.2)).cut()], .15, R)
	p.fuse('violet', [ball((0, .6, z + .4), (3.5, 3.3, 4.0)), spike((0, 1.2, z + 2.4), (.8, 3.4, z + 6.4), 2.4), ball((0, -2.6, z - .3), (2.65, 2.9, 3.35)).cut(), ring((0, .2, z - 4.0), (0, -.1, 1), 2.9, 1.1)], .7, .12)
	p.each('gold', [tube([(math.sin(a) * 2.7, -1.75 - .2 * math.cos(a), z - .1 + math.cos(a) * 3.35) for a in np.linspace(-2.6, 2.6, 30)], .17)] + [cyl((math.sin(a) * 2.85, -2.0, z + .4 + math.cos(a) * 3.2), (math.sin(a) * 2.85, -2.2, z + .4 + math.cos(a) * 3.2), .45) for a in (-1.0, -.5, 0, .5, 1.0)], .07)
	# Kette aus Dukaten
	for i in range(9):
		t = (i - 4) / 4
		p.each('gold', [cyl((t * 3.3, -3.4 + .5 * t * t, 3.0 + 2.6 * t * t), (t * 3.3, -3.7 + .5 * t * t, 3.0 + 2.6 * t * t), .62, None, .08)], .07)
	# Sie bietet den letzten Dukaten an
	for s, h in ((1, V(6.2, -5.0, 6.6)), (-1, V(-4.2, -5.6, -.6))):
		p.fuse('violet', [tube([(s * 6.4, .2, 3.2), (s * 8.0, -2.2, -.6), h + V(s * .6, 1.0, -2.4 if s > 0 else -.3)], [1.7, 1.7, 1.75])], .2, .12)
		p.each('gold', [ring(h + V(s * .45, .75, -1.9 if s > 0 else -.2), (s * .2, .6, 1) if s > 0 else (s, .6, .1), 1.45, .18)], .07)
	h = V(6.2, -5.0, 6.6)
	p.fuse('ashen', [tube([h + V(.4, .8, -2), h], [.62, .75]), ball(h + V(0, 0, .3), (.85, .5, .9))] + [tube([h + V(-.55 + .36 * i, 0, .8), h + V(-.75 + .42 * i, -.3, 1.8 + .15 * (i % 3)), h + V(-.55 + .3 * i, -.55, 2.7 + .12 * (i % 3))], [.27, .24, .14]) for i in (0, 2, 3)] + [tube([h + V(-.7, -.2, .3), h + V(-1.2, -.6, 1.3), h + V(-.75, -.75, 2.3)], [.3, .26, .15])], .1, .06)
	p.each('gold', [cyl(h + V(-.55, -.6, 3.3), h + V(-.5, -.9, 3.32), 1.05, None, .1)], .06)
	p.each('ember', [ring(h + V(-.55, -.95, 3.32), (0, 1, 0), .7, .08)], .045)
	k = V(-4.2, -5.6, -.6)
	p.fuse('ashen', [ball(k + V(.6, -.2, -.1), (1.2, .9, .45))] + [tube([k + V(1.2, -.5 + .3 * i, 0), k + V(2.3, -.7 + .3 * i, .1), k + V(2.7, -.7 + .3 * i, .7)], [.27, .24, .13]) for i in range(4)], .1, .06)
	for i in range(7):
		p.each('gold', [cyl(k + V(.7 + .12 * (i % 3), -.3, .35 + i * .34), k + V(.7 + .12 * (i % 3), -.3, .63 + i * .34), .88, None, .07)], .06)
	return p, dict(yaw=12, z=8.0)


def briefe():
	p = Prop(77, rim='ffb060', height=20)
	p.each('plank', [box((0, 0, -4.4), (11.4, 7, .7), bevel=.3)], .14)
	p.fuse('wood', [box((0, 0, -6.6), (10.6, 6.2, 1.6), bevel=.2)], 0, .14)
	def letter(x, y, z, s, rot, sealed, mat='cream'):
		Q = euler(*rot)
		w = lambda *q: V(x, y, z) + Q @ (V(q) * s)
		p.each(mat, [box((x, y, z), (3.6 * s, .13 * s, 2.5 * s), rot, .05)], .08)
		if sealed:
			p.each('plank', [tube([w(-3.5, -.18, 2.4), w(0, -.24, -.3), w(3.5, -.18, 2.4)], .1 * s), tube([w(-3.5, -.18, -2.4), w(-.6, -.2, .1)], .06 * s), tube([w(3.5, -.18, -2.4), w(.6, -.2, .1)], .06 * s)], .05)
			p.each('scarf', [cyl(w(0, -.1, -.3), w(0, -.45, -.3), 1.0 * s, .92 * s), ball(w(.7, -.15, -.9), (.45 * s, .2 * s, .4 * s))], .07)
			p.each('gold', [tube([w(-.3, -.5, .15), w(.35, -.5, .15), w(-.3, -.5, -.75), w(.35, -.5, -.75), w(-.3, -.5, .15)], .07 * s)], .04)
		else:
			p.each('iron', [tube([w(-2.8, -.2, 1.6 - i * .75)] + [w(-2.8 + .5 * j, -.2, 1.6 - i * .75 + .13 * (-1) ** j) for j in range(1, 12 if i < 4 else 6)], .07 * s) for i in range(5)], .04)
	letter(-5.2, 1.6, 2.2, 1.3, (-8, -14, 10), False, 'wig')
	letter(5.4, 1.4, 1.8, 1.3, (-8, 12, -12), False, 'wig')
	letter(0, -1.4, 1.2, 1.55, (-10, 3, 0), True)
	# Tintenfass, Feder, Kerze
	p.fuse('teal', [cyl((7.6, -3.6, -3.8), (7.6, -3.6, -1.6), 1.5, 1.2, .3, 8)], 0, .09)
	p.each('gold', [cyl((7.6, -3.6, -1.7), (7.6, -3.6, -1.1), .8, .9)], .07)
	p.fuse('bone', [tube([(7.6, -3.6, -1.6), (8.6, -3.4, 3.0), (10.6, -3, 7.6), (10.2, -2.8, 9.8)], [.1, .75, .95, .06], ((0, 1, 0), .3))], 0, .08)
	p.candle(-8.6, -3.0, -3.7, 6.0, .85)
	p.each('gold', [cyl((-8.6, -3, -3.8), (-8.6, -3, -3.3), 1.9, 1.7), ring((-10.5, -3, -3.2), (0, 1, 0), .7, .17)], .08)
	return p, dict(yaw=0, z=1.4)


CATALOG = {f.__name__: f for f in (elias, kutscher, engel, schaedel, brunnen, muenzerin, briefe)}
SCALE, HALF, TALL = 21.0, 270, 560


def severin():
	"""Das Bossmodell aus tools/bestiary, aus der Nähe."""
	import book
	a, P = book.build('count')
	a.fig.scale = 41.0
	return forge.render(a.fig, P, a.out(a.idle(0)), 16, HALF, 41.0 * 24.4, TALL - 41.0 * 24.4)


def build(name):
	flat()
	OUT.mkdir(parents=True, exist_ok=True)
	if name == 'severin':
		im = severin()
	else:
		p, view = CATALOG[name]()
		p.fig.scale = SCALE
		im = forge.render(p.fig, p.pal, dict(rot={}), view['yaw'], HALF, TALL * .5 + view['z'] * SCALE * forge.UP, TALL * .5 - view['z'] * SCALE * forge.UP)
	im = Image.fromarray(im)
	try:
		import imagequant
		im = imagequant.quantize_pil_image(im, dithering_level=.4, max_colors=256, min_quality=0, max_quality=97)
	except ImportError:
		pass
	im.save(OUT / f'{name}.png')
	return name


if __name__ == '__main__':
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, sys.argv[1:] or [*CATALOG, 'severin'], 1):
			print(done, flush=True)
