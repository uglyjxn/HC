"""Die sechs bestehenden Gegner, je mit Elite-Fassung."""
from forge import *
from rig import *

BONE = '191426 4d4152 8f7f7c cdbfa6 f3ead0 ffffff'
GOLD = '2a1210 6e3a14 b87420 eab03c ffe58a fffbe0'
IRON = '0b0c18 1f2438 3b445e 65738e a3b4c4 eaf6fa'
HAIR = '07060f 12101f 221f35 3d3a55 66658a a8a9c8'


def claw_hand(fig, mat, claw, side='L', size=1.0, n=4, curl=.5, long=1.6):
	"""Knochige Hand mit langen Fingern; Handgelenk = Knochen hand*."""
	a, t = fig.joints['hand' + side]
	d = unit(t - a)
	s = 1 if side == 'L' else -1
	out = V(s, 0, 0)
	out = unit(out - (out @ d) * d)
	fwd = np.cross(d, out) * (1 if side == 'L' else -1)
	fwd = fwd if fwd[1] < 0 else -fwd
	fig.add(mat, 'hand' + side, [tube([a - d * .2, a + d * .9 * size], [.42 * size, .6 * size], (out, .6))] +
		[tube([a + d * .7 * size + fwd * (i - (n - 1) / 2) * .36 * size, a + d * (1.35 * size) + fwd * (i - (n - 1) / 2) * .55 * size + out * .15], [.24 * size, .2 * size]) for i in range(n)], .25, .13)
	pr = []
	for i in range(n):
		o = fwd * (i - (n - 1) / 2)
		b = a + d * 1.25 * size + o * .53 * size + out * .15
		pr.append(spike(b, b + d * long * size + o * .22 * size - out * curl * size, .24 * size, out * .25 * size, n=5))
	fig.add(claw, 'hand' + side, pr, 0, .1)


def revenant(elite=False):
	"""Wiedergänger: gebückter Toter mit Sargbrettern auf dem Rücken, moosgrünem Leichenhemd und langen Knochenkrallen."""
	f = Figure(6.3)
	f.height = 15
	P = Palette(rim='58d6a0' if not elite else 'ffc84a', dissolve='9dffc0')
	skin = P.mat('skin', '141826 34434f 6b8480 a5bba6 d8e5c4 f8ffe8', .35, .8)
	bone = P.mat('bone', BONE, .3, .7)
	shirt = P.mat('shirt', '07151a 0f3331 1c5a48 379068 74c98a c6f5b0', .5, .55, 1.3)
	wood = P.mat('wood', '100810 2c141c 522622 7d3f2a a96a3c dca468', .45, .5, 1.6)
	hair = P.mat('hair', HAIR, .5, .6)
	trim = P.mat('trim', GOLD if elite else IRON, .3, .6, .6, 1)
	eye = P.mat('eye', '1f9a50 3fd070 74f58a b4ffa0 e6ffc0 ffffff', 0, 1, 1, 0, 1.0)
	dark = P.mat('dark', '05040b 0a0814 120e1e 1c1830 2c2844 40406a', .4, .6)
	j = humanoid(f, hip=7.4, waist=8.7, neck=13.0, sw=2.5, arm=(3.9, 4.0), hand=1.7, leg=1.0)
	# Rumpf: offene Rippen unter dem Hemd
	f.add(dark, ['spine', 'chest'], [tube([(0, .2, 8.2), (0, .3, 12.4)], [1.05, 1.5])], .5, .25)
	ribs = []
	for i in range(4):
		z = 9.6 + i * .72
		R = 1.42 + .13 * i
		ribs.append(tube([(math.sin(a) * R, -math.cos(a) * R * .95 + .1, z - .35 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 9)], .2))
	ribs.append(tube([(0, -1.35, 9.4), (0, -1.7, 12.2)], [.18, .3]))
	f.add(bone, ['spine', 'chest'], ribs, .15, .14)
	f.add(shirt, ['spine', 'chest'], [tube([(-2.3, .2, 12.2), (0, .55, 12.8), (2.3, .2, 12.2)], [1.25, 1.35, 1.25]), tube([(0, .9, 12), (0, .75, 8.6)], [1.9, 1.5], ((0, 1, 0), .75)),
		tube([(1.9, -.3, 12), (1.5, -.5, 8.6)], [.95, .9]), tube([(-1.9, -.3, 12), (-1.7, -.4, 9.8)], [.95, .55])], .7, .2)
	f.cloth(shirt, 'hips', skirt(0, 8.9, 4.0, 1.75, 2.7, 6, .16), 44, 10, sway(.35), closed=True, cutout=tatter(9, .55, 2))
	f.add(trim, 'hips', [ring((0, 0, 8.6), (0, .1, 1), 1.75, .3, .7)], .1, .15)
	# Glieder
	for n in 'LR':
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(shirt, ['uarm' + n], [tube([a, a + (b - a) * .62], [1.05, .85])], .3, .2)
		f.add(skin, ['uarm' + n, 'farm' + n], [tube([a + (b - a) * .4, b, b + (c - b) * .3, c], [.55, .5, .62, .42])], .3, .17)
		claw_hand(f, skin, bone, n, 1.1, long=2.3)
		h, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(dark, ['thigh' + n, 'shin' + n], [tube([h, k, m], [1.05, .75, .5])], .3, .2)
		q = j['foot' + n][0]
		f.add(skin, 'foot' + n, [tube([q + V(0, .3, -.1), q + V(0, -1.5, -.55)], [.5, .42])] + [spike(q + V(i * .32, -1.6, -.55), q + V(i * .55, -2.6, -.8), .2) for i in (-1, 0, 1)], .25, .14)
	# Kopf: Schädelgesicht, wirres Haar
	z = 13.0
	f.add(skin, 'head', [ball((0, -.35, z + 1.75), (1.42, 1.55, 1.6)), tube([(0, .1, z - .6), (0, 0, z + .8)], .62), ball((0, -1.35, z + .95), (.85, .8, .55)),
		ball((.62, -1.7, z + 1.72), (.5, .5, .42)).cut(), ball((-.62, -1.7, z + 1.72), (.5, .5, .42)).cut(), ball((0, -2.0, z + 1.15), (.22, .4, .3)).cut()], .4, .12)
	f.add(dark, 'head', [ball((0, -.5, z + 1.6), (1.2, 1.15, .8)), ball((0, -1.2, z + .5), (.6, .6, .5))], .2, .15)
	f.add(eye, 'head', [ball((s * .6, -1.52, z + 1.72), (.3, .24, .26)) for s in (1, -1)], 0, .08)
	f.add(bone, 'jaw', [tube([(math.sin(a) * .85, -.75 - math.cos(a) * .95, z + .35 - .25 * math.cos(a)) for a in np.linspace(-1.4, 1.4, 7)], .27)] + [spike((x, -1.6 + abs(x) * .35, z + .35), (x, -1.7 + abs(x) * .35, z + .95), .13) for x in (-.5, -.17, .17, .5)], .15, .1)
	hs = []
	r = np.random.default_rng(5)
	for i in range(13):
		a = -2.4 + i * .4
		p = V(math.sin(a) * 1.2, math.cos(a) * 1.0 - .1, z + 2.65 - .1 * abs(a))
		hs.append(spike(p, p + V(math.sin(a) * 1.0, math.cos(a) * 1.1 + .4, -1.2 - r.random() * 1.3), .5, (0, .3, .5), n=5))
	f.add(hair, 'head', [ball((0, .1, z + 2.45), (1.5, 1.6, 1.05))] + hs, .25, .15)
	# Sargbretter
	f.add(wood, 'chest', [box((.1, 2.35, 11.4), (2.0, .28, 3.9), (4, 6, 0), .08, .22)], 0, .16)
	f.add(wood, 'chest', [box((-1.7, 2.6, 12.0), (.55, .26, 3.6), (4, -14, 0), .08)], 0, .16)
	f.add(trim, 'chest', [box((0, 2.3, 12.9), (2.55, .42, .28), (4, 6, 0), .08), box((.1, 2.45, 9.4), (2.2, .42, .26), (4, 6, 0), .08)] + [ball((x, 2.9, 12.9 - x * .1), .3) for x in (-1.6, 0, 1.6)], 0, .13)
	f.add(trim, ['chest'], [tube([(1.9, 1.9, 13.2), (1.75, .2, 14.0), (1.2, -1.5, 12.3), (0, -2.0, 10.6), (-1.6, -1.2, 9.4)], .24)], .1, .14)
	if elite:
		f.add(trim, 'chest', [spike((s * 2.4, .1, 12.9), (s * 4.6, .4, 15.6), .85, (s * .5, 0, -.4)) for s in (1, -1)], .1, .14)
		f.add(trim, 'head', [spike((math.sin(a) * 1.35, -math.cos(a) * 1.4 - .1, z + 2.6), (math.sin(a) * 1.8, -math.cos(a) * 1.8, z + 4.4), .36) for a in np.linspace(-1.9, 1.9, 7)] + [ring((0, -.1, z + 2.6), (0, -.15, 1), 1.5, .26)], .1, .13)
	f.zoom(['head', 'jaw'], (0, 0, 13), 1.18)
	stance = dict(hip=V(0, .7, -1.0), hipr=V(14, 0, 0), spine=V(20, 0, 5), chest=V(16, 0, 6), head=V(-46, 0, -10), hl=V(-.4, -4.4, 1.4), hr=V(.3, -2.8, -.2), fl=V(.5, -1.3, 0), fr=V(-.5, 1.5, 0), el=V(1, 0, .4), er=V(-1, 0, .4), jaw=V(12, 0, 0))
	up = dict(hip=V(0, .9, .3), spine=V(-20, 0, -14), chest=V(-16, 0, -16), head=V(18, 0, 14), hr=V(-1.0, .2, 8.0), hl=V(1.2, .6, 6.6), jaw=V(18, 0, 0), fl=V(0, -.4, 0))
	dn = dict(hip=V(0, -2.2, -.9), spine=V(10, 0, 14), chest=V(12, 0, 18), head=V(-14, 0, -18), hr=V(3.0, -3.2, -1.0), hl=V(-1.6, -1.4, -1.6), jaw=V(26, 0, 0), fl=V(0, -1.9, 0), vel=V(0, 1.5, 0))
	a = Biped(f, stance, dict(bite=swing(up, dn, back=.5)), dict(stride=1.9, lift=1.2, bob=.45, sway=.5, twist=10, arms=1.0, lean=4))
	return a, P


def wisp(elite=False):
	"""Irrlicht: Totenschädel in einer zerbrochenen Grablaterne, violette Flamme schlägt oben heraus."""
	f = Figure(6.6)
	f.height = 12
	P = Palette(rim='b48cff', dissolve='c9a0ff')
	flame = P.mat('flame', '2c0c94 4a1ccc 6c34f4 9466ff c6a8ff f4ecff', 0, 1, 1, 0, 1.0)
	core = P.mat('core', '8a5cff b797ff e2d4ff ffffff ffffff ffffff', 0, 1, .6, 0, 1.0)
	iron = P.mat('iron', GOLD if elite else '0b0a18 1f1d3a 3a3860 666592 a6a8cc ecebff', .3, .6, .6, 1)
	bone = P.mat('bone', '2a1c4a 5b4a86 9a8cc0 d2cbe8 f6f2ff ffffff', .25, .7)
	dark = P.mat('dark', '08041a 0e0828 160c3a 1e124c 2a1a66 3a2a80', .2, .6)
	b = f.bone
	b('hips', None, (0, 0, 5), (0, 0, 8))
	b('top', 'hips', (0, 0, 8), (0, 0, 12))
	b('jaw', 'hips', (0, -.6, 5.0), (0, -1.6, 4.6))
	for i in range(3):
		b(f'c{i}', 'hips' if i == 0 else f'c{i-1}', (0, 0, 3.0 - i * 1.0), (0, 0, 2.0 - i * 1.0))
	f.joints = {n: (V(h), V(t)) for n, (_, h, t) in f.bones.items()}

	def lick(v, pose, uv):
		t = float(pose.get('t', 0)) * TAU
		h = np.clip((v[:, 2] - 5) / 5, 0, 1.6)
		vel = V(pose.get('vel', (0, 0, 0)))
		g = float(pose.get('glow', 1))
		o = v.copy()
		o[:, 0] += h ** 1.5 * (.75 * np.sin(t - v[:, 2] * .9 + v[:, 1]) + vel[0])
		o[:, 1] += h ** 1.5 * (.5 * np.cos(t - v[:, 2] * 1.1 + v[:, 0]) + vel[1])
		o[:, 2] += h * (.5 * np.sin(2 * t + v[:, 0] * 2.0) + (g - 1) * 2.2)
		return o
	tongues = [ball((0, .3, 6.4), (2.0, 1.9, 2.3)), tube([(0, .3, 7.5), (.3, .3, 9.6), (-.3, .4, 11.4), (.2, .4, 13.2)], [1.75, 1.35, .75, .06])]
	for a, h, r in ((.9, 11.4, .8), (2.5, 10.6, .75), (4.0, 11.8, .8), (5.4, 10.4, .7), (0, 9.8, .7), (3.2, 9.6, .7)):
		c, s = math.cos(a), math.sin(a)
		tongues.append(tube([(1.2 * c, 1.1 * s + .3, 6.6), (2.1 * c, 1.9 * s + .3, 8.4), (1.7 * c, 1.6 * s + .3, h - 1), (2.3 * c, 2.0 * s + .3, h)], [r, r, r * .5, .05]))
	f.add(flame, ['hips', 'top'], tongues, .5, .19, lick)
	f.add(bone, 'hips', [ball((0, -1.0, 6.6), (1.55, 1.5, 1.6)), ball((0, -1.9, 5.6), (1.0, .8, .75)), ball((.64, -2.35, 6.55), (.5, .6, .5)).cut(), ball((-.64, -2.35, 6.55), (.5, .6, .5)).cut(), ball((0, -2.7, 5.85), (.22, .4, .34)).cut()], .35, .11)
	f.add(dark, 'hips', [ball((0, -1.3, 6.5), (1.3, 1.05, .8))], .2, .15)
	f.add(core, 'hips', [ball((s * .64, -2.18, 6.55), (.3, .28, .3)) for s in (1, -1)], 0, .08)
	f.add(bone, 'jaw', [tube([(math.sin(a) * .85, -1.4 - math.cos(a) * .9, 4.95 - .2 * math.cos(a)) for a in np.linspace(-1.3, 1.3, 7)], .28)] + [spike((x, -2.2 + abs(x) * .3, 4.95), (x, -2.3 + abs(x) * .3, 5.45), .13) for x in (-.5, -.17, .17, .5)], .1, .1)
	# Laterne: Fuß, vier Streben, gebrochener Ring
	f.add(iron, 'hips', [cyl((0, 0, 3.6), (0, 0, 4.3), 2.35, 2.05, .1, 6), cyl((0, 0, 3.0), (0, 0, 3.6), 1.1, 1.8, .1, 6), cyl((0, 0, 2.7), (0, 0, 3.0), .4)], .0, .14)
	bars = []
	for i, a in enumerate((.62, 2.52, 3.8, 5.6)):
		c, s = math.cos(a), math.sin(a)
		top = (8.6, 8.9, 7.4, 8.8)[i]
		bars.append(tube([(2.0 * c, 2.0 * s, 4.1), (2.7 * c, 2.7 * s, 6.2), (2.35 * c, 2.35 * s, top)], [.24, .24, .2]))
		bars.append(spike((2.35 * c, 2.35 * s, top), (3.0 * c, 3.0 * s, top + (2.3 if elite else 1.2)), .42 if elite else .3))
	f.add(iron, 'hips', bars, .05, .12)
	f.add(iron, 'hips', [ring((0, 0, 8.1), (0, 0, 1), 2.45, .22, .8), box((2.1, -1.9, 8.1), (.8, .8, .8)).cut()], 0, .12)
	for i in range(3):
		f.add(iron, f'c{i}', [ring((0, 0, 2.5 - i), (i % 2, 1 - i % 2, 0), .42, .17)], 0, .09)
	if elite:
		f.add(iron, 'hips', [spike((math.cos(a) * 2.1, math.sin(a) * 2.1, 3.9), (math.cos(a) * 3.7, math.sin(a) * 3.7, 3.1), .42) for a in np.arange(6) * TAU / 6], .1, .12)

	class Wisp:
		fig = f
		attacks = dict(shot=1)

		def base(s, t, lean=0, up=0, vel=0, jaw=0, yaw=0):
			c, q = math.cos(TAU * t), math.sin(TAU * t)
			return dict(move=V(.25 * c, 0, 1.6 + .5 * q + up), rot=dict(hips=V(lean, 3 * c, yaw), jaw=V(6 + jaw, 0, 0), c0=V(12 * q - lean, 8 * c, 0), c1=V(14 * q, 10 * c, 0), c2=V(16 * q, 10 * c, 0)), t=t, vel=V(0, vel, 0), halo=.9)

		def idle(s, t):
			return s.base(t)

		def walk(s, t):
			return s.base(t, 20, 0, 1.6)

		def hit(s, t):
			k = math.exp(-t * 7)
			return s.base(t, -32 * k, .4 * k, -1.6 * k, 25 * k, 18 * k)

		def die(s, t):
			k = smooth(t / .45)
			p = s.base(t, 30 * k, -3.4 * k, 0, 20, 60 * k)
			p.update(glow=1.6 * (1 - k) + .2, dissolve=max(0, (t - .15) / .5) * .95)
			return p

		def attack(s, c, u):
			if u < 0:
				k = smooth(1 + u)
				p = s.base((1 + u) * 1.0, -26 * k, 1.2 * k, -1.2 * k, 26 * k)
				p['glow'] = 1 + k
			else:
				k = math.exp(-u * 6)
				p = s.base((u * .9) % 1, 34 * k, -.6 * k, 2.2 * k, 34 * k)
				p['move'] = p['move'] + V(0, -1.6 * k, 0)
				p['glow'] = 1 + 1.2 * k
			return p

		def out(s, p):
			return p
	return Wisp(), P


def guard(elite=False):
	"""Grabwächter: Koloss in Bronzeplatten mit Glockenhelm, Hammer aus einem Grabstein, Grablicht am Gürtel."""
	f = Figure(6.4)
	f.height = 19
	P = Palette(rim='ffb060' if not elite else 'ffd24a', dissolve='ffc070')
	bronze = P.mat('bronze', '1c0c12 4c2018 86441f be7434 eab064 ffeec0', .5, .42, .8, 1.2)
	cloth = P.mat('cloth', '07091a 101a34 1c3050 2f4e70 547a96 90b4c4', .5, .5, 1.2)
	stone = P.mat('stone', '10101e 2a2c40 4c5066 7a8092 adb2b8 e6e6dc', .8, .7, 1.2)
	trim = P.mat('trim', GOLD if elite else IRON, .3, .6, .6, 1.2)
	dark = P.mat('dark', '05050c 0c0c18 141626 1f2236 32364e 50587a', .5, .6)
	wood = P.mat('wood', '100810 2c141c 522622 7d3f2a a96a3c dca468', .4, .6, 1.4)
	eye = P.mat('eye', 'e0641a ff9430 ffbe58 ffe49a ffffff ffffff', 0, 1, .6, 0, 1.0)
	j = humanoid(f, hip=6.6, waist=8.2, neck=14.2, sw=3.9, arm=(3.5, 3.6), hand=1.4, leg=1.6, head=2.6)
	f.add(dark, ['hips', 'spine', 'chest'], [tube([(0, 0, 6.6), (0, 0, 9.6), (0, .2, 12.4)], [2.4, 2.7, 3.2])], .6, .3)
	f.add(bronze, 'chest', [tube([(-2.1, .1, 11.9), (2.1, .1, 11.9)], 2.75), ball((0, -1.3, 11.4), (3.0, 1.9, 2.1)), box((0, 0, 8.2), (6, 6, 1.4)).cut()], .7, .2)
	f.add(bronze, ['spine', 'chest'], [cyl((0, -.1, 8.3 + i * .85), (0, -.1, 9.2 + i * .85), 2.95 + i * .1, 2.7 + i * .1, .1, 0, 1.0) for i in range(2)], 0, .17)
	f.add(trim, 'chest', [ring((0, -2.95, 11.7), (0, 1, .15), 1.0, .2), tube([(0, -3.1, 12.7), (0, -3.25, 10.6)], .19), tube([(-.62, -3.2, 12.0), (.62, -3.2, 12.0)], .19)], 0, .12)
	f.add(trim, 'spine', [ring((0, -.1, 8.2), (0, 0, 1), 2.75, .42, .7), box((0, -2.9, 8.2), (.75, .4, .75), bevel=.15)], 0, .15)
	f.cloth(cloth, 'hips', skirt(0, 8.0, 3.0, 2.7, 3.5, 8, .12), 52, 9, sway(.3), closed=True, cutout=tatter(8, .3, 4))
	for i, a in enumerate((-1.0, 0, 1.0)):
		f.add(bronze, 'hips', [box((math.sin(a) * 2.9, -math.cos(a) * 2.7, 6.4), (.95, .28, 1.6), (0, 0, math.degrees(a)), .15, -.25)], 0, .15)
	f.cloth(cloth, ['chest'], cape(13.2, 3.0, 3.9, 8.5, 2.6, 2.0, .9, 4, .3), 26, 12, sway(.5), cutout=tatter(6, .3, 7))
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(bronze, 'uarm' + n, [ball(a + V(s * .5, 0, .3), (2.15, 2.3, 2.0)), box(a + V(s * .4, 0, -2.1), (4, 4, 1.1)).cut()], .3, .19)
		f.add(bronze, 'uarm' + n, [ball(a + V(s * .75, .1, -.7), (1.95, 2.05, 1.7)), box(a + V(s * .4, 0, -2.9), (4, 4, 1.1)).cut()], .3, .19)
		f.add(trim, 'uarm' + n, [ring(a + V(s * .55, 0, -.75), (s * .3, 0, 1), 2.1, .2)] + [ball(a + V(s * .5, 0, .3) + V(math.sin(q) * 1.6, -math.cos(q) * 1.75, 1.05), .28) for q in (-1.3, -.45, .45, 1.3)], 0, .13)
		f.add(dark, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.35, 1.25, 1.1])], .3, .22)
		f.add(bronze, 'farm' + n, [cyl(b + (c - b) * .2, b + (c - b) * 1.02, 1.35, 1.7, .15, 8)], 0, .17)
		f.add(trim, 'farm' + n, [ring(b + (c - b) * .98, c - b, 1.6, .22)], 0, .13)
		h = j['hand' + n]
		d = unit(h[1] - h[0])
		f.add(dark, 'hand' + n, [ball(h[0] + d * .7, 1.3)] + [ball(h[0] + d * 1.0 + V(0, y, 0) + V(s * .55, 0, 0), .5) for y in (-.8, -.25, .3, .8)], .2, .15)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(dark, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.5, 1.3, 1.1])], .3, .22)
		f.add(bronze, 'shin' + n, [cyl(k + (m - k) * .05, k + (m - k) * .95, 1.35, 1.6, .15, 8), ball(k + V(0, -.6, 0), (1.0, .9, 1.0))], .2, .17)
		q = j['foot' + n][0]
		f.add(dark, 'foot' + n, [tube([q + V(0, .4, 0), q + V(0, -1.6, -.15)], [1.1, 1.0], ((0, 0, 1), .8)), box((q[0], q[1] - .5, -.7), (3, 4, .7)).cut()], .2, .18)
	# Glockenhelm
	z = 14.0
	f.add(bronze, 'head', [cyl((0, -.5, z - .3), (0, -.5, z + .5), 2.35, 1.95, .1), cyl((0, -.5, z + .4), (0, -.5, z + 2.5), 1.9, 1.55, .3), ball((0, -.5, z + 2.5), (1.55, 1.55, 1.1)), box((0, -2.5, z + 1.45), (1.25, .9, .24)).cut(), box((0, -2.6, z + .6), (.2, .9, .9)).cut()], .25, .14)
	f.add(trim, 'head', [ring((0, -.5, z - .15), (0, 0, 1), 2.3, .24), ring((0, -.5, z + 2.3), (0, 0, 1), 1.62, .16), ring((0, -.5, z + 3.9), (1, 0, 0), .5, .2)], 0, .12)
	f.add(eye, 'head', [ball((0, -1.55, z + 1.45), (1.2, .5, .3))], 0, .1)
	# Hammer: Grabstein am Stiel, im Ruhezustand senkrecht in der rechten Hand
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * .7
	up = lambda x, y, zz: h + V(x, y, zz)
	f.add(wood, 'handR', [cyl(up(0, 0, -2.6), up(0, 0, 8.2), .38, .42, .1, 6)], 0, .14)
	f.add(stone, 'handR', [box(up(0, 0, 8.6), (1.75, 2.9, 1.95), bevel=.3), box(up(1.75, 0, 8.6), (.18, 1.5, .28)).cut(), box(up(-1.75, 0, 8.6), (.18, 1.5, .28)).cut(), box(up(1.75, -.5, 8.6), (.18, .28, 1.1)).cut(), box(up(-1.75, -.5, 8.6), (.18, .28, 1.1)).cut()], 0, .18)
	f.add(trim, 'handR', [box(up(0, y, 8.6), (1.98, .32, 2.18), bevel=.12) for y in (-2.2, 2.2)] + [cyl(up(0, 0, 5.9), up(0, 0, 6.7), .8, .8)] + [ball(up(0, 0, -2.7), .6)], 0, .16)
	# Grablicht
	f.add(trim, 'hips', [cyl((3.1, -1.2, 5.2), (3.1, -1.2, 5.5), .75, .6), cyl((3.1, -1.2, 7.1), (3.1, -1.2, 7.7), .75, .15)] + [tube([(3.1 + x, -1.2 + y, 5.4), (3.1 + x, -1.2 + y, 7.2)], .1) for x in (-.5, .5) for y in (-.5, .5)], 0, .11)
	f.add(eye, 'hips', [ball((3.1, -1.2, 6.3), (.45, .45, .75))], 0, .12)
	if elite:
		for s, n in ((1, 'L'), (-1, 'R')):
			a = j['uarm' + n][0]
			f.add(trim, 'uarm' + n, [spike(a + V(s * (.3 + i * .9), y, 1.8 - i * .5), a + V(s * (1.2 + i * 2.2), y * 1.4, 5.0 - i * 1.3), .75, (s * .3, 0, -.2)) for i, y in ((0, 0), (1, -.7), (1, .9))], .1, .14)
		f.add(trim, 'head', [spike((math.sin(a) * 1.5, -.5 - math.cos(a) * 1.5, z + 2.2), (math.sin(a) * 2.3, -.5 - math.cos(a) * 2.3, z + 4.3), .42) for a in np.arange(7) * TAU / 7], 0, .13)
	f.zoom(['head'], (0, -.4, 14), 1.22)
	f.grip = V(0, 0, 2.6)
	stance = dict(hip=V(0, .3, -.5), hipr=V(2, 0, 0), spine=V(3, 0, 4), chest=V(3, 0, 6), head=V(-20, 0, -8), hr=V(2.6, -4.2, 1.0), rr=V(-28, -52, 0), el=V(1, .4, -.5), er=V(-1, .4, -.5), fl=V(.7, -1.0, 0), fr=V(-.7, .8, 0))
	up_ = dict(hip=V(0, 1.0, .4), spine=V(-18, 0, -8), chest=V(-16, 0, -14), head=V(22, 0, 12), hr=V(1.0, 2.4, 8.6), rr=V(-32, 60, 0), fl=V(0, -1.0, 0))
	dn = dict(hip=V(0, -1.6, -1.5), spine=V(20, 0, -4), chest=V(24, 0, -8), head=V(-22, 0, 6), hr=V(.4, -2.0, -.4), rr=V(118, 52, 0), fl=V(0, -1.6, 0), fr=V(0, 1.2, 0), vel=V(0, 1.6, 0))
	return Biped(f, stance, dict(smash=swing(up_, dn, back=.85, hold=.3)), dict(stride=2.0, lift=1.1, bob=.4, sway=.7, twist=7, arms=.3, lean=3), aim=('R',)), P


def nightmare(elite=False):
	"""Alb: schwebender Nachtmahr mit Pferdeschädel, gewundenen Hörnern und Kutte in Magenta."""
	f = Figure(6.4)
	f.height = 20
	P = Palette(rim='ff7ad8', dissolve='ff9ae6')
	robe = P.mat('robe', '16041e 480a48 8c1870 cc3496 f474bc ffc4e0', .5, .5, 1.3)
	lining = P.mat('lining', '06020e 0e0618 1a0a28 2a1038 401a4e 6a2c70', .4, .6)
	bone = P.mat('bone', BONE, .35, .7)
	horn = P.mat('horn', GOLD if elite else '0c0716 241a34 463852 75667a aa9ea2 ece2d4', .4, .5, 1.2, 1)
	trim = P.mat('trim', GOLD, .3, .6, .6, 1.2)
	skin = P.mat('skin', '0a0714 1c1430 322650 54427a 8674aa c2b4dc', .3, .6)
	eye = P.mat('eye', 'e0208c ff4cb0 ff8ad0 ffd0f0 ffffff ffffff', 0, 1, .6, 0, 1.0)
	j = humanoid(f, hip=8.6, waist=10.2, neck=14.4, sw=2.0, arm=(3.9, 4.0), hand=1.7, head=2.4)
	f.add(lining, ['spine', 'chest'], [tube([(0, 0, 9), (0, .1, 13.6)], [1.4, 1.7])], .3, .22)
	f.cloth(robe, ['hips', 'spine'], skirt(0, 11.4, 1.2, 1.35, 4.6, 7, .2, .9, 2.6, 1.5), 72, 18, sway(1.0, 2, .2), closed=True, cutout=tatter(9, .5, 3))
	f.cloth(lining, ['hips', 'spine'], skirt(0, 11.0, .2, 1.2, 3.4, 5, .2, .9, 3.8, 1.4), 60, 16, sway(1.2, 3, .2), closed=True, cutout=tatter(7, .5, 8))
	f.add(robe, ['spine', 'chest'], [tube([(0, 0, 10.6), (0, 0, 13.0)], [1.5, 1.9]), tube([(-1.9, 0, 13.3), (1.9, 0, 13.3)], 1.1)], .6, .19)
	# Kragen aus Stofflappen
	f.cloth(robe, 'chest', lambda u, q: (math.sin(TAU * u) * (1.4 + 2.3 * q), -math.cos(TAU * u) * (1.3 + 1.7 * q) + .2, 14.4 - 1.7 * q ** 1.4 + .16 * math.sin(TAU * u * 8) * q), 48, 7, sway(.15), closed=True, cutout=tatter(10, .35, 5))
	f.add(trim, 'spine', [ring((0, 0, 11.2), (0, 0, 1), 1.55, .24), ball((0, -1.7, 11.2), .5)], .1, .12)
	f.add(eye, 'spine', [ball((0, -2.0, 11.2), .3)], 0, .08)
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(robe, ['uarm' + n, 'farm' + n], [tube([a, b, b + (c - b) * .35], [.95, .85, 1.25]), ball(b + (c - b) * .55, (.9, .9, .9)).cut()], .3, .18)
		f.add(skin, ['farm' + n], [tube([b, c], [.5, .4])], .2, .14)
		claw_hand(f, skin, horn, n, 1.05, long=2.0, curl=-.3)
	# Kapuze und Pferdeschädel
	z = 14.2
	f.add(lining, 'head', [ball((0, .3, z + 1.7), (1.75, 1.8, 2.0)), tube([(0, .2, z - .4), (0, .6, z + 1)], [1.2, 1.4]), ball((0, -1.6, z + 1.6), (1.25, 1.2, 1.4)).cut()], .4, .17)
	f.add(bone, 'head', [tube([(0, -.5, z + 2.3), (0, -1.6, z + 1.7), (0, -3.0, z + .3), (0, -3.5, z - .4)], [1.25, 1.1, .68, .62]), tube([(-1.0, -1.1, z + 2.1), (1.0, -1.1, z + 2.1)], .55),
		ball((1.05, -1.75, z + 1.9), (.5, .6, .5)).cut(), ball((-1.05, -1.75, z + 1.9), (.5, .6, .5)).cut(), ball((.36, -3.95, z - .1), (.2, .4, .36)).cut(), ball((-.36, -3.95, z - .1), (.2, .4, .36)).cut()], .35, .12)
	f.add(eye, 'head', [ball((s * .98, -1.55, z + 1.9), (.32, .34, .3)) for s in (1, -1)], 0, .09)
	f.add(bone, 'jaw', [tube([(.75, -1.0, z + .4), (.45, -2.7, z - .85), (-.45, -2.7, z - .85), (-.75, -1.0, z + .4)], [.35, .3, .3, .35])], .1, .12)
	hs = []
	for s in (1, -1):
		pts = [V(s * (1.0 + 1.9 * math.sin(a * .62)), -.2 + 1.3 * math.sin(a * .9), z + 2.7 + 1.5 * a - .0 * a) for a in np.linspace(0, 3.1, 14)]
		pts = [p + V(s * (-1.1 * max(0, i - 8) * .16), -.10 * max(0, i - 7), 0) for i, p in enumerate(pts)]
		hs.append(tube(pts, [.62 * (1 - i / 14) ** .8 + .06 + .07 * (i % 2) for i in range(14)]))
	f.add(horn, 'head', hs, .05, .13)
	if elite:
		f.add(trim, 'chest', [spike((s * 2.2, y, 13.8), (s * 4.8, y * 1.6, 15.6 - abs(y)), .7, (0, 0, -.4)) for s in (1, -1) for y in (-.7, .7)], .1, .14)
		f.add(trim, 'head', [ring((0, -.6, z + 2.75), (0, -.5, 1), 1.55, .22)], 0, .12)
	# Traumlichter über den Händen
	for n in 'LR':
		h = j['hand' + n]
		f.add(eye, 'hand' + n, [ball(h[1] + unit(h[1] - h[0]) * 1.1, .72)], 0, .13, lambda v, p, uv: v)
	f.zoom(['head', 'jaw'], (0, 0, 14.4), 1.12)
	stance = dict(hipr=V(4, 0, 0), spine=V(6, 0, 0), chest=V(8, 0, 6), head=V(-16, 0, -6), hl=V(1.8, -3.4, 5.0), hr=V(-1.2, -3.6, 2.8), rl=V(-150, 0, 0), rr=V(-135, 0, 0), el=V(1, .4, -.8), er=V(-1, .4, -.8))
	up = dict(spine=V(-12, 0, 0), chest=V(-12, 0, -6), head=V(-6, 0, 6), hl=V(1.2, 1.6, 4.4), hr=V(-1.8, 1.8, 6.6), root=V(0, 0, 1.2), jaw=V(20, 0, 0))
	dn = dict(spine=V(14, 0, 0), chest=V(12, 0, -6), head=V(-12, 0, 0), hl=V(-.8, -2.0, -1.0), hr=V(.6, -2.0, 1.2), rl=V(60, 0, 0), rr=V(50, 0, 0), root=V(0, -.8, -.4), jaw=V(30, 0, 0), vel=V(0, 1.6, 0))
	pt = dict(spine=V(12, 0, 0), chest=V(8, 0, 34), head=V(-10, 0, -30), hr=V(1.2, -3.4, 2.2), hl=V(1.6, 2.6, -1), rr=V(45, 0, 0), root=V(0, -.6, 0), jaw=V(26, 0, 0), vel=V(0, 1.6, 0))
	pu = dict(spine=V(-8, 0, 0), chest=V(-6, 0, -40), head=V(0, 0, 34), hr=V(-1.2, 4.6, 3.6), hl=V(-.8, -1.4, -.5), root=V(0, .6, .5))
	return Biped(f, stance, dict(summon=cast(up, dn), shot=cast(pu, pt)), dict(lean=16), float_=1.6, aim=('L', 'R')), P


def dog(elite=False):
	"""Kirchengrimm: riesiger Totenhund mit Glutmähne, Rippenzeichnung und Kirchenglocke an der Kette."""
	f = Figure(7.4)
	f.height = 16
	P = Palette(rim='ff9a4a', dissolve='ffb050')
	fur = P.mat('fur', '08060e 171422 2a2536 474058 74688a b8a8c0', .75, .55, 1.6)
	mane = P.mat('mane', '05040a 0e0b16 1b1626 2e2638 4c3c50 8a6a78', .7, .5, 1.4)
	fire = P.mat('fire', 'b02a0c e85414 ff8a24 ffc050 fff0a8 ffffff', 0, 1, 1.0, 0, 1.0)
	bone = P.mat('bone', BONE, .3, .7)
	gold = P.mat('gold', GOLD, .3, .6, .6, 1.4)
	iron = P.mat('iron', IRON, .3, .6, .6, 1)
	j = quadruped(f, rear=V(0, 4.4, 7.6), front=V(0, -3.0, 8.8), neck=V(0, -4.8, 10.4), head=V(0, -6.6, 11.6), nose=3.6, hw=1.5, fw=1.9)
	f.add(fur, ['hips', 'spine', 'chest', 'neck'], [tube([(0, 4.6, 7.5), (0, 1.4, 7.7), (0, -2.8, 8.5), (0, -4.8, 10.3), (0, -6.3, 11.3)], [2.0, 1.9, 2.75, 2.1, 1.6]), ball((1.5, 4.3, 7.0), (1.3, 2.1, 1.9)), ball((-1.5, 4.3, 7.0), (1.3, 2.1, 1.9)), ball((1.9, -2.8, 8.2), (1.3, 1.9, 2.3)), ball((-1.9, -2.8, 8.2), (1.3, 1.9, 2.3)), ball((0, .8, 5.6), (1.6, 2.6, .9)).cut()], .9, .22)
	# glühende Rippenspalten
	ribs = []
	for s in (1, -1):
		for i in range(4):
			y = -.6 + i * 1.05
			ribs.append(tube([(s * (1.7 - i * .06), y, 8.7), (s * (2.05 - i * .08), y - .15, 7.8), (s * (1.75 - i * .1), y - .45, 6.9)], [.1, .26, .08]))
	f.add(fire, ['hips', 'spine', 'chest'], ribs, 0, .1)
	# Mähne in zwei Lagen, innen Glut
	r = np.random.default_rng(3)
	tuft, ember = [], []
	for ring_, (y, z, R, L, n) in enumerate(((-2.2, 9.4, 1.9, 3.7, 9), (-3.9, 10.6, 1.8, 3.5, 9), (-5.4, 12.0, 1.3, 2.6, 7))):
		for i in range(n):
			a = (i / (n - 1) - .5) * 4.0
			p = V(math.sin(a) * R, y, z + math.cos(a) * R * .8 - .4)
			q = p + V(math.sin(a) * L * .75, 1.9 + r.random(), math.cos(a) * L * .75 + .4)
			tuft.append(spike(p, q, .85, (0, -.2, .35), n=5))
			if i % 2 == 0:
				ember.append(spike(p + V(math.sin(a) * .3, -.45, .2), q + V(math.sin(a) * .35, -.5, .3), .42, (0, -.2, .4), n=5))
	wave = lambda v, pose, uv: v + np.stack([.25 * np.sin(TAU * float(pose.get('t', 0)) + v[:, 1] * 1.2), .3 * np.cos(TAU * float(pose.get('t', 0)) + v[:, 0]), 0 * v[:, 0]], 1) * np.clip((v[:, 2:3] - 10.5) / 3, 0, 1)
	f.add(mane, ['chest', 'neck'], tuft, .2, .19, wave)
	f.add(fire, ['chest', 'neck'], ember, .1, .16, wave)
	spine_ = [spike((0, y, 9.4 - .0 * y), (0, y + 1.6, 11.2 - .22 * y), .6) for y in (-.6, .9, 2.4, 3.8)]
	f.add(mane, ['hips', 'spine'], spine_, 0, .15)
	# Kopf
	h = j['head'][0]
	f.add(fur, 'head', [ball(h + V(0, -.2, .2), (1.75, 1.8, 1.6)), tube([h + V(0, -1.2, 0), h + V(0, -3.8, -.5)], [1.15, .78]), tube([h + V(-.8, -1.0, .9), h + V(.8, -1.0, .9)], .6), ball(h + V(.95, -1.85, .55), (.5, .55, .32), (0, 0, 20)).cut(), ball(h + V(-.95, -1.85, .55), (.5, .55, .32), (0, 0, -20)).cut()], .5, .14)
	f.add(mane, 'head', [ball(h + V(0, -4.35, -.15), (.5, .4, .36))] + [tube([h + V(s * 1.0, .1, 1.1), h + V(s * 1.9, .7, 2.9), h + V(s * 2.0, 1.2, 4.3)], [.75, .55, .05], ((0, 1, 0), .5)) for s in (1, -1)], .1, .13)
	f.add(fire, 'head', [tube([h + V(s * .65, -1.75, .48), h + V(s * 1.2, -1.35, .78), h + V(s * 1.75, -.6, 1.15)], [.36, .4, .06]) for s in (1, -1)], 0, .09)
	f.add(fur, 'jaw', [tube([h + V(0, -.6, -1.0), h + V(0, -3.3, -1.55)], [.85, .55], ((0, 0, 1), .7))], .3, .14)
	f.add(bone, 'head', [spike(h + V(s * x, -y, -.75), h + V(s * x, -y - .1, -.75 - l), .2) for s in (1, -1) for x, y, l in ((.5, 3.7, 1.2), (.65, 2.9, .6), (.75, 2.2, .7))], 0, .09)
	f.add(bone, 'jaw', [spike(h + V(s * x, -y, -1.3), h + V(s * x, -y - .1, -1.3 + l), .18) for s in (1, -1) for x, y, l in ((.4, 3.4, 1.0), (.5, 2.6, .6))], 0, .09)
	f.add(fire, 'jaw', [ball(h + V(0, -1.8, -1.0), (.5, 1.4, .25))], 0, .12)
	# Beine
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(fur, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.5, .95, .72])], .4, .2)
		f.add(mane, 'farm' + n, [spike(b + V(0, .5, .3), b + V(s * .3, 2.2, -.9), .6), spike(b + V(0, .4, -.8), b + V(s * .2, 1.7, -2.0), .45)], .1, .14)
		f.add(gold, 'farm' + n, [ring(c + (b - c) * .22, b - c, .85, .24)], 0, .12)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(fur, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.6, 1.05, .62])], .4, .2)
		for bone_, q, base in (('hand' + n, c, 1.0), ('foot' + n, m, 2.2)):
			e = V(q[0], q[1] - .5, .55)
			f.add(fur, bone_, [tube([q, e, e + V(0, -.8, 0)], [.65, .75, .85])] + [ball(e + V(x, -1.4, -.05), (.4, .6, .45)) for x in (-.6, 0, .6)], .25, .15)
			f.add(bone, bone_, [spike(e + V(x, -1.7, .0), e + V(x * 1.25, -2.8, -.45), .24) for x in (-.6, 0, .6)], 0, .1)
	T = [f.joints[f'tail{i}'] for i in range(f.tail)]
	f.add(mane, [f'tail{i}' for i in range(f.tail)], [tube([T[0][0] + V(0, -.8, 0), T[0][1], T[1][1], T[2][1]], [.8, .75, .95, .1])] + [spike(T[1][0] + (T[2][1] - T[1][0]) * q, T[1][0] + (T[2][1] - T[1][0]) * q + V(x, 2.4, .6), .55) for q, x in ((.2, .5), (.45, -.5), (.65, .4))], .2, .17)
	f.add(fire, [f'tail{f.tail - 1}'], [spike(T[2][0] + V(0, .3, .8), T[2][1] + V(0, 1.4, 2.0), .5)], 0, .13)
	# Kette und Glocke
	f.add(iron, 'neck', [ring((0, -5.0, 10.2), (0, -.75, .7), 2.35, .32)] + [ball((2.35 * math.cos(a), -5.0 + 1.65 * math.sin(a), 10.2 + 1.75 * math.sin(a)), .48) for a in np.arange(10) * TAU / 10], .05, .15)
	f.add(gold, 'neck', [cyl((0, -7.0, 6.9), (0, -6.8, 8.1), 1.15, .7, .1), ball((0, -6.75, 8.1), .72), ball((0, -7.0, 6.8), .4)], .15, .13)
	f.zoom(['head', 'jaw'], (0, -6.6, 11.4), 1.16)
	stance = dict(neck=V(6, 0, 0), head=V(-10, 0, 0), chest=V(4, 0, 0), hl=V(.3, -.8, 0), hr=V(-.3, .6, 0), jaw=V(4, 0, 0))
	crouch = dict(hip=V(0, 1.6, -1.0), chest=V(16, 0, 0), spine=V(8, 0, 0), neck=V(-6, 0, 0), head=V(-14, 0, 0), jaw=V(12, 0, 0), tail=V(16, 0, 0), hl=V(0, -1, 0), hr=V(0, -1, 0))
	run = dict(hip=V(0, -1.4, .6), spine=V(-6, 0, 0), chest=V(-6, 0, 0), neck=V(14, 0, 0), head=V(-8, 0, 0), jaw=V(30, 0, 0), hl=V(0, -3.4, 1.4), hr=V(0, -2.6, .6), fl=V(0, 3.0, 1.2), fr=V(0, 2.2, .6), hpl=V(-30, 0, 0), fpl=V(60, 0, 0), fpr=V(50, 0, 0), tail=V(-24, 0, 0))
	gather = dict(hip=V(0, 0, 1.0), spine=V(10, 0, 0), chest=V(8, 0, 0), neck=V(4, 0, 0), jaw=V(24, 0, 0), hl=V(0, 2.8, 1.2), hr=V(0, 2.0, .8), fl=V(0, -3.0, .8), fr=V(0, -2.2, .6), tail=V(-10, 0, 0))
	rear = dict(hip=V(0, 1.4, -.6), hipr=V(-16, 0, 0), chest=V(-12, 0, 0), neck=V(-18, 0, 0), head=V(12, 0, 0), jaw=V(38, 0, 0), hl=V(0, -.6, 3.4), hr=V(0, 0, 2.2))
	snap = dict(hip=V(0, -2.4, -.6), chest=V(14, 0, 0), neck=V(24, 0, 0), head=V(-16, 0, 0), jaw=V(-2, 0, 0), hl=V(0, -2.4, 0), hr=V(0, -1.6, 0), tail=V(-14, 0, 0))
	air = dict(root=V(0, 0, 5.0), hipr=V(-12, 0, 0), spine=V(-4, 0, 0), neck=V(8, 0, 0), jaw=V(36, 0, 0), hl=V(0, -3.0, 2.6), hr=V(0, -2.4, 1.8), fl=V(0, 2.6, .6), fr=V(0, 2.0, .2), fpl=V(50, 0, 0), fpr=V(50, 0, 0), tail=V(-20, 0, 0))
	land = dict(hip=V(0, -.4, -1.9), chest=V(12, 0, 0), neck=V(8, 0, 0), head=V(-10, 0, 0), jaw=V(26, 0, 0), hl=V(.8, -1.8, 0), hr=V(-.8, -1.8, 0), tail=V(10, 0, 0))
	howl = dict(hip=V(0, 1.0, -.8), chest=V(-14, 0, 0), neck=V(-44, 0, 0), head=V(-30, 0, 0), jaw=V(34, 0, 0), tail=V(14, 0, 0), hl=V(0, -.8, 0))
	atk = dict(charge=[(-1, {}), (-.4, crouch), (-.06, crouch), (.05, run), (.15, gather), (.25, run), (.36, gather), (.44, land), (.78, {})],
		bite=swing(rear, snap, back=.6, hold=.14),
		leap=[(-1, {}), (-.62, crouch), (-.5, crouch), (-.36, air), (-.12, air), (0, land), (.2, land), (.7, {})],
		howl=[(-1, {}), (-.5, crouch), (-.15, crouch), (0, howl), (.5, howl), (.9, {})])
	return Quad(f, stance, atk, dict(stride=2.8, lift=1.7)), P


def count(elite=False):
	"""Graf Severin von Rabenau: weißes Haar, blutroter Umhang mit hohem Zackenkragen, goldene Klauen."""
	f = Figure(7.8)
	f.height = 21
	P = Palette(rim='ff4a6a', dissolve='ff4060')
	red = P.mat('red', '20040f 5c0820 a01030 dc2440 ff6058 ffb498', .5, .5, 1.2)
	black = P.mat('black', '05050c 0e0e1a 1a1a2c 2c2c46 4c4e70 8a90b4', .5, .5, .9, .6)
	gold = P.mat('gold', GOLD, .3, .6, .6, 1.4)
	skin = P.mat('skin', '241a36 5e4e70 a090a8 dccfd4 fff4ec ffffff', .2, .8, .7)
	hair = P.mat('hair', '1c1c36 484c70 8086a8 bcc2d6 eef2f8 ffffff', .5, .5, 1.3)
	eye = P.mat('eye', 'd00828 ff1c3c ff4c5a ff9a90 ffffff ffffff', 0, 1, .5, 0, 1.0)
	white = P.mat('white', '2a2440 6a6488 aaa6c0 e0dce6 ffffff ffffff', .4, .6)
	j = humanoid(f, hip=10.0, waist=11.6, neck=16.4, sw=2.3, arm=(3.8, 3.7), hand=1.6, leg=1.0, head=2.4)
	f.add(black, ['hips', 'spine', 'chest'], [tube([(0, 0, 10.0), (0, 0, 11.8), (0, 0, 14.6)], [1.5, 1.35, 1.95]), tube([(-2.1, 0, 15.2), (2.1, 0, 15.2)], 1.05)], .7, .2)
	f.add(red, ['spine', 'chest'], [ball((0, -1.15, 13.6), (1.15, .95, 2.1))], .2, .15)
	f.add(white, 'chest', [ball((0, -1.75, 15.5), (.75, .5, .5)), spike((0, -1.9, 15.4), (0, -2.15, 13.6), .6, flat=((0, 1, 0), .5))], .2, .12)
	f.add(gold, ['spine', 'chest'], [tube([(s * 1.3, -1.4, 15.3), (s * 1.15, -1.95, 13.6), (s * .5, -1.75, 11.9)], .2) for s in (1, -1)] + [ring((0, 0, 11.5), (0, 0, 1), 1.45, .24)], .05, .12)
	f.add(eye, 'chest', [ball((0, -2.25, 15.2), (.36, .3, .44))], 0, .09)
	# Rockschöße
	f.cloth(black, 'hips', skirt(0, 11.4, 4.6, 1.45, 3.0, 6, .14, .9, .9), 56, 12, sway(.45), closed=True, cutout=lambda u: .35 + .65 * min(1, abs(((u + .5) % 1) - .5) * 4.5))
	for s, n in ((1, 'L'), (-1, 'R')):
		a, b = j['uarm' + n]
		c = j['farm' + n][1]
		f.add(black, ['uarm' + n, 'farm' + n], [tube([a, b, c], [1.0, .75, .6])], .3, .18)
		f.add(gold, 'uarm' + n, [ball(a + V(s * .35, 0, .45), (1.35, 1.35, .75)), box(a + V(0, 0, -.6), (3, 3, .7)).cut(), spike(a + V(s * .9, 0, .6), a + V(s * 2.9, .2, 1.7), .55)], .2, .13)
		f.add(red, 'farm' + n, [cyl(b + (c - b) * .35, b + (c - b) * 1.05, .85, 1.35, .1), cyl(b + (c - b) * .9, b + (c - b) * 1.2, 1.0, 1.1).cut()], 0, .13)
		f.add(white, 'farm' + n, [ball(c, (.85, .85, .5))], 0, .13)
		claw_hand(f, skin, gold, n, .95, long=1.9, curl=.2)
		g, k = j['thigh' + n]
		m = j['shin' + n][1]
		f.add(black, ['thigh' + n, 'shin' + n], [tube([g, k, m], [1.15, .85, .65])], .3, .18)
		f.add(gold, 'shin' + n, [ring(k + (m - k) * .15, m - k, .92, .18), spike(k + V(0, -.8, -.2), k + V(0, -1.3, 1.3), .4)], .05, .12)
		q = j['foot' + n][0]
		f.add(black, 'foot' + n, [tube([q + V(0, .3, 0), q + V(0, -1.2, -.4), q + V(0, -2.2, -.5)], [.7, .6, .25])], .2, .14)
	# Umhang außen rot, innen schwarz
	f.cloth(red, ['chest'], cape(16.2, 3.0, 7.4, 15.6, 1.7, 3.6, 2.2, 5, .6), 70, 24, sway(1.0, 1.2, .1), cutout=tatter(8, .22, 4), inner=black)
	# Zackenkragen
	collar = lambda u, q: (math.sin((u - .5) * 4.2) * (1.7 + 3.2 * q), .45 + math.cos((u - .5) * 4.2) * (1.4 + 1.9 * q), 15.4 + q * (5.0 + 2.6 * abs(2 * u - 1)))
	f.cloth(red, 'chest', collar, 60, 9, cutout=lambda u: .70 + .30 * abs(((u * 6) % 2) - 1), inner=black)
	# Kopf
	z = 16.4
	f.add(skin, 'head', [ball((0, -.35, z + 1.75), (1.2, 1.35, 1.45)), ball((0, -.85, z + .75), (.8, .85, .75)), spike((0, -1.6, z + 1.6), (0, -2.15, z + 1.15), .3), tube([(0, 0, z - .6), (0, -.1, z + .6)], .62)] + [spike((s * 1.1, -.2, z + 1.6), (s * 2.1, .5, z + 2.6), .38) for s in (1, -1)], .3, .11)
	f.add(black, 'head', [tube([(s * .2, -1.62, z + 1.95), (s * .95, -1.35, z + 2.3)], [.16, .13]) for s in (1, -1)] + [tube([(-.4, -1.6, z + .72), (.4, -1.6, z + .72)], .08)], 0, .08)
	f.add(eye, 'head', [ball((s * .52, -1.55, z + 1.72), (.3, .2, .17)) for s in (1, -1)], 0, .07)
	hs = [ball((0, .15, z + 2.2), (1.42, 1.5, 1.3)), ball((0, -1.7, z + 1.35), (1.12, 1.3, 1.45)).cut()]
	for i in range(11):
		a = -2.5 + i * .5
		p = V(math.sin(a) * 1.1, math.cos(a) * 1.1 + .2, z + 2.2)
		hs.append(spike(p, p + V(math.sin(a) * .8, math.cos(a) * .6 + .7, -3.4 - .5 * (i % 3)), .62, (math.sin(a) * .3, .2, .3), n=6))
	hs += [spike((0, -1.1, z + 2.8), (s * 1.35, -1.3, z + 1.0), .34, (s * .4, -.2, .3)) for s in (1, -1)]
	f.add(hair, 'head', hs, .2, .14)
	f.add(gold, 'head', [spike((math.sin(a) * 1.35, -math.cos(a) * 1.4 + .05, z + 3.0), (math.sin(a) * 1.6, -math.cos(a) * 1.7, z + 4.5 - abs(a) * .5), .27) for a in (-1.5, -.75, 0, .75, 1.5)] + [tube([(math.sin(a) * 1.4, -math.cos(a) * 1.45 + .05, z + 3.0) for a in np.linspace(-1.8, 1.8, 9)], .17)], .05, .11)
	f.add(eye, 'head', [ball((0, -1.55, z + 3.15), (.24, .2, .3))], 0, .08)
	f.zoom(['head'], (0, 0, 16.4), 1.14)
	stance = dict(hip=V(0, 0, -.1), chest=V(-3, 0, 10), head=V(-10, 0, -10), hl=V(1.6, -1.6, 3.4), hr=V(-.4, -.5, .4), rl=V(-120, 0, 0), rr=V(-8, 0, 0), fl=V(.3, -1.1, 0), fr=V(-.3, .9, 0), el=V(1, .5, -.5), er=V(-1, .6, 0))
	up = dict(hip=V(0, .6, -.5), spine=V(-10, 0, -14), chest=V(-8, 0, -34), head=V(4, 0, 40), hr=V(-1.4, .8, 6.8), hl=V(-1.0, -.6, 0), rr=V(-150, 0, 0), vel=V(0, -.6, 0))
	dn = dict(hip=V(0, -2.4, -1.4), spine=V(16, 0, 16), chest=V(12, 0, 30), head=V(-16, 0, -38), hr=V(3.4, -3.6, .6), hl=V(1.4, 2.8, -1.2), rr=V(30, 0, 0), rl=V(40, 0, 0), fl=V(0, -2.2, 0), fr=V(0, 1.2, 0), fpr=V(30, 0, 0), vel=V(0, 3.0, 0))
	dn2 = dict(hip=V(0, -2.8, -1.4), spine=V(14, 0, -14), chest=V(10, 0, -40), head=V(-12, 0, 42), hl=V(-4.0, -3.2, -2.6), hr=V(-1.8, 2.8, 2.0), rl=V(120, 0, 0), rr=V(-60, 0, 0), fl=V(0, -2.2, 0), fr=V(0, 1.2, 0), vel=V(0, 2.4, 0))
	claws = [(-1, {}), (-.35, up), (-.08, up), (0, mix(up, dn, .5)), (.05, dn), (.22, dn), (.33, dn2), (.52, dn2), (.64, dn), (.85, dn), (1.18, {})]
	wide = dict(hip=V(0, .4, .2), spine=V(-10, 0, 0), chest=V(-14, 0, -10), head=V(-8, 0, 10), hl=V(1.6, 1.6, 4.0), hr=V(-2.6, -.8, 7.0), rl=V(-20, 0, 0), rr=V(-150, 0, 0), root=V(0, 0, 1.2), vel=V(0, -1.2, 0))
	burst = dict(spine=V(6, 0, 0), chest=V(4, 0, -10), head=V(-6, 0, 10), hl=V(3.6, -.6, -.2), hr=V(-3.8, -1.2, 3.4), rl=V(90, 0, 0), rr=V(-60, 0, 0), root=V(0, 0, 1.0), vel=V(0, 3.4, 0))
	fan0 = dict(chest=V(-4, 0, -50), head=V(0, 0, 50), hl=V(-3.8, .4, -1.5), hr=V(-1, 1.5, 1), rl=V(60, 0, 0))
	fan1 = dict(hip=V(0, -.8, -.4), spine=V(8, 0, 0), chest=V(6, 0, 26), head=V(-10, 0, -26), hl=V(2.0, -2.6, .2), hr=V(-1.2, 1.5, 0), rl=V(45, 0, 0), vel=V(0, 2.2, 0))
	wrap = dict(hip=V(0, .2, -1.6), spine=V(18, 0, 0), chest=V(22, 0, -10), head=V(16, 0, 10), hl=V(-4.6, -2.6, .4), hr=V(3.2, -4.0, 4.0), vel=V(0, -2.8, 0))
	hold = [(-1, {}), (-.4, wide), (-.05, wide), (.06, burst), (1.3, burst), (1.75, {})]
	atk = dict(blink=[(-1, {}), (-.3, wrap), (-.05, wrap), (.05, burst), (.25, burst), (.8, {})], claws=claws, fan=cast(fan0, fan1), summon=cast(wide, burst, 1.1, .4), spiral=hold)
	b = Biped(f, stance, atk, dict(stride=2.3, lift=.8, bob=.2, sway=.15, twist=5, arms=.7, lean=6), aim=('L', 'R'))
	return b, P
