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
	'snake': (snake, True, 16, 4, 1.1, '9cf050'),
	'crow': (crow, True, 1, 8, 1.0, 'b070ff'),
	'lance': (lance, True, 1, 1, 1.65, 'ffc452'),
	'keg': (keg, False, 1, 1, .75, 'ff7a30'),
	'mine': (mine, False, 1, 1, .75, 'ff5030'),
	'rod': (rod, False, 1, 1, 1.0, 'ffe060'),
}
