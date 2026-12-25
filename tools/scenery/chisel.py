"""Kulissenschmiede: kantige Körper aus echter Flächengeometrie statt gerundeter Verschmelzung.

Ersetzt für die Umgebung den alten Weg über Abstandsfelder (tools/bestiary/forge.py). Jeder Grundkörper ist ein
Vielflächner mit wenigen, großen Flächen. Vereinigen und Ausschneiden rechnet manifold3d exakt, deshalb bleiben
alle Kanten scharf. render() malt daraus wie die Figuren (tools/bestiary/ink.py): flache Töne, schwarze Schatten,
gemalte Kantenlichter auf jeder Bruchkante, farbiges Gegenlicht, Tusche und ein harter Schlagschatten am Boden.

Modellraum wie bei den Figuren: x = rechts, -y = zum Betrachter, z = oben, Elias ist rund 18 hoch.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from manifold3d import Manifold, Mesh
from numba import njit

sys.path.append(str(Path(__file__).resolve().parents[1] / 'bestiary'))
from forge import DENSITY, F, GROUND, INK, LIGHT, SS, UP, Figure, Palette, V, euler, noise, raster, unit  # noqa: E402,F401
from ink import disk, shift  # noqa: E402

TAU = math.tau
FRONT = (.0001, 1.0)	# Kamera genau von vorn (Wände)
ABOVE = (1.0, .0001)	# Kamera genau von oben (Stege, Teller)
GAME = (GROUND, UP)
CAST = V(.24, .06)		# Schlagschatten am Boden je Höheneinheit


# ------------------------------------------------------------------ Grundkörper
class Solid:
	def __init__(self, m):
		self.m, self.neg = m, False

	def cut(self):
		self.neg = True
		return self

	def soft(self, _k):
		return self


def jitter(c, i=0):
	"""Fester Zufall aus der Lage, damit Nachbarn nicht dieselben Flächen zeigen."""
	x = math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719 + i * 4.1414) * 43758.5453
	return x - math.floor(x)


def hull(points):
	return Solid(Manifold.hull_points(np.asarray(points, np.float64)))


def mesh(v, f):
	v, f = np.asarray(v, np.float32), np.asarray(f, np.uint32)
	a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
	if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
		f = f[:, ::-1].copy()
	m = Manifold(Mesh(v, f))
	if m.is_empty():
		raise ValueError('Netz nicht geschlossen: %s' % m.status())
	return Solid(m)


def ball(c, r, rot=(0, 0, 0)):
	"""Geschliffener Stein statt Kugel."""
	c, r = V(c), V([r] * 3 if np.isscalar(r) else r)
	big = max(r)
	n = 6 if big < .7 else 7 if big < 2 else 8
	rings = ((-.72, .69), (.0, 1.03), (.70, .72)) if big > 1.1 else ((-.5, .87), (.5, .87))
	q = jitter(c) * TAU
	p = [(math.cos(q + TAU * (k + .5 * i) / n) * w, math.sin(q + TAU * (k + .5 * i) / n) * w, z) for i, (z, w) in enumerate(rings) for k in range(n)]
	p += [(0, 0, 1), (0, 0, -1)]
	return hull((np.array(p) * r) @ euler(*rot).T + c)


def box(c, h, rot=(0, 0, 0), bevel=.1, taper=0.0):
	"""Quader mit gebrochenen Kanten. taper: Breite oben gegenüber unten (Anteil)."""
	c, h = V(c), V(h)
	b = min(bevel * 1.25, min(h) * .8)
	p = []
	for s in np.array(np.meshgrid((-1, 1), (-1, 1), (-1, 1))).T.reshape(-1, 3):
		if b < .07:
			p.append(s * h)
		else:
			p += [s * (h - V(b, 0, 0)), s * (h - V(0, b, 0)), s * (h - V(0, 0, b))]
	p = np.array(p)
	if taper:
		p[:, :2] *= np.maximum(1 + taper * p[:, 2:3] / h[2], .05)
	return hull(p @ euler(*rot).T + c)


def rock(c, h, rot=(0, 0, 0), rough=.3):
	"""Behauener Stein: jede Ecke ist anders abgeschlagen."""
	c, h = V(c), V(h)
	p = []
	for i, s in enumerate(np.array(np.meshgrid((-1, 1), (-1, 1), (-1, 1))).T.reshape(-1, 3)):
		for a in range(3):
			d = V(0, 0, 0)
			d[a] = min(h[a] * 1.2, min(h) * 2) * rough * (.25 + 1.2 * jitter(c, i * 3 + a))
			p.append(s * (h - d))
	return hull(np.array(p) @ euler(*rot).T + c)


def sides_for(r):
	return 5 if r < .45 else 6 if r < 1.1 else 8 if r < 4 else 10 if r < 7 else 12


def around(d):
	e = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
	return e, np.cross(d, e)


def cyl(a, b, ra, rb=None, bevel=.08, sides=0, flat=None):
	"""Kantiger Kegelstumpf."""
	a, b = V(a), V(b)
	rb = ra if rb is None else rb
	L = np.linalg.norm(b - a)
	d = (b - a) / L
	e, g = around(d)
	n = sides or sides_for(max(ra, rb))
	n = min(n, 12)
	k = 1 / math.cos(math.pi / n) if sides else 1.03
	p = []
	c = min(bevel * 1.2, L * .4)
	for t, r in ((0, ra), (1, rb)):
		o = a + d * L * t
		for i in range(n):
			w = TAU * (i + .5) / n
			ray = (e * math.cos(w) + g * math.sin(w) * (flat or 1)) * k
			if c > .1 and r > c * 2:
				p += [o + ray * (r - c), o + ray * r + d * c * (1 if t == 0 else -1)]
			else:
				p.append(o + ray * max(r, .01))
	return hull(p)


def sweep(P, R, n, flat=None, turn=.5):
	"""Kantiger Schlauch mit mitgeführtem Querschnitt, offen oder geschlossen."""
	P = [V(p) for p in P]
	loop = len(P) > 3 and np.linalg.norm(P[0] - P[-1]) < 1e-6
	if loop:
		P, R = P[:-1], list(R)[:-1]
	N = len(P)
	pick = lambda i: P[i % N] if loop else P[min(max(i, 0), N - 1)]
	T = [unit(unit(pick(i + 1) - P[i] if np.linalg.norm(pick(i + 1) - P[i]) > 1e-9 else P[i] - pick(i - 1)) + unit(P[i] - pick(i - 1) if np.linalg.norm(P[i] - pick(i - 1)) > 1e-9 else pick(i + 1) - P[i])) for i in range(N)]
	first = unit(flat[0]) if flat else None
	e = first - (first @ T[0]) * T[0] if flat and np.linalg.norm(first - (first @ T[0]) * T[0]) > .05 else around(T[0])[0]
	v = []
	for p, t, r in zip(P, T, R):
		if flat and np.linalg.norm(first - (first @ t) * t) > .05:
			e = first
		e = unit(e - (e @ t) * t)
		g = np.cross(t, e)
		for k in range(n):
			w = TAU * (k + turn) / n
			v.append(p + e * math.cos(w) * max(r, .015) * (flat[1] if flat else 1) + g * math.sin(w) * max(r, .015))
	f = []
	for i in range(N if loop else N - 1):
		j = (i + 1) % N
		for k in range(n):
			a, b, c, d = i * n + k, i * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k
			f += [(a, b, c), (a, c, d)]
	if not loop:
		m = len(v)
		v += [P[0], P[-1]]
		for k in range(n):
			f += [(m, (k + 1) % n, k), (m + 1, (N - 1) * n + k, (N - 1) * n + (k + 1) % n)]
	return mesh(v, f)


def thin(points, radii, tol):
	"""Lässt Zwischenpunkte weg, die kaum abweichen: weniger, längere Flächen."""
	keep = [0]
	for i in range(1, len(points) - 1):
		a, b, c = points[keep[-1]], points[i], points[i + 1]
		x, y = unit(b - a), unit(c - b)
		if np.linalg.norm(b - a) > tol and x @ y < .995 or abs(radii[i] - radii[keep[-1]]) > max(radii) * .3 and np.linalg.norm(b - a) > tol:
			keep.append(i)
	return keep + [len(points) - 1]


def tube(points, radii, flat=None, n=0):
	pts = [V(p) for p in points]
	if np.isscalar(radii):
		radii = [radii] * len(pts)
	if len(pts) > 5:
		keep = thin(pts, radii, max(radii) * 1.6)
		pts, radii = [pts[i] for i in keep], [radii[i] for i in keep]
	return sweep(pts, radii, n or (4 if max(radii) < .3 else 5 if max(radii) < .7 else 6), flat)


def ring(c, axis, R, r, squash=1.0, n=0):
	c, d = V(c), unit(axis)
	e, g = around(d)
	n = n or (8 if R < 1 else 12 if R < 3.5 else 18 if R < 9 else 26)
	s = 4 if r < .5 else 6
	v = []
	for i in range(n):
		a = TAU * (i + .5) / n
		ray = e * math.cos(a) + g * math.sin(a)
		for k in range(s):
			w = TAU * (k + .5) / s
			v.append(c + ray * (R + math.cos(w) * r * 1.15) + d * math.sin(w) * r * 1.15 / squash)
	f = []
	for i in range(n):
		j = (i + 1) % n
		for k in range(s):
			q = (k + 1) % s
			f += [(i * s + k, i * s + q, j * s + q), (i * s + k, j * s + q, j * s + k)]
	return mesh(v, f)


def spike(a, b, r, bend=(0, 0, 0), flat=None, n=0):
	a, b, w = V(a), V(b), V(bend)
	T = np.linspace(0, 1, 4 if np.linalg.norm(w) > 0 else 2)
	return sweep([a + (b - a) * t + w * 4 * t * (1 - t) for t in T], [r * (1 - t) ** .8 for t in T], n or 4, flat)


def prism(outline, y0, y1):
	"""Umriss [(x, z)] entlang y ausgezogen."""
	from manifold3d import CrossSection
	o = np.array(outline, np.float64)
	if np.cross(np.append(o, np.zeros((len(o), 1)), 1), np.append(np.roll(o, -1, 0), np.zeros((len(o), 1)), 1))[:, 2].sum() < 0:
		o = o[::-1]
	m = Manifold.extrude(CrossSection([o]), y1 - y0)
	# (x, y, z) -> (x, y0 .. y1, z)
	return Solid(m.transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0]], np.float64)))


def lathe(profile, c=(0, 0, 0), n=12, rot=(0, 0, 0), turn=.5, wave=None):
	"""Drehkörper aus einem Profil [(Radius, z)] von unten nach oben."""
	v, f = [], []
	for r, z in profile:
		for k in range(n):
			w = TAU * (k + turn) / n
			q = max(r, .02) * (wave(w) if wave else 1)
			v.append((math.cos(w) * q, math.sin(w) * q, z))
	N = len(profile)
	for i in range(N - 1):
		for k in range(n):
			a, b, c2, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k
			f += [(a, b, c2), (a, c2, d)]
	v += [(0, 0, profile[0][1]), (0, 0, profile[-1][1])]
	m = N * n
	for k in range(n):
		f += [(m, (k + 1) % n, k), (m + 1, (N - 1) * n + k, (N - 1) * n + (k + 1) % n)]
	return mesh(np.array(v) @ euler(*rot).T + V(c), f)


def join(prims):
	"""Vereinigt der Reihe nach, Ausschnitte wirken auf alles davor."""
	m = None
	run = []
	from manifold3d import OpType
	for p in prims:
		if p.neg:
			if run:
				u = Manifold.batch_boolean(run, OpType.Add)
				m = u if m is None else m + u
				run = []
			m = m - p.m
		else:
			run.append(p.m)
	if run:
		u = Manifold.batch_boolean(run, OpType.Add) if len(run) > 1 else run[0]
		m = u if m is None else m + u
	return m


def faces(m):
	"""Jede Fläche mit eigenen Ecken: nichts wird weich gerechnet."""
	q = m.to_mesh()
	v, f = np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts)
	return v[f].reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)


# ------------------------------------------------------------------ Bild
@njit(cache=True, fastmath=True)
def surface(idx, b0, b1, f, n, v, both, sh, shz, so, ss, bias, L, VW, tone_lo, tone_hi, height, foot):
	H, W = idx.shape
	N = np.zeros((H, W, 3), np.float32)
	P = np.zeros((H, W, 3), np.float32)
	tone = np.zeros((H, W), np.uint8)
	back = np.zeros((H, W), np.uint8)
	for y in range(H):
		for x in range(W):
			i = idx[y, x]
			if i < 0:
				continue
			a, b, c = f[i]
			p, q = b0[y, x], b1[y, x]
			r = 1 - p - q
			nx, ny, nz = n[a, 0], n[a, 1], n[a, 2]
			if both[i] and nx * VW[0] + ny * VW[1] + nz * VW[2] < 0:
				nx, ny, nz = -nx, -ny, -nz
				back[y, x] = 1
			N[y, x, 0], N[y, x, 1], N[y, x, 2] = nx, ny, nz
			wx = v[a, 0] * p + v[b, 0] * q + v[c, 0] * r
			wy = v[a, 1] * p + v[b, 1] * q + v[c, 1] * r
			wz = v[a, 2] * p + v[b, 2] * q + v[c, 2] * r
			P[y, x, 0], P[y, x, 1], P[y, x, 2] = wx, wy, wz
			sx = int((wx * sh[0, 0] + wy * sh[0, 1] + wz * sh[0, 2]) * ss + so)
			sy = int((wx * sh[1, 0] + wy * sh[1, 1] + wz * sh[1, 2]) * ss + so)
			d = wx * L[0] + wy * L[1] + wz * L[2]
			lit = not (0 <= sx < shz.shape[1] and 0 <= sy < shz.shape[0] and shz[sy, sx] > d + bias)
			e = nx * L[0] + ny * L[1] + nz * L[2]
			# Große Flächen brechen in einer schrägen Kante um statt in Flecken.
			e += (noise(wx * .16 + 3, wy * .16, (wz + wx * .7) * .16) - .5) * .10
			t = 3 if e > tone_hi else 2 if e > tone_lo else 1
			if e < -.05:
				t = 0
			if not lit:
				t = 0 if e < .25 else 1
			if wz < height * foot + (noise(wx * .5, wy * .5, 0.) - .5) * height * .05 and t > 0:
				t -= 1
			tone[y, x] = t
	return N, P, tone, back


@njit(cache=True, fastmath=True)
def creases(L, N, P, tone, w, lx, ly, lz):
	"""1 = helle Bruchkante, 2 = Kehle. w = Strichbreite in Bildpunkten."""
	H, W = L.shape
	out = np.zeros((H, W), np.uint8)
	for y in range(H):
		for x in range(W):
			l = L[y, x]
			if l == 0:
				continue
			nx, ny, nz = N[y, x, 0], N[y, x, 1], N[y, x, 2]
			own = nx * lx + ny * ly + nz * lz
			for k in range(8):
				dx = (1, -1, 0, 0, 1, -1, 1, -1)[k]
				dy = (0, 0, 1, -1, 1, -1, -1, 1)[k]
				for s in range(1, w + 1):
					xx, yy = x + dx * s, y + dy * s
					if not (0 <= xx < W and 0 <= yy < H) or L[yy, xx] != l:
						break
					c = nx * N[yy, xx, 0] + ny * N[yy, xx, 1] + nz * N[yy, xx, 2]
					if c < .93:
						px, py, pz = P[yy, xx, 0] - P[y, x, 0], P[yy, xx, 1] - P[y, x, 1], P[yy, xx, 2] - P[y, x, 2]
						bend = px * nx + py * ny + pz * nz
						dist = math.sqrt(px * px + py * py + pz * pz) + 1e-6
						if bend < -.02 * dist:
							other = N[yy, xx, 0] * lx + N[yy, xx, 1] * ly + N[yy, xx, 2] * lz
							if own > other + .04 and tone[y, x] >= 2 and out[y, x] == 0:
								out[y, x] = 1
						elif bend > .10 * dist and s <= max(1, w // 2):
							out[y, x] = 2
						break
	return out


def render(fig, pal, yaw, half, top, bottom, cam=GAME, cast=0.0, line=1.0, foot=.10, outline=True):
	"""half, top, bottom in Spielpixeln um den Fußpunkt, Ergebnis doppelt so groß (RGBA)."""
	ground, up = cam
	v, f, n, _rest, mat, lines, both = fig.posed(dict(rot={}), yaw)
	view = unit((0, -up, ground)).astype(F)
	s = fig.scale * DENSITY * SS
	W, H = int(2 * half * DENSITY * SS), int((top + bottom) * DENSITY * SS)
	ox, oy = W / 2, top * DENSITY * SS
	sx = (v[:, 0] * s + ox).astype(F)
	sy = (oy - (v[:, 1] * ground + v[:, 2] * up) * s).astype(F)
	z, idx, b0, b1 = raster(sx, sy, (-v[:, 1] * up + v[:, 2] * ground).astype(F), f, W, H)
	e1 = unit(np.cross(LIGHT, (0, 0, 1)))
	sh = np.stack([e1, np.cross(LIGHT, e1)]).astype(F)
	span = np.abs(v @ sh.T).max() + 1
	res = 1400
	ss, so = res / 2 / span, res / 2
	shz = raster((v @ sh[0] * ss + so).astype(F), (v @ sh[1] * ss + so).astype(F), (v @ LIGHT).astype(F), f, res, res)[0]
	N, P, tone, back = surface(idx, b0, b1, f, n, v, both, sh, shz, so, ss, max(.35, 2.2 / ss), LIGHT, view, .34, .63, fig.height, foot)
	keep = idx >= 0
	fi = np.maximum(idx, 0)
	L = np.where(keep, lines[fi], 0).astype(np.int32)
	M = mat[fi].copy()
	inner = both[fi]
	sw = (back > 0) & (inner > 1)
	M[sw] = inner[sw] - 2
	zz = np.where(keep, z, -400).astype(F)
	tone = cv2.medianBlur(tone, 7)
	ramp, prop = pal.arrays()
	em = prop[M, 4] * keep
	lut = np.stack([ramp[:, 0], ramp[:, 1], ramp[:, 2] * .45 + ramp[:, 3] * .55, ramp[:, 3] * .4 + ramp[:, 4] * .6, ramp[:, 5]], 1)
	col = lut[M, tone]
	px = lambda a: max(1, round(a * SS * line))
	cr = creases(L, N, P, tone, px(1.0), *LIGHT)
	bright = np.stack([lut[:, 1], lut[:, 2], lut[:, 3], lut[:, 4]], 1)
	hi = cr == 1
	col[hi] = bright[M, tone][hi]

	def edge(dx, dy, w):
		a = shift(L, round(dx * w), round(dy * w), 0)
		b = shift(zz, round(dx * w), round(dy * w), -400)
		return keep & (a != L) & (b < zz - .12)
	lip = edge(-.6, -.8, px(1.5)) & (tone >= 2)
	col[lip] = bright[M, tone][lip]
	rim = keep & (tone <= 1) & (P[..., 2] > fig.height * .12) & (shift(keep.astype(np.uint8), px(2.0), -px(.6), 0) == 0)
	col[rim] = pal.rim[:3]
	glowing = em > .5
	if glowing.any():
		nv = N @ view
		k = np.where(nv > .86, 4, np.where(nv > .6, 3, np.where(nv > .3, 2, 1)))
		gl = np.stack([ramp[:, 0], ramp[:, 0], ramp[:, 1], ramp[:, 2], ramp[:, 4]], 1)[M, k]
		col[glowing] = gl[glowing]
	# ------------------------------------------------ Tusche
	ed, fat = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
	for ax in (0, 1):
		a, b = slice(1, None), slice(None, -1)
		A = (a, slice(None)) if ax == 0 else (slice(None), a)
		B = (b, slice(None)) if ax == 0 else (slice(None), b)
		dz = np.abs(zz[A] - zz[B])
		c = ((L[A] != L[B]) | (dz > 1.2)) & keep[A] & keep[B]
		ed[A] |= c & (zz[A] <= zz[B])
		ed[B] |= c & (zz[B] < zz[A])
		c = c & (dz > 1.4)
		fat[A] |= c & (zz[A] <= zz[B])
		fat[B] |= c & (zz[B] < zz[A])
	od = lambda a: max(1, round(a * SS * line)) * 2 + 1
	ink = (cv2.dilate(ed, disk(od(.55))) | (cv2.dilate(fat, disk(od(1.5))) & cv2.dilate((tone <= 1).astype(np.uint8), disk(od(1))))) > 0
	ink = (ink | (cr == 2)) & keep & ~glowing
	col[ink] = INK
	k8 = keep.astype(np.uint8)
	if outline:
		outer = cv2.dilate(k8, disk(od(1.9)))
		o = round(.9 * SS * line)
		outer = (outer | shift(outer, -o, -o)) > 0
	else:
		outer = keep
	alpha = (outer | keep).astype(F)
	col[outer & ~keep] = INK
	w, h = W // SS, H // SS
	col = col.astype(F)
	c = cv2.resize(col * alpha[..., None], (w, h), interpolation=cv2.INTER_AREA)
	al = cv2.resize(alpha, (w, h), interpolation=cv2.INTER_AREA)
	gl8 = (glowing & keep).astype(np.uint8)
	if gl8.any() and outline:
		src = cv2.resize(col * (gl8 * np.minimum(em, 1))[..., None].astype(F), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
		R = 2.2 * fig.scale / 6.5
		halo = cv2.GaussianBlur(src, (0, 0), R) * .6 + cv2.GaussianBlur(src, (0, 0), R * 3) * .9
		halo = np.clip(cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR), 0, 1)
		c = c + halo * (1 - c) * (.16 + .5 * (1 - al[..., None]))
		al = np.maximum(al, np.clip(halo.max(-1) * .75, 0, .8))
	if cast:
		# Umriss des Körpers, entlang des Lichts auf den Boden gelegt: eine Form, eine Kante.
		gx, gy = v[:, 0] + v[:, 2] * CAST[0] * cast, v[:, 1] + v[:, 2] * CAST[1] * cast
		k = DENSITY * fig.scale * 2
		on = raster((gx * k + w).astype(F), (top * DENSITY * 2 - gy * ground * k).astype(F), np.zeros(len(gx), F), f, w * 2, h * 2)[1] >= 0
		on = cv2.morphologyEx(on.astype(np.uint8), cv2.MORPH_CLOSE, disk(15))
		on = cv2.dilate(on, disk(7))
		sha = cv2.resize(on.astype(F), (w, h), interpolation=cv2.INTER_AREA) * .74
		out = al + sha * (1 - al)
		c = c + np.array([.022, .016, .055], F) * (sha * (1 - al))[..., None]
		al = out
	rgb = np.clip(c / np.maximum(al, 1e-3)[..., None], 0, 1)
	return (np.dstack([rgb, al]) * 255 + .5).astype(np.uint8)
