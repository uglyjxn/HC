"""Modelle der Geschosse und Augment-Körper für render.py.

Jedes Modell bekommt q (belichtet), g (leuchtet selbst) und t (0..1 in der Bewegung).
Fliegende Körper: x = Flugrichtung, z = oben im Bild, y = vom Betrachter weg. Stehende: z = oben in der Welt.
Einheit: 1 = 100 Weltpunkte.
"""
import math

import numpy as np

TAU = math.tau
BRASS, IRON, WOOD = 'e0a840', '4c5470', '8a4e2c'


def crystal(s, a, b, r, col, n=6, belly=.3, vary=.16):
	"""Kantiger Kristall von a nach b, bei belly am dicksten."""
	a, b = np.array(a, float), np.array(b, float)
	d = (b - a) / np.linalg.norm(b - a)
	u = np.cross(d, (0, 1, .2))
	u /= np.linalg.norm(u)
	w = np.cross(d, u)
	ring = [a + (b - a) * belly + (u * math.cos(TAU * k / n + .3) + w * math.sin(TAU * k / n + .3)) * r * (1 + .18 * (k % 2)) for k in range(n)]
	for k in range(n):
		p, q = ring[k], ring[(k + 1) % n]
		m = a + (b - a) * belly
		s.hull([p, q, b, m], col, vary)
		s.hull([p, q, a, m], col, vary)


def even(s, n, col):
	"""Gleicht die Farbe der letzten n Flächen an, dann zieht ink.py dazwischen keine Linie."""
	s.c[-n:] = [np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)])] * n


def ridge(s, out, y, col, dark, thick=.06):
	"""Klinge mit Grat: Umriss in x/z, Mittellinie vorn. Oben hell, unten dunkel."""
	pts = np.array(out, float)
	n = len(pts) // 2
	top, low = pts[:n + 1], np.vstack([pts[n:], pts[:1]])
	mid = lambda k: (top[min(k, n)] + low[::-1][min(k, n)]) / 2
	for side, c in ((top, col), (low[::-1], dark)):
		for k in range(n):
			a, b, m, o = side[k], side[k + 1], mid(k), mid(k + 1)
			s.hull([(a[0], y, a[1]), (b[0], y, b[1]), (m[0], y - thick, m[1]), (o[0], y - thick, o[1]), (m[0], y + thick, m[1]), (o[0], y + thick, o[1])], c, .02)


def spear(q, g, t):
	q.tube([(-1.02, 0, 0), (-.4, 0, 0), (.42, 0, 0)], .042, '5f86a0', 7)
	for x in (-.98, -.5, -.08, .34):
		q.tube([(x - .035, 0, 0), (x + .035, 0, 0)], .068, BRASS, 8)
	ridge(q, [(.36, 0), (.5, .17), (.74, .13), (1.12, 0), (1.12, 0), (.74, -.13), (.5, -.17), (.36, 0)], 0, 'e4fbff', '58b4c4')
	for z in (1, -1):
		q.hull([(.40, -.02, .05 * z), (.30, -.02, .10 * z), (.16, 0, .27 * z), (.36, .02, .13 * z)], BRASS)
	for x in (-.75, -.28, .12):
		g.prism([(x - .07, 0), (x, .035), (x + .07, 0), (x, -.035)], -.055, -.03, '9ffff0')


def blade(q, g, t):
	"""Säbelklinge: geschwungen, mit Griffkorb."""
	arc = lambda x: .16 * math.sin((x + .35) * 1.9) - .03
	xs = np.linspace(-.42, .92, 9)
	for a, b in zip(xs, xs[1:]):
		w = lambda x: .115 * (1 - max(0, (x - .45) / .47) ** 1.7) + .002
		za, zb = arc(a), arc(b)
		n = len(q.f)
		q.hull([(a, 0, za + w(a)), (b, 0, zb + w(b)), (a, -.045, za), (b, -.045, zb), (a, .045, za), (b, .045, zb)], 'e8fffb', .015)
		even(q, len(q.f) - n, 'e8fffb')
		n = len(q.f)
		q.hull([(a, 0, za - w(a)), (b, 0, zb - w(b)), (a, -.045, za), (b, -.045, zb), (a, .045, za), (b, .045, zb)], '43b8b4', .015)
		even(q, len(q.f) - n, '43b8b4')
	z = arc(-.42)
	q.tube([(-.44, 0, z + .22), (-.43, -.02, z), (-.46, 0, z - .24)], [.03, .055, .03], BRASS, 7)
	q.tube([(-.46, 0, z - .22), (-.64, -.04, z - .23), (-.8, 0, z - .06)], .03, BRASS, 6)
	q.tube([(-.44, 0, z), (-.8, 0, z - .06)], .055, '7a2c3c', 7)
	q.lathe([(.02, 0), (.02, .01)], BRASS, 4)
	q.hull([(-.8 + math.cos(a) * .07, y, z - .06 + math.sin(a) * .07) for a in np.linspace(0, TAU, 7)[:-1] for y in (-.05, .05)], BRASS)


def icicle(q, g, t):
	crystal(q, (-.5, 0, 0), (.86, 0, 0), .19, 'a8dcff', 6, .32, .2)
	crystal(q, (-.44, -.02, .06), (.24, -.1, .30), .10, '78bcf4', 5, .4, .2)
	crystal(q, (-.42, -.02, -.06), (.30, -.08, -.27), .10, '5c9ce8', 5, .4, .2)
	crystal(q, (-.6, 0, .02), (-.12, -.14, .15), .08, 'd8f4ff', 5, .5, .1)
	g.prism([(-.1, .0), (.12, .045), (.55, .005), (.12, -.03)], -.21, -.19, 'f2fcff')


def glass(q, g, t):
	"""Scherbe aus dem Kirchenfenster: helle Felder in Bleiruten. Farbe kommt im Spiel dazu."""
	out = [(.72, .02), (.2, .27), (-.34, .21), (-.52, -.05), (-.2, -.27), (.26, -.2)]
	mid = (-.02, .02)
	for i, c in enumerate(('c4c4c4', '8c8c8c', 'b0b0b0', '707070', 'd4d4d4', '848484')):
		a, b = out[i], out[(i + 1) % 6]
		g.prism([a, b, mid], -.03, .03, c, .0)
	for i in range(6):
		a, b = out[i], out[(i + 1) % 6]
		q.tube([(a[0], -.02, a[1]), (b[0], -.02, b[1])], .036, '3a4058', 5)
		if i % 2 == 0:
			q.tube([(a[0], -.04, a[1]), (mid[0], -.04, mid[1])], .026, '3a4058', 5)


def eshot(q, g, t):
	"""Feindliches Geschoss: rote Glut in einem Käfig aus schwarzen Dornen."""
	crystal(g, (-.26, 0, 0), (.32, 0, 0), .24, 'ff3a3a', 7, .5, .22)
	g.hull([(math.cos(a) * .11 + .04, -.26, math.sin(a) * .11) for a in np.linspace(0, TAU, 8)[:-1]] + [(.04, -.32, 0)], 'fff0b4', .0)
	for i in range(6):
		a = TAU * i / 6 + .4
		c, s = math.cos(a), math.sin(a)
		q.tube([(.4, c * .08, s * .08), (.24, c * .27, s * .27), (-.08, c * .33, s * .33), (-.36, c * .30, s * .32), (-.66, c * .40, s * .42)], [.03, .055, .062, .05, .004], '54304c', 5)
	q.hull([(.62, 0, 0), (.36, .1, .0), (.36, -.1, .0), (.36, 0, .1), (.36, 0, -.1)], '7a4860')


def fireball(q, g, t):
	"""Brocken aus Glut, dunkle Schlacke darüber."""
	ball = [((1 - 2 * (i + .5) / 18), math.sqrt(1 - (1 - 2 * (i + .5) / 18) ** 2) * math.cos(i * 2.399), math.sqrt(1 - (1 - 2 * (i + .5) / 18) ** 2) * math.sin(i * 2.399)) for i in range(18)]
	g.hull(np.array(ball) * .31, 'ff8a24', .0)
	g.hull([(math.cos(a) * .10 + .16, -.29, math.sin(a) * .10) for a in np.linspace(0, TAU, 8)[:-1]] + [(.16, -.34, 0)], 'fff4b8', .0)
	r = np.random.default_rng(4)
	for i in range(11):
		a, b = i * 2.399, 1 - 2 * (i + .5) / 11
		d = np.array((b * 1.0, -abs(math.sin(a)) * math.sqrt(1 - b * b), math.cos(a) * math.sqrt(1 - b * b)))
		if d[1] < -.8:
			continue
		p = d * (.26, .26, .26)
		q.hull(p + r.uniform(-1, 1, (9, 3)) * (.13, .06, .12), '7c3a34', .2)


def shot(q, g, t):
	"""Silberkugel mit Kern, im Spiel in der Farbe des Gottes getönt."""
	crystal(g, (-.22, 0, 0), (.46, 0, 0), .19, 'b0b0b0', 7, .4, .2)
	g.hull([(math.cos(a) * .09, -.2, math.sin(a) * .09) for a in np.linspace(0, TAU, 8)[:-1]] + [(0, -.25, 0)], 'ffffff', .0)
	for x, r in ((-.16, .2), (.16, .17)):
		q.ring((x, 0, 0), r, .035, 'c8ccd8', 'x', 18)
	for z in (1, -1):
		q.hull([(-.1, -.02, .16 * z), (.06, -.02, .19 * z), (-.42, 0, .34 * z), (-.2, .02, .2 * z)], 'c8ccd8')


def snake(q, g, t):
	line = lambda k: (.62 - k * 1.6, 0, math.sin(k * 9.5 - t * TAU) * .13 * min(1, k * 3 + .15))
	ks = np.linspace(.08, 1, 17)
	for a, b in zip(ks, ks[1:]):
		r = lambda k: .125 * min(1, .72 + k) * (1 - max(0, k - .35) / .66) + .012
		i = round(a * 18)
		q.tube([line(a), line(b)], [r(a) * 1.05, r(b)], ('4f9a30', '2c6a34')[i % 2], 8, .06)
		p = np.array(line((a + b) / 2))
		q.hull([p + (0, -.05, r(a) * .8), p + (-.10, 0, r(a) + .055), p + (.05, 0, r(a) * .9), p + (-.02, .05, r(a) * .8)], 'c8f070')
	h = np.array(line(.05))
	q.hull([h + v for v in ((.34, -.02, .02), (.3, -.05, .07), (.12, -.10, .15), (-.1, -.08, .13), (-.14, 0, 0), (.12, .1, .13), (.1, -.14, .03), (.3, .05, .05))], '74c43c')
	q.hull([h + v for v in ((.26, -.03, -.14), (.05, -.10, -.09), (-.1, 0, -.02), (.05, .08, -.08), (.0, -.02, -.14))], '3f8030')
	g.hull([h + v for v in ((.27, -.04, .0), (.27, -.04, -.09), (.0, -.09, -.01), (.0, -.09, -.05))], 'ff5a58', .0)
	for y in (-.06, .03):
		q.hull([h + v for v in ((.29, y, .02), (.25, y, .02), (.27, y - .02, .02), (.265, y, -.09))], 'fffbe0')
	g.hull([h + v for v in ((.17, -.115, .085), (.08, -.13, .12), (.09, -.13, .07), (.12, -.14, .09))], 'fff27a', .0)


def axe(q, g, t):
	q.tube([(-.62, 0, -.02), (.0, 0, .03), (.52, 0, 0)], .045, WOOD, 7)
	for x in (-.6, -.42, .16):
		q.tube([(x - .035, 0, 0), (x + .035, 0, .0)], .072, BRASS, 8)
	for z in (1, -1):
		k = 1 if z > 0 else .62
		o = [(.22, .05), (.12, .30 * k), (.0, .50 * k), (.34, .60 * k), (.68, .47 * k), (.52, .27 * k), (.46, .05)]
		m = (.34, .30 * k)
		for i in range(6):
			a, b = o[i], o[i + 1]
			edge = i in (2, 3)
			q.hull([(a[0], 0, a[1] * z), (b[0], 0, b[1] * z), (m[0], -.075, m[1] * z), (m[0], .075, m[1] * z), (.34, -.075, .06 * z)], 'f4f8ff' if edge else '7c94bc', .05)
	g.prism([(.40, .40), (.27, .22), (.36, .21), (.28, .06), (.46, .26), (.36, .27)], -.1, -.085, 'ffe45c', .0)
	q.hull([(.5, .05, 0), (.5, -.05, 0), (.5, 0, .06), (.5, 0, -.06), (.74, 0, 0)], BRASS)


def crow(q, g, t):
	flap = math.sin(t * TAU)
	lift = .10 * -math.cos(t * TAU)
	q.hull([(.36, 0, .05), (.12, -.13, .11), (-.2, -.09, .05), (-.36, 0, 0), (.1, .12, .1), (.1, -.07, -.12), (-.1, .0, -.09)], '4a3488')
	for i in range(3):
		q.hull([(-.28, -.02, .02), (-.3, .02, -.04), (-.72 + .05 * abs(i - 1), 0, .10 - i * .09), (-.62, .02, .04 - i * .08)], '33225e')
	q.hull([(.3, -.02, .02), (.32, -.1, .14), (.44, -.11, .22), (.52, 0, .13), (.46, -.08, .0), (.36, .1, .17), (.2, -.12, .1), (.3, -.05, -.06)], '5c44a4')
	q.hull([(.52, -.03, .16), (.54, -.05, .07), (.70, 0, .06), (.48, .04, .1)], 'e8bc58')
	g.hull([(.47, -.11, .14), (.42, -.12, .17), (.43, -.12, .11), (.45, -.13, .14)], 'ffd8ff', .0)
	for y, col in ((1, '2e2056'), (-1, '5a40a8')):
		up = flap * .62
		s = np.array((.12, .08 * y, .08))
		e = s + (.02, .22 * y, .30 * flap + .12 + (.1 if y > 0 else 0))
		w = e + (-.16, .30 * y, .42 * up + .04)
		q.tube([s, e, w], [.06, .05, .02], col, 6)
		for i in range(8):
			k = i / 7
			root = s + (e - s) * min(1, k * 2) if k < .5 else e + (w - e) * (k * 2 - 1)
			tip = root + np.array((-.34 - .16 * math.sin(k * 2.6), .06 * y * k, -.20 + .22 * k * flap))
			side = (w - s) / np.linalg.norm(w - s) * .055
			q.hull([root - side, root + side, (root + tip) / 2 + side * 1.2 + (0, -.02, 0), (root + tip) / 2 - side * 1.2, tip, root + (0, -.03, .02)], col, .13)


def lance(q, g, t):
	with q.push((0, 0, 0), 0, 0, 90):
		with g.push((0, 0, 0), 0, 0, 90):
			q.tube([(-1.5, 0, 0), (.1, 0, 0)], .05, WOOD, 7)
			for x in (-1.45, -.9, -.12, .06):
				q.tube([(x - .04, 0, 0), (x + .04, 0, 0)], .08, BRASS, 8)
			ridge(q, [(.08, 0), (.24, .20), (.52, .14), (.96, 0), (.96, 0), (.52, -.14), (.24, -.20), (.08, 0)], 0, 'ffffff', '8ea4cc')
			q.hull([(-.2, .0, .05), (-.75, 0, .05), (-.95, -.05, .42), (-.62, .03, .36), (-.4, -.05, .5)], 'c83038')
			g.prism([(.3, 0), (.42, .05), (.62, 0), (.42, -.05)], -.09, -.07, 'fff0a0', .0)


def keg(q, g, t):
	n = 14
	for i in range(n):
		a, b = TAU * i / n, TAU * (i + .93) / n
		pts = []
		for z, r in ((0, .30), (.2, .38), (.42, .41), (.64, .38), (.84, .30)):
			pts += [(math.cos(k) * r, math.sin(k) * r, z) for k in (a, b)] + [(math.cos(k) * r * .8, math.sin(k) * r * .8, z) for k in (a, b)]
		q.hull(pts, 'b05c34', .16)
	for z, r in ((.1, .36), (.28, .41), (.58, .41), (.75, .36)):
		q.ring((0, 0, z), r, .034, IRON, 'z', 28)
	q.lathe([(.02, .8), (.29, .8), (.29, .83), (.02, .83)], '7a4428', 14)
	# Totenkopf als Warnzeichen
	with q.push((0, -.60, .47), 0, 0, 0, 1.25):
		q.hull([(x * k, y, z) for k in (1, -1) for x, y, z in ((.13, 0, .1), (.15, .02, .0), (.07, 0, -.08), (.07, 0, .16), (.08, -.04, .04), (.05, 0, -.15))], 'f4e8c8')
		for k in (1, -1):
			q.hull([(.065 * k + a, -.06, .02 + b) for a, b in ((.04, 0), (-.035, 0), (0, .045), (0, -.035))] + [(.06 * k, -.03, .02)], '1a1016')
	q.tube([(.0, 0, .82), (.04, -.02, .95), (.14, -.03, 1.0), (.17, -.03, 1.1)], .025, 'e8d8a8', 6)
	g.hull([(.17, -.05, 1.24), (.1, -.05, 1.1), (.24, -.05, 1.12), (.17, -.1, 1.08), (.17, .0, 1.1)], 'ffe890', .0)


def mine(q, g, t):
	n = 10
	q.lathe([(.36, 0), (.42, .06), (.40, .15), (.24, .26), (.17, .28)], '6a789c', n)
	q.ring((0, 0, .1), .42, .032, BRASS, 'z', 26)
	for i in range(8):
		a = TAU * i / 8 + .2
		c, s = math.cos(a), math.sin(a)
		q.tube([(c * .36, s * .36, .16), (c * .50, s * .50, .27), (c * .54, s * .54, .34)], [.05, .035, .004], 'e0a840' if i % 2 else 'a8b4d0', 6)
	g.lathe([(.16, .27), (.15, .34), (.07, .41), (.01, .42)], 'ff5a34', 9)
	g.lathe([(.05, .405), (.01, .44)], 'fff0b0', 7)


def rod(q, g, t):
	q.lathe([(.2, 0), (.22, .05), (.1, .12), (.05, .2)], '66728e', 9)
	q.tube([(0, 0, .1), (.02, 0, 1.2)], .042, WOOD, 7)
	for z in (.3, .75, 1.14):
		q.ring((.01, 0, z), .055, .028, BRASS, 'z', 12)
	q.tube([(math.cos(k * 1.1) * .11, math.sin(k * 1.1) * .11, .82 + k * .019) for k in range(16)], .02, 'e88a48', 5)
	with q.push((.02, 0, 1.2)):
		q.hull([(0, 0, .62), (.13, 0, .18), (-.13, 0, .18), (0, -.06, .2), (0, .06, .2), (0, 0, 0)], 'f0f8ff')
		for k in (1, -1):
			q.hull([(.03 * k, 0, .1), (.24 * k, 0, .3), (.09 * k, -.03, .02), (.1 * k, .03, .02)], BRASS)
	g.hull([(.02, -.07, 1.62), (.06, -.08, 1.42), (-.02, -.08, 1.42), (.02, -.09, 1.34)], 'fff6b0', .0)


def wheel(q, g, t):
	"""Brennendes Wagenrad, acht Speichen: eine Achteldrehung schließt die Schleife."""
	turn = t * TAU / 8
	q.ring((0, 0, 0), .40, .062, '8a4e2c', 'y', 24)
	for i in range(8):
		a = TAU * i / 8 + turn
		c, s = math.cos(a), -math.sin(a)
		q.tube([(c * .08, -.02, s * .08), (c * .38, -.02, s * .38)], .036, 'c27a3c', 6)
		q.ring((c * .40, 0, s * .40), .072, .02, BRASS, 'x' if abs(c) < .7 else 'z', 10)
	q.tube([(0, -.13, 0), (0, .1, 0)], [.10, .12], BRASS, 10)
	g.tube([(0, -.15, 0), (0, -.12, 0)], [.03, .055], 'fff4b8', 8)
	for i in range(12):
		a = TAU * i / 12 + .1
		k = .20 + .07 * math.sin(i * 2.4 + t * TAU)
		c, s = math.cos(a), math.sin(a)
		o = np.array((-s, c))
		p = lambda r, w: (c * r + o[0] * w, s * r + o[1] * w)
		g.prism([p(.42, -.09), p(.47 + k * .3, -.03), p(.46 + k, .12), p(.46 + k * .2, .08), p(.42, .09)], .06, .09, 'ff7a24', .0)
		g.prism([p(.42, -.05), p(.45 + k * .5, .05), p(.42, .05)], .03, .06, 'ffd45a', .0)


def stone(q, g, t):
	"""Glutstein vom Himmel: schwarzer Fels, in den Rissen glüht es."""
	r = np.random.default_rng(11)
	n = 30
	ball = np.array([((1 - 2 * (i + .5) / n), math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2) * math.cos(i * 2.399), math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2) * math.sin(i * 2.399)) for i in range(n)])
	g.hull(ball * .36, 'ff8a24', .0)
	for i in range(17):
		a, b = i * 2.399, 1 - 2 * (i + .5) / 17
		d = np.array((b, -abs(math.sin(a)) * math.sqrt(1 - b * b), math.cos(a) * math.sqrt(1 - b * b)))
		q.hull(d * .31 + r.uniform(-1, 1, (9, 3)) * (.145, .06, .145), '6a4a4e', .2)


def lid(q, g, t):
	"""Sargdeckel, dreht sich flach wie eine Scheibe."""
	with q.push((0, 0, .34), yaw=t * 360):
		for k, z0, z1, col in ((1.0, 0, .09, '7a4a2c'), (.76, .09, .14, 'a86c3e')):
			out = [(x * k, y * k) for x, y in ((-.13, -.52), (.13, -.52), (.26, -.2), (.15, .52), (-.15, .52), (-.26, -.2))]
			q.slab(out, z0, z1, col)
		q.box((-.035, -.34, .14), (.035, .28, .185), 'f0c878')
		q.box((-.13, -.2, .14), (.13, -.13, .185), 'f0c878')
		for x, y in ((-.18, -.2), (.18, -.2), (.11, .43), (-.11, .43)):
			q.box((x - .03, y - .03, .09), (x + .03, y + .03, .12), BRASS)


def feather(q, g, t):
	"""Rabenfeder mit heller Rippe, so scharf wie ein Dolch."""
	for z, col in ((1, '5a40a8'), (-1, '33225e')):
		for i in range(7):
			x = -.40 + i * .125
			w = .15 * math.sin(math.pi * min(1, (i + 1.6) / 8.2)) ** .7
			q.hull([(x, 0, 0), (x + .2, 0, 0), (x - .09, .0, w * z), (x + .05, -.02, w * z), (x + .1, -.035, .02 * z), (x, .03, .02 * z)], col, .1)
	q.hull([(.44, 0, .045), (.44, 0, -.045), (.42, -.04, 0), (.74, 0, 0), (.42, .04, 0)], 'e8d8ff')
	g.tube([(-.62, -.04, .0), (-.1, -.05, .012), (.5, -.04, 0)], [.014, .022, .01], 'e6c8ff', 5)


def ghost(q, g, t):
	"""Arme Seele: leere Kapuze mit glühenden Augen, das Tuch weht nach hinten aus."""
	q.hull([(.30, -.02, .02), (.26, -.12, .24), (.10, -.16, .36), (-.12, -.12, .33), (-.28, 0, .16), (-.26, -.10, -.08), (0, .2, .2), (.12, -.14, -.18), (.24, -.08, -.12), (-.1, .1, -.16)], 'cdb4f0', .08)
	q.hull([(.10, -.16, .36), (.30, -.18, .22), (-.05, -.18, .30), (.02, -.05, .44)], 'e8dcff', .04)
	q.prism([(.255, .04), (.20, .20), (.08, .22), (.0, .08), (.06, -.08), (.19, -.07)], -.26, -.17, '1a1026', .0)
	for i in range(6):
		w = math.sin(t * TAU + i * 1.3) * .05
		z = .22 - i * .085
		k = (.50, .74, .60, .86, .64, .42)[i]
		q.hull([(-.12, -.06, z + .07), (-.10, -.06, z - .07), (-.12, .04, z), (-.12 - k * .5, -.02, z + .05 + w), (-.12 - k * .5, -.02, z - .05 + w), (-.12 - k, 0, z - w - .03)], ('b796e6', '9a78cc')[i % 2], .06)
	for x, z in ((.075, .10), (.185, .10)):
		g.hull([(x + a, -.29, z + b) for a, b in ((.038, .012), (-.034, .03), (.0, -.032), (.02, .035))] + [(x, -.31, z)], 'f8f0ff', .0)
	for i, y in enumerate((-.22, -.12)):
		q.tube([(.14, y, -.12), (.32, y - .03, -.10 - i * .05), (.44, y - .03, -.02 - i * .07)], [.05, .035, .012], 'cdb4f0', 6)


def bird(q, g, t, body_, dark, wing, back, crest):
	"""Seitenansicht mit schlagendem Flügel, für den Phönix. Der Schweif läuft in lange Federn aus."""
	flap = math.sin(t * TAU)
	q.hull([(.36, 0, .05), (.12, -.13, .11), (-.2, -.09, .05), (-.36, 0, 0), (.1, .12, .1), (.1, -.07, -.12), (-.1, .0, -.09)], body_)
	for i in range(5):
		z = .14 - i * .075
		sway = .05 * math.sin(t * TAU + i)
		q.hull([(-.26, -.02, .03), (-.28, .02, -.05), (-.72, 0, z + .04 + sway), (-.72, 0, z - .04 + sway), (-1.02 + .09 * abs(i - 2), 0, z * 1.5 + sway * 1.6)], (dark, body_)[i % 2])
		g.hull([(-.86 + .09 * abs(i - 2) + a, -.03, z * 1.3 + sway * 1.4 + b) for a, b in ((.06, 0), (0, .035), (-.06, 0), (0, -.035))], 'fff0a0', .0)
	q.hull([(.3, -.02, .02), (.32, -.1, .14), (.44, -.11, .24), (.54, 0, .16), (.48, -.08, .04), (.36, .1, .19), (.2, -.12, .1), (.3, -.05, -.06)], body_)
	for i in range(3):
		q.hull([(.42 - i * .05, -.03, .22), (.38 - i * .05, .02, .18), (.30 - i * .10, 0, .46 - i * .06), (.36 - i * .06, -.05, .24)], crest)
	q.hull([(.52, -.03, .18), (.54, -.05, .09), (.70, 0, .07), (.48, .04, .12)], 'fff0c0')
	g.hull([(.48, -.12, .16), (.43, -.13, .19), (.44, -.13, .13), (.46, -.14, .16)], 'ffffff', .0)
	for y, col in ((1, back), (-1, wing)):
		up = flap * .62
		s = np.array((.12, .08 * y, .08))
		e = s + (.02, .22 * y, .30 * flap + .14 + (.1 if y > 0 else 0))
		w = e + (-.16, .30 * y, .46 * up + .06)
		q.tube([s, e, w], [.07, .06, .02], crest, 6)
		for i in range(8):
			k = i / 7
			root = s + (e - s) * min(1, k * 2) if k < .5 else e + (w - e) * (k * 2 - 1)
			tip = root + np.array((-.36 - .20 * math.sin(k * 2.6), .06 * y * k, -.18 + .24 * k * flap))
			side = (w - s) / np.linalg.norm(w - s) * .055
			q.hull([root - side, root + side, (root + tip) / 2 + side * 1.2 + (0, -.02, 0), (root + tip) / 2 - side * 1.2, tip, root + (0, -.03, .02)], (col, dark)[i % 2] if y < 0 else col, .1)


def phoenix(q, g, t):
	bird(q, g, t, 'ffb030', 'e8481c', 'ff8a24', 'b83418', 'ffe070')


def wolf(q, g, t):
	"""Geisterwolf im Sprung, acht Bilder je Galopp."""
	fur, dark, moon = '5a786c', '30483f', 'b8f080'
	a = t * TAU
	bob = .04 * math.sin(a * 1.0)
	arch = .05 * math.cos(a)
	z = .06 + bob
	# Beine: hinten und vorn gegeneinander versetzt
	for y, col, ph in ((.09, dark, .5), (-.10, fur, 0)):
		for x, base in ((-.42, 0), (.34, math.pi)):
			sw = math.sin(a + base + ph)
			lift = max(0, math.cos(a + base + ph)) * .14
			hip = np.array((x, y, z - .04))
			knee = hip + (.20 * sw + (.08 if x > 0 else .10), 0, -.20 + lift * .5)
			ankle = knee + (.12 * sw - (.04 if x > 0 else .16), 0, -.18 + lift)
			paw = ankle + (.10, -.01, -.05)
			q.tube([hip, knee, ankle], [.13, .07, .045], col, 7)
			q.hull([ankle + v for v in ((-.05, .04, .04), (.02, -.05, .05), (.14, 0, -.05), (-.05, 0, -.06), (.1, -.04, -.06))], col)
	q.hull([(-.56, 0, z + .02), (-.44, -.15, z + .14 + arch), (0, -.15, z + .13 + arch * 2), (.34, -.20, z + .24), (.46, -.12, z + .02), (.28, -.16, z - .16), (-.2, -.10, z - .06), (-.46, -.12, z - .08), (0, .15, z + .1), (.3, .16, z + .1)], fur)
	for i in range(8):
		x = -.42 + i * .105
		h = z + .16 + arch * 1.6 * math.sin(math.pi * i / 7) + .07 * (i / 7)
		q.hull([(x - .08, -.07, h - .06), (x + .09, -.07, h - .03), (x, .05, h - .05), (x - .15, 0, h + .11 + .03 * (i % 2))], moon if i % 2 else fur)
	# Buschige Rute, Halskrause aus Fellzotteln
	for i, c in enumerate((dark, fur, moon, dark)):
		k = (i - 1.5) * .07
		q.hull([(-.50, -.03 * i, z + .10), (-.50, .05, z - .02), (-.80, -.05, z + .16 + k * 1.6 - bob), (-.78, .05, z + .02 + k * 1.6 - bob), (-1.02 + .06 * abs(i - 1), 0, z + .20 + k * 2.4 - bob * 2)], c)
	for i in range(9):
		u = -.7 + i * .42
		c, sn = math.cos(u + 1.2), math.sin(u + 1.2)
		p = np.array((.38 + c * .13, -.17, z + .13 + sn * .20))
		q.hull([p + (-.07, 0, .06), p + (.07, -.02, -.06), p + (0, .1, 0), p + (-.24 + .05 * c, .02, sn * .20 - .06), p + (0, -.05, 0)], (fur, moon, dark)[i % 3])
	h = np.array((.56, -.04, z + .25))
	q.hull([(.26, -.15, z + .26), (.32, -.12, z - .04), (.3, .12, z + .1), h + (.02, -.12, .10), h + (.04, -.10, -.12), h + (0, .1, 0)], fur)
	q.hull([h + v for v in ((-.08, -.12, .12), (.12, -.10, .12), (.15, -.13, -.04), (.36, -.06, -.04), (.36, .03, .02), (.31, -.04, .05), (-.02, .11, .08), (0, -.10, -.08))], fur)
	jaw = .05 + .03 * math.sin(a)
	q.hull([h + v for v in ((.02, -.10, -.06), (.06, .05, -.07), (.29, -.04, -.10 - jaw), (.08, -.07, -.18))], dark)
	for x in (.33, .26, .19):
		q.hull([h + v for v in ((x, -.07, -.015), (x - .045, -.07, -.015), (x - .02, -.09, -.01), (x - .02, -.07, -.085))], 'fffbe0')
	for y in (.05, -.09):
		q.hull([h + v for v in ((-.06, y, .10), (.05, y, .12), (.0, y + .05, .1), (-.09, y, .32))], moon if y < 0 else dark)
	g.hull([h + v for v in ((.15, -.14, .055), (.07, -.15, .09), (.08, -.15, .03), (.11, -.16, .06))], 'fbffb0', .0)


def floe(q, g, t):
	"""Aufrechte Eisscholle, kreist als Panzer um Elias."""
	crystal(q, (0, 0, -.44), (.03, 0, .47), .19, 'a8dcff', 6, .5, .2)
	crystal(q, (.09, -.09, -.36), (.19, -.15, .13), .09, '78bcf4', 5, .4, .1)
	g.prism([(-.04, -.18), (.03, .04), (.0, .31), (-.07, .04)], -.24, -.215, 'f2fcff')


def shards(q, g, t):
	"""Eiszacken, die aus dem Boden wachsen. t wählt eine von drei Formen."""
	r = np.random.default_rng(3 + round(t * 3))
	for i in range(6):
		a = TAU * i / 6 + r.uniform(0, .6)
		d = .02 if i == 0 else .15
		b = np.array((math.cos(a) * d, math.sin(a) * d * .7, 0))
		h = .56 if i == 0 else r.uniform(.2, .36)
		crystal(q, b - (0, 0, .04), b * 1.9 + (0, 0, h), .09 if i == 0 else .065, ('a8dcff', '78bcf4', '5c9ce8')[i % 3], 5, .3, .15)


def statue(q, g, t):
	"""Elias als Eisfigur: Mantel mit Kapuze, aus einem Block geschlagen."""
	n = 9
	q.lathe([(.27, 0), (.24, .16), (.17, .5), (.20, .78), (.24, .94), (.12, 1.04)], '7cc0f0', n, vary=.14)
	for k in (1, -1):
		q.hull([(.22 * k, -.06, .94), (.10 * k, -.14, .98), (.18 * k, .12, .94), (.28 * k, -.10, .52), (.17 * k, -.20, .5), (.2 * k, .08, .5)], 'a8dcff', .12)
	q.hull([(-.16, -.05, 1.02), (.16, -.05, 1.02), (-.18, .02, 1.22), (.18, .02, 1.22), (0, .16, 1.1), (0, .05, 1.46), (-.1, -.12, 1.34), (.1, -.12, 1.34), (0, .2, 1.28)], 'c8ecff', .1)
	q.prism([(-.095, 1.04), (.095, 1.04), (.115, 1.2), (0, 1.35), (-.115, 1.2)], -.17, -.05, '1f3a66', .0)
	for k in (1, -1):
		g.hull([(.045 * k + a, -.19, 1.19 + b) for a, b in ((.028, .0), (-.028, .0), (0, .016), (0, -.016))] + [(.045 * k, -.2, 1.19)], 'e8ffff', .0)
	r = np.random.default_rng(5)
	for i in range(9):
		a = TAU * i / 9 + .2
		b = np.array((math.cos(a) * .27, math.sin(a) * .25, -.02))
		crystal(q, b, b * 1.5 + (0, 0, r.uniform(.16, .4)), .06, ('a8dcff', '5c9ce8')[i % 2], 5, .3, .15)
	g.prism([(-.10, .36), (-.075, .62), (-.12, .86), (-.055, .6)], -.225, -.21, 'f2fcff')


def serpent(q, g, t):
	"""Weltenschlange: der Leib steigt aus dem Boden, das Maul steht offen."""
	hide, dark, belly, moon = '3c7a44', '265434', 'b8d078', '9ce860'
	path = lambda k: np.array((math.sin(k * 4.6 + t * TAU) * .20 * (1 - k * .55), .0, -1.22 + k * 1.62))
	ks = np.linspace(0, 1, 15)
	for i, (a, b) in enumerate(zip(ks, ks[1:])):
		r = lambda k: .36 - .15 * k
		q.tube([path(a), path(b) + (0, 0, .015)], [r(a) * 1.06, r(b) * .97], (hide, dark)[i % 2], 12, .05)
		m = path((a + b) / 2)
		w = r(a)
		q.hull([m + v for v in ((-w * .5, -w * .92, .05), (w * .5, -w * .92, .05), (-w * .42, -w * 1.02, -.05), (w * .42, -w * 1.02, -.05), (0, -w * 1.1, 0))], belly, .06)
		for k in (1, -1):
			q.hull([m + v for v in ((w * .8 * k, -.1, .05), (w * .8 * k, .08, -.05), (w * .7 * k, -.1, -.06), ((w + .13) * k, 0, .10))], moon)
	h = path(1) + (0, -.10, .10)
	# Oberkiefer, Rachen, Unterkiefer
	q.hull([h + v for v in ((-.24, 0, .1), (.24, 0, .1), (-.40, -.05, .30), (.40, -.05, .30), (-.26, -.24, .50), (.26, -.24, .50), (0, -.30, .60), (0, .2, .5), (-.15, -.38, .30), (.15, -.38, .30))], hide)
	q.prism([(h[0] + x, h[2] + z) for x, z in ((-.24, -.10), (.24, -.10), (.28, .20), (.17, .30), (-.17, .30), (-.28, .20))], h[1] - .28, h[1] - .1, '7a1428', .0)
	q.hull([h + v for v in ((-.25, -.05, -.06), (.25, -.05, -.06), (-.16, -.44, -.14), (.16, -.44, -.14), (-.2, -.2, -.26), (.2, -.2, -.26), (0, -.36, -.28))], hide)
	for k in (1, -1):
		q.hull([h + v for v in ((.11 * k, -.42, .31), (.22 * k, -.40, .30), (.16 * k, -.36, .30), (.17 * k, -.50, -.04))], 'fffbe0')
		q.hull([h + v for v in ((.12 * k, -.42, -.12), (.19 * k, -.42, -.12), (.15 * k, -.36, -.12), (.15 * k, -.47, .05))], 'fffbe0')
		g.hull([h + v for v in ((.10 * k, -.42, .38), (.29 * k, -.36, .47), (.22 * k, -.36, .36), (.18 * k, -.40, .45))], 'ffe04a', .0)
		q.hull([h + v for v in ((.05 * k, -.40, .42), (.33 * k, -.32, .55), (.30 * k, -.2, .50), (.1 * k, -.26, .55))], dark)
		for i in range(3):
			q.hull([h + v for v in ((.30 * k, -.1, .42 - i * .10), (.33 * k, 0, .34 - i * .10), (.3 * k, .1, .4 - i * .1), ((.56 - .05 * i) * k, .05, .56 - i * .16))], moon)
	for k in (1, -1):
		g.tube([h + (0, -.45, -.02), h + (.02 * k, -.6, -.14), h + (.09 * k, -.62, -.26)], [.028, .02, .008], 'ff5a78', 5)


def paw(q, g, t):
	"""Bärentatze von oben: dunkles Fell, Ballen, lange Krallen."""
	fur, pad = '3c6a44', '86b860'
	r = np.random.default_rng(2)
	q.hull([(math.cos(a) * .44, y, math.sin(a) * .34 - .16) for a in np.linspace(0, TAU, 15)[:-1] for y in (-.1, .12)] + [(math.cos(a) * .3, -.2, math.sin(a) * .22 - .16) for a in np.linspace(0, TAU, 9)[:-1]], fur, .1)
	for i in range(16):
		a = TAU * i / 16
		c, s = math.cos(a), math.sin(a)
		k = r.uniform(1.18, 1.36)
		q.hull([(c * .40 - s * .09, -.02, s * .31 + c * .08 - .16), (c * .40 + s * .09, -.02, s * .31 - c * .08 - .16), (c * .36, -.14, s * .28 - .16), (c * .44 * k, 0, s * .34 * k - .16)], fur, .14)
	q.hull([(x, y, z) for x, z in ((0, .02), (.21, -.08), (.25, -.26), (.10, -.36), (-.10, -.36), (-.25, -.26), (-.21, -.08)) for y in (-.18, -.27)], pad)
	for i in range(4):
		x, z = -.42 + i * .28, .22 + (.13 if i in (1, 2) else 0)
		q.hull([(x + math.cos(a) * .15, y, z + math.sin(a) * .16) for a in np.linspace(0, TAU, 9)[:-1] for y in (-.1, .1)] + [(x + math.cos(a) * .1, -.18, z + math.sin(a) * .1) for a in np.linspace(0, TAU, 7)[:-1]], fur)
		q.hull([(x + math.cos(a) * .075, y, z - .02 + math.sin(a) * .08) for a in np.linspace(0, TAU, 8)[:-1] for y in (-.17, -.23)], pad)
		lean = (i - 1.5) * .06
		q.tube([(x, -.10, z + .12), (x + lean, -.16, z + .28), (x + lean * 1.8, -.10, z + .44)], [.07, .055, .004], 'fff2c8', 7)


def hand(q, g, t):
	"""Knochenhand: fährt aus dem Boden und greift zu. t 0..1 von gestreckt bis zur Faust."""
	bone, joint = 'f0e6c0', 'fffbe4'
	grip = t * 6 / 5
	base = -.66
	for x in (-.07, .08):
		q.tube([(x, 0, base - .1), (x * .8, 0, base + .24)], [.06, .075], bone, 7)
	q.hull([(x, y, base + z) for x, z in ((-.13, .22), (.13, .22), (-.25, .52), (.24, .52), (0, .58)) for y in (-.07, .06)], 'd8c898', .1)
	for i in range(4):
		x = -.21 + i * .14
		long = (.30, .38, .36, .27)[i]
		p = np.array((x, -.02, base + .52))
		out = (i - 1.5) * .09
		pts = [p]
		for k in range(3):
			bend = grip * (k + .55) * .85
			d = np.array((out * (1 - grip * .6), -math.sin(bend) * .9, math.cos(bend)))
			pts.append(pts[-1] + d * long * (1, .8, .62)[k])
		for k in range(3):
			a, b = pts[k], pts[k + 1]
			q.tube([a, a + (b - a) * .5, b], [.058 - k * .008, .036, .05 - k * .008] if k < 2 else [.045, .035, .004], bone, 6)
			q.hull([a + np.array((math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v))) * (.072 - k * .008) for u in np.linspace(0, TAU, 7)[:-1] for v in (-.9, 0, .9)], joint)
	th = [np.array((.22, -.03, base + .34)), np.array((.44 - grip * .1, -.08 - grip * .1, base + .48)), np.array((.50 - grip * .28, -.12 - grip * .26, base + .74 - grip * .08))]
	q.tube([th[0], th[1]], [.06, .045], bone, 6)
	q.tube([th[1], th[2]], [.05, .004], bone, 6)
	r = np.random.default_rng(6)
	for i in range(11):
		a = math.pi * i / 10
		x = math.cos(a) * .44
		q.hull(np.array((x, -.1 - math.sin(a) * .1, base - .06)) + r.uniform(-1, 1, (8, 3)) * (.09, .05, .075), '5a5468', .2)


def hammer(q, g, t):
	"""Himmelshammer: Kopf unten, Blitz auf der Schlagfläche."""
	q.tube([(0, 0, -.16), (0, 0, .82)], .062, WOOD, 8)
	for z in (.2, .5, .78):
		q.tube([(0, 0, z - .04), (0, 0, z + .04)], .09, BRASS, 8)
	q.stone((-.40, -.20, -.62), (.40, .20, -.14), '93a6c4', .07, .0, 0)
	for k in (1, -1):
		q.stone((.36 * k - .08, -.24, -.66), (.36 * k + .08, .24, -.10), '6a7a9c', .05, .0, 0)
		q.hull([(.44 * k, y, z) for y in (-.12, .12) for z in (-.56, -.2)] + [(.56 * k, 0, -.38)], BRASS)
	g.prism([(.06, -.18), (-.12, -.40), (-.01, -.39), (-.08, -.58), (.12, -.34), (.02, -.35)], -.24, -.21, 'ffe45c', .0)


def anvil(q, g, t):
	"""Amboss, frisch aus der Esse: Bahn und Fuß glühen."""
	q.hull([(x, y, z) for x, z in ((-.34, -.42), (.34, -.42), (-.27, -.28), (.27, -.28)) for y in (-.2, .2)], '58607a')
	q.hull([(x, y, z) for x, z in ((-.17, -.30), (.17, -.30), (-.13, -.04), (.13, -.04)) for y in (-.13, .13)], '6c7690')
	q.stone((-.30, -.19, -.08), (.44, .19, .22), '7c88a8', .035, .0, 0)
	q.hull([(-.28, y, z) for y in (-.17, .17) for z in (-.02, .21)] + [(-.70, 0, .19), (-.66, 0, .12)], '6c7690')
	g.box((-.27, -.17, .215), (.41, .17, .245), 'ffb04a', .01, 0)
	g.prism([(-.27, -.35), (.27, -.35), (.29, -.385), (-.29, -.385)], -.215, -.2, 'ff7a30', .0)
	q.hull([(.1 + math.cos(a) * .09, y, .06 + math.sin(a) * .09) for a in np.linspace(0, TAU, 7)[:-1] for y in (-.2, -.23)], BRASS)


def snowball(q, g, t):
	"""Rollender Schneeball mit allem, was unterwegs hängen blieb."""
	a = -t * TAU
	c, s = math.cos(a), math.sin(a)
	spin = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
	r = np.random.default_rng(9)
	n = 46
	ball = np.array([((1 - 2 * (i + .5) / n), math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2) * math.cos(i * 2.399), math.sqrt(1 - (1 - 2 * (i + .5) / n) ** 2) * math.sin(i * 2.399)) for i in range(n)]) * r.uniform(.94, 1.05, (n, 1))
	q.hull(ball @ spin.T * .5, 'e4f4ff', .05)
	for i in range(9):
		d = ball[i * 5 % n]
		if (spin @ d)[1] > .5:
			continue
		q.hull((d * .5 + r.uniform(-1, 1, (8, 3)) * .11) @ spin.T, ('ffffff', 'a8d0f0', 'c8e6ff')[i % 3], .05)
	for d, long in (((.7, -.55, .45), .36), ((-.6, -.6, -.5), .30), ((-.2, -.5, .85), .26)):
		d = np.array(d) / np.linalg.norm(d)
		q.tube([spin @ (d * .42), spin @ (d * (.5 + long * .6)), spin @ (d * (.5 + long) + (.05, 0, .06))], [.035, .028, .01], '7a4a30', 6)


def bread(q, g, t):
	q.hull([(x, y, z) for x, z in ((-.32, -.06), (-.26, .12), (-.12, .20), (.12, .20), (.26, .12), (.32, -.06), (.2, -.12), (-.2, -.12)) for y in (-.12, .12)] + [(x, -.2, .02) for x in (-.22, 0, .22)], 'd08038', .06)
	for i in range(3):
		x = -.16 + i * .15
		q.hull([(x + a, y, z) for a, y, z in ((-.05, -.13, .205), (.0, -.14, .215), (.07, -.215, .02), (.02, -.215, .01), (.03, -.2, .12))], 'ffe0a0')


def silver(q, g, t):
	"""Die Silberlanze, von Elias geworfen."""
	q.tube([(-1.0, 0, 0), (.3, 0, 0)], .045, WOOD, 7)
	for x in (-.96, -.5, .06, .28):
		q.tube([(x - .035, 0, 0), (x + .035, 0, 0)], .075, BRASS, 8)
	ridge(q, [(.30, 0), (.44, .17), (.66, .13), (1.08, 0), (1.08, 0), (.66, -.13), (.44, -.17), (.30, 0)], 0, 'ffffff', '7cc4cc')
	q.hull([(-.05, .0, .04), (-.40, 0, .04), (-.62, -.05, .20), (-.5, .03, .13), (-.36, -.05, .24)], 'c83038')
	g.prism([(.5, 0), (.6, .035), (.78, 0), (.6, -.035)], -.075, -.06, 'd8fff8', .0)


def door(q, g, t):
	"""Geistertür des Doms: zwei Flügel mit Spitzbogen. t dreht sie um eine halbe Runde."""
	with q.push((0, 0, 0), yaw=-t * 180):
		with g.push((0, 0, 0), yaw=-t * 180):
			for k in (1, -1):
				top = [(.0, 1.44), (.22, 1.36), (.48, 1.16), (.70, .84)]
				q.prism([(.02 * k, 0), (.72 * k, 0)] + [(x * k + .02 * k * (x == 0), z) for x, z in top[::-1]], -.045, .045, '5cc0b8', .05)
				for x in (.2, .38, .56):
					q.prism([((x - .012) * k, .05), ((x + .012) * k, .05), ((x + .012) * k, 1.0), ((x - .012) * k, 1.0)], -.06, .06, '2c6a74')
				for z in (.28, .78):
					q.prism([(.06 * k, z - .045), (.70 * k, z - .06), (.70 * k, z + .06), (.06 * k, z + .045)], -.075, .075, 'b8fff0')
				q.ring((.13 * k, -.09, .56), .06, .016, BRASS, 'y', 12)
				q.ring((.13 * k, .09, .56), .06, .016, BRASS, 'y', 12)
				q.tube([(.76 * k, 0, 0), (.76 * k, 0, .86), (.5 * k, 0, 1.24), (.02 * k, 0, 1.54)], .06, '8adcd4', 7)
			for y in (-.075, .075):
				g.prism([(math.cos(a) * .13, 1.06 + math.sin(a) * .13) for a in np.linspace(0, TAU, 9)[:-1]], y - .012, y + .012, 'eafffb', .0)


# Name -> (Funktion, liegt in der Bildebene, Richtungen, Bewegungsbilder, halbe Bildbreite, Lichtfarbe)
LIST = {
	'spear': (spear, True, 16, 1, 1.2, '53efd8'),
	'blade': (blade, True, 16, 1, 1.05, '53efd8'),
	'icicle': (icicle, True, 16, 1, .95, '5cb8ff'),
	'glass': (glass, True, 16, 1, .82, 'ffffff'),
	'eshot': (eshot, True, 16, 1, .85, 'ff3048'),
	'fireball': (fireball, True, 16, 1, .6, 'ff6a20'),
	'shot': (shot, True, 16, 1, .6, 'ffffff'),
	'axe': (axe, True, 16, 1, .85, 'ffd048'),
	'snake': (snake, True, 8, 4, 1.1, '9cf050'),
	'crow': (crow, True, 1, 8, 1.0, 'b070ff'),
	'lance': (lance, True, 1, 1, 1.65, 'ffc452'),
	'keg': (keg, False, 1, 1, .75, 'ff7a30'),
	'mine': (mine, False, 1, 1, .75, 'ff5030'),
	'rod': (rod, False, 1, 1, 1.0, 'ffe060'),
	'wheel': (wheel, True, 1, 4, .82, 'ff8a34'),
	'stone': (stone, True, 1, 1, .62, 'ff6a20'),
	'lid': (lid, False, 1, 16, .72, 'ffb860'),
	'feather': (feather, True, 16, 1, .85, 'b070ff'),
	'ghost': (ghost, True, 1, 6, 1.08, 'ce92ff'),
	'phoenix': (phoenix, True, 1, 8, 1.3, 'ff8a24'),
	'wolf': (wolf, True, 1, 8, 1.15, 'b1ed65'),
	'floe': (floe, True, 1, 1, .64, '98dfff'),
	'shards': (shards, False, 1, 3, .44, '98dfff'),
	'statue': (statue, False, 1, 1, .82, '98dfff'),
	'serpent': (serpent, True, 1, 4, 1.35, 'b1ed65'),
	'paw': (paw, True, 1, 1, .95, 'b1ed65'),
	'hand': (hand, True, 1, 6, .98, 'b1ed65'),
	'hammer': (hammer, True, 1, 1, .95, 'ffdb68'),
	'anvil': (anvil, True, 1, 1, .84, 'ff8244'),
	'snowball': (snowball, True, 1, 12, .88, '98dfff'),
	'bread': (bread, True, 1, 1, .45, 'ffb860'),
	'silver': (silver, True, 16, 1, 1.2, '83dfde'),
	'door': (door, False, 1, 8, 1.1, '7ff3e4'),
}
