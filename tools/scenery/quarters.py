"""Deckung der später dazugekommenen Kampfräume (Altstadt und Katakomben). Vorderkante der Grundfläche liegt bei y = 0."""
from kit import *
import town as models
from town import BLOCK, barrel, crate
from under import femur, under


def cask(p, x, z, r, y0, y1, tap=True):
	"""Liegendes Fass mit Dauben, Reifen und Zapfhahn, Boden zum Betrachter."""
	m = (y0 + y1) / 2
	p.fuse('wood', [cyl((x, y0, z), (x, m, z), r * .86, r, .1, 16), cyl((x, m, z), (x, y1, z), r, r * .86, .1, 16), cyl((x, y0 - 1, z), (x, y0 + .5, z), r * .72).cut()], 0, .16)
	p.each('plank', [box((x + (i - 2) * r * .3, y0 + .15, z), (r * .14, .25, r * .72 * math.sqrt(max(.1, 1 - ((i - 2) * .37) ** 2))), bevel=.05) for i in range(5)], .15)
	for t in (.06, .3, .7, .94):
		q = r * (.86 + .14 * (1 - abs(t - .5) * 2)) + .07
		y = y0 + (y1 - y0) * t
		p.each('iron', [cyl((x, y - .3, z), (x, y + .3, z), q, q, .06, 16)], .15)
	if tap:
		p.fuse('gold', [cyl((x, y0 - 1.5, z - r * .4), (x, y0 + .4, z - r * .4), .3), tube([(x, y0 - 1.3, z - r * .4), (x, y0 - 1.5, z - r * .4 - .9)], .28), box((x, y0 - 1.0, z - r * .4 + .7), (.7, .18, .2), bevel=.05)], .05, .1)


def casks(p):
	for x in (-8.7, 0, 8.7):
		cask(p, x, 4.9, 4.2, 2.0, 13.5)
	for x in (-4.35, 4.35):
		cask(p, x, 12.2, 4.0, 2.8, 13.2, x < 0)
	p.each('wood', [box((0, 3.2, .5), (13.4, .7, .5)), box((0, 12, .5), (13.4, .7, .5))] + [spike((s * 13.4, 3.2, .3), (s * 11.6, 3.2, 3.6), .8) for s in (-1, 1)], .17)


def kegs():
	"""Lagerfässer des Brauhofs mit Kupferkanne, Krügen und Laterne."""
	p = Prop(91, height=22)
	p.floorshadow(0, 8, 16, 10.5)
	casks(p)
	p.fuse('gold', [ball((9.2, 7, 10.9), (2.3, 2.3, 2.0)), cyl((9.2, 7, 11.5), (9.2, 7, 14.4), 1.5, 1.1, .1), tube([(10.6, 6.4, 11), (12.6, 5.8, 13), (13.2, 5.6, 14.4)], [.5, .35, .3])], .4, .14)
	for x, y in ((-10.6, .2), (-8.6, -.8), (5.0, -.4)):
		p.fuse('pale', [cyl((x, y, 0), (x, y, 2.2), .9, .85, .1), ring((x + 1.0, y, 1.1), (0, 1, 0), .6, .2)], .05, .11)
		p.each('snow', [ball((x, y, 2.3), (.9, .9, .5))], .12)
	p.lantern(-10.2, 7.4, 9.3, 1.05)
	p.snow(4.4, 8.5, 16.0, 2.6, 3.2)
	p.snow(-4.4, 9.5, 16.0, 2.2, 2.6)
	return p


def cellar():
	"""Weinfässer der Domherren, von Kerzen bewacht."""
	p = Prop(92, rim='ff9a48', height=22)
	p.floorshadow(0, 8, 16, 10.5)
	casks(p)
	p.skull(0, 6, 16.0, 1.3, -12)
	p.candle(-9.8, 6.4, 9.0, 2.8, .5)
	p.candle(-8.2, 5.6, 9.0, 1.7, .45)
	p.candle(9.4, 6, 9.0, 2.2, .5)
	for x, z in ((10.8, 0), (12.3, .1)):
		p.fuse('green', [cyl((x, .2, z), (x, .2, z + 2.4), .7, .7, .1), cyl((x, .2, z + 2.3), (x, .2, z + 4.0), .5, .24, .05)], .2, .1)
	p.fuse('red', [ball((5.0, -.6, 0), (3.4, 1.3, .2)), ball((7.2, -.3, 0), (1.6, .8, .2))], .3, .13)
	return p


def gallows():
	"""Richtstätte: Bohlenpodest, Galgen mit leerer Schlinge, Block und Trommel."""
	p = Prop(93, height=26)
	p.floorshadow(0, 8, 16, 10.5)
	p.each('dark', [box((x, y, 2.4), (.9, .9, 2.4)) for x in (-12, 0, 12) for y in (2, 14)], .18)
	p.each('void', [box((0, 8, 2.2), (12.4, 5.4, 2.1))], .3)
	for i in range(8):
		p.each('plank', [box((-11.9 + i * 3.4, 8, 5.2 + p.u(-.08, .08)), (1.62, 7.6, .5), bevel=.12)], .19)
	p.each('wood', [box((0, .6, 4.3), (13.6, .4, .6))], .17)
	p.each('wood', [tube([(-12, 1.2, .8), (-1, 1.2, 4.2)], .45), tube([(12, 1.2, .8), (1, 1.2, 4.2)], .45)], .15)
	# Galgen
	p.each('wood', [box((-8.4, 11, 15.8), (.95, .95, 10.4), bevel=.15), box((-1.2, 11, 25.4), (9.2, .85, .85), bevel=.15), tube([(-8.2, 11, 18.8), (-2.6, 11, 24.8)], .65)], .18)
	p.each('iron', [box((-8.4, 11, 24.2), (1.15, 1.15, .4)), box((-8.4, 11, 7), (1.2, 1.2, .5))], .13)
	p.fuse('cream', [tube([(4.8, 11, 25.8), (4.8, 10.6, 19.6)], .3), ring((4.8, 10.6, 17.6), (0, 1, 0), 1.8, .3), cyl((4.8, 10.6, 19.0), (4.8, 10.6, 21.2), .55)], .05, .11)
	# Richtblock mit Beil
	p.each('wood', [cyl((8.8, 5, 5.7), (8.8, 5, 9.3), 2.3, 2.0, .15, 12)], .16)
	p.each('cream', [cyl((8.8, 5, 9.2), (8.8, 5, 9.5), 1.7)], .14)
	p.fuse('wood', [tube([(9.0, 4.6, 9.8), (12.4, 3.6, 14.4)], .3)], 0, .11)
	p.fuse('iron', [box((8.9, 4.5, 10.0), (1.6, .25, 1.0), (0, 40, 0), .08)], 0, .11)
	# Trommel
	p.each('red', [cyl((-3.6, 4, 5.7), (-3.6, 4, 8.7), 1.9, 1.9, .05, 16)], .14)
	p.each('gold', [cyl((-3.6, 4, z), (-3.6, 4, z + .45), 2.05, 2.05, .05, 16) for z in (5.7, 8.4)], .12)
	p.each('cream', [cyl((-3.6, 4, 8.8), (-3.6, 4, 9.0), 1.75)], .13)
	p.lantern(-12.0, 3.4, 5.8, 1.0)
	p.snow(3, 11, 26.2, 3.2, 1.0, .7)
	p.snow(3.4, 12.6, 5.7, 3.6, 1.8, .7)
	return p


def timber():
	"""Stapel aus Baumstämmen und Bohlen, davor Säge und Bock."""
	p = Prop(94, height=20)
	p.floorshadow(0, 8, 16, 10.5)
	for row, n in enumerate((4, 3, 2)):
		for i in range(n):
			y, z = 2.6 + row * 1.75 + i * 3.5, 1.9 + row * 3.1
			o, r = p.u(-.9, .9), p.u(1.72, 1.9)
			p.fuse('wood' if (i + row) % 2 else 'plank', [cyl((-12.6 + o, y, z), (12.4 + o, y, z), r, r * .95, .12, 14)] + [cyl((x := p.u(-8, 8), y, z), (x + .5, y - .6, z + 2.4), .5, .35)], .1, .19)
			p.each('cream', [cyl((s * 12.3 + o, y, z), (s * 12.9 + o, y, z), r * .82) for s in (-1, 1)], .14)
	p.each('iron', [box((s * 12.8, 1.0, 5), (.5, .5, 5)) for s in (-1, 1)], .15)
	p.chain((-12.8, .6, 6.4), (12.8, .6, 6.4), 19, .62)
	# Bohlen oben
	for i in range(3):
		p.each('plank', [box((-1 + p.u(-1, 1), 7.8 + p.u(-.4, .4), 11.0 + i * .85), (9.5, 2.2, .38), (0, 0, p.u(-5, 5)), .08)], .15)
	# Bundsäge lehnt davor
	p.fuse('iron', [box((3.4, -.6, 3.4), (5.6, .14, 1.0), (-14, 14, 0), .03)] + [spike((-1.8 + i * 1.15, -.7, 3.7 - i * .28), (-1.8 + i * 1.15, -.8, 2.0 - i * .28), .4) for i in range(10)], 0, .1)
	p.fuse('wood', [tube([(-2.4, -.6, 6.4), (-2.6, -.6, 3.6)], .42), tube([(9.0, -.6, 3.4), (8.8, -.6, .6)], .42)], 0, .12)
	p.lantern(-9.4, 7.4, 8.4, 1.1)
	p.snow(4, 7.8, 13.3, 4.6, 1.8, .9)
	p.snow(-10, 3.4, 3.8, 2.4, 1.0, .6)
	return p


def puppets():
	"""Marionettenbühne der Gaukler: Samtvorhang, Mond und zwei Figuren an Fäden."""
	p = Prop(95, height=26)
	p.floorshadow(0, 8, 16, 10.5)
	p.each('plank', [box((0, 8, 3.6), (12.6, 6.6, 3.6))], .22)
	for i in range(9):
		p.each('red' if i % 2 else 'cream', [box((-11.2 + i * 2.8, 1.1, 3.6), (1.36, .35, 3.4), bevel=.08)], .15)
	p.each('wood', [box((0, 7.6, 7.6), (13.4, 7.4, .5)), box((0, .9, .5), (13.2, .5, .5))], .18)
	p.each('teal', [box((0, 14.2, 13.4), (11.8, .4, 5.6))], .22)
	p.fuse('lamp', [cyl((6.0, 13.7, 15.4), (6.0, 13.2, 15.4), 1.9), cyl((6.9, 14.2, 15.9), (6.9, 12.6, 15.9), 1.6).cut()], 0, .13)
	p.each('gold', [ball((x, 13.6, z), .32) for x, z in ((-6.4, 16.4), (-1.4, 17.0), (.6, 14.8), (8.6, 13.0), (-7.2, 13.4))], .09)
	p.each('wood', [box((s * 12.4, 6.0, 16), (.8, .8, 8.4)) for s in (-1, 1)] + [box((0, 6.0, 24.4), (13.6, 1.0, .8))], .18)
	for s in (-1, 1):
		def drape(u, v, s=s):
			w = 5.6 * (1 - .62 * smooth(v / .7)) + (1.0 * smooth((v - .7) / .3) if v > .7 else 0)
			return (s * (11.8 - u * w), 4.9 - .55 * math.sin(u * TAU * 3), 23.8 - 15.4 * v)
		p.sheet('awnred', drape, 40, 26)
		p.each('gold', [ring((s * 10.7, 4.9, 13.0), (0, 0, 1), 1.35, .3)], .11)
	for i in range(7):
		x = -11 + i * 3.67
		p.sheet('awnred', lambda u, v, x=x: (x - 1.85 + u * 3.7, 4.6 - .3 * math.sin(math.pi * u), 24.2 - v * (1.6 + 1.5 * math.sin(math.pi * u))), 10, 8)
	p.rose((0, 4.6, 25.6), 2.1, t=.18)
	# Marionetten
	for x, m, h in ((-4.0, 'violet', 'gold'), (2.6, 'green', 'red')):
		p.each('cream', [tube([(x + o, 7, 23.6), (x + o, 7, z)], .1) for o, z in ((-1.8, 14.0), (0, 16.5), (1.8, 13.4))], .08)
		p.fuse(m, [cyl((x, 7, 10.4), (x, 7, 13.8), 1.6, .8, .1), tube([(x, 7, 13.4), (x - 1.8, 6.8, 13.9)], .4), tube([(x, 7, 13.4), (x + 1.8, 6.8, 13.3)], .4)], .2, .12)
		p.each('bone', [ball((x, 6.8, 15.2), 1.15)] + [tube([(x + s * .6, 7, 10.5), (x + s * .8, 6.8, 8.5)], .3) for s in (-1, 1)], .11)
		p.fuse(h, [spike((x, 6.9, 15.7), (x + .5, 6.9, 18.2), 1.0)], 0, .1)
	for x in (-10.5, 0, 10.5):
		p.lantern(x, .6, 8.1, .8)
	p.snow(-6, 6, 25.4, 4.2, 1.1, .8)
	p.snow(8, 6, 25.4, 3.2, 1.0, .7)
	return p


def mill():
	"""Knochenmühle: Mahlstein auf dem Trog, Trichter voller Gebein, Mehl rieselt heraus."""
	p = Prop(96, rim='6fae9a', height=24)
	p.floorshadow(0, 8, 16, 10.5)
	p.each('stone', [cyl((0, 8, 0), (0, 8, 3.6), 11.2, 10.6, .3, 12)], .22)
	p.each('dark', [cyl((0, 8, 3.6), (0, 8, 4.4), 11.4, 11.4, .2, 12)], .2)
	p.each('pale', [cyl((0, 8, 4.4), (0, 8, 7.2), 8.6, 8.6, .3, 24)], .2)
	p.each('dark', [box((math.cos(a) * 5.6, 8 + math.sin(a) * 5.6, 7.25), (2.4, .28, .14), (0, 0, math.degrees(a) + 22)) for a in np.arange(9) * TAU / 9], .13)
	# aufrecht laufender Stein
	p.fuse('stone', [cyl((-4.8, 5.2, 12.2), (-4.8, 9.2, 12.2), 5.0, 5.0, .4, 24), cyl((-4.8, 4, 12.2), (-4.8, 5.8, 12.2), 1.4).cut()], 0, .2)
	p.each('iron', [ring((-4.8, 5.1, 12.2), (0, 1, 0), 4.5, .35), cyl((-4.8, 3.2, 12.2), (-4.8, 5.4, 12.2), 1.1)], .14)
	p.each('wood', [box((0, 8.6, 14.6), (.9, .9, 8.6), bevel=.15), box((0, 7.2, 12.2), (9.5, .6, .6), bevel=.1)], .17)
	# Trichter
	p.each('wood', [box((6.6, 9, 11.4), (.5, .5, 5)), box((6.6, 13, 11.4), (.5, .5, 5))], .16)
	p.fuse('plank', [box((5.8, 9, 18.4), (4.6, 4.2, 3.2), bevel=.15, taper=-.5), box((5.8, 9, 21.0), (3.8, 3.4, 2.4)).cut()], 0, .18)
	p.each('iron', [box((5.8, 4.8, 20.6), (4.7, .25, .4))], .13)
	for x, y, s in ((4.2, 7.6, 1.35), (7.6, 7.4, 1.25), (5.8, 9.8, 1.5)):
		p.skull(x, y, 20.8, s, p.u(-30, 30))
	femur(p, (3, 9, 21.4), (5.4, 10.6, 25.2))
	femur(p, (8.8, 8.6, 21.4), (10.6, 9.6, 24.6))
	# Mehl
	p.fuse('bone', [ball((9.4, 1.4, 0), (3.4, 1.8, 1.7)), ball((7.4, 1.0, 0), (2, 1.2, .8))], .5, .15)
	p.fuse('cream', [ball((-10.6, 1.4, 1.7), (2.2, 1.8, 2.0)), ball((-10.4, 1.2, 3.9), (.9, .8, .7))], .5, .14)
	p.candles(-2, -.6, 4.4, (1.6, 2.6), 1.3)
	p.candle(3, 0, 4.4, 2.0, .45)
	return p


def roots():
	"""Wurzelstock einer Linde, der durch das Gewölbe gebrochen ist, mit Schädel und Pilzlicht."""
	p = Prop(97, rim='6fd0b4', height=24)
	p.floorshadow(0, 8, 16, 10.5)
	p.fuse('plank', [tube([(.6, 9, 19), (.4, 9, 15), (-.4, 8.6, 9), (0, 8, 4)], [4.2, 3.9, 4.6, 5.8])]
		+ [spike((.6 + math.cos(a) * 2.6, 9 + math.sin(a) * 2.4, 17.5), (.6 + math.cos(a) * 3.6, 9 + math.sin(a) * 3.0, z), 1.7) for a, z in ((-2.7, 25), (-1.9, 22.4), (-.9, 23.6), (-.1, 27), (1.0, 24.6), (2.2, 28))]
		+ [tube([(math.cos(a) * 2, 8.4 + math.sin(a) * 2, 11 + h), (math.cos(a) * 6.4, 8 + math.sin(a) * 4.4, 6.4 + h * .6), (math.cos(a) * 10, 7.6 + math.sin(a) * 6, 2.4), (math.cos(a + .16) * 13.4, 7.4 + math.sin(a + .16) * 7, .4)], [2.0, 1.7, 1.3, .5]) for a, h in ((-.15, 2), (-.85, 0), (-1.65, -2), (-2.4, 1), (3.0, 3), (2.2, 1), (.8, 1))], .9, .22)
	p.fuse('wood', [tube([(-2.6, 6, 22), (-3.8, 4.4, 15), (-2.0, 3.0, 9), (-5.4, 1.6, 3.4), (-7.6, .4, .4)], [.7, .9, .9, .8, .35]), tube([(2.8, 6, 21), (3.4, 4.6, 14), (5.2, 3.4, 8), (4.2, 1.2, 2.4), (6.4, -.2, .3)], [.6, .8, .8, .7, .3])], .2, .15)
	p.skull(.6, 3.2, 9.6, 1.9, -6)
	p.each('ghost', [ball((.6 + s * .8, 1.5, 11.6), (.36, .25, .3)) for s in (-1, 1)], .08)
	for x, y, z, r in ((-6.4, 2.0, 6.0, 1.7), (-8.6, 2.0, 4.6, 1.2), (7.8, 2.6, 5.6, 1.6), (9.8, 1.6, 3.8, 1.1), (-4.6, 3.6, 13.6, 1.2)):
		p.fuse('cream', [cyl((x, y, z - r * 1.3), (x, y, z), r * .28, r * .25)], 0, .1)
		p.fuse('teal', [ball((x, y, z), (r, r, r * .7)), box((x, y, z - r), (r * 2, r * 2, r)).cut()], 0, .11)
		p.each('ghost', [ball((x + r * k, y - r * .7, z + r * .35), r * .16) for k in (-.4, .1, .5)], .07)
	p.rubble(-1, .4, 10, 1.4, 14, (.5, 1.1), 'stone')
	p.ivy([(-3.4, 5.4, 6), (-3.8, 5.2, 13), (-3.2, 5.4, 20)], 26)
	p.ivy([(3.6, 5.2, 9), (3.8, 5.2, 15), (3.0, 5.6, 22)], 22)
	return p


def archive():
	"""Regal des Totenarchivs."""
	p = models.books()
	p.skull(-12, 1, 0, 1.2, -25)
	p.candles(11.6, .4, 0, (1.7, 2.8, 1.3), 1.2)
	return p


CATALOG = {
	'district/kegs': (kegs, *BLOCK), 'district/gallows': (gallows, *BLOCK), 'district/timber': (timber, *BLOCK), 'district/puppets': (puppets, *BLOCK),
	'assets/crypt/casks': (under(cellar), *BLOCK), 'assets/crypt/mill': (under(mill), *BLOCK), 'assets/crypt/roots': (under(roots), *BLOCK), 'assets/crypt/archive': (under(archive), *BLOCK),
}
