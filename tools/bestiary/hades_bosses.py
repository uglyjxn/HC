"""Die sechs Bosse im neuen Stil. Skelett, Federn und Bewegungen kommen aus bosses.py, nur der Körper ist neu."""
import bosses as old
from carve import *
from motion import flow, swing


def grimm():
	"""Kirchengrimm: Keil aus schwarzem Fell, bleicher Schädel, eine Mähne aus wenigen großen Glutzacken."""
	a, _ = old.kirchengrimm()
	f, P = bare(a, 8.9, 'ff8a3a', 'ffb050')
	fur = P.tone('fur', '06050e', '16122a', '322a50', '5e5288')
	mane = P.tone('mane', '04030a', '0c0818', '1c1430', '3a2c58')
	fire = P.glow('fire', 'd8300c', 'ff6a14', 'ffb040', 'fff0a0')
	bone = P.tone('bone', '1a1224', '7c6664', 'eedcb4', 'fffbe6')
	gold = P.tone('gold', '1c0c10', '8a4410', 'f4b030', 'fff0a0')
	dark = P.tone('dark', '04030a', '080612', '100c1c', '20183a')
	j = f.joints
	S = lambda pts: hull(pts, True)
	# Rumpf: riesige Brust, eingezogene Lende, kantige Kruppe
	put(f, fur, ['spine', 'chest'], S([(2.6, -2.8, 11.2), (3.0, -2.0, 9.4), (1.8, -4.6, 10.4), (1.4, -4.4, 7.4), (1.6, -1.2, 6.4), (2.0, .4, 7.6), (1.8, .8, 10.4), (.8, -2.6, 12.4), (.6, .6, 11.0)]))
	put(f, fur, ['hips', 'spine'], S([(1.6, .2, 10.4), (1.5, .2, 7.8), (1.3, 3.0, 8.2), (1.4, 3.0, 10.2), (.4, 1.4, 10.8)]))
	put(f, fur, ['hips'], S([(1.7, 2.4, 10.2), (2.2, 4.4, 9.4), (1.6, 6.0, 8.6), (1.9, 4.8, 7.0), (1.2, 2.4, 7.8), (.5, 4.6, 10.4)]))
	put(f, fur, ['chest', 'neck'], loft([(0, -3.2, 10.4), (0, -5.0, 11.6), (0, -6.6, 12.8)], [2.4, 1.9, 1.5], 1, 6))
	put(f, fire, ['spine', 'chest'], [loft([(s * (2.0 - .1 * i), -.7 + 1.15 * i, 10.2), (s * (2.45 - .2 * i), -.8 + 1.15 * i, 8.8), (s * (1.75 - .15 * i), -1.2 + 1.15 * i, 7.4)], [.05, .36, .05], .8, 4, (0, 1, 0)) for s in (1, -1) for i in range(3)])
	mw = lambda v: np.clip((v[:, 1] + 5.4 + .55 * (v[:, 2] - 11.5)) / 6.5, 0, 1) * np.clip((v[:, 2] - 9.0) / 2.5, 0, 1)
	wv = flow('mane', .34, .4, 1.1, 1, 1.2, weight=mw)
	for y, z, R, L, n in ((-1.2, 10.6, 1.9, 6.0, 5), (-3.4, 11.8, 1.8, 5.6, 5), (-5.6, 13.2, 1.3, 4.6, 5)):
		for i in range(n):
			q = (i / (n - 1) - .5) * 3.4
			o = V(math.sin(q), 0, math.cos(q))
			p = V(0, y, z) + o * R * V(1, 1, .7)
			e = p + o * L * .62 + V(0, L * .85, .2)
			put(f, mane, ['chest', 'neck'], blade(p, e, 1.25, .5, (0, -.6, .7), (math.cos(q), 0, -math.sin(q)), .35, .7), deform=wv)
			if i % 2 == 0:
				put(f, fire, ['chest', 'neck'], blade(p + o * .55 + (e - p) * .15, e + o * .5 - (e - p) * .05, .62, .5, (0, -.6, .7), (math.cos(q), 0, -math.sin(q)), .4, .4), deform=wv)
	h = j['head'][0]
	H = lambda *p: [h + V(*q) for q in p]
	HS = lambda *p: H(*p, *[(-x, y, z) for x, y, z in p])
	put(f, dark, 'head', hull(HS((1.7, .8, .8), (1.7, -.6, .9), (.9, .6, 2.0), (1.4, .9, -1.0), (1.2, -1.2, -1.0))))
	# Schädelmaske: hohe Stirn, langer Keil
	put(f, bone, 'head', [hull(HS((1.75, -.5, 1.4), (.9, .3, 2.3), (1.9, -1.4, .6), (1.2, -2.2, -.3), (.6, -2.5, 1.0), (1.2, -.4, -.2))), hull(HS((1.0, -2.0, .8), (.5, -2.0, 1.2), (.85, -5.2, -.6), (.4, -5.5, -.2), (.8, -5.0, -1.3), (1.15, -2.0, -.7)))])
	for s in (1, -1):
		put(f, dark, 'head', hull(H(*[(s * x, y, z) for x, y, z in ((.7, -2.35, 1.05), (1.8, -1.0, 1.5), (2.05, -1.5, .55), (1.3, -2.55, .1), (.9, -.6, .6))])))
		put(f, fire, 'head', [hull(H(*[(s * x, y, z) for x, y, z in ((.95, -2.4, .85), (1.85, -1.35, 1.2), (1.95, -1.7, .7), (1.3, -2.55, .4), (1.0, -.8, .6))])), blade(h + V(s * 1.8, -1.3, 1.1), h + V(s * 3.0, .9, 2.6), .42, .5)])
		put(f, dark, 'head', hull(H(*[(s * x, y, z) for x, y, z in ((.18, -5.5, -.25), (.62, -5.35, -.45), (.4, -5.3, -.9), (.3, -4.6, -.6))])))
		put(f, mane, 'head', blade(h + V(s * 1.2, .3, 1.5), h + V(s * 2.6, 1.8, 5.6), 1.15, .5, (s * .5, 0, 0), (1, .5, 0), .35, .8))
		put(f, bone, 'head', [blade(h + V(s * x, -y, -.9), h + V(s * x * 1.05, -y - .2, -.9 - l), .34, .8) for x, y, l in ((.6, 4.7, 1.9), (.85, 3.5, 1.1))])
		put(f, bone, 'jaw', blade(h + V(s * .5, -4.2, -1.7), h + V(s * .55, -4.4, -.4), .28, .8))
	put(f, bone, 'jaw', hull(HS((1.3, -.4, -.7), (1.1, -.6, -1.8), (.6, -4.6, -1.6), (.45, -4.7, -2.3), (.9, -2.4, -1.4))))
	put(f, fire, 'jaw', hull(HS((.9, -.6, -.6), (.5, -3.8, -1.35), (.6, -.6, -1.2))))
	limbs(f, fur, 'uarm', 'farm', [1.75, 1.5, .8, .95, .6], 1.2)
	limbs(f, fur, 'thigh', 'shin', [1.8, 1.75, .95, .7, .5], 1.25)
	for q, s in (('L', 1), ('R', -1)):
		b, c = j['farm' + q]
		put(f, mane, 'farm' + q, blade(b + V(0, .3, .5), b + V(s * .4, 3.2, .6), .7, .6))
		put(f, gold, 'farm' + q, loft([c + (b - c) * .12, c + (b - c) * .45], [.95, 1.1], 1, 6))
		m = j['shin' + q][1]
		put(f, mane, 'shin' + q, blade(m + V(0, .3, .4), m + V(0, 2.2, 1.6), .5, .6))
		for bn, e in (('hand' + q, c), ('foot' + q, m)):
			o = V(e[0], e[1] - .5, .5)
			put(f, fur, bn, hull([o + V(x, y, z) for x, y, z in ((.8, .5, .6), (-.8, .5, .6), (1.1, -1.5, .1), (-1.1, -1.5, .1), (1.1, -1.7, -.5), (-1.1, -1.7, -.5), (.9, .8, -.5), (-.9, .8, -.5), (0, -2.0, .0))]))
			put(f, bone, bn, [blade(o + V(x, -1.4, .0), o + V(x * 1.4, -3.4, -.5), .4, .8) for x in (-.8, 0, .8)])
	T = [j[f'tail{i}'] for i in range(f.tail)]
	names = [f'tail{i}' for i in range(f.tail)]
	put(f, mane, ['hips'] + names, loft([T[0][0] - V(0, .8, .2), T[1][0], T[2][0], T[3][0], T[3][1] + V(0, 1.6, 1.8)], [.9, .8, 1.3, 1.25, .03], .8, 6))
	put(f, fire, names[1:], blade(T[1][1] + V(0, 0, .8), T[3][1] + V(0, 1.6, 3.4), .8, .6, (0, -.2, .3)))
	put(f, dark, ['hips', 'spine'], [blade((0, y, 10.2), (0, y + 2.6, 12.0), .7, .5) for y in (1.0, 3.2)])
	put(f, gold, 'neck', loft([(0, -4.6, 11.0), (0, -5.5, 11.9)], [2.5, 2.4], 1, 8))
	bl = swing('bell', (0, -6.7, 10.4), (0, -7.2, 7.6))
	put(f, gold, 'neck', [loft([(0, -7.2, 7.0), (0, -7.2, 7.7), (0, -7.2, 9.2), (0, -7.1, 9.9)], [2.0, 1.5, 1.15, .4], 1, 8), loft([(0, -7.1, 9.8), (0, -7.0, 10.6)], .3, 1, 4)], deform=bl)
	put(f, dark, 'neck', loft([(0, -7.2, 6.4), (0, -7.2, 7.2)], [.5, .3], 1, 6), deform=bl)
	return a, P


def severin():
	"""Graf Severin von Rabenau: schwarze Säule mit blutrotem Umhang, hoher Kragen, weißes Haar, ein goldener Klauenhandschuh."""
	a, _ = old.severin()
	f, P = bare(a, 8.8, 'ff3a5a', 'ff4060')
	red = P.tone('red', '1a0210', '5c0820', 'c4182e', 'ff5a4c')
	lining = P.tone('lining', '0a020c', '2c0818', '6c1026', 'a82838')
	black = P.tone('black', '05040c', '0e0e1c', '202238', '454a72')
	raven = P.tone('raven', '05050e', '0e1428', '24345c', '5476b0')
	gold = P.tone('gold', '1c0c10', '8a4a10', 'f4b830', 'fff4b0')
	skin = P.tone('skin', '1c1434', '7c6c9c', 'e8dce4', 'ffffff')
	hair = P.tone('hair', '1c1e44', '6a74a8', 'd0d8f0', 'ffffff')
	eye = P.glow('eye', 'e00828', 'ff2444', 'ff9080', 'ffe0d0')
	dark = P.tone('dark', '05040c', '0a0814', '140e20', '281c3c')
	j = f.joints
	put(f, black, ['hips', 'spine', 'chest'], loft([(0, 0, 10.0), (0, 0, 11.7), (0, 0, 13.8), (0, 0, 15.6), (0, 0, 16.6)], [1.6, 1.25, 2.0, 2.5, 1.1], .72, 8, turn=.5))
	put(f, red, ['spine', 'chest'], hull([(.95, -1.35, 15.6), (.85, -1.75, 14.2), (.5, -1.35, 11.6), (.4, -1.9, 15.0), (0, -1.5, 11.2), (.3, -.6, 13)], True))
	put(f, gold, ['spine', 'chest'], [loft([(s * 1.3, -1.35, 15.9), (s * 1.2, -1.75, 14.2), (s * .7, -1.4, 11.8)], [.2, .3, .15], .8, 4) for s in (1, -1)])
	put(f, gold, 'hips', [loft([(0, 0, 11.3), (0, 0, 12.0)], [1.5, 1.4], .85, 8), hull([(.7, -1.45, 11.7), (0, -1.6, 12.5), (0, -1.6, 10.9), (0, -1.0, 11.7)], True)])
	put(f, skin, 'chest', hull([(.85, -1.4, 16.5), (0, -2.1, 16.0), (0, -2.0, 14.6), (.6, -1.7, 15.5), (0, -1, 16)], True))
	put(f, eye, 'chest', hull([(.45, -2.15, 16.2), (0, -2.3, 16.7), (0, -2.25, 15.5), (0, -1.6, 16)], True))
	sheet(f, black, 'hips', gown(11.8, 3.0, 1.5, 3.6, 5, .16, .9, 1.4), 60, 7, flow('coat', .25, 2), True, lambda u: .16 + .84 * min(1, abs(((u + .5) % 1) - .5) * 7.0) * (1 - .1 * abs(zig(u * TAU * 5))), lining)
	limbs(f, black, 'thigh', 'shin', [1.3, 1.2, .75, .95, .55], 1)
	for q in 'LR':
		k, m = j['shin' + q]
		put(f, black, 'shin' + q, loft([k + (m - k) * .05, k + (m - k) * .2, m], [1.15, 1.0, .65], 1, 6))
		put(f, gold, 'shin' + q, blade(k + V(0, -.9, -.9), k + V(0, -1.3, 1.1), .6, .6))
	foot(f, black, .8, 2.9)
	limbs(f, black, 'uarm', 'farm', [1.05, 1.0, .65, .8, .5], 1)
	b, c = j['farmL']
	d = c - b
	put(f, red, 'farmL', loft([b + d * .4, b + d * 1.0], [.8, 1.7], .9, 6))
	put(f, gold, 'farmL', loft([b + d * .95, b + d * 1.05], [1.75, 1.8], .9, 6))
	hand(f, skin, skin, 'L', 1.15, 1.7, 3, .45, .2)
	b, c = j['farmR']
	d = c - b
	put(f, gold, 'farmR', [loft([b - d * .1, b + d * .5, b + d * 1.0], [1.0, 1.5, 1.15], .9, 6), blade(b + d * .6 + V(-.7, .2, 0), b - d * .35 + V(-2.8, 1.8, .8), .8, .6), blade(b + d * .85 + V(-.7, .2, 0), b + d * .2 + V(-2.4, 1.6, 0), .6, .6)])
	hand(f, gold, gold, 'R', 1.55, 2.9, 3, .6, .5)
	wide = lambda u, q: (lambda s: (s * (3.0 + 5.2 * q ** .8), 1.4 + 3.2 * q - 1.3 * (1 - .75 * q) * s * s + .9 * q ** .6 * zig(s * math.pi * 3.5), 16.6 - 15.0 * q - .5 * s * s * (1 - q)))(2 * u - 1)
	sheet(f, red, 'chest', wide, 57, 9, flow('cape', .32, 1.2, .9), cutout=spikes(6, .2, 4), inner=lining)
	# Kragen: zwei hohe Flügel
	for s in (1, -1):
		n = len(f.parts)
		put(f, red, 'chest', split([(s * .7, -1.3, 15.8), (s * 2.6, -.6, 16.4), (s * 3.9, .3, 20.2), (s * 1.9, 2.0, 19.4), (0, 2.3, 18.2), (0, 1.7, 15.8)], [(0, 1, 5), (1, 2, 3), (1, 3, 5), (3, 4, 5)]))
		f.parts[n]['both'] = 2 + lining
	# Rabenfedern auf den Schultern: je vier große
	for q, s in (('L', 1), ('R', -1)):
		o = j['uarm' + q][0]
		put(f, raven, 'uarm' + q, [blade(o + V(-s * .6, y * .5, .9 - .1 * i), o + V(s * l, y * 1.9 + .4, z), 1.05, .4, (s * .3, 0, .9), (0, 1, 0), .4, .8) for i, (y, l, z) in enumerate(((-1.2, 2.6, -2.4), (1.3, 2.8, -2.0), (0, 3.6, -1.7), (-.5, 3.2, .3), (.7, 3.4, .5)))])
		put(f, gold, 'chest', hull([(s * 1.9 + x, -1.5 + y, 16.0 + z) for x, y, z in ((.7, 0, 0), (-.7, 0, 0), (0, 0, .7), (0, 0, -.7), (0, -.5, 0), (0, .5, 0))]))
	# Zifferblatt
	D = V(0, 2.7, 18.3)
	pt = lambda q, r, y=0: D + V(math.sin(q) * r, y, math.cos(q) * r)
	seg = np.linspace(.35, TAU - .75, 11)
	put(f, gold, 'dial', [loft([pt(q0, 5.0), pt(q1, 5.0)], .42, .6, 4) for q0, q1 in zip(seg, seg[1:])], line=900)
	put(f, gold, 'dial', [blade(pt(q, 4.0), pt(q, 6.6 if i % 3 == 0 else 5.8), .5, .5) for i, q in enumerate(np.arange(13) * TAU / 13 + .02) if .3 < q < TAU - .7])
	put(f, gold, 'hand1', blade(D, D + V(0, 0, 4.0), .45, .5))
	put(f, gold, 'hand2', blade(D, D + V(0, 0, 2.6), .7, .5))
	# Kopf
	z, k = 16.7, 1.28
	H = lambda *p: [V(0, -.1, z) + V(*q) * k for q in p]
	HS = lambda *p: H(*p, *[(-x, y, q) for x, y, q in p])
	put(f, skin, 'head', [hull(HS((1.05, -.9, 2.5), (1.15, -.5, 1.6), (.95, -1.3, 1.35), (.35, -1.45, .15), (.3, -.7, .0), (.5, -1.55, 2.4), (.9, .4, .9), (.4, -1.6, 1.3))), hull(HS((.22, -1.5, 1.95), (.3, -1.55, 1.05), (0, -2.25, 1.05), (0, -1.0, 1.2)))])
	put(f, skin, 'head', [blade(V(s * 1.2, 0, z + 2.0), V(s * 2.9, 1.0, z + 3.3), .5, .5) for s in (1, -1)])
	for s in (1, -1):
		put(f, dark, 'head', hull(H(*[(s * x, y, q) for x, y, q in ((.2, -1.68, 1.72), (1.05, -1.3, 2.25), (1.1, -1.2, 1.7), (.4, -1.62, 1.35), (.5, -1, 1.7))])))
		put(f, eye, 'head', hull(H(*[(s * x, y, q) for x, y, q in ((.32, -1.76, 1.68), (.95, -1.45, 1.92), (.95, -1.4, 1.62), (.5, -1.7, 1.48), (.6, -1.1, 1.7))])))
	put(f, dark, 'head', hull(H((-.4, -1.55, .72), (.4, -1.55, .8), (0, -1.68, .58), (0, -1.2, .7))))
	put(f, hair, 'head', hull(HS((1.2, -.8, 2.6), (1.35, .6, 2.6), (.9, 1.6, 2.2), (.7, -.9, 3.5), (.6, .9, 3.6), (1.2, .8, .9), (0, -1.75, 2.5), (.5, 1.6, .8))))
	put(f, hair, 'head', [blade(V(x * 1.1, -1.9, z + 3.3), V(x * 1.9, 2.6, z + 4.4 - abs(x) * .7), .75, .6, (0, 0, .9), (1, 0, 0), .4, .6) for x in (-1, 0, 1)] + [blade(V(s * 1.35, -1.2, z + 3.0), V(s * 2.0, -1.5, z - .6), .42, .6, (s * .5, -.2, 0)) for s in (1, -1)])
	tailw = lambda v: np.clip((z + 1.9 - v[:, 2]) / 6.5, 0, 1)
	put(f, hair, 'head', [blade((x * .4, 1.7, z + 2.4), (x * 2.4, 2.6, z - 5.4 + abs(x)), .95, .5, (0, .5, 0)) for x in (-.6, .6)], deform=flow('hair', .16, 0, .8, 2, weight=tailw))
	return a, P


NEW = dict(count=severin, dog=grimm)
