"""Skelette, Posen und Bewegungen. Eine Pose ist ein flaches Dict aus Vektoren, dadurch lässt sich alles mischen."""
import math
import numpy as np
from forge import Figure, V, euler, unit

TAU = 2 * math.pi


def smooth(t):
	t = min(1.0, max(0.0, t))
	return t * t * (3 - 2 * t)


def mix(a, b, w):
	out = {}
	for k in set(a) | set(b):
		x, y = a.get(k), b.get(k)
		if x is None:
			x = np.zeros_like(V(y)) if np.ndim(y) else 0.0
		if y is None:
			y = np.zeros_like(V(x)) if np.ndim(x) else 0.0
		out[k] = V(x) * (1 - w) + V(y) * w if np.ndim(x) or np.ndim(y) else x * (1 - w) + y * w
	return out


def plus(a, d, w=1.0):
	out = dict(a)
	for k, y in d.items():
		x = out.get(k)
		if np.ndim(y):
			out[k] = (V(x) if x is not None else 0) + V(y) * w
		else:
			out[k] = (x if x is not None else 0.0) + y * w
	return out


def keys(track, t):
	"""track: [(Zeit, Zuwachs-Pose)], weich dazwischen."""
	if t <= track[0][0]:
		return track[0][1]
	for (a, p), (b, q) in zip(track, track[1:]):
		if t <= b:
			w = (t - a) / (b - a)
			return mix(p, q, smooth(w))
	return track[-1][1]


def humanoid(fig, hip=8.6, waist=10.3, neck=14.6, sw=2.3, arm=(3.4, 3.3), leg=1.05, hand=1.6, head=2.4):
	"""Zweibeiner. Maße als Attribute auf fig für die Modellierung."""
	b = fig.bone
	b('hips', None, (0, 0, hip), (0, 0, hip + 1.2))
	b('spine', 'hips', (0, 0, waist - .5), (0, 0, waist + 1.8))
	b('chest', 'spine', (0, 0, waist + 1.5), (0, 0, neck - .6))
	b('head', 'chest', (0, 0, neck), (0, -.3, neck + head))
	b('jaw', 'head', (0, -.4, neck + head * .45), (0, -1.6, neck + head * .1))
	sh = neck - 1.0
	for s, n in ((1, 'L'), (-1, 'R')):
		S = V(s * sw, 0, sh)
		E = S + V(s * .5, .25, -.84) * arm[0]
		W = E + V(s * .3, -.25, -.92) * arm[1]
		b('uarm' + n, 'chest', S, E)
		b('farm' + n, 'uarm' + n, E, W)
		b('hand' + n, 'farm' + n, W, W + unit(W - E) * hand)
		h = V(s * leg, 0, hip - .2)
		k = V(s * (leg + .15), -.35, hip * .5 + .1)
		a = V(s * (leg + .2), .15, .9)
		b('thigh' + n, 'hips', h, k)
		b('shin' + n, 'thigh' + n, k, a)
		b('foot' + n, None, a, a + V(0, -2, -.6))
	j = fig.joints = {n: (V(h), V(t)) for n, (_, h, t) in fig.bones.items()}
	fig.kind = 'biped'
	fig.rest = dict(hip=V(0, 0, 0), hipr=V(0, 0, 0), spine=V(0, 0, 0), chest=V(0, 0, 0), head=V(0, 0, 0), jaw=V(0, 0, 0),
		hl=j['handL'][0], hr=j['handR'][0], el=V(.5, 1, -.2), er=V(-.5, 1, -.2),
		fl=j['footL'][0], fr=j['footR'][0], fpl=V(0, 0, 8), fpr=V(0, 0, -8), kl=V(.25, -1, 0), kr=V(-.25, -1, 0),
		rl=V(0, 0, 0), rr=V(0, 0, 0))
	return j


def drive(fig, p, aim=()):
	"""Flache Pose -> Eingabe für Figure.solve. aim: Hände ('L', 'R'), die frei gedreht werden statt dem Unterarm zu folgen."""
	out = dict(p)
	rot = {}
	if fig.kind == 'biped':
		rot = {'hips': p['hipr'], 'spine': p['spine'], 'chest': p['chest'], 'head': p['head'], 'jaw': p['jaw']}
		root = V(p.get('root', (0, 0, 0)))
		out['move'] = V(p['hip']) + root
		if getattr(fig, 'grip', None) is not None:	 # linke Hand greift den Schaft der Waffe in der rechten
			p = dict(p, hl=V(p['hr']) + euler(*p['rr']) @ V(fig.grip) + V(p.get('gl', (0, 0, 0))))
		ik = {}
		for n, h, e, f, k in (('L', 'hl', 'el', 'fl', 'kl'), ('R', 'hr', 'er', 'fr', 'kr')):
			ik[('uarm' + n, 'farm' + n)] = (p[h], p[e], 'chest', V(0, 1, 0))
			ik[('thigh' + n, 'shin' + n)] = (V(p[f]) + root, p[k], None, V(0, -1, 0))
		out['aim'] = {'hand' + n: (p['r' + n.lower()], 'chest') for n in aim}
		for n in 'LR':
			if n not in aim:
				rot['hand' + n] = p['r' + n.lower()]
		# Füße sind Wurzelknochen: Lage direkt setzen
		out['feet'] = {'foot' + n: (V(p['f' + n.lower()]) + root, p['fp' + n.lower()]) for n in 'LR'}
		out['ik'] = ik
	for k, v in p.items():
		if k.startswith('b_'):
			rot[k[2:]] = v
	out['rot'] = rot
	return out


# Figure.solve kennt nur einen Wurzelknochen mit 'move'; Füße und freie Teile bekommen hier ihre Lage.
_solve = Figure.solve


def solve(self, pose):
	R, H = _solve(self, pose)
	for b, (at, e) in pose.get('feet', {}).items():
		R[b], H[b] = euler(*e), V(at)
		if pose.get('snap'):	# Reicht das Bein nicht so weit, bleibt der Fuß trotzdem dran.
			low = b.replace('hand', 'farm').replace('foot', 'shin')
			_, h, t = self.bones[low]
			H[b] = H[low] + R[low] @ (t - h)
	return R, H


Figure.solve = solve


# ------------------------------------------------------------------ Bewegungen für Zweibeiner
class Biped:
	"""stance: Grundhaltung. attacks: Clip -> Schlüsselbilder (Ausholen -1..0, danach Sekunden)."""
	walk_style = dict(stride=2.4, lift=1.3, bob=.35, sway=.25, twist=7, arms=1.3, lean=6)
	float_ = 0.0

	def __init__(self, fig, stance, attacks, walk=None, float_=0.0, aim=(), breathe=1.0, death=None):
		self.fig, self.attacks, self.float_, self.aim, self.breathe = fig, attacks, float_, aim, breathe
		self.stance = plus(fig.rest, stance)
		self.w = dict(self.walk_style, **(walk or {}))
		self.death = death

	def idle(self, t, p=None):
		s, c = math.sin(TAU * t), math.cos(TAU * t)
		b = self.breathe
		d = dict(hip=V(0, 0, -.14 * s * b), chest=V(-1.8 * s * b, 0, 1.2 * c * b), head=V(1.5 * c * b, 0, -1.5 * s * b),
			hl=V(.05 * c, 0, .22 * s) * b, hr=V(-.05 * c, 0, .22 * math.sin(TAU * t + .7)) * b)
		if self.float_:
			d['root'] = V(0, 0, self.float_ + .45 * s)
		q = plus(p or self.stance, d)
		q['t'] = t
		return q

	def walk(self, t):
		w, q = self.w, dict(self.stance)
		if self.float_:
			q = self.idle(t)
			q = plus(q, dict(spine=V(w['lean'], 0, 0), head=V(-w['lean'] * .7, 0, 0), vel=V(0, 1.6, 0)))
			return q
		for n, ph in (('l', 0.0), ('r', .5)):
			u = (t + ph) % 1.0
			if u < .55:	 # Stand: Fuß wandert nach hinten
				k = u / .55
				y, z, pit = -w['stride'] * (1 - 2 * k), 0.0, -14 * max(0, 1 - k * 6) + 35 * max(0, k * 4 - 3)
			else:
				k = (u - .55) / .45
				y, z, pit = w['stride'] * (1 - 2 * smooth(k)), w['lift'] * math.sin(math.pi * k), 35 * (1 - k) - 14 * k
			q = plus(q, {'f' + n: V(0, y, z), 'fp' + n: V(pit, 0, 0)})
		s, c = math.sin(TAU * t), math.cos(TAU * t)
		q = plus(q, dict(hip=V(w['sway'] * -c, 0, w['bob'] * math.cos(2 * TAU * t + 2.2) - w['bob']), hipr=V(0, 0, -w['twist'] * c), chest=V(0, 0, w['twist'] * 1.7 * c),
			spine=V(w['lean'], 0, 0), head=V(-w['lean'] * .8, 0, -w['twist'] * .7 * c),
			hl=V(0, w['arms'] * c, .2 * s), hr=V(0, -w['arms'] * c, -.2 * s), vel=V(0, 1.2, 0)))
		q['t'] = t
		return q

	def hit(self, t):
		k = math.exp(-t * 7) * min(1, t * 40 + .5)
		q = self.idle(0)
		return plus(q, dict(hip=V(0, .9, -.5), spine=V(-16, 0, 10), chest=V(-14, 0, 12), head=V(-22, 8, -14), hl=V(.9, -.3, 1.3), hr=V(-.9, -.3, .9), jaw=V(18, 0, 0), vel=V(0, -1.8, 0)), k)

	def die(self, t):
		a, b = smooth(t / .22), smooth((t - .12) / .4)
		q = self.idle(0)
		if self.float_:
			q = plus(q, dict(root=V(0, .8, -self.float_ * .6), spine=V(-25, 0, 0), chest=V(-20, 0, 0), head=V(-35, 0, 0), hl=V(1.5, 0, 2), hr=V(-1.5, 0, 2)), a)
		else:
			q = plus(q, dict(hip=V(0, 1.2, -1.2), spine=V(-18, 0, 8), chest=V(-14, 0, 6), head=V(-28, 0, 0), hl=V(1.2, -.5, 1.8), hr=V(-1.2, -.5, 1.6)), a * (1 - b))
			h = self.fig.joints['hips'][0][2]
			q = plus(q, dict(hip=V(0, -.4, -h * .52), hipr=V(12, 0, 0), spine=V(24, 6, 0), chest=V(22, 5, 0), head=V(28, 10, 0), fl=V(.3, 1.6, .2), fr=V(-.3, 2.2, .2), fpl=V(48, 0, 0), fpr=V(48, 0, 0), hl=V(.2, .4, -1.5), hr=V(-.2, .4, -1.5)), b)
		q['dissolve'] = max(0.0, (t - .2) / .5) * .95
		q['glow'] = max(.3, 1 - t * 1.2)
		return q

	def attack(self, clip, u):
		"""u: -1..0 Ausholen, > 0 Sekunden seit dem Auslösen."""
		q = self.idle(0 if u < 0 else (u * .8) % 1.0)
		d = keys(self.attacks[clip], u)
		q = plus(q, d)
		q['glow'] = 1 + (smooth(1 + u) * .9 if u < 0 else .9 * math.exp(-u * 5))
		return q

	def out(self, p):
		return drive(self.fig, p, self.aim)


def cast(raise_, throw, back=.8, hold=.18):
	"""Beschwören: langsam heben, dann stoßen."""
	return [(-1, {}), (-.45, mix({}, raise_, .8)), (-.05, raise_), (0, mix(raise_, throw, .4)), (.06, throw), (.06 + hold, mix(throw, {}, .15)), (back, {})]


def swing(top, hit, after=None, hold=.10, back=.55):
	"""Ausholen -> Schlag -> kurz halten -> zurück."""
	return [(-1, {}), (-.35, top), (-.08, top), (0, mix(top, hit, .45)), (.05, hit), (.05 + hold, after or hit), (back, {})]


# ------------------------------------------------------------------ Stoff
def sway(amount=.7, waves=2.0, lift=0.0, power=1.4, lag=.5):
	"""Saum schwingt und weht gegen die Bewegungsrichtung (pose['vel'])."""
	def fn(v, pose, uv):
		t = float(pose.get('t', 0))
		vel = V(pose.get('vel', (0, 0, 0)))
		q = uv[:, 1] ** power
		a = TAU * (t + uv[:, 0] * waves - uv[:, 1] * lag)
		out = v.copy()
		out[:, 0] += q * amount * np.sin(a) + q * vel[0]
		out[:, 1] += q * amount * .7 * np.cos(a * 1.0 + .6) + q * vel[1]
		out[:, 2] += q * (lift + .35 * np.hypot(vel[0], vel[1])) + q * amount * .25 * np.sin(a + 1.9)
		return out
	return fn


def tatter(n, depth=.3, seed=0, jag=2):
	"""Zerfetzter Saum: spitze Zungen."""
	r = np.random.default_rng(seed)
	d = r.uniform(.35, 1, n + 1) * depth
	d[n] = d[0]

	def fn(u):
		x = u * n
		i = int(x) % n
		f = x - int(x)
		w = d[i] * (1 - f) + d[(i + 1) % n] * f
		return 1 - w * abs(1 - ((x * jag) % 2.0)) - .25 * d[i]
	return fn


def skirt(cx, top, bottom, r0, r1, folds=7, fold=.12, squash=.85, back=0.0, power=1.0):
	"""Rock oder Kutte als Kegel mit Falten; back schiebt den Saum nach hinten."""
	def fn(u, q):
		a = -TAU * u
		r = r0 + (r1 - r0) * q ** power
		r *= 1 + fold * q ** .7 * math.sin(a * folds)
		return (cx + r * math.sin(a), r * squash * -math.cos(a) + back * q * q, top + (bottom - top) * q)
	return fn


def cape(top, width0, width1, length, y0=1.0, flare=1.5, wrap=.9, folds=5, fold=.25):
	"""Umhang am Rücken, u quer."""
	def fn(u, q):
		s = 2 * u - 1
		w = width0 + (width1 - width0) * q
		x = s * w
		y = y0 + flare * q - wrap * (1 - .5 * q) * s * s * 1.6 + fold * q * math.sin(s * math.pi * folds)
		return (x, y, top - length * q - .5 * s * s * (1 - q))
	return fn


# ------------------------------------------------------------------ Vierbeiner
def quadruped(fig, rear=V(0, 4.6, 8.2), front=V(0, -3.6, 8.8), neck=V(0, -5.6, 10.6), head=V(0, -7.6, 12.2), nose=3.4, hw=1.5, fw=1.7, tail=None, paw=1.0):
	b = fig.bone
	b('hips', None, rear, rear + V(0, -2.5, .2))
	b('spine', 'hips', (rear + front) / 2, front)
	b('chest', 'spine', front, neck)
	b('neck', 'chest', neck, head)
	b('head', 'neck', head, head + V(0, -nose, -.6))
	b('jaw', 'head', head + V(0, -.4, -.7), head + V(0, -nose, -1.4))
	tail = tail or [rear + V(0, 1.2, .6), rear + V(0, 3.6, 1.6), rear + V(0, 5.8, 3.4), rear + V(0, 7.4, 5.6)]
	for i, (p, q) in enumerate(zip(tail, tail[1:])):
		b(f'tail{i}', 'hips' if i == 0 else f'tail{i - 1}', p, q)
	fig.tail = len(tail) - 1
	for s, n in ((1, 'L'), (-1, 'R')):
		S = front + V(s * fw, .2, -.6)
		W = V(s * (fw + .2), front[1] - .3, paw)
		E = (S + W) / 2 + V(s * .15, 1.0, .2)
		b('uarm' + n, 'chest', S, E)
		b('farm' + n, 'uarm' + n, E, W)
		b('hand' + n, None, W, W + V(0, -1.5, -.6))
		h = rear + V(s * hw, 0, -.4)
		a = V(s * (hw + .3), rear[1] + 1.1, paw + 1.2)
		k = (h + a) / 2 + V(s * .3, -1.7, .4)
		b('thigh' + n, 'hips', h, k)
		b('shin' + n, 'thigh' + n, k, a)
		b('foot' + n, None, a, a + V(0, -1.5, -1.6))
	j = fig.joints = {n: (V(h), V(t)) for n, (_, h, t) in fig.bones.items()}
	fig.kind = 'quad'
	z = lambda: V(0, 0, 0)
	fig.rest = dict(hip=z(), hipr=z(), spine=z(), chest=z(), neck=z(), head=z(), jaw=z(), tail=z(),
		hl=j['handL'][0], hr=j['handR'][0], fl=j['footL'][0], fr=j['footR'][0], hpl=z(), hpr=z(), fpl=z(), fpr=z())
	return j


class Quad:
	walk_style = dict(stride=2.6, lift=1.5, bob=.4)

	def __init__(self, fig, stance, attacks, walk=None):
		self.fig, self.attacks = fig, attacks
		self.stance = plus(fig.rest, stance)
		self.w = dict(self.walk_style, **(walk or {}))

	def idle(self, t):
		s, c = math.sin(TAU * t), math.cos(TAU * t)
		q = plus(self.stance, dict(hip=V(0, 0, .10 * s), chest=V(1.2 * s, 0, 0), neck=V(2.0 * c, 0, 1.5 * s), head=V(-1.5 * s, 0, 2 * c), tail=V(3 * c, 0, 9 * s), jaw=V(3 + 3 * s, 0, 0)))
		q['t'] = t
		return q

	def walk(self, t):
		w, q = self.w, dict(self.stance)
		for h, p, ph in (('hl', 'hpl', 0), ('hr', 'hpr', .5), ('fl', 'fpl', .55), ('fr', 'fpr', .05)):
			u = (t + ph) % 1.0
			if u < .5:
				y, z, pit = -w['stride'] * (1 - 4 * u), 0, 0
			else:
				k = (u - .5) * 2
				y, z, pit = w['stride'] * (1 - 2 * smooth(k)), w['lift'] * math.sin(math.pi * k), 40 * math.sin(math.pi * k)
			q = plus(q, {h: V(0, y, z), p: V(pit, 0, 0)})
		s, c = math.sin(TAU * t), math.cos(TAU * t)
		q = plus(q, dict(hip=V(.2 * s, 0, w['bob'] * math.sin(2 * TAU * t)), hipr=V(0, 0, 4 * s), chest=V(2 * math.cos(2 * TAU * t), 0, -7 * s), neck=V(4 * math.sin(2 * TAU * t), 0, 2 * s), tail=V(0, 0, 14 * s), vel=V(0, .8, 0)))
		q['t'] = t
		return q

	def hit(self, t):
		k = math.exp(-t * 7) * min(1, t * 40 + .5)
		return plus(self.idle(0), dict(hip=V(.3, .9, -.6), chest=V(-6, 8, 12), neck=V(-14, 10, 18), head=V(-12, 10, 18), jaw=V(20, 0, 0), tail=V(-20, 0, 25)), k)

	def die(self, t):
		a, b = smooth(t / .2), smooth((t - .1) / .4)
		h = self.fig.joints['hips'][0][2]
		q = plus(self.idle(0), dict(hip=V(0, .8, .6), chest=V(-14, 0, 0), neck=V(-26, 0, 0), jaw=V(30, 0, 0)), a * (1 - b))
		q = plus(q, dict(hip=V(1.0, 0, -h * .62), hipr=V(0, 24, 0), chest=V(6, 6, 0), neck=V(40, 0, 14), head=V(6, 0, 10), jaw=V(10, 0, 0), tail=V(26, 0, 10), hl=V(1.6, -1.5, 0), hr=V(-.4, -2, 0), fl=V(1.4, -1, 0), fr=V(-.6, 1.4, 0)), b)
		q['dissolve'] = max(0.0, (t - .2) / .5) * .95
		q['glow'] = max(.3, 1 - t * 1.2)
		return q

	attack = Biped.attack

	def out(self, p):
		out = dict(p)
		root = V(p.get('root', (0, 0, 0)))
		out['move'] = V(p['hip']) + root
		out['rot'] = {'hips': p['hipr'], 'spine': p['spine'], 'chest': p['chest'], 'neck': p['neck'], 'head': p['head'], 'jaw': p['jaw']}
		for i in range(self.fig.tail):
			out['rot'][f'tail{i}'] = V(p['tail']) * (1 + .4 * i)
		out['ik'], out['feet'] = {}, {}
		for n in 'LR':
			m = n.lower()
			out['ik'][('uarm' + n, 'farm' + n)] = (V(p['h' + m]) + root, V(.1 if n == 'L' else -.1, 1, 0), None, V(0, 1, 0))
			out['ik'][('thigh' + n, 'shin' + n)] = (V(p['f' + m]) + root, V(.2 if n == 'L' else -.2, -1, 0), None, V(0, -1, 0))
			out['feet']['hand' + n] = (V(p['h' + m]) + root, p['hp' + m])
			out['feet']['foot' + n] = (V(p['f' + m]) + root, p['fp' + m])
		for k, v in p.items():
			if k.startswith('b_'):
				out['rot'][k[2:]] = v
		return out
