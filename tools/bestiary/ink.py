"""Neuer Zeichenstil: flache Farbflächen, harte Schlagschatten, gemalte Kantenlichter und Tusche mit wechselnder Stärke.

Gleiche Geometrie und Kamera wie forge.py, aber das Bild entsteht aus Flächen statt aus Rundungen:
Die Normalen werden je Körperteil geglättet und auf wenige Ebenen eingerastet, danach gibt es nur
Schwarz, Schatten, Grundton und Licht. Kein Rauschen, kein Glanzpunkt, keine weiche Verdeckung.
"""
import math
import cv2
import numpy as np
from numba import njit
from forge import F, V, unit, raster, normals, LIGHT, VIEW, GROUND, UP, INK, DENSITY, SS, noise
import forge

RIMDIR = (1, -.35)	# Bildrichtung, aus der das farbige Gegenlicht kommt (rechts, leicht oben)


@njit(cache=True, fastmath=True)
def gbuf(idx, b0, b1, f, n, v, rest, both, sh, shz, so, ss, height, dis, L, VW):
	H, W = idx.shape
	N = np.zeros((H, W, 3), np.float32)
	lit = np.ones((H, W), np.float32)
	zz = np.zeros((H, W), np.float32)
	streak = np.zeros((H, W), np.float32)
	keep = np.zeros((H, W), np.uint8)
	back = np.zeros((H, W), np.uint8)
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
			keep[y, x] = 1
			if dis > 0:
				g = noise(rx * .9, ry * .9, rz * .9) * .65 + noise(rx * 2.3, ry * 2.3, rz * 2.3) * .35
				g = g * .6 + .4 * rz / height
				if g < dis:
					keep[y, x] = 0
					continue
				if g - dis < .07:
					keep[y, x] = 2
			l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
			nx, ny, nz = nx / l, ny / l, nz / l
			if both[i] and nx * VW[0] + ny * VW[1] + nz * VW[2] < 0:
				nx, ny, nz = -nx, -ny, -nz
				back[y, x] = 1
			N[y, x, 0], N[y, x, 1], N[y, x, 2] = nx, ny, nz
			wx = v[a, 0] * p + v[b, 0] * q + v[c, 0] * r
			wy = v[a, 1] * p + v[b, 1] * q + v[c, 1] * r
			wz = v[a, 2] * p + v[b, 2] * q + v[c, 2] * r
			zz[y, x] = wz
			sx = int((wx * sh[0, 0] + wy * sh[0, 1] + wz * sh[0, 2]) * ss + so)
			sy = int((wx * sh[1, 0] + wy * sh[1, 1] + wz * sh[1, 2]) * ss + so)
			d = wx * L[0] + wy * L[1] + wz * L[2]
			if 0 <= sx < shz.shape[1] and 0 <= sy < shz.shape[0] and shz[sy, sx] > d + 1.0:
				lit[y, x] = 0
			streak[y, x] = noise(rx * 2.2 + 7, ry * 2.2, rz * .5) - .5
	return N, lit, zz, streak, keep, back


@njit(cache=True, fastmath=True)
def smooth_n(N, L, r):
	"""Glättet Normalen nur innerhalb desselben Körperteils (ein Durchgang waagerecht, einer senkrecht)."""
	H, W = L.shape
	for ax in (0, 1):
		M = np.zeros_like(N)
		for y in range(H):
			for x in range(W):
				l = L[y, x]
				if l == 0:
					continue
				a = b = c = 0.0
				for k in range(-r, r + 1):
					yy, xx = (y + k, x) if ax else (y, x + k)
					if 0 <= yy < H and 0 <= xx < W and L[yy, xx] == l:
						a += N[yy, xx, 0]
						b += N[yy, xx, 1]
						c += N[yy, xx, 2]
				M[y, x, 0], M[y, x, 1], M[y, x, 2] = a, b, c
		N = M
	for y in range(H):
		for x in range(W):
			s = math.sqrt(N[y, x, 0] ** 2 + N[y, x, 1] ** 2 + N[y, x, 2] ** 2) + 1e-9
			N[y, x] /= s
	return N


def shift(a, dx, dy, fill=0):
	"""a an der Stelle (x + dx, y + dy)."""
	H, W = a.shape[:2]
	out = np.full_like(a, fill)
	xs, xd = (slice(dx, W), slice(0, W - dx)) if dx >= 0 else (slice(0, W + dx), slice(-dx, W))
	ys, yd = (slice(dy, H), slice(0, H - dy)) if dy >= 0 else (slice(0, H + dy), slice(-dy, H))
	out[yd, xd] = a[ys, xs]
	return out


def disk(d):
	return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))


def render(fig, pal, pose, yaw, half, top, bottom):
	v, f, n, rest, mat, line, both = fig.posed(pose, yaw)
	s = fig.scale * DENSITY * SS
	W, H = int(2 * half * DENSITY * SS), int((top + bottom) * DENSITY * SS)
	ox, oy = W / 2, top * DENSITY * SS
	sx = (v[:, 0] * s + ox).astype(F)
	sy = (oy - (v[:, 1] * GROUND + v[:, 2] * UP) * s).astype(F)
	# Nur das Rechteck rechnen, in dem die Figur liegt.
	pad = 150
	x0, x1 = max(0, int(sx.min()) - pad), min(W, int(sx.max()) + pad)
	y0, y1 = max(0, int(sy.min()) - pad), min(H, int(sy.max()) + pad)
	x0, y0 = x0 // 12 * 12, y0 // 12 * 12
	x1, y1 = min(W, -(-x1 // 12) * 12), min(H, -(-y1 // 12) * 12)
	FW, FH, W, H = W, H, x1 - x0, y1 - y0
	sd = (-v[:, 1] * UP + v[:, 2] * GROUND).astype(F)
	z, idx, b0, b1 = raster(sx - x0, sy - y0, sd, f, W, H)
	e1 = unit(np.cross(LIGHT, (0, 0, 1)))
	e2 = np.cross(LIGHT, e1)
	sh = np.stack([e1, e2]).astype(F)
	ss, so = 7.0, 256.0
	shz = raster((v @ sh[0] * ss + so).astype(F), (v @ sh[1] * ss + so).astype(F), (v @ LIGHT).astype(F), f, 512, 512)[0]
	N, lit, wz, streak, keep, back = gbuf(idx, b0, b1, f, n, v, rest, both, sh, shz, so, ss, fig.height, float(pose.get('dissolve', 0)), LIGHT, VIEW)
	burn = keep == 2
	keep = keep > 0
	fi = np.maximum(idx, 0)
	L = np.where(keep, line[fi], 0).astype(np.int32)
	M = mat[fi].copy()
	inner = both[fi]
	sw = (back > 0) & (inner > 1)
	M[sw] = inner[sw] - 2
	L = np.where(sw, L + 5000, L).astype(np.int32)
	zz = np.where(keep, z, -40).astype(F)
	ramp, prop = pal.arrays()
	em = prop[M, 4] * keep
	glow = float(pose.get('glow', 1))
	r = max(2, round(fig.scale * SS * .18))
	N = smooth_n(N, L, r)
	# ------------------------------------------------ Tonflächen
	nl = N @ LIGHT
	lit = cv2.medianBlur((lit * 255).astype(np.uint8), 15) > 127
	e = nl + streak * .07
	tone = np.where(e > .80, 3, np.where(e > .30, 2, 1))
	tone = np.where(lit, tone, np.minimum(tone, 1))
	tone = np.where((e < -.12) | ((e < .12) & ~lit), 0, tone)
	low = wz < fig.height * .16 + streak * 2
	tone = np.where(low, np.maximum(tone - 1, 0), tone)
	tone = cv2.medianBlur(cv2.medianBlur(tone.astype(np.uint8), 13), 9)
	# ------------------------------------------------ Kantenlicht: Rand eines Teils, hinter dem es zurückgeht
	def edge(dx, dy, w):
		a = shift(L, round(dx * w), round(dy * w), 0)
		b = shift(zz, round(dx * w), round(dy * w), -40)
		return keep & (a != L) & (b < zz - .25)
	u = DENSITY * SS / 2
	hi = edge(-.75, -.66, 2.6 * u) & (tone >= 2) & lit
	# Farbiges Gegenlicht: breit an der Außenkante, schmal innen
	q = V(RIMDIR[0], RIMDIR[1])
	q = q / np.linalg.norm(q)
	w = 4.2 * u
	out = shift(keep.astype(np.uint8), round(q[0] * w), round(q[1] * w), 0) == 0
	rim = keep & (out | edge(q[0], q[1], 2.2 * u)) & (tone <= 2) & (wz > fig.height * .10)
	# ------------------------------------------------ Farbe
	lut = np.stack([ramp[:, 0] * .85, ramp[:, 1], ramp[:, 3], ramp[:, 4], ramp[:, 5]], 1)
	col = lut[M, tone]
	col[hi] = lut[M, 4][hi]
	rc = pal.rim[:3]
	col[rim] = rc
	g = em > 0
	if g.any():
		nv = N @ VIEW + streak * .25
		k = np.where(nv > .86 - (glow - 1) * .25, 4, np.where(nv > .62, 3, np.where(nv > .30, 2, 1)))
		k = cv2.medianBlur(k.astype(np.uint8), 7)
		gl = np.stack([ramp[:, 0], ramp[:, 0], ramp[:, 1], ramp[:, 2], ramp[:, 4]], 1)[M, k]
		w = np.clip(em, 0, 1)[..., None]
		col = np.where(g[..., None], gl * w + col * (1 - w), col)
	col[burn] = pal.rim[3:]
	# ------------------------------------------------ Tusche
	ed = np.zeros((H, W), np.uint8)
	fatd = np.zeros((H, W), np.uint8)
	for ax in (0, 1):
		a, b = (slice(1, None), slice(None, -1))
		A = (a, slice(None)) if ax == 0 else (slice(None), a)
		B = (b, slice(None)) if ax == 0 else (slice(None), b)
		dz = np.abs(zz[A] - zz[B])
		c = ((L[A] != L[B]) | (dz > 1.0)) & keep[A] & keep[B]
		ed[A] |= c & (zz[A] <= zz[B])
		ed[B] |= c & (zz[B] < zz[A])
		c = c & (dz > .9)
		fatd[A] |= c & (zz[A] <= zz[B])
		fatd[B] |= c & (zz[B] < zz[A])
	glowing = em > .5
	od = lambda px: int(px * SS / 2) * 2 + 1
	thin = cv2.dilate(ed, disk(od(1.5)))
	dark = (tone <= 1).astype(np.uint8)
	fat = cv2.dilate(fatd, disk(od(3.2))) & cv2.dilate(dark, disk(od(2)))
	ink = ((thin | fat) > 0) & keep & ~glowing
	col[ink] = INK
	k8 = keep.astype(np.uint8)
	outer = cv2.dilate(k8, disk(od(4.2)))
	# Unten rechts kräftiger: der Strich trägt den Schatten.
	o = round(1.1 * SS)
	outer = (outer | shift(outer, -o, -o)) > 0
	alpha = (outer | keep).astype(F)
	col[outer & ~keep] = INK
	w, h = W // SS, H // SS
	col = col.astype(F)
	c = cv2.resize(col * alpha[..., None], (w, h), interpolation=cv2.INTER_AREA)
	al = cv2.resize(alpha, (w, h), interpolation=cv2.INTER_AREA)
	gl8 = (glowing & keep).astype(np.uint8)
	if gl8.any():
		src = cv2.resize(col * (gl8 * np.minimum(em * glow, 2))[..., None].astype(F), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
		R = 2.2 * DENSITY / 2 * fig.scale / 6.5
		halo = cv2.GaussianBlur(src, (0, 0), R) * .7 + cv2.GaussianBlur(src, (0, 0), R * 3) * 1.1
		halo = np.clip(cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR) * pose.get('halo', 1.0), 0, 1)
		c = c + halo * (1 - c) * (.22 + .5 * (1 - al[..., None]))
		al = np.maximum(al, np.clip(halo.max(-1) * .8, 0, .85))
	rgb = np.clip(c / np.maximum(al, 1e-3)[..., None], 0, 1)
	im = (np.dstack([rgb, al]) * 255 + .5).astype(np.uint8)
	full = np.zeros((FH // SS, FW // SS, 4), np.uint8)
	full[y0 // SS:y0 // SS + h, x0 // SS:x0 // SS + w] = im
	return full
