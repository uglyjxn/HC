"""Zeichnet aus den Bildebenen von stage.py ein Tuschebild.

Schwarz führt: Flächen ohne Licht laufen in Tusche zusammen. Licht liegt als farbige Lasur darüber,
halb gestuft, halb weich, mit pinseligen Kanten. Linien wechseln die Stärke und setzen aus.
An Kanten, die ins Licht ragen, sitzen kurze, sehr satte Glanzstriche.
"""
import math

import cv2
import numpy as np
from numba import njit, prange

# Je kleiner, desto mehr versinkt in Schwarz. Richtwert: 75 bis 85 % aller Punkte dunkler als 90 von 255.
EXPOSURE = .86
INK = np.array([.0011, .0014, .0030], np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def noise(p, s, seed):
	"""Weiches 3D-Rauschen auf den Weltkoordinaten, klebt also am Stein und nicht am Bild."""
	h, w = p.shape[:2]
	o = np.empty((h, w), np.float32)

	def g(x, y, z):
		n = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 1274126177) & 0xffffffff
		n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
		return ((n ^ (n >> 16)) & 0xffff) / 65535.0
	for i in prange(h):
		for j in range(w):
			x, y, z = p[i, j, 0] * s + 500, p[i, j, 1] * s + 500, p[i, j, 2] * s + 500
			a, b, c = int(x), int(y), int(z)
			u, v, t = x - a, y - b, z - c
			u, v, t = u * u * (3 - 2 * u), v * v * (3 - 2 * v), t * t * (3 - 2 * t)
			e = 0.0
			for k in range(8):
				q, r, m = k & 1, k >> 1 & 1, k >> 2
				e += (u if q else 1 - u) * (v if r else 1 - v) * (t if m else 1 - t) * g(a + q, b + r, c + m)
			o[i, j] = e
	return o


def step(a, b, x):
	t = np.clip((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)


def hexa(c):
	return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) ** 2.2


def near(a):
	"""Größter Unterschied zu den Nachbarn rechts und unten, auf beide Seiten verteilt."""
	dx, dy = np.zeros(a.shape[:2], np.float32), np.zeros(a.shape[:2], np.float32)
	d = a[:, 1:] - a[:, :-1]
	dx[:, :-1] = np.abs(d) if a.ndim == 2 else np.sqrt((d * d).sum(-1))
	d = a[1:] - a[:-1]
	dy[:-1] = np.abs(d) if a.ndim == 2 else np.sqrt((d * d).sum(-1))
	return np.maximum(dx, dy)


def draw(L, colors, *rest, **more):
	"""Zeichnet große Bilder in Streifen, sonst reicht der Speicher nicht. Alles hängt nur an der nahen Umgebung."""
	H = L['z'].shape[0] // 2
	n = max(1, round(H / 1100))
	at = [H * i // n for i in range(n + 1)]
	parts = []
	for y0, y1 in zip(at, at[1:]):
		u, v = max(0, y0 - 24), min(H, y1 + 24)
		cut = {k: a[u * 2:v * 2] for k, a in L.items() if k != 'light'} | {'light': {g: a[u:v] for g, a in L['light'].items()}}
		img, cov, ex = strip(cut, colors, *rest, **more)
		trim = lambda a: a[y0 - u:y0 - u + y1 - y0].copy()
		parts.append((trim(img), trim(cov), {k: {g: trim(b) for g, b in a.items()} if k == 'part' else trim(a) for k, a in ex.items()}))
	join = lambda f: np.concatenate([f(q) for q in parts])
	ex = {k: {g: join(lambda q: q[2]['part'][g]) for g in a} if k == 'part' else join(lambda q: q[2][k]) for k, a in parts[0][2].items()}
	return join(lambda q: q[0]), join(lambda q: q[1]), ex


def strip(L, colors, decal=None, weight=1.0, crush=1.0, snow=0.0, exposure=1.0):
	"""colors: Lichtgruppe -> (Farbe, Stärke). decal(p) -> (Linien 0..1, Farbe, Deckung) für den Boden."""
	z, n, p, ids, col = L['z'], L['n'].astype(np.float32), L['p'].astype(np.float32), L['id'], L['col'].astype(np.float32)
	H, W = z.shape[0] // 2, z.shape[1] // 2
	on = ids > 0
	flag = ids % 10
	z = np.where(on, z, 200).astype(np.float32)

	# ---- Linien in doppelter Auflösung
	nz = n @ np.array([0, -.76, .65], np.float32)
	jump = near(z) / (1 + 3 * (1 - np.clip(np.abs(nz), .15, 1)))
	sil = (jump > .16) | (near(ids.astype(np.float32)) > 0)
	crease = near(n) > .55
	part = near(col) > .012
	wob = noise(p, 5.0, 3)
	wob2 = noise(p, 1.6, 9)
	fine = noise(p, 14.0, 5)

	def stroke(m, lo, hi, gap):
		d = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 3)
		w = (lo + (hi - lo) * np.clip(wob * 1.5 - .25, 0, 1)) * weight
		w = np.where(wob2 * .6 + wob * .4 < gap, w * .28, w)
		return np.clip(w - d + .7, 0, 1)
	line = np.maximum(stroke(sil, 1.6, 4.4, .0), np.maximum(stroke(crease & ~sil, .5, 2.6, .34), stroke(part, .7, 2.8, .26)))
	line *= on | cv2.dilate(on.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)

	# ---- Risse: Zellgrenzen im Rauschen, nur wo eine grobe Maske sie zulässt
	r = np.abs(noise(p, 2.3, 21) + .5 * noise(p, 6.1, 22) - .75)
	gate = step(.60, .72, noise(p, .8, 23))
	line = np.maximum(line, np.clip(1.4 - r * 170, 0, 1) * gate * (flag != 2) * .85)
	speck = step(.80, .86, noise(p, 17, 31)) * step(.55, .7, noise(p, 1.3, 32)) * (flag != 2)
	line = np.maximum(line, speck * .8)

	# ---- Glanzstriche: knapp neben Kanten, auf der Seite zum Licht
	d = cv2.distanceTransform((~(crease | part)).astype(np.uint8), cv2.DIST_L2, 3)
	glint = ((d > 1.6) & (d < 3.6)).astype(np.float32) * step(.60, .68, noise(p, 2.6, 41)) * step(.42, .5, fine) * (n[..., 2] > .25)

	dec = None
	if decal:
		fl = (flag == 4) & (n[..., 2] > .8)
		dl, dc, da = decal(p)
		line = np.maximum(line, dl * fl * (.55 + .45 * step(.25, .45, wob)))
		da = da * fl
		col = col * (1 - da[..., None]) + dc * da[..., None]

	if snow:
		# Schnee liegt auf allem, was nach oben zeigt: dick auf Kanten und Dächern, am Boden nur in Wehen
		drift = noise(p, .55, 71) * .6 + noise(p, 2.4, 72) * .3 + noise(p, 7, 73) * .1
		high = p[..., 2] > .3
		lie = step(.72, .9, n[..., 2]) * np.where(high, step(.62 - .24 * snow, .66 - .24 * snow, drift), step(.80 - .20 * snow, .83 - .20 * snow, drift)) * (flag != 2) * (p[..., 2] > -.2)
		col = col * (1 - lie[..., None]) + np.array([.80, .88, 1.0], np.float32) * lie[..., None]
		flag = np.where((flag == 3) & (lie > .5), 1, flag)
		line = line * (1 - .75 * lie)

	small = lambda a: cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
	line, glint, cov = small(line), small(glint), small(on)
	P, N, F = p[::2, ::2], n[::2, ::2], flag[::2, ::2]
	A = small(col) ** 2.0 * 1.6

	# ---- Licht
	b1, b2, b3 = noise(P, 1.1, 51), noise(P, 4.2, 52), noise(P, 11, 53)
	brush = (b1 * .5 + b2 * .33 + b3 * .17 - .5)
	light = np.zeros((H, W, 3), np.float32)
	total = np.zeros((H, W), np.float32)
	part = {}
	for g, (c, k) in colors.items():
		if g not in L['light']:
			continue
		e = L['light'][g] * k
		e = e * (1 + brush * .75) + brush * .035 * (e > .004)
		s = .10 * step(.045, .07, e) + .20 * step(.16, .19, e) + .30 * step(.40, .46, e) + .45 * step(.85, .95, e)
		t = .52 * s + .48 * np.minimum(e, 1.6) * .8
		part[g] = np.maximum(t, 0)
		light += part[g][..., None] * hexa(c)
		total += np.maximum(t, 0)
	flat = F == 2
	black = F == 3
	base = A * (light + .012)
	# Tusche: unter der Schwelle bricht die Fläche mit pinseliger Kante in Schwarz
	k = step(.030 * crush, .062 * crush, total * (1 + brush * 1.1))
	img = INK + base * (.10 + .90 * k)[..., None]
	# helle Stellen verschieben den Ton, nicht nur die Helligkeit
	hot = step(.55, 1.2, total)[..., None]
	img = img * (1 + .35 * hot) + light * hot * .05
	# schwarze Deckel: nach oben zeigende Flächen verschluckt die Tusche
	lid = (black & (N[..., 2] > .55)).astype(np.float32)[..., None]
	img = img * (1 - lid) + (INK * 1.2 + img * .02) * lid
	glo = .45 + .75 * np.clip(N @ np.array([0, -.76, .65], np.float32), 0, 1)
	img = np.where(flat[..., None], A * glo[..., None], img)
	# Aquarell: kaum sichtbare Wolken im Ton
	img *= (.86 + .28 * noise(P, .7, 61) + .10 * (b2 - .5))[..., None]
	gl = (glint * step(.05, .2, total))[..., None]
	img = img * (1 - gl) + np.clip(light / (light.max(-1, keepdims=True) + 1e-4), 0, 1) * (.18 + .8 * np.clip(total, 0, 1))[..., None] * gl
	img = img * (1 - line[..., None]) + INK * .6 * line[..., None]
	return np.clip(img * exposure, 0, None), cov, {'light': light, 'total': total, 'p': P, 'part': part, 'line': line, 'flat': flat}


def grade(img):
	"""Linear nach sRGB mit sanfter Schulter, Schwarz bleibt schwarz."""
	x = img * EXPOSURE
	x = x / (1 + .30 * x)
	return (np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
