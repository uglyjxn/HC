"""Neue Fassungen der sechs Bosse und Zwischenbosse, Bewegungen über motion.py."""
import functools
from forge import *
from rig import *
from motion import Boss, Spring, flow, swing, strike, swell, upright
from models_old import BONE, claw_hand

GOLD = '2a1210 6e3a14 b87420 eab03c ffe58a fffbe0'
IRON = '0b0c18 1f2438 3b445e 65738e a3b4c4 eaf6fa'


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


def limb(f, mat, upper, lower, radii, k=.35, res=.17):
	"""Arm oder Bein mit Muskelbauch: fünf Radien von der Wurzel bis zum Gelenk, beidseitig."""
	for n in 'LR':
		a, b = f.joints[upper + n]
		c = f.joints[lower + n][1]
		f.add(mat, [upper + n, lower + n], [tube([a, a + (b - a) * .45, b, b + (c - b) * .38, c], radii)], k, res)


def boot(f, mat, trim=None, r=.7, long=2.3, cuff=0.0, heel=.0, res=.14):
	for n in 'LR':
		q = f.joints['foot' + n][0]
		f.add(mat, 'foot' + n, [tube([q + V(0, .35, .3), q + V(0, .25, -.35), q + V(0, -long * .55, -.38), q + V(0, -long, -.5)], [r, r * 1.02, r * .82, r * .42]), box((q[0], q[1] - .6, -.78), (3, 4, .78)).cut()], .2, res)
		if cuff:
			k, m = f.joints['shin' + n]
			d = m - k
			f.add(mat, 'shin' + n, [cyl(k + d * (1 - cuff), m + d * .02, r * 1.25, r * .95, .1)], 0, res)
			if trim is not None:
				f.add(trim, 'shin' + n, [ring(k + d * (1 - cuff), d, r * 1.25, .17)], 0, .11)


def severin():
	"""Graf Severin von Rabenau: Rabenmantel, blutroter Umhang, hinter ihm schwebt das zerbrochene Zifferblatt der dreizehnten Stunde."""
	f = Figure(8.5)
	f.height = 21
	P = Palette(rim='ff4a6a', dissolve='ff4060')
	red = P.mat('red', '1c0310 540a22 9c1030 dc2844 ff6a5c ffc0a0', .3, .28, .55)
	lining = P.mat('lining', '0a0410 1c0818 380e24 5c1630 8a2440 b84858', .3, .3, .5)
	black = P.mat('black', '07060e 11111e 1e1f34 343856 5a6288 a0aace', .35, .25, .4, .8)
	raven = P.mat('raven', '05050e 0c0e20 181e3c 2c3a64 5068a0 98b4e4', .4, .4, .5, 1.0)
	gold = P.mat('gold', GOLD, .3, .35, .4, 1.6)
	skin = P.mat('skin', '2c2040 6a5880 b09cb8 e6d6dc fff6f0 ffffff', .2, .2, .2)
	hair = P.mat('hair', '24264a 545c88 8e98be c8d0e6 f4f6ff ffffff', .3, .35, .8)
	eye = P.mat('eye', 'e00828 ff2444 ff5a60 ffb0a0 ffffff ffffff', 0, .6, .2, 0, 1.0)
	white = P.mat('white', '2a2440 6a6488 aaa6c0 e0dce6 ffffff ffffff', .3, .3, .4)
	j = humanoid(f, hip=10.6, waist=12.0, neck=16.9, sw=2.35, arm=(3.9, 3.8), hand=1.6, leg=.95, head=2.4)
	f.bone('dial', 'chest', (0, 2.7, 18.3), (0, 2.7, 19.3))
	f.bone('hand1', 'dial', (0, 2.7, 18.3), (0, 2.7, 21.3))
	f.bone('hand2', 'dial', (0, 2.7, 18.3), (0, 2.7, 20.3))
	# Rumpf: schmale Taille, Brustkorb, eng geschnittener Rock
	f.add(black, ['hips', 'spine', 'chest'], [tube([(0, .05, 10.4), (0, .05, 11.9), (0, .1, 13.6), (0, .1, 15.2)], [1.45, 1.22, 1.7, 1.75]), tube([(-2.2, .1, 15.7), (2.2, .1, 15.7)], .95)], .8, .17)
	f.add(red, ['spine', 'chest'], [tube([(0, -.75, 11.6), (0, -.95, 13.2), (0, -1.05, 15.2)], [.85, .95, .9])], .1, .13)
	f.add(gold, ['spine', 'chest'], [tube([(s * 1.05, -1.25, 15.8), (s * 1.15, -1.55, 14.2), (s * .75, -1.35, 12.2)], .17) for s in (1, -1)] + [ball((s * .42, -1.86 + .12 * i, 14.5 - i * .75), .17) for s in (1, -1) for i in range(4)], 0, .09)
	f.add(gold, 'hips', [ring((0, .05, 11.75), (0, .06, 1), 1.36, .23), ball((0, -1.4, 11.7), (.5, .25, .5))], 0, .11)
	f.add(white, 'chest', [ball((0, -1.55, 16.2), (.62, .5, .45)), ball((0, -1.85, 15.6), (.5, .35, .5)), ball((0, -1.95, 15.05), (.36, .25, .4))], .12, .11)
	f.add(eye, 'chest', [ball((0, -2.05, 16.05), (.3, .22, .34))], 0, .08)
	# Lange Rockschöße, vorn offen
	f.cloth(black, 'hips', skirt(0, 11.7, 3.4, 1.4, 3.5, 6, .13, .9, 1.2), 64, 16, flow('coat', .25, 2), closed=True, cutout=lambda u: .16 + .84 * min(1, abs(((u + .5) % 1) - .5) * 7.0), inner=lining)
	limb(f, black, 'thigh', 'shin', [1.15, 1.12, .78, .82, .55])
	boot(f, black, gold, .66, 2.5, cuff=.86)
	# Arme: links bleiche Hand mit Spitzen, rechts der goldene Krallenhandschuh
	limb(f, black, 'uarm', 'farm', [.98, .95, .68, .74, .5])
	b, c = j['farmL']
	f.add(red, 'farmL', [cyl(b + (c - b) * .45, b + (c - b) * .98, .82, 1.3, .1), cyl(b + (c - b) * .85, b + (c - b) * 1.2, .95, 1.1).cut()], 0, .12)
	f.add(gold, 'farmL', [ring(b + (c - b) * .95, c - b, 1.24, .13)], 0, .09)
	f.add(white, 'farmL', [ball(c, (.8, .8, .5))], 0, .12)
	claw_hand(f, skin, skin, 'L', .95, long=1.2, curl=.25)
	b, c = j['farmR']
	d = unit(c - b)
	f.add(gold, 'farmR', [cyl(b + d * .5, c, 1.02, .82, .12, 8), spike(b + d * 1.2 + V(-.6, .2, 0), b + d * .2 + V(-2.0, 1.2, .6), .5), ring(c, d, .92, .2), ring(b + d * 1.9, d, 1.02, .14)], .05, .12)
	claw_hand(f, gold, gold, 'R', 1.3, long=2.3, curl=.45)
	# Umhang
	wide = lambda u, q: (lambda s: (s * (2.7 + 4.6 * q ** .8), 1.25 + 3.2 * q - 1.3 * (1 - .75 * q) * s * s + .55 * q ** .7 * math.sin(s * math.pi * 4.5), 16.3 - 14.6 * q - .5 * s * s * (1 - q)))(2 * u - 1)
	f.cloth(red, 'chest', wide, 84, 28, flow('cape', .32, 1.2, .9), cutout=tatter(7, .16, 4), inner=lining)
	# Rabenmantel: drei Lagen Federn über Schultern und Nacken
	for row, (z0, R, L, n) in enumerate(((15.0, 2.75, 2.6, 15), (15.9, 2.35, 2.4, 13), (16.7, 1.65, 2.2, 11))):
		out = []
		for i in range(n):
			a = (i / (n - 1) - .5) * 4.5 + (.12 if row % 2 else 0)
			o = V(math.sin(a), math.cos(a) * .82, 0)
			p = V(0, .15, z0) + o * V(R, R * .72, 1)
			out.append(spike(p - o * .5 + V(0, 0, .35), p + o * L * (.62 - .1 * row) + V(0, .25, -L * (.72 - .30 * row)), .62, (o[0] * .25, o[1] * .25, .5), flat=(o * .8 + V(0, 0, .6), .42), n=5))
		f.add(raven, 'chest', out, .04, .13)
	for s, n in ((1, 'L'), (-1, 'R')):
		a = j['uarm' + n][0]
		f.add(raven, 'uarm' + n, [spike(a + V(s * (.1 + i * .25), y, .9 - i * .3), a + V(s * (2.4 - i * .25), y * 2.1 + .3, -.6 - i * 1.2), .66, (s * .4, 0, .6), flat=((s * .5, 0, .8), .42), n=5) for i, y in ((0, -.5), (0, .5), (1, 0), (1, -.95), (1, .95))], .04, .13)
		f.add(gold, 'chest', [ball((s * 1.55, -1.25, 16.1), .4)], 0, .09)
	f.add(gold, 'chest', [tube([(math.sin(a) * 1.55, -1.3 - .5 * math.cos(a), 16.1 - .75 * math.cos(a * 1.1)) for a in np.linspace(-1.45, 1.45, 9)], .12)], 0, .08)
	# Zifferblatt
	D = V(0, 2.7, 18.3)
	arc = [a for a in np.linspace(.25, TAU - .55, 34)]
	pt = lambda a, r: D + V(math.sin(a) * r, 0, math.cos(a) * r)
	f.add(gold, 'dial', [tube([pt(a, 4.5) for a in arc], .23), tube([pt(a, 3.55) for a in arc[3:-5]], .11)], 0, .11)
	f.add(gold, 'dial', [tube([pt(a, 3.7), pt(a, 4.5), pt(a, 5.2 + .7 * (i % 3 == 0))], [.13, .26, .05]) for i, a in enumerate(np.arange(13) * TAU / 13 + .02) if .2 < a < TAU - .5], 0, .1)
	f.add(eye, 'hand1', [tube([D, D + V(0, 0, 2.4), D + V(0, 0, 3.9)], [.14, .34, .04], ((0, 1, 0), .5))], 0, .09)
	f.add(eye, 'hand2', [tube([D, D + V(0, 0, 1.6), D + V(0, 0, 2.6)], [.14, .42, .04], ((0, 1, 0), .5))], 0, .09)
	# Kopf: scharfes Gesicht, zurückgekämmtes Haar
	z = 16.9
	f.add(skin, 'head', [ball((0, -.3, z + 1.8), (1.12, 1.3, 1.35)), tube([(0, -.75, z + 1.2), (0, -1.15, z + .42)], [.82, .36]), spike((0, -1.45, z + 1.85), (0, -2.0, z + 1.25), .27), tube([(0, .1, z - .7), (0, -.1, z + .6)], .55), tube([(-.8, -1.0, z + 1.35), (.8, -1.0, z + 1.35)], .34)] + [spike((s * 1.0, -.1, z + 1.6), (s * 1.95, .75, z + 2.4), .34) for s in (1, -1)], .28, .1)
	f.add(black, 'head', [tube([(s * .14, -1.62, z + 1.92), (s * .55, -1.55, z + 2.1), (s * 1.0, -1.15, z + 2.5)], [.12, .17, .05]) for s in (1, -1)] + [tube([(-.42, -1.32, z + .78), (0, -1.42, z + .72), (.42, -1.32, z + .82)], .075)], 0, .07)
	f.add(eye, 'head', [ball((s * .47, -1.44, z + 1.7), (.3, .17, .15), (0, s * -14, 0)) for s in (1, -1)], 0, .06)
	loose = [ball((0, .3, z + 2.1), (1.25, 1.35, 1.1)), ball((0, -1.75, z + 1.1), (1.05, 1.15, 1.5)).cut()]
	loose += [tube([(x * .95, -1.12 + .32 * x * x, z + 2.55 - .22 * x * x), (x * 1.3, -.55 + .2 * x * x, z + 3.3 - .5 * x * x), (x * 1.35, .7, z + 3.15 - .6 * x * x), (x * .9, 1.7, z + 2.1 - .3 * x * x)], [.2, .5, .5, .3]) for x in (-1.0, -.6, -.2, .25, .65, 1.0)]
	loose += [spike((s * .95, -.95, z + 2.6), (s * 1.45, -1.15, z + .2), .24, (s * .35, -.15, .2), n=6) for s in (1, -1)]
	f.add(hair, 'head', loose, .16, .12)
	tailw = lambda v: np.clip((z + 1.9 - v[:, 2]) / 6.5, 0, 1)
	f.add(hair, 'head', [tube([(0, 1.3, z + 2.2), (x, 2.0, z + .4), (x * 2.2, 2.3, z - 2.0), (x * 2.6, 2.2, z - 4.4 + abs(x))], [.6, .55, .5, .04]) for x in (-.5, 0, .5)], .12, .13, flow('hair', .16, 0, .8, 2, weight=tailw))
	f.add(gold, 'head', [ring((0, 1.5, z + 1.6), (0, .5, 1), .62, .18)], 0, .09)
	f.zoom(['head'], (0, 0, z), 1.17)
	sp = [Spring('cape', 'chest', (0, 1.3, 16.0), (0, 2.9, 9.4), (0, 4.5, 2.2), k=46, c=6.0, grav=.75, drag=11, front=-1.0),
		Spring('coat', 'hips', (0, .4, 11.6), (0, .8, 7.4), (0, 1.4, 3.6), k=75, c=7, grav=.7, drag=8, front=-.9),
		Spring('hair', 'head', (0, 1.4, z + 1.9), (0, 2.1, z - 1.0), (0, 2.2, z - 4.2), k=90, c=6, grav=.6, drag=9, front=-.3)]
	st = dict(hip=V(.35, 0, -.35), hipr=V(0, 4, -10), spine=V(-3, -4, 4), chest=V(-2, -2, 16), head=V(-9, 4, -14), hl=V(1.0, -2.3, 3.2), hr=V(-1.5, .5, 1.3), rl=V(-105, 0, 20), rr=V(-14, 0, 0), fl=V(.1, -1.5, 0), fr=V(-.5, 1.0, 0), fpr=V(0, 0, -20), el=V(1, .3, -.6), er=V(-1, .7, 0))
	coil = dict(hip=V(-.3, .9, -1.0), hipr=V(4, 0, 14), spine=V(-2, 4, -12), chest=V(-6, 0, -44), head=V(2, 0, 50), hr=V(-1.6, 1.8, 5.6), hl=V(-1.2, -1.2, .8), rr=V(-130, 0, -20), fl=V(0, -.4, 0), fr=V(0, .9, 0), vel=V(0, -.8, 0))
	cut1 = dict(hip=V(.4, -2.6, -2.0), hipr=V(8, 0, -16), spine=V(18, -4, 10), chest=V(12, 0, 14), head=V(-24, 0, -18), hr=V(4.4, -3.4, .4), hl=V(2.0, 2.4, -2.2), rr=V(40, 0, 40), rl=V(60, 0, 0), fl=V(.2, -3.2, 0), fr=V(0, .8, 0), fpr=V(34, 0, 0), vel=V(0, 2.6, 0))
	thru1 = plus(cut1, dict(chest=V(4, 0, 16), hr=V(1.4, 1.2, -1.4), hip=V(.2, -.3, -.3)))
	cut2 = dict(hip=V(-.5, -3.4, -1.7), hipr=V(8, 0, 18), spine=V(14, 4, -16), chest=V(8, 0, -34), head=V(-18, 0, 34), hl=V(-3.8, -2.6, .2), hr=V(-2.6, 3.0, 3.4), rl=V(100, 0, -30), rr=V(-70, 0, 0), fl=V(.2, -3.4, 0), fr=V(0, -.6, 0), vel=V(0, 2.6, 0))
	over = plus(cut2, dict(hr=V(1.8, -2.2, 4.4), hip=V(0, .4, 1.8), chest=V(-22, 0, 20), spine=V(-20, 0, 6), rr=V(-60, 0, 0)))
	cut3 = dict(hip=V(.2, -4.2, -2.8), hipr=V(12, 0, -10), spine=V(26, 0, 10), chest=V(20, 0, 12), head=V(-36, 0, -14), hr=V(2.4, -4.4, -2.4), hl=V(2.2, 2.8, -1.6), rr=V(60, 0, 20), fl=V(.2, -4.2, 0), fr=V(0, .4, 0), fpr=V(40, 0, 0), vel=V(0, 3.4, 0))
	claws = (.85, 1.35, [(-.85, {}), (-.32, coil, 'out'), (-.08, swell(coil, 1.08), 'io'), (.03, cut1, 'in'), (.10, thru1, 'out'), (.22, swell(thru1, .95), 'io'), (.34, cut2, 'in'), (.46, swell(cut2, 1.06), 'out'), (.58, over, 'io'), (.67, cut3, 'in'), (.92, swell(cut3, 1.05), 'out'), (1.3, {}, 'io')])
	rise = dict(hip=V(-.2, .4, .4), hipr=V(-4, 0, 8), spine=V(-14, 0, -4), chest=V(-16, 0, -14), head=V(-8, 0, 12), hl=V(1.8, 1.8, 4.2), hr=V(-1.4, .4, 7.2), rl=V(-40, 0, 0), rr=V(-150, 0, 0), root=V(0, 0, 2.2), fpl=V(38, 0, 0), fpr=V(44, 0, 0), fl=V(0, .9, .2), vel=V(0, -.6, 0), b_hand1=V(0, -200, 0), b_hand2=V(0, -60, 0))
	slam = dict(hip=V(0, -.4, -.9), hipr=V(4, 0, 0), spine=V(12, 0, 0), chest=V(10, 0, -8), head=V(-14, 0, 6), hl=V(3.4, -1.8, -1.2), hr=V(-3.2, -2.6, -1.0), rl=V(100, 0, 0), rr=V(20, 0, 0), root=V(0, 0, .0), vel=V(0, 3.2, 0), b_hand1=V(0, 260, 0), b_hand2=V(0, 120, 0))
	hover = dict(spine=V(-8, 0, 0), chest=V(-10, 0, -10), head=V(-10, 0, 6), hl=V(3.2, .2, 3.6), hr=V(-3.4, -.2, 4.6), rl=V(20, 0, 0), rr=V(-110, 0, 0), root=V(0, 0, 2.6), fpl=V(40, 0, 0), fpr=V(48, 0, 0), fl=V(0, 1.0, .2), vel=V(0, 1.6, 0), b_hand1=V(0, 720, 0), b_hand2=V(0, 360, 0))
	fold = dict(hip=V(0, .3, -2.4), hipr=V(6, 0, 10), spine=V(20, 0, -8), chest=V(18, 0, -24), head=V(14, 0, 24), hl=V(-3.8, -2.0, .2), hr=V(3.8, -3.4, 3.8), rr=V(-60, 0, 60), vel=V(0, -2.4, 0), b_hand1=V(0, -120, 0))
	open_ = dict(hip=V(0, -1.4, -.6), spine=V(-8, 0, 4), chest=V(-12, 0, 6), head=V(-4, 0, 0), hl=V(3.2, 1.0, 2.2), hr=V(-3.8, .8, 3.0), rl=V(30, 0, 0), rr=V(-60, 0, 0), fl=V(0, -1.8, 0), vel=V(0, 3.6, 0), b_hand1=V(0, 240, 0))
	pull = dict(hip=V(-.2, .8, -.6), hipr=V(0, 0, 10), spine=V(-2, 0, -14), chest=V(-6, 0, -56), head=V(0, 0, 58), hl=V(-3.6, .4, -1.0), hr=V(-1.4, 1.8, 1.8), rl=V(70, 0, -30))
	throw = dict(hip=V(.3, -1.6, -1.0), hipr=V(4, 0, -12), spine=V(10, 0, 10), chest=V(6, 0, 10), head=V(-14, 0, -8), hl=V(2.4, -2.2, .6), hr=V(-1.4, 2.4, 1.4), rl=V(20, 0, 40), fl=V(.2, -2.4, 0), vel=V(0, 2.4, 0))
	atk = dict(claws=claws,
		blink=(.85, 1.15, [(-.85, {}), (-.34, fold, 'io'), (-.1, swell(fold), 'io'), (.05, open_, 'out'), (.4, swell(open_, .9), 'io'), (1.1, {}, 'io')]),
		fan=(.85, 1.15, [(-.85, {}), (-.3, pull, 'out'), (-.09, swell(pull), 'io'), (.03, throw, 'in'), (.14, plus(throw, dict(chest=V(0, 0, 14), hl=V(.6, 1.6, .4))), 'out'), (.4, swell(throw, .9), 'io'), (1.1, {}, 'io')]),
		summon=(.85, 1.25, [(-.85, {}), (-.3, rise, 'out'), (-.08, swell(rise, 1.12), 'io'), (.04, slam, 'in'), (.45, swell(slam, .92), 'io'), (1.2, {}, 'io')]),
		spiral=(.85, 1.85, [(-.85, {}), (-.3, rise, 'out'), (-.06, swell(rise, 1.08), 'io'), (.12, dict(hover, b_hand1=V(0, 0, 0), b_hand2=V(0, 0, 0)), 'back'), (1.35, hover, 'lin'), (1.8, dict(b_hand1=V(0, 720, 0), b_hand2=V(0, 360, 0)), 'io')]))
	kneel = dict(hip=V(0, .6, -5.4), hipr=V(-4, 0, 0), spine=V(10, 0, 4), chest=V(10, 0, 0), head=V(16, 6, 0), hl=V(-1.6, .2, -1.4), hr=V(-.4, -2.6, .2), fl=V(0, 1.4, .2), fr=V(0, 1.8, .2), fpl=V(60, 0, 0), fpr=V(60, 0, 0), b_hand1=V(0, 500, 0))
	reel = dict(hip=V(0, 1.6, -.4), hipr=V(-6, 0, 0), spine=V(-20, 0, 6), chest=V(-18, 0, 6), head=V(-28, 0, 0), hl=V(2.0, -.4, 2.6), hr=V(-1.6, .6, 4.0), fr=V(0, 1.6, 0), vel=V(0, -3, 0), b_hand1=V(0, 260, 0))
	last = plus(kneel, dict(spine=V(-26, 0, 0), chest=V(-22, 0, 0), head=V(-44, 0, 0), hl=V(3.6, .6, 3.4), hr=V(-3.4, .6, 1.8), b_hand1=V(0, 100, 0)))
	die = [(0, {}), (.16, reel, 'out'), (.55, kneel, 'io'), (.78, swell(kneel, 1.03), 'io'), (1.15, last, 'out'), (1.5, swell(last, 1.04), 'io')]
	breath = lambda p: dict(hl=V(.5 * math.sin(TAU * p), 0, .5 * math.sin(TAU * (p - .1))), rl=V(14 * math.sin(TAU * (p - .2)), 0, 0), root=V(0, 0, 0), b_hand1=V(0, 360 * p, 0), b_hand2=V(0, 3 * math.sin(TAU * p * 2), 0), b_dial=V(2 * math.sin(TAU * (p - .3)), 3 * math.sin(TAU * p), 0))
	stalk = lambda p: dict(b_hand1=V(0, 360 * p, 0), b_dial=V(4 * math.sin(TAU * 2 * (p - .3)), 4 * math.sin(TAU * (p - .15)), 0), hl=V(-.4, 1.2, -1.6))
	return Boss(f, st, atk, sp, aim=('L', 'R'), breath=breath, death=die, gait=dict(stride=3.3, lift=.95, duty=.62, bob=.30, shift=.35, roll=5, twist=12, arms=.8, lean=9, cross=.55, wind=3.2, nod=2, time=.72, extra=stalk)), P


def veit():
	"""Meister Veit, der Glockengießer: gebückter Riese, die gesprungene Dreizehnte über dem Schädel, im Rücken der Schmelzofen, der Klöppel schleift hinterher."""
	f = Figure(8.7)
	f.height = 21
	P = Palette(rim='ff9a48', dissolve='ffb050')
	skin = P.mat('skin', '1a0e16 48262c 7c4a3e b07c5c dcae84 fce0b8', .3, .28, .6)
	soot = P.mat('soot', '08070c 15111c 251c2a 40303e 645060 9c8494', .35, .3, .5)
	leather = P.mat('leather', '14080c 3a1a20 683024 98522e c88850 f0c488', .3, .28, .6)
	bronze = P.mat('bronze', '08141a 123838 2c6858 6e8c50 d4b45c fff4b8', .3, .32, .8, 1.5)
	gold = P.mat('gold', GOLD, .3, .35, .4, 1.6)
	iron = P.mat('iron', IRON, .3, .3, .4, 1.4)
	molten = P.mat('molten', 'e03c08 ff7a14 ffb430 ffe880 fffbe0 ffffff', .4, .6, .8, 0, 1.0)
	void = P.mat('void', '05040a 08060e 0e0a16 160f20 20162c 2c1e3a', .3, .3, .3)
	beard = P.mat('beard', '201c2c 443c50 746878 a89aa0 dccec4 fff4e4', .35, .35, .8)
	j = humanoid(f, hip=7.4, waist=9.2, neck=14.8, sw=4.1, arm=(4.7, 4.6), hand=2.0, leg=1.7, head=2.4)
	f.add(skin, ['hips', 'spine', 'chest'], [tube([(0, 0, 7.6), (0, -.3, 9.6), (0, .2, 12.6)], [2.4, 2.6, 2.9]), ball((0, -1.0, 9.9), (2.6, 2.1, 2.0)), tube([(-3.7, .3, 13.7), (3.7, .3, 13.7)], 1.65), ball((1.75, -1.35, 13.0), (1.9, 1.35, 1.5)), ball((-1.75, -1.35, 13.0), (1.9, 1.35, 1.5)), ball((0, 1.6, 14.0), (3.1, 1.9, 2.0)), ball((0, -2.9, 12.1), (.95, 1.3, 1.5), (0, 14, 0)).cut()], .8, .2)
	# Aufgerissene Brust: Schmelze dahinter, Risse laufen in Schultern und Bauch
	f.add(molten, 'chest', [ball((0, -1.55, 12.1), (1.0, .8, 1.5), (0, 14, 0))], 0, .13)
	crack = lambda pts, r: tube(pts, [r * (1 - i / len(pts)) + .05 for i in range(len(pts))])
	f.add(molten, ['spine', 'chest'], [crack([(.7, -2.5, 13.0), (1.5, -2.65, 13.5), (2.3, -2.45, 13.2), (3.2, -1.7, 13.9)], .26), crack([(-.7, -2.5, 12.6), (-1.5, -2.7, 12.4), (-2.2, -2.45, 13.1), (-3.1, -1.6, 13.4)], .26), crack([(.1, -2.65, 10.9), (.5, -3.05, 10.1), (.05, -3.1, 9.4), (.4, -2.8, 8.6)], .32)], 0, .09)
	# Lederschurz mit Werkzeuggurt
	f.add(leather, 'hips', [cyl((0, -.15, 7.9), (0, -.15, 9.0), 2.85, 2.85, .2)], 0, .16)
	f.add(gold, 'hips', [ring((0, -2.95, 8.45), (0, 1, 0), .75, .26)], 0, .1)
	f.cloth(leather, 'hips', lambda u, q: ((u - .5) * (4.8 + 1.4 * q), -2.8 - .5 * q + abs(u - .5) * 1.7, 8.7 - 6.6 * q), 30, 16, flow('apron', .12, .5), cutout=tatter(5, .14, 3), inner=soot)
	f.cloth(soot, 'hips', skirt(0, 8.6, 3.2, 2.7, 3.7, 7, .12), 60, 12, flow('kilt', .14, 1.5), closed=True, cutout=tatter(9, .35, 5))
	for x, y, z in ((2.8, -1.9, 7.9), (-2.9, -1.8, 7.7)):
		f.add(bronze, 'hips', [bell_solid((x, y, z - 1.7), 1.0, 1.7, .2), ring((x, y, z + .1), (0, 1, 0), .25, .1)], 0, .1, flow('bells', .1, 0, 0, weight=lambda v: np.clip((8.2 - v[:, 2]) / 2.2, 0, 1)))
	# Gewaltige Arme mit glühenden Adern
	limb(f, skin, 'uarm', 'farm', [1.75, 1.85, 1.25, 1.75, 1.05], .3, .19)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		d = unit(c - b)
		e = unit(b - a)
		f.add(molten, 'uarm' + n, [crack([a + e * .9 + V(s * .5, -1.6, 0), a + e * 1.9 + V(s * .9, -1.55, 0), a + e * 2.6 + V(s * .3, -1.65, 0), a + e * 3.7 + V(s * .5, -1.3, 0)], .24)], 0, .09)
		f.add(iron, 'farm' + n, [cyl(b + d * 1.5, c + d * .1, 1.95, 1.4, .18, 8)], 0, .15)
		f.add(gold, 'farm' + n, [ring(b + d * 1.6, d, 1.9, .22), ring(c - d * .1, d, 1.4, .2)] + [spike(b + d * (2.0 + .9 * i) + V(s * 1.6, .1, 0), b + d * (1.6 + .9 * i) + V(s * 2.9, .4, .2), .38) for i in range(2)], 0, .11)
		h0, t0 = j['hand' + n]
		f.add(leather, 'hand' + n, [ball(h0 + d * 1.1, (1.25, 1.2, 1.25))] + [tube([h0 + d * 1.2 + V(s * .5, y, 0), h0 + d * 2.1 + V(0, y, 0), h0 + d * 1.9 + V(-s * .8, y, 0)], .43) for y in (-.95, -.32, .32, .95)] + [tube([h0 + d * .8 + V(0, -1.0, 0), h0 + d * 1.6 + V(-s * .8, -1.3, 0)], .4)], .14, .14)
	limb(f, soot, 'thigh', 'shin', [1.85, 1.75, 1.3, 1.3, 1.0], .3, .19)
	boot(f, leather, iron, 1.15, 2.7, cuff=.7)
	# Schulter links: Glockenscherbe mit Zacken, rechts drei Kettenlagen
	a = j['uarmL'][0]
	f.add(bronze, 'uarmL', [ball(a + V(.5, 0, .6), (2.4, 2.35, 1.8)), ball(a + V(.3, 0, .1), (2.05, 2.0, 1.55)).cut(), box(a + V(0, 0, -1.5), (4, 4, 1.4)).cut(), spike(a + V(1.6, -1.0, 1.6), a + V(3.3, -1.6, 3.2), .55), spike(a + V(1.9, .7, 1.4), a + V(3.8, 1.0, 2.6), .55), spike(a + V(.5, 0, 2.2), a + V(1.2, .1, 4.1), .55)], .15, .15)
	f.add(gold, 'uarmL', [ring(a + V(.5, 0, .15), (.2, 0, 1), 2.3, .22)], 0, .12)
	a = j['uarmR'][0]
	f.add(iron, 'uarmR', [ring(a + V(-.15, 0, .5 - i * .8), (-.35, 0, 1), 1.95 + .08 * i, .34) for i in range(3)], 0, .12)
	# Schmelzofen auf dem Rücken: Kessel und zwei Esse-Rohre
	f.add(iron, 'chest', [cyl((0, 2.5, 11.4), (0, 3.4, 15.2), 2.0, 2.45, .25, 8), cyl((0, 3.3, 14.6), (0, 3.5, 15.6), 1.8, 1.9).cut(), cyl((-2.3, 2.6, 13.6), (-3.2, 3.6, 18.2), .72, .62, .1, 8), cyl((2.2, 2.6, 13.6), (2.9, 3.8, 17.0), .72, .62, .1, 8)], .08, .16)
	f.add(gold, 'chest', [ring((0, 3.4, 15.2), (0, .24, 1), 2.4, .24), ring((-3.2, 3.6, 18.1), (-.2, .2, 1), .68, .17), ring((2.9, 3.8, 16.9), (.2, .3, 1), .68, .17)], 0, .11)
	f.add(molten, 'chest', [ball((0, 3.3, 15.0), (1.85, 1.75, .45)), ball((-3.2, 3.6, 18.2), (.5, .5, .3)), ball((2.9, 3.8, 17.0), (.5, .5, .3)), box((0, 4.75, 12.9), (.7, .4, .6), (14, 0, 0))], 0, .13)
	f.add(leather, 'chest', [tube([(s * 1.4, 1.8, 15.0), (s * 2.3, .2, 15.3), (s * 2.4, -1.7, 14.3), (s * 2.0, -2.3, 12.4), (s * 2.6, -.6, 10.6)], .34, None) for s in (1, -1)], 0, .13)
	# Kopf: gesprungene Glocke, darunter Bart
	z = 14.6
	f.add(skin, 'head', [ball((0, -.8, z + 1.0), (1.35, 1.35, 1.3)), tube([(0, .4, z - .8), (0, -.1, z + .6)], 1.3), ball((0, -2.05, z + 1.15), (.45, .5, .4))], .3, .14)
	bw = lambda v: np.clip((z + .6 - v[:, 2]) / 4.5, 0, 1)
	f.add(beard, 'head', [tube([(x * .8, -1.75 + abs(x) * .3, z + .75), (x * 1.15, -2.7 + abs(x) * .25, z - .7), (x * .95, -3.0 + abs(x) * .2, z - 2.4), (x * .4, -2.9, z - 4.1 + abs(x) * .9)], [.5, .62, .5, .08]) for x in (-1.3, -.65, 0, .65, 1.3)] + [tube([(0, -2.2, z + .85), (s * .9, -2.4, z + .7), (s * 1.7, -2.1, z + .1)], [.3, .34, .06]) for s in (1, -1)], .1, .13, flow('beard', .14, 0, .6, 2, weight=bw))
	f.add(gold, 'head', [ring((0, -3.0, z - 2.7), (0, .1, 1), .62, .2)], 0, .1, flow('beard', .14, 0, .6, 2, weight=bw))
	slit = [box((s * 1.0, -2.6, z + 2.3), (.88, 1.5, .5), (0, s * 16, 0), .08).cut() for s in (1, -1)]
	f.add(bronze, 'head', [bell_solid((0, -.35, z + 1.0), 3.3, 5.0, .32), box((1.0, -2.6, z + 4.2), (.2, 1.5, 1.9), (0, 20, 0), .05).cut(), box((1.7, -2.7, z + 1.5), (.3, 1.5, .8), (0, -20, 0), .05).cut()] + slit, 0, .13)
	f.add(void, 'head', [ball((s * .98, -2.0, z + 2.2), (1.0, .5, .6)) for s in (1, -1)], 0, .12)
	f.add(molten, 'head', [ball((s * 1.0, -2.6, z + 2.3), (.66, .3, .34), (0, s * 16, 0)) for s in (1, -1)] + [ball((1.05, -1.6, z + 4.2), (.45, .4, 1.8), (0, 20, 0))], 0, .09)
	f.add(gold, 'head', [ring((0, -.35, z + 1.3), (0, 0, 1), 3.1, .26), ring((0, -.35, z + 4.5), (0, 0, 1), 1.98, .18)], 0, .12)
	f.add(iron, 'head', [ring((0, -.35, z + 6.4), (0, 1, 0), .8, .28), ring((0, -.35, z + 6.3), (1, 0, 0), .6, .24)], 0, .11)
	f.zoom(['head'], (0, -.4, z), 1.06)
	# Klöppel, im Modell senkrecht in der Rechten
	h0, t0 = j['handR']
	g = h0 + unit(t0 - h0) * 1.5
	at = lambda zz: g + V(0, 0, zz)
	f.add(iron, 'handR', [cyl(at(-3.4), at(8.2), .5, .62, .1, 8), ball(at(-3.5), .95), cyl(at(6.6), at(8.4), .85, 1.6, .1, 8)], .1, .13)
	f.add(leather, 'handR', [cyl(at(-1.4), at(1.4), .7, .7, .1, 8), cyl(at(3.0), at(5.0), .74, .74, .1, 8)], 0, .12)
	f.add(bronze, 'handR', [ball(at(9.9), (2.75, 2.75, 2.35)), cyl(at(11.7), at(13.2), 1.3, .85, .2)], .4, .17)
	f.add(gold, 'handR', [ring(at(9.9), (0, 0, 1), 2.7, .3), ring(at(8.2), (0, 0, 1), 1.55, .2)], 0, .12)
	f.add(molten, 'handR', [tube([at(9.9) + V(math.sin(q) * 2.1, math.cos(q) * 2.1, 1.5), at(9.9) + V(math.sin(q + .25) * 2.72, math.cos(q + .25) * 2.72, .5), at(9.9) + V(math.sin(q) * 2.5, math.cos(q) * 2.5, -1.2)], [.1, .22, .08]) for q in np.arange(6) * TAU / 6], 0, .1)
	f.hold = (g - h0) + V(1.3, -.4, 3.6)
	sp = [Spring('apron', 'hips', (0, -2.8, 8.6), (0, -3.0, 5.4), (0, -3.3, 2.2), k=80, c=8, grav=.8, drag=7, front=-1.6), Spring('kilt', 'hips', (0, 0, 8.6), (0, .1, 6), (0, .1, 3.4), k=90, c=8, grav=.7, drag=6),
		Spring('bells', 'hips', (0, 0, 8.4), (0, 0, 7.2), (0, 0, 6.2), k=120, c=3.5, grav=.95, drag=6, front=-3), Spring('beard', 'head', (0, -2.2, z + .6), (0, -2.9, z - 1.6), (0, -2.9, z - 4.0), k=80, c=6, grav=.8, drag=8, front=-2)]
	st = dict(plant=1.0, hip=V(-.3, .6, -.7), hipr=V(4, -3, 6), spine=V(8, 2, -4), chest=V(9, 0, 8), head=V(-36, -4, -8), hl=V(.9, -2.2, .4), hr=V(-1.4, .2, 1.6), rr=V(-133, 0, 52), fl=V(.9, -1.5, 0), fr=V(-.7, 1.1, 0), fpr=V(0, 0, -14), el=V(1, .5, 0), er=V(-1, .3, 0))
	heave = dict(hip=V(-.4, 1.2, -.9), hipr=V(-4, 0, -10), spine=V(-8, 0, -12), chest=V(-6, 0, -18), head=V(8, 0, 22), hr=V(.6, .6, 5.6), rr=V(28, 0, -20), hl=V(-3, -1, 2), grip=.8, fl=V(0, -.6, 0))
	top = dict(hip=V(0, 1.6, .7), hipr=V(-12, 0, -2), spine=V(-28, 0, -4), chest=V(-26, 0, -6), head=V(24, 0, 8), hr=V(2.6, -1.6, 12.6), rr=V(74, 0, -46), grip=1.0, fl=V(0, -1.0, .6), fpl=V(-14, 0, 0), jaw=V(10, 0, 0))
	hit = dict(hip=V(0, -2.4, -2.4), hipr=V(8, 0, 2), spine=V(22, 0, 2), chest=V(18, 0, 2), head=V(-30, 0, 0), hr=V(3.4, -5.2, 1.6), rr=V(212, 0, -48), grip=1.0, fl=V(.2, -2.8, 0), fr=V(0, .6, 0), fpr=V(26, 0, 0), vel=V(0, 2.6, 0))
	rebound = plus(hit, dict(hip=V(0, .5, .5), hr=V(0, .3, .8), rr=V(-8, 0, 0), head=V(8, 0, 0)))
	smash = (1.0, 1.45, [(-1.0, {}), (-.66, heave, 'io'), (-.26, top, 'out'), (-.09, swell(top, 1.05), 'io'), (.02, hit, 'in'), (.13, rebound, 'out'), (.28, hit, 'io'), (.62, swell(hit, .97), 'io'), (1.4, {}, 'io')])
	wind = dict(hip=V(-.6, .4, -.2), hipr=V(-4, -4, 4), spine=V(-10, -8, 0), chest=V(-8, -8, -10), head=V(4, 12, 20), hr=V(-2.6, .2, 9.0), rr=V(128, -38, -48), hl=V(2.6, -.6, 2.4), fr=V(-.8, 0, 0))
	ding = dict(hip=V(.5, -.2, -.8), hipr=V(-2, 4, 0), spine=V(-4, 8, 0), chest=V(-2, 6, 4), head=V(4, -16, 4), hr=V(-1.8, -.8, 9.4), rr=V(128, 42, -48), hl=V(3.4, .2, 3.8), fr=V(-.8, 0, 0), vel=V(-1.0, 1.0, 0))
	ringing = plus(ding, dict(head=V(0, 26, 0), rr=V(0, -26, 0), hr=V(-.8, 0, .2)))
	toll = (1.0, 1.75, [(-1.0, {}), (-.36, wind, 'out'), (-.1, swell(wind, 1.04), 'io'), (.02, ding, 'in'), (.12, ringing, 'out'), (.4, wind, 'io'), (.52, ding, 'in'), (.62, ringing, 'out'), (.88, wind, 'io'), (1.02, ding, 'in'), (1.12, ringing, 'out'), (1.7, {}, 'io')])
	dip = dict(hip=V(-.2, .7, -1.2), hipr=V(2, 0, 10), spine=V(8, 0, 6), chest=V(6, 0, 4), head=V(20, 0, -10), hl=V(-4.6, -3.0, 6.0), hr=V(-.8, .8, .6))
	back = dict(hip=V(-.3, 1.0, -.6), hipr=V(-2, 0, 12), spine=V(-10, 0, 16), chest=V(-10, 0, 26), head=V(4, 0, -44), hl=V(2.8, 1.2, 6.8), hr=V(-.6, .4, 1.0))
	fling = dict(hip=V(.4, -2.0, -1.6), hipr=V(6, 0, -12), spine=V(14, 0, -12), chest=V(10, 0, -22), head=V(-18, 0, 34), hl=V(-1.4, -5.6, 4.0), hr=V(-1.6, 1.6, .8), fl=V(0, -2.6, 0), fr=V(0, .4, 0), fpr=V(28, 0, 0), vel=V(0, 2.6, 0))
	pour = (.9, 1.1, [(-.9, {}), (-.52, dip, 'io'), (-.36, swell(dip, 1.04), 'io'), (-.14, back, 'out'), (.03, fling, 'in'), (.12, plus(fling, dict(hl=V(-1.6, 1.2, -4), chest=V(6, 0, -8))), 'out'), (.4, swell(fling, .92), 'io'), (1.05, {}, 'io')])
	low = dict(hip=V(0, 1.8, -1.6), hipr=V(10, 0, 0), spine=V(16, 0, 0), chest=V(10, 0, 0), head=V(16, 0, 0), hl=V(1.6, 1.8, 1.2), hr=V(-1.6, 1.0, .4), fl=V(0, -.6, 0), fr=V(0, 2.0, 0), fpr=V(24, 0, 0))
	ramA = dict(hip=V(0, -2.4, -1.2), hipr=V(16, 0, 0), spine=V(22, 0, 0), chest=V(12, 0, 8), head=V(24, 0, 0), hl=V(2.0, 1.4, -1.6), hr=V(-1.8, 1.6, 1.0), fl=V(0, -2.6, .2), fr=V(0, 2.4, 1.4), fpr=V(50, 0, 0), vel=V(0, 4.4, 0))
	ramB = dict(ramA, fl=V(0, 3.0, 1.4), fr=V(0, -3.2, .2), fpl=V(50, 0, 0), fpr=V(0, 0, 0), chest=V(12, 0, -8), hip=V(0, -2.4, -.7))
	skid = dict(hip=V(0, .4, -1.8), hipr=V(-4, 0, 0), spine=V(-4, 0, 0), chest=V(-8, 0, 6), head=V(-10, 0, 0), hl=V(2.0, -1.8, 2.0), hr=V(-1.8, -.6, .8), fl=V(0, -2.6, 0), fr=V(0, -.4, 0), fpl=V(-10, 0, 0), vel=V(0, -1.6, 0))
	charge = (.9, 1.15, [(-.9, {}), (-.35, low, 'out'), (-.08, swell(low), 'io'), (.04, ramA, 'in'), (.17, ramB, 'io'), (.30, ramA, 'io'), (.43, ramB, 'io'), (.6, skid, 'out'), (1.1, {}, 'io')])
	stag = dict(hip=V(.4, 1.6, -.6), hipr=V(-8, 0, 6), spine=V(-22, 6, 4), chest=V(-16, 6, 6), head=V(4, 18, 0), hl=V(3.0, -1.4, 5.0), hr=V(-1.6, .2, 2.0), fl=V(0, .8, 0), fr=V(0, 1.8, 0), vel=V(0, -2, 0))
	knee = dict(hip=V(0, .8, -3.6), hipr=V(2, 0, 0), spine=V(4, 0, 0), chest=V(6, 0, 0), head=V(20, -10, 0), hl=V(-1.6, -1.8, 1.4), hr=V(-.4, -1.2, 1.4), fl=V(.4, 1.6, .2), fr=V(-.2, 2.2, .2), fpl=V(60, 0, 0), fpr=V(60, 0, 0))
	down = dict(hip=V(0, -1.6, -4.4), hipr=V(24, 4, 0), spine=V(30, 6, 0), chest=V(20, 0, 0), head=V(24, 10, 0), hl=V(1.6, -3.6, 3.2), hr=V(-1.0, -2.6, 2.0), fl=V(.4, 1.4, .2), fr=V(-.2, 2.2, .2), fpl=V(70, 0, 0), fpr=V(70, 0, 0))
	die = [(0, {}), (.2, stag, 'out'), (.42, swell(stag, 1.08), 'io'), (.72, knee, 'in'), (.98, swell(knee, 1.02), 'io'), (1.25, down, 'in'), (1.5, swell(down, 1.01), 'out')]
	breath = lambda p: dict(hip=V(0, 0, .18 * math.sin(TAU * 2 * p)), chest=V(-3 * math.sin(TAU * 2 * p), 0, 0), hl=V(0, 0, .4 * math.sin(TAU * (2 * p - .15))), head=V(3 * math.sin(TAU * (2 * p - .2)), 4 * math.sin(TAU * (p - .1)), 0))
	drag = lambda p: dict(rr=V(5 * math.sin(TAU * 2 * p), 0, 8 * math.sin(TAU * p)), hr=V(0, .5 * math.sin(TAU * p), .3 * math.sin(TAU * (2 * p + .2))), head=V(0, 5 * math.sin(TAU * (p - .15)), 0))
	return Boss(f, st, dict(smash=smash, toll=toll, pour=pour, charge=charge), sp, floor=[(at(9.9), 2.5, 'rr'), (at(-3.5), .9, 'hr')], aim=('R',), breath=breath, death=die, gait=dict(stride=2.7, lift=1.5, duty=.64, bob=.62, shift=.95, roll=7, twist=9, arms=.9, lean=5, limp=.22, wind=1.6, nod=4, time=.86, extra=drag)), P


def wassermann():
	"""Der Wassermann: runder Gastgeber mit Froschmaul. Sein Gehrock läuft unten in Wasser aus, der Bauch schwingt nach."""
	from models_water import PORZ
	f = Figure(8.6)
	f.height = 24
	P = Palette(rim='58f0d0', dissolve='a0ffe0')
	coat = P.mat('coat', '04141c 0a3238 14605a 2a9270 6cd094 d4fcc0', .3, .28, .6, .5)
	inn = P.mat('inn', '200618 500c30 90183c c83450 f4706c ffb8a4', .3, .28, .5)
	skin = P.mat('skin', '0c2c3c 1c6068 3c9c90 7cd4a4 c8f8c0 ffffe8', .22, .3, .5, 1.0)
	belly = P.mat('belly', '2c5060 649c98 a8d4b4 dcf0c4 fcffe8 ffffff', .2, .3, .3, .6)
	weed = P.mat('weed', '04201c 0a4034 187048 44a850 a0e060 ecffa0', .35, .4, .8, .5)
	gold = P.mat('gold', GOLD, .3, .35, .4, 1.6)
	black = P.mat('black', '060a18 0e1a2c 1a3048 2c4e68 508098 9cd0d4', .35, .28, .4, 1.0)
	por = P.mat('por', PORZ, .3, .25, .3, 1.4)
	blau = P.mat('blau', '0c1c58 1c3c98 3468d0 70a4f0 b8dcff ffffff', .3, .3, .3, 1.0)
	water = P.mat('water', '0a5c70 16a0a4 3cd8c4 98f8dc e8fff4 ffffff', .3, .5, 1.0, 1.4, .5)
	soul = P.mat('soul', '20d8a0 70ffc8 c0ffe8 ffffff ffffff ffffff', 0, .6, .3, 0, 1.0)
	eye = P.mat('eye', 'f0a010 ffd040 fff080 ffffd8 ffffff ffffff', 0, .5, .2, 0, 1.0)
	cat = P.mat('cat', '1c0c10 40201c 70402c a06840 d09c60 f4d49c', .3, .3, .8)
	j = humanoid(f, hip=7.6, waist=9.4, neck=14.4, sw=2.9, arm=(4.1, 4.0), hand=1.7, leg=1.5, head=2.6)
	wob = flow('belly', 0, 0, 0, weight=lambda v: np.clip((-v[:, 1] - .2) / 3.0, 0, 1) * np.clip((13.6 - v[:, 2]) / 2.5, 0, 1))
	f.add(inn, ['hips', 'spine', 'chest'], [ball((0, -1.35, 10.0), (3.05, 2.75, 3.0)), tube([(0, 0, 8.0), (0, 0, 13.4)], [2.2, 2.0])], .8, .19, wob)
	f.add(gold, 'spine', [ball((s * .7, -3.85 + .13 * (i - 1.7) ** 2 * 1.3, 11.9 - i * 1.0), .26) for s in (1, -1) for i in range(4)] + [tube([(-2.5, -2.7, 9.9), (-1.2, -3.95, 8.9), (.6, -4.1, 8.9), (2.2, -3.1, 10.0)], .15), ball((-2.5, -2.9, 9.7), (.5, .3, .5))], 0, .1, wob)
	f.add(coat, ['spine', 'chest'], [tube([(-2.8, .1, 13.3), (2.8, .1, 13.3)], 1.45)] + [tube([(s * 2.0, -1.3, 14.0), (s * 2.95, -1.35, 11.4), (s * 3.1, -.7, 8.6)], [.95, 1.0, .9]) for s in (1, -1)] + [ball((0, 1.1, 11), (3.1, 1.8, 3.7))], .5, .18)
	f.add(gold, ['spine', 'chest'], [tube([(s * 1.4, -2.05, 14.2), (s * 2.1, -2.55, 12.4), (s * 2.25, -2.45, 10.6), (s * 2.35, -1.75, 8.4)], .18) for s in (1, -1)], 0, .1)
	f.cloth(water, 'hips', skirt(0, 9.0, .15, 2.6, 6.2, 8, .16, .9, 1.8), 92, 18, flow('tails', .42, 2.0, 1.0), closed=True, cutout=lambda u: .1 + .9 * min(1, abs(((u + .5) % 1) - .5) * 4.0) * (1 - .10 * math.sin(u * TAU * 11)))
	f.cloth(coat, 'hips', skirt(0, 9.4, 1.6, 2.75, 5.9, 8, .16, .9, 1.6), 92, 18, flow('tails', .40, 2.0, 1.0), closed=True, cutout=lambda u: .12 + .88 * min(1, abs(((u + .5) % 1) - .5) * 4.0) * (1 - .10 * abs(math.sin(u * TAU * 6))), inner=inn)
	pud = lambda v, pose, uv: v + np.stack([.35 * np.sin(TAU * float(pose.get('t', 0)) * 1 + v[:, 1]), .3 * np.cos(TAU * float(pose.get('t', 0)) + v[:, 0]), 0 * v[:, 0]], 1)
	for s, n in ((1, 'L'), (-1, 'R')):
		q = j['foot' + n][0]
		f.add(water, 'foot' + n, [ball((q[0] + math.sin(a) * 1.4, q[1] - .8 - math.cos(a) * 1.7, .12), (1.25, 1.0, .26)) for a in np.arange(5) * TAU / 5], .6, .15, pud)
	limb(f, black, 'thigh', 'shin', [1.45, 1.35, .95, 1.05, .75])
	boot(f, black, gold, .98, 2.9, cuff=.55)
	limb(f, coat, 'uarm', 'farm', [1.4, 1.35, 1.05, 1.2, 1.0])
	for s, n in ((1, 'L'), (-1, 'R')):
		b, c = j['farm' + n]
		d = unit(c - b)
		f.add(inn, 'farm' + n, [cyl(b + d * 2.3, c, 1.35, 1.7, .15), cyl(c - d * .5, c + d * .5, 1.4, 1.45).cut()], 0, .13)
		f.add(gold, 'farm' + n, [ring(b + d * 2.4, d, 1.38, .16), ring(c - d * .1, d, 1.62, .13)], 0, .09)
		f.add(por, 'farm' + n, [ring(c, d, 1.0, .42), ring(c + d * .3, d, .9, .3)], .05, .12)
		claw_hand(f, skin, skin, n, 1.4, n=3, long=.9, curl=.4)
	z = 14.5
	f.add(por, 'chest', [ball((x, -1.9 - .25 * (i % 2), z - .5 - i * .75), (1.35 - .22 * i, .55, .62)) for i, x in enumerate((0, .1, -.1))], .15, .12)
	f.add(blau, 'chest', [ball((0, -2.45, z - .2), (.5, .3, .5))], 0, .09)
	# Breiter Froschkopf: Oberkiefer am Kopf, Unterkiefer eigener Teil, Kehlsack
	puffer = lambda v, pose, uv: (v - V(0, -1.2, z + .5)) * (1 + float(pose.get('puff', 0)) * np.clip((z + 1.0 - v[:, 2:3]) / 1.2, 0, 1)) + V(0, -1.2, z + .5)
	f.add(skin, 'head', [ball((0, -.3, z + 2.1), (2.55, 2.0, 1.5)), ball((0, -1.55, z + 1.75), (2.7, 1.55, .8)), ball((1.4, -.75, z + 3.3), (1.05, 1.0, 1.0)), ball((-1.4, -.75, z + 3.3), (1.05, 1.0, 1.0)), ball((.32, -3.0, z + 2.15), .24), ball((-.32, -3.0, z + 2.15), .24)], .4, .13)
	f.add(inn, 'head', [ball((0, -1.0, z + 1.15), (2.3, 1.7, .4))], 0, .13)
	f.add(skin, 'jaw', [ball((0, -1.35, z + .85), (2.6, 1.65, .55)), ball((0, .1, z + .7), (2.0, 1.4, .8))], .3, .13)
	f.add(belly, 'jaw', [ball((0, -1.25, z + .35), (2.15, 1.45, .8))], 0, .12, puffer)
	f.add(eye, 'head', [ball((s * 1.45, -1.35, z + 3.4), (.72, .5, .68)) for s in (1, -1)], 0, .08)
	f.add(black, 'head', [ball((s * 1.4, -1.82, z + 3.38), (.46, .12, .15)) for s in (1, -1)], 0, .05)
	f.add(skin, 'head', [tube([(s * .5, -1.6, z + 3.85), (s * 1.5, -1.75, z + 4.12), (s * 2.35, -1.2, z + 3.8)], .28) for s in (1, -1)], 0, .09)
	bw = lambda v: np.clip((z + 2.2 - v[:, 2]) / 5.0, 0, 1)
	f.add(weed, 'head', [tube([(s * 2.3, -.7 + .5 * i, z + 2.4), (s * (3.0 + .2 * i), -1.0 + .5 * i, z + .8), (s * (2.7 + .4 * i), -1.4 + .4 * i, z - 1.4), (s * (2.3 + .5 * i), -1.4 + .4 * i, z - 3.2 - .5 * i)], [.45, .62, .48, .05]) for s in (1, -1) for i in range(3)], .1, .12, flow('beard', .22, 0, .8, 1.5, weight=bw))
	f.add(weed, 'head', [tube([(s * .35, -3.0, z + 1.75), (s * 1.6, -3.1, z + 1.45), (s * 3.0, -2.4, z + 2.0), (s * 3.7, -2.0, z + 3.1)], [.3, .42, .28, .04]) for s in (1, -1)], 0, .1)
	h = V(.1, .2, z + 4.0)
	f.add(black, 'head', [cyl(h, h + V(0, 0, .45), 2.75, 2.75, .12), cyl(h + V(0, 0, .3), h + V(.45, .3, 4.4), 1.7, 2.15, .18, 0)], .05, .14)
	f.add(inn, 'head', [ring(h + V(.06, 0, .95), (.1, .07, 1), 1.8, .36)], 0, .1)
	f.add(gold, 'head', [box(h + V(.2, -1.95, 1.0), (.48, .2, .52), bevel=.08), ring(h + V(.45, .3, 4.35), (.1, .07, 1), 2.1, .12)], 0, .08)
	rw = lambda v: np.clip((v[:, 2] - h[2] - 1.0) / 5.5, 0, 1)
	reed = flow('reed', .10, 0, .4, 1.5, weight=rw)
	f.add(weed, 'head', [spike(h + V(1.6, -.7, 1.0), h + V(1.6 + q, -.5, 5.2 + .8 * (i % 2)), .32) for i, q in enumerate((.6, 1.9, 3.1))], 0, .09, reed)
	f.add(cat, 'head', [tube([h + V(2.1, -.7, 4.4), h + V(2.5, -.7, 6.6)], .5)], 0, .1, reed)
	# Tasse rechts, Kanne links
	i0 = len(f.parts)
	cr = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.3
	q = cr + V(-.2, -1.1, .7)
	f.add(por, 'handR', [cyl(q, q + V(0, 0, .35), 1.2, 2.5, .12)], 0, .11)
	f.add(blau, 'handR', [ring(q + V(0, 0, .42), (0, 0, 1), 2.2, .17)], 0, .08)
	f.add(soul, 'handR', [ball(q + V(0, 0, .8), (1.75, 1.75, .5)), tube([q + V(1.0, -1.4, .8), q + V(2.0, -1.8, 2.0), q + V(1.4, -1.8, 3.3)], [.38, .24, .03])], 0, .1)
	f.add(por, 'handR', [cyl(q + V(0, 0, 1.0), q + V(0, 0, 3.2), 1.8, 1.05, .2), cyl(q + V(0, 0, 3.1), q + V(0, 0, 3.5), .75, .85, .08), ring(q + V(-1.75, -.2, 2.1), (.2, 1, 0), .66, .22)], .05, .11)
	f.add(blau, 'handR', [ring(q + V(0, 0, 1.45), (0, 0, 1), 1.72, .18)] + [ball(q + V(math.sin(a) * 1.5, -math.cos(a) * 1.5, 2.25), .26) for a in (-1, -.35, .35, 1)], 0, .08)
	i1 = len(f.parts)
	cl = j['handL'][0] + unit(j['handL'][1] - j['handL'][0]) * 1.3
	k = cl + V(2.0, -.9, .1)
	f.add(por, 'handL', [ball(k, (2.05, 1.95, 1.75)), cyl(k + V(0, 0, 1.3), k + V(0, 0, 1.9), 1.15, .95, .1), ball(k + V(0, 0, 2.3), .42), tube([k + V(1.5, -.3, -.2), k + V(3.0, -.6, .5), k + V(3.6, -.7, 1.8)], [.65, .45, .32]), ring(k + V(-2.0, .2, .2), (0, 1, 0), 1.0, .26)], .12, .12)
	f.add(blau, 'handL', [ring(k + V(0, 0, 1.0), (0, 0, 1), 1.68, .16)] + [ball(k + V(math.sin(a) * 1.95, -math.cos(a) * 1.9, -.1), .38) for a in (-.8, 0, .8)], 0, .09)
	i2 = len(f.parts)
	f.zoom(['head', 'jaw'], (0, 0, z), 1.10)
	sp = [Spring('belly', 'spine', (0, 0, 10.6), (0, -1.5, 10.2), (0, -3.6, 9.6), k=150, c=6.5, grav=.12, drag=-2, front=-3, stretch=1.25), Spring('tails', 'hips', (0, .3, 9.4), (0, 1.0, 5.4), (0, 2.0, 1.2), k=50, c=5.5, grav=.7, drag=9),
		Spring('beard', 'head', (0, -.6, z + 2.2), (0, -1.1, z - .4), (0, -1.3, z - 3.2), k=110, c=7, grav=.6, drag=6, front=-1, most=1.5), Spring('reed', 'head', h + V(1.5, 0, 1), h + V(2, 0, 3.8), h + V(2.4, 0, 6.5), k=190, c=6, grav=0, drag=6, front=-1.2, most=1.3)]
	st = dict(hip=V(.3, .3, -.3), hipr=V(-4, 3, -6), spine=V(-6, -3, 2), chest=V(0, -2, 10), head=V(6, 6, -8), hl=V(2.4, -2.4, 4.4), hr=V(-2.0, -2.6, 6.0), fl=V(1.0, -.9, 0), fr=V(-1.1, .5, 0), fpl=V(0, 0, 14), fpr=V(0, 0, -16), el=V(1, .5, .1), er=V(-1, .5, 0))
	tip = dict(hip=V(-.4, .8, .1), hipr=V(-4, 0, 10), spine=V(-10, 0, 10), chest=V(-10, 0, 14), head=V(0, -8, -20), hl=V(2.0, 1.0, 7.0), hr=V(-.4, 1.0, -1.4), tiltL=V(0, -24, 0), puff=.25)
	pourp = dict(hip=V(.3, -1.6, -1.0), hipr=V(6, 0, -10), spine=V(16, 0, -8), chest=V(10, 0, -14), head=V(-18, 6, 18), jaw=V(20, 0, 0), hl=V(-.6, -3.6, 3.4), hr=V(-1.8, 1.8, 1.4), tiltL=V(10, 78, 0), fl=V(0, -2.2, 0), fr=V(0, .4, 0), fpr=V(24, 0, 0), vel=V(0, 1.8, 0))
	sweepp = plus(pourp, dict(chest=V(0, 0, 24), hl=V(2.4, .4, .4), head=V(0, -6, -16)))
	offer = dict(hip=V(0, 1.0, .1), hipr=V(-6, 0, -10), spine=V(-12, 0, -8), chest=V(-12, 0, -16), head=V(10, 0, 26), hr=V(-1.6, 1.4, 6.6), hl=V(1.0, 1.0, -1.6), tiltR=V(-18, 0, 0), puff=.3)
	toss = dict(hip=V(.2, -1.8, -1.2), hipr=V(6, 0, 8), spine=V(18, 0, 6), chest=V(14, 0, 14), head=V(-22, 0, -22), jaw=V(28, 0, 0), hr=V(.4, -4.2, .2), hl=V(2.2, 2.0, .8), tiltR=V(48, 0, 0), fr=V(0, -2.4, 0), fl=V(0, .8, 0), vel=V(0, 2.6, 0))
	inhale = dict(hip=V(0, 1.2, .5), hipr=V(-10, 0, 0), spine=V(-18, 0, 0), chest=V(-12, 0, 0), head=V(16, 0, 0), hl=V(2.4, .8, 3.0), hr=V(-2.2, .8, 2.0), fl=V(0, 0, .3), puff=.55)
	bump = dict(hip=V(0, -3.6, -1.6), hipr=V(-8, 0, 0), spine=V(-14, 0, 0), chest=V(6, 0, 0), head=V(4, 0, 0), jaw=V(34, 0, 0), hl=V(3.2, 2.6, 1.8), hr=V(-3.2, 2.6, 1.2), fl=V(.4, -3.0, 0), fr=V(-.4, -2.4, 0), vel=V(0, 3.4, 0), puff=-.1)
	crouch = dict(hip=V(0, .3, -2.4), hipr=V(6, 0, 0), spine=V(18, 0, 0), chest=V(14, 0, 0), head=V(10, 0, 0), hl=V(-.4, -.4, -3.0), hr=V(.6, -.4, -4.0), puff=.2)
	call = dict(hip=V(0, 0, .8), hipr=V(-6, 0, 0), spine=V(-16, 0, 0), chest=V(-14, 0, 0), head=V(-18, 0, 0), jaw=V(36, 0, 0), hl=V(3.0, .4, 8.6), hr=V(-3.0, .4, 7.2), fpl=V(24, 0, 0), fpr=V(24, 0, 0), fl=V(0, 0, .8), fr=V(0, 0, .8), puff=.6, vel=V(0, 1.0, 0))
	laugh = plus(call, dict(hip=V(0, 0, -1.1), head=V(12, 0, 0), jaw=V(-18, 0, 0), spine=V(8, 0, 0), hl=V(0, 0, -1.4), hr=V(0, 0, -1.4), puff=-.4, fpl=V(-24, 0, 0), fpr=V(-24, 0, 0), fl=V(0, 0, -.8), fr=V(0, 0, -.8)))
	atk = dict(pour=(1.0, 1.25, [(-1.0, {}), (-.36, tip, 'out'), (-.1, swell(tip, 1.05), 'io'), (.04, pourp, 'in'), (.45, sweepp, 'io'), (.62, swell(sweepp, .95), 'io'), (1.2, {}, 'io')]), cups=strike(1.0, offer, toss, 1.15, plus(toss, dict(hr=V(1.4, .8, -1.4), chest=V(4, 0, 10))), hold=.28),
		smash=strike(1.0, inhale, bump, 1.05, plus(bump, dict(hip=V(0, .7, .3), chest=V(4, 0, 0))), low=crouch, hold=.22),
		flood=(1.0, 1.6, [(-1.0, {}), (-.4, crouch, 'io'), (-.12, swell(crouch, 1.08), 'io'), (.06, call, 'back'), (.22, laugh, 'io'), (.38, call, 'io'), (.54, laugh, 'io'), (.70, call, 'io'), (.86, laugh, 'io'), (1.0, call, 'io'), (1.55, {}, 'io')]))
	stag = dict(hip=V(.4, 1.4, -.4), hipr=V(-8, 6, 0), spine=V(-18, 8, 0), chest=V(-12, 6, 0), head=V(-10, 12, 0), jaw=V(30, 0, 0), hl=V(2.4, 0, 4.0), hr=V(-2.4, 0, 3.0), tiltL=V(0, 40, 0), tiltR=V(0, -40, 0), puff=.5, fr=V(0, 1.0, 0))
	sit = dict(hip=V(0, 2.0, -5.0), hipr=V(-14, 0, 0), spine=V(6, 4, 0), chest=V(8, 4, 0), head=V(18, 8, 0), hl=V(1.8, -1.0, -3.0), hr=V(-1.6, -1.0, -4.0), tiltL=V(0, 70, 0), tiltR=V(0, -60, 0), fl=V(.6, -3.0, .2), fr=V(-.6, -3.4, .2), fpl=V(-14, 0, 0), fpr=V(-14, 0, 0), puff=-.2)
	die = [(0, {}), (.18, stag, 'out'), (.38, swell(stag, 1.1), 'io'), (.62, sit, 'in'), (.74, plus(sit, dict(hip=V(0, 0, .7), head=V(-14, 0, 0))), 'out'), (.88, sit, 'io'), (1.5, swell(sit, 1.02), 'io')]
	breath = lambda p: dict(puff=.16 + .16 * math.sin(TAU * 2 * p) + .2 * max(0, math.sin(TAU * (p - .5))) ** 6, tiltR=V(5 * math.sin(TAU * p), 6 * math.sin(TAU * (p - .2)), 0), tiltL=V(0, 8 * math.sin(TAU * (p - .3)), 0), hr=V(0, 0, .5 * math.sin(TAU * p)), hl=V(0, 0, .4 * math.sin(TAU * (p - .4))))
	wad = lambda p: dict(tiltR=V(0, 9 * math.sin(TAU * p), 0), tiltL=V(0, 9 * math.sin(TAU * (p - .15)), 0), puff=.12 * math.sin(TAU * 2 * p), head=V(0, -5 * math.sin(TAU * p), 0))
	b = Boss(f, st, atk, sp, breath=breath, death=die, gait=dict(stride=2.4, lift=1.3, duty=.6, bob=.5, shift=1.0, roll=9, twist=10, arms=.35, lean=-1, wind=1.8, nod=3, time=.86, extra=wad))
	return upright(b, [(i0, i1, 'handR', cr), (i1, i2, 'handL', cl)]), P


def hakenmann():
	"""Hakenmann: hagerer Ertrunkener im Ölmantel. Der Bootshaken ist länger als er selbst, die Laterne pendelt daran."""
	f = Figure(8.4)
	f.height = 21
	P = Palette(rim='58f0d0', dissolve='a0ffe0')
	oil = P.mat('oil', '1c0e08 54300c 985c14 d8982c fcd460 fff8c4', .3, .28, .5, 1.1)
	dark = P.mat('dark', '05070e 0c121c 16202e 263648 3e566a 6c8c98', .35, .28, .4, .6)
	weed = P.mat('weed', '04201c 0a4034 187048 44a850 a0e060 ecffa0', .35, .4, .8, .5)
	skin = P.mat('skin', '0c2434 24506a 508c9c 94c8c0 dcf8e0 ffffff', .25, .3, .4, .8)
	iron = P.mat('iron', IRON, .3, .35, .4, 1.6)
	wood = P.mat('wood', '180c0c 40201c 703c28 a06038 cc9054 f0c890', .3, .3, .8)
	rope = P.mat('rope', '2a1c14 5c4028 946c40 c89c60 ecd098 fff4d0', .3, .3, .8)
	gas = P.mat('gas', '28c878 5cf098 a8ffb8 e8ffd8 ffffff ffffff', 0, .5, .3, 0, 1.0)
	shell = P.mat('shell', BONE, .3, .3, .5)
	j = humanoid(f, hip=9.2, waist=10.8, neck=15.4, sw=2.6, arm=(4.6, 4.7), hand=1.8, leg=1.2, head=2.4)
	f.add(oil, ['hips', 'spine', 'chest'], [tube([(0, 0, 9.2), (0, .1, 11.2), (0, .4, 13.8)], [1.75, 1.6, 2.2]), tube([(-2.4, .3, 14.2), (2.4, .3, 14.2)], 1.35), ball((0, 1.4, 14.2), (2.2, 1.3, 1.5))], .8, .18)
	f.add(dark, ['spine', 'chest'], [tube([(0, -1.5, 14.4), (0, -1.75, 12.6), (0, -1.55, 10.8)], [.75, .55, .4])], 0, .13)
	f.add(shell, ['spine', 'chest'], [ball((s * .75, -1.95 + .1 * i, 13.6 - i * 1.0), .22) for s in (1, -1) for i in range(3)], 0, .09)
	coatfn = lambda u, q: (lambda p: p)(skirt(0, 10.9, 1.4, 1.75, 4.6, 6, .16, .9, 1.6)(u, q))
	f.cloth(oil, 'hips', coatfn, 84, 20, flow('coat', .34, 1.6, 1.0), closed=True, cutout=lambda u: (.42 + .58 * min(1, abs(((u + .5) % 1) - .5) * 5)) * (1 - .14 * abs(math.sin(u * TAU * 4.5)) - .08 * math.sin(u * TAU * 13)), inner=dark)
	f.add(rope, 'spine', [ring((0, 0, 10.7), (.1, 0, 1), 1.85, .33), ring((0, 0, 10.1), (-.1, 0, 1), 1.95, .33)], 0, .12)
	f.add(rope, 'hips', [tube([(1.3, -1.9, 10.3), (1.6, -2.3, 8.2), (1.3, -2.4, 6.2)], [.3, .28, .42]), tube([(1.0, -1.9, 10.3), (.8, -2.3, 8.6), (.9, -2.4, 7.2)], [.28, .26, .4])], 0, .12, flow('rope', .1, 0, weight=lambda v: np.clip((10.4 - v[:, 2]) / 4.2, 0, 1)))
	limb(f, oil, 'uarm', 'farm', [1.3, 1.2, .9, 1.0, .85])
	for s, n in ((1, 'L'), (-1, 'R')):
		b, c = j['farm' + n]
		d = unit(c - b)
		f.add(oil, 'farm' + n, [cyl(b + d * 2.6, c - d * .1, 1.0, 1.55, .12), cyl(c - d * .7, c + d * .4, 1.25, 1.3).cut()], 0, .13)
		claw_hand(f, skin, shell, n, 1.35, long=1.3, curl=.5)
	limb(f, dark, 'thigh', 'shin', [1.15, 1.1, .85, .9, .7])
	boot(f, dark, None, .98, 2.6, cuff=.75)
	# Netz über der linken Schulter
	f.cloth(weed, 'chest', lambda u, q: (1.2 + 2.6 * u + .3 * math.sin(q * 6 + u * 9), 1.9 - 4.2 * u + .3 * math.sin(q * 5), 15.7 - .7 * abs(u - .4) - (5.6 + 2.6 * math.sin(u * 8)) * q), 22, 18, flow('net', .3, 1.2), cutout=tatter(5, .5, 3), inner=dark)
	f.add(shell, 'chest', [ball((x, y, zz), r) for x, y, zz, r in ((2.8, -.7, 15.5, .55), (2.1, -1.2, 15.3, .38), (3.3, .2, 15.3, .42), (-2.9, -.7, 15.2, .45), (-2.3, -1.2, 14.9, .32))] + [spike((3.0, .9, 15.3), (3.4, 1.3, 16.9), .4)], 0, .1)
	z = 15.4
	f.add(dark, 'head', [ball((0, .1, z + 1.6), (1.55, 1.5, 1.7))], 0, .14)
	f.add(skin, 'head', [ball((0, -.75, z + 1.2), (1.2, 1.05, 1.05)), spike((0, -1.5, z + 1.7), (0, -2.55, z + .85), .36), tube([(-.8, -1.35, z + 1.0), (.8, -1.35, z + 1.0)], .33)], .2, .1)
	f.add(gas, 'head', [ball((s * .6, -1.6, z + 1.72), (.42, .26, .3)) for s in (1, -1)], 0, .07)
	# Südwester: vorn aufgebogen, hinten lange Krempe
	brim = [(math.sin(a) * 2.45, .45 - math.cos(a) * (1.75 if math.cos(a) > 0 else 3.3), z + 2.45 + 1.0 * max(0, math.cos(a)) - .95 * max(0, -math.cos(a))) for a in np.linspace(-math.pi, math.pi, 19)]
	f.add(oil, 'head', [ball((0, .25, z + 2.7), (1.8, 1.75, 1.7)), tube(brim, .55, ((0, 0, 1), .4))], .4, .13)
	f.add(dark, 'head', [ring((0, .25, z + 2.85), (0, 0, 1), 1.78, .2)], 0, .1)
	bw = lambda v: np.clip((z + .7 - v[:, 2]) / 5.0, 0, 1)
	f.add(weed, 'head', [tube([(x, -1.4 + abs(x) * .3, z + .7), (x * 1.7, -2.1 + abs(x) * .3, z - 1.0), (x * 2.1, -2.3 + abs(x) * .3, z - 3.0 - (i % 2) * 1.4)], [.36, .36, .04]) for i, x in enumerate((-1.1, -.6, -.05, .5, 1.05))], .1, .11, flow('beard', .24, 0, .8, 1.5, weight=bw))
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.2
	at = lambda x, zz, y=0: h + V(x, y, zz)
	f.add(wood, 'handR', [cyl(at(0, -9.4), at(0, 11), .36, .36, .05)], 0, .12)
	f.add(rope, 'handR', [ring(at(0, zz), (0, .1, 1), .42, .17) for zz in (-1.6, -1.2, 1.6, 2.0, 9.4, 9.8)], 0, .1)
	f.add(iron, 'handR', [cyl(at(0, 9.9), at(0, 12.2), .62, .5, .08, 6), tube([at(0, 12), at(0, 14.2), at(.1, 16.6)], [.52, .44, .04]), tube([at(0, 12.8), at(1.7, 14.9), at(3.9, 14.8), at(4.8, 12.9), at(4.3, 11.0), at(3.0, 10.2)], [.5, .6, .6, .52, .42, .04]), spike(at(4.6, 12.6), at(3.5, 12.9), .3), cyl(at(0, -9.6), at(0, -10.8), .45, .1, .05, 6)], .06, .11)
	f.hold = (h - j['handR'][0]) + V(1.0, 0, -4.2)
	# Laterne hängt an kurzer Kette
	q = at(-1.4, 6.2, -.2)
	lamp = swing('lamp', at(0, 9.6), at(-1.4, 5.4))
	f.add(rope, 'handR', [tube([at(0, 9.6), q + V(0, 0, 2.8)], .13)], 0, .08, lamp)
	f.add(iron, 'handR', [cyl(q + V(0, 0, 1.5), q + V(0, 0, 2.9), 1.3, .2, .05, 6), cyl(q + V(0, 0, -1.1), q + V(0, 0, -.6), .95, 1.15, .05, 6)] + [tube([q + V(math.sin(a) * .95, math.cos(a) * .95, -.7), q + V(math.sin(a) * 1.05, math.cos(a) * 1.05, 1.6)], .1) for a in np.arange(4) * TAU / 4 + .4], 0, .09, lamp)
	f.add(gas, 'handR', [cyl(q + V(0, 0, -.6), q + V(0, 0, 1.5), .75, .9, .05, 6)], 0, .09, lamp)
	f.zoom(['head'], (0, 0, z), 1.12)
	sp = [Spring('coat', 'hips', (0, .2, 10.9), (0, .8, 6.4), (0, 1.7, 1.6), k=52, c=5.5, grav=.75, drag=9), Spring('net', 'chest', (2.6, 0, 15.6), (2.8, 0, 12.6), (3.0, 0, 9.0), k=65, c=6, grav=.8, drag=8),
		Spring('beard', 'head', (0, -1.5, z + .6), (0, -2.1, z - 1.6), (0, -2.2, z - 4.2), k=75, c=5.5, grav=.8, drag=8, front=-2), Spring('rope', 'hips', (1.2, -1.9, 10.3), (1.4, -2.3, 8.2), (1.2, -2.4, 6.2), k=90, c=5, grav=.9, drag=7, front=-2),
		Spring('lamp', 'handR', at(0, 9.6), at(-.7, 7.6), at(-1.4, 5.4), k=95, c=2.6, grav=1.0, drag=5, front=-30, stretch=1.02)]
	# Stange steht als Wanderstab rechts vor ihm
	st = dict(plant=1.0, hip=V(-.3, .3, -1.0), hipr=V(8, -3, -8), spine=V(12, 2, 2), chest=V(10, 2, 10), head=V(-38, -6, -8), hl=V(.8, -1.6, .8), hr=V(-1.4, -4.6, 3.6), rr=V(-38, 0, 0), fl=V(.4, -1.7, 0), fr=V(-.6, 1.1, 0), fpr=V(0, 0, -18), el=V(1, .6, 0), er=V(-1, .3, -.3))
	coil = dict(hip=V(-.4, 1.5, -.5), hipr=V(-4, 0, 16), spine=V(-14, 0, -10), chest=V(-14, 0, -34), head=V(14, 0, 34), hr=V(-.6, 5.4, 3.8), rr=V(94, 0, 34), hl=V(-3.0, -2.0, 2.2), grip=.0, fl=V(0, -.4, 0))
	cast_ = dict(hip=V(.4, -3.4, -2.0), hipr=V(6, 0, -10), spine=V(14, 0, 8), chest=V(10, 0, 18), head=V(-24, 0, -16), hr=V(2.0, -3.2, 1.0), rr=V(106, 0, -16), hl=V(2.0, .8, -1.4), fl=V(.2, -3.4, 0), fr=V(0, .6, 0), fpr=V(34, 0, 0), vel=V(0, 3.4, 0))
	tug = dict(hip=V(-.3, 2.4, -1.4), hipr=V(-12, 0, 8), spine=V(-22, 0, -4), chest=V(-16, 0, -20), head=V(18, 0, 18), hr=V(.6, 2.4, 1.0), rr=V(100, 0, 12), grip=.9, fl=V(.2, -1.8, 0), fpl=V(-14, 0, 0), fr=V(0, 1.4, 0), vel=V(0, -2.2, 0))
	high = dict(hip=V(0, 1.4, .5), hipr=V(-10, 0, -4), spine=V(-24, 0, -4), chest=V(-22, 0, -8), head=V(20, 0, 10), hr=V(1.4, 3.0, 7.0), rr=V(-6, 0, 0), grip=.9, fl=V(0, -.8, .7), fpl=V(-12, 0, 0))
	chop = dict(hip=V(0, -2.6, -2.8), hipr=V(8, 0, 2), spine=V(24, 0, 2), chest=V(18, 0, 4), head=V(-32, 0, -4), hr=V(2.6, -1.4, -1.0), rr=V(112, 0, 0), grip=.9, fl=V(.2, -3.2, 0), fr=V(0, .8, 0), fpr=V(34, 0, 0), vel=V(0, 3.0, 0))
	wide = dict(hip=V(-.5, .8, -.8), hipr=V(0, 0, 14), spine=V(-8, 0, -14), chest=V(-10, 0, -38), head=V(8, 0, 44), hr=V(-1.8, 5.0, 1.2), rr=V(110, 0, -70), hl=V(-2.4, -1.4, 1.2), fr=V(-.4, .4, 0))
	reap = dict(hip=V(.4, -2.2, -2.0), hipr=V(8, 0, -14), spine=V(12, 0, 12), chest=V(10, 0, 22), head=V(-22, 0, -24), hr=V(3.2, .8, -.8), rr=V(118, 0, 52), hl=V(2.2, .6, -1.4), fl=V(.2, -2.8, 0), fr=V(0, .6, 0), fpr=V(28, 0, 0), vel=V(0, 2.2, 0))
	again = dict(hip=V(-.4, -2.8, -1.8), hipr=V(8, 0, 14), spine=V(12, 0, -12), chest=V(10, 0, -24), head=V(-22, 0, 30), hr=V(-1.8, 1.8, -.6), rr=V(116, 0, -62), hl=V(-.6, -2.0, 1.0), fl=V(.2, -2.8, 0), vel=V(0, 2.2, 0))
	third = dict(hip=V(0, -3.4, -2.8), hipr=V(10, 0, -4), spine=V(20, 0, 8), chest=V(16, 0, 18), head=V(-32, 0, -18), hr=V(3.0, .2, -1.4), rr=V(120, 0, 44), hl=V(2.0, 1.0, -1.2), fl=V(.2, -3.6, 0), fr=V(0, .2, 0), fpr=V(36, 0, 0), vel=V(0, 3.0, 0))
	atk = dict(hook=(.9, 1.5, [(-.9, {}), (-.32, coil, 'out'), (-.09, swell(coil, 1.05), 'io'), (.04, cast_, 'in'), (.12, plus(cast_, dict(hr=V(0, -1.0, 0))), 'out'), (.46, swell(cast_, .98), 'io'), (.62, tug, 'in'), (.8, swell(tug, 1.08), 'out'), (1.0, tug, 'io'), (1.45, {}, 'io')]),
		claws=(.9, 1.3, [(-.9, {}), (-.32, wide, 'out'), (-.09, swell(wide, 1.05), 'io'), (.04, reap, 'in'), (.13, swell(reap, 1.12), 'out'), (.36, again, 'in'), (.46, swell(again, 1.1), 'out'), (.68, third, 'in'), (.9, swell(third, 1.05), 'out'), (1.25, {}, 'io')]),
		smash=(.9, 1.15, [(-.9, {}), (-.3, high, 'out'), (-.09, swell(high, 1.05), 'io'), (.03, chop, 'in'), (.12, plus(chop, dict(hip=V(0, .3, .5), hr=V(0, 0, .8), rr=V(-7, 0, 0))), 'out'), (.42, chop, 'io'), (1.1, {}, 'io')]))
	stag = dict(hip=V(0, 1.6, -.2), hipr=V(-8, 0, 8), spine=V(-26, 6, 0), chest=V(-20, 6, 0), head=V(-6, 14, 0), hl=V(2.4, -1.2, 4.6), hr=V(-1.0, 1.4, 1.0), rr=V(26, -20, 0), fr=V(0, 1.4, 0), vel=V(0, -2.6, 0))
	hang = dict(hip=V(.2, .4, -4.2), hipr=V(2, 0, 0), spine=V(8, 4, 0), chest=V(6, 6, 0), head=V(34, 10, 0), hl=V(-.4, -1.2, -.6), hr=V(.6, -.8, 5.2), rr=V(8, 6, 0), fl=V(0, 1.8, .2), fr=V(0, 1.6, .2), fpl=V(60, 0, 0), fpr=V(60, 0, 0))
	slump = dict(hip=V(1.0, 0, -5.6), hipr=V(16, 14, 0), spine=V(24, 14, 0), chest=V(20, 10, 0), head=V(30, 16, 0), hl=V(.6, -2.4, 1.0), hr=V(-.6, -1.6, 2.8), rr=V(48, 52, 0), fl=V(0, 1.8, .2), fr=V(0, 1.6, .2), fpl=V(64, 0, 0), fpr=V(64, 0, 0))
	die = [(0, {}), (.18, stag, 'out'), (.52, hang, 'io'), (.86, swell(hang, 1.04), 'io'), (1.25, slump, 'in'), (1.5, swell(slump, 1.01), 'out')]
	breath = lambda p: dict(chest=V(-2.5 * math.sin(TAU * 2 * p), 0, 0), hr=V(0, 0, .3 * math.sin(TAU * (2 * p - .1))), rr=V(3 * math.sin(TAU * p), 3 * math.sin(TAU * (p - .2)), 0), hl=V(.3 * math.sin(TAU * p), -.4 * math.sin(TAU * (p - .1)), .5 * math.sin(TAU * (p - .2))))
	# Stab setzt mit dem linken Fuß auf und wird vorgeschwungen, wenn der rechte trägt
	staff = lambda p: dict(plant=-smooth(3 * math.sin(TAU * (p - .55))), hr=V(0, 1.4 * math.cos(TAU * p) + .3, .9 * max(0, math.sin(TAU * (p - .55)))), rr=V(20 * math.cos(TAU * p) + 2, 0, 0), spine=V(4 * math.cos(TAU * 2 * (p - .1)), 0, 0))
	return Boss(f, st, atk, sp, floor=[(at(0, -10.8), .1, 'hr'), (at(3.5, 15), .6, 'rr')], aim=('R',), breath=breath, death=die, gait=dict(stride=2.9, lift=1.2, duty=.62, bob=.55, shift=.75, roll=6, twist=8, arms=1.3, lean=5, limp=.15, wind=2.6, nod=5, time=.86, extra=staff)), P


def kirchengrimm():
	"""Kirchengrimm: hochbeiniger Totenhund, Schädelmaske, Mähne und Schweif aus kaltem Pelz mit Glut darin, Glocke am Hals."""
	f = Figure(8.6)
	f.height = 17
	P = Palette(rim='ff9a4a', dissolve='ffb050')
	fur = P.mat('fur', '08070f 171526 2a2640 473e60 756890 bcaed0', .35, .3, .7)
	mane = P.mat('mane', '05040a 0d0a16 1a1528 2e2440 503c5c 90708c', .35, .35, .7)
	fire = P.mat('fire', 'c0300c f05c14 ff9428 ffc858 fff4b0 ffffff', 0, .6, .8, 0, 1.0)
	bone = P.mat('bone', '2c2030 6c5a5c ac9a88 dccfae f8f0d4 ffffff', .3, .3, .5)
	gold = P.mat('gold', GOLD, .3, .35, .4, 1.6)
	iron = P.mat('iron', IRON, .3, .3, .4, 1.2)
	j = quadruped(f, rear=V(0, 4.6, 8.6), front=V(0, -3.0, 9.6), neck=V(0, -4.9, 11.4), head=V(0, -6.9, 12.9), nose=3.8, hw=1.55, fw=2.0, tail=[V(0, 5.8, 9.2), V(0, 7.6, 9.6), V(0, 9.4, 10.4), V(0, 11.0, 11.6), V(0, 12.4, 13.0)])
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 4.9, 8.5), (0, 2.6, 8.6), (0, .4, 8.9), (0, -2.8, 9.1), (0, -4.9, 11.2), (0, -6.5, 12.5)], [1.75, 1.35, 1.75, 2.75, 1.95, 1.45]), ball((0, -2.9, 7.7), (1.6, 2.2, 1.7))] + [ball((s * 1.4, 4.7, 7.9), (1.2, 1.9, 2.0)) for s in (1, -1)] + [ball((s * 1.95, -2.5, 9.6), (1.15, 1.7, 2.2), (-18, 0, 0)) for s in (1, -1)], .9, .2)
	ribs = [tube([(s * (1.55 - i * .06), -.9 + i * .95, 10.0 - i * .15), (s * (2.02 - i * .12), -1.0 + i * .95, 8.8 - i * .05), (s * (1.5 - i * .1), -1.25 + i * .95, 7.7 + i * .1)], [.08, .27, .06]) for s in (1, -1) for i in range(4)]
	f.add(fire, ['hips', 'spine', 'chest'], ribs, 0, .1)
	r = np.random.default_rng(5)
	mw = lambda v: np.clip((v[:, 1] + 5.4 + .55 * (v[:, 2] - 11.5)) / 6.5, 0, 1) * np.clip((v[:, 2] - 9.0) / 2.5, 0, 1)
	tuft, ember = [], []
	for y, z, R, L, n in ((-1.4, 10.2, 1.9, 4.4, 9), (-3.4, 11.3, 1.95, 4.4, 9), (-5.2, 12.9, 1.5, 3.7, 8), (-6.4, 13.9, .95, 2.8, 5)):
		for i in range(n):
			a = (i / (n - 1) - .5) * 3.9 + r.uniform(-.1, .1)
			p = V(math.sin(a) * R, y, z + math.cos(a) * R * .75 - .5)
			q = p + V(math.sin(a) * L * .62, L * (.72 + .2 * r.random()), math.cos(a) * L * .55 + .5)
			tuft.append(spike(p, q, .92, (0, -.35, .55), n=6))
			if (i + int(y)) % 2 == 0:
				ember.append(spike(p + V(math.sin(a) * .35, -.35, .35), q + V(math.sin(a) * .4, -.35, .45), .46, (0, -.35, .6), n=6))
	wv = flow('mane', .34, .4, 1.1, 1, 1.2, weight=mw)
	f.add(mane, ['chest', 'neck'], tuft, .15, .19, wv)
	f.add(fire, ['chest', 'neck'], ember, .05, .15, wv)
	f.add(mane, ['hips', 'spine'], [spike((0, y, 9.9 - .0 * y), (0, y + 1.9, 11.4), .55) for y in (.6, 2.0, 3.5)], 0, .14)
	# Schädelmaske
	h = j['head'][0]
	f.add(fur, 'head', [ball(h + V(0, .1, .1), (1.65, 1.7, 1.55))], .3, .14)
	f.add(bone, 'head', [ball(h + V(0, -.7, .55), (1.5, 1.4, 1.15)), tube([h + V(0, -1.4, .3), h + V(0, -3.0, -.2), h + V(0, -4.2, -.55)], [1.0, .78, .58]), tube([h + V(-1.05, -1.2, 1.0), h + V(1.05, -1.2, 1.0)], .52), ball(h + V(.92, -1.95, .7), (.62, .7, .6), (0, 0, 22)).cut(), ball(h + V(-.92, -1.95, .7), (.62, .7, .6), (0, 0, -22)).cut(), ball(h + V(.25, -4.75, -.35), (.17, .4, .26)).cut(), ball(h + V(-.25, -4.75, -.35), (.17, .4, .26)).cut()], .35, .11)
	f.add(mane, 'head', [tube([h + V(s * 1.05, .2, 1.2), h + V(s * 1.9, .9, 3.0), h + V(s * 1.8, 1.9, 4.7)], [.75, .6, .05], ((0, 1, 0), .5)) for s in (1, -1)], .1, .12)
	f.add(fire, 'head', [ball(h + V(s * .9, -1.72, .7), (.4, .36, .32)) for s in (1, -1)] + [tube([h + V(s * 1.1, -1.7, .7), h + V(s * 1.7, -1.0, 1.2), h + V(s * 2.2, .2, 1.9)], [.24, .24, .04]) for s in (1, -1)], 0, .08)
	f.add(bone, 'jaw', [tube([h + V(s * .85, -.6, -1.0), h + V(s * .55, -2.6, -1.55), h + V(0, -3.8, -1.55)], [.42, .36, .34]) for s in (1, -1)], .15, .11)
	f.add(bone, 'head', [spike(h + V(s * x, -y, -.75), h + V(s * x, -y - .15, -.75 - l), .21) for s in (1, -1) for x, y, l in ((.42, 4.1, 1.35), (.6, 3.2, .65), (.72, 2.4, .7))], 0, .08)
	f.add(bone, 'jaw', [spike(h + V(s * x, -y, -1.4), h + V(s * x, -y - .1, -1.4 + l), .18) for s in (1, -1) for x, y, l in ((.32, 3.6, 1.05), (.48, 2.8, .6))], 0, .08)
	f.add(fire, 'jaw', [ball(h + V(0, -1.6, -1.0), (.5, 1.5, .28))], 0, .12)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, a + (b - a) * .5, b, b + (c - b) * .4, c], [1.45, 1.35, .82, .78, .55])], .35, .18)
		f.add(mane, 'farm' + n, [spike(b + V(0, .4, .3), b + V(s * .3, 2.4, -.5), .55), spike(b + V(0, .3, -.9), b + V(s * .2, 1.9, -1.9), .42)], .1, .13)
		f.add(gold, 'farm' + n, [ring(c + (b - c) * .25, b - c, .78, .22)], 0, .11)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(fur, ['thigh' + n, 'shin' + n], [tube([g, g + (k - g) * .5, k, k + (m - k) * .5, m], [1.6, 1.55, .98, .62, .5])], .35, .18)
		for bone_, q in (('hand' + n, c), ('foot' + n, m)):
			e = V(q[0], q[1] - .5, .5)
			f.add(fur, bone_, [tube([q, e, e + V(0, -.8, 0)], [.55, .7, .85])] + [ball(e + V(x, -1.4, -.05), (.4, .65, .45)) for x in (-.62, 0, .62)], .25, .14)
			f.add(bone, bone_, [spike(e + V(x, -1.8, 0), e + V(x * 1.25, -3.0, -.4), .24) for x in (-.62, 0, .62)], 0, .09)
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	names = [f'tail{i}' for i in range(f.tail)]
	f.add(mane, ['hips'] + names, [tube([T[0][0] - V(0, .8, .2)] + [t[0] for t in T] + [T[-1][1]], [.7, .75, .95, 1.1, .9, .06])] + [spike(T[i][0], T[i][1] + V(x, 1.4, z_), .6) for i, x, z_ in ((1, .7, .4), (1, -.7, -.3), (2, .6, -.5), (2, -.6, .6), (3, .3, .9))], .2, .16)
	f.add(fire, names[1:], [tube([T[1][0] + V(0, 0, .95), T[2][0] + V(0, 0, 1.0), T[3][0] + V(0, .2, .8), T[3][1] + V(0, 1.2, 1.2)], [.12, .4, .5, .04]), spike(T[3][0] + V(.4, .2, 0), T[3][1] + V(.7, .7, -.4), .36)], .1, .12)
	f.add(iron, 'neck', [ring((0, -5.1, 11.2), (0, -.75, .7), 2.2, .32)] + [spike((2.2 * math.sin(a), -5.1 + 1.55 * math.cos(a), 11.2 + 1.65 * math.cos(a)), (3.2 * math.sin(a), -5.1 + 2.1 * math.cos(a), 11.2 + 2.3 * math.cos(a)), .3) for a in (1.6, 2.2, -1.6, -2.2)], .05, .13)
	bl = swing('bell', (0, -6.7, 10.4), (0, -7.2, 7.6))
	f.add(gold, 'neck', [bell_solid((0, -7.2, 7.4), 1.35, 2.2, .2), ring((0, -7.1, 9.9), (1, 0, 0), .36, .14), ball((0, -7.2, 7.2), .42)], 0, .11, bl)
	f.zoom(['head', 'jaw'], h, 1.14)
	sp = [Spring('mane', 'chest', (0, -4, 11.5), (0, -1.5, 13.2), (0, 1.0, 14.2), k=95, c=6, grav=0, drag=5, front=-1.2, sink=-.7), Spring('bell', 'neck', (0, -6.7, 10.4), (0, -6.9, 9.0), (0, -7.2, 7.6), k=130, c=3, grav=1.0, drag=7, front=-3)]
	st = dict(hip=V(0, 0, -.5), neck=V(16, 0, 0), head=V(-6, 0, 0), chest=V(4, 0, 0), hl=V(.3, -1.1, 0), hr=V(-.3, .5, 0), fl=V(.2, .5, 0), fr=V(-.2, -.6, 0), jaw=V(4, 0, 0))
	crouch = dict(hip=V(0, 1.9, -1.9), hipr=V(6, 0, 0), chest=V(12, 0, 0), spine=V(8, 0, 0), neck=V(4, 0, 0), head=V(-24, 0, 0), jaw=V(16, 0, 0), tail=V(20, 0, 0), hl=V(.3, -1.2, 0), hr=V(-.3, -2.0, 0), vel=V(0, -1, 0))
	run = dict(hip=V(0, -1.6, .9), hipr=V(4, 0, 0), spine=V(-10, 0, 0), chest=V(-8, 0, 0), neck=V(18, 0, 0), head=V(-12, 0, 0), jaw=V(32, 0, 0), hl=V(0, -4.2, 1.8), hr=V(0, -3.2, .9), fl=V(0, 3.6, 1.5), fr=V(0, 2.8, .8), hpl=V(-30, 0, 0), fpl=V(64, 0, 0), fpr=V(54, 0, 0), tail=V(-18, 0, 0), vel=V(0, 5, 0))
	gather = dict(hip=V(0, -.4, 1.5), hipr=V(-8, 0, 0), spine=V(16, 0, 0), chest=V(12, 0, 0), neck=V(2, 0, 0), jaw=V(22, 0, 0), hl=V(0, 3.4, 1.4), hr=V(0, 2.6, .8), hpl=V(40, 0, 0), hpr=V(40, 0, 0), fl=V(0, -4.0, 1.0), fr=V(0, -3.0, .5), tail=V(8, 0, 0), vel=V(0, 5, 0))
	skid = dict(hip=V(0, .8, -2.2), hipr=V(-10, 0, 14), chest=V(14, 0, -8), neck=V(-6, 0, -8), head=V(-10, 0, 0), jaw=V(22, 0, 0), hl=V(.8, -2.4, 0), hr=V(-.8, -1.6, 0), fl=V(.6, -2.0, 0), fr=V(-.6, -1.2, 0), tail=V(10, 0, -20), vel=V(0, -2, 0))
	rear = dict(hip=V(0, 1.8, -.2), hipr=V(-24, 0, 0), spine=V(-8, 0, 0), chest=V(-10, 0, 0), neck=V(-20, 0, 12), head=V(16, 0, 10), jaw=V(44, 0, 0), hl=V(0, -.2, 5.2), hr=V(0, .6, 3.6), hpl=V(50, 0, 0), hpr=V(50, 0, 0), tail=V(10, 0, 0))
	snap = dict(hip=V(0, -3.0, -1.4), hipr=V(6, 0, 0), chest=V(12, 0, 0), neck=V(28, 0, -8), head=V(-24, 0, -6), jaw=V(-4, 0, 0), hl=V(.4, -3.4, 0), hr=V(-.4, -2.2, 0), fl=V(0, .6, 0), fpl=V(30, 0, 0), tail=V(-16, 0, 0), vel=V(0, 3, 0))
	shake = plus(snap, dict(neck=V(-6, 0, 26), head=V(0, 24, 14), hip=V(.4, .6, .2)))
	shake2 = plus(snap, dict(neck=V(-4, 0, -14), head=V(0, -22, -14), hip=V(-.3, .5, .2)))
	air = dict(root=V(0, 0, 6.0), hipr=V(-18, 0, 0), spine=V(-8, 0, 0), chest=V(-4, 0, 0), neck=V(12, 0, 0), jaw=V(40, 0, 0), hl=V(0, -3.8, 3.0), hr=V(0, -3.0, 2.0), hpl=V(-20, 0, 0), fl=V(0, 3.4, .2), fr=V(0, 2.6, -.2), fpl=V(60, 0, 0), fpr=V(60, 0, 0), tail=V(-14, 0, 0), vel=V(0, 4, 0))
	dive = plus(air, dict(root=V(0, 0, -1.2), hipr=V(34, 0, 0), chest=V(8, 0, 0), hl=V(0, -.4, -1.6), hr=V(0, -.4, -1.2), tail=V(-14, 0, 0)))
	land = dict(hip=V(0, -.6, -3.2), hipr=V(6, 0, 0), chest=V(16, 0, 0), neck=V(8, 0, 0), head=V(-20, 0, 0), jaw=V(30, 0, 0), hl=V(1.4, -2.2, 0), hr=V(-1.4, -2.2, 0), fl=V(.8, -1.2, 0), fr=V(-.8, -1.2, 0), tail=V(-24, 0, 0))
	howl = dict(hip=V(0, 1.6, -1.2), hipr=V(-14, 0, 0), chest=V(-14, 0, 0), neck=V(-52, 0, 0), head=V(-26, 0, 0), jaw=V(40, 0, 0), tail=V(16, 0, 0), hl=V(.3, -.8, 0), hr=V(-.3, -1.6, 0), vel=V(0, 2.4, 0))
	sway_ = lambda a: plus(howl, dict(neck=V(0, 0, a), head=V(0, a * .4, 0), chest=V(-2, 0, 0)))
	atk = dict(charge=(.8, 1.0, [(-.8, {}), (-.3, crouch, 'out'), (-.07, swell(crouch, 1.12), 'io'), (.05, run, 'in'), (.17, gather, 'io'), (.29, run, 'io'), (.41, gather, 'io'), (.54, skid, 'out'), (.95, {}, 'io')]),
		bite=(.8, 1.05, [(-.8, {}), (-.52, crouch, 'io'), (-.22, rear, 'out'), (-.09, swell(rear, 1.05), 'io'), (.03, snap, 'in'), (.17, shake, 'io'), (.31, shake2, 'io'), (.43, shake, 'io'), (1.0, {}, 'io')]),
		leap=(.8, .9, [(-.8, {}), (-.52, crouch, 'out'), (-.44, swell(crouch, 1.15), 'io'), (-.26, air, 'out'), (-.1, dive, 'io'), (.02, land, 'in'), (.14, plus(land, dict(hip=V(0, 0, .7))), 'out'), (.3, land, 'io'), (.85, {}, 'io')]),
		howl=(.8, 1.3, [(-.8, {}), (-.35, crouch, 'io'), (-.12, swell(crouch, 1.1), 'io'), (.05, howl, 'back'), (.3, sway_(8), 'io'), (.6, sway_(-8), 'io'), (.85, howl, 'io'), (1.25, {}, 'io')]))
	die = quad_death(6.0)
	tl = lambda p, i, clip: V(3 * math.cos(TAU * p), 0, (16 if clip == 'walk' else 11) * math.sin(TAU * p))
	prowl = lambda p: dict(neck=V(0, 0, 3 * math.sin(TAU * p)))
	return Boss(f, st, atk, sp, death=die, tail=tl, gait=dict(stride=3.0, lift=1.9, duty=.52, bob=.42, shift=.3, roll=5, twist=6, lean=4, nod=4, wind=2.6, time=.66, pair=.0, extra=prowl)), P


def quad_death(drop):
	reel = dict(hip=V(.4, 1.4, .6), hipr=V(-14, 8, 0), chest=V(-14, 0, 10), neck=V(-30, 0, 16), head=V(-10, 12, 0), jaw=V(40, 0, 0), hl=V(0, -.6, 3.0), hr=V(0, .4, 1.6), tail=V(-20, 0, 20), vel=V(0, -3, 0))
	buckle = dict(hip=V(.4, -.6, -drop * .55), hipr=V(12, 8, 0), chest=V(10, 0, 0), neck=V(20, 0, 10), head=V(-6, 8, 0), jaw=V(20, 0, 0), hl=V(1.0, -1.6, 0), hr=V(-.6, -2.0, 0), tail=V(10, 0, 0))
	flat = dict(hip=V(1.4, 0, -drop), hipr=V(0, 34, 0), chest=V(4, 8, 0), neck=V(34, 0, 22), head=V(4, 10, 14), jaw=V(12, 0, 0), hl=V(2.0, -2.2, .1), hr=V(-.2, -2.8, .1), fl=V(2.0, -1.2, 0), fr=V(-.2, 1.4, 0), tail=V(26, 0, 14))
	return [(0, {}), (.18, reel, 'out'), (.55, buckle, 'in'), (.68, plus(buckle, dict(hip=V(0, 0, .5), neck=V(-14, 0, 0))), 'out'), (1.0, flat, 'in'), (1.1, plus(flat, dict(hip=V(0, 0, .35))), 'out'), (1.22, flat, 'io'), (1.5, swell(flat, 1.01), 'io')]


def rattenkoenig():
	"""Rattenkönig: buckliges Riesentier im zerfressenen Königsmantel, am verknoteten Schwanz zappelt die Brut."""
	f = Figure(8.4)
	f.height = 13
	P = Palette(rim='ff9ab0', dissolve='ffb0c0')
	fur = P.mat('fur', '140a18 3a222c 6a4640 9c7058 d0a880 f8dcb8', .35, .32, .8)
	fur2 = P.mat('fur2', '0c0816 241c32 463852 705870 a48c94 d8bcb8', .35, .3, .7)
	pink = P.mat('pink', '30101e 7c2c44 c05c68 f49890 ffd0bc fff4e4', .3, .3, .4)
	robe = P.mat('robe', '16041a 3a0a2c 6c1038 9c1c40 cc3c4c f08870', .3, .28, .6)
	erm = P.mat('erm', '3c3450 7c7490 b4aec0 e4e0e4 ffffff ffffff', .3, .3, .6)
	black = P.mat('black', '05040a 0c0a14 181422 2a2436 443c52 6c6078', .3, .3, .4)
	bone = P.mat('bone', BONE, .3, .3, .5)
	gold = P.mat('gold', GOLD, .3, .35, .4, 1.6)
	eye = P.mat('eye', 'e01838 ff3c50 ff8088 ffd8d0 ffffff ffffff', 0, .5, .3, 0, 1.0)
	j = quadruped(f, rear=V(0, 3.4, 5.4), front=V(0, -2.6, 5.6), neck=V(0, -4.2, 6.6), head=V(0, -5.6, 7.4), nose=3.4, hw=2.0, fw=1.8, paw=.8,
		tail=[V(0, 5.4, 4.6), V(0, 7.2, 3.6), V(0, 9.0, 2.8), V(0, 10.8, 2.6), V(0, 12.4, 3.2), V(0, 13.8, 4.4)])
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 3.9, 5.2), (0, 1.2, 6.8), (0, -1.6, 6.6), (0, -3.6, 6.6), (0, -4.9, 7.1)], [2.6, 3.1, 2.7, 2.0, 1.5]), ball((0, .6, 5.2), (2.8, 3.2, 1.9))] + [ball((s * 2.0, 3.4, 5.0), (1.5, 2.2, 2.1)) for s in (1, -1)], .9, .2)
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [spike((math.sin(a) * 2.5, y, 5.7 + math.cos(a) * 1.6), (math.sin(a) * 3.3, y + 1.7, 5.4 + math.cos(a) * 2.2), .6) for y in (-1.4, .6, 2.6) for a in (-1.9, -1.45, 1.45, 1.9)], .1, .16)
	# Mantel über Buckel und Hinterteil
	def mantle(u, q):
		s = 2 * u - 1
		a = s * (1.25 + .25 * q)
		y = -3.4 + 10.0 * q
		R = 2.35 + 1.55 * math.sin(min(1, q * 1.15 + .05) * math.pi * .62)
		top = 6.7 + 1.0 * math.sin(math.pi * min(1, q * 1.1)) - 4.4 * max(0, q - .45) ** 1.3
		return (math.sin(a) * R * (1 + .22 * q), y + .25 * math.sin(s * 14) * q, max(.6, top + math.cos(a) * R * .98 - .1 + .3 * q * math.sin(s * math.pi * 4)))
	f.cloth(robe, ['hips', 'spine', 'chest'], mantle, 60, 26, flow('robe', .22, 1.5, .9), cutout=tatter(8, .22, 6), inner=black)
	hem = [(math.sin(a) * 2.35, -3.1 - .7 * math.cos(a), 6.7 + math.cos(a) * 2.2) for a in np.linspace(-1.9, 1.9, 11)]
	f.add(erm, ['chest', 'neck'], [ball(V(p) + V(0, .15 * (i % 2), .15 * (i % 2)), (.95, .85, .95)) for i, p in enumerate(hem)], .3, .15)
	f.add(black, ['chest', 'neck'], [spike(V(p) * V(1.12, 1, 1) + V(0, -.72, .35), V(p) * V(1.2, 1, 1) + V(0, -.75, -.35), .19) for p in hem[1::2]], 0, .09)
	f.add(gold, 'chest', [ball((0, -4.5, 4.5), (.62, .4, .62))] + [tube([(s * 2.1, -3.9, 5.8), (s * 1.2, -4.5, 4.7), (0, -4.6, 4.5)], .16) for s in (1, -1)], 0, .1)
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	names = [f'tail{i}' for i in range(f.tail)]
	f.add(pink, ['hips'] + names, [tube([T[0][0] - V(0, .8, 0)] + [t[0] for t in T] + [T[-1][1]], [.85, .78, .66, .56, .46, .36, .07])], .1, .14)
	knot = T[2][1]
	f.add(pink, 'tail2', [ring(knot, (1, .4, .3), .85, .3), ring(knot + V(0, .3, .1), (.2, .5, 1), .9, .28), ring(knot + V(0, -.2, .2), (-.6, .5, .2), .8, .27)], .1, .12)

	def rat(mat, bone_, c, yaw, k, i, cable=None):
		R = euler(0, 0, yaw)
		q = lambda x, y, z: V(c) + R @ V(x, y, z) * k
		# Kleine Ratten zappeln jede in eigenem Takt.
		wig = lambda v, pose, uv: (v - V(c)) @ euler(0, 7 * math.sin(TAU * (2 * float(pose.get('t', 0)) + i * .37)), 12 * math.sin(TAU * (2 * float(pose.get('t', 0)) + i * .23))).T + V(c)
		f.add(mat, bone_, [tube([q(0, 1.1, 0), q(0, -.2, .2), q(0, -1.2, .15)], [.8 * k, .95 * k, .66 * k]), tube([q(0, -1.2, .15), q(0, -2.3, -.1)], [.58 * k, .2 * k])], .2, .13, wig)
		f.add(pink, bone_, [ball(q(s * .55, -1.0, .8), .4 * k) for s in (1, -1)] + [ball(q(0, -2.4, -.05), .2 * k)] + [tube([q(s * .5, -.8, -.4), q(s * .8, -1.3, -.9)], .16 * k) for s in (1, -1)], 0, .1, wig)
		f.add(eye, bone_, [ball(q(s * .36, -1.66, .4), .2 * k) for s in (1, -1)], 0, .07, wig)
		if cable is not None:
			a, b = q(0, 1.6, 0), V(cable)
			f.add(pink, bone_, [tube([a, (a + b) / 2 + V(0, 0, .5), b], [.22, .2, .24])], 0, .1)
	for i, (m, x, y, z, yaw) in enumerate(((fur2, 3.0, 11.0, 1.7, 100), (fur, -2.9, 10.6, 1.7, -110), (fur2, 1.8, 13.4, 2.2, 160), (fur, -1.9, 13.0, 2.2, -160), (fur2, 0, 9.8, 5.0, 20))):
		rat(m, 'tail2', (x, y, z), yaw, 1.0, i, knot)
	rat(fur2, 'chest', (-2.3, -1.6, 8.6), -35, .95, 5)
	rat(fur2, 'hips', (1.7, 2.2, 9.2), 30, 1.0, 6)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, a + (b - a) * .5, b, b + (c - b) * .5, c], [1.35, 1.25, .85, .65, .45])], .3, .16)
		f.add(gold, 'farm' + n, [ring(c + (b - c) * .3, b - c, .68, .2)], 0, .1)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(fur, ['thigh' + n, 'shin' + n], [tube([g, g + (k - g) * .5, k, m], [1.9, 1.75, 1.1, .5])], .3, .18)
		for bn, q, w in (('hand' + n, c, 1.25), ('foot' + n, m, 1.0)):
			e = V(q[0], q[1] - .5, .4)
			f.add(pink, bn, [tube([q, e], [.46, .55])] + [tube([e, e + V(x * w, -1.4 * w, -.1)], [.4, .28]) for x in (-.8, -.27, .27, .8)], .15, .12)
			f.add(bone, bn, [spike(e + V(x * w, -1.3 * w, -.1), e + V(x * 1.5 * w, -2.7 * w, -.3), .25) for x in (-.8, -.27, .27, .8)], 0, .09)
	h = j['head'][0]
	f.add(fur, 'head', [ball(h + V(0, -.1, .1), (1.75, 1.7, 1.5)), tube([h + V(0, -1.2, 0), h + V(0, -2.6, -.35), h + V(0, -3.9, -.7)], [1.3, .92, .5]), tube([h + V(-1.0, -1.35, .85), h + V(1.0, -1.35, .85)], .5), ball(h + V(.95, -1.85, .45), (.42, .45, .34)).cut(), ball(h + V(-.95, -1.85, .45), (.42, .45, .34)).cut()], .4, .13)
	f.add(pink, 'head', [ball(h + V(s * 1.75, .5, 1.2), (1.2, .35, 1.3), (0, s * 32, s * -20)) for s in (1, -1)] + [ball(h + V(0, -4.3, -.65), .46)], 0, .13)
	f.add(fur, 'head', [ball(h + V(s * 1.8, .75, 1.25), (1.38, .32, 1.48), (0, s * 32, s * -20)) for s in (1, -1)], 0, .13)
	f.add(bone, 'head', [box(h + V(s * .25, -3.75, -1.65), (.23, .17, .9), (8, 0, 0), .05) for s in (1, -1)], 0, .08)
	f.add(black, 'head', [tube([h + V(s * .4, -3.7, -.6), h + V(s * 1.7, -4.1, -.4 + w), h + V(s * 2.9, -3.7, -.7 + w * 2)], [.09, .07, .03]) for s in (1, -1) for w in (.35, -.15)], 0, .06)
	f.add(fur, 'jaw', [tube([h + V(0, -.8, -.9), h + V(0, -2.9, -1.45)], [.8, .4])], .1, .12)
	f.add(bone, 'jaw', [box(h + V(s * .17, -2.95, -1.0), (.15, .13, .5), bevel=.04) for s in (1, -1)], 0, .07)
	f.add(eye, 'head', [ball(h + V(s * .92, -1.7, .45), (.38, .34, .3)) for s in (1, -1)], 0, .08)
	f.add(gold, 'head', [ring(h + V(.15, .1, 1.35), (.12, -.15, 1), 1.15, .28)] + [spike(h + V(.15 + math.sin(a) * 1.15, .1 + math.cos(a) * 1.15, 1.4), h + V(.35 + math.sin(a) * 1.65, .05 + math.cos(a) * 1.65, 3.5 - .8 * (i % 2)), .4) for i, a in enumerate(np.arange(8) * TAU / 8)], .05, .11)
	f.add(eye, 'head', [ball(h + V(.15, -1.2, 1.4), (.26, .2, .3))], 0, .08)
	f.zoom(['head', 'jaw'], h, 1.18)
	sp = [Spring('robe', 'hips', (0, -2, 8.5), (0, 2.5, 8.2), (0, 6.6, 4.0), k=70, c=6, grav=.1, drag=5, front=-1.0, sink=-.4)]
	st = dict(hip=V(0, 0, -.2), neck=V(-4, 0, 0), head=V(2, 0, 0), hl=V(.5, -.9, 0), hr=V(-.5, .5, 0), fl=V(.3, .3, 0), fr=V(-.3, -.5, 0))
	crouch = dict(hip=V(0, 1.6, -1.2), hipr=V(8, 0, 0), chest=V(8, 0, 0), neck=V(8, 0, 0), head=V(-18, 0, 0), jaw=V(8, 0, 0), tail=V(16, 0, 0), hl=V(.3, -.8, 0), hr=V(-.3, -1.6, 0))
	up = dict(hip=V(0, 2.4, .8), hipr=V(-44, 0, 0), spine=V(-8, 0, 0), chest=V(-10, 0, 0), neck=V(14, 0, 0), head=V(26, 0, 0), jaw=V(30, 0, 0), hl=V(.6, .4, 7.0), hr=V(-.6, 1.0, 6.4), hpl=V(50, 0, 0), hpr=V(50, 0, 0), tail=V(4, 0, 10))
	dn = dict(hip=V(0, -1.2, -1.6), hipr=V(6, 0, 0), chest=V(12, 0, 0), neck=V(4, 0, 0), head=V(-24, 0, 0), jaw=V(40, 0, 0), hl=V(1.2, -2.2, 0), hr=V(-1.2, -2.0, 0), tail=V(4, 0, -10), vel=V(0, 2, 0))
	run = dict(hip=V(0, -1.4, .7), spine=V(-8, 0, 0), chest=V(-6, 0, 0), neck=V(6, 0, 0), head=V(-8, 0, 0), jaw=V(26, 0, 0), hl=V(0, -3.4, 1.3), hr=V(0, -2.4, .7), fl=V(0, 2.8, 1.0), fr=V(0, 2.0, .5), fpl=V(56, 0, 0), fpr=V(46, 0, 0), tail=V(-10, 0, 0), vel=V(0, 4, 0))
	gather = dict(hip=V(0, -.4, 1.2), hipr=V(-6, 0, 0), spine=V(16, 0, 0), chest=V(10, 0, 0), jaw=V(18, 0, 0), hl=V(0, 2.4, 1.0), hr=V(0, 1.8, .5), hpl=V(36, 0, 0), hpr=V(36, 0, 0), fl=V(0, -2.8, .7), fr=V(0, -2.0, .3), tail=V(8, 0, 0), vel=V(0, 4, 0))
	skid = dict(hip=V(0, .8, -1.4), hipr=V(-8, 0, 16), chest=V(10, 0, -10), head=V(-8, 0, -8), hl=V(.9, -1.8, 0), hr=V(-.9, -1.2, 0), fl=V(.5, -1.4, 0), fr=V(-.5, -.8, 0), tail=V(6, 0, -24))
	sa = plus(up, dict(chest=V(0, 0, -20), hr=V(-1.0, 1.0, 1.4), hl=V(0, -1.4, -2.0)))
	s1 = dict(hip=V(0, -1.6, -.4), hipr=V(-10, 0, 14), chest=V(8, 0, 16), neck=V(4, 0, -12), head=V(-14, 0, -12), jaw=V(34, 0, 0), hr=V(3.0, -3.4, 1.2), hl=V(.8, -.6, 0), fl=V(0, -.8, 0), tail=V(-10, 0, 26), vel=V(0, 2, 0))
	s2 = dict(hip=V(0, -2.2, -.4), hipr=V(-10, 0, -14), chest=V(8, 0, -16), neck=V(4, 0, 12), head=V(-14, 0, 12), jaw=V(34, 0, 0), hl=V(-3.0, -3.6, 1.2), hr=V(-.8, -.8, 0), fr=V(0, -.8, 0), tail=V(-10, 0, -26), vel=V(0, 2, 0))
	mid = plus(up, dict(hipr=V(18, 0, 0), hip=V(0, -3.0, -.6)))
	shriek = dict(hip=V(0, .8, -.6), hipr=V(-16, 0, 0), chest=V(-12, 0, 0), neck=V(-24, 0, 0), head=V(-8, 0, 0), jaw=V(44, 0, 0), hl=V(.8, -1.0, 0), hr=V(-.8, -1.4, 0), tail=V(6, 0, 0), vel=V(0, 2.4, 0))
	shr = lambda a: plus(shriek, dict(neck=V(0, 0, a), head=V(0, a, 0)))
	atk = dict(swarm=(.9, 1.15, [(-.9, {}), (-.6, crouch, 'io'), (-.24, up, 'out'), (-.09, swell(up, 1.05), 'io'), (.03, dn, 'in'), (.14, plus(dn, dict(hip=V(0, 0, .5))), 'out'), (.42, dn, 'io'), (1.1, {}, 'io')]),
		charge=(.9, 1.0, [(-.9, {}), (-.3, crouch, 'out'), (-.07, swell(crouch, 1.15), 'io'), (.05, run, 'in'), (.15, gather, 'io'), (.25, run, 'io'), (.35, gather, 'io'), (.45, run, 'io'), (.6, skid, 'out'), (.95, {}, 'io')]),
		claws=(.9, 1.3, [(-.9, {}), (-.32, sa, 'out'), (-.09, swell(sa, 1.05), 'io'), (.03, s1, 'in'), (.14, swell(s1, 1.1), 'out'), (.35, s2, 'in'), (.46, swell(s2, 1.1), 'out'), (.57, mid, 'io'), (.67, dn, 'in'), (.9, swell(dn, 1.05), 'out'), (1.25, {}, 'io')]),
		howl=(.9, 1.2, [(-.9, {}), (-.35, crouch, 'io'), (-.1, swell(crouch, 1.1), 'io'), (.05, shriek, 'back'), (.16, shr(6), 'io'), (.28, shr(-6), 'io'), (.4, shr(6), 'io'), (.52, shr(-6), 'io'), (.66, shriek, 'io'), (1.15, {}, 'io')]))
	tl = lambda p, i, clip: V(3 * math.cos(TAU * p), 0, (12 if clip == 'walk' else 7) * math.sin(TAU * p) * (.6 + .15 * i))
	sniff = lambda p: dict(head=V(2.5 * math.sin(TAU * 8 * p) * max(0, math.sin(TAU * p)), 0, 0))
	return Boss(f, st, atk, sp, death=quad_death(3.4), tail=tl, breath=sniff, gait=dict(stride=2.1, lift=1.1, duty=.5, bob=.4, shift=.35, roll=7, twist=8, lean=2, nod=4, wind=2.0, time=.64, pair=.04)), P


NEW = dict(count=severin, glockengiesser=veit, wassermann=wassermann, dog=kirchengrimm, rattenkoenig=rattenkoenig, hakenmann=hakenmann)
FRAME = dict(count=(210, 225, 110), dog=(210, 260, 110), glockengiesser=(245, 260, 140), hakenmann=(258, 295, 160), wassermann=(230, 255, 140), rattenkoenig=(190, 170, 110))
# Diese Hiebe ragen oben über den Rahmen hinaus.
HIGH = {('count', 'summon'): 250, ('count', 'spiral'): 250, ('hakenmann', 'smash'): 300, ('glockengiesser', 'toll'): 295}


def frame(name, clip):
	half, top, bottom = FRAME[name]
	return half, HIGH.get((name, clip), top), bottom


@functools.lru_cache(None)
def build(name):
	return NEW[name]()
