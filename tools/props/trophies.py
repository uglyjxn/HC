"""Symbole der Trophäen in assets/trophies, gebaut wie augments.py.

python tools/props/trophies.py [name ...]     schreibt assets/trophies/<name>.png
"""
from arsenal import *  # noqa: F401,F403
from arsenal import arc, frame, poly
from relics import ROOT, image, save

RIM = 'ff9a6e'


def grave_bell():
	"""Glocke mit Totenkopf, darunter die Druckwelle."""
	p = Prop(201, rim=RIM)
	p.shrink = .84
	prof = [(5.4, -3.6), (4.9, -2.4), (3.9, 0), (3.4, 3.2), (2.8, 5.2), (1.2, 6.4)]
	p.fuse('brass', [cyl((0, a[1], 0), (0, b[1], 0), a[0], b[0], .1, 24) for a, b in zip(prof, prof[1:])], .3, .13)
	p.each('brass', [cyl((0, y, 0), (0, y + .7, 0), r, r, .1, 24) for y, r in ((-4.0, 5.8), (4.4, 3.4))], .1)
	p.each('brass', [ring((0, 7.7, 0), (0, 0, 1), 1.5, .55)], .1)
	skull(p, 0, .9, .95, 3.2)
	p.each('iron', [ball((0, -4.9, .2), 1.5)], .1)
	for r, w in ((8.0, 1.1), (10.4, .8)):
		p.each('ghost', [poly(arc((0, 1.6), r, 222, 318, w, .1, 16), -.2, .3)], .08)
	return p


def wisp_lantern():
	"""Laterne mit violettem Irrlicht, zwei kleine Lichter kreisen darum."""
	p = Prop(202, rim='b48cff')
	p.shrink = .84
	p.each('brass', [ring((0, 7.2, 0), (0, 0, 1), 1.9, .45)], .09)
	p.fuse('iron', [poly([(-4.4, 3.6), (4.4, 3.6), (1.5, 6.2), (-1.5, 6.2)], -1.6, 1.6)], .1, .12)
	p.each('arcane', [box((0, -.8, -.6), (3.2, 4.0, .8), bevel=.3)], .1)
	p.fuse('lamp', [ball((0, -1.8, 1.0), (1.7, 1.8, .7)), spike((0, -1.2, 1.0), (.4, 2.6, 1.0), 1.3)], .4, .08)
	for x in (-3.5, 3.5):
		p.each('iron', [box((x, -.8, .6), (.5, 4.4, .8), bevel=.15)], .1)
	p.each('brass', [box((0, -5.6, .3), (4.8, .8, 1.6), bevel=.3), box((0, 3.6, .3), (4.8, .5, 1.6), bevel=.2)], .11)
	p.each('arcane', [poly(arc((0, -.6), 8.6, a, b, .9, .1, 16), -1.2, -.8) for a, b in ((20, 125), (200, 305))], .08)
	p.each('arcane', [ball((7.9, 2.8, 0), 1.5), ball((-7.9, -4.0, 0), 1.5)], .09)
	return p


def coffin_lid():
	"""Fliegender Sargdeckel mit Messingkreuz."""
	p = Prop(203, rim=RIM)
	p.shrink = .84
	at = frame(-32, 1.2, .6)
	form = [(-2.2, -8.2), (2.2, -8.2), (4.6, 3.2), (2.4, 8.2), (-2.4, 8.2), (-4.6, 3.2)]
	p.each('plank', [poly([at(*q)[:2] for q in form], -.8, .4)], .14)
	p.each('wood', [poly([at(x * .76, y * .84)[:2] for x, y in form], .4, 1.1)], .11)
	p.each('brass', [box(at(0, .6, 1.4), (.5, 4.6, .35), (0, 0, -32), .12), box(at(0, 2.4, 1.4), (2.0, .5, .35), (0, 0, -32), .12)], .1)
	p.each('brass', [ball(at(x * .88, y * .9, .7), .42) for x, y in form], .07)
	for r, a, b in ((9.4, 150, 205), (9.4, 330, 385)):
		p.each('lamp', [poly(arc((0, 0), r, a, b, 1.2, .1, 14), -1.4, -1.0)], .08)
	return p


def night_shade():
	"""Gehörnter Schatten mit glühenden Augen, aus dem Funken platzen."""
	p = Prop(204, rim='e16bcc')
	p.shrink = .84
	boom(p, 0, -.6, 9.4, -1.8, 10)
	p.each('black', [poly([(-3.6, 1.0), (-6.2, -3.4), (-7.0, -8.6), (-4.4, -6.6), (-2.4, -9.2), (0, -6.8), (2.4, -9.2), (4.4, -6.6), (7.0, -8.6), (6.2, -3.4), (3.6, 1.0)], -.8, .3)], .12)
	p.fuse('black', [ball((0, 1.6, .4), (4.0, 3.9, 1.4))] + [tube([(s * 2.4, 4.0, .4), (s * 5.2, 5.4, .4), (s * 5.6, 8.8, .4)], [1.3, 1.0, .1]) for s in (-1, 1)], .5, .13)
	p.each('arcane', [poly([(s * .7, .6), (s * 3.0, 2.2), (s * 2.6, .4), (s * 1.2, -.2)][::s], 1.7, 2.1) for s in (-1, 1)], .08)
	p.each('arcane', [poly([(-2.2, -.9), (-1.1, -1.5), (0, -1.0), (1.1, -1.5), (2.2, -.9), (0, -2.0)][::-1], 1.6, 2.0)], .07)
	return p


CATALOG = [grave_bell, wisp_lantern, coffin_lid, night_shade]

if __name__ == '__main__':
	(ROOT / 'assets/trophies').mkdir(exist_ok=True)
	for make in CATALOG:
		if not sys.argv[1:] or make.__name__ in sys.argv[1:]:
			im = image(make)
			save(im, ROOT / f'assets/trophies/{make.__name__}.png')
			print(make.__name__, 'Rand', im[..., 3][[0, -1]].max(), im[..., 3][:, [0, -1]].max())
