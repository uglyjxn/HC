"""Zeichen der sechs Götter (assets/gods), der Zustände (assets/states) und der Ladungen (assets/hud).

python tools/props/gods.py [name ...]     z. B. wodan poison, ohne Namen alle

Gebaut wie augments.py. Die Götterzeichen stehen im HUD nur 26 Punkte hoch. Darum hat jedes einen eigenen Umriss und eine
eigene Farbe, passend zu TONES in district/seal.gd.
"""
from arsenal import *  # noqa: F401,F403
from arsenal import boot, frame, poly, sabre, skull
from relics import ROOT, image, polar, save

kit.MATS.update({
	'gale': ('0a4450 14808a 36c4bc 7cf0dc d4fff4 ffffff', .1, .8, .4, 0, .25),
	'storm': ('6a3208 b87414 f0ac24 ffd858 fff2ac ffffff', .1, .8, .4, 0, .3),
	'raven': ('160a30 301858 57309a 8a58d4 c498ff f0dcff', .25, .7, .5, .3, .05),
	'rime': ('1c4a8c 3c86c8 7cc4f0 b8e8ff f0fcff ffffff', .1, .8, .3, .2, .25),
	'serpent': ('08240c 145020 2c8a30 68c440 b4f070 f0ffc8', .3, .7, .5, .4, .1),
	'blaze': ('8c1c08 d84010 ff7020 ffa040 ffe08c ffffff', .1, .9, .6, 0, .6),
})


def crescent(c, r, a, b, w0, w1, n=22):
	"""Bogen, der von w0 auf w1 anschwillt, als Umriss."""
	at = lambda k, s: polar(r + s * (w0 + (w1 - w0) * k) / 2, a + (b - a) * k, 0, c)[:2]
	return [tuple(at(i / n, 1)) for i in range(n + 1)] + [tuple(at(i / n, -1)) for i in range(n, -1, -1)]


# ------------------------------------------------------------ Götter
def wodan():
	"""Das eine Auge im Sturm."""
	p = Prop(301, rim='53efd8')
	lid = lambda k, h: [(-8.4 * k, 0), (-4.6 * k, 3.5 * h), (0, 4.8 * h), (4.6 * k, 3.5 * h), (8.4 * k, 0), (4.6 * k, -3.2 * h), (0, -4.3 * h), (-4.6 * k, -3.2 * h)]
	p.each('gale', [poly(lid(1, 1), -.8, .2)], .13)
	p.each('white', [poly(lid(.78, .72), .2, .7)], .1)
	p.each('night', [cyl((0, .1, .5), (0, .1, 1.2), 2.9, 2.9, .2, 24)], .1)
	p.each('ghost', [cyl((0, .1, 1.1), (0, .1, 1.5), 1.35, 1.35, .1, 18)], .08)
	# Zwei Böen, gegenüber noch einmal
	for turn in (0, 180):
		at = frame(turn)
		p.each('gale', [poly([at(*q)[:2] for q in crescent((0, 0), 8.3, 188, 34, .1, 3.0)], -.6, .3)], .12)
		p.each('ghost', [poly([at(*q)[:2] for q in crescent((0, 0), 5.9, 150, 62, .1, .9)], -.6, 0)], .08)
	return p


def perun():
	"""Donnerkeil vor einer Streitaxt."""
	p = Prop(302, rim='ffdb68')
	ax = frame(34, .4, -.4)
	p.each('plank', [tube([ax(0, -9.4, -1.2), ax(0, 8.2, -1.2)], [.95, .8])], .11)
	p.each('silver', [poly([ax(*q)[:2] for q in ((.4, 7.4), (3.0, 7.6), (6.6, 9.6), (7.8, 5.2), (6.6, .4), (3.0, 2.8), (.4, 3.0))], -1.7, -.5)], .12)
	p.each('white', [poly([ax(*q)[:2] for q in ((6.6, 9.6), (7.8, 5.2), (6.6, .4), (6.1, 5.1))], -.5, -.2)], .09)
	p.each('storm', [poly([(2.4, 9.4), (-6.4, -1.2), (-1.2, -1.2), (-4.8, -10.2), (6.0, 2.0), (.8, 2.0), (6.4, 9.4)], .2, 1.2)], .14)
	p.each('lamp', [poly([(3.4, 8.2), (-3.8, -.1), (.6, -.1), (-1.8, -5.4), (3.0, 1.0), (-.8, 1.0)], 1.2, 1.5)], .07)
	return p


def morrigan():
	"""Rabe mit gebreiteten Schwingen."""
	p = Prop(303, rim='ce92ff')
	for s in (-1, 1):
		wing = [(.6, 2.2), (3.2, 4.0), (5.4, 7.6), (9.8, 9.4), (9.0, 6.4), (9.9, 4.2), (8.2, 2.8), (8.7, .4), (6.6, -.2), (6.4, -2.6), (4.2, -2.4), (2.6, -4.2), (.6, -3.0)]
		p.each('raven', [poly([(x * s, y) for x, y in wing][::s], -1.0, .1)], .13)
		cover = [(.8, 2.6), (3.4, 4.4), (5.6, 7.4), (6.4, 5.2), (5.4, 3.6), (5.8, 1.6), (4.2, .8), (3.8, -1.2), (1.6, -1.6)]
		p.each('violet', [poly([(x * s, y) for x, y in cover][::s], .1, .6)], .1)
		for a, b in (((6.8, 5.8), (8.8, 7.8)), ((6.4, 3.0), (8.4, 4.0)), ((5.2, -.4), (7.0, .7))):
			p.each('arcane', [tube([(a[0] * s, a[1], .2), (b[0] * s, b[1], .2)], [.3, .08])], .05)
	p.each('raven', [poly([(-1.8, -3.4), (1.8, -3.4), (3.4, -9.0), (1.2, -7.6), (0, -9.8), (-1.2, -7.6), (-3.4, -9.0)], -.8, .3)], .12)
	p.fuse('raven', [ball((0, -.8, .4), (2.3, 4.0, 1.4)), ball((.1, 4.0, .9), (2.1, 2.0, 1.4))], .8, .12)
	p.each('silver', [poly([(1.1, 5.2), (5.0, 3.3), (1.2, 3.1)], .8, 1.8)], .1)
	p.each('lamp', [ball((.8, 4.6, 2.2), .55)], .06)
	return p


def perchta():
	"""Eiskristall mit sechs Klingen."""
	p = Prop(304, rim='98dfff')
	for i in range(6):
		at = frame(i * 60)
		p.each('rime', [poly([at(*q)[:2] for q in ((0, 1.2), (0, 10.0), (-1.5, 7.4), (-1.1, 1.2))], -.4, .5)], .1)
		p.each('snow', [poly([at(*q)[:2] for q in ((0, 1.2), (1.1, 1.2), (1.5, 7.4), (0, 10.0))], -.4, .5)], .1)
		for s in (-1, 1):
			p.each('rime', [tube([at(s * .4, 4.2, -.2), at(s * 3.0, 7.0, -.2)], [.75, .4], ((0, 0, 1), .7))], .08)
	hexa = lambda r: [tuple(polar(r, 30 + i * 60)[:2]) for i in range(6)]
	p.each('rime', [poly(hexa(3.0), .3, 1.1)], .12)
	p.each('white', [poly(hexa(1.5), 1.1, 1.5)], .08)
	return p


def veles():
	"""Gehörnte Schlange, von vorn."""
	p = Prop(305, rim='b1ed65')
	p.fuse('serpent', [tube([(1.2, -1.0, -1.4), (5.0, -2.4, -1.6), (5.6, -5.4, -1.6), (1.4, -7.6, -1.4), (-3.4, -7.0, -1.4), (-6.0, -4.6, -1.6), (-8.0, -6.0, -1.8), (-9.4, -3.4, -1.8)], [1.8, 2.0, 2.1, 2.1, 2.0, 1.5, .9, .1])], .3, .12)
	for s in (-1, 1):
		p.fuse('bone', [tube([(s * 2.6, 4.4, 0), (s * 6.0, 5.4, 0), (s * 8.6, 8.0, 0), (s * 7.6, 11.0, 0)], [1.7, 1.45, .95, .1])], 0, .12)
	p.each('serpent', [poly([(-4.8, 3.6), (-2.4, 6.6), (2.4, 6.6), (4.8, 3.6), (3.4, -1.0), (1.3, -4.6), (-1.3, -4.6), (-3.4, -1.0)], -.4, 1.2)], .14)
	p.each('leaf', [poly([(-1.4, 5.8), (0, 6.4), (1.4, 5.8), (.6, -2.4), (-.6, -2.4)], 1.2, 1.6)], .08)
	for s in (-1, 1):
		p.each('lamp', [poly([(s * 1.4, 1.8), (s * 3.7, 3.6), (s * 3.2, 1.6), (s * 1.8, .9)][::s], 1.3, 1.8)], .08)
	p.each('thread', [poly([(-.45, -4.4), (.45, -4.4), (.5, -6.6), (1.8, -8.6), (0, -7.6), (-1.8, -8.6), (-.5, -6.6)], .8, 1.4)], .07)
	return p


def flame(p, k=1.0, x=0.0, y=0.0):
	S = lambda pts, q: [(x + a * k * q, y + (b * q) * k) for a, b in pts]
	form = [(.6, 10.2), (1.4, 6.6), (4.4, 4.0), (5.2, 6.4), (7.2, 1.6), (6.6, -3.4), (3.6, -6.8), (0, -7.8), (-3.8, -6.8), (-6.8, -3.2), (-7.0, .8), (-5.0, 4.6), (-4.2, 2.6), (-2.2, 5.6)]
	p.each('blaze', [poly(S(form, 1), -.8, .2)], .14)
	p.each('fire', [poly([(a, b - 1.6 * k) for a, b in S(form, .66)], .2, .7)], .1)


def brigid():
	"""Schmiedefeuer in einer Messingschale."""
	p = Prop(306, rim='ff8244')
	p.shrink = .92
	flame(p, .98, 0, 1.6)
	p.each('flash', [poly([(0, 1.6), (1.9, -1.8), (0, -4.2), (-1.9, -1.8)], .8, 1.2)], .07)
	bowl = [(-7.4, -4.4), (7.4, -4.4), (5.2, -8.0), (1.6, -9.2), (-1.6, -9.2), (-5.2, -8.0)]
	p.each('brass', [poly(bowl, .4, 1.6)], .13)
	p.each('brass', [box((0, -4.5, 1.0), (8.0, .8, 1.0), bevel=.3)], .11)
	p.each('jewel', [ball((0, -6.8, 1.7), (1.0, 1.0, .5))], .08)
	return p


# ------------------------------------------------------------ Zustände
def drop(p, mat, k=1.0, x=0.0, y=0.0):
	form = [(0, 9.6), (2.2, 5.4), (5.2, .8), (6.0, -2.8), (4.4, -6.4), (0, -8.2), (-4.4, -6.4), (-6.0, -2.8), (-5.2, .8), (-2.2, 5.4)]
	p.each(mat, [poly([(x + a * k, y + b * k) for a, b in form], -.8, .4)], .15)


def poison():
	p = Prop(311, rim='b8ff70')
	drop(p, 'leaf')
	p.each('serpent', [poly([(-.4, 7.6), (-4.6, .6), (-5.2, -2.6), (-3.8, -5.6), (-3.4, -1.6)], .4, .7)], .08)
	skull(p, .3, -1.7, 1.25, .5)
	return p


def burn():
	p = Prop(312, rim='ff9a50')
	p.shrink = .8
	flame(p, 1.05)
	p.each('flash', [poly([(0, 1.0), (1.8, -2.6), (0, -5.2), (-1.8, -2.6)], .8, 1.2)], .07)
	return p


def frost():
	"""Drei Eiszapfen, wie aus dem Boden geschossen."""
	p = Prop(313, rim='98dfff')
	for turn, x, h, w, z in ((26, -3.0, 10.0, 2.1, -.6), (-26, 3.0, 10.0, 2.1, -.6), (0, 0, 14.6, 2.9, .3)):
		at = frame(turn, x, -6.6)
		p.each('rime', [poly([at(*q)[:2] for q in ((0, -1.6), (0, h), (-w, h * .62), (-w * .8, 0))], z, z + .9)], .12)
		p.each('snow', [poly([at(*q)[:2] for q in ((0, -1.6), (w * .8, 0), (w, h * .62), (0, h))], z, z + .9)], .12)
	return p


def vulnerable():
	"""Fadenkreuz aus vier Klingen um einen roten Kern."""
	p = Prop(314, rim='ffd070')
	p.fuse('brass', [ring((0, 0, -.4), (0, 0, 1), 6.2, 1.15, .7)], 0, .13)
	for i in range(4):
		at = frame(i * 90)
		p.each('white', [poly([at(*q)[:2] for q in ((-1.7, 9.4), (1.7, 9.4), (0, 3.0))], .2, 1.0)], .12)
	p.each('jewel', [ball((0, 0, .6), (2.0, 2.0, 1.0))], .11)
	return p


def weak():
	"""Zerbrochene Klinge."""
	p = Prop(315, rim='b48cff')
	at = frame(-38, -2.6, -3.2)
	p.each('silver', [poly([at(*q)[:2] for q in ((-2.0, 0), (0, 0), (0, 5.0), (-.8, 6.2), (-2.0, 4.0))], -.4, .5)], .12)
	p.each('white', [poly([at(*q)[:2] for q in ((0, 0), (2.0, 0), (2.0, 5.6), (1.0, 4.2), (0, 5.0))], -.4, .5)], .12)
	p.fuse('brass', [tube([at(-4.4, -.2, .4), at(0, -.8, .4), at(4.4, -.2, .4)], [1.0, 1.1, 1.0])], 0, .12)
	p.each('leather', [tube([at(0, -1.4, .2), at(0, -5.4, .2)], [1.1, 1.2])], .12)
	p.each('brass', [ball(at(0, -6.2, .2), 1.6)], .12)
	up = frame(-74, 4.8, 3.4)
	p.each('silver', [poly([up(*q)[:2] for q in ((-2.0, -2.8), (-.6, -1.2), (0, -2.2), (0, 5.4), (-2.0, 2.0))], -.2, .7)], .12)
	p.each('white', [poly([up(*q)[:2] for q in ((0, -2.2), (1.2, -3.0), (2.0, -1.6), (2.0, 2.0), (0, 5.4))], -.2, .7)], .12)
	return p


def rage():
	"""Rote Fratze mit Hörnern und gebleckten Zähnen."""
	p = Prop(316, rim='ff7a50')
	for s in (-1, 1):
		p.fuse('bone', [tube([(s * 3.8, 4.4, -.2), (s * 7.2, 5.8, -.2), (s * 7.8, 9.8, -.2)], [1.7, 1.3, .1])], 0, .12)
	p.each('jewel', [poly([(-6.4, 4.0), (-2.6, 6.4), (0, 5.2), (2.6, 6.4), (6.4, 4.0), (6.0, -2.4), (3.4, -7.4), (0, -8.8), (-3.4, -7.4), (-6.0, -2.4)], -.6, .8)], .15)
	for s in (-1, 1):
		p.each('lamp', [poly([(s * 1.0, .6), (s * 5.0, 3.0), (s * 4.4, .2), (s * 1.8, -.6)][::s], .9, 1.4)], .1)
	p.each('ink', [poly([(-4.0, -2.8), (4.0, -2.8), (2.4, -6.4), (-2.4, -6.4)], .8, 1.1)], .1)
	for x in (-2.7, -.9, .9, 2.7):
		p.each('white', [poly([(x - .8, -2.7), (x + .8, -2.7), (x, -5.0)], 1.1, 1.5)], .06)
	return p


# ------------------------------------------------------------ HUD
def dash():
	"""Stiefel mit Fahrtwind."""
	p = Prop(321, rim='63e3cf')
	boot(p, 2.4, -1.4, 1.3, 0, 0)
	for y, l, w in ((5.4, 7.4, 1.0), (1.2, 8.6, 1.2), (-3.0, 7.0, 1.0)):
		p.each('ghost', [poly([(-1.8, y - w), (-1.8, y + w), (-1.8 - l, y)], -1.0, -.4)], .09)
	return p


def chain():
	"""Silberhaken an der Kette."""
	p = Prop(322, rim='ffe08a')
	at = frame(-40, 0, 0)
	flat = lambda a, b: tuple(np.subtract(at(a, b), at(0, 0)))
	for i in range(3):
		p.each('silver', [ring(at(0, -8.6 + i * 2.7, .1), flat(1, 0) if i % 2 else (0, 0, 1), 1.7, .62)], .1)
	p.fuse('silver', [tube([at(0, -1.2, 0), at(0, 4.0, 0), at(2.0, 7.6, 0), at(5.6, 7.0, 0), at(6.4, 3.6, 0)], [1.4, 1.5, 1.45, 1.2, .8])], 0, .13)
	p.each('white', [poly([at(*q)[:2] for q in ((4.9, 4.6), (8.0, 4.4), (6.0, -.6))], -.6, .7)], .11)
	return p


def spare():
	"""Zusatzladung des Spezials: Klinge im Schwung."""
	p = Prop(323, rim='ff9a5a')
	p.shrink = .86
	p.each('blaze', [poly(crescent((0, -1.0), 7.6, 20, 190, .1, 3.4), -1.2, -.6)], .1)
	sabre(p, frame(-38, -3.2, -3.0), 13.0, 1.2)
	return p


def call():
	"""Anrufung: Jagdhorn, aus dem Licht bricht."""
	p = Prop(324, rim='ffd070')
	for a, l in ((20, 4.6), (48, 5.4), (76, 4.6)):
		p.each('ghost', [poly([tuple(polar(6.8, a - 7)[:2]), tuple(polar(6.8 + l, a)[:2]), tuple(polar(6.8, a + 7)[:2])], -.4, .3)], .1)
	p.fuse('bone', [tube([(-8.6, 3.0, 0), (-7.4, -1.6, 0), (-3.4, -4.6, 0), (1.0, -2.8, 0), (3.0, 1.0, .2)], [.7, 1.3, 1.9, 2.5, 3.1])], .3, .14)
	p.fuse('brass', [ring((3.3, 1.7, .2), (.42, .9, .25), 3.1, .75)], 0, .12)
	p.each('ink', [cyl((3.8, 2.8, .4), (5.0, 5.2, .8), 2.5)], .08)
	p.each('brass', [ring((-3.4, -4.6, 0), (1, .1, 0), 2.0, .5), ring((-8.4, 2.4, 0), (.2, 1, 0), 1.0, .45)], .1)
	return p


CATALOG = {'gods': [wodan, perun, morrigan, perchta, veles, brigid], 'states': [poison, burn, frost, vulnerable, weak, rage], 'hud': [dash, chain, spare, call]}


def build(job):
	folder, make = job
	im = image(make)
	a = im[..., 3]
	if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 60:
		print('ACHTUNG angeschnitten', make.__name__)
	save(im, ROOT / f'assets/{folder}/{make.__name__}.png')
	return make.__name__


if __name__ == '__main__':
	jobs = [(folder, make) for folder, makes in CATALOG.items() for make in makes if not sys.argv[1:] or make.__name__ in sys.argv[1:]]
	for folder in CATALOG:
		(ROOT / 'assets' / folder).mkdir(exist_ok=True)
	with Pool(4) as pool:
		for done in pool.imap_unordered(build, jobs, 1):
			print(done, flush=True)
