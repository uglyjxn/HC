"""Türschilder in assets/signs: Belohnungszeichen und Medaillon.

python tools/props/signs.py [name ...]     z. B. gold medal, ohne Namen alle

Bildraum wie in relics.py: x = rechts, y = oben, z = zum Betrachter. Zwanzig Bildpunkte je Einheit bei
Schildern (vier je Spielpunkt), vierzehn bei Zeichen. Die Bildmitte ist der Nullpunkt.
"""
from relics import *  # noqa: F401,F403  setzt auch die matten Metalle
from relics import FACE, ROOT, plate, polar, save

kit.MATS.update({
	'brass': ('2a1210 643414 a86a1e dca038 ffdc80 fffbe0', .3, .6, .5, 1.0, 0),
	'night': ('07071a 0d1030 141a44 1c2658 2a3a74 4460a0', .2, .9, .5, .3, 0),
	'white': ('3a3a58 74789a c4c8d4 e4e4e2 f2efe6 ffffff', .06, 1, .1, .4, 0),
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


def anvil():
	"""Amboss mit glühendem Eisen: dahinter wird die Waffe umgeschmiedet."""
	p = Prop(11, rim='ff9a50')
	p.fuse('iron', [box((.6, 1.6, 0), (4.6, 1.9, 2.6), bevel=.25), tube([(-3.4, 2.4, 0), (-6.4, 2.6, 0), (-9.0, 3.3, 0)], [1.9, 1.3, .1]), box((6.2, 2.4, 0), (1.6, 1.1, 2.2), bevel=.2)], .4, .13)
	p.fuse('iron', [cyl((.6, -3.6, 0), (.6, 0, 0), 2.7, 2.9, .2, 12), box((.6, -5.0, 0), (4.8, 1.4, 3.0), bevel=.4)], .5, .13)
	p.each('ember', [box((1.2, 4.0, .4), (4.2, .7, 1.0), (0, 0, 5), .2)], .1)
	star = lambda x, y, r: poly([tuple(polar(r if i % 2 == 0 else r * .3, 90 + i * 45, 0, (x, y))[:2]) for i in range(8)], .6, 1.1)
	p.fuse('fire', [star(-2.0, 7.2, 2.2), star(3.4, 8.0, 1.7), star(6.6, 6.4, 1.2)], 0, .09)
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


ICONS = [gold, life, blade, boon, relic, step, anvil, shop, event, rest, treasure, mini, boss, skull, curse]


# ------------------------------------------------------------ Schilder (Einheit = 5 Spielpunkte)
def medal():
	"""Messingmedaillon mit dunklem Glas, sitzt auf der Toruhr."""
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


# Schild: halbe Breite und halbe Höhe des Bildes in Einheiten
SIGNS = {medal: (15, 14), coinlet: (6, 6)}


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
	return fn.__name__, im.shape


if __name__ == '__main__':
	wanted = [f for f in [*ICONS, *SIGNS] if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(make, wanted, 1):
			print(*done, flush=True)
