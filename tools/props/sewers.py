"""Requisiten der Siele: Klinker, Rohre, Gaslicht, Porzellan. Vorderkante der Grundfläche liegt bei y = 0."""
from kit import *
import models
from models import BLOCK, FLOOR, STATION

# Glasierter Klinker, Kupferrohr, Algen und Kanalwasser.
SIEL = {
	'klinker': ('0a1620 163038 28504e 4a7264 7c9a78 bcc89c', .5, .5, 1.2, .5, 0),
	'klinkerd': ('07101a 10242e 1c3c40 325a54 587c68 8ca684', .5, .5, 1.2, .5, 0),
	'sims': ('0c1a28 20404c 407070 70a090 a8ccac e4f0cc', .5, .45, 1.1, .4, 0),
	'algae': ('04201c 0a4034 187048 44a850 94d85c e0fc98', .6, .8, 1.4, .4, 0),
	'rohr': ('14101c 38242c 6c3e34 a4643c d89850 ffdc98', .4, .6, 1.2, 1.1, 0),
	'nass': ('0a5c70 16a0a4 3cd8c4 98f8dc e8fff4 ffffff', .4, .7, 1.4, 1.4, .45),
	'tief': ('02141c 04222c 083642 0e5058 1c7c78 48b8a4', .4, .7, 1.4, 1.0, 0),
	'gas': ('28c878 5cf098 a8ffb8 e8ffd8 ffffff ffffff', 0, 1, .5, 0, 1.0),
	'stempel': ('1c0c1c 442028 7a4034 b46c40 e0a058 ffdc9c', .35, .5, 1.6, 0, 0),
}
# Was oben Schiefer ist, ist hier feuchter Stein.
SIEL.update({'stone': SIEL['klinker'], 'dark': SIEL['klinkerd'], 'pale': SIEL['sims'], 'moss': SIEL['algae']})
TIDE = '58f0d0'


def drowned(make):
	"""Klinker statt Schiefer und kein Schnee: So passt jede Requisite in die Siele."""
	def fn():
		snow, mats = Prop.snow, dict(MATS)
		Prop.snow = lambda *a, **k: None
		MATS.update(SIEL)
		try:
			return make()
		finally:
			Prop.snow = snow
			MATS.clear()
			MATS.update(mats)
	return fn


def voussoirs(p, mat, x, z, r, y, d=1.0, n=11, t=1.3, a0=0.0, a1=math.pi):
	"""Gemauerter Bogen aus Keilsteinen."""
	for i in range(n):
		a = a0 + (a1 - a0) * (i + .5) / n
		w = (a1 - a0) * r / n / 2
		p.each(mat, [box((x + math.cos(a) * r, y, z + math.sin(a) * r), (t * .62, d, w * .93), (0, -math.degrees(a), 0), .15)], .15)


def gaslamp(p, x, y, z, s=1.0):
	p.fuse('rohr', [tube([(x, y + 1.4, z - 2.6 * s), (x, y, z - 2.2 * s), (x, y, z - .4 * s)], .22 * s), ring((x, y + 1.2, z - 2.6 * s), (0, 1, 0), .5 * s, .2 * s)], 0, .09)
	p.lantern(x, y, z, s * .8, 'gas', 'iron')


def waterfall(p, x, z0, z1, w, y):
	n = max(3, int(w * 2.2))
	at = lambda i, k: x + (i - (n - 1) / 2) * w * k / n
	p.fuse('nass', [tube([(at(i, 1.7), y + .7, z0), (at(i, 1.8), y - .1, z0 - (z0 - z1) * .25), (at(i, 2.0) + p.u(-.1, .1), y - .35, z1 + p.u(0, .5))], [.42, .5, .42]) for i in range(n)], .18, .14)
	p.each('nass', [ball((x + p.u(-w, w) * 1.25, y - .7, z1 + p.u(-.1, .5)), (p.u(.3, .7), .4, p.u(.2, .45))) for _ in range(8)], .12)


def grating(p, x, y, z0, w, h, step=.9, pointed=True):
	top = lambda q: math.sqrt(max(.01, 1 - (q / w) ** 2)) * h if pointed else h
	p.each('iron', [tube([(x + q, y, z0), (x + q, y, z0 + top(q))], .17) for q in np.arange(-w + step * .6, w - .1, step)] + [box((x, y - .1, z0 + h * k), (w * (.93 if k < .6 else .72), .2, .17), bevel=.05) for k in (.25, .66)], .1)


def cup(p, x, y, z, s=1.0, lit=True):
	"""Umgestülpte Tasse auf ihrer Untertasse. Unter manchen leuchtet noch jemand."""
	p.each('nass' if lit else 'sims', [cyl((x, y, z), (x, y, z + .35 * s), 1.35 * s, 1.3 * s, .08)], .1)
	p.fuse('cream', [cyl((x, y, z + .3 * s), (x, y, z + 1.9 * s), 1.32 * s, .72 * s, .2), cyl((x, y, z + 1.8 * s), (x, y, z + 2.2 * s), .62 * s, .7 * s, .08), ring((x + 1.35 * s, y, z + 1.1 * s), (0, 1, 0), .5 * s, .16 * s)], .05, .1)
	p.fuse('teal', [ring((x, y, z + .62 * s), (0, 0, 1), 1.24 * s, .13 * s)], 0, .08)


def gaslight():
	p = Prop(110, rim=TIDE, height=26)
	p.floorshadow(0, 1, 3.4, 2.6)
	p.fuse('iron', [cyl((0, 0, 0), (0, 0, 1.2), 1.9, 1.6, .2, 8), cyl((0, 0, 1.2), (0, 0, 3.2), 1.1, .6, .2, 8), cyl((0, 0, 3), (0, 0, 15), .42, .34, .05), ring((0, 0, 6), (0, 0, 1), .5, .2), ring((0, 0, 13.6), (0, 0, 1), .55, .2), tube([(-2.2, 0, 14), (2.2, 0, 14)], .2)], 0, .12)
	p.lantern(0, 0, 15, 1.45, 'gas')
	p.fuse('algae', [ball((p.u(-1.8, 1.8), -1.3, p.u(.2, 1)), (.6, .4, .3)) for _ in range(5)], .1, .1)
	return p


def sluice():
	"""Schleusenrad mit Zahnstange."""
	p = Prop(111, rim=TIDE, height=22)
	p.floorshadow(0, 3, 6.5, 5)
	p.each('sims', [box((0, 2.4, .8), (5.6, 3, .8), bevel=.25)], .18)
	for s in (-1, 1):
		p.fuse('iron', [box((s * 4.2, 2.4, 7.2), (.6, .9, 5.8), bevel=.15)], 0, .15)
		p.each('rohr', [ball((s * 4.2, 1.4, z), .28) for z in (3, 6, 9, 12)], .09)
	p.fuse('iron', [box((0, 2.4, 13.2), (5.2, 1.1, .7), bevel=.2)], 0, .15)
	p.each('rohr', [box((0, 2.6, 9.6), (.65, .5, 4.4), bevel=.08)] + [box((.9, 2.6, 6 + i * 1.0), (.4, .4, .26), bevel=.06) for i in range(8)], .11)
	p.wheel(0, .7, 7.4, 3.4, spokes=6, wood='red', rim='red', thick=.5)
	p.lantern(4.2, 1.8, 13.9, .8, 'gas')
	return p


def pipes():
	p = Prop(112, rim=TIDE, height=14)
	p.floorshadow(0, 4, 10, 6)
	for x, z in ((-5, 2.3), (0, 2.3), (5, 2.3), (-2.5, 6.4), (2.5, 6.4)):
		p.fuse('rohr', [ring((x, 0, z), (0, 1, 0), 1.9, .42), cyl((x, .2, z), (x, 8, z), 2.1)], 0, .17)
		p.each('void', [cyl((x, .05, z), (x, .3, z), 1.6)], .15)
	p.fuse('nass', [tube([(5, -.3, 1.5), (5.2, -.9, .4), (5.4, -1.8, .15)], [.5, .55, .8])], .1, .12)
	p.each('algae', [ball((p.u(-7, 7), -.3, .3), (.8, .5, .35)) for _ in range(6)], .12)
	return p


def cups():
	"""Regal voller Seelentassen."""
	p = Prop(113, rim=TIDE, height=16)
	p.floorshadow(0, 2.6, 8, 5)
	p.each('plank', [box((0, 2.4, 3.6), (7.4, 2.9, .45), bevel=.12)] + [box((x, y, 1.7), (.4, .4, 1.7), bevel=.08) for x in (-6.4, 6.4) for y in (.4, 4.4)], .15)
	p.each('plank', [box((0, 4.8, 8.2), (6.8, 1.2, .35), bevel=.1)] + [box((s * 6.3, 4.8, 6.2), (.35, 1, 2.2), bevel=.08) for s in (-1, 1)], .13)
	for x in (-5.2, -1.8, 1.7, 5.2):
		cup(p, x, 1.4 + p.u(-.4, .4), 4.1, 1.05)
	for x in (-4.6, -1.4, 4.6):
		cup(p, x, 4.7, 8.6, .95)
	p.fuse('cream', [ball((1.9, 4.7, 9.9), (1.5, 1.3, 1.35)), tube([(3.2, 4.7, 9.6), (4.0, 4.7, 10.4)], [.35, .2])], .1, .1)
	return p


def boat():
	"""Gestrandeter Kahn."""
	p = Prop(114, rim=TIDE, height=14)
	p.floorshadow(0, 3, 11, 6)

	def hull(u, v):
		w = (1 - abs(2 * u - 1) ** 2.6) * 4.0
		a = math.pi * v
		return ((u - .5) * 18.6, 3 - math.cos(a) * w, .4 + 5.0 * (1 - math.sin(a) * .95) + 1.6 * abs(2 * u - 1) ** 3)
	p.sheet('wood', hull, 40, 18, inner='plank')
	for s in (-1, 1):
		p.fuse('plank', [tube([(x, 3 + s * (1 - abs(x / 9.3) ** 2.6) * 4.0, 5.4 + 1.6 * abs(x / 9.3) ** 3) for x in np.linspace(-9.3, 9.3, 21)], .42)], 0, .14)
	p.each('plank', [box((x, 3, 4.2), (.9, 3.2, .25), bevel=.08) for x in (-4, 3)], .13)
	p.fuse('stempel', [tube([(-7.6, 1, 5), (8.6, 5, 9.2)], .28)], 0, .11)
	p.lantern(-8.0, 3, 7.6, .9, 'gas')
	p.fuse('iron', [tube([(-8.0, 3, 6.0), (-8.0, 3, 7.6)], .2)], 0, .09)
	p.ivy([(3, -1.2, 5.2), (3.6, -1.6, 3), (4.6, -1.8, .4)], 16, 'algae')
	return p


def pier():
	"""Stumpf eines Gewölbepfeilers mit Pegelstrichen."""
	p = Prop(115, rim=TIDE, height=26)
	p.floorshadow(0, 3, 9, 6)
	p.each('klinkerd', [box((0, 3.2, 8.6), (6.0, 2.6, 8.6), bevel=.2)], .3)
	p.wall(-6.6, 6.6, .4, 1.2, lambda x: 16.4 + .7 * math.sin(x * 2.1), 'klinker', 1.3, 2.6, z0=1.8, alt='klinkerd')
	p.each('sims', [box((-5.0 + i * 3.4, .3, .9), (1.62, 1.2, .85), bevel=.2) for i in range(4)] + [box((-5.0 + i * 3.4, 2.6, 17.2), (1.6, 3.0, .55), bevel=.2) for i in range(4)], .17)
	p.each('cream', [box((-4.6, -.45, 3 + i * 1.15), (.85 if i % 4 == 0 else .45, .1, .13), bevel=.03) for i in range(12)], .08)
	p.each('red', [box((-4.6, -.5, 9.9), (1.1, .1, .2), bevel=.03)], .08)
	p.fuse('iron', [ring((3.4, -.9, 9.6), (0, 1, 0), 1.1, .24)], 0, .1)
	gaslamp(p, 0, -1.2, 11.6, 1.05)
	for x in (-6, -2, 2.4, 5.6):
		p.ivy([(x, -.6, 17.4), (x + p.u(-.4, .4), -.8, 14.6), (x + p.u(-.6, .6), -.4, p.u(9, 12))], 14, 'algae', .6, .4)
	p.each('algae', [ball((p.u(-6.5, 6.5), -.7, p.u(.1, .9)), (p.u(.5, 1.2), .5, p.u(.25, .5))) for _ in range(8)], .13)
	return p


def soul_cup():
	"""Die mannshohe Tasse, unter der sich der Wassermann versteckt."""
	p = Prop(118, rim=TIDE, height=20)
	p.floorshadow(0, 0, 8.6, 7)
	p.fuse('cream', [cyl((0, 0, .6), (0, 0, 11.4), 7.2, 4.2, .9), cyl((0, 0, 11), (0, 0, 13), 3.5, 3.9, .3), ring((7.4, 0, 6.4), (0, 1, 0), 2.7, .75)], .2, .2)
	p.fuse('teal', [ring((0, 0, 2.2), (0, 0, 1), 6.85, .42), ring((0, 0, 3.4), (0, 0, 1), 6.5, .16)], 0, .13)
	for i in range(9):
		a = -math.pi / 2 + (i - 4) * .36
		c = V(math.cos(a) * 5.75, math.sin(a) * 5.75, 6.6)
		p.each('teal', [ball(c, (.72, .72, .95)), ball(c + V(0, 0, 1.6), (.38, .38, .4))], .12)
	p.fuse('nass', [ball((math.cos(a) * 7.3, math.sin(a) * 7.3, .3), (1.5, 1.1, .4)) for a in np.arange(12) * TAU / 12], .3, .18)
	return p


def grate():
	p = Prop(116, rim=TIDE, height=4)
	p.each('void', [box((0, 0, .2), (5.4, 4.6, .1), bevel=.05)], .2)
	p.each('iron', [box((-4.6 + i * 1.3, 0, .5), (.33, 4.4, .2), bevel=.07) for i in range(8)], .12)
	p.fuse('rohr', [box((s * 5.4, 0, .6), (.5, 5, .35), bevel=.1) for s in (-1, 1)] + [box((0, s * 4.7, .6), (5.6, .5, .35), bevel=.1) for s in (-1, 1)], 0, .14)
	return p


def algae():
	p = Prop(117, rim=TIDE, height=4)
	p.fuse('algae', [ball((p.u(-5, 5), p.u(-2, 2), 0), (p.u(1, 2.6), p.u(.7, 1.5), p.u(.4, .8))) for _ in range(9)], .4, .16)
	p.each('sims', [ball((p.u(-5, 5), p.u(-2, 2), .4), (.7, .5, .5)) for _ in range(4)], .12)
	return p


def crockery():
	"""Scherben und eine heile Tasse."""
	p = Prop(119, rim=TIDE, height=5)
	for _ in range(11):
		p.each('cream', [box((p.u(-6, 6), p.u(-2.6, 2.6), .3), (p.u(.4, 1.1), p.u(.3, .8), .12), (p.u(-20, 20), p.u(-20, 20), p.u(0, 90)), .05)], .1)
	p.each('teal', [box((p.u(-5, 5), p.u(-2, 2), .35), (.6, .3, .12), (0, 0, p.u(0, 90)), .05) for _ in range(4)], .1)
	cup(p, 2.6, .8, 0, 1.3, False)
	return p


CATALOG = {
	'assets/siele/pipes': (drowned(pipes), *BLOCK), 'assets/siele/cups': (drowned(cups), *BLOCK), 'assets/siele/boat': (drowned(boat), *BLOCK), 'assets/siele/pier': (drowned(pier), *BLOCK),
	'assets/siele/gaslight': (drowned(gaslight), 6.8, 60, 196, 40, 0), 'assets/siele/sluice': (drowned(sluice), 7.4, 110, 190, 60, 0),
	'assets/siele/soul_cup': (drowned(soul_cup), 7.6, 130, 170, 75, 0),
	'assets/siele/grate': (drowned(grate), *FLOOR), 'assets/siele/algae': (drowned(algae), *FLOOR), 'assets/siele/crockery': (drowned(crockery), *FLOOR),
	'assets/siele/rest': (drowned(models.rest), *STATION), 'assets/siele/shop': (drowned(models.shop), *STATION), 'assets/siele/treasure': (drowned(models.treasure), *STATION),
}
