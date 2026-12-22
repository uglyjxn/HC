"""Requisiten der Katakomben unter dem Dom. Vorderkante der Grundfläche liegt bei y = 0."""
from kit import *
import models
from models import BLOCK, FLOOR, STATION, arch, chest, steps

# Unter dem Dom ist der Stein warmer Sandstein statt blauvioletter Schiefer.
SAND = {
	'stone': ('16110f 332b24 594c3b 85745a b39f7c e6d6ae', .55, .42, 1.1, 0, 0),
	'dark': ('0e0b0c 231c1a 3d322a 5b4c3c 806c52 b8a27c', .55, .42, 1.1, 0, 0),
	'pale': ('1f1814 4d4031 80705a b4a27e dccba0 fbf0cc', .4, .5, .9, 0, 0),
	'statue': ('151210 38312a 625646 8f8068 bcab88 e8dab4', .4, .5, .9, 0, 0),
	'slab': ('12120f 2c2f29 4b5044 6f7560 98997c ccc8a0', .5, .4, 1.1, 0, 0),
}


def under(make):
	"""Sandstein statt Schiefer und kein Schnee: So passt jede Requisite unter die Erde."""
	def fn():
		snow, mats = Prop.snow, dict(MATS)
		Prop.snow = lambda *a, **k: None
		MATS.update(SAND)
		try:
			return make()
		finally:
			Prop.snow = snow
			MATS.clear()
			MATS.update(mats)
	return fn


def femur(p, a, b, r=.34, mat='bone'):
	"""Oberschenkelknochen mit Gelenkköpfen."""
	a, b = V(a), V(b)
	d = unit(b - a)
	s = unit(np.cross(d, (0, 1, .01)))
	k = r * 1.25
	p.fuse(mat, [tube([a, (a + b) / 2, b], [r, r * .78, r])] + [ball(q + s * o * k * .8, k) for q in (a, b) for o in (-1, 1)], .15, .1)


def bell_body(c, r, h, rot=(0, 0, 0), thick=.6, bite=None):
	"""Glocke, c = Mitte des unteren Rands."""
	c = V(c)
	R = euler(*rot)

	def rad(t):
		return r * (.56 + .10 * (1 - t) + .34 * np.clip(1 - t, 0, 1) ** 3.2) * np.where(t > .82, np.sqrt(np.clip(1 - ((t - .82) / .18) ** 2, 0, 1)), 1)

	def fn(P):
		q = (P - c) @ R
		t = np.clip(q[:, 2] / h, 0, 1)
		w = np.hypot(q[:, 0], q[:, 1])
		outer = np.maximum(w - rad(t), np.maximum(-q[:, 2], q[:, 2] - h))
		inner = np.maximum(w - rad(np.clip(t * 1.08, 0, 1)) + thick, q[:, 2] - h + thick * 1.6)
		d = np.maximum(outer, -inner) * .8
		if bite:
			# Ausgebrochenes Stück am Rand
			b = V(bite[:3])
			d = np.maximum(d, bite[3] - np.linalg.norm((q - b) * V(1, 1, .6), axis=1) + .5 * np.sin(q[:, 0] * 2.2) * np.cos(q[:, 2] * 1.9))
		return d
	m = math.hypot(r, h)
	return Prim(fn, c - m, c + m)


# ------------------------------------------------------------------ Deckung
def bonewall():
	"""Aufgeschichtete Gebeine: Schädelreihen zwischen Lagen von Schenkelknochen."""
	p = Prop(61, rim='6fae9a', height=20)
	p.floorshadow(0, 7, 16, 9.5)
	p.each('dark', [box((0, 7, 6.6), (12.6, 5.0, 6.6), bevel=.4)], .22)
	z = .5
	for row in range(4):
		w = 13.2 - row * .5
		n = 11
		for i in range(n):
			x = -w + (i + .5) * 2 * w / n
			p.each('bone', [tube([(x - .28, 1.7, z + .5), (x - .28, 3.4, z + .5)], [.62, .4]), tube([(x + .32, 1.8, z + .62), (x + .32, 3.4, z + .6)], [.55, .4])], .13)
		z += 1.35
		if row < 3:
			m = 7
			for i in range(m):
				p.skull(-w + 1.5 + i * (2 * w - 3) / (m - 1), 2.5 + p.u(-.2, .3), z, .98, p.u(-16, 16))
			z += 2.35
	# lose Haube
	for i in range(8):
		x = -10 + i * 2.8 + p.u(-.7, .7)
		p.skull(x, p.u(4, 9), z - .3 + p.u(0, .8), p.u(.95, 1.2), p.u(-60, 60))
	for i in range(12):
		x, y, a = p.u(-10, 10), p.u(3, 10), p.u(0, math.pi)
		femur(p, (x - math.cos(a) * 2.2, y - math.sin(a) * 2, z + p.u(0, .7)), (x + math.cos(a) * 2.2, y + math.sin(a) * 2, z + p.u(.2, 1.4)))
	p.skull(.4, 6.0, z + 1.3, 1.6, -8)
	p.candles(-10.5, 1.0, 0, (2.0, 3.1), 1.3)
	p.candles(10.9, .8, 0, (2.8, 1.5), 1.3)
	p.candle(-3.4, 5.0, z + .6, 1.8, .45)
	p.candle(4.4, 4.8, z + .5, 2.4, .45)
	return p


def bishop():
	"""Hochgrab eines Domherrn mit liegender Steinfigur, Kerzen und Wurzeln."""
	p = models.tomb()
	p.ivy([(12.6, 2, 1), (12.9, 1.8, 8), (11.2, 1.6, 14), (7.5, 1.4, 16.5)], 30)
	for x in (-13.6, 13.4):
		p.skull(x, .6, 0, 1.15, x * 2)
	return p


def castoff():
	"""Fehlguss: eine gesprungene Glocke liegt auf Balken, daneben Gussform und Ziegel."""
	p = Prop(63, rim='ff9a48', height=20)
	p.floorshadow(0, 7.5, 16, 10)
	p.each('wood', [box((0, 3.0, 1.1), (13.4, 1.0, 1.1), (0, 0, 3), .15), box((0, 12, 1.1), (13.2, 1.0, 1.1), (0, 0, -2), .15)], .18)
	p.each('plank', [box((-9, 7.5, 2.7), (1.0, 7, .7), (0, 0, 4), .15), box((8.6, 7.5, 2.7), (1.0, 7, .7), (0, 0, -5), .15)], .17)
	c, rot = (-7.6, 7.4, 9.9), (8, 78, 0)
	p.fuse('verdigris', [bell_body(c, 8.0, 16.5, rot, .8, (5.4, -5.2, 1.2, 3.1))], 0, .2)
	R = euler(*rot)
	at = lambda h: V(c) + R @ V(0, 0, h)
	for h, r in ((.7, 7.9), (2.1, 6.55), (12.4, 4.75)):
		p.each('gold', [ring(at(h), R @ V(0, 0, 1), r, .3)], .15)
	p.each('void', [cyl(at(1.2), at(2.2), 6.4)], .25)
	p.each('iron', [ring(at(17.6), R @ V(1, 0, 0), 1.3, .5), tube([at(3), at(-1.6)], [.5, .6]), ball(at(-2.2), 1.6)], .15)
	p.fuse('ember', [tube([(-3.5, .8, 14), (-3.2, .4, 11), (-3.8, .5, 8.4)], [.2, .3, .12])], .1, .1)
	p.rubble(9.8, 3.4, 4, 3, 14, (.7, 1.4), 'brick')
	p.rubble(-11, 2.0, 3, 1.6, 7, (.5, 1.0), 'dark')
	p.lantern(12, 9.5, 3.3, 1.05)
	return p


def pillar():
	"""Eingestürzter Gewölbepfeiler mit Trommeln und Rippenansatz."""
	p = Prop(64, rim='6fae9a', height=26)
	p.floorshadow(0, 7.5, 16, 10)
	p.each('stone', [box((-4, 8, 1.2), (7.2, 6.4, 1.2), bevel=.3), box((-4, 8, 3.0), (6, 5.2, .8), bevel=.25)], .2)
	for i in range(5):
		o = p.u(-.35, .35)
		z = 3.8 + i * 3.5
		p.each('stone' if i % 2 else 'dark', [cyl((-4 + o, 8, z), (-4 + o, 8, z + 3.4), 3.9, 3.9, .25, 8)], .19)
		p.each('stone', [cyl((-4 + o + math.cos(a) * 3.7, 8 + math.sin(a) * 3.7, z), (-4 + o + math.cos(a) * 3.7, 8 + math.sin(a) * 3.7, z + 3.4), .95, .95, .2) for a in (-2.5, -1.57, -.65, .6)], .16)
	z = 21.3
	p.each('pale', [cyl((-4, 8, z), (-4, 8, z + 1.8), 4.4, 6.0, .3, 8)], .2)
	for _ in range(9):
		a, q = p.u(0, TAU), p.u(1, 4.6)
		p.each('stone', [box((-4 + math.cos(a) * q, 8 + math.sin(a) * q * .8, z + 2.6), (p.u(.9, 1.7), p.u(.8, 1.4), p.u(.7, 1.6)), (p.u(-18, 18), p.u(-18, 18), p.u(0, 180)), .25)], .18)
	p.fuse('stone', [cyl((5.2, 4.2, 3.4), (12.6, 7.2, 3.4), 3.5, 3.5, .3, 10)], 0, .2)
	p.each('dark', [cyl((5.0, 4.1, 3.4), (5.6, 4.3, 3.4), 2.4, 2.4, .2, 10)], .18)
	p.rubble(3, 1.6, 9, 1.6, 16, (.5, 1.3), 'stone')
	p.skull(-9.8, 1.4, 0, 1.15, 20)
	femur(p, (-7.4, .8, .4), (-4.2, 1.6, .5))
	p.candles(-1.0, 1.6, 0, (1.8, 2.8, 1.4), 1.3)
	p.ivy([(-7.6, 5.0, 2), (-7.2, 4.4, 9), (-6.4, 4.2, 15), (-7.0, 4.0, 20)], 34)
	return p


# ------------------------------------------------------------------ Freistehende Requisiten (Ursprung = Mitte des Fußes)
def candelabra():
	"""Kerzenstock aus Gebein: Wirbelsäule als Schaft, Schädel, sieben Kerzen."""
	p = Prop(71, rim='ff9a48', height=30)
	p.fuse('dark', [cyl((0, 0, 0), (0, 0, 1.4), 3.3, 2.8, .25, 8), cyl((0, 0, 1.4), (0, 0, 2.8), 2.2, 1.6, .2, 8)], 0, .16)
	p.skull(-1.7, -2.0, 1.3, .8, -20)
	p.skull(1.6, -2.1, 1.3, .8, 18)
	p.skull(0, -2.5, 1.2, .9, 0)
	for i in range(14):
		z = 3.0 + i * 1.18
		p.each('bone', [ball((0, 0, z), (.95, .85, .52))] + [spike((s * .6, 0, z), (s * 1.7, .1, z - .4), .3) for s in (-1, 1)], .11)
	p.each('iron', [cyl((0, 0, 2.6), (0, 0, 20.4), .45)], .14)
	z = 19.6
	for s in (-1, 1):
		p.fuse('bone', [tube([(0, 0, z), (s * 2.2, -.2, z - .7), (s * 4.0, 0, z + .6), (s * 4.3, 0, z + 2.0)], [.55, .42, .42, .5])], .1, .12)
		p.fuse('bone', [tube([(0, 0, z - 1.4), (s * 1.1, -1.4, z - 2.0), (s * 2.2, -2.2, z - .6), (s * 2.3, -2.2, z + .6)], [.5, .38, .38, .45])], .1, .12)
		p.each('iron', [cyl((s * 4.3, 0, z + 2.0), (s * 4.3, 0, z + 2.4), 1.0, 1.15, .08), cyl((s * 2.3, -2.2, z + .6), (s * 2.3, -2.2, z + 1.0), .95, 1.1, .08)], .11)
		p.candle(s * 4.3, 0, z + 2.4, 2.4 if s < 0 else 1.8, .6)
		p.candle(s * 2.3, -2.2, z + 1.0, 1.7 if s < 0 else 2.5, .55)
	p.skull(0, -.3, z + .4, 1.55, 0)
	p.candle(0, 0, z + 3.7, 2.8, .7)
	return p


def mourner():
	"""Kapuzenmönch aus Stein, in der Kutte nur Dunkel, in den Händen eine Schale mit Geisterlicht."""
	p = Prop(72, rim='6fd0b4', height=27)
	p.fuse('dark', [box((0, 0, 1.2), (4.8, 4.8, 1.2), (0, 0, 45), .3)], 0, .18)
	p.fuse('stone', [box((0, 0, 3.2), (3.8, 3.8, .9), (0, 0, 45), .25)], 0, .17)
	z = 4.0

	def robe(u, v):
		a = TAU * u
		r = 2.2 + 2.0 * v ** 1.4 + .32 * math.sin(a * 9) * v
		return (math.sin(a) * r, .3 - math.cos(a) * r * .85, z + 13.5 - 13.5 * v)
	p.sheet('statue', robe, 90, 22)
	p.fuse('statue', [ball((0, .3, z + 13.6), (3.3, 2.5, 2.2)), tube([(-2.7, 0, z + 13), (-3.2, -2.3, z + 9.8), (-1.2, -4.2, z + 9.4)], [1.6, 1.5, 1.1]), tube([(2.7, 0, z + 13), (3.2, -2.3, z + 9.8), (1.2, -4.2, z + 9.4)], [1.6, 1.5, 1.1])], .7, .18)
	p.fuse('statue', [ball((0, .1, z + 16.6), (2.55, 2.6, 2.7)), tube([(-2.2, 1.0, z + 15), (0, 2.6, z + 14.4), (2.2, 1.0, z + 15)], 1.3), ball((0, -2.6, z + 15.9), (1.75, 1.7, 1.95)).cut()], .5, .15)
	p.each('void', [ball((0, -1.0, z + 16), (1.75, .9, 1.9))], .14)
	p.each('ghost', [ball((s * .55, -1.75, z + 16.3), (.26, .2, .2)) for s in (-1, 1)], .06)
	p.fuse('bone', [tube([(s * 1.1, -4.4, z + 9.2), (s * .9, -5.4, z + 9.9)], .38) for s in (-1, 1)], 0, .1)
	p.fuse('iron', [ball((0, -5.0, z + 11), (2.1, 1.7, 1.5)), box((0, -5, z + 12.4), (3, 3, 1.4)).cut(), ball((0, -5, z + 11.3), (1.75, 1.35, 1.2)).cut()], 0, .13)
	p.each('ghost', [ball((0, -5.0, z + 10.7), (1.7, 1.3, .7))], .12)
	p.flame(0, -5.0, z + 11.0, 1.15, 'ghost')
	p.ivy([(-2.8, -3.0, 4), (-3.2, -3.0, 9), (-3.0, -2.2, 14)], 20)
	return p


def coffin():
	"""Aufgebrochener Steinsarg, schräg stehend, darin ein Gerippe mit Laterne."""
	p = Prop(73, rim='6fae9a', height=22)
	p.floorshadow(0, 0, 13, 8)
	p.fuse('stone', [box((0, 0, 3.4), (11.4, 5.2, 3.4), bevel=.4), box((0, 0, 4.6), (10, 3.9, 3.2), bevel=.2).cut()], 0, .22)
	p.each('pale', [box((0, -5.25, .8), (11.8, .5, .8), bevel=.2), box((0, -5.2, 6.2), (11.7, .5, .55), bevel=.2)], .18)
	p.each('dark', [arch(-7.8 + i * 3.9, 1.8, 1.25, 1.9, -5.2, .3) for i in range(5)], .13)
	for i in (0, 2, 4):
		p.skull(-7.8 + i * 3.9, -5.0, 2.1, .72, 0)
	p.fuse('stone', [box((3.4, 6.6, 8), (10.4, .8, 5.2), (24, 8, 0), .35)], 0, .22)
	p.fuse('gold', [box((3.4, 5.7, 8.6), (.55, .4, 3.4), (24, 8, 0), .1), box((3.6, 5.3, 9.8), (2.3, .4, .5), (24, 8, 0), .1)], .05, .13)
	# Gerippe lehnt über den Rand
	p.fuse('bone', [tube([(-5.2, 1.0, 4.4), (-4.8, .2, 8.0), (-4.6, -.8, 10.4)], [.7, .55, .5])], .1, .13)
	p.each('bone', [tube([(-4.8 + math.sin(a) * 1.9 * k, .2 - math.cos(a) * 1.5 * k, zz) for a in np.linspace(-1.9, 1.9, 7)], .24) for zz, k in ((9.6, .8), (8.6, 1), (7.6, 1.02), (6.6, .9))], .1)
	p.skull(-4.4, -1.6, 10.4, 1.35, -18)
	femur(p, (-6.4, -.6, 9.8), (-8.4, -4.4, 7.6), .32)
	femur(p, (-8.4, -4.6, 7.6), (-8.6, -6.2, 4.4), .28)
	femur(p, (-2.9, -.6, 9.8), (-.6, -4.0, 7.4), .32)
	p.lantern(-8.7, -7.0, .1, .95, 'ghost', 'iron')
	p.candles(7.2, -7.0, 0, (1.6, 2.6, 1.2), 1.2)
	return p


# ------------------------------------------------------------------ Kleinkram am Boden
def bones():
	p = Prop(81, height=5)
	for i in range(13):
		x, y, a, q = p.u(-9, 9), p.u(-4, 4), p.u(0, math.pi), p.u(1.2, 2.1)
		femur(p, (x - math.cos(a) * q, y - math.sin(a) * q, .3), (x + math.cos(a) * q, y + math.sin(a) * q, .4), .28)
	for x, y, s in ((-5, 1.6, 1.1), (3.6, -1.4, 1.2), (7.6, 2.4, .95)):
		p.skull(x, y, 0, s, p.u(-40, 40))
	return p


def urns():
	p = Prop(82, height=6)
	for x, y, r, m in ((-5.4, 1.4, 1.9, 'red'), (-1.6, 2.4, 1.5, 'brick'), (4.6, .8, 2.0, 'brick')):
		p.fuse(m, [ball((x, y, r * .9), (r, r, r * 1.05)), cyl((x, y, r * 1.6), (x, y, r * 2.3), r * .5, r * .62, .08), cyl((x, y, r * 1.8), (x, y, r * 2.6), r * .42).cut()], .3, .13)
		p.each('gold', [ring((x, y, r * 1.1), (0, 0, 1), r * .99, .13)], .1)
	p.rubble(1.4, -1.6, 5, 2, 12, (.3, .8), 'brick')
	p.fuse('dark', [ball((1.6, -1.0, 0), (3.4, 1.8, .4))], 0, .15)
	return p


def wax():
	p = Prop(83, height=5)
	for x, y, h in ((-4, 1, 1.6), (-2.4, -.6, 2.4), (-.6, 1.4, 1.2), (1.2, -.2, 3.0), (3, 1.2, 1.8), (4.6, -.8, .9)):
		p.fuse('wax', [ball((x, y, 0), (1.5, 1.2, .22))], 0, .12)
		p.candle(x, y, 0, h, .5)
	return p


CATALOG = {
	'assets/crypt/bonewall': (under(bonewall), *BLOCK), 'assets/crypt/bishop': (under(bishop), 8.0, 160, 280, 24, 0),
	'assets/crypt/castoff': (under(castoff), *BLOCK), 'assets/crypt/pillar': (under(pillar), *BLOCK),
	'assets/crypt/candelabra': (under(candelabra), 6.8, 60, 196, 40, 0), 'assets/crypt/mourner': (under(mourner), 6.8, 90, 200, 50, 0),
	'assets/crypt/coffin': (under(coffin), 7.4, 130, 175, 80, 0),
	'assets/crypt/bones': (under(bones), *FLOOR), 'assets/crypt/urns': (under(urns), *FLOOR), 'assets/crypt/wax': (under(wax), *FLOOR),
	'assets/crypt/rest': (under(models.rest), *STATION), 'assets/crypt/shop': (under(models.shop), *STATION), 'assets/crypt/treasure': (under(models.treasure), *STATION),
}
