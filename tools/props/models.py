"""Alle Requisiten der Altstadt und des Laternenhofs. Vorderkante der Grundfläche liegt bei y = 0."""
from kit import *


# ------------------------------------------------------------------ Deckung in den Kampfräumen
def ruin():
	"""Hausecke mit Fensterbogen, Balken und Laterne."""
	p = Prop(3, height=24)
	p.floorshadow(0, 8.5, 16, 11)
	top = lambda x: 21 - max(0, x + 3) * .62 + 1.6 * math.sin(x * 1.7)
	hole = lambda x, z: abs(x + 5.2) < 2.3 and 7 < z < 14.5
	p.wall(-13, 13, 12.5, 4, top, 'stone', 2.5, 4.6, skip=hole, alt='dark')
	p.wall(1.2, 12.5, -13, 4, lambda y: 5 + y * .95, 'stone', 2.5, 4.4, axis='y', alt='dark')
	p.each('lamp', [box((-5.2, 14.6, 10.8), (2.3, .3, 3.8), bevel=.05)])
	p.each('plank', [box((-5.2, 13.2, 10.8), (.28, .3, 3.9)), box((-5.2, 13.2, 11), (2.4, .3, .28))])
	p.fuse('pale', [tube([(-7.9, 12.3, 7), (-7.9, 12.3, 12), (-6.9, 12.3, 14.3), (-5.2, 12.3, 15.6), (-3.5, 12.3, 14.3), (-2.5, 12.3, 12), (-2.5, 12.3, 7)], .62), box((-5.2, 12.1, 6.6), (3.5, .9, .5))], .1, .15)
	p.each('wood', [tube([(4.2, 9.5, -.2), (2.8, 10.5, 24.5)], [.95, .85]), tube([(1.4, 10, 21.6), (13.4, 8.6, 20.0)], [.8, .7]), tube([(3.1, 9.6, 14.5), (8.6, 9.2, 20.2)], .5)], .17)
	p.chain((11.8, 8.4, 19.2), (11.8, 8.4, 16.8), 4, .36)
	p.lantern(11.8, 8.4, 11.4, 1.15)
	p.rubble(6, 4.8, 7, 4.2, 24, (.8, 1.8), 'stone', 0, 2.6)
	p.rubble(-4, 3.5, 5, 3, 10, (.6, 1.3), 'dark')
	p.each('wood', [tube([(-10, 1.6, .8), (3, 4.2, 4.4)], .62)], .16)
	p.snow(-10.8, 14.6, 22.2, 2.6, 1.9)
	p.snow(9.4, 14.6, 12.9, 2.6, 1.8)
	p.snow(8, 4.2, 4.6, 2.4, 1.6, .8)
	p.ivy([(-12.2, 12.2, 2), (-11.6, 12.2, 8), (-10, 12.2, 13), (-10.6, 12.2, 18)], 34)
	return p


def barrel(p, x, y, r, h, z=0.0, mat='wood', top='plank'):
	p.fuse(mat, [cyl((x, y, z), (x, y, z + h * .5), r * .82, r, .1, 14), cyl((x, y, z + h * .5), (x, y, z + h), r, r * .82, .1, 14), cyl((x, y, z + h - .35), (x, y, z + h + 1), r * .68).cut()], 0, .15)
	p.each(top, [cyl((x, y, z + h - .9), (x, y, z + h - .3), r * .72)], .18)
	for t in (.16, .4, .66, .9):
		q = r * (.82 + .18 * (1 - abs(t - .5) * 2)) + .06
		p.each('iron', [cyl((x, y, z + h * t - .27), (x, y, z + h * t + .27), q, q, .06, 14)], .15)


def crate(p, x, y, s, z=0.0, yaw=0, mat='wood', trim='plank'):
	R = euler(0, 0, yaw)
	at = lambda *a: V(x, y, z + s) + R @ V(a)
	p.each(trim, [box(at(0, 0, 0), (s * .9, s * .9, s * .92), (0, 0, yaw), .1)], .17)
	b = s * .17
	for i in (-1, 1):
		p.each(mat, [box(at(0, -s * .93, i * (s - b)), (s, b * .7, b), (0, 0, yaw), .08), box(at(i * (s - b), -s * .95, 0), (b, b * .75, s), (0, 0, yaw), .08), box(at(i * s * .94, 0, s - b), (b * .7, s, b), (0, 0, yaw), .08), box(at(0, i * (s - b), s * .94), (s, b, b * .7), (0, 0, yaw), .08), box(at(i * (s - b), 0, s * .95), (b, s, b * .7), (0, 0, yaw), .08)], .14)
	p.each(mat, [tube([at(-s * .75, -s * .98, -s * .75), at(s * .75, -s * .98, s * .75)], b * .8, (R @ V(0, 1, 0), .6))], .14)


def alley():
	"""Barrikade aus Fässern, Kisten, Wagenrad und Balken."""
	p = Prop(5, height=20)
	p.floorshadow(0, 8, 16, 10.5)
	crate(p, -7.8, 11.5, 4.7, 0, 8)
	crate(p, 2.6, 12.6, 4.4, 0, -10)
	crate(p, -4.0, 12, 3.7, 9.4, 24)
	barrel(p, 9.9, 11.5, 3.9, 10.5)
	barrel(p, -9.8, 3.6, 3.0, 7.6)
	barrel(p, 9.9, 3.4, 3.1, 7.8)
	p.each('plank', [tube([(-13.8, 5.5, .4), (6, 8.6, 15.6)], 1.0, ((.2, 1, 0), .5)), tube([(13.4, 6, 4), (-3, 7.4, 12.8)], .9, ((0, 1, 0), .5))], .17)
	p.wheel(.3, 3.4, 4.3, 4.3, (.12, -1, .28), 8)
	p.fuse('red', [tube([(6, 8.4, 15.4), (7.6, 8.0, 14.2), (8.8, 7.8, 14.8), (10.4, 7.6, 13)], [.5, .9, .8, .1], ((0, 1, 0), .3))], .1, .12)
	p.lantern(-10, 10.2, 9.7, .95)
	p.rubble(3, 1.6, 9, 1.4, 9, (.4, .9), 'dark')
	p.snow(9.9, 11.8, 10.4, 2.9, 2.2)
	p.snow(4.4, 13.4, 9.0, 2.6, 2.6)
	p.snow(-3.8, 12, 17, 2.7, 2.7)
	return p


BOOKS = ['red', 'teal', 'green', 'violet', 'red', 'teal']


def book(p, x, y, z, w, d, h, yaw, mat):
	R = euler(0, 0, yaw)
	at = lambda *a: V(x, y, z) + R @ V(a)
	p.each('cream', [box(at(0, 0, h / 2), (w - .25, d - .2, h / 2 - .1), (0, 0, yaw), .05)], .13)
	p.fuse(mat, [box(at(0, 0, .14), (w, d, .16), (0, 0, yaw), .05), box(at(0, 0, h - .14), (w, d, .16), (0, 0, yaw), .05), box(at(0, -d, h / 2), (w, .2, h / 2), (0, 0, yaw), .05)], 0, .11)
	p.each('gold', [box(at(s * w * .55, -d - .02, h / 2), (.2, .24, h / 2 + .03), (0, 0, yaw), .04) for s in (-1, 1)], .1)


def books():
	"""Bücherstand: Regalkarren mit Folianten, oben ein aufgeschlagenes Buch."""
	p = Prop(8, height=17)
	p.floorshadow(0, 8, 16, 10.5)
	p.each('plank', [box((0, 9.5, 1.0), (13, 7.5, 1.0)), box((0, 15.5, 7), (12.6, .6, 7))], .2)
	p.each('wood', [box((s * 12.4, 9.5, 6.4), (.7, 7.4, 6.4)) for s in (-1, 1)] + [box((0, 9.4, 12.9), (13.6, 7.9, .6)), box((0, 9.4, 7.1), (12, 7.0, .4)), box((0, 2.6, 7.1), (12.2, .4, .55)), box((0, 1.7, 1.1), (13.3, .5, 1.2)), box((0, 2.4, 6.6), (.6, .6, 6))], .19)
	for z, hh in ((2.0, 4.4), (7.5, 4.4)):
		for side in (-1, 1):
			x = .9 if side > 0 else -11.4
			end = 11.4 if side > 0 else -.9
			i = 0
			while x < end - .8:
				w = p.u(.55, .95)
				h = hh * p.u(.78, .98)
				lean = p.u(8, 14) if x > end - 3 else 0
				m = BOOKS[p.rng.randrange(6)]
				p.each(m, [box((x + w, 5.4, z + h / 2), (w * .92, 2.6, h / 2), (0, lean, 0), .18)], .13)
				p.each('gold', [box((x + w, 2.75, z + h * q), (w * .8, .15, .16), (0, lean, 0), .03) for q in (.25, .75)], .09)
				x += w * 2
				i += 1
	book(p, -8.6, 9, 13.5, 3.4, 2.7, 1.5, 9, 'red')
	book(p, -8.3, 9.2, 15.0, 3.0, 2.4, 1.3, -12, 'teal')
	book(p, -8.6, 9.1, 16.3, 2.6, 2.1, 1.1, 20, 'violet')
	book(p, 9.2, 9.8, 13.5, 3.0, 2.5, 1.4, -14, 'green')
	p.candle(9.0, 9.8, 14.9, 2.6, .5)
	# aufgeschlagenes Buch
	p.each('red', [box((s * 2.65, 8.2, 14.6), (2.8, 3.3, .18), (14, -s * 12, 0), .05) for s in (-1, 1)], .13)
	p.each('cream', [box((s * 2.5, 8.1, 15.0), (2.55, 3.0, .32), (14, -s * 12, 0), .1) for s in (-1, 1)], .12)
	p.each('plank', [box((s * 2.55, 8.1 + q * .98, 15.36 - q * .25 + 0), (1.8, .11, .08), (14, -s * 12, 0), .02) for s in (-1, 1) for q in (-2, -1, 0, 1, 2)], .07)
	p.each('red', [tube([(.1, 5.4, 14.7), (.2, 1.6, 13.4), (.5, 1.2, 11.2)], [.3, .3, .35], ((0, 1, .4), .4))], .1)
	p.snow(-1.5, 15.2, 13.9, 5, 1.0, .7)
	p.snow(12, 13.6, 13.5, 1.9, 2.4, .8)
	return p


def stall(p, a, b, stripes, wood='wood'):
	p.floorshadow(0, 7, 16.5, 10)
	posts = [(-12, 2.2), (12, 2.2), (-12, 13.4), (12, 13.4)]
	p.each(wood, [box((x, y, 10.6 if y < 8 else 12.4), (.6, .6, 10.6 if y < 8 else 12.4)) for x, y in posts], .18)
	p.each('plank', [box((0, 8, 4.6 + 0), (11.6, 5.6, 3.6))], .22)
	for i in range(9):
		x = -10.4 + i * 2.6
		p.each(wood, [box((x, 2.1, 4.4), (1.22, .35, 3.5 + p.u(-.1, .1)))], .14)
	p.each(wood, [box((0, 1.7, 2.0), (12, .35, .5)), box((0, 1.7, 7.2), (12, .35, .5)), box((0, 7.6, 8.5), (13, 6.6, .5))], .17)
	for s in (-1, 1):
		p.wheel(s * 13.6, 6.5, 3.6, 3.6, (s, -.55, 0), 8)
	p.awning(-13, 13, (14.6, 26.2), (.6, 22.0), a, b, stripes)
	p.each(wood, [box((0, 14.4, 26.2), (13.6, .55, .5))], .17)


def heap(p, x, y, z, mat, r=.8, w=3, d=2, leaf=True):
	"""Kiste mit Obst."""
	p.fuse('plank', [box((x, y, z + .8), (w * r + .5, d * r + .5, .9), (0, 0, 0), .08), box((x, y, z + 1.3), (w * r + .15, d * r + .15, 1)).cut()], 0, .15)
	for j in range(d):
		for i in range(w):
			p.each(mat, [ball((x + (i - (w - 1) / 2) * r * 1.9, y + (j - (d - 1) / 2) * r * 1.9, z + 1.5 + p.u(-.1, .2)), r * p.u(.92, 1.05))], .14)
	for i in range(w - 1):
		p.each(mat, [ball((x + (i - (w - 2) / 2) * r * 1.9, y, z + 2.7), r)], .14)


def market():
	"""Obststand mit gestreifter Markise."""
	p = Prop(11, height=24)
	stall(p, 'awnred', 'awncream', 11)
	heap(p, -8.2, 5.4, 9, 'apple', .95, 3, 2)
	heap(p, 0, 5.4, 9, 'orange', .95, 3, 2)
	heap(p, 8.2, 5.4, 9, 'green', .95, 3, 2)
	p.chain((-4, 1, 20), (-4, 1, 17.8), 4, .3)
	p.fuse('bone', [tube([(-4, 1, 17.6), (-3.8, 1, 16.4), (-4.1, 1, 15.2), (-3.9, 1, 14.2)], [.35, .7, .65, .3])], .1, .12)
	p.lantern(5, .8, 15.6, .85)
	p.chain((5, .8, 20.4), (5, .8, 20), 2, .3)
	p.snow(-7, 11, 24.9, 3.6, 2.2, .9)
	p.snow(6.5, 13.6, 26.6, 5.2, 1.3, .8)
	barrel(p, 9.6, -.6, 1.9, 4.4)
	return p


def shop():
	"""Händlerkarren: dunkle Markise mit Goldsternen, Phiolen und Laternen."""
	p = Prop(12, height=24)
	stall(p, 'teal', 'violet', 9, 'plank')
	for i in range(9):
		x = (-13 + 26 / 9 * (i + .5)) * 1.03
		y, z = 7.2, 23.6
		p.fuse('gold', [spike((x, y - .3, z), (x + math.cos(t) * r, y - .3 + math.sin(t) * r * .95, z + math.sin(t) * r * .3), .3) for t, r in ((0, .7), (TAU / 4, 1.2), (TAU / 2, .7), (TAU * .75, 1.2))], .1, .09)
	for i, (m, x) in enumerate((('ghost', -8.6), ('apple', -5.9), ('arcane', -3.2), ('orange', -.4), ('green', 2.3), ('arcane', 9))):
		y = 4.2 + (i % 2) * 1.7
		p.fuse(m, [ball((x, y, 10.3), (1.05, 1.05, 1.2)), cyl((x, y, 11), (x, y, 12.6), .4)], .35, .11)
		p.each('gold', [cyl((x, y, 12.4), (x, y, 12.9), .55)], .1)
		p.each('plank', [cyl((x, y, 12.8), (x, y, 13.5), .34, .42)], .1)
	p.skull(5.6, 4.4, 9, 1.25, 15)
	for _ in range(16):
		p.each('gold', [cyl((x := p.u(-2, 11), y := p.u(1.6, 3), 9 + p.u(0, .2)), (x, y, 9.35), .55, .55, .05)], .1)
	p.rose((0, 1.2, 4.6), 2.7, t=.2)
	for s in (-1, 1):
		p.lantern(s * 11.6, .4, 14.6, 1.05, 'lamp', 'gold')
		p.chain((s * 11.6, .4, 20.4), (s * 11.6, .4, 19.9), 2, .3)
		p.fuse('gold', [spike((s * 7.3 + math.cos(t) * .1, 1.5, 4.6), (s * 7.3 + math.cos(t) * r, 1.5, 4.6 + math.sin(t) * r), .42) for t, r in ((0, 1.2), (TAU / 4, 2), (TAU / 2, 1.2), (TAU * .75, 2))], .1, .1)
	return p


def steps(p, w, d, n, h=1.5, step=1.8, mat='stone', y0=0.0):
	for i in range(n):
		a = w - i * step
		parts = 5 - i % 2
		x = -a
		for j in range(parts):
			b = 2 * a / parts
			p.each(mat, [box((x + b / 2, y0 + d / 2 + i * step * .5, h * (i + .5)), (b / 2 - .04, d / 2 - i * step * .5, h / 2), (0, 0, p.u(-.4, .4)), .25)], .2)
			x += b
	return h * n


def gable(x, y, z, w, h, d):
	"""Spitzgiebel."""
	def fn(P):
		q = P - V(x, y, z)
		s = h / w
		n = math.hypot(1, s)
		return np.maximum(np.maximum((np.abs(q[:, 0]) * s + q[:, 2] - h) / n, -q[:, 2]), np.abs(q[:, 1]) - d)
	return Prim(fn, (x - w, y - d, z), (x + w, y + d, z + h))


def arch(x, z, w, h, y, d):
	"""Spitzbogenöffnung als Volumen. h = Höhe bis zum Kämpfer."""
	def fn(P):
		q = P - V(x, y, z)
		ax = np.abs(q[:, 0])
		up = np.hypot(ax + w * .6, np.maximum(q[:, 2] - h, 0)) - w * 1.6
		return np.maximum(np.maximum(np.where(q[:, 2] > h, up, ax - w), -q[:, 2]), np.abs(q[:, 1]) - d)
	return Prim(fn, (x - w, y - d, z), (x + w, y + d, z + h + w * 1.5))


def ossuary():
	"""Beinhaus-Schrein mit drei Giebeln."""
	p = Prop(14, rim='3c5a78', height=24)
	p.floorshadow(0, 6, 16, 8.5)
	t = steps(p, 13.4, 12.5, 2, 1.5, 1.3)
	for x, w, h, top in ((-7.7, 3.7, 10.5, 5.5), (7.7, 3.7, 10.5, 5.5), (0, 4.6, 15, 7.5)):
		y = 8.0 if x else 7.2
		p.fuse('stone', [box((x, y, t + h / 2), (w, 3, h / 2), bevel=.15), arch(x, t + 1.2, w * .62, h * .45, y - 3, 2).cut()], 0, .19)
		p.fuse('dark', [gable(x, y, t + h, w + .8, top, 3.5)], 0, .19)
		p.fuse('pale', [tube([(x - w - .9, y - 3.5, t + h - .1), (x, y - 3.5, t + h + top + .1), (x + w + .9, y - 3.5, t + h - .1)], .42)], 0, .14)
		p.each('gold', [ball((x, y - 3, t + h + top + .8), .55)], .12)
		p.each('void', [arch(x, t + 1.2, w * .6, h * .45, y - 1.2, .3)], .2)
		n = 2 if x else 3
		for j in range(3):
			for i in range(n):
				p.skull(x + (i - (n - 1) / 2) * 2.15 + (j % 2) * .3 - .15, y - 2.4, t + 1.2 + j * 1.85, .86, p.u(-20, 20))
	p.skull(0, 3.4, t + 16.4, 1.25)
	for s in (-1, 1):
		p.each('pale', [box((s * 3.95, 4.0, t + 6.5), (.45, .45, 6.5))], .15)
		p.candles(s * 11.6, 2.6, t - 1.5, (3.2, 2.2), 1.3)
	p.candles(0, 1.6, t - 1.5, (1.5, 2.2, 1.4), 1.3)
	p.snow(-9.3, 7.4, t + 12.6, 1.5, 2.2, .7)
	p.snow(2.8, 7.2, t + 18.0, 1.5, 2.2, .7)
	p.snow(-12, 7, 1.5, 1.6, 2.4, .6)
	return p


def ringcross(p, x, y, z, s, mat='pale'):
	p.fuse(mat, [box((x, y, z + 5 * s), (.95 * s, .8 * s, 5 * s), bevel=.15), box((x, y, z + 6.6 * s), (3.4 * s, .75 * s, .95 * s), bevel=.15), ring((x, y, z + 6.6 * s), (0, 1, 0), 2.35 * s, .52 * s)], .1, .16)
	p.each('gold', [ball((x, y - .8 * s, z + 6.6 * s), (.8 * s, .4 * s, .8 * s))], .12)


def grave():
	"""Familiengrab: Ringkreuz, zwei Grabsteine, Grablichter."""
	p = Prop(15, rim='3a7a78', height=19)
	p.floorshadow(0, 6, 16, 8.5)
	t = steps(p, 13.4, 12.5, 2, 1.4, 1.3)
	p.fuse('stone', [box((0, 8, t + 2), (3.2, 2.2, 2), bevel=.3, taper=-.12)], 0, .18)
	ringcross(p, 0, 8, t + 3.6, 1.45)
	for s in (-1, 1):
		x = s * 7.9
		p.fuse('dark' if s > 0 else 'stone', [box((x, 8, t + 4), (3.5, 1.5, 4), (0, -s * 3, 0), .2), cyl((x - s * .4, 6.5, t + 7.8), (x - s * .4, 9.5, t + 7.8), 3.5)] , .1, .19)
		p.fuse('pale', [tube([(x - 2.2 + s * .1, 6.4, t + 2), (x - 2.4 - s * .1, 6.4, t + 7), (x - s * .4, 6.4, t + 9.9), (x + 2 - s * .3, 6.4, t + 7), (x + 2.2 + s * .1, 6.4, t + 2)], .24)], 0, .11)
		p.skull(x - s * .3, 6.6, t + 5.9, 1.1)
		p.each('pale', [box((x, 6.35, t + 3.9 - q), (1.5 - q * .2, .16, .16)) for q in (0, .9)], .09)
		p.lantern(s * 11.4, 2.2, t - 1.4, 1.05, 'ghost')
	p.candles(0, 2.2, t - 1.4, (1.6, 2.6, 1.2), 1.4, 'ghost')
	p.ivy([(-11.4, 6.2, t), (-10.9, 6.2, t + 4), (-9.2, 6.2, t + 7), (-9.6, 6.4, t + 10.6)], 40)
	p.ivy([(3.2, 5.6, t), (2.3, 6.2, t + 3.5), (1.4, 6.8, t + 7)], 24)
	p.snow(8.1, 8, t + 11.0, 2.4, 1.3, .8)
	p.snow(0, 8, t + 18.0, 1.5, 1.2, .8)
	p.snow(4.3, 8, t + 14.4, 1.1, 1.0, .5)
	return p


# ------------------------------------------------------------------ Stationen
def event():
	"""Seherin am Steintisch mit leuchtender Kugel."""
	p = Prop(21, rim='6a4cb0', height=24)
	p.floorshadow(0, 3, 16, 7)
	t = steps(p, 13, 15, 2, 1.4, 1.6, 'dark', -4)
	# Lehne
	p.fuse('stone', [arch(0, t, 6.6, 12, 8.6, 1.2), arch(0, t + 1, 5.0, 11, 7.2, 1).cut()], 0, .2)
	p.each('gold', [spike((x, 8.4, z), (x * 1.12, 8.4, z + 3.2), .5) for x, z in ((-6.4, t + 14), (6.4, t + 14), (0, t + 21.4))], .14)
	# Gestalt
	p.fuse('violet', [cyl((0, 5, t), (0, 5, t + 10), 5.2, 2.6, .6), ball((0, 5, t + 10.6), (3.7, 2.5, 2.2)), tube([(-3, 4.8, t + 10.6), (-5.2, 3, t + 7.6), (-3.2, -.2, t + 7.6)], [1.4, 1.5, 1.7]), tube([(3, 4.8, t + 10.6), (5.2, 3, t + 7.6), (3.2, -.2, t + 7.6)], [1.4, 1.5, 1.7])], .9, .2)
	p.fuse('violet', [ball((0, 4.6, t + 14.4), (2.6, 2.7, 2.9)), spike((0, 5, t + 15.5), (.4, 6.6, t + 19.6), 1.7), ball((0, 2.0, t + 13.8), (1.75, 1.9, 2.1)).cut()], .5, .15)
	p.each('gold', [tube([(math.sin(a) * 1.95, 2.55 + .5 * math.cos(a) ** 2, t + 13.8 + math.cos(a) * 2.3) for a in np.linspace(0, TAU, 22)], .22)], .1)
	p.each('void', [ball((0, 3.4, t + 13.8), (1.75, 1.0, 2.0))], .15)
	p.each('arcane', [ball((s * .72, 2.35, t + 14.1), (.42, .3, .24), (0, s * 14, 0)) for s in (-1, 1)], .07)
	p.fuse('gold', [tube([(-2.6, 2.8, t + 11.4), (0, 1.9, t + 9.6), (2.6, 2.8, t + 11.4)], .26), ball((0, 1.7, t + 9.4), .6)], .1, .11)
	for s in (-1, 1):
		p.fuse('bone', [ball((s * 2.9, -1.9, t + 7.6), (.8, .8, .5))] + [tube([(s * (2.9 - .3 * i), -2.2 - .1 * i, t + 7.6), (s * (2.3 - .3 * i), -3.0, t + 8.4), (s * (1.9 - .25 * i), -3.0, t + 9.2 - .3 * i)], [.27, .22, .12]) for i in range(4)], .12, .09)
	# Tisch
	p.fuse('stone', [box((0, -1.8, t + 2.5), (3.6, 2.2, 2.5), bevel=.3, taper=.16)], 0, .19)
	p.each('dark', [box((0, -1.8, t + 5.4), (5.6, 3.2, .55), bevel=.25)], .17)
	p.each('gold', [box((0, -5.05, t + 5.4), (5.4, .16, .2))], .1)
	p.each('arcane', [ball((0, -2.2, t + 8.6), 1.75)], .13)
	p.fuse('gold', [ring((0, -2.2, t + 6.6), (0, 0, 1), 1.3, .32)] + [spike((math.cos(a) * 1.3, -2.2 + math.sin(a) * 1.3, t + 6.6), (math.cos(a) * 1.9, -2.2 + math.sin(a) * 1.9, t + 8.2), .3) for a in np.arange(5) * TAU / 5 + .3], .1, .1)
	for s in (-1, 1):
		p.candles(s * 9.2, -1.4, t - 1.4 + .0, (4.6, 3.1, 5.4) if s > 0 else (5.4, 3.4, 4.4), 1.5)
		p.each('cream', [box((s * 4.2, -3.6 + i * .7, t + 6.05 + i * .06), (.75, 1.1, .07), (0, 0, s * 18 + i * 14), .02) for i in range(2)], .07)
	return p


def rest():
	"""Zuflucht: Spitzbogen mit grünem Glas, Ringkreuz und Quellbecken."""
	p = Prop(22, rim='3a8a80', height=26)
	p.floorshadow(0, 3, 16, 7)
	t = steps(p, 13, 15, 3, 1.3, 1.6, 'stone', -4)
	p.fuse('stone', [arch(0, t, 7.4, 10.5, 7, 1.7), arch(0, t + .6, 5.7, 10, 6, 3).cut()], 0, .2)
	p.fuse('pale', [tube([(-6.6, 5.1, t), (-6.6, 5.1, t + 10.4)] + [(6.55 * 1.0 * (-.6 + 1.6 * math.cos(a)) * -1, 5.1, t + 10.4 + 10.5 * math.sin(a)) for a in np.linspace(0, 1.18, 8)], .42), tube([(6.6, 5.1, t), (6.6, 5.1, t + 10.4)] + [(6.55 * (-.6 + 1.6 * math.cos(a)), 5.1, t + 10.4 + 10.5 * math.sin(a)) for a in np.linspace(0, 1.18, 8)], .42)], 0, .15)
	p.each('ghost', [arch(0, t + .6, 5.7, 10, 7.6, .3)], .2)
	p.fuse('dark', [tube([(x, 6.6, t), (x, 6.6, t + 17)], .24) for x in (-3.4, 3.4)] + [tube([(-5.6, 6.6, z), (5.6, 6.6, z)], .24) for z in (t + 4.5,)], 0, .13)
	p.rose((0, 6.2, t + 11), 4.5, mat='gold', petals=8, t=.26)
	p.fuse('pale', [box((0, 5.6, t + 9.6), (.62, .5, 5.6), bevel=.12), box((0, 5.6, t + 11), (3.1, .5, .62), bevel=.12)], .1, .13)
	# Becken
	p.fuse('stone', [cyl((0, .6, t), (0, .6, t + 1), 2.6, 1.7, .15, 8), cyl((0, .6, t + 1), (0, .6, t + 2.6), 1.4, 1.6, .1, 8), cyl((0, .6, t + 2.6), (0, .6, t + 4.4), 2.6, 4.1, .2, 8), cyl((0, .6, t + 3.8), (0, .6, t + 5), 3.4).cut()], 0, .17)
	p.each('ghost', [cyl((0, .6, t + 3.4), (0, .6, t + 4.0), 3.3)], .16)
	p.each('gold', [ring((0, .6, t + 4.35), (0, 0, 1), 3.9, .24)], .12)
	for s in (-1, 1):
		p.fuse('stone', [box((s * 9.4, 6, 6.2), (1.3, 1.3, 6.2), bevel=.2), box((s * 9.4, 6, 12.6), (1.8, 1.8, .5), bevel=.15)], 0, .18)
		p.lantern(s * 9.4, 6, 13.1, 1.05, 'ghost', 'gold')
		p.candles(s * 9.4, -1.2, 1.3, (4.0, 5.2, 3.0) if s < 0 else (3.0, 5.0, 4.0), 1.45)
	p.snow(-9.9, 1.6, 2.6, 1.6, 1.4, .5)
	return p


def treasure():
	"""Truhe, einen Spalt offen, voller Gold."""
	p = Prop(23, rim='ffb050', height=17)
	p.floorshadow(0, 3, 16, 7)
	w, d = 8.6, 4.8
	p.fuse('wood', [box((0, 3, 4.1), (w, d, 4.1), bevel=.2), box((0, 3, 6.5), (w - .8, d - .8, 4)).cut()], 0, .2)
	for z in (1.6, 4.0, 6.3):
		p.each('plank', [box((0, -1.85, z), (w - .3, .2, .12), bevel=.02)], .12)
	p.each('gold', [box((x, -1.95, 4.1), (.75, .3, 4.2), bevel=.1) for x in (-7.9, -4, 4, 7.9)] + [box((0, -1.95, .6), (w + .3, .35, .6), bevel=.1), box((0, -1.95, 7.7), (w + .3, .35, .6), bevel=.1), box((8.7, 3, 7.7), (.3, d, .6), bevel=.1), box((-8.7, 3, 7.7), (.3, d, .6), bevel=.1)], .14)
	# Deckel, nach hinten geklappt
	R = euler(-38, 0, 0)
	hinge = V(0, 7.8, 8.2)
	def lid(r, x0, x1):
		def fn(P):
			q = (P - hinge) @ R
			c = np.hypot(q[:, 1] + d, q[:, 2]) - r
			return np.maximum(np.maximum(c, -q[:, 2]), np.abs(q[:, 0] - (x0 + x1) / 2) - (x1 - x0) / 2)
		return Prim(fn, (x0, -4, 6), (x1, 14, 22))
	p.fuse('wood', [lid(4.8, -w, w), lid(4.1, -w + .7, w - .7).cut()], 0, .2)
	for x in (-7.9, -4, 0, 4, 7.9):
		p.fuse('gold', [lid(5.15, x - .75, x + .75), lid(4.55, x - 2, x + 2).cut()], 0, .16)
	p.fuse('gold', [box((0, -2.3, 6.4), (1.7, .4, 1.9), bevel=.2), ball((0, -2.8, 6.6), .5).cut(), box((0, -2.8, 5.8), (.2, .4, .7)).cut()], 0, .11)
	p.each('void', [box((0, -2.1, 6.4), (.9, .2, 1.3))], .12)
	# Gold
	p.fuse('gold', [ball((0, 3, 7.2), (7.6, 3.9, 2.4))], 0, .2)
	p.each('lamp', [ball((0, 5.2, 8.7), (6.4, 1.3, 1.1))], .16)
	for _ in range(95):
		x = p.u(-7, 7)
		y = p.u(-.2, 5)
		z = 7.2 + 2.4 * math.sqrt(max(0, 1 - (x / 7.6) ** 2 - ((y - 3) / 3.9) ** 2))
		a = V(p.u(-.7, .7), p.u(-.7, .7), 1)
		p.each('gold', [cyl(V(x, y, z), V(x, y, z) + unit(a) * .3, .72, .72, .05)], .11)
	for m, x, y in (('apple', -4.6, 1.4), ('ghost', 1.4, .8), ('arcane', 5, 2.2)):
		p.each(m, [cyl((x, y, 8.6), (x, y - .3, 10), .4, 1.0, .05, 6), cyl((x, y - .3, 10), (x, y - .4, 10.6), 1.0, .5, .05, 6)], .1)
	p.fuse('gold', [ring((-1.6, 1.6, 10.4), (.3, -.4, 1), 1.5, .3)] + [spike(V(-1.6, 1.6, 10.5) + V(math.cos(a), math.sin(a), 0) * 1.5, V(-1.7, 1.5, 12.2) + V(math.cos(a), math.sin(a), 0) * 1.8, .36) for a in np.arange(7) * TAU / 7], .1, .1)
	for _ in range(120):
		a, r = p.u(0, TAU), p.u(.75, 1.2)
		x, y = math.cos(a) * r * 11.2, 2.4 + math.sin(a) * r * 5.2
		if y > 3 and abs(x) < 9:
			continue
		p.each('gold', [cyl((x, y, 0), V(x, y, 0) + unit((p.u(-.7, .7) * .5, p.u(-.7, .7) * .5, 1)) * .32, .72, .72, .05)], .11)
	for s in (-1, 1):
		p.candles(s * 12, 5.6, 0, (4.6, 6.0) if s < 0 else (6.0, 4.2), 1.5)
	return p


def canopy():
	"""Roter Vorhang mit Rosette am Domtor."""
	p = Prop(24, rim='d8543c', height=34)
	H = 34.0
	for s in (-1, 1):
		def fn(u, v, s=s):
			# oben breit, in der Mitte gerafft, unten auslaufend
			pinch = math.exp(-((v - .62) / .17) ** 2)
			inner = 3.2 + 7.5 * smooth(v / .62) - 1.5 * smooth((v - .62) / .38)
			outer = 14.6 - .9 * pinch + 1.6 * smooth((v - .62) / .38)
			inner = inner + 1.0 * pinch
			x = inner + (outer - inner) * u
			y = -1.3 * (1 - .5 * pinch) * math.sin(u * TAU * 4.5 + v * 1.2) - 1
			return (s * x, y, (H - 1) * (1 - v))
		p.sheet('red', fn, 90, 60)
		p.each('gold', [tube([fn(0, v) for v in np.linspace(0, 1, 30)], .3)], .14)
		p.each('gold', [tube([V(fn(u, .62)) + V(0, -.7, 0) for u in np.linspace(-.03, 1.03, 12)], .62), ball(V(fn(.0, .62)) + V(0, -1, 0), .9)], .15)
		p.fuse('gold', [tube([V(fn(0, .62)) + V(0, -1.2, 0), V(fn(0, .62)) + V(0, -1.3, -3.2)], [.3, .75])], 0, .13)
		p.each('gold', [tube([V(fn(u, 1.0)) + V(0, -.05, .2) for u in np.linspace(0, 1, 60)], .3)], .14)
	def val(u, v):
		x = -15 + 30 * u
		sag = abs(math.sin(u * math.pi * 5))
		return (x, -3.0 - .8 * math.sin(v * math.pi) - .5 * math.cos(u * TAU * 15), H + .6 - v * (3.2 + 3.4 * sag))
	p.sheet('red', val, 160, 14)
	p.each('gold', [tube([V(val(u, 1)) + V(0, -.1, 0) for u in np.linspace(0, 1, 90)], .32)], .14)
	p.each('gold', [tube([(-15.6, -3, H + .7), (15.6, -3, H + .7)], .6)] + [ball((s * 15.8, -3, H + .7), 1.15) for s in (-1, 1)], .17)
	p.each('void', [cyl((0, -4.2, H - 4), (0, -4.9, H - 4), 4.0)], .2)
	p.rose((0, -5.2, H - 4), 4.0, t=.3)
	p.each('ghost', [ball((0, -5.3, H - 4), .8)], .12)
	return p


# ------------------------------------------------------------------ Spuren am Boden (Blick 208 x 97 Bildpunkte)
def wreck():
	p = Prop(31, height=8)
	p.floorshadow(0, 0, 9, 5)
	for i in range(5):
		p.each('plank' if i % 2 else 'wood', [box((-1 + p.u(-.8, .8), 3 - i * 1.7, 1.2 + i * .12), (6.6 + p.u(-1, .8), .72, .3), (0, 4, 6 + p.u(-3, 3)), .08)], .14)
	p.each('wood', [box((-5.6, 0, 1.0), (.55, 5, .4), (0, 0, 10)), box((3.8, 0, 1.9), (.55, 4.8, .4), (0, 0, 4)), tube([(-8, -3, .4), (5.5, 2, 2.6)], .42)], .14)
	p.wheel(7.4, 2.8, 1.6, 2.6, (.2, -.45, 1), 7)
	for i in range(11):
		a = i * 2.4
		p.each('apple' if i % 3 else 'orange', [ball((math.cos(a) * (3 + i * .55), -2.6 + math.sin(a) * 2.6, .75 + (1 if i < 3 else 0)), .78)], .13)
	p.snow(-3, 2.6, 1.9, 2, 1, .5)
	return p


def watch():
	"""Zerbrochene Taschenuhr, stehen geblieben bei XIII."""
	p = Prop(32, height=6)
	p.floorshadow(0, -.4, 9.4, 9)
	tilt = unit((.05, -.28, 1))
	c = V(1.5, 0, .8)
	a = unit(np.cross(tilt, (0, 1, 0)))
	b = np.cross(tilt, a)
	at = lambda x, y, z=0: c + a * x + b * y + tilt * z
	p.fuse('gold', [cyl(at(0, 0, -.7), at(0, 0, .9), 8, 8, .4), cyl(at(0, 0, .5), at(0, 0, 2), 6.9).cut()], 0, .2)
	p.each('cream', [cyl(at(0, 0, .2), at(0, 0, .6), 6.8)], .2)
	p.each('gold', [ring(at(0, 0, .8), tilt, 4.0, .12)], .1)
	for i in range(12):
		t = TAU * i / 12
		d = lambda r: at(math.sin(t) * r, math.cos(t) * r, .75)
		p.each('red' if i == 1 else 'iron', [tube([d(5.0), d(6.3)], .3 if i % 3 else .48)], .1)
	p.each('iron', [tube([at(0, 0, 1), at(.6, 4.8, 1)], [.42, .12]), tube([at(0, 0, 1), at(2.3, 2.3, 1)], [.5, .2])], .1)
	p.each('gold', [ball(at(0, 0, 1), .65)], .1)
	p.each('void', [tube([at(-6.7, 2.4, .8), at(-3.2, .6, .8), at(-3.8, -1.8, .8), at(-.6, -4, .8), at(-1.2, -6.7, .8)], [.12, .2, .16, .16, .06])], .08)
	k = at(-6.4, 6.4)
	p.each('gold', [ball(k, 1.25), ring(k + a * -1.5 + b * 1.5, tilt, 1.5, .32)], .13)
	for i in range(9):
		q = V(-6.8 - i * 1.05, 7.4 - i * .1 - 2.2 * math.sin(i * .75), .4)
		p.each('gold', [ring(q, (.2, .4, 1) if i % 2 else (.1, -1, .3), .8, .26)], .1)
	return p


def letters():
	p = Prop(33, height=5)
	p.floorshadow(0, 0, 9, 5.4, .45)
	for i, (x, y, r) in enumerate(((-5, 1.6, 24), (5.4, 2.2, -16), (-.6, -.4, 6), (4.6, -3, 30), (-5.4, -3.2, -20))):
		z = .25 + i * .3
		p.each('cream', [box((x, y, z), (3.5, 2.5, .14), (p.u(-4, 2), p.u(-4, 4), r), .05)], .13)
		R = euler(0, 0, r)
		w = lambda *q: V(x, y, z) + R @ V(q)
		if i == 2 or i == 4:
			p.each('plank', [tube([w(-3.4, 2.4, .3), w(0, -.3, .34), w(3.4, 2.4, .3)], .12)], .07)
			p.each('red', [cyl(w(0, -.3, .1), w(0, -.3, .65), .95, .85)], .1)
		else:
			p.each('iron', [box(w(0 if q < 3 else -.8, 1.6 - q * .85, .2), (2.7 if q < 3 else 1.9, .13, .1), (0, 0, r), .02) for q in range(4)], .07)
	p.fuse('bone', [tube([(6.5, -4.6, .9), (9, -.6, 1.5), (9.6, 3, 2)], [.14, .5, .1], ((1, 0, .2), .35))], 0, .1)
	return p


def glass():
	p = Prop(34, rim='a0e0ff', height=5)
	mats = ['water', 'red', 'violet', 'orange', 'teal', 'green']
	for i in range(34):
		a, r = i * 2.4, math.sqrt((i + .6) / 34)
		x, y = math.cos(a) * r * 10.5, math.sin(a) * r * 6.2
		s = p.u(.7, 1.7) * (1.2 - .4 * r)
		p.each(mats[i % 6], [cyl((x, y, .15), (x + p.u(-.2, .2), y + p.u(-.2, .2), .55), s, s * .9, .03, 3 + i % 2)], .1)
	p.each('iron', [tube([(-5, 1, .4), (-1.5, 2.6, .5), (2.4, 1.2, .5)], .22), tube([(-1.5, 2.6, .5), (-.5, -2.6, .4)], .22), tube([(3.6, -2.6, .4), (6.8, -.4, .5)], .22)], .09)
	return p


def tracks():
	"""Pfotenspur im Schnee."""
	p = Prop(35, height=4)
	for i in range(6):
		x, y = -9.5 + i * 3.8, (1.6 if i % 2 else -1.8) + .3 * i
		p.fuse('snow', [ball((x, y, 0), (1.75, 1.6, .35)), ball((x - .2, y, .4), (.75, .72, .5)).cut()] + [ball((x + .95 * math.cos(q) + .1, y + .95 * math.sin(q), .4), (.36, .3, .45)).cut() for q in (-.9, -.3, .3, .9)], .15, .09)
		p.each('dark', [ball((x - .2, y, .0), (.72, .7, .16))] + [ball((x + .95 * math.cos(q) + .1, y + .95 * math.sin(q), .0), (.34, .28, .16)) for q in (-.9, -.3, .3, .9)], .07)
	return p


# ------------------------------------------------------------------ Domplatz
def chest(p):
	"""Steinsockel der Grabmäler am Domplatz."""
	p.floorshadow(0, 8.4, 16, 10.5)
	p.each('dark', [box((0, 8.4, 1.0), (14, 8.6, 1.0), bevel=.3), box((0, 8.4, 2.5), (13.2, 7.9, .6), bevel=.25)], .2)
	prims = [box((0, 8.4, 9), (12.2, 7.0, 6.2), bevel=.2)]
	for i in range(5):
		prims.append(arch(-9.4 + i * 4.7, 4.6, 1.65, 4.6, 1.2, 1.5).cut())
	p.fuse('stone', prims, 0, .19)
	p.each('pale', [tube([(-11.75 + i * 4.7, .95, 3.2), (-11.75 + i * 4.7, .95, 14.6)], .42) for i in range(6)], .14)
	p.each('stone', [box((0, 8.4, 15.6), (13.4, 8.2, .7), bevel=.25)], .2)
	p.each('gold', [box((0, .1, 15.6), (13, .2, .2), bevel=.05)], .11)
	p.each('dark', [box((0, 8.4, 17.0), (12.6, 7.4, .9), bevel=.45)], .2)


def tomb():
	"""Hochgrab mit liegendem Ritter und Trauernden in den Nischen."""
	p = Prop(41, height=22)
	chest(p)
	for i in range(5):
		x = -9.4 + i * 4.7
		p.fuse('pale', [cyl((x, 1.7, 4.6), (x, 1.7, 9), 1.15, .6, .2), ball((x, 1.6, 9.7), (.62, .62, .72)), tube([(x - .7, 1.4, 8.4), (x, .7, 7.4), (x + .7, 1.4, 8.4)], .3)], .25, .13)
	z = 17.9
	p.each('red', [box((-9, 8.4, z + .7), (2.4, 3.6, .8), bevel=.6)], .17)
	p.fuse('pale', [ball((-8.6, 8.4, z + 2.5), (1.6, 1.5, 1.6)), tube([(-6.4, 8.4, z + 1.5), (-1.4, 8.4, z + 1.8), (2.4, 8.4, z + 1.3)], [2.3, 2.5, 1.9], ((0, 0, 1), .75)), tube([(2, 7.1, z + 1.1), (9.6, 7.2, z + .9)], [1.4, .9]), tube([(2, 9.7, z + 1.1), (9.6, 9.6, z + .9)], [1.4, .9]), tube([(9.4, 7.2, z + 1), (9.9, 7.1, z + 2.5)], [.9, .5]), tube([(9.4, 9.6, z + 1), (9.9, 9.7, z + 2.5)], [.9, .5]), tube([(-5.6, 5.9, z + 1.7), (-3, 5.7, z + 2.4), (-1.8, 7.9, z + 4)], [1.0, .9, .6]), tube([(-5.6, 10.9, z + 1.7), (-3, 11, z + 2.4), (-1.8, 8.9, z + 4)], [1.0, .9, .6])], .35, .16)
	p.fuse('iron', [tube([(-3, 8.4, z + 4.4), (8.6, 8.4, z + 3.2)], [.55, .16], ((0, 1, 0), .4)), tube([(-2, 6.4, z + 4.3), (-2, 10.4, z + 4.3)], .32)], 0, .12)
	p.each('gold', [ball((-3.6, 8.4, z + 4.5), .55)], .1)
	for s in (-1, 1):
		p.candles(s * 11.3, 3.2, z, (2.4, 1.5), 1.2)
	p.snow(4.6, 14.4, z - .2, 5, 1.1, .7)
	p.snow(-12.4, 9, 16.3, 1, 3, .6, 4)
	return p


def brazier():
	"""Feuerbecken: gleicher Sockel, warmes Licht in den Nischen, Glutkorb obenauf."""
	p = Prop(42, rim='ff9040', height=22)
	chest(p)
	p.each('lamp', [arch(-9.4 + i * 4.7, 4.7, 1.6, 4.5, 2.2, .3) for i in range(5)], .16)
	p.each('iron', [tube([(-9.4 + i * 4.7, 1.6, 4.6), (-9.4 + i * 4.7, 1.6, 11)], .2) for i in range(5)] + [tube([(-11 + i * 4.7, 1.6, 7.6), (-7.8 + i * 4.7, 1.6, 7.6)], .2) for i in range(5)], .1)
	c = (0, 8.4)
	z = 17.6
	p.fuse('iron', [ball((*c, z + 2.6), (10, 6.2, 3)), box((*c, z + 5.6), (12, 9, 3)).cut(), ball((*c, z + 3.0), (9, 5.4, 2.6)).cut()], 0, .19)
	p.fuse('ember', [ball((*c, z + 1.7), (8.8, 5.2, 1.2))] + [ball((p.u(-7, 7), 8.4 + p.u(-3.4, 3.4), z + 2.3), p.u(.8, 1.5)) for _ in range(26)], .15, .17)
	rim = [(math.cos(a) * 9.8, 8.4 + math.sin(a) * 6.0, z + 2.7) for a in np.linspace(0, TAU, 37)]
	p.each('gold', [tube(rim, .42)], .14)
	for i in range(14):
		a = TAU * i / 14
		q = V(math.cos(a) * 9.8, 8.4 + math.sin(a) * 6.0, z + 2.7)
		p.each('iron', [spike(q, q + V(math.cos(a) * .9, math.sin(a) * .6, 2.2), .42)], .12)
	return p


# ------------------------------------------------------------------ Laternenhof (Ursprung = Mitte des Fußes)
def lamp():
	p = Prop(51, height=34)
	p.fuse('stone', [box((0, 0, 1), (3.5, 3.5, 1), (0, 0, 45), .25), box((0, 0, 3.4), (2.5, 2.5, 1.6), (0, 0, 45), .25, -.15)], 0, .16)
	p.fuse('iron', [cyl((0, 0, 5), (0, 0, 6.4), 1.7, 1.0, .1, 8), cyl((0, 0, 6), (0, 0, 24.5), .72, .5, .05, 8), ball((0, 0, 9), .95), cyl((0, 0, 14.6), (0, 0, 15.6), 1.0, 1.0, .1, 8), ball((0, 0, 23), .95)], .1, .13)
	p.each('gold', [ring((0, 0, 6.5), (0, 0, 1), 1.0, .25), ring((0, 0, 15.1), (0, 0, 1), 1.0, .22), ring((0, 0, 24.3), (0, 0, 1), .85, .26)], .09)
	for s in (-1, 1):
		p.fuse('iron', [tube([(0, 0, 20), (s * 1.8, 0, 20.4), (s * 3.1, 0, 21.8), (s * 2.9, 0, 23.4), (s * 1.9, 0, 23.4), (s * 1.9, 0, 22.4)], [.34, .34, .3, .27, .24, .16])], 0, .1)
		p.each('gold', [ball((s * 3.2, 0, 21.6), .42)], .09)
	p.lantern(0, 0, 24.7, 1.75, 'lamp', 'iron')
	p.flame(0, -1.9, 26, .1)
	p.each('gold', [spike((0, 0, 33), (0, 0, 35.6), .4)], .1)
	p.snow(0, 0, 30.9, 1.6, 1.6, .9, 4)
	p.snow(1.9, 0, 2, 1.0, 1.2, .5, 4)
	p.snow(-1.6, .8, 5, .8, .8, .45, 4)
	return p


def gargoyle():
	p = Prop(52, height=27)
	p.fuse('dark', [box((0, 0, .9), (6, 6, .9), (0, 0, 45), .25)], 0, .18)
	p.fuse('stone', [box((0, 0, 2.6), (5, 5, .9), (0, 0, 45), .25), box((0, 0, 7.4), (3.9, 3.9, 4.2), (0, 0, 45), .2)] + [box((s * 2.95, -2.95, 7.2), (1.7, .6, 2.7), (0, 0, s * 45), .5).cut() for s in (-1, 1)], 0, .17)
	p.each('stone', [box((0, 0, 11.9), (4.8, 4.8, .55), (0, 0, 45), .2)], .16)
	p.each('dark', [box((s * 2.55, -2.55, 7.2), (1.3, .3, 2.2), (0, 0, s * 45), .1) for s in (-1, 1)], .14)
	z = 12.4
	# kauernder Körper, Kopf nach rechts vorn
	p.fuse('statue', [tube([(-.6, 1.6, z + 2.6), (0, .4, z + 5.6), (.5, -.9, z + 8)], [2.7, 2.6, 2.0]), tube([(-2, .4, z + 2.8), (-3.4, -1.7, z + 3.8), (-2.8, -2.2, z + .7)], [1.8, 1.4, .8]), tube([(2, .2, z + 2.8), (3.7, -1.5, z + 3.8), (3.0, -2.4, z + .7)], [1.8, 1.4, .8]), tube([(-1.6, -.8, z + 7.2), (-2.0, -3.0, z + 4.4), (-1.2, -3.6, z + .8)], [1.2, .9, .7]), tube([(1.9, -.9, z + 7.2), (2.2, -3.1, z + 4.4), (1.3, -3.7, z + .8)], [1.2, .9, .7]), tube([(-.8, 3, z + 1.6), (-4, 2.6, z + 1), (-5.2, .4, z + .8), (-4.6, -1.4, z + .2)], [1, .6, .45, .2])], .7, .17)
	h = V(1.2, -2.2, z + 9.6)
	p.fuse('statue', [ball(h, (1.9, 2.0, 1.8)), ball(h + V(.5, -1.7, -.6), (1.15, 1.4, .95)), tube([h + V(-1.2, -1.3, .75), h + V(.3, -1.9, .5), h + V(1.7, -1.2, .85)], .42), spike(h + V(1.4, .4, .8), h + V(3.6, 1.0, 1.3), .75), spike(h + V(-1.4, .4, .8), h + V(-3.6, 1.0, 1.3), .75), ball(h + V(.6, -2.9, -1.15), (.8, .7, .28)).cut()], .4, .13)
	p.each('dark', [spike(h + V(s * .9, -.2, 1.4), h + V(s * 2.6, .7, 4.2), .62, (s * .5, 0, 0)) for s in (-1, 1)], .11)
	p.each('ghost', [ball(h + V(.2 + s * .85, -1.82, .2), (.36, .26, .22)) for s in (-1, 1)], .06)
	for s in (-1, 1):
		root = V(s * 1.4, 1.6, z + 7.6)
		tip = V(s * 6.6, 3.4, z + 17)
		low = [V(s * 9.4, 3.8, z + 9), V(s * 7.2, 3.2, z + 4.6), V(s * 4.2, 2.6, z + 2.6)]
		p.fuse('statue', [tube([root, V(s * 3.6, 2.4, z + 13), tip], [.85, .7, .3])], .1, .14)
		p.each('statue', [tube([V(s * 3.6, 2.4, z + 13), q], [.45, .15]) for q in low + [tip + V(s * 1.6, .2, -3)]], .12)
		def skin(u, v, s=s, tip=tip, low=low, root=root):
			rim = [tip, tip + V(s * 1.6, .2, -3)] + low + [root + V(0, 0, -3)]
			f = u * (len(rim) - 1)
			i = min(int(f), len(rim) - 2)
			e = rim[i] + (rim[i + 1] - rim[i]) * (f - i)
			k = V(s * 3.6, 2.4, z + 13)
			e = e + (k - e) * .16 * math.sin(math.pi * (f - i))
			return k + (e - k) * v + V(0, .4 * math.sin(math.pi * v), 0)
		p.sheet('stone', skin, 40, 10)
	p.each('dark', [spike((x, y, z + .7), (x * 1.05, y - 1.1, z), .3) for x, y in ((-3.3, -2.6), (-2.6, -2.8), (3.4, -2.8), (2.7, -3), (-1.5, -4), (-.8, -4), (1, -4.1), (1.7, -4.1))], .08)
	p.ivy([(-4.4, -1.4, 2), (-3.2, -2.6, 6), (-3.8, -1.9, 10)], 22)
	p.snow(-.4, .8, z + 7.6, 1.5, 1.2, .8)
	p.snow(3.7, 0, 12.4, 1.5, 1.5, .6)
	p.snow(-3.9, -1, 3.5, 1.1, 1.6, .5)
	return p


def carriage():
	"""Kutsche, schräg von vorn. Fahrtrichtung vor der Drehung: -x."""
	p = Prop(53, height=24)
	for x, r in ((-8.4, 3.8), (7.2, 4.9)):
		for s in (-1, 1):
			p.wheel(x, s * 5.6, r, r, (0, s, 0), 10, 'red', 'gold', .42)
		p.each('iron', [tube([(x, -5.2, r), (x, 5.2, r)], .42)], .14)
	p.each('iron', [tube([(-10.5, s * 2.6, 5), (-6, s * 2.6, 4.6), (4, s * 2.6, 4.8), (9.8, s * 2.6, 7.2)], .42) for s in (-1, 1)], .14)
	# Kabine
	cab = lambda g, zz0=6.0, zz1=17.5: tubebox(1.8, 0, zz0, zz1, 6.0 + g, 3.9 + g)
	p.fuse('dark', [cab(0)] + [box((x, -4.2, 14), (1.7, .9, 2.4), bevel=.3).cut() for x in (-1.4, 5.0)] + [box((-4.6, 0, 14), (.9, 2.4, 2.4), bevel=.3).cut()], 0, .18)
	p.each('lamp', [box((x, -3.4, 14), (1.65, .15, 2.35)) for x in (-1.4, 5.0)], .14)
	p.each('teal', [box((-3.9, 0, 14), (.15, 2.3, 2.3))], .14)
	for x in (-1.4, 5.0):
		p.fuse('red', [tube([(x + s * 1.4, -3.75, 16.2), (x + s * 1.15, -3.75, 14), (x + s * 1.5, -3.75, 11.8)], [.55, .3, .4]) for s in (-1, 1)] + [tube([(x - 1.5, -3.75, 16.1), (x, -3.8, 15.4), (x + 1.5, -3.75, 16.1)], .35)], .1, .1)
	frame = []
	for x in (-4.3, 1.8, 7.9):
		frame.append(tube([(x, -4.1, 6.4), (x, -4.1, 17.2)], .17))
	for zz in (6.6, 11.2, 17.1):
		frame.append(tube([(-4.3, -4.1, zz), (7.9, -4.1, zz)], .17))
		frame.append(tube([(-4.4, -4.0, zz), (-4.4, 4.0, zz)], .17))
	p.fuse('gold', frame, .05, .1)
	p.each('red', [box((x, -4.05, 8.9), (2.5, .2, 1.8), bevel=.12) for x in (-1.25, 4.85)] + [box((-4.35, 0, 8.9), (.2, 3.3, 1.8), bevel=.12)], .13)
	p.rose((4.85, -4.4, 8.9), 1.35, t=.13)
	p.rose((-1.25, -4.4, 8.9), 1.35, t=.13)
	p.each('gold', [ball((1.2, -4.5, 12), .32)], .08)
	# Dach
	p.fuse('dark', [box((1.8, 0, 18.1), (7.0, 4.8, .6), bevel=.4), ball((1.8, 0, 18.4), (6.6, 4.4, 1.7))], .3, .18)
	p.each('gold', [tube([(-5.1, -4.8, 18.2), (8.7, -4.8, 18.2)], .28), tube([(-5.1, -4.8, 18.2), (-5.1, 4.8, 18.2)], .28)] + [spike((x, y, 18.4), (x, y, 20.6), .42) for x, y in ((-5.1, -4.8), (8.7, -4.8), (-5.1, 4.8), (8.7, 4.8), (1.8, -4.8))], .11)
	# Kutschbock
	p.fuse('wood', [box((-9.3, 0, 7.6), (2.6, 3.3, .5), bevel=.2), box((-12.4, 0, 7.2), (1.5, 3.3, .3), (0, 28, 0), .1), box((-6.9, 0, 8.6), (.4, 3.2, 1.6), bevel=.15)], .1, .16)
	p.each('red', [box((-9.0, 0, 9.0), (2.2, 3.1, .95), bevel=.7), box((-6.7, 0, 11.3), (.7, 3.1, 1.9), (0, 10, 0), .55)], .15)
	p.each('gold', [tube([(-11.2, -3.3, 8), (-11.4, -3.3, 10), (-7, -3.3, 11)], .22)], .1)
	for y in (-4.9, 4.6):
		p.each('iron', [tube([(-4.8, y * .85, 12.2), (-5.6, y, 12.4)], .25)], .1)
		p.lantern(-5.7, y, 12.6, .95, 'lamp', 'gold')
	p.each('iron', [box((1.8, -5.4, 4.6), (1.5, .8, .2)), tube([(1.8, -4.4, 6), (1.8, -5.3, 4.6)], .2)], .1)
	p.snow(4.6, 1, 19.6, 3.4, 2.6, .8)
	p.snow(-2.4, -1.2, 19.4, 1.9, 1.7, .6)
	for x, r in ((-8.4, 3.8), (7.2, 4.9)):
		p.snow(x, -5.6, r * 2 + .2, 1.3, .55, .4, 3)
	return p


def tubebox(x, y, z0, z1, w, d):
	return box((x, y, (z0 + z1) / 2), (w, d, (z1 - z0) / 2), bevel=.7)


def fountain():
	p = Prop(54, height=32)
	def basin(r0, z, h, rim, wall=1.0, lobes=8, depth=.08):
		def body(P):
			a = np.arctan2(P[:, 1], P[:, 0])
			r = np.hypot(P[:, 0], P[:, 1]) / (1 + depth * np.abs(np.cos(a * lobes / 2)))
			t = np.clip((P[:, 2] - z) / h, 0, 1)
			R = r0 * (.86 + .14 * t)
			return np.maximum(np.maximum(r - R, z - P[:, 2]), P[:, 2] - z - h)
		def hollow(P):
			a = np.arctan2(P[:, 1], P[:, 0])
			r = np.hypot(P[:, 0], P[:, 1]) / (1 + depth * np.abs(np.cos(a * lobes / 2)))
			return np.maximum(r - r0 + wall, z + h * .45 - P[:, 2])
		R = r0 * (1 + depth) + .5
		p.fuse('stone', [Prim(body, (-R, -R, z), (R, R, z + h)), Prim(hollow, (-R, -R, z), (R, R, z + h + 1)).cut()], 0, .2)
		pts = []
		for a in np.linspace(0, TAU, 97):
			q = (r0 - wall * .4) * (1 + depth * abs(math.cos(a * lobes / 2)))
			pts.append((math.cos(a) * q, math.sin(a) * q, z + h))
		p.each('pale', [tube(pts, wall * .62)], .17)
		def water(P):
			a = np.arctan2(P[:, 1], P[:, 0])
			r = np.hypot(P[:, 0], P[:, 1]) / (1 + depth * np.abs(np.cos(a * lobes / 2)))
			return np.maximum(r - r0 + wall * .8, np.abs(P[:, 2] - z - h * .72) - .25)
		p.each('water', [Prim(water, (-R, -R, z + h * .72 - .3), (R, R, z + h * .72 + .3))], .2)
	basin(12.6, 0, 5.6, 1, 1.3)
	for i in range(16):
		a = TAU * (i + .5) / 16
		q = 12.6 * (.93 + .08 * abs(math.cos(a * 4)))
		if math.sin(a) < .35:
			p.each('dark', [ball((math.cos(a) * q, math.sin(a) * q, 2.7), (1.1, .5, 1.6), (0, 0, math.degrees(a) + 90))], .15)
	for a in np.arange(8) * TAU / 8 + TAU / 16 * 0 + TAU / 16:
		q = 12.9
		p.each('gold', [ball((math.cos(a) * q, math.sin(a) * q, 5.0), .55)], .11)
	p.fuse('stone', [cyl((0, 0, 2), (0, 0, 9), 3.4, 2.4, .2, 8), cyl((0, 0, 8.6), (0, 0, 9.6), 2.6, 4.4, .2, 8)], .1, .18)
	basin(6.6, 9.2, 2.6, 1, .8, 6)
	for i in range(6):
		a = TAU * i / 6 - TAU / 4
		c, s = math.cos(a), math.sin(a)
		p.fuse('water', [tube([(c * 6.4, s * 6.4, 11.4), (c * 7.7, s * 7.7, 10.8), (c * 8.3, s * 8.3, 8), (c * 8.5, s * 8.5, 4.4)], [.6, .75, .7, .95], ((c, s, 0), .5)), ball((c * 8.5, s * 8.5, 4.4), (1.5, 1.5, .4))], .3, .14)
	p.fuse('stone', [cyl((0, 0, 11), (0, 0, 14.6), 3.0, 2.5, .2, 8), cyl((0, 0, 14.4), (0, 0, 15.2), 3.3, 3.1, .15, 8)], 0, .17)
	# trauernder Engel
	z = 15.2
	p.fuse('pale', [cyl((0, .2, z), (0, .2, z + 5), 3.1, 2.1, .4), tube([(-1.2, .2, z + 3.2), (-1.3, -2.4, z + 3.4), (-1.2, -2.6, z + .2)], [1.4, 1.3, 1.3]), tube([(1.2, .2, z + 3.2), (1.3, -2.4, z + 3.4), (1.2, -2.6, z + .2)], [1.4, 1.3, 1.3]), tube([(0, .3, z + 4), (0, -.2, z + 7.4)], [1.7, 1.6]), tube([(-1.5, -.1, z + 7.6), (-1.9, -1.8, z + 5.4), (-.5, -2.3, z + 8.4)], [.75, .6, .5]), tube([(1.5, -.1, z + 7.6), (1.9, -1.8, z + 5.4), (.5, -2.3, z + 8.4)], [.75, .6, .5])], .5, .16)
	p.fuse('pale', [ball((0, -1.2, z + 9.6), (1.35, 1.4, 1.5)), ball((0, -.4, z + 10), (1.55, 1.4, 1.5))], .3, .13)
	p.each('gold', [ring((0, -.4, z + 12.2), (0, -.35, 1), 1.7, .2)], .09)
	for s in (-1, 1):
		k = V(s * 1.0, 1.4, z + 7.6)
		# Schwungfedern, darüber kurze Deckfedern
		for n, long, r, y0 in ((11, 9.4, .95, 1.2), (8, 5.4, .95, .7)):
			for i in range(n):
				q = i / (n - 1)
				a = math.radians(78 - q * 138)
				L = long * (1 - .38 * q ** 1.5)
				e = k + V(s * (1.4 + math.cos(a) * L * .72), y0, math.sin(a) * L + 1.6 * (1 - q))
				m = k + (e - k) * .55 + V(s * .9 * (1 - q), y0 - 1.1, .5)
				p.each('pale', [tube([k, m, e], [.5, r, .32], ((0, 1, 0), .35))], .14)
	p.snow(0, -.2, z + 11.2, 1.0, 1.0, .5, 4)
	p.snow(9.8, 6.2, 5.9, 2, 1.8, .6)
	p.snow(-11.6, 1.4, 5.9, 1.0, 2.2, .6)
	p.snow(4.2, 4.4, 12.0, 1.6, 1.4, .5)
	return p


# ------------------------------------------------------------------ Stationen im Laternenhof
def bell():
	p = Prop(61, rim='4a86b0', height=26)
	p.floorshadow(0, 0, 13, 6.5)
	for s in (-1, 1):
		p.each('stone', [box((s * 10.6, 0, 1.1), (2.3, 3.6, 1.1), bevel=.3)], .17)
		p.each('wood', [box((s * 10.6, 0, 12.6), (.95, .95, 11.6)), tube([(s * 10.2, 0, 15), (s * 5.6, 0, 22.4)], .62), tube([(s * 10.6, -3.4, 1.8), (s * 10.6, -.6, 10)], .55)], .16)
		p.each('gold', [box((s * 10.6, 0, z), (1.2, 1.2, .4), bevel=.12) for z in (3.4, 13.5, 21.6)] + [spike((s * 10.6, 0, 25), (s * 10.6, 0, 28), .75)], .12)
	p.each('wood', [box((0, 0, 23.6), (13, 1.1, 1.2), bevel=.2)], .17)
	p.each('iron', [box((s * 1.9, 0, 23.6), (.4, 1.4, 1.5)) for s in (-1, 1)], .12)
	def shell(P, o=0.0):
		z = np.clip((P[:, 2] - 5.4) / 15.4, 0, 1)
		prof = 7.6 - 3.3 * np.clip(z / .32, 0, 1) ** .55 - 1.2 * np.clip((z - .32) / .5, 0, 1) - 3.0 * np.clip((z - .8) / .2, 0, 1) ** 2.2
		return np.maximum(np.maximum((np.hypot(P[:, 0], P[:, 1]) - prof + o) * .8, 5.4 - P[:, 2]), P[:, 2] - 20.8)
	p.fuse('gold', [Prim(shell, (-7.8, -7.8, 5.4), (7.8, 7.8, 20.8)), Prim(lambda P: np.maximum(shell(P, .9), -99), (-7, -7, 5), (7, 7, 20)).cut()], 0, .18)
	for z, r in ((5.6, 7.25), (6.9, 6.7), (8.9, 5.0), (17.6, 3.2)):
		p.each('gold', [ring((0, 0, z), (0, 0, 1), r, .3)], .12)
	p.fuse('iron', [tube([(0, 0, 12), (.4, 0, 5.4)], .45), ball((.4, -.2, 4.6), 1.35)], .1, .14)
	p.fuse('gold', [ring((0, 0, 21.8), (0, 1, 0), 1.2, .5)], 0, .12)
	p.fuse('ghost', [spike((0, -4.5, 13), V(0, -4.5, 13) + V(math.cos(t) * r, 0, math.sin(t) * r), .45) for t, r in ((0, 1.3), (TAU / 4, 2.4), (TAU / 2, 1.3), (TAU * .75, 2.4))], .1, .1)
	p.snow(-6, 0, 24.7, 3, 1.1, .7)
	return p


def rack():
	"""Waffenständer. Die gewählte Waffe zeichnet das Spiel davor."""
	p = Prop(62, rim='4a86b0', height=20)
	p.floorshadow(0, 0, 13, 6)
	p.each('stone', [box((s * 10, 0, .8), (2, 3.4, .8), bevel=.25) for s in (-1, 1)], .16)
	p.fuse('red', [box((0, 1.2, 10.4), (9, .3, 7.2), bevel=.1)], 0, .16)
	p.each('wood', [box((s * 10, .6, 10.4), (.85, .85, 9.6)) for s in (-1, 1)] + [box((0, .3, z), (11.6, .7, .8)) for z in (4, 17.6)], .16)
	p.each('gold', [box((s * 10, .6, z), (1.1, 1.1, .35), bevel=.1) for s in (-1, 1) for z in (2.6, 12, 19)] + [spike((s * 10, .6, 20), (s * 10, .6, 22.6), .7) for s in (-1, 1)], .12)
	p.each('gold', [tube([(s * 8.4, .7, 4.8), (s * 8.4, .7, 16.6)], .22) for s in (-1, 1)] + [tube([(-8.4, .7, z), (8.4, .7, z)], .22) for z in (4.9, 16.6)], .1)
	p.rose((0, .4, 19.6), 1.9, t=.2)
	p.each('gold', [tube([(x, -.4, 4.4), (x, -1.4, 4.4), (x, -1.5, 5.4)], .28) for x in (-6, -2, 2, 6)], .1)
	p.snow(4.5, .4, 18.3, 2.6, .9, .6)
	return p


def gate():
	"""Astrolabium, das die Nacht beginnt."""
	p = Prop(63, rim='4a86b0', height=26)
	p.floorshadow(0, 0, 10, 6)
	p.fuse('stone', [cyl((0, 0, 0), (0, 0, 1.4), 7.4, 7, .25, 8), cyl((0, 0, 1.4), (0, 0, 2.6), 5.4, 5, .2, 8)], 0, .18)
	p.fuse('iron', [cyl((0, 0, 2.6), (0, 0, 5.4), 2.6, 1.0, .15, 8), ball((0, 0, 5.6), 1.4)], .2, .15)
	c = V(0, 0, 15.6)
	p.each('gold', [ring(c, (0, -1, 0), 9.4, .75), ring(c, (.55, -1, .25), 7.4, .42), ring(c, (-.8, -1, -.5), 6.2, .36)], .16)
	p.each('ghost', [ball(c, 2.1)], .14)
	p.fuse('ghost', [spike(c, c + V(math.cos(t) * r, -.4, math.sin(t) * r), .7) for i, t in enumerate(np.arange(8) * TAU / 8) for r in ((5.2,) if i % 2 == 0 else (3.4,))], .1, .12)
	for i in range(13):
		a = TAU * i / 13 + TAU / 4
		q = c + V(math.cos(a) * 9.4, -.9, math.sin(a) * 9.4)
		p.each('ghost' if i == 0 else 'iron', [ball(q, .8 if i == 0 else .5)], .1)
	p.each('gold', [spike((s * 9.6, 0, 15.6), (s * 12.4, 0, 15.6), .8) for s in (-1, 1)] + [spike((0, 0, 25), (0, 0, 28.4), .85)], .13)
	return p



# ------------------------------------------------------------------ Begegnungen
def well():
	"""Ziehbrunnen, aus dem etwas zurückschaut."""
	p = Prop(81, rim='c04060', height=24)
	p.floorshadow(0, 6, 13, 8)
	for row in range(4):
		for i in range(14):
			a = TAU * (i + .5 * (row % 2)) / 14
			x, y = math.cos(a) * 7.2, math.sin(a) * 6.4
			p.each('dark' if (i * 7 + row * 5) % 6 == 0 else 'stone', [box((x, y + 7, .9 + row * 1.8), (1.55, 1.1, .85), (0, 0, math.degrees(math.atan2(y, x)) + 90), .3)], .18)
	p.each('pale', [tube([(math.cos(a) * 7.4, 7 + math.sin(a) * 6.6, 7.4) for a in np.linspace(0, TAU, 49)], 1.0, ((0, 0, 1), .75))], .17)
	p.each('void', [cyl((0, 7, 6.2), (0, 7, 7.0), 6.5, None, .1, flat=.9)], .2)
	p.each('apple', [ball((s * 1.5, 6.4, 7.1), (.95, .5, .3), (0, s * 12, 0)) for s in (-1, 1)], .1)
	p.each('ember', [ball((s * 1.5, 6.2, 7.25), (.6, .32, .25)) for s in (-1, 1)], .08)
	for s in (-1, 1):
		p.each('wood', [box((s * 8.2, 7.4, 9), (.7, .8, 9), bevel=.15)], .15)
	p.each('wood', [tube([(-9.4, 7.4, 17.4), (9.4, 7.4, 17.4)], .8)], .15)
	p.fuse('plank', [tube([(-1.6, 7.4, 17.4), (1.6, 7.4, 17.4)], 1.25)], 0, .14)
	p.chain((3.9, 6.4, 16.6), (3.9, 6.4, 13.2), 8, .36)
	p.fuse('wood', [cyl((3.9, 6.4, 9.8), (3.9, 6.4, 12.4), 1.2, 1.55, .1, 12), cyl((3.9, 6.4, 11.8), (3.9, 6.4, 13), 1.25).cut()], 0, .12)
	p.each('iron', [ring((3.9, 6.4, 10.4), (0, 0, 1), 1.32, .15), ring((3.9, 6.4, 11.9), (0, 0, 1), 1.5, .15)], .1)
	p.candles(-10.4, 2.4, 0, (3.2, 2.0, 2.6), 1.4)
	p.candles(10.4, 2.4, 0, (2.2, 3.4), 1.4)
	p.snow(-5.4, 11, 8.2, 2.0, 1.3, .6)
	p.snow(-5.6, 7.4, 18.2, 2.4, .8, .5)
	p.ivy([(-7.6, 2.4, .5), (-6.8, 1.6, 4), (-7.8, 3.4, 7.5), (-8.4, 6.6, 12)], 30)
	return p


def feast():
	"""Gedeckter Tisch für zwei, mitten im Schnee."""
	p = Prop(82, rim='ff4a6a', height=20)
	p.floorshadow(0, 6, 15, 8)
	for s in (-1, 1):		# Hochlehner
		p.fuse('dark', [box((s * 11, 7, 3.6), (2.3, 2.6, .6), bevel=.2), box((s * 12.9, 7, 8.4), (.55, 2.6, 7.4), (0, s * 4, 0), .3)] + [box((s * x, y, 1.5), (.4, .4, 1.7), bevel=.1) for x in (9.2, 12.8) for y in (5, 9)], .1, .16)
		p.each('red', [box((s * 11, 6.9, 4.5), (2.1, 2.4, .5), bevel=.4), box((s * 12.2, 7, 9.4), (.35, 2.0, 5.0), (0, s * 4, 0), .3)], .14)
		p.each('gold', [spike((s * 13.4, y, 15.6), (s * 13.6, y, 18), .5) for y in (4.6, 9.4)], .11)
	def cloth(u, v):
		a = TAU * u
		c, s = math.cos(a), math.sin(a)
		q = max(abs(c), abs(s)) ** .55
		k = min(v / .45, 1)
		drop = max(0, (v - .45) / .55)
		f = 1 + .07 * drop * math.sin(a * 11)
		return (c / q * 8.6 * k * f, 7 + s / q * 5.2 * k * f, 8.6 - drop * 7.4)
	p.sheet('cream', cloth, 110, 24)
	p.sheet('red', lambda u, v: (-2.2 + 4.4 * u, 12.4 - 11.2 * min(v / .7, 1) - .3 * max(0, v - .7), 8.85 - 5.4 * max(0, (v - .7) / .3)), 10, 24)
	for s in (-1, 1):		# Gedecke
		x = s * 5.7
		p.each('pale', [cyl((x, 6.6, 8.7), (x, 6.6, 8.95), 1.9, 2.1)], .1)
		p.each('gold', [ring((x, 6.6, 9.0), (0, 0, 1), 2.0, .13), ball((x, 6.6, 9.2), (.9, .9, .5))], .08)
		p.each('iron', [tube([(x + q * 2.6, 5.4, 8.9), (x + q * 2.6, 8.2, 8.9)], .16) for q in (-1, 1)], .08)
		p.fuse('gold', [cyl((x - s * 1.6, 9.6, 8.7), (x - s * 1.6, 9.6, 8.95), .75), cyl((x - s * 1.6, 9.6, 8.9), (x - s * 1.6, 9.6, 10.6), .16), cyl((x - s * 1.6, 9.6, 10.5), (x - s * 1.6, 9.6, 12.0), .45, .85)], .1, .09)
		p.each('apple', [cyl((x - s * 1.6, 9.6, 11.9), (x - s * 1.6, 9.6, 12.12), .72)], .08)
	# Armleuchter und Karaffe
	p.fuse('gold', [cyl((0, 8, 8.7), (0, 8, 9.2), 1.4, .8), cyl((0, 8, 9), (0, 8, 14.4), .32)] + [tube([(0, 8, 11.4), (s * 1.8, 8, 11), (s * 2.7, 8, 12.8)], .25) for s in (-1, 1)], .15, .1)
	for x, z in ((0, 14.4), (-2.7, 12.9), (2.7, 12.9)):
		p.candle(x, 8, z, 1.9, .36)
	p.fuse('red', [cyl((-1.6, 4.4, 8.7), (-1.6, 4.4, 11.0), 1.15, .75, .4), cyl((-1.6, 4.4, 10.8), (-1.6, 4.4, 12.4), .35, .5)], .3, .1)
	p.each('apple', [ball((1.4 + .8 * i, 4.2 + .4 * (i % 2), 9.4), .62) for i in range(3)], .09)
	p.snow(-11, 7, 5.1, 1.3, 1.6, .4)
	return p

# Name: (Funktion, Maßstab, halbe Breite, über Fußpunkt, unter Fußpunkt, Drehung). Maße in Spielpixeln.
BLOCK = (8.0, 160, 280, 24, 0)
STATION = (7.6, 160, 280, 24, 0)
FLOOR = (7.6, 104, 58, 39.5, 0)
CATALOG = {
	'district/ruin': (ruin, *BLOCK), 'district/alley': (alley, *BLOCK), 'district/books': (books, *BLOCK),
	'district/market': (market, *BLOCK), 'district/ossuary': (ossuary, *BLOCK), 'district/grave': (grave, *BLOCK),
	'district/event': (event, *STATION), 'district/rest': (rest, *STATION), 'district/shop': (shop, *STATION), 'district/treasure': (treasure, *STATION),
	'district/well': (well, *STATION), 'district/feast': (feast, *STATION),
	'district/canopy': (canopy, 8.4, 160, 270, 34, 0),
	'district/wreck': (wreck, *FLOOR), 'district/watch': (watch, 5.0, 104, 56, 41.5, 0), 'district/letters': (letters, *FLOOR), 'district/glass': (glass, *FLOOR), 'district/tracks': (tracks, *FLOOR),
	'art/tomb': (tomb, 6.5, 126, 220, 32, 0), 'art/brazier': (brazier, 6.5, 126, 220, 32, 0),
	'assets/hub/lamp': (lamp, 6.6, 50, 196, 34, 0), 'assets/hub/gargoyle': (gargoyle, 6.4, 90, 200, 45, 0),
	'assets/hub/carriage': (carriage, 7.2, 130, 175, 65, 28), 'assets/hub/fountain': (fountain, 6.6, 105, 215, 70, 0),
	'assets/hub/bell': (bell, 7.0, 110, 165, 40, 0), 'assets/hub/rack': (rack, 7.0, 110, 140, 40, 0), 'assets/hub/gate': (gate, 7.0, 110, 175, 45, 0),
}
