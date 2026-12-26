"""Symbole der Waffen-Augments in assets/augments, gebaut wie die Relikte.

python tools/props/augments.py [name ...]     z. B. whetstone barb, ohne Namen alle

Bildraum wie in relics.py: x = rechts, y = oben, z = zum Betrachter.
Säbel leuchten türkis, Lanzen golden, Büchsen rot, Türen violett am Rand.
"""
from signs import *  # noqa: F401,F403  setzt auch Messing, Weiß und Juwel
from signs import poly
from relics import ROOT, image, plate, polar, save

RIMS = {'sabre': '5ff0dc', 'spear': 'ffd070', 'gun': 'ff7a50', 'door': 'b48cff'}
kit.MATS.update({
	'tar': ('050308 0e0810 1c1016 34202a 6a4a58 c0a0b0', .3, .6, .6, 1.6, 0),
	'pane_r': ('5a0c18 a81c28 ec4038 ff8060 ffd0a0 ffffff', .1, .8, .4, .8, .35),
	'pane_b': ('0c2a5a 1c5ca8 38a0ec 80d8ff d8f8ff ffffff', .1, .8, .4, .8, .35),
	'pane_g': ('6a3c08 b87414 f4b030 ffdc70 fff4c0 ffffff', .1, .8, .4, .8, .35),
	'pane_v': ('2c1060 5c2ca8 9858ec cc9cff f0dcff ffffff', .1, .8, .4, .8, .35),
})


def start(seed, family):
	return Prop(seed, rim=RIMS[family])


# p.shrink lässt Platz für den Lichtschein.
def frame(turn, x=0.0, y=0.0):
	T = euler(0, 0, turn)
	return lambda a, b, z=0.0: tuple(T @ V(a, b, z) + V(x, y, 0))


def sabre(p, at, long=11.0, bend=1.6, hilt=True, lift=0.0):
	"""Klinge mit Schneide und Rücken, Griff nach unten."""
	n = 9
	mid = [(bend * math.sin(math.pi * i / n * .5) ** 2 * -1, long * i / n) for i in range(n + 1)]
	wide = [1.15 * (1 - (i / n) ** 4 * .97) for i in range(n + 1)]
	edge = lambda k: [at(x + k * w, y)[:2] for (x, y), w in zip(mid, wide)]
	core = [at(x, y)[:2] for x, y in mid]
	p.each('silver', [poly(edge(-1) + core[::-1], lift - .35, lift + .45)], .1)
	p.each('white', [poly(core + edge(1)[::-1], lift - .35, lift + .45)], .1)
	if hilt:
		p.fuse('brass', [tube([at(-2.4, -.2, .3), at(0, -.5, .3), at(2.4, -.2, .3)], [.6, .75, .6])], 0, .1)
		p.each('leather', [tube([at(0, -.9, .2), at(.3, -3.4, .2)], [.7, .8])], .1)
		p.each('brass', [ball(at(.35, -4.0, .2), 1.0)], .1)


def tip(p, at, size=1.0, mat='white'):
	"""Lanzenspitze nach oben, darunter die Tülle."""
	s = size
	p.each('silver', [poly([at(q[0] * s, q[1] * s)[:2] for q in ((0, -.6), (0, 7.0), (-2.3, 1.4))], -.4, .5)], .1)
	p.each(mat, [poly([at(q[0] * s, q[1] * s)[:2] for q in ((0, -.6), (2.3, 1.4), (0, 7.0))], -.4, .5)], .1)
	p.fuse('brass', [cyl(at(0, -2.2 * s, .1), at(0, -.2 * s, .1), .95 * s, .75 * s, .1, 10)], 0, .1)


def shaft(p, at, a, b, r=.62):
	p.each('plank', [tube([at(0, a), at(0, b)], r)], .1)


def spark(p, x, y, z, r, mat='fire'):
	star = [tuple(polar(r if i % 2 == 0 else r * .32, 90 + i * 45, 0, (x, y))[:2]) for i in range(8)]
	p.fuse(mat, [poly(star, z, z + .4)], 0, .08)


# ------------------------------------------------------------ Säbel
def whetstone():
	p = start(1, 'sabre')
	p.shrink = .82
	at = frame(-64, -5.6, .4)
	p.each('stone', [box((.6, -4.2, -.4), (6.4, 2.1, 1.6), (0, 0, 7), .35)], .13)
	p.each('pale', [box((.4, -2.3, .1), (6.0, .35, 1.3), (0, 0, 7), .15)], .1)
	sabre(p, at, 13.0, 1.2)
	for x, y, r in ((3.6, 3.4, 1.7), (6.6, 5.4, 1.1), (1.4, 5.8, 1.0), (6.4, 1.6, .9)):
		spark(p, x, y, 1.0, r)
	return p


def basket():
	p = start(2, 'sabre')
	p.shrink = .82
	at = frame(0, -2.2, -1.0)
	p.each('silver', [poly([at(-1.0, 1.6)[:2], at(1.0, 1.6)[:2], at(1.0, 9.4)[:2], at(-.6, 9.0)[:2]], -.5, .4)], .1)
	p.fuse('brass', [ball(at(0, .2), (4.6, 3.9, 3.0)), ball(at(0, -1.0), (3.6, 3.4, 4.5)).cut(), box(at(0, -4.2), (6, 2.6, 6)).cut()], .1, .11)
	p.each('brass', [tube([at(x * 4.3, .2, 1), at(x * 4.0, -3.4, 1), at(0, -6.6, .6)], .48) for x in (-1, -.35, .35, 1)], .09)
	p.each('leather', [tube([at(0, .4, -.4), at(0, -6.0, -.4)], .95)], .1)
	p.each('brass', [ball(at(0, -6.9, .2), 1.15)], .1)
	p.each('jewel', [ball((6.0, 4.6, .6), 1.7)], .1)
	p.each('ember', [tube([(6.6, 5.4, 0), (8.6, 8.2, 0)], [1.0, .1]), tube([(5.6, 5.8, 0), (5.8, 8.6, 0)], [.7, .1])], .09)
	spark(p, 3.6, 3.0, 1.4, 1.9, 'lamp')
	return p


def headsman():
	p = start(3, 'sabre')
	at = frame(-28, -2.6, -3.0)
	p.each('silver', [poly([at(*q)[:2] for q in ((0, 0), (0, 11.4), (-2.5, 11.4), (-1.9, 0))], -.5, .6)], .1)
	p.each('white', [poly([at(*q)[:2] for q in ((0, 0), (1.9, 0), (2.5, 11.4), (0, 11.4))], -.5, .6)], .1)
	p.each('ink', [tube([at(0, 1.4, .6), at(0, 7.4, .6)], .3)], .08)
	p.fuse('brass', [tube([at(-4.2, -.3, .3), at(4.2, -.3, .3)], [.85, .85])], 0, .1)
	p.each('leather', [tube([at(0, -1.0, .2), at(0, -4.8, .2)], [.85, .9])], .1)
	p.each('brass', [ball(at(0, -5.6, .2), 1.35)], .1)
	p.fuse('jewel', [poly([at(*q)[:2] for q in ((-2.5, 11.5), (2.5, 11.5), (2.45, 9.6), (1.6, 8.0), (.9, 9.4), (0, 7.0), (-1.0, 9.0), (-1.8, 7.8), (-2.45, 9.8))], .5, .95)], 0, .09)
	return p


def gyre():
	p = start(4, 'sabre')
	p.shrink = .82
	for k in range(3):
		a = 90 + k * 120
		outer = [polar(8.2 - i * .12, a - i * 9)[:2] for i in range(12)]
		inner = [polar(5.2 + 2.0 * (1 - i / 11), a - i * 9)[:2] for i in range(12)]
		p.each(['white', 'ghost', 'silver'][k], [poly([tuple(q) for q in outer + inner[::-1]], -.4, .5)], .1)
		p.each('brass', [ball(polar(6.7, a - 104, .3), .95)], .1)
	p.fuse('brass', [ring((0, 0, 0), (0, 0, 1), 2.4, .5)], 0, .1)
	p.each('jewel', [ball((0, 0, .3), 1.2)], .09)
	return p


def last_waltz():
	p = start(5, 'sabre')
	p.shrink = .82
	for s in (1, -1):
		T = euler(0, 0, 34 * s)
		sabre(p, lambda a, b, z=0.0, T=T, s=s: tuple(T @ V(a * s, b - 5.4, z + s * .7)), 11.6, 1.4)
	for i in range(9):
		q = polar(7.9, 90 + (i - 4) * 17, .6, (0, -1.4))
		p.each('jewel' if i % 2 else 'ghost', [ball(q, .8)], .08)
	return p


def upbeat():
	p = start(6, 'sabre')
	p.shrink = .82
	p.fuse('brass', [ball((-4.2, -5.0, 0), (2.9, 2.1, 1.5), (0, 0, 22)), ball((4.2, -3.8, 0), (2.9, 2.1, 1.5), (0, 0, 22))], 0, .12)
	p.each('brass', [tube([(-1.9, -4.4, 0), (-1.9, 5.4, 0)], .6), tube([(6.5, -3.2, 0), (6.5, 6.8, 0)], .6)], .1)
	p.each('silver', [poly([(-2.5, 4.2), (7.1, 5.6), (7.1, 8.4), (-2.5, 7.0)], -.5, .6)], .1)
	p.each('white', [poly([(-2.5, 5.6), (7.1, 7.0), (7.1, 8.4), (-2.5, 7.0)], .5, .8)], .09)
	spark(p, -6.2, 4.4, .6, 2.0, 'ghost')
	spark(p, 2.4, .4, .6, 1.4, 'ghost')
	return p


# ------------------------------------------------------------ Lanze
def steel_spring():
	p = start(7, 'spear')
	p.shrink = .82
	at = frame(-35, -1.2, -1.6)
	shaft(p, at, -7.6, 1.4, .55)
	coil = [at(1.9 * math.cos(t), -5.6 + t * .38, 1.9 * math.sin(t)) for t in np.linspace(0, TAU * 3, 46)]
	p.fuse('brass', [tube(coil, .5)], 0, .09)
	tip(p, frame(-35, 1.2, 1.8), 1.05)
	spark(p, 7.2, 7.4, .8, 1.6, 'lamp')
	return p


def skewer():
	p = start(8, 'spear')
	for i, (x, y) in enumerate(((3.6, 5.6), (6.6, 2.0), (3.4, 2.0), (4.8, -1.6), (6.6, -5.2), (3.2, -5.2))):
		p.each('brick' if i % 2 else 'stone', [box((x, y, -2.2), (1.55 if i in (2, 5) else 1.9, 1.6, 1.4), (0, 0, p.u(-3, 3)), .3)], .13)
	at = frame(-90, -1.4, .4)
	shaft(p, at, -7.0, -2.0, .6)
	tip(p, at, 1.05)
	p.fuse('bone', [ball((-.2, 1.0, 1.4), (3.2, 3.1, 2.3)), box((-.2, -2.0, 1.4), (1.7, 1.2, 1.4), bevel=.4), ball((-1.5, .7, 3.4), (.95, 1.0, 1.2)).cut(), ball((1.1, .7, 3.4), (.95, 1.0, 1.2)).cut()], .5, .11)
	p.each('ink', [ball((-1.5, .7, 2.7), (.85, .9, .4)), ball((1.1, .7, 2.7), (.85, .9, .4))], .08)
	return p


def rope():
	p = start(9, 'spear')
	for i, (r, y) in enumerate(((5.0, -4.6), (4.8, -2.9), (4.5, -1.2))):
		p.fuse('gold' if i == 1 else 'leather', [ring((-1.4, y, 0), (0, .9, .42), r, 1.05)], 0, .12)
	at = frame(-38, 2.6, 1.4)
	p.fuse('leather', [tube([(-1.4, -1.0, 4.0), (1.0, -1.8, 4.2), (2.8, -.8, 3.0), (1.5, .4, 1.8)], .75)], 0, .1)
	shaft(p, at, -3.4, 0, .6)
	tip(p, at, 1.05)
	return p


def barb():
	p = start(10, 'spear')
	at = frame(-20, -1.0, -.4)
	shaft(p, at, -8.0, -1.0, .65)
	tip(p, at, 1.15)
	for s in (-1, 1):
		p.fuse('silver', [tube([at(s * .4, 2.6, .4), at(s * 2.8, 1.9, .4), at(s * 4.3, -.4, .4), at(s * 4.0, -3.4, .4)], [.95, .85, .6, .06])], 0, .1)
		p.fuse('silver', [tube([at(s * .4, -1.0, .4), at(s * 2.0, -1.6, .4), at(s * 2.9, -3.4, .4), at(s * 2.6, -5.4, .4)], [.75, .65, .45, .05])], 0, .1)
	p.each('jewel', [ball(at(0, -1.2, 1.2), .75)], .08)
	return p


def plunge():
	p = start(11, 'spear')
	at = frame(180, 0, 1.6)
	tip(p, at, 1.2)
	for s in (-1, 1):
		wing = [(s * .6, 1.6), (s * 3.0, 4.4), (s * 6.8, 8.4), (s * 7.2, 5.6), (s * 5.7, 5.2), (s * 6.0, 3.2), (s * 4.3, 3.0), (s * 4.4, 1.2), (s * 2.4, .6)]
		p.each('brass', [poly(wing, -.6, .3)], .11)
	p.fuse('brass', [ball((0, 2.6, .2), (1.5, 2.3, 1.2))], 0, .1)
	p.fuse('jewel', [tube([(-.6, 4.6, .4), (-1.4, 6.6, .4)], [.8, .15]), tube([(.6, 4.6, .4), (1.3, 6.9, .4)], [.8, .15])], 0, .09)
	return p


def skip_jump():
	p = start(12, 'spear')
	p.shrink = .82
	x0 = -7.6
	for i, w in enumerate((4.0, 5.2, 6.4)):
		pts = [(x0 + w * t, -5.6 + 4 * (2.2 + i * 1.5) * t * (1 - t) + i * 1.3 * t, 0) for t in np.linspace(0, 1, 9)]
		p.fuse(['silver', 'brass', 'lamp'][i], [tube(pts, [.5 + i * .12] * 9)], 0, .1)
		x0 += w * .98
	for x, y, r in ((-7.6, -5.6, 1.0), (-3.6, -5.4, 1.15), (1.6, -5.0, 1.3)):
		p.each('brass', [cyl((x, y - .6, 0), (x, y, 0), r * 1.5, r, .1, 12)], .1)
	tip(p, frame(205, 7.6, -1.4), .85)
	p.fuse('ghost', [poly([(-2.6, 3.0), (0, 6.0), (2.6, 3.0), (2.6, 5.0), (0, 8.0), (-2.6, 5.0)], -.3, .5)], 0, .1)
	return p


# ------------------------------------------------------------ Büchse
def barrel(p, at, a, b, x=0.0, r=1.15, z=0.0):
	p.each('iron', [cyl(at(x, a, z), at(x, b, z), r, r * .95, .1, 14)], .11)
	p.each('brass', [cyl(at(x, b - 1.0, z), at(x, b, z), r * 1.22, r * 1.22, .1, 14)], .1)


def bayonet():
	p = start(13, 'gun')
	at = frame(-42, -1.6, -1.6)
	barrel(p, at, -7.6, 1.6, -1.1)
	barrel(p, at, -7.6, 1.6, 1.1)
	p.each('brass', [box(at(0, -.6, 1.0), (2.8, .7, .7), (0, 0, -42), .2)], .1)
	blade = [(-.95, 1.4), (0, 1.4), (0, 11.2), (-.95, 8.6)]
	p.each('silver', [poly([at(q[0], q[1])[:2] for q in blade], .9, 1.6)], .1)
	p.each('white', [poly([at(-q[0], q[1])[:2] for q in blade], .9, 1.6)], .1)
	p.each('brass', [cyl(at(0, .6, 1.2), at(0, 1.7, 1.2), 1.15, 1.0, .1, 10)], .1)
	return p


def breath():
	p = start(14, 'gun')
	p.fuse('brass', [ring((0, 0, 0), (0, 0, 1), 6.6, .65)], 0, .12)
	p.each('brass', [spike(polar(8.4, a), polar(3.4, a), .8) for a in (0, 90, 180, 270)], .1)
	p.fuse('pane_b', [cyl((0, 0, -.8), (0, 0, -.4), 6.2, 6.2, .1, 26)], 0, .13)
	p.fuse('white', [tube([(-4.6, -.8, .4), (-2.6, .6, .4), (-1.0, -.2, .4), (.8, -1.0, .4), (2.6, 0, .4), (4.6, .9, .4)], [.1, .55, .7, .7, .55, .1])], 0, .09)
	p.each('jewel', [ball((0, 0, 1.1), 1.35)], .09)
	return p


def third_barrel():
	p = start(15, 'gun')
	p.shrink = .82
	for x, y in ((-3.3, -2.6), (3.3, -2.6), (0, 3.1)):
		p.fuse('iron', [cyl((x, y, -1.4), (x, y, .4), 3.3, 3.3, .2, 20)], 0, .13)
		p.fuse('brass', [ring((x, y, .5), (0, 0, 1), 2.65, .5)], 0, .1)
		p.each('ink', [cyl((x, y, .35), (x, y, .55), 2.2, 2.2, .02, 18)], .09)
	p.each('fire', [ball((0, 3.1, .9), 1.0)], .09)
	p.fuse('ember', [tube([(0, 4.2, .8), (.6, 6.4, .8), (-.2, 8.8, .8)], [1.5, 1.0, .1])], 0, .1)
	return p


def knack():
	p = start(16, 'gun')
	p.shrink = .82
	for turn, x in ((24, -2.6), (-6, 2.2)):
		at = frame(turn, x, -.8)
		p.fuse('jewel', [cyl(at(0, -2.2), at(0, 5.6), 1.95, 1.95, .2, 14)], 0, .12)
		p.fuse('brass', [cyl(at(0, -5.0), at(0, -2.0), 2.05, 2.05, .15, 14), cyl(at(0, -5.6), at(0, -4.9), 2.45, 2.45, .1, 14)], 0, .11)
		p.each('cream', [box(at(0, 1.6, 1.9), (1.2, .9, .3), (0, 0, turn), .1)], .09)
	spark(p, 5.4, 6.4, 1.2, 2.6, 'lamp')
	return p


def overpressure():
	p = start(17, 'gun')
	p.fuse('brass', [ball((0, -2.6, 0), (5.4, 4.7, 4.0)), cyl((0, 1.4, 0), (0, 3.2, 0), 2.4, 1.9, .2, 14)], .4, .13)
	p.fuse('cream', [cyl((0, -2.4, 3.6), (0, -2.4, 4.5), 2.7, 2.7, .1, 20)], 0, .1)
	p.fuse('iron', [ring((0, -2.4, 4.5), (0, 0, 1), 2.6, .42)], 0, .09)
	p.each('red', [spike((-.4, -2.9, 4.8), (1.8, -1.0, 4.8), .4)], .07)
	for x, y, r in ((-5.6, 3.0, 1.5), (-3.6, 5.4, 1.9), (0, 6.6, 2.3), (3.6, 5.4, 1.9), (5.8, 3.0, 1.5), (-1.8, 8.0, 1.3), (2.2, 8.2, 1.2)):
		p.each('white', [ball((x, y, -.4), r)], .11)
	return p


def pitch_trail():
	p = start(18, 'gun')
	p.shrink = .82
	for x, y, turn in ((-3.6, -4.2, 18), (3.2, 2.2, 18)):
		at = frame(turn, x, y)
		p.fuse('tar', [ball(at(0, 1.4), (2.0, 2.9, .9), (0, 0, turn)), ball(at(0, -2.8), (1.5, 1.6, .9), (0, 0, turn))], .5, .11)
		p.fuse('tar', [ball(at(-2.8, .4), .7), ball(at(2.9, -1.4), .55)], 0, .09)
		for a, b, s in ((-.5, .6, 1.25), (.7, 2.0, 1.0), (0, -2.6, .95)):
			q = at(a, b, .8)
			p.fuse('ember', [tube([q, (q[0] + .3 * s, q[1] + 1.7 * s, .9), (q[0] - .2 * s, q[1] + 3.6 * s, .9)], [1.0 * s, .75 * s, .05])], 0, .09)
	return p


# ------------------------------------------------------------ Tür
def wallbreaker():
	p = start(19, 'door')
	for row, y in enumerate((-5.6, -2.2, 1.2, 4.6)):
		for x in ((-5.4, -.6, 4.4) if row % 2 else (-6.6, -2.4, 2.2, 6.4)):
			if math.hypot(x - .4, y - .2) < 3.2:
				continue
			p.each('brick' if (row + int(x)) % 3 else 'stone', [box((x, y, -1.4 + p.u(-.3, .3)), (2.05, 1.5, 1.2), (0, 0, p.u(-4, 4)), .3)], .13)
	for a in range(8, 360, 45):
		p.each('ink', [spike(polar(2.0, a, .1), polar(5.6 + p.u(-.8, .8), a + 8, .1), .55, flat=((0, 0, 1), .4))], .08)
	p.fuse('bone', [ball((.4, .7, .8), (2.7, 2.5, 1.9)), box((.4, -1.9, .8), (1.5, 1.0, 1.2), bevel=.4), ball((-.7, .5, 2.5), (.8, .85, 1.0)).cut(), ball((1.5, .5, 2.5), (.8, .85, 1.0)).cut()], .4, .1)
	p.each('ink', [ball((-.7, .5, 1.9), (.7, .75, .35)), ball((1.5, .5, 1.9), (.7, .75, .35))], .07)
	return p


def house_right():
	p = start(20, 'door')
	p.fuse('plank', [plate([(-5.6, -7.6), (5.6, -7.6), (5.6, 3.0), (0, 8.4), (-5.6, 3.0)], -1.4, -.2)], 0, .14)
	p.each('ink', [box((x, -1.4, -.1), (.16, 6.2, .12), bevel=.02) for x in (-2.8, 0, 2.8)], .08)
	p.fuse('gold', [spike(polar(1.8, a, .1, (0, 2.4)), polar(4.4 if i % 2 else 3.8, a + 9, .1, (0, 2.4)), 1.0) for i, a in enumerate(range(0, 360, 30))], .15, .1)
	p.fuse('brass', [ball((0, 2.3, .6), (2.2, 2.2, 1.6)), ball((0, 1.2, 1.9), (1.25, 1.0, .8))], .3, .1)
	p.each('ink', [ball((s * .95, 2.7, 1.75), .38) for s in (-1, 1)], .07)
	p.fuse('brass', [ring((0, -2.2, .8), (0, 0, 1), 3.2, .62)], 0, .1)
	p.each('jewel', [ball((0, -5.4, 1.1), 1.0)], .09)
	return p


def latch():
	p = start(21, 'door')
	p.fuse('iron', [box((0, 0, -.8), (7.6, 4.6, .5), bevel=.3)], 0, .13)
	p.each('brass', [ball((x, y, -.1), .62) for x in (-6.4, 6.4) for y in (-3.5, 3.5)], .09)
	p.each('silver', [cyl((-7.9, 0, .9), (6.4, 0, .9), 1.35, 1.35, .25, 14)], .11)
	p.each('brass', [box((x, 0, .8), (.85, 2.5, 1.7), bevel=.25) for x in (-4.0, 4.2)], .11)
	p.fuse('brass', [cyl((.2, 0, 1.8), (.2, 0, 3.4), .7, .7, .1, 10), ball((.2, 0, 3.8), 1.35)], 0, .1)
	return p


def church_glass():
	p = start(22, 'door')
	p.fuse('lead', [ring((0, 0, -.6), (0, 0, 1), 3.2, .6)], 0, .1)
	for i in range(8):
		a = i * 45 + 22
		drift = 1.0 + (i % 3) * .75
		c = polar(drift, a)[:2]
		petal = [tuple(np.array(c) + polar(r, a + b)[:2]) for r, b in ((3.4, -13), (6.0, -15), (6.9, 3), (5.7, 17), (3.3, 12))]
		p.each(['pane_r', 'pane_b', 'pane_g', 'pane_v'][i % 4], [poly(petal, -.4, .5)], .1)
	p.each('pane_g', [cyl((0, 0, -.2), (0, 0, .8), 2.2, 2.2, .15, 8)], .1)
	p.each('white', [ball((-.6, .7, 1.0), (.6, .4, .2), (0, 0, 35))], .07)
	return p


def carousel():
	p = start(23, 'door')
	p.fuse('brass', [cyl((0, -6.8, 0), (0, -5.4, 0), 6.8, 6.5, .2, 22)], 0, .13)
	p.each('brass', [cyl((0, -5.4, 0), (0, 4.0, 0), .8)], .1)
	for i in range(10):
		a, b = TAU * i / 10, TAU * (i + 1) / 10
		q = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r)
		p.fuse('red' if i % 2 else 'cream', [tube([q((a + b) / 2, 5.4, 3.0), q((a + b) / 2, 3.0, 5.0), (0, 7.2, 0)], [1.95, 1.2, .3])], 0, .11)
	p.each('brass', [ball((0, 7.9, 0), .95)], .1)
	for x, z, y, m in ((-4.6, 1.8, -1.6, 'bone'), (4.6, 1.8, -.2, 'bone'), (0, 4.8, -2.4, 'ghost')):
		p.each('brass', [cyl((x, -5.4, z), (x, 2.6, z), .26)], .08)
		p.fuse(m, [ball((x, y, z + .6), (1.5, 1.35, 1.2)), box((x, y - 1.35, z + .6), (.85, .6, .8), bevel=.25), ball((x - .6, y - .1, z + 1.7), .42).cut(), ball((x + .6, y - .1, z + 1.7), .42).cut()], .25, .09)
	return p


def free_ride():
	p = start(24, 'door')
	p.fuse('brass', [ring((1.4, -1.4, 0), (0, 0, 1), 5.2, .85)], 0, .12)
	p.each('plank', [tube([polar(4.6, a, 0, (1.4, -1.4)), polar(4.6, a + 180, 0, (1.4, -1.4))], .55) for a in (20, 80, 140)], .1)
	p.each('brass', [ball((1.4, -1.4, .4), 1.6)], .1)
	for k, (l, a) in enumerate(((9.0, 148), (7.4, 166), (5.6, 186))):
		root = (-.6, 1.6 - k * 1.5)
		d, n = polar(1, a), polar(1, a + 90)
		f = lambda u, v: (root[0] + d[0] * u + n[0] * v, root[1] + d[1] * u + n[1] * v)
		p.each('white', [poly([f(0, -1.0), f(l * .6, -1.5), f(l, -.2), f(l * .7, .9), f(0, 1.0)], .6 + k * .5, 1.1 + k * .5)], .1)
	return p


CATALOG = [whetstone, basket, headsman, gyre, last_waltz, upbeat,
	steel_spring, skewer, rope, barb, plunge, skip_jump,
	bayonet, breath, third_barrel, knack, overpressure, pitch_trail,
	wallbreaker, house_right, latch, church_glass, carousel, free_ride]


def build(make):
	im = image(make)
	a = im[..., 3]
	if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 60:
		print('ACHTUNG angeschnitten', make.__name__)
	save(im, ROOT / f'assets/augments/{make.__name__}.png')
	return make.__name__


if __name__ == '__main__':
	wanted = [f for f in CATALOG if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
