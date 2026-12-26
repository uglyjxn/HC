"""Rendert einzelne Requisiten als freigestellte Bilder: Laternen, Stationen, Begegnungen, Hof.

python tools/atelier/sprites.py [Name ...]
Zwei Bildpunkte je Spielpunkt. Die Unterkante liegt FOOT Spielpunkte unter dem Fußpunkt, der Fußpunkt in der Bildmitte.
"""
import math
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
sys.path.append(str(HERE))
import ink  # noqa: E402
import pieces as P  # noqa: E402
import plan  # noqa: E402
import props  # noqa: E402
import stage  # noqa: E402
from mathutils import Matrix  # noqa: E402
from mesh import TAU, Shape  # noqa: E402
from props import BRASS, IRON2, WOOD, beam, pick, rect  # noqa: E402
from room import Ctx  # noqa: E402

ROOT = HERE.parent.parent
FOOT = 110
HUES = {
	'old_town': dict(mond='6a90d8', A='34f0b4', B='ffa848', fuell='5a68b8'),
	'catacombs': dict(mond='8a78d8', A='ffa040', B='ffc060', fuell='5a58a8'),
	'sewers': dict(mond='50b0b8', A='70ffb8', B='ffb850', fuell='3a7088'),
	'rot': dict(mond='8a70d0', A='ff5a60', B='ff4a50', fuell='5a58a8'),
	'violett': dict(mond='6a80d8', A='a884ff', B='ffb850', fuell='5a50b8'),
	'spiegel': dict(mond='7a80d8', A='6aa0ff', B='ffb850', fuell='4a58b0'),
	'seele': dict(mond='50b0c8', A='70d0ff', B='ffb850', fuell='3a6090'),
	'silber': dict(mond='70b8d0', A='7fe9e4', B='7fe9e4', fuell='4a68a8'),
}


def candelabra(c):
	"""Fünfarmiger Standleuchter mit dicken Kerzen."""
	s = c.q
	for i in range(3):
		a = TAU * i / 3 + .5
		s.tube([(0, 0, .3), (math.cos(a) * .2, math.sin(a) * .2, .2), (math.cos(a) * .32, math.sin(a) * .32, 0)], .035, IRON2, 7)
	s.lathe([(.06, .2), (.09, .32), (.04, .42), (.04, .9), (.08, .97), (.04, 1.05), (.04, 1.35), (.09, 1.42), (.02, 1.5)], '4a4034', 10)
	for i in range(5):
		x = (i - 2) * .24
		z = 1.62 - abs(i - 2) * .1
		if i != 2:
			s.tube([(0, 0, 1.2), (x * .6, 0, 1.15), (x, 0, z - .16), (x, 0, z)], .028, '4a4034', 7)
		with s.push((x, 0, z)):
			s.lathe([(.02, -.14), (.1, -.03), (.11, 0), (.055, .01), (.05, .24 + .05 * (i % 2))], ['4a4034', 'd8cba4'][1], 10)
		c.flame(x, 0, z + .26 + .05 * (i % 2), 'A')
	c.light('A', 0, -.3, 2.1, 120)
	return rect(.6, .6)


def rack(c):
	"""Waffenständer: Speer, Schwert, Armbrust und Rundschild am Holzrahmen."""
	s = c.q
	for x in (-.95, .95):
		beam(s, (x, 0, 0), (x, 0, 1.75), .15, WOOD[1])
		beam(s, (x, -.42, .06), (x, .42, .06), .16, WOOD[0])
	for z in (.55, 1.4):
		beam(s, (-1.08, 0, z), (1.08, 0, z), .13, WOOD[3])
	c.l.prism([(-1.2, 1.72), (1.2, 1.72), (0, 2.1)], -.16, .16, '3c3a4a')
	# Speer
	s.tube([(-.72, -.2, .05), (-.62, -.12, 1.9)], .032, WOOD[3], 7)
	s.hull([(-.62 + x, -.12 + y, z) for x, y, z in ((0, 0, 2.4), (-.1, 0, 2.02), (.1, 0, 2.02), (0, .03, 2.0), (0, -.04, 2.05), (0, 0, 1.86))], 'c8d8dc')
	# Schwert
	s.prism([(-.3, .45), (-.2, .45), (-.2, 1.5), (-.25, 1.62), (-.3, 1.5)], -.16, -.12, 'd0dce0')
	s.box((-.42, -.19, .4), (-.08, -.09, .46), BRASS, .01)
	s.tube([(-.25, -.14, .4), (-.25, -.14, .16)], .035, '5a3428', 7)
	# Schild
	with s.push((.3, -.16, 1.0)):
		s.push((0, 0, 0), 0, 0, 0)
		s.at.pop()
		s.ring((0, 0, 0), .44, .05, BRASS, 'y', 28)
		s.prism([(math.cos(a) * .42, math.sin(a) * .42) for a in np.linspace(0, TAU, 25)[:-1]], -.03, .03, '3c5a7a')
		for i in range(8):
			a = TAU * i / 8
			s.tube([(0, -.05, 0), (math.cos(a) * .42, -.04, math.sin(a) * .42)], .022, BRASS, 5)
		s.hull([(math.cos(a) * .12, -.03, math.sin(a) * .12) for a in np.linspace(0, TAU, 11)[:-1]] + [(0, -.16, 0)], 'd8b468')
	# Büchse
	s.tube([(.84, -.2, .1), (.76, -.12, 1.85)], .04, '3a4450', 8)
	s.prism([(.72, .1), (.95, .06), (.9, .62), (.78, .62)], -.24, -.14, WOOD[2])
	return rect(2.3, .9)


def saucer(c):
	"""Untertasse als Trittstein, flach von oben."""
	s = c.q
	s.lathe([(.3, 0), (.62, .03), (.8, .09), (.82, .11), (.78, .11), (.6, .05), (.34, .03), (.3, .06), (.27, .03), (.01, .03)], 'dfe6da', 52, close=False)
	s.lathe([(.71, .088), (.775, .115)], '2c6c80', 52, close=False)
	s.lathe([(.36, .036), (.4, .038)], '2c6c80', 40, close=False)
	for i in range(13):
		a = TAU * i / 13
		s.slab([(math.cos(a + t) * q, math.sin(a + t) * q) for q, t in ((.45, 0), (.56, -.1), (.67, 0), (.56, .1))], .05, .085, '3c8a9a', .04)
	return rect(1.6, 1.6)


# Name -> (Bauteil, Werte, Farben, Drehung)
def workbench(c):
	"""Heinzelmanns Werkbank: Schraubstock mit leuchtendem Segen, Zahnräder, Hängelampe, Zipfelmütze am Haken."""
	s = c.q
	for x in (-1.15, 1.15):
		for y in (-.42, .42):
			beam(s, (x, y, 0), (x, y, .86), .17, WOOD[0])
	s.box((-1.4, -.62, .84), (1.4, .62, 1.0), WOOD[3], .03)
	s.box((-1.15, -.44, .22), (1.15, .44, .3), WOOD[1], .02)
	for x, h, col in ((-.8, .34, '8a3a34'), (-.35, .26, '3f6a58'), (.3, .4, WOOD[2]), (.8, .22, '6a5a78')):
		s.box((x - .2, -.36, .3), (x + .2, .3, .3 + h), col, .03)
	# Rückwand mit Werkzeug und Mütze
	for x in (-1.25, 1.25):
		beam(s, (x, .55, 1.0), (x, .55, 2.35), .12, WOOD[1])
	for z in (1.35, 1.65, 1.95, 2.25):
		s.box((-1.3, .52, z - .13), (1.3, .62, z + .12), pick(s, WOOD), .02)
	for x, z in ((-.95, 1.95), (-.6, 1.9)):
		s.tube([(x, .46, z - .5), (x, .46, z)], .03, WOOD[3], 6)
		s.box((x - .13, .38, z), (x + .13, .52, z + .12), IRON2, .02)
	s.tube([(-.2, .44, 2.1), (-.1, .44, 1.75), (0, .44, 2.1)], .025, BRASS, 6)
	s.hull([(.5, .45, 2.2), (.95, .45, 2.2), (.45, .3, 1.75), (1.0, .3, 1.75), (.72, .2, 1.7), (.72, .5, 1.7)], 'c8332c')
	s.tube([(.72, .36, 2.15), (.8, .3, 2.38), (1.0, .26, 2.32), (1.08, .24, 2.1)], [.15, .11, .07, .04], 'c8332c', 7)
	with s.push((1.08, .24, 2.0)):
		s.lathe([(.02, 0), (.08, .06), (.02, .14)], 'e8ecf4', 8)
	# Schraubstock mit Segen
	s.box((.2, -.42, 1.0), (.8, -.02, 1.1), IRON2, .02)
	for x in (.24, .68):
		s.box((x, -.38, 1.1), (x + .1, -.06, 1.34), IRON2, .02)
	s.tube([(.78, -.22, 1.24), (1.06, -.22, 1.24)], .035, IRON2, 6)
	c.g.hull([(.51, -.22, 1.95), (.68, -.22, 1.55), (.34, -.22, 1.55), (.51, -.36, 1.55), (.51, -.08, 1.55), (.51, -.22, 1.2)], c.core('A', .85))
	c.light('A', .5, -.6, 1.6, 90)
	# Zahnräder und Hammer
	for x, y, r in ((-.95, -.28, .24), (-.62, -.4, .15)):
		with s.push((x, y, 1.02 + r), 0, 0, 0):
			s.prism([(math.cos(a) * r * (1 if i % 4 < 2 else .78), math.sin(a) * r * (1 if i % 4 < 2 else .78)) for i, a in enumerate(np.linspace(0, TAU, 37)[:-1])], -.04, .04, BRASS)
			s.prism([(math.cos(a) * r * .3, math.sin(a) * r * .3) for a in np.linspace(0, TAU, 9)[:-1]], -.06, .06, '3a2a20')
	s.tube([(-.35, -.3, 1.04), (.05, -.38, 1.04)], .03, WOOD[3], 6)
	s.box((-.45, -.42, 1.0), (-.3, -.16, 1.12), IRON2, .02)
	c.flame(-1.15, -.45, 1.16, 'B', .9)
	with s.push((-1.15, -.45, 1.0)):
		s.lathe([(.07, 0), (.055, .14)], 'd8cba4', 9)
	c.light('B', -1.1, -.7, 1.5, 110)
	return rect(2.8, 1.2)


def grave_dog(c):
	"""Frisches Grab ohne Namen, darauf schläft ein kalbsgroßer schwarzer Hund."""
	s = c.q
	s.hull([(math.cos(a) * 1.55 * k, math.sin(a) * .85 * k, z) for a in np.linspace(0, TAU, 15)[:-1] for k, z in ((1, 0), (.86, .24), (.5, .38))], '4a3430')
	for i in range(14):
		a = s.u(0, TAU)
		with s.push((math.cos(a) * s.u(1.2, 1.65), math.sin(a) * s.u(.7, .95), .02)):
			s.stone((-.1, -.08, 0), (.1, .08, .12), '5a4038', .03, .02, .5)
	# Stein
	s.prism([(-.62, .2), (.62, .2), (.62, 1.75), (.42, 2.1), (0, 2.3), (-.42, 2.1), (-.62, 1.75)], .72, .98, '7886a4')
	s.prism([(-.48, .3), (.48, .3), (.48, 1.68), (.32, 1.96), (0, 2.12), (-.32, 1.96), (-.48, 1.68)], .68, .73, '92a0ba')
	s.box((-.06, .62, 1.35), (.06, .7, 1.9), '66728e', .01)
	s.box((-.2, .62, 1.62), (.2, .7, 1.73), '66728e', .01)
	fur, dark = '34344e', '1c1c2a'
	# Leib: großer Bogen von der Hüfte zum Hals
	s.tube([(1.05, .1, .5), (.72, .14, .66), (.2, .12, .74), (-.3, .02, .68)], [.36, .46, .46, .36], fur, 9)
	s.hull([(.75, -.25, .3), (1.35, -.1, .3), (1.25, .4, .3), (.8, -.2, .72), (1.2, .1, .8), (.9, -.42, .3)], fur)
	s.tube([(1.3, .1, .42), (1.45, -.3, .32), (1.1, -.62, .3), (.6, -.7, .32)], [.13, .13, .11, .03], dark, 7)
	for i in range(7):
		x = .95 - i * .2
		s.hull([(x, .1, 1.06 - .02 * i), (x + .16, .14, 1.05 - .02 * i), (x + .2, .16, 1.32 - .03 * abs(i - 3)), (x + .08, .2, 1.05)], dark)
	for y in (-.5, -.16):
		s.tube([(-.3, y + .1, .5), (-.75, y - .1, .42), (-1.05, y - .14, .4)], [.17, .14, .14], fur, 7)
		for j in (-1, 0, 1):
			s.tube([(-1.14, y - .14 + j * .07, .39), (-1.27, y - .15 + j * .08, .34)], [.03, .008], 'd8ccb0', 5)
	# Kopf auf den Pfoten, blickt nach vorn
	with s.push((-.72, -.36, .74), -26, s=1.18):
		s.hull([(q * x, y, z) for q in (1, -1) for x, y, z in ((.27, .2, .2), (.3, .12, -.06), (.2, -.2, .16), (.24, -.16, -.12), (.1, .1, .3))], fur)
		s.hull([(q * x, y, z) for q in (1, -1) for x, y, z in ((.16, -.14, .1), (.19, -.14, -.14), (.11, -.52, -.02), (.12, -.5, -.15))], fur)
		s.hull([(q * x, y, z) for q in (1, -1) for x, y, z in ((.08, -.5, .02), (.05, -.58, -.05), (.05, -.45, .03))], '0c0c14')
		for q in (1, -1):
			s.hull([(q * .1, .1, .26), (q * .28, .1, .2), (q * .22, .2, .2), (q * (.3 if q > 0 else .42), .1, .62 if q > 0 else .46)], dark)
	with c.g.push((-.72, -.36, .74), -26, s=1.18):
		c.g.hull([(.05, -.26, .11), (.24, -.22, .2), (.22, -.22, .06), (.13, -.28, .05), (.13, -.1, .12)], c.core('B', .85))
		c.g.hull([(-.06, -.24, .09), (-.22, -.21, .12), (-.21, -.21, .1), (-.13, -.1, .1)], c.core('B', .85))
	# Grablicht
	with s.push((1.5, -.62, 0)):
		s.lathe([(.1, 0), (.12, .16), (.09, .3)], '8a2c34', 9)
	c.flame(1.5, -.62, .34, 'B', .8)
	c.light('B', 1.5, -.9, .7, 70)
	return rect(3.2, 1.9)


def wisp_train(c):
	"""Der Zug der Irrlichter: ein Stab mit Fähnchen, darum sechs schwebende Flammen mit Goldbeuteln."""
	s = c.q
	s.lathe([(.34, 0), (.3, .1), (.1, .16)], '66728e', 9)
	beam(s, (0, 0, .1), (0, 0, 2.5), .09, WOOD[1])
	s.tube([(-.7, 0, 2.38), (0, 0, 2.5), (.7, 0, 2.38)], .035, BRASS, 6)
	s.prism([(.08, 1.55), (.95, 1.72), (.72, 1.93), (.95, 2.15), (.08, 2.32)], -.02, .02, '6a4ab0')
	for x, y, z, k in ((-.72, -.1, 1.55, 1.0), (.62, -.5, 1.0, 1.15), (-.45, -.75, .75, 1.25), (-1.25, .25, 1.0, .95), (1.3, .2, 1.35, .95), (.15, .3, 2.75, .8)):
		q = 1 if x < 0 else -1
		c.g.tube([(x, y, z - .17 * k), (x, y, z - .1 * k), (x, y, z + .06 * k), (x + .03 * q, y, z + .24 * k), (x - .03 * q, y, z + .42 * k), (x + .06 * q, y, z + .62 * k)], [.05 * k, .15 * k, .19 * k, .13 * k, .07 * k, .005], c.core('A', .72), 12)
		for d in (-1, 1):
			c.g.tube([(x + d * .1 * k, y, z - .06 * k), (x + d * .22 * k, y, z + .1 * k), (x + d * .2 * k, y, z + .34 * k)], [.08 * k, .07 * k, .005], c.core('A', .72), 8)
		c.g.hull([(x + math.cos(a) * .12 * k, y - .17 * k, z + .02 + math.sin(a) * .12 * k) for a in np.linspace(0, TAU, 9)[:-1]] + [(x, y - .22 * k, z + .02), (x, y - .1, z)], 'ffffff')
		for d in (-1, 1):
			s.hull([(x + d * .045 * k + a, y - .24 * k, z + .04 * k + b) for a, b in ((.018, 0), (-.018, 0), (0, .04), (0, -.04))] + [(x + d * .045 * k, y - .2 * k, z + .04)], '14101c')
		c.light('A', x, y - .3, z, 45)
		if z < 2:
			s.tube([(x, y, z - .14 * k), (x, y, z - .34 * k)], .012, 'b8904c', 4)
			with s.push((x, y, z - .62 * k), s=k):
				s.lathe([(.07, 0), (.15, .07), (.13, .18), (.05, .26), (.09, .32)], 'a8783c', 9)
				s.prism([(math.cos(a) * .05, .12 + math.sin(a) * .05) for a in np.linspace(0, TAU, 9)[:-1]], -.16, -.1, 'f0c050')
	return rect(1, 1)


def puppets(c):
	"""Puppentheater: Bude mit Samtvorhang, zwei Puppen an Fäden, Kerzen an der Rampe."""
	s = c.q
	s.box((-1.25, -.5, 0), (1.25, .5, .95), '6a3024', .03)
	for x in (-.8, 0, .8):
		s.box((x - .32, -.55, .15), (x + .32, -.48, .78), '8a4430', .02)
	s.box((-1.38, -.72, .92), (1.38, .55, 1.06), WOOD[3], .02)
	for x in (-1.18, 1.18):
		s.box((x - .11, -.45, 1.0), (x + .11, -.2, 2.75), '7a3828', .02)
		s.box((x - .13, -.47, 1.0), (x + .13, -.18, 1.12), BRASS, .01)
	s.box((-1.1, .3, 1.0), (1.1, .4, 2.7), '1c2a5a', .01)
	s.prism([(math.cos(a) * .2 + .55, 2.2 + math.sin(a) * .2) for a in np.linspace(0, TAU, 13)[:-1]], .26, .3, 'f4d890')
	for x, h in ((-.8, 1.7), (-.35, 1.95), (.3, 1.6), (.85, 1.75)):
		s.prism([(x - .2, 1.05), (x + .2, 1.05), (x + .2, h), (x, h + .3), (x - .2, h)], .2, .24, '2c2440')
	for q in (1, -1):
		for i in range(4):
			x = q * (1.02 - .15 * i)
			s.tube([(x, -.3 - .04 * (i % 2), 2.6), (x + q * .05 * i, -.32, 1.9), (q * (1.06 - .05 * i), -.36, 1.62), (q * (1.04 - .1 * i), -.3, 1.06)], [.09, .09, .05, .08], ('b82434', '8a1828')[i % 2], 7)
		s.tube([(q * .9, -.44, 1.62), (q * 1.14, -.42, 1.6)], .045, BRASS, 6)
	for x in np.linspace(-.95, .95, 7):
		s.hull([(x - .16, -.42, 2.68), (x + .16, -.42, 2.68), (x + .14, -.44, 2.45), (x - .14, -.44, 2.45), (x, -.46, 2.24), (x, -.36, 2.5)], 'c42c3c')
	s.box((-1.38, -.52, 2.66), (1.38, .42, 2.86), '7a3828', .02)
	s.prism([(-1.45, 2.86), (1.45, 2.86), (.55, 3.1), (.35, 3.36), (-.35, 3.36), (-.55, 3.1)], -.3, .2, '8a4430')
	c.l.prism([(-1.48, 2.86), (1.48, 2.86), (.6, 3.13), (-.6, 3.13)], .0, .2, '9aa0c0')
	s.prism([(math.cos(a) * .2, 3.1 + math.sin(a) * .2) for a in np.linspace(0, TAU, 13)[:-1]], -.38, -.3, BRASS)
	s.prism([(-.09, 3.2), (.09, 3.2), (.12, 3.08), (.06, 2.98), (-.06, 2.98), (-.12, 3.08)], -.42, -.37, 'e8dcc0')
	# Elias aus Holz und sein Wiedergänger
	for x, coat, head, tilt in ((-.38, '1e6a70', 'd8a468', -8), (.4, '34344c', '6a9a50', 9)):
		with s.push((x, -.12, 1.2), 0, 0, tilt):
			s.hull([(-.2, -.08, 0), (.2, -.08, 0), (.2, .08, 0), (-.2, .08, 0), (.13, -.06, .4), (-.13, -.06, .4), (.13, .06, .4), (-.13, .06, .4)], coat)
			with s.push((0, 0, .42)):
				s.lathe([(.1, 0), (.15, .08), (.14, .24), (.08, .32)], head, 10)
			s.tube([(-.12, -.02, .34), (-.3, -.04, .48), (-.34, -.04, .66)], .04, head, 6)
			s.tube([(.12, -.02, .34), (.3, -.06, .3), (.4, -.08, .42)], .04, head, 6)
			for q in (1, -1):
				s.box((q * .055 - .022, -.16, .6), (q * .055 + .022, -.12, .65), '14101c' if x < 0 else 'ff5040', .005)
			if x < 0:
				s.slab([(math.cos(a) * .27, math.sin(a) * .2) for a in np.linspace(0, TAU, 15)[:-1]], .7, .73, '262c46')
				with s.push((0, 0, .73)):
					s.lathe([(.14, 0), (.11, .17)], '262c46', 10)
				s.tube([(.1, -.04, .78), (.24, 0, .98)], [.035, .01], 'd8342c', 5)
				s.box((-.14, -.12, .38), (.14, .1, .46), 'c8302c', .02)
			for q in (-.33, .39):
				s.tube([(q, -.04, .6), (q * .9, 0, 1.4)], .006, 'e8dcc0', 3)
	for x in (-1.0, -.5, 0, .5, 1.0):
		with s.push((x, -.62, 1.05)):
			s.lathe([(.05, 0), (.04, .1)], 'd8cba4', 8)
		c.flame(x, -.62, 1.17, 'B', .7)
	c.light('B', 0, -.75, 1.5, 150)
	c.light('B', 0, -1.3, 1.2, 80)
	return rect(2.8, 1.4)


def pin(s, x, y, z=0.0, k=1.0, king=False):
	"""Ein Kegel aus Knochen."""
	with s.push((x, y, z), s=k):
		s.lathe([(.1, 0), (.15, .05), (.19, .26), (.16, .42), (.075, .6), (.07, .66), (.12, .72), (.125, .82), (.08, .92), (.03, .95)], 'e4d8bc', 14)
		for h, r in ((.55, .1), (.61, .085)):
			s.ring((0, 0, h), r, .014, 'b03030', 'z', 14)
		if king:
			s.ring((0, 0, .86), .125, .03, BRASS, 'z', 12)
			for i in range(6):
				a = TAU * i / 6
				s.tube([(math.cos(a) * .12, math.sin(a) * .12, .88), (math.cos(a) * .15, math.sin(a) * .15, 1.04)], [.03, .006], BRASS, 5)


def skittles(c):
	"""Kegelbahn der Gebeine: Bohlen mit neun Kegeln, davor die Kugel auf ihrem Kissen."""
	s = c.q
	for i in range(9):
		s.box((-1.2 + i * .27, -.95, 0), (-.95 + i * .27, .95, .1), pick(s, WOOD), .02)
	s.box((-1.3, .92, 0), (1.35, 1.06, .75), WOOD[1], .03)
	for x in (-.9, 0, .9):
		s.box((x - .12, .84, .5), (x + .12, .94, .72), 'e8dcc0', .02)
	d = .4
	for row, n in enumerate((1, 2, 3, 2, 1)):
		for i in range(n):
			pin(s, (i - (n - 1) / 2) * d * 1.15 + .15, (row - 2) * d * .78 + .12, .1, .82, row == 2 and i == 1)
	with s.push((-.85, -.72, .1)):
		s.lathe([(.26, 0), (.3, .06), (.24, .14)], '8a2c34', 10)
	props.skull(s, -.85, -.74, .22, 1.35, -18)
	for x, y in ((-1.35, .75), (1.42, -.5)):
		with s.push((x, y, 0)):
			s.lathe([(.12, 0), (.09, .06), (.08, .42)], 'd8cba4', 9)
		c.flame(x, y, .46, 'A', .9)
		c.light('A', x, y - .3, .8, 80)
	return rect(2.8, 2.1)


def mirror(c):
	"""Standspiegel mit Rabenfedern. Das Glas leuchtet kalt, darin steht ein Umriss mit Kapuze."""
	s = c.q
	for x in (-.85, .85):
		s.tube([(x, -.45, .04), (x, 0, .22), (x, .45, .04)], .07, '3a2a30', 7)
		beam(s, (x, 0, .1), (x, 0, 1.75), .11, '3a2a30')
		with s.push((x, 0, 1.75)):
			s.lathe([(.05, 0), (.1, .08), (.02, .22)], BRASS, 9)
	E = lambda a, k=1.0: (math.cos(a) * .7 * k, 1.5 + math.sin(a) * 1.2 * k)
	s.prism([E(a, 1.06) for a in np.linspace(0, TAU, 33)[:-1]], .0, .08, '2a2030')
	s.tube([(E(a, 1.04)[0], -.03, E(a, 1.04)[1]) for a in np.linspace(0, TAU, 37)], .085, BRASS, 8)
	c.g.prism([E(a, .96) for a in np.linspace(0, TAU, 33)[:-1]], -.05, -.02, '2c58b8')
	c.g.prism([E(a, .96) for a in (2.0, 2.35, 5.0, 5.35)], -.06, -.055, '5c98e8')
	# Schattenriss: Mantel, Kragen, spitze Kapuze, darin nur Schwarz und zwei Augen
	s.hull([(-.42, -.08, .62), (.42, -.08, .62), (-.36, -.08, 1.42), (.36, -.08, 1.42), (-.1, -.1, 1.6), (.1, -.1, 1.6), (0, -.12, 1.0)], '141c38')
	s.hull([(-.3, -.12, 1.5), (.3, -.12, 1.5), (-.17, -.13, 1.68), (.17, -.13, 1.68), (0, -.17, 1.32)], '6a2c50')
	s.hull([(-.21, -.13, 1.6), (.21, -.13, 1.6), (-.25, -.13, 1.9), (.25, -.13, 1.9), (-.12, -.13, 2.14), (.16, -.13, 2.12), (.05, -.13, 2.28), (0, -.17, 1.8)], '7a3258')
	c.g.hull([(-.12, -.2, 1.64), (.12, -.2, 1.64), (-.15, -.2, 1.86), (.15, -.2, 1.86), (0, -.2, 2.04), (0, -.19, 1.8)], '04060c')
	for q in (1, -1):
		c.g.hull([(q * .025, -.23, 1.79), (q * .11, -.22, 1.85), (q * .1, -.22, 1.79), (q * .05, -.22, 1.76)], 'e8f4ff')
	for i in range(18):
		a = TAU * (i + .5) / 18
		if abs(math.cos(a)) < .3:
			continue
		p, q = E(a, 1.1), E(a + .12 * (1 if math.sin(a) * math.cos(a) > 0 else -1), 1.34)
		n = np.array([-(q[1] - p[1]), q[0] - p[0]]) * .28
		m = np.array(p) * .5 + np.array(q) * .5
		s.hull([(p[0], -.02, p[1]), (q[0], 0, q[1]), (m[0] + n[0], 0, m[1] + n[1]), (m[0] - n[0], 0, m[1] - n[1]), (m[0], -.07, m[1])], ('3c4468', '262c46')[i % 2])
	s.hull([(-.2, -.1, 2.92), (.2, -.1, 2.92), (0, -.12, 2.72), (0, -.05, 2.9)], BRASS)
	s.hull([(-.2, -.1, 2.52), (.2, -.1, 2.52), (0, -.12, 2.74), (0, -.05, 2.55)], BRASS)
	c.light('A', 0, -.8, 1.5, 200)
	return rect(1.9, 1)


def ferry(c):
	"""Der Kahn des Fährmanns: er selbst mit Stange und Laterne, vorn eine Kiste feuchter Münzen."""
	s = c.q
	ribs = [(-1.75, .12, .75), (-1.3, .42, .52), (-.5, .56, .42), (.5, .56, .42), (1.3, .42, .52), (1.8, .1, .82)]
	for (a, w, h), (b, u, k) in zip(ribs, ribs[1:]):
		for q in (1, -1):
			for j in range(3):
				t, v = j / 3, (j + 1) / 3
				s.hull([(a, q * w * (.55 + .45 * t), h * t), (a, q * w * (.55 + .45 * v), h * v), (b, q * u * (.55 + .45 * t), k * t), (b, q * u * (.55 + .45 * v), k * v), (a, q * w * (.55 + .45 * t) - q * .05, h * t), (b, q * u * (.55 + .45 * t) - q * .05, k * t), (a, q * w * (.55 + .45 * v) - q * .05, h * v), (b, q * u * (.55 + .45 * v) - q * .05, k * v)], pick(s, WOOD))
			s.tube([(a, q * w, h), (b, q * u, k)], .05, WOOD[3], 6)
		s.hull([(a, w * .5, .03), (a, -w * .5, .03), (b, u * .5, .03), (b, -u * .5, .03), (a, w * .5, .09), (a, -w * .5, .09), (b, u * .5, .09), (b, -u * .5, .09)], WOOD[0])
	s.tube([(1.78, 0, .78), (1.95, 0, 1.15), (1.8, 0, 1.4), (1.62, 0, 1.28)], [.08, .07, .06, .03], WOOD[1], 7)
	s.box((-.75, -.42, .36), (-.55, .42, .44), WOOD[2], .02)
	# Gestalt
	with s.push((.42, .05, .1)):
		s.lathe([(.42, 0), (.36, .5), (.3, 1.0), (.33, 1.35), (.16, 1.55)], '1c5058', 10, lump=.05)
		s.hull([(-.36, -.16, 1.45), (.36, -.16, 1.45), (-.34, .2, 1.42), (.34, .2, 1.42), (-.42, 0, 1.15), (.42, 0, 1.15), (0, -.32, 1.1), (0, 0, 1.6)], '246068')
		s.hull([(-.13, -.12, 1.5), (.13, -.12, 1.5), (-.15, -.1, 1.85), (.15, -.1, 1.85), (0, -.22, 1.62), (0, .14, 1.7)], 'a8c0b8')
		for x in (-.1, -.03, .05, .11):
			s.tube([(x, -.18, 1.54), (x * 1.4, -.28, 1.12 + abs(x))], [.04, .008], '3a8a58', 5)
		s.slab([(math.cos(a) * .42, math.sin(a) * .34) for a in np.linspace(0, TAU, 17)[:-1]], 1.82, 1.87, '16404a')
		with s.push((0, 0, 1.86)):
			s.lathe([(.21, 0), (.18, .16), (.06, .3)], '1c5058', 11)
			s.ring((0, 0, .04), .215, .025, 'b87c34', 'z', 14)
		s.tube([(-.3, -.1, 1.36), (-.5, -.3, 1.1), (-.42, -.46, 1.25)], .09, '1c5058', 7)
		s.tube([(.3, -.1, 1.36), (.42, -.34, 1.05), (.1, -.46, 1.0)], .09, '1c5058', 7)
	for q in (1, -1):
		c.g.hull([(.42 + q * .03, -.18, 1.84), (.42 + q * .1, -.16, 1.86), (.42 + q * .09, -.16, 1.8), (.42 + q * .05, -.1, 1.82)], c.core('A', 1.0))
	s.tube([(-.12, -.52, .15), (.04, -.42, 1.3), (.16, -.3, 2.75)], .035, WOOD[2], 7)
	# Laterne am Bug, Münzkiste
	s.tube([(1.62, 0, 1.28), (1.6, 0, 1.12)], .015, IRON2, 4)
	with s.push((1.6, 0, .74)):
		s.lathe([(.1, 0), (.12, .04), (.12, .3), (.03, .4)], IRON2, 6)
	c.g.box((1.52, -.13, .8), (1.68, .1, 1.02), c.core('A', .95))
	c.light('A', 1.6, -.4, .95, 130)
	c.light('A', .4, -.8, 1.9, 60)
	s.box((-1.2, -.25, .1), (-.78, .2, .42), WOOD[1], .02)
	for i in range(26):
		with s.push((-.99 + s.u(-.16, .16), -.03 + s.u(-.16, .16), .42 + s.u(0, .08)), s.u(0, 90), s.u(-25, 25)):
			s.lathe([(.05, 0), (.05, .016)], pick(s, ('e8b040', 'c88c30', 'f4d070')), 8)
	return rect(3.6, 1.2)


def whisper_cup(c):
	"""Mannshohe Tasse, kopfüber und vorn einen Spalt angehoben. Darunter leuchtet eine Seele."""
	s = c.q
	s.lathe([(1.15, 0), (1.1, .07), (.6, .1)], '4a6a74', 22)
	with s.push((0, 0, .16), 0, 7, -6):
		s.lathe([(.92, 0), (.86, .12), (.83, .5), (.76, .95), (.6, 1.28), (.42, 1.42), (.36, 1.42), (.39, 1.58)], 'dce4e8', 26)
		s.ring((0, 0, .03), .92, .035, BRASS, 'z', 28)
		s.ring((0, 0, 1.57), .38, .028, BRASS, 'z', 20)
		s.tube([(.74, 0, .98), (1.12, 0, 1.1), (1.32, 0, .82), (1.2, 0, .46), (.82, 0, .34)], .09, 'dce4e8', 9)
		for z, r in ((.25, .86), (1.08, .7)):
			s.tube([(math.sin(a) * r, -math.cos(a) * r, z + .05 * (i % 2)) for i, a in enumerate(np.linspace(-1.5, 1.5, 27))], .018, '3458b0', 5)
		for a0 in (-.95, .95):
			for t in np.linspace(0, TAU, 7)[:-1]:
				a, z = a0 + .13 * math.cos(t), .66 + .13 * math.sin(t)
				s.tube([(math.sin(a0) * .83, -math.cos(a0) * .83, .66), (math.sin(a) * .83, -math.cos(a) * .83, z)], [.03, .008], '3458b0', 5)
	with c.g.push((0, 0, .16), 0, 7, -6):
		for q in (1, -1):
			a = q * .2
			c.g.hull([(math.sin(a + d) * r, -math.cos(a + d) * r, .72 + z) for d, z in ((.06, 0), (-.06, 0), (0, .13), (0, -.12)) for r in (.8, .84)], '58b0f0')
		c.g.hull([(math.sin(d) * r, -math.cos(d) * r, .5 + z) for d, z in ((.08, .02), (-.08, .02), (0, -.06), (0, .04)) for r in (.8, .85)], '58b0f0')
	for i in range(7):
		a = -1.2 + i * .4
		c.g.hull([(math.sin(a) * .9 - .07, -math.cos(a) * .9, .1), (math.sin(a) * .9 + .07, -math.cos(a) * .9, .1), (math.sin(a) * .9, -math.cos(a) * .9 + .1, .1), (math.sin(a) * 1.12, -math.cos(a) * 1.12, .3 + .12 * (i % 2))], c.core('A', .85))
	c.light('A', 0, -1.1, .3, 160)
	for x, z, k in ((-.3, 2.1, 1), (.15, 2.4, .8), (-.05, 2.75, .6)):
		c.g.hull([(x + a * k * .07, 0, z + b * k * .1) for a, b in ((1, 0), (-1, 0), (0, 1.4), (0, -.8))] + [(x, .05, z), (x, -.05, z)], c.core('A', .9))
	return rect(2.4, 2.3)


def skittle_pin(c):
	pin(c.q, 0, 0)
	c.light('A', -.5, -.8, .8, 40)
	return rect(.4, .4)


def skittle_skull(c):
	props.skull(c.q, 0, 0, .1, 2.2)
	c.light('A', -.5, -.9, .9, 50)
	return rect(.6, .6)


LIST = {
	'assets/hub/lamp': (props.lamppost, dict(group='B', h=1.75), 'old_town', 20),
	'assets/crypt/candelabra': (candelabra, {}, 'catacombs', 0),
	'assets/siele/gaslight': (props.lamppost, dict(group='A', h=1.6), 'sewers', 20),
	'assets/siele/sluice': (props.sluice, {}, 'sewers', 35),
	'assets/siele/saucer': (saucer, {}, 'sewers', 0),
	'assets/hub/rack': (rack, {}, 'old_town', 45),
	'assets/hub/bell': (props.hangbell, {}, 'old_town', 0),
	'assets/hub/carriage': (props.carriage, {}, 'old_town', 20),
	'assets/hub/fountain': (props.angel, {}, 'silber', 10),
	'district/shop': (props.counter, {}, 'old_town', 12),
	'district/rest': (props.shrine, {}, 'old_town', 30),
	'district/treasure': (props.chest, {}, 'old_town', 20),
	'district/well': (props.bloodwell, {}, 'rot', 15),
	'district/gift_boon': (props.font, {}, 'old_town', 0),
	'district/gift_anvil': (props.anvil, {}, 'old_town', 18),
	'district/event': (props.mint, {}, 'catacombs', 15),
	'district/books': (props.letters, {}, 'catacombs', 15),
	'district/ossuary': (props.court_of_bones, {}, 'old_town', 8),
	'district/feast': (props.table, {}, 'rot', 12),
	'assets/crypt/shop': (props.counter, {}, 'catacombs', 12),
	'assets/crypt/rest': (props.altar, {}, 'catacombs', 12),
	'assets/crypt/treasure': (props.chest, {}, 'catacombs', 20),
	'assets/siele/shop': (props.booth, {}, 'sewers', 12),
	'assets/siele/rest': (props.kettle, {}, 'sewers', 12),
	'assets/siele/treasure': (props.chest, {}, 'sewers', 20),
	'district/workbench': (workbench, {}, 'old_town', 14),
	'district/grave_dog': (grave_dog, {}, 'old_town', 12),
	'district/wisp_train': (wisp_train, {}, 'violett', 0),
	'district/puppets': (puppets, {}, 'rot', 10),
	'assets/crypt/skittles': (skittles, {}, 'catacombs', 24),
	'assets/crypt/mirror': (mirror, {}, 'spiegel', 14),
	'assets/crypt/skittle_pin': (skittle_pin, {}, 'catacombs', 0),
	'assets/crypt/skittle_skull': (skittle_skull, {}, 'catacombs', 0),
	'assets/siele/ferry': (ferry, {}, 'sewers', 14),
	'assets/siele/whisper_cup': (whisper_cup, {}, 'seele', 0),
}
# Bilder, die das Spiel selbst dreht oder setzt: ohne Rand um den Fußpunkt.
LOOSE = ('skittle_pin', 'skittle_skull')


def draw(name):
	fn, kw, tone, yaw = LIST[name]
	stage.PPU = 200
	stage.reset()
	Ctx.lights, Ctx.flames, Ctx.halos = [], [], []
	region = tone if tone in ('catacombs', 'sewers') else 'old_town'
	style = plan.STYLE[{'old_town': 'kirche', 'catacombs': 'gruft', 'sewers': 'klinker'}[region]]
	hue = HUES[tone]
	r = {'hue': hue, 'region': region, '_style': style, 'key': name}
	n = zlib.crc32(name.encode()) % 900
	q, l, g = Shape(n), Shape(n + 1), Shape(n + 2)
	c = Ctx(r, q, l, g, 0, 0, yaw)
	fn(c, **kw)
	for a, b, z, grp, size in Ctx.flames:
		c.at = 0, 0, 0
		g.at[-1:], keep = [], g.at[-1:]
		P.flame(g, a, -b, z, .2 * size, col='ffffff' if name == '' else c.core(grp, .95))
		g.at += keep
	pts = []
	for s, idx in ((q, 1), (l, 3), (g, 2)):
		if s.f:
			o = s.build(f'd{idx}', 10 + idx)
			o.data.materials.append(stage.material())
			o.visible_shadow = idx != 2
			v = np.empty(len(o.data.vertices) * 3)
			o.data.vertices.foreach_get('co', v)
			pts.append(v.reshape(-1, 3))
	v = np.concatenate(pts)
	x, y = v[:, 0], -(v[:, 1] * stage.PROJ + v[:, 2] * stage.UP)
	w = np.abs(x).max() + .06
	view = stage.View(-w, y.min() - .06, w, FOOT / 100)
	stage.lamp('SUN', 'mond', 2.4, (-3.2, -2.0, 7), (0, 0, 0), size=.03)
	stage.lamp('AREA', 'fuell', 300, (4, -5, 5), (0, 0, .8), size=6)
	for grp, a, b, z, e in Ctx.lights:
		stage.lamp('POINT', grp, e, (a, -b, z), size=.12)
	L = stage.layers(view, 'bild_' + name.split('/')[-1], 16)
	power = dict(mond=.75, A=.6, B=.6, fuell=.6)
	img, cov, ex = ink.draw(L, {k: (hue[k], power[k]) for k in L['light']}, snow=.35 if region == 'old_town' and tone == 'old_town' else 0, exposure=1.15, weight=1.25)
	rgb = ink.grade(img)
	# Tuscherand rundum, damit das Bild auf jedem Boden steht
	a = cv2.dilate((cov > .5).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
	a = np.maximum(cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), (0, 0), .8), a)
	inner = np.clip(cov, 0, 1)[..., None]
	rgb = (rgb * inner + np.array([5, 7, 11]) * (1 - inner)).astype(np.uint8)
	if name.endswith('saucer'):
		h, w = a.shape
		big = (w, round(h / stage.PROJ))
		rgb, a = cv2.resize(rgb, big, interpolation=cv2.INTER_CUBIC), cv2.resize(a, big)
		ys, xs = np.nonzero(a > 20)
		rgb, a = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
		side = max(a.shape)
		rgb, a = cv2.resize(rgb, (side, side)), cv2.resize(a, (side, side))
	if name.split('/')[-1] in LOOSE:
		ys, xs = np.nonzero(a > 20)
		rgb, a = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
	cv2.imwrite(str(ROOT / f'{name}.png'), np.dstack([rgb[..., ::-1], a]))
	print(name, a.shape[::-1], 'Fuß', round(view.box[3] * 100, 1), flush=True)


if __name__ == '__main__':
	for name in sys.argv[1:] or LIST:
		draw(name)
