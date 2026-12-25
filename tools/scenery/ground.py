"""Malt Böden, Einlegearbeiten, Pfützen und Schnee als flache Tuscheflächen.

python tools/scenery/ground.py [town crypt siele paving rugs traces glow bridge saucer]     ohne Namen alle, rund 15 Sekunden
Alles liegt in Draufsicht, die Weltprojektion staucht es im Spiel. Der Boden wird um 45 Grad gedreht,
darum fällt das Licht hier von links ins Bild. Er bleibt absichtlich ruhiger und dunkler als die Figuren.
"""
import math
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build import ROOT, save

TAU = math.tau
FONT = ROOT / 'assets/fonts/AlegreyaSansSC-ExtraBold.ttf'


def rgb(c):
	return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
	a, b = rgb(a) if isinstance(a, str) else a, rgb(b) if isinstance(b, str) else b
	return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Sheet:
	"""Zeichenfläche in doppelter Auflösung. wrap = beide Achsen laufen nahtlos um."""
	def __init__(self, w, h, back=None, wrap=False):
		self.w, self.h, self.wrap = w, h, wrap
		self.im = np.zeros((h * 2, w * 2, 4), np.uint8)
		if back:
			self.im[:] = (*rgb(back), 255)

	def poly(self, pts, c, a=1.0):
		c = rgb(c) if isinstance(c, str) else c
		pts = np.array(pts, float) * 2
		for ox in ((-1, 0, 1) if self.wrap else (0,)):
			for oy in ((-1, 0, 1) if self.wrap else (0,)):
				q = np.round(pts + (ox * self.w * 2, oy * self.h * 2)).astype(np.int32)
				lo, hi = np.maximum(q.min(0), 0), np.minimum(q.max(0) + 1, (self.w * 2, self.h * 2))
				if (hi <= lo).any():
					continue
				if a >= 1:
					cv2.fillPoly(self.im, [q], (*c, 255))
					continue
				part = self.im[lo[1]:hi[1], lo[0]:hi[0]]
				m = np.zeros(part.shape[:2], np.uint8)
				cv2.fillPoly(m, [q - lo.astype(np.int32)], 1)
				old = part[m > 0].astype(np.float32)
				k = old[:, 3:] / 255
				out = a + k * (1 - a)
				part[m > 0] = np.concatenate([(np.array(c) * a + old[:, :3] * k * (1 - a)) / out, out * 255], 1).round()

	def line(self, pts, w, c, a=1.0, taper=False):
		"""Strich mit Breite. taper = läuft wie ein Federstrich spitz aus."""
		pts = np.array(pts, float)
		n = len(pts)
		l, r = [], []
		for i in range(n):
			d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
			d = d / max(1e-6, np.hypot(*d))
			k = w / 2 * (math.sin(math.pi * (i + .15) / (n - .7)) if taper else 1)
			l.append(pts[i] + (-d[1] * k, d[0] * k))
			r.append(pts[i] - (-d[1] * k, d[0] * k))
		self.poly(l + r[::-1], c, a)

	def disc(self, c, r, col, a=1.0, n=48, turn=0.0):
		self.poly([(c[0] + math.cos(turn + TAU * i / n) * r, c[1] + math.sin(turn + TAU * i / n) * r) for i in range(n)], col, a)

	def ring(self, c, r, w, col, a=1.0, n=96, turn=0.0):
		for i in range(n):
			p, q = turn + TAU * i / n, turn + TAU * (i + 1) / n
			self.poly([(c[0] + math.cos(t) * s, c[1] + math.sin(t) * s) for t, s in ((p, r - w / 2), (p, r + w / 2), (q, r + w / 2), (q, r - w / 2))], col, a)

	def text(self, s, at, size, col, turn=0.0):
		f = ImageFont.truetype(str(FONT), size * 2)
		k = size * 5
		g = Image.new('L', (k, k))
		ImageDraw.Draw(g).text((k / 2, k / 2), s, 255, f, 'mm')
		g = np.array(g.rotate(-math.degrees(turn), Image.BICUBIC))
		ys, xs = np.where(g > 127)
		self.im[ys + round(at[1] * 2 - k / 2), xs + round(at[0] * 2 - k / 2)] = (*rgb(col), 255)

	def out(self, path):
		f = self.im.astype(np.uint16)
		f[..., :3] = f[..., :3] * f[..., 3:] // 255
		s = cv2.resize(f, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32)
		s[..., :3] = s[..., :3] / np.maximum(s[..., 3:] / 255, 1e-3)
		s = s.round().clip(0, 255).astype(np.uint8)
		save(s if self.im[..., 3].min() < 255 else s[..., :3], ROOT / path)


# ------------------------------------------------------------------ Pflaster
def slab(s, rng, x, y, w, h, tones, light, dark, gap=5.0, edge=9.0, deco=None):
	"""Eine Platte: Grundton, Lichtkante links und oben, Schattenkante rechts, manchmal eine gebrochene Fläche."""
	j = lambda: rng.uniform(-3, 3)
	g = gap
	cut = [rng.uniform(5, 16) if rng.random() < .8 else rng.uniform(22, 44) for _ in range(4)]
	x0, y0, x1, y1 = x + g + j() * .4, y + g + j() * .4, x + w - g + j() * .4, y + h - g + j() * .4
	cut = [min(c, (y1 - y0) * .4) for c in cut]
	p = [(x0 + cut[0], y0), (x1 - cut[1], y0), (x1, y0 + cut[1]), (x1, y1 - cut[2]), (x1 - cut[2], y1), (x0 + cut[3], y1), (x0, y1 - cut[3]), (x0, y0 + cut[0])]
	base = tones[int(rng.integers(len(tones)))]
	s.poly(p, base)
	if rng.random() < .55 and w > 90:
		a, b = x0 + (x1 - x0) * rng.uniform(.3, .8), x0 + (x1 - x0) * rng.uniform(.25, .85)
		s.poly([(a, y0), (x1 - cut[1], y0), (x1, y0 + cut[1]), (x1, y1 - cut[2]), (x1 - cut[2], y1), (b, y1)], mix(base, dark, .34))
	e = edge
	s.poly([p[7], p[6], p[5], (p[5][0] + e * .4, y1 - e * .55), (x0 + e, y1 - cut[3] - e * .3), (x0 + e, y0 + cut[0] + e * .3)], mix(base, light, .62))
	s.poly([p[7], p[0], p[1], (p[1][0] - e, y0 + e * .5), (p[0][0] + e * .5, y0 + e * .5), (x0 + e, y0 + cut[0] + e * .3)], mix(base, light, .34))
	s.poly([p[2], p[3], (x1 - e * .7, y1 - cut[2] - e * .3), (x1 - e * .7, y0 + cut[1] + e * .3)], mix(base, dark, .62))
	if deco:
		deco(s, (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0), base)
	elif rng.random() < .3 and w > 100:
		q = np.array([x0 + (x1 - x0) * rng.uniform(.2, .8), y0 if rng.random() < .5 else y1])
		d = np.array([rng.uniform(-.6, .6), 1 if q[1] == y0 else -1])
		pts = [q]
		for _ in range(int(rng.integers(2, 5))):
			d = d + (rng.uniform(-.9, .9), 0)
			pts.append(pts[-1] + d * (y1 - y0) * .17)
		s.line(pts, 6.5, dark, taper=True)
		s.line(np.array(pts[1:]) + (3.4, 0), 2.6, mix(base, light, .5), taper=True)


def courses(s, rng, S, rows, wide, tones, light, dark, deco=None, chance=.0, narrow=None, **kw):
	y = 0
	total = sum(rows)
	for i, r in enumerate(rows):
		h = r * S / total
		if narrow and r < 1:
			narrow(s, rng, y, h, S)
			y += h
			continue
		n = max(3, round(S / (wide * (h / (S / total)) ** .5)))
		w = rng.uniform(.62, 1.4, n)
		w = w / w.sum() * S
		x = rng.uniform(0, 200)
		for k in w:
			slab(s, rng, x, y, k, h, tones, light, dark, deco=deco if deco and rng.random() < chance and k > h * .85 else None, **kw)
			x += k
		y += h


def town():
	S, rng = 1254, np.random.default_rng(41)
	T, L, D = ['3a3454', '413858', '36385a', '3d3a5e', '463a58'], '8478a4', '151126'
	s = Sheet(S, S, '120e20', True)

	def star(s, x, y, r, b):
		r *= .30
		s.poly([(x, y - r * 1.15), (x + r * 1.15, y), (x, y + r * 1.15), (x - r * 1.15, y)], D)
		for i in range(8):
			a, q, l = TAU * i / 8, TAU * (i + .5) / 8, r * (.98 if i % 2 == 0 else .55)
			for k, c in ((-1, mix(b, L, .5)), (1, mix(b, D, .25))):
				s.poly([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l), (x + math.cos(a + k * .5) * r * .26, y + math.sin(a + k * .5) * r * .26)], c)

	def band(s, rng, y, h, S):
		n = 14
		for i in range(n):
			x, w = i * S / n, S / n
			b = T[int(rng.integers(len(T)))]
			s.poly([(x + 4, y + h / 2), (x + w / 2, y + 5), (x + w - 4, y + h / 2), (x + w / 2, y + h - 5)], mix(b, L, .10))
			s.poly([(x + 4, y + h / 2), (x + w / 2, y + 5), (x + w / 2, y + 14), (x + 15, y + h / 2), (x + w / 2, y + h - 14), (x + w / 2, y + h - 5)], mix(b, L, .5))
			for k in (y + 5, y + h - 5):
				m = 1 if k < y + h / 2 else -1
				s.poly([(x + w / 2 + 6, k), (x + w * 1.5 - 6, k), (x + w, k + m * (h / 2 - 11))], mix(b, D, .32))

	courses(s, rng, S, [1.2, 1.0, .42, 1.15, 1.0, 1.1, .42], 250, T, L, D, star, .16, band)
	for _ in range(15):
		x, y, k = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(16, 38)
		q = [(x - k, y), (x - k * .3, y - k * .28), (x + k * .5, y - k * .16), (x + k * 1.2, y + k * .06), (x + k * .2, y + k * .24)]
		s.poly([(a + 2, b + 5) for a, b in q], D)
		s.poly(q, 'b4c4ea')
		s.poly([q[0], q[4], q[3], (x + k * .3, y + k * .08)], '7c8cc4')
	s.out('assets/hub/floor.png')


def crypt():
	S, rng = 1024, np.random.default_rng(52)
	T, L, D = ['5c4a3e', '665244', '54463e', '604c46', '6c5844'], 'b09468', '1c1218'
	s = Sheet(S, S, '170f14', True)

	def glass(s, x, y, r, b):
		"""Eingemeißelte Sanduhr."""
		r *= .34
		s.poly([(x - r * .8, y - r * 1.1), (x + r * .8, y - r * 1.1), (x + r * .8, y + r * 1.1), (x - r * .8, y + r * 1.1)], mix(b, D, .5))
		for k, c in ((-1, mix(b, L, .55)), (1, mix(b, L, .22))):
			s.poly([(x - r * .6, y + k * r * .9), (x + r * .6, y + k * r * .9), (x, y)], c)

	courses(s, rng, S, [1.15, .95, 1.1, 1.0, 1.2], 215, T, L, D, glass, .16)
	for _ in range(16):
		x, y, k = rng.uniform(0, S), rng.uniform(0, S), rng.uniform(6, 15)
		s.poly([(x - k, y), (x, y - k * .7), (x + k * 1.3, y + k * .2), (x + k * .2, y + k * .8)], D)
		s.poly([(x - k * .7, y - 2), (x, y - k * .7), (x + k * .8, y - 1)], '9a8258')
	s.out('assets/crypt/floor.png')


def siele():
	S, rng = 1024, np.random.default_rng(63)
	T, L, D = ['28504e', '2c5854', '264a50', '2e5a4e', '235052'], '7cc4a4', '08181e'
	s = Sheet(S, S, '07151a', True)

	def wave(s, x, y, r, b):
		r *= .32
		s.disc((x, y), r * 1.2, mix(b, D, .5), n=8, turn=TAU / 16)
		for i in range(3):
			k = (i - 1) * r * .6
			s.poly([(x - r * .9, y + k), (x - r * .45, y + k - r * .34), (x, y + k), (x + r * .45, y + k - r * .34), (x + r * .9, y + k), (x + r * .45, y + k - r * .08), (x, y + k + r * .26), (x - r * .45, y + k - r * .08)], mix(b, L, .5))

	courses(s, rng, S, [1, 1, 1.1, .95, 1.05, 1, .9], 170, T, L, D, wave, .10, edge=7.5, gap=4.4)
	for _ in range(20):
		x, y = rng.uniform(0, S), rng.uniform(0, S)
		for i in range(3):
			a, k = rng.uniform(0, TAU), rng.uniform(9, 20)
			d = np.array([math.cos(a), math.sin(a)]) * k
			e = np.array([-d[1], d[0]]) * .4
			o = np.array([x, y])
			s.poly([o - d * .3 + (2, 4), o + e + (2, 4), o + d + (2, 4), o - e + (2, 4)], D)
			s.poly([o - d * .3, o + e, o + d, o - e], '2c7a4c')
			s.poly([o - d * .3, o + e, o + d], '4ca85c')
	s.out('assets/siele/floor.png')


# ------------------------------------------------------------------ Domplatz
COURT = [(0, 300), (300, 0), (1300, 0), (1600, 300), (1600, 900), (1400, 900), (1400, 1400), (1000, 1400), (1000, 1600), (500, 1600), (500, 1350), (100, 1350), (100, 1000), (0, 1000)]
NUM = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def star(s, c, r, n, a, b, inner=.3, turn=-math.pi / 2):
	"""Stern aus geteilten Strahlen, eine Hälfte hell, eine dunkel."""
	for i in range(n):
		t = turn + TAU * i / n
		for k, col in ((-1, a), (1, b)):
			q = t + k * TAU / n / 2
			s.poly([c, (c[0] + math.cos(t) * r, c[1] + math.sin(t) * r), (c[0] + math.cos(q) * r * inner, c[1] + math.sin(q) * r * inner)], col)


def curbs(s, rng, shape, tones, light, ink, snow=None):
	for i, a in enumerate(shape):
		a, b = np.array(a, float), np.array(shape[(i + 1) % len(shape)], float)
		d = (b - a) / np.hypot(*(b - a))
		v = np.array([-d[1], d[0]])
		n = max(1, round(np.hypot(*(b - a)) / 84))
		for j in range(n):
			p, q, k = a + (b - a) * j / n, a + (b - a) * (j + 1) / n, rng.uniform(34, 44)
			s.poly([p, q, q + v * (k + 3), p + v * (k + 3)], ink)
			p, q = p + d * 2, q - d * 2
			t = tones[int(rng.integers(len(tones)))]
			s.poly([p + v * 3, q + v * 3, q + v * k, p + v * k], t)
			s.poly([p + v * (k - 7), q + v * (k - 7), q + v * k, p + v * k], light)
			if snow and rng.random() < .5:
				m, w = (p + q) / 2 + v * 14, rng.uniform(20, 36)
				q = [m - d * w - v * 6, m - d * w * .5 - v * rng.uniform(8, 13), m + d * w * .3 - v * rng.uniform(7, 12), m + d * w - v * 4, m + d * w * .7 + v * rng.uniform(5, 12), m + d * w * .1 + v * rng.uniform(2, 7), m - d * w * .5 + v * rng.uniform(8, 15)]
				s.poly([x + (0, 5) for x in q], ink)
				s.poly(q, snow[0])
				s.poly([q[0], q[3], q[4], q[5], q[6]], snow[1])


def paving():
	rng = np.random.default_rng(74)
	s = Sheet(1600, 1600)
	ink, gold, pale, night = '100c1e', 'a87c4c', 'e0b874', '1e1a38'
	# Prozessionsweg: dunkler Läufer aus Stein zwischen zwei Bändern
	s.poly([(686, 0), (914, 0), (914, 1600), (686, 1600)], '2a2048', .62)
	for x in (666, 934):
		s.poly([(x - 23, 0), (x + 23, 0), (x + 23, 1600), (x - 23, 1600)], ink)
		for j in range(20):
			y = j * 80
			s.poly([(x - 18, y + 4), (x + 18, y + 4), (x + 18, y + 76), (x - 18, y + 76)], ('3e3658', '463a5a', '383a5e')[j % 3])
			s.poly([(x - 18, y + 4), (x - 11, y + 11), (x - 11, y + 69), (x - 18, y + 76)], '75689a')
			s.poly([(x, y + 18), (x + 12, y + 40), (x, y + 62), (x - 12, y + 40)], ink)
			s.poly([(x, y + 23), (x - 9, y + 40), (x, y + 57)], pale)
			s.poly([(x, y + 23), (x + 9, y + 40), (x, y + 57)], gold)
	for y in (160, 380, 1290, 1470):
		star(s, (800, y), 74, 4, '6c5c94', '3c3260', .34)
		star(s, (800, y), 46, 4, gold, '5c4242', .36, -math.pi / 4)
	c = (800, 873)
	s.disc(c, 280, ink)
	s.disc(c, 272, gold)
	s.disc(c, 264, ink)
	s.disc(c, 259, night)
	for i in range(60):
		a = TAU * i / 60
		r0 = 236 if i % 5 else 226
		s.line([(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for r in (r0, 252)], 6 if i % 5 else 11, gold if i % 5 else pale)
	s.ring(c, 222, 4, gold)
	for i, t in enumerate(NUM):
		a = TAU * i / 12 - math.pi / 2
		s.text(t, (c[0] + math.cos(a) * 192, c[1] + math.sin(a) * 192), 40, pale, a + math.pi / 2)
	# Die dreizehnte Stunde klemmt zwischen zwölf und eins.
	a = TAU / 24 - math.pi / 2
	for r, w, col in ((258, .115, ink), (252, .095, 'c03a34')):
		s.poly([(c[0] + math.cos(a + k * w) * q, c[1] + math.sin(a + k * w) * q) for k, q in ((-1, r), (1, r), (.55, 172 + (258 - r)))], col)
	s.disc(c, 160, ink)
	s.disc(c, 154, '2c2650')
	star(s, c, 150, 12, '4c4478', '221c40', .42, -math.pi / 2 + TAU / 24)
	star(s, c, 148, 4, pale, '8a6240', .24)
	star(s, c, 96, 4, gold, '5e4240', .28, -math.pi / 4)
	s.disc(c, 21, ink, n=8)
	s.disc(c, 14, pale, n=8)
	for x, y in ((1040, 215), (298, 480), (251, 960), (1309, 1088), (1010, 1290)):
		s.disc((x, y), 47, ink, n=10)
		s.disc((x, y), 43, '6a6088', n=10)
		s.disc((x, y), 34, '0a0814', n=10)
		for k in range(-2, 3):
			w = math.sqrt(36 * 36 - (k * 14) ** 2)
			s.line([(x + k * 14, y - w), (x + k * 14, y + w)], 5, '565074')
	curbs(s, rng, COURT, ['3a3454', '463c60', '343556'], '8c80ac', ink, ('c8d6f6', '8494cc'))
	mask = np.zeros((3200, 3200), np.uint8)
	cv2.fillPoly(mask, [np.array(COURT, np.int32) * 2], 1)
	s.im[mask == 0] = 0
	s.out('art/paving.png')


# ------------------------------------------------------------------ Einlegearbeiten der Räume
RUGS = {	# Grund, dunkler Ton, Strahl, Metall, Metall im Schatten, Radius, Läuferbreite, Muster
	'cathedral_gate': ('6e1630', '3c0c22', 'c8303c', 'e8b058', '8a5230', 235, 460, 'wings'),
	'shop': ('5c2438', '30142a', 'e08a4c', 'e0a45c', '84502e', 190, 330, 'sun'),
	'treasure': ('5e2c38', '32162a', 'f0bc50', 'f0b84c', '94602a', 190, 330, 'sun'),
	'rest': ('124e50', '0a2a34', '7cd8b0', '9cd0a8', '3c6e68', 190, 330, 'sun'),
	'event': ('3a2464', '1c1238', 'c890f4', 'b890e0', '5c3c88', 195, 0, 'moon'),
	'elite': ('3a2430', '1a1020', 'f4b444', 'e8a83c', '80501e', 195, 0, 'sun'),
	'curse': ('4c1236', '20081e', 'f0487c', 'd0487c', '6c1c44', 195, 0, 'eye'),
	'graveyard': ('104038', '081e24', '4cd8a4', '58b890', '205c50', 290, 0, 'eye'),
}


def rug(key):
	ground, deep, ray, metal, dim, R, strip, kind = RUGS[key]
	s = Sheet(1120, 830)
	c, ink = (560, 415), '0e0a18'
	if strip:
		w = strip / 2
		s.poly([(560 - w - 8, 0), (560 + w + 8, 0), (560 + w + 8, 830), (560 - w - 8, 830)], ink)
		s.poly([(560 - w, 0), (560 + w, 0), (560 + w, 830), (560 - w, 830)], metal)
		s.poly([(560 - w + 9, 0), (560 + w - 9, 0), (560 + w - 9, 830), (560 - w + 9, 830)], deep)
		s.poly([(560 - w + 38, 0), (560 + w - 38, 0), (560 + w - 38, 830), (560 - w + 38, 830)], ground)
		s.poly([(560 + w * .18, 0), (560 + w - 38, 0), (560 + w - 38, 830), (560 - w * .06, 830)], mix(ground, deep, .4))
		for y in range(0, 830, 46):
			for k in (-1, 1):
				x = 560 + k * (w - 23)
				s.poly([(x, y + 6), (x + 10, y + 23), (x, y + 40), (x - 10, y + 23)], metal)
				s.poly([(x, y + 6), (x + 10, y + 23), (x, y + 40)], dim)
	else:
		for i in range(8):
			a = TAU * i / 8 + .2
			p = [(560 + math.cos(a + d) * r, 415 + math.sin(a + d) * r) for d, r in ((0, R), (.05, R + 34), (-.035, R + 62), (.03, R + 96), (0, R + 128))]
			s.line(p, 15, ink, taper=True)
	n = 32
	for r, col in ((R + 9, ink), (R, metal), (R - 9, ink), (R - 13, ground)):
		s.disc(c, r, col, n=n)
	s.poly([(560 + math.cos(-.6 + math.pi * i / 16) * (R - 13), 415 + math.sin(-.6 + math.pi * i / 16) * (R - 13)) for i in range(17)], mix(ground, deep, .45))
	for i in range(13):
		a = TAU * i / 13 - math.pi / 2
		x, y = 560 + math.cos(a) * (R - 34), 415 + math.sin(a) * (R - 34)
		k = R * .058
		s.poly([(x, y - k), (x + k, y), (x, y + k), (x - k, y)], metal)
		s.poly([(x, y - k), (x + k, y), (x, y + k)], dim)
	s.disc(c, R - 56, ink, n=n)
	s.disc(c, R - 61, metal, n=n)
	s.disc(c, R - 67, deep, n=n)
	q = R - 72
	if kind == 'sun':
		star(s, c, q, 13, mix(ground, ray, .45), mix(ground, deep, .2), .44)
		star(s, c, q * .62, 13, ray, dim, .5, -math.pi / 2 + TAU / 26)
		s.disc(c, q * .27, ink, n=10)
		s.disc(c, q * .21, metal, n=10)
	elif kind == 'moon':
		star(s, c, q, 13, mix(ground, ray, .4), mix(ground, deep, .2), .44)
		s.disc(c, q * .52, ink, n=14)
		s.disc(c, q * .46, ray, n=14)
		s.disc((560 + q * .16, 415 - q * .06), q * .37, deep, n=14)
		star(s, (560 + q * .16, 415 - q * .02), q * .22, 4, metal, dim, .3)
	elif kind == 'eye':
		star(s, c, q, 8, mix(ground, ray, .42), mix(ground, deep, .2), .5)
		s.poly([(560 - q * .82, 415), (560 - q * .3, 415 - q * .42), (560 + q * .3, 415 - q * .42), (560 + q * .82, 415), (560 + q * .3, 415 + q * .42), (560 - q * .3, 415 + q * .42)], ink)
		s.poly([(560 - q * .72, 415), (560 - q * .27, 415 - q * .34), (560 + q * .27, 415 - q * .34), (560 + q * .72, 415), (560 + q * .27, 415 + q * .34), (560 - q * .27, 415 + q * .34)], ray)
		s.poly([(560, 415 - q * .34), (560 + q * .14, 415), (560, 415 + q * .34), (560 - q * .14, 415)], ink)
	else:
		star(s, c, q, 12, mix(ground, ray, .3), mix(ground, deep, .2), .5)
		for k in (-1, 1):
			for i in range(5):
				a = -.95 + i * .30
				l = q * (.94 - i * .10)
				b = np.array([k * math.cos(a), math.sin(a)])
				e = np.array([-b[1], b[0]]) * l * .1
				o = np.array(c, float) + (k * q * .08, q * .10)
				s.poly([o, o + b * l * .6 + e, o + b * l, o + b * l * .6 - e], ray)
				s.poly([o, o + b * l, o + b * l * .6 + e * k], mix(ray, deep, .5))
		s.poly([(560, 415 - q * .62), (560 + q * .2, 415 - q * .1), (560, 415 + q * .7), (560 - q * .2, 415 - q * .1)], ink)
		s.poly([(560, 415 - q * .54), (560 - q * .15, 415 - q * .1), (560, 415 + q * .58)], metal)
		s.poly([(560, 415 - q * .54), (560 + q * .15, 415 - q * .1), (560, 415 + q * .58)], dim)
	s.out(f'district/rug_{key}.png')


# ------------------------------------------------------------------ Pfützen und Schnee
def traces():
	for i in range(3):
		rng = np.random.default_rng(80 + i)
		s = Sheet(212, 120)
		n = 11
		p = []
		for j in range(n):
			a = TAU * j / n
			k = rng.uniform(.62, 1.0)
			p.append((106 + math.cos(a) * 96 * k, 60 + math.sin(a) * 50 * k))
		p = np.array(p)
		m = p.mean(0)
		s.poly(p, '0e1224')
		s.poly(m + (p - m) * .93 + (0, 2), '20305c')
		s.poly(m + (p - m) * .74 + (-5, 6), '2c4a7c')
		for y, x0, x1 in ((44, 52, 104), (57, 84, 152), (72, 60, 92)):
			d = rng.uniform(-8, 8)
			s.poly([(x0 + d, y), (x1 + d, y - 3), (x1 + d - 12, y + 3), (x0 + d + 9, y + 4)], '8cbce4' if y == 57 else '5c88bc')
		s.out(f'district/pool{i}.png')
		s = Sheet(144, 72)
		k = rng.uniform(.85, 1.1)
		top = [(14, 48), (30, 30 * k), (48, 35), (66, 14 * k), (90, 24), (108, 18 * k), (130, 46)]
		s.poly([(8, 52), *[(x, y - 4) for x, y in top], (137, 50), (112, 62), (84, 57), (56, 65), (30, 57)], '14122a')
		s.poly([*top, (110, 57), (84, 52), (56, 60), (32, 52)], 'dce8ff')
		s.poly([(14, 48), (48, 42), (60, 46), (90, 36), (130, 46), (110, 57), (84, 52), (56, 60), (32, 52)], '94a8dc')
		s.poly([(66, 14 * k), (90, 24), (84, 36), (70, 32)], 'ffffff')
		s.out(f'district/snow{i}.png')


def bridge():
	s = Sheet(268, 400)
	ink = '081018'
	s.poly([(2, 2), (266, 2), (266, 398), (2, 398)], ink)
	for i in range(8):
		y = 6 + i * 48.6
		s.poly([(20, y + 3), (248, y + 3), (248, y + 44), (20, y + 44)], ('4c6474', '546c78', '465c6e')[i % 3])
		s.poly([(20, y + 3), (248, y + 3), (240, y + 11), (28, y + 11)], '9cb8bc')
		s.poly([(20, y + 34), (248, y + 34), (248, y + 44), (20, y + 44)], '2c3e4e')
		for k in range(4):
			x = 58 + k * 51
			s.poly([(x, y + 15), (x + 9, y + 23), (x, y + 31), (x - 9, y + 23)], '2c3e4e')
	for x in (6, 236):
		s.poly([(x, 4), (x + 26, 4), (x + 26, 396), (x, 396)], '8c4c2c')
		s.poly([(x, 4), (x + 8, 4), (x + 8, 396), (x, 396)], 'dc8c4c')
		s.poly([(x + 20, 4), (x + 26, 4), (x + 26, 396), (x + 20, 396)], '54283a')
		for k in range(8):
			y = 30 + k * 48.6
			s.poly([(x + 13, y - 9), (x + 22, y), (x + 13, y + 9), (x + 4, y)], ink)
			s.poly([(x + 13, y - 6), (x + 19, y), (x + 13, y + 6), (x + 7, y)], 'f4c468')
	s.out('assets/siele/bridge.png')


def saucer():
	s = Sheet(280, 280)
	c, n = (140, 140), 24
	for r, col in ((138, '0a141c'), (132, 'fff0cc'), (124, 'e4c8a0'), (92, '0c5c64'), (87, 'f4deb4'), (62, 'b8906c'), (57, 'e4c8a0'), (36, '1c8c88')):
		s.disc(c, r, col, n=n)
	s.poly([(140 + math.cos(-.5 + math.pi * i / 12) * 124, 140 + math.sin(-.5 + math.pi * i / 12) * 124) for i in range(13)] + [(140 + math.cos(-.5 + math.pi * i / 12) * 94, 140 + math.sin(-.5 + math.pi * i / 12) * 94) for i in range(12, -1, -1)], 'c0986e')
	for i in range(13):
		a = TAU * i / 13
		x, y = 140 + math.cos(a) * 108, 140 + math.sin(a) * 108
		d, e = np.array([math.cos(a), math.sin(a)]) * 12, np.array([-math.sin(a), math.cos(a)]) * 8
		o = np.array([x, y])
		s.poly([o - d, o + e, o + d, o - e], '0c5c64')
		s.poly([o - d, o + e, o + d], '2cb0a4')
	star(s, c, 34, 8, 'a8f0d8', '0c5c64', .45)
	s.out('assets/siele/saucer.png')


def glow():
	"""Lichtfleck in harten Stufen, eckig statt weich. Weiß, das Spiel färbt ihn."""
	im = np.zeros((512, 512, 4), np.uint8)
	for r, a, n in ((255, 18, 15), (196, 46, 14), (140, 92, 13), (88, 158, 12), (44, 255, 10)):
		k = Sheet(512, 512)
		k.disc((256, 256), r, 'ffffff', n=n, turn=r * .7)
		m = cv2.resize(k.im[..., 3], (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
		im[..., 3] = (im[..., 3] * (1 - m) + a * m).round()
	im[..., :3] = 255
	Image.fromarray(im).save(ROOT / 'art/glow.png')


JOBS = {'glow': glow, 'town': town, 'crypt': crypt, 'siele': siele, 'paving': paving, 'traces': traces, 'bridge': bridge, 'saucer': saucer}


def go(name):
	cv2.setNumThreads(1)
	JOBS[name]() if name in JOBS else rug(name)
	return name


if __name__ == '__main__':
	a = sys.argv[1:] or [*JOBS, 'rugs']
	if 'rugs' in a:
		a = [x for x in a if x != 'rugs'] + list(RUGS)
	with Pool(4) as pool:
		for n in pool.imap_unordered(go, a):
			print(n, flush=True)
