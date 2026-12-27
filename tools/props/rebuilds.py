"""Dritter Satz der Waffen-Augments: Umbauten der Waffe und was sie verstärkt, gebaut wie arsenal.py.

python tools/props/rebuilds.py [name ...]     schreibt assets/augments/<name>.png
"""
from arsenal import *  # noqa: F401,F403
from arsenal import arc, arrow, boom, boot, bricks, build, disk, frame, lance, sabre, shaft, shell, shield, spark, start, tip
from augments import barrel
from signs import poly
from relics import polar


def trail(p, at, mat, n=3, long=6.0, w=.5, gap=1.6):
	"""Fahrtstriche hinter etwas, das nach oben fliegt."""
	for i in range(n):
		x = (i - (n - 1) / 2) * gap
		l = long * (1 if i == n // 2 else .7)
		p.each(mat, [poly([at(*q)[:2] for q in ((x - w, 0), (x, -l), (x + w, 0))], -.8, -.4)], .08)


def crescent(p, x, y, r, turn, mats=('spirit', 'ghost', 'white'), z=0.0, span=64):
	"""Fliegende Klinge, Bauch nach turn."""
	c = polar(-r * .72, turn, 0, (x, y))[:2]
	for k, (m, s, w) in enumerate(zip(mats, (1.0, .9, .82), (.46, .26, .12))):
		p.each(m, [poly(arc(c, r * s, turn - span, turn + span, r * w, .1, 16), z + k * .5, z + k * .5 + .5)], .1)


def wave(p, x, y, r, mats=('jewel', 'pane_v', 'white'), z=0.0, turn=90, span=58):
	for k, m in enumerate(mats):
		p.each(m, [poly(arc((x, y), r - k * .55, turn - span, turn + span, 1.9 - k * .6, .15, 18), z + k * .4, z + k * .4 + .5)], .1)


def loop(p, mat, r=7.6, a=200, b=-70, w=.75, z=-.6, c=(0, 0)):
	"""Rückkehrpfeil im Kreis."""
	arrow(p, mat, [polar(r, a + (b - a) * i / 14, 0, c)[:2] for i in range(15)], w, z, 2.6)


# ------------------------------------------------------------ Säbel
def double_edge():
	p = start(201, 'sabre')
	p.shrink = .86
	sabre(p, frame(-34, -5.6, -4.0), 13.6, 1.2, False, -1.2)
	crescent(p, 3.4, 4.0, 8.0, 40, z=-2.2)
	sabre(p, frame(-52, -4.4, -5.4), 14.4, 1.2, True, .6)
	return p


def backhand():
	p = start(202, 'sabre')
	for s in (1, -1):
		sabre(p, lambda a, b, z=0.0, s=s: (s * (b + 1.6), a * s * .9, z), 8.0, .9, False, .2)
	p.fuse('leather', [tube([(-1.8, 0, .4), (1.8, 0, .4)], .95)], 0, .1)
	p.each('brass', [ball((x, 0, .6), 1.25) for x in (-1.9, 1.9)], .1)
	p.each('jewel', [ball((0, 0, 1.2), .8)], .08)
	loop(p, 'spirit', 7.4, 165, 35, .6)
	loop(p, 'spirit', 7.4, -15, -145, .6)
	return p


def long_blade():
	p = start(203, 'sabre')
	p.shrink = .86
	at = frame(-45, -5.4, -5.4)
	sabre(p, at, 17.6, 1.0)
	side = frame(-45, -1.2, -7.6)
	arrow(p, 'fire', [side(0, 0)[:2], side(0, 11.5)[:2]], .5, .2, 2.0)
	p.each('fire', [box(side(0, -.4, .2), (1.4, .4, .4), (0, 0, -45), .1)], .08)
	return p


def dash_cut():
	p = start(204, 'sabre')
	at = frame(-90, -4.6, -.6)
	sabre(p, at, 13.8, 1.0)
	for y, l in ((3.6, 9.0), (1.6, 5.0), (-3.4, 6.0), (-5.0, 9.4)):
		p.each('spirit', [poly([(4.6, y + .45), (4.6 - l, y + .1), (4.6 - l, y - .1), (4.6, y - .45)], -.6, -.1)], .08)
	spark(p, 8.0, .6, 1.4, 3.0, 'white')
	return p


def throwing_sabre():
	p = start(205, 'sabre')
	for i in range(4):
		sabre(p, frame(45 + 90 * i, *polar(1.6, 135 + 90 * i)[:2]), 7.2, .8, False, .2 * i)
	for i in range(4):
		p.each('spirit', [poly(arc((0, 0), 7.2, 62 + 90 * i, 112 + 90 * i, 1.1, .1), -.9, -.4)], .08)
	p.fuse('brass', [ball((0, 0, 1.0), (1.9, 1.9, 1.0))], 0, .1)
	p.each('jewel', [ball((0, 0, 2.0), .95)], .08)
	return p


def bloodrush():
	p = start(206, 'sabre')
	p.shrink = .86
	for x, y, s in ((-4.8, -2.4, .62), (4.9, -1.8, .7), (0, 0, 1.0)):
		drop = [(0, 8.2), (1.6, 4.0), (3.9, .2), (4.3, -3.0), (2.8, -5.8), (0, -6.9), (-2.8, -5.8), (-4.3, -3.0), (-3.9, .2), (-1.6, 4.0)]
		p.each('jewel', [poly([(x + a * s, y + b * s) for a, b in drop][::-1], s - .6, s + .3)], .11)
		p.each('ember', [poly([(x + a * s * .62, y - 1.6 * s + b * s * .55) for a, b in drop][::-1], s + .3, s + .7)], .09)
	for y in (-3.6, -.8):
		p.each('white', [poly([(-2.0, y - 1.2), (0, y + .9), (2.0, y - 1.2), (2.0, y - .1), (0, y + 2.1), (-2.0, y - .1)][::-1], 2.0, 2.5)], .08)
	return p


def homecoming():
	p = start(207, 'sabre')
	p.shrink = .86
	loop(p, 'spirit', 7.8, 230, -60, .8)
	crescent(p, 1.6, .4, 7.6, 24, z=.4)
	return p


def splinter():
	p = start(208, 'sabre')
	p.shrink = .86
	crescent(p, -4.0, -4.0, 6.4, 45, z=.6)
	crescent(p, 1.8, 6.2, 4.6, 78, z=0)
	crescent(p, 6.4, 1.4, 4.6, 12, z=0)
	spark(p, -.4, -.2, 2.6, 2.6, 'white')
	for a in (20, 45, 70):
		p.each('silver', [poly([polar(4.0, a - 5)[:2], polar(6.0, a)[:2], polar(4.0, a + 5)[:2]], .4, .9)], .08)
	return p


# ------------------------------------------------------------ Lanze
def trident():
	p = start(211, 'spear')
	for turn, l in ((34, 1.0), (-34, 1.0), (0, 2.8)):
		lance(p, turn, 0, -5.6, 0, 7.4 + l, 1.0)
	shaft(p, frame(0, 0, 0), -9.4, -4.4, .75)
	p.fuse('brass', [ball((0, -5.0, .6), (1.7, 1.3, 1.2))], 0, .1)
	return p


def javelin():
	p = start(212, 'spear')
	at = frame(-45, 1.0, 1.0)
	tip(p, lambda a, b, z=0.0: at(a, b + 1.0, z), 1.25)
	trail(p, lambda a, b, z=0.0: at(a, b - 2.2, z), 'lamp', 3, 9.0, .75, 2.0)
	for r, y in ((2.7, -3.2), (3.6, -6.0)):
		p.each('fire', [poly([at(a * r / 3, b + y)[:2] for a, b in ((-3, -1.4), (0, .5), (3, -1.4), (0, -.4))][::-1], -.3, .1)], .08)
	return p


def long_shaft():
	p = start(213, 'spear')
	p.shrink = .86
	lance(p, -45, 0, 0, -11.0, 6.0, 1.0)
	side = frame(-45, 2.4, -2.4)
	arrow(p, 'ember', [side(0, -7.0)[:2], side(0, 5.6)[:2]], .5, .2, 2.0)
	p.each('ember', [box(side(0, -7.4, .2), (1.4, .4, .4), (0, 0, -45), .1)], .08)
	return p


def lance_ride():
	p = start(214, 'spear')
	lance(p, -90, 1.0, 2.6, -8.4, 4.6, 1.0)
	boot(p, -.6, -4.4, .92, .4)
	for y, l in ((-1.0, 4.4), (-4.2, 5.6), (-6.6, 4.0)):
		p.each('lamp', [poly([(-4.4, y + .4), (-4.4 - l, y), (-4.4, y - .4)], -.4, 0)], .08)
	return p


def recalled():
	p = start(215, 'spear')
	p.shrink = .92
	lance(p, -45, 1.2, 1.2, -4.4, 3.6, 1.05)
	end = frame(-45, 1.2, 1.2)(0, -4.4)
	pts = [(end[0], end[1], .4), (-5.4, -.6, .4), (-7.2, 3.4, .4), (-3.6, 6.8, .4), (-1.4, 3.6, .4), (-4.4, 1.6, .4), (-8.0, -3.0, .4), (-5.0, -7.4, .4), (1.0, -7.8, .4)]
	p.fuse('thread', [tube(pts, .48)], 0, .09)
	arrow(p, 'thread', [(1.0, -7.8), (3.4, -7.0)], .48, .4, 2.0)
	return p


def fork():
	p = start(216, 'spear')
	lance(p, 0, 0, -3.6, -5.6, 1.4, .95)
	for s in (1, -1):
		lance(p, -38 * s, s * 4.4, 4.0, -4.2, 1.0, .85)
	spark(p, 0, 1.2, 2.4, 3.2, 'fire')
	spark(p, 0, 1.2, 2.9, 1.8, 'white')
	return p


# ------------------------------------------------------------ Büchse
def slug(p, x, y, turn, s=1.0, mat='silver', z=0.0):
	at = frame(turn, x, y)
	p.fuse(mat, [cyl(at(0, -2.4 * s, z), at(0, 1.0 * s, z), 1.75 * s, 1.75 * s, .1, 16), ball(at(0, 1.0 * s, z), (1.75 * s, 3.4 * s, 1.75 * s), (0, 0, turn))], .1, .1)
	p.each('brass', [cyl(at(0, -1.9 * s, z), at(0, -1.2 * s, z), 1.95 * s, 1.95 * s, .1, 16)], .09)
	return at


def silver_slugs():
	p = start(221, 'gun')
	at = slug(p, 2.2, 2.2, -45, 1.7, 'silver', .4)
	trail(p, lambda a, b, z=0.0: at(a, b - 4.4, z), 'fire', 3, 9.0, .8, 2.0)
	p.each('white', [ball(at(-1.2, 1.6, 3.2), (.5, 1.5, .3), (0, 0, -45))], .07)
	return p


def shrapnel():
	p = start(222, 'gun')
	boom(p, 0, 0, 6.6, -1.6, 9)
	for a in range(18, 378, 60):
		x, y = polar(6.4, a)[:2]
		at = frame(a - 90, x, y)
		p.each('silver' if a % 120 == 18 else 'iron', [poly([at(*q)[:2] for q in ((-1.3, -1.8), (1.1, -1.5), (1.4, .6), (0, 3.0), (-1.0, .9))], .2, 1.2)], .1)
	p.each('iron', [ball((0, 0, .6), 1.9)], .11)
	return p


def breech():
	p = start(223, 'gun')
	p.shrink = .86
	for x in (-1.25, 1.25):
		at = frame(-90, 0, x)
		barrel(p, at, 0, 5.4)
		barrel(p, frame(90, 0, x), 0, 5.4)
	p.fuse('brass', [box((0, 0, 1.0), (1.7, 3.0, 1.1), bevel=.3)], 0, .11)
	for s in (1, -1):
		boom(p, s * 7.6, 0, 3.4, -1.4, 7)
	return p


def buckshot():
	p = start(224, 'gun')
	at = frame(0, 0, -5.0)
	shell(p, at, 1.05)
	for i, a in enumerate((28, 52, 76, 104, 128, 152)):
		r = 8.6 if i % 2 else 7.0
		x, y = polar(r, a, 0, (0, -3.0))[:2]
		p.fuse('iron', [ball((x, y, .6), 1.45)], 0, .1)
		p.each('white', [ball((x - .45, y + .5, 1.9), .34)], .06)
	for x, y in ((-2.4, 2.4), (2.4, 2.4), (0, 3.4)):
		p.fuse('iron', [ball((x, y, .9), 1.35)], 0, .1)
	return p


def autofire():
	p = start(225, 'gun')
	p.shrink = .9
	p.fuse('brass', [ring((0, 0, -.4), (0, 0, 1), 6.2, 1.0)], 0, .12)
	p.each('iron', [disk(0, 0, 5.6, -1.4, -.6)], .1)
	for i in range(6):
		x, y = polar(3.7, 30 + 60 * i)[:2]
		p.fuse('iron', [cyl((x, y, -.4), (x, y, 1.2), 1.72, 1.72, .15, 18)], 0, .12)
		p.each('fire' if i in (1, 0) else 'ink', [cyl((x, y, 1.1), (x, y, 1.35), 1.12, 1.12, .02, 16)], .08)
	p.each('brass', [ball((0, 0, .9), 1.3)], .1)
	for a in (75, 195, 315):
		p.each('fire', [poly(arc((0, 0), 8.6, a - 40, a + 34, 1.3, .1), -.6, -.1)], .08)
	return p


# ------------------------------------------------------------ Schild
def quake():
	p = start(231, 'door')
	p.shrink = .95
	bricks(p, -7.4, 7.4, -7.4, -4.0, -1.0, None, 3.6, 1.7)
	wave(p, 0, -6.0, 13.6, z=-.6, span=34)
	wave(p, 0, -6.0, 10.0, z=0, span=40)
	wave(p, 0, -6.0, 6.4, z=.6, span=48)
	for x, y, a in ((-5.8, -3.0, 25), (5.8, -2.8, -25), (-3.4, -2.2, 8), (3.4, -2.2, -10)):
		p.each('stone', [box((x, y, 1.0), (.95, .8, .7), (0, 0, a), .2)], .1)
	return p


def double_knock():
	p = start(232, 'door')
	p.each('iron', [disk(0, 5.0, 2.7, -1.0, 0)], .11)
	p.fuse('brass', [ball((0, 4.8, 1.0), (2.0, 2.1, 1.4))], 0, .1)
	p.fuse('brass', [ring((0, -.4, 1.4), (0, 0, 1), 4.4, .85)], 0, .11)
	p.fuse('brass', [ball((0, -4.9, 1.6), 1.5)], 0, .1)
	for s in (1, -1):
		wave(p, 0, -1.0, 7.0, ('jewel', 'pane_v'), -.8, 90 + 90 * s, 34)
		wave(p, 0, -1.0, 9.4, ('jewel', 'pane_v'), -.8, 90 + 90 * s, 30)
	return p


def great_portal():
	p = start(233, 'door')
	shield(p, 0, 0, 7.2)
	for i in range(4):
		a = 45 + 90 * i
		arrow(p, 'jewel', [polar(7.6, a)[:2], polar(9.4, a)[:2]], .7, 1.0, 2.4)
	return p


def three_shields():
	p = start(234, 'door')
	shield(p, -4.6, 2.6, 4.0, -1.0)
	shield(p, 4.6, 2.6, 4.0, -.6)
	shield(p, 0, -3.0, 5.0, 1.2)
	return p


def battering_ram():
	p = start(235, 'door')
	p.shrink = .86
	at = frame(-90, 0, 1.0)
	p.fuse('plank', [cyl(at(0, -9.0), at(0, 3.4), 2.3, 2.3, .3, 16)], 0, .13)
	p.each('iron', [cyl(at(0, y), at(0, y + 1.1), 2.6, 2.6, .1, 16) for y in (-7.4, -2.6, 1.8)], .1)
	p.fuse('brass', [cyl(at(0, 3.0), at(0, 5.6), 2.8, 2.2, .2, 16), ball(at(0, 5.8), 2.3)], .2, .11)
	for s in (1, -1):
		horn = [(3.6, 2.4), (2.4, 4.6), (3.4, 6.6), (5.8, 6.8), (7.0, 5.4)]
		p.fuse('bone', [tube([(x, 1.0 + s * y, 1.6) for x, y in horn], [1.25, 1.15, .95, .7, .2])], 0, .1)
	boom(p, 8.6, 1.0, 3.8, -2.0, 8)
	return p


def echo_chamber():
	p = start(236, 'door')
	wave(p, -7.6, 0, 6.0, z=0, turn=0, span=50)
	wave(p, -7.6, 0, 10.0, z=0, turn=0, span=44)
	loop(p, 'pane_g', 7.0, 120, -120, .8, 1.2, (1.4, 0))
	p.fuse('brass', [ball((-6.6, 0, 1.4), 1.7)], 0, .1)
	return p


CATALOG = [double_edge, backhand, long_blade, dash_cut, throwing_sabre, bloodrush, homecoming, splinter,
	trident, javelin, long_shaft, lance_ride, recalled, fork,
	silver_slugs, shrapnel, breech, buckshot, autofire,
	quake, double_knock, great_portal, three_shields, battering_ram, echo_chamber]


if __name__ == '__main__':
	wanted = [f for f in CATALOG if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(4) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
