"""Rendert Geschosse, Augment-Körper, Schweife, Blitze und Explosionen mit Blender im Tusche-Stil.

python tools/effects/render.py [Name ...]      Ergebnis: assets/effects/<name>.png
Ein Bildpunkt sind 0,5 Weltpunkte.
Reine Leuchteffekte (Schweif, Blitz, Explosion) sind Tonwerte in Grau, die Farbe des Gottes gibt ihnen fx_tone.gdshader.
"""
import math
import os
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'atelier')]
import ink  # noqa: E402
import models  # noqa: E402
import stage  # noqa: E402
from mesh import TAU, Shape  # noqa: E402

OUT = HERE.parent.parent / 'assets' / 'effects'
PPU = 200
stage.PPU = PPU
# Eigener Ordner je Lauf, damit mehrere nebeneinander rendern können
stage.TMP = f'{stage.TMP}/fx_{os.getpid()}'
os.makedirs(stage.TMP, exist_ok=True)
# Bildebene: x nach rechts, y vom Betrachter weg, z nach oben
FACE = np.array([[1, 0, 0], [0, stage.UP, stage.PROJ], [0, -stage.PROJ, stage.UP]])


def aim(shape, angle, tilt=0.0):
	"""angle im Uhrzeigersinn wie in Godot (y zeigt nach unten)."""
	c, s = math.cos(-angle), math.sin(-angle)
	spin = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
	a, b = math.cos(tilt), math.sin(tilt)
	roll = np.array([[1, 0, 0], [0, a, -b], [0, b, a]])
	shape.at = [(FACE @ spin @ roll, np.zeros(3))]


def load(parts):
	stage.reset()
	for s, idx in parts:
		if s.f:
			o = s.build(f'd{idx}', 10 + idx)
			o.data.materials.append(stage.material())
			o.visible_shadow = idx != 2


def blur(a, r):
	return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)


def pack(rgb, a):
	return (np.dstack([np.clip(rgb, 0, 1)[..., ::-1], np.clip(a, 0, 1)]) * 255 + .5).astype(np.uint8)


def halo(rgb, a, glow, tint, r, k, most=.8):
	"""Legt einen weichen Schein hinter das Bild. rgb nicht vormultipliziert."""
	h = np.clip((blur(glow, r) * .8 + blur(glow, r * 2.6) * 1.2) * k, 0, most)
	out = a + h * (1 - a)
	c = (rgb * a[..., None] + tint * (h * (1 - a))[..., None]) / np.maximum(out, 1e-3)[..., None]
	return c, out


def body(name, angle=0.0, t=0.0):
	fn, flat, _, _, half, tone = models.LIST[name]
	n = zlib.crc32(name.encode()) % 900
	q, g = Shape(n), Shape(n + 1)
	if flat:
		aim(q, angle, .35 if name not in ('crow', 'lance', 'snake') else 0)
		aim(g, angle, .35 if name not in ('crow', 'lance', 'snake') else 0)
	fn(q, g, t)
	load([(q, 1), (g, 2)])
	# Die Tür reicht schräg gestellt weiter nach vorn
	low = half if flat else (.65 if name == 'door' else .35)
	view = stage.View(-half, -half if flat else -1.75 * half, half, low)
	F = lambda p: tuple(FACE @ np.array(p, float))
	stage.lamp('SUN', 'haupt', 2.6, F((-2.2, -3.4, 4.2)), (0, 0, 0), size=.03)
	stage.lamp('SUN', 'farbe', 3.0, F((3.0, -.3, -1.6)), (0, 0, 0), size=.05)
	stage.lamp('AREA', 'fuell', 260, F((1, -5, 1)), (0, 0, 0), size=6)
	L = stage.layers(view, f'fx_{name}', 16)
	return L, tone, view


def paint(L, tone):
	c = ink.hexa(tone) ** (1 / 2.2)
	colors = {'haupt': ('fff2dc', 1.0), 'farbe': (tone, 1.15), 'fuell': ('8088c8', .55)}
	img, cov, _ = ink.draw(L, colors, exposure=1.9, weight=1.5, crush=.8)
	rgb = ink.grade(img) / 255.0
	# Satter: etwas weg vom Grau
	m = rgb.mean(-1, keepdims=True)
	rgb = np.clip(m + (rgb - m) * 1.25, 0, 1)
	a = np.clip(cov, 0, 1)
	hard = (a > .5).astype(np.uint8)
	el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
	# Kräftige Tuschekontur, unten rechts dicker, dazu ein schmaler farbiger Schein
	edge = cv2.dilate(hard, el(9))
	edge |= np.roll(cv2.dilate(hard, el(7)), (2, 2), (0, 1))
	line = np.maximum(blur(edge, .8), a)
	col = rgb * a[..., None] + np.array([.035, .025, .06]) * (1 - a[..., None])
	return pack(*halo(col, line, edge.astype(np.float32), c, 9, .55))


def fade_edge(im, m=14):
	h, w = im.shape[:2]
	x = np.minimum(np.arange(w), np.arange(w)[::-1]) / m
	y = np.minimum(np.arange(h), np.arange(h)[::-1]) / m
	im[..., 3] = (im[..., 3] * np.clip(np.minimum(x[None], y[:, None]), 0, 1)).astype(np.uint8)
	return im


# ---------------------------------------------------------------- Leuchteffekte als Tonwerte
def tongue(s, pts, w, col, y=0.0, flat=.35):
	"""Flammenzunge entlang pts (x, z in der Bildebene), Breite w je Punkt."""
	p = np.array(pts, float)
	d = np.gradient(p, axis=0)
	d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
	o = np.stack([-d[:, 1], d[:, 0]], 1) * np.array(w)[:, None]
	up, lo = p + o, p - o
	for i in range(len(p) - 1):
		s.add([(up[i][0], y, up[i][1]), (up[i + 1][0], y, up[i + 1][1]), (lo[i + 1][0], y, lo[i + 1][1]), (lo[i][0], y, lo[i][1])], [[0, 1, 2, 3]], np.array([col] * 3), 0)


def tones(shape, view, tag):
	"""Nur die Farbe der vordersten Fläche, vierfach geglättet."""
	load([(shape, 2)])
	g = stage.geometry(view, tag)
	on = (g['id'] > 0).astype(np.float32)
	v = np.clip(g['col'][..., 0].astype(np.float32), 0, 1) * on
	half = lambda a: cv2.resize(a, (view.w, view.h), interpolation=cv2.INTER_AREA)
	return half(v), half(on)


def inked(v, on):
	"""Blau = Tonwert, Grün = Tuscheanteil, Alpha = Deckung. Die Kontur schwankt wie von Hand gezogen."""
	hard = (on > .5).astype(np.uint8)
	n = cv2.resize(np.random.default_rng(3).random((on.shape[0] // 14 + 2, on.shape[1] // 14 + 2)).astype(np.float32), on.shape[::-1], interpolation=cv2.INTER_CUBIC)
	d = cv2.distanceTransform(1 - hard, cv2.DIST_L2, 5)
	line = np.clip(2.2 + 4.2 * n - d + .5, 0, 1)
	fill = np.where(hard > 0, v, 0)
	return fade_edge((np.clip(np.dstack([0 * v, line * (1 - on), fill, np.maximum(line, on)]), 0, 1) * 255 + .5).astype(np.uint8))


def sheet(frames, cols):
	h, w = frames[0].shape[:2]
	rows = -(-len(frames) // cols)
	o = np.zeros((h * rows, w * cols, 4), np.uint8)
	for i, f in enumerate(frames):
		o[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = f
	return o


def save(name, frames, cols):
	OUT.mkdir(parents=True, exist_ok=True)
	cv2.imwrite(str(OUT / f'{name}.png'), sheet(frames, cols))
	h, w = frames[0].shape[:2]
	print(name, len(frames), w, h, flush=True)


def tail(n=8):
	"""Schweif nach links, Kopf rechts bei x = 0. Nahtlose Schleife."""
	fr = []
	for f in range(n):
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		ph = TAU * f / n
		u = np.linspace(0, 1, 18)
		wave = lambda u, k, o: math.sin(u * 7.5 * k - ph + o) * .085 * u ** .8
		for layer, (tone, k, y) in enumerate(((.30, 1.0, .3), (.62, .66, .1), (1.0, .34, -.1))):
			long = 1.75 * (1.0, .82, .56)[layer]
			body_ = [(-a * long + .12, wave(a, 1, 0)) for a in u]
			tongue(s, body_, [.225 * k * min(1, (a + .05) * 7) ** .5 * (1 - a) ** .8 * (1 + .12 * math.sin(a * 16 - ph * 2)) + .002 for a in u], tone, y)
			if layer < 2:
				# Abgerissene Zungen oben und unten
				for j in range(4):
					q = (j / 4 + f / n / 1.0 * (1 / 4) * (1 if True else 0)) % 1
					sd = 1 if j % 2 else -1
					x0, ln = -.12 - q * 1.15, .42 * (1 - q * .5)
					z0 = sd * (.15 - .05 * q) + wave(q * .7, 1, 0)
					tongue(s, [(x0 - a * ln, z0 + sd * (.10 * math.sin(a * 2.4) * (1 - q * .4))) for a in u], [.062 * k * math.sin(math.pi * min(1, a * .92 + .08)) * (1 - q * .55) * (1 if layer == 0 else .8) + .001 for a in u], tone, y + .02)
		v, on = tones(s, stage.View(-1.95, -.5, .35, .5), 'tail')
		fr.append(inked(v, on))
	# Vier Zungen rücken je Umlauf um eine Stelle weiter: bei gerader Schleife passt oben auf unten erst nach zwei Runden
	save('tail', fr, 2)


def bolt(n=4):
	"""Blitz von links nach rechts, 4 Einheiten lang."""
	fr = []
	for f in range(n):
		r = np.random.default_rng(20 + f)
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		xs = np.linspace(-1.95, 1.95, 15)
		zs = r.uniform(.05, .2, 15) * np.where(np.arange(15) % 2, 1, -1)
		zs[[0, -1]] = 0
		main = np.stack([xs + r.uniform(-.06, .06, 15), zs], 1)
		forks = []
		for i in (3, 6, 9, 11):
			p = main[i]
			sd = np.sign(p[1])
			forks.append(np.array([p, p + (.2, .10 * sd), p + (.3, .26 * sd), p + (.52, .30 * sd)]))
		for tone, w, y in ((.36, .085, .2), (.7, .05, 0), (1.0, .024, -.2)):
			for pts, k in [(main, 1.0)] + [(q, .6) for q in forks]:
				for i in range(len(pts) - 1):
					a, b = pts[i], pts[i + 1]
					e = (1 - i / (len(pts) - 1)) if k < 1 else 1
					e2 = (1 - (i + 1) / (len(pts) - 1)) if k < 1 else 1
					d = (b - a) / np.linalg.norm(b - a)
					o = np.array((-d[1], d[0])) * w * k
					# Spitze Ecken statt runder Gelenke
					A, B = a - d * w * .7, b + d * w * .7
					s.add([(A[0], y, A[1]), ((a + o * 1.0)[0] + d[0] * w, y, (a + o)[1] + d[1] * w), ((b + o * e2)[0] - d[0] * w, y, (b + o * e2)[1] - d[1] * w), (B[0], y, B[1]), ((b - o * e2)[0] - d[0] * w, y, (b - o * e2)[1] - d[1] * w), ((a - o * max(e, .1))[0] + d[0] * w, y, (a - o * max(e, .1))[1] + d[1] * w)], [[0, 1, 2, 3, 4, 5]], np.array([tone] * 3), 0)
		v, on = tones(s, stage.View(-2.05, -.55, 2.05, .55), 'bolt')
		fr.append(inked(v, on))
	save('bolt', fr, 1)


def blast(n=12):
	"""Explosion am Boden, Radius 1: Flammenkranz, der nach außen schlägt und zu Rauchfetzen zerfällt."""
	fr = []
	r = np.random.default_rng(8)
	seeds = r.uniform(0, 1, (40, 4))
	for f in range(n):
		t = (f + .6) / n
		out = 1 - (1 - t) ** 2.6
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		ell = lambda a, rad: (math.cos(a) * rad, math.sin(a) * rad * stage.PROJ)
		heat = max(0, 1 - t * 1.25)
		for layer, (tone, k, y) in enumerate(((.30, 1.0, .3), (.62, .68, .1), (1.0, .36, -.1))):
			life = 1 - t ** (2.4, 1.7, 1.1)[layer]
			if life <= .02:
				continue
			for i in range(22):
				sd = seeds[i]
				a = TAU * i / 22 + sd[0] * .2
				far = (.55 + .45 * out) * (.86 + .2 * sd[1])
				near = far * max(0, 1.25 * t - .12) ** .8 * .86
				hook = (.35 + .5 * sd[2]) * (1 if i % 2 else -1) * t
				u = np.linspace(0, 1, 12)
				pts = []
				for q in u:
					rad = near + (far - near) * q * (1 if layer == 0 else (.86, .7)[layer - 1])
					x, z = ell(a + hook * q * q * .5, rad)
					# Vordere Zungen fallen nach unten, hintere schlagen hoch
					pts.append((x, z + (.10 + .42 * q ** 1.3 * (.5 + sd[3])) * (.62 + .38 * math.sin(a)) * (1 - t * .55)))
				w = .25 * k * life * (1 - .3 * t) * (.7 + .6 * sd[1])
				tongue(s, pts, [w * (q + .02) ** .45 * (1 - q) ** .9 + .001 for q in u], tone, y - .001 * i)
			# Glutball in der Mitte, reißt früh auf
			if t < .42:
				b = (1 - t / .42) ** .6 * .52 * (k ** .7)
				m = 14
				ring = [(math.cos(TAU * j / m) * b * (1.12 if j % 2 else .82), .14 + math.sin(TAU * j / m) * b * .85 * (1.12 if j % 2 else .82)) for j in range(m)]
				s.add([(x, y - .05, z) for x, z in ring], [list(range(m))], np.array([tone] * 3), 0)
			# Funken
			for i in range(22, 40):
				sd = seeds[i]
				a = TAU * sd[0]
				x, z = ell(a, (.35 + .85 * sd[1]) * out)
				z += (.5 + .4 * sd[3]) * math.sin(math.pi * min(1, t * 1.05))
				L = .13 * life * (.5 + sd[2])
				d = np.array((math.cos(a), math.sin(a) * .65 + .7 * math.cos(math.pi * t)))
				d /= np.linalg.norm(d)
				tongue(s, [np.array((x, z)) + d * L * q for q in np.linspace(-1, 1, 7)], [.034 * k * life * math.sin(math.pi * (q + .02) / 1.04) + .001 for q in np.linspace(0, 1, 7)], tone, y)
		if not s.f:
			continue
		v, on = tones(s, stage.View(-1.3, -1.35, 1.3, .95), 'blast')
		fr.append(inked(v, on))
	save('blast', fr, 4)


def layers3():
	return enumerate(((.30, 1.0, .3), (.62, .66, .1), (1.0, .34, -.1)))


def flame(n=8):
	"""Flammensäule aus dem Boden, 1,6 hoch, nahtlose Schleife."""
	fr = []
	for f in range(n):
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		ph = TAU * f / n
		u = np.linspace(0, 1, 16)
		for layer, (tone, k, y) in layers3():
			for i, (x, h) in enumerate(((-.26, .85), (.27, .95), (-.13, 1.25), (.15, 1.15), (0, 1.62))):
				h *= (1, .78, .5)[layer] * (1 + .07 * math.sin(ph + i * 2))
				sway = lambda a: .11 * a ** 1.3 * math.sin(a * 5 - ph + i * 1.7) - x * a * .7
				tongue(s, [(x + sway(a), a * h) for a in u], [(.21 if i < 4 else .27) * k * min(1, (a + .10) * 5) ** .5 * (1 - a) ** .75 + .001 for a in u], tone, y - .001 * i)
			for j in range(4):
				q = (j / 4 + f / n) % 1
				sd = 1 if j % 2 else -1
				z0 = .6 + q * .95
				tongue(s, [(sd * (.26 - .1 * q) + .05 * math.sin(a * 3 + j), z0 + a * .26 * (1 - q)) for a in np.linspace(0, 1, 8)], [.06 * k * (1 - q) * math.sin(math.pi * min(1, a * .92 + .08)) + .001 for a in np.linspace(0, 1, 8)], tone, y + .02)
		v, on = tones(s, stage.View(-.6, -1.85, .6, .2), 'flame')
		fr.append(inked(v, on))
	save('flame', fr, 4)


def tornado(n=8):
	"""Windhose: Bänder, die sich um einen schwankenden Trichter drehen."""
	fr = []
	for f in range(n):
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		ph = TAU * f / n
		for layer, (tone, k, y) in layers3():
			for i in range(9):
				share = i / 8
				wide = .16 + .56 * share ** 1.15
				z = .06 + share * 1.38
				mx = .10 * share * math.sin(ph + share * 3.2)
				# Drei Bänder je Ring: eine Drittelrunde schließt die Schleife
				for j in range(3):
					a0 = ph / 3 * -1 + TAU * j / 3 + i * 1.15
					u = np.linspace(0, 1, 14)
					long = (1.75, 1.45, 1.0)[layer]
					pts = [(mx + math.cos(a0 - long * q) * wide, z + math.sin(a0 - long * q) * wide * .30) for q in u]
					front = math.sin(a0 - long * .5) < 0
					if layer == 2 and not front:
						continue
					w = (.085 + .05 * share) * k * (1 if front else .7)
					tongue(s, pts, [w * (q + .03) ** .5 * (1 - q) ** .7 * 1.5 + .001 for q in u], tone * (1 if front else .8), y - (.05 if front else -.5) - .001 * i)
		v, on = tones(s, stage.View(-.95, -1.75, .95, .2), 'tornado')
		fr.append(inked(v, on))
	save('tornado', fr, 4)


def wave(n=4):
	"""Druckwelle, die nach rechts über den Boden rollt. Von oben gesehen, das Spiel dreht und staucht sie."""
	fr = []
	for f in range(n):
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		ph = TAU * f / n
		for layer, (tone, k, y) in layers3():
			u = np.linspace(0, 1, 26)
			arc = lambda q, r: (math.cos(-1.25 + 2.5 * q) * r * .92 - .52, math.sin(-1.25 + 2.5 * q) * r)
			tongue(s, [arc(q, .86) for q in u], [.13 * k * math.sin(math.pi * (q * .98 + .01)) ** .6 for q in u], tone, y)
			for i in range(11):
				q = (i + .5) / 11
				p = np.array(arc(q, .84))
				a = -1.25 + 2.5 * q
				L = (.50 + .16 * math.sin(ph + i * 2.1)) * math.sin(math.pi * (q * .8 + .1)) * (1, .8, .55)[layer]
				back = np.array((-1.0, -math.sin(a) * .18))
				tongue(s, [p + back * L * a_ + (0, .03 * math.sin(a_ * 6 - ph + i)) for a_ in np.linspace(0, 1, 9)], [.085 * k * (1 - a_) ** .8 + .001 for a_ in np.linspace(0, 1, 9)], tone, y + .01)
		v, on = tones(s, stage.View(-1.15, -1.0, .55, 1.0), 'wave')
		fr.append(inked(v, on))
	save('wave', fr, 4)


def hit(n=6):
	"""Aufschlag: ein kurzer, zackiger Stern, der nach außen zerreißt. Radius 1."""
	fr = []
	r = np.random.default_rng(12)
	sd = r.uniform(0, 1, (15, 3))
	for f in range(n):
		t = (f + .5) / n
		out = 1 - (1 - t) ** 3
		s = Shape(1)
		s.at = [(FACE, np.zeros(3))]
		for layer, (tone, k, y) in layers3():
			life = 1 - t ** (2.2, 1.6, 1.1)[layer]
			for i in range(15):
				a = TAU * i / 15 + sd[i][0] * .3
				far = (.5 + .5 * out) * (1.0 if i % 3 == 0 else .52 + .2 * sd[i][1]) * (1, .86, .66)[layer]
				near = far * max(0, 1.3 * t - .15) * .9
				d = np.array((math.cos(a), math.sin(a)))
				tongue(s, [d * (near + (far - near) * q) for q in np.linspace(0, 1, 9)], [(.17 if i % 3 == 0 else .12) * k * life * (q + .02) ** .35 * (1 - q) + .001 for q in np.linspace(0, 1, 9)], tone, y - .001 * i)
		v, on = tones(s, stage.View(-1.1, -1.1, 1.1, 1.1), 'hit')
		fr.append(inked(v, on))
	save('hit', fr, 3)


GLOWS = {'tail': tail, 'bolt': bolt, 'blast': blast, 'flame': flame, 'tornado': tornado, 'wave': wave, 'hit': hit}


def main(names):
	for name in names:
		if name in GLOWS:
			GLOWS[name]()
			continue
		_, flat, dirs, steps, _, _ = models.LIST[name]
		fr = []
		for s in range(steps):
			for d in range(dirs):
				L, tone, _ = body(name, TAU * d / dirs, s / steps)
				fr.append(fade_edge(paint(L, tone)))
		save(name, fr, 4 if len(fr) > 4 else len(fr))


if __name__ == '__main__':
	main(sys.argv[1:] or [*models.LIST, *GLOWS])
