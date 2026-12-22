"""Türschilder in assets/signs: Belohnungszeichen und die vier Schildfassungen.

python tools/props/signs.py [name ...]     z. B. gold board, ohne Namen alle

Bildraum wie in relics.py: x = rechts, y = oben, z = zum Betrachter. Zehn Bildpunkte je Einheit bei
Schildern (zwei je Spielpunkt), sieben bei Zeichen. Die Bildmitte ist der Nullpunkt.
"""
from relics import *  # noqa: F401,F403  setzt auch die matten Metalle
from relics import FACE, ROOT, links, plate, polar, save

kit.MATS.update({
	'brass': ('2a1210 643414 a86a1e dca038 ffdc80 fffbe0', .3, .6, .5, 1.0, 0),
	'night': ('07071a 0d1030 141a44 1c2658 2a3a74 4460a0', .2, .9, .5, .3, 0),
	'enamel': ('08123a 10246a 14307e 183a92 2244a0 7ca4e8', .06, 1, .1, .5, 0),
	'white': ('3a3a58 74789a c4c8d4 e4e4e2 f2efe6 ffffff', .06, 1, .1, .4, 0),
	'paper': ('3a2028 7c5a48 c4a272 e0c694 ead2a2 fff4d4', .12, .8, .5, 0, 0),
	'paperback': ('2c1820 5c3e34 8c6a4c b08e62 ccae7c e4cc9c', .2, .8, .8, 0, 0),
	'rust': ('140a14 3a1c1c 6a3424 9a5430 c4804c e8b480', .7, .5, 1.6, .2, 0),
	'oak': ('150b16 2a1418 442020 5a2c22 6c3826 a06a40', .3, .5, 1.0, 0, 0),
	'jewel': ('3a0818 80101e cc2434 f04a4c ff9080 ffe0d0', .1, .8, .4, 1.4, .1),
})


def poly(pts, z0, z1):
	"""Scheibe mit beliebigem Umriss."""
	A = np.array(pts, float)
	B = np.roll(A, -1, 0)

	def fn(P):
		q = P[:, :2]
		best, inside = np.full(len(q), 1e9), np.zeros(len(q), bool)
		for a, b in zip(A, B):
			d = b - a
			t = np.clip(((q - a) @ d) / max(d @ d, 1e-9), 0, 1)
			best = np.minimum(best, np.hypot(*(q - a - t[:, None] * d).T))
			if a[1] != b[1]:
				cross = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
				inside ^= cross & (q[:, 0] < a[0] + (q[:, 1] - a[1]) * d[0] / d[1])
		return np.maximum(np.where(inside, -best, best), np.maximum(z0 - P[:, 2], P[:, 2] - z1))
	return Prim(fn, (*A.min(0), z0), (*A.max(0), z1))


def outline(p, pts, mat, z, r, res=.1):
	q = [(*a, z) for a in pts]
	p.fuse(mat, [tube(q + q[:1], r)], 0, res)


def scroll(x, y, r, turn, start, z=0.0, n=16, side=1):
	"""Schmiedeeiserne Schnecke."""
	return [polar(r * (1 - .8 * i / n), start + side * turn * i / n, z, (x, y)) for i in range(n + 1)]


# ------------------------------------------------------------ Zeichen
def gold():
	p = Prop(1)
	for x, y, z in ((-3.4, -5.6, -.6), (3.6, -5.8, -.4), (-3.2, -3.6, -.4), (3.7, -3.9, 0), (-3.6, -1.7, -.2)):
		p.each('brass', [cyl((x, y - .8, z), (x, y + .8, z), 3.9, 3.9, .25, 20)], .13)
	p.fuse('brass', [cyl((.8, 2.6, .8), (1.0, 2.7, 2.0), 5.3, 5.3, .2, 24)], 0, .13)
	p.fuse('brass', [ring((1, 2.7, 2.2), (0, 0, 1), 4.6, .5)], 0, .11)
	p.fuse('brass', [plate([(1, .1), (3, 2.7), (1, 5.3), (-1, 2.7)], 1.8, 2.8)], 0, .1)
	return p


def life():
	p = Prop(2, rim='ff8a70')
	lobe = lambda q: tube([(q * 3.3, 2.8, 0), (q * 2.9, .6, 0), (q * 1.5, -3.2, 0), (0, -7.0, 0)], [3.7, 3.5, 2.4, .4], ((0, 0, 1), .75))
	p.fuse('jewel', [lobe(-1), lobe(1), ball((0, .4, 0), (2.8, 2.8, 2.5)), spike((0, 8.0, 1.2), (0, 3.8, 1.2), 1.1).cut()], .7, .14)
	p.fuse('white', [ball((-3.7, 4.0, 2.7), (1.1, .7, .3), (0, 0, 35))], 0, .08)
	return p


def blade():
	p = Prop(3, rim='ff8a40')
	T = euler(0, 0, -38)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z))
	xy = lambda *q: [at(*a)[:2] for a in q]
	p.each('silver', [poly(xy((-1.5, -2.6), (0, -2.6), (0, 10.4), (-1.7, 7.4)), -.4, .5)], .1)
	p.each('white', [poly(xy((0, -2.6), (1.5, -2.6), (1.7, 7.4), (0, 10.4)), -.4, .5)], .1)
	p.fuse('brass', [tube([at(-4.6, -2.0, .4), at(-2, -3.0, .4), at(2, -3.0, .4), at(4.6, -2.0, .4)], [.9, .75, .75, .9])], 0, .1)
	p.each('leather', [tube([at(0, -3.4, .2), at(0, -7.2, .2)], [.85, .95])], .1)
	p.each('brass', [ball(at(0, -8.2, .2), 1.35)], .1)
	p.each('jewel', [ball(at(0, -3.0, 1.1), .8)], .08)
	return p


def boon():
	p = Prop(4, rim='60ffd0')
	p.fuse('brass', [ring((0, 0, -.6), (0, 0, 1), 6.3, .75)], 0, .12)
	star = []
	for i in range(16):
		star.append(tuple(polar((8.8 if i % 4 == 0 else 5.4) if i % 2 == 0 else 2.7, 90 + i * 22.5)[:2]))
	p.fuse('ghost', [poly(star, -.3, .8)], 0, .11)
	p.each('white', [ball((0, 0, .8), 1.5)], .09)
	return p


def relic():
	p = Prop(5)
	p.fuse('brass', [ball((0, 2.7, 0), (5.0, 4.6, 4.2)), box((0, 7.2, 0), (6, 2.2, 6)).cut(), cyl((0, -2.2, 0), (0, -4.8, 0), .95), ball((0, -3.2, 0), (1.7, 1.0, 1.7)), cyl((0, -6.4, 0), (0, -4.6, 0), 4.2, 1.0, .2, 16)], .3, .13)
	p.fuse('brass', [tube([(-5.0, 4.9, .6), (0, 4.7, 4.2), (5.0, 4.9, .6)], .5)], 0, .1)
	p.fuse('violet', [ball((0, 5.0, 0), (4.6, .9, 3.6))], 0, .11)
	p.each('ghost', [ball((0, 1.6, 4.2), (1.2, 1.5, .8))], .08)
	p.each('jewel', [ball((s * 2.9, 1.9, 3.2), .8) for s in (-1, 1)], .08)
	p.each('arcane', [ball(q, r) for q, r in (((-1.4, 7.0, 0), .75), ((1.3, 7.9, 0), .55), ((2.4, 6.6, 0), .5))], .08)
	return p


def step():
	p = Prop(6, rim='c8ff80')
	for y, m in ((-4.6, 'brass'), (.4, 'brass'), (5.4, 'green')):
		p.fuse(m, [poly([(-6.6, y - 3.4), (0, y + 1.2), (6.6, y - 3.4), (6.6, y - .4), (0, y + 4.2), (-6.6, y - .4)][:6], -.6, .7)], 0, .12)
	return p


def shop():
	p = Prop(7)
	p.fuse('brass', [tube([(0, -6.6, 0), (0, 6.4, 0)], [.8, .6]), ball((0, 7.2, 0), 1.1), cyl((0, -8, 0), (0, -6.4, 0), 3.6, 1.2, .2, 14)], .2, .12)
	p.fuse('brass', [tube([(-6.4, 3.8, .5), (0, 5.6, .5), (6.4, 5.8, .5)], [.55, .8, .55])], 0, .11)
	for x, y in ((-5.4, 4.0), (5.4, 5.7)):
		p.each('iron', [tube([(x, y, .5), (x + s * 2.7, y - 6.4, .5)], .26) for s in (-1, 1)], .09)
		p.fuse('brass', [ball((x, y - 6.4, .4), (3.3, 2.0, 2.4)), box((x, y - 4.4, .4), (4, 2, 4)).cut()], 0, .11)
	p.each('coin', [cyl((-5.4, -2.6, 1.0), (-5.4, -1.8, 1.0), 1.7)], .1)
	p.each('jewel', [ball((5.4, -.1, 1), 1.2)], .1)
	return p


def event():
	p = Prop(8, rim='60ffd0')
	lens = lambda k: [(8.4 * k * math.cos(t), 5.0 * k * math.sin(t) * abs(math.sin(t)) ** .3) for t in np.linspace(0, TAU, 28, endpoint=False)]
	p.each('brass', [spike(polar(5.0, a, -.4), polar(8.8, a, -.4), .85) for a in (50, 90, 130, 230, 270, 310)], .1)
	p.fuse('brass', [poly(lens(1), -.8, .5)], 0, .12)
	p.fuse('white', [poly(lens(.78), .3, 1.0)], 0, .1)
	p.fuse('teal', [cyl((0, 0, .8), (0, 0, 1.5), 3.2, 3.1, .1, 20)], 0, .1)
	p.fuse('ink', [cyl((0, 0, 1.4), (0, 0, 1.8), 1.6)], 0, .08)
	p.each('white', [ball((1.1, 1.2, 1.9), .6)], .07)
	return p


def rest():
	p = Prop(9, rim='ff9a40')
	for a, b in (((-6.4, -7.0, .6), (5.4, -4.2, .2)), ((6.4, -7.0, 1.4), (-5.4, -4.2, .8))):
		p.each('plank', [cyl(a, b, 1.35, 1.25, .15, 9)], .12)
	p.fuse('ember', [tube([(0, -3.6, -.4), (-.6, 0, -.4), (.8, 4.4, -.4), (-.4, 8.6, -.4)], [3.6, 4.0, 2.2, .1]), tube([(-2.4, -2, -.4), (-4.2, 1.6, -.4), (-3.4, 4.6, -.4)], [2.2, 1.5, .1]), tube([(2.6, -2, -.4), (4.4, .8, -.4), (4.2, 3.4, -.4)], [2, 1.3, .1])], .5, .13)
	p.fuse('fire', [tube([(0, -3.2, 2), (.3, -.6, 2.2), (-.3, 3.4, 2)], [2.3, 2.1, .1])], .3, .11)
	return p


def treasure():
	p = Prop(10)
	p.each('wood', [box((0, -3.8, 0), (7.4, 3.6, 3), bevel=.25)], .13)
	p.fuse('wood', [cyl((-7.4, 1.6, -.6), (7.4, 1.6, -.6), 4.4, 4.4, .2, 14), box((0, -2.2, 0), (9, 3, 6)).cut()], 0, .14)
	p.each('fire', [box((0, .6, 1.4), (6.6, .7, 2.2), bevel=.2)], .11)
	for x in (-5.2, 5.2):
		p.fuse('brass', [cyl((x - .8, 1.6, -.6), (x + .8, 1.6, -.6), 4.8, 4.8, .1, 14), box((x, -2.0, 0), (3, 3, 6)).cut()], 0, .11)
		p.each('brass', [box((x, -3.8, 0), (.8, 3.8, 3.4), bevel=.15)], .11)
	p.each('brass', [box((0, -.4, 3.6), (1.7, 2.0, .6), bevel=.25)], .1)
	p.each('ink', [ball((0, -.6, 4.3), (.45, .9, .2))], .07)
	return p


def cranium(p, x, y, k, eyes='ember', mat='bone'):
	w = lambda a, b, c=0.0: (x + a * k, y + b * k, c * k)
	p.fuse(mat, [ball(w(0, 1.6), (5.2 * k, 4.8 * k, 4 * k)), box(w(0, -3.2, .8), (2.9 * k, 2.2 * k, 2.2 * k), bevel=.7 * k), ball(w(-2.1, .2, 3.6), (1.65 * k, 1.5 * k, 2.2 * k)).cut(), ball(w(2.1, .2, 3.6), (1.65 * k, 1.5 * k, 2.2 * k)).cut(), spike(w(0, -2.3, 3.5), w(0, -.4, 3.8), .8 * k).cut()], .7 * k, max(.09, .13 * k))
	p.each('ink', [ball(w(s * 2.1, .2, 2.0), (1.5 * k, 1.4 * k, .7 * k)) for s in (-1, 1)] + [box(w(q, -4.6, 3.0), (.2 * k, .9 * k, .3 * k), bevel=.03) for q in (-1.2, 0, 1.2)], .08)
	p.each(eyes, [ball(w(s * 2.0, .1, 2.8), .75 * k) for s in (-1, 1)], .08)


def mini():
	"""Zwischenboss: gehörnter Schädel."""
	p = Prop(11, rim='ff7040')
	for s in (-1, 1):
		p.each('jet', [tube([(s * 3.6, 2.6, 0), (s * 6.8, 4.0, .4), (s * 7.6, 8.0, .2)], [1.7, 1.2, .1])], .12)
	cranium(p, 0, -1.6, 1.15)
	return p


def boss():
	"""Endgegner: gekrönter Schädel."""
	p = Prop(12, rim='ff5050')
	cranium(p, 0, -2.4, 1.12, 'arcane')
	p.fuse('brass', [poly([(-5.4, 2.8), (5.4, 2.8), (6.4, 8.6), (3.0, 5.8), (0, 9.4), (-3.0, 5.8), (-6.4, 8.6)], 1.2, 2.6)], 0, .12)
	p.each('jewel', [ball(q, r) for q, r in (((0, 4.4, 2.8), 1.0), ((-3.3, 4.0, 2.8), .7), ((3.3, 4.0, 2.8), .7))], .09)
	return p


def skull():
	"""Aufsatz für Elite."""
	p = Prop(13, rim='ff7040')
	for s in (-1, 1):
		p.each('pale', [tube([(-s * 6.6, -6.4, -1.5), (s * 6.6, 3.0, -1.5)], .95), ball((-s * 6.8, -6.9, -1.5), 1.3), ball((s * 6.8, 3.4, -1.5), 1.3)], .11)
	cranium(p, 0, .4, 1.1)
	return p


def curse():
	"""Aufsatz für Fluch: violette Flamme mit Auge."""
	p = Prop(14, rim='c080ff')
	p.fuse('arcane', [tube([(0, -4.0, 0), (-.6, 0, 0), (.8, 4.4, 0), (-.4, 8.6, 0)], [4.4, 4.4, 2.2, .1]), tube([(-2.8, -2, 0), (-5.4, 1.6, 0), (-5.0, 5.2, 0)], [2.4, 1.5, .1]), tube([(2.8, -2, 0), (5.4, .8, 0), (5.4, 4.4, 0)], [2.2, 1.4, .1])], .5, .13)
	p.fuse('ink', [ball((0, -3, 4.2), (3.0, 1.7, .6))], 0, .09)
	p.each('ember', [ball((0, -3, 4.9), (.7, 1.4, .3))], .07)
	return p


ICONS = [gold, life, blade, boon, relic, step, shop, event, rest, treasure, mini, boss, skull, curse]


# ------------------------------------------------------------ Schilder (Einheit = 5 Spielpunkte)
def medal():
	"""Fassung 1: Messingmedaillon mit dunklem Glas, sitzt auf der Toruhr."""
	p = Prop(21)
	p.fuse('night', [cyl((0, 0, -1), (0, 0, 0), 9.4, 9.4, .1, 40)], 0, .16)
	for i in range(24):
		p.each('coin', [tube([polar(7.2, i * 15, .05), polar(8.0, i * 15, .05)], .16 if i % 6 else .3)], .08)
	p.fuse('brass', [ring((0, 0, .2), (0, 0, 1), 9.3, .95)], 0, .14)
	p.fuse('brass', [ring((0, 0, .9), (0, 0, 1), 8.4, .32)], 0, .1)
	p.each('brass', [ball(polar(9.4, a, 1.0), .62) for a in range(15, 360, 30)], .1)
	for a in (0, 180):
		p.fuse('brass', [spike(polar(9.6, a), polar(13.0, a), .9)] + [tube(scroll(*polar(10.6, a + s * 9)[:2], 1.2, 260, a, .2, side=s), .32) for s in (-1, 1)], .1, .1)
	p.fuse('brass', [spike(polar(9.6, 270), polar(12.6, 270), .95), ball(polar(10.4, 270), 1.0)], .1, .1)
	return p


def coinlet():
	"""Kleiner Träger für die zweite Belohnung."""
	p = Prop(22)
	p.fuse('night', [cyl((0, 0, -1), (0, 0, 0), 4.6, 4.6, .1, 28)], 0, .13)
	p.fuse('brass', [ring((0, 0, .2), (0, 0, 1), 4.6, .6)], 0, .11)
	return p


def board():
	"""Fassung 2: Wirtshausschild an Ketten. Mitte des runden Aufsatzes bei y = 6."""
	p = Prop(23)
	arc = [(6.6 * math.cos(t), 5.4 + 6.6 * math.sin(t)) for t in np.linspace(.12, math.pi - .12, 18)]
	body = [(-19, 1.6), (-19.6, .2), (-19, -8.6), (-16.6, -10.6), (-6, -10.6), (-3, -12.2), (3, -12.2), (6, -10.6), (16.6, -10.6), (19, -8.6), (19.6, .2), (19, 1.6), (17, 3.0), (8.6, 3.0)]
	shape = body + arc + [(-8.6, 3.0), (-17, 3.0)]
	p.fuse('oak', [poly(shape, -1.2, 0)], 0, .18)
	# Bretterfugen
	for y in (-.7, -4.2, -7.7):
		p.fuse('ink', [tube([(-18.6, y, .02), (-6, y + .1, .02), (6, y - .1, .02), (18.6, y, .02)], .11)], 0, .08)
	outline(p, shape, 'brass', .1, .62, .13)
	p.fuse('night', [cyl((0, 6.0, -.5), (0, 6.0, .3), 5.3, 5.3, .1, 30)], 0, .13)
	p.fuse('brass', [ring((0, 6.0, .4), (0, 0, 1), 5.3, .42)], 0, .1)
	p.each('brass', [ball(q, .7) for q in ((-17.4, 1.0, .5), (17.4, 1.0, .5), (-17.2, -8.6, .5), (17.2, -8.6, .5))], .1)
	# Kragbalken und Ketten
	p.fuse('iron', [tube([(-18.5, 16, -.5), (18.5, 16, -.5)], .62)], 0, .12)
	for s in (-1, 1):
		p.fuse('iron', [tube(scroll(s * 18.6, 14.2, 1.8, 420, 90, -.4, 22, -s), .4)], 0, .1)
		p.fuse('iron', [tube(scroll(s * 9.4, 13.7, 1.7, 400, 90, -.4, 22, -s), .34)], 0, .1)
		links(p, [(s * 14, 15.6 - i * 1.55, 0) for i in range(9)], 'iron', .95, .27)
	p.fuse('snow', [ball((x, y, .2), (a, b, 1.0)) for x, y, a, b in ((-13, 3.3, 3.4, .75), (-10.6, 3.2, 2.0, .6), (-15.4, 3.1, 1.6, .5))], .5, .12)
	p.fuse('snow', [ball((x, y, .2), (a, b, 1.0)) for x, y, a, b in ((14.2, 3.2, 2.6, .7), (12.2, 3.2, 1.8, .5))], .5, .12)
	p.fuse('snow', [ball((x, 16.7, -.3), (a, .55, .8)) for x, a in ((-4, 3), (-1, 2.2), (2, 1.4))], .4, .11)
	return p


def rounded(w, h, r, n=5):
	return [(sx * (w - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a)) for sx, sy, o in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(o, o + 90, n))]


def enamelled(p, pts, mat, edge, screws, chips):
	p.fuse('iron', [poly([(x * 1.0, y) for x, y in pts], -1.0, -.1)], 0, .16)
	k = lambda d: [(x - math.copysign(d, x), y - math.copysign(d, y)) for x, y in pts]
	p.fuse(edge, [poly(k(.35), -.3, .25)], 0, .14)
	p.fuse(mat, [poly(k(1.0), 0, .5)], 0, .14)
	for x, y in screws:
		p.each('brass', [ball((x, y, .6), .62)], .09)
		p.each('ink', [box((x, y, 1.15), (.42, .09, .12), (0, 0, 35), .02)], .05)
	# Abgeplatzte Stellen mit Rost
	for x, y, r in chips:
		q = [tuple(polar(r * p.u(.6, 1.2), a, 0, (x, y))[:2]) for a in range(0, 360, 45)]
		p.fuse('rust', [poly(q, .3, .62)], 0, .08)


def street():
	"""Fassung 3: blaues Straßenschild aus Emaille."""
	p = Prop(24, rim='8fb8ff')
	enamelled(p, rounded(22, 4.6, 1.6), 'enamel', 'white', ((-19.6, 0), (19.6, 0)), ((-20.4, 3.3, .9), (20.6, -3.4, 1.1), (8.5, -4.0, .6)))
	p.fuse('snow', [ball((x, 4.7, .1), (a, b, 1.0)) for x, a, b in ((-9, 4.4, .7), (-5, 3, .55), (-12.6, 2, .45))], .5, .12)
	p.fuse('snow', [ball((x, 4.7, .1), (a, b, 1.0)) for x, a, b in ((13, 2.6, .6), (15.4, 1.6, .45))], .5, .12)
	return p


def tag():
	"""Weißes Zusatzschild für den Lohn."""
	p = Prop(25, rim='8fb8ff')
	enamelled(p, rounded(16, 3.2, 1.2), 'white', 'enamel', ((-14.0, 0), (14.0, 0)), ((14.6, 2.0, .7), (-14.8, -2.2, .6)))
	return p


def number():
	"""Rundes Emailleschild wie eine Hausnummer, trägt das Zeichen."""
	p = Prop(26, rim='8fb8ff')
	p.fuse('iron', [cyl((0, 0, -1), (0, 0, -.1), 7.2, 7.2, .1, 36)], 0, .15)
	p.fuse('white', [cyl((0, 0, -.3), (0, 0, .25), 6.9, 6.9, .1, 36)], 0, .14)
	p.fuse('enamel', [cyl((0, 0, 0), (0, 0, .5), 6.1, 6.1, .1, 36)], 0, .14)
	p.fuse('rust', [poly([tuple(polar(.9 * p.u(.6, 1.2), a, 0, (4.6, -4.7))[:2]) for a in range(0, 360, 45)], .3, .62)], 0, .08)
	return p


def notice():
	"""Fassung 4: angenagelter Aushang mit eingerissenem Rand."""
	p = Prop(27, rim='c0a070')
	w, h = 16.5, 12.5
	pts = []
	for a, b, n in (((-w, h), (w, h), 9), ((w, h), (w, -h), 8), ((w, -h), (-w, -h), 13), ((-w, -h), (-w, h), 8)):
		for i in range(n):
			t = i / n
			j = .75 if n == 13 else .3
			pts.append((a[0] + (b[0] - a[0]) * t + p.u(-.3, .3), a[1] + (b[1] - a[1]) * t + p.u(-j, j)))
	p.fuse('paperback', [poly([(x * 1.01 + .5, y - .6) for x, y in pts], -1.0, -.6)], 0, .18)
	p.fuse('paper', [poly(pts, -.5, 0)], 0, .16)
	# Umgeschlagene Ecke unten links
	p.fuse('paperback', [plate([(-w - .2, -h + 4.0), (-w + 4.4, -h - .2), (-w + 3.6, -h + 3.4)], 0, .5)], 0, .11)
	for x in (-14.6, 14.6):
		p.each('iron', [ball((x, h - 1.7, .4), (.95, .95, .6))], .09)
	return p


def seal():
	"""Siegel aus rotem Lack, trägt die zweite Belohnung."""
	p = Prop(28)
	p.each('red', [tube([(-1.4, -3, -.6), (-2.6, -6, -.6), (-2.2, -8.8, -.6)], [.9, 1.2, 1.2], ((0, 0, 1), .3)), tube([(1.6, -3, -.5), (2.4, -5.6, -.5), (3.4, -8.0, -.5)], [.9, 1.2, 1.2], ((0, 0, 1), .3))], .1)
	p.fuse('red', [ball(tuple(polar(3.6, a, 0)), (1.5 + .35 * (i % 2), 1.5, .8)) for i, a in enumerate(range(0, 360, 40))] + [cyl((0, 0, -.5), (0, 0, .7), 4.3), cyl((0, 0, .45), (0, 0, 2), 3.5).cut()], .4, .12)
	return p


# Helligkeit, unter der eine Fläche im Holzschnitt schwarz wird
INK_LEVEL = {'life': 92, 'boon': 185, 'curse': 170, 'rest': 165, 'gold': 150, 'step': 170, 'relic': 135}

# Schild: halbe Breite und halbe Höhe des Bildes in Einheiten
SIGNS = {medal: (15, 14), coinlet: (6, 6), board: (22, 19), street: (23.5, 6.5), tag: (17.5, 4.5), number: (8, 8), notice: (18.5, 15), seal: (7, 10)}


def picture(p, scale, half, height, fit=False):
	if fit:
		v = np.concatenate([part['v'] for part in p.fig.parts])
		k = 17 / (v.max(0) - v.min(0))[:2].max()
		mid = (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
		for part in p.fig.parts:
			part['v'] = (part['v'] - mid) * k
	for part in p.fig.parts:
		part['v'] = part['v'] @ FACE.T + V(0, 0, LIFT)
	up = LIFT * UP * scale
	return p.image(scale, half * scale, height * scale + up, height * scale - up)


def make(fn):
	im = picture(fn(), 3.5, 10, 10, True) if fn in ICONS else picture(fn(), 5.0, *SIGNS[fn])
	save(im, ROOT / f'assets/signs/{fn.__name__}.png')
	if fn in ICONS:
		# Holzschnitt für den Aushang: nur die dunklen Stufen als Druckfarbe.
		light = im[..., :3].astype(np.float32) @ np.float32([.3, .59, .11])
		solid = np.clip((im[..., 3].astype(np.float32) - 200) / 40, 0, 1)
		cut = np.clip((INK_LEVEL.get(fn.__name__, 125) - light) / 24 + .5, 0, 1) * solid
		save(np.dstack([np.full(im.shape[:2] + (3,), (36, 20, 30), np.uint8), (cut * 255).astype(np.uint8)]), ROOT / f'assets/signs/{fn.__name__}_ink.png')
	return fn.__name__, im.shape


if __name__ == '__main__':
	wanted = [f for f in [*ICONS, *SIGNS] if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(make, wanted, 1):
			print(*done, flush=True)
