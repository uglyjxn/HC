"""Zweiter Satz der Waffen-Augments (Dezember 2026), gebaut wie augments.py.

python tools/props/arsenal.py [name ...]     schreibt assets/augments/<name>.png
"""
from augments import *  # noqa: F401,F403
from augments import barrel, frame, sabre, shaft, spark, start, tip
from signs import poly
from relics import ROOT, image, polar, save

kit.MATS.update({
	'thread': ('3a0610 86101e d8222c ff5a48 ffa080 ffe0d0', .2, .8, .4, 0, 0),
	'black': ('030308 07070f 10101e 1a1b30 2c2e4c 4a4e78', .2, .8, .3, 0, 0),
	'spirit': ('0a4a58 128a94 3cd0c8 9af4e4 e4fffa ffffff', 0, 1, .4, 0, .7),
	'flash': ('2a7ad0 5cc0ff b0ecff f0ffff ffffff ffffff', 0, 1, .4, 0, 1.0),
	'cork': ('2a160c 5e3a20 9c6c40 cc9c64 ecc898 fff0d0', .3, .6, .8, 0, 0),
	'bottle': ('06241c 0e4a34 1c8054 48b87c 9cecb4 e8fff0', .1, .8, .4, .8, .15),
	'leaf': ('06281c 0e5430 1c9048 4cc868 a4f090 f0ffd0', .2, .7, .5, 0, .15),
	'claw': ('10081c 2c1840 54306c 8450a0 bc8cd0 f0d8ff', .3, .6, .6, .4, 0),
})


# ------------------------------------------------------------ Teile
def disk(x, y, r, a=-.4, b=.4, n=.1):
	return cyl((x, y, a), (x, y, b), r, r, n, 28)


def arc(c, r, a, b, w0, w1, n=14):
	"""Sichel zwischen zwei Winkeln, in der Mitte w0 breit, an den Enden w1."""
	q = np.linspace(0, 1, n)
	k = lambda t: w1 + (w0 - w1) * math.sin(math.pi * t)
	out = [tuple(polar(r + k(t) / 2, a + (b - a) * t, 0, c)[:2]) for t in q]
	return out + [tuple(polar(r - k(t) / 2, a + (b - a) * t, 0, c)[:2]) for t in q[::-1]]


def skull(p, x, y, s=1.0, z=.6, mat='bone'):
	p.fuse(mat, [ball((x, y + .3 * s, z), (2.1 * s, 1.95 * s, 1.5 * s)), box((x, y - 1.6 * s, z), (1.2 * s, .85 * s, 1.0 * s), bevel=.3 * s)], .3, .1)
	p.each('ink', [ball((x + k * .85 * s, y + .1 * s, z + 1.15 * s), (.58 * s, .66 * s, .5 * s)) for k in (-1, 1)], .07)
	p.each('ink', [box((x + k * .45 * s, y - 2.0 * s, z + 1.0 * s), (.1 * s, .5 * s, .12 * s), bevel=.02) for k in (-1, 0, 1)], .06)


def boot(p, x, y, s=1.0, z=0.0, turn=0, mat='leather', trim='brass'):
	"""Stiefel im Profil, Spitze nach rechts."""
	at = frame(turn, x, y)
	q = lambda *pts: [at(a * s, b * s)[:2] for a, b in pts]
	p.each(mat, [poly(q((-2.3, 6.4), (1.7, 6.4), (1.5, 1.2), (3.4, .2), (5.2, -.6), (5.4, -2.1), (-2.4, -2.1), (-2.1, 1.0)), z - .8, z + .8)], .11)
	p.each('ink', [poly(q((-2.6, -2.1), (5.6, -2.1), (5.6, -3.1), (.6, -3.1), (.4, -2.7), (-.4, -3.5), (-2.6, -3.5)), z - .9, z + .9)], .1)
	p.each(trim, [poly(q((-2.7, 5.0), (2.1, 5.0), (2.2, 7.2), (-2.8, 7.2)), z - 1.0, z + 1.1)], .1)
	p.each(trim, [box(at(-.3 * s, 1.2 * s, z + .9), (2.0 * s, .42 * s, .3), (0, 0, turn), .1)], .08)


def shell(p, at, s=1.0, mat='jewel', tipmat=None):
	"""Schrotpatrone, Boden nach unten."""
	p.each('brass', [cyl(at(0, -4.4 * s), at(0, -3.7 * s), 1.95 * s, 1.95 * s, .1, 16), cyl(at(0, -3.8 * s), at(0, -.8 * s), 1.6 * s, 1.6 * s, .1, 16)], .1)
	p.each(mat, [cyl(at(0, -.9 * s), at(0, 3.6 * s), 1.55 * s, 1.5 * s, .2, 16)], .1)
	if tipmat:
		p.fuse(tipmat, [cyl(at(0, 3.4 * s), at(0, 4.6 * s), 1.5 * s, 1.2 * s, .1, 16), ball(at(0, 4.6 * s), 1.22 * s)], .2, .1)


def claw(p, x, y, turn, s=1.0, z=0.4, n=3):
	"""Pranke, Krallen zeigen nach +x."""
	at = frame(turn, x, y)
	p.fuse('claw', [ball(at(-1.6 * s, 0, z), (2.6 * s, 2.7 * s, 1.5 * s)), tube([at(-2 * s, 0, z), at(-7 * s, -.4 * s, z)], [2.0 * s, 1.5 * s])], .4, .12)
	for i in range(n):
		k = (i - (n - 1) / 2) * 1.8 * s
		p.each('claw', [tube([at(-.6 * s, k * .8, z), at(1.7 * s, k * 1.25, z + .5)], [.95 * s, .8 * s])], .1)
		p.each('bone', [poly([at(*q)[:2] for q in ((1.5 * s, k * 1.25 + .75 * s), (1.5 * s, k * 1.25 - .7 * s), (5.0 * s, k * 1.1 - .5 * s))], z, z + .8)], .09)


def arrow(p, mat, pts, w=.7, z=.4, head=2.0):
	"""Pfeil entlang einer Linie."""
	pts = [V(*q) for q in pts]
	d = unit(pts[-1] - pts[-2])
	n = V(-d[1], d[0])
	p.fuse(mat, [tube([(*q[:2], z) for q in pts], w)], 0, .1)
	e = pts[-1]
	p.each(mat, [poly([tuple((e + n * head * .75)[:2]), tuple((e - n * head * .75)[:2]), tuple((e + d * head * 1.25)[:2])], z - .5, z + .6)], .1)


def shield(p, x, y, r, z=0.0, face='red'):
	"""Der runde Domschild."""
	p.each('brass', [disk(x, y, r, z - .6, z + .3)], .12)
	p.each(face, [disk(x, y, r * .82, z, z + .6)], .11)
	for i in range(8):
		p.each('brass', [ball(polar(r * .91, i * 45 + 22, z + .5, (x, y)), r * .075)], .08)
	p.fuse('brass', [box((x, y, z + .8), (r * .1, r * .74, .3), bevel=.1), box((x, y, z + .8), (r * .74, r * .1, .3), bevel=.1)], 0, .1)
	p.each('brass', [ball((x, y, z + .9), (r * .27, r * .27, r * .2))], .1)


def bricks(p, x0, x1, y0, y1, z=-1.0, skip=None, w=3.0, h=1.7):
	y, row = y0, 0
	while y < y1:
		x = x0 - (w / 2 if row % 2 else 0)
		while x < x1:
			a, b = max(x, x0), min(x + w, x1)
			if b - a > .5 and not (skip and skip((a + b) / 2, y + h / 2)):
				p.each('stone' if p.u(0, 1) < .7 else 'pale', [box(((a + b) / 2, y + h / 2, z + p.u(-.2, .2)), ((b - a) / 2 - .06, h / 2 - .06, .9), (0, 0, p.u(-2, 2)), .2)], .12)
			x += w
		y += h
		row += 1


def boom(p, x, y, r, z=-.6, n=11):
	"""Explosion aus drei Zackensternen."""
	for m, k, d in (('ember', 1.0, 0), ('fire', .72, .5), ('lamp', .42, 1.0)):
		star = [tuple(polar(r * k * ((1 if j % 4 else .8) if j % 2 == 0 else .6), 360 * j / (2 * n) + 8 * d, 0, (x, y))[:2]) for j in range(2 * n)]
		p.each(m, [poly(star, z + d, z + d + .5)], .1)


def bolt(p, pts, w=1.0, z=.8, mat='flash'):
	pts = [V(*q) for q in pts]
	L, R = [], []
	for i, q in enumerate(pts):
		d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
		n = V(-d[1], d[0]) * w * (1 - i / (len(pts) - 1) * .95)
		L.append(tuple((q + n)[:2]))
		R.append(tuple((q - n)[:2]))
	p.each(mat, [poly(L + R[::-1], z, z + .5)], .09)


def lance(p, turn, x, y, a=-8.0, b=5.0, s=1.0):
	at = frame(turn, x, y)
	shaft(p, at, a, b - 1.4 * s, .55 * s)
	tip(p, lambda u, v, z=0.0: at(u, v + b, z), s)
	return at


# ------------------------------------------------------------ Säbel
def open_wounds():
	p = start(41, 'sabre')
	for i, (x, l) in enumerate(((-4.8, 6.6), (0, 8.4), (4.8, 6.2))):
		at = frame(-20, x, .3 * i)
		w = 1.75
		p.each('black', [poly([at(*q)[:2] for q in ((0, l + .9), (w + .7, 1.4), (w + .3, -2), (0, -l - .9), (-w - .5, -1.2), (-w - .2, 2.4))], -.5, 0)], .1)
		p.each('jewel', [poly([at(*q)[:2] for q in ((0, l), (w, 1.2), (w - .4, -2), (0, -l), (-w, -1), (-w + .3, 2.2))], 0, .5)], .1)
		p.each('ember', [poly([at(*q)[:2] for q in ((.1, l * .6), (.6, 0), (0, -l * .6), (-.5, .4))], .5, .8)], .08)
		e = at(0, -l - 2.2)
		p.fuse('jewel', [ball((e[0], e[1], .2), (.75, .9, .6)), spike((e[0], e[1] + .3, .2), (e[0] + .1, e[1] + 2.0, .2), .55)], .1, .08)
	return p


def air_cut():
	p = start(45, 'sabre')
	p.shrink = .84
	for r, w, m, z in ((9.6, 3.6, 'spirit', -.4), (7.2, 2.0, 'ghost', .2), (5.2, 1.1, 'white', .6)):
		p.each(m, [poly(arc((-3.6, -2.0), r, -38, 98, w, .15, 18), z, z + .5)], .1)
	for x, y, l in ((-6.4, 3.8, 3.4), (-7.0, .6, 4.6), (-6.0, -2.6, 3.8)):
		p.each('ghost', [poly([(x, y + .3), (x + l, y + .12), (x + l, y - .12), (x, y - .3)], 0, .4)], .08)
	return p


def hood(p, x, y, s=1.0, z=0.0, scarf=1, rim=None):
	"""Elias als Schatten: Kapuze, Umhang, wehender Schal, nur die Augen glühen."""
	at = lambda q: (x + q[0] * s, y + q[1] * s)
	body = [(-2.2, 3.0), (2.2, 3.0), (4.0, .8), (4.6, -4.4), (3.0, -3.8), (2.8, -8.6), (.9, -8.6), (.1, -4.6), (-1.0, -8.6), (-3.0, -8.6), (-2.8, -3.8), (-4.8, -5.0), (-4.0, .8)]
	cowl = [(-1.4, 10.4), (1.8, 9.0), (3.4, 5.4), (2.9, 2.6), (0, 1.2), (-2.9, 2.6), (-3.4, 5.4), (-3.0, 8.4)]
	face = [(0, 8.0), (1.6, 7.0), (2.1, 5.2), (1.5, 3.6), (0, 2.9), (-1.5, 3.6), (-2.1, 5.2), (-1.6, 7.0)]
	tail = [(-1.6, 3.0), (-5.0, 4.4), (-7.0, 3.4), (-10.0, 5.4), (-8.4, 1.8), (-5.4, 1.2), (-2.0, 1.0)]
	if rim:
		p.each(rim, [poly([at((a * 1.16, b * 1.05)) for a, b in body], z - .8, z - .4)], .1)
	p.each('thread', [poly([at((a * scarf, b)) for a, b in tail][::scarf], z - .2, z + .3)], .1)
	p.each('black', [poly([at(q) for q in body], z - .3, z + .2)], .12)
	p.each('thread', [poly([at(q) for q in cowl], z + .2, z + .8)], .12)
	p.each('void', [poly([at(q) for q in face], z + .8, z + 1.0)], .08)
	for k in (-1, 1):
		p.each('lamp', [poly([at(q) for q in ((k * .35, 5.0), (k * 1.6, 5.9), (k * 1.35, 4.8))][::k], z + 1.0, z + 1.3)], .06)


def flurry():
	p = start(48, 'sabre')
	for i in range(7):
		T = euler(0, 0, 66 - i * 22)
		sabre(p, lambda a, b, z=0.0, T=T, i=i: tuple(T @ V(a, b + 1.6, z + .25 * i) + V(0, -5.2, 0)), 11.6 - abs(i - 3) * .4, .7, False)
	p.fuse('brass', [ball((0, -4.4, 2.2), (3.6, 3.3, 1.4))], 0, .1)
	p.each('jewel', [ball((0, -4.2, 3.4), 1.3)], .08)
	return p


def ghost_blades():
	p = start(50, 'sabre')
	p.shrink = .84
	at = frame(180, -.4, 3.4)
	n = 9
	wide = [1.5 * (1 - (i / n) ** 5 * .9) for i in range(n + 1)]
	mid = [(-.9 * math.sin(math.pi * i / n * .5) ** 2, 10.4 * i / n) for i in range(n + 1)]
	p.each('spirit', [poly([at(x - w, y)[:2] for (x, y), w in zip(mid, wide)] + [at(x + w, y)[:2] for (x, y), w in list(zip(mid, wide))[::-1]], -.4, .4)], .1)
	p.fuse('spirit', [tube([at(-3.0, -.2, .3), at(0, -.6, .3), at(3.0, -.2, .3)], [.65, .8, .65])], 0, .1)
	p.each('spirit', [tube([at(0, -1.2, .2), at(.2, -4.2, .2)], [.8, .9])], .1)
	p.each('ghost', [ball(at(.2, -5.0, .2), 1.15)], .09)
	for x, y, w, t in ((-5.0, -6.4, 2.4, -6), (4.8, -6.2, 2.4, 7), (-1.8, -8.0, 2.2, 3), (2.6, -8.2, 2.0, -5)):
		p.each('stone', [box((x, y, 1.2), (w, 1.15, .9), (0, 0, t), .3)], .12)
	for s in (-1, 1):
		p.each('ghost', [tube([(s * 3.6, -3.4, .4), (s * 4.6, -1.0, .4), (s * 3.8, 1.2, .4)], [.4, .3, .05])], .07)
	return p


# ------------------------------------------------------------ Lanze
def triple():
	p = start(63, 'spear')
	for x, y, s in ((-5.0, -1.8, .95), (5.0, -1.8, .95), (0, .4, 1.15)):
		at = lambda a, b, z=0.0, x=x, y=y: (x + a, y + b, z)
		shaft(p, at, -7.4 + (0 if x else -1.4), -1.4, .62)
		tip(p, at, s)
	return p


def rod():
	p = start(65, 'spear')
	p.shrink = .84
	at = lambda a, b, z=0.0: (a - 1.0, b - 1.4, z)
	shaft(p, at, -6.4, 1.0, .65)
	tip(p, lambda a, b, z=0.0: at(a, b + 2.2, z), .95)
	bolt(p, [(7.2, 9.6), (3.4, 7.4), (4.6, 5.8), (-.4, 4.4)][::1], 1.3, 1.2)
	for a in (20, 60, 118, 158):
		p.each('flash', [tube([polar(2.0, a, .8, (-1, 5.4)), polar(4.2, a + 6, .8, (-1, 5.4))], [.35, .05])], .07)
	for x, y, w in ((-3.6, -8.2, 2.0), (1.4, -8.4, 2.2), (-1.0, -7.4, 1.6)):
		p.each('stone', [box((x, y, 1), (w, 1.0, 1.0), (0, 0, x * 3), .3)], .12)
	return p


def windmill():
	p = start(66, 'spear')
	for k in range(4):
		a = 45 + k * 90
		f = frame(a, 0, 0)
		p.each('cream' if k % 2 else 'red', [poly([f(*q)[:2] for q in ((.3, 1.6), (3.4, 2.6), (3.0, 8.4), (.3, 8.0))], -.8, -.3)], .1)
		p.each('plank', [tube([f(0, 0, 0), f(0, 8.6, 0)], .42)], .09)
	at = frame(-18, 0, 0)
	shaft(p, lambda a, b, z=0.0: at(a, b, z + 1.2), -7.4, 5.4, .6)
	tip(p, lambda a, b, z=0.0: at(a, b + 5.8, z + 1.2), .72)
	p.each('brass', [ball((0, 0, 1.8), 1.7)], .1)
	return p


def rain():
	p = start(68, 'spear')
	p.each('night', [disk(0, 0, 8.6, -1.4, -.8)], .13)
	p.each('brass', [ring((0, 0, -.8), (0, 0, 1), 8.6, .55)], .1)
	for x, y in ((-5.6, 3.8), (5.8, 1.4), (1.8, 6.6), (-3.2, -5.6)):
		spark(p, x, y, -.7, .8, 'lamp')
	for x, y, s in ((-4.4, .6, .62), (-1.8, -2.6, .7), (1.0, 1.4, .62), (3.4, -3.4, .74), (5.4, 1.8, .55)):
		at = frame(180 - 16, x, y)
		shaft(p, at, -6.4 * s / .7, -1.2, .42)
		tip(p, at, s)
	return p


def sewing():
	p = start(69, 'spear')
	at = lambda a, b, z=0.0: (a - 3.8, b, z)
	p.each('silver', [poly([at(*q)[:2] for q in ((-.95, 7.6), (.95, 7.6), (1.0, -3.0), (0, -8.8), (-1.0, -3.0))], -.4, .5)], .1)
	p.each('ink', [ball(at(0, -4.4, .5), (.42, .95, .3))], .06)
	p.each('brass', [box(at(0, 7.6, .1), (1.7, 1.2, 1.2), bevel=.3)], .1)
	p.each('plank', [cyl((3.6, y, 0), (3.6, y + 1.2, 0), 3.5, 3.5, .15, 22) for y in (-3.4, 3.8)], .11)
	p.each('thread', [cyl((3.6, -2.2 + i * 1.2, 0), (3.6, -1.1 + i * 1.2, 0), 2.7, 2.7, .3, 20) for i in range(5)], .1)
	p.fuse('thread', [tube([(1.2, -1.4, 1.6), (-.6, -6.0, 1.0), (-2.6, -6.6, .9), (-3.8, -4.4, .9), (-5.6, -3.4, .7), (-7.0, -5.8, .7)], .28)], 0, .08)
	return p


def phantom():
	p = start(70, 'spear')
	p.shrink = .92
	hood(p, 0, 0, 1.0, -1.0, 1, 'spirit')
	lance(p, -14, 5.0, -1.4, -8.0, 5.0, .85)
	return p


# ------------------------------------------------------------ Büchse
def tracer():
	p = start(81, 'gun')
	p.fuse('bottle', [cyl((0, -8, 0), (0, 1.6, 0), 3.7, 3.7, .5, 20), cyl((0, 1.2, 0), (0, 4.2, 0), 3.5, 1.3, .3, 20), cyl((0, 4, 0), (0, 6.6, 0), 1.3, 1.3, .1, 16)], .3, .12)
	p.each('brass', [cyl((0, 6.2, 0), (0, 7.0, 0), 1.65)], .09)
	p.each('cork', [cyl((0, 6.8, 0), (0, 8.8, 0), 1.15, 1.35)], .1)
	p.each('cream', [cyl((0, -6.4, 0), (0, .6, 0), 3.95, 3.95, .1, 24)], .11)
	p.fuse('jewel', [ring((0, -2.9, 4.0), (0, 0, 1), 2.1, .34)] + [box((math.cos(a) * 2.2, -2.9 + math.sin(a) * 2.2, 4.0), (.95 if i % 2 == 0 else .25, .25 if i % 2 == 0 else .95, .3), bevel=.05) for i, a in enumerate(np.arange(4) * math.pi / 2)] + [ball((0, -2.9, 4.0), .5)], 0, .08)
	return p


def powder_keg():
	p = start(82, 'gun')
	p.shrink = .84
	p.fuse('plank', [cyl((0, -7.4, 0), (0, -.8, 0), 4.6, 5.8, .1, 18), cyl((0, -.8, 0), (0, 5.4, 0), 5.8, 4.6, .1, 18)], .2, .13)
	for i in range(-3, 4):
		x = 5.5 * math.sin(i * .42)
		p.each('ink', [tube([(x * .82, -7.2, 4.6 * math.cos(i * .42) + .1), (x, -.9, 5.7 * math.cos(i * .42) + .1), (x * .82, 5.2, 4.6 * math.cos(i * .42) + .1)], .13)], .07)
	p.each('iron', [cyl((0, y, 0), (0, y + 1.1, 0), r, r, .1, 24) for y, r in ((-6.4, 5.05), (-2.6, 5.85), (-.2, 5.95), (3.4, 5.35))], .11)
	skull(p, 0, -.6, .95, 5.6)
	p.fuse('cork', [tube([(0, 5.2, 0), (.4, 7.2, 0), (2.6, 8.0, .4), (4.2, 7.4, .6)], .42)], 0, .09)
	boom(p, 5.0, 7.4, 2.4, .9, 7)
	return p


def rocket_jump():
	p = start(83, 'gun')
	p.shrink = .84
	boom(p, 0, -5.4, 6.0, -1.2, 11)
	boot(p, -1.0, 2.0, 1.0, 1.2, 14)
	for x in (-6.4, 6.2):
		p.each('lamp', [poly([(x - .3, 0), (x + .3, 0), (x, 5.0)], 0, .4)], .08)
	return p


def ricochet():
	p = start(84, 'gun')
	p.shrink = .84
	bricks(p, 3.2, 8.4, -7.8, 7.8, -1.0, None, 2.8, 1.95)
	pts = [(-8.0, -6.6), (2.6, .2), (-3.4, 5.0)]
	p.each('fire', [poly([(-8.2, -6.6), (2.4, -.7), (3.2, .2), (-2.8, 5.2), (-3.4, 4.3), (1.2, .3), (-8.0, -6.0)], .2, .6)], .09)
	f = frame(51, -5.2, 6.5)
	p.each('silver', [cyl(f(0, -1.8, .6), f(0, .6, .6), 1.35, 1.35, .1, 16)], .1)
	p.fuse('white', [ball(f(0, .6, .6), (1.35, 2.3, 1.35), (0, 0, 51))], 0, .1)
	spark(p, 3.0, .2, 1.4, 2.6, 'lamp')
	return p


def hot_shells():
	p = start(85, 'gun')
	p.shrink = .84
	for i in range(6):
		a = i * 60 + 12
		c = polar(5.4, a)
		f = frame(a - 58, c[0], c[1])
		p.each('coin', [cyl(f(0, -2.4, .2), f(0, -1.8, .2), 1.65, 1.65, .1, 16), cyl(f(0, -1.9, .2), f(0, 1.6, .2), 1.3, 1.3, .1, 16)], .1)
		p.each('ember', [cyl(f(0, 1.4, .2), f(0, 2.6, .2), 1.25, 1.25, .1, 16)], .09)
		p.each('lamp', [cyl(f(0, 2.5, .2), f(0, 2.75, .2), .95, .95, .05, 14)], .07)
	boom(p, 0, 0, 2.9, -.4, 7)
	return p


def hand(p, x, y, turn, s=1.0, z=1.0, side=1):
	"""Handschuh, Finger zeigen nach oben, Daumen zur Seite side."""
	at = frame(turn, x, y)
	p.fuse('leather', [box(at(0, 0, z), (1.9 * s, 1.9 * s, .9 * s), (0, 0, turn), .5 * s)] + [tube([at((i - 1.5) * 1.05 * s, 1.4 * s, z), at((i - 1.5) * 1.1 * s, (3.9 - abs(i - 1.6) * .5) * s, z + .3)], [.62 * s, .5 * s]) for i in range(4)] + [tube([at(side * 1.6 * s, -.4 * s, z), at(side * 3.0 * s, 1.4 * s, z + .6)], [.7 * s, .55 * s])], .12, .1)
	p.each('brass', [box(at(0, -2.4 * s, z), (2.2 * s, .75 * s, 1.1 * s), (0, 0, turn), .2)], .1)


def fast_hands():
	p = start(86, 'gun')
	at = frame(0, 0, 3.0)
	for x in (-1.55, 1.55):
		p.each('iron', [cyl((x, .4, 0), (x, 8.4, 0), 1.6, 1.6, .1, 18)], .11)
		p.each('ink', [cyl((x, .2, 0), (x, .5, 0), 1.2, 1.2, .05, 16)], .08)
	p.each('brass', [box((0, 1.6, .2), (3.5, .6, 1.9), bevel=.2)], .1)
	for s in (-1, 1):
		shell(p, lambda a, b, z=0.0, s=s: (s * 1.6 + a, -2.6 + b, z + .3), .72)
		hand(p, s * 5.2, -6.0, s * 34, .92, 1.0, -s)
	return p


def trip_mine():
	p = start(89, 'gun')
	p.fuse('iron', [cyl((0, 0, -1.2), (0, 0, .2), 6.0, 6.0, .3, 28), ball((0, 0, .2), (5.0, 5.0, 1.7))], .2, .13)
	for i in range(8):
		q = polar(6.0, i * 45 + 22)
		p.each('brass', [spike((q[0], q[1], -.4), tuple(polar(8.0, i * 45 + 22, -.4)), .95)], .09)
	p.each('brass', [ring((0, 0, 1.4), (0, 0, 1), 3.2, .4)], .09)
	p.each('ember', [ball((0, 0, 2.1), (1.7, 1.7, .9))], .09)
	p.each('lamp', [ball((-.3, .3, 2.9), .6)], .07)
	p.each('silver', [tube([(-9.6, -7.0, 1.4), (0, -4.6, 2.0), (9.6, -6.6, 1.4)], .24)], .07)
	return p


# ------------------------------------------------------------ Domschild
def squash():
	p = start(101, 'door')
	bricks(p, 4.4, 8.6, -7.6, 7.6, -1.0, None, 2.4, 1.9)
	shield(p, -5.4, -1.0, 4.4, 0)
	skull(p, 1.4, 1.6, 1.0, 1.0)
	p.each('lamp', [poly([(-1.0, -2.6), (3.4, -.9), (-1.0, -2.0)], .2, .5), poly([(3.6, 4.4), (-.6, 6.8), (3.4, 3.8)], .2, .5)], .08)
	spark(p, 4.2, 1.8, 1.6, 1.8, 'fire')
	return p


def ghost_door():
	p = start(105, 'door')
	p.shrink = .84
	half = [(-5.0, -7.8), (-5.0, 1.6), (-4.0, 4.8), (-2.0, 7.2), (0, 8.4)]
	full = half + [(-x, y) for x, y in half[::-1][1:]]
	p.each('spirit', [poly(full[::-1], -1.0, -.3)], .13)
	inner = [(x * .78, (y - .4) * .88 - .2) for x, y in full]
	p.each('pane_v', [poly(inner[::-1], -.3, .1)], .11)
	p.each('spirit', [box((x, -1.4 + .2 * abs(x), .3), (.24, 6.2, .3), bevel=.05) for x in (0, )], .08)
	for y in (-4.6, 1.2):
		p.fuse('ghost', [tube([(s * 4.4, y, .5), (s * 1.0, y, .5)], [.5, .2]) for s in (-1, 1)], 0, .09)
	p.each('ghost', [ring((s * 1.3, -2.2, .6), (0, 0, 1), .85, .24) for s in (-1, 1)], .07)
	for x, y, l in ((-6.8, -5.6, 3.6), (6.8, -4.6, 4.4), (-6.6, 2.0, 2.8), (6.6, 3.0, 2.6)):
		p.each('ghost', [tube([(x, y, 0), (x + .7, y + l * .5, 0), (x - .2, y + l, 0)], [.45, .35, .05])], .08)
	return p


def stained_glass():
	p = start(106, 'door')
	c = (0, .4)
	outer = [(-5.2, -8.0), (-5.2, -2.0), (-5.0, 2.4), (-3.2, 6.0), (0, 8.4), (3.2, 6.0), (5.0, 2.4), (5.2, -2.0), (5.2, -8.0), (0, -8.0)]
	mats = ['pane_r', 'pane_b', 'pane_g', 'pane_v']
	for i, (a, b) in enumerate(zip(outer, outer[1:] + outer[:1])):
		m = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) * .34
		off = m * (.55 if i in (2, 3, 6, 7) else .2)
		tri = [tuple((V(*q) + off)[:2]) for q in (c, b, a)]
		t2 = [tuple((V(*c) * .55 + V(*q) * .45 + off * 1.0)[:2]) for q in (b, a)]
		p.each(mats[i % 4], [poly([tri[1], tri[2], t2[1], t2[0]], -.3, .3)], .1)
		p.each(mats[(i + 2) % 4], [poly([tuple((V(*c) + off)[:2]), t2[0], t2[1]], -.3, .3)], .1)
	spark(p, 0, .4, .6, 2.6, 'lamp')
	return p


def wrecking():
	p = start(107, 'door')
	for i in range(6):
		f = V(6.8 - i * 1.15, 8.6 - i * 1.5, 0)
		p.each('iron', [ring(tuple(f), (0, 0, 1) if i % 2 else (.8, .6, .2), 1.15, .4)], .09)
	p.fuse('iron', [ball((-1.8, -2.4, .4), 5.4)], 0, .14)
	p.each('brass', [ring((.4, .8, 2.4), (.5, .7, .6), 1.9, .55)], .1)
	for x, y, t, s in ((-8.4, -5.6, 20, 1.1), (-8.0, 1.6, -30, .9), (-6.2, 5.0, 12, .8), (-7.4, -8.4, 5, 1.0)):
		p.each('brick', [box((x, y, 0), (1.5 * s, 1.0 * s, .9), (0, 0, t), .2)], .11)
	spark(p, -7.0, -1.6, 1.8, 2.2, 'fire')
	return p


def foundation():
	p = start(108, 'door')
	for x, y, t in ((-7.0, -5.6, -14), (-3.4, -7.4, -8), (.8, -7.8, 2), (4.6, -7.2, 10), (7.6, -5.4, 17), (-6.2, -8.4, -4), (6.4, -8.6, 6)):
		p.each('stone', [box((x, y, 1.6), (1.9, 1.15, 1.0), (0, 0, t), .3)], .12)
	shield(p, 0, -.6, 5.6, 0)
	for x, y, t, s in ((-7.6, 1.0, 24, .9), (7.4, .8, -30, .9), (-6.4, 4.4, 50, .6), (6.6, 4.2, 10, .6)):
		p.each('pale', [box((x, y, .4), (1.2 * s, .9 * s, .8), (0, 0, t), .2)], .1)
	for a in (28, 62, 118, 152):
		p.each('lamp', [tube([polar(6.6, a, 0, (0, -.6)), polar(9.2, a, 0, (0, -.6))], [.4, .06])], .08)
	return p


def tithe():
	p = start(111, 'door')
	p.fuse('plank', [box((0, -3.2, 0), (5.6, 4.6, 2.6), bevel=.3)], 0, .14)
	p.each('iron', [box((s * 4.0, -3.2, .3), (.7, 4.75, 2.6), bevel=.15) for s in (-1, 1)], .11)
	p.fuse('plank', [box((0, 2.0, 0), (6.2, .9, 3.0), bevel=.3)], 0, .12)
	p.each('ink', [box((0, 2.75, 1.2), (2.4, .28, .7), bevel=.05)], .08)
	p.fuse('brass', [box((0, -2.8, 2.8), (.5, 2.5, .35), bevel=.1), box((0, -2.0, 2.8), (1.7, .5, .35), bevel=.1)], 0, .09)
	for x, y, t, z in ((0, 5.0, 0, 1.0), (-4.2, 6.2, 28, .4), (3.8, 7.4, -22, .4)):
		p.each('coin', [disk(x, y, 1.9, z - .3, z + .3)], .1)
		p.each('brass', [disk(x, y, 1.1, z + .3, z + .5)], .08)
	return p


# ------------------------------------------------------------ Dritter Satz
def dial(p, c, r, a, b, w, mat, z=-.4, head=2.2):
	"""Kreispfeil von Winkel a nach b."""
	p.each(mat, [poly([tuple(polar(r + w / 2, t, 0, c)[:2]) for t in np.linspace(a, b, 26)] + [tuple(polar(r - w / 2, t, 0, c)[:2]) for t in np.linspace(b, a, 26)], z, z + .5)], .1)
	e, s = V(*polar(r, b, 0, c)[:2]), 1 if b > a else -1
	d = V(-math.sin(math.radians(b)) * s, math.cos(math.radians(b)) * s)
	n = V(-d[1], d[0])
	p.each(mat, [poly([tuple((e + n * head * .85)[:2]), tuple((e - n * head * .85)[:2]), tuple((e + d * head * 1.3)[:2])], z - .1, z + .7)], .1)


def da_capo():
	p = start(121, 'sabre')
	p.shrink = .84
	for r, m, w, z in ((7.6, 'spirit', 2.0, -.6), (4.3, 'ghost', 1.4, -.2)):
		for a in (20, 200):
			p.each(m, [poly(arc((0, 0), r, a, a + 140, w, .15, 18), z, z + .5)], .1)
	for s in (1, -1):
		T = euler(0, 0, 45 * s)
		sabre(p, lambda a, b, z=0.0, T=T, s=s: tuple(T @ V(a * s, b - 5.4, z + 1.2 + s * 1.1) + V(0, -.6, 0)), 12.0, .8, lift=1.2 + s * .7)
	p.each('jewel', [ball((s * 6.0, y, 1.4), .95) for s in (-1, 1) for y in (-1.6, 1.6)], .1)
	return p


def notches():
	p = start(122, 'sabre')
	at = frame(-24, 0, 0)
	p.each('plank', [box(at(0, -2.6, 0), (2.5, 5.6, 1.5), (0, 0, -24), .7)], .14)
	p.fuse('brass', [box(at(0, 3.6, .2), (5.0, 1.0, 1.7), (0, 0, -24), .4)] + [ball(at(k * 4.9, 3.6, .2), 1.35) for k in (-1, 1)], .2, .12)
	p.each('brass', [ball(at(0, -8.6, 0), (2.6, 1.7, 1.8), (0, 0, -24))], .11)
	p.each('silver', [poly([at(*q)[:2] for q in ((-1.7, 4.4), (0, 4.4), (0, 10.6), (-1.7, 9.4))], -.4, .5)], .1)
	p.each('white', [poly([at(*q)[:2] for q in ((0, 4.4), (1.7, 4.4), (1.7, 8.2), (0, 10.6))], -.4, .5)], .1)
	for y in (-.4, -4.8):
		p.each('ember', [box(at(k * .95, y, 1.6), (.26, 1.35, .3), (0, 0, -24), .08) for k in (-1.5, -.5, .5, 1.5)], .08)
		p.each('lamp', [tube([at(-2.1, y - 1.0, 2.1), at(2.1, y + 1.0, 2.1)], .28)], .08)
	return p


def ovation():
	p = start(123, 'sabre')
	at = frame(-68, -6.4, -7.0)
	sabre(p, at, 14.0, 1.0)
	c = (.6, 3.0)
	p.fuse('bottle', [tube([(1.0, 2.0, .4), (3.8, -.6, .4), (5.4, -3.4, .4)], [.5, .45, .35])], 0, .1)
	for x, y, t in ((4.6, .4, -30), (2.6, -1.8, 150)):
		f = frame(t, x, y)
		p.each('bottle', [poly([f(*q)[:2] for q in ((0, -.6), (1.1, .8), (0, 3.0), (-1.1, .8))], .3, .8)], .1)
	for n, r, w, m, z in ((5, 2.5, 2.1, 'red', .6), (5, 1.35, 1.6, 'jewel', 1.3), (3, .6, 1.0, 'ember', 2.0)):
		for i in range(n):
			q = polar(r, i * 360 / n + n * z * 20, z, c)
			p.each(m, [ball(tuple(q), (w, w * .8, .8), (0, 0, i * 360 / n + n * z * 20))], .1)
	for x, y, t in ((-6.4, 5.2, 30), (-4.2, 8.0, -40), (6.6, 6.4, 60)):
		p.each('red', [ball((x, y, .3), (1.1, .65, .4), (0, 0, t))], .09)
	return p


def spare_lance():
	p = start(124, 'spear')
	p.shrink = .84
	for x, t, m in ((-1.5, 9, 0), (1.7, -9, 1)):
		at = frame(t, x, -1.0)
		shaft(p, at, -4.0, 4.4, .62)
		tip(p, lambda a, b, z=0.0, at=at: at(a, b + 5.6, z), .85)
		if m:
			e = at(0, 9.2)
			spark(p, e[0] + 1.2, e[1] - .2, 1.4, 2.5, 'lamp')
	p.fuse('leather', [cyl((0, -9.0, .6), (0, .8, .6), 2.9, 3.9, .3, 22)], 0, .14)
	p.each('brass', [cyl((0, y, .6), (0, y + 1.1, .6), r, r, .1, 24) for y, r in ((-.2, 4.15), (-8.6, 3.2))], .11)
	p.each('brass', [poly([(0, -1.8), (1.4, -3.8), (0, -5.8), (-1.4, -3.8)], 4.2, 4.6)], .1)
	return p


def whetted_tip():
	p = start(125, 'spear')
	p.each('stone', [box((2.4, -4.6, -.4), (6.4, 2.6, 1.6), (0, 0, 14), .5)], .14)
	p.each('pale', [box((2.0, -2.6, .4), (6.0, .7, 1.4), (0, 0, 14), .3)], .11)
	at = frame(-118, -4.4, 4.6)
	shaft(p, at, -4.4, 0, .75)
	tip(p, at, 1.5)
	e = at(0, 6.6)
	spark(p, e[0], e[1], 1.6, 3.0, 'fire')
	spark(p, e[0], e[1], 2.1, 1.6, 'lamp')
	for a, r in ((20, 5.0), (48, 6.6), (74, 5.6), (100, 4.6)):
		p.each('fire', [tube([(e[0] + math.cos(math.radians(a)) * 2.6, e[1] + math.sin(math.radians(a)) * 2.6, 1.4), (e[0] + math.cos(math.radians(a)) * r, e[1] + math.sin(math.radians(a)) * r, 1.4)], [.45, .06])], .08)
	return p


def second_wind():
	p = start(126, 'spear')
	p.shrink = .84
	dial(p, (0, 0), 6.8, 60, 372, 2.0, 'spirit', -.8, 2.6)
	lance(p, -38, 0, 0, -8.4, 4.6, 1.0)
	return p


def double_load():
	p = start(127, 'gun')
	for t, m, z in ((36, 'jewel', -.8), (-36, 'silver', 1.8)):
		at = frame(t, 0, -.2)
		shell(p, lambda a, b, zz=0.0, at=at, z=z: at(a, b, zz + z), 1.6, m)
	spark(p, 6.6, 6.0, 3.0, 2.0, 'lamp')
	return p


def bounty_list():
	p = start(128, 'gun')
	p.each('cream', [poly([(-5.6, -8.2), (-2.4, -7.6), (.4, -8.4), (3.0, -7.6), (5.8, -8.2), (5.4, 7.4), (-5.4, 7.8)], -.6, 0)], .14)
	p.each('brass', [ball((0, 7.2, .5), 1.0)], .1)
	for x, y, cross in ((-2.5, 3.0, 1), (2.6, 3.0, 1), (-2.5, -3.4, 1), (2.6, -3.4, 0)):
		skull(p, x, y, .92, .4)
		if cross:
			p.fuse('ember', [tube([(x - 2.1, y - 2.2 * k, 2.6), (x + 2.1, y + 2.0 * k, 2.6)], .38) for k in (-1, 1)], 0, .09)
	return p


def lucky_round():
	p = start(129, 'gun')
	at = frame(-14, 0, -.4)
	shell(p, at, 1.95, 'red')
	c = at(0, 2.6)
	z = 3.2
	p.fuse('bottle', [tube([(c[0], c[1], z), (c[0] + .9, c[1] - 3.4, z)], [.4, .3])], 0, .09)
	for i in range(4):
		f = frame(i * 90 + 31, c[0], c[1])
		p.fuse('leaf', [ball(f(k * .78, 1.95, z + .2), (1.15, 1.25, .5)) for k in (-1, 1)] + [poly([f(*q)[:2] for q in ((0, 0), (1.5, 1.6), (-1.5, 1.6))], z, z + .6)], .15, .1)
	spark(p, -5.8, 5.8, .6, 1.9, 'lamp')
	return p


def second_wing():
	p = start(130, 'door')
	p.shrink = .84
	c = (3.2, 2.4)
	p.each('spirit', [disk(*c, 6.0, -2.0, -1.4)], .12)
	p.each('pane_b', [disk(*c, 4.9, -1.5, -1.0)], .1)
	p.fuse('spirit', [box((*c, -.8), (.6, 4.4, .2), bevel=.1), box((*c, -.8), (4.4, .6, .2), bevel=.1)], 0, .09)
	shield(p, -2.6, -2.0, 6.0, .6)
	return p


def brick_by_brick():
	p = start(131, 'door')
	for y, xs in ((-7.0, (-5.6, 0, 5.6)), (-3.8, (-2.9, 2.9)), (-.6, (-.2,))):
		for i, x in enumerate(xs):
			p.each('stone' if (i + int(y)) % 2 else 'pale', [box((x, y, 0), (2.7, 1.5, 1.4), (0, 0, p.u(-3, 3)), .3)], .13)
	p.each('lamp', [box((.2, 4.0, .3), (2.8, 1.6, 1.4), (0, 0, 6), .3)], .13)
	for a in (15, 52, 90, 128, 165):
		p.each('fire', [tube([polar(3.9, a, .2, (.2, 4.2)), polar(5.6, a, .2, (.2, 4.2))], [.42, .06])], .08)
	return p


def open_house():
	p = start(132, 'door')
	half = [(-5.4, -7.4), (-5.4, 1.8), (-4.2, 5.2), (-2.2, 7.6), (0, 8.8)]
	full = half + [(-x, y) for x, y in half[::-1][1:]]
	p.each('stone', [poly(full[::-1], -1.6, -.8)], .14)
	p.each('fire', [poly([(x * .8, y * .86 - .3) for x, y in full][::-1], -.8, -.5)], .1)
	p.each('lamp', [poly([(x * .5, y * .8 - .6) for x, y in full][::-1], -.5, -.3)], .08)
	p.each('lamp', [poly([(-4.0, -6.8), (4.0, -6.8), (7.0, -9.4), (-7.0, -9.4)][::-1], -.4, -.1)], .1)
	for s in (-1, 1):
		wing = [(s * 4.6, -6.8), (s * 8.4, -8.4), (s * 8.4, 3.0), (s * 7.0, 5.4), (s * 4.6, 5.0)]
		p.each('plank', [poly(wing[::-s], .2, 1.0)], .13)
		for y in (-4.6, 1.4):
			p.each('iron', [tube([(s * 4.9, y + .2, 1.2), (s * 7.8, y - .5, 1.2)], [.55, .35])], .09)
		p.each('brass', [ring((s * 7.4, -2.0, 1.3), (0, 0, 1), .8, .26)], .08)
	return p


CATALOG = [open_wounds, air_cut, flurry, ghost_blades, triple, rod, windmill, rain, sewing, phantom, tracer, powder_keg, rocket_jump, ricochet, hot_shells, fast_hands, trip_mine, squash, ghost_door, stained_glass, wrecking, foundation, tithe,
	da_capo, notches, ovation, spare_lance, whetted_tip, second_wind,
	double_load, bounty_list, lucky_round, second_wing, brick_by_brick, open_house]


if __name__ == '__main__':
	wanted = [f for f in CATALOG if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(4) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
