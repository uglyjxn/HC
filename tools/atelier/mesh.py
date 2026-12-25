"""Bausteine für Blender: Steine, Profile, Bögen, Gefäße. Einheit = 100 Weltpixel.

Jedes Teil ist (Ecken, Flächen, Farbe). Ein Shape sammelt Teile und wird am Ende ein einziges Objekt,
die Farbe steht je Fläche im Attribut "col". Benachbarte Teile bekommen leicht andere Farben,
daran erkennt ink.py die Tuschelinien zwischen ihnen.
"""
import math

import bpy
import numpy as np
from scipy.spatial import ConvexHull

TAU = math.tau


def hexa(c):
	return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def turn(yaw=0, pitch=0, roll=0):
	a, b, c = (math.radians(x) for x in (yaw, pitch, roll))
	z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
	x = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
	y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
	return z @ x @ y


class Shape:
	def __init__(self, seed=1):
		self.rng = np.random.default_rng(seed)
		self.v, self.f, self.c, self.n = [], [], [], 0
		self.at = [(np.eye(3), np.zeros(3))]

	def u(self, a, b):
		return self.rng.uniform(a, b)

	def push(self, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, s=1.0):
		R, t = self.at[-1]
		self.at.append((R @ turn(yaw, pitch, roll) * s, R @ np.array(pos, float) + t))
		return self

	def __enter__(self):
		return self

	def __exit__(self, *_):
		self.at.pop()

	def add(self, v, f, col, vary=.07):
		R, t = self.at[-1]
		v = np.asarray(v, float) @ R.T + t
		c = hexa(col) if isinstance(col, str) else np.asarray(col, float)
		c = np.clip(c * (1 + self.rng.uniform(-vary, vary)) + self.rng.uniform(-.012, .012, 3), 0, 1)
		self.v.append(v)
		self.f += [[i + self.n for i in q] for q in f]
		self.c += [c] * len(f)
		self.n += len(v)

	# -------------------------------------------------------------- Formen
	def hull(self, pts, col, vary=.07):
		pts = np.asarray(pts, float)
		h = ConvexHull(pts, qhull_options='QJ')
		m = pts[h.vertices].mean(0)
		f = []
		for s in h.simplices:
			a, b, c = pts[s]
			f.append(list(s) if np.dot(np.cross(b - a, c - a), a - m) > 0 else list(s[::-1]))
		self.add(pts, f, col, vary)

	def stone(self, lo, hi, col, cut=.05, jit=.015, chip=.25, vary=.10):
		"""Quader mit gebrochenen Kanten. chip = Chance, dass eine Ecke weggeschlagen ist."""
		lo, hi = np.array(lo, float), np.array(hi, float)
		size = hi - lo
		cut = min(cut, size.min() * .3)
		p = []
		for i in range(8):
			k = np.array([i & 1, i >> 1 & 1, i >> 2 & 1])
			c = lo + size * k + self.rng.uniform(-jit, jit, 3)
			d = 1 - 2 * k
			e = cut * (self.u(2.2, 5) if self.rng.random() < chip else self.u(.6, 1.3))
			for a in range(3):
				q = c.copy()
				q[a] += d[a] * min(e * self.u(.7, 1.4), size[a] * .4)
				p.append(q)
		self.hull(p, col, vary)

	def box(self, lo, hi, col, cut=.02, vary=.05):
		self.stone(lo, hi, col, cut, 0, 0, vary)

	def prism(self, pts, y0, y1, col, vary=.05):
		"""Umriss in x/z, ausgezogen von y0 nach y1."""
		n = len(pts)
		a = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
		if a < 0:
			pts = pts[::-1]
		v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
		f = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
		self.add(v, f, col, vary)

	def slab(self, pts, z0, z1, col, vary=.05):
		"""Umriss in x/y, ausgezogen von z0 nach z1."""
		n = len(pts)
		a = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
		if a < 0:
			pts = pts[::-1]
		v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
		f = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
		self.add(v, f, col, vary)

	def lathe(self, prof, col, n=28, sq=0, lump=0.0, close=True, vary=.04):
		"""Drehkörper aus (Radius, Höhe). sq=4 macht ihn viereckig."""
		v, f = [], []
		k = sq or n
		ph = self.u(0, 9)
		for r, z in prof:
			for i in range(k):
				a = TAU * (i + .5) / k
				q = r * (math.sqrt(2) if sq == 4 else 1) * (1 + lump * math.sin(a * 3 + z * 5 + ph))
				v.append((math.cos(a) * q, math.sin(a) * q, z))
		m = len(prof)
		for j in range(m - 1):
			for i in range(k):
				f.append([j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i])
		if close:
			f += [list(range(k))[::-1], list(range((m - 1) * k, m * k))]
		self.add(v, f, col, vary)

	def tube(self, pts, r, col, n=8, vary=.03):
		pts = np.array(pts, float)
		r = np.broadcast_to(np.array(r, float), len(pts))
		v, f = [], []
		up = np.array([.13, .21, 1.0])
		for i, p in enumerate(pts):
			d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
			d /= np.linalg.norm(d) + 1e-9
			a = np.cross(d, up)
			if np.linalg.norm(a) < .1:
				a = np.cross(d, (1, 0, 0))
			a /= np.linalg.norm(a)
			b = np.cross(d, a)
			up = np.cross(a, d)
			v += [p + (a * math.cos(TAU * k / n) + b * math.sin(TAU * k / n)) * r[i] for k in range(n)]
		m = len(pts)
		for j in range(m - 1):
			f += [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for k in range(n)]
		f += [list(range(n))[::-1], list(range((m - 1) * n, m * n))]
		self.add(v, f, col, vary)

	def ring(self, c, R, r, col, axis='z', n=24, a0=0, a1=TAU):
		k = max(3, int(n * (a1 - a0) / TAU)) + 1
		t = np.linspace(a0, a1, k)
		q = {'z': lambda a: (math.cos(a), math.sin(a), 0), 'y': lambda a: (math.cos(a), 0, math.sin(a)), 'x': lambda a: (0, math.cos(a), math.sin(a))}[axis]
		self.tube([np.array(c) + np.array(q(a)) * R for a in t], r, col)

	def sweep(self, path, prof, col, n=(0, -1, 0), closed=False, vary=.04):
		"""Zieht ein Profil (außen, vor) an einem Weg in der Ebene mit Normale n entlang, für Bögen und Gesimse."""
		path = np.array(path, float)
		n = np.array(n, float)
		m, k = len(path), len(prof)
		v, f = [], []
		for i in range(m):
			d = path[(i + 1) % m if closed else min(i + 1, m - 1)] - path[(i - 1) % m if closed else max(i - 1, 0)]
			d /= np.linalg.norm(d)
			o = np.cross(d, n)
			v += [path[i] + o * a + n * b for a, b in prof]
		for j in range(m if closed else m - 1):
			q = (j + 1) % m
			f += [[j * k + i, j * k + (i + 1) % k, q * k + (i + 1) % k, q * k + i] for i in range(k)]
		if not closed:
			f += [list(range(k))[::-1], list(range((m - 1) * k, m * k))]
		self.add(v, f, col, vary)

	def chain(self, a, b, sag, n, r, col):
		a, b = np.array(a, float), np.array(b, float)
		for i in range(n):
			t = (i + .5) / n
			p = a + (b - a) * t - np.array((0, 0, sag * 4 * t * (1 - t)))
			d = (b - a) / n - np.array((0, 0, sag * 4 * (1 - 2 * t) / n))
			L = np.linalg.norm(d)
			d /= L
			s = np.cross(d, (0, 1, 0) if i % 2 else (0, .1, 1))
			s /= np.linalg.norm(s)
			self.tube([p + d * math.cos(q) * L * .72 + s * math.sin(q) * r * 2.1 for q in np.linspace(0, TAU, 11)], r * .62, col, 5)

	def cached(self, path, col, vary=0):
		d = np.load(path)
		self.add(d['v'], [q if q[2] != q[3] else q[:3] for q in d['f'].tolist()], col, vary)

	# -------------------------------------------------------------- Ausgabe
	def build(self, name, index=1, smooth=False):
		me = bpy.data.meshes.new(name)
		me.from_pydata(np.concatenate(self.v), [], self.f)
		at = me.attributes.new('col', 'FLOAT_COLOR', 'FACE')
		c = np.ones((len(self.c), 4), np.float32)
		c[:, :3] = self.c
		at.data.foreach_set('color', c.ravel())
		if smooth:
			me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
		me.validate()
		o = bpy.data.objects.new(name, me)
		o.pass_index = index
		bpy.context.collection.objects.link(o)
		return o


def arch(w, h, k=1.25, n=14, base=0.0):
	"""Spitzbogen als offener Weg: links unten, Scheitel, rechts unten. w = halbe Breite, h = Kämpferhöhe."""
	R = w * k * 1.0 + w * .55
	top = math.sqrt(max(R * R - (R - w) ** 2, 0))
	a1 = math.atan2(top, R - w)
	side = [((R - w) - math.cos(a) * R, h + math.sin(a) * R) for a in np.linspace(0, a1, n)]
	return [(-w, base)] + side + [(-x, z) for x, z in side[-2::-1]] + [(w, base)]
