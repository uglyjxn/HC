"""Figurenschmiede: SDF-Körper -> Netz -> Skelett -> Tusche-und-Farbstufen-Bild.

Modellraum: x = links/rechts am Bildschirm, -y = Blickrichtung der Figur, z = oben. Ein Mensch ist rund 18 hoch.
Kamera wie im Spiel: Boden in Y auf 0,65 gestaucht (WorldView.PROJECTION).
"""
import math
import cv2
import numpy as np
from numba import njit
from skimage.measure import marching_cubes

GROUND, UP = 0.65, 0.76
F = np.float32


def V(*a):
	return np.array(a[0] if len(a) == 1 else a, dtype=np.float64)


def unit(v):
	v = V(v)
	return v / max(np.linalg.norm(v), 1e-9)


def euler(x=0, y=0, z=0):
	"""Grad. x = nicken (positiv: nach vorn), y = seitlich kippen, z = drehen."""
	x, y, z = (math.radians(a) for a in (x, y, z))
	cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
	X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
	Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
	Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
	return Z @ Y @ X


# ------------------------------------------------------------------ SDF-Grundkörper
class Prim:
	def __init__(self, fn, lo, hi):
		self.fn, self.lo, self.hi = fn, V(lo), V(hi)
		self.neg = False
		self.k = None

	def cut(self):
		self.neg = True
		return self

	def soft(self, k):
		self.k = k
		return self


def tube(points, radii, flat=None):
	"""Schlauch durch Punkte. flat = (Richtung, Faktor): Querschnitt in dieser Richtung zusammendrücken."""
	pts = [V(p) for p in points]
	if np.isscalar(radii):
		radii = [radii] * len(pts)
	if flat:
		d, s = unit(flat[0]), flat[1]

	def fn(P):
		best = None
		for a, b, ra, rb in zip(pts, pts[1:], radii, radii[1:]):
			ab = b - a
			t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
			q = P - a - t[:, None] * ab
			if flat:
				c = q @ d
				q = q + (c * (1 / s - 1))[:, None] * d
			r = np.linalg.norm(q, axis=1) - (ra + (rb - ra) * t)
			if flat:
				r = r * max(s, .45)
			best = r if best is None else np.minimum(best, r)
		return best
	R = max(radii)
	A = np.array(pts)
	return Prim(fn, A.min(0) - R, A.max(0) + R)


def ball(c, r, rot=(0, 0, 0)):
	c, r = V(c), V([r] * 3 if np.isscalar(r) else r)
	R = euler(*rot)

	def fn(P):
		q = (P - c) @ R
		k0 = np.linalg.norm(q / r, axis=1)
		k1 = np.linalg.norm(q / (r * r), axis=1)
		return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
	m = r.max()
	return Prim(fn, c - m, c + m)


def box(c, h, rot=(0, 0, 0), bevel=.1, taper=0.0):
	"""taper: Breite oben gegenüber unten (Anteil)."""
	c, h = V(c), V(h)
	R = euler(*rot)

	def fn(P):
		q = (P - c) @ R
		s = 1 + taper * q[:, 2] / h[2]
		q = q.copy()
		q[:, 0] /= np.maximum(s, .05)
		q[:, 1] /= np.maximum(s, .05)
		a = np.abs(q) - h + bevel
		return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - bevel
	m = np.linalg.norm(h) * (1 + abs(taper))
	return Prim(fn, c - m, c + m)


def cyl(a, b, ra, rb=None, bevel=.08, sides=0, flat=None):
	"""Kegelstumpf mit harten Enden, sides > 0 macht ihn kantig."""
	a, b = V(a), V(b)
	rb = ra if rb is None else rb
	L = np.linalg.norm(b - a)
	d = (b - a) / L
	e1 = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
	e2 = np.cross(d, e1)

	def fn(P):
		q = P - a
		t = q @ d
		u, v = q @ e1, q @ e2
		if flat:
			v = v / flat
		if sides:
			ang = np.arctan2(v, u)
			w = 2 * math.pi / sides
			r = np.hypot(u, v) * np.cos(np.mod(ang, w) - w / 2)
		else:
			r = np.hypot(u, v)
		dr = r - (ra + (rb - ra) * np.clip(t / L, 0, 1)) + bevel
		dt = np.abs(t - L / 2) - L / 2 + bevel
		return np.hypot(np.maximum(dr, 0), np.maximum(dt, 0)) + np.minimum(np.maximum(dr, dt), 0) - bevel
	m = max(ra, rb) * 1.2
	A = np.array([a, b])
	return Prim(fn, A.min(0) - m, A.max(0) + m)


def ring(c, axis, R, r, squash=1.0):
	c, d = V(c), unit(axis)

	def fn(P):
		q = P - c
		h = q @ d
		s = np.linalg.norm(q - h[:, None] * d, axis=1) - R
		return np.hypot(s, h * squash) - r
	return Prim(fn, c - R - r, c + R + r)


def spike(a, b, r, bend=(0, 0, 0), flat=None, n=6):
	"""Spitze von a nach b mit Bogen: Horn, Kralle, Zacke."""
	a, b, w = V(a), V(b), V(bend)
	P = [a + (b - a) * t + w * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]
	return tube(P, [r * (1 - t) ** .8 + (.13 if flat else .02) for t in np.linspace(0, 1, n)], flat)


def mirror(p):
	q = Prim(lambda P: p.fn(P * V(-1, 1, 1)), p.lo * V(-1, 1, 1), p.hi * V(-1, 1, 1))
	q.lo, q.hi = np.minimum(q.lo, q.hi), np.maximum(q.lo, q.hi)
	q.neg, q.k = p.neg, p.k
	return q


def solid(prims, k, res):
	pos = [p for p in prims if not p.neg]
	lo = np.min([p.lo for p in pos], 0) - 2 * res - k * .5
	hi = np.max([p.hi for p in pos], 0) + 2 * res + k * .5
	n = np.ceil((hi - lo) / res).astype(int) + 1
	ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]
	G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
	d = None
	for p in prims:
		e = p.fn(G)
		if p.neg:
			d = np.maximum(d, -e)
		elif d is None:
			d = e
		else:
			q = k if p.k is None else p.k
			if q > 0:
				h = np.maximum(q - np.abs(d - e), 0) / q
				d = np.minimum(d, e) - h * h * q * .25
			else:
				d = np.minimum(d, e)
	if d.min() > 0:  # Kleinteil zwischen zwei Rasterpunkten: feiner nachmessen
		return solid(prims, k, res * .4)
	v, f, _, _ = marching_cubes(d.reshape(n).astype(F), 0)
	return v * res + lo, f


# ------------------------------------------------------------------ Figur
class Figure:
	def __init__(self, scale=6.5):
		self.scale = scale
		self.bones, self.order = {}, []
		self.parts = []
		self.height = 18.0

	def bone(self, name, parent, head, tail):
		self.bones[name] = (parent, V(head), V(tail))
		self.order.append(name)

	def _add(self, v, f, mat, bones, deform, line, both, uv=None):
		bones = [bones] if isinstance(bones, str) else list(bones)
		if len(bones) == 1:
			W = np.ones((len(v), 1))
		else:
			D = []
			for b in bones:
				_, a, t = self.bones[b]
				ab = t - a
				s = np.clip(((v - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
				D.append(np.linalg.norm(v - a - s[:, None] * ab, axis=1))
			W = 1 / (np.array(D).T + .25) ** 5
			W /= W.sum(1, keepdims=True)
		self.parts.append(dict(v=v, f=f.astype(np.int32), mat=mat, bones=bones, w=W, deform=deform, line=line, both=both, uv=uv))

	def add(self, mat, bones, prims, k=.6, res=.22, deform=None, line=None, sym=False):
		"""Körperteil aus Grundkörpern. sym spiegelt auf die andere Seite (Knochennamen L <-> R)."""
		prims = prims if isinstance(prims, (list, tuple)) else [prims]
		v, f = solid(prims, k, res)
		self._add(v, f, mat, bones, deform, line, False)
		if sym:
			sw = lambda b: b[:-1] + {'L': 'R', 'R': 'L'}.get(b[-1], b[-1])
			bb = sw(bones) if isinstance(bones, str) else [sw(b) for b in bones]
			self._add(v * V(-1, 1, 1), f[:, ::-1], mat, bb, deform, line, False)

	def cloth(self, mat, bones, fn, nu, nv, deform=None, line=None, closed=False, cutout=None, inner=None):
		"""Stoffbahn: fn(u, v) -> Punkt, u quer 0..1, v längs 0..1. cutout(u) kürzt die Bahn (zerfetzter Saum)."""
		U = np.linspace(0, 1, nu, endpoint=not closed)
		T = np.linspace(0, 1, nv)
		pts, uv = [], []
		for t in T:
			for u in U:
				q = t * (cutout(u) if cutout else 1)
				pts.append(fn(u, q))
				uv.append((u, q))
		f = []
		for j in range(nv - 1):
			for i in range(nu if closed else nu - 1):
				a, b = j * nu + i, j * nu + (i + 1) % nu
				f += [(a, b, b + nu), (a, b + nu, a + nu)]
		self._add(np.array(pts, float), np.array(f), mat, bones, deform, line, 1 if inner is None else inner + 2, np.array(uv))

	def zoom(self, bones, center, k):
		"""Vergrößert alle Teile, die nur an diesen Knochen hängen (größere Köpfe lesen sich im Spiel besser)."""
		c = V(center)
		for p in self.parts:
			if set(p['bones']) <= set(bones):
				p['v'] = (p['v'] - c) * k + c

	# -------------------------------------------------------------- Skelett
	def solve(self, pose):
		"""pose: rot[bone] = Euler relativ zum Elternknochen, move, ik = {(oben, unten): (Ziel, Pol)}, aim[bone] = Euler relativ zum Brustkorb."""
		R, H = {}, {}
		ik = pose.get('ik', {})
		low = {k[1]: k for k in ik}
		aim = pose.get('aim', {})
		done = {}
		for b in self.order:
			parent, head, tail = self.bones[b]
			if parent is None:
				R[b] = euler(*pose['rot'].get(b, (0, 0, 0)))
				H[b] = head + V(pose.get('move', (0, 0, 0)))
				continue
			pr, ph = R[parent], H[parent]
			H[b] = ph + pr @ (head - self.bones[parent][1])
			key = next((k for k in ik if k[0] == b), None)
			if key:
				lower = key[1]
				_, h2, t2 = self.bones[lower]
				target, pole, space, rest_pole = ik[key]
				if space:
					hs = self.bones[space][1]
					target = H[space] + R[space] @ (V(target) - hs)
					pole = R[space] @ V(pole)
				target, pole = V(target), V(pole)
				l1, l2 = np.linalg.norm(h2 - head), np.linalg.norm(t2 - h2)
				d = target - H[b]
				L = min(max(np.linalg.norm(d), abs(l1 - l2) + .05), (l1 + l2) * .999)
				d = unit(d)
				pp = unit(pole - (pole @ d) * d)
				c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
				mid = H[b] + d * l1 * c + pp * l1 * math.sqrt(max(0, 1 - c * c))
				end = H[b] + d * L

				def frame(x, p):
					x = unit(x)
					y = unit(V(p) - (V(p) @ x) * x)
					return np.stack([x, y, np.cross(x, y)], 1)
				R[b] = frame(mid - H[b], pole) @ frame(h2 - head, rest_pole).T
				done[lower] = frame(end - mid, pole) @ frame(t2 - h2, rest_pole).T
			elif b in done:
				R[b] = done[b]
			elif b in aim:
				e, space = aim[b]
				R[b] = (R[space] if space else np.eye(3)) @ euler(*e)
			else:
				R[b] = pr @ euler(*pose['rot'].get(b, (0, 0, 0)))
		return R, H

	def posed(self, pose, yaw):
		R, H = self.solve(pose)
		Y = euler(0, 0, yaw)
		Vs, Fs, Ns, Rs, Ms, Ls, Bs = [], [], [], [], [], [], []
		off = 0
		for i, p in enumerate(self.parts):
			if p['mat'] in pose.get('hide', ()):
				continue
			v = p['v']
			if p['deform']:
				v = p['deform'](v, pose, p['uv'])
			out = np.zeros_like(v)
			for j, b in enumerate(p['bones']):
				q = (v - self.bones[b][1]) @ R[b].T + H[b]
				out += q * p['w'][:, j:j + 1]
			out = out @ Y.T
			Vs.append(out)
			Rs.append(p['v'])
			Fs.append(p['f'] + off)
			n = len(p['f'])
			Ms.append(np.full(n, p['mat'], np.int32))
			Ls.append(np.full(n, (p['line'] if p['line'] is not None else i + 1), np.int32))
			Bs.append(np.full(n, p['both'], np.int32))
			off += len(v)
		v = np.concatenate(Vs).astype(F)
		f = np.concatenate(Fs)
		return v, f, normals(v, f), np.concatenate(Rs).astype(F), np.concatenate(Ms), np.concatenate(Ls), np.concatenate(Bs)


@njit(cache=True)
def normals(v, f):
	n = np.zeros_like(v)
	for i in range(len(f)):
		a, b, c = f[i]
		e, g = v[b] - v[a], v[c] - v[a]
		x = e[1] * g[2] - e[2] * g[1]
		y = e[2] * g[0] - e[0] * g[2]
		z = e[0] * g[1] - e[1] * g[0]
		for q in (a, b, c):
			n[q, 0] += x
			n[q, 1] += y
			n[q, 2] += z
	for i in range(len(n)):
		L = math.sqrt(n[i, 0] ** 2 + n[i, 1] ** 2 + n[i, 2] ** 2) + 1e-9
		n[i] /= L
	return n


@njit(cache=True, fastmath=True)
def raster(sx, sy, sd, f, W, H):
	z = np.full((H, W), -1e9, np.float32)
	idx = np.full((H, W), -1, np.int32)
	b0 = np.zeros((H, W), np.float32)
	b1 = np.zeros((H, W), np.float32)
	for i in range(len(f)):
		a, b, c = f[i]
		x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
		ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
		if abs(ar) < 1e-9:
			continue
		xa, xb = max(0, int(math.ceil(min(x0, x1, x2) - .5))), min(W - 1, int(max(x0, x1, x2) - .5))
		ya, yb = max(0, int(math.ceil(min(y0, y1, y2) - .5))), min(H - 1, int(max(y0, y1, y2) - .5))
		for y in range(ya, yb + 1):
			for x in range(xa, xb + 1):
				px, py = x + .5, y + .5
				w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar
				w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar
				w0 = 1 - w1 - w2
				if w0 < -1e-4 or w1 < -1e-4 or w2 < -1e-4:
					continue
				d = w0 * sd[a] + w1 * sd[b] + w2 * sd[c]
				if d > z[y, x]:
					z[y, x] = d
					idx[y, x] = i
					b0[y, x] = w0
					b1[y, x] = w1
	return z, idx, b0, b1


@njit(cache=True, fastmath=True)
def h3(x, y, z):
	n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff
	n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
	return ((n ^ (n >> 16)) & 0xffff) / 65535.0


@njit(cache=True, fastmath=True)
def noise(x, y, z):
	i, j, k = math.floor(x), math.floor(y), math.floor(z)
	u, v, w = x - i, y - j, z - k
	u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
	i, j, k = int(i), int(j), int(k)
	s = 0.0
	for a in range(2):
		for b in range(2):
			for c in range(2):
				s += h3(i + a, j + b, k + c) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
	return s


LIGHT = unit((-.55, -.50, .72)).astype(F)
RIM = unit((.78, .42, .30)).astype(F)
VIEW = V(0, -UP, GROUND).astype(F)


@njit(cache=True, fastmath=True)
def shade(idx, b0, b1, f, n, v, rest, mat, both, ramp, prop, rimc, sh, shz, so, ss, ao, yawc, yaws, height, glow, dis, L, RM, VW):
	H, W = idx.shape
	col = np.zeros((H, W, 3), np.float32)
	em = np.zeros((H, W), np.float32)
	val = np.zeros((H, W), np.float32)
	keep = np.zeros((H, W), np.uint8)
	th = (.21, .40, .62, .85)
	for y in range(H):
		for x in range(W):
			i = idx[y, x]
			if i < 0:
				continue
			a, b, c = f[i]
			p, q = b0[y, x], b1[y, x]
			r = 1 - p - q
			nx = n[a, 0] * p + n[b, 0] * q + n[c, 0] * r
			ny = n[a, 1] * p + n[b, 1] * q + n[c, 1] * r
			nz = n[a, 2] * p + n[b, 2] * q + n[c, 2] * r
			rx = rest[a, 0] * p + rest[b, 0] * q + rest[c, 0] * r
			ry = rest[a, 1] * p + rest[b, 1] * q + rest[c, 1] * r
			rz = rest[a, 2] * p + rest[b, 2] * q + rest[c, 2] * r
			m = mat[i]
			keep[y, x] = 1
			edge = 1.0
			if dis > 0:
				g = noise(rx * .9, ry * .9, rz * .9) * .65 + noise(rx * 2.3, ry * 2.3, rz * 2.3) * .35
				g = g * .6 + .4 * rz / height
				if g < dis:
					keep[y, x] = 0
					continue
				edge = (g - dis) / .07
			l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
			nx, ny, nz = nx / l, ny / l, nz / l
			if both[i] and nx * VW[0] + ny * VW[1] + nz * VW[2] < 0:
				nx, ny, nz = -nx, -ny, -nz
				if both[i] > 1:
					m = both[i] - 2
			# Meißelflächen: je Zelle eine eigene Neigung
			fr, fs, tex, spec, emi = prop[m, 0], prop[m, 1], prop[m, 2], prop[m, 3], prop[m, 4]
			if fs > 0:
				gx, gy, gz = rx * fr, ry * fr, rz * fr
				ix, iy, iz = int(math.floor(gx)), int(math.floor(gy)), int(math.floor(gz))
				best = 1e9
				cx = cy = cz = 0
				for da in range(-1, 2):
					for db in range(-1, 2):
						for dc in range(-1, 2):
							A, B, C = ix + da, iy + db, iz + dc
							ox = A + h3(A, B, C) - gx
							oy = B + h3(A + 57, B, C) - gy
							oz = C + h3(A, B + 91, C) - gz
							dd = ox * ox + oy * oy + oz * oz
							if dd < best:
								best = dd
								cx, cy, cz = A, B, C
				ux = (h3(cx, cy, cz + 31) - .5) * fs
				uy = (h3(cx + 13, cy, cz) - .5) * fs
				nx += ux * yawc - uy * yaws
				ny += ux * yaws + uy * yawc
				nz += (h3(cx, cy + 17, cz) - .5) * fs
				l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
				nx, ny, nz = nx / l, ny / l, nz / l
			# Schlagschatten
			wx = v[a, 0] * p + v[b, 0] * q + v[c, 0] * r
			wy = v[a, 1] * p + v[b, 1] * q + v[c, 1] * r
			wz = v[a, 2] * p + v[b, 2] * q + v[c, 2] * r
			sx = int((wx * sh[0, 0] + wy * sh[0, 1] + wz * sh[0, 2]) * ss + so)
			sy = int((wx * sh[1, 0] + wy * sh[1, 1] + wz * sh[1, 2]) * ss + so)
			d = wx * L[0] + wy * L[1] + wz * L[2]
			nl = nx * L[0] + ny * L[1] + nz * L[2]
			lit = 1.0
			if 0 <= sx < shz.shape[1] and 0 <= sy < shz.shape[0] and shz[sy, sx] > d + .55:
				lit = 0.0
			t = noise(rx * 1.1, ry * 1.1, rz * .55) - .5
			t2 = noise(rx * 3.1 + 9, ry * 3.1, rz * 1.1) - .5
			e = .17 + .78 * max(0.0, nl) * lit + .13 * max(0.0, nz)
			e *= .45 + .55 * ao[y, x]
			e *= .74 + .26 * min(1.0, max(0.0, wz / (height * .75)))
			e += (t * .16 + t2 * .12) * tex
			nv = nx * VW[0] + ny * VW[1] + nz * VW[2]
			if emi > 0:
				e = .10 + .62 * nv + (t + t2 * .5) * .6
				e += (glow - 1) * .2
				em[y, x] = emi * glow
			k = 0
			while k < 4 and e > th[k]:
				k += 1
			cr, cg, cb = ramp[m, k, 0], ramp[m, k, 1], ramp[m, k, 2]
			if spec > 0 and lit > 0 and emi == 0:
				hx, hy, hz = L[0] + VW[0], L[1] + VW[1], L[2] + VW[2]
				hl = math.sqrt(hx * hx + hy * hy + hz * hz)
				s = (nx * hx + ny * hy + nz * hz) / hl
				if s > 1 - .05 * spec + t2 * .03:
					cr, cg, cb = ramp[m, 5, 0], ramp[m, 5, 1], ramp[m, 5, 2]
			if emi == 0:
				rl = nx * RM[0] + ny * RM[1] + nz * RM[2]
				g = rl * 1.0 + (1 - nv) * .42 + t * .22
				if g > .93 and nv < .62:
					w = .85 * (.35 + .65 * ao[y, x])
					cr = cr * (1 - w) + rimc[0] * w
					cg = cg * (1 - w) + rimc[1] * w
					cb = cb * (1 - w) + rimc[2] * w
			if edge < 1:
				cr, cg, cb = rimc[3], rimc[4], rimc[5]
				em[y, x] = 1
			col[y, x, 0], col[y, x, 1], col[y, x, 2] = cr, cg, cb
			val[y, x] = e
	return col, em, val, keep


def rgb(h):
	h = h.lstrip('#')
	return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


class Palette:
	"""Materialien: Name -> sechs Farbstufen (Schatten bis Glanz) und Oberfläche."""

	def __init__(self, rim='4f7fd0', dissolve='8ef0c0'):
		self.names, self.ramps, self.props = {}, [], []
		self.rim = np.array(rgb(rim) + rgb(dissolve), F)

	def mat(self, name, ramp, facet=.45, size=.5, tex=1.0, spec=0.0, glow=0.0):
		self.names[name] = len(self.ramps)
		c = [rgb(x) for x in ramp.split()]
		while len(c) < 6:
			c.append(c[-1])
		self.ramps.append(c)
		self.props.append([size, facet, tex, spec, glow])
		return self.names[name]

	def arrays(self):
		return np.array(self.ramps, F), np.array(self.props, F)


INK = np.array([.030, .024, .055], F)
DENSITY = 2     # Bildpunkte im Blatt je Einheit der alten Blätter
SS = 3          # Überabtastung


def render(fig, pal, pose, yaw, half, top, bottom):
	"""half, top, bottom in alten Blattpixeln um den Fußpunkt. Ergebnis RGBA uint8, nicht vormultipliziert."""
	v, f, n, rest, mat, line, both = fig.posed(pose, yaw)
	s = fig.scale * DENSITY * SS
	W, H = int(2 * half * DENSITY * SS), int((top + bottom) * DENSITY * SS)
	ox, oy = W / 2, top * DENSITY * SS
	sx = v[:, 0] * s + ox
	sy = oy - (v[:, 1] * GROUND + v[:, 2] * UP) * s
	sd = -v[:, 1] * UP + v[:, 2] * GROUND
	z, idx, b0, b1 = raster(sx.astype(F), sy.astype(F), sd.astype(F), f, W, H)
	e1 = unit(np.cross(LIGHT, (0, 0, 1)))
	e2 = np.cross(LIGHT, e1)
	sh = np.stack([e1, e2]).astype(F)
	ss, so = 7.0, 256.0
	shz = raster((v @ sh[0] * ss + so).astype(F), (v @ sh[1] * ss + so).astype(F), (v @ LIGHT).astype(F), f, 512, 512)[0]
	on = idx >= 0
	# Verdeckung aus der Tiefe
	q = 4
	zs = np.where(on, z, 0)[::q, ::q].astype(F)
	ms = on[::q, ::q].astype(F)
	r = s * .9 / q
	bz = cv2.GaussianBlur(zs, (0, 0), r) / np.maximum(cv2.GaussianBlur(ms, (0, 0), r), 1e-3)
	dz = cv2.resize(bz, (W, H)) - z
	ao = np.clip(1.05 - np.maximum(dz, 0) * .42, .15, 1).astype(F)
	ramp, prop = pal.arrays()
	yr = math.radians(yaw)
	col, em, val, keep = shade(idx, b0, b1, f, n, v, rest, mat, both, ramp, prop, pal.rim, sh, shz, so, ss, ao, math.cos(yr), math.sin(yr), fig.height, float(pose.get('glow', 1.0)), float(pose.get('dissolve', 0.0)), LIGHT, RIM, VIEW)
	keep = keep.astype(bool)
	L = np.where(keep, line[np.maximum(idx, 0)], 0)
	zz = np.where(keep, z, -40).astype(F)
	# Kanten
	inner = np.zeros((H, W), np.uint8)
	for ax in (0, 1):
		a, b = (slice(1, None), slice(None, -1))
		A = (a, slice(None)) if ax == 0 else (slice(None), a)
		B = (b, slice(None)) if ax == 0 else (slice(None), b)
		e = (((L[A] != L[B]) & (np.abs(zz[A] - zz[B]) > .10)) | (np.abs(zz[A] - zz[B]) > 1.0)) & keep[A] & keep[B]
		# Linie liegt auf dem hinteren Teil
		inner[A] |= e & (zz[A] <= zz[B])
		inner[B] |= e & (zz[B] < zz[A])
	glowing = em > .5
	el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
	thin = cv2.dilate(inner, el(int(.75 * SS) * 2 + 1))
	fat = cv2.dilate(inner, el(int(1.25 * SS) * 2 + 1)) & (cv2.blur(val, (9, 9)) < .42)
	ink = ((thin | fat) > 0) & keep & ~glowing
	col[ink] = INK
	k8 = keep.astype(np.uint8)
	gl8 = (glowing & keep).astype(np.uint8)
	outer = cv2.dilate(k8, el(int(2.6 * DENSITY * SS / 2) * 2 + 1)) > 0
	alpha = (outer | keep).astype(F)
	col[outer & ~keep] = INK
	w, h = W // SS, H // SS
	c = cv2.resize(col * alpha[..., None], (w, h), interpolation=cv2.INTER_AREA)
	al = cv2.resize(alpha, (w, h), interpolation=cv2.INTER_AREA)
	# Leuchthof
	if gl8.any():
		src = cv2.resize(col * (gl8 * np.minimum(em, 2))[..., None], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
		R = 2.2 * DENSITY / 2 * fig.scale / 6.5
		halo = cv2.GaussianBlur(src, (0, 0), R) * .8 + cv2.GaussianBlur(src, (0, 0), R * 3) * 1.5
		halo = np.clip(cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR) * pose.get('halo', 1.0), 0, 1)
		c = c + halo * (1 - c) * (.30 + .5 * (1 - al[..., None]))
		al = np.maximum(al, np.clip(halo.max(-1) * .85, 0, .9))
	out = np.clip(c / np.maximum(al, 1e-3)[..., None], 0, 1)
	return (np.dstack([out, al]) * 255 + .5).astype(np.uint8)
