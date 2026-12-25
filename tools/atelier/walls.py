"""Wände, Unterbau, Tiefe, Rinne, Randgeländer und große Bodenbilder für room.py."""
import math

import numpy as np
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import pieces as P
import props
from mesh import TAU, Shape, arch
from props import BONE, IRON2, WOOD, beam, pick, skull


C45 = math.sqrt(.5)


# ------------------------------------------------------------------ Wände
def wall(c, T, x0, x1, H, feats, gates, door, r):
	st, lids = c.q, c.l
	w, h = door
	holes = [(g, w + .6, h, 0) for g in gates]
	win = (.62, 3.5, 1.55)
	for k, x in feats:
		if k == 'fenster':
			holes.append((x, *win))
		elif k == 'gitter':
			holes.append((x, .6, 2.7, 1.5))
		elif k == 'nische':
			holes.append((x, .85, 2.3, .35))
		elif k == 'schacht':
			holes.append((x, .55, .95, .5))
		elif k == 'grab':
			for i in range(2):
				holes.append((x - .52 + i * 1.04, .4, 1.15, .7))
				holes.append((x - .52 + i * 1.04, .4, 2.65, 2.2))
	house = [(x - .95, x + .95) for k, x in feats if k == 'haus']
	if T['wall'] == 'haus':
		P.masonry(st, x0 - .2, x1 + .2, 0, H, T['stones'], holes=holes, broken=.25, blocks=.06, lids=lids, row=T['row'])
	else:
		P.masonry(st, x0 - .2, x1 + .2, 0, H, T['stones'], holes=holes, broken=T['broken'], blocks=T['blocks'], lids=lids, row=T['row'])
	for g in gates:
		P.portal(st, lids, g, w, h, T['rich'], T['trims'], T['trim'])
		if T['region'] == 'catacombs':
			for i in range(9):
				a = math.pi * (i + .5) / 9
				skull(st, g - math.cos(a) * 1.55, -.42, h + .1 + math.sin(a) * 1.75, 1.15)
		elif T['region'] == 'sewers':
			st.sweep([(g + a, -.5, b) for a, b in arch(w + .82, h, base=.1)], [(-.05, .08), (-.05, 0), (.05, 0), (.05, .08)], IRON2, n=(0, 1, 0))
	hues = r.get('glass', ('violet', 'teal'))
	for n, (k, x) in enumerate(feats):
		if k == 'fenster':
			W, HH, base = win
			P.frame(st, x, W, HH, base, col=T['trim'])
			P.molding(st, x - W - .3, x + W + .3, base - .3, .34, .22, T['trim'])
			P.glass(c.g, c.lead, c.dark, x, W, HH, base, hue=hues[n % len(hues)], seed=n + 3)
		elif k == 'gitter':
			P.frame(st, x, .6, 2.7, 1.5, col=T['trim'])
			P.molding(st, x - .9, x + .9, 1.2, .3, .22, T['trim'])
			c.dark.prism([(x + a, b) for a, b in arch(.6, 2.7, base=1.5)], .3, .34, c.core('fenster', .3))
			for i in range(5):
				q = x - .44 + i * .22
				c.lead.tube([(q, .08, 1.5), (q, .08, 3.6)], .032, IRON2, 6)
			for z in (2.0, 2.7):
				c.lead.tube([(x - .6, .06, z), (x + .6, .06, z)], .03, IRON2, 6)
		elif k == 'pfeiler':
			lids.stone((x - .42, -.62, 0), (x + .42, .3, .7), T['trims'][0], .05)
			lids.stone((x - .34, -.5, .7), (x + .34, .3, 3.7), T['stones'][0], .04)
			lids.prism([(x - .34, 3.7), (x + .34, 3.7), (x, 4.3)], -.55, .3, T['trims'][1])
			P.column(st, x, -.62, .7, 3.5, .15, T['trim'], 4)
		elif k == 'nische':
			P.frame(st, x, .85, 2.3, .35, r=.18, col=T['trim'])
			st.prism([(x + a, b) for a, b in arch(.85, 2.3, base=.35)], .5, .6, '0c1014')
			with st.push((x, -.02, .35), (n * 37) % 30 - 15, s=.72):
				st.cached(props.CACHE / ('mourner.npz' if n % 2 else 'bearer.npz'), T['giant2'])
			st.stone((x - .85, -.35, .1), (x + .85, .3, .37), T['trim'], .04)
		elif k == 'schacht':
			for t in range(14):
				a = TAU * t / 14
				with st.push((x, 0, 1.25), 0, 0, math.degrees(a)):
					st.stone((-.17, -.16, .62), (.17, .2, .9), pick(st, T['trims']), .03)
			c.dark.prism([(x + math.cos(a) * .66, 1.25 + math.sin(a) * .66) for a in np.linspace(0, TAU, 21)[:-1]], .25, .3, '06100e')
			for i in range(4):
				st.tube([(x - .42 + i * .28, -.02, .65), (x - .42 + i * .28, -.02, 1.85)], .035, IRON2, 6)
			for i in range(7):
				q = x + st.u(-.35, .35)
				c.g.tube([(q, -.1, .75), (q, -.24, .6), (q + st.u(-.05, .05), -.3, .02)], [.05, .05, .07], c.core('A', st.u(.3, .75)), 5)
			c.light('A', x, -.6, .9, 60)
		elif k == 'grab':
			for i in range(2):
				q = x - .52 + i * 1.04
				for z in (.7, 2.2):
					P.frame(st, q, .4, z + .45, z, r=.09, col=T['trim'])
					st.prism([(q + a, b) for a, b in arch(.4, z + .45, base=z)], .45, .55, '0e0b0b')
					if (i + int(z) + n) % 3:
						for t in range(3):
							skull(st, q - .22 + t * .22, .05, z + .02, 1.0, st.u(-20, 20))
						skull(st, q - .1, .12, z + .24, 1.0, 10)
					else:
						st.box((q - .33, .02, z), (q + .33, .4, z + .3), WOOD[1], .03)
						st.prism([(q - .06, z + .04), (q + .06, z + .04), (q + .06, z + .26), (q - .06, z + .26)], -.01, .05, props.BRASS)
		elif k == 'haus':
			house_front(c, T, x, r, n)
		elif k == 'leiter':
			for m in (-.22, .22):
				st.tube([(x + m, -.2, .0), (x + m, -.2, H - .3)], .035, IRON2, 6)
			for z in np.arange(.3, H - .4, .33):
				st.tube([(x - .22, -.2, z), (x + .22, -.2, z)], .025, '4a5658', 5)
		elif k == 'fackel':
			sconce(c, x, 2.35, T)
	# Sockel- und Kronengesims, bei den Sielen ein Rohr mit Schellen
	free = sorted([(g - w - 1.2, g + w + 1.2) for g in gates] + [(x - .95, x + .95) for k, x in feats if k in ('nische', 'schacht')])
	cur = x0
	for a, b in free + [(x1, x1)]:
		if a - cur > .3:
			P.molding(st, cur, a, .42, .2, .16, T['trim'])
		cur = b
	P.molding(st, x0 - .1, x1 + .1, H - .1, .34, .3, T['trim'])
	if T['region'] == 'sewers':
		pipe(c, x0, x1, 4.45, .17, [(g - 1.2, g + 1.2) for g in gates])
		for x in np.arange(x0 + 1.2, x1 - .5, 3.6):
			if all(abs(x - g) > 1.7 for g in gates):
				gas(c, x, 4.05)
	elif T['region'] == 'catacombs':
		n = int((x1 - x0) / .31)
		for i in range(n):
			x = x0 + (i + .5) * (x1 - x0) / n
			if all(abs(x - g) > 1.2 for g in gates):
				skull(st, x, -.12, 4.55, 1.25, st.u(-10, 10))
		P.molding(st, x0, x1, 4.4, .24, .14, T['trim'])
	if T['region'] != 'sewers' and T['wall'] != 'haus':
		for k, x in feats:
			if k == 'pfeiler' and T['region'] == 'catacombs':
				sconce(c, x, 2.1, T, .85)


def sconce(c, x, z, T, out=.3):
	"""Wandhalter mit drei Kerzen."""
	c.q.tube([(x, 0, z - .1), (x, -out, z - .18), (x, -out - .12, z)], .03, IRON2, 6)
	c.q.lathe([(.01, 0), (.01, .01)], IRON2, 4)
	for i in (-1, 0, 1):
		with c.q.push((x + i * .14, -out - .12, z)):
			c.q.lathe([(.07, 0), (.045, .02), (.045, .2 + .06 * (i == 0))], 'cabf9c', 8)
		c.flame(x + i * .14, -out - .12, z + .21 + .06 * (i == 0), 'A')
	c.light('A', x, -out - .35, z + .4, 80)


def pipe(c, x0, x1, z, rad, gaps):
	cur = x0
	for a, b in sorted(gaps) + [(x1, x1)]:
		if a - cur > .4:
			c.q.tube([(cur, -.3, z), (a, -.3, z)], rad, '56685f', 12)
			for x in np.arange(cur + .4, a, 1.5):
				c.q.tube([(x - .06, -.3, z), (x + .06, -.3, z)], rad * 1.25, '7c8e84', 12)
				c.q.box((x - .04, -.3, z - .04), (x + .04, .1, z + .04), IRON2, .01)
			c.q.tube([(a - .02, -.3, z), (a, -.3, z - .1), (a, .1, z - .1)], rad, '56685f', 12)
		cur = b


def gas(c, x, z):
	"""Gaslampe an der Rohrleitung."""
	c.q.tube([(x, -.3, z + .35), (x, -.5, z + .3), (x, -.55, z)], .025, IRON2, 6)
	with c.g.push((x, -.55, z - .24)):
		c.g.lathe([(.05, 0), (.13, .08), (.13, .18), (.04, .26)], c.core('B', .8), 12)
	c.light('B', x, -.7, z - .2, 85)
	c.halo(x, -.55, z - .12, 75, 'B')


def house_front(c, T, x, r, n):
	"""Fachwerkgiebel mit warmen Fenstern, schaut über die Mauer."""
	st, lids = c.q, c.l
	w = .95
	z0, z1 = 1.55, 4.0
	plaster = pick(st, ['8a8478', '7c7a80', '94846c', '6f7a80'])
	st.box((x - w, -.42, z0), (x + w, .2, z1), plaster, .02)
	st.prism([(x - w, z1), (x + w, z1), (x, z1 + 1.35)], -.42, .2, plaster)
	y = -.46
	for a, b in (((-w, z0), (-w, z1)), ((w, z0), (w, z1)), ((-w, z0 + .06), (w, z0 + .06)), ((-w, 2.75), (w, 2.75)), ((-w, z1), (w, z1)), ((0, z1), (0, z1 + 1.2)), ((-w, z0), (-.45, 2.75)), ((w, z0), (.45, 2.75)), ((-.45, z0), (-.45, 2.75)), ((.45, z0), (.45, 2.75))):
		beam(st, (x + a[0], y, a[1]), (x + b[0], y, b[1]), .13, pick(st, WOOD), .12)
	for m in (-1, 1):
		lids.prism([(x + m * (w + .22), z1 - .22), (x, z1 + 1.42), (x, z1 + 1.6), (x + m * (w + .3), z1 - .08)], -.72, .25, '4a4452')
		st.hull([(x + m * (w - .1) + a, y0, z0 + z) for a, y0, z in ((-.06, -.42, 0), (.06, -.42, 0), (-.06, -.42, -.4), (.06, -.42, -.4), (-.06, -.1, -.4), (.06, -.1, -.4), (-.06, -.1, 0), (.06, -.1, 0))], WOOD[0])
	lit = (n % 3) != 2
	for q, (u, v, a, b) in enumerate(((-.5, 3.35, .24, .38), (.5, 3.35, .24, .38), (0, 2.15, .3, .42))):
		on = lit or q == 1
		g = c.g if on else st
		for i in (-1, 0):
			for j in (-1, 0, 1):
				k = st.u(.55, .9)
				col = c.core('B', k) if on else '1a222e'
				g.prism([(x + u + i * a + .015, v + (j - .5) * b * .66 + .015), (x + u + (i + 1) * a - .015, v + (j - .5) * b * .66 + .015), (x + u + (i + 1) * a - .015, v + (j + .5) * b * .66 - .015), (x + u + i * a + .015, v + (j + .5) * b * .66 - .015)], -.45, -.44, col, 0)
		st.sweep([(x + u + s * (a + .03), -.46, v + t * (b + .03)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(-.03, .03), (-.03, -.04), (.04, -.04), (.04, .03)], WOOD[1], n=(0, 1, 0), closed=True)
		st.box((x + u - a - .1, -.62, v - b - .12), (x + u + a + .1, -.4, v - b - .04), WOOD[0], .01)
		if on:
			c.light('B', x + u, -.85, v, 38)
	for m in (-1, 1):
		with st.push((x + m * .43, -.5, 2.15), 0):
			st.box((-.02 if m > 0 else -.2, -.04, -.42), (.2 if m > 0 else .02, .02, .42), '4a5a5c', .01)


# ------------------------------------------------------------------ Unterbau und Tiefe
def under(u, ul, T, pos, yaw, L):
	"""Bögen unter einer Bruchkante."""
	with u.push(pos, yaw), ul.push(pos, yaw):
		n = max(1, round(L / 2.4))
		w = min(.78, L / n * .33)
		hs = [(L * (i + .5) / n, w, -2.6, -6.5) for i in range(n)]
		P.masonry(u, 0, L, -7, -.3, T['stones'], holes=hs, row=(.4, .62))
		for h in hs:
			P.frame(u, *h, r=.18, col=T['trim'])
		P.molding(u, -.1, L + .1, -.38, .22, .3, T['trim'])
		for i in range(n + 1):
			u.stone((L * i / n - .22, -.34, -7), (L * i / n + .22, .2, -1.0), T['stones'][1], .04)
			ul.prism([(L * i / n - .22, -1.0), (L * i / n + .22, -1.0), (L * i / n, -.6)], -.36, .2, T['trims'][0])


def shaft(u, ul, T, hole):
	"""Schacht im Boden: Randsteine und gemauerte Innenseite."""
	c = np.array(hole.exterior.coords)[:-1]
	m = c.mean(0)
	for p, q in zip(c, np.roll(c, -1, 0)):
		p, q = np.array((p[0], -p[1])), np.array((q[0], -q[1]))
		d = np.linalg.norm(q - p)
		n = max(1, round(d / .55))
		o = np.array(((p + q)[0] / 2 - m[0], (p + q)[1] / 2 + m[1]))
		o /= np.linalg.norm(o)
		for i in range(n):
			a, b = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
			e = (b - a) / np.linalg.norm(b - a) * .012
			u.slab([a + e, b - e, b - e + o * u.u(.2, .3), a + e + o * u.u(.2, .3)], -.3, .06 + u.u(-.02, .02), pick(u, T['trims']), .12)
			z = -.25
			while z > -5:
				h = u.u(.4, .6)
				u.hull([np.r_[t + o * (k + (0 if k else u.u(0, .08))), zz] for t in (a + e, b - e) for k in (0, .3) for zz in (z - .01, z - h + .01)], pick(u, T['stones']), .14)
				z -= h


def depth(c, r, F, seed):
	"""Ferne Pfeiler vor der Bruchkante, zwei davon tragen verhüllte Riesen."""
	T = c.r['_style']
	rng = np.random.default_rng(seed + 77)
	out = F.buffer(4.2)
	near = F.buffer(1.15)
	spots, giants = [], []
	x0, y0, x1, y1 = F.bounds
	tries = 0
	while len(spots) < 13 * max(1, F.area / 180) and tries < 2500:
		tries += 1
		a, b = rng.uniform(x0, x1 + 4.5), rng.uniform(y0, y1 + 4.5)
		p = Point(a, b)
		# nur vor Vorderkanten: nach hinten (kleineres a und b) muss Boden liegen
		if near.contains(p) or not out.contains(p) or not F.buffer(.2).intersects(box(a - 5, b - 5, a, b)) or F.intersects(box(a, b, a + 9, b + 9)):
			continue
		if any(math.dist((a, b), q[:2]) < 2.2 for q in spots):
			continue
		spots.append((a, b))
	spots.sort(key=lambda q: near.distance(Point(q)))
	for i, (a, b) in enumerate(spots):
		big = i < 3 and len(giants) < 2 and near.distance(Point(a, b)) < 1.2 and all(math.dist((a, b), g[:2]) > 6 for g in giants)
		rad = .52
		z = -1.35 if big and not giants else -2.6 if big else -rng.uniform(1.6, 4.2)
		if T['region'] == 'sewers' and not big:
			continue
		if T['region'] == 'sewers':
			z += .6
		P.column(c.q, a, -b, -9, z, rad, T['trims'][0], 6, False)
		c.l.stone((a - rad * 1.3, -b - rad * 1.3, z), (a + rad * 1.3, -b + rad * 1.3, z + .7 * rad), T['trims'][0], .08, .05, .6)
		if big:
			giants.append((a, b, 45 + rng.uniform(-22, 22), ('bearer', 'mourner', 'kneeler')[int(rng.integers(3))], z + .36, 1.22))
	return giants


def lake(s, F, canal, seed):
	"""Das Wasser, aus dem die Inseln der Siele ragen: eine dunkle Fläche mit hellen Kämmen, an den Ufern dichter.
	Es liegt nur vor und zwischen den Inseln, hinter den Mauern bleibt es schwarz."""
	rng = np.random.default_rng(seed + 5)
	ahead = unary_union([translate(F, t, t) for t in np.arange(0, 26, .8)]).buffer(2)
	area = ahead.difference(F.buffer(-.4))
	x0, y0, x1, y1 = area.bounds
	for x in np.arange(x0, x1, 3):
		for y in np.arange(y0, y1, 3):
			for q in P.polys(box(x, y, x + 3, y + 3).intersection(area)):
				if not q.interiors and q.area > .02:
					s.slab([(u, -v) for u, v in q.exterior.coords[-1:0:-1]], -1.2, -.92, '3a6c6c', 0)
	for _ in range(int(area.area * 2.2)):
		a, b = rng.uniform(x0, x1), rng.uniform(y0, y1)
		q = Point(a, b)
		far = F.distance(q)
		if not area.contains(q) or rng.random() > math.exp(-max(far - .5, 0) * .45) + .12:
			continue
		# Kämme liegen im Bild waagrecht
		L, w = rng.uniform(.2, .75), rng.uniform(.025, .07)
		t = lambda u, v: (a + (u + v) * C45, -b + (u - v) * C45)
		s.slab([t(-L, 0), t(-L * .3, w), t(L, 0), t(L * .2, -w)], -.95, -.9, pick(s, ['9adcd0', 'c4f0e4', '6fb4aa']))


def rails(seed, lo, hi, canal, k):
	"""Welche Stücke einer Vorderkante ein Geländer tragen."""
	rng = np.random.default_rng(seed + int(lo * 7 + hi * 13))
	res, x = [], lo + .3
	while x < hi - 1.2:
		L = min(rng.uniform(2.0, 3.6), hi - .25 - x)
		if L > 1.0 and rng.random() < .62:
			if not (canal is not None and k == 'l' and canal.bounds[1] - .3 < x + L and canal.bounds[3] + .3 > x):
				res.append((x, x + L))
		x += L + rng.uniform(.5, 1.6)
	return res


def rail(c, T, L):
	kind = T['rail'][int(c.q.rng.integers(len(T['rail'])))]
	if kind == 'bruestung':
		P.balustrade(c.q, c.l, (0, 0, 0), (L, 0, 0), .72, T['trims'][0])
	elif kind == 'gitter':
		P.fence(c.q, (0, 0, 0), (L, 0, 0), 1.0)
	elif kind == 'knochen':
		for x in np.arange(.15, L, .3):
			c.l.stone((x - .15, -.14, 0), (x + .15, .14, c.q.u(.2, .42)), pick(c.q, T['stones']), .05, .02, .5)
			if c.q.rng.random() < .4:
				skull(c.q, x, 0, .38, 1.2, c.q.u(-40, 40))
	else:
		for x in np.arange(.1, L, .85):
			c.q.tube([(x, 0, 0), (x, 0, .85)], .045, IRON2, 7)
		for z in (.45, .85):
			c.q.tube([(0, 0, z), (L, 0, z)], .035, '6e8278', 7)


def deck(c, L):
	"""Steg über die Rinne, x läuft quer zum Wasser."""
	n = 7
	for i in range(n):
		y = -.66 + 1.32 * i / n
		c.q.box((-L / 2 + c.q.u(-.05, .05), y + .01, -.03), (L / 2 + c.q.u(-.05, .05), y + 1.32 / n - .01, .05), pick(c.q, props.PLANK), .015)
	for x in (-L * .38, 0, L * .38):
		c.q.box((x - .05, -.68, .045), (x + .05, .68, .075), IRON2, .01)
	return [(-L / 2, -.66), (L / 2, -.66), (L / 2, .66), (-L / 2, .66)]


def canal(c, r, area):
	"""Rinne: Sohle, Seiten, Randsteine und der Wasserfall über die Bruchkante."""
	s, T = c.q, r['_style']
	a0, b0, a1, b1 = area.bounds
	P.pave(s, box(a0, -b1, a1, -b0), ['2c3a38', '34423e', '26322f'], (.7, 1.2), .5, z=-.55)
	for b, m in ((b0, 1), (b1, -1)):
		x = a0
		while x < a1:
			L = min(s.u(.6, 1.1), a1 - x)
			for z0, z1 in ((-.56, -.26), (-.25, -.02)):
				s.stone((x + .01, -b - .02 if m > 0 else -b, z0), (x + L - .01, -b + .0 if m > 0 else -b + .02, z1), pick(s, T['stones']), .01)
			s.stone((x + .01, -b if m > 0 else -b - .26, -.3), (x + L - .01, -b + .26 if m > 0 else -b, .07), pick(s, T['trims']), .03)
			x += L
	for i in range(34):
		b = s.u(b0 + .05, b1 - .05)
		t = s.u(.02, .07)
		c.g.tube([(a1 - .5, -b, -.4), (a1 + .02, -b, -.42), (a1 + .16, -b, -.8), (a1 + .2 + s.u(0, .1), -b, -s.u(4, 7.5))], [t, t, t * 1.2, t * .4], c.core('A', s.u(.25, .9)), 5)
	c.light('A', a1 + .7, b0 + .2, -1.2, 120)
	c.light('A', a1 + .7, b1 - .2, -3.5, 120)


# ------------------------------------------------------------------ Kleinkram
def scree(s, T, x, y, rng):
	P.rubble(s, x, y, int(rng.integers(10, 24)), rng.uniform(.4, .8), T['stones'], big=.13)


def litter(s, T, x, y, rng):
	for _ in range(int(rng.integers(3, 6))):
		dx, dy = rng.normal(size=2) * .35
		if T['region'] == 'catacombs':
			if rng.random() < .4:
				skull(s, x + dx, y + dy, 0, 1.0, rng.uniform(0, 360))
			else:
				a = rng.uniform(0, TAU)
				e = np.array((math.cos(a), math.sin(a), 0)) * .17
				p = np.array((x + dx, y + dy, .04))
				s.tube([p - e, p - e * .8, p + e * .8, p + e], [.045, .022, .022, .045], pick(s, BONE), 6)
		elif T['region'] == 'sewers':
			with s.push((x + dx, y + dy, .02), rng.uniform(0, 360), rng.uniform(-30, 30)):
				s.prism([(0, 0), (.18, .03), (.13, .16), (.02, .12)], -.01, .02, pick(s, ['d8dcd0', '3c7a8a', 'c8d4d0']))
		else:
			with s.push((x + dx, y + dy, .01), rng.uniform(0, 360)):
				if rng.random() < .5:
					s.box((-.12, -.08, 0), (.12, .08, .012), pick(s, ['a89c80', '8a7e68']), .002)
				else:
					beam(s, (-.22, 0, .04), (.22, .03, .05), .06, pick(s, WOOD))


# ------------------------------------------------------------------ Bodenbilder
def uhr(c, R):
	P.dial(c.q, 0, 0, R)


def siegel(c, R):
	"""Steinkreis mit dreizehn Strahlen."""
	s = c.q
	T = c.r['_style']
	s.lathe([(R, -.1), (R, .06), (R * .93, .09), (R * .9, .05), (.01, .05)], T['floor'][0], 72, close=False)
	for i in range(13):
		a = TAU * i / 13
		w = TAU / 13
		pt = lambda q, t: (math.cos(a + t * w) * R * q, math.sin(a + t * w) * R * q)
		s.slab([pt(.9, -.47), pt(.985, -.47), pt(.985, 0), pt(.985, .47), pt(.9, .47), pt(.9, 0)], .05, .1, pick(s, T['trims']), .08)
		s.slab([pt(.36, -.4), pt(.86, 0), pt(.36, .4)], .04, .08, pick(s, T['path']), .1)
		s.slab([pt(.55, .5), pt(.72, .36), pt(.86, .5), pt(.72, .64)], .04, .085, c.core('A', .45) if i % 2 else c.core('B', .45), .08)
	s.lathe([(R * .34, .05), (R * .34, .1), (R * .3, .12), (R * .29, .08), (.01, .08)], T['trim'], 36, close=False)
	for i in range(6):
		a = TAU * i / 6
		s.slab([(math.cos(a + t) * R * q, math.sin(a + t) * R * q) for q, t in ((.04, 0), (.15, -.3), (.26, 0), (.15, .3))], .08, .12, c.core('A', .5) if i % 2 else c.core('B', .5))


def guss(c, R):
	"""Gussgrube der dreizehnten Glocke: glühende Rinnen laufen zur Form in der Mitte."""
	s, g = c.q, c.g
	s.lathe([(R, -.1), (R, .06), (R * .94, .09), (R * .93, .03), (.01, .03)], '4a3c36', 96, close=False)
	s.lathe([(R * .8, .03), (R * .8, .07), (R * .77, .07), (R * .77, .03)], 'a8844a', 96, close=False)
	for i in range(13):
		a = TAU * i / 13
		w = TAU / 13
		pt = lambda q, t: (math.cos(a + t * w) * R * q, math.sin(a + t * w) * R * q)
		s.slab([pt(.94, -.47), pt(.99, -.47), pt(.99, .47), pt(.94, .47)], .06, .12, pick(s, ['7a6a5a', '6a5a4e']), .1)
		s.slab([pt(.47, .1), pt(.75, .08), pt(.75, .92), pt(.47, .9)], .02, .055, pick(s, ['5a4840', '64524a', '50403a']), .1)
		g.slab([pt(.44, -.05), pt(.62, -.035), pt(.78, -.05), pt(.78, .05), pt(.62, .035), pt(.44, .05)], .02, .045, 'ff9a3a')
		s.slab([pt(.83, -.2), pt(.86, 0), pt(.83, .2), pt(.91, 0)], .03, .075, 'c89a4c')
	s.lathe([(R * .45, .03), (R * .45, .12), (R * .41, .14), (R * .4, .06), (.01, .06)], '6a5a4e', 48, close=False)
	g.lathe([(R * .39, .07), (.01, .07)], 'e0601c', 48, close=False)
	for q in (.33, .25, .17, .09):
		g.lathe([(R * q, .075 + (.4 - q) * .02), (.01, .075 + (.4 - q) * .02)], {.33: 'f07a24', .25: 'ff9a38', .17: 'ffb85a', .09: 'ffe0a0'}[q], 40, close=False)
	b = np.array([(-.05, .3), (-.13, .24), (-.17, .08), (-.19, -.08), (-.27, -.2), (.27, -.2), (.19, -.08), (.17, .08), (.13, .24), (.05, .3)]) * R
	b = b @ np.array([(C45, C45), (-C45, C45)])	# steht im Bild aufrecht
	s.tube([(*q, .13) for q in b] + [(*b[0], .13)], .045, '2a1a14', 7)
	for a, d in ((0, 0), (1, .25), (3, .25), (5, .25)):
		c.light('A', math.cos(a) * R * d, math.sin(a) * R * d, .9, 170)
	for i in range(0, 13, 2):
		a = TAU * i / 13
		c.light('A', math.cos(a) * R * .62, math.sin(a) * R * .62, .45, 45)


def strudel(c, R):
	"""Becken des Wassermanns: dreizehn Mosaikarme laufen auf den Abfluss zu."""
	s = c.q
	s.lathe([(R, -.1), (R, .08), (R * .965, .1), (R * .96, .03), (.01, .03)], '2c4644', 110, close=False)
	for i in range(26):
		a0 = TAU * i / 26
		for k in range(16):
			q0, q1 = .14 + .8 * k / 16, .14 + .8 * (k + 1) / 16
			t = lambda q, d: a0 + 2.3 * (1 - q) + d * TAU / 26
			pt = lambda q, d: (math.cos(t(q, d)) * R * q, math.sin(t(q, d)) * R * q)
			if i % 2 and s.rng.random() < .3:
				continue
			col = pick(s, ['1f7a74', '2c948a', '18605e', '48b8a4'] if i % 2 == 0 else ['24504e', '1c4244', '2e5c56'])
			s.slab([pt(q0 + .004, .05), pt(q1 - .004, .05), pt(q1 - .004, .95), pt(q0 + .004, .95)], .02, .055 + s.u(0, .012), col, .16)
	s.lathe([(R * .135, .03), (R * .135, .12), (R * .11, .13), (R * .105, -.3), (.01, -.3)], 'a8844a', 40, close=False)
	for i in range(5):
		x = (i - 2) * R * .04
		h = math.sqrt(max((R * .105) ** 2 - x * x, 0))
		s.tube([(x, -h, .06), (x, h, .06)], .035, IRON2, 6)
	for i in range(13):
		a = TAU * i / 13
		s.slab([(math.cos(a + t) * R * q, math.sin(a + t) * R * q) for q, t in ((.965, -.2), (.995, -.2), (.995, .2), (.965, .2))], .08, .13, pick(s, ['7a8e84', '66786e']), .1)
		s.slab([(math.cos(a + t) * R * q, math.sin(a + t) * R * q) for q, t in ((.95, 0), (.975, -.03), (1.0, 0), (.975, .03))], .1, .15, 'c8a050')
	c.light('A', 0, 0, .8, 200)
	for i in range(4):
		c.light('A', math.cos(i * 1.57 + .4) * R * .6, math.sin(i * 1.57 + .4) * R * .6, 1.0, 130)
