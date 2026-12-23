"""Bewegung für Bosse: Kanäle laufen versetzt (Hüfte führt, Waffe folgt), Stoff und Anhängsel hängen an Federn.

Zeiten in Sekunden, 0 = Treffer. Eine Pose ist wie in rig.py ein flaches Dict aus Zuwächsen zur Grundhaltung.
"""
import functools
import math
import numpy as np
from forge import V, euler, unit
from rig import TAU, smooth, mix, plus, drive

FPS = 30
STEP = 1 / 120

EASE = {
	'io': lambda w: w * w * w * (w * (6 * w - 15) + 10),
	'in': lambda w: w ** 2.4,
	'out': lambda w: 1 - (1 - w) ** 2.6,
	'back': lambda w: 1 + 2.3 * (w - 1) ** 3 + 1.3 * (w - 1) ** 2,
	'lin': lambda w: w,
}
# So viele Sekunden eilt ein Kanal voraus. Kraft kommt aus den Beinen und läuft bis in die Waffe.
LEAD = dict(fl=.07, fr=.07, fpl=.07, fpr=.07, hip=.06, hipr=.06, spine=.045, chest=.025, neck=.0, head=.03, jaw=-.01,
	hl=0.0, hr=0.0, rl=-.02, rr=-.02, tiltL=-.04, tiltR=-.04, el=.02, er=.02)


def track(keys, t):
	"""keys: [(Zeit, Pose, Verlauf zu dieser Pose hin)]"""
	if t <= keys[0][0]:
		return keys[0][1]
	for a, b in zip(keys, keys[1:]):
		if t <= b[0]:
			w = (t - a[0]) / max(b[0] - a[0], 1e-6)
			return mix(a[1], b[1], EASE[b[2] if len(b) > 2 else 'io'](w))
	return keys[-1][1]


def swell(p, k=1.1):
	"""Haltepose, die weiter in dieselbe Richtung zieht: kein Bild steht still."""
	return {n: V(x) * k if np.ndim(x) else x * k for n, x in p.items()}


def strike(warn, top, hit, end, through=None, low=None, hold=.26):
	"""Gegenbewegung, Ausholen, Schlag, Durchschwung, Rückkehr."""
	ks = [(-warn, {})]
	if low:
		ks.append((-warn * .72, low, 'io'))
	ks += [(-warn * .30, top, 'out'), (-.09, swell(top), 'io'), (.02, hit, 'in')]
	if through:
		ks.append((.10, through, 'out'))
	last = through or hit
	return warn, end, ks + [(.10 + hold, swell(last, .93), 'io'), (end - .08, {}, 'io')]


class Spring:
	"""Zwei Massen an einer Kette. top, mid, low: Punkte im Modell, grav: wie sehr es senkrecht hängt."""

	def __init__(self, name, bone, top, mid, low, k=70.0, c=7.0, grav=.6, drag=7.0, front=-1.2, stretch=1.06, sink=-99.0, most=99.0):
		self.name, self.bone, self.k, self.c, self.grav, self.drag, self.front, self.stretch, self.sink, self.most = name, bone, k, c, grav, drag, front, stretch, sink, most
		self.P = [V(top), V(mid), V(low)]
		self.L = [np.linalg.norm(self.P[1] - self.P[0]), np.linalg.norm(self.P[2] - self.P[1])]


def flow(name, amount=.5, waves=1.5, lag=.8, rate=1, power=1.3, weight=None, gust=.10):
	"""Verformung aus der Feder plus eine Welle, die zum Saum läuft. weight(v): Gewicht 0..1, wenn es keine Stoffbahn ist."""
	def fn(v, pose, uv):
		q = weight(v) if weight else uv[:, 1]
		u = uv[:, 0] if uv is not None else v[:, 0] * .15
		d1, d2, speed = pose.get('s_' + name, (V(0, 0, 0), V(0, 0, 0), 0.0))
		out = v + (4 * q - 4 * q * q)[:, None] * d1 + (2 * q * q - q)[:, None] * d2
		a = TAU * (float(pose.get('t', 0)) * rate + u * waves - q * lag)
		amp = q ** power * amount * (1 + gust * min(speed, 14))
		out[:, 0] += amp * np.sin(a)
		out[:, 1] += amp * .8 * np.cos(a + .6)
		out[:, 2] += amp * .3 * np.sin(a + 1.9)
		return out
	return fn


def swing(name, top, low, weight=None):
	"""Starres Pendel: dreht das Teil um den Aufhängepunkt, statt es zu verzerren."""
	top, low = V(top), V(low)
	a = unit(low - top)

	def fn(v, pose, uv):
		d = pose.get('s_' + name)
		if d is None:
			return v
		b = unit(low + d[1] - top)
		x, c = np.cross(a, b), float(a @ b)
		K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
		R = np.eye(3) + K + K @ K / max(1 + c, .02)
		return (v - top) @ R.T + top
	return fn


class Boss:
	"""clips: Name -> (Vorwarnzeit, Dauer danach, Schlüsselbilder)."""
	idle_time, walk_time, hit_time, die_time = 2.4, .9, .45, 1.5

	def __init__(self, fig, stance, clips, springs=(), aim=(), gait=None, breath=None, death=None, hurt=None, tail=None, floor=()):
		self.fig, self.clips, self.springs, self.aim, self.breath, self.death, self.hurt, self.tail, self.floor = fig, clips, springs, aim, breath, death, hurt, tail, floor
		self.quad = fig.kind == 'quad'
		self.stance = plus(fig.rest, stance)
		self.g = dict(dict(stride=2.4, lift=1.2, duty=.6, bob=.45, shift=.45, roll=4, twist=8, arms=1.2, lean=6, cross=.0, limp=0.0, wind=2.0, nod=3), **(gait or {}))
		self.walk_time = self.g.get('time', self.walk_time)
		self.idle_time = self.g.get('idle', self.idle_time)

	# ------------------------------------------------------- Kanäle
	def base(self, t):
		"""Atmen, Gewicht verlagern, Blick wandert."""
		p = t / self.idle_time
		s = lambda q=0.0, n=1: math.sin(TAU * (n * p - q))
		if self.quad:
			d = dict(hip=V(.18 * s(), 0, .10 * s(.1, 2)), hipr=V(0, 1.2 * s(), 0), spine=V(1.2 * s(.05, 2), 0, 1.5 * s(.1)), chest=V(1.6 * s(.12, 2), 0, 2 * s(.16)), neck=V(3 * s(.2, 2), 0, 5 * s(.25)), head=V(-2.5 * s(.3, 2), 0, 6 * s(.33)), jaw=V(4 + 4 * s(.3, 2), 0, 0))
		else:
			d = dict(hip=V(.35 * s(), 0, -.12 + .16 * s(.05, 2)), hipr=V(0, 1.6 * s(.02), 2.0 * s(.1)), spine=V(1.4 * s(.05, 2), -1.8 * s(.06), 0), chest=V(-2.4 * s(.1, 2), -1.2 * s(.1), 3 * s(.14)),
				head=V(1.8 * s(.2, 2), 1.5 * s(.2), -5 * s(.24)), hl=V(.12 * s(.2), 0, .30 * s(.2, 2)), hr=V(-.12 * s(.24), 0, .30 * s(.24, 2)))
		q = plus(self.stance, d)
		if self.breath:
			q = plus(q, self.breath(p))
		return q

	def gait(self, t):
		g, p = self.g, t / self.walk_time
		S = lambda q=0.0, n=1: math.sin(TAU * (n * p - q))
		C = lambda q=0.0, n=1: math.cos(TAU * (n * p - q))
		q = dict(self.stance)
		D = g['duty']
		feet = (('hl', 'hpl', 0.0), ('hr', 'hpr', .5), ('fl', 'fpl', .5 + g.get('pair', .08)), ('fr', 'fpr', 0.0 + g.get('pair', .08))) if self.quad else (('fl', 'fpl', 0.0), ('fr', 'fpr', .5))
		for i, (f, r, ph) in enumerate(feet):
			u = (p + ph) % 1.0
			st, li = g['stride'], g['lift']
			if g['limp'] and i == 1:
				st, li = st * (1 - g['limp']), li * (1 - g['limp'])
			if u < D:
				k = u / D
				off = smooth((k - .62) / .38)
				y, pit = -st * (1 - 2 * k), -16 * max(0, 1 - k * 5) + 38 * off
				z = 1.5 * math.sin(math.radians(max(pit, 0))) * (.7 if self.quad else 1)
			else:
				k = (u - D) / (1 - D)
				y = st * (1 - 2 * EASE['io'](k) * .96 - .04 * k)
				pit = (38 + 25 * math.sin(math.pi * min(1, k * 1.6))) * (1 - smooth(k * 1.25)) - 16 * smooth(k * 1.3 - .3)
				z = li * math.sin(math.pi * k ** .8) + .92 * (1 - smooth(k * 2)) * (.7 if self.quad else 1)
			side = -1 if f.endswith('l') else 1
			q = plus(q, {f: V(side * g['cross'], y, z), r: V(pit, 0, 0)})
		if self.quad:
			b, w = g['bob'], g['twist']
			q = plus(q, dict(hip=V(g['shift'] * S(.05), 0, b * S(.05, 2) - b * .4), hipr=V(2 * S(.1, 2), g['roll'] * S(.02), w * .5 * S()), spine=V(2.5 * S(.18, 2), 0, -w * .6 * S(.06)), chest=V(-3 * S(.22, 2), -g['roll'] * S(.05), -w * S(.1)),
				neck=V(g['nod'] * S(.32, 2) + g['lean'], 0, w * .7 * S(.16)), head=V(-g['nod'] * .8 * S(.4, 2) - g['lean'] * .8, 0, w * .5 * S(.2)), jaw=V(5 + 4 * S(.3, 2), 0, 0)))
		else:
			b, w, a = g['bob'], g['twist'], g['arms']
			# Gewicht liegt über dem Standbein, die Hüfte sinkt beim Aufsetzen und federt.
			q = plus(q, dict(hip=V(g['shift'] * S(-.05), 0, -b * .9 - b * C(.10, 2)), hipr=V(g['lean'] * .3, -g['roll'] * S(-.03), -w * C()), spine=V(g['lean'], g['roll'] * .9 * S(.0), w * .5 * C(.03)), chest=V(g['lean'] * .2 + 2 * C(.2, 2), g['roll'] * .4 * S(.05), w * 1.6 * C(.06)),
				head=V(-g['lean'] * .9 - g['nod'] * C(.28, 2), -g['roll'] * .5 * S(.1), -w * .9 * C(.1)),
				hl=V(.1 * a * S(.1), a * C(.10), .35 * a * abs(C(.12))), hr=V(-.1 * a * S(.1), -a * C(.10), .35 * a * abs(C(.12)))))
		q['vel'] = V(0, g['wind'], 0)
		if g.get('extra'):
			q = plus(q, g['extra'](p))
		return q

	def react(self, t):
		k = math.exp(-t * 6.5) * min(1, t * 45 + .4) * (1 if t < .08 else math.cos((t - .08) * 9) * .5 + .5)
		d = dict(hip=V(.3, 1.3, -.7), chest=V(-10, 8, 14), neck=V(-16, 10, 20), head=V(-12, 12, 18), jaw=V(26, 0, 0), vel=V(0, -3, 0)) if self.quad else \
			dict(hip=V(0, 1.2, -.7), hipr=V(-4, 0, 8), spine=V(-14, 4, 8), chest=V(-14, 5, 14), head=V(-20, 8, -20), hl=V(1.0, -.6, 1.6), hr=V(-1.0, -.4, 1.2), jaw=V(20, 0, 0), vel=V(0, -3, 0))
		return plus(self.base(0), dict(d, **(self.hurt or {})), k)

	def fall(self, t):
		q = plus(self.base(0), track(self.death, t))
		q['dissolve'] = max(0.0, (t - self.die_time * .52) / (self.die_time * .48)) * 1.0
		q['glow'] = max(.3, 1.6 * math.exp(-t * 1.5))
		return q

	def raw(self, clip, t):
		if clip in ('idle', 'walk', 'hit', 'death'):
			fn = dict(idle=self.base, walk=self.gait, hit=self.react, death=self.fall)[clip]
			q = fn(t)
			if clip in ('death', 'hit') and 'plant' in q:
				q['plant'] = q['plant'] * (1 - smooth(t / .15))
		else:
			warn, after, keys = self.clips[clip]
			q = self.base(t + warn)
			fade = smooth((t + warn) / .15) * smooth((after - t) / .12)
			cache = {}
			for n in set().union(*(k[1] for k in keys)):
				L = LEAD.get(n, 0.0) * fade
				d = cache.get(L)
				if d is None:
					d = cache[L] = track(keys, t + L)
				if n in d:
					q = plus(q, {n: d[n]})
			if 'plant' in q:
				q['plant'] = q['plant'] * (1 - smooth((t + warn) / .25) * smooth((after - t) / .3))
			q['glow'] = 1 + (.9 * smooth((t + warn) / warn) if t < 0 else .9 * math.exp(-t * 4))
			if t < 0:
				# Anspannung zittert kurz vor dem Schlag.
				q = plus(q, dict(hip=V(.05 * math.sin(t * 95), 0, 0)), smooth(1 + t / .3))
		# Schwanz: jedes Glied macht dieselbe Bewegung etwas später.
		return q

	def span(self, clip):
		if clip in self.clips:
			w, a, _ = self.clips[clip]
			return -w, a
		return 0.0, dict(idle=self.idle_time, walk=self.walk_time, hit=self.hit_time, death=self.die_time)[clip]

	def loop(self, clip):
		return clip in ('idle', 'walk')

	def ground(self, p):
		"""Waffe bleibt über dem Boden und steht dort auf, wo plant es verlangt. floor = [(Punkt, Dicke, 'hr' oder 'rr')]"""
		if not self.floor:
			return p
		b = 'handR'
		head = self.fig.bones[b][1]

		def height(q, at):
			R, H = self.fig.solve(self.pose(q))
			return (H[b] + R[b] @ (V(at) - head))[2]
		for i, (at, thick, key) in enumerate(self.floor):
			gain = V(0, 0, 1) if key == 'hr' else V(1, 0, 0)
			for _ in range(4):
				z = height(p, at)
				off = thick - z
				if off <= 0:
					off *= float(p.get('plant', 0)) if i == 0 else 0
				if abs(off) < .06:
					break
				eps = .5 if key == 'hr' else 4.0
				slope = (height(plus(p, {key: gain * eps}), at) - z) / eps
				if abs(slope) < .02:
					break
				p = plus(p, {key: gain * float(np.clip(off / slope, *((-3, 3) if key == 'hr' else (-22, 22))))})
		return p

	def out(self, p):
		return dict(self.pose(self.ground(p)), snap=True)

	def pose(self, p):
		if not self.quad:
			gw = float(p.get('grip', 0))
			if gw:
				at = V(p['hr']) + euler(*p['rr']) @ V(self.fig.hold) + V(0, 0, 0)
				p = dict(p, hl=V(p['hl']) * (1 - gw) + at * gw)
			return drive(self.fig, p, self.aim)
		from rig import Quad
		o = Quad.out(self, p)
		for i in range(self.fig.tail):
			o['rot'][f'tail{i}'] = V(p.get(f'tail_{i}', p['tail']))
		return o

	def full(self, clip, t):
		a, b = self.span(clip)
		if self.loop(clip):
			wrap = lambda x: x % b
		else:
			wrap = lambda x: min(max(x, a), b)
		q = self.raw(clip, wrap(t))
		phase = (wrap(t) - a) / (b if self.loop(clip) else 1.6)
		q['t'] = phase
		if self.quad and self.tail:
			for i in range(self.fig.tail):
				w = self.tail(phase - .10 * i, i, clip)
				q[f'tail_{i}'] = V(self.raw(clip, wrap(t - .05 * (i + 1)))['tail']) * (1 + .25 * i) + w
			# Der Schwanz hebt sich gegen das Becken, sonst steckt er beim Aufbäumen im Boden.
			q['tail_0'] = q['tail_0'] - V(float(V(q['hipr'])[0]), 0, 0)
		return q

	@functools.lru_cache(None)
	def bake(self, clip, fps=FPS):
		"""Alle Bilder eines Clips mit gerechneten Federn."""
		a, b = self.span(clip)
		n = max(1, round((b - a) * fps))
		want = [a + (b - a) * i / n for i in range(n)]
		if self.loop(clip):
			start, stop = -3 * b, b
		else:
			start, stop = a - .25, b
		state = {}
		result, k = [], 0
		steps = int(round((stop - start) / STEP))
		for i in range(steps + 1):
			t = start + i * STEP
			due = k < n and t >= want[k] - 1e-6
			if not due and i % 2:	# Federn mit 60 Schritten, dazwischen nur Ausgabezeitpunkte
				continue
			q = self.full(clip, t)
			o = self.out(q)
			R, H = self.fig.solve(o)
			for s in self.springs:
				r, h, head = R[s.bone], H[s.bone], self.fig.bones[s.bone][1]
				A = h + r @ (s.P[0] - head)
				hang = r * (1 - s.grav) + np.eye(3) * s.grav
				rigid = [h + r @ (x - head) for x in s.P[1:]]
				x, v = state.get(s.name) or ([p.copy() for p in rigid], [V(0, 0, 0), V(0, 0, 0)])
				wind = V(q.get('vel', (0, 0, 0))) * s.drag
				root, last = A, state.get('_t', t - STEP)
				dt = min(max(t - last, 1e-4), 1 / 50)
				for m in (0, 1):
					goal = root + hang @ (s.P[m + 1] - s.P[m])
					acc = s.k * (.8 if m else 1.0) * (goal - x[m]) - s.c * v[m] + wind * (1.0 if m else .6)
					v[m] = v[m] + acc * dt
					new = x[m] + v[m] * dt
					d = new - root
					L = np.linalg.norm(d)
					if L > s.L[m] * s.stretch:
						new = root + d / L * s.L[m] * s.stretch
					new[2] = max(new[2], .25)
					v[m] = (new - x[m]) / dt * .985
					x[m] = new
					root = new
				state[s.name] = (x, v)
				loc = [r.T @ (x[m] - rigid[m]) for m in (0, 1)]
				for d in loc:
					d[1] = max(d[1], s.front)
					d[2] = max(d[2], s.sink)
					d *= min(1.0, s.most / max(np.linalg.norm(d), 1e-6))
				o['s_' + s.name] = (loc[0], loc[1], float(np.linalg.norm(v[1])))
			state['_t'] = t
			if due:
				o['rot_frames'] = None
				result.append(o)
				k += 1
		return result


def upright(boss, parts):
	"""Hält Teile in der Hand aufrecht: parts = [(erstes, letztes, Knochen, Griffpunkt)], kippen mit tiltL/tiltR."""
	last = {}

	def turn(pose, bone):
		if last.get('pose') is not pose:
			last.update(pose=pose, R=boss.fig.solve(pose)[0])
		return euler(*pose.get('tilt' + bone[-1], (0, 0, 0))).T @ last['R'][bone]

	def hold(old, bone, at):
		return lambda v, pose, uv: ((old(v, pose, uv) if old else v) - at) @ turn(pose, bone) + at
	for a, b, bone, at in parts:
		for part in boss.fig.parts[a:b]:
			part['deform'] = hold(part['deform'], bone, V(at))
	return boss
