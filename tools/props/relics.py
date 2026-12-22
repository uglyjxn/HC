"""Relikt-Symbole in assets/relics, aus derselben Schmiede wie Gegner und Requisiten.

python tools/props/relics.py [name ...]     z. B. watch heart, ohne Namen alle

Bildraum: x = rechts, y = oben, z = zum Betrachter, das Bild fasst rund 17 × 17 und wird
selbst mittig ausgerichtet.
"""
import sys
from multiprocessing import Pool

from build import ROOT, save  # noqa: I001  zuerst, tools/bestiary hat auch ein build.py
import kit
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


CATALOG = [ducat, gloves, heart, mirror, rosary, vial, watch, whistle]
# Dreht die Bildebene in die Blickrichtung der Spielkamera.
FACE = euler(math.degrees(math.atan2(UP, GROUND)))


def image(make):
	p = make()
	v = np.concatenate([part['v'] for part in p.fig.parts])
	mid = (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
	for part in p.fig.parts:
		part['v'] = (part['v'] - mid) @ FACE.T + V(0, 0, LIFT)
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
