"""Elias mit Glutkapuze (im Spiel) und die übrigen Entwürfe vom 26.12.2026. Skelett, Bewegungen und Waffen bleiben, nur Körper, Kopf und Kleidung sind neu.

Auswahl über die Umgebungsvariable ELIAS (sturm, wolf, dreispitz, rabe, elfenbein, mit Kapuze glut, feder, haupt), siehe hunter.body().
Maße wie in hunter.py: vorn ist -y, Glieder zeigen nach -z, 10 Einheiten = 1 Meter.
"""
import numpy as np
from carve import *

BASE = dict(gold='1c0c10 8a4a10 f0a828 ffe890', skin='2a0e1c 8a4238 d88a5c ffc896', leather='12060a 40201a 7a4426 b87a44',
	steel='0a1424 4a6a88 b8d4e4 ffffff', shirt='1c1c34 6c7090 ccd0dc ffffff', eye='1c1c34 b8c0d8 f4f8ff ffffff', dark='05050c 0a0a16 12121f 1e1e32',
	coal='07071a 1e2142 464e86 a4b0e4', hair='04040a 0c0a14 1e1826 443848')


class Kit:
	"""Kurzschrift: Teile an Knochen setzen, Kopfteile mit eigener Größe."""
	def __init__(self, Hero, rim, head, **colors):
		self.f, self.P = Hero(), Tones(rim=rim, dissolve='9dffe8')
		self.f.height, self.f.scale = 18.0, 5.818
		self.k = head
		for n, c in {**BASE, **colors}.items():
			self.P.tone(n, *c.split())

	def __call__(self, bone, mat, *shapes, line=None):
		for s in shapes:
			put(self.f, self.P.names[mat], bone, s, line=line)

	def both(self, bone, mat, fn, line=None):
		"""fn(s) baut die Form für die linke (1) und rechte (-1) Seite. bone mit * bekommt die Seitennummer."""
		for s in (1, -1):
			self(bone.replace('*', '1' if s > 0 else '-1'), mat, fn(s), line=line)

	def head(self, mat, *shapes, line=None):
		self('head', mat, *[(v * self.k, g) for v, g in shapes], line=line)

	def cloth(self, mat, bone, fn, nu, nv, cut=None, inner=None):
		sheet(self.f, self.P.names[mat], bone, fn, nu, nv, cutout=cut, inner=self.P.names[inner or mat])


def sym(*p):
	return hull(p, True)


def face(c, brow='hair', beard=False, scar=False):
	"""Klares Gesicht: Stirn, Wangen, Kinn und Nase als eigene Ebenen, dunkle Brauen, helle Augen."""
	c('head', 'skin', loft([(0, .25, -1.3), (0, 0, .5)], [.72, .74], 1, 6), line=901)
	c.head('skin', sym((.92, -.75, 1.95), (1.0, -.2, 1.2), (.98, -.85, .85), (.74, -.75, .1), (.36, -1.32, -.32), (.34, -1.38, .1), (.55, -1.3, 1.6), (.62, -1.28, .7), (.8, .5, 1.6), (.6, .4, .2)),
		hull([(0, -1.86, .62), (.2, -1.3, .5), (-.2, -1.3, .5), (.12, -1.3, 1.3), (-.12, -1.3, 1.3)]), line=901)
	for s in (1, -1):
		c.head('skin', hull([(s * x, y, z) for x, y, z in ((.95, -.1, 1.35), (1.22, .1, 1.45), (1.0, .25, .7), (.95, -.2, .7), (1.1, .2, 1.0))]), line=901)
		c.head('eye', hull([(s * x, y, z) for x, y, z in ((.26, -1.54, 1.1), (.8, -1.24, 1.16), (.76, -1.26, .84), (.36, -1.5, .82), (.5, -.9, .95))]), line=902)
		c.head('dark', hull([(s * x, y, z) for x, y, z in ((.44, -1.56, 1.14), (.64, -1.46, 1.14), (.62, -1.46, .84), (.46, -1.54, .84), (.52, -1.1, 1))]), line=902)
		c.head('dark', hull([(s * x, y, z) for x, y, z in ((.18, -1.6, 1.08), (.2, -1.56, 1.24), (.95, -1.18, 1.32), (.92, -1.14, 1.16), (.5, -1, 1.2))]), line=902)
		c.head(brow, hull([(s * x, y, z) for x, y, z in ((.12, -1.6, 1.24), (.14, -1.55, 1.46), (.62, -1.42, 1.66), (1.0, -1.0, 1.56), (.62, -1.42, 1.42), (.5, -1.0, 1.45))]), line=903)
	if beard:
		c.head(brow, sym((1.02, -.5, .9), (.98, -.85, .55), (.8, -.8, -.1), (.4, -1.5, -.6), (.32, -1.52, .18), (.62, -1.36, .42), (0, -1.5, -.95), (.7, .1, .3)), line=903)
	else:
		c.head('dark', sym((.3, -1.38, .22), (0, -1.46, .24), (0, -1.45, .15), (.2, -1.2, .2)), line=902)


def legs(c, trouser, boot, cuff, w=1.0, high=.55):
	c.both('thigh*', trouser, lambda s: loft([(0, 0, .8), (s * .12, -.1, -1.2), (0, 0, -4.4)], [1.05 * w, 1.08 * w, .66 * w], 1, 6))
	c.both('shin*', trouser, lambda s: loft([(0, 0, .45), (0, .1, -1.8)], [.66 * w, .74 * w], 1, 6))
	c.both('shin*', boot, lambda s: loft([(0, 0, -high), (0, .18, -high - 1.3), (0, 0, -4.4)], [.95 * w, .9 * w, .5 * w], 1, 6))
	if cuff:
		c.both('shin*', cuff, lambda s: hull([(x * w, y * w, z - high) for x, y, z in ((1.0, 0, .3), (-1.0, 0, .3), (0, -1.15, .75), (.75, -.8, -.5), (-.75, -.8, -.5), (0, -1.2, -.7), (0, 1.0, .1), (.6, .8, -.4), (-.6, .8, -.4))]))
	c.both('boot*', boot, lambda s: hull([(x * .54, y, z) for x in (1, -1) for y, z in ((.55, .7), (.7, -.85), (-.45, .6), (-1.1, -.35), (-1.25, -.85))] + [(0, -2.05, -.85), (0, -1.7, -.6)]))


def torso(c, mat, shoulder=2.3, waist=1.3, deep=.72):
	c('chest', mat, loft([(0, .1, -.6), (0, .1, 1.2), (0, .1, 3.1), (0, .15, 4.4)], [waist, waist * 1.18, shoulder, 1.1], deep, 8, turn=.5))
	c('hips', mat, loft([(0, 0, -1.1), (0, 0, .2), (0, 0, 1.6)], [waist, waist * 1.12, waist], .8, 8, turn=.5))


def arm(c, s, mat, w=1.0, fore=None, bare=0):
	"""Oberarm mit Muskel, Unterarm schmaler. fore = eigenes Material ab dem Ellbogen."""
	n = '1' if s > 0 else '-1'
	c('arm' + n, mat, loft([(0, 0, .55), (s * .1, 0, -.6), (s * .05, 0, -1.8), (0, 0, -3.3)], [.85 * w, 1.06 * w, .9 * w, .6 * w], 1, 6), line=920 + s)
	c('hand' + n, fore or mat, loft([(0, 0, .35), (0, 0, -.9), (0, 0, -3.0)], [.62 * w, .8 * w, .48 * w], 1, 6), line=920 + s if fore is None else None)


def fist(c, s, mat, w=1.0):
	c('hand' + ('1' if s > 0 else '-1'), mat, hull([(x * w, y * w, z) for x in (.46, -.46) for y, z in ((.5, -2.8), (-.55, -2.8), (.7, -3.5), (-.85, -3.4), (.4, -4.15), (-.55, -4.15))]))


def tail(c, s, mat, inner, long=8.6, wide=1.0, jag=.3, flare=1.0):
	"""Mantelschoß hinten, hängt am schwingenden Knochen."""
	def skirt(u, v):
		w = u if s > 0 else 1 - u
		x = (w - .36) * (2.5 + 3.0 * v * flare) * s * wide
		return x, .25 + .35 * zig(w * TAU * 1.5) * v - 1.5 * max(0, w - .5) * (1 - .3 * v), .9 - long * v
	c.cloth(mat, 'tail' + ('1' if s > 0 else '-1'), skirt, 13, 6, lambda u: 1 - jag * abs(2 * ((u * 1.5) % 1) - 1) - .10 * u, inner)


def front(c, s, mat, long=5.0, trim=None):
	"""Vordere Mantelbahn, schwingt mit dem Oberschenkel."""
	n = '1' if s > 0 else '-1'
	k = long / 5
	c('hips', mat, hull([(s * .75, -1.3, 1.4), (s * 1.85, -.2, 1.4), (s * 1.0, -1.6, -1.2), (s * 2.2, -.6, -1.4), (s * 1.7, .7, 1.3), (s * 2.1, .8, -1.2)]), line=940 + s)
	c('thigh' + n, mat, hull([(s * .2, -1.35, .5), (s * 1.2, -1.0, 1.0), (s * 1.4, .5, .9), (s * .4, -1.4, -3.0 * k), (s * 1.6, -.5, -3.6 * k), (s * 1.3, -1.0, -5.0 * k), (s * 1.3, .8, -.2), (s * 1.6, .6, -3.0 * k)]), line=940 + s)
	if trim:
		c('thigh' + n, trim, loft([(s * .15, -1.45, -.2), (s * .32, -1.55, -3.0 * k), (s * 1.3, -1.1, -5.1 * k)], [.1, .17, .08], .8, 4))


def scarf(c, mat='red', wide=1.0, wrap=True):
	if wrap:
		c('chest', mat, hull([(1.45, -1.0, 5.1), (-1.45, -1.0, 5.1), (1.3, 1.2, 5.4), (-1.3, 1.2, 5.4), (0, -1.75, 4.7), (.9, -1.7, 3.9), (-.9, -1.7, 3.9), (1.8, -.2, 4.2), (-1.8, -.2, 4.2), (0, 1.7, 4.6)]))
	w = wide
	c('silk0', mat, loft([(0, -.5, 0), (0, 2.9, 0)], [.7 * w, 1.0 * w], .28, 4, (1, 0, .35)), line=900)
	c('silk1', mat, loft([(0, -.5, 0), (0, 2.9, 0)], [1.0 * w, 1.15 * w], .28, 4, (1, 0, .35)), line=900)
	c('silk2', mat, blade((-.1, -.3, 0), (.5, 4.2, .3), 1.15 * w, .25, (0, 0, .2), (1, 0, .35), .1, .95), blade((-.3, -.3, 0), (-1.3, 2.9, -.5), .8 * w, .25, (0, 0, 0), (1, 0, .35), .1, .95), line=900)


def tuft(c, mat, rows, line=905):
	"""Haarsträhnen: (Wurzel, Spitze, Breite[, Bogen])."""
	c.head(mat, *[blade(a, b, w, .5, (r[0] if r else (0, 0, 0)), (1, .2, .1), .3, .75, 6) for a, b, w, *r in rows], line=line)


def scalp(c, mat, line=905):
	c.head(mat, sym((1.0, -.7, 1.95), (1.08, .0, 1.5), (.95, 1.1, .4), (.95, 1.15, 1.7), (.5, 1.5, 1.0), (.6, -.9, 2.3), (.7, .2, 2.7), (.6, 1.0, 2.4)), line=line)


def buckle(c, belt='leather', metal='gold'):
	c('hips', belt, loft([(0, 0, .5), (0, 0, 1.15)], [1.66, 1.55], .84, 8, turn=.5))
	c('hips', metal, hull([(.5, -1.35, 1.25), (-.5, -1.35, 1.25), (.5, -1.35, .4), (-.5, -1.35, .4), (0, -1.75, .82)]))


# ------------------------------------------------------------------ 1 Sturmhaar
def sturm(Hero):
	"""Ohne Hut: aschweißes, wildes Haar, schwarzer Mantel, blutroter Halbumhang, ein Panzerarm."""
	c = Kit(Hero, 'ffb070', 1.2, coat='05050e 11142a 232a4e 4a5a96', lining='1c0410 5a0c20 a81830 e84838', red='3a0414 9a0e24 e42434 ff7a50', hair='2c2c50 8088b4 dfe4f4 ffffff', trouser='05050c 0e1020 1c2038 343c60', plate='08080f 262844 565c88 b4c0e8')
	c.f.legs, c.f.chin, c.f.wide = 1.13, 14, .12
	legs(c, 'trouser', 'coat', 'plate', .95, .5)
	torso(c, 'coat', 2.3, 1.15)
	c('chest', 'skin', sym((.62, -1.3, 4.3), (0, -1.62, 3.6), (0, -1.75, 2.3), (.4, -1.2, 3.2), (0, -.6, 3.4)), line=901)
	c('chest', 'leather', loft([(-1.9, -1.35, 3.7), (-.2, -1.98, 1.8), (1.4, -1.3, -.1)], .34, .5, 4, (.7, 0, .7)))
	buckle(c)
	# rechter Arm bloß und bandagiert, linker im Panzer
	arm(c, -1, 'skin', 1.0)
	c('hand-1', 'shirt', loft([(0, 0, -.6), (0, 0, -1.5), (0, 0, -3.1)], [.86, .84, .56], 1, 6))
	fist(c, -1, 'skin')
	arm(c, 1, 'coat', 1.0)
	c('hand1', 'plate', loft([(0, 0, .5), (0, 0, -1.0), (0, 0, -3.1)], [1.1, 1.02, .66], 1, 6), blade((.5, .5, .1), (1.2, 1.5, 1.7), .5, .5))
	c('hand1', 'gold', loft([(0, 0, -.2), (0, 0, -.6)], [1.16, 1.12], 1, 6), loft([(0, 0, -2.3), (0, 0, -2.7)], [.88, .82], 1, 6))
	fist(c, 1, 'plate', 1.15)
	c('chest', 'gold', loft([(1.7, -1.5, 4.35), (3.3, -1.55, 3.9), (4.0, 0, 3.3), (3.4, 1.55, 3.9)], [.12, .26, .26, .12], .8, 4), loft([(2.6, -1.4, 3.1), (3.6, -1.1, 1.5), (3.8, .9, 1.5)], [.1, .22, .1], .8, 4))
	c('chest', 'plate', hull([(1.3, -1.25, 4.5), (1.3, 1.25, 4.5), (3.3, -1.45, 4.0), (3.9, 0, 3.4), (3.3, 1.45, 4.0), (2.4, 0, 5.4), (3.5, -1.3, 2.7), (3.6, 1.3, 2.7)]), hull([(2.6, -1.35, 3.2), (3.8, -1.2, 2.9), (4.1, 0, 2.7), (2.6, 1.35, 3.2), (3.8, 1.2, 2.9), (3.5, -1.0, 1.4), (3.7, .9, 1.4)]))
	# Halbumhang links, hinten lang
	c.cloth('red', 'chest', lambda u, v: (3.4 - 3.9 * u + 1.0 * v, 1.0 + .7 * v + .35 * zig(u * TAU * 1.5) * v + .5 * math.sin(math.pi * u), 4.5 - .5 * abs(u - .5) - 5.6 * v), 11, 5, lambda u: 1 - .22 * abs(2 * ((u * 2) % 1) - 1), 'lining')
	tail(c, 1, 'red', 'lining', 9.2, 1.0, .3)
	tail(c, -1, 'coat', 'lining', 6.2, .9, .35)
	front(c, 1, 'coat', 5.0)
	scarf(c, 'red', .85)
	face(c)
	scalp(c, 'hair')
	tuft(c, 'hair', [
		((.5, -.8, 2.2), (1.5, -1.7, 1.5), .5, (.2, -.2, .5)), ((-.1, -.9, 2.3), (.5, -2.1, 1.9), .5, (.1, -.2, .5)), ((-.6, -.8, 2.2), (-1.35, -1.5, 1.2), .45, (-.2, -.2, .4)),
		((.5, -.3, 2.5), (2.2, -.5, 3.3), .62, (0, 0, .3)), ((-.5, -.2, 2.5), (-1.7, .1, 3.5), .6, (0, 0, .3)), ((0, 0, 2.6), (.4, .2, 4.3), .7),
		((.5, .7, 2.4), (1.9, 1.9, 3.5), .7), ((-.4, .7, 2.4), (-1.3, 2.2, 3.5), .7), ((0, 1.0, 2.2), (.3, 3.1, 2.9), .75),
		((.8, .9, 1.4), (1.9, 2.4, 1.5), .6), ((-.8, .9, 1.4), (-1.8, 2.3, 1.4), .6), ((0, 1.3, 1.1), (0, 2.8, .7), .7), ((.95, -.4, 1.7), (1.3, -.6, .3), .32), ((-.95, -.4, 1.7), (-1.3, -.6, .4), .32)])
	return c


# ------------------------------------------------------------------ 2 Wolfspelz
def wolf(Hero):
	"""Breit und schwer: Wolfspelz über den Schultern, rostrotes Haar mit Bart, bloße Arme."""
	c = Kit(Hero, 'ffcf8a', 1.14, fur='1e1a2c 575068 a8a2b4 eeeaf0', coat='0c0a10 2a1c1c 4e3428 84603e', hair='2a0808 7a2010 cc4a18 ff9440', red='2a0410 7a1020 c0242c f86848', trouser='0a0a14 1a1e2c 303850 56628a', lining='0c0a10 2a1c1c 4e3428 84603e')
	c.f.legs, c.f.chin, c.f.wide = 1.06, 12, .7
	legs(c, 'trouser', 'coat', 'fur', 1.18, .4)
	torso(c, 'coat', 2.9, 1.5, .74)
	c('chest', 'skin', sym((1.3, -1.4, 4.1), (0, -1.85, 3.3), (1.0, -1.95, 2.6), (0, -1.95, 1.2), (.7, -1.4, 1.2), (0, -.6, 3.4)), line=901)
	for s in (1, -1):
		c('chest', 'leather', loft([(s * 2.0, -1.4, 3.9), (0, -2.12, 1.9), (-s * 1.5, -1.35, -.2)], .36, .5, 4, (.7, 0, s * .7)))
	c('chest', 'steel', hull([(.62, -2.1, 1.9), (-.62, -2.1, 1.9), (0, -2.1, 2.55), (0, -2.1, 1.25), (0, -2.5, 1.9)]))
	buckle(c, 'leather', 'steel')
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		arm(c, s, 'skin', 1.28)
		c('hand' + n, 'leather', loft([(0, 0, -.5), (0, 0, -1.6), (0, 0, -3.0)], [1.1, 1.0, .72], 1, 6))
		c('hand' + n, 'steel', loft([(0, 0, -.45), (0, 0, -.9)], [1.18, 1.14], 1, 6))
		fist(c, s, 'skin', 1.2)
	# Pelz: große Zacken rund um die Schultern, hinten Wolfsrücken
	for i, a in enumerate(np.linspace(-2.5, 2.5, 13)):
		p = V(math.sin(a) * 2.0, math.cos(a) * 1.1 + .1, 4.7)
		o = V(math.sin(a) * 4.7, math.cos(a) * 2.5 + .1, 2.9 - .5 * (i % 2))
		c('chest', 'fur', blade(p, o, 1.15, .6, (0, 0, .9), (math.cos(a), -math.sin(a), 0), .4, .8), line=950)
	for i, a in enumerate(np.linspace(-2.2, 2.2, 8)):
		p = V(math.sin(a) * 1.1, math.cos(a) * .9 + .2, 5.1)
		c('chest', 'fur', blade(p, p + V(math.sin(a) * 1.7, math.cos(a) * 1.4, .1), .95, .6, (0, 0, .5), (math.cos(a), -math.sin(a), 0), .4, .8), line=951)
	c.cloth('fur', 'chest', lambda u, v: ((u - .5) * (4.6 - 1.4 * v), 1.6 + .5 * v + .3 * zig(u * TAU * 2.5), 4.0 - 5.6 * v), 13, 4, spikes(5, .45, 2), 'coat')
	tail(c, 1, 'fur', 'coat', 6.4, .9, .45, .7)
	tail(c, -1, 'fur', 'coat', 6.4, .9, .45, .7)
	front(c, 1, 'coat', 3.6)
	front(c, -1, 'coat', 3.6)
	face(c, beard=True)
	scalp(c, 'hair')
	tuft(c, 'hair', [((.2, -.9, 2.2), (1.25, -1.35, 1.2), .5, (.3, -.3, .5)), ((-.2, -.9, 2.2), (-1.2, -1.3, 1.3), .5, (-.3, -.3, .5)), ((.95, -.5, 1.5), (1.3, -1.2, -1.3), .34, (.2, 0, 0)), ((-.95, -.5, 1.5), (-1.3, -1.2, -1.3), .34, (-.2, 0, 0)), ((0, -.8, 2.3), (0, .9, 3.3), .85, (0, 0, .4)), ((.6, -.7, 2.2), (.6, 1.2, 2.9), .6, (0, 0, .4)), ((-.6, -.7, 2.2), (-.6, 1.2, 2.9), .6, (0, 0, .4)),
		((0, 1.0, 2.8), (.2, 3.2, 3.6), .7, (0, 0, .5)), ((.1, 1.0, 2.7), (1.0, 2.9, 2.6), .5), ((-.1, 1.0, 2.7), (-.9, 2.9, 2.5), .5), ((0, -1.45, -.3), (0, -1.75, -1.9), .55)])
	for s in (1, -1):
		c.head('steel', loft([(s * 1.27, -1.0, -.45), (s * 1.3, -1.1, -.8)], .3, 1, 6))
	c.head('steel', loft([(0, .75, 2.75), (0, 1.25, 3.05)], .55, 1, 6))
	return c


# ------------------------------------------------------------------ 3 Dreispitz
def dreispitz(Hero):
	"""Der heutige Elias, entschlackt: kleiner Dreispitz im Nacken, Gesicht frei, langer Petrolmantel mit hohem Kragen."""
	c = Kit(Hero, 'ffe0a8', 1.18, coat='03121c 08303c 12606a 38b0a8', lining='1c0410 5a0c20 a01830 e04838', red='3a0414 9a0e24 e42434 ff7a50', hair='08060e 1c1420 3a2830 6c4c50', hat='05050c 10121f 22263e 48507c', trouser='05050c 0e1020 1c2038 343c60')
	c.f.legs, c.f.chin, c.f.wide = 1.12, 14, .1
	legs(c, 'trouser', 'leather', None, .95, .3)
	torso(c, 'coat', 2.35, 1.15)
	c('chest', 'shirt', sym((.75, -1.35, 4.2), (0, -1.85, 3.4), (0, -1.75, .2), (.5, -1.4, 1.2), (0, -.6, 3)))
	buckle(c)
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		arm(c, s, 'coat', 1.05)
		c('hand' + n, 'red', loft([(0, 0, -1.3), (0, 0, -2.6)], [1.02, .82], 1, 6))
		fist(c, s, 'leather', 1.05)
		c('chest', 'coat', hull([(s * 1.2, -1.0, 4.6), (s * 1.2, 1.1, 4.6), (s * 3.1, -1.1, 3.9), (s * 3.3, .9, 3.9), (s * 2.9, -1.1, 2.6), (s * 3.0, 1.0, 2.6)]))
		c('chest', 'coat', hull([(s * .75, -1.5, 3.2), (s * 1.5, -1.5, 4.2), (s * 1.95, -.7, 6.1), (s * 1.7, 1.2, 6.2), (s * 1.5, 1.2, 4.4), (s * 1.35, -.7, 4.4)]))
	c('chest', 'coat', hull([(1.7, 1.2, 6.1), (-1.7, 1.2, 6.1), (1.5, 1.2, 4.3), (-1.5, 1.2, 4.3), (0, 1.7, 6.0), (0, 1.8, 4.3)]))
	tail(c, 1, 'coat', 'lining', 9.6, 1.05, .16)
	tail(c, -1, 'coat', 'lining', 9.6, 1.05, .16)
	front(c, 1, 'coat', 5.8, 'gold')
	front(c, -1, 'coat', 5.8, 'gold')
	scarf(c, 'red', .7, False)
	c('chest', 'red', hull([(.9, -1.3, 4.9), (-.9, -1.3, 4.9), (0, -1.9, 4.4), (.6, -1.75, 3.7), (-.6, -1.75, 3.7), (1.2, 0, 4.9), (-1.2, 0, 4.9)]))
	face(c)
	scalp(c, 'hair')
	tuft(c, 'hair', [((.7, -.8, 2.0), (1.35, -1.3, .4), .4, (.3, -.2, .2)), ((-.7, -.8, 2.0), (-1.3, -1.2, .6), .36, (-.3, -.2, .2)), ((.2, -.9, 2.1), (-.7, -1.7, 1.5), .42, (0, -.3, .3)), ((.7, 1.0, 1.0), (1.2, 1.9, -.5), .5), ((-.7, 1.0, 1.0), (-1.2, 1.9, -.5), .5), ((0, 1.2, 1.0), (0, 2.2, -.7), .6)])
	# Dreispitz: drei hochgeklappte Krempen, nach hinten geschoben
	T = euler(16, -9, 0)
	W = lambda x, y, z: V(0, .35, 2.15) + T @ V(x, y, z)
	c.head('hat', hull([W(x, y, z) for x, y, z in ((1.15, 0, 0), (.7, -1.0, 0), (-.7, -1.0, 0), (-1.15, 0, 0), (-.7, 1.1, 0), (.7, 1.1, 0), (.8, .2, 1.25), (-.8, .2, 1.25), (0, -.6, 1.2), (0, .9, 1.2))]))
	tips = [(0, -2.5, .35), (2.05, 1.35, .35), (-2.05, 1.35, .35)]
	mids = [(1.15, -.75, .95), (0, 1.35, 1.25), (-1.15, -.75, .95)]
	for i in range(3):
		a, b, m = V(tips[i]), V(tips[(i + 1) % 3]), V(mids[i])
		n = V(m[0], m[1], 0) * .16
		c.head('hat', hull([W(*q) for q in (a, b, m + V(0, 0, .35), m * V(.8, .8, 0) - V(0, 0, .1), a + n, b + n, m + n + V(0, 0, .3))]))
		c.head('gold', loft([W(*(a + n * 1.2)), W(*(m + n * 1.4 + V(0, 0, .42))), W(*(b + n * 1.2))], [.07, .13, .07], 1, 4))
	c.head('red', blade(W(-1.1, .1, .9), W(-2.3, 2.4, 2.6), .5, .35, (-.3, 0, .7), (.8, 0, .5), .5, .4))
	return c


# ------------------------------------------------------------------ 4 Rabe
def rabe(Hero):
	"""Schlank und unheimlich: spitze Kapuze, glühende Augen, Umhang aus schwarzen Federn."""
	c = Kit(Hero, 'b48cff', 1.2, coat='05040c 140e28 30245a 6c56a8', feather='04040c 0a0c1c 161c38 3c5688', lining='0a0418 2c0f4c 5a2494 a868ec', red='1c0630 4c1880 9040e0 d8a0ff', hair='04040a 0c0a14 1e1826 443848', trouser='05040c 0e0c1a 1a1830 34305c', wrap='1a1830 4c4c78 9498c0 dce0f8')
	c.P.glow('gleam', '083c44', '18a8a0', '7cffe0')
	c.f.legs, c.f.chin, c.f.wide = 1.16, 8, -.1
	legs(c, 'trouser', 'coat', None, .84, .4)
	c.both('shin*', 'wrap', lambda s: loft([(0, 0, -.6), (0, .1, -1.2), (0, .1, -1.8)], [.92, .94, .86], 1, 6))
	torso(c, 'coat', 2.0, 1.02)
	c('chest', 'wrap', loft([(1.4, -1.3, 3.6), (0, -1.85, 1.8), (-1.2, -1.2, 0)], .3, .5, 4, (.7, 0, -.7)))
	buckle(c, 'wrap', 'steel')
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		arm(c, s, 'coat', .84)
		c('hand' + n, 'wrap', loft([(0, 0, -.7), (0, 0, -1.8), (0, 0, -3.0)], [.8, .74, .54], 1, 6))
		fist(c, s, 'coat', .95)
	# Federkragen und Umhang in zwei Reihen
	for r, (z, out, down, m, w) in enumerate(((3.7, 4.5, 3.5, 11, 1.0), (4.8, 3.7, 2.0, 9, 1.0))):
		for i, a in enumerate(np.linspace(-2.05, 2.05, m)):
			p = V(math.sin(a) * 1.5, math.cos(a) * .95 + .1, z)
			q = V(math.sin(a) * out, math.cos(a) * (out * .62) + .1, z - down + .5 * (i % 2))
			c('chest', 'feather', blade(p, q, w, .35, (0, 0, .8), (math.cos(a), -math.sin(a), 0), .55, .6), line=950 + r * 2 + i % 2)
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		for i, (x, l) in enumerate(((-.7, 8.8), (.4, 9.6), (1.5, 8.4), (2.5, 6.6))):
			c('tail' + n, 'feather' if i % 2 else 'coat', blade((s * x * .5, .5 - .25 * max(0, x), 1.6), (s * x * 1.35, .9 - .3 * x + .2 * (i % 2), 1.6 - l), .95, .22, (0, .3, 0), (1, 0, 0), .55, .7, 7))
		c('tail' + n, 'lining', blade((s * .3, .2, 1.0), (s * .9, .5, -6.2), 1.3, .15, (0, 0, 0), (1, 0, 0), .5, .8, 7))
	c('silk0', 'red', loft([(0, -.5, 0), (0, 2.9, 0)], [.4, .55], .3, 4, (1, 0, .35)), line=900)
	c('silk1', 'red', loft([(0, -.5, 0), (0, 2.9, 0)], [.55, .5], .3, 4, (1, 0, .35)), line=900)
	c('silk2', 'red', blade((0, -.3, 0), (.3, 4.4, .2), .5, .3, (0, 0, .2), (1, 0, .35), .1, .95), line=900)
	face(c)
	c.head('wrap', sym((1.0, -.7, .62), (0, -1.98, .66), (.8, -.8, -.1), (.35, -1.6, -.45), (.8, .3, .1), (.75, .3, .6)))
	for s in (1, -1):
		c.head('gleam', hull([(s * x, y, z) for x, y, z in ((.2, -1.72, 1.0), (.95, -1.34, 1.3), (.84, -1.36, .84), (.34, -1.66, .8), (.5, -.9, .95))]))
	# Kapuze mit Schnabelspitze
	rim = [(0, -2.95, 1.75), (.7, -1.6, 2.0), (1.25, -.85, 1.5), (1.35, -.55, .6), (1.2, -.45, -.5)]
	for s in (1, -1):
		R = [V(s * x, y, z) for x, y, z in rim]
		c.head('coat', hull([*R[:3], V(0, -.2, 3.05), V(0, 1.9, 3.0), V(s * 1.2, .6, 2.2), V(s * .2, -1.2, 2.3)]), hull([*R[2:], V(s * 1.35, .5, 2.0), V(s * 1.45, .6, -.4), V(0, 1.7, -.4), V(0, 1.7, 2.6), V(s * 1.2, .7, 1.8)]), line=960)
		c.head('lining', loft([p + V(s * .03, -.06, 0) for p in R], [.1, .15, .17, .17, .1], 1, 4), line=961)
	c.head('coat', blade((0, .9, 2.2), (.1, 2.9, 1.0), 1.1, .8, (0, .2, .7), (1, 0, 0), .2, .95), line=960)
	return c


# ------------------------------------------------------------------ 5 Elfenbein
def elfenbein(Hero):
	"""Heller Mantel im Dunkeln: Elfenbein mit Gold, schwarze Haut der Handschuhe, langer schwarzer Zopf."""
	c = Kit(Hero, '7ce8ff', 1.18, coat='3a3454 9088a4 e8dfcc fffcf0', lining='04141c 0a3c4c 147888 40c8c8', red='04141c 0a4454 10909c 58e4d8', hair='05050c 0e0e1a 1c1c32 444c80', trouser='05060e 10142a 20284c 3e4c80', glove='05050c 10121f 22263e 48507c')
	c.f.legs, c.f.chin, c.f.wide = 1.15, 14, .15
	legs(c, 'trouser', 'glove', 'gold', .92, .45)
	torso(c, 'trouser', 2.3, 1.12)
	# offener Mantel: zwei Vorderteile, dazwischen dunkle Weste
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		c('chest', 'coat', hull([(s * .55, -1.55, 4.2), (s * 1.9, -1.45, 3.6), (s * 1.0, -1.6, 1.0), (s * 1.35, -1.2, -.6), (s * 2.3, .2, 3.6), (s * 1.6, .4, -.6), (s * 1.6, 1.2, 4.0), (s * 1.2, 1.3, -.5), (0, 1.75, 3.8), (0, 1.5, -.5)]), line=930)
		c('chest', 'gold', loft([(s * .6, -1.68, 4.2), (s * 1.15, -1.75, 2.0), (s * 1.3, -1.35, -.6)], [.1, .17, .1], .8, 4))
		arm(c, s, 'coat', 1.0)
		c('hand' + n, 'glove', loft([(0, 0, -.9), (0, 0, -1.8), (0, 0, -3.1)], [1.0, .84, .56], 1, 6))
		c('hand' + n, 'gold', loft([(0, 0, -.8), (0, 0, -1.15)], [1.08, 1.04], 1, 6))
		fist(c, s, 'glove', 1.0)
		c('chest', 'coat', hull([(s * 1.3, -1.1, 4.5), (s * 1.3, 1.2, 4.5), (s * 3.2, -1.2, 4.0), (s * 3.7, 0, 4.1), (s * 3.2, 1.2, 4.0), (s * 3.2, -1.0, 2.8), (s * 3.3, 1.0, 2.8)]))
		c('chest', 'gold', hull([(s * 2.3, -.75, 4.5), (s * 2.3, .75, 4.5), (s * 3.7, -.75, 4.15), (s * 3.7, .75, 4.15), (s * 4.0, 0, 3.9), (s * 2.9, 0, 4.85)]))
		c('chest', 'coat', hull([(s * .6, -1.45, 3.9), (s * 1.45, -1.1, 4.4), (s * 1.6, -.5, 5.6), (s * 1.4, 1.1, 5.8), (s * 1.3, 1.1, 4.4), (s * 1.15, -.5, 4.4)]))
	c('hips', 'red', loft([(0, 0, .3), (0, 0, 1.4)], [1.72, 1.55], .86, 8, turn=.5))
	c('hips', 'red', blade((-.8, -1.4, .8), (-1.3, -1.7, -4.2), .75, .3, (0, -.2, 0), (1, 0, 0), .6, .6))
	c('hips', 'gold', hull([(-.4, -1.45, 1.2), (-1.2, -1.35, 1.2), (-.4, -1.45, .4), (-1.2, -1.35, .4), (-.8, -1.85, .8)]))
	tail(c, 1, 'coat', 'lining', 9.8, 1.1, .12, 1.15)
	tail(c, -1, 'coat', 'lining', 9.8, 1.1, .12, 1.15)
	front(c, 1, 'coat', 5.6, 'gold')
	front(c, -1, 'coat', 5.6, 'gold')
	face(c)
	scalp(c, 'hair')
	tuft(c, 'hair', [((.2, -.9, 2.2), (1.35, -1.35, .9), .5, (.4, -.3, .5)), ((-.1, -.9, 2.2), (-1.2, -1.3, 1.5), .42, (-.2, -.3, .4)), ((.45, -.9, 2.1), (.75, 1.3, 2.35), .55, (.25, 0, .3)), ((-.45, -.9, 2.1), (-.75, 1.3, 2.35), .55, (-.25, 0, .3)), ((0, -.9, 2.2), (0, 1.5, 2.4), .5, (0, 0, .4)), ((.6, 1.0, 1.2), (1.5, 2.3, -.3), .5), ((-.6, 1.0, 1.2), (-1.5, 2.3, -.3), .5), ((.5, -.9, 2.1), (1.7, -1.0, 2.3), .3, (0, -.2, .3)), ((.95, -.4, 1.7), (1.15, -.7, .2), .28), ((-.95, -.4, 1.7), (-1.15, -.7, .2), .28)])
	c.head('gold', loft([(0, 1.35, 1.9), (0, 1.95, 1.8)], .55, 1, 6))
	c.head('hair', blade((0, 1.6, 1.9), (0, 3.4, .3), .85, .8, (0, .4, .7), (1, 0, 0), .4, .7), line=906)
	# Zopf auf den drei Bandgliedern
	c('silk0', 'hair', loft([(0, .6, .2), (0, 2.9, 0)], [.55, .7], .7, 6, (1, 0, 0)), line=906)
	c('silk1', 'hair', loft([(0, -.5, 0), (0, 1.5, 0), (0, 2.9, 0)], [.7, .75, .55], .7, 6, (1, 0, 0)), line=906)
	c('silk2', 'gold', loft([(0, -.4, 0), (0, .3, 0)], .6, .8, 6, (1, 0, 0)))
	c('silk2', 'hair', blade((0, .2, 0), (.2, 3.8, .3), .7, .6, (0, 0, .2), (1, 0, 0), .3, .7), line=906)
	return c


# ------------------------------------------------------------------ Zweite Runde: Kapuze, Gesicht im Schatten
def hood(c, mat, lining, eyes=None, peak=0.0, back=1.0, trim=None):
	"""Tiefe Kapuze. Darin nur Schwarz, auf Wunsch zwei glühende Augen. peak zieht die Spitze nach vorn."""
	c('head', 'void', loft([(0, .25, -1.3), (0, 0, .5)], [.72, .74], 1, 6), line=970)
	c.head('void', sym((.7, -1.35, 2.0), (1.12, -1.05, 1.4), (1.1, -.95, .5), (.8, -.8, -.6), (0, -1.45, 2.2), (0, -1.25, .5), (0, -1.0, -.7), (.7, .6, 1), (.6, .5, 0)), line=970)
	if eyes:
		for s in (1, -1):
			c.head(eyes, hull([(s * x, y, z) for x, y, z in ((.2, -1.52, .92), (.88, -1.32, 1.24), (.8, -1.3, .92), (.36, -1.5, .74), (.5, -1.0, .95))]))
	rim = [(0, -2.35 - peak, 2.2 - peak * .25), (.75, -1.8, 2.15), (1.28, -1.45, 1.4), (1.3, -1.25, .4), (1.05, -1.15, -.6)]
	for s in (1, -1):
		R = [V(s * x, y, z) for x, y, z in rim]
		c.head(mat, hull([*R[:3], V(0, -.6, 3.1), V(0, 1.5, 2.9), V(s * 1.25, .5, 2.3), V(s * .25, -1.3, 2.45)]), hull([*R[2:], V(s * 1.42, .4, 2.0), V(s * 1.5, .5, -.5), V(0, 1.75, -.5), V(0, 1.75, 2.4), V(s * 1.25, .6, 2.0), V(s * 1.38, -.4, .6)]), line=960)
		c.head(lining, loft([p + V(s * .03, -.05, 0) for p in R], [.09, .15, .18, .18, .12], 1, 4), line=961)
		if trim:
			c.head(trim, loft([p + V(s * .1, .32, .1) for p in R], [.05, .1, .12, .12, .08], .8, 4), line=962)
	# Hinterkopf aus einem Stück, damit hinten keine Fugen wie ein Gesicht wirken
	c.head(mat, sym((1.3, .3, 2.35), (1.5, .2, 1.4), (1.5, .6, -.4), (.95, 1.5, 2.2), (1.1, 1.7, .4), (0, 1.0, 3.05), (0, 2.1, 2.2), (0, 2.2, .3)), line=960)
	c.head(mat, blade((0, .8, 2.3), (.1, 1.9 + 1.2 * back, .3), 1.15, .8, (0, .55, .5), (1, 0, 0), .3, .9), line=960)


def cowl(c, mat, low=2.7):
	"""Kragen der Kapuze: liegt über Schultern und Brust, vorn spitz."""
	c('chest', mat, hull([(1.2, -1.0, 5.5), (-1.2, -1.0, 5.5), (1.2, 1.2, 5.6), (-1.2, 1.2, 5.6), (2.5, -.9, 4.1), (-2.5, -.9, 4.1), (2.6, 1.0, 4.2), (-2.6, 1.0, 4.2), (0, -2.0, 4.5), (0, -2.05, low), (.9, -1.9, low + .9), (-.9, -1.9, low + .9), (0, 1.9, 3.4), (1.5, 1.6, 3.6), (-1.5, 1.6, 3.6)]))


def glut(Hero):
	"""Rote Kapuze mit Halbumhang, glühende Augen, ein Arm bloß, der andere gepanzert."""
	c = Kit(Hero, 'ffb070', 1.2, coat='05050e 11142a 232a4e 4a5a96', lining='1c0410 5a0c20 a81830 e84838', red='3a0414 8c0c22 d81e30 ff6a48', trouser='05050c 0e1020 1c2038 343c60', plate='08080f 262844 565c88 b4c0e8', void='020206 020206 030308 05050c')
	c.P.glow('gleam', 'b03000', 'ff8a18', 'ffe070')
	c.f.legs, c.f.chin, c.f.wide = 1.14, 8, 0
	legs(c, 'trouser', 'coat', 'plate', .95, .5)
	torso(c, 'coat', 2.3, 1.12)
	c('chest', 'leather', loft([(-1.7, -1.45, 3.2), (-.2, -1.98, 1.8), (1.4, -1.3, -.1)], .32, .5, 4, (.7, 0, .7)))
	buckle(c)
	arm(c, -1, 'skin', 1.0)
	c('hand-1', 'shirt', loft([(0, 0, -.6), (0, 0, -1.5), (0, 0, -3.1)], [.86, .84, .56], 1, 6))
	fist(c, -1, 'coat')
	arm(c, 1, 'coat', 1.0)
	c('hand1', 'plate', loft([(0, 0, .5), (0, 0, -1.0), (0, 0, -3.1)], [1.1, 1.02, .66], 1, 6), blade((.5, .5, .1), (1.2, 1.5, 1.7), .5, .5))
	c('hand1', 'gold', loft([(0, 0, -.2), (0, 0, -.6)], [1.16, 1.12], 1, 6), loft([(0, 0, -2.3), (0, 0, -2.7)], [.88, .82], 1, 6))
	fist(c, 1, 'plate', 1.15)
	c('chest', 'plate', hull([(1.7, -1.25, 4.4), (1.7, 1.25, 4.4), (3.3, -1.45, 4.0), (3.9, 0, 3.4), (3.3, 1.45, 4.0), (2.6, 0, 5.1), (3.5, -1.3, 2.7), (3.6, 1.3, 2.7)]), hull([(2.6, -1.35, 3.2), (3.8, -1.2, 2.9), (4.1, 0, 2.7), (2.6, 1.35, 3.2), (3.8, 1.2, 2.9), (3.5, -1.0, 1.4), (3.7, .9, 1.4)]))
	c('chest', 'gold', loft([(1.9, -1.5, 4.25), (3.3, -1.55, 3.9), (4.0, 0, 3.3), (3.4, 1.55, 3.9)], [.12, .26, .26, .12], .8, 4), loft([(2.6, -1.4, 3.1), (3.6, -1.1, 1.5), (3.8, .9, 1.5)], [.1, .22, .1], .8, 4))
	c.cloth('red', 'chest', lambda u, v: (3.4 - 4.6 * u + 1.0 * v, 1.2 + .7 * v + .35 * zig(u * TAU * 1.5) * v + .5 * math.sin(math.pi * u), 4.4 - .5 * abs(u - .5) - 5.6 * v), 11, 5, lambda u: 1 - .22 * abs(2 * ((u * 2) % 1) - 1), 'lining')
	tail(c, 1, 'red', 'lining', 9.2, 1.0, .3)
	tail(c, -1, 'coat', 'lining', 6.2, .9, .35)
	front(c, 1, 'coat', 5.0)
	cowl(c, 'red')
	scarf(c, 'red', .8, False)
	hood(c, 'red', 'lining', 'gleam', .15, .6, 'gold')
	return c


def feder(Hero):
	"""Der Rabe, nachgeschärft: hellere Federn, spitzer Kapuzenschnabel, kaltes Augenlicht, kein Mundtuch."""
	c = Kit(Hero, 'b9a0ff', 1.22, coat='05040c 1a1236 3e3074 8068c4', feather='04040c 10162e 28386a 5c84c4', lining='14042c 48188c 8c3ce0 cc90ff', red='1c0630 4c1880 9040e0 d8a0ff', trouser='05040c 0e0c1a 1c1a36 3a3666', wrap='1a1830 54548a a4a8d0 eceeff', void='020206 020206 030308 05050c')
	c.P.glow('gleam', '06505c', '18c8c0', 'a0fff0')
	c.f.legs, c.f.chin, c.f.wide = 1.16, 8, 0
	legs(c, 'trouser', 'coat', None, .88, .4)
	c.both('shin*', 'wrap', lambda s: loft([(0, 0, -.6), (0, .1, -1.2), (0, .1, -1.8)], [.94, .95, .86], 1, 6))
	torso(c, 'coat', 2.1, 1.05)
	c('chest', 'wrap', loft([(1.2, -1.45, 2.9), (0, -1.85, 1.7), (-1.2, -1.2, 0)], .28, .5, 4, (.7, 0, -.7)))
	buckle(c, 'wrap', 'steel')
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		arm(c, s, 'coat', .88)
		c('hand' + n, 'wrap', loft([(0, 0, -.7), (0, 0, -1.8), (0, 0, -3.0)], [.84, .76, .54], 1, 6))
		fist(c, s, 'coat', .95)
	for r, (z, out, down, m, w) in enumerate(((3.7, 4.7, 3.7, 11, 1.05), (4.7, 3.9, 2.0, 9, 1.05))):
		for i, a in enumerate(np.linspace(-2.15, 2.15, m)):
			p = V(math.sin(a) * 1.5, math.cos(a) * .95 + .1, z)
			q = V(math.sin(a) * out, math.cos(a) * (out * .62) + .1, z - down + .5 * (i % 2))
			c('chest', 'feather', blade(p, q, w, .35, (0, 0, .8), (math.cos(a), -math.sin(a), 0), .55, .6), line=950 + r * 2 + i % 2)
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		for i, (x, l) in enumerate(((-.7, 8.8), (.4, 9.6), (1.5, 8.4), (2.5, 6.6))):
			c('tail' + n, 'feather' if i % 2 else 'coat', blade((s * x * .5, .5 - .25 * max(0, x), 1.6), (s * x * 1.35, .9 - .3 * x + .2 * (i % 2), 1.6 - l), .95, .22, (0, .3, 0), (1, 0, 0), .55, .7, 7))
		c('tail' + n, 'lining', blade((s * .3, .2, 1.0), (s * .9, .5, -6.2), 1.3, .15, (0, 0, 0), (1, 0, 0), .5, .8, 7))
	cowl(c, 'coat', 3.1)
	scarf(c, 'red', .55, False)
	hood(c, 'coat', 'lining', 'gleam', .75, 1.0)
	return c


def haupt(Hero):
	"""Wolfshaupt als Kapuze: Ohren und Schnauze über schwarzem Nichts, schwerer Pelz, keine Augen."""
	c = Kit(Hero, 'ffcf8a', 1.24, fur='16141f 474a5e 8c8a9e dcd8e2', coat='0c0a10 2a1c1c 4e3428 84603e', red='2a0410 7a1020 c0242c f86848', trouser='0a0a14 1a1e2c 303850 56628a', lining='0c0a10 241820 3c2830 5c4040', void='020206 020206 030308 05050c')
	c.f.legs, c.f.chin, c.f.wide = 1.08, 6, .4
	legs(c, 'trouser', 'coat', 'fur', 1.12, .4)
	torso(c, 'coat', 2.7, 1.4, .74)
	for s in (1, -1):
		c('chest', 'leather', loft([(s * 1.6, -1.6, 3.2), (0, -2.05, 1.7), (-s * 1.5, -1.35, -.2)], .34, .5, 4, (.7, 0, s * .7)))
	buckle(c, 'leather', 'steel')
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		arm(c, s, 'skin', 1.2)
		c('hand' + n, 'leather', loft([(0, 0, -.5), (0, 0, -1.6), (0, 0, -3.0)], [1.05, .96, .7], 1, 6))
		c('hand' + n, 'steel', loft([(0, 0, -.45), (0, 0, -.9)], [1.13, 1.1], 1, 6))
		fist(c, s, 'leather', 1.1)
	for r, (z, out, down, m) in enumerate(((4.5, 4.5, 2.1, 13), (5.0, 3.3, 1.4, 9))):
		for i, a in enumerate(np.linspace(-2.7, 2.7, m)):
			p = V(math.sin(a) * 1.7, math.cos(a) * 1.0 + .1, z)
			o = V(math.sin(a) * out, math.cos(a) * out * .56 + .1, z - down - .5 * (i % 2))
			c('chest', 'fur', blade(p, o, 1.1, .6, (0, 0, .8), (math.cos(a), -math.sin(a), 0), .4, .8), line=950 + r)
	c.cloth('fur', 'chest', lambda u, v: ((u - .5) * (4.6 - 1.4 * v), 1.6 + .5 * v + .3 * zig(u * TAU * 2.5), 4.0 - 5.6 * v), 13, 4, spikes(5, .45, 2), 'coat')
	for s in (1, -1):
		tail(c, s, 'fur', 'coat', 7.4, .95, .45, .8)
		front(c, s, 'coat', 3.8)
	scarf(c, 'red', .75, False)
	hood(c, 'fur', 'lining', None, 0, .3)
	# Schnauze, Fänge, Ohren und geschlossene Augen des Wolfs auf der Kapuze
	c.head('fur', sym((.72, -1.6, 2.35), (.42, -2.95, 2.15), (.34, -3.0, 2.55), (.75, -1.2, 3.0), (.5, -.4, 3.35), (.95, -.4, 2.8)), line=963)
	c.head('dark', sym((.3, -2.85, 2.62), (.26, -3.15, 2.5), (.3, -3.08, 2.25), (0, -3.2, 2.4)))
	for s in (1, -1):
		c.head('fur', hull([(s * x, y, z) for x, y, z in ((.35, -.2, 3.1), (1.2, -.1, 2.7), (.7, .6, 2.9), (1.25, .1, 4.5))]), line=964 + s)
		c.head('lining', hull([(s * x, y, z) for x, y, z in ((.55, -.24, 3.15), (1.08, -.2, 2.95), (.8, -.05, 3.0), (1.18, -.02, 4.1))]))
		c.head('dark', hull([(s * x, y, z) for x, y, z in ((.4, -1.75, 2.72), (.85, -1.2, 2.95), (.86, -1.25, 2.78), (.5, -1.75, 2.6), (.4, -1.2, 2.6))]))
		c.head('shirt', blade((s * .42, -2.7, 2.2), (s * .44, -2.75, 1.45), .2, .8), blade((s * .62, -2.1, 2.2), (s * .66, -2.1, 1.65), .17, .8))
	return c


LOOKS = dict(sturm=sturm, wolf=wolf, dreispitz=dreispitz, rabe=rabe, elfenbein=elfenbein, glut=glut, feder=feder, haupt=haupt)


def adapt(f, R, T):
	"""Andere Proportionen auf dem alten Skelett: längere Beine, breitere Schultern, Kinn höher."""
	T = dict(T)
	R = dict(R)
	q = f.legs
	low = min(T['boot1'][2], T['boot-1'][2])
	for n in ('1', '-1'):
		h, k, a = T['thigh' + n], T['shin' + n], T['boot' + n]
		T['shin' + n] = h + (k - h) * q
		T['boot' + n] = T['shin' + n] + (a - k) * q
	up = V(0, 0, low - min(T['boot1'][2], T['boot-1'][2]))
	side = R['chest'] @ V(f.wide, 0, 0)
	for b in T:
		if b != 'world':
			T[b] = T[b] + up
	for s, bones in ((1, ('arm1', 'hand1')), (-1, ('arm-1', 'hand-1', 'sabre'))):
		for b in bones:
			if b in T:
				T[b] = T[b] + side * s
	R['head'] = R['head'] @ euler(-f.chin, 0, 0)
	return R, T


def build(name, Hero):
	class Tall(Hero):
		def solve(self, pose):
			return adapt(self, *super().solve(pose))
	c = LOOKS[name](Tall)
	return c.f, c.P
