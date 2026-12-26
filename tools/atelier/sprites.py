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
}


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
	cv2.imwrite(str(ROOT / f'{name}.png'), np.dstack([rgb[..., ::-1], a]))
	print(name, a.shape[::-1], 'Fuß', round(view.box[3] * 100, 1), flush=True)


if __name__ == '__main__':
	for name in sys.argv[1:] or LIST:
		draw(name)
