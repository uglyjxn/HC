"""Herr der Katakomben."""
from forge import *
from rig import *
from models_old import BONE, GOLD, IRON

SOOT = '07060c 14101a 2a2230 463a48 6c5c68 a4909a'
LEATHER = '12080c 341820 5e2c26 8c4a32 bc7c4c ecc08c'


def bell_solid(c, r, h, thick=.28, crack=None):
	"""Glockenkörper um die senkrechte Achse durch c (c = Mitte des unteren Rands), innen hohl."""
	c = V(c)

	def radius(t):
		return r * (.56 + .10 * (1 - t) + .34 * np.clip(1 - t, 0, 1) ** 3.2) * np.where(t > .82, np.sqrt(np.clip(1 - ((t - .82) / .18) ** 2, 0, 1)) * .999 + .001, 1)

	def fn(P):
		q = P - c
		t = q[:, 2] / h
		rad = np.hypot(q[:, 0], q[:, 1])
		tc = np.clip(t, 0, 1)
		outer = np.maximum(rad - radius(tc), np.maximum(-q[:, 2], q[:, 2] - h))
		inner = np.maximum(rad - radius(np.clip(tc * 1.08, 0, 1)) + thick, q[:, 2] - h + thick * 1.6)
		return np.maximum(outer, -inner) * .8
	return Prim(fn, c - V(r, r, 0), c + V(r, r, h))


def glockengiesser():
	"""Meister Veit, der Glockengießer: Er liegt in seiner Gussgrube unter dem Dom. Die gesprungene
	Dreizehnte steckt ihm bis über die Augen, im Leib glüht die Schmelze, als Hammer schwingt er den Klöppel."""
	f = Figure(7.6)
	f.height = 23
	P = Palette(rim='ff9a48', dissolve='ffb050')
	skin = P.mat('skin', '140c14 382430 644048 946458 c8967c f4d4b0', .7, .6, 1.4)
	soot = P.mat('soot', SOOT, .6, .6, 1.2)
	leather = P.mat('leather', LEATHER, .5, .6, 1.2)
	bronze = P.mat('bronze', '0c1218 1c3a3c 3a6a58 8a7a3c d8a848 fff0b0', .5, .5, 1.5, 1.2)
	gold = P.mat('gold', GOLD, .3, .6, .6, 1.4)
	iron = P.mat('iron', IRON, .35, .6, .7, 1.2)
	molten = P.mat('molten', 'd83808 ff7410 ffb030 ffe880 fffbe0 ffffff', .4, .9, 1.0, 0, 1.0)
	void = P.mat('void', '05040a 08060e 0e0a16 160f20 20162c 2c1e3a', .3, .6)
	bone = P.mat('bone', BONE, .3, .7)
	j = humanoid(f, hip=8.0, waist=10.0, neck=15.6, sw=3.9, arm=(4.4, 4.4), hand=1.9, leg=1.6, head=2.4)
	# Rumpf: massige Schultern, aufgerissene Brust mit Glut
	f.add(skin, ['hips', 'spine', 'chest'], [tube([(0, 0, 8.0), (0, -.5, 10.2), (0, 0, 13.4)], [2.3, 2.9, 3.0]), ball((0, -1.3, 10.4), (2.7, 2.2, 2.3)), tube([(-3.4, .1, 14.2), (3.4, .1, 14.2)], 1.75), ball((0, 1.2, 14.4), (2.9, 1.7, 1.7)), ball((0, -3.0, 13.2), (1.25, 1.3, 1.5)).cut()], .9, .22)
	f.add(molten, 'chest', [ball((0, -1.9, 13.2), (1.25, .7, 1.45))], 0, .13)
	f.add(bone, 'chest', [tube([(s * 1.55, -2.55, 13.9 - i * .85), (s * .6, -3.0, 13.7 - i * .85)], [.26, .16]) for s in (1, -1) for i in range(3)], 0, .09)
	# Schmelze läuft über den Bauch
	f.add(molten, ['spine', 'chest'], [tube([(.1, -2.9, 12.2), (.4, -3.45, 11.2), (.1, -3.6, 10.2), (.35, -3.3, 9.2)], [.4, .3, .28, .12]), tube([(-.5, -2.9, 12.1), (-.8, -3.3, 11.3), (-.7, -3.45, 10.6)], [.3, .24, .08])], .1, .1)
	# Schurz und Gürtel
	f.add(leather, 'hips', [cyl((0, -.2, 8.5), (0, -.2, 9.6), 3.0, 3.05, .2)], 0, .17)
	f.add(gold, 'hips', [ring((0, -3.15, 9.0), (0, 1, 0), .8, .26)], 0, .1)
	f.cloth(leather, 'hips', lambda u, q: ((u - .5) * (4.6 + 1.6 * q), -3.0 - .5 * q + abs(u - .5) * 1.8, 9.0 - 6.4 * q), 26, 14, sway(.35), cutout=tatter(6, .16, 3), inner=soot)
	f.cloth(soot, 'hips', skirt(0, 9.0, 4.2, 2.8, 3.5, 7, .12), 56, 9, sway(.35), closed=True, cutout=tatter(9, .4, 5))
	# Kette mit Handglocken quer über die Brust
	pts = [V(3.0, -1.4, 14.9), V(1.9, -2.7, 13.0), V(.8, -3.4, 11.4), V(-.9, -3.5, 10.2), V(-2.4, -2.5, 9.5)]
	links = []
	for a, b in zip(pts, pts[1:]):
		for i in range(3):
			links.append(ring(a + (b - a) * (i / 3), (i % 2, 1 - i % 2, .3), .42, .15))
	f.add(iron, ['spine', 'chest'], links, 0, .09)
	for x, y, z in ((2.7, -2.9, 9.1), (-2.6, -2.9, 8.9), (3.3, -1.0, 9.0)):
		f.add(bronze, 'hips', [bell_solid((x, y, z - 1.9), .95, 1.7, .2), ring((x, y, z + .05), (0, 1, 0), .25, .1)], 0, .1)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		d = unit(c - b)
		f.add(skin, ['uarm' + n, 'farm' + n], [tube([a, (a + b) / 2, b, (b + c) / 2, c], [1.55, 1.6, 1.15, 1.45, .95])], .3, .2)
		f.add(iron, 'farm' + n, [cyl(b + d * 1.9, c + d * .1, 1.55, 1.35, .15, 8)], 0, .15)
		f.add(gold, 'farm' + n, [ring(b + d * 2.0, d, 1.5, .2), ring(c, d, 1.3, .2)], 0, .1)
		h0, t0 = j['hand' + n]
		f.add(skin, 'hand' + n, [ball(h0 + d * 1.1, (1.2, 1.1, 1.2))] + [ball(h0 + d * 1.6 + V(0, y, 0), .5) for y in (-.9, -.3, .3, .9)], .2, .14)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(soot, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.75, 1.35, 1.15])], .3, .2)
		f.add(iron, 'shin' + n, [cyl(k + (m - k) * .3, m, 1.35, 1.45, .2, 6)], 0, .16)
		q = j['foot' + n][0]
		f.add(leather, 'foot' + n, [tube([q + V(0, .5, -.1), q + V(0, -.8, -.3), q + V(0, -2.3, -.4)], [1.05, 1.05, .8])], .2, .16)
	# Schulterstück: halbe Glocke links, Ketten rechts
	a = j['uarmL'][0]
	f.add(bronze, 'uarmL', [ball(a + V(.6, 0, .7), (2.15, 2.1, 1.5)), box(a + V(0, 0, -1.1), (4, 4, 1.4)).cut()], .1, .16)
	f.add(gold, 'uarmL', [ring(a + V(.6, 0, .5), (.25, 0, 1), 2.1, .22)] + [spike(a + V(.8 + .5 * i, y, 1.7), a + V(1.4 + .7 * i, y * 1.3, 3.0), .36) for i, y in ((0, -1), (1, 0), (0, 1))], 0, .12)
	a = j['uarmR'][0]
	f.add(iron, 'uarmR', [ring(a + V(-.2, 0, .1 - i * .75), (-.35, 0, 1), 1.85, .3) for i in range(3)], 0, .12)
	# Gussreste, die aus dem Rücken ragen
	f.add(bronze, 'chest', [spike((x, 2.2, 14.4), (x * 1.8, 4.2, 14.4 + h), .62, (0, .4, 0)) for x, h in ((-2.2, 3.4), (-.9, 4.6), (.7, 3.8), (2.0, 2.6))], 0, .14)
	# Kopf in der gesprungenen Glocke
	z = 15.2
	f.add(skin, 'head', [ball((0, -.5, z + 1.0), (1.5, 1.6, 1.4)), tube([(0, .2, z - .8), (0, 0, z + .6)], 1.3)], .3, .15)
	f.add(bone, 'head', [spike((x, -2.0 + abs(x) * .3, z + .75), (x * 1.05, -2.15 + abs(x) * .3, z + .2), .2) for x in (-.75, -.25, .25, .75)], 0, .08)
	slit = [box((s * .95, -2.4, z + 2.35), (.72, 1.4, .36), (0, s * 14, 0), .08).cut() for s in (1, -1)]
	fissure = box((.55, -2.4, z + 4.0), (.24, 1.3, 1.5), (0, 10, 0), .05).cut()
	f.add(bronze, 'head', [bell_solid((0, -.3, z + .9), 3.35, 5.4, .3)] + slit + [fissure, box((.95, -2.6, z + 1.1), (.4, 1.4, .8), (0, -14, 0), .05).cut()], 0, .13)
	f.add(molten, 'head', [ball((s * .92, -2.42, z + 2.32), (.42, .28, .24)) for s in (1, -1)] + [ball((.55, -1.75, z + 3.9), (.5, .4, 1.6)), ball((.95, -2.4, z + 1.2), (.5, .4, .8))], 0, .1)
	f.add(void, 'head', [ball((s * .95, -1.95, z + 2.35), (1.0, .5, .6)) for s in (1, -1)], 0, .12)
	f.add(gold, 'head', [ring((0, -.3, z + 1.15), (0, 0, 1), 3.2, .24), ring((0, -.3, z + 4.7), (0, 0, 1), 1.98, .17)], 0, .12)
	f.add(iron, 'head', [ring((s * .55, -.3, z + 6.7), (0, 1, 0), .6, .24) for s in (1, -1)] + [ring((0, -.3, z + 6.9), (1, 0, 0), .7, .24)], 0, .11)
	# Klöppel als Hammer in der rechten Hand, Schaft entlang der Handachse
	h0, t0 = j['handR']
	d = unit(t0 - h0)
	g = h0 + d * 1.2
	ax = unit(V(0, -1, .12))
	A, B = g - ax * 3.2, g + ax * 9.0
	f.add(iron, 'handR', [cyl(A, B, .48, .62, .1, 8), ball(A, .8)], .1, .13)
	f.add(leather, 'handR', [cyl(g - ax * 1.6, g + ax * 1.6, .66, .66, .1, 8)], 0, .12)
	f.add(bronze, 'handR', [ball(B + ax * 1.2, 2.35), cyl(B - ax * 1.6, B, .8, 1.5, .1), cyl(B + ax * 2.8, B + ax * 4.0, 1.1, .7, .2)], .4, .17)
	f.add(gold, 'handR', [ring(B + ax * 1.2, ax, 2.35, .24), ring(B - ax * 1.4, ax, .95, .2)], 0, .12)
	f.add(molten, 'handR', [ball(B + ax * 1.2 + V(math.sin(q) * 1.9, 0, math.cos(q) * 1.9) + ax * .7, .42) for q in np.arange(5) * TAU / 5], 0, .1)
	st = dict(hip=V(0, .3, -.5), hipr=V(4, 0, 0), spine=V(8, 0, 0), chest=V(8, 0, 8), head=V(-18, 0, -8), hl=V(.6, -2.0, .6), hr=V(-.8, -1.0, .8), rr=V(28, -18, 0), fl=V(.5, -1.2, 0), fr=V(-.6, 1.0, 0), el=V(1, .4, 0), er=V(-1, .5, 0))
	up = dict(hip=V(0, 1.0, .4), spine=V(-18, 0, -8), chest=V(-18, 0, -14), head=V(14, 0, 18), hr=V(1.2, -.4, 11.5), hl=V(-2.6, -1.4, 10.0), rr=V(-120, 0, 0), fl=V(0, -.8, 0))
	dn = dict(hip=V(0, -1.6, -1.9), spine=V(24, 0, 6), chest=V(22, 0, 8), head=V(-28, 0, -10), hr=V(2.6, -4.4, -1.2), hl=V(-2.4, -3.8, -.8), rr=V(12, 14, 0), fl=V(.2, -1.8, 0), fr=V(-.2, 1.2, 0), vel=V(0, 1.6, 0))
	# Schlag an die eigene Glocke: Klöppel seitlich an den Kopf
	wind = dict(hip=V(0, .4, -.2), spine=V(-4, 0, -18), chest=V(-6, 0, -26), head=V(0, 0, 34), hr=V(-3.4, .6, 9.6), hl=V(2.6, -.6, 3.0), rr=V(-70, 40, 0))
	ding = dict(hip=V(0, -.2, -.6), spine=V(6, 0, 12), chest=V(4, 0, 16), head=V(6, 12, -10), hr=V(-1.2, -1.4, 10.4), hl=V(3.4, .4, 3.2), rr=V(-125, 35, 0), vel=V(0, 1.4, 0))
	# Kelle: linke Hand schöpft aus der Brust und schleudert
	dip = dict(hip=V(0, .5, -.7), spine=V(12, 0, 18), chest=V(10, 0, 30), head=V(8, 0, -30), hl=V(-3.6, -1.2, 2.6), hr=V(-1.2, 1.8, 1.0))
	fling = dict(hip=V(0, -1.2, -.8), spine=V(10, 0, -16), chest=V(8, 0, -36), head=V(-10, 0, 40), hl=V(3.4, -4.4, 3.4), hr=V(-1.4, 2.2, .6), fl=V(0, -1.6, 0), vel=V(0, 2.2, 0))
	# Ansturm: Glocke voran
	low = dict(hip=V(0, 1.2, -1.6), spine=V(30, 0, 0), chest=V(24, 0, 0), head=V(10, 0, 0), hl=V(1.2, 1.6, .4), hr=V(-1.4, 2.4, .8), fr=V(-.2, 1.8, 0))
	ram = dict(hip=V(0, -2.2, -1.2), spine=V(36, 0, 0), chest=V(26, 0, 0), head=V(18, 0, 0), hl=V(2.0, 2.6, 1.0), hr=V(-2.2, 3.2, 1.4), fl=V(0, -2.4, .4), fr=V(0, 2.6, .8), fpr=V(40, 0, 0), vel=V(0, 3.4, 0))
	atk = dict(smash=swing(up, dn, back=1.0, hold=.35), toll=[(-1, {}), (-.45, wind), (-.12, wind), (0, ding), (.14, ding), (.4, wind), (.5, ding), (.62, ding), (.9, wind), (1.0, ding), (1.15, ding), (1.6, {})],
		pour=[(-1, {}), (-.4, dip), (-.08, dip), (.05, fling), (.35, fling), (.95, {})], charge=[(-1, {}), (-.4, low), (-.08, low), (.05, ram), (.5, ram), (.95, {})])
	return Biped(f, st, atk, dict(stride=2.2, lift=1.2, bob=.5, sway=.7, twist=8, arms=.6, lean=4)), P
