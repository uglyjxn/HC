"""Sechs Wassergegner der Siele, dazu Hakenmann und Wassermann."""

from forge import *
from rig import *
from models_old import BONE, GOLD, IRON, claw_hand
from models_new import DARK, LEAP, WOOD, arms, boots, combo, eyes, feet, legs

NASS = '0a5c70 16a0a4 3cd8c4 98f8dc e8fff4 ffffff'
TANG = '04201c 0a4034 187048 44a850 a0e060 ecffa0'
PORZ = '2a1c2c 6a5054 a88a74 dcc298 f8e8c0 ffffff'


def ertrunkener():
	"""Ertrunkener: aufgedunsener Matrose mit Seepocken, der Bauch voller Kanalwasser, am Bein noch der Ankerstein."""
	f = Figure(6.5)
	f.height = 16
	P = Palette(rim='58f0d0', dissolve='a0ffe0')
	skin = P.mat('skin', '241c40 54507c 8c90b0 c0c8cc e8f0dc ffffff', 0.35, 0.7, 1.0, 0.6)
	shirt = P.mat('shirt', '1c1c34 545c7c a0a8b8 dce0dc ffffff ffffff', 0.35, 0.5, 1.0)
	navy = P.mat('navy', '060a28 101c54 203c8c 3c68c0 80a4e8 d0e4ff', 0.4, 0.5, 1.0)
	red = P.mat('red', '2a0418 700a28 b81838 ec3c48 ff8478 ffd0c0', 0.3, 0.5, 0.7)
	weed = P.mat('weed', TANG, 0.5, 0.7, 1.4, 0.4)
	shell = P.mat('shell', BONE, 0.3, 0.6)
	rope = P.mat('rope', '2a1c14 5c4028 946c40 c89c60 ecd098 fff4d0', 0.3, 0.6, 1.4)
	dark = P.mat('dark', DARK, 0.5, 0.6)
	water = P.mat('water', NASS, 0.4, 0.7, 1.3, 1.4, 0.45)
	eye = P.mat('eye', '20c8a0 60ffd8 b8fff0 ffffff ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	j = humanoid(f, hip=6.4, waist=7.8, neck=11.8, sw=2.7, arm=(3.9, 3.9), hand=1.8, leg=1.4, head=2.4)
	f.add(shirt, ['hips', 'spine', 'chest'], [ball((0, -0.7, 8.4), (2.7, 2.5, 2.4)), tube([(-2.4, 0.1, 10.9), (2.4, 0.1, 10.9)], 1.45), ball((0, 0.3, 10.2), (2.4, 1.9, 1.7))], 0.8, 0.19)
	f.add(navy, ['hips', 'spine', 'chest'], [ring((0, -0.65 + 0.2 * i, 7.5 + i * 1.05), (0, 0, 1), 2.72 - 0.10 * i * i * 0.4, 0.2, 1.4) for i in range(4)], 0, 0.13)
	f.add(skin, 'spine', [ball((0.2, -2.7, 7.3), (1.15, 0.7, 0.85))], 0, 0.13)
	f.add(navy, ['chest'], [tube([(-2.3, 0.8, 11.9), (-1.3, -1.5, 11.6), (0, -2.2, 10.4), (1.3, -1.5, 11.6), (2.3, 0.8, 11.9)], 0.55), box((0, 1.9, 10.9), (1.9, 0.3, 1.2), bevel=0.15)], 0.1, 0.14)
	f.add(red, 'chest', [ball((0, -2.45, 10.2), 0.5), spike((0, -2.4, 10.1), (0.7, -2.7, 8.2), 0.5), spike((0, -2.4, 10.1), (-0.6, -2.7, 8.5), 0.45)], 0.1, 0.11)
	arms(f, skin, (1.25, 1.0, 0.95))
	legs(f, navy, (1.45, 1.2, 1.0))
	feet(f, skin, shell, 0.75, 3, 0.5)
	f.cloth(navy, 'hips', skirt(0, 7.2, 2.6, 2.0, 2.4, 5, 0.1), 40, 8, sway(0.2), closed=True, cutout=tatter(7, 0.5, 6), inner=dark)
	for n in 'LR':
		claw_hand(f, skin, shell, n, 1.45, long=0.7)
	f.add(shell, ['uarmL', 'chest'], [ball((2.9 + 0.5 * a, -0.7 + 0.5 * b, 11.7 - 0.4 * c), r) for a, b, c, r in ((0, 0, 0, 0.55), (1, 0.6, 1, 0.4), (0.2, 1.5, 0.3, 0.45), (-1.2, -0.7, 0.6, 0.35), (1.1, -0.6, 2.2, 0.35))], 0, 0.1)
	for x in (-2.0, 1.5):
		f.add(weed, 'chest', [tube([(x, -1.0, 12), (x * 1.1, -2.4, 10.3), (x * 1.15, -2.9, 8.2), (x * 1.1, -2.8, 6.2)], [0.4, 0.5, 0.4, 0.05])], 0, 0.11)
	c = j['shinR'][1]
	f.add(rope, 'shinR', [ring(c + V(0, 0, 0.5), (0, 0.1, 1), 1.05, 0.28)], 0, 0.1)
	z = 11.6
	f.add(skin, 'head', [ball((0, -0.3, z + 1.6), (1.7, 1.6, 1.75)), ball((0, -1.1, z + 0.75), (1.45, 1.05, 0.95)), ball((0.7, -1.6, z + 1.85), (0.5, 0.45, 0.48)).cut(), ball((-0.7, -1.6, z + 1.85), (0.5, 0.45, 0.48)).cut()], 0.35, 0.12)
	f.add(dark, 'head', [ball((0, -1.75, z + 0.6), (0.75, 0.5, 0.62)), ball((0.7, -1.2, z + 1.85), (0.5, 0.4, 0.45)), ball((-0.7, -1.2, z + 1.85), (0.5, 0.4, 0.45))], 0, 0.1)
	eyes(f, eye, z + 1.85, -1.55, 0.7, (0.3, 0.2, 0.28))
	f.add(water, 'head', [tube([(0.1, -2.1, z + 0.5), (0.15, -2.45, z - 0.5), (0.1, -2.4, z - 1.9)], [0.3, 0.32, 0.1])], 0, 0.09)
	f.add(navy, 'head', [cyl((0, 0.55, z + 2.55), (0, 0.75, z + 3.05), 1.55, 1.55, 0.1), cyl((-0.1, 0.75, z + 2.95), (-0.25, 1.1, z + 3.7), 1.6, 1.9, 0.25)], 0.1, 0.13)
	f.add(shirt, 'head', [ring((0, 0.6, z + 2.7), (0, 0.3, 1), 1.54, 0.2)], 0, 0.09)
	f.add(red, 'head', [ball((-0.25, 1.15, z + 3.9), 0.42)], 0, 0.1)
	f.add(weed, 'head', [tube([(x, -0.9 + abs(x) * 0.4, z + 2.6), (x * 1.35, -1.5 + abs(x) * 0.5, z + 1.3), (x * 1.45, -1.2 + abs(x) * 0.4, z - 0.8 - 0.4 * (i % 2))], [0.32, 0.4, 0.05]) for i, x in enumerate((-1.7, -1.35, 1.35, 1.7))], 0, 0.1)
	f.zoom(['head'], (0, 0, z), 1.18)
	st = dict(hip=V(0, 0.2, -0.4), spine=V(8, 0, -4), chest=V(8, 0, -6), head=V(-12, -12, 8), hl=V(0.6, -3.6, 2.8), hr=V(-0.3, -2.6, 0.6), fl=V(0.3, -0.8, 0), fr=V(-0.3, 0.9, 0))
	return Biped(f, st, dict(claws=combo()), dict(stride=1.6, lift=0.8, sway=0.7, bob=0.3)), P


def unke():
	"""Rotbauchunke, groß wie ein Fass: glutroter Bauch, Warzen, Goldaugen. Ihr Ruf klingt wie eine Glocke unter Wasser."""
	f = Figure(7.0)
	f.height = 12
	P = Palette(rim='58f0d0', dissolve='ffb070')
	back = P.mat('back', '060a16 101e22 1c3a30 34603c 689048 c0d880', 0.6, 0.6, 1.5, 0.8)
	belly = P.mat('belly', '4c0818 a01c14 e84c14 ff8828 ffc460 fff4b0', 0.6, 1.0, 1.3, 0.7)
	spot = P.mat('spot', '04060c 0a1018 141c24 22303a 3c5054 7c9484', 0.4, 0.6, 1.0, 0.8)
	gold = P.mat('gold', 'a06000 f0a010 ffd840 fff490 ffffff ffffff', 0.1, 1, 0.4, 0.8, 0.9)
	dark = P.mat('dark', DARK, 0.4, 0.6)
	j = humanoid(f, hip=3.9, waist=5.0, neck=7.6, sw=2.9, arm=(3.2, 3.1), hand=1.5, leg=2.3, head=2.2)
	f.add(back, ['hips', 'spine', 'chest'], [ball((0, 0.7, 5.2), (3.5, 3.0, 3.1)), ball((0, -0.2, 7.4), (2.9, 2.2, 1.7))], 0.9, 0.2)
	f.add(belly, ['hips', 'spine', 'chest'], [ball((0, -1.0, 4.9), (2.85, 2.2, 2.8)), ball((0, -1.6, 7.1), (2.3, 1.4, 1.25))], 0.7, 0.18)
	r = np.random.default_rng(4)
	f.add(spot, ['hips', 'spine'], [ball((x, -2.95 + 0.16 * x * x, z), (a, 0.3, b)) for x, z, a, b in ((-1.3, 5.9, 0.6, 0.4), (0.7, 6.2, 0.45, 0.35), (1.5, 4.7, 0.4, 0.6), (-0.3, 4.4, 0.65, 0.35), (-1.7, 3.8, 0.35, 0.5), (0.6, 3.2, 0.5, 0.3))], 0, 0.11)
	f.add(belly, ['hips', 'spine'], [ball((math.sin(a) * 3.1, 0.9 + math.cos(a) * 2.6, z), (0.5, 0.5, 0.4)) for a, z in ((1.3, 6.2), (1.7, 4.6), (-1.4, 5.8), (-1.8, 4.2), (0.6, 6.9), (-0.5, 7.0), (0.1, 5.2), (2.4, 5.6), (-2.4, 5.4))], 0, 0.12)
	f.add(back, ['hips', 'spine', 'chest'], [ball((math.sin(a) * 3.0 * c, 0.9 + math.cos(a) * 2.7 * c, 5.4 + 2.7 * math.sqrt(max(0, 1 - c * c))), r.uniform(0.35, 0.7)) for a, c in zip(r.uniform(-2.2, 2.2, 20), r.uniform(0.3, 1.0, 20))], 0, 0.12)
	for n, s in (('L', 1), ('R', -1)):
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(back, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.7, 1.35, 0.7])], 0.3, 0.17)
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(back, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.25, 0.95, 0.65])], 0.3, 0.16)
		q = j['foot' + n][0]
		f.add(belly, 'foot' + n, [tube([q + V(0, 0.2, 0), q + V(x * 1.5, -2.8 + abs(x) * 0.5, -0.55)], [0.5, 0.32]) for x in (-1, -0.33, 0.33, 1)] + [ball(q + V(0, -1.3, -0.5), (1.3, 1.2, 0.18))] + [ball(q + V(x * 1.5, -2.8 + abs(x) * 0.5, -0.5), 0.42) for x in (-1, -0.33, 0.33, 1)], 0.12, 0.12)
		h, t = j['hand' + n]
		d = unit(t - h)
		f.add(belly, 'hand' + n, [tube([h, h + d * 1.0 + V(x * 1.0, -0.5, 0)], [0.45, 0.3]) for x in (-1, 0, 1)] + [ball(h + d * 1.1 + V(x * 1.05, -0.55, 0), 0.42) for x in (-1, 0, 1)], 0.1, 0.11)
	z = 7.4
	f.add(back, 'head', [ball((0, -0.7, z + 1.7), (2.8, 2.2, 1.35)), ball((1.6, -0.8, z + 2.8), (1.05, 1.0, 0.95)), ball((-1.6, -0.8, z + 2.8), (1.05, 1.0, 0.95))], 0.45, 0.14)
	f.add(belly, 'jaw', [ball((0, -0.95, z + 0.55), (2.65, 2.0, 0.95)), ball((0, -1.5, z - 0.3), (1.7, 1.4, 1.1))], 0.4, 0.14)
	f.add(dark, 'head', [tube([(math.sin(a) * 2.72, -0.85 - math.cos(a) * 2.05, z + 1.0 + 0.25 * abs(math.sin(a))) for a in np.linspace(-1.35, 1.35, 11)], 0.17)], 0, 0.08)
	f.add(gold, 'head', [ball((s * 1.72, -1.45, z + 2.95), (0.75, 0.5, 0.68)) for s in (1, -1)], 0, 0.09)
	f.add(dark, 'head', [ball((s * 1.75, -1.9, z + 2.95), (0.2, 0.16, 0.6)) for s in (1, -1)] + [ball((s * 0.4, -2.85, z + 1.75), 0.13) for s in (1, -1)], 0, 0.06)
	f.add(back, 'head', [ball((x, y, z + 2.75), 0.32) for x, y in ((-0.4, -0.8), (0.5, -0.3), (0, 0.6), (1.2, 0.7), (-1.2, 0.8))], 0, 0.1)
	f.zoom(['head', 'jaw'], (0, 0, z), 1.05)
	st = dict(hip=V(0, 0.3, -0.5), hipr=V(6, 0, 0), spine=V(4, 0, 0), chest=V(4, 0, 0), head=V(-10, 0, 0), hl=V(-0.4, -3.0, -1.2), hr=V(0.4, -3.0, -1.2), fl=V(1.2, -0.4, 0), fr=V(-1.2, -0.4, 0), fpl=V(0, 0, 24), fpr=V(0, 0, -24), kl=V(1, -0.6, 0), kr=V(-1, -0.6, 0), el=V(1, 0.3, 0.4), er=V(-1, 0.3, 0.4))
	call = dict(hip=V(0, 0.6, 0.3), spine=V(-12, 0, 0), chest=V(-12, 0, 0), head=V(-16, 0, 0), jaw=V(6, 0, 0), hl=V(2.4, 0.6, 1.6), hr=V(-2.4, 0.6, 1.6))
	boom = dict(hip=V(0, -0.8, -0.4), spine=V(8, 0, 0), chest=V(8, 0, 0), head=V(-24, 0, 0), jaw=V(46, 0, 0), hl=V(1.6, -1.4, -0.6), hr=V(-1.6, -1.4, -0.6))
	atk = dict(leap=LEAP, croak=[(-1, {}), (-0.5, call), (-0.12, call), (0, boom), (0.45, boom), (0.9, {})])
	return Biped(f, st, atk, dict(stride=1.3, lift=1.4, bob=0.9, sway=0.3)), P


def tatzelwurm():
	"""Tatzelwurm: Lurch mit Katzengesicht, schwarz-gelb gefleckt, Außenkiemen, vorn zwei Pranken. Gleitet durch die Rinne."""
	f = Figure(6.8)
	f.height = 11
	P = Palette(rim='58f0d0', dissolve='fff080')
	skin = P.mat('skin', '06060e 10101e 1e2034 343a58 606c90 b4c4d8', 0.35, 0.8, 0.9, 1.2)
	yel = P.mat('yel', '5c2c04 b06408 f4ac10 ffdc38 fff48c fffff0', 0.2, 0.7, 0.7, 1.0)
	gill = P.mat('gill', '40042c 901444 e42c5c ff6c84 ffb0b4 fff0e8', 0.3, 0.6, 0.8, 0.6)
	bone = P.mat('bone', BONE, 0.3, 0.7)
	eye = P.mat('eye', '20c890 60ffc0 b0ffe0 ffffff ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	dark = P.mat('dark', DARK, 0.4, 0.6)
	j = quadruped(f, rear=V(0, 3.0, 2.7), front=V(0, -2.6, 4.4), neck=V(0, -4.0, 6.2), head=V(0, -5.0, 7.8), nose=2.6, hw=1.6, fw=1.9, paw=0.8, tail=[V(0, 4.4, 2.6), V(0.4, 7.0, 2.2), V(1.6, 9.4, 2.0), V(3.4, 11.2, 2.2), V(5.2, 12.0, 3.2)])
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	bones = ['hips'] + [f'tail{i}' for i in range(f.tail)]
	f.add(skin, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 4.2, 2.6), (0, 1.4, 3.1), (0, -1.8, 4.2), (0, -3.4, 5.6), (0, -4.6, 7.2)], [1.9, 2.25, 2.15, 1.75, 1.5])], 0.6, 0.18)
	f.add(skin, bones, [tube([(0, 3.6, 2.6), T[0][0], T[1][0], T[2][0], T[3][0], T[3][1]], [1.9, 1.75, 1.4, 1.0, 0.65, 0.12])], 0.3, 0.18)
	f.add(yel, ['hips', 'spine', 'chest'], [ball((x, y, z), (a, b, c)) for x, y, z, a, b, c in ((1.1, -0.8, 5.4, 0.7, 0.9, 0.45), (-1.2, 0.6, 4.8, 0.75, 1.0, 0.5), (1.3, 2.0, 4.3, 0.7, 0.8, 0.5), (-0.9, 3.4, 3.9, 0.6, 0.8, 0.45), (0, -2.4, 6.3, 0.55, 0.7, 0.4), (-1.7, -1.8, 5.2, 0.45, 0.7, 0.5))], 0, 0.12)
	f.add(yel, bones, [ball(T[i][0] + V(o, 0.4, w), (0.6, 0.8, 0.4)) for i, o, w in ((0, 0.7, 1.3), (1, -0.5, 1.0), (2, 0.4, 0.75), (3, 0, 0.45))], 0, 0.11)
	f.add(gill, bones, [spike(T[i][0] + (T[i][1] - T[i][0]) * u + V(0, 0, 0.6), T[i][0] + (T[i][1] - T[i][0]) * (u + 0.5) + V(0, 0, 2.1 - 0.3 * i), 0.75, flat=((1, 0, 0), 0.3)) for i in range(4) for u in (0, 0.5)], 0.15, 0.12)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(skin, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.35, 1.15, 1.05])], 0.3, 0.17)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(skin, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.2, 0.85, 0.55])], 0.3, 0.16)
		f.add(yel, 'farm' + n, [ball((b + c) / 2 + V(s * 0.75, -0.3, 0), (0.5, 0.5, 0.65))], 0, 0.11)
		e = V(c[0], c[1] - 0.6, 0.75)
		f.add(skin, 'hand' + n, [ball(e, (1.35, 1.4, 0.85))] + [ball(e + V(x, -1.15, -0.1), (0.5, 0.65, 0.5)) for x in (-0.8, 0, 0.8)], 0.2, 0.13)
		f.add(bone, 'hand' + n, [spike(e + V(x, -1.5, 0.1), e + V(x * 1.2, -2.7, -0.5), 0.3) for x in (-0.8, 0, 0.8)], 0, 0.09)
		e = V(m[0], m[1] - 0.3, 0.4)
		f.add(skin, 'foot' + n, [tube([m, e], [0.62, 0.6])], 0, 0.12)
		f.add(yel, 'foot' + n, [tube([e, e + V(x, -1.5, -0.1)], [0.4, 0.28]) for x in (-0.7, 0, 0.7)], 0.1, 0.12)
	h = j['head'][0]
	f.add(skin, 'head', [ball(h + V(0, -0.6, 0.3), (2.0, 1.8, 1.45)), ball(h + V(0, -2.0, -0.2), (1.35, 1.1, 0.85))] + [spike(h + V(s * 1.0, -0.3, 1.2), h + V(s * 1.7, 0.1, 3.0), 0.75, flat=((0, 1, 0), 0.5)) for s in (1, -1)], 0.4, 0.13)
	f.add(yel, 'head', [ball(h + V(0, -0.7, 1.6), (0.55, 0.9, 0.35)), ball(h + V(1.2, -1.4, -0.35), (0.5, 0.5, 0.4)), ball(h + V(-1.2, -1.4, -0.35), (0.5, 0.5, 0.4))], 0, 0.1)
	f.add(skin, 'jaw', [ball(h + V(0, -1.5, -1.0), (1.4, 1.5, 0.5))], 0, 0.12)
	f.add(gill, 'head', [ball(h + V(0, -3.05, 0.1), (0.3, 0.2, 0.22))], 0, 0.07)
	f.add(bone, 'head', [spike(h + V(s * 0.65, -2.6, -0.7), h + V(s * 0.7, -2.7, -1.8), 0.22) for s in (1, -1)], 0, 0.07)
	f.add(eye, 'head', [ball(h + V(s * 1.0, -1.95, 0.55), (0.48, 0.35, 0.4)) for s in (1, -1)], 0, 0.08)
	f.add(dark, 'head', [ball(h + V(s * 1.02, -2.27, 0.55), (0.1, 0.1, 0.34)) for s in (1, -1)], 0, 0.05)
	for s in (1, -1):
		for i in range(3):
			q = h + V(s * 1.6, 0.4, 0.5 - 0.6 * i)
			e = q + V(s * (2.9 - 0.3 * i), 1.3, 1.7 - 1.4 * i)
			f.add(
				gill,
				'head',
				[tube([q, (q + e) / 2 + V(0, 0, 0.3), e], [0.36, 0.28, 0.08])] + [spike(q + (e - q) * u + V(0, 0, 0.2), q + (e - q) * u + V(s * 0.35, 0.3, 1.25 * (1 - 0.4 * u)), 0.24) for u in (0.3, 0.5, 0.7, 0.9)] + [spike(q + (e - q) * u, q + (e - q) * u + V(s * 0.35, 0.3, -1.0), 0.2) for u in (0.4, 0.7)],
				0.05,
				0.1,
			)
	f.zoom(['head', 'jaw'], h, 1.25)
	st = dict(neck=V(-4, 0, 0), head=V(2, 0, -6), hl=V(1.0, -1.0, 0), hr=V(-1.0, 0.2, 0), fl=V(0.9, 0, 0), fr=V(-0.9, 0, 0))
	low = dict(hip=V(0, 1.4, -0.7), chest=V(8, 0, 0), neck=V(12, 0, 0), head=V(-16, 0, 0), jaw=V(12, 0, 0), tail=V(8, 0, 14), hl=V(0, 1.0, 0), hr=V(0, 0.4, 0))
	glide = dict(hip=V(0, -1.6, -0.6), chest=V(12, 0, 0), neck=V(16, 0, 0), head=V(-22, 0, 0), jaw=V(26, 0, 0), hl=V(0.6, -2.4, 0.4), hr=V(-0.6, -2.4, 0.4), hpl=V(-20, 0, 0), hpr=V(-20, 0, 0), fl=V(0.4, 2.4, 0.4), fr=V(-0.4, 2.4, 0.4), fpl=V(50, 0, 0), fpr=V(50, 0, 0), tail=V(-4, 0, -10), vel=V(0, 2, 0))
	rear = dict(hip=V(0, 1.2, 0.2), hipr=V(-18, 0, 0), chest=V(-14, 0, -6), neck=V(-14, 0, 0), head=V(20, 0, 0), jaw=V(34, 0, 0), hl=V(0.4, -0.6, 4.6), hr=V(-0.4, 0.2, 3.4), tail=V(10, 0, -12))
	snap = dict(hip=V(0, -2.0, -0.5), chest=V(14, 0, 4), neck=V(18, 0, 0), head=V(-16, 0, 0), jaw=V(0, 0, 0), hl=V(0, -2.8, 0), hr=V(0, -2.2, 0), tail=V(-8, 0, 16))
	swat = dict(hip=V(0, -1.6, -0.2), chest=V(6, 0, 16), neck=V(6, 0, 10), head=V(-4, 0, -10), jaw=V(24, 0, 0), hr=V(2.2, -4.0, 1.6), hl=V(0.6, 0.4, 0), tail=V(0, 0, -18))
	atk = dict(charge=[(-1, {}), (-0.4, low), (-0.06, low), (0.05, glide), (0.4, glide), (0.52, low), (0.78, {})], claws=combo(rear, snap, swat))
	return Quad(f, st, atk, dict(stride=1.6, lift=1.1, bob=0.2)), P


def nixe():
	"""Nixe: perlmuttfarbener Fischleib, korallenrotes Haar, Harpune aus einer Wirbelsäule. Ihr Lied zieht ans Wasser."""
	f = Figure(6.6)
	f.height = 18
	P = Palette(rim='ff9cd0', dissolve='ffc0e0')
	skin = P.mat('skin', '2c1c54 6850a0 a898d4 dcd0ec fff4f4 ffffff', 0.15, 0.8, 0.5, 0.5)
	tail = P.mat('tail', '1c0848 48189c 8c3cd0 d470e4 ffb0dc fff0e8', 0.8, 0.45, 1.0, 1.4)
	fin = P.mat('fin', '5c0c50 b42c84 f468a4 ffa8b8 ffe0d0 ffffff', 0.3, 0.5, 0.8, 0.8, 0.15)
	hair = P.mat('hair', '38041c 8c1024 dc3428 ff6c3c ffb070 fff0c0', 0.5, 0.5, 1.5, 0.6)
	pearl = P.mat('pearl', '685c8c b0a8c8 e4dcec ffffff ffffff ffffff', 0.1, 0.6, 0.4, 1.6, 0.15)
	bone = P.mat('bone', BONE, 0.3, 0.7)
	dark = P.mat('dark', DARK, 0.4, 0.6)
	eye = P.mat('eye', '20d0c0 70fff0 c8ffff ffffff ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	j = humanoid(f, hip=7.2, waist=8.8, neck=12.8, sw=1.75, arm=(3.4, 3.4), hand=1.4, head=2.3)
	wag = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) - v[:, 1] * 0.4) * 0.16 * np.clip(v[:, 1] + 0.5, 0, 9), 0 * v[:, 0], np.cos(TAU * float(p.get('t', 0)) - v[:, 1] * 0.3) * 0.06 * np.clip(v[:, 1], 0, 9)], 1)
	path = [(0, 0, 9.0), (0, -0.4, 6.6), (0.2, -0.5, 4.0), (0.6, 0.6, 1.9), (1.6, 3.2, 1.3), (2.4, 5.8, 2.2), (2.4, 7.4, 4.2)]
	f.add(tail, ['hips'], [tube(path, [1.45, 1.95, 1.8, 1.6, 1.25, 0.85, 0.5])], 0.4, 0.17, wag)
	f.add(fin, 'hips', [spike((2.4, 7.2, 4.0), (2.4 + s * 3.4, 8.6, 7.0), 1.0, (0, 0, 0.6), ((0, 1, -0.4), 0.3)) for s in (1, -1)] + [spike((2.4, 7.2, 4.0), (2.4 + s * 1.5, 8.8, 7.6), 0.8, (0, 0, 0.3), ((0, 1, -0.4), 0.3)) for s in (1, -1)], 0.1, 0.13, wag)
	f.add(fin, 'hips', [spike((s * 1.6, -0.3, 6.8), (s * 4.0, 0.7, 4.6), 1.0, (0, 0, 0.5), ((0, 1, 0.3), 0.25)) for s in (1, -1)], 0.1, 0.13)
	f.add(pearl, 'hips', [ball((math.sin(a) * 1.75, -0.25 - math.cos(a) * 1.65, 8.0 - 0.4 * math.cos(a)), 0.27) for a in np.linspace(-2.2, 2.2, 13)], 0, 0.08)
	f.add(skin, ['hips', 'spine', 'chest'], [tube([(0, -0.1, 8.4), (0, 0, 10.0), (0, 0, 11.6)], [1.35, 1.15, 1.55]), tube([(-1.45, 0, 11.8), (1.45, 0, 11.8)], 0.8)], 0.5, 0.15)
	f.add(tail, ['chest'], [ball((s * 0.75, -1.0, 11.1), (0.95, 0.85, 0.9)) for s in (1, -1)] + [tube([(-1.6, -0.2, 11.0), (0, -1.4, 10.5), (1.6, -0.2, 11.0)], 0.4)], 0.2, 0.13)
	f.add(pearl, 'chest', [ball((math.sin(a) * 1.1, -0.2 - math.cos(a) * 1.15, 12.2 - 0.5 * math.cos(a)), 0.24) for a in np.linspace(-1.7, 1.7, 9)], 0, 0.08)
	arms(f, skin, (0.72, 0.55, 0.45))
	for s, n in ((1, 'L'), (-1, 'R')):
		claw_hand(f, skin, fin, n, 0.9, long=1.1)
		a, b = j['farm' + n]
		f.add(fin, 'farm' + n, [spike(a + (b - a) * u, a + (b - a) * u + V(s * 0.6, 2.4, 0.9), 0.6, flat=((1, 0, 0), 0.3)) for u in (0.2, 0.5, 0.8)], 0.1, 0.11)
	z = 12.7
	f.add(skin, 'head', [tube([(0, 0, z - 0.9), (0, 0, z + 0.5)], 0.5), ball((0, -0.25, z + 1.6), (1.15, 1.2, 1.35)), ball((0, -0.85, z + 0.75), (0.65, 0.6, 0.5)), spike((0, -1.25, z + 1.65), (0, -1.75, z + 1.25), 0.25)], 0.25, 0.1)
	f.add(dark, 'head', [ball((s * 0.48, -1.12, z + 1.75), (0.4, 0.24, 0.27)) for s in (1, -1)], 0, 0.07)
	f.add(eye, 'head', [ball((s * 0.48, -1.3, z + 1.75), (0.26, 0.14, 0.2)) for s in (1, -1)], 0, 0.06)
	f.add(hair, 'head', [ball((0, -1.4, z + 0.85), (0.33, 0.16, 0.14))], 0, 0.05)
	f.add(fin, 'head', [spike((s * 1.05, 0.1, z + 1.7), (s * 2.9, 0.8, z + 2.5 - i * 1.1), 0.55, (0, 0, 0.2), ((0, 1, 0), 0.3)) for s in (1, -1) for i in range(3)], 0.1, 0.1)
	hw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * 0.6) * 0.35, np.cos(TAU * float(p.get('t', 0)) + v[:, 2] * 0.5) * 0.25, 0 * v[:, 0]], 1) * np.clip((z + 1 - v[:, 2:3]) / 4, 0, 1.2)
	f.add(
		hair,
		'head',
		[ball((0, 0.35, z + 2.1), (1.45, 1.35, 1.35)), ball((0, -1.6, z + 1.4), (0.95, 0.95, 1.3)).cut()]
		+ [
			tube([(math.sin(a) * 1.1, 0.2 + 0.5 * math.cos(a), z + 2.4), (math.sin(a) * 2.0, 0.9 + 1.0 * math.cos(a), z + 0.4), (math.sin(a) * 2.3, 1.2 + 1.1 * math.cos(a), z - 2.4), (math.sin(a) * (2.0 + 0.4 * (i % 2)), 1.6 + 1.1 * math.cos(a), z - 5.2 - 0.8 * (i % 2))], [0.65, 0.75, 0.6, 0.05])
			for i, a in enumerate(np.linspace(-1.7, 1.7, 8))
		],
		0.2,
		0.12,
		hw,
	)
	f.add(pearl, 'head', [ball((math.sin(a) * 1.35, -0.05 - math.cos(a) * 1.25, z + 2.75 + 0.25 * math.cos(a)), 0.28) for a in np.linspace(-1.4, 1.4, 8)], 0, 0.08)
	f.add(fin, 'head', [tube([(0.9, -0.7, z + 2.9), (1.3, -0.8, z + 4.0), (1.0, -0.7, z + 4.8)], [0.25, 0.2, 0.1]), tube([(1.2, -0.8, z + 3.8), (1.9, -0.8, z + 4.6)], [0.2, 0.08])], 0.05, 0.08)
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 0.9
	f.add(bone, 'handR', [ball(h + V(0, 0, q), (0.36, 0.36, 0.42)) for q in np.arange(-6, 8, 0.72)] + [spike(h + V(0, 0, q), h + V(s * 1.1 * (1 - abs(q) / 11), 0, q + 0.7), 0.17) for q in np.arange(-5.6, 7, 1.44) for s in (1, -1)], 0, 0.09)
	f.add(pearl, 'handR', [spike(h + V(0, 0, 7.6), h + V(0, 0, 11.4), 0.62, flat=((0, 1, 0), 0.45)), spike(h + V(0, 0, 9.0), h + V(1.3, 0, 7.8), 0.3), spike(h + V(0, 0, 9.0), h + V(-1.3, 0, 7.8), 0.3)], 0.05, 0.09)
	f.zoom(['head'], (0, 0, z), 1.25)
	st = dict(hipr=V(0, 0, 6), spine=V(-2, 0, -6), chest=V(-2, 0, -8), head=V(-2, 8, 6), hl=V(1.5, -1.6, 3.4), hr=V(-1.2, -1.8, 2.6), el=V(1, 0.4, -0.2), er=V(-1, 0.4, -0.2))
	draw = dict(spine=V(-8, 0, -10), chest=V(-8, 0, -24), head=V(6, 0, 30), hr=V(-1.2, 2.4, 3.2), rr=V(84, 0, 26), hl=V(-0.6, -2.4, 1.6))
	fling = dict(hip=V(0, -1.4, -0.3), spine=V(12, 0, 8), chest=V(12, 0, 20), head=V(-16, 0, -22), hr=V(1.8, -4.0, 1.8), rr=V(94, 0, -16), hl=V(1.0, 1.4, 0.4), vel=V(0, 2.4, 0))
	inhale = dict(spine=V(6, 0, 4), chest=V(6, 0, 6), head=V(16, 0, -4), hl=V(-1.8, -0.6, -0.6), hr=V(0.8, -0.4, -0.6))
	aria = dict(root=V(0, 0, 0.8), spine=V(-10, 0, 0), chest=V(-12, 0, 0), head=V(-18, 4, 8), jaw=V(20, 0, 0), hl=V(2.6, -1.2, 4.8), hr=V(-2.2, 0.4, 2.8), rr=V(0, -26, 0))
	sway_ = plus(aria, dict(head=V(0, -8, -16), hl=V(0.4, -0.6, 0.6), chest=V(0, 0, 8)))
	atk = dict(shot=[(-1, {}), (-0.45, draw), (-0.06, draw), (0.05, fling), (0.3, fling), (0.8, {})], song=[(-1, {}), (-0.5, inhale), (-0.2, inhale), (0, aria), (0.4, sway_), (0.8, aria), (1.2, sway_), (1.6, {})])
	return Biped(f, st, atk, dict(stride=0, lift=0, bob=0.3), float_=0.5, aim=('R',)), P


def wasserross():
	"""Wasserross: steigt aus der Rinne, Mähne und Schweif sind Gischt, die Flanken durchsichtig dunkel. Wer aufsitzt, kommt nicht mehr herunter."""
	f = Figure(7.4)
	f.height = 18
	P = Palette(rim='58f0d0', dissolve='c0fff0')
	hide = P.mat('hide', '02060e 061a2a 0c3448 14586c 34949c a8ecdc', 0.45, 0.6, 1.0, 1.2)
	foam = P.mat('foam', '2c8cb0 70d0dc b8f4ec f0fffc ffffff ffffff', 0.4, 0.6, 1.2, 0.8, 0.35)
	hoof = P.mat('hoof', IRON, 0.3, 0.6, 0.6, 1.4)
	bone = P.mat('bone', BONE, 0.3, 0.7)
	weed = P.mat('weed', TANG, 0.5, 0.7, 1.4, 0.4)
	eye = P.mat('eye', 'e81810 ff5028 ffa040 ffe890 ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	dark = P.mat('dark', DARK, 0.4, 0.6)
	gold = P.mat('gold', GOLD, 0.3, 0.6, 0.6, 1.4)
	j = quadruped(f, rear=V(0, 4.4, 8.6), front=V(0, -3.4, 9.0), neck=V(0, -5.0, 11.2), head=V(0, -6.8, 14.8), nose=3.6, hw=1.6, fw=1.7, paw=1.0, tail=[V(0, 6.2, 9.4), V(0, 8.0, 9.0), V(0, 9.4, 7.2), V(0, 10.2, 4.8)])
	f.add(hide, ['hips', 'spine', 'chest', 'neck'], [ball((0, 4.0, 8.7), (2.3, 2.5, 2.3)), tube([(0, 3.6, 8.6), (0, 0, 8.5), (0, -3.0, 9.0)], [2.2, 2.15, 2.4]), tube([(0, -3.2, 9.6), (0, -4.8, 11.6), (0, -6.4, 14.2)], [2.0, 1.45, 1.1])], 0.8, 0.2)
	w = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 1] * 0.7) * 0.3, 0 * v[:, 0], np.cos(TAU * float(p.get('t', 0)) + v[:, 1] * 0.6) * 0.25], 1)
	f.add(
		foam,
		['neck', 'chest'],
		[tube([(0, -6.4 + 0.55 * i, 15.6 - 0.85 * i), (s * 0.7 * (i % 2), -4.9 + 0.6 * i, 16.4 - 1.0 * i), (s * (1.0 + 0.4 * (i % 3)), -3.0 + 0.6 * i, 15.2 - 1.1 * i), (s * 1.2, -1.6 + 0.5 * i, 15.6 - 1.2 * i)], [0.75, 0.8, 0.5, 0.05]) for i, s in enumerate((1, -1, 1, -1, 1, -1, 1))],
		0.25,
		0.15,
		w,
	)
	T = [f.joints[f'tail{i}'] for i in range(3)]
	f.add(foam, ['tail0', 'tail1', 'tail2'], [tube([(x * 0.3, 5.8, 9.3), T[1][0] + V(x * 0.7, 0.4, 0.5), T[2][0] + V(x * 1.2, 0.6, 0), T[2][1] + V(x * 1.7, 0.8 + abs(x), -2.0 + abs(x))], [0.8, 0.9, 0.7, 0.05]) for x in (-1, 0, 1)], 0.25, 0.16, w)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(hide, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.35, 0.8, 0.55])], 0.3, 0.17)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(hide, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.75, 0.95, 0.55])], 0.3, 0.18)
		for bn, q in (('hand' + n, c), ('foot' + n, m)):
			f.add(hide, bn, [tube([q, (q[0], q[1] - 0.15, 1.0)], [0.56, 0.6])], 0, 0.12)
			f.add(hoof, bn, [cyl((q[0], q[1] - 0.35, 0), (q[0], q[1] - 0.1, 1.3), 0.95, 0.65, 0.12)], 0, 0.12)
			f.add(foam, bn, [spike((q[0] + math.sin(o) * 0.5, q[1] + math.cos(o) * 0.5, 1.9), (q[0] + math.sin(o) * 1.2, q[1] + math.cos(o) * 1.2 + 0.3, 0.5), 0.42) for o in np.arange(6) * TAU / 6], 0.15, 0.12)
		f.add(foam, 'spine', [spike((s * 2.0, 1.4 * i - 1.2, 9.2), (s * (3.3 + 0.2 * i), 1.4 * i + 1.0, 10.4), 0.65, flat=((0, 0, 1), 0.35)) for i in range(3)], 0.1, 0.12)
	f.add(weed, ['spine', 'chest'], [tube([(-2.2, -2.0, 9.4), (-1.0, -2.0, 11.3), (1.0, -2.0, 11.3), (2.2, -2.0, 9.4), (2.3, -1.7, 6.8)], [0.3, 0.4, 0.4, 0.35, 0.05]), tube([(2.0, 1.4, 9.8), (2.4, 1.6, 7.8), (2.2, 1.7, 5.8)], [0.35, 0.4, 0.05])], 0, 0.12)
	h = j['head'][0]
	f.add(
		hide,
		'head',
		[ball(h + V(0, -0.4, 0.1), (1.25, 1.5, 1.35)), tube([h + V(0, -1.0, -0.1), h + V(0, -2.9, -1.0), h + V(0, -3.9, -1.5)], [1.05, 0.8, 0.75]), ball(h + V(0.75, -1.15, 0.5), (0.4, 0.45, 0.35)).cut(), ball(h + V(-0.75, -1.15, 0.5), (0.4, 0.45, 0.35)).cut()]
		+ [spike(h + V(s * 0.75, 0.2, 1.0), h + V(s * 1.3, 0.4, 3.0), 0.55, flat=((0, 1, 0), 0.5)) for s in (1, -1)],
		0.35,
		0.13,
	)
	f.add(foam, 'head', [spike(h + V(s * 1.0, 0.1, 0.5 - 0.5 * i), h + V(s * (2.7 - 0.4 * i), 1.2, 1.7 - 1.1 * i), 0.5, flat=((0, 1, 0), 0.3)) for s in (1, -1) for i in range(3)], 0.1, 0.11)
	f.add(hide, 'jaw', [tube([h + V(0, -0.8, -1.1), h + V(0, -3.4, -2.3)], [0.75, 0.5])], 0, 0.12)
	f.add(bone, 'head', [spike(h + V(s * 0.5, -2.6 - 0.45 * i, -1.5 - 0.15 * i), h + V(s * 0.55, -2.7 - 0.45 * i, -2.7 - 0.15 * i), 0.24) for s in (1, -1) for i in range(4)], 0, 0.07)
	f.add(dark, 'head', [ball(h + V(s * 0.42, -4.45, -1.2), (0.2, 0.2, 0.22)) for s in (1, -1)], 0, 0.06)
	f.add(eye, 'head', [ball(h + V(s * 0.86, -1.15, 0.5), (0.5, 0.5, 0.42)) for s in (1, -1)], 0, 0.08)
	f.add(gold, 'head', [ring(h + V(0, -2.6, -0.9), (0, 1, 0.45), 1.05, 0.17)], 0, 0.09)
	f.add(foam, 'head', [tube([h + V(0, 0.2, 1.3), h + V(0.2, -1.3, 1.5), h + V(0.4, -2.3, 0.4)], [0.5, 0.45, 0.05])], 0, 0.11, w)
	f.zoom(['head', 'jaw'], h, 1.15)
	st = dict(neck=V(4, 0, 0), head=V(2, 0, 0), hl=V(0.1, -1.0, 0.6), hr=V(-0.1, 0.5, 0), fl=V(0.2, 0.4, 0), fr=V(-0.2, -0.5, 0))
	up = dict(hip=V(0, 1.6, 0.6), hipr=V(-30, 0, 0), chest=V(-8, 0, 0), neck=V(12, 0, 0), head=V(14, 0, 0), jaw=V(26, 0, 0), hl=V(0.2, -1.6, 7.4), hr=V(-0.2, -0.6, 6.0), hpl=V(50, 0, 0), hpr=V(60, 0, 0), tail=V(16, 0, 0), vel=V(0, 0.6, 0))
	stamp = dict(hip=V(0, -0.8, -1.2), hipr=V(8, 0, 0), chest=V(8, 0, 0), neck=V(18, 0, 0), head=V(-8, 0, 0), jaw=V(12, 0, 0), hl=V(0.4, -1.4, 0), hr=V(-0.4, -1.0, 0), tail=V(-14, 0, 0), vel=V(0, 1.4, 0))
	run = dict(hip=V(0, -1.6, 0.8), spine=V(-4, 0, 0), neck=V(20, 0, 0), head=V(-6, 0, 0), jaw=V(20, 0, 0), hl=V(0, -3.8, 2.2), hr=V(0, -3.0, 1.2), fl=V(0, 3.2, 1.6), fr=V(0, 2.4, 1.0), hpl=V(-20, 0, 0), fpl=V(60, 0, 0), fpr=V(50, 0, 0), tail=V(-22, 0, 0), vel=V(0, 3.0, 0))
	gather = dict(hip=V(0, 0, 1.2), spine=V(8, 0, 0), chest=V(6, 0, 0), neck=V(8, 0, 0), jaw=V(12, 0, 0), hl=V(0, 2.8, 1.8), hr=V(0, 2.0, 1.2), hpl=V(50, 0, 0), hpr=V(40, 0, 0), fl=V(0, -3.0, 1.0), fr=V(0, -2.2, 0.8), tail=V(-10, 0, 0), vel=V(0, 2.4, 0))
	atk = dict(charge=[(-1, {}), (-0.45, up), (-0.1, up), (0.05, run), (0.15, gather), (0.25, run), (0.36, gather), (0.44, stamp), (0.78, {})], stomp=swing(up, stamp, back=0.8, hold=0.25))
	return Quad(f, st, atk, dict(stride=2.6, lift=1.8, bob=0.5)), P


def kettenkrebs():
	"""Kettenkrebs: uralter Flusskrebs, den die Stadt an die Kette gelegt hat. Reißt sie, so heißt es, läuft alles rückwärts."""
	f = Figure(8.2)
	f.height = 13
	P = Palette(rim='58f0d0', dissolve='ffb090')
	sh = P.mat('shell', '30041c 780c20 c42420 f45430 ff9c64 ffe8c0', 0.55, 0.6, 1.1, 1.1)
	un = P.mat('under', '30142c 78384c c07c6c f0bc94 ffe8c8 ffffff', 0.4, 0.6, 1.0, 0.4)
	iron = P.mat('iron', '140c14 38242c 6c4438 a87048 dca468 ffe4b0', 0.5, 0.6, 1.2, 1.0)
	stone = P.mat('stone', BONE, 0.4, 0.6)
	weed = P.mat('weed', TANG, 0.5, 0.7, 1.4, 0.4)
	dark = P.mat('dark', DARK, 0.4, 0.6)
	eye = P.mat('eye', '20c890 60ffc0 b0ffe0 ffffff ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	j = quadruped(f, rear=V(0, 3.0, 4.0), front=V(0, -2.2, 4.6), neck=V(0, -3.4, 5.4), head=V(0, -3.9, 5.8), nose=2.4, hw=1.9, fw=2.3, paw=0.8, tail=[V(0, 4.4, 4.0), V(0, 6.4, 3.6), V(0, 8.4, 2.6), V(0, 9.8, 1.4)])
	f.add(sh, ['hips', 'spine', 'chest'], [ball((0, -0.4, 4.9), (3.3, 3.9, 2.4)), spike((0, -3.4, 5.8), (0, -5.8, 6.4), 0.9, flat=((0, 0, 1), 0.6))], 0.6, 0.19)
	f.add(un, ['hips', 'spine', 'chest'], [ball((0, -0.6, 3.9), (2.8, 3.5, 1.7))], 0, 0.18)
	f.add(sh, ['spine', 'chest'], [ring((0, -0.2, 4.9), (0, 1, 0.1), 2.95, 0.3), spike((1.5, -2.2, 6.6), (1.9, -3.4, 7.7), 0.5), spike((-1.5, -2.2, 6.6), (-1.9, -3.4, 7.7), 0.5), spike((1.7, 0.3, 6.8), (2.1, -0.4, 8.0), 0.5), spike((-1.7, 0.3, 6.8), (-2.1, -0.4, 8.0), 0.5)], 0, 0.13)
	for i in range(3):
		a, b = f.joints[f'tail{i}']
		f.add(sh, f'tail{i}', [ball((a + b) / 2, (2.3 - 0.4 * i, 1.45, 1.35 - 0.2 * i)), ring((a + b) / 2 + V(0, 0.7, 0), unit(b - a), 1.75 - 0.35 * i, 0.3)], 0.15, 0.15)
	e = f.joints['tail2'][1]
	f.add(sh, 'tail2', [spike(e + V(0, -0.6, 0), e + V(x * 2.6, 2.2 - abs(x) * 0.7, 0.2), 0.95, flat=((0, 0, 1), 0.35)) for x in (-1, -0.5, 0, 0.5, 1)], 0.08, 0.13)
	# Vier Laufbeine je Seite
	for s in (1, -1):
		for i in range(4):
			y = -1.6 + 1.35 * i
			q = V(s * 2.5, y, 4.0)
			f.add(
				sh,
				['spine' if i < 2 else 'hips'],
				[tube([q, q + V(s * 2.3, (i - 1.5) * 0.7, 1.5)], [0.55, 0.45]), tube([q + V(s * 2.3, (i - 1.5) * 0.7, 1.5), q + V(s * 3.7, (i - 1.5) * 1.3, -3.9)], [0.45, 0.1])],
				0.05,
				0.13,
				(lambda ph, s: lambda v, p, uv: v + np.stack([0 * v[:, 0], np.sin(TAU * (float(p.get('t', 0)) + ph)) * 0.5 * np.clip(s * v[:, 0] - 3, 0, 4) * (0.5 if 'vel' in p else 0.12), np.maximum(0, np.cos(TAU * (float(p.get('t', 0)) + ph))) * 0.4 * np.clip(s * v[:, 0] - 4, 0, 3) * (1 if 'vel' in p else 0)], 1))(
					i * 0.3 + (0.5 if s > 0 else 0), s
				),
			)
	# Scheren
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		k = 1.25 if s < 0 else 0.95
		f.add(sh, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.0, 0.85, 0.8])], 0.2, 0.15)
		f.add(un, 'farm' + n, [ball(c, 0.85 * k)], 0, 0.13)
		f.add(
			sh,
			'hand' + n,
			[
				ball(c + V(0, -1.3 * k, 0), (1.55 * k, 1.9 * k, 1.25 * k)),
				tube([c + V(s * 0.8 * k, -2.4 * k, 0), c + V(s * 1.3 * k, -4.2 * k, 0.1), c + V(s * 0.3 * k, -5.6 * k, 0.2)], [0.85 * k, 0.62 * k, 0.06]),
				tube([c + V(-s * 0.8 * k, -2.2 * k, 0.1), c + V(-s * 1.35 * k, -3.7 * k, 0.2), c + V(-s * 0.45 * k, -5.0 * k, 0.2)], [0.65 * k, 0.45 * k, 0.05]),
			],
			0.2,
			0.14,
		)
		f.add(stone, 'hand' + n, [ball(c + V(s * (0.75 + 0.1 * (i % 2)) * k - s * 0.15 * i, -3.1 * k - 0.65 * i * k, 0.15), 0.24 * k) for i in range(3)] + [ball(c + V(s * 0.4, -0.9 * k, 1.1 * k), (0.45, 0.5, 0.3)), ball(c + V(-s * 0.4, -1.7 * k, 1.1 * k), (0.3, 0.35, 0.25))], 0, 0.09)
	h = j['head'][0]
	f.add(sh, 'head', [tube([h + V(s * 0.8, 0.0, 0.6), h + V(s * 1.2, -0.8, 1.9)], [0.35, 0.32]) for s in (1, -1)], 0, 0.1)
	f.add(eye, 'head', [ball(h + V(s * 1.25, -0.95, 2.2), (0.6, 0.55, 0.6)) for s in (1, -1)], 0, 0.08)
	f.add(dark, 'head', [ball(h + V(s * 1.28, -1.45, 2.2), (0.16, 0.12, 0.42)) for s in (1, -1)], 0, 0.05)
	aw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * 0.4) * 0.5, 0 * v[:, 0], 0 * v[:, 0]], 1) * np.clip((v[:, 2:3] - 7) / 4, 0, 1.5)
	f.add(un, 'head', [tube([h + V(s * 0.5, -1.2, 0.6), h + V(s * 2.0, -3.4, 3.6), h + V(s * 4.4, -2.6, 6.4), h + V(s * 6.6, -0.4, 6.8)], [0.28, 0.22, 0.16, 0.04]) for s in (1, -1)], 0, 0.09, aw)
	f.add(un, 'jaw', [tube([h + V(s * 0.5, -1.3, -0.2), h + V(s * 0.65, -2.4, -0.9), h + V(s * 0.2, -2.6, -1.8)], [0.32, 0.28, 0.08]) for s in (1, -1)], 0, 0.1)
	# Eiserner Ring und Kette
	f.add(iron, ['spine'], [ring((0, 1.5, 4.9), (0, 1, 0.12), 3.15, 0.42)], 0, 0.14)
	f.add(iron, 'spine', [box((0, 1.4, 7.9), (0.8, 0.55, 0.6), bevel=0.15)] + [ring((0, 1.6 + 0.95 * i, 8.6 - 0.5 * i * i * 0.35), ((i % 2), 0, 1 - (i % 2) * 1.0) if i % 2 else (1, 0, 0.2), 0.62, 0.2) for i in range(5)], 0, 0.1)
	f.add(iron, 'hips', [ring((0.5 + 0.6 * i, 5.6 + 0.7 * i, 5.4 - 1.0 * i), (i % 2, 1 - i % 2, 0.3), 0.62, 0.2) for i in range(5)], 0, 0.1)
	f.add(weed, ['spine', 'hips'], [tube([(-2.0, -0.6, 6.9), (-2.9, -0.8, 5.4), (-3.1, -0.9, 3.6)], [0.4, 0.45, 0.05]), tube([(-1.6, 0.6, 7.2), (-2.8, 0.8, 6.0), (-3.2, 0.9, 4.4)], [0.35, 0.4, 0.05])], 0, 0.11)
	f.add(stone, ['spine', 'hips'], [ball((x, y, z), r) for x, y, z, r in ((1.0, -1.2, 7.1, 0.45), (1.6, -0.6, 6.8, 0.35), (0.4, -0.4, 7.3, 0.35), (2.2, 2.6, 5.6, 0.4))], 0, 0.1)
	f.zoom(['head', 'jaw'], h, 1.1)
	st = dict(hl=V(1.8, -2.2, 3.0), hr=V(-1.8, -2.4, 2.2), hpl=V(-14, 0, -8), hpr=V(-14, 0, 10), fl=V(0.6, 0, 0), fr=V(-0.6, 0, 0), tail=V(-4, 0, 0))
	lift_ = dict(hip=V(0, 1.2, 0.5), hipr=V(-14, 0, 0), chest=V(-8, 0, 0), jaw=V(14, 0, 0), hl=V(1.4, 1.2, 5.6), hr=V(-1.4, 1.2, 6.4), hpl=V(-40, 0, 0), hpr=V(-40, 0, 0), tail=V(10, 0, 0))
	slam = dict(hip=V(0, -1.6, -1.2), hipr=V(6, 0, 0), chest=V(8, 0, 0), jaw=V(24, 0, 0), hl=V(-0.4, -3.4, -2.2), hr=V(0.4, -3.4, -1.6), hpl=V(18, 0, 0), hpr=V(18, 0, 0), tail=V(-10, 0, 0))
	open_ = dict(hip=V(0, 0.8, 0), chest=V(0, 0, -14), hr=V(-3.2, 1.0, 1.6), hpr=V(-20, 0, -34), hl=V(0.8, 0.4, 0.4))
	right = dict(hip=V(0, -1.2, -0.2), chest=V(0, 0, 20), hr=V(3.4, -4.2, 0), hpr=V(0, 0, 30), hl=V(2.6, 1.2, 1.2), hpl=V(-20, 0, 30))
	left = dict(hip=V(0, -1.4, -0.2), chest=V(0, 0, -20), hl=V(-3.4, -4.2, 0), hpl=V(0, 0, -30), hr=V(-2.6, 1.2, 1.2), hpr=V(-20, 0, -30))
	return Quad(f, st, dict(smash=swing(lift_, slam, back=0.95, hold=0.3), claws=combo(open_, right, left)), dict(stride=0.7, lift=0.6, bob=0.15)), P


def grad_halten(body, teile):
	"""Hält Teile aufrecht, egal wie die Hand gedreht ist: teile = [(erstes, letztes, Knochen, Griffpunkt)]. Die Pose kippt sie mit tiltL/tiltR."""
	last = {}

	def turn(pose, bone):
		if last.get('pose') is not pose:
			last.update(pose=pose, R=body.fig.solve(pose)[0])
		return euler(*pose.get('tilt' + bone[-1], (0, 0, 0))).T @ last['R'][bone]

	def hold(old, bone, at):
		return lambda v, pose, uv: ((old(v, pose, uv) if old else v) - at) @ turn(pose, bone) + at

	for first, end, bone, at in teile:
		for part in body.fig.parts[first:end]:
			part['deform'] = hold(part['deform'], bone, V(at))
	return body


def wassermann():
	"""Der Wassermann: Herr der Siele, grüner Gehrock mit ewig tropfenden Schößen, sammelt Seelen unter Teetassen."""
	f = Figure(7.8)
	f.height = 25
	P = Palette(rim='58f0d0', dissolve='a0ffe0')
	coat = P.mat('coat', '04141c 0a3034 14584c 2c8c64 6cc888 d0f8b8', 0.5, 0.5, 1.2, 0.4)
	inn = P.mat('inn', '1c0618 440c2c 80183c b8304c ec6c68 ffc0a8', 0.5, 0.5, 1.0)
	skin = P.mat('skin', '0c2838 1c5464 3c8c8c 78c4a4 c0f0c4 f8ffe8', 0.25, 0.7, 0.7, 0.9)
	belly = P.mat('belly', '28445c 5c8c94 9cc8b4 d4ecc8 f8fce8 ffffff', 0.2, 0.7, 0.5, 0.5)
	weed = P.mat('weed', '04201c 0a4034 187048 44a850 a0e060 ecffa0', 0.5, 0.7, 1.4, 0.4)
	gold = P.mat('gold', GOLD, 0.3, 0.6, 0.6, 1.4)
	black = P.mat('black', '060a18 0e1a2c 1a3044 2c4c60 507c8c 98c8c8', 0.4, 0.6, 0.8, 0.9)
	por = P.mat('por', PORZ, 0.3, 0.5, 0.5, 1.2)
	blau = P.mat('blau', '0c1c58 1c3c98 3468d0 70a4f0 b8dcff ffffff', 0.3, 0.5, 0.5, 1.0)
	water = P.mat('water', '0a5c70 16a0a4 3cd8c4 98f8dc e8fff4 ffffff', 0.4, 0.7, 1.3, 1.4, 0.5)
	soul = P.mat('soul', '20d8a0 70ffc8 c0ffe8 ffffff ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	eye = P.mat('eye', 'f0a010 ffd040 fff080 ffffd8 ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	j = humanoid(f, hip=8.0, waist=9.6, neck=14.6, sw=3.0, arm=(4.0, 3.9), hand=1.7, leg=1.5, head=2.6)
	# Runder Bauch in Weste, Gehrock offen
	f.add(inn, ['hips', 'spine', 'chest'], [ball((0, -0.9, 10.4), (2.7, 2.3, 2.9)), tube([(0, 0, 8.4), (0, -0.1, 13.4)], [2.0, 2.3])], 0.8, 0.2)
	f.add(gold, 'spine', [ball((s * 0.75, -3.15 + 0.10 * abs(i - 1.5) ** 2, 12.0 - i * 1.05), 0.27) for s in (1, -1) for i in range(4)] + [tube([(-2.2, -2.2, 9.6), (-0.9, -3.2, 8.9), (0.7, -3.25, 9.0), (1.9, -2.5, 9.9)], 0.14)], 0, 0.1)
	f.add(coat, ['spine', 'chest'], [tube([(-2.9, 0, 13.4), (2.9, 0, 13.4)], 1.6)] + [tube([(s * 2.0, -1.5, 14.2), (s * 2.75, -1.0, 11.4), (s * 2.8, -0.6, 8.8)], [1.0, 1.05, 1.0]) for s in (1, -1)] + [ball((0, 1.2, 11), (3.0, 1.7, 3.6))], 0.5, 0.19)
	f.add(gold, ['spine', 'chest'], [tube([(s * 1.4, -2.35, 14.0), (s * 2.0, -2.45, 11.6), (s * 2.1, -2.1, 8.6)], 0.17) for s in (1, -1)], 0, 0.1)
	f.cloth(coat, 'hips', skirt(0, 9.6, 0.6, 2.7, 5.2, 8, 0.16, 0.9, 1.4), 84, 18, sway(1.0, 2, 0.1), closed=True, cutout=lambda u: 0.12 + 0.88 * min(1, abs(((u + 0.5) % 1) - 0.5) * 4.2), inner=inn)
	# Wasser, das unter ihm steht und aus den Schößen läuft
	f.add(water, 'hips', [ball((math.sin(a) * p * 4.6, -math.cos(a) * p * 3.4, 0.2), (1.5, 1.1, 0.35)) for a, p in ((0.3, 0.6), (1.2, 0.9), (2.4, 0.8), (3.6, 0.9), (4.6, 0.95), (5.6, 0.75), (0, 0))], 0.7, 0.16)
	f.add(water, 'hips', [tube([(math.sin(a) * 4.6, -math.cos(a) * 3.8, 2.0), (math.sin(a) * 4.8, -math.cos(a) * 4.0, 0.9), (math.sin(a) * 4.9, -math.cos(a) * 4.1, 0.2)], [0.12, 0.3, 0.45]) for a in (-1.0, -0.55, 0.7, 1.1, 1.8, -1.9)], 0, 0.1)
	legs(f, black, (1.3, 0.95, 0.8))
	boots(f, black, 1.05, 2.6)
	arms(f, coat, (1.5, 1.2, 1.0))
	for s, n in ((1, 'L'), (-1, 'R')):
		b, c = j['farm' + n]
		f.add(inn, 'farm' + n, [cyl(b + (c - b) * 0.62, c, 1.35, 1.55, 0.15)], 0, 0.14)
		f.add(gold, 'farm' + n, [ring(b + (c - b) * 0.62, unit(c - b), 1.36, 0.15)], 0, 0.09)
		f.add(por, 'farm' + n, [ring(c, unit(c - b), 1.15, 0.42)], 0, 0.12)
		claw_hand(f, skin, skin, n, 1.35, long=0.9)
	z = 14.8
	f.add(por, 'chest', [ball((x, -1.9 - 0.2 * (i % 2), z - 0.4 - i * 0.75), (1.25 - 0.18 * i, 0.5, 0.62)) for i, x in enumerate((0, 0.1, -0.1))], 0.15, 0.12)
	f.add(blau, 'chest', [ball((0, -2.35, z - 0.15), (0.5, 0.3, 0.5))], 0, 0.09)
	# Breiter Froschkopf, Backenbart aus Tang
	f.add(skin, ['head', 'jaw'], [ball((0, -0.4, z + 2.0), (2.5, 2.0, 1.75)), ball((0, -1.4, z + 1.3), (2.35, 1.3, 1.0)), ball((1.25, -0.9, z + 3.3), (0.95, 0.9, 0.9)), ball((-1.25, -0.9, z + 3.3), (0.95, 0.9, 0.9)), ball((0, -2.35, z + 2.25), (0.55, 0.35, 0.35))], 0.4, 0.13)
	f.add(belly, 'jaw', [ball((0, -1.25, z + 0.45), (2.0, 1.25, 0.85))], 0, 0.12)
	f.add(black, 'jaw', [tube([(math.sin(a) * 2.25, -0.95 - math.cos(a) * 1.75, z + 1.12 + 0.42 * abs(math.sin(a)) ** 2) for a in np.linspace(-1.15, 1.15, 9)], 0.15)], 0, 0.07)
	f.add(eye, 'head', [ball((s * 1.27, -1.45, z + 3.4), (0.62, 0.45, 0.6)) for s in (1, -1)], 0, 0.08)
	f.add(black, 'head', [ball((s * 1.2, -1.84, z + 3.4), (0.42, 0.14, 0.15)) for s in (1, -1)], 0, 0.05)
	f.add(skin, 'head', [tube([(s * 0.45, -1.7, z + 3.75), (s * 1.3, -1.85, z + 4.0), (s * 2.0, -1.4, z + 3.85)], 0.24) for s in (1, -1)], 0, 0.09)
	ww = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * 0.8) * 0.25, 0 * v[:, 0], 0 * v[:, 0]], 1) * np.clip((z + 1 - v[:, 2:3]) / 3, 0, 1)
	f.add(
		weed,
		'head',
		[tube([(s * 2.1, -0.9 + 0.5 * i, z + 2.4), (s * (2.8 + 0.2 * i), -1.2 + 0.5 * i, z + 0.9), (s * (2.5 + 0.35 * i), -1.6 + 0.4 * i, z - 1.2), (s * (2.2 + 0.5 * i), -1.5 + 0.4 * i, z - 2.8 - 0.5 * i)], [0.45, 0.6, 0.45, 0.05]) for s in (1, -1) for i in range(3)]
		+ [tube([(s * 0.3, -2.55, z + 1.75), (s * 1.5, -2.65, z + 1.55), (s * 2.7, -2.2, z + 2.0), (s * 3.3, -1.9, z + 2.9)], [0.3, 0.38, 0.26, 0.04]) for s in (1, -1)],
		0.1,
		0.11,
		ww,
	)
	# Zylinder mit Schilf
	h = V(0.1, 0.1, z + 4.0)
	f.add(black, 'head', [cyl(h, h + V(0, 0, 0.45), 2.7, 2.7, 0.12), cyl(h + V(0, 0, 0.3), h + V(0.35, 0.2, 4.6), 1.75, 2.0, 0.18)], 0.05, 0.14)
	f.add(inn, 'head', [ring(h + V(0.05, 0, 0.95), (0.08, 0.05, 1), 1.83, 0.34)], 0, 0.1)
	f.add(gold, 'head', [box(h + V(0.2, -1.95, 1.0), (0.45, 0.2, 0.5), bevel=0.08)], 0, 0.08)
	f.add(weed, 'head', [spike(h + V(1.5, -0.8, 1.0), h + V(1.5 + q, -0.6, 5.2 + 0.8 * (i % 2)), 0.3) for i, q in enumerate((0.6, 1.7, 2.8))], 0, 0.09)
	f.add(P.mat('kolben', WOOD, 0.4, 0.6, 1.0), 'head', [tube([h + V(2.0, -0.7, 4.6), h + V(2.3, -0.7, 6.4)], 0.42)], 0, 0.1)
	# Rechte: Untertasse mit umgestülpter Tasse, darunter eine Seele. Linke: Kanne
	i0 = len(f.parts)
	cr = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.2
	q = cr + V(-0.2, -1.2, 0.7)
	f.add(por, 'handR', [cyl(q, q + V(0, 0, 0.35), 1.2, 2.3, 0.12)], 0, 0.11)
	f.add(blau, 'handR', [ring(q + V(0, 0, 0.42), (0, 0, 1), 2.05, 0.16)], 0, 0.08)
	f.add(soul, 'handR', [ball(q + V(0, 0, 0.75), (1.5, 1.5, 0.5))], 0, 0.1)
	f.add(por, 'handR', [cyl(q + V(0, 0, 1.0), q + V(0, 0, 3.0), 1.65, 0.95, 0.2), cyl(q + V(0, 0, 2.9), q + V(0, 0, 3.3), 0.7, 0.8, 0.08), ring(q + V(-1.6, -0.2, 2.0), (0.2, 1, 0), 0.62, 0.2)], 0.05, 0.11)
	f.add(blau, 'handR', [ring(q + V(0, 0, 1.45), (0, 0, 1), 1.55, 0.17)] + [ball(q + V(math.sin(a) * 1.38, -math.cos(a) * 1.38, 2.15), 0.24) for a in (-1, -0.35, 0.35, 1)], 0, 0.08)
	f.add(soul, 'handR', [tube([q + V(1.0, -1.3, 0.8), q + V(1.9, -1.6, 1.9), q + V(1.3, -1.6, 3.0)], [0.35, 0.22, 0.03])], 0, 0.08)
	i1 = len(f.parts)
	cl = j['handL'][0] + unit(j['handL'][1] - j['handL'][0]) * 1.2
	k = cl + V(2.0, -0.9, 0.1)
	f.add(por, 'handL', [ball(k, (1.9, 1.8, 1.65)), cyl(k + V(0, 0, 1.2), k + V(0, 0, 1.8), 1.1, 0.9, 0.1), ball(k + V(0, 0, 2.1), 0.4), tube([k + V(1.4, -0.3, -0.2), k + V(2.8, -0.6, 0.5), k + V(3.3, -0.7, 1.6)], [0.6, 0.42, 0.3]), ring(k + V(-1.9, 0.2, 0.2), (0, 1, 0), 0.95, 0.24)], 0.12, 0.12)
	f.add(blau, 'handL', [ring(k + V(0, 0, 0.9), (0, 0, 1), 1.55, 0.15)] + [ball(k + V(math.sin(a) * 1.8, -math.cos(a) * 1.75, -0.1), 0.35) for a in (-0.8, 0, 0.8)], 0, 0.09)
	i2 = len(f.parts)
	f.zoom(['head', 'jaw'], (0, 0, z), 1.12)
	st = dict(hipr=V(0, 0, -5), spine=V(-4, 0, 0), chest=V(-2, 0, 8), head=V(2, 5, -6), hl=V(2.6, -2.0, 4.6), hr=V(-2.2, -2.4, 5.6), fl=V(1.1, -0.6, 0), fr=V(-1.1, 0.4, 0), el=V(1, 0.5, 0.2), er=V(-1, 0.5, 0.1))
	tip = dict(hip=V(0, 0.4, 0.2), spine=V(-6, 0, 10), chest=V(-6, 0, 12), head=V(0, 0, -14), hl=V(1.4, -0.4, 5.4), hr=V(-0.8, 1.4, -0.6), tiltL=V(0, 0, 0))
	pour = dict(hip=V(0, -0.8, -0.6), spine=V(12, 0, -8), chest=V(8, 0, -14), head=V(-14, 0, 12), jaw=V(10, 0, 0), hl=V(1.0, -2.6, 2.4), hr=V(-1.4, 1.6, 0.6), tiltL=V(0, 62, 0), vel=V(0, 1.0, 0))
	offer = dict(hip=V(0, 0.6, 0.2), spine=V(-10, 0, -10), chest=V(-10, 0, -12), head=V(8, 0, 16), hr=V(-1.4, 0.6, 5.6), hl=V(0.6, 1.4, -1.0))
	toss = dict(hip=V(0, -1.0, -0.7), spine=V(12, 0, 8), chest=V(12, 0, 14), head=V(-14, 0, -12), jaw=V(20, 0, 0), hr=V(-0.4, -2.8, 0.4), hl=V(1.8, 1.6, 0.4), tiltR=V(28, 0, 0), vel=V(0, 1.6, 0))
	gather = dict(hip=V(0, 0.4, -1.6), spine=V(18, 0, 0), chest=V(14, 0, 0), head=V(10, 0, 0), hl=V(-0.6, 0, -3.0), hr=V(0.6, 0, -3.4))
	call = dict(hip=V(0, 0, 0.5), spine=V(-14, 0, 0), chest=V(-14, 0, 0), head=V(-14, 0, 0), jaw=V(30, 0, 0), hl=V(2.6, 0.4, 7.6), hr=V(-2.6, 0.4, 6.6), vel=V(0, 0.6, 0))
	laugh = plus(call, dict(head=V(8, 0, 0), jaw=V(-16, 0, 0), chest=V(4, 0, 0)))
	belly_up = dict(hip=V(0, 1.6, 0.6), spine=V(-18, 0, 0), chest=V(-12, 0, 0), head=V(18, 0, 0), hl=V(1.8, 1.0, 1.6), hr=V(-1.8, 1.0, 1.0))
	bump = dict(hip=V(0, -3.0, -1.0), spine=V(-10, 0, 0), chest=V(4, 0, 0), head=V(-4, 0, 0), jaw=V(26, 0, 0), hl=V(2.8, 1.8, 0.6), hr=V(-2.8, 1.8, 0.2), fl=V(0, -1.8, 0), vel=V(0, 2.6, 0))
	atk = dict(pour=[(-1, {}), (-0.5, tip), (-0.12, tip), (0, pour), (0.5, pour), (1.1, {})], cups=swing(offer, toss, back=1.0, hold=0.3), smash=swing(belly_up, bump, back=0.9, hold=0.25))
	atk['flood'] = [(-1, {}), (-0.5, gather), (-0.15, gather), (0, call), (0.3, laugh), (0.5, call), (0.7, laugh), (0.95, call), (1.4, {})]
	return grad_halten(Biped(f, st, atk, dict(stride=2.0)), [(i0, i1, 'handR', cr), (i1, i2, 'handL', cl)]), P


def hakenmann():
	"""Hakenmann: Ertrunkener in Ölzeug und Tang, zieht mit dem Bootshaken jeden vom Rand."""
	f = Figure(7.4)
	f.height = 22
	P = Palette(rim='58f0d0', dissolve='a0ffe0')
	oil = P.mat('oil', '1c1008 4c2c0c 8c5814 c88c24 f4c850 fff4b0', 0.5, 0.5, 1.2, 0.9)
	dark = P.mat('dark', DARK, 0.5, 0.6)
	weed = P.mat('weed', '04201c 0a4034 187048 44a850 a0e060 ecffa0', 0.5, 0.7, 1.4, 0.4)
	skin = P.mat('skin', '0c2434 244c60 508490 94c0b8 d8f0d8 ffffff', 0.3, 0.7, 0.8, 0.6)
	iron = P.mat('iron', IRON, 0.3, 0.7, 0.6, 1.4)
	wood = P.mat('wood', WOOD, 0.4, 0.6, 1.4)
	rope = P.mat('rope', '2a1c14 5c4028 946c40 c89c60 ecd098 fff4d0', 0.3, 0.6, 1.4)
	gas = P.mat('gas', '28c878 5cf098 a8ffb8 e8ffd8 ffffff ffffff', 0, 1, 0.4, 0, 1.0)
	shell = P.mat('shell', BONE, 0.3, 0.6)
	j = humanoid(f, hip=8.4, waist=10, neck=14.4, sw=2.7, arm=(4.3, 4.4), hand=1.7, leg=1.3, head=2.4)
	f.add(oil, ['hips', 'spine', 'chest'], [tube([(0, 0, 8.4), (0, -0.2, 10.6), (0, 0.3, 13.2)], [2.0, 2.1, 2.4]), tube([(-2.5, 0.2, 13.4), (2.5, 0.2, 13.4)], 1.5)], 0.8, 0.2)
	f.cloth(oil, 'hips', skirt(0, 10, 2.6, 2.2, 4.2, 7, 0.14), 64, 14, sway(0.6), closed=True, cutout=tatter(8, 0.35, 4), inner=dark)
	f.add(rope, 'spine', [ring((0, 0, 10), (0.1, 0, 1), 2.3, 0.35), ring((0, 0, 9.4), (-0.1, 0, 1), 2.35, 0.35), tube([(1.4, -2.1, 9.6), (1.9, -2.4, 7.4), (1.5, -2.5, 5.6)], [0.32, 0.3, 0.4])], 0, 0.12)
	arms(f, oil, (1.45, 1.2, 1.15))
	legs(f, dark, (1.2, 1.0, 0.9))
	boots(f, dark, 1.1, 2.4)
	for n in 'LR':
		claw_hand(f, skin, shell, n, 1.25, long=0.9)
	for s in (1, -1):
		f.cloth(weed, 'chest', lambda u, q, s=s: (s * (1.2 + 2.6 * u) + 0.4 * math.sin(q * 6 + u * 4), -1.6 + 0.9 * u + 0.3 * math.sin(q * 5), 14.6 - (5.5 + 3 * math.sin(u * 9)) * q), 12, 18, sway(0.8, 1.5), cutout=tatter(4, 0.5, 3), inner=dark)
	f.add(shell, 'chest', [ball((x, y, zz), r) for x, y, zz, r in ((2.9, -1.0, 14.5, 0.5), (2.2, -1.5, 14.3, 0.35), (-3.1, -0.8, 14.4, 0.45), (-2.0, -1.6, 13.2, 0.3))], 0, 0.1)
	z = 14.4
	f.add(dark, 'head', [ball((0, -0.1, z + 1.6), (1.6, 1.5, 1.7))], 0, 0.14)
	f.add(skin, 'head', [ball((0, -0.7, z + 1.1), (1.25, 1.1, 1.0)), spike((0, -1.6, z + 1.6), (0, -2.4, z + 1.0), 0.35)], 0.2, 0.11)
	f.add(gas, 'head', [ball((s * 0.58, -1.5, z + 1.75), (0.28, 0.2, 0.24)) for s in (1, -1)], 0, 0.07)
	f.add(oil, 'head', [ball((0, 0.1, z + 2.7), (2.0, 2.0, 1.4)), tube([(math.sin(a) * 2.5, -math.cos(a) * 2.3 + 0.4, z + 2.2 - 0.7 * (1 - math.cos(a)) * 0.5) for a in np.linspace(-math.pi, math.pi, 15)], [0.55] * 15, ((0, 0, 1), 0.4)), ball((0, 2.0, z + 1.6), (1.7, 1.0, 0.9))], 0.35, 0.14)
	f.add(weed, 'head', [tube([(x, -1.5, z + 0.6), (x * 1.4, -2.0, z - 1.0), (x * 1.3, -2.2, z - 2.6 - (i % 2))], [0.4, 0.42, 0.05]) for i, x in enumerate((-1, -0.5, 0, 0.5, 1))], 0.1, 0.11)
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.0
	f.add(wood, 'handR', [cyl(h + V(0, 0, -9), h + V(0, 0, 11), 0.34, 0.34, 0.05)], 0, 0.11)
	f.add(iron, 'handR', [tube([h + V(0, 0, 10.4), h + V(0, 0, 13.2), h + V(0, 0, 15.0)], [0.5, 0.42, 0.05]), tube([h + V(0, 0, 12.4), h + V(1.4, 0, 14.0), h + V(3.1, 0, 13.4), h + V(3.4, 0, 11.6), h + V(2.5, 0, 10.6)], [0.42, 0.46, 0.42, 0.34, 0.05])], 0.05, 0.11)
	q = h + V(-1.5, -0.2, 6.2)
	f.add(rope, 'handR', [tube([h + V(0, 0, 9.8), q + V(0, 0, 2.8)], 0.13)], 0, 0.08)
	f.add(iron, 'handR', [cyl(q + V(0, 0, 1.5), q + V(0, 0, 2.8), 1.15, 0.2, 0.05, 6), cyl(q + V(0, 0, -1.0), q + V(0, 0, -0.6), 0.85, 1.0, 0.05, 6)], 0, 0.09)
	f.add(gas, 'handR', [cyl(q + V(0, 0, -0.6), q + V(0, 0, 1.5), 0.7, 0.9, 0.05, 6)], 0, 0.09)
	f.zoom(['head'], (0, 0, z), 1.15)
	st = dict(hip=V(0, 0.2, -0.5), hipr=V(4, 0, -8), spine=V(10, 0, 0), chest=V(10, 0, 10), head=V(-16, 0, -4), hl=V(1.4, -3.2, 1.4), hr=V(-1.6, -2.4, 3.0), fl=V(1, -1.2, 0), fr=V(-1, 1, 0), el=V(1, 0.5, 0.2), er=V(-1, 0.5, 0))
	back = dict(hip=V(0, 0.8, -0.2), spine=V(-10, 0, -14), chest=V(-12, 0, -30), head=V(10, 0, 36), hr=V(-1.8, 2.6, 4.4), rr=V(70, 0, 34), hl=V(0.2, -2.6, 2.6))
	cast_ = dict(hip=V(0, -2.4, -1.2), spine=V(18, 0, 10), chest=V(16, 0, 22), head=V(-26, 0, -24), hr=V(1.6, -5.4, 1.4), rr=V(78, 0, -18), hl=V(1.8, 1.8, 0.8), fl=V(0, -2.2, 0), vel=V(0, 2.8, 0))
	tug = dict(hip=V(0, 1.6, -1.2), spine=V(-12, 0, -8), chest=V(-10, 0, -20), head=V(4, 0, 22), hr=V(-0.4, 0.8, 1.6), rr=V(64, 0, 16), hl=V(-1.6, -1.6, 1.4), fr=V(0, 0.8, 0))
	high = dict(hip=V(0, 0.9, 0.2), spine=V(-16, 0, -6), chest=V(-16, 0, -10), head=V(14, 0, 12), hr=V(0.6, -0.2, 8.4), rr=V(-34, 0, 0), hl=V(-1.2, -1.0, 7.4))
	chop = dict(hip=V(0, -1.8, -1.6), spine=V(24, 0, 4), chest=V(20, 0, 8), head=V(-26, 0, -8), hr=V(1.8, -4.4, 0.4), rr=V(92, 0, 0), hl=V(-1.0, -2.6, 0.2), fl=V(0, -2.0, 0), vel=V(0, 2.2, 0))
	wide = dict(hip=V(0, 0.4, -0.4), spine=V(0, 0, -22), chest=V(0, 0, -34), head=V(0, 0, 46), hr=V(-3.4, 0.6, 2.2), rr=V(80, 0, -60), hl=V(-1.4, -1.8, 1.6))
	reap = dict(hip=V(0, -1.2, -0.9), spine=V(10, 0, 20), chest=V(8, 0, 34), head=V(-10, 0, -44), hr=V(3.4, -3.6, 1.0), rr=V(84, 0, 50), hl=V(2.0, 1.2, 0.6), vel=V(0, 1.4, 0))
	back_reap = dict(hip=V(0, -1.6, -0.9), spine=V(10, 0, -18), chest=V(8, 0, -30), head=V(-10, 0, 40), hr=V(-2.6, -3.0, 1.2), rr=V(84, 0, -50), hl=V(-0.8, -2.0, 1.0), vel=V(0, 1.4, 0))
	atk = dict(hook=[(-1, {}), (-0.45, back), (-0.08, back), (0.05, cast_), (0.5, cast_), (0.7, tug), (1.0, tug), (1.5, {})], smash=swing(high, chop, back=1.0, hold=0.3), claws=combo(wide, reap, back_reap))
	return Biped(f, st, atk, dict(stride=2.2), aim=('R',)), P
