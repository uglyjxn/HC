"""Baukasten für Requisiten. Nutzt die Figurenschmiede der Gegner (tools/bestiary/forge.py):
gleiche Tusche, gleiche Farbstufen, gleiches Licht.

Modellraum wie dort: x = rechts, -y = zum Betrachter, z = oben, Elias ist rund 18 hoch.
"""
import math
import random
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'bestiary'))
from forge import DENSITY, GROUND, UP, Figure, Palette, Prim, V, ball, box, cyl, euler, render, ring, spike, tube, unit  # noqa: E402,F401

TAU = math.tau
MATS = {
	# Name: Farbstufen Schatten..Glanz, Flächigkeit, Zellgröße, Textur, Glanz, Leuchten
	'stone': ('12111f 2b2a42 4a4b68 72758f a2a5b6 dcdde0', .55, .42, 1.1, 0, 0),
	'dark': ('0c0b18 1d1b30 33314c 4d4c69 71718c a9a9bd', .55, .42, 1.1, 0, 0),
	'pale': ('1b1a2c 45445c 74748a a5a5b0 d2cfca f8f4e6', .4, .5, .9, 0, 0),
	'statue': ('14142a 33344c 5a5c74 84869a b0b2bc dcdcd8', .4, .5, .9, 0, 0),
	'moss': ('0a1c1c 16382f 2a5c40 4c8650 86b264 c8de90', .7, .9, 1.4, 0, 0),
	'wood': ('1a0c14 40201c 6e3a26 9c5c34 c88a50 ecc088', .35, .5, 1.6, 0, 0),
	'plank': ('150b16 33191e 562c26 7c4732 a66c48 d0a074', .35, .5, 1.6, 0, 0),
	'gold': ('2a1210 6e3a14 b87420 eab03c ffe58a fffbe0', .3, .6, .5, 1.4, 0),
	'iron': ('0b0c18 1f2438 3b445e 65738e a3b4c4 eaf6fa', .35, .6, .6, 1.2, 0),
	'verdigris': ('0c1218 1c3a3c 3a6a58 8a7a3c d8a848 fff0b0', .5, .5, 1.5, 1.2, 0),
	'brick': ('1a0a14 44202a 7c3c36 b06448 d89468 f4c89c', .5, .5, 1.2, 0, 0),
	'bone': ('191426 4d4152 8f7f7c cdbfa6 f3ead0 ffffff', .3, .6, .7, 0, 0),
	'red': ('20061a 520e24 8e1a2c c43436 e86a50 ffb48c', .3, .4, .8, 0, 0),
	'cream': ('2a1c2c 6a5054 a88a74 dcc298 f8e8c0 ffffff', .3, .4, .8, 0, 0),
	'awnred': ('1c0618 44101f 74192a a22c34 c4503f d88462', .3, .4, .9, 0, 0),
	'awncream': ('241a2c 54444c 86705f b09a78 d0bb94 e6d8b4', .3, .4, .9, 0, 0),
	'teal': ('04161e 0a3440 10606a 1f9292 5cc8b4 b4f4dc', .3, .4, .8, 0, 0),
	'violet': ('0e0722 28124a 4a2478 7440a8 a878d8 dcbcfc', .4, .4, .9, 0, 0),
	'green': ('06161a 0e3a30 1c6a44 3ca458 84d874 d4fca8', .3, .5, .8, .8, 0),
	'apple': ('2c0818 6c1020 b42428 e8503a ff9466 ffe0b8', 0, .5, .4, 1.6, 0),
	'orange': ('3a120c 80300e c8601a f49a34 ffd070 fff4c8', 0, .5, .4, 1.6, 0),
	'snow': ('2c3c6c 5e7cb4 98b8e0 cfe4f8 f4fbff ffffff', .15, .4, .3, 0, 0),
	'wax': ('3a2430 86685c c8a880 f0dcae fff6d8 ffffff', .1, .5, .3, 0, 0),
	'void': ('05040c 08070f 0c0a16 110e1e 181428 201a34', 0, 1, 0, 0, 0),
	'fire': ('e03c10 ff7a18 ffb432 ffe678 fffbd0 ffffff', 0, 1, .7, 0, 1.0),
	'ember': ('8c1c10 d84414 ff8420 ffc048 fff0a0 ffffff', .8, .9, 1.4, 0, .8),
	'lamp': ('e07818 ffa030 ffc858 ffe890 fffbd8 ffffff', 0, 1, .4, 0, 1.0),
	'ghost': ('0c9c74 28d49c 74f8c4 ccffe8 ffffff ffffff', 0, 1, .5, 0, 1.0),
	'arcane': ('7828d8 a454ff cc90ff f0d4ff ffffff ffffff', 0, 1, .5, 0, 1.0),
	'water': ('0a4c60 128c94 34c8bc 84f0dc d8fff4 ffffff', .5, .7, 1.6, 1.5, 0),
}


def smooth(t):
	t = min(1.0, max(0.0, t))
	return t * t * (3 - 2 * t)


class Prop:
	def __init__(self, seed=1, rim='4f7fd0', height=20.0):
		self.fig = Figure()
		self.fig.bone('root', None, (0, 0, 0), (0, 0, 1))
		self.fig.height = height
		self.pal = Palette(rim=rim)
		self.m = {}
		self.rng = random.Random(seed)
		self.shadow = []

	def mat(self, name):
		if name not in self.m:
			r, f, s, t, g, e = MATS[name]
			self.m[name] = self.pal.mat(name, r, f, s, t, g, e)
		return self.m[name]

	def fuse(self, mat, prims, k=.0, res=.16):
		"""Ein verschmolzener Körper."""
		self.fig.add(self.mat(mat), 'root', prims, k, res)

	def each(self, mat, prims, res=.16):
		"""Jeder Grundkörper für sich, mit eigener Tuschekante."""
		for p in prims:
			self.fig.add(self.mat(mat), 'root', [p], 0, res)

	def sheet(self, mat, fn, nu=16, nv=16, inner=None):
		self.fig.cloth(self.mat(mat), 'root', fn, nu, nv, inner=None if inner is None else self.mat(inner))

	def u(self, a, b):
		return self.rng.uniform(a, b)

	# ------------------------------------------------------------ Bauteile
	def wall(self, x0, x1, y, depth, tops, mat='stone', course=2.3, brick=4.2, z0=0.0, axis='x', skip=None, alt=None):
		"""Quadermauer. tops(x) = Höhe an der Stelle (für Ruinen)."""
		z, row = z0, 0
		while z < 60:
			h = course * self.u(.92, 1.08)
			x = x0 - (brick * .5 if row % 2 else 0)
			any_ = False
			while x < x1 - .3:
				w = brick * self.u(.82, 1.18)
				a, b = max(x, x0), min(x + w, x1)
				if x1 - b < 1.2:
					b = x1
				mid = (a + b) / 2
				if b - a > .7 and z + h * .5 < tops(mid) and not (skip and skip(mid, z + h / 2)):
					any_ = True
					o = self.u(-.18, .18)
					c = (mid, y + depth / 2 + o, z + h / 2) if axis == 'x' else (y + depth / 2 + o, mid, z + h / 2)
					s = ((b - a) / 2 - .05, depth / 2, h / 2 - .04)
					if axis != 'x':
						s = (s[1], s[0], s[2])
					m = alt if alt and self.rng.random() < .16 else mat
					self.each(m, [box(c, s, (0, self.u(-1, 1), self.u(-1.5, 1.5)), .28)], .2)
				x = b if b == x1 else x + w
			z += h
			row += 1
			if not any_:
				break

	def rubble(self, cx, cy, rx, ry, n, size=(.6, 1.5), mat='stone', z=0.0, pile=0.0):
		for _ in range(n):
			a, r = self.u(0, TAU), math.sqrt(self.rng.random())
			s = self.u(*size)
			x, y = cx + math.cos(a) * r * rx, cy + math.sin(a) * r * ry
			self.each(mat, [box((x, y, z + s * .5 + pile * (1 - r)), (s, s * self.u(.6, .9), s * self.u(.5, .8)), (self.u(-20, 20), self.u(-20, 20), self.u(0, 180)), .25)], .18)

	def snow(self, x, y, z, rx, ry, h=.9, n=5):
		"""Schneehaube auf einer waagerechten Fläche."""
		h *= 1.35
		p = [ball((x, y, z), (rx * .75, ry * .8, h))]
		for i in range(n):
			a = TAU * i / n + self.u(-.4, .4)
			p.append(ball((x + math.cos(a) * rx * .6, y + math.sin(a) * ry * .55, z - .05), (rx * self.u(.32, .5), ry * self.u(.35, .5), h * self.u(.6, .95))))
		p.append(box((x, y, z - 3.15), (rx * 2, ry * 2, 3)).cut())
		self.fuse('snow', p, .5, max(.14, min(rx, ry) * .1))

	def flame(self, x, y, z, s=1.0, mat='fire', lean=.0):
		self.fuse(mat, [ball((x, y, z + .45 * s), (.42 * s, .42 * s, .55 * s)), tube([(x, y, z + .5 * s), (x + .12 * s + lean, y, z + 1.3 * s), (x - .05 * s + lean, y, z + 2.3 * s)], [.4 * s, .25 * s, .02])], .2, .09 * max(s, .8))

	def candle(self, x, y, z, h, r=.42, mat='fire'):
		self.fuse('wax', [cyl((x, y, z), (x, y, z + h), r * 1.05, r), ball((x + r * .7, y - r * .5, z + h * .72), (r * .35, r * .35, h * .2)), ball((x - r * .6, y - r * .7, z + h * .55), (r * .33, r * .33, h * .25)), ball((x, y, z), (r * 1.7, r * 1.7, .25))], .2, .1)
		self.flame(x, y, z + h + .05, .78, mat)

	def candles(self, x, y, z, heights, step=1.25, mat='fire'):
		for i, h in enumerate(heights):
			self.candle(x + (i - (len(heights) - 1) / 2) * step, y + (i % 2) * .8, z, h, mat=mat)

	def lantern(self, x, y, z, s=1.0, light='lamp', metal='iron'):
		"""Laterne, z = Unterkante."""
		h = 3.0 * s
		self.each(light, [cyl((x, y, z + .3 * s), (x, y, z + h), .85 * s, 1.12 * s, .05, 6)], .1 * max(1, s))
		bars = []
		for i in range(6):
			a = TAU * (i + .5) / 6
			bars.append(tube([(x + math.cos(a) * .95 * s, y + math.sin(a) * .95 * s, z + .2 * s), (x + math.cos(a) * 1.25 * s, y + math.sin(a) * 1.25 * s, z + h)], .15 * s))
		bars.append(cyl((x, y, z), (x, y, z + .4 * s), .9 * s, 1.1 * s, .05, 6))
		self.fuse(metal, bars, 0, .09 * max(1, s))
		self.fuse(metal, [cyl((x, y, z + h), (x, y, z + h + .35 * s), 1.65 * s, 1.55 * s, .05, 6), cyl((x, y, z + h + .3 * s), (x, y, z + h + 1.5 * s), 1.35 * s, .3 * s, .05, 6), ball((x, y, z + h + 1.75 * s), .32 * s)], 0, .1 * max(1, s))

	def skull(self, x, y, z, s=1.0, yaw=0):
		R = euler(0, 0, yaw)
		w = lambda *a: V(x, y, z) + R @ (V(a) * s)
		self.fuse('bone', [ball(w(0, 0, 1.25), 1.12 * s), ball(w(0, -.5, .5), (.72 * s, .62 * s, .62 * s)), ball(w(.43, -.98, 1.05), .36 * s).cut(), ball(w(-.43, -.98, 1.05), .36 * s).cut(), ball(w(0, -1.12, .62), (.15 * s, .3 * s, .2 * s)).cut()], .25 * s, .1 * max(1, s * .9))
		self.fuse('void', [ball(w(0, -.35, 1.0), (.75 * s, .5 * s, .4 * s))], 0, .15)

	def wheel(self, x, y, z, r, normal=(0, -1, 0), spokes=8, wood='wood', rim='iron', thick=.38):
		n = unit(normal)
		a = unit(np.cross(n, (0, 0, 1)))
		b = np.cross(a, n)
		c = V(x, y, z)
		self.fuse(rim, [ring(c, n, r, thick * .8, .7)], 0, .12)
		self.fuse(wood, [ring(c, n, r - thick * 1.25, thick * .85, .7)], 0, .12)
		self.each(wood, [tube([c, c + (a * math.cos(t) + b * math.sin(t)) * (r - thick * 1.6)], [.3, .2]) for t in np.arange(spokes) * TAU / spokes + .2], .1)
		self.each(rim, [cyl(c - n * .45, c + n * .7, .75, .55)], .11)

	def rose(self, c, r, normal=(0, -1, 0), mat='gold', petals=8, t=.16):
		"""Maßwerkrosette."""
		n = unit(normal)
		a = unit(np.cross(n, (0, 0, 1)))
		b = np.cross(a, n)
		c = V(c)
		p = [ring(c, n, r, t * 1.3), ring(c, n, r * .34, t)]
		for i in range(petals):
			q = TAU * i / petals
			d = a * math.cos(q) + b * math.sin(q)
			p.append(ring(c + d * r * .67, n, r * .27, t * .8))
		self.fuse(mat, p, .05, max(.09, r * .035))

	def chain(self, a, b, n, r=.3, mat='iron'):
		a, b = V(a), V(b)
		for i in range(n):
			self.each(mat, [ring(a + (b - a) * i / max(1, n - 1), (i % 2, 1 - i % 2, 0), r, r * .38)], .08)

	def ivy(self, pts, n=26, mat='moss', spread=.8, size=.42):
		"""Ranke mit Blättern entlang eines Linienzugs."""
		pts = [V(p) for p in pts]
		self.fuse(mat, [tube(pts, .16)], 0, .1)
		for _ in range(n):
			i = self.rng.randrange(len(pts) - 1)
			q = pts[i] + (pts[i + 1] - pts[i]) * self.rng.random() + V(self.u(-spread, spread), -.25 - self.u(0, .3), self.u(-spread, spread))
			self.each(mat, [ball(q, (size * self.u(.7, 1.2), .16, size * self.u(.6, 1)), (self.u(-30, 30), self.u(-60, 60), self.u(-30, 30)))], .1)

	def awning(self, x0, x1, back, front, a, b, stripes, ends='gold'):
		"""Markise aus Stoffbahnen. back/front = (y, z)."""
		w = (x1 - x0) / stripes
		for i in range(stripes):
			def fn(u, v, i=i):
				x = x0 + w * (i + u)
				t = min(v / .8, 1)
				y = back[0] + (front[0] - back[0]) * t
				z = back[1] + (front[1] - back[1]) * t - .55 * math.sin(math.pi * t) - .25 * math.sin(math.pi * u)
				spreadx = (x - (x0 + x1) / 2) * .07 * t
				if v > .8:
					q = (v - .8) / .2
					z -= q * (1.2 + 1.1 * math.sin(math.pi * u))
					y -= q * .25
				return (x + spreadx, y, z)
			self.sheet(a if i % 2 == 0 else b, fn, 9, 22)

	def floorshadow(self, cx, cy, rx, ry, a=.62):
		self.shadow.append((cx, cy, rx, ry, a))

	# ------------------------------------------------------------ Bild
	def image(self, scale, half, top, bottom, yaw=0):
		self.fig.scale = scale
		im = render(self.fig, self.pal, dict(rot={}), yaw, half, top, bottom)
		if not self.shadow:
			return im
		h, w = im.shape[:2]
		sh = np.zeros((h, w), np.float32)
		s = scale * DENSITY
		for cx, cy, rx, ry, a in self.shadow:
			lay = np.zeros((h, w), np.float32)
			cv2.ellipse(lay, (int(w / 2 + cx * s), int(top * DENSITY - cy * GROUND * s)), (int(rx * s), int(ry * GROUND * s)), 0, 0, 360, a, -1)
			sh = np.maximum(sh, lay)
		sh = cv2.GaussianBlur(sh, (0, 0), s * .45)
		al = im[..., 3:].astype(np.float32) / 255
		out = al + sh[..., None] * (1 - al)
		col = (im[..., :3] * al + np.array([8, 7, 18]) * sh[..., None] * (1 - al)) / np.maximum(out, 1e-3)
		return np.dstack([col, out * 255]).round().clip(0, 255).astype(np.uint8)
