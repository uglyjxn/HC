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


def face(c, mat, z, k=1.0):
	"""Schmales, kantiges Gesicht: Kopf mit Wangen, Kinn und Nase, z = Höhe des Kinns."""
	H = lambda *p: [V(0, 0, z) + V(*q) * k for q in p]
	HS = lambda *p: H(*p, *[(-x, y, q) for x, y, q in p])
	c(mat, hull(HS((1.8, -1.2, 3.9), (1.95, -.9, 2.2), (1.7, -1.6, 1.8), (1.2, -1.9, .2), (.45, -2.4, -.7), (1.0, -2.4, 3.9), (1.7, .6, 3.6), (1.3, .4, .3), (.65, -2.45, 1.6))))
	c(mat, hull(HS((.24, -2.3, 3.0), (.42, -2.5, 1.4), (0, -3.3, 1.35), (0, -2.2, 1.0), (0, -2.75, 3.0))))
	return H, HS


def severin():
	c = Face('ff3a5a', -14, 9.2)
	c.tones(red='1a0210 5c0820 c4182e ff5a4c', lining='0a020c 2c0818 6c1026 a82838', black='05040c 0e0e1c 202238 454a72', raven='05050e 0e1428 24345c 5476b0', gold='1c0c10 8a4a10 f4b830 fff4b0',
		skin='1c1434 7c6c9c e8dce4 ffffff', hair='1c1e44 6a74a8 d0d8f0 ffffff', dark='05040c 0a0814 140e20 281c3c', cream='2a1c30 7c6a78 d8c8b4 fffaec')
	c.P.glow('eye', '90041c', 'd80c2c', 'ff2c40', 'ff7060')
	z = 10.2
	c('black', loft([(0, .3, -8), (0, .3, 0), (0, .2, 5), (0, .2, 7.4)], [4.8, 4.4, 5.2, 2.6], .55, 8))
	c('red', both((2.4, -2.6, 6.6), (2.0, -3.4, 2.0), (1.2, -2.9, -7.6), (0, -3.2, -7.6), (0, -3.6, 3), (1.2, -2.0, 6)))
	for s in (1, -1):
		c('gold', loft([(s * 2.6, -2.8, 6.8), (s * 2.1, -3.65, 2.0), (s * 1.3, -3.2, -7.4)], [.2, .34, .2], .8, 4))
		c('gold', *[block((s * .75, -3.75 + .1 * i, 1.0 - i * 2.4), (.36, .3, .36), (0, 45, 0)) for i in range(4)])
		c('black', loft([(s * 3.8, .2, 6.2), (s * 6.2, .2, 4.8), (s * 7.2, -.4, .6), (s * 6.8, -1.6, -8)], [1.7, 1.9, 1.6, 1.4], .95, 6))
		# Umhang fällt hinter den Armen herab
		c('red', hull([(s * 4.0, 1.8, 6.8), (s * 8.6, 1.2, 4.0), (s * 10.6, 2.2, -8), (s * 5.6, 2.4, -8), (s * 7.6, 0, 1), (s * 9.0, .4, -8)]))
		# Kragen: zwei hohe Flügel, außen schwarz, innen rot
		n = len(c.f.parts)
		c('black', split([(s * 1.0, -2.2, 6.4), (s * 4.0, -1.2, 7.2), (s * 7.0, .6, 15.4), (s * 3.6, 2.2, 14.0), (s * 1.0, 2.6, 10), (0, 2, 7)], [(0, 1, 5), (1, 2, 3), (1, 3, 5), (3, 4, 5)]))
		c.f.parts[n]['both'] = 2 + c.P.names['red']
		c('gold', loft([(s * 1.1, -2.4, 6.4), (s * 4.1, -1.4, 7.2), (s * 7.1, .5, 15.5)], [.12, .28, .1], .8, 4))
		# Rabenfedern auf den Schultern
		c('raven', *[blade((s * (3.6 + .5 * i), -1.2 + .5 * i, 6.8 - .2 * i), (s * (8.6 + 1.0 * i), -1.6 + .7 * i, 2.6 + 1.9 * i), 1.15, .4, (s * .4, 0, 1.0), (0, 1, 0), .4, .8) for i in range(4)])
		c('gold', hull([(s * 4.0 + x, -2.3 + y, 6.3 + q) for x, y, q in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -.7, 0), (0, .5, 0))]))
	# Spitzentuch mit Blutstein
	c('cream', blade((-.5, -3.2, 7.0), (-1.3, -4.5, 2.6), 1.1, .3), blade((.5, -3.2, 7.0), (1.2, -4.6, 3.4), 1.0, .3))
	c('eye', hull([(0, -4.4, 7.4), (.75, -4.0, 6.4), (-.75, -4.0, 6.4), (0, -4.3, 5.2), (0, -3.2, 6.4)]))
	c('gold', loft([(0, -4.1, 7.7), (1.05, -3.8, 6.4), (0, -4.0, 4.9), (-1.05, -3.8, 6.4), (0, -4.1, 7.7)], .18, 1, 4, (0, 1, 0)))
	c('skin', loft([(0, .2, 6.4), (0, 0, z + .6)], [1.35, 1.2], 1, 6))
	H, HS = face(c, 'skin', z)
	for s in (1, -1):
		q = lambda *p: hull(H(*[(s * x, y, v) for x, y, v in p]))
		c('dark', q((.3, -2.55, 2.3), (1.75, -1.85, 3.15), (1.75, -1.8, 2.2), (.8, -2.4, 1.8), (1, -1.6, 2.4)))
		c('eye', q((.5, -2.66, 2.32), (1.55, -2.08, 2.72), (1.5, -2.08, 2.3), (.9, -2.46, 2.08), (1, -1.7, 2.4)))
		c('hair', blade(H((s * .25, -2.75, 2.75))[0], H((s * 2.1, -1.85, 3.75))[0], .26, .7, (0, 0, .1), (0, 0, 1), .4, .8))
		c('skin', blade((s * 1.7, 0, z + 2.0), (s * 3.9, 1.0, z + 4.0), .6, .5))
		# langes weißes Haar
		c('hair', blade((s * 1.7, -1.1, z + 4.2), (s * 2.5, -2.4, z - 5.6), .75, .5, (s * .9, -.3, 0)), blade((s * 1.6, .4, z + 4.4), (s * 4.4, .6, z - 4.6), 1.0, .5, (s * .9, 0, .6)))
	c('dark', hull(H((-.75, -2.35, .62), (.8, -2.3, .75), (0, -2.55, .42), (0, -2.0, .55))))
	c('cream', *[blade(H((s * .5, -2.52, .62))[0], H((s * .46, -2.5, .05))[0], .14, .7) for s in (1, -1)])
	c('hair', hull(HS((1.9, -1.0, 4.1), (2.1, .8, 4.0), (1.2, 2.0, 3), (1.1, -1.4, 5.4), (.9, 1.2, 5.7), (1.8, .8, 1.2), (0, -2.5, 4.0), (0, -1.6, 5.5))))
	c('hair', *[blade((x * 1.1, -2.3, z + 4.5), (x * 2.2, 2.4, z + 6.4 - abs(x)), .85, .6, (0, 0, 1.0), (1, 0, 0), .4, .6) for x in (-1, 0, 1)])
	# Krone aus Uhrzeigern
	ringp = [(math.sin(a) * 2.35, -.3 - math.cos(a) * 2.35, z + 4.5 + .3 * math.cos(a)) for a in np.linspace(0, TAU, 17)]
	c('gold', loft(ringp, .34, .6, 4, (0, 0, 1)))
	for a, l in ((-1.35, 2.3), (-.7, 3.0), (0, 4.4), (.7, 3.0), (1.35, 2.3)):
		b = V(math.sin(a) * 2.45, -.4 - math.cos(a) * 2.45, z + 4.8 + .3 * math.cos(a))
		c('gold', blade(b, b + V(math.sin(a) * 1.0, 0, l), .5, .5))
	c('eye', hull([V(0, -2.95, z + 5.0) + V(*p) for p in ((.4, 0, 0), (-.4, 0, 0), (0, 0, .7), (0, 0, -.6), (0, -.35, 0), (0, .3, 0))]))
	# Goldene Klaue, vor der Brust erhoben
	w = V(-5.6, -4.2, 1.8)
	c('black', loft([(-7.0, -1.4, -3.6), (-7.0, -3.4, -2.4), w + V(-.5, .3, -1.6)], [1.6, 1.6, 1.2], 1, 6))
	c('gold', loft([w + V(-.6, .4, -2.6), w + V(-.3, .1, -.4)], [1.9, 1.25], 1, 6), loft([w + V(-.2, 0, -.6), w + V(.1, -.1, .8), w + V(.3, -.1, 1.8)], [.8, 1.25, 1.0], .7, 6))
	c('gold', *[loft([w + V(-.7 + .62 * i, -.2, 1.5), w + V(-1.1 + .85 * i, -.8, 3.6 + .3 * (i % 3 > 0)), w + V(-.5 + .7 * i, -1.7, 5.2 + .3 * (i % 3 > 0))], [.38, .4, .04], .9, 4) for i in range(4)], loft([w + V(1.1, -.2, .4), w + V(2.5, -.9, 1.6), w + V(2.5, -1.6, 3.2)], [.42, .4, .04], .9, 4))
	return c


def engel():
	c = Face('5ce0e8', -14, 8.6)
	c.tones(stone='0a0c20 2c3452 6a7898 c0ccdc', pale='10132a 3c4868 8c9ab8 e4ecf4', dark='05060f 0c1020 1c2438 38465e', gold='1c0c10 8a4a10 f0b034 fff0a8', moss='04100c 0c2c20 1e5a3c 58a060')
	c.P.glow('water', '086880', '14a8b8', '48e8e8', 'c0fff8')
	z = 9.8
	# Flügel: zwei Lagen breiter Federn
	for s in (1, -1):
		k = V(s * 2.8, 2.4, 4.8)
		for n, long, w, y, mat in ((9, 13.4, 1.35, 1.6, 'stone'), (7, 8.2, 1.3, .5, 'pale')):
			for i in range(n):
				q = i / (n - 1)
				a = math.radians(80 - q * 128)
				L = long * (1 - .42 * q ** 1.4)
				e = k + V(s * (1.6 + math.cos(a) * L * .66), y, math.sin(a) * L + 2.0 * (1 - q))
				c(mat, blade(k + V(0, y * .4, 0), e, w, .3, (s * 1.0 * (1 - q), -.3, .9), (.7, 0, -.7 * s), .7, .45))
		c('pale', loft([(s * 1.8, 1.8, 3.0), (s * 4.4, 1.2, 7.2), (s * 5.6, 1.0, 12.4)], [1.2, 1.3, .3], .6, 5))
	# Gewand mit tiefen Falten
	c('stone', loft([(0, .3, -8), (0, .2, -1), (0, 0, 4.6), (0, 0, 6.6)], [5.8, 4.0, 4.4, 2.0], .62, 8))
	for i in range(7):
		x = -3 + i
		c('pale' if i % 2 else 'stone', loft([(x * .6, -2.4, 4.8 - abs(x) * .3), (x * .9, -3.1, .4), (x * 1.5, -3.9, -8)], [.3, .62, .95], .8, 4, turn=.25))
	c('gold', loft([(-3.4, -2.5, -.4), (0, -3.7, -1.2), (3.4, -2.5, -.4)], [.3, .4, .3], .7, 4, (0, 0, 1)))
	for s in (1, -1):
		c('pale', hull([(s * 1.0, -2.0, 6.8), (s * 5.4, -.6, 5.8), (s * 5.8, .8, 4.2), (s * 3.2, -2.8, 3.4), (s * .3, -3.2, 3.6), (s * 1.4, 1.6, 6.6)]))
		c('stone', loft([(s * 4.8, .2, 5.0), (s * 6.0, -2.0, .4), (s * 2.3, -5.0, 1.0)], [1.6, 1.5, .95], 1, 6))
		c('pale', hull([(s * 4.4, -3.6, .2), (s * 2.4, -5.2, .0), (s * 2.6, -4.6, 2.1), (s * 4.0, -4.6, -4.4), (s * 5.4, -2.6, -3.4), (s * 5.2, -3.0, 1.0)]))
	c('stone', loft([(0, .2, 5.6), (0, 0, z + .4)], [1.4, 1.2], 1, 6))
	H, HS = face(c, 'pale', z)
	c('dark', hull(H((-.6, -2.4, .62), (.6, -2.4, .62), (0, -2.55, .85), (0, -2.45, .42), (0, -2, .6))))
	for s in (1, -1):
		q = lambda *p: hull(H(*[(s * x, y, v) for x, y, v in p]))
		c('dark', q((.35, -2.5, 2.6), (1.7, -1.85, 2.5), (1.6, -1.85, 2.0), (.7, -2.45, 1.95), (1, -1.6, 2.3)))
		c('water', q((.5, -2.62, 2.2), (1.55, -2.05, 2.12), (1.0, -2.4, 1.9), (1, -1.7, 2.1)))
		c('stone', blade(H((s * .25, -2.75, 3.05))[0], H((s * 1.95, -1.9, 2.75))[0], .26, .7, (0, 0, .2), (0, 0, 1), .4, .8))
		# Tränen
		c('water', loft([H((s * 1.0, -2.5, 2.0))[0], H((s * 1.15, -2.35, .9))[0], H((s * .85, -2.35, -.2))[0], H((s * .8, -2.3, -1.3))[0]], [.2, .26, .24, .3], .7, 4), blade((s * .8, -3.0, z - 2.0), (s * .7, -4.4, 3.2), .36, .8))
		c('stone', *[blade((s * (.4 + .5 * i), -2.2 + .75 * i, z + 4.8 - .2 * i), (s * (2.5 + .55 * i), -1.6 + .7 * i, z - 3.4 - .8 * i), .85, .5, (s * 1.0, -.4, 1.0), belly=.4, root=.7) for i in range(4)])
	c('stone', hull(HS((1.9, -1.0, 4.0), (2.0, .8, 3.8), (1.2, 2.0, 2.6), (1.2, -1.2, 5.2), (.9, 1.2, 5.3), (0, -2.4, 4.3))))
	c('moss', hull([(1.2, -1.6, z + 5.0), (2.4, -.4, z + 4.2), (1.0, .8, z + 5.5), (2.0, 1.2, z + 4.8), (.4, -.6, z + 5.5)]), hull([(4.2, -.6, 6.3), (5.8, -.3, 5.4), (5.2, 1.0, 6.2), (3.6, .8, 6.7), (4.8, -1.4, 5.4)]))
	# Heiligenschein: gebrochener Reif
	for a, b in ((.5, 3.6), (3.9, 6.4)):
		c('gold', loft([(math.cos(t) * 3.4, .6 + math.sin(t) * 1.6, z + 7.4 + math.sin(t) * .7) for t in np.linspace(a, b, 14)], .3, .6, 4, (0, 0, 1)))
	# Hände, die das Wasser auffangen
	for s in (1, -1):
		c('pale', loft([(s * 2.4, -5.0, 1.0), (s * 1.0, -5.9, 1.3)], [.85, 1.0], .6, 6), *[loft([(s * (1.7 - .45 * i), -5.9, 1.5), (s * (1.3 - .42 * i), -6.8, 2.1), (s * (1.0 - .38 * i), -6.9, 3.0)], [.34, .32, .1], .9, 4) for i in range(4)])
	c('water', loft([(0, -5.8, 1.9), (0, -5.8, 2.4)], [1.7, 1.9], .6, 8), *[blade((x, -6.6, 2.0), (x * 1.5, -7.0, -8.5), .4, .8, belly=.2, root=.9) for x in (-.9, .1, 1.0)])
	return c


def muenzerin():
	c = Face('ffc060', 12, 8.4)
	c.tones(robe='0c0420 2c1056 5c28a0 a468dc', inner='14040c 4a0c20 9c1c34 e04c48', gold='1c0c10 8a4a10 f4b830 fff4b0', skin='1a1430 5c5878 aca8bc ece8f0', hair='22244a 7078a4 ccd2e8 ffffff', cream='2a1c30 7c6a78 d8c8b4 fffaec', dark='05040c 0c0818 1a1030 34245a', red='22030c 6e0c1c c42430 ff6a4c')
	c.P.glow('coin', '9c5008', 'e09018', 'ffc840', 'ffe890')
	z = 10.2
	c('robe', loft([(0, .3, -8), (0, .3, 1), (0, .2, 5.2), (0, .3, 7.6)], [7.0, 6.2, 5.6, 2.8], .6, 8))
	c('inner', both((1.6, -2.6, 6.8), (.4, -3.6, -1), (1.7, -3.9, -8), (0, -3.9, -8), (0, -3.4, 5)))
	for s in (1, -1):
		c('robe', hull([(s * 1.2, -2.6, 7.6), (s * 5.8, -1.6, 6.2), (s * 7.0, -.6, 3.0), (s * 5.4, -3.6, -2), (s * 1.6, -4.3, -8), (s * 6.4, -3.0, -8), (s * .7, -3.9, 0), (s * 5, 1.8, 6)]))
		c('gold', loft([(s * 1.2, -2.8, 7.6), (s * .8, -4.1, 0), (s * 1.7, -4.5, -8)], [.2, .32, .3], .8, 4))
	c('skin', loft([(0, .2, 6), (0, 0, z + .5)], [1.3, 1.1], 1, 6))
	H, HS = face(c, 'skin', z, .96)
	c('red', hull(H((-.85, -2.3, .7), (.85, -2.3, .72), (.25, -2.62, .9), (-.25, -2.62, .9), (0, -2.55, .38), (0, -2, .6))))
	c('dark', loft(H((-.8, -2.42, .68), (0, -2.68, .64), (.95, -2.3, .84)), [.03, .07, .03], 1, 4, (0, 0, 1)))
	# Augenbinde, Münzen auf den Lidern
	c('cream', hull(HS((2.05, -1.2, 3.2), (2.05, -1.0, 1.95), (0, -2.75, 3.15), (0, -2.75, 1.9), (1.0, -2.5, 3.2), (1.0, -2.5, 1.95), (1.9, .8, 3.1), (1.9, .8, 2.1))))
	for s in (1, -1):
		a, b = H((s * .98, -2.4, 2.55), (s * 1.2, -3.0, 2.55))
		c('gold', loft([a, b], [.9, .9], 1, 8))
		c('coin', loft([b, b + V(s * .02, -.08, 0)], [.6, .6], 1, 8))
		c('hair', blade((s * .7, -2.3, z + 4.4), (s * 2.3, -3.6, z - 6.6), .75, .5, (s * 1.7, -.2, .8), belly=.4, root=.6), blade((s * 1.6, -1.2, z + 4.2), (s * 3.2, -2.6, z - 4.6), .7, .5, (s * 1.1, -.2, .4)))
	# Spitze Kapuze, Saum mit Dukaten
	arc = lambda a, r=1.0: V(math.sin(a) * 3.05 * r, -1.7 - .35 * math.cos(a), z + 1.7 + math.cos(a) * 3.9 * r)
	tip = V(1.6, 3.6, z + 9.6)
	n = len(c.f.parts)
	A = np.linspace(-2.75, 2.75, 17)
	def hood(u, v):
		a = -2.75 + 5.5 * u
		p, q = arc(a), V(math.sin(a) * 3.4, 2.6, z + 1.6 + math.cos(a) * 4.0) + (tip - V(0, 2.6, z + 5.6)) * max(0, math.cos(a)) ** 2
		m = (p + q) * .5 + V(math.sin(a) * .9, 0, max(0, math.cos(a)) * .9)
		return tuple(p * (1 - v) ** 2 + m * 2 * v * (1 - v) + q * v * v)
	c.cloth('robe', hood, 18, 6, 'dark')
	c('dark', hull([(2.6, 1.6, z + 4), (-2.6, 1.6, z + 4), (2.6, 1.6, z - 2), (-2.6, 1.6, z - 2), (0, 2.4, z + 5), (0, 2, z)]))
	c('gold', loft([arc(a) for a in A], .3, .7, 4, (0, 1, 0)))
	c('gold', *[loft([arc(a, .97) + V(0, -.15, 0), arc(a, .97) + V(0, -.45, 0)], [.62, .62], 1, 8) for a in (-1.05, -.52, 0, .52, 1.05)])
	# Kette aus Dukaten
	for i in range(7):
		t = (i - 3) / 3
		p = V(t * 3.4, -4.2 + .8 * t * t, 2.6 + 3.0 * t * t)
		c('gold', loft([p, p + V(0, -.35, -.05)], [.85, .85], 1, 8))
	# Arme: rechts der angebotene Dukat, links der Stapel
	h, k = V(6.8, -5.0, 6.4), V(-4.6, -5.6, -1.0)
	for s, w in ((1, h + V(.3, .8, -2.2)), (-1, k + V(-.9, .9, -.2))):
		c('robe', loft([(s * 6.2, .2, 3.6), (s * 8.2, -2.4, -1.4), w], [1.9, 2.0, 1.7], 1, 6))
		d = unit(w - V(s * 8.2, -2.4, -1.4))
		c('gold', loft([w - d * .2, w + d * .3], [1.9, 1.8], 1, 6))
	c('skin', loft([h + V(.2, .5, -1.9), h + V(0, 0, 0), h + V(-.3, -.1, 1.0)], [.65, .95, .75], .7, 6), *[loft([h + V(-.6 + .5 * i, 0, .8), h + V(-.9 + .6 * i, -.4, 2.1 + .2 * (i % 3)), h + V(-.7 + .42 * i, -.8, 3.2 + .2 * (i % 3))], [.32, .3, .07], .9, 4) for i in (0, 2, 3)], loft([h + V(-.7, -.2, .2), h + V(-1.6, -.7, 1.3), h + V(-1.1, -.9, 2.6)], [.36, .32, .07], .9, 4))
	c('gold', loft([h + V(-.8, -.7, 3.9), h + V(-.75, -1.05, 3.92)], [1.35, 1.35], 1, 10))
	c('coin', loft([h + V(-.75, -1.06, 3.92), h + V(-.75, -1.14, 3.92)], [.9, .9], 1, 8))
	c('skin', loft([k + V(-.6, .5, -.1), k + V(.9, -.3, 0)], [.8, 1.2], .5, 6, (0, 1, 0)), *[loft([k + V(1.2, -1.1 + .55 * i, 0), k + V(2.6, -1.3 + .55 * i, .2), k + V(3.1, -1.2 + .5 * i, 1.1)], [.32, .3, .06], .9, 4) for i in range(4)])
	c('gold', *[loft([k + V(1.0 + .2 * (i % 3 - 1), -.4, .45 + i * .52), k + V(1.0 + .2 * (i % 3 - 1), -.4, .85 + i * .52)], [1.15, 1.15], .85, 8) for i in range(7)])
	return c


def judge(c, x, y, z, s, yaw, tilt=0):
	"""Schädel mit Richterperücke."""
	Q = euler(0, tilt, yaw)
	w = lambda *a: V(x, y, z) + Q @ (V(a) * s)
	W = lambda *p: [w(*q) for q in p] + [w(-a, b, d) for a, b, d in p]
	c('bone', hull(W((1.0, -.5, 2.0), (1.15, .2, 1.6), (.75, -1.1, 1.75), (1.05, -.75, 1.1), (.85, -.95, .75), (.5, -1.15, .3), (.6, .4, .4), (0, -1.2, 1.9), (0, 0, 2.6))))
	c('bone', hull(W((.8, -.3, .25), (.72, -.95, .05), (.42, -1.18, -.45), (.7, -.3, -.3), (.3, -1.1, .12), (0, -.3, -.4))))
	c('void', hull(W((.62, -1.05, .28), (.62, -.95, .12), (.0, -1.24, .28), (0, -1.24, .1), (.3, -.6, .2))))
	c('bone', *[block(w(i * .23, -1.22 + .05 * abs(i), .28 - .2 * j), (.095 * s, .06 * s, .12 * s), (0, tilt, yaw)) for i in range(-2, 3) for j in (0, 1)])
	c('void', hull([w(.0, -1.32, .98), w(.17, -1.25, .6), w(-.17, -1.25, .6), w(0, -.9, .7)]))
	for q in (1, -1):
		c('void', hull([w(q * a, b, d) for a, b, d in ((.14, -1.24, 1.12), (.85, -1.0, 1.55), (.9, -.95, 1.0), (.4, -1.2, .82), (.5, -.8, 1.2))]))
		c('ghost', hull([w(q * a, b, d) for a, b, d in ((.3, -1.27, 1.14), (.74, -1.1, 1.32), (.74, -1.1, 1.05), (.48, -1.2, .98), (.5, -.8, 1.2))]))
		for i in range(5):		# Lockenrollen
			o = V(q * (1.35 + .12 * (i > 1)), -.35, 1.75 - i * .66)
			c('wig', loft([w(*(o - V(.5 * q, .1, 0))), w(*(o + V(.45 * q, 0, 0)))], [.36 * s, .38 * s], 1, 6))
	c('wig', hull(W((1.35, -.2, 1.9), (1.3, .9, 1.6), (.95, -.85, 2.3), (.7, -.7, 3.0), (.7, .7, 3.1), (0, -1.1, 2.3), (0, -.6, 3.25))))
	c('wig', *[loft([w(-.8 + .4 * i, -1.12, 2.12 + .1 * (i % 4 > 0)), w(-.8 + .4 * i, -.75, 3.05), w(-.8 + .4 * i, .5, 3.3)], [.12 * s, .26 * s, .15 * s], .8, 4) for i in range(5)])


def schaedel():
	c = Face('58e0b0', 0, 5.6)
	c.tones(wood='0a0410 2c1018 642818 a45a2c', plank='12060e 40181a 8a3e20 d08a48', gold='1c0c10 8a4a10 f4b830 fff4b0', red='22030c 6e0c1c c42430 ff6a4c', bone='241c34 7c6c78 d8c8ac fffbe4', wig='1e2248 6c76a4 c8d0e4 ffffff', void='030208 060410 0c0818 181028', wax='3c2840 988490 e8dcc8 ffffff')
	c.P.glow('ghost', '087050', '10c078', '48f0a8', 'b0ffd8')
	c('wood', block((0, 0, -5.4), (10.6, 4.0, 4.2)), block((0, 1.6, 2.4), (3.9, 2.4, 2.4), top=.92))
	c('plank', block((0, -.4, -.8), (11.6, 4.9, .55), top=.96), *[block((x, -4.2, -4.6), (w, .4, 2.4)) for x, w in ((0, 3.2), (-7.0, 2.6), (7.0, 2.6))])
	c('gold', loft([(-11.5, -5.3, -1.0), (11.5, -5.3, -1.0)], .22, 1, 4, (0, 0, 1)), loft([(-3.6, -1.1, 4.6), (3.6, -1.1, 4.6)], .25, 1, 4, (0, 0, 1)))
	# Fensterrose am Pult
	for i in range(8):
		a = TAU * i / 8
		c('gold', blade((math.cos(a) * .5, -4.9, -4.6 + math.sin(a) * .5), (math.cos(a) * 1.9, -4.9, -4.6 + math.sin(a) * 1.9), .32, .5, side=(-math.sin(a), 0, math.cos(a))))
	c('gold', loft([(math.cos(a) * 1.95, -4.8, -4.6 + math.sin(a) * 1.95) for a in np.linspace(0, TAU, 17)], .22, 1, 4, (0, 1, 0)))
	for x, y, q in ((0, 1.2, 5.1), (-7.0, -.4, .3), (7.0, -.4, .3)):
		c('red', block((x, y, q), (3.0, 2.4, .55), cut=.15))
		c('gold', *[hull([(x + s * 2.9 + a, y - 2.2 + b, q + d) for a, b, d in ((.5, 0, 0), (-.5, 0, 0), (0, .5, 0), (0, -.5, 0), (0, 0, .5), (0, 0, -.5))]) for s in (1, -1)])
	judge(c, 0, 1.2, 6.9, 2.55, 0)
	judge(c, -7.0, -.4, 1.9, 2.05, 14, -5)
	judge(c, 7.0, -.4, 1.9, 2.05, -16, 7)
	# Barett des Vorsitzenden
	c('red', loft([(0, 1.6, 14.4), (.1, 1.6, 15.8)], [2.0, 2.2], 1, 8), hull([(x + .2, 1.7 + y, 15.9 + q) for x, y, q in ((3.6, 0, 0), (-3.6, 0, .5), (0, -3.0, -.2), (0, 3, .4), (3.6, 0, .4), (-3.6, 0, .9), (0, -3.0, .2), (0, 3, .8))]))
	c('gold', loft([(.2, 1.2, 16.6), (2.9, -.6, 16.2), (3.3, -1.0, 13.9)], .14, 1, 4), blade((3.3, -1.0, 14.2), (3.4, -1.0, 11.8), .45, .8, root=.4, belly=.7))
	# Richterhammer
	c('plank', loft([(-2.4, -3.9, 1.0), (.8, -4.3, 1.0)], .95, 1, 8, (0, 0, 1)), loft([(-.6, -4.0, .9), (3.9, -4.9, .1)], [.26, .36], 1, 6, (0, 0, 1)))
	c('gold', *[loft([(x, -4.0 - .12 * (x + 1.6), 1.0), (x + .45, -4.05 - .12 * (x + 1.6), 1.0)], 1.05, 1, 8, (0, 0, 1)) for x in (-2.0, -.05)])
	for x, h in ((-10.6, 4.2), (10.6, 3.0), (-9.4, 2.0)):
		c('wax', loft([(x, -2.8, -.3), (x, -2.8, h)], [.75, .6], 1, 6), blade((x - .5, -3.3, h), (x - .5, -3.4, h - 1.7), .22, .8, root=.9, belly=.2))
		c('ghost', blade((x, -2.8, h), (x + .2, -2.8, h + 2.2), .5, .8, (-.2, 0, 0)))
	return c


def brunnen():
	c = Face('ff4060', 0, 7.2, 19.0)
	c.tones(stone='07081a 1e2440 465274 8c9cb8', slab='0a0c20 2c3452 66769a b8c8dc', dark='04050f 10142a 262e4c 4c5a7c', void='020206 07040c 120818 2a1030', claw='05040c 100a1a 2a1c38 5c4470', wood='0a0410 2c1018 642818 a45a2c', plank='12060e 40181a 8a3e20 d08a48', iron='05060e 181e30 3c4860 8494ac', moss='04100c 0c2c20 1e5a3c 58a060', snow='6070a0 a8b8dc e8f0ff ffffff')
	c.P.glow('glare', '90041c', 'd80c2c', 'ff2c40', 'ff8470')
	r = np.random.default_rng(3)
	c('dark', loft([(0, 0, -8.5), (0, 0, 3.6)], [7.4, 7.2], .72, 14))
	for row in range(5):		# grobe, versetzte Quader
		n = 12
		for i in range(n):
			a = TAU * (i + .5 * (row % 2)) / n + .1
			if math.sin(a) > .35:
				continue
			k = 7.55 + r.uniform(-.15, .25)
			c(['stone', 'stone', 'slab'][r.integers(3)], block((math.cos(a) * k, math.sin(a) * k * .74, -6.9 + row * 2.25), (1.78 + r.uniform(-.15, .1), .8, 1.0 + r.uniform(-.1, .06)), (0, r.uniform(-3, 3), math.degrees(a) + 90), cut=.12))
	for i in range(11):		# Randsteine
		a = TAU * (i + .5) / 11 - .25
		c('slab', block((math.cos(a) * 7.7, math.sin(a) * 5.7, 4.5 + r.uniform(-.12, .12)), (2.15, 1.25, .75), (r.uniform(-3, 3), 0, math.degrees(math.atan2(math.sin(a) * 5.7, math.cos(a) * 7.7)) + 90), cut=.12))
	# Es schaut heraus: ein Kopf aus Dunkelheit mit Zottelsaum
	c('void', hull([(x, y, q) for x, y, q in ((4.4, 0, 4.4), (-4.4, 0, 4.4), (3.6, -1.8, 5.4), (-3.6, -1.8, 5.4), (3.3, -.6, 9.8), (-3.3, -.6, 9.8), (1.9, -1.6, 12.0), (-1.9, -1.6, 12.0), (0, 1.6, 12.6), (0, -2.9, 8.6), (2.4, -2.4, 7.4), (-2.4, -2.4, 7.4), (3, 2, 6), (-3, 2, 6))]))
	for s in (1, -1):
		c('claw', *[blade((s * a, -1.0 + b, q), (s * (a + 2.4), .4, q + 2.2), .9, .5, (s * .4, 0, .4)) for a, b, q in ((2.0, 0, 11.6), (3.2, .2, 9.6), (3.6, .3, 7.6))])
		c('glare', hull([(s * x, y, q) for x, y, q in ((.5, -3.0, 9.2), (2.6, -2.2, 10.6), (2.5, -2.2, 9.4), (1.4, -2.75, 8.7), (1.5, -1.6, 9.5))]), hull([(s * x, y, q) for x, y, q in ((1.7, -2.2, 11.4), (2.4, -1.9, 11.7), (2.2, -2.0, 11.2), (2, -1.5, 11.4))]), hull([(s * x, y, q) for x, y, q in ((2.7, -2.1, 8.6), (3.2, -1.9, 8.9), (3.0, -2.0, 8.3), (2.8, -1.5, 8.6))]))
		for i in range(4):		# lange Finger über dem Rand
			x = s * (2.9 + i * 1.15)
			y = -5.7 + .32 * i
			c('claw', loft([(x * .8, -2.4, 5.4), (x, y + .9, 6.7), (x * 1.03, y - .9, 5.6)], [.45, .5, .42], .9, 5), blade((x * 1.03, y - .8, 5.9), (x * 1.05, y - 1.2, 2.2), .45, .8, (0, -.4, .3), root=.8, belly=.2))
	n = 9
	c('glare', *[blade((-2.0 + 4.0 * (i + .5) / n, -2.95 + .25 * abs(i - 4) * .4, 7.6 - .5 * math.sin(math.pi * (i + .5) / n)), (-2.0 + 4.0 * (i + .5) / n, -3.0 + .1 * abs(i - 4), 7.6 - .5 * math.sin(math.pi * (i + .5) / n) + (.8 if i % 2 else -.8)), .26, .6, root=.9, belly=.15) for i in range(n)])
	# Gestell, Winde, Eimer
	for s in (1, -1):
		c('wood', block((s * 8.0, .6, 9.4), (.8, .85, 7.0), (0, s * 2, 0)))
		c('iron', block((s * 8.0, .6, 6.4), (1.0, 1.05, .35)), block((s * 8.0, .6, 13.6), (1.0, 1.05, .35)))
		c('plank', block((s * 4.5, .6, 18.4), (5.2, 3.0, .35), (0, s * 24, 0)), block((s * 6.6, -.4, 17.2), (3.2, 3.0, .35), (0, s * 24, 0)))
	c('plank', loft([(-9.2, .6, 15.4), (9.2, .6, 15.4)], .75, 1, 6, (0, 0, 1)), loft([(-2, .6, 15.4), (2, .6, 15.4)], 1.35, 1, 8, (0, 0, 1)))
	for i in range(6):
		c('iron', block((5.0, -.6, 14.4 - i * .8), (.32 if i % 2 else .12, .12 if i % 2 else .3, .5)))
	c('wood', loft([(5.0, -.6, 6.9), (5.0, -.6, 9.6)], [1.15, 1.55], 1, 8))
	c('iron', *[loft([(5.0, -.6, q), (5.0, -.6, q + .4)], [k, k], 1, 8) for q, k in ((7.3, 1.34), (8.9, 1.6))])
	c('snow', hull([(-6.8, -5.0, 5.2), (-3.4, -6.4, 5.2), (-4.6, -4.2, 5.4), (-5.0, -5.2, 6.0), (-7.4, -3.4, 5.2)]), *[hull([(s * .4 + s * a, b, 20.25 - .445 * a + d) for a, b, d in ((0, -2.4, .3), (5.0, -2.6, .3), (4.2, 2, .3), (0, 2.4, .3), (2.4, -1, .95), (1, .6, 1.0))]) for s in (1, -1)])
	c('moss', *[blade((x, y, 3.4), (x + .5 * math.sin(i * 7), y - .3, 3.9 - l * .7), .5, .4, root=.8, belly=.3) for i, (x, y, l) in enumerate(((-8.3, -2.8, 6), (-7.2, -4.4, 4), (-6.0, -5.4, 7), (7.8, -3.8, 5), (8.6, -2.0, 7)))])
	return c


def briefe():
	c = Face('ffb060', 0, 2.6)
	c.tones(wood='0a0410 2c1018 642818 a45a2c', plank='12060e 40181a 8a3e20 d08a48', paper='3c2438 987868 e4cca0 fff6dc', old='2a2440 746c90 bcb8c8 f0ecec', ink='0a0a1c 1a1c38 303458 545c88', wax='22030c 780c1c d8242e ff7050', gold='1c0c10 8a4a10 f4b830 fff4b0', glass='04121c 0a3444 167084 6ce0d8', feather='1c1e44 6a74a8 d0d8f0 ffffff', candle='3c2840 988490 e8dcc8 ffffff', cloth='1a0210 4c0820 981828 d84838')
	c.P.glow('flame', 'e06a10', 'ffa630', 'ffe890', 'fffbe0')
	c('wood', block((0, 0, -8.4), (11.2, 6, 2.6)))
	c('plank', block((0, -.2, -5.4), (12.2, 7, .7), top=.97))
	c('cloth', hull([(-6.5, -7.3, -4.6), (6.5, -7.3, -4.6), (-7.5, 4, -4.5), (7.5, 4, -4.5), (0, -7.5, -4.7)]), split([(-6.5, -7.35, -4.6), (6.5, -7.35, -4.6), (0, -7.7, -10.5)], [(0, 2, 1)]))
	c('gold', loft([(-6.5, -7.5, -4.7), (0, -7.9, -10.6), (6.5, -7.5, -4.7)], .2, 1, 4))
	def letter(x, y, z, s, rot, sealed, mat):
		Q = euler(*rot)
		w = lambda *q: V(x, y, z) + Q @ (V(q) * s)
		c(mat, block((x, y, z), (3.7 * s, .16 * s, 2.6 * s), rot))
		if sealed:
			c(mat, hull([w(*p) for p in ((-3.7, -.2, 2.6), (3.7, -.2, 2.6), (0, -.55, -.7), (-3.7, -.1, 2.6), (3.7, -.1, 2.6), (0, -.1, -.6))]))
			c('ink', *[loft([w(*a), w(*b)], .07 * s, 1, 4) for a, b in (((-3.6, -.22, -2.5), (-.7, -.24, -.2)), ((3.6, -.22, -2.5), (.7, -.24, -.2)))])
			c('wax', hull([w(math.cos(a) * r, y, -.6 + math.sin(a) * r) for i, a in enumerate(np.linspace(0, TAU, 12, False)) for r, y in ((1.45 + .22 * (i % 3), -.5), (1.1, -.85))]), blade(w(.8, -.6, -1.4), w(1.3, -.5, -3.0), .45 * s, .4, root=.9, belly=.2))
			o = -.95		# Stundenglas im Siegel
			c('gold', *[loft([w(*a), w(*b)], .13 * s, .8, 4) for a, b in (((-.55, o, .15), (.55, o, .15)), ((.55, o, .15), (-.55, o, -1.35)), ((-.55, o, -1.35), (.55, o, -1.35)), ((.55, o, -1.35), (-.55, o, .15)))])
		else:
			for i in range(5):
				l = (5.4, 5.8, 5.0, 5.6, 2.8)[i]
				c('ink', loft([w(-2.9 + l * t, -.22, 1.7 - i * .82 + .11 * (-1) ** k) for k, t in enumerate(np.linspace(0, 1, 11))], .1 * s, .6, 4, (0, 0, 1)))
	letter(-5.6, 2.2, 3.2, 1.35, (-6, -16, 10), False, 'old')
	letter(5.2, 2.4, 3.8, 1.35, (-6, 13, -10), False, 'old')
	letter(0, -1.6, 1.4, 1.75, (-10, 4, 0), True, 'paper')
	# Kerze, Tintenfass, Feder
	c('gold', loft([(-9.0, -3.4, -4.7), (-9.0, -3.4, -4.0)], [2.3, 2.0], 1, 8), loft([(-10.8, -3.5, -4.2), (-12.3, -3.6, -3.4), (-11.8, -3.6, -2.4), (-10.6, -3.5, -3.0)], .28, 1, 4, (0, 1, 0)))
	c('candle', loft([(-9.0, -3.4, -4.1), (-9.0, -3.4, 2.4)], [1.15, .95], 1, 7), *[blade((-9.0 + x, -4.2, 2.3), (-9.0 + x, -4.5, 2.3 - l), .32, .8, root=.9, belly=.2) for x, l in ((-.6, 3.2), (.5, 1.8))])
	c('flame', blade((-9.0, -3.4, 2.4), (-8.7, -3.4, 6.4), .85, .8, (-.4, 0, 0)))
	c('glass', loft([(8.2, -4.0, -4.7), (8.2, -4.0, -2.4), (8.2, -4.0, -1.8)], [1.9, 1.7, .9], 1, 6))
	c('gold', loft([(8.2, -4.0, -1.9), (8.2, -4.0, -1.2)], [1.0, 1.1], 1, 6))
	c('feather', blade((8.2, -4.0, -1.4), (11.6, -3.0, 11.0), 1.5, .2, (1.0, 0, -.6), (.9, 0, -.4), .6, .12, 9), *[blade((9.4 + .5 * i, -3.6, 3.0 + 2.0 * i), (8.6 + .75 * i, -3.6, 5.6 + 2.2 * i), .5, .3) for i in range(3)])
	return c


def boss(name, yaw, scale, up):
	"""Bossmodell aus tools/bestiary, aus der Nähe."""
	def fn():
		import book
		a, P = book.build(name)
		a.fig.scale, a.fig.height = scale, -80
		m = up * scale * forge.UP
		im = ink.render(a.fig, P, a.bake('idle')[0] | dict(halo=.6), yaw, HALF, TALL * .5 + m, TALL * .5 - m).astype(np.float32)
		# Arme laufen am Rand aus, statt gerade abgeschnitten zu sein
		x = np.arange(im.shape[1])
		im[..., 3] *= np.clip(np.minimum(x, x[::-1]) / 70, 0, 1) ** .8
		return mood(im)
	return fn


glockengiesser = boss('glockengiesser', 14, 27.0, 16.0)
wassermann = boss('wassermann', 14, 27.0, 17.2)

NAMES = {n: globals()[n] for n in ('elias', 'kutscher', 'severin', 'engel', 'muenzerin', 'schaedel', 'briefe', 'brunnen', 'glockengiesser', 'wassermann')}


def build(name):
	eye_level()
	thick(1.9)
	f = NAMES[name]()
	im = Image.fromarray(f.image() if isinstance(f, Face) else f)
	out = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].startswith('/') else OUT
	im.save(out / f'{name}.png')
	return name


if __name__ == '__main__':
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, [a for a in sys.argv[1:] if a[0] != '/'] or list(NAMES), 1):
			print(done, flush=True)
