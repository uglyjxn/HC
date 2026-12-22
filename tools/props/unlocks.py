"""Bilder für das Freischalt-Menü in assets/unlock: Talente, Waffen, Möbel.

python tools/props/unlocks.py [name ...]     ohne Namen alle

Bildraum wie in relics.py: x = rechts, y = oben, z = zum Betrachter.
"""
from signs import *  # noqa: F401,F403
from relics import FACE, LIFT, links, plate, polar, save, stand

kit.MATS.update({
	'velvet': ('16060f 330b1c 54122a 741c36 92304a b04c60', .1, .9, 1.4, 0, 0),
	'velvetb': ('070a1c 0e1634 16244e 203468 304a84 4866a0', .1, .9, 1.4, 0, 0),
	'walnut': ('0e0710 26121a 45221f 673629 8a5136 b27a50', .15, .8, .7, 0, 0),
	'steel': ('0e1024 2c3860 5c7498 9cb8c8 d8ecec ffffff', .5, .8, .5, .8, 0),
	'edge': ('2a3a5c 6484a4 a4c4d0 dcf0ee ffffff ffffff', .2, 1, .3, .6, 0),
	'blood': ('2a0412 6c0a1c a8182a d8343c f87868 ffd0c0', .1, .9, .5, 1.6, .06),
	'enamel': ('050818 0a1230 101e46 182c5c 26427a 3c62a0', .15, .9, .8, .3, 0),
	'grip': ('100814 28141e 4a2026 6c3430 8c5040 b07c60', .5, .4, 1.0, .1, 0),
	'moonlit': ('1c6a70 38a8a0 70dcc8 b0f8e4 e8fffa ffffff', .5, .8, .4, .6, .2),
})


def ribbon(pts, r0, r1, n=14):
	"""Band als weiche Kurve durch vier Stützpunkte."""
	a, b, c, d = (V(q) for q in pts)
	line = [a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3 for t in np.linspace(0, 1, n)]
	return tube(line, [r0 + (r1 - r0) * t for t in np.linspace(0, 1, n)], ((0, 0, 1), .6))


# ------------------------------------------------------------ Talente
def aim():
	"""Fadenkreuz aus Messing, darin eine Silberkugel."""
	p = Prop(21)
	p.fuse('brass', [ring((0, 0, -.6), (0, 0, 1), 6.4, .85)], 0, .12)
	p.fuse('brass', [ring((0, 0, -.6), (0, 0, 1), 4.7, .32)], 0, .1)
	for a in (0, 90, 180, 270):
		p.each('brass', [spike(polar(8.8, a, 0), polar(3.1, a, .2), .8)], .1)
	p.each('jewel', [ball(polar(6.4, a, .5), .75) for a in (45, 135, 225, 315)], .09)
	T = euler(0, 0, -32)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z + 1.6))
	p.fuse('silver', [cyl(at(0, -3.6), at(0, .8), 1.75, 1.75, .15), ball(at(0, .8), (1.75, 1.75, 1.75)), tube([at(0, .6), at(0, 3.6)], [1.7, .35])], .4, .1)
	p.each('brass', [cyl(at(0, -4.4), at(0, -2.4), 1.95, 1.9, .15)], .1)
	return p


def blood():
	"""Blutstropfen aus Glas in einer Messingfassung."""
	p = Prop(22, rim='ff7a80')
	p.fuse('blood', [ball((0, -2.0, 0), (4.9, 4.9, 3.6)), tube([(0, -1, 0), (0, 3.2, 0), (0, 7.6, 0)], [4.0, 2.0, .2], ((0, 0, 1), .75))], .9, .13)
	p.fuse('white', [tube([(-3.0, -1.0, 2.9), (-2.6, 1.0, 2.5), (-1.5, 2.8, 1.9)], [.25, .5, .15])], 0, .08)
	for s in (-1, 1):
		p.fuse('brass', [tube([(s * .6, -8.0, 1), (s * 4.4, -6.4, 1.2), (s * 6.0, -2.4, .8), (s * 5.0, 1.6, .4), (s * 6.4, 3.6, .2)], [.95, .85, .75, .6, .15])], 0, .11)
		p.fuse('brass', [tube([(s * 5.9, -2.8, 1), (s * 7.6, -1.2, .6), (s * 8.2, .8, .4)], [.6, .45, .1])], 0, .1)
	p.each('brass', [ball((0, -7.6, 1.3), 1.5), ball((0, 8.1, 0), .7)], .1)
	p.each('jewel', [ball((0, -7.5, 2.6), .7)], .08)
	return p


def breath():
	"""Sanduhr, in der ein Geisterlicht statt Sand rinnt."""
	p = Prop(23, rim='60ffd0')
	for y in (-7.2, 7.2):
		p.each('brass', [box((0, y, 0), (5.6, .95, 2.8), bevel=.25), box((0, y * .86, 0), (4.6, .5, 2.3), bevel=.2)], .12)
	p.fuse('blind', [ball((0, 3.4, -.2), (3.5, 3.0, 2.4)), ball((0, -3.4, -.2), (3.5, 3.0, 2.4)), cyl((0, -1.6, -.2), (0, 1.6, -.2), .95)], .6, .12)
	p.fuse('ghost', [ball((0, 2.7, 1.2), (2.4, 1.6, 1.4))], 0, .1)
	p.fuse('ghost', [ball((0, -5.0, 1.2), (2.6, 1.1, 1.4)), tube([(0, 2, 1.6), (0, -4.6, 1.8)], [.35, .22])], .6, .09)
	p.each('brass', [tube([(s * 4.5, -6.4, .9), (s * 4.1, 0, .9), (s * 4.5, 6.4, .9)], [.75, .5, .75]) for s in (-1, 1)] + [ball((s * 4.1, 0, 1.1), .85) for s in (-1, 1)], .1)
	return p


def lore():
	"""Foliant mit Beschlägen und einem Auge auf dem Deckel."""
	p = Prop(24, rim='9a7ae8')
	p.each('cream', [box((.7, -.3, -1.0), (5.9, 7.2, 1.2), bevel=.15)], .13)
	p.each('violet', [box((0, 0, .6), (6.2, 7.8, .55), bevel=.25), box((-5.9, 0, -.6), (.8, 7.8, 1.7), bevel=.5)], .13)
	for x, y, a in ((-4.6, 6.4, 180), (5.2, 6.4, 90), (5.2, -6.4, 0), (-4.6, -6.4, 270)):
		sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
		p.each('brass', [plate(sorted([(x + sx * 1.1, y + sy * 1.6), (x - sx * 2.0, y + sy * 1.6), (x + sx * 1.1, y - sy * 1.9)], key=lambda q: math.atan2(q[1] - y, q[0] - x)), 1.0, 1.6)], .1)
	p.each('brass', [ball((-5.2, y, 1.1), .5) for y in (-3, 0, 3)], .08)
	lens = [(.4 + 3.9 * math.cos(t), 2.5 * math.sin(t) * abs(math.sin(t)) ** .4) for t in np.linspace(0, TAU, 28, endpoint=False)]
	p.each('brass', [poly(lens, 1.0, 1.7)], .1)
	p.each('white', [poly([(.4 + (x - .4) * .78, y * .7) for x, y in lens], 1.6, 1.95)], .09)
	p.each('ghost', [ball((.4, 0, 1.9), (1.35, 1.35, .6))], .08)
	p.each('ink', [ball((.4, 0, 2.35), (.4, .95, .35))], .06)
	p.each('brass', [spike(polar(3.4, a, 1.3, (.4, 0)), polar(5.0, a, 1.3, (.4, 0)), .4) for a in (60, 90, 120, 240, 270, 300)], .08)
	return p


def pocket():
	"""Geldkatze, aus der Münzen quellen."""
	p = Prop(25)
	p.fuse('leather', [ball((0, -2.8, 0), (6.6, 5.0, 4.0)), ball((-2.6, -3.8, .6), (4.2, 3.8, 3.6)), ball((2.8, -3.6, .4), (4.0, 3.9, 3.4)), cyl((0, 0, 0), (0, 3.4, 0), 4.2, 2.5, .2)], 1.0, .13)
	for x, y, z, r in ((-2.6, 5.4, -.8, 1.9), (2.4, 5.6, -.8, 1.9), (0, 6.3, .2, 2.1)):
		p.each('brass', [cyl((x, y, z - .3), (x, y, z + .4), r, r, .1, 18)], .1)
		p.fuse('brass', [ring((x, y, z + .4), (0, 0, 1), r - .45, .22)], 0, .08)
	p.fuse('leather', [tube([(math.cos(t) * 3.7, 4.2 + .35 * math.sin(t * 5), math.sin(t) * 2.4) for t in np.linspace(0, TAU, 40)], .95)], 0, .12)
	p.fuse('red', [ring((0, 2.7, 0), (0, 1, 0), 2.95, .55, .8), tube([(1.2, 2.5, 3.0), (2.8, .4, 3.8), (2.2, -1.8, 4.6)], [.5, .45, .35]), tube([(1.0, 2.5, 3.0), (.6, .2, 3.8), (1.0, -1.4, 4.4)], [.5, .45, .35])], .1, .1)
	p.each('brass', [cyl((x, y, 3.6 - i), (x, y, 4.3 - i), 1.8, 1.8, .1, 18) for i, (x, y) in enumerate(((-6.0, -7.0), (6.2, -6.9)))], .1)
	p.fuse('brass', [ball((-1.8, -3.6, 4.0), (1.5, 1.5, .8))], 0, .09)
	return p


def shadow():
	"""Stiefel mit Rabenflügel."""
	p = Prop(26, rim='7a8af0')
	p.fuse('grip', [tube([(1.6, 6.6, 0), (1.5, 2.4, 0), (1.2, -2.6, 0)], [2.6, 2.3, 2.1], ((0, 0, 1), .85)), tube([(1.2, -3.8, 0), (-2.2, -4.6, 0), (-5.6, -5.0, 0)], [2.2, 1.9, 1.35], ((0, 0, 1), .9))], .8, .13)
	p.fuse('jet', [box((-2.2, -6.25, .1), (5.1, .6, 2.0), bevel=.3), box((1.9, -6.9, .1), (1.6, 1.1, 1.9), bevel=.2)], .2, .11)
	p.each('leather', [cyl((1.6, 5.6, 0), (1.7, 7.8, 0), 2.9, 3.1, .2, 14, .85)], .12)
	p.each('brass', [box((.2, -2.4, 2.2), (1.0, .8, .4), bevel=.1)], .08)
	p.fuse('leather', [tube([(-1.4, -2.2, 1.2), (.8, -2.5, 2.1), (3.2, -2.4, 1.0)], .55)], 0, .1)
	for i, (l, a) in enumerate(((8.4, 38), (7.6, 20), (6.4, 2), (4.8, -18))):
		b = V(2.6, 2.4 - i * 1.0, 1.4 + i * .3)
		e = b + V(math.cos(math.radians(a)) * l, math.sin(math.radians(a)) * l, 0)
		p.each('velvetb' if i % 2 else 'jet', [tube([b, (b + e) / 2 + V(0, -.5, .3), e], [.9, 1.25, .1], ((0, 0, 1), .4))], .1)
	p.each('brass', [ball((2.6, 1.6, 2.6), 1.25)], .09)
	p.each('ghost', [ball((2.6, 1.6, 3.6), .55)], .07)
	return p


def silver():
	"""Mondsichel aus Silber mit violettem Stein und Kette."""
	p = Prop(27, rim='a070ff')
	pts = [polar(6.6, a, 0, (0, -.6))[:2] for a in np.linspace(40, 320, 40)] + [polar(5.1, a, 0, (2.1, -.6))[:2] for a in np.linspace(302, 58, 30)]
	p.fuse('silver', [poly([tuple(q) for q in pts], -.9, 1.0)], 0, .12)
	p.each('arcane', [ball((2.0, -.6, .3), (1.9, 2.6, 1.3))], .1)
	p.fuse('silver', [ring((2.0, -.6, .1), (0, 0, 1), 2.6, .38), tube([(-1.0, -.6, .2), (-4, -.6, .5)], [.4, .6]), spike((2.0, 2.0, .1), (2.0, 4.2, .1), .6), spike((2.0, -3.2, .1), (2.0, -6.2, .1), .6)], .15, .09)
	p.each('silver', [ball(polar(5.6, a, 1.0, (-.4, -.6)), .42) for a in (120, 150, 210, 240)], .08)
	links(p, [(-1.6, 6.4, 0), (-.4, 7.6, 0), (1.0, 8.4, 0), (2.6, 8.7, 0), (4.2, 8.4, 0), (5.6, 7.6, 0), (6.7, 6.4, 0)], 'silver', .75, .26)
	return p


def reset():
	"""Zwei Zahnräder, rückwärts laufend."""
	p = Prop(28)
	for x, y, r, n, m in ((-2.0, 1.6, 4.4, 10, 'brass'), (4.2, -4.2, 2.9, 8, 'iron')):
		teeth = [box(polar(r + .6, 360 * i / n, 0, (x, y)), (.95, .85, .8), (0, 0, 360 * i / n), .12) for i in range(n)]
		p.fuse(m, [cyl((x, y, -.7), (x, y, .7), r, r, .15, 28), cyl((x, y, -2), (x, y, 2), r * .62).cut()] + teeth, 0, .12)
		p.fuse(m, [box((x, y, 0), (r * .7, .5, .5), (0, 0, a), .1) for a in (30, 90, 150)] + [cyl((x, y, -.6), (x, y, 1.0), r * .28)], 0, .1)
	return p


# ------------------------------------------------------------ Waffen (rund 34 lang)
def sabre():
	"""Jägersäbel, die Klinge gebogen, Korb aus Messing."""
	p = Prop(31, rim='6fa8ff')
	T = euler(0, 0, -45)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z))
	n = 34
	mid = [(3.4 * (i / n) ** 2 - .5 * math.sin(math.pi * i / n), -7 + 27 * i / n) for i in range(n + 1)]
	w = lambda i: 1.55 * (1 - .12 * i / n) if i < n * .8 else 1.36 * (1 - ((i / n - .8) / .2) ** 1.8) + .02
	back = [at(x - w(i) * .8, y)[:2] for i, (x, y) in enumerate(mid)]
	ridge = [at(x + w(i) * .1, y)[:2] for i, (x, y) in enumerate(mid)]
	front = [at(x + w(i) * .95, y)[:2] for i, (x, y) in enumerate(mid)]
	p.fuse('steel', [poly(back + ridge[::-1], -.35, .45)], 0, .12)
	p.fuse('edge', [poly(ridge + front[::-1], -.35, .45)], 0, .12)
	# Hohlkehle und Runen
	p.fuse('iron', [tube([at(x - w(i) * .3, y, .5) for i, (x, y) in enumerate(mid[1:22])], .17)], 0, .09)
	for i in (3, 6, 9, 12):
		x, y = mid[i]
		p.each('moonlit', [plate([at(x - .3 + a, y + b)[:2] for a, b in ((0, -.8), (.42, 0), (0, .8), (-.42, 0))], .4, .85)], .07)
	# Gefäß
	p.fuse('brass', [tube([at(-3.6, -8.4, .3), at(-2.2, -7.5, .3), at(0, -7.4, .3), at(2.6, -7.6, .3)], [.95, .7, .95, .8]), ball(at(-3.7, -8.5, .3), 1.05)], .2, .11)
	p.fuse('brass', [tube([at(2.4, -7.7, .3), at(4.5, -9.4, .3), at(4.7, -12, .3), at(3.4, -14.6, .3), at(.6, -15.8, .3)], [.85, .75, .7, .7, .8])], 0, .11)
	p.fuse('brass', [tube([at(1.2, -7.8, 1.2), at(3.0, -9.6, 1.6), at(3.4, -12, 1.4), at(2.2, -14.6, .9)], .42)], 0, .09)
	p.fuse('grip', [tube([at(0, -8.2), at(.3, -11), at(0, -14.6)], [1.15, 1.35, 1.1])], 0, .11)
	p.each('brass', [ring(at(.1, -9.2 - i * 1.25), T @ V(0, 1, 0), 1.24, .2) for i in range(5)], .07)
	p.fuse('brass', [ball(at(-.1, -16), (1.7, 1.7, 1.5))], 0, .1)
	p.each('jewel', [ball(at(-.1, -16, 1.5), .7), ball(at(0, -7.4, 1.2), .75)], .08)
	# Portepee
	p.fuse('red', [ribbon([at(-.6, -16.6, .4), at(-4.2, -20.5, .6), at(-2.6, -12.5, .6), at(-7.2, -17.0, .5)], .4, .85), ribbon([at(-.6, -16.6, .3), at(-2.0, -21.5, .3), at(-4.0, -17.0, .3), at(-6.0, -21.0, .3)], .4, .8)], .1, .1)
	return p


def spear():
	"""Silberlanze mit Blattspitze, Mondstein und Bändern."""
	p = Prop(32, rim='70e0ff')
	T = euler(0, 0, -45)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z))
	xy = lambda *q: [at(*a)[:2] for a in q]
	p.fuse('plank', [tube([at(0, -20), at(0, 7)], .85)], 0, .12)
	p.each('silver', [cyl(at(0, y), at(0, y + 1.0), 1.15, 1.15, .15) for y in (-15, -8.5, -1, 4.4)], .1)
	p.fuse('grip', [tube([at(0, -7.4), at(0, -1.2)], 1.05)], 0, .11)
	p.each('silver', [ring(at(0, -6.6 + i * 1.05), T @ V(.25, 1, 0), 1.08, .16) for i in range(5)], .07)
	p.fuse('silver', [tube([at(0, -19.5), at(0, -21), at(0, -23.6)], [1.1, 1.2, .05])], 0, .1)
	# Tülle und Blatt
	p.fuse('silver', [cyl(at(0, 5.4), at(0, 9.2), 1.35, 1.0, .15)], 0, .1)
	p.fuse('steel', [poly(xy((0, 8.4), (0, 21.5), (-1.2, 18.2), (-2.7, 13), (-2.3, 10.4)), -.4, .5)], 0, .12)
	p.fuse('edge', [poly(xy((0, 21.5), (0, 8.4), (2.3, 10.4), (2.7, 13), (1.2, 18.2)), -.4, .5)], 0, .12)
	for s in (-1, 1):
		p.fuse('silver', [tube([at(s * .6, 8, .3), at(s * 2.8, 8.0, .3), at(s * 4.4, 9.6, .2), at(s * 4.2, 11.8, .1)], [.8, .7, .5, .08])], 0, .1)
		p.fuse('silver', [tube([at(s * .6, 7, .3), at(s * 2.6, 5.8, .3), at(s * 3.2, 4.2, .2)], [.6, .5, .08])], 0, .1)
	p.fuse('brass', [ring(at(0, 9.0, .6), (0, 0, 1), 1.35, .36)], 0, .08)
	p.each('ghost', [ball(at(0, 9.0, .8), 1.0)], .08)
	p.each('moonlit', [plate(xy((0, 11.4), (.42, 14), (0, 18), (-.42, 14)), .45, .8)], .07)
	p.fuse('teal', [ribbon([at(.9, 5.0, .6), at(6.0, 3.6, .6), at(1.4, -1.0, .5), at(6.4, -3.4, .3)], .45, .95), ribbon([at(.9, 4.8, .4), at(4.6, 6.0, .3), at(4.6, .4, .2), at(8.6, .8, .1)], .45, .85)], .1, .1)
	return p


# ------------------------------------------------------------ Möbel
def dial(spokes=8):
	"""Zifferblatt der Turmuhr: 13 Stundensteine, Emaille, in der Mitte Zahnräder."""
	p = Prop(41)
	p.fuse('enamel', [cyl((0, 0, -3), (0, 0, -2), 37.5, 37.5, .1)], 0, .5)
	p.fuse('brass', [ring((0, 0, -1.4), (0, 0, 1), 37.5, 1.9)], 0, .34)
	p.fuse('walnut', [ring((0, 0, -1.8), (0, 0, 1), 34.8, 1.1, .7)], 0, .3)
	p.fuse('brass', [ring((0, 0, -1.7), (0, 0, 1), 33.2, .55)], 0, .22)
	p.fuse('brass', [ring((0, 0, -1.9), (0, 0, 1), 17.2, .75)], 0, .22)
	p.fuse('brass', [ring((0, 0, -1.9), (0, 0, 1), 15.8, .3)], 0, .16)
	for i in range(13):
		a = 90 + i * 360 / 13
		p.each('brass', [ball(polar(37.5, a, .2), 1.9)], .16)
		p.each('jewel', [ball(polar(37.5, a, 1.8), .95)], .12)
	for i in range(65):
		a = 90 + i * 360 / 65
		if i % 5:
			p.each('brass', [ball(polar(34.9, a, -.8), .42)], .1)
	# Maßwerk zwischen den Fassungen
	for i in range(spokes):
		a = 90 + 180 / spokes + i * 360 / spokes
		p.fuse('brass', [tube([polar(17.6, a, -1.8), polar(32.8, a, -1.8)], [.42, .42])], 0, .14)
		p.each('brass', [ball(polar(25, a, -1.6), .95)], .12)
	return p


def quarters():
	"""Zifferblatt der Rüstkammer: vier Viertel für vier Waffen."""
	return dial(4)


def socket():
	"""Fassung für ein Talent."""
	p = Prop(42)
	p.fuse('night', [cyl((0, 0, -1.6), (0, 0, -.8), 7.4, 7.4, .1)], 0, .16)
	p.fuse('brass', [ring((0, 0, -.4), (0, 0, 1), 7.5, .95)], 0, .13)
	p.each('brass', [ball(polar(7.6, a, 0), 1.1) for a in (45, 135, 225, 315)], .1)
	return p


def cabinet():
	"""Schaukasten aus Nussholz: 4 × 2 Fächer mit Samt."""
	return shelf(4, 2, 12.6, 13.0, 'velvet')


def rackwall():
	"""Waffenwand: vier hohe Felder, darunter je zwei Kästchen."""
	return shelf(4, 1, 15.2, 21.0, 'velvetb', 7.6)


def shelf(cols, rows, w, h, cloth, small=0.0):
	p = Prop(43)
	W, H = cols * w / 2, (rows * h + small) / 2
	p.each(cloth, [box((0, 0, -4), (W, H, .5), bevel=.1)], .5)
	for x in np.linspace(-W, W, cols + 1):
		p.each('walnut', [box((x, 0, -1.6), (.62, H, 2.2), bevel=.15)], .2)
	ys = [-H + small + i * h for i in range(rows + 1)] + ([-H] if small else [])
	for y in ys:
		p.each('walnut', [box((0, y, -1.5), (W, .62, 2.3), bevel=.15)], .2)
	if small:
		for i in range(cols):
			p.each('walnut', [box((-W + (i + .5) * w, -H + small / 2, -1.7), (.45, small / 2, 2.0), bevel=.12)], .16)
	# Rahmen
	for s in (-1, 1):
		p.each('walnut', [box((s * (W + 1.3), 0, -.6), (1.6, H + 2.4, 3.0), bevel=.3), box((0, s * (H + 1.3), -.5), (W + 2.8, 1.5, 3.1), bevel=.3)], .28)
		p.fuse('brass', [tube([(s * (W + .1), -H, 2.0), (s * (W + .1), H, 2.0)], .3)], 0, .14)
		p.fuse('brass', [tube([(-W, s * (H + .1), 2.2), (W, s * (H + .1), 2.2)], .3)], 0, .14)
		for t in (-1, 1):
			c = (s * (W + 1.4), t * (H + 1.4))
			p.each('brass', [box((*c, 1.4), (1.65, 1.65, 1.6), bevel=.35)], .16)
			p.each('jewel', [ball((*c, 3.1), .75)], .1)
	for x in np.linspace(-W, W, cols + 1)[1:-1]:
		for y in ys[1:-1] if not small else ys[:1]:
			p.each('brass', [cyl((x, y, .4), (x, y, 1.4), 1.0, .9, .15, 8)], .11)
	return p


def plinth():
	"""Steinsockel mit Messingrand."""
	p = Prop(44, rim='60d8d0')

	def body():
		p.each('dark', [cyl((0, 0, 0), (0, 0, 2.2), 17, 16.4, .3, 12), cyl((0, 0, 2.2), (0, 0, 4.6), 14.6, 14.0, .3, 12)], .3)
		p.fuse('brass', [ring((0, 0, 4.6), (0, 0, 1), 13.6, .5)], 0, .2)
		p.fuse('night', [cyl((0, 0, 4.4), (0, 0, 4.9), 13.0)], 0, .25)
		p.fuse('ghost', [ring((0, 0, 4.9), (0, 0, 1), 11.4, .22)], 0, .12)
		p.each('brass', [ball((math.cos(a) * 15.6, math.sin(a) * 15.6, 1.6), .8) for a in np.linspace(0, TAU, 12, endpoint=False) + TAU / 24], .12)
	stand(p, body, 24)
	return p


# Name: Maßstab, größte Ausdehnung im Bildraum (0 = nicht einpassen), halbe Breite, halbe Höhe in Spielpunkten
SIZES = {f: (8.0, 16.8, 70, 70) for f in (aim, blood, breath, lore, pocket, shadow, silver, reset)}
SIZES.update({sabre: (9.0, 33, 160, 160), spear: (9.0, 33, 160, 160), dial: (8.0, 0, 322, 322), quarters: (8.0, 0, 322, 322), socket: (7.0, 0, 64, 64),
	cabinet: (13.6, 0, 396, 232), rackwall: (11.8, 0, 408, 218), plinth: (9.0, 0, 170, 80)})


def image(make):
	scale, size, half, tall = SIZES[make]
	p = make()
	v = np.concatenate([part['v'] for part in p.fig.parts])
	fit = min(1, size / (v.max(0) - v.min(0))[:2].max()) if size else 1
	mid = (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
	for part in p.fig.parts:
		part['v'] = (part['v'] - mid) * fit @ FACE.T + V(0, 0, LIFT)
	up = LIFT * UP * scale
	return p.image(scale, half, tall + up, tall - up)


def build(make):
	im = image(make)
	a = im[..., 3]
	if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 60:
		print('ACHTUNG angeschnitten', make.__name__)
	save(im, ROOT / f'assets/unlock/{make.__name__}.png')
	return make.__name__, im.shape


if __name__ == '__main__':
	wanted = [f for f in SIZES if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
