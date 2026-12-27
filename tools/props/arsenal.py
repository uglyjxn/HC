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


def red_thread():
	p = start(42, 'sabre')
	at = frame(-36, -4.0, -4.6)
	sabre(p, at, 14.5, 1.2)
	for i in range(5):
		y = 1.4 + i * 2.3
		p.fuse('thread', [tube([at(-2.0, y - .7, -.2), at(-1.4, y, 1.2), at(1.5, y + .9, 1.2), at(2.2, y + 1.7, -.2)], .42)], 0, .09)
	p.fuse('thread', [tube([at(2.2, 12.2, 0), at(4.6, 10.6, .3), at(4.4, 7.4, .3), at(6.6, 5.4, .3), at(5.4, 2.2, .3)], [.42, .42, .4, .4, .25])], 0, .09)
	return p


def riposte():
	p = start(43, 'sabre')
	for s in (1, -1):
		T = euler(0, 0, 45 * s)
		sabre(p, lambda a, b, z=0.0, T=T, s=s: tuple(T @ V(a * s, b - 5.0, z + s * .7) + V(0, -1.4, 0)), 12.6, .8)
	spark(p, 0, .6, 2.2, 3.4, 'fire')
	spark(p, 0, .6, 2.7, 1.9, 'lamp')
	for x, y, r in ((-3.0, 6.0, 1.2), (3.2, 6.4, 1.0), (.2, 8.0, 1.1)):
		spark(p, x, y, .8, r, 'fire')
	return p


def art_pause():
	p = start(44, 'sabre')
	p.fuse('brass', [box((0, 7.6, 0), (5.6, .8, 2.2), bevel=.3), box((0, -7.6, 0), (5.6, .8, 2.2), bevel=.3)], 0, .12)
	p.each('brass', [cyl((s * 4.8, -7, 0), (s * 4.8, 7, 0), .5) for s in (-1, 1)], .1)
	for s in (1, -1):
		p.each('pane_b', [poly([(-3.7, s * 6.8), (3.7, s * 6.8), (3.4, s * 4.0), (.75, s * .4), (-.75, s * .4), (-3.4, s * 4.0)], -.8, -.2)], .1)
	at = frame(180, .2, 6.0)
	sabre(p, at, 12.4, .5, False)
	p.each('brass', [box((0, 6.0, .5), (1.9, .55, .6), bevel=.15)], .09)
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


def cross_step():
	p = start(46, 'sabre')
	p.shrink = .92
	hood(p, .4, 1.0, 1.0, -1.0, 1, 'spirit')
	for x, y in ((-8.6, -9.4), (-4.4, -5.6), (1.6, -6.4), (5.8, -2.6)):
		at = frame(-56, x, y)
		p.each('spirit', [poly([at(a * 1.3, b * 1.3)[:2] for a, b in q], .6, 1.2) for q in (
			((-1.0, -.3), (-1.4, 1.6), (-.6, 3.0), (.6, 3.0), (1.4, 1.6), (1.0, -.3)), ((-.9, -2.4), (-1.0, -1.0), (1.0, -1.0), (.9, -2.4)))], .09)
	return p


def hook_cut():
	p = start(47, 'sabre')
	T = euler(0, 0, 42)
	sabre(p, lambda a, b, z=0.0: tuple(T @ V(a, b - 6.0, z + .8)), 13.4, 1.0)
	at = frame(-42, 0, 0)
	for i in range(5):
		p.each('silver', [ring(at(0, -7.4 + i * 1.7, .1), (at(1, 0)[0] - at(0, 0)[0], at(1, 0)[1] - at(0, 0)[1], 0) if i % 2 else (0, 0, 1), .95, .34)], .08)
	p.fuse('silver', [tube([at(0, .6, 0), at(0, 4.6, 0), at(1.6, 7.6, 0), at(4.4, 7.2, 0), at(5.0, 4.4, 0)], [.9, .95, .95, .8, .5])], 0, .1)
	p.each('white', [poly([at(*q)[:2] for q in ((4.0, 5.2), (6.0, 5.2), (4.9, 1.8))], -.4, .5)], .09)
	return p


def flurry():
	p = start(48, 'sabre')
	for i in range(7):
		T = euler(0, 0, 66 - i * 22)
		sabre(p, lambda a, b, z=0.0, T=T, i=i: tuple(T @ V(a, b + 1.6, z + .25 * i) + V(0, -5.2, 0)), 11.6 - abs(i - 3) * .4, .7, False)
	p.fuse('brass', [ball((0, -4.4, 2.2), (3.6, 3.3, 1.4))], 0, .1)
	p.each('jewel', [ball((0, -4.2, 3.4), 1.3)], .08)
	return p


def coup():
	p = start(49, 'sabre')
	p.fuse('brass', [tube([polar(4.8, a, .2, (0, -6.2)) * V(1, .32, 1) + V(0, -4.2, 0) for a in range(0, 361, 24)], .8)], 0, .11)
	for i, x in enumerate((-4.7, -2.5, 0, 2.5, 4.7)):
		h = -1.6 + (.9 if i % 2 else 0) - (1.2 if i == 2 else 0)
		p.each('brass', [poly([(x - 1.35, -6.2), (x + 1.35, -6.2), (x * 1.12, h)], .3, .9)], .1)
		p.each('jewel', [ball((x * 1.12, h, .7), .62)], .07)
	at = frame(180, 0, 6.0)
	p.each('silver', [poly([at(*q)[:2] for q in ((0, 0), (0, 8.6), (-1.7, 6.0), (-1.5, 0))], .9, 1.7)], .1)
	p.each('white', [poly([at(*q)[:2] for q in ((0, 0), (1.5, 0), (1.7, 6.0), (0, 8.6))], .9, 1.7)], .1)
	p.fuse('brass', [tube([(-3.2, 6.4, 1.3), (0, 6.0, 1.3), (3.2, 6.4, 1.3)], [.6, .8, .6])], 0, .1)
	p.each('leather', [cyl((0, 6.6, 1.2), (0, 9.4, 1.2), .75, .85)], .1)
	p.each('brass', [ball((0, 10.0, 1.2), 1.05)], .09)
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


def encore():
	p = start(51, 'sabre')
	p.shrink = .84
	p.each('spirit', [poly(arc((0, 0), 6.6, 62, 372, 2.6, .5, 34), -.6, -.1)], .1)
	p.each('ghost', [poly(arc((0, 0), 7.4, 110, 360, .8, .1, 30), 0, .4)], .08)
	at = frame(-52, -.6, -1.2)
	sabre(p, at, 10.6, 1.0)
	return p


# ------------------------------------------------------------ Lanze
def bullseye():
	p = start(61, 'spear')
	for r, m, z in ((8.2, 'red', -.6), (6.2, 'cream', -.3), (4.2, 'red', 0), (2.4, 'cream', .3)):
		p.each(m, [disk(0, 0, r, z - .5, z + .1)], .11)
	for x, y in ((-.9, -.6), (.9, -.5), (0, 1.0)):
		p.each('ink', [disk(x, y, .72, .4, .7)], .07)
	for a, r in ((70, 3.4), (190, 3.2), (310, 3.4)):
		p.each('ink', [tube([polar(1.4, a, .6), polar(r, a + 9, .6)], [.24, .06])], .06)
	return p


def shish():
	p = start(62, 'spear')
	at = lance(p, -52, 0, 0, -9.6, 5.6, 1.0)
	for k in (-5.4, -.9, 3.6):
		q = at(0, k)
		skull(p, q[0], q[1], 1.12, .9)
	return p


def triple():
	p = start(63, 'spear')
	for x, y, s in ((-5.0, -1.8, .95), (5.0, -1.8, .95), (0, .4, 1.15)):
		at = lambda a, b, z=0.0, x=x, y=y: (x + a, y + b, z)
		shaft(p, at, -7.4 + (0 if x else -1.4), -1.4, .62)
		tip(p, at, s)
	return p


def backstep():
	p = start(64, 'spear')
	p.shrink = .84
	boot(p, -1.4, -3.6, 1.05, .4)
	lance(p, -90, 1.2, 6.2, -8.4, 2.6, .8)
	arrow(p, 'lamp', [(-2.6, -8.6), (-7.2, -8.6)], .6, .4, 2.0)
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


def pitchfork():
	p = start(67, 'spear')
	p.shrink = .84
	at = frame(-28, -2.0, -2.0)
	shaft(p, at, -7.6, 2.2, .65)
	p.fuse('silver', [tube([at(-2.6, 8.0), at(-2.5, 4.0), at(-1.2, 2.4), at(0, 2.0), at(1.2, 2.4), at(2.5, 4.0), at(2.6, 8.0)], [.12, .7, .75, .8, .75, .7, .12])], 0, .1)
	p.each('brass', [cyl(at(0, .4), at(0, 2.0), .95)], .09)
	g = frame(38, 5.0, 6.0)
	p.fuse('claw', [ball(g(0, 1.7, .4), 1.15), tube([g(0, .8, .4), g(0, -1.6, .4)], [1.0, .8]), tube([g(0, .3, .4), g(2.8, 1.4, .4)], [.5, .3]), tube([g(0, .3, .4), g(-2.8, 1.0, .4)], [.5, .3]), tube([g(.2, -1.4, .4), g(1.8, -3.6, .4)], [.6, .3]), tube([g(-.2, -1.4, .4), g(-1.4, -4.0, .4)], [.6, .3])], .15, .09)
	arrow(p, 'lamp', [(-5.6, 3.0), (-4.8, 5.8), (-2.2, 7.8)], .4, .2, 1.4)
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


def counter():
	p = start(71, 'spear')
	p.shrink = .84
	claw(p, 5.2, 3.6, 212, 1.0, .2)
	lance(p, -52, -3.4, -3.6, -6.4, 2.0, .95)
	spark(p, .6, .2, 2.0, 2.6, 'fire')
	spark(p, .6, .2, 2.5, 1.4, 'lamp')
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


def skeet():
	p = start(87, 'gun')
	for i in range(7):
		a = i * 360 / 7 + 10
		c = polar(1.5 + (i % 3) * .8, a)
		pts = [tuple((c + polar(r, a + d))[:2]) for r, d in ((1.0, -20), (5.0, -22), (5.6, 0), (4.9, 21), (1.2, 18))]
		p.each('orange' if i % 2 else 'red', [poly(pts, -.4, .4)], .1)
		q = [tuple((c + polar(r, a + d))[:2]) for r, d in ((3.0, -20), (3.7, -20), (3.8, 18), (3.1, 18))]
		p.each('ink', [poly(q, .4, .55)], .07)
	boom(p, 0, 0, 2.6, .5, 7)
	return p


def last_shell():
	p = start(88, 'gun')
	p.shrink = .84
	at = frame(-18, -.2, -.6)
	p.each('silver', [cyl(at(0, -7.2), at(0, -6.0), 3.7, 3.7, .2, 24), cyl(at(0, -6.1), at(0, 3.0), 3.1, 3.1, .1, 24)], .12)
	p.fuse('white', [cyl(at(0, 2.8), at(0, 4.2), 3.0, 2.8, .1, 24), ball(at(0, 4.2), (2.8, 4.2, 2.8), (0, 0, -18))], .1, .12)
	p.each('brass', [cyl(at(0, 1.8), at(0, 2.8), 3.25, 3.25, .1, 24)], .1)
	p.fuse('ink', [box(at(0, -2.0, 3.1), (.32, 2.6, .25), (0, 0, -18), .05), box(at(0, -1.0, 3.1), (1.6, .32, .25), (0, 0, -18), .05)], 0, .07)
	spark(p, 5.6, 5.8, .8, 1.7, 'lamp')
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


def quickdraw():
	p = start(90, 'gun')
	p.shrink = .84
	p.each('leather', [box((-3.6, -1.6, -.8), (5.0, 1.3, .8), (0, 0, -8), .3)], .12)
	p.each('brass', [box((-6.4, -1.2, .2), (1.3, 1.7, .4), (0, 0, -8), .2)], .1)
	p.each('coin', [cyl((x, -3.0 - .14 * x, .2), (x, -.6 - .14 * x, .2), .55) for x in (-4.0, -2.6, -1.2)], .08)
	at = frame(-76, -3.0, 2.0)
	p.fuse('plank', [tube([at(-3.0, -4.8, .6), at(-.8, -1.6, .6), at(0, 1.4, .6)], [1.5, 1.3, 1.1])], .1, .11)
	for x in (-.85, .85):
		p.each('iron', [cyl(at(x, .8, 1.0), at(x, 7.4, 1.0), .9, .85, .1, 14)], .1)
	p.each('brass', [cyl(at(0, .4, 1), at(0, 1.6, 1), 1.75)], .1)
	e = at(0, 9.4)
	boom(p, e[0], e[1], 3.4, .2, 8)
	return p


def high_noon():
	p = start(91, 'gun')
	p.each('brass', [disk(0, -1.4, 7.0, -.9, .2)], .13)
	p.each('cream', [disk(0, -1.4, 5.7, 0, .5)], .11)
	for i in range(12):
		p.each('ink', [tube([polar(4.4, i * 30, .55, (0, -1.4)), polar(5.1, i * 30, .55, (0, -1.4))], .3 if i % 3 == 0 else .16)], .06)
	p.each('jewel', [poly([(-.55, -1.8), (.55, -1.8), (.42, 1.6), (0, 3.4), (-.42, 1.6)], .8, 1.1)], .07)
	p.each('ink', [poly([(-.24, -2.4), (.24, -2.4), (.12, 3.0), (0, 3.9), (-.12, 3.0)], 1.1, 1.35)], .06)
	p.each('brass', [ball((0, -1.4, 1.2), .65), cyl((0, 5.4, -.3), (0, 7.0, -.3), 1.0)], .08)
	p.each('brass', [ring((0, 8.2, -.3), (0, 0, 1), 1.5, .42)], .09)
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


def stand_firm():
	p = start(102, 'door')
	shield(p, -2.6, -1.0, 6.0, 0)
	claw(p, 7.6, 5.8, 218, .9, .8)
	for x, y, t in ((2.0, 5.6, 20), (4.8, .2, -50), (.4, 3.4, 80), (3.6, -3.2, 10)):
		f = frame(t, x, y)
		p.each('bone', [poly([f(*q)[:2] for q in ((-.7, -.8), (.8, -.5), (.1, 1.4))], 1.6, 2.1)], .08)
	spark(p, 2.6, 2.6, 1.8, 2.4, 'fire')
	return p


def big_bell():
	p = start(103, 'door')
	p.shrink = .84
	prof = [(5.6, -5.6), (5.0, -4.4), (3.9, -2.0), (3.4, 1.4), (2.8, 3.6), (1.2, 4.8)]
	p.fuse('brass', [cyl((0, a[1], 0), (0, b[1], 0), a[0], b[0], .1, 24) for a, b in zip(prof, prof[1:])], .3, .13)
	p.each('brass', [cyl((0, y, 0), (0, y + .7, 0), r, r, .1, 24) for y, r in ((-6.0, 6.0), (-2.2, 4.25), (2.6, 3.45))], .1)
	p.each('iron', [ball((0, -6.8, .2), 1.5)], .1)
	p.each('brass', [ring((0, 6.0, 0), (0, 0, 1), 1.5, .55)], .1)
	for s in (0, 180):
		for r, w in ((8.0, .9), (10.0, .7)):
			p.each('lamp', [poly(arc((0, -1.4), r, s - 24, s + 24, w, .1, 12), -.2, .3)], .08)
	return p


def plow():
	p = start(104, 'door')
	shield(p, 0, -.2, 5.6, .4, 'pane_b')
	p.each('silver', [poly([(-6.0, -3.0), (0, -7.6), (0, -4.2), (-5.6, -.6)], 1.2, 1.9)], .11)
	p.each('white', [poly([(6.0, -3.0), (5.6, -.6), (0, -4.2), (0, -7.6)], 1.2, 1.9)], .11)
	for s in (-1, 1):
		p.fuse('snow', [ball((s * 6.4, -5.4, 1.0), (2.6, 2.0, 1.4)), ball((s * 8.2, -3.2, .8), (1.9, 1.9, 1.2)), ball((s * 8.8, -.4, .6), (1.3, 1.5, 1.0))], .5, .12)
		p.each('snow', [ball((s * x, y, .8), r) for x, y, r in ((7.6, 2.8, .8), (9.0, 4.2, .55), (6.6, 5.2, .5))], .08)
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


def liturgy():
	p = start(109, 'door')
	for s in (-1, 1):
		p.each('red', [poly([(0, -7.0), (s * 7.6, -5.8), (s * 7.6, .8), (0, -.4)][::s], -.8, -.3)], .12)
		p.each('cream', [poly([(0, -6.2), (s * 3.6, -5.2), (s * 7.0, -5.2), (s * 7.0, 1.4), (s * 3.6, 1.6), (0, .4)][::s], -.2, .5)], .11)
		for i in range(4):
			p.each('ink', [tube([(s * 1.4, -.8 - i * 1.25, .6), (s * 5.8, -.1 - i * 1.25, .6)], .15)], .06)
	p.each('jewel', [poly([(-.5, .4), (.5, .4), (.5, -8.4), (0, -7.6), (-.5, -8.4)], .5, .8)], .08)
	for i, x in enumerate((-5.6, -2.8, 0, 2.8, 5.6)):
		h = 3.6 + (2 - abs(i - 2)) * .9
		p.each('wax', [cyl((x, 2.2, -.8), (x, 2.2 + h - 1, -.8), .85, .8)], .1)
		p.fuse('fire', [ball((x, 2.0 + h, -.7), (.6, .8, .6)), spike((x, 2.2 + h, -.7), (x + .1, 4.4 + h, -.7), .5)], .15, .08)
	return p


def bouncer():
	p = start(110, 'door')
	half = [(0, -8.6), (3.6, -6.0), (6.2, -1.6), (6.6, 6.0), (3.4, 6.6), (0, 8.0)]
	full = half + [(-x, y) for x, y in half[::-1][1:-1]]
	p.each('brass', [poly(full, -1.0, 0)], .13)
	p.each('red', [poly([(x * .85, y * .86) for x, y in full], -.3, .3)], .11)
	p.each('ink', [box((s * 1.7, 3.4, .5), (1.0, .34, .3), (0, 0, -s * 14), .1) for s in (-1, 1)], .07)
	for s, z, y in ((1, .8, -.6), (-1, 1.7, -2.4)):
		p.fuse('silver', [tube([(s * 5.0, 1.0, z), (s * 4.6, -2.0, z), (s * 1.0, y, z + .3), (-s * 2.6, y + .3, z + .3)], [1.4, 1.35, 1.15, 1.05])], .1, .11)
		p.fuse('leather', [ball((-s * 3.8, y + .5, z + .4), (1.6, 1.35, 1.1))], 0, .1)
		p.each('brass', [cyl((-s * 1.7, y + .2, z + .3), (-s * 2.5, y + .3, z + .3), 1.3)], .09)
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


CATALOG = [open_wounds, red_thread, riposte, art_pause, air_cut, cross_step, hook_cut, flurry, coup, ghost_blades, encore,
	bullseye, shish, triple, backstep, rod, windmill, pitchfork, rain, sewing, phantom, counter,
	tracer, powder_keg, rocket_jump, ricochet, hot_shells, fast_hands, skeet, last_shell, trip_mine, quickdraw, high_noon,
	squash, stand_firm, big_bell, plow, ghost_door, stained_glass, wrecking, foundation, liturgy, bouncer, tithe,
	da_capo, notches, ovation, spare_lance, whetted_tip, second_wind,
	double_load, bounty_list, lucky_round, second_wing, brick_by_brick, open_house]


if __name__ == '__main__':
	wanted = [f for f in CATALOG if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(4) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
