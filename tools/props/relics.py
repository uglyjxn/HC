"""Relikt-Symbole in assets/relics, aus derselben Schmiede wie Gegner und Requisiten.

python tools/props/relics.py [name ...]     z. B. watch heart, ohne Namen alle

Bildraum: x = rechts, y = oben, z = zum Betrachter, das Bild fasst rund 17 × 17 und wird
selbst mittig ausgerichtet, zu Großes wird verkleinert.
"""
import sys
from multiprocessing import Pool

from build import ROOT, save  # noqa: I001  zuerst, tools/bestiary hat auch ein build.py
import kit
import tusche  # noqa: F401  Symbole im Tuschestil der Räume
from kit import *

SCALE, HALF, LIFT = 5.0, 44, 12.0
# Matte Metalle: Symbole sollen kantig wirken, nicht glänzen.
kit.MATS.update({
	'coin': ('2a1210 6e3a14 b0701f dea03a f8d478 fff0b8', .5, .55, .8, .25, 0),
	'silver': ('14162a 3a4260 6a7694 9eabc0 d2dce4 f4f8f8', .5, .55, .7, .25, 0),
	'lead': ('10122a 2c3350 4c5878 74829c a2b0c0 d4dee4', .8, .4, 1.0, .1, 0),
	'jet': ('080712 15132a 27243f 403c5e 7a7698 c4c2dc', .6, .8, .3, .5, 0),
	'leather': ('1c0a14 4a2018 80401f b0682f d89a54 f4cc90', .5, .45, 1.2, 0, 0),
	'hide': ('14101c 382028 5c3228 844c34 ac7248 d0a070', .5, .45, 1.2, 0, 0),
	'blind': ('1c3048 3c5c78 6488a0 90b0bc bcd4d4 e8f4f0', .7, .3, 1.8, 0, 0),
	'ink': ('0a0814 14101e 1c1828 262032 30283c 3a3048', 0, 1, 0, 0, 0),
})


def polar(r, a, z=0.0, c=(0, 0)):
	"""a in Grad, 0 = rechts, 90 = oben."""
	return V(c[0] + math.cos(math.radians(a)) * r, c[1] + math.sin(math.radians(a)) * r, z)


def cracks(p, mat, c, o, reach, z, angles, at=V, w=.15):
	"""Gerade Sprünge vom Einschlag o bis zum Rand des runden Glases um c, dazu kurze Querrisse."""
	ends = []
	for a in angles:
		d = polar(1, a)
		m = (o[0] - c[0]) * d[0] + (o[1] - c[1]) * d[1]
		l = -m + math.sqrt(m * m + reach ** 2 - (o[0] - c[0]) ** 2 - (o[1] - c[1]) ** 2)
		k = polar(l * .5, a + p.u(-9, 9), z, o)
		ends.append(k)
		p.each(mat, [tube([at(o[0], o[1], z), at(*k), at(*polar(l, a, z, o))], [w * 1.5, w, w * .6])], .05)
	for i in range(0, len(ends) - 1, 2):
		p.each(mat, [tube([at(*ends[i]), at(*ends[i + 1])], w * .7)], .05)


def links(p, pts, mat, r=.62, t=.22):
	"""Kette: abwechselnd flache und hochkant stehende Glieder."""
	pts = [V(q) for q in pts]
	for i, (a, b) in enumerate(zip(pts, pts[1:])):
		d = unit(b - a)
		side = unit(np.cross(d, (0, 0, 1)))
		n = V(0, 0, 1) if i % 2 == 0 else unit(side + V(0, 0, .25))
		p.each(mat, [ring((a + b) / 2, n, r, t)], .08)


def ducat():
	"""Goldmünze mit Totenkopf und glühenden Augen, dahinter zwei weitere."""
	p = Prop(1, rim='b05a3a')
	for x, y, z, r in ((-4.0, -3.9, -2.6, 3.6), (4.6, -4.3, -1.8, 3.3)):
		p.each('coin', [cyl((x, y, z - .5), (x, y, z + .3), r, r, .12, 18)], .12)
		p.fuse('coin', [ring((x, y, z + .35), (0, 0, 1), r - .5, .3)], 0, .1)
	p.fuse('coin', [cyl((0, .9, -.8), (0, .9, .4), 6.9, 6.9, .15, 22)], 0, .13)
	p.fuse('coin', [ring((0, .9, .5), (0, 0, 1), 6.3, .55, .8)], 0, .11)
	p.each('coin', [ball(polar(5.0, a, .5, (0, .9)), .34) for a in range(0, 360, 24)], .09)
	# Schädelrelief
	p.fuse('coin', [ball((0, 2.0, .5), (3.1, 2.75, 1.7)), box((0, -.9, .6), (1.75, 1.3, 1.0), bevel=.4),
		ball((-1.35, 1.35, 2.0), (1.02, .95, 1.3)).cut(), ball((1.35, 1.35, 2.0), (1.02, .95, 1.3)).cut(),
		spike((0, -.4, 1.7), (0, .85, 1.9), .55).cut()] + [box((x, -1.7, 1.6), (.13, .75, .5), bevel=.02).cut() for x in (-.9, 0, .9)], .5, .09)
	p.each('ink', [ball((s * 1.35, 1.35, .9), (.95, .88, .4)) for s in (-1, 1)], .09)
	p.each('ember', [ball((s * 1.3, 1.3, 1.3), .46) for s in (-1, 1)], .07)
	# Riss durch den Rand
	p.each('ink', [tube([(4.0, 6.6, 1.2), (3.3, 5.2, 1.2), (3.8, 4.3, 1.2), (2.6, 3.4, 1.7)], [.34, .26, .2, .05])], .07)
	return p


def glove(p, s, x, y, z, mat, cuff, tilt):
	"""Aufrechter Handschuh, s = Seite des Daumens."""
	c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
	w = lambda a, b, d=0.0: (x + a * c - b * n, y + a * n + b * c, z + d)
	p.fuse(mat, [tube([w(0, -1.2), w(0, 1.2)], [1.9, 2.25], ((0, 0, 1), .6)), tube([w(s * 1.3, -.8, .3), w(s * 3.0, .7, .7), w(s * 3.5, 2.3, .7)], [1.0, .85, .72])], .7, .11)
	for i, (l, a) in enumerate(((4.2, 6), (5.1, 2), (4.8, -3), (3.7, -9))):
		q = s * (1.75 - i * 1.17)
		e = math.sin(math.radians(a)) * s
		p.each(mat, [tube([w(q, 1.4, .1), w(q + e * l * .5, 1.4 + l * .55, .35), w(q + e * l, 1.4 + l, .1)], [.74, .7, .6])], .1)
	p.each('coin', [ball(w(s * (1.6 - i * 1.1), 1.7, 1.25), .32) for i in range(4)], .08)
	# Stulpe
	p.fuse(cuff, [cyl(w(0, -5.8), w(0, -1.9), 3.3, 2.0, .15, 10, .6)], 0, .12)
	p.each('cream', [cyl(w(0, -6.3), w(0, -5.5), 3.5, 3.4, .15, 10, .62)], .12)
	p.each(mat, [cyl(w(0, -2.6), w(0, -1.5), 2.3, 2.15, .1, 10, .66)], .1)
	b = [w(-.8, -2.6, 1.75), w(.8, -2.6, 1.75), w(.8, -1.5, 1.65), w(-.8, -1.5, 1.65)]
	p.fuse('coin', [tube(b + b[:1], .2)], 0, .07)


def gloves():
	"""Zwei Lederhandschuhe mit Stulpe, Schnalle und Goldnieten."""
	p = Prop(2)
	glove(p, 1, -2.8, .3, -2.6, 'hide', 'hide', 13)
	glove(p, -1, 2.6, -.6, 1.0, 'leather', 'leather', -9)
	return p


def heart():
	"""Herz aus Blei, vernietet, angekettet und von innen glühend gesprungen."""
	p = Prop(3)
	lobe = lambda q: tube([(q * 3.0, 2.9, 0), (q * 2.7, .9, 0), (q * 1.5, -2.6, 0), (0, -6.6, 0)], [3.35, 3.3, 2.3, .35], ((0, 0, 1), .72))
	p.fuse('lead', [lobe(-1), lobe(1), ball((0, .4, 0), (2.6, 2.6, 2.3)), spike((0, 7.6, 1.2), (0, 3.6, 1.2), 1.1).cut()], .7, .13)
	# Adernstümpfe
	p.each('lead', [cyl((-2.6, 4.8, -.6), (-3.1, 7.6, -.6), 1.1, 1.2, .1, 8), cyl((2.6, 4.8, -.8), (3.5, 7.2, -.8), .9, 1.0, .1, 8)], .1)
	p.each('ink', [ball((-3.1, 7.55, -.2), (.75, .35, .7)), ball((3.55, 7.15, -.4), (.6, .3, .6))], .08)
	# Riss
	crack = [(.1, 3.7, 1.9), (-.6, 2.7, 2.3), (.9, 1.6, 2.6), (-.2, .3, 2.75), (.6, -.9, 2.6), (.1, -2.2, 2.2)]
	p.each('ink', [tube([V(q) + V(0, 0, -.1) for q in crack], [.3, .6, .62, .62, .5, .1])], .09)
	p.each('ember', [tube([V(q) + V(0, 0, .25) for q in crack], [.08, .3, .34, .34, .26, .05])], .07)
	# Kette quer darüber
	arc = []
	for i in range(13):
		t = i / 12
		x = -5.9 + 11.2 * t
		arc.append((x, 1.9 - 5.4 * t + 1.0 * math.sin(t * math.pi) * -1, 3.4 * math.sqrt(max(0, 1 - (x / 6.6) ** 2)) - .1))
	links(p, arc, 'silver', .78, .27)
	p.each('silver', [ball(q, .42) for q in ((-4.9, 3.4, 1.9), (4.9, 3.4, 1.9), (-2.7, -2.6, 1.7), (3.0, 4.9, 1.9), (-3.0, 4.9, 1.9))], .08)
	return p


def mirror():
	"""Handspiegel aus Silber, das Glas blind und gesprungen."""
	p = Prop(4)
	T = euler(0, 0, -32)
	at = lambda x, y, z=0.0: T @ V(x, y + .0, z)
	c = (0, 2.4)
	p.fuse('silver', [cyl(at(c[0], c[1], -.8), at(c[0], c[1], .1), 5.0, 5.0, .15, 20)], 0, .13)
	p.fuse('silver', [ring(at(*c, .3), (0, 0, 1), 4.6, .62)], 0, .11)
	p.each('silver', [ball(at(*polar(5.35, a, .1, c)), .62 if a % 90 == 0 else .42) for a in range(0, 360, 30) if a != 270], .09)
	p.each('blind', [cyl(at(*c, 0), at(*c, .35), 4.15, 4.15, .05, 24)], .11)
	# Krone, Hals, Griff
	p.fuse('silver', [spike(at(0, 7.1), at(0, 9.0), .7), spike(at(-.5, 7.2), at(-2.0, 8.2), .5), spike(at(.5, 7.2), at(2.0, 8.2), .5)], .2, .09)
	p.fuse('silver', [tube([at(0, -2.6), at(0, -3.8), at(0, -5.2), at(0, -7.4), at(0, -8.4)], [1.25, .65, .95, .72, .9], ((0, 0, 1), .75))], .2, .1)
	p.each('silver', [ball(at(0, -8.9), .85), cyl(at(0, -4.0), at(0, -3.5), 1.05)], .09)
	p.each('violet', [ball(at(0, -2.75, .8), .62)], .08)
	# Sprünge im Glas
	o = V(1.1, 3.4)
	cracks(p, 'ink', c, o, 4.0, .42, (15, 75, 140, 195, 250, 310), at)
	# fehlende Scherbe
	p.each('ink', [cyl(at(o[0], o[1], .3), at(o[0], o[1], .5), .75, .75, .03, 5)], .07)
	return p


def rosary():
	"""Schwarze Perlen in einer Schlinge, daran ein silbernes Kreuz."""
	p = Prop(5, rim='7a6ad8')
	n = 19
	for i in range(n):
		a = -90 + 360 * (i + .5) / n
		q = V(math.cos(math.radians(a)) * 5.7, 3.4 + math.sin(math.radians(a)) * 4.2, .5 * math.sin(math.radians(a * 2)))
		big = i % 5 == 2
		p.each('coin' if big else 'jet', [ball(q, .92 if big else .86)], .09)
	p.each('coin', [ball((0, -1.2, .8), (1.15, 1.0, .7))], .09)
	c = V(0, -4.2, .9)
	arm = lambda a, b, w: box((V(a) + V(b)) / 2, np.maximum(np.abs(V(b) - V(a)) / 2, (w, w, .42)), bevel=.14)
	p.fuse('silver', [arm(c + V(0, -3.2, 0), c + V(0, 2.1, 0), .68), arm(c + V(-2.4, .5, 0), c + V(2.4, .5, 0), .68)]
		+ [ball(c + V(*q), .95) for q in ((0, -3.2, 0), (-2.4, .5, 0), (2.4, .5, 0))], .25, .09)
	p.each('red', [ball(c + V(0, .5, .55), .62)], .08)
	return p


def vial():
	"""Bauchige Phiole mit giftgrünem Sud, Korken und Totenkopfsiegel."""
	p = Prop(6, rim='58b06a')
	kit.MATS['brew'] = ('0c4a30 1c8a44 46c850 90ee6a d4fca0 ffffff', .5, .7, 1.2, 0, .42)
	T = euler(0, 0, -14)
	at = lambda x, y, z=0.0: T @ V(x, y, z)
	p.fuse('brew', [ball(at(0, -2.2), (5.2, 5.0, 4.4)), cyl(at(0, 1.5), at(0, 3.0), 1.6)], .9, .13)
	p.fuse('blind', [cyl(at(0, 2.7), at(0, 5.4), 1.55, 1.5, .1), cyl(at(0, 5.0), at(0, 5.7), 2.05, 2.05, .15)], .1, .1)
	p.each('plank', [cyl(at(0, 5.6), at(0, 7.6), 1.25, 1.55, .15, 9)], .1)
	p.each('coin', [ring(at(0, 2.7), T @ V(0, 1, 0), 1.75, .36)], .1)
	# Siegel mit Totenkopf
	p.fuse('coin', [cyl(at(0, -2.2, 4.2), at(0, -2.2, 5.0), 2.5, 2.4, .12, 8)], 0, .1)
	p.fuse('bone', [ball(at(0, -1.8, 5.1), (1.45, 1.3, .7)), box(at(0, -3.1, 5.1), (.8, .65, .5), (0, 0, -14), .2), ball(at(-.6, -2.0, 5.8), (.42, .42, .5)).cut(), ball(at(.6, -2.0, 5.8), (.42, .42, .5)).cut()], .2, .07)
	p.each('ink', [ball(at(s * .6, -2.0, 5.45), (.4, .4, .18)) for s in (-1, 1)], .06)
	# Blasen
	p.each('ghost', [ball(at(x, y, z), r) for x, y, z, r in ((-3.0, .3, 3.0, .42), (2.8, .6, 2.9, .34), (-2.1, 1.3, 2.6, .28))], .07)
	return p


def watch():
	"""Taschenuhr kurz vor zwölf, das Glas gesprungen, ein Stück des Gehäuses fehlt."""
	p = Prop(7)
	c = (0, -1.5)
	p.fuse('coin', [cyl((*c, -1.1), (*c, .2), 6.5, 6.5, .3, 28)], 0, .13)
	p.fuse('coin', [ring((*c, .3), (0, 0, 1), 6.0, .7)], 0, .11)
	p.each('cream', [cyl((*c, 0), (*c, .45), 5.35, 5.35, .05, 32)], .12)
	for h in range(12):
		a = h * 30
		k = h % 3 == 0
		p.each('ink', [tube([polar(4.0 if k else 4.4, a, .5, c), polar(4.95, a, .5, c)], .3 if k else .17)], .07)
	p.each('ink', [spike(polar(-.9, 98, .75, c), polar(4.2, 98, .75, c), .42, flat=((0, 0, 1), .5)), spike(polar(-.7, 128, .7, c), polar(3.0, 128, .7, c), .52, flat=((0, 0, 1), .5))], .07)
	p.each('coin', [ball((*c, .9), .6)], .08)
	# Aufzug, Bügel, Kette
	p.each('coin', [cyl((0, 4.6, -.4), (0, 5.5, -.4), .8, .8, .1), cyl((0, 5.4, -.4), (0, 6.4, -.4), 1.15, 1.15, .15, 8), ring((0, 7.0, -.4), (0, 0, 1), 1.35, .3)], .09)
	links(p, [(1.2, 7.4, 0), (2.4, 7.6, 0), (3.6, 7.4, 0), (4.7, 6.9, 0), (5.7, 6.1, 0), (6.6, 5.1, 0), (7.2, 3.9, 0)], 'coin', .72, .24)
	# Sprung
	o = V(2.2, -3.3)
	cracks(p, 'ink', c, o, 5.2, .55, (20, 75, 130, 185, 245, 310), w=.12)
	p.each('ink', [cyl((*o, .4), (*o, .65), .7, .7, .03, 5)], .07)
	return p


def whistle():
	"""Pfeife aus einem Knochen an roter Schnur, mit Reißzahn."""
	p = Prop(8)
	T = euler(0, 0, 38)
	at = lambda x, y, z=0.0: T @ V(x, y + .8, z)
	p.fuse('red', [tube([at(5.4 * math.cos(t), -6.6 * math.sin(t), -1) for t in np.linspace(0, math.pi, 24)], .42)], 0, .1)
	p.fuse('bone', [tube([at(-6.0, 0), at(-3, .15), at(2, .15), at(5.4, 0)], [1.7, 1.35, 1.35, 1.6]), ball(at(6.6, 1.15), 1.6), ball(at(6.6, -1.15), 1.6),
		box(at(-3.6, 1.5, .9), (.95, .8, 1.2), (0, 0, 38), .05).cut()] + [ball(at(x, .15, 1.5), (.55, .55, .8)).cut() for x in (-.8, 1.2, 3.2)], .5, .11)
	p.each('ink', [ball(at(x, .15, .85), (.56, .56, .3)) for x in (-.8, 1.2, 3.2)] + [box(at(-3.6, 1.0, .35), (.85, .5, .7), (0, 0, 38), .05)], .08)
	p.each('coin', [cyl(at(-6.9, 0), at(-5.7, 0), 1.95, 1.9, .12, 12), cyl(at(4.0, 0), at(4.7, 0), 1.75, 1.75, .1, 12)], .1)
	# Zahn an der Schnur
	q = V(3.4, -4.6, .4)
	p.each('bone', [spike(q, q + V(1.6, -3.9, 0), 1.05, (.6, .1, 0))], .09)
	p.each('coin', [cyl(q + V(-.2, .5, 0), q + V(.35, -.6, 0), 1.0, 1.1, .1, 9)], .09)
	return p


def stand(p, make, tilt=20, turn=0, at=(0, 0, 0), k=1.0):
	"""Aufrechte Bauteile aus kit.py (z = oben) in den Bildraum stellen, tilt = Blick von oben."""
	first = len(p.fig.parts)
	make()
	R = euler(0, 0, turn) @ euler(tilt - 90)
	for part in p.fig.parts[first:]:
		part['v'] = part['v'] @ R.T * k + V(at)


def plate(poly, z0, z1):
	"""Scheibe mit eckigem, konvexem Umriss (gegen den Uhrzeigersinn)."""
	pts = [V(*q) for q in poly]
	edges = [(a, unit(V((b - a)[1], -(b - a)[0]))) for a, b in zip(pts, pts[1:] + pts[:1])]

	def fn(P):
		d = np.maximum(z0 - P[:, 2], P[:, 2] - z1)
		for a, n in edges:
			d = np.maximum(d, (P[:, :2] - a) @ n)
		return d
	A = np.array(pts)
	return Prim(fn, (*A.min(0), z0), (*A.max(0), z1))


def candle_stub():
	"""Tropfender Kerzenstummel auf einem Messingteller mit Griff."""
	p = Prop(11)

	def body():
		p.fuse('coin', [cyl((0, 0, 0), (0, 0, .8), 4.6, 6.2, .15, 20), cyl((0, 0, .45), (0, 0, 2), 4.9, 5.6).cut()], 0, .13)
		p.fuse('coin', [ring((0, 0, .95), (0, 0, 1), 6.1, .38)], 0, .1)
		p.each('coin', [cyl((0, 0, .4), (0, 0, 2.1), 3.0, 2.9, .15, 14)], .12)
		p.fuse('coin', [ring((7.4, -.8, 1.3), (.2, 1, 0), 1.7, .42)], 0, .1)
		w = [cyl((0, 0, 1.6), (0, 0, 6.6), 2.45, 2.35, .3), cyl((0, 0, 6.2), (0, 0, 8), 1.6, 1.9).cut()]
		for a, l, r in ((-150, 3.6, .6), (-112, 2.2, .7), (-75, 4.3, .62), (-35, 2.7, .66), (10, 3.4, .6)):
			x, y = math.cos(math.radians(a)) * 2.35, math.sin(math.radians(a)) * 2.35
			w += [tube([(x, y, 6.5), (x * 1.06, y * 1.06, 6.5 - l)], [r * .75, r])]
		p.fuse('wax', w, .35, .11)
		p.each('ink', [tube([(0, 0, 6), (.1, 0, 7.4)], .22)], .07)
		p.flame(0, 0, 6.7, 2.3)
	stand(p, body, 22)
	return p


def chest_lock():
	"""Schweres Vorhängeschloss mit Münzschlitz, darin ein Goldstück."""
	p = Prop(12)
	p.fuse('silver', [tube([(-3.4, 1.0, -.3), (-3.4, 4.2, -.3)] + [(math.cos(t) * 3.4, 4.2 + math.sin(t) * 3.4, -.3) for t in np.linspace(math.pi, 0, 14)] + [(3.4, 1.0, -.3)], 1.0)], 0, .11)
	p.fuse('lead', [plate([(-5.6, 1.9), (-5.9, -3.2), (-3.4, -6.6), (0, -7.6), (3.4, -6.6), (5.9, -3.2), (5.6, 1.9)], -1.5, 1.2)], 0, .12)
	p.each('coin', [box((0, 1.7, 0), (6.0, .8, 1.75), bevel=.2)], .12)
	p.fuse('coin', [plate([(-3.0, -.2), (-3.2, -2.8), (0, -5.9), (3.2, -2.8), (3.0, -.2)], 1.0, 1.7)], 0, .1)
	p.fuse('ink', [cyl((0, -2.0, 1.6), (0, -2.0, 1.95), .95), plate([(-.45, -2.2), (-.8, -4.2), (.8, -4.2), (.45, -2.2)], 1.6, 1.95)], 0, .07)
	p.each('coin', [ball(q, .48) for q in ((-4.6, -.2, 1.2), (4.6, -.2, 1.2), (-4.4, -3.7, 1.2), (4.4, -3.7, 1.2), (0, -6.6, 1.2))], .08)
	# Münze im Schlitz
	p.each('ink', [box((0, 2.55, .3), (2.5, .16, .8), bevel=.03)], .07)
	p.each('coin', [cyl((0, 3.3, -.1), (0, 3.3, .6), 1.95, 1.95, .1, 16)], .09)
	return p


def clock_hand():
	"""Gotischer Uhrzeiger, an der Nabe abgebrochen, die Spitze glüht nach."""
	p = Prop(13, rim='3fae9a')
	T = euler(0, 0, -36)
	at = lambda x, y, z=0.0: T @ V(x, y, z)
	n = (0, 0, 1)
	p.fuse('coin', [ring(at(0, -5.6), n, 1.9, .72, .8), tube([at(0, -3.6), at(0, 1.2)], [.95, .62], (n, .7)), ring(at(0, 2.8), n, 1.55, .5, .8), tube([at(0, 4.2), at(0, 5.6)], [.6, .7], (n, .7)),
		spike(at(-.9, -7.2), at(-2.4, -9.3), .7), spike(at(.9, -7.2), at(2.4, -9.3), .7)], .3, .1)
	# Blattspitze mit Seitenranken
	p.fuse('coin', [tube([at(0, 4.8), at(0, 6.6), at(0, 10.2)], [.5, 1.5, .05], (n, .5))] + [spike(at(s * .3, 4.9), at(s * 2.7, 6.3), .55, at(s * .5, -.5)) for s in (-1, 1)] + [spike(at(s * .5, -1.2), at(s * 2.6, .4), .5, at(s * .5, -.4)) for s in (-1, 1)], .25, .1)
	p.each('ghost', [tube([at(0, 6.0, .75), at(0, 8.6, .45)], [.42, .05])], .07)
	p.each('ghost', [ball(at(0, 2.8), .72)], .08)
	p.each('silver', [cyl(at(0, -5.6, -.5), at(0, -5.6, .6), 1.25, 1.1, .1, 6)], .09)
	p.each('ink', [cyl(at(0, -5.6, .5), at(0, -5.6, .75), .45)], .07)
	return p


def lantern():
	"""Handlaterne des Nachtwächters."""
	p = Prop(14)
	p.shrink = .9  # Platz für den Lichtschein
	stand(p, lambda: p.lantern(0, 0, 0, 2.75, 'lamp', 'coin'), 14, 0, (0, -7.5, 0))
	p.fuse('silver', [tube([(math.cos(t) * 4.5, .9 + math.sin(t) * 7.6, 0) for t in np.linspace(0, math.pi, 24)], .36)], 0, .1)
	p.each('plank', [tube([(-1.5, 8.2, 0), (0, 8.5, 0), (1.5, 8.2, 0)], .72)], .1)
	return p


def rose_shard():
	"""Splitter der Fensterrose: Buntglas in Bleiruten, daneben zwei Bruchstücke."""
	p = Prop(15, rim='8a7ae0')
	kit.MATS.update({
		'glassred': ('4a0a24 98142e d42c3c f0584c ff9478 ffd8c0', .55, .35, .8, .3, .22),
		'glassblue': ('0c2460 1a489c 2c78cc 54acec 9cdcfc e4f8ff', .55, .35, .8, .3, .22),
		'glassgold': ('6a3008 b86414 eca02c ffcc58 ffe89c fff8dc', .55, .35, .8, .3, .22),
	})
	o = (-.4, -8.4)
	at = lambda r, a: tuple(polar(r, a, 0, o)[:2])
	angles = (56, 74, 90, 106, 124)
	# innere Bahn, äußere Bahn mit gebrochenem Rand
	for i, (m, n, left, right) in enumerate((('glassgold', 'glassblue', 13.2, 10.8), ('glassred', 'violet', 14.4, 16.6), ('glassgold', 'glassred', 16.6, 13.4), ('glassred', 'glassblue', 11.0, 14.2))):
		q, w = angles[i], angles[i + 1]
		p.each(m, [plate([at(2.2, q), at(7.6, q), at(7.6, w), at(2.2, w)], -.35, .35)], .1)
		p.each(n, [plate([at(7.6, q), at(right, q + .5), at(left, w - .5), at(7.6, w)], -.35, .35)], .1)
	arc = lambda r: tube([(*at(r, a), .15) for a in np.linspace(56, 124, 12)], .42)
	p.fuse('lead', [arc(7.6)] + [tube([(*at(2, a), .15), (*at(r, a), .15)], .4) for a, r in zip(angles, (11.0, 14.6, 17.0, 11.8, 14.4))], 0, .09)
	p.fuse('coin', [tube([(*at(2.2, a), .2) for a in np.linspace(50, 130, 8)], .75)] + [ball((*at(7.6, a), .3), .72) for a in angles[1:4]], .1, .09)
	p.each('glassblue', [plate([(4.6, -5.2), (4.0, -7.8), (6.6, -6.4)], -.3, .3)], .08)
	p.each('glassred', [plate([(-6.6, -3.6), (-5.4, -6.4), (-4.2, -4.2)], -.3, .3)], .08)
	return p


def sampler():
	"""Offenes Holzkästchen mit drei Fläschchen."""
	p = Prop(16)
	p.each('plank', [box((0, 2.6, -2.2), (7.3, 5.0, .5), bevel=.2)], .13)
	p.fuse('coin', [box((0, 2.6, -1.9), (6.9, 4.6, .5), bevel=.1), box((0, 2.6, -1.4), (6.3, 4.0, .6), bevel=.05).cut()], 0, .11)
	p.each('violet', [box((0, 2.6, -1.75), (6.3, 4.0, .3), bevel=.05)], .12)
	for x, m, h in ((-4.4, 'apple', 0), (0, 'green', .9), (4.4, 'orange', 0)):
		p.fuse(m, [cyl((x, -4.4, .4), (x, .6 + h, .4), 1.75, 1.75, .3, 8), ball((x, .8 + h, .4), 1.6)], .3, .11)
		p.fuse('blind', [cyl((x, 1.6 + h, .4), (x, 3.3 + h, .4), .8), cyl((x, 3.0 + h, .4), (x, 3.6 + h, .4), 1.15)], .1, .08)
		p.each('wood', [cyl((x, 3.5 + h, .4), (x, 4.9 + h, .4), .7, .9, .1, 8)], .08)
		p.each('cream', [box((x, -.9 + h * .5, 2.0), (1.15, .95, .25), bevel=.08)], .08)
	p.each('ink', [box((x, -.9 + h * .5 + d, 2.28), (.7, .12, .06), bevel=.02) for x, h in ((-4.4, 0), (0, .9), (4.4, 0)) for d in (.35, -.25)], .05)
	p.each('wood', [box((0, -4.7, .6), (7.7, 2.5, 2.6), bevel=.25)], .14)
	p.each('coin', [box((s * 7.0, -4.7, .6), (.95, 2.65, 2.75), bevel=.15) for s in (-1, 1)] + [box((0, -3.4, 3.2), (1.3, 1.4, .3), bevel=.12)], .11)
	p.each('ink', [ball((0, -3.5, 3.5), (.35, .6, .2))], .06)
	return p


def sealed_letter():
	"""Vergilbter Brief mit rotem Siegel und Schnur."""
	p = Prop(17)
	T = euler(0, 0, 10)
	at = lambda x, y, z=0.0: T @ V(x, y, z)
	xy = lambda *q: [tuple(at(*a)[:2]) for a in q]
	p.each('cream', [box((0, 0, 0), (7.6, 5.4, .35), (0, 0, 10), .1)], .12)
	p.each('awncream', [plate(xy((-7.3, -5.1), (7.3, -5.1), (0, .9)), .2, .5)], .11)
	p.each('cream', [plate(xy((7.4, 5.2), (-7.4, 5.2), (0, -1.6)), .5, .85)], .11)
	p.fuse('red', [tube([at(-7.7, -.6, .95), at(7.7, -.6, .95)], .3), tube([at(-.0, 5.5, .95), at(0, -5.5, .95)], .3)], 0, .09)
	s = at(0, -.6)
	p.fuse('red', [ball((*polar(1.9, a, 1.1, s),), (1.15 + .3 * (i % 2), 1.2, .6)) for i, a in enumerate(range(0, 360, 45))] + [cyl((s[0], s[1], .7), (s[0], s[1], 1.6), 2.4), cyl((s[0], s[1], 1.45), (s[0], s[1], 2.2), 1.75).cut()], .3, .1)
	# Auge im Siegel
	p.fuse('red', [ring((s[0], s[1], 1.45), (0, 0, 1), .8, .24)] + [spike(polar(.9, a + 10, 1.45, s), polar(1.75, a + 10, 1.45, s), .26) for a in range(0, 360, 90)], .05, .07)
	p.each('red', [tube([at(.6, -2.6, 1.1), at(1.6, -5.0, 1.1), at(1.3, -7.6, .9)], [.35, .5, .6], ((0, 0, 1), .4)), tube([at(-.6, -2.6, 1.1), at(-1.4, -4.8, 1.1), at(-2.2, -7.0, .9)], [.35, .5, .6], ((0, 0, 1), .4))], .09)
	return p


def sexton_skull():
	"""Schädel mit Geisterlicht in den Augen und dem Kirchenschlüssel zwischen den Zähnen."""
	p = Prop(18, rim='3fae9a')
	p.fuse('bone', [ball((0, 2.4, 0), (5.7, 5.2, 4.6)), box((0, -2.6, .9), (3.5, 2.2, 2.6), bevel=.9), ball((-4.0, -.9, 1.2), (1.5, 1.1, 1.6)), ball((4.0, -.9, 1.2), (1.5, 1.1, 1.6)),
		ball((-2.25, .7, 4.0), (1.75, 1.6, 2.4)).cut(), ball((2.25, .7, 4.0), (1.75, 1.6, 2.4)).cut(), spike((0, -1.7, 3.9), (0, .3, 4.2), .85).cut()], .8, .13)
	p.each('ink', [ball((s * 2.25, .7, 2.3), (1.6, 1.45, .7)) for s in (-1, 1)], .1)
	p.each('ghost', [ball((s * 2.2, .6, 3.0), .72) for s in (-1, 1)], .08)
	p.each('bone', [box((x, y, (3.6 if y > -5 else 2.9) - abs(x) * .16), (.5, .75, .5), bevel=.2) for x in (-2.7, -1.62, -.54, .54, 1.62, 2.7) for y in (-3.9, -6.3)], .09)
	p.fuse('bone', [box((0, -7.4, 1.5), (3.0, .8, 1.5), bevel=.5)], 0, .12)
	p.each('ink', [box((0, -5.1, 1.6), (3.1, .7, 1.0), bevel=.1)], .1)
	# Riss
	p.each('ink', [tube([(2.0, 7.0, 2.6), (1.4, 5.6, 3.9), (2.2, 4.8, 4.1), (1.7, 3.9, 4.4)], [.24, .2, .16, .05])], .07)
	# Schlüssel
	p.fuse('coin', [tube([(-6.6, -5.1, 3.3), (5.2, -5.1, 3.3)], .48), ring((6.8, -5.1, 3.3), (0, 0, 1), 1.45, .45), box((-5.9, -6.3, 3.3), (.38, 1.1, .35), bevel=.05), box((-4.6, -6.1, 3.3), (.38, .9, .35), bevel=.05)], .1, .09)
	return p


def wheel_cross():
	"""Steinernes Radkreuz mit goldenem Knauf und Moos."""
	p = Prop(19)
	c = V(0, 1.6)
	p.fuse('statue', [ring((*c, -.3), (0, 0, 1), 4.7, .85, .8)], 0, .12)
	arm = lambda poly: plate(poly, -.9, .9)
	p.fuse('pale', [arm([(-1.0, 1.6), (1.0, 1.6), (1.9, 8.2), (-1.9, 8.2)]), arm([(-1.5, -8.2), (1.5, -8.2), (1.0, 1.6), (-1.0, 1.6)]), arm([(0, .6), (6.6, -.3), (6.6, 3.5), (0, 2.6)]), arm([(-6.6, -.3), (0, .6), (0, 2.6), (-6.6, 3.5)])], .15, .12)
	p.each('statue', [box((0, -8.0, 0), (3.0, .8, 1.5), bevel=.25)], .12)
	p.fuse('coin', [ring((*c, 1.0), (0, 0, 1), 1.75, .32), ring((*c, 1.0), (0, 0, 1), 4.7, .2)], 0, .09)
	p.each('coin', [ball((*c, 1.0), 1.0)] + [ball(q, .5) for q in ((0, 6.9, 1.0), (5.3, 1.6, 1.0), (-5.3, 1.6, 1.0), (0, -5.0, 1.0))], .09)
	p.each('ink', [tube([(.7, -1.2, 1.0), (-.2, -2.2, 1.0), (.4, -3.0, 1.0), (-.5, -3.9, 1.0)], [.05, .15, .13, .04])], .06)
	for x, y, r in ((-1.9, -7.0, 1.0), (-2.6, -6.9, .7), (1.7, -7.1, .7), (-5.9, 3.5, .8), (-5.0, 3.4, .55)):
		p.each('moss', [ball((x, y, .9), (r, r * .6, .6))], .09)
	return p


def winter_apples():
	"""Drei rote Äpfel im Schnee."""
	p = Prop(20)

	kit.MATS['apple'] = ('2c0818 6c1020 a81e28 d43a30 ec6044 ffa080', .25, .5, .6, .5, 0)

	def apple(x, y, z, r, lean, leaf):
		T = euler(0, 0, lean)
		at = lambda a, b, d=0.0: V(x, y, z) + T @ V(a, b, d) * r
		p.fuse('apple', [ball(at(-.3, .12), (.78 * r, .86 * r, .88 * r)), ball(at(.3, .12), (.78 * r, .86 * r, .88 * r)), ball(at(0, -.3), (.72 * r, .66 * r, .75 * r)), ball(at(0, 1.02, .25), (.34 * r, .26 * r, .4 * r)).cut()], .3 * r, .13)
		p.each('plank', [tube([at(0, .7, .25), at(.08, 1.15, .25), at(.26, 1.5, .2)], [.09 * r, .08 * r, .12 * r])], .08)
		if leaf:
			p.each('green', [tube([at(.1, 1.1, .3), at(.55, 1.42, .35), at(1.05, 1.3, .3)], [.05 * r, .28 * r, .03 * r], ((0, 0, 1), .4))], .08)
	apple(0, 3.0, -1.6, 3.7, 4, True)
	apple(-3.9, -2.6, .6, 3.7, 12, False)
	apple(3.9, -2.7, 1.0, 3.7, -10, True)
	p.fuse('snow', [ball((x, y, z), (rx, ry, 1.6)) for x, y, z, rx, ry in ((-5.2, -6.6, 1.8, 2.9, 1.2), (-1.4, -6.5, 2.6, 2.8, 1.5), (2.4, -6.8, 2.6, 2.8, 1.2), (5.7, -6.5, 1.8, 2.5, 1.2))], .8, .13)
	p.fuse('snow', [ball((-1.5, 5.6, .6), (1.3, .6, 1.0)), ball((-2.4, 5.0, .5), (.8, .6, .9))], .4, .1)
	p.fuse('snow', [ball((-5.7, -.1, 2.6), (1.2, .6, 1.0)), ball((-6.5, -.8, 2.4), (.7, .7, .8))], .4, .1)
	return p


def spring():
	"""Sprungfeder aus einem Uhrwerk, oben schnellt ein Stiefelabsatz weg."""
	p = Prop(21, rim='3fae9a')
	coil = [(3.7 * math.cos(t), -5.2 + t * .43, 3.0 * math.sin(t)) for t in np.linspace(0, math.tau * 4, 60)]
	p.fuse('coin', [tube(coil, .72)], 0, .12)
	p.each('lead', [cyl((0, -7.9, 0), (0, -5.8, 0), 5.6, 5.0, .25, 10, .8), cyl((0, 5.6, 0), (0, 7.2, 0), 4.6, 5.2, .25, 10, .8)], .12)
	p.each('coin', [ball((x, -6.9, 4.1 - abs(x) * .18), .5) for x in (-3.4, 0, 3.4)] + [ball((x, 6.4, 3.9 - abs(x) * .16), .45) for x in (-2.9, 0, 2.9)], .08)
	p.each('ghost', [tube([(x, 2.4, 0), (x * 1.12, 6.0, 0)], [.05, .34]) for x in (-6.6, 6.6)] + [tube([(x, -2.0, 0), (x, 1.4, 0)], [.05, .28]) for x in (-6.2, 6.2)], .08)
	return p


def glass_heart():
	"""Herz aus rotem Glas in Bleiruten, unten rechts ist eine Ecke herausgebrochen."""
	p = Prop(22, rim='b04a6a')
	kit.MATS.update({
		'heartred': ('4a0a24 98142e d42c3c f0584c ff9478 ffd8c0', .55, .35, .8, .3, .24),
		'heartdeep': ('300824 6a1034 a01c3c cc3848 f07060 ffc0a8', .55, .35, .8, .3, .18),
		'heartrose': ('6a1438 b42c4c e85868 ff8c88 ffc0b0 fff0e4', .55, .35, .8, .3, .28),
	})
	o = (0, 1.0)
	rim = [(0, 4.4), (2.6, 7.2), (5.9, 7.0), (7.9, 4.2), (7.2, .6), (4.6, -3.0), (0, -8.4), (-4.6, -3.0), (-7.2, .6), (-7.9, 4.2), (-5.9, 7.0), (-2.6, 7.2)]
	mats = ('heartrose', 'heartred', 'heartdeep', 'heartred', None, 'heartdeep', 'heartred', 'heartdeep', 'heartrose', 'heartred', 'heartrose', 'heartred')
	for i, m in enumerate(mats):
		if m:
			a, b = rim[i], rim[(i + 1) % len(rim)]
			tri = [o, a, b] if (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]) > 0 else [o, b, a]
			p.each(m, [plate(tri, -.5, .6)], .11)
	z = .7
	p.fuse('lead', [tube([(*o, z), (*q, z)], .36) for i, q in enumerate(rim) if i % 2 == 0 or i == 5] + [tube([(*rim[i], z), (*rim[(i + 1) % 12], z)], .48) for i in range(12) if i != 4], 0, .1)
	p.each('coin', [ball((*q, z + .2), .62) for i, q in enumerate(rim) if i % 2 == 0 and i != 4] + [ball((*o, z + .3), .95)], .08)
	p.each('heartrose', [plate([(5.6, -5.4), (7.2, -6.8), (7.9, -4.0)], -.3, .4)], .08)
	p.each('heartred', [plate([(3.6, -7.0), (4.1, -8.6), (5.2, -6.9)], -.3, .4)], .08)
	return p


def tuning_fork():
	"""Stimmgabel aus Silber, zwischen den Zinken steht der Ton."""
	p = Prop(23, rim='3fae9a')
	T = euler(0, 0, -24)
	at = lambda x, y, z=0.0: T @ V(x, y, z)
	p.fuse('silver', [tube([at(-2.3, 8.6), at(-2.3, 1.4), at(-1.7, -.9), at(0, -2.0), at(1.7, -.9), at(2.3, 1.4), at(2.3, 8.6)], .82), tube([at(0, -1.8), at(0, -7.0)], [.95, .7])], .3, .11)
	p.each('coin', [ball(at(0, -7.9), 1.25), cyl(at(0, -3.0), at(0, -2.2), 1.35, 1.35, .15, 10)], .1)
	for k, r in enumerate((4.6, 6.4)):
		for s in (-1, 1):
			p.each('ghost', [tube([at(s * (r + .9 * math.cos(b)) - s * .6, 5.4 + (2.2 + k * .9) * math.sin(b), .1) for b in np.linspace(-1.2, 1.2, 9)], [.06, .2, .3, .36, .38, .36, .3, .2, .06])], .08)
	p.each('ghost', [tube([at(0, 2.2), at(0, 7.6)], [.12, .3])], .07)
	return p


def metronome():
	"""Metronom aus dunklem Holz, das Pendel steht im Ausschlag."""
	p = Prop(24, rim='b05a3a')
	p.each('plank', [plate([(-5.6, -6.2), (5.6, -6.2), (2.5, 7.6), (-2.5, 7.6)], -1.8, 1.4)], .13)
	p.each('ink', [plate([(-3.7, -4.6), (3.7, -4.6), (1.6, 6.0), (-1.6, 6.0)], 1.3, 1.75)], .1)
	p.each('coin', [box((0, -7.2, 0), (6.6, 1.0, 2.6), bevel=.25), box((0, 8.1, -.2), (2.9, .6, 2.0), bevel=.2)], .12)
	p.each('cream', [box((0, y, 1.85), (w, .13, .1), bevel=.02) for y, w in ((-2.6, 2.4), (-.6, 2.0), (1.4, 1.6), (3.4, 1.2))], .06)
	a, b = V(-.6, -4.4, 2.5), V(4.9, 7.0, 2.5)
	p.fuse('silver', [tube([a, b], [.42, .3])], 0, .08)
	q = a + (b - a) * .62
	p.fuse('coin', [box(q, (1.35, 1.1, .7), (0, 0, -26), .2)], 0, .1)
	p.each('ember', [ball(q + V(0, 0, .75), .5)], .07)
	p.each('coin', [ball(a, .8)], .08)
	return p


def chain_hook():
	"""Flößerhaken: Eisenspitze mit seitlichem Haken auf einem umwickelten Stangenende."""
	p = Prop(31, rim='3fae9a')
	T = euler(0, 0, -32)
	at = lambda x, y, z=0.0: T @ V(x, y, z)
	p.fuse('plank', [tube([at(0, -9.0), at(0, 1.2)], [1.05, .95])], 0, .13)
	p.each('leather', [ring(at(0, y), T @ V(0, 1, 0), 1.1, .34) for y in (-6.6, -5.9, -5.2, -4.5)], .1)
	p.fuse('lead', [cyl(at(0, -.6), at(0, 2.6), 1.55, 1.35, .15, 10), spike(at(0, 2.2), at(0, 9.4), 1.25),
		tube([at(.5, 2.2), at(3.0, 3.1), at(4.6, 1.6), at(4.3, -.9), at(2.9, -2.4)], [1.0, .95, .85, .65, .08])], .3, .12)
	p.each('coin', [ring(at(0, -.4), T @ V(0, 1, 0), 1.5, .32), ball(at(0, 1.2, 1.3), .5)], .08)
	return p


def grapnel():
	"""Vierarmiger Enterdraggen mit Ring und Kettenstück."""
	p = Prop(32, rim='b05a3a')
	arms = []
	for a in (0, 90, 180, 270):
		d = V(math.cos(math.radians(a + 28)), 0, math.sin(math.radians(a + 28)))
		at = lambda r, y, d=d: V(0, y, 0) + d * r
		arms += [tube([at(0, -5.6), at(2.8, -6.6), at(5.6, -5.0), at(6.6, -1.8)], [1.0, .95, .8, .6]), spike(at(6.6, -2.3), at(6.2, 1.8), 1.15)]
	p.fuse('lead', [tube([(0, -6.4, 0), (0, 4.0, 0)], [1.2, .85])] + arms, .35, .12)
	p.each('coin', [cyl((0, -3.2, 0), (0, -2.2, 0), 1.5, 1.5, .15, 10), cyl((0, 2.4, 0), (0, 3.2, 0), 1.25, 1.25, .15, 10)], .1)
	p.each('silver', [ring((0, 5.3, 0), (0, 0, 1), 1.5, .42)], .1)
	links(p, [(0, 6.4, .2), (1.6, 7.7, .2), (3.5, 8.3, .2), (5.4, 8.0, .2)], 'silver', .95, .32)
	return p


def pulley():
	"""Flaschenzug: zwei Rollen, dazwischen läuft die Silberkette."""
	p = Prop(33, rim='b05a3a')
	for y, r in ((4.2, 3.3), (-3.9, 2.7)):
		p.fuse('plank', [cyl((0, y, -1.0), (0, y, .6), r, r, .15, 20)], 0, .12)
		p.fuse('lead', [ring((0, y, .7), (0, 0, 1), r, .5)], 0, .1)
		p.each('lead', [box((0, y, 1.3), (.75, r + 1.2, .35), bevel=.15)], .1)
		p.each('coin', [ball((0, y, 1.8), .8)], .08)
	p.each('coin', [ring((0, 9.2, .4), (0, 0, 1), 1.2, .42)], .09)
	p.fuse('lead', [tube([(0, -7.4, .6), (1.7, -8.4, .6), (1.4, -10.2, .6), (-.4, -10.6, .6), (-1.5, -9.4, .6)], [.75, .7, .62, .5, .1])], 0, .1)
	links(p, [(-3.3, 3.6 - i * 1.25, .6) for i in range(7)], 'silver', .8, .27)
	links(p, [(3.3, 3.6 - i * 1.25, .6) for i in range(9)], 'silver', .8, .27)
	return p


def shackle():
	"""Zwei rostige Handschellen, die rechte steht offen."""
	p = Prop(34, rim='b05a3a')
	kit.MATS['rust'] = ('1c0a10 4a1c18 86381e b8602c d89050 f0c488', .85, .4, 1.1, .1, 0)
	p.fuse('rust', [ring((-4.3, 1.6, 0), (0, 0, 1), 3.5, .95)], 0, .13)
	open_arc = [polar(3.5, a, 0, (4.5, -1.2)) for a in np.linspace(-150, 95, 16)]
	p.fuse('rust', [tube(open_arc, .95)], 0, .13)
	p.each('lead', [box((-4.3, 5.2, .3), (1.5, 1.05, 1.3), bevel=.25), box(open_arc[-1] + V(0, .1, .3), (1.2, .95, 1.2), (0, 0, 8), .25)], .12)
	p.each('ink', [ball((-4.3, 5.4, 1.6), .42), box((-4.3, 4.8, 1.6), (.18, .5, .15), bevel=.02)], .06)
	links(p, [(-1.6, -.9, .5), (-.6, -2.6, .5), (.3, -4.1, .5), (1.6, -3.6, .5)], 'silver', .95, .32)
	return p


def broken_link():
	"""Gesprungenes Kettenglied, aus dem Bruch glüht es."""
	p = Prop(35, rim='3fae9a')
	T = euler(0, 0, -28)
	oval = lambda a: T @ V(3.9 * math.cos(math.radians(a)), 6.4 * math.sin(math.radians(a)), 0)
	p.fuse('silver', [tube([oval(a) for a in np.linspace(48, 372, 40)], [.75] + [1.35] * 38 + [.75])], 0, .13)
	for a, s in ((48, -1), (372, 1)):
		p.each('ember', [ball(oval(a) + V(0, 0, .35), .85)], .08)
	gap = oval(30)
	p.each('ember', [spike(gap + polar(1.0, a), gap + polar(l, a), .3) for a, l in ((20, 3.6), (62, 3.1), (-20, 2.7), (100, 2.2))], .06)
	p.each('silver', [box(gap + polar(3.6, 44), (.55, .4, .35), (0, 0, 20), .1), box(gap + polar(3.3, -4), (.4, .3, .3), (0, 0, 50), .1)], .08)
	links(p, [oval(236) + V(0, 0, .4), oval(236) + V(-2.3, -1.9, .4)], 'lead', 1.5, .5)
	return p


CATALOG = [ducat, gloves, heart, mirror, rosary, vial, watch, whistle,
	candle_stub, chest_lock, clock_hand, lantern, rose_shard, sampler, sealed_letter, sexton_skull, wheel_cross, winter_apples,
	spring, glass_heart, tuning_fork, metronome,
	chain_hook, grapnel, pulley, shackle, broken_link]
# Dreht die Bildebene in die Blickrichtung der Spielkamera.
FACE = euler(math.degrees(math.atan2(UP, GROUND)))


def image(make):
	p = make()
	v = np.concatenate([part['v'] for part in p.fig.parts])
	fit = min(1, 16.8 / (v.max(0) - v.min(0))[:2].max())
	fit *= getattr(p, 'shrink', 1)
	mid = (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
	for part in p.fig.parts:
		part['v'] = (part['v'] - mid) * fit @ FACE.T + V(0, 0, LIFT)
	up = LIFT * UP * SCALE
	return p.image(SCALE, HALF, HALF + up, HALF - up)


def build(make):
	im = image(make)
	a = im[..., 3]
	if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 60:
		print('ACHTUNG angeschnitten', make.__name__)
	save(im, ROOT / f'assets/relics/{make.__name__}.png')
	return make.__name__


if __name__ == '__main__':
	wanted = [f for f in CATALOG if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
