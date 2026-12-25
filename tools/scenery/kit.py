"""Baukasten der Kulissen: Materialien und wiederkehrende Bauteile, alles kantig (chisel.py)."""
import math
import random

import numpy as np

import chisel
from chisel import ABOVE, DENSITY, FRONT, GAME, TAU, Figure, Palette, Solid, V, around, ball, box, cyl, euler, faces, hull, join, lathe, prism, ring, rock, spike, sweep, tube, unit  # noqa: F401

# Sechs Stufen: Schwarz, Schatten, Halbton, Grundton, Licht, Kantenlicht. Schatten kippen im Farbton (Stein ins Violette,
# Holz ins Weinrote), statt nur dunkler zu werden. Stein bleibt entsättigt, damit Figuren und Lichter führen.
MATS = {
	'stone': '120e22 2e2648 4e4470 6e6698 9c96c0 dcd8f2',
	'dark': '0c0a1a 1f1a36 362e54 504870 746e98 b0accf',
	'pale': '17152c 3a3660 686690 9698b6 c8cad6 fff8e8',
	'statue': '14132a 34325a 5e6088 8c94b2 bcc6d6 f4f6f0',
	'moss': '06181c 0e3a38 1a6448 38904c 7cc45c d4f088',
	'wood': '16091a 3e1626 702a28 a8502c d8843c ffc874',
	'plank': '12081a 30132a 5a242e 86402e b4683c e8a860',
	'gold': '240c1c 6c2a1c b0641c eca430 ffdc64 fffbd0',
	'iron': '080a1a 1a2042 323e66 566a92 8ea8c4 e4f6ff',
	'verdigris': '06141c 0e3a40 1a6a5c 389c78 7cd098 e4fcc0',
	'brick': '180820 44182e 7c3034 b4543c e08850 ffcc88',
	'bone': '1c1230 4c3a5c 8c7884 d0bca0 f4e8c4 ffffff',
	'red': '1c0424 540a34 941a36 d0343a f46848 ffc080',
	'cream': '281634 62445c a07c70 dcbc88 faeab8 ffffff',
	'awnred': '1a0424 4c0c34 861a38 be3238 e4603e ffb070',
	'awncream': '241634 5a4460 947870 ceac84 f0dca8 fff8dc',
	'teal': '02142a 06344c 0c6470 18a094 58dcb8 c8ffe0',
	'violet': '0c0428 2a1058 4e2490 8044c4 b47cec ecc8ff',
	'green': '04161e 0a3e38 146c46 2ca454 74dc68 dcffa0',
	'apple': '28041c 700c2c b81c2c f04434 ff8854 ffe0a0',
	'orange': '30081c 842418 cc541c f89030 ffc85c fff4b4',
	'snow': '2a3a78 5878c0 8cb0e4 c4e0fa f0fbff ffffff',
	'wax': '341a34 88505c c8987c f4dca8 fff8d4 ffffff',
	'void': '04030c 06050f 0a0816 0e0c1c 121026 1a1834',
	'water': '042c50 0a6080 109cac 30d4c4 98f8dc ffffff',
}
GLOW = {
	'fire': 'f03c14 ff7c18 ffb82c ffec70 fffcd0', 'ember': 'b01c14 ec4c14 ff8c20 ffc848 fff4a0', 'lamp': 'f07c14 ffa428 ffd050 fff090 fffce0',
	'ghost': '08a880 20e0a0 70fcc8 d0ffec ffffff', 'arcane': '7c20e0 a850ff d090ff f4d8ff ffffff',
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
		self.cast = 0.0
		self.foot = .10
		self.line = 1.0

	def mat(self, name):
		if name not in self.m:
			if name in GLOW:
				self.m[name] = self.pal.mat(name, GLOW[name], 0, 1, 0, 0, 1.0)
			else:
				self.m[name] = self.pal.mat(name, MATS[name], 0, 1, 0, 0, 0)
		return self.m[name]

	def fuse(self, mat, prims, k=0, res=0):
		"""Ein Körper: exakt vereinigt, innen keine Tuschelinie, nur gemalte Kanten."""
		m = join(prims)
		if m is not None and not m.is_empty():
			self.fig._add(*faces(m), self.mat(mat), 'root', None, None, False)

	def each(self, mat, prims, res=0):
		"""Jeder Grundkörper für sich, mit eigener Tuschekante."""
		for p in prims:
			self.fuse(mat, [p])

	def sheet(self, mat, fn, nu=16, nv=16, inner=None, facet=True):
		"""Stoffbahn aus großen Teilflächen. nu, nv = Stützpunkte."""
		if facet:
			nu, nv = max(3, min(nu, 5 + nu // 5)), max(3, min(nv, 3 + nv // 6))
		n = len(self.fig.parts)
		self.fig.cloth(self.mat(mat), 'root', fn, nu, nv, inner=None if inner is None else self.mat(inner))
		p = self.fig.parts[n]
		g = p['f']
		# Beide Dreiecke eines Vierecks teilen eine Neigung.
		v = p['v'][g].reshape(-1, 3)
		p.update(v=v, uv=p['uv'][g].reshape(-1, 2), w=np.ones((len(v), 1)), f=np.arange(len(v), dtype=np.int32).reshape(-1, 3))

	def u(self, a, b):
		return self.rng.uniform(a, b)

	# ------------------------------------------------------------ Bauteile
	def wall(self, x0, x1, y, depth, tops, mat='stone', course=2.3, brick=4.2, z0=0.0, axis='x', skip=None, alt=None, rough=.3):
		"""Quadermauer aus wenigen großen Steinen. tops(x) = Höhe an der Stelle (für Ruinen)."""
		z, row = z0, 0
		while z < 60:
			h = course * self.u(.85, 1.15)
			x = x0 - (brick * .5 if row % 2 else 0)
			any_ = False
			while x < x1 - .3:
				w = brick * self.u(.7, 1.3)
				a, b = max(x, x0), min(x + w, x1)
				if x1 - b < 1.4:
					b = x1
				mid = (a + b) / 2
				if b - a > .7 and z + h * .5 < tops(mid) and not (skip and skip(mid, z + h / 2)):
					any_ = True
					o = self.u(-.25, .25)
					c = (mid, y + depth / 2 + o, z + h / 2) if axis == 'x' else (y + depth / 2 + o, mid, z + h / 2)
					s = ((b - a) / 2 - .05, depth / 2, h / 2 - .04)
					if axis != 'x':
						s = (s[1], s[0], s[2])
					self.each(alt if alt and self.rng.random() < .2 else mat, [rock(c, s, (0, self.u(-1, 1), self.u(-2, 2)), rough)])
				x = b if b == x1 else x + w
			z += h
			row += 1
			if not any_:
				break

	def rubble(self, cx, cy, rx, ry, n, size=(.6, 1.5), mat='stone', z=0.0, pile=0.0):
		for _ in range(max(3, n * 2 // 3)):
			a, r = self.u(0, TAU), math.sqrt(self.rng.random())
			s = self.u(*size) * 1.2
			x, y = cx + math.cos(a) * r * rx, cy + math.sin(a) * r * ry
			self.each(mat, [rock((x, y, z + s * .5 + pile * (1 - r)), (s, s * self.u(.6, .9), s * self.u(.5, .85)), (self.u(-24, 24), self.u(-24, 24), self.u(0, 180)), .5)])

	def snow(self, x, y, z, rx, ry, h=.9, n=5):
		"""Schneeplatte: vieleckig, flach, mit Schräge und zwei Zapfen nach vorn."""
		h *= 1.1
		k = 7
		q = self.u(0, TAU)
		low, topp = [], []
		for i in range(k):
			a = q + TAU * (i + self.u(-.25, .25)) / k
			r = self.u(.82, 1.12)
			low.append((x + math.cos(a) * rx * r, y + math.sin(a) * ry * r, z - .15))
			topp.append((x + math.cos(a) * rx * r * .66 - rx * .06, y + math.sin(a) * ry * r * .66 + ry * .08, z + h * self.u(.8, 1.05)))
		self.fuse('snow', [hull(low + topp)] + [hull([(x + d - w, y - ry * .7, z + h * .3), (x + d + w, y - ry * .7, z + h * .3), (x + d, y - ry * .6, z - .1), (x + d - w * .7, y - ry * 1.0, z + .1), (x + d + w * .7, y - ry * 1.0, z + .1), (x + d + w * .2, y - ry * 1.02, z - l)]) for d, w, l in ((-rx * .4, rx * .24, .8 + h * .4), (rx * .3, rx * .3, .5 + h * .3))])

	def flame(self, x, y, z, s=1.0, mat='fire', lean=.0):
		"""Zwei Zungen, rautenförmig."""
		self.fuse(mat, [sweep([(x, y, z), (x - .06 * s, y, z + .75 * s), (x + .1 * s + lean, y, z + 1.5 * s), (x + lean, y, z + 2.5 * s)], [.2 * s, .52 * s, .3 * s, .02], 4)])

	def candle(self, x, y, z, h, r=.42, mat='fire'):
		self.fuse('wax', [cyl((x, y, z), (x, y, z + h), r * 1.25, r * 1.05, 0, 6), cyl((x, y, z), (x, y, z + .25), r * 2.0, r * 1.7, 0, 7), spike((x + r * .8, y - r * .8, z + h), (x + r * .9, y - r * .9, z + h * .45), r * .5)])
		self.flame(x, y, z + h + .05, .95, mat)

	def candles(self, x, y, z, heights, step=1.25, mat='fire'):
		for i, h in enumerate(heights):
			self.candle(x + (i - (len(heights) - 1) / 2) * step * 1.08, y + (i % 2) * .8, z, h, mat=mat)

	def lantern(self, x, y, z, s=1.0, light='lamp', metal='iron'):
		"""Laterne, z = Unterkante. Sechs Scheiben, steiler spitzer Hut."""
		h = 3.7 * s
		self.each(light, [cyl((x, y, z + .3 * s), (x, y, z + h), 1.0 * s, 1.55 * s, 0, 6)])
		bars = [sweep([(x + math.cos(a) * 1.05 * s, y + math.sin(a) * 1.05 * s, z + .1 * s), (x + math.cos(a) * 1.62 * s, y + math.sin(a) * 1.62 * s, z + h)], [.17 * s] * 2, 4) for a in np.arange(6) * TAU / 6 + .01]
		self.fuse(metal, bars + [cyl((x, y, z - .15 * s), (x, y, z + .4 * s), .9 * s, 1.2 * s, 0, 6)])
		self.fuse(metal, [cyl((x, y, z + h), (x, y, z + h + .3 * s), 1.95 * s, 1.8 * s, 0, 6), cyl((x, y, z + h + .25 * s), (x, y, z + h + 2.3 * s), 1.6 * s, .2 * s, 0, 6), spike((x, y, z + h + 1.9 * s), (x, y, z + h + 3.3 * s), .32 * s)])

	def skull(self, x, y, z, s=1.0, yaw=0):
		"""Schädel wie bei den Figuren: große Stirn, kantige Augenhöhlen, kurzer Kiefer."""
		R = euler(0, 0, yaw)
		w = lambda pts: hull(V(x, y, z) + (np.array(pts, float) * s) @ R.T)
		both = lambda pts: pts + [(-a, b, c) for a, b, c in pts]
		top = w(both([(.62, -.95, 1.0), (.5, -.9, 1.75), (1.05, -.2, 1.0), (.95, -.1, 1.85), (.75, .8, 1.0), (.5, .3, 2.35), (.45, -.45, 2.2), (.55, -.9, .72)]))
		jaw = w(both([(.62, -.95, .75), (.42, -1.02, .0), (.7, -.1, .75), (.45, -.3, .05)]))
		eye = lambda k: w([(k * a, b, c) for a, b, c in ((.13, -1.6, 1.0), (.62, -1.6, .88), (.68, -1.6, 1.38), (.22, -1.6, 1.28), (.13, -.6, 1.0), (.62, -.6, .88), (.68, -.6, 1.38), (.22, -.6, 1.28))]).cut()
		nose = w([(-.13, -1.6, .62), (.13, -1.6, .62), (0, -1.6, .9), (-.13, -.7, .62), (.13, -.7, .62), (0, -.7, .9)]).cut()
		self.fuse('bone', [top, jaw, eye(1), eye(-1), nose] + ([w([(q - .035, -1.6, -.1), (q + .035, -1.6, -.1), (q - .035, -1.6, .34), (q + .035, -1.6, .34), (q - .035, -.8, -.1), (q + .035, -.8, -.1), (q - .035, -.8, .34), (q + .035, -.8, .34)]).cut() for q in (-.2, .0, .2)] if s > 1.2 else []))
		self.fuse('void', [w(both([(.6, -.62, .6), (.6, -.62, 1.5), (.5, .2, 1), (.3, -.6, .5)]))])

	def wheel(self, x, y, z, r, normal=(0, -1, 0), spokes=8, wood='wood', rim='iron', thick=.38):
		n = unit(normal)
		a, b = around(n)
		c = V(x, y, z)
		k = 10 if r < 3 else 12
		self.fuse(rim, [ring(c, n, r, thick * .9, .7, k)])
		self.fuse(wood, [ring(c, n, r - thick * 1.4, thick * 1.0, .7, k)])
		spokes = min(spokes, 6)
		self.each(wood, [sweep([c, c + (a * math.cos(t) + b * math.sin(t)) * (r - thick * 1.6)], [.42, .3], 4) for t in np.arange(spokes) * TAU / spokes + .2])
		self.each(rim, [cyl(c - n * .45, c + n * .8, .95, .6, 0, 6)])

	def rose(self, c, r, normal=(0, -1, 0), mat='gold', petals=8, t=.16):
		"""Rosette als Stern aus Rauten im Reif."""
		n = unit(normal)
		a, b = around(n)
		c = V(c)
		p = [ring(c, n, r, t * 1.6, 1, 16)]
		petals = 8 if petals > 6 else petals
		for i in range(petals):
			q = TAU * i / petals
			d = a * math.cos(q) + b * math.sin(q)
			e = np.cross(n, d)
			L = r * (.98 if i % 2 == 0 else .66)
			w = r * .17
			p.append(hull([c + d * L, c + d * r * .3 + e * w, c + d * r * .3 - e * w, c + d * r * .3 + n * t * 2.4, c, c + d * r * .3 - n * t]))
		self.fuse(mat, p)

	def chain(self, a, b, n, r=.3, mat='iron'):
		a, b = V(a), V(b)
		n = max(2, n * 2 // 3)
		for i in range(n):
			self.each(mat, [ring(a + (b - a) * i / max(1, n - 1), (i % 2, 1 - i % 2, 0), r * 1.35, r * .5, 1, 6)])

	def ivy(self, pts, n=26, mat='moss', spread=.8, size=.42):
		"""Ranke mit spitzen Blättern."""
		pts = [V(p) for p in pts]
		self.fuse(mat, [sweep(pts, [.16] * len(pts), 4)])
		for _ in range(max(5, n // 2)):
			i = self.rng.randrange(len(pts) - 1)
			q = pts[i] + (pts[i + 1] - pts[i]) * self.rng.random() + V(self.u(-spread, spread), -.3 - self.u(0, .3), self.u(-spread, spread))
			s = size * self.u(1.2, 2.1)
			t = self.u(-1.1, 1.1)
			d, e = V(math.sin(t), -.15, -math.cos(t)), V(math.cos(t), 0, math.sin(t))
			self.each(mat, [hull([q - d * s * .8, q + d * s * 1.2, q + e * s * .75, q - e * s * .75, q + V(0, -.35 * s, 0), q + V(0, .1, 0)])])

	def awning(self, x0, x1, back, front, a, b, stripes, ends='gold'):
		"""Markise aus wenigen breiten Bahnen mit spitzen Zungen. back/front = (y, z)."""
		stripes = min(stripes, 7)
		w = (x1 - x0) / stripes
		mid = (x0 + x1) / 2
		for i in range(stripes):
			def fn(u, v, i=i):
				x = x0 + w * (i + u)
				t = min(v / .75, 1)
				y = back[0] + (front[0] - back[0]) * t
				z = back[1] + (front[1] - back[1]) * t - .9 * (1 - abs(2 * t - 1)) - .5 * (1 - abs(2 * u - 1))
				if v > .75:
					q = (v - .75) / .25
					z -= q * (1.0 + 2.2 * (1 - abs(2 * u - 1)))
					y -= q * .3
				return (x + (x - mid) * .07 * t, y, z)
			self.sheet(a if i % 2 == 0 else b, fn, 3, 5, facet=False)

	def floorshadow(self, *_a):
		"""Der Schatten entsteht aus der Form selbst."""
		self.cast = 1.0

	def image(self, scale, half, top, bottom, yaw=0, cam=GAME, outline=True):
		self.fig.scale = scale
		return chisel.render(self.fig, self.pal, yaw, half, top, bottom, cam, self.cast, self.line, self.foot, outline)
