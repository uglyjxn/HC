"""Kantige Bauteile für den neuen Stil: alles besteht aus geschnitzten Flächen mit harten Kanten, nichts verschmilzt weich."""
import math
import numpy as np
from scipy.spatial import ConvexHull
from forge import Figure, Palette, V, unit, euler
from rig import TAU


def split(v, f):
	"""Jede Fläche bekommt eigene Ecken, dadurch bleiben die Kanten hart. Außen ist außen."""
	v, f = np.asarray(v, float), np.asarray(f)
	a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
	if np.einsum('ij,ij->i', a - v.mean(0), np.cross(b - a, c - a)).sum() < 0:
		f = f[:, ::-1]
	return v[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)


def loft(path, w, d=None, n=6, side=(1, 0, 0), turn=0.0):
	"""Kantiger Körper entlang path. w = halbe Breite je Punkt (Richtung side), d = halbe Tiefe. n = Ecken des Querschnitts (4 = Raute)."""
	P = [V(p) for p in path]
	w = [w] * len(P) if np.isscalar(w) else list(w)
	d = w if d is None else [x * d for x in w] if np.isscalar(d) else list(d)
	T = [unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]
	v, f = [], []
	for p, t, a, b in zip(P, T, w, d):
		s = V(side) - (V(side) @ t) * t
		s = unit(s) if np.linalg.norm(s) > .05 else unit(np.cross(t, (0, 1, .1)))
		u = np.cross(t, s)
		for k in range(n):
			q = TAU * (k + turn) / n
			v.append(p + s * math.cos(q) * max(a, .02) + u * math.sin(q) * max(b, .02))
	for i in range(len(P) - 1):
		for k in range(n):
			a, b = i * n + k, i * n + (k + 1) % n
			f += [(a, b, b + n), (a, b + n, a + n)]
	m = len(v)
	v += [P[0], P[-1]]
	for k in range(n):
		f += [(m, (k + 1) % n, k), (m + 1, m - n + k, m - n + (k + 1) % n)]
	v, f = np.array(v), np.array(f)
	# Außenseite über das Volumen bestimmen
	a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
	if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
		f = f[:, ::-1]
	return v[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)


def blade(a, b, w, thick=.35, bend=(0, 0, 0), side=(1, 0, 0), belly=.35, root=.55, n=6):
	"""Spitze Klinge mit Grat: Kralle, Zacke, Feder, Horn, Stofflappen. belly = wo sie am breitesten ist."""
	a, b, k = V(a), V(b), V(bend)
	T = np.linspace(0, 1, n)
	W = [w * (root + (1 - root) * t / belly if t < belly else ((1 - t) / (1 - belly)) ** .85) for t in T]
	return loft([a + (b - a) * t + k * 4 * t * (1 - t) for t in T], W, [max(x * thick, .03) for x in W], 4, side)


def hull(pts, sym=False):
	p = np.array(pts, float)
	if sym:
		p = np.concatenate([p, p * V(-1, 1, 1)])
	h = ConvexHull(p)
	f = h.simplices.copy()
	n = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
	bad = np.einsum('ij,ij->i', n, h.equations[:, :3]) < 0
	f[bad] = f[bad][:, ::-1]
	return p[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)


def block(c, h, rot=(0, 0, 0), top=1.0, cut=.0):
	"""Quader, oben um den Faktor top breiter oder schmaler; cut schrägt die senkrechten Kanten an."""
	R, c, h = euler(*rot), V(c), V(h)
	p = []
	for z in (-1, 1):
		k = top if z > 0 else 1
		for x in (-1, 1):
			for y in (-1, 1):
				if cut:
					p += [(x * (1 - cut) * k, y * k, z), (x * k, y * (1 - cut) * k, z)]
				else:
					p.append((x * k, y * k, z))
	return hull((np.array(p) * h) @ R.T + c)


def slab(outline, thick, frame, keel=0.0):
	"""Platte aus einem Umriss [(x, z)], frame = (Mitte, Drehung). keel hebt die Mitte zu einem Grat an (nach vorn, -y)."""
	c, R = V(frame[0]), euler(*frame[1])
	o = np.array(outline, float)
	m = o.mean(0)
	n = len(o)
	v = [(x, -thick, z) for x, z in o] + [(x, thick, z) for x, z in o] + [(m[0], -thick - keel, m[1]), (m[0], thick, m[1])]
	f = []
	for i in range(n):
		j = (i + 1) % n
		f += [(i, j, 2 * n), (n + j, n + i, 2 * n + 1), (i, n + i, n + j), (i, n + j, j)]
	return split((np.array(v) @ R.T) + c, f)


def flip(shape):
	return shape[0] * V(-1, 1, 1), shape[1][:, ::-1]


def zig(x):
	"""Dreieckswelle -1..1 statt Sinus: Stofffalten mit scharfem Knick."""
	return 4 * abs((x / TAU + .25) % 1 - .5) - 1


def gown(top, bottom, r0, r1, folds=7, fold=.16, squash=.85, back=0.0, power=1.0, start=0.0):
	"""Rock mit Knickfalten."""
	def fn(u, q):
		a = -TAU * u
		r = (r0 + (r1 - r0) * q ** power) * (1 + fold * q ** .6 * zig(a * folds + start))
		return r * math.sin(a), -r * squash * math.cos(a) + back * q * q, top + (bottom - top) * q
	return fn


def spikes(n, depth=.35, seed=0):
	"""Saum aus großen, ungleichen Zacken."""
	r = np.random.default_rng(seed)
	d = r.uniform(.45, 1, n) * depth

	def fn(u):
		x = (u * n) % n
		i = int(x)
		return 1 - d[i] * abs(1 - 2 * (x - i))
	return fn


class Cut(Figure):
	"""Ergänzt eine vorhandene Figur (Skelett und Bewegung bleiben) um kantige Teile."""


def put(f, mat, bones, shapes, sym=False, deform=None, line=None):
	"""Setzt Teile an Knochen. Jede Form bekommt ihre eigene Tuschelinie. sym spiegelt auf die andere Seite."""
	if isinstance(shapes, tuple):
		shapes = [shapes]
	sw = lambda b: b[:-1] + {'L': 'R', 'R': 'L'}.get(b[-1], b[-1])
	for v, g in shapes:
		f._add(v, g, mat, bones, deform, line, False)
		if sym:
			bb = sw(bones) if isinstance(bones, str) else [sw(b) for b in bones]
			w, h = flip((v, g))
			f._add(w, h, mat, bb, deform, line, False)


def sheet(f, mat, bones, fn, nu, nv, deform=None, closed=False, cutout=None, inner=None):
	"""Stoffbahn mit harten Falten: jede Teilfläche behält ihre eigene Neigung."""
	n = len(f.parts)
	f.cloth(mat, bones, fn, nu, nv, deform, None, closed, cutout, inner)
	p = f.parts[n]
	g = p['f']
	p.update(v=p['v'][g].reshape(-1, 3), uv=p['uv'][g].reshape(-1, 2), w=p['w'][g].reshape(-1, p['w'].shape[1]), f=np.arange(g.size, dtype=np.int32).reshape(-1, 3))


def limbs(f, mat, upper, lower, w, d=1.0, n=6, side=(1, 0, 0), turn=0.0):
	"""Arme oder Beine: fünf Breiten von der Wurzel bis zum Gelenk, mit deutlichem Muskel und schmalem Gelenk."""
	for q in 'LR':
		a, b = f.joints[upper + q]
		c = f.joints[lower + q][1]
		put(f, mat, [upper + q, lower + q], loft([a, a + (b - a) * .4, b, b + (c - b) * .35, c], w, d, n, side, turn))


def hand(f, mat, claw, q, size=1.0, long=1.6, n=3, spread=.5, curl=.35, thumb=True):
	"""Große Pranke mit wenigen dicken Fingern."""
	a, t = f.joints['hand' + q]
	d = unit(t - a)
	s = 1 if q == 'L' else -1
	out = V(s, 0, 0)
	out = unit(out - (out @ d) * d)
	fw = V(0, -1, 0) - (V(0, -1, 0) @ d) * d
	fw = unit(fw)
	bone = 'hand' + q
	put(f, mat, bone, loft([a - d * .2, a + d * .5 * size, a + d * 1.25 * size], [.5 * size, .85 * size, .7 * size], .6, 6, fw))
	for i in range(n):
		o = fw * (i - (n - 1) / 2)
		b = a + d * 1.05 * size + o * .62 * size
		m = b + d * long * .45 * size + o * spread * .6 * size + out * .35 * size
		put(f, claw, bone, loft([b, m, b + d * long * size + o * spread * size - out * curl * size * long * .5], [.32 * size, .36 * size, .03], .8, 4, fw))
	if thumb:
		b = a + d * .5 * size + fw * .75 * size
		put(f, claw, bone, loft([b, b + fw * .5 * size + d * .4 * size, b + fw * .55 * size + d * 1.1 * size], [.3 * size, .3 * size, .03], .8, 4, out))


def foot(f, mat, r=.7, long=2.2, claws=None):
	for q in 'LR':
		p = f.joints['foot' + q][0]
		put(f, mat, 'foot' + q, hull([p + V(x * r, y, z) for x, y, z in ((-.7, .6, .3), (.7, .6, .3), (-.8, .7, -.85), (.8, .7, -.85), (-.9, -long * .75, -.85), (.9, -long * .75, -.85), (0, -long, -.85), (-.6, -.5, .3), (.6, -.5, .3), (0, -long * .7, -.3))]))
		if claws is not None:
			put(f, claws, 'foot' + q, [blade(p + V(x * r * .8, -long * .7, -.55), p + V(x * r * 1.4, -long - .9, -.85), .3, .8) for x in (-.8, 0, .8)])


class Tones(Palette):
	"""Vier flache Töne je Material: Schwarz, Schatten, Grundton, Licht."""

	def tone(self, name, dark, shade, base, light, glow=0.0):
		self.mat(name, f'{dark} {shade} {shade} {base} {light} {light}', 0, 1, 0, 0, glow)
		return self.names[name]

	def glow(self, name, edge, body, bright, core=None):
		core = core or ''.join('%02x' % round(int(bright[i:i + 2], 16) * .7 + 76) for i in (0, 2, 4))
		self.mat(name, f'{edge} {body} {bright} {core} {core} ffffff', 0, 1, 0, 0, 1.0)
		return self.names[name]


def bare(a, scale=None, rim='', dissolve='ffffff'):
	"""Nimmt Skelett und Bewegung einer bestehenden Figur und entfernt ihren Körper."""
	f = a.fig
	f.parts = []
	if scale:
		f.scale = scale
	return f, Tones(rim=rim, dissolve=dissolve)
