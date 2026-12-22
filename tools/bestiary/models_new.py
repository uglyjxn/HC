"""Fünfzehn neue Gegner aus europäischen Sagen."""
from forge import *
from rig import *
from models_old import BONE, GOLD, IRON, HAIR, claw_hand

DARK = '05050c 0c0c18 141626 1f2236 32364e 50587a'
WOOD = '100810 2c141c 522622 7d3f2a a96a3c dca468'


def arms(f, mat, radii=(1.0, .8, .6), k=.3, res=.19):
	for n in 'LR':
		a, b = f.joints['uarm' + n]
		f.add(mat, ['uarm' + n, 'farm' + n], [tube([a, b, f.joints['farm' + n][1]], radii)], k, res)


def legs(f, mat, radii=(1.1, .85, .6), k=.3, res=.2):
	for n in 'LR':
		a, b = f.joints['thigh' + n]
		f.add(mat, ['thigh' + n, 'shin' + n], [tube([a, b, f.joints['shin' + n][1]], radii)], k, res)


def boots(f, mat, r=.7, long=2.0):
	for n in 'LR':
		q = f.joints['foot' + n][0]
		f.add(mat, 'foot' + n, [tube([q + V(0, .3, .2), q + V(0, .1, -.3), q + V(0, -long * .6, -.4), q + V(0, -long, -.45)], [r, r * .95, r * .8, r * .5])], .2, .15)


def feet(f, mat, claw, r=.6, toes=3, long=1.0, back=False):
	for n in 'LR':
		q = f.joints['foot' + n][0]
		xs = np.linspace(-1, 1, toes)
		f.add(mat, 'foot' + n, [tube([q + V(0, .2, 0), q + V(0, -1.0, -.4)], [r, r])] + [tube([q + V(0, -.7, -.35), q + V(x * r * 1.4, -1.7, -.5)], [r * .55, r * .42]) for x in xs], .2, .14)
		cl = [spike(q + V(x * r * 1.4, -1.6, -.45), q + V(x * r * 2.0, -1.7 - long, -.8), r * .42) for x in xs]
		if back:
			cl.append(spike(q + V(0, .4, -.3), q + V(0, 1.6, -.8), r * .4))
		f.add(claw, 'foot' + n, cl, 0, .1)


def fists(f, mat, r=.75, res=.15):
	for n in 'LR':
		a, t = f.joints['hand' + n]
		d = unit(t - a)
		f.add(mat, 'hand' + n, [tube([a, a + d * r * 1.3], [r * .75, r])] + [ball(a + d * r * 1.7 + V(0, y * r, 0), r * .42) for y in (-.6, -.2, .2, .6)], .15, res)


def eyes(f, mat, z, y, x=.55, r=(.3, .24, .26), bone='head'):
	f.add(mat, bone, [ball((s * x, y, z), r) for s in (1, -1)], 0, .08)


SWIPE_UP = dict(hip=V(0, .9, .1), spine=V(-14, 0, -12), chest=V(-12, 0, -20), head=V(12, 0, 22), hr=V(-1.2, .6, 7.5), hl=V(1, .4, 5.0), jaw=V(18, 0, 0))
SWIPE_DN = dict(hip=V(0, -2.2, -.8), spine=V(14, 0, 14), chest=V(12, 0, 22), head=V(-16, 0, -26), hr=V(3.0, -3.2, -.6), hl=V(-1.6, -1.2, -1.2), jaw=V(26, 0, 0), fl=V(0, -1.9, 0), vel=V(0, 1.8, 0))
SWIPE_L = dict(hip=V(0, -2.6, -.9), spine=V(14, 0, -14), chest=V(10, 0, -30), head=V(-16, 0, 34), hl=V(-3.4, -3.2, -.4), hr=V(-1.2, 1.8, 1.6), jaw=V(24, 0, 0), fl=V(0, -1.9, 0), vel=V(0, 1.6, 0))


def combo(up=SWIPE_UP, a=SWIPE_DN, b=SWIPE_L):
	"""Drei Hiebe im Takt des Musters „claws“ (0 / 0,32 / 0,64 s)."""
	return [(-1, {}), (-.35, up), (-.08, up), (0, mix(up, a, .5)), (.05, a), (.22, a), (.33, b), (.52, b), (.64, a), (.85, a), (1.18, {})]


CROUCH = dict(hip=V(0, .6, -2.2), spine=V(14, 0, 0), chest=V(10, 0, 0), head=V(-22, 0, 0), hl=V(.6, 1.6, -.6), hr=V(-.6, 1.6, -.6), jaw=V(10, 0, 0))
AIR = dict(root=V(0, 0, 4.6), hip=V(0, 0, .4), spine=V(8, 0, 0), chest=V(4, 0, 0), head=V(-14, 0, 0), hl=V(1.4, -2.4, 7.0), hr=V(-1.4, -2.4, 7.0), fl=V(.4, 2.0, 1.6), fr=V(-.4, .4, 2.6), fpl=V(40, 0, 0), fpr=V(20, 0, 0), jaw=V(30, 0, 0), vel=V(0, 0, 0))
LAND = dict(hip=V(0, -.6, -2.8), spine=V(26, 0, 0), chest=V(18, 0, 0), head=V(-34, 0, 0), hl=V(.6, -2.6, -2.2), hr=V(-.6, -2.6, -2.2), fl=V(.8, -.6, 0), fr=V(-.8, .6, 0), jaw=V(26, 0, 0))
LEAP = [(-1, {}), (-.62, CROUCH), (-.5, CROUCH), (-.36, AIR), (-.12, AIR), (0, LAND), (.2, LAND), (.75, {})]


def aufhocker():
	"""Springt Wanderern auf den Rücken und wird mit jedem Schritt schwerer: Steine wachsen ihm aus dem Buckel."""
	f = Figure(6.4)
	f.height = 12
	P = Palette(rim='ff8a5a', dissolve='ffb080')
	skin = P.mat('skin', '1c0a16 561a22 963428 cc6034 f09a56 ffd8a0', .45, .6, 1.3)
	stone = P.mat('stone', '0e1022 283048 4a5870 7a8c9c b2c0c0 ecf0e4', .9, .6, 1.2)
	bone = P.mat('bone', BONE, .3, .7)
	dark = P.mat('dark', DARK, .5, .6)
	rope = P.mat('rope', WOOD, .4, .7)
	eye = P.mat('eye', 'd89018 ffc030 ffe070 fff6c0 ffffff ffffff', 0, 1, .5, 0, 1.0)
	j = humanoid(f, hip=5.4, waist=6.6, neck=9.6, sw=2.3, arm=(3.6, 3.8), hand=1.8, leg=1.3, head=2.4)
	f.add(skin, ['hips', 'spine', 'chest'], [tube([(0, 0, 5.4), (0, -.1, 7.0), (0, .2, 9.0)], [1.7, 1.75, 1.9]), tube([(-2.1, .1, 8.8), (2.1, .1, 8.8)], 1.05), ball((0, -1.0, 6.4), (1.4, 1.2, 1.3))], .7, .2)
	r = np.random.default_rng(8)
	rocks = [box((x, y, z), (s, s * .85, s * .95), (r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 90)), .25) for x, y, z, s in ((0, 2.1, 9.8, 1.65), (-1.8, 1.7, 9.4, 1.15), (1.8, 1.8, 9.2, 1.2), (.7, 2.6, 7.9, 1.25), (-1.0, 2.5, 8.0, 1.1), (.4, 1.9, 11.6, 1.0), (-.9, 2.0, 11.0, .85), (0, 2.2, 6.4, .8))]
	f.add(stone, 'chest', rocks, 0, .17)
	f.add(rope, ['chest'], [tube([(2.2, 1.6, 9.6), (1.9, -.8, 9.4), (0, -2.2, 7.6), (-1.7, -1.2, 6.8), (-2.0, 1.4, 7.0)], .24)], 0, .13)
	f.cloth(dark, 'hips', skirt(0, 6.0, 3.0, 1.75, 2.3, 5, .14), 40, 8, sway(.3), closed=True, cutout=tatter(7, .4, 6))
	arms(f, skin, (.95, .8, .75))
	legs(f, skin, (1.15, .85, .55))
	feet(f, skin, bone, .62, 3, .8)
	for n in 'LR':
		claw_hand(f, skin, bone, n, 1.35, long=1.2)
	z = 9.4
	f.add(skin, 'head', [ball((0, -.6, z + 1.5), (1.75, 1.6, 1.4)), ball((0, -1.5, z + .8), (1.5, 1.1, .8)), spike((0, -1.9, z + 1.4), (0, -3.6, z + 1.0), .55, (0, 0, .3)), tube([(-1.0, -1.7, z + 2.15), (0, -2.05, z + 1.85), (1.0, -1.7, z + 2.15)], .32)] + [spike((s * 1.5, -.3, z + 1.5), (s * 4.0, .8, z + 2.5), .7, (0, 0, -.3), ((0, 1, .3), .45)) for s in (1, -1)], .35, .13)
	f.add(dark, 'head', [ball((0, -1.7, z + .55), (1.25, 1.0, .55))], 0, .12)
	f.add(bone, 'head', [spike((x, -2.45 + abs(x) * .45, z + .95), (x, -2.5 + abs(x) * .45, z + .3), .19) for x in (-1.0, -.6, -.2, .2, .6, 1.0)], 0, .08)
	f.add(skin, 'jaw', [tube([(math.sin(a) * 1.3, -.9 - math.cos(a) * 1.35, z + .0) for a in np.linspace(-1.4, 1.4, 7)], .38)], .1, .12)
	f.add(bone, 'jaw', [spike((x, -2.2 + abs(x) * .45, z + .2), (x, -2.25 + abs(x) * .45, z + .85), .17) for x in (-.8, -.4, 0, .4, .8)], 0, .08)
	eyes(f, eye, z + 1.75, -1.85, .74, (.48, .4, .4))
	f.zoom(['head', 'jaw'], (0, 0, z), 1.15)
	st = dict(hip=V(0, .5, -.6), hipr=V(10, 0, 0), spine=V(16, 0, 0), chest=V(10, 0, 6), head=V(-44, 0, -6), hl=V(-.3, -3.6, .8), hr=V(.4, -2.8, -.2), fl=V(.4, -.9, 0), fr=V(-.4, 1, 0), el=V(1, 0, .5), er=V(-1, 0, .5))
	return Biped(f, st, dict(leap=LEAP), dict(stride=1.8, lift=1.3, bob=.6, sway=.5, twist=12, arms=1.0, lean=2)), P


def feathers(mat, f, n, count=7, length=6.5, drop=1.0):
	"""Schwungfedern an Unterarm und Hand."""
	b, c = f.joints['farm' + n]
	a = f.joints['uarm' + n][0]
	t = f.joints['hand' + n][1]
	path = [a, b, c, t]
	pr = []
	for i in range(count):
		u = i / (count - 1) * 2.999
		k = int(u)
		p = path[k] + (path[k + 1] - path[k]) * (u - k)
		L = length * (.62 + .38 * math.sin(math.pi * (.15 + .75 * i / (count - 1))))
		s = 1 if n == 'L' else -1
		d = unit(V(s * .10 + s * .05 * i, 1.0 + .0 * i, -.35 - .16 * i * drop))
		pr.append((k, spike(p + V(0, -.2, 0), p + d * L, .95, (0, 0, .35), ((1, 0, .1), .3), 5)))
	for bone, ks in ((['uarm' + n], (0,)), (['farm' + n], (1,)), (['hand' + n], (2,))):
		q = [p for k, p in pr if k in ks]
		if q:
			f.add(mat, bone, q, 0, .16)


def nachtkrapp():
	"""Riesenrabe ohne Augen: nur leere, eisblau glühende Löcher. Stürzt auf Kinder und Nachtschwärmer herab."""
	f = Figure(6.6)
	f.height = 14
	P = Palette(rim='58c8ff', dissolve='9ae4ff')
	fea = P.mat('feather', '04060f 0b1430 16264e 28427a 4674ac 9cd4ee', .55, .45, 1.4, .5)
	wing = P.mat('wing', '03040c 080e22 101c3c 1c3260 325488 6aa4d0', .5, .5, 1.4, .4)
	beak = P.mat('beak', IRON, .35, .6, .7, 1.2)
	leg = P.mat('leg', '141020 2c2638 4a4256 766c78 a89c9c d8d0c4', .4, .6)
	eye = P.mat('eye', '1890e0 38c0ff 80e4ff d8f8ff ffffff ffffff', 0, 1, .5, 0, 1.0)
	j = humanoid(f, hip=5.6, waist=7.0, neck=10.6, sw=1.9, arm=(3.6, 3.8), hand=2.6, leg=1.1, head=2.4)
	f.add(fea, ['hips', 'spine', 'chest'], [tube([(0, 1.0, 5.6), (0, 0, 7.6), (0, -.3, 9.8)], [1.7, 2.35, 1.9]), tube([(-1.7, 0, 9.4), (1.7, 0, 9.4)], 1.1)], .8, .2)
	r = np.random.default_rng(2)
	ruff = []
	for k in range(3):
		for i in range(9):
			a = TAU * (i + k * .5) / 9
			p = V(math.sin(a) * (1.5 + .2 * k), -math.cos(a) * 1.4 - .2, 10.6 - k * 1.0)
			ruff.append(spike(p, p + V(math.sin(a) * 1.3, -math.cos(a) * 1.2, -1.7), .62, (math.sin(a) * .15, -math.cos(a) * .15, .1), n=4))
	f.add(fea, 'chest', ruff, .05, .16)
	f.add(wing, 'hips', [spike((x * .5, 1.8, 5.8), (x * 1.6, 7.0 - abs(x) * .7, 2.9), .85, (0, 0, .3), ((0, .4, 1), .3)) for x in (-1.5, -.75, 0, .75, 1.5)], 0, .16)
	arms(f, fea, (1.05, .85, .55))
	for n in 'LR':
		feathers(wing, f, n, 9, 7.0)
		h = j['hand' + n]
		f.add(fea, 'hand' + n, [tube([h[0], h[1]], [.6, .15])], 0, .14)
	legs(f, leg, (1.3, .5, .36))
	feet(f, leg, beak, .5, 3, 1.1, True)
	z = 10.4
	f.add(fea, 'head', [ball((0, -.3, z + 1.6), (1.55, 1.75, 1.45)), tube([(0, .1, z - .6), (0, 0, z + .6)], [1.4, 1.2])] + [spike((x, .6, z + 2.4), (x * 1.6, 2.9 - abs(x) * .3, z + 3.6 - abs(x) * .7), .45) for x in (-1, -.35, .35, 1)] + [ball((s * .85, -1.45, z + 1.85), (.55, .6, .5)).cut() for s in (1, -1)], .3, .13)
	f.add(beak, 'head', [tube([(0, -1.5, z + 1.5), (0, -3.0, z + 1.35), (0, -4.3, z + .8), (0, -4.8, z + .1)], [.85, .66, .4, .06], ((1, 0, 0), .8))], 0, .12)
	f.add(beak, 'jaw', [tube([(0, -1.4, z + .9), (0, -3.0, z + .7), (0, -4.0, z + .4)], [.6, .4, .06], ((1, 0, 0), .8))], 0, .12)
	eyes(f, eye, z + 1.85, -1.35, .84, (.42, .4, .36))
	f.zoom(['head', 'jaw'], (0, 0, z), 1.15)
	fold = dict(hl=V(-.6, 3.0, 1.6), hr=V(.6, 3.0, 1.6), el=V(1, -.2, .6), er=V(-1, -.2, .6))
	st = dict(hip=V(0, .4, -.4), hipr=V(16, 0, 0), spine=V(12, 0, 0), chest=V(4, 0, 0), head=V(-24, 0, 0), fl=V(.1, -.9, 0), fr=V(-.1, .5, 0), **fold)
	up = dict(hip=V(0, .6, .4), spine=V(-20, 0, 0), chest=V(-12, 0, 0), head=V(12, 0, 0), hl=V(5.0, -3.4, 9.0), hr=V(-5.0, -3.4, 9.0), jaw=V(20, 0, 0), root=V(0, 0, .8))
	fly = dict(root=V(0, 0, 3.4), hipr=V(34, 0, 0), spine=V(10, 0, 0), head=V(-22, 0, 0), hl=V(6.0, -1.6, 5.0), hr=V(-6.0, -1.6, 5.0), fl=V(0, 3.4, 1.0), fr=V(0, 3.4, 1.4), fpl=V(70, 0, 0), fpr=V(70, 0, 0), jaw=V(26, 0, 0))
	flap = plus(fly, dict(hl=V(-.5, 0, -5.5), hr=V(.5, 0, -5.5), root=V(0, 0, .8)))
	atk = [(-1, {}), (-.45, up), (-.06, up), (.06, fly), (.18, flap), (.3, fly), (.42, dict(hip=V(0, 0, -1), hl=V(3, -1, 4), hr=V(-3, -1, 4))), (.8, {})]
	return Biped(f, st, dict(charge=atk), dict(stride=1.7, lift=1.5, bob=.5, sway=.5, twist=6, arms=0, lean=6)), P


def roggenmuhme():
	"""Kornfrau aus dem Roggenfeld: Garbenrock, Ährenkranz, eiserne Sichelhände und Mohnblüten als Augen."""
	f = Figure(6.4)
	f.height = 20
	P = Palette(rim='ffe27a', dissolve='fff0a0')
	straw = P.mat('straw', '2a1410 6c3c16 ac7420 deac3c fadc78 fff8c8', .35, .5, 2.0)
	sack = P.mat('sack', '241830 5e4640 9c7c5c ccae80 f0dcb4 fff6dc', .4, .6, 1.4)
	iron = P.mat('iron', IRON, .3, .6, .6, 1.4)
	poppy = P.mat('poppy', '380414 80101c cc2824 ff5638 ff9868 ffd8b0', .4, .7)
	dark = P.mat('dark', '0a0610 180c18 2c1620 44222a 643638 8c5448', .5, .6)
	eye = P.mat('eye', 'd82010 ff4824 ff8850 ffd0a0 ffffff ffffff', 0, 1, .5, 0, 1.0)
	j = humanoid(f, hip=8.4, waist=10.0, neck=14.2, sw=2.0, arm=(3.7, 3.7), hand=1.4, head=2.4)

	def sheaf(z0, z1, r0, r1, n, seed, cy=0.0):
		r = np.random.default_rng(seed)
		out = []
		for i in range(n):
			a = TAU * i / n + r.uniform(-.1, .1)
			q = r.uniform(.8, 1.12)
			out.append(tube([(math.sin(a) * r0, -math.cos(a) * r0 + cy, z0), (math.sin(a) * (r0 + r1) * .56, -math.cos(a) * (r0 + r1) * .56 + cy, (z0 + z1) * .5), (math.sin(a) * r1 * q, -math.cos(a) * r1 * q + cy, z1 + r.uniform(-.6, .9))], [.5, .55, .08]))
		return out
	sw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) - v[:, 2] * .5) * .4, np.cos(TAU * float(p.get('t', 0)) - v[:, 2] * .5) * .3 + V(p.get('vel', (0, 0, 0)))[1] * .8, 0 * v[:, 0]], 1) * np.clip((9.5 - v[:, 2:3]) / 8, 0, 1) ** 1.3
	f.add(straw, 'hips', sheaf(9.6, 1.0, 1.4, 4.0, 26, 1), .05, .19, sw)
	f.add(straw, 'hips', sheaf(10.0, 4.6, 1.5, 3.5, 22, 2), .05, .18, sw)
	f.add(sack, ['spine', 'chest'], [tube([(0, 0, 9.6), (0, 0, 11.4), (0, 0, 13.2)], [1.35, 1.35, 1.75]), tube([(-1.7, 0, 13.2), (1.7, 0, 13.2)], .95)], .5, .18)
	f.add(dark, 'spine', [ring((0, 0, 10.0), (0, 0, 1), 1.5, .36), tube([(1.3, -.9, 10.2), (.9, -1.5, 11.8), (-.9, -1.4, 13.6)], .2)], .1, .13)
	f.add(straw, 'chest', [spike((math.sin(a) * 1.1, -math.cos(a) * 1.0, 14.2), (math.sin(a) * 3.0, -math.cos(a) * 2.6, 12.6 + .5 * (i % 2)), .42) for i, a in enumerate(np.arange(16) * TAU / 16)], .05, .15)
	arms(f, sack, (.85, .7, .75))
	for s, n in ((1, 'L'), (-1, 'R')):
		h = j['hand' + n]
		d = unit(h[1] - h[0])
		f.add(straw, 'farm' + n, [spike(h[0] - d * .3 + V(math.sin(a) * .4, math.cos(a) * .4, 0), h[0] + d * 1.2 + V(math.sin(a) * 1.3, math.cos(a) * 1.3, 0), .32) for a in np.arange(8) * TAU / 8], 0, .12)
		# Sichelhand
		c = h[0] + d * 3.2
		f.add(iron, 'hand' + n, [tube([h[0], h[0] + d * 1.4], .3)] + [tube([c + V(0, 0, 0) + 2.5 * (math.cos(a) * -d + math.sin(a) * V(0, -1, 0)) + V(0, .0, 0) for a in np.linspace(-.1, 2.9, 12)], [.5 * (1 - i / 12) ** .6 + .05 for i in range(12)], (np.cross(d, (0, 1, 0)), .35))], 0, .12)
	z = 14.0
	f.add(sack, 'head', [ball((0, -.2, z + 1.7), (1.5, 1.5, 1.75)), tube([(0, 0, z - .4), (0, 0, z + .6)], .7), ball((.62, -1.6, z + 1.95), (.42, .4, .42)).cut(), ball((-.62, -1.6, z + 1.95), (.42, .4, .42)).cut()], .4, .13)
	f.add(dark, 'head', [tube([(x0, -1.62 + .25 * abs(x0), z + .95 + .22 * abs(x0)), (x1, -1.62 + .25 * abs(x1), z + .95 + .22 * abs(x1))], .1) for x0, x1 in ((-1, -.5), (-.5, 0), (0, .5), (.5, 1))] + [tube([(x, -1.68 + .25 * abs(x), z + .75 + .22 * abs(x)), (x, -1.68 + .25 * abs(x), z + 1.2 + .22 * abs(x))], .08) for x in (-.7, -.25, .25, .7)], 0, .08)
	eyes(f, eye, z + 1.95, -1.42, .62, (.3, .26, .3))
	f.add(straw, 'head', [ring((0, -.1, z + 2.75), (0, -.12, 1), 1.5, .36), ball((0, .15, z + 2.6), (1.5, 1.5, 1.05))] + [spike((math.sin(a) * 1.45, -math.cos(a) * 1.45 - .1, z + 2.7), (math.sin(a) * 3.3, -math.cos(a) * 3.0, z + 4.9 - .7 * (i % 2) - 1.0 * max(0, math.cos(a))), .5, (math.sin(a) * .2, -math.cos(a) * .2, .3), n=5) for i, a in enumerate(np.arange(13) * TAU / 13)], .1, .14)
	f.add(straw, 'head', [spike((math.sin(a) * 1.3, math.cos(a) * 1.3, z + 2.2), (math.sin(a) * 1.9, math.cos(a) * 2.0 + .3, z - 1.9), .5) for a in np.linspace(-1.9, 1.9, 9)], .1, .15)
	f.add(poppy, 'head', [ball((math.sin(a) * 1.7, -math.cos(a) * 1.7 - .1, z + 2.9), (.62, .5, .55)) for a in (-1.0, .75, 2.6)], .1, .12)
	f.zoom(['head'], (0, 0, z), 1.15)
	st = dict(spine=V(4, 0, 0), chest=V(4, 0, 8), head=V(-26, 6, -8), hl=V(1.6, -2.6, 2.0), hr=V(-1.0, -1.8, 1.0), rl=V(-20, 0, 0), rr=V(-10, 0, 0))
	up = dict(chest=V(-10, 0, -20), spine=V(-10, 0, 0), head=V(4, 0, 18), hl=V(2.6, 1.0, 5.4), hr=V(-2.6, 1.0, 6.0), rl=V(-50, 0, 0), rr=V(-60, 0, 0))
	th = dict(spine=V(18, 0, 0), chest=V(14, 0, 4), head=V(-24, 0, 0), hl=V(-4.0, -3.2, 1.0), hr=V(3.6, -3.4, 2.4), rl=V(30, 0, 0), rr=V(30, 0, 0), vel=V(0, 1.6, 0))
	return Biped(f, st, dict(fan=cast(up, th)), dict(stride=1.0, lift=.4, bob=.3, sway=.9, twist=12, arms=.6, lean=4), aim=('L', 'R')), P


def flames(v, pose, uv):
	t = float(pose.get('t', 0)) * TAU
	k = .12 + .4 * np.clip((v[:, 2] - 11) / 6, 0, 1)
	g = float(pose.get('glow', 1)) - 1
	o = v.copy()
	o[:, 0] += k * np.sin(t - v[:, 2] * 1.0 + v[:, 1])
	o[:, 1] += k * np.cos(t - v[:, 2] * 1.2 + v[:, 0]) + np.clip(V(pose.get('vel', (0, 0, 0)))[1], 0, 1) * k * 2
	o[:, 2] += k * (np.sin(2 * t + v[:, 0] * 2 + v[:, 1]) + g * 3.0)
	return o


def feuermann():
	"""Glühender Grenzfrevler: verkohlter Leib, in dem es noch brennt. Muss den versetzten Grenzstein ewig tragen."""
	f = Figure(6.6)
	f.height = 19
	P = Palette(rim='ffc040', dissolve='ffe070')
	coal = P.mat('coal', '0a0406 1a0a0c 301214 4c1e1a 70342a a05a44', 1.0, .8, 1.6)
	fire = P.mat('fire', 'c01c08 f04410 ff7c1c ffb83c fff0a0 ffffff', 0, 1, 1.1, 0, 1.0)
	hot = P.mat('hot', 'ff9020 ffc848 fff098 ffffff ffffff ffffff', 0, 1, .5, 0, 1.0)
	stone = P.mat('stone', '100c1a 2c2838 504a58 807876 b4a89a f0e4cc', .9, .7, 1.2)
	iron = P.mat('iron', IRON, .3, .6, .6, 1)
	j = humanoid(f, hip=8.4, waist=10.0, neck=14.0, sw=2.4, arm=(3.6, 3.6), hand=1.5, leg=1.15, head=2.4)
	f.add(fire, ['hips', 'spine', 'chest'], [tube([(0, 0, 8.4), (0, 0, 10.4), (0, 0, 12.8)], [1.3, 1.25, 1.75])], .5, .2)
	plates = []
	r = np.random.default_rng(4)
	for i in range(26):
		a = i * 2.4
		z = 8.0 + 5.4 * (i / 26)
		R = 1.15 + .6 * max(0, (z - 10) / 3)
		plates.append(ball((math.sin(a) * R, -math.cos(a) * R, z), (.72, .72, .66), (0, 0, math.degrees(a))))
	f.add(coal, ['hips', 'spine', 'chest'], plates + [tube([(-2.1, .1, 13.0), (-1.2, .3, 13.3)], [1.2, .9]), tube([(2.1, .1, 13.0), (1.2, .3, 13.3)], [1.2, .9])], .05, .15)
	for n in 'LR':
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(coal, ['uarm' + n], [tube([a, a + (b - a) * .62], [.95, .66])], .2, .17)
		f.add(fire, ['uarm' + n, 'farm' + n], [tube([a + (b - a) * .5, b, c], [.55, .6, .55])], .2, .16)
		f.add(coal, ['farm' + n], [tube([b + (c - b) * .3, b + (c - b) * .48], .7), tube([b + (c - b) * .78, c], .72)], 0, .15)
		claw_hand(f, coal, hot, n, 1.15, long=1.0)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(coal, 'thigh' + n, [tube([g, g + (k - g) * .72], [1.05, .72])], .2, .18)
		f.add(fire, ['thigh' + n, 'shin' + n], [tube([g + (k - g) * .7, k, m], [.6, .62, .5])], .2, .17)
		f.add(coal, 'shin' + n, [tube([k + (m - k) * .42, m], [.74, .66])], .2, .16)
	feet(f, coal, hot, .62, 3, .4)
	lick = [(math.sin(a) * rr, math.cos(a) * rr * .8 + .4, zz, h) for a, rr, zz, h in [(q * .9, 1.7, 13.0, 3.0 + 1.3 * (q % 2)) for q in range(7)]]
	f.add(fire, ['chest'], [tube([(x, y, z), (x * 1.35, y * 1.3 + .2, z + h * .5), (x * 1.15, y * 1.2 + .5, z + h)], [.85, .62, .05]) for x, y, z, h in lick], .3, .18, flames)
	f.add(fire, 'chest', [tube([(s * 2.4, .2, 13.0), (s * 3.2, .4, 14.8), (s * 2.9, .7, 16.8)], [.95, .7, .05]) for s in (1, -1)], .3, .18, flames)
	z = 13.8
	f.add(coal, 'head', [ball((0, -.35, z + 1.7), (1.35, 1.5, 1.5)), ball((0, -1.2, z + .85), (.95, .8, .6)), ball((.6, -1.75, z + 1.75), (.56, .5, .42), (0, 25, 0)).cut(), ball((-.6, -1.75, z + 1.75), (.56, .5, .42), (0, -25, 0)).cut()], .3, .13)
	f.add(hot, 'head', [ball((0, -.75, z + 1.65), (1.05, 1.1, .7)), ball((0, -1.2, z + .4), (.7, .6, .5))], .2, .13)
	f.add(coal, 'jaw', [tube([(math.sin(a) * .95, -.7 - math.cos(a) * 1.05, z + .1) for a in np.linspace(-1.4, 1.4, 7)], .32)], .1, .12)
	f.add(fire, 'head', [tube([(x, y, z + 2.2), (x * 1.5, y * 1.4 + .3, z + 2.2 + h * .5), (x * 1.1, y + .7, z + 2.2 + h)], [1.0, .75, .05]) for x, y, h in ((0, 0, 5.2), (.9, .2, 3.8), (-.9, .2, 4.0), (0, .9, 3.6), (.5, -.7, 3.0), (-.5, -.7, 2.8))], .4, .17, flames)
	f.zoom(['head', 'jaw'], (0, 0, z), 1.1)
	# Grenzstein an Ketten auf dem Rücken
	f.add(stone, 'chest', [box((0, 2.9, 11.6), (1.5, .75, 2.5), (8, 0, 0), .3, -.12), box((0, 3.75, 11.8), (.9, .2, .22), (8, 0, 0)).cut(), box((0, 3.75, 11.8), (.22, .2, 1.1), (8, 0, 0)).cut()], 0, .16)
	f.add(iron, 'chest', [tube([(s * 1.4, 2.4, 13.4), (s * 1.6, .4, 14.3), (s * 1.1, -1.7, 12.6), (-s * .8, -1.7, 10.8)], .22) for s in (1, -1)], 0, .13)
	st = dict(hip=V(0, .1, -.4), hipr=V(6, 0, 0), spine=V(8, 0, 4), chest=V(6, 0, 6), head=V(-24, 0, -8), hl=V(.8, -2.0, 1.4), hr=V(-.6, -1.6, .8), fl=V(.3, -.9, 0), fr=V(-.3, .8, 0), el=V(1, .5, 0), er=V(-1, .5, 0))
	up = dict(hip=V(0, .4, .2), spine=V(-12, 0, 0), chest=V(-14, 0, -6), head=V(4, 0, 8), hl=V(1.8, 1.0, 8.0), hr=V(-1.8, 1.0, 8.6), jaw=V(26, 0, 0))
	dn = dict(hip=V(0, -.8, -1.8), spine=V(20, 0, 0), chest=V(18, 0, -6), head=V(-24, 0, 8), hl=V(.6, -2.4, -2.2), hr=V(-.6, -2.4, -1.6), jaw=V(30, 0, 0), fl=V(.4, -.8, 0), fr=V(-.4, .8, 0), vel=V(0, 1, 0))
	return Biped(f, st, dict(blasts=cast(up, dn, 1.0, .3)), dict(stride=1.9, lift=.9, bob=.4, sway=.5, twist=8, arms=1.0, lean=5)), P


def wings(f, mat, web, root, span=6.0, height=5.0):
	"""Zwei Hautflügel an eigenen Knochen wingL und wingR."""
	for s, n in ((1, 'L'), (-1, 'R')):
		r = V(s * root[0], root[1], root[2])
		f.bone('wing' + n, 'chest', r, r + V(s * 3, 1, 3))
		el = r + V(s * span * .38, 1.2, height * .85)
		tips = [r + V(s * span, 2.2, height * .55), r + V(s * span * .86, 2.6, -height * .30), r + V(s * span * .45, 2.6, -height * .62)]
		f.add(mat, 'wing' + n, [tube([r, el], [.62, .48])] + [tube([el, (el + t) / 2 + V(s * .5, .3, .6), t], [.42, .32, .06]) for t in tips] + [spike(el, el + V(s * .2, .3, 1.7), .42)], .1, .15)
		chain = [el + V(0, 0, 0)] + tips
		edge = [tips[0], tips[1], tips[2], r + V(0, .4, -height * .35)]

		def web_fn(u, q, r=r, el=el, edge=edge):
			x = u * 3
			i = min(2, int(x))
			w = x - i
			p = edge[i] * (1 - w) + edge[i + 1] * w
			p = p + (el - p) * .32 * math.sin(math.pi * w)
			o = el if u < .67 else el + (r - el) * (u - .67) * 3
			return tuple(o + (p - o) * q)
		f.cloth(web, 'wing' + n, web_fn, 31, 8)
	return f


def wasserspeier():
	"""Vom Dom herabgestiegener Wasserspeier: Schieferstein, Grünspan, und im Rachen steht noch das Regenwasser."""
	f = Figure(6.7)
	f.height = 16
	P = Palette(rim='4ff0dc', dissolve='9afff0')
	stone = P.mat('stone', '0c1428 28405c 50789a 88b0bc c4e0d8 f8fff4', 1.0, .75, 1.3)
	web = P.mat('web', '08101c 142a38 24505a 3c7c7c 66aca0 b0e4d0', .5, .5, 1.6)
	moss = P.mat('moss', '08201c 145044 24887a 4cc4a8 98f0d0 e0fff0', .7, .6, 1.4)
	dark = P.mat('dark', DARK, .5, .6)
	eye = P.mat('eye', '10b8b0 30e8d8 90fff0 e0fffa ffffff ffffff', 0, 1, .5, 0, 1.0)
	j = humanoid(f, hip=6.4, waist=7.8, neck=11.4, sw=2.7, arm=(3.7, 3.7), hand=1.7, leg=1.5, head=2.4)
	f.add(stone, ['hips', 'spine', 'chest'], [tube([(0, 0, 6.4), (0, 0, 8.2), (0, .1, 10.4)], [1.7, 1.75, 2.3]), tube([(-2.5, .1, 10.6), (2.5, .1, 10.6)], 1.3), ball((.95, -1.7, 10.2), (1.05, .7, .85)), ball((-.95, -1.7, 10.2), (1.05, .7, .85)), box((0, -2.4, 9.0), (.08, .4, 1.5)).cut()], .5, .19)
	f.add(moss, ['spine', 'chest'], [ball((x, y, z), r) for x, y, z, r in ((-2.4, -.2, 11.7, .8), (-1.6, .3, 11.8, .7), (2.7, .4, 11.6, .6), (.4, 1.9, 10.8, .9), (-.6, 1.8, 9.2, .7))], .5, .16)
	arms(f, stone, (1.3, 1.0, .95))
	legs(f, stone, (1.5, 1.05, .7))
	feet(f, stone, dark, .75, 3, 1.0, True)
	for n in 'LR':
		claw_hand(f, stone, dark, n, 1.3, long=1.3)
		b, c = j['farm' + n]
		f.add(stone, 'farm' + n, [spike(b + V(0, .5, 0), b + V(0, 2.2, 1.4), .5)], 0, .13)
	wings(f, stone, web, (1.2, 1.7, 10.6), 6.4, 5.4)
	f.add(stone, 'hips', [tube([(0, 1.4, 6.2), (0, 3.4, 4.6), (.5, 5.2, 3.8), (1.4, 6.4, 4.8)], [.9, .6, .4, .2]), spike((1.2, 6.1, 4.4), (2.4, 7.0, 6.2), .7, flat=((1, -1, 0), .4))], .2, .15)
	z = 11.0
	f.add(stone, 'head', [ball((0, -.5, z + 1.7), (1.55, 1.6, 1.35)), tube([(0, -1.2, z + 1.4), (0, -2.9, z + 1.1)], [1.1, .85]), tube([(-1.15, -1.55, z + 2.5), (0, -1.75, z + 2.05), (1.15, -1.55, z + 2.5)], .4), tube([(0, .3, z - .4), (0, 0, z + .8)], 1.2), ball((.75, -1.9, z + 1.95), (.45, .5, .32)).cut(), ball((-.75, -1.9, z + 1.95), (.45, .5, .32)).cut(), ball((0, -3.0, z + .7), (.7, 1.6, .32)).cut()] + [spike((s * 1.3, 0, z + 1.6), (s * 3.2, .9, z + 1.9), .55, (0, 0, .3), ((0, 1, 0), .5)) for s in (1, -1)], .3, .13)
	f.add(dark, 'head', [tube([V(s * .9, -.4, z + 2.7), V(s * 1.7, .2, z + 4.2), V(s * 1.7, 1.5, z + 5.0), V(s * 1.2, 2.5, z + 4.8)], [.58, .48, .32, .05]) for s in (1, -1)], 0, .13)
	f.add(stone, 'jaw', [tube([(0, -.8, z + .5), (0, -2.8, z + .2)], [.95, .72], ((0, 0, 1), .6))], .1, .13)
	f.add(eye, 'head', [ball((0, -2.2, z + .72), (.62, 1.0, .3))], 0, .11)
	f.add(dark, 'jaw', [spike((s * .55, -3.0, z + .4), (s * .65, -3.3, z + 1.3), .24) for s in (1, -1)], 0, .09)
	eyes(f, eye, z + 1.98, -1.68, .76, (.42, .4, .32))
	f.zoom(['head', 'jaw'], (0, 0, z), 1.12)
	st = dict(hip=V(0, .4, -1.0), hipr=V(12, 0, 0), spine=V(14, 0, 0), chest=V(8, 0, 4), head=V(-30, 0, -4), hl=V(.2, -3.2, 1.2), hr=V(-.1, -2.8, .4), fl=V(.4, -.8, 0), fr=V(-.4, 1.0, 0), el=V(1, .2, .3), er=V(-1, .2, .3), b_wingL=V(0, -10, 30), b_wingR=V(0, 10, -30))
	W = lambda a, b=0: dict(b_wingL=V(b, a, -30), b_wingR=V(b, -a, 30))
	cr = dict(CROUCH, b_wingL=V(0, -30, 6), b_wingR=V(0, 30, -6))
	ai = dict(AIR, root=V(0, 0, 5.2), **W(26))
	la = dict(LAND, **W(-6))
	return Biped(f, st, dict(leap=[(-1, {}), (-.62, cr), (-.5, cr), (-.36, ai), (-.12, ai), (0, la), (.2, la), (.75, {})]), dict(stride=1.8, lift=1.1, bob=.5, sway=.5, twist=9, arms=1.0, lean=3)), P


def kopfloser():
	"""Hingerichteter Rittmeister in Preußischblau. Trägt den eigenen Kopf als Laterne, führt den Säbel mit rechts."""
	f = Figure(6.6)
	f.height = 18
	P = Palette(rim='7ab0ff', dissolve='a0ffb8')
	coat = P.mat('coat', '060a20 0e1e4c 1a3a88 3064c4 6aa0ec c0dcff', .5, .5, 1.1)
	white = P.mat('white', '1e2040 54587c 9498b0 d0d0d8 f8f4ea ffffff', .4, .6)
	gold = P.mat('gold', GOLD, .3, .6, .6, 1.4)
	black = P.mat('black', DARK, .5, .6, .8, .6)
	red = P.mat('red', '24040f 660a1e aa1c2c dc3c38 ff7a5c ffc0a0', .5, .5)
	steel = P.mat('steel', IRON, .2, .8, .5, 1.6)
	skin = P.mat('skin', '14281e 2c5c40 5a9668 98cc88 d8f4b8 ffffe8', .3, .6)
	glow = P.mat('glow', '18a048 3cd868 84ff90 d8ffc8 ffffff ffffff', 0, 1, .6, 0, 1.0)
	j = humanoid(f, hip=8.6, waist=10.2, neck=14.6, sw=2.5, arm=(3.6, 3.6), hand=1.4, leg=1.05)
	f.add(coat, ['hips', 'spine', 'chest'], [tube([(0, 0, 8.8), (0, 0, 10.4), (0, 0, 13.0)], [1.55, 1.45, 2.05]), tube([(-2.2, 0, 13.5), (2.2, 0, 13.5)], 1.1)], .6, .19)
	f.add(white, ['spine', 'chest'], [tube([(s * 1.9, -.6, 13.9), (s * .2, -1.9, 12.2), (-s * 1.4, -1.0, 10.4)], .36, ((0, 1, 0), .6)) for s in (1, -1)] + [ring((0, 0, 10.2), (0, 0, 1), 1.55, .32)], .05, .13)
	f.add(gold, ['spine', 'chest'], [ball((s * .75, -1.85 + .06 * i, 13.2 - i * .75), .2) for s in (1, -1) for i in range(4)] + [box((0, -1.75, 10.2), (.4, .2, .42), bevel=.05)], 0, .1)
	f.cloth(coat, 'hips', skirt(0, 10.0, 4.2, 1.6, 3.3, 6, .12, .9, 1.2), 56, 12, sway(.5), closed=True, cutout=lambda u: .3 + .7 * min(1, abs(((u + .5) % 1) - .5) * 4.5), inner=red)
	# Halsstumpf mit Kragen und Geisterflamme
	f.add(red, 'chest', [cyl((0, 0, 13.8), (0, 0, 15.0), 1.15, 1.35, .1), cyl((0, 0, 14.6), (0, 0, 15.6), .95).cut()], 0, .13)
	f.add(gold, 'chest', [ring((0, 0, 15.0), (0, 0, 1), 1.25, .16)], 0, .1)
	f.add(glow, 'chest', [tube([(x, y, 14.6), (x * 1.4, y * 1.3, 14.8 + h * .5), (x * .8, y + .5, 14.8 + h)], [.75, .5, .05]) for x, y, h in ((0, 0, 3.6), (.5, .2, 2.4), (-.5, .2, 2.7))], .3, .14, flames)
	for s, n in ((1, 'L'), (-1, 'R')):
		a = j['uarm' + n][0]
		f.add(gold, 'uarm' + n, [ball(a + V(s * .35, 0, .8), (1.35, 1.3, .4))] + [tube([a + V(s * (.4 + .95 * math.cos(q)), -1.15 * math.sin(q), .7), a + V(s * (.5 + 1.15 * math.cos(q)), -1.3 * math.sin(q), -.5)], .17) for q in np.linspace(-1.5, 1.5, 8)], 0, .11)
	arms(f, coat, (1.05, .85, .75))
	for n in 'LR':
		b, c = j['farm' + n]
		f.add(red, 'farm' + n, [cyl(b + (c - b) * .55, b + (c - b) * 1.0, .95, 1.15, .1)], 0, .13)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(white, ['thigh' + n], [tube([g, k], [1.15, .9])], .2, .18)
		f.add(black, 'shin' + n, [cyl(k + V(0, -.1, .7), m, 1.1, .75, .1), ball(k + V(0, -.3, .5), 1.0)], .2, .16)
	fists(f, white, .78)
	boots(f, black, .78, 2.0)
	# Säbel rechts
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * .9
	f.add(steel, 'handR', [tube([h + V(0, -.5, 0), h + V(0, -4.0, .15), h + V(0, -7.0, .9), h + V(0, -9.2, 2.1)], [.5, .5, .42, .06], ((1, 0, 0), .3))], 0, .11)
	f.add(gold, 'handR', [tube([h + V(0, -.7, .8), h + V(0, -.7, -.9), h + V(0, 1.1, -1.2), h + V(0, 1.3, 0)], .19), tube([h + V(0, -.7, 0), h + V(0, 1.4, 0)], .3)], 0, .11)
	# Kopf in der linken Hand
	q = j['handL'][1] + unit(j['handL'][1] - j['handL'][0]) * 1.4
	f.add(skin, 'handL', [ball(q, (1.35, 1.45, 1.5)), ball(q + V(0, -.7, -1.0), (.9, .9, .75)), spike(q + V(0, -1.3, 0), q + V(0, -1.9, -.45), .3), ball(q + V(.55, -1.35, .15), (.42, .42, .34)).cut(), ball(q + V(-.55, -1.35, .15), (.42, .42, .34)).cut(), ball(q + V(0, -1.4, -.95), (.55, .5, .3)).cut()], .3, .12)
	f.add(glow, 'handL', [ball(q + V(0, -.35, 0), (1.0, 1.0, .6)), ball(q + V(0, -.7, -.95), (.55, .5, .35))], .1, .12)
	f.add(white, 'handL', [ball(q + V(0, .35, .6), (1.45, 1.4, 1.1)), tube([q + V(0, 1.4, .3), q + V(0, 2.1, -.8), q + V(.2, 2.3, -2.4)], [.5, .4, .1])] + [ball(q + V(s * 1.4, 0, -.2 - i * .5), .42) for s in (1, -1) for i in (0, 1)], .1, .13)
	f.add(red, 'handL', [ball(q + V(0, 1.75, -.2), (.6, .3, .35))], 0, .11)
	st = dict(hip=V(0, 0, -.2), chest=V(-2, 0, 14), hl=V(-1.0, -4.4, 2.4), rl=V(-5, 0, -8), hr=V(-.6, -.8, 1.0), rr=V(20, 0, 18), fl=V(.3, -1.0, 0), fr=V(-.3, .9, 0), el=V(1, .6, -.4), er=V(-1, .8, 0))
	up = dict(hip=V(0, .8, -.2), spine=V(-8, 0, -12), chest=V(-8, 0, -30), hr=V(-1.0, .6, 8.4), rr=V(-110, 0, -20), hl=V(.2, .4, .4), fl=V(0, -.6, 0))
	dn = dict(hip=V(0, -2.2, -1.2), spine=V(16, 0, 14), chest=V(12, 0, 30), hr=V(3.6, -3.4, .8), rr=V(10, 0, 50), hl=V(1.6, 1.8, .6), fl=V(0, -2.2, 0), fr=V(0, 1, 0), vel=V(0, 2.2, 0))
	bk = dict(hip=V(0, -2.6, -1.2), spine=V(12, 0, -12), chest=V(8, 0, -36), hr=V(-3.6, -2.0, 3.2), rr=V(-5, 0, -80), hl=V(-.6, .4, .2), fl=V(0, -2.2, 0), fr=V(0, 1, 0), vel=V(0, 1.6, 0))
	return Biped(f, st, dict(claws=combo(up, dn, bk)), dict(stride=2.3, lift=.9, bob=.25, sway=.2, twist=5, arms=.4, lean=5), aim=('L', 'R')), P


def basilisk():
	"""Aus einem Hahnenei, von einer Kröte bebrütet: Hahnenkopf mit blutrotem Kamm, Echsenleib, tödlicher Blick."""
	f = Figure(6.4)
	f.height = 12
	P = Palette(rim='b0ff50', dissolve='e0ff80')
	scale = P.mat('scale', '04141c 08383c 107060 24a878 6cdc8c d0ffb8', .85, .7, 1.2, .5)
	belly = P.mat('belly', '241a20 5c4a38 988454 d0c078 f4eca8 fffce0', .4, .5)
	fea = P.mat('feather', '180824 441040 84205c c44060 f48464 ffd0a0', .5, .5, 1.3)
	comb = P.mat('comb', '30040c 7c0a18 c81c20 f84830 ff8c5c ffd0b0', .4, .7, .8, .8)
	beak = P.mat('beak', GOLD, .3, .7, .7, 1)
	eye = P.mat('eye', 'd8b000 ffe020 fff870 ffffd0 ffffff ffffff', 0, 1, .3, 0, 1.0)
	j = quadruped(f, rear=V(0, 3.4, 5.0), front=V(0, -2.6, 5.4), neck=V(0, -3.8, 7.0), head=V(0, -4.6, 10.2), nose=2.6, hw=1.7, fw=1.8, paw=.8,
		tail=[V(0, 4.8, 5.0), V(0, 7.6, 3.6), V(0, 10.2, 2.4), V(.4, 12.4, 3.0), V(1.0, 13.6, 4.8)])
	f.add(scale, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 4.2, 4.8), (0, 1.0, 5.1), (0, -2.4, 5.5), (0, -3.6, 7.0), (0, -4.1, 8.4)], [1.75, 2.2, 2.0, 1.35, 1.1])], .6, .19)
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	f.add(scale, ['hips'] + [f'tail{i}' for i in range(f.tail)], [tube([(0, 3.8, 4.9), T[0][0], T[1][0], T[2][0], T[3][0], T[3][1]], [1.7, 1.45, 1.0, .68, .42, .1])], .3, .19)
	f.add(comb, ['hips', 'spine', 'chest'] + ['tail0', 'tail1'], [spike((0, y, z), (0, y + 1.5, z + h), .62, flat=((1, 0, 0), .4)) for y, z, h in ((-1.8, 7.0, 2.0), (-.2, 6.9, 2.3), (1.5, 6.7, 2.2), (3.2, 6.3, 1.9), (5.0, 5.9, 1.6), (6.8, 4.7, 1.3), (8.6, 3.8, 1.0))], 0, .13)
	ruff = []
	for k in range(4):
		for i in range(9):
			a = (i / 8 - .5) * 5.2
			p = V(math.sin(a) * (1.0 + .28 * k), -4.2 + .5 * k + math.cos(a) * .9 * 1, 9.6 - .85 * k)
			ruff.append(spike(p, p + V(math.sin(a) * 1.3, math.cos(a) * 1.2, -1.5), .55, (math.sin(a) * .2, 0, .15), n=4))
	f.add(fea, 'neck', ruff, .05, .15)
	for s, n in ((1, 'L'), (-1, 'R')):
		f.bone('wing' + n, 'chest', (s * 1.8, -1.8, 6.6), (s * 4, 1, 8))
		f.add(fea, 'wing' + n, [tube([(s * 1.6, -1.8, 6.6), (s * 3.6, -.8, 8.0)], [.8, .6])] + [spike((s * (1.8 + .5 * i), -1.6 + .25 * i, 6.7 + .35 * i), (s * (2.9 + 1.15 * i), 3.2 - .45 * i, 6.2 + 1.35 * i), .72, (0, 0, .4), ((1, 0, -.6), .35), 5) for i in range(5)], .1, .15)
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(scale, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.1, .75, .5])], .3, .17)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(scale, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.4, .9, .5])], .3, .18)
		for bn, q in (('hand' + n, c), ('foot' + n, m)):
			e = V(q[0], q[1] - .4, .45)
			f.add(scale, bn, [tube([q, e], [.5, .55])] + [tube([e, e + V(x, -1.2, -.1)], [.42, .32]) for x in (-.8, 0, .8)], .15, .14)
			f.add(beak, bn, [spike(e + V(x, -1.1, -.1), e + V(x * 1.4, -2.3, -.35), .27) for x in (-.8, 0, .8)] + [spike(e + V(0, .3, 0), e + V(0, 1.4, -.3), .25)], 0, .1)
	h = j['head'][0]
	f.add(fea, 'head', [ball(h + V(0, -.3, .2), (1.35, 1.5, 1.35)), ball(h + V(.95, -1.0, .45), (.45, .5, .45)).cut(), ball(h + V(-.95, -1.0, .45), (.45, .5, .45)).cut()], .3, .13)
	f.add(beak, 'head', [tube([h + V(0, -1.2, .1), h + V(0, -2.4, 0), h + V(0, -3.3, -.8)], [.78, .55, .06])], 0, .12)
	f.add(beak, 'jaw', [tube([h + V(0, -1.0, -.6), h + V(0, -2.5, -.95)], [.5, .1])], 0, .11)
	f.add(comb, 'head', [spike(h + V(0, y, 1.0), h + V(0, y + dy, zz), .72, flat=((1, 0, 0), .4)) for y, dy, zz in ((-1.1, -.6, 2.9), (-.4, 0, 3.8), (.4, .7, 3.7), (1.0, 1.4, 2.7))], .15, .13)
	f.add(comb, 'jaw', [ball(h + V(s * .35, -1.3, -1.6), (.4, .4, .95)) for s in (1, -1)], .1, .12)
	f.add(eye, 'head', [ball(h + V(s * .98, -.95, .45), (.36, .4, .36)) for s in (1, -1)], 0, .09)
	f.zoom(['head', 'jaw'], h, 1.32)
	st = dict(neck=V(-4, 0, 0), head=V(0, 0, 0), hl=V(.6, -.6, 0), hr=V(-.6, .5, 0), fl=V(.5, 0, 0), fr=V(-.5, 0, 0), b_wingL=V(0, 20, 20), b_wingR=V(0, -20, -20))
	up = dict(hip=V(0, 1.0, -.4), chest=V(-14, 0, 0), neck=V(-18, 0, 0), head=V(16, 0, 0), b_wingL=V(0, -46, -30), b_wingR=V(0, 46, 30), tail=V(-10, 0, 0))
	dn = dict(hip=V(0, -1.0, -.2), chest=V(10, 0, 0), neck=V(30, 0, 0), head=V(-24, 0, 0), jaw=V(34, 0, 0), b_wingL=V(0, -10, -40), b_wingR=V(0, 10, 40))
	return Quad(f, st, dict(shot=cast(up, dn)), dict(stride=1.7, lift=1.0, bob=.25)), P


def lehmgolem():
	"""Lehmriese aus der Werkstatt eines toten Töpfermeisters: gebrannte Platten, darunter glüht das Siegel."""
	f = Figure(6.7)
	f.height = 20
	P = Palette(rim='70e8ff', dissolve='a0f4ff')
	clay = P.mat('clay', '1c0e1a 4a2430 804638 b47450 e0ac7c ffe4b8', .7, .6, 1.2)
	fired = P.mat('fired', '180818 481428 84242c b84434 e47a50 ffc090', .7, .6, 1.1, .3)
	dark = P.mat('dark', '0c0610 1c0e1c 341a28 502a34 744444 a06c5c', .6, .6)
	glow = P.mat('glow', '0c90d8 20c8f8 78ecff d8fcff ffffff ffffff', 0, 1, .4, 0, 1.0)
	iron = P.mat('iron', IRON, .3, .6, .6, 1)
	j = humanoid(f, hip=5.8, waist=7.6, neck=13.0, sw=4.2, arm=(4.2, 4.4), hand=2.0, leg=1.8, head=2.0)
	f.add(clay, ['hips', 'spine', 'chest'], [box((0, 0, 6.6), (2.3, 1.7, 1.3), bevel=.5), box((0, .1, 10.9), (3.6, 2.4, 2.5), bevel=.7, taper=.18), box((0, 0, 8.2), (2.2, 1.7, 1.2), bevel=.5)], .8, .22)
	f.add(fired, 'chest', [box((s * 1.75, -2.35, 11.3), (1.55, .5, 1.55), (-4, 0, s * -8), .25) for s in (1, -1)] + [box((0, -1.9, 8.4 - i * 1.15), (1.5 - .2 * i, .4, .48), bevel=.18) for i in (0, 1)], 0, .15)
	f.add(fired, 'chest', [box((0, 2.5, 11.2), (2.6, .5, 2.2), (5, 0, 0), .25)], 0, .17)
	# Risse und Siegel
	f.add(glow, 'chest', [ring((0, -2.95, 11.2), (0, 1, 0), 1.0, .17), tube([(0, -3.0, 12.1), (0, -3.0, 10.3)], .15), tube([(-.8, -3.0, 11.6), (.8, -3.0, 10.8)], .15), tube([(.8, -3.0, 11.6), (-.8, -3.0, 10.8)], .15)], 0, .1)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		t = j['hand' + n][1]
		d = unit(c - b)
		f.add(clay, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.5, 1.2, 1.5])], .3, .21)
		f.add(fired, 'uarm' + n, [box(a + V(s * .7, 0, .5), (1.9, 1.9, 1.3), (0, s * 18, 0), .5, -.15)], 0, .17)
		f.add(fired, 'farm' + n, [cyl(b + d * .9, c + d * .2, 1.6, 2.2, .3, 6)], 0, .17)
		f.add(glow, 'farm' + n, [ring(b + d * .85, d, 1.3, .2)], 0, .12)
		f.add(clay, 'hand' + n, [ball(c + d * 1.4, (1.95, 1.8, 1.7))] + [ball(c + d * 2.3 + V(s * -.2, y, 0), (.85, .6, .9)) for y in (-1.4, -.45, .5, 1.4)] + [ball(c + d * 1.4 + V(-s * 1.0, -1.6, 0), (.7, .8, .7))], .15, .17)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(clay, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.6, 1.4, 1.5])], .3, .21)
		f.add(fired, 'shin' + n, [cyl(k + (m - k) * .2, m + V(0, 0, -.1), 1.5, 1.85, .3, 6)], 0, .17)
		q = j['foot' + n][0]
		f.add(clay, 'foot' + n, [box(q + V(0, -.8, -.15), (1.6, 2.0, .75), bevel=.35)], 0, .17)
	z = 12.6
	f.add(clay, 'head', [box((0, -1.0, z + 1.4), (1.5, 1.4, 1.5), bevel=.45, taper=-.08), box((0, -2.1, z + 2.05), (1.4, .4, .24), bevel=.1), box((0, -2.35, z + .75), (.8, .4, .14), bevel=.05).cut(), box((0, -2.6, z + 1.5), (1.05, .6, .2), bevel=.05).cut()], .15, .13)
	f.add(glow, 'head', [ball((s * .62, -2.3, z + 1.45), (.42, .32, .3)) for s in (1, -1)] + [tube([(x, -2.42, z + 2.75), (x + .1, -2.45, z + 2.35)], .11) for x in (-.5, -.05, .4)], 0, .09)
	f.add(iron, 'chest', [ring((0, -.7, z + .1), (0, -.3, 1), 1.9, .3)], 0, .13)
	f.zoom(['head'], (0, -.6, z), 1.18)
	st = dict(hip=V(0, 0, -.3), hipr=V(6, 0, 0), spine=V(6, 0, 0), chest=V(8, 0, 6), head=V(-38, 0, -6), hl=V(.4, -2.2, .4), hr=V(-.3, -1.4, -.1), fl=V(.4, -.8, 0), fr=V(-.4, .7, 0), el=V(1, .4, 0), er=V(-1, .4, 0))
	up = dict(hip=V(0, .8, .5), spine=V(-18, 0, 0), chest=V(-18, 0, -6), head=V(16, 0, 6), hl=V(-3.0, -1.6, 13.0), hr=V(3.0, -2.2, 13.4), fl=V(0, -.6, 0))
	dn = dict(hip=V(0, -1.2, -1.6), spine=V(22, 0, 0), chest=V(24, 0, -6), head=V(-24, 0, 6), hl=V(-2.4, -4.0, -.4), hr=V(2.4, -4.6, .1), fl=V(.4, -1.2, 0), fr=V(-.4, 1.0, 0))
	return Biped(f, st, dict(smash=swing(up, dn, back=.85, hold=.3)), dict(stride=1.9, lift=1.2, bob=.5, sway=.8, twist=9, arms=.9, lean=3)), P


def weisse_frau():
	"""Weiße Frau: schwebende Ahnfrau im Schleier, Haar bis zum Boden. Ihr Klagen lähmt die Straße."""
	f = Figure(6.5)
	f.height = 19
	P = Palette(rim='a0e8ff', dissolve='e0f8ff')
	dress = P.mat('dress', '1a2c54 446494 80a4c8 bcdcec f0fcff ffffff', .5, .5, 1.1)
	inner = P.mat('inner', '0c1838 1c3464 345a94 5488bc 88b8dc c8e8f8', .4, .5)
	hair = P.mat('hair', '101430 262e5c 4a5890 8090c0 c0cce8 f8fcff', .5, .5, 1.5)
	skin = P.mat('skin', '2a3c64 6484a8 a4c4d4 dcf0ec ffffff ffffff', .2, .8, .6)
	silver = P.mat('silver', IRON, .3, .6, .6, 1.4)
	void = P.mat('void', '040618 060a22 0a1030 101840 182458 243470', .3, .6)
	eye = P.mat('eye', '40b0f0 80dcff c8f8ff ffffff ffffff ffffff', 0, 1, .4, 0, 1.0)
	j = humanoid(f, hip=8.8, waist=10.4, neck=14.0, sw=1.7, arm=(3.5, 3.5), hand=1.4, head=2.4)
	f.cloth(dress, ['hips', 'spine'], skirt(0, 11.0, .8, 1.15, 4.6, 8, .2, .9, 3.4, 1.6), 80, 20, sway(1.1, 2, .2), closed=True, cutout=tatter(11, .42, 3), inner=inner)
	f.cloth(inner, ['hips', 'spine'], skirt(0, 10.6, -.4, 1.0, 3.2, 6, .2, .9, 5.0, 1.5), 60, 18, sway(1.4, 3, .2), closed=True, cutout=tatter(7, .5, 9))
	f.add(dress, ['spine', 'chest'], [tube([(0, 0, 10.6), (0, 0, 11.6), (0, 0, 13.0)], [1.15, 1.1, 1.45]), tube([(-1.5, 0, 13.2), (1.5, 0, 13.2)], .85)], .5, .17)
	f.add(silver, 'spine', [ring((0, 0, 11.0), (0, 0, 1), 1.22, .2)] + [ring((.9 + .1 * i, -1.2, 10.4 - i * .6), (i % 2, 1 - i % 2, 0), .3, .1) for i in range(5)], 0, .09)
	arms(f, dress, (.8, .65, .55))
	for s, n in ((1, 'L'), (-1, 'R')):
		b, c = j['farm' + n]
		d = unit(c - b)
		ax = unit(np.cross(d, (0, 1, 0)))
		ay = np.cross(d, ax)

		def sl(u, q, b=b, d=d, ax=ax, ay=ay):
			a = TAU * u
			r = .6 + 1.5 * q
			hang = V(0, 1.4, -2.6) * q * q * (.5 - .5 * math.cos(a))
			return tuple(b + d * (.4 + 3.0 * q) + ax * r * .6 * math.sin(a) + ay * r * .7 * math.cos(a) + hang)
		f.cloth(dress, 'farm' + n, sl, 30, 9, sway(.2), closed=True, cutout=tatter(6, .2, 2), inner=inner)
		claw_hand(f, skin, skin, n, .8, long=1.3)
	z = 13.8
	f.add(skin, 'head', [ball((0, -.3, z + 1.6), (1.1, 1.25, 1.45)), tube([(0, 0, z - .6), (0, 0, z + .5)], .5), ball((0, -.9, z + .7), (.7, .65, .55)), ball((.5, -1.45, z + 1.65), (.4, .4, .42)).cut(), ball((-.5, -1.45, z + 1.65), (.4, .4, .42)).cut()], .3, .12)
	f.add(void, 'head', [ball((s * .5, -1.05, z + 1.65), (.42, .36, .42)) for s in (1, -1)], 0, .09)
	f.add(eye, 'head', [ball((s * .5, -1.32, z + 1.62), (.17, .16, .2)) for s in (1, -1)], 0, .06)
	f.add(void, 'head', [ball((0, -1.5, z + .62), (.32, .2, .42))], 0, .07)
	hw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * .5) * .5, .5 * np.cos(TAU * float(p.get('t', 0)) + v[:, 2] * .5) + V(p.get('vel', (0, 0, 0)))[1] * 1.0, 0 * v[:, 0]], 1) * np.clip((14.5 - v[:, 2:3]) / 7, 0, 1.2)
	f.add(hair, 'head', [ball((0, .2, z + 2.0), (1.35, 1.35, 1.35)), ball((0, -1.7, z + 1.5), (.95, 1.0, 1.5)).cut()] + [tube([(math.sin(a) * 1.0, math.cos(a) * 1.0 + .1, z + 2.0), (math.sin(a) * 1.7, math.cos(a) * 1.6 + .4, z - 1.0), (math.sin(a) * 2.2, math.cos(a) * 2.0 + 1.4, z - 4.6 - (i % 3)), (math.sin(a) * 1.9, math.cos(a) * 2.0 + 2.4, z - 7.6 - 1.2 * (i % 2))], [.62, .72, .5, .05]) for i, a in enumerate(np.linspace(-2.2, 2.2, 10))], .2, .16, hw)
	# Schleier und Silberreif
	f.cloth(dress, 'head', lambda u, q: (math.sin((u - .5) * 4.6) * (1.45 + 1.9 * q), math.cos((u - .5) * 4.6) * (1.4 + 1.4 * q) + .2 + 1.8 * q * q, z + 3.1 - 5.0 * q ** 1.3 + .4 * math.cos((u - .5) * 3)), 44, 12, sway(.6), cutout=tatter(8, .3, 4), inner=inner)
	f.add(dress, 'head', [ball((0, .25, z + 2.75), (1.5, 1.5, .85)), box((0, 0, z + 1.9), (3, 3, .8)).cut()], 0, .13)
	f.add(silver, 'head', [ring((0, 0, z + 2.75), (0, -.1, 1), 1.38, .2)] + [spike((math.sin(a) * 1.35, -math.cos(a) * 1.35, z + 2.8), (math.sin(a) * 1.6, -math.cos(a) * 1.6, z + 4.0 - .4 * abs(a)), .24) for a in (-1.4, -.7, 0, .7, 1.4)], 0, .1)
	f.zoom(['head'], (0, 0, z), 1.28)
	st = dict(hipr=V(4, 0, 0), spine=V(4, 0, 0), chest=V(4, 0, 0), head=V(-28, 8, 0), hl=V(-.6, -2.8, 3.0), hr=V(.6, -2.6, 2.6), el=V(1, .3, -.6), er=V(-1, .3, -.6))
	up = dict(spine=V(10, 0, 0), chest=V(12, 0, 0), head=V(20, 0, 0), hl=V(-1.6, .4, 4.0), hr=V(1.6, .4, 4.2), root=V(0, 0, -.6), vel=V(0, -1.2, 0))
	how = dict(spine=V(-16, 0, 0), chest=V(-18, 0, 0), head=V(-24, 0, 0), hl=V(4.4, 2.0, 2.4), hr=V(-4.4, 2.0, 2.4), root=V(0, 0, 2.0), vel=V(0, 2.8, 0))
	return Biped(f, st, dict(howl=[(-1, {}), (-.5, up), (-.08, up), (.05, how), (.5, how), (1.1, {})]), dict(lean=14), float_=1.8), P


def rattenkoenig():
	"""Rattenkönig: ein gekröntes Riesentier, an dessen verknotetem Schwanz die Brut hängt."""
	f = Figure(6.8)
	f.height = 13
	P = Palette(rim='ff9ab0', dissolve='ffb0c0')
	fur = P.mat('fur', '120a18 34202c 604040 926a58 c49c7c f0d4b0', .6, .5, 1.7)
	fur2 = P.mat('fur2', '0c0816 221a30 40324c 685468 98848c d0bcb4', .6, .5, 1.6)
	pink = P.mat('pink', '30101e 742c40 b85860 ec9088 ffc8b4 fff0e0', .4, .6)
	bone = P.mat('bone', BONE, .3, .7)
	gold = P.mat('gold', GOLD, .3, .6, .6, 1.4)
	eye = P.mat('eye', 'e01838 ff3c50 ff8088 ffd8d0 ffffff ffffff', 0, 1, .4, 0, 1.0)
	j = quadruped(f, rear=V(0, 3.2, 5.0), front=V(0, -2.4, 5.0), neck=V(0, -4.0, 6.2), head=V(0, -5.2, 7.2), nose=3.2, hw=1.8, fw=1.5, paw=.8,
		tail=[V(0, 5.0, 4.4), V(-.6, 7.4, 3.0), V(.6, 9.4, 2.4), V(-.4, 11.2, 3.2), V(.6, 12.4, 4.6)])
	tufts = [spike((math.sin(a) * 2.2, y, 6.0 + math.cos(a) * 1.9), (math.sin(a) * 2.9, y + 1.9, 6.4 + math.cos(a) * 3.0), .62) for y in (-2.6, -1.0, .8, 2.4) for a in np.linspace(-1.5, 1.5, 6)]
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 3.6, 4.9), (0, .6, 5.7), (0, -2.4, 5.4), (0, -4.2, 6.4)], [2.4, 2.9, 2.1, 1.5])] + tufts, .4, .2)
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	f.add(pink, ['hips'] + [f'tail{i}' for i in range(f.tail)], [tube([T[0][0] - V(0, .6, 0)] + [t[0] for t in T] + [T[-1][1]], [.7, .62, .5, .4, .3, .08])], .1, .15)
	# Brut: kleine Ratten auf Rücken und Schwanz
	def rat(mat, bone_, c, yaw, k=1.0):
		R = euler(0, 0, yaw)
		q = lambda x, y, z: V(c) + R @ V(x, y, z) * k
		f.add(mat, bone_, [tube([q(0, 1.1, 0), q(0, -.2, .2), q(0, -1.2, .15)], [.75 * k, .9 * k, .62 * k]), tube([q(0, -1.2, .15), q(0, -2.2, -.15)], [.55 * k, .2 * k])], .2, .13)
		f.add(pink, bone_, [ball(q(s * .5, -1.0, .75), .36 * k) for s in (1, -1)] + [ball(q(0, -2.3, -.1), .2 * k), tube([q(0, 1.7, 0), q(.6, 2.8, -.4), q(-.4, 3.8, -.2)], [.2 * k, .16 * k, .05]) ], 0, .1)
		f.add(eye, bone_, [ball(q(s * .34, -1.62, .35), .17 * k) for s in (1, -1)], 0, .07)
	rat(fur2, 'spine', (1.3, .2, 8.5), 25, 1.0)
	rat(fur2, 'hips', (-1.4, 2.6, 7.7), -60, .95)
	rat(fur, 'chest', (-1.5, -1.8, 7.9), -20, .85)
	rat(fur2, 'tail1', (1.5, 8.2, 2.6), 100, .95)
	rat(fur, 'tail2', (-1.4, 10.0, 2.6), -130, .9)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.1, .75, .45])], .3, .17)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(fur, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.7, 1.0, .5])], .3, .18)
		for bn, q in (('hand' + n, c), ('foot' + n, m)):
			e = V(q[0], q[1] - .5, .4)
			f.add(pink, bn, [tube([q, e], [.42, .46])] + [tube([e, e + V(x, -1.2, -.1)], [.34, .24]) for x in (-.7, 0, .7)], .15, .13)
			f.add(bone, bn, [spike(e + V(x, -1.1, -.1), e + V(x * 1.4, -2.1, -.3), .2) for x in (-.7, 0, .7)], 0, .09)
	h = j['head'][0]
	f.add(fur, 'head', [ball(h + V(0, -.2, .1), (1.6, 1.6, 1.4)), tube([h + V(0, -1.2, 0), h + V(0, -3.6, -.6)], [1.15, .5]), ball(h + V(.85, -1.6, .55), (.4, .45, .35)).cut(), ball(h + V(-.85, -1.6, .55), (.4, .45, .35)).cut()], .4, .14)
	f.add(pink, 'head', [ball(h + V(s * 1.55, .3, 1.3), (1.05, .35, 1.15), (0, s * 25, s * -20)) for s in (1, -1)] + [ball(h + V(0, -4.0, -.6), .4)], 0, .13)
	f.add(bone, 'head', [box(h + V(s * .24, -3.5, -1.5), (.2, .16, .75), bevel=.05) for s in (1, -1)], 0, .08)
	f.add(fur, 'jaw', [tube([h + V(0, -.8, -.9), h + V(0, -2.8, -1.3)], [.7, .35])], .1, .12)
	f.add(eye, 'head', [ball(h + V(s * .85, -1.55, .55), (.34, .34, .3)) for s in (1, -1)], 0, .09)
	f.add(gold, 'head', [ring(h + V(0, .0, 1.35), (0, -.15, 1), 1.05, .24)] + [spike(h + V(math.sin(a) * 1.05, math.cos(a) * 1.05, 1.4), h + V(math.sin(a) * 1.4, math.cos(a) * 1.4, 3.1), .36) for a in np.arange(6) * TAU / 6], .05, .11)
	f.zoom(['head', 'jaw'], h, 1.28)
	st = dict(neck=V(0, 0, 0), head=V(-6, 0, 0), hl=V(.4, -.6, 0), hr=V(-.4, .6, 0))
	up = dict(hip=V(0, 1.4, 0), hipr=V(-26, 0, 0), chest=V(-14, 0, 0), neck=V(4, 0, 0), head=V(16, 0, 0), jaw=V(20, 0, 0), hl=V(0, -1.4, 4.2), hr=V(0, -.6, 3.4), hpl=V(40, 0, 0), hpr=V(40, 0, 0), tail=V(-10, 0, 10))
	dn = dict(hip=V(0, -.6, -.9), chest=V(10, 0, 0), neck=V(6, 0, 0), head=V(-20, 0, 0), jaw=V(34, 0, 0), hl=V(.8, -1.4, 0), hr=V(-.8, -1.2, 0), tail=V(-22, 0, -10))
	return Quad(f, st, dict(swarm=cast(up, dn, .9, .2)), dict(stride=1.9, lift=.9, bob=.35)), P


def bilwis():
	"""Bilwis: dürrer Korndämon mit Sicheln an Händen und Füßen, unter einem Hut aus Laub und Dornen."""
	f = Figure(6.4)
	f.height = 20
	P = Palette(rim='d0ff50', dissolve='e8ff90')
	bark = P.mat('bark', '100a14 2c1c24 4e3630 7c5c40 b08c5c e8c890', .55, .6, 2.0)
	leaf = P.mat('leaf', '0a1c10 1e4818 467c1c 84b42c c8e458 f8ffb0', .5, .6, 1.3)
	cloak = P.mat('cloak', '081410 14341c 2a5c24 508a30 88b84c d0e890', .5, .5, 1.5)
	steel = P.mat('steel', IRON, .2, .8, .5, 1.6)
	void = P.mat('void', DARK, .3, .6)
	eye = P.mat('eye', 'a8d010 d8ff30 f0ff90 ffffff ffffff ffffff', 0, 1, .4, 0, 1.0)
	j = humanoid(f, hip=9.6, waist=11.0, neck=14.6, sw=1.9, arm=(4.4, 4.4), hand=1.2, leg=1.0, head=2.0)
	f.add(bark, ['hips', 'spine', 'chest'], [tube([(0, 0, 9.4), (0, 0, 11.2), (0, 0, 13.4)], [1.0, .85, 1.35]), tube([(-1.7, 0, 13.6), (1.7, 0, 13.6)], .7)] + [tube([(s * .2, -1.0, 13.2 - i * .7), (s * 1.3, -.5, 12.9 - i * .7)], .22) for s in (1, -1) for i in range(3)], .3, .16)
	arms(f, bark, (.65, .48, .4), .2, .15)
	legs(f, bark, (.75, .52, .4), .2, .15)
	f.cloth(cloak, ['chest'], cape(14.4, 2.3, 3.6, 9.5, 1.2, 1.8, 1.8, 5, .3), 44, 16, sway(.7), cutout=tatter(9, .45, 3), inner=void)
	r = np.random.default_rng(6)
	lf = []
	for k in range(3):
		for i in range(12):
			a = TAU * (i + .5 * k) / 12
			p = V(math.sin(a) * (1.2 + .35 * k), -math.cos(a) * (1.1 + .3 * k), 14.6 - .7 * k)
			lf.append(spike(p, p + V(math.sin(a) * 1.7, -math.cos(a) * 1.5, -1.3 + r.uniform(-.3, .3)), .55, (0, 0, .25), (V(math.sin(a) * .4, -math.cos(a) * .4, 1), .4), 4))
	f.add(leaf, 'chest', lf, 0, .13)
	f.cloth(leaf, 'hips', skirt(0, 9.9, 6.4, 1.05, 2.0, 6, .2), 40, 7, sway(.3), closed=True, cutout=tatter(8, .5, 5), inner=void)
	def sickle(bone, o, fwd, up, R, w):
		"""Sichelblatt: Bogen in der Ebene fwd/up."""
		c = o + up * R
		f.add(steel, bone, [tube([c + R * (math.sin(a) * fwd - math.cos(a) * up) for a in np.linspace(-.25, 2.7, 14)], [w * (1 - i / 14) ** .55 + .05 for i in range(14)], (np.cross(fwd, up), .32))], 0, .12)
	for s, n in ((1, 'L'), (-1, 'R')):
		h = j['hand' + n]
		d = unit(h[1] - h[0])
		f.add(bark, 'hand' + n, [tube([h[0], h[0] + d * 1.2], [.45, .5]), tube([h[0] + d * .8 + V(0, 1.0, .1), h[0] + d * .8 + V(0, -1.4, -.1)], .3)], .1, .12)
		sickle('hand' + n, h[0] + d * .8 + V(0, -1.2, 0), V(0, -1, 0), -unit(d), 2.7, .62)
		q = j['foot' + n][0]
		f.add(bark, 'foot' + n, [tube([q, q + V(0, -1.4, -.5)], [.5, .45]), tube([q + V(0, .2, -.2), q + V(0, .9, -.6)], [.4, .3])], .15, .13)
		sickle('foot' + n, q + V(0, -1.2, -.5), V(0, -1, 0), V(0, 0, 1), 1.7, .5)
		b = j['farm' + n][0]
		f.add(leaf, 'farm' + n, [spike(b + V(0, .1, 0), b + V(s * .8, 1.6, .9), .4), spike(b + V(0, .1, -.6), b + V(s * .9, 1.3, -1.2), .35)], 0, .11)
	z = 14.4
	f.add(bark, 'head', [ball((0, -.3, z + 1.3), (1.0, 1.2, 1.35)), tube([(0, 0, z - .8), (0, 0, z + .4)], .42), spike((0, -1.1, z + 1.2), (0, -2.8, z + .7), .34, (0, 0, .25)), spike((0, -.8, z + .3), (0, -1.4, z - .9), .45), ball((.45, -1.35, z + 1.6), (.36, .4, .26)).cut(), ball((-.45, -1.35, z + 1.6), (.36, .4, .26)).cut()], .25, .11)
	eyes(f, eye, z + 1.6, -1.12, .48, (.38, .34, .3))
	hat = [cyl((0, .5, z + 2.3), (0, .75, z + 2.7), 2.7, 2.4, .1), cyl((0, .4, z + 2.4), (0, .9, z + 4.0), 1.5, .95, .2), spike((0, .8, z + 3.7), (.2, 3.0, z + 5.6), .95, (0, 0, .5))]
	f.add(cloak, 'head', hat, .3, .16)
	f.add(leaf, 'head', [spike((math.sin(a) * 2.2, .55 - math.cos(a) * 2.2, z + 2.6), (math.sin(a) * 3.7, .55 - math.cos(a) * 3.3, z + 2.1 + .4 * (i % 2) + 1.5 * max(0, math.cos(a))), .55, (0, 0, .2), ((0, 0, 1), .35), 4) for i, a in enumerate(np.arange(15) * TAU / 15)] + [ring((0, .6, z + 2.9), (0, .3, 1), 1.45, .3)], 0, .13)
	f.zoom(['head'], (0, 0, z), 1.3)
	st = dict(hip=V(0, .4, -1.3), hipr=V(6, 0, 0), spine=V(12, 0, 6), chest=V(8, 0, 8), head=V(-40, 0, -10), hl=V(.4, -4.0, 3.0), hr=V(-.4, -2.4, 1.6), rl=V(0, 0, 0), rr=V(-10, 0, 0), fl=V(.4, -1.3, 0), fr=V(-.4, 1.4, 0), el=V(1, .3, .5), er=V(-1, .3, .5))
	up = dict(SWIPE_UP, hr=V(-2.0, .8, 8.8), hl=V(2.0, .6, 6.6), rr=V(-50, 0, 0), rl=V(-50, 0, 0))
	a = dict(SWIPE_DN, hr=V(4.4, -3.6, -.4), rr=V(20, 0, 40), chest=V(12, 0, 46), head=V(-16, 0, -46))
	b = dict(SWIPE_L, hl=V(-4.8, -3.0, -.8), rl=V(20, 0, -40), chest=V(10, 0, -52), head=V(-16, 0, 50))
	return Biped(f, st, dict(claws=combo(up, a, b)), dict(stride=2.8, lift=1.6, bob=.5, sway=.4, twist=11, arms=1.6, lean=4), aim=('L', 'R')), P


def nachzehrer():
	"""Nachzehrer: aufgedunsener Toter, der sein Leichentuch frisst. Linkes Auge offen, Daumen in der Faust."""
	f = Figure(6.6)
	f.height = 15
	P = Palette(rim='d088ff', dissolve='f0b0ff')
	flesh = P.mat('flesh', '201430 503660 8c6890 c4a0b4 ecd8d4 fffaf0', .45, .7, 1.2, .3)
	linen = P.mat('linen', '241c30 5c5058 988c84 ccc2ac f2ecd4 ffffff', .45, .5, 1.6)
	maw = P.mat('maw', '18020c 480818 8c1428 c82c34 f45c50 ffb098', .5, .6, 1.0, .8)
	bone = P.mat('bone', BONE, .3, .7)
	dark = P.mat('dark', DARK, .5, .6)
	soil = P.mat('soil', '0c0810 201420 3a2428 5a3c34 80604c b0906c', .6, .6, 1.8)
	eye = P.mat('eye', 'a030e0 d060ff eca8ff ffe8ff ffffff ffffff', 0, 1, .4, 0, 1.0)
	j = humanoid(f, hip=5.6, waist=7.2, neck=11.4, sw=3.1, arm=(3.6, 3.7), hand=1.5, leg=1.6, head=2.2)
	f.add(flesh, ['hips', 'spine', 'chest'], [ball((0, -.5, 7.4), (3.2, 3.0, 2.8)), tube([(-2.7, .2, 10.2), (2.7, .2, 10.2)], 1.6), ball((0, 0, 9.6), (2.6, 2.2, 1.8)), ball((0, -3.6, 7.6), (1.7, 1.5, 1.05)).cut()], .8, .2)
	# Bauchmaul
	f.add(maw, 'spine', [ball((0, -2.3, 7.6), (1.8, 1.0, 1.2))], 0, .15)
	f.add(bone, 'spine', [spike((x, -3.35 + abs(x) * .3, 8.75 - abs(x) * .28), (x * .95, -3.65 + abs(x) * .3, 7.75), .26) for x in (-1.4, -.85, -.3, .3, .85, 1.4)] + [spike((x, -3.35 + abs(x) * .3, 6.45 + abs(x) * .28), (x * .95, -3.65 + abs(x) * .3, 7.4), .24) for x in (-1.1, -.55, 0, .55, 1.1)], 0, .1)
	# Leichentuch: Wickel und lange Bahn, die ins Maul läuft
	f.add(linen, ['chest'], [tube([(3.6, -.4, 11.0), (1.6, -2.3, 10.2), (-1.4, -2.7, 9.5), (-3.2, -.8, 8.8), (-2.8, 1.9, 8.6), (0, 2.6, 9.6), (3.0, 1.6, 10.8), (3.6, -.4, 11.0)], .62, ((0, .5, .2), .7)), tube([(-3.7, -.2, 11.0), (-2.2, -2.0, 10.8), (.6, -2.6, 10.9), (2.8, -1.4, 9.6)], .5)], .1, .16)
	f.cloth(linen, 'spine', lambda u, q: ((u - .5) * (1.7 + 1.2 * q), -3.3 - 1.2 * math.sin(q * 1.6) - .3 * q, 7.2 - 6.4 * q), 14, 14, sway(.4, .6), cutout=tatter(3, .2, 5))
	f.cloth(linen, 'chest', cape(12.0, 2.8, 3.8, 8.6, 2.0, 1.6, 1.0, 4, .3), 34, 13, sway(.5), cutout=tatter(6, .3, 7), inner=dark)
	arms(f, flesh, (1.5, 1.15, .9))
	legs(f, flesh, (1.6, 1.2, .85))
	feet(f, flesh, soil, .8, 4, .3)
	for n in 'LR':
		b, c = j['farm' + n]
		f.add(linen, 'farm' + n, [ring(b + (c - b) * q, c - b + V(.3, 0, 0), 1.0 - .1 * i, .28) for i, q in enumerate((.35, .55, .75))], 0, .13)
		claw_hand(f, flesh, soil, n, 1.35, long=.9)
		k, m = j['shin' + n]
		f.add(linen, 'shin' + n, [ring(k + (m - k) * q, (0, .2, 1), 1.05, .26) for q in (.4, .65)], 0, .13)
	z = 11.0
	f.add(flesh, 'head', [ball((0, -.6, z + 1.6), (1.45, 1.5, 1.5)), ball((0, -1.1, z + .7), (1.45, 1.2, .85)), spike((0, -2.0, z + 1.6), (0, -2.6, z + 1.2), .4), ball((.62, -2.0, z + 1.95), (.52, .45, .48)).cut(), ball((0, -2.1, z + .75), (1.0, .7, .32)).cut()], .4, .13)
	f.add(maw, 'head', [ball((0, -1.4, z + .75), (.95, .7, .4)), tube([(-.95, -1.72, z + 1.95), (-.3, -1.95, z + 1.9)], .09)], 0, .1)
	f.add(linen, 'head', [ball((0, -.2, z + 2.35), (1.6, 1.6, 1.0)), box((0, -1.9, z + 1.6), (3, 1.0, .75)).cut()], .1, .13)
	f.add(bone, 'head', [spike((x, -2.0 + abs(x) * .3, z + 1.05), (x, -2.1 + abs(x) * .3, z + .5), .17) for x in (-.7, -.35, 0, .35, .7)], 0, .08)
	f.add(flesh, 'jaw', [tube([(math.sin(a) * 1.25, -.8 - math.cos(a) * 1.25, z + .25) for a in np.linspace(-1.4, 1.4, 7)], .4)], .1, .13)
	f.add(eye, 'head', [ball((.62, -1.8, z + 1.95), (.46, .4, .44))], 0, .08)
	f.zoom(['head', 'jaw'], (0, 0, z), 1.15)
	# Erde und Grablicht
	f.add(soil, 'chest', [ball((x, y, zz), r) for x, y, zz, r in ((-2.6, .4, 12.0, .8), (-1.6, 1.0, 12.1, .9), (2.8, .8, 11.8, .7), (0, 1.8, 11.6, 1.0))], .4, .17)
	st = dict(hip=V(0, .2, -.4), hipr=V(4, 0, 0), spine=V(4, 0, 0), chest=V(8, 0, 6), head=V(-34, 8, -6), hl=V(.6, -2.2, 1.0), hr=V(-.4, -1.6, .4), fl=V(.4, -.7, 0), fr=V(-.4, .6, 0), el=V(1, .2, .1), er=V(-1, .2, .1))
	up = dict(hip=V(0, 1.0, .2), spine=V(-18, 0, 0), chest=V(-14, 0, 0), head=V(-4, 0, 0), hl=V(2.6, .6, 4.2), hr=V(-2.6, .6, 4.4), jaw=V(30, 0, 0))
	dn = dict(hip=V(0, -2.4, -.8), spine=V(22, 0, 0), chest=V(16, 0, 0), head=V(-26, 0, 0), hl=V(-2.4, -3.4, .2), hr=V(2.4, -3.4, .2), jaw=V(-4, 0, 0), fl=V(0, -1.9, 0), vel=V(0, 1.6, 0))
	return Biped(f, st, dict(bite=swing(up, dn, back=.55)), dict(stride=1.5, lift=.8, bob=.35, sway=.9, twist=8, arms=.7, lean=2)), P


def habergeiss():
	"""Habergeiß: halb Ziege, halb Nachtvogel, auf drei Beinen. Wer ihr Meckern hört, hat noch eine Nacht."""
	f = Figure(6.8)
	f.height = 16
	P = Palette(rim='ffd070', dissolve='ffe8a0')
	fur = P.mat('fur', '1e1622 54443e 94805e ccb888 f2e6c0 ffffec', .6, .5, 1.6)
	shag = P.mat('shag', '140e1a 382a30 685044 98805e ccb48c f4e4c0', .6, .5, 1.8)
	fea = P.mat('feather', '0c0a18 281c34 523448 844c50 b87858 e8b880', .5, .5, 1.4)
	horn = P.mat('horn', '0c0a14 201c2c 3c3644 66606a 9c9890 d8d4c0', .4, .5, 1.6, .8)
	talon = P.mat('talon', IRON, .3, .6, .6, 1)
	eye = P.mat('eye', 'f07000 ffa818 ffd858 fff8b0 ffffff ffffff', 0, 1, .3, 0, 1.0)
	dark = P.mat('dark', DARK, .4, .6)
	j = quadruped(f, rear=V(0, 3.0, 7.6), front=V(0, -2.4, 8.4), neck=V(0, -3.6, 9.8), head=V(0, -4.8, 12.4), nose=2.8, hw=0.0, fw=1.6, paw=.9,
		tail=[V(0, 4.6, 7.8), V(0, 5.8, 8.2), V(0, 6.8, 8.8)])
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 3.4, 7.5), (0, .6, 7.9), (0, -2.4, 8.5), (0, -3.6, 10.0), (0, -4.6, 11.8)], [1.9, 2.1, 2.1, 1.35, 1.0])], .6, .19)
	r = np.random.default_rng(9)
	f.add(shag, ['hips', 'spine', 'chest'], [spike((s * 1.7, y, 7.4), (s * (2.2 + r.random() * .4), y + .5, 4.4 + r.random()), .75) for s in (1, -1) for y in np.linspace(-2.6, 3.4, 7)] + [spike((x, -3.6, 9.0), (x * 1.3, -4.4, 5.6 + abs(x)), .7) for x in (-1, -.35, .35, 1)], .1, .16)
	f.add(shag, ['neck', 'chest'], [spike((0, -3.4 + .5 * i, 12.4 - i * 1.0), (0, -.9 + .7 * i, 13.0 - i * 1.15), .6) for i in range(5)], .1, .15)
	for s, n in ((1, 'L'), (-1, 'R')):
		f.bone('wing' + n, 'chest', (s * 1.6, -1.2, 9.6), (s * 4, 2, 11))
		f.add(fea, 'wing' + n, [tube([(s * 1.4, -1.4, 9.6), (s * 3.2, -.2, 11.2)], [.95, .75])] + [spike((s * (1.5 + .4 * i), -1.2 + .3 * i, 9.5 + .45 * i), (s * (2.6 + 1.1 * i), 4.8 - .55 * i, 8.4 + 1.5 * i), .85, (0, 0, .5), ((1, 0, -.6), .35), 5) for i in range(6)], .1, .16)
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.15, .7, .5])], .3, .17)
		f.add(shag, 'farm' + n, [spike(b + V(math.sin(q) * .5, math.cos(q) * .5, -.4), b + V(math.sin(q) * 1.1, math.cos(q) * 1.1, -3.0), .42) for q in np.arange(6) * TAU / 6], .1, .13)
		f.add(horn, 'hand' + n, [cyl((c[0], c[1] - .3, 0), (c[0], c[1] - .1, 1.2), .85, .6, .12), box((c[0], c[1] - .9, .4), (.1, .6, .6)).cut()], 0, .12)
	# drittes Bein: Vogelfuß in der Mitte
	g, k = j['thighL']
	m = j['shinL'][1]
	f.add(fea, ['thighL', 'shinL'], [tube([g, k, k + (m - k) * .4], [1.7, 1.1, .6])] + [spike(k + V(x, .3, .6), k + V(x * 1.4, 1.4, -1.6), .5) for x in (-.7, 0, .7)], .2, .17)
	f.add(talon, ['shinL'], [tube([k, m], [.5, .42])], 0, .13)
	e = V(m[0], m[1] - .4, .5)
	f.add(talon, 'footL', [tube([m, e], [.42, .5])] + [tube([e, e + V(x, -1.6, -.1)], [.42, .32]) for x in (-1.1, 0, 1.1)] + [spike(e + V(x, -1.5, 0), e + V(x * 1.4, -2.9, -.4), .32) for x in (-1.1, 0, 1.1)] + [spike(e, e + V(0, 1.8, -.4), .36)], .1, .13)
	f.add(fea, 'tail0', [spike((x * .5, 4.4, 7.9), (x * 1.5, 7.6, 9.4 - abs(x)), .7) for x in (-1, 0, 1)], 0, .14)
	h = j['head'][0]
	f.add(fur, 'head', [ball(h + V(0, -.2, .2), (1.25, 1.4, 1.3)), tube([h + V(0, -1.0, .1), h + V(0, -2.9, -.9)], [.95, .68]), ball(h + V(.85, -1.05, .45), (.42, .45, .4)).cut(), ball(h + V(-.85, -1.05, .45), (.42, .45, .4)).cut()] + [spike(h + V(s * 1.1, .1, .5), h + V(s * 3.2, .7, .2), .5, (0, 0, .3), ((0, 1, 0), .5)) for s in (1, -1)], .3, .13)
	f.add(dark, 'head', [ball(h + V(0, -3.3, -.85), (.5, .35, .36))], 0, .1)
	f.add(shag, 'jaw', [tube([h + V(0, -.8, -.8), h + V(0, -2.7, -1.5)], [.65, .5]), spike(h + V(0, -2.5, -1.5), h + V(0, -2.7, -4.4), .62, (0, .3, 0))], .1, .13)
	f.add(horn, 'head', [tube([h + V(s * (.6 + .19 * i), .2 + 1.9 * math.sin(i * .27), 1.1 + 1.9 * (1 - math.cos(i * .27)) * .4 + 1.6 * math.sin(i * .27) * (1 if i < 6 else 1) - .04 * i * i * .3) for i in range(14)], [.6 * (1 - i / 14) ** .7 + .06 + .07 * (i % 2) for i in range(14)]) for s in (1, -1)], .03, .12)
	f.add(eye, 'head', [ball(h + V(s * .87, -1.0, .45), (.36, .38, .33)) for s in (1, -1)], 0, .09)
	f.zoom(['head', 'jaw'], h, 1.25)
	st = dict(neck=V(4, 0, 0), head=V(-4, 0, 0), hl=V(.3, -.5, 0), hr=V(-.3, .5, 0), b_wingL=V(0, 24, 24), b_wingR=V(0, -24, -24))
	cr = dict(hip=V(0, 1.6, -.8), chest=V(14, 0, 0), neck=V(34, 0, 0), head=V(12, 0, 0), hl=V(0, -.8, 0), hr=V(0, -.8, .9), b_wingL=V(0, -44, -20), b_wingR=V(0, 44, 20))
	run = dict(hip=V(0, -1.6, .8), chest=V(4, 0, 0), neck=V(46, 0, 0), head=V(16, 0, 0), hl=V(0, -2.6, 1.6), hr=V(0, -2.0, .8), fl=V(0, 2.6, 1.0), fpl=V(50, 0, 0), b_wingL=V(0, -10, -30), b_wingR=V(0, 10, 30))
	gat = dict(hip=V(0, 0, .8), chest=V(10, 0, 0), neck=V(42, 0, 0), head=V(16, 0, 0), hl=V(0, 2.0, 1.2), hr=V(0, 1.4, .8), fl=V(0, -1.8, .6), b_wingL=V(0, 10, 0), b_wingR=V(0, -10, 0))
	end = dict(hip=V(0, -.4, -.4), neck=V(-10, 0, 0), head=V(-18, 0, 0), jaw=V(28, 0, 0), hl=V(0, -1, 0))
	return Quad(f, st, dict(charge=[(-1, {}), (-.4, cr), (-.06, cr), (.05, run), (.15, gat), (.25, run), (.36, gat), (.48, end), (.85, {})]), dict(stride=1.7, lift=1.5, bob=.6)), P


def pestmaid():
	"""Pestmaid: zieht mit dem Räucherfass durch die Gassen. Wo ihr roter Schal weht, stirbt das Haus aus."""
	f = Figure(6.4)
	f.height = 20
	P = Palette(rim='a8ff40', dissolve='d0ff70')
	robe = P.mat('robe', '08101a 122a34 1e4a50 347470 60a490 b0dcb8', .5, .5, 1.4)
	black = P.mat('black', DARK, .5, .5, 1.0, .5)
	bone = P.mat('bone', BONE, .35, .7)
	brass = P.mat('brass', GOLD, .3, .6, .7, 1.3)
	scarf = P.mat('scarf', '2c0414 741020 bc2430 ec4c40 ff8c68 ffd0b0', .5, .5, 1.1)
	glow = P.mat('glow', '50a808 88e018 c0ff48 f0ffb0 ffffff ffffff', 0, 1, .7, 0, 1.0)
	j = humanoid(f, hip=8.4, waist=10.0, neck=14.0, sw=1.9, arm=(3.6, 3.6), hand=1.3, head=2.2)
	f.cloth(robe, ['hips', 'spine'], skirt(0, 11.2, .4, 1.25, 4.3, 8, .16, .92, .8, 1.3), 80, 18, sway(.5), closed=True, cutout=tatter(12, .16, 3), inner=black)
	f.add(robe, ['spine', 'chest'], [tube([(0, 0, 10.4), (0, 0, 13.0)], [1.35, 1.7]), tube([(-1.7, 0, 13.2), (1.7, 0, 13.2)], 1.0)], .5, .18)
	f.cloth(black, 'chest', lambda u, q: (math.sin(TAU * u) * (1.1 + 2.2 * q), -math.cos(TAU * u) * (1.1 + 1.6 * q), 14.6 - 3.0 * q ** 1.2), 44, 8, sway(.15), closed=True, cutout=tatter(12, .2, 5))
	f.add(brass, 'spine', [ring((0, 0, 10.8), (0, 0, 1), 1.42, .24)] + [ball((s * 1.4, -1.2, 9.6), (.42, .42, .62)) for s in (1, -1)], 0, .12)
	f.add(glow, 'spine', [ball((s * 1.4, -1.55, 9.5), (.25, .2, .38)) for s in (1, -1)], 0, .08)
	arms(f, robe, (1.0, .85, 1.0))
	fists(f, black, .68)
	z = 13.9
	f.add(scarf, 'chest', [ring((0, 0, 14.2), (0, -.1, 1), 1.15, .55, .9)], 0, .14)
	f.cloth(scarf, 'chest', lambda u, q: (1.0 + (u - .5) * 1.6 + .6 * q, 1.0 + 6.5 * q, 14.2 - 2.2 * q + .5 * math.sin(q * 6)), 10, 16, sway(1.2, .3, .3), cutout=tatter(2, .25, 1))
	f.add(bone, 'head', [ball((0, -.3, z + 1.5), (1.15, 1.3, 1.4)), tube([(0, -1.0, z + 1.3), (0, -2.6, z + 1.0), (0, -4.0, z + .1), (0, -4.6, z - .9)], [.85, .62, .36, .05], ((1, 0, 0), .85)), ball((.6, -1.4, z + 1.8), (.42, .4, .42)).cut(), ball((-.6, -1.4, z + 1.8), (.42, .4, .42)).cut()], .3, .12)
	f.add(brass, 'head', [ring((s * .62, -1.38, z + 1.8), (s * .35, -1, .1), .44, .14) for s in (1, -1)] + [ring((0, -2.5, z + 1.0), (0, -1, -.25), .6, .12)], 0, .08)
	eyes(f, glow, z + 1.8, -1.3, .6, (.4, .3, .4))
	f.add(black, 'head', [cyl((0, .35, z + 2.35), (0, .45, z + 2.7), 2.8, 2.6, .1), cyl((0, .1, z + 2.5), (0, .4, z + 5.0), 1.5, 1.15, .15), tube([(0, .5, z - .4), (0, .5, z + 1.6)], [1.1, 1.35])], .1, .16)
	f.add(scarf, 'head', [ring((0, .1, z + 2.95), (0, .1, 1), 1.45, .3)], 0, .12)
	f.zoom(['head'], (0, 0, z), 1.25)
	# Räucherfass an der Kette (eigener Knochen), Besen links
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * .8
	f.bone('censer', 'handR', h, h + V(0, 0, -4))
	f.add(brass, 'censer', [ring(h + V(0, 0, -.5 - .62 * i), (i % 2, 1 - i % 2, 0), .34, .13) for i in range(5)], 0, .09)
	c = h + V(0, 0, -4.6)
	f.add(brass, 'censer', [ball(c, (1.25, 1.25, .95)), cyl(c + V(0, 0, .5), c + V(0, 0, 1.6), 1.1, .2, .1, 6), cyl(c + V(0, 0, -1.3), c + V(0, 0, -.8), .8, .5)] + [ball(c + V(math.sin(a) * 1.2, math.cos(a) * 1.2, .15), (.36, .36, .45)).cut() for a in np.arange(6) * TAU / 6], .1, .12)
	f.add(glow, 'censer', [ball(c + V(0, 0, .1), (1.0, 1.0, .65))] , 0, .13)
	f.add(glow, 'censer', [tube([c + V(x, y, .8), c + V(x * 2.4, y * 2.2 + .4, 2.2), c + V(x * 1.6, y * 2.4 + 1.2, 3.8)], [.42, .4, .05]) for x, y in ((.5, .2), (-.5, .3), (0, .7))], .1, .13, flames)
	st = dict(spine=V(6, 0, 0), chest=V(8, 0, 8), head=V(-36, 0, -8), hl=V(-1.4, -2.6, 3.4), hr=V(-1.6, -3.4, 4.6), rr=V(0, 0, 0), el=V(1, .3, -.5), er=V(-1, .3, -.5))
	up = dict(chest=V(-8, 0, -30), spine=V(-8, 0, 0), head=V(2, 0, 28), hr=V(-2.2, 1.6, 5.0), rr=V(0, 0, 0), b_censer=V(-70, 40, 0), hl=V(1.0, 0, 1.0))
	sp = dict(spine=V(6, 0, 0), chest=V(6, 0, 30), head=V(-12, 0, -30), hr=V(2.4, -2.2, 4.4), b_censer=V(80, -30, 0), hl=V(2.4, 1.6, -.6), vel=V(0, 1.4, 0))
	s2 = dict(sp, b_censer=V(70, 60, 0), chest=V(6, 0, -10), head=V(-12, 0, 10))
	b = Biped(f, st, dict(spiral=[(-1, {}), (-.4, up), (-.06, up), (.06, sp), (.4, s2), (.75, sp), (1.1, s2), (1.45, sp), (1.75, {})]), dict(stride=1.2, lift=.4, bob=.25, sway=.3, twist=6, arms=.4, lean=5), aim=('R',))
	base = b.walk
	b.walk = lambda t: dict(base(t), b_censer=V(16 * math.sin(TAU * t), 10 * math.cos(TAU * t), 0))
	idle = b.idle
	b.idle = lambda t, p=None: dict(idle(t, p), b_censer=V(8 * math.sin(TAU * t), 5 * math.cos(TAU * t), 0))
	return b, P


def werwolf():
	"""Werwolf: Müllersknecht unter dem Februarmond, silbergraues Fell, zerrissene Hose, Ketten vom letzten Keller."""
	f = Figure(6.9)
	f.height = 18
	P = Palette(rim='90b8ff', dissolve='d0e0ff')
	fur = P.mat('fur', '0e1226 2c3656 566488 8e9eb8 c8d4dc ffffff', .6, .5, 1.8)
	mane = P.mat('mane', '080a18 1a2038 343e60 5a6a8c 90a0b8 d0dce4', .6, .5, 1.6)
	cloth = P.mat('cloth', '180a10 401c1c 743828 a86038 d8945c ffd0a0', .5, .5, 1.4)
	bone = P.mat('bone', BONE, .3, .7)
	dark = P.mat('dark', DARK, .5, .6)
	iron = P.mat('iron', IRON, .3, .6, .6, 1.2)
	eye = P.mat('eye', 'f0a000 ffd020 fff080 ffffff ffffff ffffff', 0, 1, .3, 0, 1.0)
	j = humanoid(f, hip=7.4, waist=9.0, neck=13.0, sw=3.0, arm=(4.0, 4.1), hand=1.7, leg=1.3, head=2.4)
	f.add(fur, ['hips', 'spine', 'chest'], [tube([(0, 0, 7.6), (0, 0, 9.2), (0, .1, 11.6)], [1.45, 1.45, 2.4]), tube([(-2.7, .1, 12.0), (2.7, .1, 12.0)], 1.45), ball((1.05, -1.7, 11.5), (1.15, .75, .95)), ball((-1.05, -1.7, 11.5), (1.15, .75, .95))], .6, .19)
	r = np.random.default_rng(7)
	tufts = []
	for k in range(4):
		for i in range(9):
			a = (i / 8 - .5) * 4.4
			p = V(math.sin(a) * (1.7 + .25 * k), math.cos(a) * 1.4 + .3, 13.8 - .95 * k)
			tufts.append(spike(p, p + V(math.sin(a) * 1.7, math.cos(a) * 1.7 + .3, -.6 - .3 * k), .75, (0, 0, .3), n=4))
	f.add(mane, 'chest', tufts, .1, .17)
	f.add(mane, 'chest', [spike((x, -1.7, 12.9 - abs(x) * .3), (x * .8, -2.5, 10.6 + abs(x) * .7), .6) for x in (-1.2, -.6, 0, .6, 1.2)], .1, .15)
	f.cloth(cloth, 'hips', skirt(0, 8.4, 4.6, 1.55, 2.3, 6, .12), 44, 9, sway(.25), closed=True, cutout=tatter(8, .5, 4), inner=dark)
	for n in 'LR':
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(cloth, 'thigh' + n, [tube([g, k + (g - k) * .1], [1.45, 1.1])], .2, .18)
		f.add(fur, ['shin' + n], [tube([k, m], [1.0, .62])] + [spike(k + V(0, .4, .2), k + V(0, 1.8, -.6), .5)], .2, .16)
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		s = 1 if n == 'L' else -1
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, b, b + (c - b) * .4, c], [1.35, .95, 1.1, .75])], .3, .19)
		f.add(mane, 'farm' + n, [spike(b + (c - b) * q + V(0, .5, 0), b + (c - b) * q + V(s * .4, 2.2, -.9), .55) for q in (0, .3, .6)], .05, .14)
		f.add(iron, 'farm' + n, [cyl(b + (c - b) * .78, b + (c - b) * .98, 1.0, 1.0, .1)] + [ring(c + V(s * .3, .8, -.4 - .6 * i), (i % 2, 1 - i % 2, 0), .34, .13) for i in range(4)], 0, .1)
		claw_hand(f, fur, bone, n, 1.4, long=1.5)
	feet(f, fur, bone, .75, 3, .9)
	f.add(mane, 'hips', [tube([(0, 1.4, 8.0), (0, 3.4, 7.4), (0, 5.2, 5.8), (0, 6.2, 4.0)], [.6, .95, .85, .1])] + [spike((x, 3.8, 7.0), (x * 2, 6.6, 5.6), .5) for x in (-.5, .5)], .2, .17)
	z = 12.6
	f.add(fur, 'head', [ball((0, -.5, z + 1.7), (1.5, 1.5, 1.4)), tube([(0, -1.4, z + 1.4), (0, -3.6, z + .9)], [1.0, .62]), tube([(-.9, -1.5, z + 2.3), (.9, -1.5, z + 2.3)], .42), tube([(0, .3, z - .4), (0, 0, z + .8)], 1.4), ball((.75, -1.9, z + 1.9), (.42, .45, .3)).cut(), ball((-.75, -1.9, z + 1.9), (.42, .45, .3)).cut()] + [spike((s * 1.3, -.5, z + .9), (s * 2.4, .3, z - .5), .6) for s in (1, -1)], .35, .13)
	f.add(mane, 'head', [tube([(s * .95, -.1, z + 2.6), (s * 1.7, .2, z + 4.0), (s * 1.9, .5, z + 5.3)], [.7, .55, .05], ((0, 1, 0), .5)) for s in (1, -1)] + [spike((x, .3, z + 2.8), (x * 1.6, 2.4, z + 3.6 - abs(x)), .6) for x in (-.7, 0, .7)], .1, .14)
	f.add(dark, 'head', [ball((0, -4.1, z + 1.2), (.46, .4, .34))], 0, .1)
	f.add(bone, 'head', [spike((s * x, -y, z + .55), (s * x, -y - .05, z + .55 - l), .19) for s in (1, -1) for x, y, l in ((.4, 3.6, 1.0), (.55, 2.8, .5), (.65, 2.1, .5))], 0, .08)
	f.add(fur, 'jaw', [tube([(0, -.9, z + .35), (0, -3.2, z - .05)], [.85, .5], ((0, 0, 1), .7))], .1, .13)
	f.add(bone, 'jaw', [spike((s * x, -y, z + .1), (s * x, -y - .05, z + .1 + l), .17) for s in (1, -1) for x, y, l in ((.35, 3.3, .85), (.5, 2.5, .5))], 0, .08)
	eyes(f, eye, z + 1.9, -1.72, .75, (.32, .28, .22))
	f.zoom(['head', 'jaw'], (0, 0, z), 1.15)
	st = dict(hip=V(0, .5, -1.0), hipr=V(10, 0, 0), spine=V(18, 0, 4), chest=V(10, 0, 8), head=V(-32, 0, -10), hl=V(-.1, -3.4, 1.4), hr=V(.2, -2.4, .4), fl=V(.4, -1.3, 0), fr=V(-.4, 1.4, 0), el=V(1, .1, .4), er=V(-1, .1, .4))
	return Biped(f, st, dict(claws=combo(), leap=LEAP), dict(stride=2.6, lift=1.4, bob=.6, sway=.4, twist=11, arms=1.6, lean=5)), P
