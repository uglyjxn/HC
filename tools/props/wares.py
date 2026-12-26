"""Waren auf Martas Auslage in assets/wares, gebaut wie die Augment-Symbole.

python tools/props/wares.py [name ...]     z. B. fuse tooth, ohne Namen alle

Die Dateinamen sind die Kennungen aus scripts/run/market.gd.
"""
from arsenal import *  # noqa: F401,F403
from arsenal import boot
from relics import ROOT, candle_stub, image, links, mirror as hand_mirror, polar, save, sealed_letter
from signs import anvil, blade, boon, poly
from augments import spark

WARM, RARE = 'f6bd63', 'ffe27a'
kit.MATS.update({
	'biscuit': ('2c1010 5c2a16 96502a c47a40 e4a868 f8d8a0', .4, .5, 1.4, 0, 0),
	'icing': ('8a5a70 c89aa8 f0d4d4 fff0ec ffffff ffffff', .1, .6, .4, .3, 0),
})


def named(name, make, rim=WARM):
	def fn():
		return make()
	fn.__name__ = name
	return fn


def tonic():
	"""Bauchige Flasche mit rotem Elixier und Herz auf dem Etikett."""
	p = Prop(30, rim=WARM)
	T = euler(0, 0, -12)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z))
	p.fuse('jewel', [ball(at(0, -2.4), (5.4, 5.0, 4.2)), cyl(at(0, 1.4), at(0, 3.0), 1.7)], .9, .13)
	p.fuse('blind', [cyl(at(0, 2.6), at(0, 5.4), 1.6, 1.5, .1), cyl(at(0, 5.0), at(0, 5.8), 2.1, 2.1, .15)], .1, .1)
	p.each('plank', [cyl(at(0, 5.7), at(0, 7.8), 1.25, 1.55, .15, 9)], .1)
	p.each('brass', [ring(at(0, 2.5), tuple(T @ V(0, 1, 0)), 1.8, .38)], .1)
	p.each('cream', [ball(at(0, -2.6, 3.5), (3.3, 2.7, 1.2), (0, 0, -12))], .1)
	p.fuse('red', [ball(at(s * .75, -2.1, 4.7), (.95, .9, .35)) for s in (-1, 1)] + [spike(at(0, -2.3, 4.7), at(0, -4.0, 4.7), 1.35, flat=((0, 0, 1), .3))], .15, .07)
	p.each('white', [ball(at(-3.2, .2, 3.2), (.9, .5, .3), (0, 0, 40))], .07)
	return p


def fuse():
	"""Aufgerollte Zündschnur, das Ende brennt."""
	p = Prop(31, rim=WARM)
	p.shrink = .86
	for r, z in ((5.4, -.6), (3.7, .1), (2.0, .8)):
		p.each('hide', [ring((-1.0, -2.4, z), (0, 0, 1), r, .92)], .1)
	p.each('cream', [tube([polar(r, a - 4, z + .8, (-1.0, -2.4)), polar(r, a + 4, z + .8, (-1.0, -2.4))], .5) for r, z in ((5.4, -.6), (3.7, .1)) for a in range(10, 370, 45)], .09)
	p.each('hide', [tube([(4.3, -2.0, .4), (5.0, 1.4, .6), (3.4, 4.0, .8), (4.6, 6.4, .8)], [.92, .9, .85, .8])], .1)
	spark(p, 4.8, 7.6, 1.0, 3.2)
	spark(p, 1.4, 7.0, .8, 1.2, 'lamp')
	spark(p, 8.0, 5.0, .8, 1.1, 'lamp')
	return p


def dice():
	"""Umgestoßener Lederbecher, davor zwei Würfel aus Knochen."""
	p = Prop(32, rim=WARM)
	T = euler(0, 0, 58)
	at = lambda x, y, z=0.0: tuple(T @ V(x, y, z) + V(1.6, 3.0, -1.5))
	p.fuse('leather', [cyl(at(0, -5.4), at(0, 4.6), 3.3, 4.3, .3, 20)], 0, .13)
	for y, r in ((-5.0, 3.7), (3.9, 4.7)):
		p.each('brass', [cyl(at(0, y - .5), at(0, y + .5), r, r, .15, 20)], .11)
	p.each('ink', [cyl(at(0, 4.5), at(0, 4.75), 3.7, 3.7, .05, 20)], .1)
	for x, y, turn, pips in ((-4.4, -4.2, 14, ((-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1))), (3.2, -5.4, -11, ((-1, 1), (0, 0), (1, -1)))):
		p.each('bone', [box((x, y, 2), (2.6, 2.6, 2.2), (0, 0, turn), .5)], .11)
		D = euler(0, 0, turn)
		p.each('jewel', [ball(tuple(D @ V(a * 1.35, b * 1.35, 0) + V(x, y, 4.2)), (.55, .55, .22)) for a, b in pips], .07)
	return p


def polish():
	"""Blechdose mit Politur, das Tuch darüber, alles blitzt."""
	p = Prop(33, rim=WARM)
	p.shrink = .9
	p.fuse('teal', [cyl((0, -6.4, 0), (0, -.6, 0), 6.2, 6.2, .3, 24)], 0, .13)
	for y in (-6.2, -.9):
		p.each('brass', [cyl((0, y - .5, 0), (0, y + .5, 0), 6.5, 6.5, .2, 24)], .12)
	p.each('cream', [poly([(-3.6, -5.0), (3.6, -5.0), (3.6, -2.2), (-3.6, -2.2)], 5.9, 6.4)], .1)
	spark(p, 0, -3.6, 6.4, 1.4, 'brass')
	p.fuse('red', [tube([(-6.2, .8, 1), (-3.0, 2.6, 2), (.6, 2.4, 2.4), (4.6, 1.2, 2)], [1.0, 2.3, 2.6, 1.6]), tube([(3.6, 1.4, 3), (6.2, -.6, 4), (6.6, -3.4, 4)], [1.7, 1.5, .5])], .7, .12)
	spark(p, -4.6, 6.6, 1, 2.7, 'white')
	spark(p, 2.4, 7.6, 1, 1.7, 'lamp')
	return p


def crackers():
	"""Drei Knallfrösche am selben Docht."""
	p = Prop(34, rim=WARM)
	p.shrink = .9
	for x, turn, z in ((-4.0, 16, 0), (4.0, -16, .4), (0, 0, 1.4)):
		T = euler(0, 0, turn)
		at = lambda a, b, c=0.0, T=T, x=x, z=z: tuple(T @ V(a, b, c) + V(x, -3.0, z))
		p.fuse('red', [cyl(at(0, -4.6), at(0, 3.4), 1.95, 1.95, .25, 16)], 0, .11)
		for y in (-3.6, 2.4):
			p.each('brass', [cyl(at(0, y - .5), at(0, y + .5), 2.12, 2.12, .1, 16)], .1)
		p.each('hide', [tube([at(0, 3.2), at(0, 5.0), (.3 + x * .2, 4.6, z)], .38)], .09)
	p.each('hide', [tube([(.2, 4.4, 1.2), (1.2, 6.2, 1.2)], .5)], .09)
	spark(p, 1.6, 7.2, 1.6, 2.8)
	return p


def tooth():
	"""Backenzahn aus Gold."""
	p = Prop(35, rim=WARM)
	p.shrink = .9
	p.fuse('brass', [ball((-2.5, 2.6, 0), (3.6, 3.9, 3.2)), ball((2.5, 2.6, 0), (3.6, 3.9, 3.2)), ball((0, .6, 0), (4.8, 3.4, 3.0)),
		tube([(-3.3, -.4, 0), (-3.7, -4.4, 0), (-2.9, -8.0, 0)], [2.3, 1.8, .4]), tube([(3.3, -.4, 0), (3.7, -4.4, 0), (2.9, -8.0, 0)], [2.3, 1.8, .4])], .8, .13)
	p.each('white', [ball((-3.3, 4.0, 3.1), (1.0, .55, .25), (0, 0, 40))], .07)
	spark(p, 5.8, 6.4, 1.4, 2.5, 'white')
	spark(p, -6.4, -1.6, 1.0, 1.4, 'lamp')
	return p


def hook():
	"""Zusätzliches Stück Silberkette mit Haken."""
	p = Prop(36, rim=WARM)
	links(p, [(-6.8, 7.4, 0), (-5.0, 6.0, 0), (-3.2, 4.6, 0), (-1.4, 3.2, 0), (.2, 1.8, 0)], 'silver', 1.55, .5)
	p.fuse('silver', [tube([(1.0, 1.2, .4), (3.2, -1.0, .4), (4.8, -3.6, .4), (3.6, -6.6, .4), (.4, -7.4, .4), (-2.0, -5.4, .4), (-2.0, -3.0, .4)], [1.0, 1.2, 1.35, 1.3, 1.15, .9, .15])], .1, .11)
	p.each('silver', [spike((-1.5, -4.6, .5), (.8, -3.2, .5), .7)], .09)
	p.each('brass', [cyl((.7, 1.6, .4), (1.9, .4, .4), 1.5, 1.5, .1, 12)], .1)
	return p


def heel():
	"""Stiefel mit Sprungfeder unter dem Absatz."""
	p = Prop(37, rim=WARM)
	p.shrink = .9
	boot(p, -.6, 2.4, 1.05)
	# Feder vom Absatz bis zur Platte, damit nichts in der Luft hängt.
	p.fuse('silver', [tube([(-2.2 + 1.9 * math.cos(t), -1.0 - t * .3, 1.2 * math.sin(t)) for t in np.linspace(0, 7 * math.pi, 70)], .45)], 0, .09)
	p.each('brass', [cyl((-2.2, -8.3, 0), (-2.2, -7.5, 0), 2.7, 2.7, .1, 14), cyl((-2.2, -1.5, 0), (-2.2, -.9, 0), 2.5, 2.5, .1, 14)], .1)
	for x, y, l in ((3.4, -3.4, 2.6), (5.6, -3.0, 3.6)):
		p.each('ghost', [tube([(x, y - l, 0), (x, y, 0)], [.1, .42])], .08)
	return p


def heart():
	"""Lebkuchenherz mit Zuckerguss."""
	p = Prop(38, rim='ff8a70')
	lobe = lambda q, k=1.0: tube([(q * 3.3 * k, 2.6 * k, 0), (q * 2.9 * k, .4 * k, 0), (q * 1.5 * k, -3.4 * k, 0), (0, -7.2 * k, 0)], [3.9 * k, 3.7 * k, 2.5 * k, .5 * k], ((0, 0, 1), .45))
	p.fuse('biscuit', [lobe(-1), lobe(1), ball((0, .4, 0), (3, 3, 1.7))], .6, .13)
	edge = [(0, 3.0), (1.2, 4.8), (3.2, 5.4), (5.2, 4.4), (5.9, 2.2), (4.8, -.6), (2.6, -3.6), (0, -6.0)]
	edge += [(-x, y) for x, y in edge[1:-1][::-1]]
	p.fuse('icing', [tube([(x, y, 1.75) for x, y in edge + edge[:1]], .42)], 0, .09)
	p.each('red', [ball((x, y, 1.9), (.75, .75, .5)) for x, y in ((-2.6, 1.6), (2.6, 1.6), (0, -2.4))], .08)
	p.each('icing', [tube([(-1.5, .2, 2.0), (0, -.9, 2.0), (1.5, .2, 2.0)], .35)], .08)
	return p


def duo():
	"""Aufgeschlagenes Buch, zwei Federn schreiben in zwei Farben."""
	p = Prop(39, rim=RARE)
	p.each('leather', [poly([(-8.2, -7.0), (0, -8.0), (8.2, -7.0), (8.2, 1.2), (0, .2), (-8.2, 1.2)], -1.4, -.6)], .12)
	for s, ink in ((-1, 'arcane'), (1, 'fire')):
		p.each('cream', [poly([(0, -7.2), (s * 7.6, -6.2), (s * 7.6, 1.6), (0, .8)], -.6, .4)], .11)
		p.each(ink, [tube([(s * 1.2, y, .6), (s * 3.4, y + .5, .6), (s * x, y + .4, .6)], .32) for y, x in ((-1.2, 6.2), (-3.0, 5.0), (-4.8, 5.8))], .08)
		f = lambda u, v, s=s: (s * (.8 + u * .62 + v * .78), -2.0 + u * .78 - v * .62)
		p.each('violet' if s < 0 else 'orange', [poly([f(2.4, -.4), f(5.0, -1.9), f(9.6, -1.6), f(12.4, .2), f(9.0, 1.4), f(4.6, 1.5)], 1.0 + s * .3, 1.6 + s * .3)], .1)
		p.each('white', [tube([(*f(0, 0), 1.8), (*f(11.4, .1), 1.8)], [.2, .28])], .08)
	return p


def seal():
	"""Goldenes Siegel mit Krone am roten Band."""
	p = Prop(40, rim=RARE)
	for s in (-1, 1):
		p.each('red', [poly([(s * .6, -2.0), (s * 4.4, -2.6), (s * 5.6, -9.0), (s * 3.6, -7.8), (s * 1.8, -9.4)], -1.4, -.6)], .11)
	star = [tuple(polar(6.9 if i % 2 else 5.9, i * 11.25, 0, (0, 1.6))[:2]) for i in range(32)]
	p.fuse('brass', [poly(star, -.6, .6)], 0, .12)
	p.fuse('brass', [ring((0, 1.6, .8), (0, 0, 1), 4.7, .45)], 0, .1)
	p.each('jewel', [cyl((0, 1.6, .5), (0, 1.6, .9), 4.3, 4.3, .05, 24)], .11)
	p.fuse('brass', [poly([(-2.9, -.4), (2.9, -.4), (3.4, 3.8), (1.5, 2.0), (0, 4.8), (-1.5, 2.0), (-3.4, 3.8)], .9, 1.6)], 0, .1)
	p.each('white', [ball((x, y, 1.7), .5) for x, y in ((-3.4, 4.0), (0, 5.0), (3.4, 4.0))], .07)
	return p


CATALOG = [named('blessing', boon), named('power', blade), named('augment', anvil),
	named('candle', candle_stub), named('letter', sealed_letter), named('mirror', hand_mirror),
	tonic, fuse, dice, polish, crackers, tooth, hook, heel, heart, duo, seal]
NAMES = [f.__name__ for f in CATALOG]


def build(name):
	im = image(CATALOG[NAMES.index(name)])
	a = im[..., 3]
	if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 60:
		print('ACHTUNG angeschnitten', name)
	# Der weiche Schein läuft zum Rand hin aus, sonst steht das Bild auf der Karte in einem Kasten.
	h, w = a.shape
	y, x = np.mgrid[:h, :w]
	rim = np.clip(np.minimum.reduce([y, x, h - 1 - y, w - 1 - x]) / 40, 0, 1)
	im[..., 3] = np.where(a > 110, a, a * rim).astype(im.dtype)
	save(im, ROOT / f'assets/wares/{name}.png')
	return name


if __name__ == '__main__':
	wanted = [n for n in NAMES if not sys.argv[1:] or n in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
