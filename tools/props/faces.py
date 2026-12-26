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


def diamond(c, mat, x, y, z, r, k=1.0):
	c(mat, hull([(x + a * r, y + b * r, z + d * r * k) for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -.7, 0), (0, .6, 0))]))


def stud(x, y, z):
	return block((x, y, z), (.34, .3, .34), (0, 45, 0))


def heinzelmann():
	c = Face('ffb050', -10, 5.4, 19.5)
	c.tones(red='22030c 7a1420 d83830 ff7a50', vest='04100c 0e3428 1e6a48 58b070', shirt='1a1a30 5a5e80 bcc0cc f6f4ec', skin='2a1018 8a4838 d88a5c ffc890', beard='1e2248 6c76a4 c8d0e4 ffffff', leather='12060a 3a1a14 7a4226 b87844', plank='12060e 40181a 8a3e20 d08a48', wood='0a0410 2c1018 642818 a45a2c',
		iron='05060e 181e30 3c4860 8494ac', gold='1c0c10 8a4a10 f0b034 fff0a8', dark='05040c 0a0814 140e20 281c3c', white='b8b4b0 f4ece0 ffffff ffffff')
	c.P.glow('gem', '0a6a70', '14b8b0', '5cf0d8', 'd0fff4')
	z = 5.0
	# Kleiner breiter Körper hinter der Werkbank
	c('vest', loft([(0, .4, -8), (0, .4, 0), (0, .2, 4.2)], [5.6, 5.2, 3.2], .7, 8))
	c('shirt', *[loft([(s * 3.6, 0, 3.4), (s * 6.6, -.6, .8), (s * 6.0, -3.4, -2.6)], [1.5, 1.75, 1.5], 1, 6) for s in (1, -1)])
	c('leather', *[blade((s * 2.6, -2.6, 4.4), (s * 2.4, -4.0, -5), .55, .4, root=1, belly=.9) for s in (1, -1)])
	# Großer Kopf: Knollennase, buschige Brauen, Lupe vor einem Auge
	c('skin', hull([(x * s, y, z + q) for s in (1, -1) for x, y, q in ((3.1, -.6, 5.4), (3.4, -.6, 3.2), (2.6, -2.2, 1.0), (1.6, -2.9, 5.6), (2.4, 1.4, 5), (2.4, 1.4, 1), (0, -3.1, 3))]))
	c('skin', loft([(0, -2.9, z + 4.4), (0, -4.0, z + 3.2), (0, -4.3, z + 2.3), (0, -3.2, z + 1.7)], [.5, 1.05, 1.25, .5], .9, 7))
	for s in (1, -1):
		c('skin', blade((s * 2.9, .2, z + 3.6), (s * 6.4, .6, z + 5.2), 1.0, .4, (0, 0, .3), (0, 0, 1), .4, .8))
		c('dark', hull([(s * x, y, z + q) for x, y, q in ((.7, -3.2, 4.7), (2.6, -2.5, 5.0), (2.6, -2.4, 4.0), (1.2, -3.1, 3.9), (1.6, -1.8, 4.4))]))
		c('white', hull([(s * x, y, z + q) for x, y, q in ((.9, -3.3, 4.55), (2.3, -2.72, 4.75), (2.2, -2.7, 4.15), (1.2, -3.2, 4.1), (1.6, -2, 4.4))]))
		c('dark', hull([(s * x, y, z + q) for x, y, q in ((1.35, -3.3, 4.65), (1.9, -3.1, 4.65), (1.85, -3.1, 4.1), (1.4, -3.3, 4.1), (1.6, -2, 4.4))]))
		c('beard', blade((s * .5, -3.4, z + 5.0), (s * 3.9, -2.2, z + 6.3 + .4 * s), .62, .7, (0, 0, .4), (0, 0, 1), .35, .7))
		c('beard', blade((s * .3, -3.9, z + 1.6), (s * 4.3, -2.8, z + 1.3), .8, .6, (0, -.3, -.7), (0, 0, 1), .4, .8))
	c('beard', *[blade((x * .62, -2.6 + .1 * abs(x), z + 1.5 - .05 * x * x), (x * 1.05 + .3 * (i % 2), -4.0 + .22 * abs(x), z - 5.6 + .55 * abs(x) + .8 * (i % 2)), 1.15, .5, (0, -.6, 0), belly=.35, root=.7) for i, x in enumerate((-4.2, -3, -1.8, -.6, .6, 1.8, 3, 4.2))])
	# Zipfelmütze, vorn umgeschlagen, mit Knick
	c('red', hull([(x * s, y, z + q) for s in (1, -1) for x, y, q in ((3.5, -.5, 5.7), (3.0, 1.9, 5.6), (1.8, -3.0, 6.0), (2.9, -1.0, 8.4), (2.2, 1.5, 8.6), (1.2, -2.1, 8.9))]))
	c('red', loft([(0, -.3, z + 8.0), (1.0, 0, z + 11.0), (3.6, .2, z + 12.6), (6.6, 0, z + 11.0), (7.6, -.3, z + 8.6)], [2.9, 2.2, 1.5, .85, .4], .85, 6))
	c('beard', hull([(7.7 + a, -.3 + b, z + 7.7 + d) for a, b, d in ((1.0, 0, 0), (-1.0, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (.7, -.7, .5), (-.7, -.7, -.5), (.7, -.7, -.5), (-.7, -.7, .5))]))
	c('leather', loft([(math.sin(a) * 3.6, -.4 - math.cos(a) * 2.9, z + 6.1 + .25 * math.cos(a)) for a in np.linspace(0, TAU, 17)], .55, .5, 4, (0, 0, 1)))
	# Schutzbrille auf der Mütze
	for s in (1, -1):
		c('gold', loft([(s * 1.45, -3.0, z + 7.0), (s * 1.5, -3.9, z + 7.1)], [1.25, 1.2], 1, 9, (1, 0, 0)))
		c('gem', loft([(s * 1.5, -3.92, z + 7.1), (s * 1.5, -4.0, z + 7.1)], [.82, .8], 1, 9, (1, 0, 0)))
	# Werkbank mit Segen im Schraubstock, Zahnrädern und Zange
	c('wood', block((0, -2.2, -8.6), (17, 4.2, 3.6)))
	c('plank', block((0, -3.0, -4.6), (17.5, 5.2, .7), top=.97), *[block((x, -6.6, -8.0), (2.9, .4, 2.0)) for x in (-8, 0, 8)])
	c('iron', block((5.4, -4.4, -3.2), (2.5, 1.7, .8)), block((3.6, -4.4, -1.4), (.6, 1.6, 1.7)), block((7.2, -4.4, -1.4), (.6, 1.6, 1.7)), loft([(7.6, -4.4, -1.6), (10.2, -4.6, -1.6)], .35, 1, 6, (0, 0, 1)))
	diamond(c, 'gem', 5.4, -4.6, 1.0, 1.7, 1.5)
	c('gold', loft([(5.4 + math.cos(a) * 2.1, -4.7, 1.0 + math.sin(a) * 2.6) for a in np.linspace(-.6, 3.75, 13)], .28, .8, 4, (0, 1, 0)))
	for x, y, q, r, n in ((-9.4, -6.2, -2.2, 1.9, 9), (-6.6, -6.4, -3.0, 1.2, 8)):
		c('gold', loft([(x, y, q), (x, y - .5, q)], [r, r], 1, 10, (1, 0, 0)), *[block((x + math.cos(TAU * i / n) * r, y - .25, q + math.sin(TAU * i / n) * r), (.36, .3, .36), (0, -math.degrees(TAU * i / n), 0)) for i in range(n)])
		c('dark', loft([(x, y - .5, q), (x, y - .62, q)], [r * .4] * 2, 1, 8, (1, 0, 0)))
	# Hände: links der Hammer, rechts am Schraubstock
	c('skin', loft([(-6.0, -3.6, -2.4), (-6.4, -4.6, -.2)], [1.1, 1.3], 1, 6), loft([(6.2, -3.4, -2.6), (8.6, -5.0, -1.2)], [1.0, 1.2], 1, 6), *[loft([(9.0, -5.4 + .5 * i, -.4), (10.0, -5.8 + .5 * i, -1.4), (9.4, -6.0 + .5 * i, -2.3)], [.4, .42, .2], 1, 5) for i in range(3)])
	c('plank', loft([(-7.0, -4.7, -3.0), (-9.0, -5.0, 6.0)], [.42, .5], 1, 6))
	c('iron', loft([(-11.4, -5.1, 5.7), (-7.0, -5.1, 6.7)], [1.35, 1.25], 1, 6, (0, 0, 1)), blade((-7.2, -5.1, 6.65), (-4.6, -5.1, 7.2), 1.2, .7, side=(0, 1, 0), root=1, belly=.1))
	c('skin', *[loft([(-7.6, -5.4, .4 + .72 * i), (-6.6, -6.2, .3 + .72 * i), (-5.8, -5.4, .5 + .7 * i)], [.42, .46, .3], 1, 5) for i in range(3)])
	return c


def hund():
	c = Face('ff8a3a', -12, 3.4, 20)
	c.tones(fur='04040a 0c0c18 1e1e34 484a70', dark='020206 05050c 0c0c18 181828', stone='07081a 1e2440 465274 8c9cb8', slab='0a0c20 2c3452 66769a b8c8dc', earth='080408 1c1014 3a2420 6a4836', iron='05060e 181e30 3c4860 8494ac', bone='241c34 7c6c78 d8c8ac fffbe4', moss='04100c 0c2c20 1e5a3c 58a060', leather='12060a 3a1a14 7a4226 b87844', tongue='22030c 6e0c1c c42430 ff6a4c')
	c.P.glow('eye', 'c04808', 'ff7a18', 'ffb440', 'fff0b0')
	# Grabstein ohne Namen
	c('stone', hull([(x, y, q) for y in (3.0, 5.0) for x, q in ((-9.5, -6), (1.5, -6), (1.5, 10.5), (-9.5, 10.5), (-7.6, 13.6), (-.4, 13.6), (-4, 15.2))]))
	c('slab', hull([(x, y, q) for y in (2.7, 3.0) for x, q in ((-8.3, -5), (.3, -5), (.3, 10), (-8.3, 10), (-6.8, 12.6), (-1.2, 12.6), (-4, 13.8))]))
	c('stone', *[block((-4, 2.6, 11.0), (w, .25, h)) for w, h in ((.42, 1.6), (1.3, .42))])
	c('dark', loft([(-1.6, 2.5, 9.6), (-2.6, 2.5, 7.4), (-1.4, 2.5, 5.0), (-2.4, 2.5, 2)], [.05, .22, .2, .05], .5, 4))
	c('moss', *[blade((x, 2.4, q), (x + .4, 2.0, q - l), .8, .4, root=.8, belly=.3) for x, q, l in ((-9.0, 10.8, 4), (-8.0, 11.6, 2.5), (.8, 9.8, 5))])
	# Erdhügel
	c('earth', hull([(x, y, q) for x, y, q in ((-17, -4, -13), (17, -4, -13), (-16, 3, -5.5), (16, 3, -5.0), (-8, -5, -4.8), (9, -5.5, -4.6), (0, 2, -3), (-9, -8, -13), (9, -8, -13))]), *[hull([(x + a, -5.6 + b, -4.8 + d) for a, b, d in ((s, 0, 0), (-s, 0, 0), (0, -s, 0), (0, s, 0), (0, 0, s), (0, 0, -s))]) for x, s in ((-10, 1.1), (-7.6, .7), (9.6, 1.3), (11.6, .8))])
	# Leib, eingerollt, mit Rückenkamm
	c('fur', loft([(11.0, 1.4, -2.5), (8.2, 1.2, .8), (4.0, .8, 1.6), (0, -.6, .4)], [2.2, 4.6, 4.6, 3.8], .9, 8, (0, 0, 1)))
	c('dark', *[blade((3.0 + i * 1.5, 1.4, 5.4 - .3 * abs(i - 1.5)), (4.6 + i * 1.7, 2.0, 8.6 - .7 * abs(i - 1)), 1.1, .4, (0, 0, .4), root=.8, belly=.2) for i in range(5)])
	c('fur', loft([(11.0, .6, -2.4), (11.8, -2.6, -3.4), (8.0, -5.0, -3.6), (3.6, -5.6, -3.2)], [1.4, 1.5, 1.2, .3], .9, 6, (0, 0, 1)))
	# Pfoten vorn
	for x in (-7.0, -1.2):
		c('fur', loft([(x + 2.2, -1.4, -1.6), (x + .8, -4.0, -3.0), (x, -6.6, -3.6)], [1.5, 1.4, 1.5], .8, 6))
		c('bone', *[blade((x + .8 * i, -7.4, -3.6), (x + .95 * i, -9.0, -4.6), .32, .8, root=.9) for i in (-1, 0, 1)])
	# Kopf liegt auf den Pfoten: lange Schnauze, spitze Ohren, ein Auge offen
	k = V(-3.6, -4.2, .6)
	H = lambda *p: [k + V(*q) for q in p]
	HS = lambda *p: H(*p, *[(-x, y, q) for x, y, q in p])
	c('fur', hull(HS((3.3, 1.4, 3.6), (3.7, .6, 1.0), (2.8, 1.8, -1.6), (2.2, -1.8, 3.4), (2.9, -1.6, .4), (1.2, .6, 5.2))))
	c('fur', hull(HS((1.8, -1.6, 2.4), (2.3, -1.6, -1.6), (1.35, -5.2, .7), (1.7, -5.2, -1.5), (1.0, -5.6, .4))))
	c('dark', hull(HS((1.0, -5.5, .9), (1.1, -5.9, .0), (.4, -6.3, -.4), (.5, -6.0, 1.0), (.5, -5.2, .3))))
	c('dark', loft(H((-2.3, -3.0, -1.0), (-1.4, -5.3, -.95), (0, -5.75, -.8), (1.4, -5.3, -.95), (2.3, -3.0, -1.0)), .16, .6, 4, (0, 0, 1)))
	c('bone', *[blade(H((x, -5.2 + .12 * abs(x), -.9))[0], H((x * 1.05, -5.4 + .12 * abs(x), -2.1 - .5 * (abs(x) > 1.2)))[0], .28, .8, root=.95, belly=.1) for x in (-1.5, -.75, .75, 1.5)])
	for s in (1, -1):
		c('fur', blade(H((s * 2.2, .9, 3.4))[0], H((s * (4.1 if s > 0 else 5.6), 1.2, 9.6 if s > 0 else 6.6))[0], 1.75, .45, (s * .5, 0, .3), (.8, 0, -.5 * s), .3, .8))
		c('leather', blade(H((s * 2.3, .3, 4.2))[0], H((s * (3.8 if s > 0 else 5.0), .5, 8.2 if s > 0 else 6.4))[0], .85, .3, (s * .4, 0, .2), (.8, 0, -.5 * s), .3, .8))
		c('fur', blade(H((s * .5, -2.6, 2.9))[0], H((s * 3.4, -1.0, 3.9))[0], .6, .7, (0, -.2, .3), (0, 0, 1), .4, .8))
		c('dark', *[blade(H((s * 3.0, .2, 1.6 - 1.5 * i))[0], H((s * 5.4, 1.4, .4 - 1.7 * i))[0], .9, .4, side=(0, 0, 1), root=.8, belly=.2) for i in range(3)])
	c('eye', hull(H((.8, -2.75, 2.2), (2.9, -1.7, 2.9), (2.7, -1.7, 1.9), (1.7, -2.4, 1.6), (1.8, -1, 2.2))))
	c('dark', hull(H((1.75, -2.55, 2.6), (2.05, -2.4, 2.6), (2.0, -2.4, 1.7), (1.7, -2.55, 1.8), (1.9, -1.6, 2.2))))
	c('eye', loft(H((-.8, -2.75, 2.0), (-1.9, -2.35, 1.8), (-2.9, -1.7, 2.3)), [.04, .16, .05], .7, 4, (0, 0, 1)))
	# Kettenhalsband, halber Stiefel
	for i in range(6):
		c('iron', block((1.4 + i * .75, -3.6 + i * .2, -.6 - .5 * math.sin(i * .6)), (.5 if i % 2 else .22, .22, .42), (0, 20, 0)))
	c('leather', loft([(6.2, -7.0, -5.0), (6.6, -7.0, -1.4)], [1.25, 1.6], .9, 7), hull([(6.2 + a, -7.4 + b, -5.4 + d) for a, b, d in ((-3.6, -.4, -.7), (-3.6, .4, -.7), (1.4, -1, -.8), (1.4, 1, -.8), (1.2, -.9, 1.0), (1.2, .9, 1.0), (-1.4, 0, .9), (-3.4, 0, .1))]))
	c('dark', *[blade((5.2 + .55 * i, -8.3, -1.2), (5.0 + .7 * i, -8.4, -2.6 - .5 * (i % 2)), .35, .5, root=1, belly=.1) for i in range(5)])
	return c


def irrlicht():
	c = Face('b48cff', 0, 6.2, 20)
	c.tones(iron='05060e 181e30 3c4860 8494ac', gold='1c0c10 8a4a10 f4b830 fff4b0', dark='05040c 0a0814 140e20 281c3c', sack='1c100c 4c3018 94683a d8ac68', rope='1c0c10 6a3a14 b87c34 f0c878')
	c.P.glow('violet', '3a1890', '7044e0', 'b49aff', 'f4ecff')
	c.P.glow('mint', '086878', '14a8c0', '60e4f0', 'dcffff')
	c.P.glow('core', 'b090f0', 'e0d0ff', 'ffffff', 'ffffff')
	def wisp(x, y, z, s, mat, lean, eyes=True, lamp=False):
		w = lambda a, b, d: V(x + a * s, y + b * s, z + d * s)
		# Flamme aus vielen Zungen um einen hellen Kern
		c(mat, blade(w(0, .8, -1.6), w(lean * 1.4, .8, 8.2), 2.7 * s, .7, (-lean * .8, 0, 0), belly=.32, root=.5))
		for q in (1, -1):
			c(mat, blade(w(q * 1.0, .4, -1.2), w(q * 3.1 + lean, .4, 5.6), 1.4 * s, .7, (q * .9, 0, -.2), belly=.35, root=.5), blade(w(q * 1.6, .1, -.6), w(q * 4.2 + lean * .7, .1, 2.6), .85 * s, .7, (q * .5, 0, -.6), belly=.35, root=.5))
		c('core', hull([w(math.cos(a) * 1.75, -1.0, .6 + math.sin(a) * 1.75) for a in np.linspace(0, TAU, 9)[:-1]] + [w(0, -1.7, .6), w(0, 1, .6), w(lean * .3, -.8, 3.3)]))
		if eyes:
			for q in (1, -1):
				c('dark', hull([w(q * .75 + a, -2.0, .9 + d) for a, d in ((.34, 0), (-.34, 0), (0, .62), (0, -.5))] + [w(q * .75, -1.2, .9)]))
			c('dark', hull([w(a, -2.0, -.35 + d) for a, d in ((.42, .1), (-.42, .1), (.2, -.42), (-.2, -.42), (0, .2))] + [w(0, -1.2, -.3)]))
	wisp(-8.0, 2.4, 9.6, .8, 'mint', -1.2)
	wisp(8.2, 2.6, 11.6, .72, 'violet', 1.2)
	wisp(9.4, 1.0, 2.6, .66, 'mint', 1.4)
	wisp(-9.6, 1.0, .8, .72, 'violet', -1.4)
	wisp(0, -1.0, 6.6, 1.55, 'violet', .5)
	# Das erste trägt Zylinder und Laternenstab, unten hängen die Beutel Gold
	T = lambda a, b, d: V(-.2 + a, -1.2 + b, 12.4 + d)
	c('dark', loft([T(-.2, 0, 0), T(-.2, 0, .5)], [3.0, 3.0], .7, 10), loft([T(-.2, 0, .5), T(-.5, 0, 3.8)], [1.75, 2.1], .8, 9))
	c('gold', loft([T(-.2, 0, .5), T(-.26, 0, 1.2)], [1.95, 1.95], .8, 9))
	for x, y, q, s in ((-3.6, -3.4, -1.4, 1.0), (3.2, -3.8, -2.0, 1.15), (0, -4.6, -3.4, 1.35), (-7.2, -1.6, -4.4, .9), (7.4, -1.2, -4.6, .95)):
		c('rope', loft([(x * .6, y + 1.4, q + 6.4), (x, y, q + 2.0 * s)], .14, 1, 4))
		c('sack', loft([(x, y, q - 1.9 * s), (x, y, q - .9 * s), (x, y, q + .6 * s), (x, y, q + 1.5 * s), (x, y, q + 2.3 * s)], [1.1 * s, 1.9 * s, 1.6 * s, .55 * s, 1.0 * s], .9, 7))
		c('gold', loft([(x, y, q + 1.35 * s), (x, y, q + 1.7 * s)], [.72 * s] * 2, .9, 7))
		c('gold', loft([(x, y - 1.75 * s, q - .4 * s), (x, y - 1.95 * s, q - .4 * s)], [.75 * s] * 2, 1, 8, (1, 0, 0)))
	c('gold', *[loft([(x, -5.6, q), (x + .1, -5.8, q + .05)], [.62, .62], 1, 8, (1, 0, 0)) for x, q in ((-3.4, -5.0), (4.2, -5.6), (2.2, -6.3), (-5.6, -6.0))])
	return c


def puppentheater():
	c = Face('ff6a78', 0, 4.4, 20)
	c.tones(red='1a0210 5c0820 c4182e ff5a4c', fold='12020c 3c0618 8c1226 d83c40', plank='12060e 40181a 8a3e20 d08a48', gold='1c0c10 8a4a10 f0b034 fff0a8', dark='030208 08060f 100c1c 201830', wood='2a1018 80482c d09058 ffd8a0', coat='020a10 07262e 11545a 2c9a90', hat='05050c 10111f 262a42 565e84', bone='241c34 7c6c78 d8c8ac fffbe4', green='04100c 1c3c20 4a7a34 98c858',
		glove='b8b4b0 f0ead8 ffffff ffffff', night='04040e 0a1230 16285c 2c4c94', string='6a5a50 b8a890 f0e4c8 ffffff')
	c.P.glow('moon', 'c89030', 'ffd870', 'fff0b0', 'fffbe0')
	c.P.glow('eye', '90041c', 'd80c2c', 'ff2c40', 'ff8070')
	# Bühne: dunkler Kasten, gemalte Nacht, Mond, Rahmen
	c('night', block((0, 5.0, 5.6), (9.6, .3, 9.0)))
	c('moon', loft([(5.2, 4.6, 11.0), (5.2, 4.4, 11.0)], [1.9, 1.9], 1, 12, (1, 0, 0)))
	c('hat', *[hull([(x, y, q) for y in (4.0, 4.3) for x, q in ((a - w, -1), (a + w, -1), (a + w, h), (a - w, h), (a, h + r))]) for a, w, h, r in ((-7, 1.5, 4.6, 2.6), (-4.2, 1.1, 6.6, 4.2), (3.4, 1.4, 3.6, 2.4), (7.4, 1.7, 5, 2.2))])
	c('plank', block((-10.6, 0, 3), (1.0, 1.4, 12)), block((10.6, 0, 3), (1.0, 1.4, 12)), block((0, -.4, -3.8), (12.4, 3.4, .8)), block((0, .4, -7.6), (11.4, 2.4, 3.6)))
	c('gold', loft([(-11.8, -3.8, -3.8), (11.8, -3.8, -3.8)], .28, 1, 4, (0, 0, 1)))
	for s in (1, -1):
		c('gold', loft([(s * 10.6, -1.5, -3), (s * 10.6, -1.5, 14.5)], .24, 1, 4))
		diamond(c, 'gold', s * 10.6, -.4, 15.6, 1.4)
		# Vorhang, seitlich gerafft
		for i in range(5):
			x = s * (9.4 - i * 1.25)
			c('red' if i % 2 else 'fold', loft([(x, -.9 - .2 * (i % 2), 13.2), (x + s * .35 * i, -1.0, 5.5), (s * 9.3 - s * .22 * i, -1.3, 2.4), (s * (9.4 - .75 * i), -.9, -3.2)], [.95, .9, .42, .8], .8, 5))
		c('gold', loft([(s * 7.6, -2.0, 2.6), (s * 10.4, -1.8, 2.3)], .4, .8, 4, (0, 0, 1)))
	# Schabracke mit Zacken und Schild
	c('red', *[blade((x, -1.7, 14.6), (x, -2.1, 9.8 + .5 * abs(x) * .3), 1.55, .35, root=1, belly=.35) for x in np.linspace(-9, 9, 8)])
	c('plank', block((0, -1.0, 15.0), (11.8, 1.6, .9)))
	c('gold', loft([(-11.6, -2.7, 14.4), (11.6, -2.7, 14.4)], .22, 1, 4, (0, 0, 1)), loft([(math.cos(a) * 2.4, -2.8, 15.8 + math.sin(a) * 1.9) for a in np.linspace(0, TAU, 13)], .3, .8, 4, (0, 1, 0)))
	c('dark', loft([(0, -2.4, 15.8), (0, -2.7, 15.8)], [2.3, 2.3], .8, 12, (1, 0, 0)))
	c('bone', hull([(x, -3.0, 15.8 + q) for x, q in ((.95, .5), (-.95, .5), (.6, 1.1), (-.6, 1.1), (.5, -.9), (-.5, -.9))] + [(0, -3.4, 15.9)]))
	c('dark', *[hull([(s * .42 + a, -3.45, 15.9 + d) for a, d in ((.26, 0), (-.26, 0), (0, .28), (0, -.28))] + [(s * .42, -3, 15.9)]) for s in (1, -1)])
	# Holz-Elias, von einem Wiedergänger am Kragen gepackt
	def doll(x, z, lean):
		return lambda a, b, d: V(x, -1.6, z) + euler(0, lean, 0) @ V(a, b, d)
	w = doll(-3.4, 2.4, -14)
	c('coat', hull([w(a, b, d) for a, b, d in ((1.6, -.8, 2.0), (-1.6, -.8, 2.0), (2.4, -.9, -3.4), (-2.4, -.9, -3.4), (1.6, .8, 2), (-1.6, .8, 2), (2.2, .8, -3.4), (-2.2, .8, -3.4))]))
	c('red', hull([w(a, b, d) for a, b, d in ((1.5, -1.0, 2.7), (-1.5, -1.0, 2.7), (1.7, -1.1, 1.5), (-1.7, -1.1, 1.5), (0, -1.6, 2), (0, .9, 2))]))
	c('wood', loft([w(0, 0, 2.6), w(0, 0, 3.4), w(0, 0, 5.4), w(0, 0, 6.0)], [1.2, 1.7, 1.6, 1.2], 1, 8), loft([w(0, -1.5, 4.3), w(.1, -2.7, 4.1)], [.3, .34], 1, 6))
	c('dark', *[hull([w(s * .7 + a, -1.72, 4.7 + d) for a, d in ((.2, .2), (-.2, -.2), (.2, -.2), (-.2, .2))] + [w(s * .7, -1.2, 4.7)]) for s in (1, -1)], loft([w(-.7, -1.6, 3.4), w(0, -1.75, 3.7), w(.7, -1.6, 3.4)], .12, 1, 4, (0, 0, 1)))
	c('hat', loft([w(0, 0, 5.7), w(0, 0, 6.0)], [3.2, 3.1], .8, 10), loft([w(0, 0, 6.0), w(0, 0, 8.0)], [1.7, 1.3], .9, 8))
	c('red', loft([w(0, 0, 6.0), w(0, 0, 6.6)], [1.85, 1.75], .9, 8), blade(w(1.2, -.4, 6.4), w(3.6, .4, 9.4), .7, .4))
	c('wood', loft([w(-1.7, -.4, 1.6), w(-3.6, -.8, 3.6), w(-4.4, -.8, 6.2)], [.6, .5, .6], 1, 6), loft([w(1.7, -.4, 1.6), w(3.0, -.8, .2), w(2.4, -1.6, -1.6)], [.6, .5, .6], 1, 6))
	w = doll(3.6, 2.0, 10)
	c('green', loft([w(0, 0, 2.6), w(0, 0, 3.6), w(0, 0, 5.8), w(0, 0, 6.8)], [1.3, 2.0, 1.9, 1.1], 1, 8))
	c('hat', hull([w(a, b, d) for a, b, d in ((1.7, -.8, 2.2), (-1.7, -.8, 2.2), (2.2, -.9, -3.4), (-2.2, -.9, -3.4), (1.7, .8, 2), (-1.7, .8, 2))]))
	c('eye', *[hull([w(s * .85 + a, -2.0, 5.0 + d) for a, d in ((.5, .3), (-.5, -.1), (.4, -.3), (-.3, .2))] + [w(s * .8, -1.2, 5)]) for s in (1, -1)])
	c('bone', *[blade(w(-1.0 + .5 * i, -1.95, 3.9), w(-1.0 + .5 * i, -2.1, 3.0 + .3 * (i % 2)), .26, .8, root=1, belly=.1) for i in range(5)])
	c('green', loft([w(-1.8, -.4, 1.6), w(-3.4, -1.4, 1.4), w(-5.0, -1.6, 1.8)], [.65, .55, .7], 1, 6), loft([w(1.8, -.4, 1.6), w(3.6, -.8, 3.4), w(3.8, -1.2, 6.0)], [.65, .55, .7], 1, 6), *[blade(w(3.8 + .4 * i, -1.2, 6.0), w(3.6 + .9 * i, -1.6, 7.8), .3, .8) for i in (-1, 0, 1)])
	# Fäden
	for x, q in ((-3.4, 9.6), (-7.4, 8.4), (3.4, 8.6), (7.6, 7.6)):
		c('string', loft([(x, -1.8, q), (x * .97, -1.4, 14.4)], .07, 1, 4))
	# Hand des Spielers, die am Kasten vorbeilugt
	c('glove', loft([(9.4, -4.6, -5.4), (8.4, -4.8, -3.6)], [1.3, 1.5], .8, 6), *[loft([(7.4 + .75 * i, -4.9, -3.0), (7.2 + .8 * i, -5.0, -1.6), (7.3 + .8 * i, -4.6, -.4)], [.42, .42, .3], 1, 5) for i in range(4)])
	c('hat', loft([(10.6, -4.2, -8), (9.6, -4.5, -5.6)], [1.9, 1.7], 1, 6))
	c('gold', loft([(9.7, -4.5, -5.8), (9.5, -4.6, -5.2)], [1.8, 1.75], 1, 6))
	return c


def marta():
	c = Face('7fe0a0', 14, 7.6)
	c.tones(shawl='04100e 0c3028 1c6450 54b088', dress='0a0818 241a3c 4c3868 8a70a8', apron='2a2440 7c7690 d4ccd0 fffaf0', skin='1c0c14 6a3a36 c88060 f8c49c', hair='1a080a 4c1c14 98442a e08a50', scarf='22030c 6e0c1c c83038 ff7c5c', gold='1c0c10 8a4a10 f0b034 fff0a8', dark='05040c 0a0814 140e20 281c3c', white='b8b4b0 f4ece0 ffffff ffffff', leather='12060a 3a1a14 7a4226 b87844', cork='2a1810 6a4428 b88454 f0c890', lip='4c1018 8c2430 c84848 e87868')
	c.P.glow('vial', '0a7040', '18b868', '70f0a0', 'e0ffe8')
	c.P.glow('amber', 'a04c08', 'e88418', 'ffc050', 'fff0b8')
	c.P.glow('glass', '3a7088', '7ab8c8', 'c8f0f4', 'ffffff')
	c('dress', loft([(0, .3, -8), (0, .2, 0), (0, .2, 5.0), (0, .2, 6.6)], [6.0, 4.2, 4.6, 2.2], .62, 8))
	c('apron', hull([(x * s, y, q) for s in (1, -1) for x, y, q in ((2.6, -2.7, 3.8), (3.0, -3.0, -1), (4.6, -3.6, -8), (0, -3.7, 3.4), (0, -4.4, -8), (2.2, -1, 3))]))
	c('leather', loft([(-4.4, -2.4, -1.6), (0, -4.0, -2.0), (4.4, -2.4, -1.6)], [.55] * 3, .5, 4, (0, 0, 1)))
	c('gold', block((0, -4.4, -2.0), (.75, .3, .75), (0, 45, 0)))
	# Schultertuch, vorn verknotet, mit Fransen
	for s in (1, -1):
		c('shawl', hull([(s * 1.0, -1.8, 7.6), (s * 4.6, -1.4, 6.6), (s * 6.6, -.4, 4.6), (s * 5.4, -2.6, 2.0), (s * .5, -3.9, 2.4), (s * 1.4, 1.8, 7.4), (s * 5.4, 1.6, 5.8), (s * 1.6, -3.0, 5.6)]))
		c('shawl', *[blade((s * (1.6 + .9 * i), -3.7 + .2 * i, 2.6 + .1 * i), (s * (1.7 + 1.0 * i), -4.0 + .2 * i, .6 + .4 * (i % 2)), .5, .5, root=.9, belly=.2) for i in range(5)])
		c('dress', loft([(s * 5.2, .1, 4.8), (s * 7.2, -.6, .6), (s * 6.4, -3.4, -2.2)], [1.6, 1.6, 1.3], 1, 6))
	c('shawl', hull([(a, -4.2 + b, 2.6 + d) for a, b, d in ((.9, 0, 0), (-.9, 0, 0), (0, 0, .8), (0, 0, -.8), (0, -.7, 0), (0, .5, 0))]), blade((-.4, -4.3, 2.4), (-1.6, -4.7, -1.0), .7, .4), blade((.4, -4.3, 2.4), (1.4, -4.7, -.4), .65, .4))
	z = 9.4
	c('skin', loft([(0, .2, 6), (0, 0, z + .6)], [1.35, 1.15], 1, 6))
	H, HS = face(c, 'skin', z, 1.02)
	c('lip', hull(H((-.8, -2.32, .62), (.85, -2.3, .82), (.2, -2.62, .82), (-.2, -2.62, .8), (.1, -2.55, .38), (0, -2, .6))))
	for s in (1, -1):
		q = lambda *p: hull(H(*[(s * x, y, v) for x, y, v in p]))
		c('white', q((.45, -2.6, 2.4), (1.6, -2.05, 2.7), (1.5, -2.05, 2.0), (.8, -2.5, 1.95), (1, -1.7, 2.3)))
		c('dark', q((.82, -2.66, 2.62), (1.28, -2.4, 2.66), (1.22, -2.4, 2.0), (.86, -2.6, 2.0), (1.05, -1.9, 2.3)))
		c('hair', blade(H((s * .3, -2.75, 3.15 - .12 * s))[0], H((s * 1.95, -1.9, 3.35 + .25 * s))[0], .24, .7, (0, 0, .25), (0, 0, 1), .4, .8))
		# runde Brille, tief auf der Nase
		o = H((s * 1.02, -2.95, 1.85))[0]
		c('gold', loft([o + V(math.cos(a) * 1.05, .42 * abs(math.cos(a)) if s * math.cos(a) > 0 else 0, math.sin(a) * 1.0) for a in np.linspace(0, TAU, 15)], .13, 1, 4, (0, 1, 0)))
		c('hair', blade((s * .5, -2.2, z + 4.8), (s * 2.7, -1.9, z + .2), .95, .5, (s * 1.1, -.2, .7), belly=.4, root=.7), blade((s * 1.9, -.8, z + 3.2), (s * 3.1, -1.6, z - 2.4), .6, .5, (s * .5, 0, 0)))
	c('hair', hull(HS((1.9, -1.0, 4.0), (2.2, .8, 3.4), (1.2, 2.0, 2.6), (1.0, -1.8, 5.0), (.9, 1.2, 5.2))))
	# Kopftuch mit Punkten und Zipfeln, Mörserstößel im Dutt
	c('scarf', hull(HS((2.2, -.9, 4.2), (2.5, 1.0, 3.2), (1.4, 2.6, 2.4), (1.5, -1.9, 5.1), (1.6, .4, 6.6), (.7, 2.4, 6.0), (.6, -1.4, 6.3))))
	c('scarf', loft(H((-2.3, -.9, 4.0), (-1.3, -2.2, 4.8), (0, -2.6, 5.05), (1.3, -2.2, 4.8), (2.3, -.9, 4.0)), [.3, .55, .6, .55, .3], .6, 4, (0, 0, 1)))
	c('scarf', blade(H((2.0, 1.0, 4.2))[0], H((5.6, 1.4, 5.6))[0], .9, .4, (0, 0, .5), (0, 0, 1)), blade(H((2.0, 1.0, 3.8))[0], H((5.2, 1.4, 2.6))[0], .9, .4, (0, 0, .4), (0, 0, 1)))
	c('hair', hull(H(*[(.2 + a * 1.7, 1.4 + b * 1.5, 7.2 + d * 1.5) for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0), (.7, -.6, .6), (-.7, -.6, .6), (.7, -.6, -.6), (-.7, -.6, -.6), (0, 1, 0))])))
	c('gold', loft(H((-3.0, .6, 9.0), (0, .4, 7.4), (3.0, .6, 5.8)), [.42, .2, .16], 1, 6, (0, 0, 1)))
	# Linke Hand hält das leuchtende Fläschchen hoch, rechte die Keule von einem Mörserstößel
	h = V(-5.8, -5.0, 4.4)
	c('dress', loft([(-6.6, -3.0, -2.0), h + V(-.5, .6, -2.4)], [1.4, 1.1], 1, 6))
	c('skin', loft([h + V(-.4, .5, -2.4), h + V(-.1, .2, -.4)], [.75, 1.0], .8, 6), *[loft([h + V(-1.0 + .55 * i, -.4, .0), h + V(-1.0 + .55 * i, -1.0, .8), h + V(-.7 + .5 * i, -1.2, 1.3)], [.36, .36, .26], 1, 5) for i in range(4)])
	c('vial', loft([h + V(0, -.4, .4), h + V(0, -.4, 1.2), h + V(0, -.4, 3.4), h + V(0, -.4, 4.4), h + V(0, -.4, 5.6)], [.9, 1.6, 1.5, .5, .5], 1, 8))
	c('cork', loft([h + V(0, -.4, 5.5), h + V(0, -.4, 6.4)], [.62, .7], 1, 7))
	c('white', block(tuple(h + V(0, -2.0, 2.2)), (.95, .12, .7), (0, 6, 0)))
	k = V(5.8, -4.6, -1.8)
	c('skin', loft([k + V(.4, .8, -.6), k], [.8, 1.05], .8, 6), *[loft([k + V(-.6, -.8, -.7 + .55 * i), k + V(.3, -1.3, -.7 + .55 * i), k + V(1.0, -.9, -.6 + .55 * i)], [.34, .38, .28], 1, 5) for i in range(4)])
	c('gold', loft([k + V(.2, -.4, -2.6), k + V(-.2, -.4, 2.6), k + V(-.5, -.4, 6.2)], [.35, .4, .5], 1, 7), loft([k + V(-.45, -.4, 5.6), k + V(-.6, -.4, 7.4), k + V(-.65, -.4, 8.2)], [.7, 1.25, .9], 1, 8))
	# Gurt mit Arzneien
	for x, m, l in ((-3.4, 'amber', 1.0), (-1.7, 'vial', .8), (1.8, 'amber', .85), (3.5, 'vial', 1.0)):
		y = -3.4 - .5 * (3.6 - abs(x)) * .5
		c(m, loft([(x, y - .5, -4.8), (x, y - .5, -4.8 + 1.7 * l), (x, y - .5, -4.8 + 2.3 * l)], [.62, .6, .25], 1, 7))
		c('cork', loft([(x, y - .5, -4.9 + 2.3 * l), (x, y - .5, -4.3 + 2.3 * l)], [.3, .34], 1, 6))
	return c


def kegler():
	c = Face('70f0b0', 10, 6.8, 20.5)
	c.tones(bone='241c34 7c6c78 d8c8ac fffbe4', old='1c1a30 5c5870 a8a090 e4dcc0', void='030208 060410 0c0818 181028', robe='0a0810 201824 46343c 806468', stripe='22030c 5c1018 a83030 e87050', gold='1c0c10 8a4a10 f4b830 fff4b0', leather='12060a 3a1a14 7a4226 b87844', cap='04100c 0e3428 1e6a48 58b070')
	c.P.glow('ghost', '087050', '10c078', '48f0a8', 'b0ffd8')
	# Hemd mit Weste, Hosenträger, aufgekrempelte Ärmel, darin nur Knochen
	c('old', loft([(0, .4, -8), (0, .4, 0), (0, .3, 5.2), (0, .3, 6.4)], [4.8, 4.8, 5.4, 2.2], .58, 8))
	c('stripe', *[loft([(x, -2.5 + .1 * abs(x), 6.0 - .25 * abs(x)), (x * .95, -2.95 + .12 * abs(x), 0), (x * .95, -2.95 + .12 * abs(x), -8)], [.26] * 3, .6, 4) for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)])
	for s in (1, -1):
		c('robe', hull([(s * 1.8, -2.4, 6.6), (s * 5.2, -1.2, 6.0), (s * 5.6, -.8, -8), (s * 2.6, -3.5, -8), (s * 1.5, -3.6, 0), (s * 5.0, 2, 5), (s * 5.0, 2, -8)]))
		c('gold', *[stud(s * 2.1, -3.75, q) for q in (2.2, -1.2, -4.6)])
		c('old', loft([(s * 4.8, .3, 5.4), (s * 7.4, 0, 3.0), (s * 7.6, -1.4, .6)], [1.8, 1.8, 1.5], 1, 6))
	# Schädel, schief grinsend, mit Schirmmütze
	z = 9.0
	Q = euler(0, -6, 0)
	w = lambda a, b, d: V(0, -.6, z) + Q @ (V(a, b, d) * 2.55)
	W = lambda *p: [w(*q) for q in p] + [w(-a, b, d) for a, b, d in p]
	c('bone', loft([(0, .3, 5.4), (0, 0, z - .2)], [.8, .7], 1, 6))
	c('bone', hull(W((1.0, -.5, 2.0), (1.15, .2, 1.6), (.75, -1.1, 1.75), (1.05, -.75, 1.1), (.85, -.95, .75), (.5, -1.15, .3), (.6, .4, .4), (0, -1.2, 1.9), (0, 0, 2.6))))
	c('bone', hull(W((.8, -.3, .15), (.72, -.95, -.1), (.42, -1.18, -.62), (.7, -.3, -.4), (.3, -1.1, -.02), (0, -.3, -.5))))
	c('void', hull(W((.62, -1.05, .3), (.62, -.95, -.02), (0, -1.24, .3), (0, -1.24, -.06), (.3, -.6, .2))))
	c('bone', *[block(tuple(w(i * .23, -1.22 + .05 * abs(i), .3 - .36 * j)), (.24, .15, .28), (0, -6, 0)) for i in (-2, -1, 0, 1, 2) for j in (0, 1) if (i, j) != (1, 0)])
	c('void', hull([w(0, -1.32, .98), w(.17, -1.25, .6), w(-.17, -1.25, .6), w(0, -.9, .7)]))
	for s in (1, -1):
		c('void', hull([w(s * a, b, d) for a, b, d in ((.14, -1.24, 1.2), (.85, -1.0, 1.5), (.9, -.95, .95), (.4, -1.2, .82), (.5, -.8, 1.2))]))
		c('ghost', hull([w(s * a, b, d) for a, b, d in ((.36, -1.28, 1.14), (.7, -1.12, 1.24), (.7, -1.1, 1.0), (.44, -1.24, .96), (.5, -.8, 1.1))]))
	c('cap', hull(W((1.3, -.4, 1.95), (1.35, .6, 1.8), (.9, -1.2, 2.0), (1.5, -.2, 2.6), (1.4, .8, 2.7), (.8, -1.2, 2.8), (.5, .3, 3.3), (0, 1.3, 2.4))))
	c('leather', hull(W((1.0, -1.1, 1.98), (.9, -1.9, 1.75), (.4, -2.25, 1.7), (1.0, -1.0, 2.12), (.4, -2.2, 1.82))))
	c('gold', loft([w(math.sin(a) * 1.36, -.1 - math.cos(a) * 1.22, 2.02) for a in np.linspace(-1.9, 1.9, 13)], .22, .7, 4, (0, 0, 1)))
	# In der Rechten der Schwager: ein Schädel als Kugel, mit Beule und entsetztem Blick
	b = V(-6.6, -5.0, 2.6)
	c('bone', loft([(-7.6, -1.4, .8), b + V(-.4, 1.2, -2.6)], [.55, .6], 1, 6), loft([(-7.2, -1.2, .8), b + V(.2, 1.2, -2.6)], [.4, .42], 1, 6))
	c('bone', *[loft([b + V(-1.6 + 1.0 * i, .4, -3.0), b + V(-2.2 + 1.45 * i, -1.6, -2.6), b + V(-2.0 + 1.35 * i, -2.7, -1.0)], [.4, .42, .22], 1, 5) for i in range(4)])
	u = lambda a, q, d: b + euler(0, 14, 8) @ (V(a, q, d) * 2.0)
	c('old', hull([u(math.cos(a) * math.cos(e) * 1.45, -math.sin(a) * math.cos(e) * 1.45, .4 + math.sin(e) * 1.45) for a in np.linspace(0, TAU, 11)[:-1] for e in (-.9, -.35, .3, .9)]))
	for s in (1, -1):
		c('void', loft([u(s * .56, -1.25, .75), u(s * .56, -1.5, .75)], [1.0, .9], 1.1, 8, (1, 0, 0)))
		c('ghost', loft([u(s * .56, -1.5, .75), u(s * .56, -1.56, .75)], [.4, .36], 1, 7, (1, 0, 0)))
	c('void', hull([u(0, -1.55, .35), u(.14, -1.5, .1), u(-.14, -1.5, .1), u(0, -1, .2)]), loft([u(0, -1.2, -.4), u(0, -1.46, -.4)], [.85, .75], 1.0, 8, (1, 0, 0)))
	c('stripe', block(tuple(u(.75, -.85, 1.55)), (.9, .2, .34), (0, 50, 20)), block(tuple(u(.75, -.9, 1.55)), (.9, .2, .34), (0, -40, 20)))
	# Links lehnt der König der Kegel
	x, y = 8.2, -3.6
	c('bone', loft([(x, y, -8), (x, y, -4.6), (x, y, -1.4), (x, y, 1.2), (x, y, 2.4), (x, y, 3.8), (x, y, 4.8)], [1.3, 2.3, 1.9, .85, 1.0, 1.35, .7], 1, 9))
	c('stripe', loft([(x, y, .3), (x, y, 1.2)], [1.22, 1.05], 1, 9))
	c('gold', *[blade((x + math.cos(a) * 1.2, y + math.sin(a) * 1.2, 4.2), (x + math.cos(a) * 1.7, y + math.sin(a) * 1.7, 6.6), .5, .6, side=(-math.sin(a), math.cos(a), 0), root=1, belly=.1) for a in np.linspace(0, TAU, 8)[:-1]], loft([(x, y, 3.9), (x, y, 4.6)], [1.5, 1.5], 1, 9))
	c('bone', loft([(7.6, -1.6, .4), (x - .4, y - .4, -1.0)], [.6, .7], 1, 6), *[loft([(x - 1.6, y - .8, -.6 - .7 * i), (x - .2, y - 2.3, -.5 - .7 * i), (x + 1.2, y - 1.9, -.6 - .7 * i)], [.36, .38, .24], 1, 5) for i in range(3)])
	return c


def spiegel():
	"""Elias aus der letzten Nacht hinter gesprungenem Glas."""
	im = elias().image().astype(np.float32)[:, ::-1]
	h, w = im.shape[:2]
	# kleiner, kalt eingefärbt, auf dunklem Glas
	k = .80
	small = ink.cv2.resize(im, None, fx=k, fy=k, interpolation=ink.cv2.INTER_AREA)
	page = np.zeros_like(im)
	y0, x0 = 165, int(w * (1 - k) / 2) + 6
	n = min(h - y0, small.shape[0])
	page[y0:y0 + n, x0:x0 + small.shape[1]] = small[:n]
	grey = page[..., :3] @ np.array([.3, .55, .15], np.float32)
	tone = np.stack([np.interp(grey, (0, 60, 130, 255), q) for q in ((6, 44, 130, 240), (12, 78, 184, 250), (34, 146, 240, 255))], -1)
	page[..., :3] = page[..., :3] * .28 + tone * .72
	yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
	cx, cy, rx, ry = w / 2, h * .5, w * .35, h * .405
	d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
	glass = np.zeros_like(im)
	glow = np.clip(1 - d, 0, 1)[..., None]
	glass[..., :3] = np.array([10, 16, 44]) + glow * np.array([26, 60, 110])
	# Lichtbahnen im Glas
	band = ((xx * .8 + yy) % 520 < 70) | ((xx * .8 + yy) % 520 > 495)
	glass[band, :3] += np.array([14, 26, 44])
	a = page[..., 3:] / 255
	glass[..., :3] = glass[..., :3] * (1 - a) + page[..., :3] * a
	glass[band, :3] = glass[band, :3] * .9 + np.array([22, 28, 34])
	glass[..., 3] = 255 * np.clip((1.0 - d) * 90, 0, 1)
	out = glass.clip(0, 255).astype(np.uint8).copy()
	# Sprünge
	r = np.random.default_rng(12)
	hub = np.array([w * .69, h * .27])
	for t in np.linspace(0, TAU, 8)[:-1]:
		p = hub.copy()
		t += r.uniform(-.3, .3)
		for step in range(4):
			q = p + np.array([math.cos(t), math.sin(t)]) * r.uniform(50, 120)
			t += r.uniform(-.35, .35)
			if ((q[0] - cx) / rx) ** 2 + ((q[1] - cy) / ry) ** 2 > .98:
				break
			for col, wide, o in (((6, 8, 24, 255), 9 - step, 0), ((206, 236, 255, 255), 4 if step < 2 else 3, -2)):
				ink.cv2.line(out, tuple(int(v + o) for v in p), tuple(int(v + o) for v in q), col, wide, ink.cv2.LINE_AA)
			p = q
	# Rahmen: geschnitztes Oval mit Rabenfedern und Sanduhr
	c = Face('8fb8ff', 0, 7.2, 21)
	c.tones(gold='1c0c10 6a3c14 c88c30 ffe49c', dark='05050c 10111f 262a42 565e84', silver='14182c 3c4868 8c9cc0 e8f4ff')
	c.P.glow('sand', '2050b0', '5090f0', 'a8d0ff', 'f0faff')
	X, Z = rx / 42, ry / 42 / forge.UP
	ring = lambda a, k=1.0: V(math.cos(a) * X * k, 0, 7.2 + math.sin(a) * Z * k)
	A = np.linspace(0, TAU, 41)
	c('gold', loft([ring(t, 1.03) for t in A], .85, .8, 5, (0, 1, 0)))
	c('dark', loft([ring(t, .965) + V(0, -.5, 0) for t in A], .28, 1, 4, (0, 1, 0)))
	for i in range(26):
		t = TAU * (i + .5) / 26
		if abs(math.cos(t)) < .28:
			continue
		p, q = ring(t, 1.06), ring(t + .1 * (1 if math.sin(t) > 0 else -1) * (1 if math.cos(t) > 0 else -1), 1.24 if i % 2 else 1.17)
		c('dark' if i % 2 else 'silver', blade(p, q, 1.0, .4, side=(-math.sin(t), 0, math.cos(t))))
	for s, top in ((1, True), (-1, True), (1, False), (-1, False)):
		q = Z * (1 if top else -1)
		c('gold', blade((s * .6, -.6, 7.2 + q * 1.02), (s * 4.6, -.6, 7.2 + q * .985), 1.0, .5, (0, 0, .7 if top else -.7), (0, 0, 1)))
	o = 7.2 + Z * 1.02
	c('silver', block((0, -.9, o + 1.7), (1.9, .8, .3)), block((0, -.9, o - 1.5), (1.9, .8, .3)))
	c('sand', hull([(1.4, -1, o + 1.4), (-1.4, -1, o + 1.4), (0, -1, o - .1), (0, -1.8, o + 1.2)]), hull([(1.4, -1, o - 1.2), (-1.4, -1, o - 1.2), (0, -1, o + .2), (0, -1.8, o - 1)]))
	top = c.image().astype(np.float32)
	al = top[..., 3:] / 255
	base = out.astype(np.float32)
	keep = np.maximum(base[..., 3:], top[..., 3:])
	rgb = np.where(base[..., 3:] > 0, base[..., :3] * (1 - al) + top[..., :3] * al, top[..., :3])
	return np.concatenate([rgb, keep], -1).clip(0, 255).astype(np.uint8)


def faehrmann():
	c = Face('50e0c8', -14, 8.0, 20)
	c.tones(coat='030a0e 0a2228 1c4850 4c9094', hood='02070a 06161c 123038 2c6068', void='020206 040409 07070f 0c0c18', bone='1a2438 566c80 a8c0c0 e8fcf4', rope='1c0c10 6a3a14 b87c34 f0c878', wood='0a0410 2c1018 5c2c1c 986038', iron='05060e 181e30 3c4860 8494ac', weed='04100c 0c3020 1e6844 60b878', gold='1c0c10 8a4a10 f4b830 fff4b0')
	c.P.glow('eye', '0a7068', '18c0a8', '70ffe0', 'e8fff8')
	c.P.glow('lamp', '0a7068', '20c8a8', '90ffdc', 'f0fff8')
	z = 9.6
	# Ölmantel, schwer und tropfend
	c('coat', loft([(0, .4, -8), (0, .3, 0), (0, .2, 5.0), (0, .4, 7.4)], [7.4, 6.4, 6.0, 3.0], .62, 8))
	for i in range(7):
		x = -4.5 + 1.5 * i
		c('hood' if i % 2 else 'coat', loft([(x * .6, -2.6, 5.4 - abs(x) * .2), (x * .9, -3.5, 0), (x * 1.25, -4.4 + .1 * abs(x), -8)], [.35, .75, 1.05], .7, 4, turn=.25))
	for s in (1, -1):
		c('coat', hull([(s * 1.0, -2.6, 8.0), (s * 5.8, -1.4, 6.8), (s * 8.0, 0, 4.0), (s * 6.0, -3.0, 2.6), (s * .4, -3.9, 3.6), (s * 5, 2, 6.6), (s * 1, 2, 8)]))
		c('weed', *[blade((s * (2.2 + 1.3 * i), -3.6 + .35 * i, 4.6 - .1 * i), (s * (2.5 + 1.4 * i), -4.0 + .3 * i, .2 + 1.3 * (i % 2)), .5, .4, (s * .4, 0, 0), root=.8, belly=.25) for i in range(4)])
	c('gold', loft([(0, -4.0, 4.6), (0, -4.4, 4.6)], [1.1, 1.0], 1, 8, (1, 0, 0)))
	# Kopf: langes Knochengesicht unter breitem Südwester
	c('void', hull([(2.6, -1.0, z + 4.6), (-2.6, -1.0, z + 4.6), (2.7, 0, z - .6), (-2.7, 0, z - .6), (0, 2.6, z + 3), (0, 1.6, z - 2), (0, -.8, z - 1.6)]))
	c('bone', hull([(x * s, y, z + q) for s in (1, -1) for x, y, q in ((1.7, -1.6, 4.2), (1.95, -1.5, 2.6), (1.3, -2.4, 1.2), (.8, -2.7, -2.0), (.5, -2.9, 3.8), (.45, -2.6, -2.6), (1.0, -1.4, -1.6))]))
	c('bone', hull([(.35, -2.9, z + 3.2), (-.35, -2.9, z + 3.2), (0, -3.9, z + 1.0), (.5, -2.8, z + .8), (-.5, -2.8, z + .8)]))
	c('void', loft([(-1.0, -2.6, z - .9), (0, -2.98, z - .7), (1.0, -2.6, z - .9)], [.05, .2, .05], .8, 4, (0, 0, 1)))
	for s in (1, -1):
		c('void', hull([(s * x, y, z + q) for x, y, q in ((.4, -2.95, 2.9), (1.8, -2.1, 3.3), (1.75, -2.0, 2.0), (.8, -2.75, 1.8), (1, -1.6, 2.5))]))
		c('eye', hull([(s * x, y, z + q) for x, y, q in ((.75, -2.95, 2.55), (1.4, -2.55, 2.75), (1.3, -2.55, 2.2), (.85, -2.85, 2.15), (1, -1.8, 2.4))]))
	c('weed', *[blade((x, -2.4 + .15 * abs(x), z - 1.6 + .25 * abs(x)), (x * 1.5 + .3, -4.0, z - 7.2 + .7 * abs(x) + .8 * (i % 2)), .62, .4, (0, -.4, 0), root=.8, belly=.25) for i, x in enumerate((-1.9, -1.2, -.5, .3, 1.0, 1.7))])
	T = euler(-10, 4, 0)
	w = lambda x, y, q: V(0, .1, z + 4.2) + T @ V(x, y, q)
	def brim(u, v):
		a = TAU * u
		x, y = math.cos(a), math.sin(a)
		return w(x * (2.4 + 3.6 * v), y * (2.4 + 2.9 * v), -.4 * v * v * (1 + 1.6 * max(0, y)) - .5 * abs(x) ** 3 * v)
	c.cloth('hood', brim, 28, 4, 'void')
	c('coat', loft([brim(q, 1) for q in np.linspace(0, 1, 29)], .28, .8, 4, (0, 0, 1)))
	c('hood', loft([w(0, 0, 0), w(0, .1, 1.8), w(.1, .4, 3.2), w(.2, .8, 3.9)], [2.6, 2.4, 1.7, .6], 1, 9))
	c('rope', loft([w(math.cos(a) * 2.75, math.sin(a) * 2.75, .35) for a in np.linspace(0, TAU, 17)], .3, 1, 5, (0, 0, 1)))
	c('coat', *[blade(w(x, -4.9, -.6), w(x + .1, -5.0, -2.4 - .6 * (i % 2)), .3, .8, root=.9, belly=.15) for i, x in enumerate((-2.4, .4, 2.9))])
	# Ruderstange links, daran die Laterne
	c('wood', loft([(-8.6, -4.0, -8), (-9.0, -4.0, 20.0)], [.55, .5], 1, 6))
	c('rope', *[loft([(-8.9, -4.0, q), (-8.9, -4.0, q + .5)], [.75, .75], 1, 7) for q in (12.6, 13.2, 13.8)])
	h = V(-8.7, -4.4, 3.4)
	c('coat', loft([(-6.8, -.8, 3.2), (-8.6, -2.8, -.6), h + V(.4, .6, -1.6)], [2.0, 2.0, 1.4], 1, 6))
	c('bone', loft([h + V(.6, .6, -1.4), h + V(.5, .1, 0)], [.7, .9], 1, 6), *[loft([h + V(.8, -.4, -.8 + .7 * i), h + V(-.3, -1.1, -.7 + .7 * i), h + V(-1.2, -.3, -.6 + .7 * i)], [.34, .38, .26], 1, 5) for i in range(4)])
	c('iron', loft([(-9.0, -4.4, 16.6), (-10.6, -4.8, 17.4), (-11.0, -4.8, 16.2)], .18, 1, 4, (0, 1, 0)), loft([(-11.0, -4.8, 15.4), (-11.0, -4.8, 16.3)], [1.4, .4], 1, 6), loft([(-11.0, -4.8, 11.5), (-11.0, -4.8, 12.0)], [1.2, 1.3], 1, 6))
	c('lamp', loft([(-11.0, -4.8, 12.0), (-11.0, -4.8, 15.4)], [.9, 1.05], 1, 6))
	c('iron', *[loft([(-11 + math.cos(a) * 1.05, -4.8 + math.sin(a) * 1.05, 12.0), (-11 + math.cos(a) * 1.2, -4.8 + math.sin(a) * 1.2, 15.4)], .12, 1, 4) for a in np.linspace(0, TAU, 7)[:-1]])
	# Rechts die offene Hand mit drei feuchten Münzen
	k = V(6.4, -6.0, 1.0)
	c('coat', loft([(6.8, -.4, 3.4), (8.8, -2.6, -.8), k + V(1.2, 1.2, -.8)], [2.0, 2.0, 1.5], 1, 6))
	c('bone', loft([k + V(1.2, 1.0, -.6), k + V(-.4, -.4, 0)], [.8, 1.3], .5, 6, (0, 1, 0)), *[loft([k + V(-.8, -1.2 + .62 * i, .1), k + V(-2.4, -1.5 + .62 * i, .2), k + V(-3.2, -1.4 + .6 * i, 1.2)], [.36, .36, .2], 1, 5) for i in range(4)])
	c('gold', *[loft([k + V(a, -.7, q), k + V(a, -.7, q + .4)], [1.0, 1.0], .9, 9) for a, q in ((-.4, .6), (-.6, 1.05), (.1, 1.5))])
	return c


def tasse():
	c = Face('70d8ff', 0, 3.4, 20)
	c.tones(china='1c2448 6c80a8 d0dcec ffffff', blue='0a1440 1c3488 3c68d0 90b8ff', gold='1c0c10 8a4a10 f4b830 fff4b0', stone='05101a 123040 2c5868 6ca0a8', wet='040c14 0c2430 1c4450 488890', dark='030610 081020 102038 284060', weed='04100c 0c3020 1e6844 60b878')
	c.P.glow('deep', '08204c', '10407c', '2070b8', '58b0f0')
	c.P.glow('soul', '1868a0', '40b0e8', 'a0e8ff', 'f4ffff')
	c.P.glow('eye', '60c8f0', 'b8f0ff', 'ffffff', 'ffffff')
	# Nasse Steinplatten
	c('stone', *[block((x, y, -6.4 + .1 * ((i * 7) % 3)), (4.0, 2.4, 1.6), (0, 0, 0), cut=.1) for i, (x, y) in enumerate(((-8.4, -2, ), (0, -2.4), (8.4, -2), (-4.4, 2.6), (4.2, 2.6), (12, 2.6), (-12, 2.6)))])
	c('wet', *[block((x, -5.0, -8.6), (5.0, .6, 1.6)) for x in (-10.4, 0, 10.4)])
	# Umgedrehte Tasse: Rand unten, Fuß oben, vorn einen Spalt angehoben
	T = euler(-5, -7, 0)
	w = lambda a, b, d: V(0, .4, -3.9) + T @ V(a, b, d)
	prof = ((7.4, .3), (7.0, 1.2), (6.7, 4.0), (6.1, 7.4), (4.9, 10.2), (3.4, 11.6))
	c('dark', loft([w(0, 0, -.2), w(0, 0, .4)], [6.6, 6.8], .82, 16))
	c('china', loft([w(0, 0, q) for r, q in prof], [r for r, q in prof], .82, 16), loft([w(0, 0, 11.4), w(0, 0, 12.6)], [2.8, 3.1], .82, 12))
	c('gold', loft([w(math.cos(a) * 7.45, math.sin(a) * 7.45 * .82, .45) for a in np.linspace(0, TAU, 29)], .34, .9, 5, (0, 0, 1)), loft([w(math.cos(a) * 3.1, math.sin(a) * 3.1 * .82, 12.5) for a in np.linspace(0, TAU, 21)], .22, .9, 4, (0, 0, 1)))
	# Henkel
	c('china', loft([w(6.0, 0, 7.6), w(8.8, -.4, 8.4), w(10.4, -.4, 6.4), w(9.8, -.4, 3.8), w(6.8, 0, 2.8)], [.8, .75, .8, .75, .7], .8, 6, (0, 1, 0)))
	# Zwiebelmuster: Wellen und eine Nummer auf dem Anhänger
	at = lambda a, q, o=.12: w(math.sin(a) * (np.interp(q, [d for r, d in prof], [r for r, d in prof]) + o), -math.cos(a) * .82 * (np.interp(q, [d for r, d in prof], [r for r, d in prof]) + o), q)
	for lo, hi, n in ((2.0, 2.7, 26), (8.6, 9.1, 20)):
		c('blue', loft([at(a, lo + (hi - lo) * (i % 2)) for i, a in enumerate(np.linspace(-1.45, 1.45, n))], .17, .6, 4, (0, 0, 1)))
	for a0 in (-1.15, 1.15):
		c('blue', *[blade(at(a0, 5.4), at(a0 + .3 * math.cos(t), 5.4 + 1.7 * math.sin(t)), .42, .3, side=tuple(at(a0 + .1 * math.sin(t), 5.4 - .5 * math.cos(t)) - at(a0, 5.4))) for t in np.linspace(0, TAU, 7)[:-1]])
	# Beschlagen von innen: zwei Augen und eine Hand scheinen durch das Porzellan
	for s in (1, -1):
		c('deep', hull([at(s * .24 + a, 6.2 + d, .2) for a, d in ((.17, .2), (-.17, .2), (.11, 1.4), (-.11, 1.4), (.1, -1.0), (-.1, -1.0))] + [at(s * .24, 6.2, -.4)]))
		c('eye', hull([at(s * .24 + a, 6.3 + d, .45) for a, d in ((.09, .1), (-.09, .1), (.05, .75), (-.05, .75), (.05, -.5), (-.05, -.5))] + [at(s * .24, 6.2, -.4)]))
		c('blue', loft([at(s * .1, 8.0 - .1 * s, .2), at(s * .36, 8.2 + .2 * s, .2)], [.16, .1], .7, 4, (0, 0, 1)))
	c('deep', hull([at(a, 4.5 + d, .22) for a, d in ((.13, .15), (-.13, .15), (.08, -.6), (-.08, -.6), (0, .32))] + [at(0, 4.4, -.4)]))
	p = lambda a, q: at(a, q, .2)
	c('deep', hull([p(.55 + a, 3.3 + d) for a, d in ((.1, .3), (-.1, .3), (.09, -.5), (-.09, -.5))] + [at(.55, 3.2, -.4)]), *[loft([p(.55 + a * .6, 3.6), p(.55 + a, 4.7 - abs(a) * 3)], [.3, .16], .6, 5) for a in (-.17, -.06, .06, .17)])
	# Unter dem Rand quillt Licht hervor
	c('soul', *[blade((x * .9, -5.3 + .06 * x * x, -3.6), (x * 1.25 + .4, -7.6 + .1 * abs(x), -4.6 + 1.5 * (i % 3)), .85, .4, (0, -.3, -.5), (0, 0, 1), .4, .8) for i, x in enumerate((-5.4, -3.6, -1.8, 0, 1.8, 3.6, 5.4))])
	c('soul', loft([(-1.6, -1, 9.2), (-2.8, -1, 11.0), (-1.2, -1, 12.6), (-2.6, -1, 14.2), (-1.4, -1, 15.8)], [.1, .42, .5, .34, .06], .8, 5), loft([(1.0, -1, 9.0), (2.2, -1, 10.4), (1.0, -1, 11.8), (2.0, -1, 13.2)], [.1, .34, .36, .06], .8, 5), *[loft([(x, -4.8, q), (x, -4.8, q + r)], [r * .7, r * .3], 1, 6) for x, q, r in ((-7.6, 11.2, .6), (-2.2, 15.4, .5), (6.6, 13.4, .5), (8.8, 11.6, .35))])
	c('weed', *[blade((x, -4.4, -4.8), (x + .7 * s, -5.0, -1.8 + .5 * i), .5, .5, (s * .5, 0, 0)) for i, (x, s) in enumerate(((-10.6, 1), (-11.6, -1), (-9.8, 1), (11.0, 1), (10.2, -1)))])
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

NAMES = {n: globals()[n] for n in ('elias', 'kutscher', 'severin', 'engel', 'muenzerin', 'schaedel', 'briefe', 'brunnen', 'glockengiesser', 'wassermann',
	'heinzelmann', 'hund', 'irrlicht', 'puppentheater', 'marta', 'kegler', 'spiegel', 'faehrmann', 'tasse')}


def build(name):
	eye_level()
	thick(1.9)
	f = NAMES[name]()
	px = np.array(f.image() if isinstance(f, Face) else f)
	if name == 'irrlicht':
		# Der Schein läuft zum Bildrand hin aus, sonst sieht man im Gespräch das Rechteck.
		h, w = px.shape[:2]
		x, y = np.arange(w), np.arange(h)[:, None]
		edge = np.clip(np.minimum(np.minimum(x, w - 1 - x), y) / (w * .1), 0, 1) ** 1.5
		px[..., 3] = np.where(px[..., 3] < 250, px[..., 3] * edge, px[..., 3])
	im = Image.fromarray(px)
	out = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].startswith('/') else OUT
	im.save(out / f'{name}.png')
	return name


if __name__ == '__main__':
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, [a for a in sys.argv[1:] if a[0] != '/'] or list(NAMES), 1):
			print(done, flush=True)
