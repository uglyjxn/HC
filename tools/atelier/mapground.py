"""Ruhiger Grund der Karte in Tusche, ein Bild je Gebiet. Aufbau und Maße kommen aus ui/map_ground.gd.

python tools/atelier/mapground.py [altstadt katakomben siele]    schreibt assets/map/<name>.webp, 1920x1440
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
W, H, K = 960, 720, 2
INK = np.array([4, 5, 12], np.float32)
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def noise(seed, *parts):
	r = np.random.default_rng(seed)
	return sum(k * cv2.resize(r.random((a, a * 4 // 3), np.float32), (W * K, H * K), interpolation=cv2.INTER_CUBIC) for a, k in parts)


WX, WY = (noise(s, (90, 5), (260, 2.4)) - 3.7 for s in (11, 12))		# Zittern der Pinselkante


class Sheet:
	def __init__(self, tone, seed):
		"""Nachtfläche aus Lasuren in Stufen."""
		n = noise(seed, (4, .5), (10, .3), (40, .2))
		self.wash = n
		self.im = hx(tone) + (n - .5)[..., None] * np.array([10, 12, 22])
		for t in (.5, .6):
			self.im += (cv2.GaussianBlur((n > t).astype(np.float32), (0, 0), 1.5) * 4)[..., None] * np.array([.7, .8, 1.4])

	def mask(self, polys=(), lines=(), dots=()):
		m = np.zeros((H * K, W * K), np.uint8)
		pt = lambda q: np.round(np.array(q, float) * K * 16).astype(np.int32)
		for p in polys:
			cv2.fillPoly(m, [pt(p)], 255, cv2.LINE_AA, 4)
		for p, w in lines:
			cv2.polylines(m, [pt(p)], False, 255, round(w * K), cv2.LINE_AA, 4)
		for (x, y), r in dots:
			cv2.circle(m, (round(x * K), round(y * K)), round(r * K), 255, -1, cv2.LINE_AA)
		y, x = np.mgrid[0:H * K, 0:W * K].astype(np.float32)
		return cv2.remap(m, x + WX, y + WY, cv2.INTER_LINEAR).astype(np.float32) / 255

	def area(self, m, tone, ink=1.6, line=.9, alpha=1.0):
		"""Farbfläche mit Pinselrand."""
		c = hx(tone) * (.82 + .36 * self.wash)[..., None]
		self.im += (c - self.im) * (m * alpha)[..., None]
		if ink:
			k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(ink * K) | 1,) * 2)
			e = cv2.dilate(m, k) - cv2.erode(m, k)
			e *= np.clip(.55 + self.wash, 0, 1)
			self.im += (INK - self.im) * (e * line)[..., None]

	def stroke(self, lines, tone, alpha):
		m = self.mask(lines=lines)
		self.im += (hx(tone) - self.im) * (m * alpha)[..., None]

	def waves(self, course, half, tone, seed, alpha=.55, n=150):
		"""Tuschewellen entlang eines Laufs: course(x) gibt die Höhe."""
		r = np.random.default_rng(seed)
		out = []
		for _ in range(n):
			x, off = r.uniform(0, W), r.uniform(-half, half) * .65
			out.append(([(a, course(a) + off + math.sin(a / 5) * .9) for a in np.arange(x, x + r.uniform(8, 34), 2)], 1))
		self.stroke(out, tone, alpha)

	def save(self, name):
		from PIL import Image
		Image.fromarray(self.im.clip(0, 255).astype(np.uint8)).save(ROOT / 'assets/map' / f'{name}.webp', quality=92, method=6)


def dome():
	"""Der Dom als Tuschebild aus dem Atelier, (Bild, Deckung) an seiner Stelle auf der Karte."""
	sys.path[:0] = [str(ROOT / 'tools/title')]
	import build as T
	import pieces as P
	import stage
	from mesh import arch
	U = 40.0
	S = T.Set(dict(mond='7a8cff', A='34f0b4', B='ffa848', fuell='4a4690'))
	q, l, g = S.shapes()
	x, y = 0, -(112 - 360) / U / stage.PROJ
	q.box((x - .75, y - .4, -.3), (x + .75, y + 3, 1.7), '8a90a4')
	l.prism([(x - .9, 1.7), (x + .9, 1.7), (x, 2.8)], y - .5, y + 3, '3a3e58')
	for s in (-1, 1):
		a = x + s * 1.15
		q.box((a - .42, y - .6, -.3), (a + .42, y + .3, 2.3), '8a90a4')
		l.hull([(a + i * .5, y - .15 + j * .5, 2.3) for i in (-1, 1) for j in (-1, 1)] + [(a, y - .15, 4.0)], '3a3e58')
		for z in (.5, 1.4):
			g.prism([(a + i, j) for i, j in arch(.12, z + .5, base=z)], y - .63, y - .6, 'ffb860')
	with g.push((x, y - .45, 1.2), pitch=90, s=.2):
		P.dial(g, 0, 0, 2.5)
	S.build()
	stage.lamp('SUN', 'mond', 2.2, (-7, -5, 10), (0, 0, 0), size=.03)
	stage.lamp('AREA', 'fuell', 900, (6, -14, 14), (0, 0, 0), size=12)
	stage.PPU = U * K
	v = stage.View(-W / U / 2, -H / U / 2, W / U / 2, H / U / 2)
	im, cov, _, _ = S.shoot(v, dict(mond=.6, A=.5, B=.5, fuell=.5), 'karte', weight=.8, exposure=1.1)
	return im.astype(np.float32), cov.astype(np.float32)


def altstadt():
	river = lambda x: 676 - 6.5 * 46 - 11 + math.sin(x / 140) * 6
	s = Sheet('111624', 6)
	flow = [(x, river(x)) for x in range(-20, 990, 10)]
	s.area(s.mask(lines=[(flow, 26)]), '183440')
	s.waves(river, 13, '46808a', 2)
	im, cov = dome()
	s.im += (s.im * .3 + im * .45 - s.im) * cov[..., None]
	s.save('altstadt')


PIT = (480, 642)


def katakomben():
	"""Erdschichten, darüber die Pfeiler des Doms, unten die Glockenform."""
	s = Sheet('17130f', 7)
	r = np.random.default_rng(3)
	for i in range(5):
		top = 150 * i
		edge = [(x * 40, top + math.sin(x * .9 + i * 2) * 8) for x in range(-1, 26)]
		s.area(s.mask([[*edge, (1000, 760), (-40, 760)]]), ['1a1512', '181410', '16120f', '13100e', '110e0d'][i], line=.7)
	# Steine und Knochen in den Schichten, nur am Rand
	stones = []
	for _ in range(46):
		x, y, a = r.choice([r.uniform(0, 200), r.uniform(760, 960)]), r.uniform(40, 710), r.uniform(6, 17)
		stones.append([(x + math.cos(t) * a * r.uniform(.8, 1.2), y + math.sin(t) * a * .62 * r.uniform(.8, 1.2)) for t in np.linspace(0, math.tau, 7)[:-1]])
	s.area(s.mask(stones), '241d18')
	s.area(s.mask([[(120 * x - 20, -5), (120 * x + 20, -5), (120 * x + 20, 20), (120 * x - 20, 20)] for x in range(9)] + [[(-9, -9), (969, -9), (969, 9), (-9, 9)]]), '1a2030')
	low = lambda x: 58 + 4.5 * 58 + 11 + math.sin(x / 90) * 9
	s.area(s.mask(lines=[([(x, low(x)) for x in range(-20, 990, 10)], 24)]), '18323a')
	s.waves(low, 12, '3f7680', 4)
	bell = [(-26, -92), (-62, -74), (-78, -20), (-92, 30), (-128, 66), (128, 66), (92, 30), (78, -20), (62, -74), (26, -92)]
	at = lambda pts: [(PIT[0] + x, PIT[1] + y) for x, y in pts]
	ring = s.mask(dots=[((480, 544), 17)]) * (1 - s.mask(dots=[((480, 544), 9)]))
	s.area(np.maximum(s.mask([at(bell)]), ring), '30241a', ink=2.4)
	s.stroke([(at([(-88, 24), (88, 24)]), 2), (at([(-68, -48), (68, -48)]), 2), (at([(-66, -40), (-84, 18)]), 3)], '5a4028', .6)
	s.save('katakomben')


def siele():
	"""Gemauertes Kanalnetz im Schnitt, unten das Strudelbecken."""
	s = Sheet('0e1b1e', 8)
	r = np.random.default_rng(9)
	joints = []
	for row in range(25):
		y = row * 30
		joints.append(([(-5, y), (965, y)], 1.5))
		joints += [([(x * 60 + 30 * (row % 2), y), (x * 60 + 30 * (row % 2), y + 30)], 1.5) for x in range(17)]
	s.stroke(joints, '070c10', .55)
	bricks = []
	for _ in range(60):
		row, x = r.integers(0, 24), r.integers(0, 16)
		a, b = x * 60 + 30 * (row % 2) + 3, row * 30 + 3
		bricks.append([(a, b), (a + 54, b), (a + 54, b + 24), (a, b + 24)])
	s.area(s.mask(bricks), '14272a', ink=0, alpha=.7)
	s.area(s.mask([[(-9, -9), (969, -9), (969, 12), (550, 12), (530, 24), (430, 24), (410, 12), (-9, 12)]]), '2a2018')
	low = lambda x: 58 + 4.5 * 58 + 11 + math.sin(x / 90) * 9
	pipes = []
	for side in (-1, 1):
		for j in range(3):
			x, y = 480 + side * 490, 110 + j * 62
			pipes.append([(x, y), (x - side * (80 - j * 14), y), (x - side * (110 - j * 14), low(x))])
	flow = [(x, low(x)) for x in range(-20, 990, 10)]
	s.area(s.mask(lines=[(p, 30) for p in pipes] + [(flow, 44)]), '1f3a3c', ink=2.2)
	s.area(s.mask(lines=[(p, 13) for p in pipes] + [(flow, 25)]), '1c5254')
	s.waves(low, 12, '4fa39c', 5, .5)
	s.area(s.mask(dots=[(PIT, 112)]), '1f3a3c', ink=2.4)
	s.area(s.mask(dots=[(PIT, 98)]), '123638')
	arms = []
	for a in range(13):
		arms.append(([(PIT[0] + math.cos(a * math.tau / 13 + i * .13) * (98 - 68 * i / 13), PIT[1] + math.sin(a * math.tau / 13 + i * .13) * (98 - 68 * i / 13)) for i in range(14)], 4))
	s.area(s.mask(lines=arms), '2a6c6a', ink=1.2)
	s.save('siele')


if __name__ == '__main__':
	for name in sys.argv[1:] or ['altstadt', 'katakomben', 'siele']:
		globals()[name]()
