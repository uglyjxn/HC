"""Brustbilder der Sprecher im Stil der Räume und Gegner: geschnitzte Flächen, viel Schwarz, breite Tusche.

python tools/props/faces.py [name ...]     schreibt assets/portraits/<name>.png
Zeichnet mit tools/bestiary/ink.py, die Kamera steht auf Augenhöhe.
"""
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'bestiary'))
import numpy as np
from PIL import Image

import forge
import ink
from carve import *

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets' / 'portraits'
HALF, TALL = 270, 560
B = 'root'


def eye_level(k=.13):
	forge.GROUND, forge.UP = k, math.sqrt(1 - k * k)
	forge.VIEW = V(0, -forge.UP, k).astype(np.float32)
	ink.GROUND, ink.UP, ink.VIEW = forge.GROUND, forge.UP, forge.VIEW


def thick(k):
	"""Breitere Striche: Porträts stehen im Spiel in halber Größe."""
	ink.disk = lambda d: ink.cv2.getStructuringElement(ink.cv2.MORPH_ELLIPSE, (int(d * k) | 1,) * 2)


class Face:
	def __init__(self, rim, yaw=0, z=8.0, scale=21.0):
		self.f = Figure()
		self.f.bone(B, None, (0, 0, 0), (0, 0, 1))
		self.f.height = -80		# schaltet die Abdunklung zum Boden hin ab
		self.f.scale = scale
		self.P = Tones(rim=rim)
		self.yaw, self.z = yaw, z

	def __call__(self, mat, *shapes, sym=False):
		for s in shapes:
			put(self.f, self.P.names[mat], B, s, sym)

	def tones(self, **k):
		for n, c in k.items():
			self.P.tone(n, *c.split())

	def cloth(self, mat, fn, nu, nv, inner=None, **k):
		sheet(self.f, self.P.names[mat], B, fn, nu, nv, inner=None if inner is None else self.P.names[inner], **k)

	def image(self):
		s = self.f.scale
		m = self.z * s * forge.UP
		im = ink.render(self.f, self.P, dict(rot={}, halo=.6), self.yaw, HALF, TALL * .5 + m, TALL * .5 - m).astype(np.float32)
		return mood(im)


def mood(im):
	"""Nach unten versinkt die Figur im Dunkel, dazu die Wolken der Aquarellfarbe wie in den Räumen."""
	h, w = im.shape[:2]
	r = np.random.default_rng(4)
	wash = sum(k * ink.cv2.resize(r.random((n, n), np.float32), (w, h), interpolation=ink.cv2.INTER_CUBIC) for n, k in ((5, .5), (14, .3), (60, .2)))
	y = np.clip(np.linspace(-.9, 1, h), 0, 1)[:, None] ** 1.5
	k = (1 - .62 * y) * (.90 + .2 * wash)
	im[..., :3] = im[..., :3] * k[..., None] + np.array([10, 12, 30]) * (.35 * y)[..., None]
	return im.clip(0, 255).round().astype(np.uint8)


def poly(*pts):
	return hull(pts)


def both(*pts):
	return hull(pts, True)


def elias():
	c = Face('4ff0d0', 20, 7.4)
	c.tones(coat='020a10 07262e 11545a 2c9a90', lining='08040a 200a14 4c1222 8a2430', coal='05050c 10111f 262a42 565e84', red='22030c 6e0c1c d4202e ff6a4c', gold='1c0c10 8a4a10 f0b034 fff0a8',
		skin='1c0c14 5e3230 b4704e eeb27c', shirt='1a1a30 5a5e80 bcc0cc f6f4ec', hair='04040a 0c0a14 1e1826 443848', leather='12060a 3a1a14 7a4226 b87844', white='b8b4b0 f4ece0 ffffff ffffff', steel='0a0e1c 344058 8a9cb4 e8f4f8')
	# Rumpf: Weste, Hemdkragen, Mantel mit breiten, kantigen Revers
	c('coal', hull([(3.6, -1.6, 5.8), (3.2, -2.6, 2), (3.0, -2.4, -7), (3.6, 1.6, 5.8), (3.0, 1.6, -7)], True))
	c('shirt', both((1.9, -2.7, 5.6), (0, -3.4, .4), (0, -2.0, 6), (1.6, -2.3, 3)))
	c('coal', both((.55, -3.2, 4.8), (.85, -3.35, 3.9), (.25, -3.75, 1.0), (.0, -3.6, 0), (0, -3.0, 4.6)))
	for z in (-1.4, -3.8, -6.2):
		c('gold', block((.15, -3.0, z), (.36, .3, .36), (0, 45, 0)))
	for s in (1, -1):
		# Ärmel und Schulter
		c('coat', loft([(s * 3.0, .2, 6.6), (s * 6.0, .3, 5.6), (s * 7.6, 0, 1.6), (s * 7.4, -.8, -7)], [1.6, 1.95, 1.8, 1.5], .95, 6))
		c('lining', *[blade((s * x, -2.1, 3.4 - i), (s * (x - .35), -2.35, -5.5 + i), .22, .5) for i, x in enumerate((6.6, 7.7))])
		c('coat', hull([(s * 1.6, -1.9, 7.6), (s * 4.6, -2.0, 6.7), (s * 5.9, -2.3, 2), (s * 5.4, -2.6, -7), (s * 3.2, -3.4, -7), (s * 2.4, -3.6, 0), (s * 5.2, 1.5, 5.8), (s * 1.6, 1.8, 7.4)]))
		# Revers: spitz nach außen
		c('lining', hull([(s * 1.9, -2.7, 7.4), (s * 4.9, -3.0, 3.6), (s * 3.4, -3.75, 3.0), (s * 2.5, -4.0, -2.4), (s * 2.0, -3.5, 1.5), (s * 2.6, -2.6, 5)]))
		c('gold', loft([(s * 4.95, -3.1, 3.6), (s * 3.5, -3.95, 2.9), (s * 2.55, -4.15, -2.5)], [.12, .22, .1], .7, 4), loft([(s * 1.9, -2.8, 7.5), (s * 4.95, -3.1, 3.7)], [.1, .2], .7, 4))
		# Zwei Schulterplatten übereinander
		c('coal', hull([(s * 3.6, -2.0, 7.5), (s * 8.3, -2.1, 6.0), (s * 9.3, 0, 4.8), (s * 8.3, 2, 5.8), (s * 3.6, 2, 7.8), (s * 5.8, 0, 8.9), (s * 8.4, -1.9, 4.6)]))
		c('gold', loft([(s * 3.8, -2.3, 7.0), (s * 6.4, -2.6, 5.7), (s * 8.4, -2.2, 4.4), (s * 9.5, 0, 4.5)], [.12, .3, .3, .12], .7, 4))
	c('leather', loft([(-5.6, -2.8, 5.6), (-2.6, -4.0, 2.4), (1.6, -4.4, -1.8), (4.8, -3.6, -6.8)], .75, .4, 4, (.7, 0, .7)))
	for t in (.18, .36, .54, .72):		# Patronen im Gurt
		q = V(-5.6, -3.3, 5.6) * (1 - t) + V(4.8, -4.6, -6.8) * t + V(0, -.55, 0)
		c('steel', loft([q + V(-.35, 0, -.5), q + V(.35, 0, .75)], [.32, .22], 1, 6), )
	# Kopf: schmales, hartes Gesicht
	z = 9.6
	H = lambda *p: [V(0, 0, z) + V(*q) for q in p]
	HS = lambda *p: H(*p, *[(-x, y, q) for x, y, q in p])
	c('skin', loft([(0, .2, 6), (0, 0, z)], [1.5, 1.35], 1, 6))
	c('skin', hull(HS((1.95, -1.3, 3.9), (2.05, -.9, 2.1), (1.75, -1.7, 1.8), (1.35, -1.9, .1), (.55, -2.5, -.75), (1.0, -2.4, 3.9), (1.9, .6, 3.6), (1.5, .4, .3), (.65, -2.45, 1.6))))
	c('skin', hull(HS((.28, -2.3, 3.0), (.5, -2.55, 1.35), (0, -3.45, 1.3), (0, -2.2, .95), (0, -2.75, 3.0))))
	c('hair', hull(HS((2.2, -.7, 4.4), (2.3, -.7, 1.7), (2.1, 1.6, 1.0), (2.2, 1.6, 4.4), (1.0, 2.4, 3))))
	for s in (1, -1):
		c('hair', blade(H((s * 2.05, -1.0, 3.6))[0], H((s * 1.85, -1.5, .2))[0], .55, .6, (s * .25, 0, 0)))
		c('hair', blade(H((s * .25, -2.75, 2.72))[0], H((s * 1.95, -1.95, 3.5))[0], .3, .7, (0, 0, .1), (0, 0, 1), .4, .8))		# Brauen
		c('coal', hull(H(*[(s * x, y, q) for x, y, q in ((.38, -2.55, 2.42), (1.72, -1.95, 2.95), (1.7, -1.9, 2.3), (1.0, -2.3, 1.98), (1, -1.6, 2.4))])))
		c('white', hull(H(*[(s * x, y, q) for x, y, q in ((.55, -2.62, 2.42), (1.55, -2.12, 2.72), (1.5, -2.1, 2.34), (.95, -2.42, 2.14), (1, -1.7, 2.4))])))
		c('coat', hull(H(*[(s * x, y, q) for x, y, q in ((.86, -2.6, 2.6), (1.24, -2.42, 2.64), (1.2, -2.42, 2.2), (.9, -2.58, 2.2), (1.05, -2.0, 2.4))])))
	c('skin', hull(H((-1.9, -1.75, 1.7), (-1.3, -2.1, 1.75), (-1.45, -2.05, 1.5), (-1.7, -1.5, 1.6))))
	# Schal: harte Lagen, vor dem Mund hochgezogen
	c('red', hull(HS((1.75, -1.7, .75), (1.9, .8, .6), (.0, -3.3, .95), (2.3, -1.6, -.9), (0, -3.6, -1.0), (2.3, 1.2, -1.0))))
	c('red', hull([(-3.1, -1.6, 9.0), (3.0, -1.8, 8.3), (-3.4, -1.4, 7.6), (3.5, -1.5, 6.9), (-1.0, -3.9, 8.3), (1.0, -3.9, 7.9), (0, -3.7, 6.6), (3, 1.6, 8.2), (-3, 1.6, 8.6), (-3.2, 1.5, 7.2), (3.3, 1.5, 7)]))
	c('red', hull([(-3.7, -1.6, 7.6), (3.9, -1.8, 7.2), (-2.8, -2.6, 5.8), (3.0, -3.0, 5.4), (0, -4.3, 6.6), (.6, -4.0, 4.7), (3.8, 1.6, 7), (-3.6, 1.6, 7.4)]))
	c('red', loft([(1.6, -3.4, 6.4), (2.6, -4.4, 3.2), (2.0, -4.8, -.6), (2.9, -4.6, -4.2)], [1.0, 1.45, 1.55, .9], .3, 4), blade((2.9, -4.6, -3.0), (2.3, -4.6, -6.6), .95, .3, (0, 0, 0), (1, 0, 0), .2, .95))
	c('red', loft([(-2.6, .6, 7.8), (-5.4, 1.4, 9.6), (-8.0, 1.8, 9.0), (-10.2, 1.4, 11.2)], [1.0, 1.5, 1.4, .8], .3, 4, (0, 0, 1)), blade((-9.6, 1.4, 10.5), (-13.0, 1.6, 12.4), 1.0, .3, (0, 0, .5), (0, 0, 1), .2, .95), blade((-8.0, 1.7, 9.0), (-11.6, 2.0, 8.2), .9, .3, (0, 0, .6), (0, 0, 1), .2, .95))
	# Hut: breite, geknickte Krempe, tief über einem Auge
	T = euler(-7, -7, 0)
	h = V(0, -.1, z + 4.0)
	W = lambda x, y, q: h + T @ V(x, y, q)
	def brim(u, v):
		a = TAU * u
		x, y = math.cos(a), math.sin(a)
		return W(x * (2.1 + 4.9 * v), y * (2.1 + 3.6 * v) , .1 + 1.9 * v ** 2 * abs(x) ** 2.2 - .75 * v * max(0, -y) ** 2)
	c.cloth('coal', brim, 26, 4, 'hair')
	edge = [brim(q, 1) for q in np.linspace(0, 1, 27)]
	c('coal', loft(edge, .24, .8, 4, (0, 0, 1)))
	c('coal', hull([W(x, y, q) for x, y, q in ((2.7, 0, 0), (1.6, -2.3, 0), (-1.6, -2.3, 0), (-2.7, 0, 0), (-1.6, 2.4, 0), (1.6, 2.4, 0), (2.1, -.2, 3.7), (-2.2, -.2, 3.9), (1.2, -1.7, 3.3), (-1.2, -1.7, 3.4), (1.2, 2.0, 4.1), (-1.2, 2.0, 4.1))]))
	c('hair', hull([W(x, y, q) for x, y, q in ((0, -1.95, 3.3), (.7, -.2, 4.0), (-.7, -.2, 4.05), (0, 1.8, 4.3), (0, 0, 3.0))]))
	c('red', hull([W(x, y, q) for q, k in ((.15, 1.05), (1.15, 1.0)) for x, y in ((2.75 * k, 0), (1.65 * k, -2.4 * k), (-1.65 * k, -2.4 * k), (-2.75 * k, 0), (-1.65 * k, 2.4 * k), (1.65 * k, 2.4 * k))]))
	c('gold', hull([W(x, y, q) for x, y, q in ((-1.7, -2.75, .65), (-2.3, -2.2, .65), (-1.1, -2.7, .65), (-1.7, -2.5, 1.4), (-1.7, -2.5, -.1), (-1.7, -1.8, .65))]))
	c('red', blade(W(-1.8, -2.0, .6), W(-5.4, 1.4, 7.4), 1.05, .3, (-1.0, 0, 1.2), (.8, 0, .5), .55, .3, 9), blade(W(-1.9, -1.8, .6), W(-6.6, 1.0, 4.6), .7, .3, (-.4, 0, 1.2), (.6, 0, .7), .5, .3, 8))
	return c


def kutscher():
	c = Face('ff9a40', -16, 8.8, 20)
	c.tones(coat='04040a 0c0d1c 23263e 505878', cape='05050c 131528 31365a 6a74a0', lining='14040c 3a0c18 7c1c28 c04438', gold='1c0c10 8a4a10 f0b034 fff0a8', cream='2a1c30 7c6a78 d8c8b4 fffaec', hair='262a48 6c76a0 c4ccdc ffffff',
		void='020206 040409 07070f 0c0c18', iron='05060e 181e30 3c4860 8494ac', red='22030c 6e0c1c c42430 ff6a4c')
	c.P.glow('lamp', 'e06a10', 'ffa630', 'ffe08a', 'fff6d0')
	c.P.glow('eye', 'c86a10', 'ffb040', 'ffe6a0', 'fff8e0')
	c('coat', loft([(0, .2, 6), (0, .2, 0), (0, .2, -8)], [6.2, 6.6, 7.0], .5, 8))
	# Drei Schulterkragen mit gezacktem Saum
	for i, (r, top, h) in enumerate(((8.7, 6.6, -.6), (7.4, 7.2, 2.2), (5.8, 7.8, 4.4))):
		def cape(u, v, r=r, top=top, h=h):
			a = TAU * u
			q = 2.2 + (r - 2.2) * v ** .7
			return math.cos(a) * q, math.sin(a) * q * .6 - .3 * (i + 1), top - (top - h) * v ** 1.5 + .35 * v * zig(a * 11)
		c.cloth('lining', cape, 88, 7, 'cape' if i % 2 == 0 else 'coat')
		e = [cape(q, 1) for q in np.linspace(.5, 1, 45)]
		c('gold', loft([(x, y - .1, q) for x, y, q in e], .17, .8, 4, (0, 0, 1)))
	for s in (1, -1):
		for i in range(3):
			c('gold', block((s * 1.15, -4.6 - .1 * i, -1.8 - i * 2.3), (.42, .3, .42), (0, 45, 0)))
	z = 11.4
	# Hoher Kragen, innen rot
	for s in (1, -1):
		n = len(c.f.parts)
		c('coat', split([(s * .8, -3.2, 6.8), (s * 3.4, -1.8, 7.2), (s * 4.7, -1.6, 12.4), (s * 3.3, 1.6, 11.8), (s * 2.6, 1.8, 7.0)], [(0, 1, 2), (1, 3, 2), (1, 4, 3)]))
		c.f.parts[n]['both'] = 2 + c.P.names['lining']
		c('gold', loft([(s * .8, -3.3, 6.8), (s * 4.75, -1.7, 12.5)], [.1, .2], .8, 4))
	# Kein Gesicht, nur Dunkelheit, ein Kranz weißer Haare und zwei Funken
	c('void', hull([(x, y, z + q) for x, y, q in ((2.1, -1.4, 2.4), (-2.1, -1.4, 2.4), (1.9, -1.5, -.6), (-1.9, -1.5, -.6), (0, -2.0, 2.2), (0, -2.1, -2.2), (.9, -1.9, -2.2), (-.9, -1.9, -2.2), (2, 1.8, 2), (-2, 1.8, 2), (0, 1.5, -3))]))
	for s in (1, -1):
		c('eye', hull([(s * x, y, z + q) for x, y, q in ((.5, -2.15, .55), (1.45, -1.9, 1.0), (1.35, -1.9, .6), (.9, -2.1, .4), (1, -1.5, .7))]))
		c('hair', *[blade((s * x, y, z + q), (s * (x + a), y - .6, z + q - l), w, .5, (s * k, 0, 0), (1, 0, 0), .35, .7) for x, y, q, a, l, w, k in ((2.1, -1.0, 2.0, .9, 5.0, .75, .5), (2.4, -.3, 1.6, 1.5, 3.8, .7, .5), (1.8, -1.6, 1.6, .3, 3.6, .5, .3))])
	# Halstuch mit Nadel
	c('cream', hull([(1.7, -2.2, 8.6), (-1.7, -2.2, 8.6), (1.2, -3.4, 7.8), (-1.2, -3.4, 7.8), (1.4, -2.8, 6.6), (-1.4, -2.8, 6.6), (0, -3.5, 7)]))
	c('cream', blade((-.1, -3.5, 7.2), (-1.5, -4.6, 2.6), 1.1, .3), blade((.2, -3.5, 7.2), (1.3, -4.7, 3.2), 1.0, .3))
	c('red', hull([(0, -4.1, 7.8), (.5, -3.8, 7.2), (-.5, -3.8, 7.2), (0, -4.1, 6.6), (0, -3.2, 7.2)]))
	# Zylinder, leicht schief, oben breiter
	T = euler(-5, 6, 0)
	W = lambda x, y, q: V(0, 0, z + 2.0) + T @ V(x, y, q)
	def brim(u, v):
		a = TAU * u
		x, y = math.cos(a), math.sin(a)
		return W(x * (2.3 + 2.5 * v), y * (2.3 + 1.9 * v), 1.2 * v * v * x * x - .5 * v * max(0, -y))
	c.cloth('coat', brim, 26, 4, 'void')
	c('cape', loft([brim(q, 1) for q in np.linspace(0, 1, 27)], .24, .8, 4, (0, 0, 1)))
	c('cape', loft([W(0, 0, 0), W(0, .1, 3), W(.1, .2, 6.4), W(.2, .3, 7.6)], [2.5, 2.35, 2.85, 3.2], 1, 9))
	c('red', loft([W(0, 0, .15), W(0, .05, 1.6)], [2.72, 2.62], 1, 9))
	c('gold', hull([W(x, y, q) for x, y, q in ((-.1, -2.95, 1.5), (-1.1, -2.7, .85), (.8, -2.8, .85), (-.1, -2.9, .1), (-.1, -2.2, .8))]))
	c('hair', blade(W(1.5, -2.1, .8), W(4.6, .8, 5.0), .8, .3, (.5, 0, .9), (.6, 0, -.7), .5, .3, 8))
	# Hand am Hutrand
	w = V(6.4, -3.0, z + 1.9)
	c('coat', loft([(7.4, -.4, 3.4), (9.6, -2.0, 7.2), w + V(1.0, .2, -1.7)], [2.0, 1.7, 1.25], 1, 6))
	c('gold', loft([w + V(1.3, .1, -2.3), w + V(.75, .1, -1.35)], [1.45, 1.5], 1, 6))
	c('cream', loft([w + V(.8, .1, -1.5), w + V(.1, 0, -.4), w + V(-.5, 0, .5)], [.7, 1.05, .8], .7, 6, (.6, 0, .8)))
	c('cream', *[loft([w + V(-.1 - .2 * i, -.1, .75 - .55 * i), w + V(-1.4, -.5, 1.15 - .5 * i), w + V(-2.6, -.2, .85 - .42 * i)], [.38, .36, .16], .9, 5) for i in range(4)])
	# Kutschlaterne
	x, y = -8.2, -3.4
	c('iron', loft([(x, y, -8), (x, y, 2.2)], .34, 1, 6))
	c('lamp', loft([(x, y, 2.6), (x, y, 6.2)], [1.15, 1.6], 1, 6))
	for i in range(6):
		a = TAU * i / 6
		c('gold', loft([(x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, 2.4), (x + math.cos(a) * 1.75, y + math.sin(a) * 1.75, 6.3)], .17, 1, 4))
	c('gold', loft([(x, y, 1.9), (x, y, 2.6)], [.7, 1.45], 1, 6), loft([(x, y, 6.2), (x, y, 6.7), (x, y, 8.3)], [2.3, 2.1, .4], 1, 6), blade((x, y, 8.0), (x, y, 10.2), .5, 1))
	return c


NAMES = {f.__name__: f for f in (elias, kutscher)}


def build(name):
	eye_level()
	thick(1.9)
	im = Image.fromarray(NAMES[name]().image())
	out = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].startswith('/') else OUT
	im.save(out / f'{name}.png')
	return name


if __name__ == '__main__':
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, [a for a in sys.argv[1:] if a[0] != '/'] or list(NAMES), 1):
			print(done, flush=True)
