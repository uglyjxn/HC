"""Requisiten für alle Gebiete. Jede Funktion baut um den Ursprung und gibt ihren Grundriss zurück (None = nicht fest).

c.q Stein und Holz, c.l Teile mit schwarzem Deckel, c.g leuchtet selbst. c.light und c.flame melden Licht an.
Vorne ist -y. Einheit = 100 Weltpixel.
"""
import math
from pathlib import Path

import numpy as np

import pieces as P
from mesh import TAU, arch

CACHE = Path(__file__).parent / 'cache'
WOOD = ['6e4e38', '7c5a40', '5c4030', '84634a']
PLANK = ['8a6a4c', '7a5c42', '96765a']
BRASS = 'b08a4a'
IRON2 = '2a3038'
BONE = ['c8bb98', 'b4a684', 'd6caa8']
CLOTH = {'rot': 'a83a3c', 'gelb': 'd0a050', 'blau': '3c5a8a', 'violett': '6a3c80', 'gruen': '3c7a5c', 'creme': 'cabf9c'}


def rect(w, d, y=0.0):
	return [(-w / 2, y - d / 2), (w / 2, y - d / 2), (w / 2, y + d / 2), (-w / 2, y + d / 2)]


def disc(r, n=10):
	return [(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) for i in range(n)]


def beam(s, a, b, w, col, h=None):
	"""Balken von a nach b mit rechteckigem Querschnitt."""
	a, b = np.array(a, float), np.array(b, float)
	d = (b - a) / np.linalg.norm(b - a)
	u = np.cross(d, (0, 0, 1)) if abs(d[2]) < .95 else np.array((1.0, 0, 0))
	u /= np.linalg.norm(u)
	v = np.cross(u, d)
	h = h or w
	p = [e + u * x * w / 2 + v * y * h / 2 + s.rng.uniform(-.006, .006, 3) for e in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
	s.hull(p, col, .14)


def pick(s, cols):
	return cols[s.rng.integers(len(cols))]


# ------------------------------------------------------------------ gemeinsam
def tomb(c, L=2.2, W=1.15, H=.72, spikes=True, col='6a7690'):
	P.tomb(c.q, c.l, 0, 0, L, W, H, 0, spikes, col)
	return rect(L + .3, W + .3)


def broken_tomb(c, L=2.2, W=1.2):
	P.tomb(c.q, c.l, 0, 0, L, W, .5, spikes=False)
	with c.q.push((.12, -.08, .57), 14, 7):
		for a, b in ((-L * .56, -.2), (-.14, L * .54)):
			c.q.stone((a, -.72, 0), (b, .7, .16), '7e8c84', .06, .05, .6)
	return rect(L + .3, W + .3)


def shrine(c):
	P.shrine(c.q, c.l, c.g, 0, 0)
	c.light('A', 0, 0, 1.6, 300)
	for a, b in ((-1.35, -1.35), (1.35, -1.35)):
		c.light('A', a, b, 1.5, 80)
	c.halo(0, 0, 1.45, 95, 'A')
	return rect(1.9, 1.9)


def statue(c, who='mourner', s=.86, base=.45, col='92a0a2'):
	w = 1.25 if who == 'kneeler' else 1.05
	c.q.stone((-w / 2 - .1, -w / 2 - .1, 0), (w / 2 + .1, w / 2 + .1, .16), '66727a', .04)
	c.q.stone((-w / 2, -w / 2, .16), (w / 2, w / 2, base), '76848a', .04)
	with c.q.push((0, 0, base), s=s):
		c.q.cached(CACHE / f'{who}.npz', col)
	return rect(w + .2, w + .2)


def candles(c, n=9, r=.5, group='A', col='a8b09a'):
	for x, y, z in P.candles(c.q, c.g, 0, 0, n, r, col):
		c.flame(x, y, z, group)
	c.light(group, 0, 0, 1.0, 220 if n > 8 else 150)
	return disc(r + .12, 8)


def urns(c, k=1.0):
	P.urn(c.q, -.3, .1, 1.2 * k)
	P.urn(c.q, .32, -.18, .92 * k, '7c5a48')
	P.urn(c.q, -.2, -.5, .75 * k, '9a7c58')
	return disc(.62 * k, 8)


def bell(c, k=1.15, tip=68):
	P.bell(c.q, 0, 0, k, tip=tip)
	P.rubble(c.q, -.4, -.7, 10, .5, big=.12)
	return disc(.78 * k, 8)


def brazier(c, group='A'):
	s = c.q
	for i in range(3):
		a = TAU * i / 3 + .5
		s.tube([(math.cos(a) * .42, math.sin(a) * .42, 0), (math.cos(a) * .16, math.sin(a) * .16, .55), (math.cos(a) * .34, math.sin(a) * .34, .95)], .045, '2a2e38', 6)
	s.lathe([(.08, .55), (.3, .68), (.44, .9), (.47, 1.0), (.4, 1.0), (.3, .85)], '4a4a52', 18)
	for i in range(9):
		p = s.rng.normal(size=(7, 3)) * .09
		c.g.hull(p + (s.u(-.25, .25), s.u(-.25, .25), .96), pick(s, ['ff7a2a', 'ffb04a', 'c8401c']) if group != 'A' or c.warm else 'aaffd0')
	for x, y in ((0, 0), (.16, .08), (-.17, .04), (.03, -.17), (-.08, .17)):
		c.flame(x, y, 1.0 + s.u(0, .05), group, 1.7)
	c.light(group, 0, 0, 1.9, 300)
	# Schwache Lichter rundum, sonst wirft die Schale eine schwarze Scheibe auf den Boden.
	for a, b in ((.7, .2), (-.7, -.2), (.2, -.7), (-.2, .7)):
		c.light(group, a, b, .6, 40)
	return disc(.45, 8)


def crates(c):
	s = c.q
	for x, y, z, w, yaw in ((-.36, .1, 0, .72, 6), (.42, .16, 0, .6, -9), (.05, -.5, 0, .5, 20), (-.3, .12, .72, .52, 24)):
		with s.push((x, y, z), yaw):
			h = w / 2
			s.box((-h + .03, -h + .03, 0), (h - .03, h - .03, w), pick(s, PLANK))
			for a in (-1, 1):
				for b in (-1, 1):
					s.box((a * h - .05, b * h - .05, 0), (a * h + .05, b * h + .05, w + .01), pick(s, WOOD), .01)
				for z2 in (.05, w - .05):
					s.box((-h, a * h - .03, z2 - .05), (h, a * h + .03, z2 + .05), pick(s, WOOD), .01)
					s.box((a * h - .03, -h, z2 - .05), (a * h + .03, h, z2 + .05), pick(s, WOOD), .01)
			beam(s, (-h, -h - .02, .08), (h, -h - .02, w - .08), .07, pick(s, WOOD), .04)
	return rect(1.6, 1.4, -.08)


def keg(s, x, y, z, r=.32, L=.8, up=True, yaw=0, col=None):
	with s.push((x, y, z), yaw, 0 if up else 90):
		n = 14
		for i in range(n):
			a0, a1 = TAU * i / n, TAU * (i + 1) / n
			v = []
			for t in (0, .25, .5, .75, 1):
				k = r * (.82 + .18 * math.sin(math.pi * t))
				v += [(math.cos(a0) * k, math.sin(a0) * k, t * L), (math.cos(a1) * k, math.sin(a1) * k, t * L)]
			s.add(v, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(4)], col or pick(s, WOOD), .13)
		s.lathe([(r * .8, L * .97), (.01, L * .97)], '8a6a4c', n, close=False)
		s.lathe([(r * .8, L * .03), (.01, L * .03)], '8a6a4c', n, close=False)
		for t in (.1, .3, .7, .9):
			s.ring((0, 0, t * L), r * (.82 + .18 * math.sin(math.pi * t)) + .005, .02, '2a2e38', n=n)


def kegs(c):
	keg(c.q, -.45, .15, 0, .36, .95)
	keg(c.q, .35, .22, 0, .33, .85)
	keg(c.q, -.05, -.42, 0, .3, .72)
	keg(c.q, .72, -.3, .28, .28, .8, False, 60)
	return rect(1.75, 1.3, -.05)


def cask(c):
	"""Großes liegendes Lagerfass auf Böcken."""
	keg(c.q, 0, .75, .78, .72, 1.5, False, 0)
	for y in (-.45, .45):
		beam(c.q, (-.75, y, .12), (.75, y, .12), .2, WOOD[0], .24)
		for x in (-.5, .5):
			c.q.hull([(x - .18, y - .08, .2), (x + .18, y - .08, .2), (x - .18, y + .08, .2), (x + .18, y + .08, .2), (x * 1.35, y - .08, .55), (x * 1.35, y + .08, .55)], WOOD[2])
	c.q.tube([(0, -.78, .42), (0, -.95, .42), (0, -.98, .34)], .045, BRASS, 8)
	return rect(1.6, 1.7)


def wheel(s, r=.45, w=.08, spokes=10, col=None):
	"""Rad in der x/z-Ebene."""
	s.sweep([(math.cos(a) * r, 0, math.sin(a) * r) for a in np.linspace(0, TAU, 25)[:-1]], [(-.05, -w / 2), (.03, -w / 2), (.03, w / 2), (-.05, w / 2)], col or WOOD[0], closed=True)
	for i in range(spokes):
		a = TAU * i / spokes
		beam(s, (0, 0, 0), (math.cos(a) * r, 0, math.sin(a) * r), .045, WOOD[1])
	s.tube([(0, -.09, 0), (0, .09, 0)], .09, '3a3a42', 10)


def cart(c, load='saecke'):
	s = c.q
	with s.push((0, 0, .62), 0, 0, 6):
		for i in range(6):
			s.box((-1.05, -.5 + i / 6, 0), (1.05, -.34 + i / 6, .07), pick(s, PLANK), .01)
		for y in (-.52, .52):
			for z in (.16, .36):
				beam(s, (-1.05, y, z), (1.05, y, z), .05, pick(s, WOOD), .15)
			for x in (-1, 0, 1):
				beam(s, (x, y, -.02), (x, y * 1.08, .5), .07, WOOD[0])
	for y in (-.66, .66):
		with s.push((.45, y, .5)):
			wheel(s, .5)
	with s.push((-.55, -.95, .06), 12, 82):
		wheel(s, .42)
	beam(s, (-1.0, -.25, .55), (-1.9, -.3, .05), .08, WOOD[2])
	beam(s, (-1.0, .25, .55), (-1.9, .2, .05), .08, WOOD[2])
	for i in range(5):
		p = s.rng.normal(size=(16, 3))
		p /= np.linalg.norm(p, axis=1)[:, None]
		s.hull(p * (.3, .24, .2) + (s.u(-.7, .7), s.u(-.25, .25), .9 + s.u(0, .12)), pick(s, ['9a8864', '877656', 'a89672']))
	return rect(2.3, 1.45)


def stall(c, col='rot', goods='kisten'):
	"""Marktstand mit gestreifter Plane."""
	s = c.q
	for x in (-1.05, 1.05):
		for y, h in ((-.6, 1.75), (.5, 2.15)):
			beam(s, (x, y, 0), (x, y, h), .1, pick(s, WOOD))
	s.box((-1.1, -.55, .72), (1.1, .1, .8), PLANK[0], .01)
	for i in range(8):
		s.box((-1.1 + i * .275, -.57, .05), (-.84 + i * .275, -.5, .74), pick(s, PLANK), .01)
	n = 9
	for i in range(n):
		x0, x1 = -1.25 + 2.5 * i / n, -1.25 + 2.5 * (i + 1) / n
		k = CLOTH[col] if i % 2 else CLOTH['creme']
		t = np.linspace(0, 1, 7)
		v = []
		for u in t:
			y, z = .6 - 1.45 * u, 2.2 - .55 * u - .10 * math.sin(math.pi * u)
			v += [(x0, y, z), (x1, y, z)]
		v += [(x0, -.87, 1.45), (x1, -.87, 1.45), ((x0 + x1) / 2, -.87, 1.33)]
		m = len(t)
		s.add(v, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(m - 1)] + [[2 * m - 2, 2 * m - 1, 2 * m + 1, 2 * m + 2, 2 * m]], k, .06)
	for i in range(7):
		x = -.95 + i * .31
		with s.push((x, -.25 + s.u(-.1, .1), .8)):
			if i % 3 == 0:
				s.lathe([(.08, 0), (.13, .1), (.11, .22), (.05, .27), (.06, .32)], pick(s, ['7c5a48', '4a6a6a', '9a7c58']), 10)
			else:
				for _ in range(5):
					p = s.rng.normal(size=(8, 3))
					p /= np.linalg.norm(p, axis=1)[:, None]
					s.hull(p * .065 + (s.u(-.1, .1), s.u(-.1, .1), .06 + s.u(0, .05)), pick(s, ['c0502c', 'd09a3c', '7a9a4a', '8a3a3a']))
	lantern(c, 0, -.72, 1.35, 'B')
	return rect(2.4, 1.25, -.02)


def lantern(c, x, y, z, group='B', e=70):
	"""Hängende Laterne, Haken bei z + 0.45."""
	with c.q.push((x, y, z)):
		c.q.lathe([(.12, .22), (.13, .25), (.02, .38)], '20242c', sq=4)
		c.q.lathe([(.12, -.03), (.12, 0)], '20242c', sq=4)
		for a in (-1, 1):
			for b in (-1, 1):
				c.q.tube([(a * .11, b * .11, 0), (a * .11, b * .11, .23)], .013, '20242c', 4)
		c.q.tube([(0, 0, .36), (0, 0, .6)], .012, '20242c', 4)
	with c.g.push((x, y, z)):
		c.g.box((-.085, -.085, .01), (.085, .085, .21), c.core(group), .02)
	c.light(group, x, y - .05, z + .1, e)
	c.halo(x, y, z + .1, 60, group)


def lamppost(c, group='B', h=2.5):
	s = c.q
	s.lathe([(.26, 0), (.27, .08), (.17, .14), (.18, .3), (.1, .42), (.07, .6)], '2c313c', 8)
	s.lathe([(.06, .55), (.045, h - .3), (.08, h - .27), (.05, h - .2)], '2c313c', 8)
	for m in (-1, 1):
		s.tube([(0, 0, h - .5), (m * .2, 0, h - .42), (m * .26, 0, h - .25)], .025, '2c313c', 6)
	for a in (-1, 1):
		for b in (-1, 1):
			s.tube([(a * .08, b * .08, h - .2), (a * .16, b * .16, h + .3)], .018, '20242c', 4)
	s.lathe([(.2, h + .3), (.22, h + .34), (.08, h + .5), (.1, h + .55), (.01, h + .72)], '20242c', sq=4)
	c.g.lathe([(.07, h - .18), (.14, h + .28)], c.core(group), sq=4)
	c.light(group, 0, 0, h - .75, 150)
	c.halo(0, 0, h + .05, 105, group)
	return disc(.26, 8)


def tree(c, h=3.2):
	"""Kahler Baum, Äste schwarz gegen das Licht."""
	s = c.l
	col = '3a3438'

	def grow(p, d, L, r, k):
		q = [p]
		for i in range(4):
			d = d + s.rng.normal(size=3) * .22
			d /= np.linalg.norm(d)
			q.append(q[-1] + d * L / 4)
		s.tube(q, np.linspace(r, r * .62, 5), col, 7 if k > 2 else 5, .06)
		if k:
			for _ in range(3 if k > 1 else 2):
				e = d + s.rng.normal(size=3) * .75 + (0, 0, .18)
				grow(q[-1] if s.rng.random() < .7 else q[3], e / np.linalg.norm(e), L * s.u(.6, .8), r * .6, k - 1)
	for i in range(6):
		a = TAU * i / 6
		s.tube([(0, 0, .3), (math.cos(a) * .25, math.sin(a) * .25, .12), (math.cos(a + .3) * .55, math.sin(a + .3) * .55, -.02)], [.12, .09, .03], col, 6)
	grow(np.array((0., 0, 0)), np.array((.05, 0, 1.)), h * .42, .17, 4)
	return disc(.32, 8)


def graves(c, n=3):
	"""Reihe schiefer Grabsteine."""
	s = c.q
	for i in range(n):
		x = (i - (n - 1) / 2) * .95
		with s.push((x, s.u(-.08, .08), 0), s.u(-10, 10), s.u(-7, 7), s.u(-5, 5)):
			col = pick(s, ['7a8890', '6a7880', '87949a'])
			k = i % 3
			if k == 0:
				s.prism(arch(.3, .62, base=0), -.09, .09, col)
				s.prism(arch(.2, .56, base=.2), -.11, -.05, '4a565e')
			elif k == 1:
				s.stone((-.08, -.08, 0), (.08, .08, 1.15), col, .02)
				s.stone((-.34, -.08, .68), (.34, .08, .85), col, .02)
				s.ring((0, 0, .765), .22, .04, col, 'y')
			else:
				s.stone((-.28, -.1, 0), (.28, .1, .78), col, .06, .03, .7)
			s.stone((-.4, -.2, -.02), (.4, .2, .1), '55626a', .03)
	return rect(n * .95 + .05, .5)


def coffin(c, open_=True):
	s = c.q
	o = [(-1.0, -.22), (-.55, -.4), (1.0, -.26), (1.0, .26), (-.55, .4), (-1.0, .22)]
	s.slab(o, 0, .4, WOOD[0])
	s.slab([(x * .9, y * .8) for x, y in o], .38, .42, '14100f')
	with s.push((.15, -.62 if open_ else 0, .02 if open_ else .4), 14 if open_ else 0, 24 if open_ else 0):
		s.slab([(x * 1.03, y * 1.05) for x, y in o], 0, .08, PLANK[1])
		beam(s, (-.75, 0, .1), (.6, 0, .1), .07, BRASS, .03)
		beam(s, (-.45, -.2, .1), (-.45, .2, .1), .07, BRASS, .03)
	return rect(2.1, 1.3, -.2)


def fountain(c):
	"""Brunnen mit verhüllter Figur, das Wasser leuchtet."""
	s = c.q
	s.lathe([(1.75, 0), (1.75, .14), (1.55, .16)], '66727a', 8, close=False)
	s.lathe([(1.5, .1), (1.55, .5), (1.62, .58), (1.6, .68), (1.35, .68), (1.32, .5), (.01, .5)], '7e8c92', 8, close=False)
	c.g.lathe([(1.33, .54), (.01, .54)], c.core('A', .34), 32, close=False)
	for r in (.55, .9, 1.15):
		c.g.ring((0, 0, .55), r, .014, c.core('A', .8), n=40)
	s.lathe([(.34, .5), (.26, .7), (.2, 1.0), (.3, 1.15), (.85, 1.35), (.9, 1.45), (.75, 1.42), (.1, 1.35)], '8c989c', 24, close=False)
	for i in range(8):
		a = TAU * i / 8 + .2
		k = np.array((math.cos(a), math.sin(a), 0))
		c.g.tube([k * .88 + (0, 0, 1.43), k * 1.0 + (0, 0, 1.3), k * 1.08 + (0, 0, .55)], [.03, .025, .035], c.core('A', .9), 5)
	with s.push((0, 0, 1.4), s=.5):
		s.cached(CACHE / 'mourner.npz', '9aa8aa')
	for a, b in ((-1.1, -1.1), (1.1, -1.1), (0, .4)):
		c.light('A', a, b, 1.0, 90)
	return disc(1.72, 10)


def well(c, group='A'):
	s = c.q
	for j in range(3):
		for i in range(12):
			a = TAU * (i + .5 * (j % 2)) / 12
			with s.push((0, 0, 0), math.degrees(a)):
				s.stone((.62, -.18, j * .24), (.88, .18, j * .24 + .23), pick(s, P.WALL), .03)
	c.g.lathe([(.62, .45), (.01, .45)], c.core(group, .5), 20, close=False)
	for x in (-.82, .82):
		beam(s, (x, 0, .5), (x, 0, 2.0), .13, WOOD[0])
	s.tube([(-.85, 0, 1.75), (.85, 0, 1.75)], .07, WOOD[1], 8)
	for m in (-1, 1):
		c.l.prism([(0, 2.45), (m * .8, 1.95), (m * .8, 2.03), (0, 2.53)], -.6, .6, '4a3c38')
	s.tube([(0, 0, 1.72), (0, 0, .75)], .018, 'a89a78', 5)
	c.light(group, 0, 0, .9, 170)
	return disc(.92, 10)


def gallows(c):
	s = c.q
	for x in np.linspace(-1.3, 1.1, 9):
		s.box((x, -.8, .78), (x + .27, .8, .88), pick(s, PLANK), .01)
	for x in (-1.2, 1.25):
		for y in (-.7, .7):
			beam(s, (x, y, 0), (x, y, .8), .16, WOOD[0])
	beam(s, (-1.2, -.72, .1), (1.2, -.72, .7), .08, WOOD[2])
	for i in range(4):
		s.box((-1.75 + i * .16, -.35, i * .2), (-1.3, .35, i * .2 + .1), pick(s, PLANK), .01)
	beam(s, (.8, .3, .8), (.8, .3, 3.1), .18, WOOD[0])
	beam(s, (1.0, .3, 3.0), (-.75, .3, 3.0), .17, WOOD[1])
	beam(s, (.8, .3, 2.3), (.1, .3, 2.95), .11, WOOD[2])
	s.tube([(-.45, .3, 2.95), (-.45, .3, 2.15)], .025, 'b8a684', 6)
	s.ring((-.45, .3, 1.98), .17, .028, 'b8a684', 'y')
	lantern(c, .3, .3, 2.35, 'B', 90)
	return rect(2.9, 1.7)


def kettle(c):
	"""Kupferner Sudkessel über der Glut."""
	s = c.q
	for i in range(10):
		a = TAU * i / 10
		if i not in (7,):
			with s.push((0, 0, 0), math.degrees(a)):
				for j in range(2):
					s.stone((.78, -.28, j * .28), (1.12, .28, j * .28 + .27), pick(s, ['7a5a50', '6a4c46', '86645a']), .03)
	c.g.lathe([(.75, .08), (.01, .12)], 'ff7a2a', 16, close=False)
	s.lathe([(.7, .45), (.98, .75), (1.05, 1.1), (.98, 1.4), (.72, 1.72), (.4, 1.9), (.2, 2.0), (.17, 2.5)], 'b8683c', 28, close=False)
	for z, r in ((.75, .99), (1.4, .99), (1.88, .42)):
		s.ring((0, 0, z), r, .035, 'd89a5a', n=28)
	s.tube([(0, 0, 2.4), (0, 0, 2.75), (.25, 0, 2.95), (.9, 0, 2.85), (1.3, 0, 2.3), (1.35, 0, .1)], .13, 'c07a48', 12)
	for i in range(10):
		a = TAU * i / 10
		p = np.array((math.cos(a) * 1.05, math.sin(a) * 1.05, 1.1))
		s.hull(p + s.rng.normal(size=(6, 3)) * .03, 'e0a868')
	c.light('B', 0, -1.25, .35, 170)
	c.light('B', .2, -.2, 2.9, 60)
	return disc(1.2, 10)


def logs(c, L=2.6):
	s = c.q
	for y, z in ((-.42, .24), (.06, .24), (.52, .24), (-.18, .66), (.3, .66), (.06, 1.05)):
		r = s.u(.21, .25)
		j = s.u(-.12, .12)
		with s.push((-L / 2 + j, y, z), 0, 0, 90):
			s.lathe([(r, 0), (r * .96, L / 2), (r * .92, L)], pick(s, ['5c4436', '6a5040', '503a30']), 10, lump=.05, close=False)
			for e, k in ((0, 1), (L, -1)):
				s.lathe([(r * .95, e - .01 * k), (.01, e - .01 * k)], 'c09a68', 10, close=False)
				s.ring((0, 0, e - .015 * k), r * .5, .012, '8a6844', n=10)
	for x in (-.9, .9):
		beam(s, (x, -.72, 0), (x, -.72, .75), .1, WOOD[0])
		beam(s, (x, .82, 0), (x, .82, .75), .1, WOOD[0])
	return rect(L + .1, 1.55, .04)


def saw(c):
	"""Gattersäge."""
	s = c.q
	for x in (-.7, .7):
		beam(s, (x, 0, 0), (x, 0, 2.6), .18, WOOD[0])
		beam(s, (x, -.6, .1), (x, 0, 1.0), .12, WOOD[2])
	beam(s, (-.85, 0, 2.55), (.85, 0, 2.55), .2, WOOD[1])
	beam(s, (-.7, 0, 1.75), (.7, 0, 1.75), .12, WOOD[2])
	for x in (-.25, 0, .25):
		s.prism([(x - .02, .5), (x + .09, .5)] + [q for z in np.arange(.55, 1.7, .1) for q in ((x + .13, z), (x + .08, z + .05))] + [(x - .02, 1.7)], -.015, .015, 'a8b2ba')
	s.box((-.45, -1.0, .35), (.45, 1.0, .47), PLANK[0], .02)
	with s.push((0, .95, .7), 90, 0, 90):
		s.lathe([(.24, 0), (.24, 1.3)], '6a5040', 10)
	return rect(1.6, 1.9)


def booth(c):
	"""Puppenbühne mit Vorhang."""
	s = c.q
	s.box((-1.45, -.6, 0), (1.45, .6, .95), '7a3a3c', .02)
	for i in range(9):
		s.prism([(a * .13 - 1.28 + i * .32, b * .5 + .2) for a, b in ((-1, 0), (1, 0), (1, 1), (0, 1.35), (-1, 1))], -.63, -.58, ['b08a4a', '3c2a48'][i % 2])
	for x in (-1.35, 1.35):
		with s.push((x, -.45, 0)):
			s.lathe([(.11, .95), (.07, 1.1), (.07, 2.5), (.12, 2.6)], BRASS, 10)
	c.g.prism([(-1.2, 1.0), (1.2, 1.0), (1.2, 2.5), (-1.2, 2.5)], .35, .4, '4a1c3c')
	for m in (-1, 1):
		for i in range(6):
			x = m * (1.25 - i * .09)
			s.tube([(x, -.32 + .05 * (i % 2), 2.5), (x + m * .02 * i, -.32 + .05 * (i % 2), 1.6), (x + m * i * .05, -.32, .98)], .07, 'b02c3c' if i % 2 else '8a1f34', 6)
	s.box((-1.55, -.6, 2.5), (1.55, .5, 2.68), '8a1f34', .02)
	for i in range(8):
		s.prism([(-1.55 + i * .3875, 2.52), (-1.16 + i * .3875, 2.52), (-1.355 + i * .3875, 2.22)], -.62, -.56, ['d0a050', 'b02c3c'][i % 2])
	c.l.prism([(-1.6, 2.68), (1.6, 2.68), (0, 3.4)], -.55, .5, '5a2038')
	c.q.ring((0, -.6, 2.95), .16, .04, BRASS, 'y')
	for x, k in ((-.5, 1), (.45, .9)):
		with s.push((x, 0, 1.0), s=k):
			s.lathe([(.22, 0), (.12, .4), (.07, .5)], 'cabf9c' if x < 0 else '3c5a8a', 10)
			s.lathe([(.02, .48), (.1, .56), (.1, .66), (.02, .74)], 'd8b89a', 10)
			s.tube([(0, 0, .7), (0, 0, 1.5)], .008, 'cabf9c', 4)
	for x in (-1.0, 0, 1.0):
		c.flame(x, -.68, 1.0, 'B')
	c.light('B', 0, -.95, 1.35, 230)
	c.light('B', 0, .05, 1.6, 60)
	return rect(3.0, 1.35, -.03)


def books(c, h=2.6, L=2.2):
	"""Bücherregal, halb geplündert."""
	s = c.q
	s.box((-L / 2, -.05, 0), (L / 2, .3, h), '2a1e1c', .02)
	for x in (-L / 2, 0, L / 2):
		s.box((x - .06, -.38, 0), (x + .06, .3, h + .05), WOOD[0], .02)
	c.l.box((-L / 2 - .1, -.45, h), (L / 2 + .1, .35, h + .13), WOOD[0], .03)
	for z in np.arange(.08, h - .2, .5):
		s.box((-L / 2, -.36, z - .05), (L / 2, .3, z), WOOD[1], .01)
		x = -L / 2 + .09
		while x < L / 2 - .14:
			w, k = s.u(.045, .1), s.u(.26, .41)
			if abs(x) > .08 and s.rng.random() < .86:
				with s.push((x, 0, z), 0, 0, s.u(4, 14) if s.rng.random() < .15 else 0):
					s.box((0, -.3 + s.u(0, .06), 0), (w, .02, k), pick(s, ['8a3a34', '3c5a5c', '7a6a3c', '4a3c5c', '9a8a68', '5a2c2c', '34503c']), .008)
			x += w + .006
	return rect(L + .15, .8, -.05)


def bookpile(c):
	s = c.q
	for x, y, n in ((-.35, 0, 9), (.3, .12, 6), (.05, -.42, 4)):
		z = 0
		for i in range(n):
			t = s.u(.06, .11)
			with s.push((x + s.u(-.04, .04), y + s.u(-.04, .04), z), s.u(-28, 28)):
				s.box((-.24, -.17, 0), (.24, .17, t), pick(s, ['8a3a34', '3c5a5c', '7a6a3c', '4a3c5c', '5a2c2c', '34503c']), .01)
				s.box((-.225, -.18, .015), (.245, .155, t - .015), 'cabf9c', .004)
			z += t
	c.flame(-.35, 0, .85, 'B')
	c.light('B', -.35, -.1, 1.15, 70)
	return rect(1.3, 1.1, -.1)


def gargoyle(c):
	"""Kauernder Wasserspeier."""
	s = c.q
	s.stone((-.42, -.42, 0), (.42, .42, .5), '66727a', .05)
	s.stone((-.5, -.5, .5), (.5, .5, .62), '76848a', .03)
	col = '7c8a90'
	s.tube([(0, .3, .7), (0, .18, 1.05), (0, -.12, 1.3), (0, -.35, 1.32)], [.24, .3, .24, .15], col, 12)
	s.tube([(0, -.3, 1.35), (0, -.5, 1.36), (0, -.66, 1.28)], [.17, .16, .07], col, 10)
	for m in (-1, 1):
		s.tube([(m * .1, -.32, 1.45), (m * .16, -.26, 1.65), (m * .1, -.2, 1.82)], [.06, .045, .01], col, 6)
		s.tube([(m * .22, -.1, 1.15), (m * .3, -.3, .9), (m * .22, -.4, .64)], [.1, .08, .1], col, 8)
		s.tube([(m * .24, .25, .95), (m * .38, .0, .85), (m * .32, -.05, .64)], [.14, .12, .11], col, 8)
		w = np.array([(m * .16, .16, 1.2), (m * .55, .3, 1.95), (m * .95, .42, 1.75), (m * .8, .4, 1.4), (m * .6, .36, 1.45), (m * .42, .32, 1.05)])
		s.add(np.r_[w, w + (0, .05, 0)], [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6] for i in range(6)], col)
		s.tube([w[0], w[1], w[2]], [.05, .04, .015], '96a4a8', 6)
	return rect(1.0, 1.0)


# ------------------------------------------------------------------ Katakomben
def skull(s, x, y, z, k=1.0, yaw=0, col=None):
	with s.push((x, y, z), yaw, s=k):
		col = col or pick(s, BONE)
		if k > 1.8:
			# Große Schädel brauchen Stirn, Jochbein und Zähne
			s.tube([(0, .13 - .24 * t, .11 + .03 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 9)], [.094 * math.sin(.35 + 2.35 * t) for t in np.linspace(0, 1, 9)], col, 26)
			for m in (-1, 1):
				s.tube([(m * .02, -.15, .15), (m * .05, -.15, .155), (m * .085, -.12, .135)], [.012, .016, .01], 'e4d8b8', 8)
				s.tube([(m * .035, -.15, .07), (m * .075, -.125, .078), (m * .095, -.05, .095)], [.016, .017, .01], 'e4d8b8', 8)
			for t in range(6):
				x0 = -.042 + t * .0145
				s.box((x0, -.142, -.004), (x0 + .012, -.125, .03), 'e8dfc4', .003)
			s.tube([(-.07, -.03, .03), (-.05, -.12, -.012), (.05, -.12, -.012), (.07, -.03, .03)], [.012, .018, .018, .012], pick(s, BONE), 8)
		else:
			s.tube([(0, .13, .12), (0, .07, .15), (0, -.02, .155), (0, -.09, .12)], [.05, .105, .115, .08], col, 10)
		s.box((-.05, -.13, -.0), (.05, -.03, .07), col, .015)
		for m in (-1, 1):
			s.hull(np.array([(m * .042 + math.cos(a) * .028, -.155 + .02 * j, .11 + math.sin(a) * .03) for a in np.linspace(0, TAU, 7)[:-1] for j in (0, 3)]), '120e0e', 0)
		s.hull([(0, -.16, .075), (-.014, -.155, .05), (.014, -.155, .05), (0, -.1, .06)], '120e0e', 0)


def bonewall(c, L=2.1, h=1.25, top=True):
	"""Mauer aus Schädeln und Langknochen."""
	s = c.q
	s.box((-L / 2 + .06, -.22, 0), (L / 2 - .06, .3, h), '241c18', .02)
	for face, yaw, l in ((-.26, 0, L), (-L / 2, 90, .55), (-L / 2, -90, .55)):
		with s.push(yaw=yaw):
			z = .06
			j = 0
			while z < h - .1:
				if j % 3 == 1:
					for x in np.arange(-l / 2 + .12, l / 2 - .05, .23):
						skull(s, x, face + .06, z, .95, s.u(-14, 14))
					z += .25
				else:
					for x in np.arange(-l / 2 + .07, l / 2 - .02, .115):
						s.tube([(x, face - .03, z + .05), (x + .01, face + .1, z + .05)], .05, pick(s, BONE), 7, .12)
					z += .11
				j += 1
	c.l.stone((-L / 2 - .1, -.4, h), (L / 2 + .1, .42, h + .16), '5a4e40', .04)
	for x in (-L * .28, L * .2) if top else ():
		skull(s, x, -.1, h + .16, 1.15, s.u(-20, 20))
	c.flame(0, -.12, h + .3, 'A')
	with s.push((0, -.12, h + .16)):
		s.lathe([(.11, 0), (.07, .04), (.06, .14)], 'cabf9c', 9)
	c.light('A', 0, -.35, h + .5, 110)
	return rect(L + .2, .85)


def bonepile(c, n=26, r=.7):
	s = c.q
	for i in range(n):
		a, d = s.u(0, TAU), r * math.sqrt(s.u(0, 1))
		z = max(0, .42 * (1 - d / r)) * s.u(.5, 1)
		x, y = math.cos(a) * d, math.sin(a) * d
		if i % 2:
			skull(s, x, y, z, s.u(.95, 1.2), s.u(-70, 70))
		else:
			b = s.u(0, TAU)
			e = np.array((math.cos(b), math.sin(b), s.u(-.2, .3))) * .2
			p = np.array((x, y, z + .06))
			s.tube([p - e, p - e * .8, p + e * .8, p + e], [.05, .025, .025, .05], pick(s, BONE), 6, .1)
	return disc(r * .75, 8)


def bishop(c):
	"""Liegegrab eines Domherrn mit Mitra."""
	P.tomb(c.q, c.l, 0, 0, 2.3, 1.15, .7, spikes=False, col='7a6a54')
	s = c.q
	col = 'a89c82'
	s.tube([(-.95, 0, .86), (-.2, 0, .95), (.35, 0, .98), (.55, 0, .93)], [.16, .24, .27, .12], col, 14)
	s.tube([(.55, 0, .95), (.72, 0, .98), (.84, 0, .96)], [.1, .14, .1], col, 10)
	s.hull([(.8, -.16, .84), (.8, .16, .84), (.8, -.12, 1.1), (.8, .12, 1.1), (1.05, -.17, .9), (1.05, .17, .9), (1.22, 0, 1.06), (1.0, 0, 1.14)], 'c0a860')
	for m in (-1, 1):
		s.tube([(.4, m * .24, 1.0), (.05, m * .28, 1.08), (.05, m * .04, 1.22)], [.09, .08, .06], col, 7)
	for x in np.linspace(-.85, -.1, 5):
		for m in (-.12, 0, .12):
			s.tube([(x, m, 1.02 + .08 * (x + .9)), (x + .16, m * 1.05, 1.04 + .08 * (x + .9))], .022, '8a7e68', 5)
	s.tube([(-.8, .42, .82), (.9, .42, .88), (1.05, .42, .9), (1.12, .34, .92), (1.05, .28, .92)], .035, 'c0a860', 7)
	return rect(2.6, 1.45)


def mill(c):
	"""Knochenmühle: zwei Mahlsteine, Holzrahmen, Trichter."""
	s = c.q
	s.lathe([(1.35, 0), (1.35, .3), (1.25, .34)], '5c5446', 12, close=False)
	s.lathe([(1.15, .3), (1.18, .62), (1.12, .66), (.01, .66)], '8a7e6c', 28, close=False)
	for i in range(13):
		a = TAU * i / 13
		beam(s, (math.cos(a) * .3, math.sin(a) * .3, .67), (math.cos(a + .25) * 1.1, math.sin(a + .25) * 1.1, .67), .04, '4a4238', .03)
	with s.push((.62, 0, 1.18), 0, 0, 90):
		s.lathe([(.55, -.2), (.6, -.16), (.6, .16), (.55, .2), (.12, .2)], '9a8e7a', 26)
		s.ring((0, 0, .21), .4, .03, '6a5e4e', n=26)
	s.tube([(0, 0, .6), (0, 0, 2.6)], .1, WOOD[0], 8)
	s.tube([(0, 0, 1.18), (1.5, 0, 1.18)], .07, WOOD[1], 8)
	for x in (-1.25, 1.25):
		beam(s, (x, .5, 0), (x, .5, 2.55), .18, WOOD[0])
	beam(s, (-1.45, .5, 2.55), (1.45, .5, 2.55), .2, WOOD[1])
	beam(s, (0, .55, 2.55), (0, -.3, 2.6), .16, WOOD[2])
	for i in range(9):
		skull(s, -.75 + s.u(-.25, .25), s.u(-.55, .4), .68 + s.u(0, .1), 1.0, s.u(-60, 60))
	c.light('A', 0, -1.4, 1.0, 120)
	return disc(1.4, 10)


def roots(c, n=9, h=1.7):
	"""Wurzelstock, der durch die Decke gebrochen ist."""
	s = c.q
	for i in range(n):
		a = TAU * i / n + s.u(-.2, .2)
		r = s.u(.7, 1.15)
		k = np.array((math.cos(a), math.sin(a), 0))
		t = np.array((-k[1], k[0], 0)) * s.u(-.4, .4)
		s.tube([k * r + (0, 0, -.05), k * r * .75 + t * .5 + (0, 0, h * .22), k * r * .35 + t + (0, 0, h * .55), k * .16 + (0, 0, h), k * .22 + t * .4 + (0, 0, h * 1.7), k * .5 + t + (0, 0, h * 2.4)], [.05, .12, .16, .17, .12, .05], pick(s, ['5c4a3c', '6a5646', '4c3e34']), 9, .06)
	for i in range(5):
		a = s.u(0, TAU)
		d = s.u(.3, .8)
		with c.g.push((math.cos(a) * d, math.sin(a) * d, .02)):
			c.g.lathe([(.03, 0), (.025, .16)], c.core('A', .6), 7)
			c.g.lathe([(.11, .15), (.09, .2), (.02, .25)], c.core('A'), 10)
	c.light('A', .1, -.8, .5, 120)
	return disc(.95, 9)


def hangbell(c):
	"""Glocke im Holzstuhl."""
	s = c.q
	for x in (-.95, .95):
		for y in (-.6, .6):
			beam(s, (x * 1.12, y, 0), (x, y * .6, 2.5), .17, pick(s, WOOD))
		beam(s, (x, -.42, 1.2), (x, .42, 1.2), .12, WOOD[2])
	beam(s, (-1.25, 0, 2.5), (1.25, 0, 2.5), .24, WOOD[1])
	with s.push((0, 0, 1.05)):
		s.lathe([(.02, 1.2), (.2, 1.18), (.34, 1.08), (.4, .85), (.46, .5), (.56, .22), (.74, .02), (.75, -.06), (.66, -.04)], '8a7a48', 36, close=False)
		for z, r in ((.12, .67), (.78, .43), (.98, .38)):
			s.ring((0, 0, z), r, .025, 'c0a45c', n=36)
		s.lathe([(.05, .3), (.05, -.05), (.13, -.14), (.05, -.26)], '2a2e38', 10)
	for x in (-.15, .15):
		s.box((x - .04, -.08, 2.1), (x + .04, .08, 2.6), '2a2e38', .01)
	return rect(2.3, 1.3)


def pillar(c, h=3.6, r=.36):
	P.column(c.q, 0, 0, 0, h, r, '7a7064', 6)
	c.l.stone((-r * 1.6, -r * 1.6, h), (r * 1.6, r * 1.6, h + .3), '6a6054', .08, .04, .6)
	return rect(r * 3.6, r * 3.6)


def nest(c):
	"""Rattennest: Lumpen, Knochen, Münzen."""
	s = c.q
	for i in range(26):
		a = TAU * i / 26 + s.u(-.1, .1)
		p = np.array((math.cos(a) * 1.05, math.sin(a) * .85, s.u(.05, .4)))
		d = np.array((-math.sin(a), math.cos(a), s.u(-.25, .25))) * .55
		s.tube([p - d, p + (0, 0, .06), p + d], [.02, .045, .02], pick(s, ['6a5a44', '7c6a4e', '564838']), 5)
	for i in range(12):
		p = s.rng.normal(size=(12, 3))
		p /= np.linalg.norm(p, axis=1)[:, None]
		s.hull(p * (.35, .28, .12) + (s.u(-.6, .6), s.u(-.5, .5), .1), pick(s, ['5a3c3c', '4a4a3c', '6a5a44', '3c3c4a']))
	for i in range(7):
		skull(s, s.u(-.7, .7), s.u(-.6, .6), .2, 1.1, s.u(-80, 80))
	return None


# ------------------------------------------------------------------ Siele
def pipes(c, L=2.4):
	"""Drei Rohre mit Flanschen, eines ist geplatzt."""
	s = c.q
	for y, z, r, col in ((-.3, .3, .28, '5c7068'), (.36, .32, .3, '6a5a48'), (.02, .82, .26, '4e6460')):
		with s.push((-L / 2, y, z), 0, 0, 90):
			s.lathe([(r, 0), (r, L)], col, 16, close=False)
			s.lathe([(r * .86, 0), (r * .86, .3), (.01, .3)], '0c1214', 16, close=False)
			for t in (0, .33, .66, 1):
				s.lathe([(r, L * t - .06), (r * 1.2, L * t - .05), (r * 1.2, L * t + .05), (r, L * t + .06)], '7e9088', 16, close=False)
				for i in range(8):
					a = TAU * i / 8
					s.hull(np.array((math.cos(a) * r * 1.12, math.sin(a) * r * 1.12, L * t)) + s.rng.normal(size=(6, 3)) * .022, '9aaca2')
	with s.push((.3, -.6, .3), 0, 90):
		s.ring((0, 0, .06), .2, .03, 'a83a2c')
		for i in range(4):
			beam(s, (0, 0, .06), (math.cos(i * TAU / 4) * .2, math.sin(i * TAU / 4) * .2, .06), .03, 'a83a2c')
	return rect(L + .1, 1.35)


def boat(c):
	s = c.q
	n = 13
	t = np.linspace(-1, 1, n)
	w = .52 * np.sqrt(np.maximum(1 - t ** 2 * .97, 0)) + .03
	rise = .16 * t ** 4
	with s.push((0, 0, .1), 0, 9):
		for k, (kw, z0, z1) in enumerate(((.55, .0, .2), (.85, .2, .38), (1.0, .38, .56))):
			for m in (-1, 1):
				v = []
				for i in range(n):
					lo = (.35, .55, .85)[k]
					v += [(t[i] * 1.5, m * w[i] * lo, z0 + rise[i]), (t[i] * 1.55, m * w[i] * kw, z1 + rise[i]), (t[i] * 1.55, m * (w[i] * kw - .05), z1 + rise[i]), (t[i] * 1.5, m * (w[i] * lo - .05), z0 + rise[i])]
				f = [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(n - 1) for j in range(4)]
				s.add(v, f, PLANK[k], .1)
		s.slab([(a * 1.4, b * .4) for a, b in zip(t, w)] + [(a * 1.4, -b * .4) for a, b in zip(t[::-1], w[::-1])], .0, .05, '3a2c26')
		for x in (-.7, 0, .7):
			s.box((x - .12, -.46, .36), (x + .12, .46, .42), PLANK[1], .01)
		beam(s, (-1.3, -.1, .5), (1.2, .55, .62), .05, WOOD[1])
	c.q.tube([(1.35, 0, .55), (1.45, 0, 1.3), (1.3, 0, 1.5)], .03, IRON2, 6)
	lantern(c, 1.28, 0, .98, 'B', 90)
	return rect(3.0, 1.15)


def cup(s, x, y, z, k=1.0, col='d8dcd0', yaw=0, saucer=True, band='3c7a8a'):
	with s.push((x, y, z), yaw, s=k):
		if saucer:
			s.lathe([(.2, 0), (.4, .05), (.52, .1), (.5, .12), (.2, .05)], col, 24, close=False)
			s.lathe([(.44, .082), (.5, .112)], band, 24, close=False)
		s.lathe([(.17, .06), (.2, .1), (.32, .28), (.37, .5), (.38, .56), (.35, .56), (.3, .3), (.01, .16)], col, 22, close=False)
		s.lathe([(.366, .44), (.376, .5)], band, 22, close=False)
		s.tube([(.33, 0, .45), (.5, 0, .46), (.52, 0, .3), (.3, 0, .24)], .035, col, 7)


def cups(c):
	"""Turm aus Tassen und Untertassen, so hoch wie Elias."""
	s = c.q
	z = 0
	for i in range(4):
		k = 1.25 - i * .14
		cup(s, s.u(-.05, .05), s.u(-.05, .05), z, k, ['d8dcd0', 'c8d4d0', 'dcd4c0', 'd0d8dc'][i], s.u(0, 360), band=['3c7a8a', '8a3c4a', 'b08a4a', '3c5a8a'][i])
		z += .5 * k
	cup(s, .85, -.25, 0, .9, 'd8dcd0', 60, band='8a3c4a')
	with s.push((-.75, -.35, .22), 30, 100):
		s.lathe([(.05, 0), (.4, .05), (.56, .1), (.54, .13)], 'c8d4d0', 24, close=False)
	c.light('A', 0, -.5, 1.6, 45)
	return rect(1.7, 1.25, -.05)


def hooks(c, L=2.6):
	"""Gestell mit Bootshaken und Ketten."""
	s = c.q
	for x in (-L / 2, L / 2):
		beam(s, (x, -.45, 0), (x, 0, 2.5), .13, WOOD[0])
		beam(s, (x, .45, 0), (x, 0, 2.5), .13, WOOD[0])
	beam(s, (-L / 2 - .2, 0, 2.45), (L / 2 + .2, 0, 2.45), .15, WOOD[1])
	for i, x in enumerate(np.linspace(-L / 2 + .35, L / 2 - .35, 5)):
		z = 1.1 + .25 * (i % 2)
		s.chain((x, 0, 2.4), (x, 0, z + .3), 0, 7, .035, '7a8078')
		s.tube([(x, 0, z + .3), (x, 0, z), (x + .1, 0, z - .14), (x + .23, 0, z - .05), (x + .22, 0, z + .08)], [.035, .035, .035, .03, .008], 'a0a89a', 7)
	return rect(L + .3, 1.0)


def pier(c):
	"""Gemauerter Klinkerpfeiler mit Eisenbändern."""
	s = c.q
	brick(s, .55, 1.5)
	c.l.stone((-.7, -.7, 1.5), (.7, .7, 1.68), '6a7a70', .05)
	for z in (.4, 1.1):
		for r in range(4):
			with s.push(yaw=90 * r):
				s.box((-.6, -.62, z), (.6, -.55, z + .08), IRON2, .01)
	with s.push((0, 0, 1.68)):
		s.lathe([(.1, 0), (.06, .1), (.05, .4), (.12, .46)], IRON2, 8)
	c.g.lathe([(.05, 2.14), (.11, 2.2), (.1, 2.34), (.02, 2.44)], c.core('A'), 10)
	c.light('A', 0, -.1, 2.5, 120)
	c.halo(0, 0, 2.28, 80, 'A')
	return rect(1.4, 1.4)


def brick(s, w, h, cols=('6a4a44', '5a403e', '785650', '64504a')):
	s.box((-w + .04, -w + .04, 0), (w - .04, w - .04, h), '1c1a1c', .01)
	for j in range(int(h / .16)):
		for r in range(4):
			with s.push(yaw=90 * r):
				x = -w - (.2 if j % 2 else 0)
				while x < w - .02:
					a, b = max(x, -w), min(x + .39, w)
					if b - a > .05:
						s.box((a, -w - .015, j * .16), (b, -w + .1, j * .16 + .145), pick(s, cols), .015, .14)
					x += .4


def sluice(c):
	"""Schleusenrad auf Klinkersockel, für die Requisite im Spiel."""
	s = c.q
	brick(s, .42, .8)
	c.l.stone((-.52, -.52, .8), (.52, .52, .94), '6a7a70', .04)
	s.tube([(0, 0, .9), (0, 0, 1.55)], .09, IRON2, 9)
	with s.push((0, -.12, 1.55)):
		s.ring((0, 0, 0), .52, .055, 'c0502c', 'y', 28)
		for i in range(6):
			a = TAU * i / 6
			s.tube([(0, 0, 0), (math.cos(a) * .52, 0, math.sin(a) * .52)], .035, 'c0502c', 7)
			s.tube([(math.cos(a) * .5, 0, math.sin(a) * .5), (math.cos(a) * .66, 0, math.sin(a) * .66)], .045, 'e08a5a', 7)
		s.tube([(0, -.08, 0), (0, .15, 0)], .11, BRASS, 10)
	return rect(1.0, 1.0)


# ------------------------------------------------------------------ Sonderräume und Stationen
def altar(c):
	"""Rastplatz: kleiner Altar mit Kerzen und Schale."""
	s = c.q
	s.stone((-1.1, -.75, 0), (1.1, .6, .16), '66727a', .04)
	s.stone((-.85, -.4, .16), (.85, .4, .9), '7e8c92', .04)
	for x in (-.5, 0, .5):
		s.sweep([(x + a, -.42, b) for a, b in arch(.16, .5, base=.24)], [(-.02, .05), (-.02, 0), (.04, 0), (.04, .05)], 'a0acac', n=(0, 1, 0))
	c.l.stone((-1.0, -.52, .9), (1.0, .52, 1.04), '8c989c', .03)
	s.prism([(-.32, 1.04), (.32, 1.04), (.32, 1.9), (0, 2.45), (-.32, 1.9)], .15, .3, 'a0acac')
	s.ring((0, .12, 1.78), .19, .03, BRASS, 'y')
	c.g.prism([(math.cos(a) * .16, 1.78 + math.sin(a) * .16) for a in np.linspace(0, TAU, 17)[:-1]], .11, .13, c.core('A'))
	s.lathe([(.1, 1.04), (.06, 1.1), (.24, 1.24), (.26, 1.3), (.2, 1.28)], BRASS, 16)
	for i, x in enumerate((-.85, -.66, -.5, .52, .68, .86)):
		h = [.22, .36, .18, .2, .4, .26][i]
		with s.push((x, -.2 + .1 * (i % 2), 1.04)):
			s.lathe([(.07, 0), (.055, .03), (.055, h)], 'cabf9c', 9)
		c.flame(x, -.2 + .1 * (i % 2), 1.04 + h, 'A')
	c.light('A', 0, -.75, 1.5, 200)
	return rect(2.2, 1.4)


def font(c):
	"""Kreuzgang: Taufstein der Alten, aus dem Licht steigt. Sechs Kerzen am Rand, eine je Gott."""
	s = c.q
	s.lathe([(.98, 0), (.98, .13), (.02, .14)], '66727a', 24)
	s.lathe([(.62, .14), (.58, .26), (.32, .36), (.27, .7), (.4, .82), (.72, .96), (.84, 1.16), (.84, 1.3), (.7, 1.3), (.62, 1.18)], '8c989c', 28, close=False)
	for z, r in ((.3, .52), (1.22, .86)):
		s.ring((0, 0, z), r, .035, BRASS, n=28)
	c.g.lathe([(.68, 1.2), (.68, 1.235)], c.core('A', .7), 24)
	c.g.lathe([(.34, 1.236), (.34, 1.245)], c.core('A', .95), 20)
	for i in range(6):
		a = TAU * i / 6 + .26
		x, y, h = math.cos(a) * .77, math.sin(a) * .77, .2 + .07 * (i % 3)
		with s.push((x, y, 1.3)):
			s.lathe([(.075, 0), (.06, .03), (.055, h)], 'cabf9c', 9)
		c.flame(x, y, 1.3 + h, 'B')
	c.light('A', 0, -.1, 1.9, 200)
	c.light('B', 0, -1.1, 1.6, 90)
	c.halo(0, 0, 1.35, 105, 'A')
	return disc(.98, 12)


def anvil(c):
	"""Kreuzgang: Amboss auf Eichenklotz, darauf ein glühendes Eisen und der Hammer."""
	s = c.q
	s.lathe([(.98, 0), (.98, .13), (.02, .14)], '66727a', 24)
	s.lathe([(.56, .14), (.52, .3), (.5, .74)], WOOD[0], 11)
	for z in (.28, .6):
		s.ring((0, 0, z), .53, .035, IRON2, n=22)
	s.box((-.42, -.27, .74), (.42, .27, .86), '3a4450', .03)
	s.box((-.24, -.17, .86), (.24, .17, 1.08), '3a4450', .03)
	s.box((-.52, -.25, 1.08), (.46, .25, 1.32), '5a6674', .03)
	s.hull([(-.5, y, z) for y in (-.23, .23) for z in (1.1, 1.31)] + [(-1.02, 0, 1.27), (-1.0, 0, 1.31)], '5a6674')
	c.g.box((-.22, -.07, 1.33), (.62, .05, 1.4), 'ffb04a', .02)
	c.g.box((-.1, -.05, 1.39), (.4, .03, 1.43), 'fff0b0', .01)
	beam(s, (.1, .1, 1.42), (.42, -.62, 1.36), .06, WOOD[3])
	s.box((-.1, .02, 1.34), (.2, .24, 1.56), '4a5460', .02)
	c.light('B', .1, -.2, 1.95, 190)
	c.light('B', 0, -1.1, 1.2, 80)
	c.halo(.15, 0, 1.4, 95, 'B')
	return disc(.98, 12)


def counter(c):
	"""Laden: Tresen mit Waage, Flaschen, Laterne und Plane."""
	stall(c, 'violett')
	s = c.q
	for x, k in ((-1.45, 1.0), (1.45, .8)):
		keg(s, x, -.1, 0, .28 * k, .7 * k)
	return rect(3.4, 1.3)


def chest(c):
	"""Schatztruhe, offen, voller Münzen."""
	s = c.q
	s.stone((-1.0, -.75, 0), (1.0, .6, .14), '66727a', .04)
	s.box((-.75, -.42, .14), (.75, .42, .72), WOOD[0], .03)
	for x in (-.62, 0, .62):
		s.box((x - .06, -.45, .12), (x + .06, .45, .75), BRASS, .01)
	with s.push((0, .42, .72), 0, -62):
		pr = [(math.cos(a) * .44, math.sin(a) * .34) for a in np.linspace(math.pi, 0, 9)]
		for k in range(8):
			(y0, z0), (y1, z1) = pr[k], pr[k + 1]
			s.add([(x, y - .44, z) for x in (-.75, .75) for y, z in ((y0, z0), (y1, z1), (y1 * .9, z1 * .85), (y0 * .9, z0 * .85))], [[0, 1, 5, 4], [2, 3, 7, 6], [0, 4, 7, 3], [1, 2, 6, 5], [0, 3, 2, 1], [4, 5, 6, 7]], WOOD[1])
		for x in (-.62, 0, .62):
			s.tube([(x, y - .44, z + .01) for y, z in pr], .05, BRASS, 5)
	gold(c, 150, .62, .34, .7)
	c.light('B', 0, -.3, 1.5, 130)
	c.halo(0, -.1, .95, 110, 'B')
	return rect(2.0, 1.4)


def gold(c, n=160, rx=.9, ry=.7, z=0.0):
	s = c.q
	for i in range(n):
		a, d = s.u(0, TAU), math.sqrt(s.u(0, 1))
		x, y = math.cos(a) * d * rx, math.sin(a) * d * ry
		h = z + .3 * (1 - d) * s.u(.4, 1)
		with s.push((x, y, h), s.u(0, 360), s.u(-35, 35), s.u(-35, 35)):
			s.lathe([(.06, 0), (.06, .018)], pick(s, ['e0b04a', 'c8923a', 'f0cc70']), 9)
	return None


def circle(c):
	"""Bannkreis für Begegnungen, liegt am Boden."""
	for r, k in ((2.3, .03), (2.05, .015), (1.45, .02)):
		c.g.ring((0, 0, .015), r, k, c.core('A', .8), n=64)
	for i in range(13):
		a = TAU * i / 13
		c.g.tube([(math.cos(a) * 1.45, math.sin(a) * 1.45, .02), (math.cos(a + TAU * 5 / 13) * 1.45, math.sin(a + TAU * 5 / 13) * 1.45, .02)], .012, c.core('A', .55), 4)
	return None


def rug(c, w=3.2, d=2.2, cols=('8a2c34', 'c09a4c', '3c2a48')):
	s = c.q
	s.slab(rect(w, d), 0, .02, cols[0], 0)
	s.slab(rect(w - .3, d - .3), .015, .028, cols[1], 0)
	s.slab(rect(w - .42, d - .42), .02, .034, cols[2], 0)
	for x in np.linspace(-w / 2 + .6, w / 2 - .6, 5):
		s.slab([(x - .22, 0), (x, -d * .3), (x + .22, 0), (x, d * .3)], .03, .042, cols[0], .05)
		s.slab([(x - .1, 0), (x, -d * .14), (x + .1, 0), (x, d * .14)], .04, .05, cols[1], .05)
	for y in np.linspace(-d / 2, d / 2, 22):
		for m in (-1, 1):
			s.tube([(m * w / 2, y, .015), (m * (w / 2 + .1), y + s.u(-.02, .02), .01)], .012, 'cabf9c', 4)
	return None


def table(c):
	"""Gedeckte Tafel mit Kerzen."""
	s = c.q
	s.box((-1.4, -.5, .72), (1.4, .5, .8), PLANK[0], .02)
	s.box((-1.3, -.53, .45), (1.3, .53, .815), '8a1f34', .03)
	for x in (-1.2, 1.2):
		for y in (-.4, .4):
			beam(s, (x, y, 0), (x, y, .72), .1, WOOD[0])
	for x in (-.9, -.3, .35, .95):
		with s.push((x, s.u(-.2, .2), .815)):
			s.lathe([(.04, 0), (.17, .02), (.18, .03)], 'c8d0cc', 16)
	for x in (-.6, .65):
		with s.push((x, 0, .815)):
			s.lathe([(.1, 0), (.03, .04), (.025, .35), (.06, .37)], BRASS, 9)
			s.lathe([(.035, .37), (.03, .6)], 'cabf9c', 7)
		c.flame(x, 0, 1.42, 'B')
	for x, y in ((-.6, -.95), (.6, -.95), (0, .95)):
		with s.push((x, y, 0)):
			s.box((-.2, -.2, .42), (.2, .2, .48), PLANK[1], .02)
			for a in (-.16, .16):
				for b in (-.16, .16):
					beam(s, (a, b, 0), (a, b, .42), .05, WOOD[0])
	c.light('B', 0, -.2, 1.7, 190)
	return rect(2.9, 1.2)


def carriage(c):
	"""Schwarze Kutsche."""
	s = c.q
	for x, r in ((-.95, .42), (.95, .52)):
		for y in (-.62, .62):
			with s.push((x, y, r)):
				wheel(s, r, spokes=12, col='2a2028')
	beam(s, (-1.2, 0, .55), (1.2, 0, .6), .16, '2a2028')
	s.hull([(-.85, -.5, .7), (.85, -.5, .7), (-.85, .5, .7), (.85, .5, .7), (-1.0, -.56, 1.25), (1.0, -.56, 1.25), (-1.0, .56, 1.25), (1.0, .56, 1.25), (-.92, -.52, 1.95), (.92, -.52, 1.95), (-.92, .52, 1.95), (.92, .52, 1.95)], '3a2a40')
	c.l.hull([(-1.0, -.58, 1.95), (1.0, -.58, 1.95), (-1.0, .58, 1.95), (1.0, .58, 1.95), (-.75, -.35, 2.2), (.75, -.35, 2.2), (-.75, .35, 2.2), (.75, .35, 2.2)], '2a2028')
	for x in (-.5, .5):
		c.g.prism([(x - .24, 1.35), (x + .24, 1.35), (x + .22, 1.8), (x - .22, 1.8)], -.575, -.56, c.core('B', .6))
		s.sweep([(x + a, -.57, b) for a, b in ((-.26, 1.33), (.26, 1.33), (.24, 1.82), (-.24, 1.82))], [(-.02, .02), (-.02, -.02), (.03, -.02), (.03, .02)], BRASS, n=(0, 1, 0), closed=True)
	s.box((-1.55, -.35, .95), (-1.05, .35, 1.05), '5a2038', .03)
	for y in (-.68, .68):
		lantern(c, -1.05, y, 1.4, 'B', 60)
	beam(s, (-1.5, 0, .6), (-2.3, 0, .4), .08, WOOD[0])
	return rect(2.8, 1.45)


def mint(c):
	"""Prägestock der blinden Münzerin."""
	s = c.q
	s.stone((-.8, -.6, 0), (.8, .6, .2), '66727a', .04)
	s.lathe([(.42, .2), (.36, .3), (.34, .8), (.44, .9), (.44, 1.0)], '5a4a3c', 14)
	s.lathe([(.2, 1.0), (.2, 1.1)], 'c8923a', 14)
	for x in (-.55, .55):
		beam(s, (x, 0, .2), (x, 0, 2.2), .15, IRON2)
	beam(s, (-.7, 0, 2.2), (.7, 0, 2.2), .2, IRON2)
	s.tube([(0, 0, 1.15), (0, 0, 2.7)], .09, '7a7e84', 9)
	beam(s, (-.85, 0, 2.65), (.85, 0, 2.65), .09, BRASS)
	for m in (-1, 1):
		s.hull(np.array([(m * .9, 0, 2.65)]) + np.random.default_rng(3).normal(size=(12, 3)) * .09, BRASS)
	gold(c, 90, .75, .5, .2)
	c.light('B', 0, -.7, 1.3, 120)
	return rect(1.7, 1.3)


def angel(c):
	"""Weinender Engel: verhüllte Figur mit Steinflügeln."""
	statue(c, 'mourner', .8, .6)
	s = c.q
	for m in (-1, 1):
		for i in range(7):
			a = .35 + i * .2
			r = 1.5 - i * .13
			p0 = np.array((m * .18, .35, 2.2))
			p1 = p0 + (m * math.sin(a) * r * .9, .12, math.cos(a) * r)
			n = np.array((math.cos(a) * m, 0, -math.sin(a))) * .11
			s.add([p0 - n * .5, p0 + n * .5, p1 + n, p1 + (0, 0, .12), p1 - n] + [q + (0, .05, 0) for q in (p0 - n * .5, p0 + n * .5, p1 + n, p1 + (0, 0, .12), p1 - n)], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5] for j in range(5)], 'a2b0b2', .1)
	c.light('A', 0, -.8, 1.4, 120)
	return rect(1.4, 1.4)


def letters(c):
	"""Schreibpult voller Briefe an niemanden."""
	s = c.q
	s.box((-.9, -.45, .75), (.9, .45, .83), WOOD[1], .02)
	for x in (-.75, .75):
		s.box((x - .14, -.4, 0), (x + .14, .4, .75), WOOD[0], .02)
	s.box((-.9, .2, .83), (.9, .45, 1.35), WOOD[0], .02)
	for i in range(8):
		s.box((-.82 + i * .21, .17, .88), (-.66 + i * .21, .3, 1.28), '1a1210', .005)
		s.box((-.8 + i * .21, .14, .9), (-.69 + i * .21, .25, .9 + s.u(.1, .3)), 'd8ccaa', .004)
	for i in range(34):
		a, d = s.u(0, TAU), s.u(0, 1)
		on = i < 12
		with s.push((s.u(-.7, .7), s.u(-.35, .1), .83 + i * .004) if on else (math.cos(a) * (.7 + d), math.sin(a) * (.5 + d * .7) - .3, .01), s.u(0, 360)):
			s.box((-.12, -.08, 0), (.12, .08, .012), pick(s, ['d8ccaa', 'c8ba94', 'e4dabc']), .002)
			if i % 3 == 0:
				s.lathe([(.022, .01), (.02, .02)], 'a82c34', 7)
	with s.push((.6, -.1, .83)):
		s.lathe([(.07, 0), (.05, .03), (.05, .2)], 'cabf9c', 9)
	c.flame(.6, -.1, 1.03, 'B')
	c.light('B', .5, -.4, 1.35, 130)
	return rect(1.9, 1.0)


def court_of_bones(c):
	"""Richtertisch aus Gebeinen."""
	bonewall(c, 2.4, 1.05, False)
	s = c.q
	for x, k in ((-.7, 2.2), (0, 2.9), (.7, 2.2)):
		with s.push((x, .05, 1.24), 0, -32):
			skull(s, 0, 0, 0, k, 0)
	return rect(2.6, 1.0)


def bloodwell(c):
	well(c, 'B')
	return disc(.92, 10)


def boulder(c, r=.7):
	P.rubble(c.q, 0, 0, 26, r, big=.42)
	return disc(r * .85, 8)


def waterwheel(c):
	s = c.q
	with s.push((0, 0, 1.2)):
		wheel(s, 1.25, .5, 12)
		for i in range(12):
			a = TAU * i / 12
			beam(s, (math.cos(a) * 1.15, -.32, math.sin(a) * 1.15), (math.cos(a) * 1.15, .32, math.sin(a) * 1.15), .26, pick(s, PLANK), .05)
	for y in (-.55, .55):
		beam(s, (-.5, y, 0), (0, y, 1.3), .14, WOOD[0])
		beam(s, (.5, y, 0), (0, y, 1.3), .14, WOOD[0])
	return rect(2.6, 1.3)
