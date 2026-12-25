"""Altstadt im neuen Stil: Wiedergänger, Irrlicht, Grabwächter, Alb. Skelett und Bewegung kommen aus models_old.py."""
import models_old as old
from carve import *
from rig import sway, plus


def skull(f, bone, dark, eye, c, k=1.0, jaw=None, teeth=True, tilt=0.0):
	"""Totenkopf aus wenigen Flächen, die Augenhöhlen sind große schwarze Keile."""
	c = V(c)
	S = lambda *p: [c + V(*q) * k for q in p]
	put(f, bone, 'head', hull(S(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((1.05, -1.25, 1.75), (1.45, -.2, 2.1), (1.2, 1.15, 1.9), (.7, .2, 2.95), (.55, -1.05, 2.7), (1.4, .4, .9), (1.2, -1.1, .85), (.5, 1.3, .8))])))
	put(f, bone, 'head', hull(S(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((1.25, -1.05, 1.0), (.95, -1.55, .9), (.65, -1.75, .05), (.75, -.5, .1), (1.1, -.2, .8), (.35, -1.75, 1.3))])))
	for s in (1, -1):
		put(f, dark, 'head', hull(S(*[(s * x, y, z) for x, y, z in ((.22, -1.62, 1.12), (.95, -1.55, .85), (1.28, -1.22, 1.35), (1.1, -1.32, 1.9), (.3, -1.52, 1.62), (.6, -.8, 1.3))])))
		put(f, eye, 'head', hull(S(*[(s * x, y, z) for x, y, z in ((.40, -1.78, 1.2), (.98, -1.66, 1.12), (1.05, -1.48, 1.62), (.55, -1.68, 1.45), (.7, -1.2, 1.3))])))
	put(f, dark, 'head', hull(S((0, -1.86, 1.0), (.2, -1.8, .55), (-.2, -1.8, .55), (0, -1.3, .7))))
	if jaw:
		put(f, dark, jaw, hull(S(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.7, -1.35, .15), (.7, -.4, .2), (.6, -1.3, -.45), (.6, -.4, -.4))])))
		put(f, bone, jaw, hull(S(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.95, -.3, .3), (1.0, -.3, -.25), (.6, -1.6, -.35), (.45, -1.75, -.85), (.7, -.4, -.8), (.55, -1.55, -.1))])))
		if teeth:
			put(f, bone, jaw, [blade(c + V(x, -1.62, -.25) * k, c + V(x, -1.72, .32) * k, .2 * k, .7) for x in (-.36, .36)])


def revenant(elite=False):
	"""Wiedergänger: trägt den eigenen Sargdeckel auf dem Rücken, dürrer Leib, Schädel und Knochenklauen leuchten hell davor."""
	a, _ = old.revenant(elite)
	f, P = bare(a, 6.9, 'ffd45a' if elite else '3fe0a0', '9dffc0')
	bone = P.tone('bone', '14182a', '5d7f80', 'c4d8b4', 'f6fbdc')
	skin = P.tone('skin', '0c1626', '28505a', '5b9484', 'a6d2a8')
	shroud = P.tone('shroud', '05101a', '0b3038', '14584f', '2b8f72')
	wood = P.tone('wood', '10060f', '34121f', '6a2630', 'a8473c')
	trim = P.tone('trim', '1c0c10', '7a3a10', 'f0ac2c', 'fff0a0') if elite else P.tone('trim', '0a0b18', '2c3450', '667a98', 'b4cad8')
	dark = P.tone('dark', '05040c', '0a0a18', '12142a', '20264a')
	eye = P.glow('eye', '14b060', '3cf088', 'a8ffb8') if not elite else P.glow('eye', 'e02810', 'ff5a20', 'ffc060')
	j = f.joints
	put(f, dark, ['spine', 'chest'], loft([(0, .1, 7.6), (0, .2, 9.2), (0, .1, 11.4), (0, 0, 12.9)], [1.2, 1.0, 1.75, 1.2], .8, 6))
	put(f, bone, ['spine', 'chest'], [loft([(s * 1.7, .3, z + .5), (s * 1.45, -1.15, z + .1), (s * .15, -1.65, z - .35)], [.12, .3, .16], .8, 4, (0, 0, 1)) for s in (1, -1) for z in (11.4, 10.4, 9.4)])
	# Leichentuch: über eine Schulter, unten in langen Zacken
	put(f, shroud, ['spine', 'chest'], [hull([(2.9, -.9, 12.6), (3.0, 1.0, 12.4), (.2, 1.2, 13.3), (.4, -1.2, 13.1), (2.4, -1.5, 11.3), (.4, -1.75, 11.6), (2.6, 1.0, 11.0)]), blade((1.3, -1.45, 12.2), (-1.5, -1.75, 8.3), 1.0, .3, (0, -.35, 0), (.7, 0, .7), .3, .9)])
	put(f, shroud, ['spine', 'chest'], hull([(-2.8, -.7, 12.4), (-2.9, .9, 12.2), (-.6, 1.1, 13.1), (-.6, -1.0, 13.0), (-2.3, -1.1, 11.4), (-2.2, .8, 11.0)]))
	sheet(f, shroud, 'hips', gown(9.0, 3.1, 1.5, 2.9, 6, .22), 48, 5, sway(.35), True, spikes(8, .6, 3), dark)
	put(f, trim, 'hips', loft([(0, 0, 8.5), (0, 0, 9.2)], [1.75, 1.65], .85, 8))
	limbs(f, skin, 'uarm', 'farm', [1.0, .85, .5, .75, .42], .9)
	for q in 'LR':
		hand(f, bone, bone, q, 1.35, 2.4, 3, .55, .5)
	limbs(f, skin, 'thigh', 'shin', [1.0, .8, .48, .6, .4], .9)
	foot(f, bone, .75, 2.0)
	skull(f, bone, dark, eye, (0, -.35, 12.9), 1.42, 'jaw')
	# Haarsträhnen: drei große Zungen statt vieler kleiner
	put(f, dark, 'head', [blade((s * 1.2, .5, 16.0), (s * 2.6, 1.0, 11.8), .75, .4, (s * .5, 0, .3), (0, 1, 0)) for s in (1, -1)] + [blade((0, 1.0, 16.6), (.3, 3.0, 12.4), 1.1, .4, (0, .6, .6))])
	# Sargdeckel: die große, dunkle Form hinter dem Kopf
	lid = [(-1.5, -5.0), (1.5, -5.0), (3.0, 2.0), (2.0, 4.3), (-2.0, 4.3), (-3.0, 2.0)]
	at = ((.2, 2.7, 12.3), (-20, 7, 0))
	put(f, trim, 'chest', slab([(x * 1.0, z) for x, z in lid], .42, at))
	put(f, wood, 'chest', slab([(x * .86, z * .9) for x, z in lid], .40, ((.2, 2.95, 12.4), (-20, 7, 0)), 0))
	R = euler(-20, 7, 0)
	pt = lambda x, y, z: V(.2, 2.95, 12.4) + R @ V(x, y, z)
	put(f, trim, 'chest', [loft([pt(0, .5, -3.6), pt(0, .5, 3.4)], .32, .8, 4), loft([pt(-1.5, .5, 1.7), pt(1.5, .5, 1.7)], .32, .8, 4, (0, 0, 1))])
	put(f, trim, 'chest', loft([(1.9, 1.9, 13.2), (1.6, -.6, 13.4), (.2, -1.9, 11.0), (-1.7, -1.2, 9.4), (-1.9, 1.6, 9.0)], .3, .5, 4, (0, 0, 1)))
	if elite:
		put(f, trim, 'head', [blade((math.sin(q) * 1.55, -math.cos(q) * 1.6 - .2, 16.1), (math.sin(q) * 2.5, -math.cos(q) * 2.5, 18.9 - .5 * abs(q)), .55, .6) for q in (-1.7, -.85, 0, .85, 1.7)])
		put(f, trim, 'head', loft([(0, -.2, 15.8), (0, -.2, 16.5)], [1.95, 2.05], 1, 8))
		put(f, trim, 'uarmL', [blade(j['uarmL'][0] + V(0, y, .5), j['uarmL'][0] + V(2.6, y * 1.6, 2.8), .7, .7) for y in (-.6, .6)], True)
	return a, P


def wisp(elite=False):
	"""Irrlicht: großer Totenkopf in einer eisernen Grablaterne, die Flamme schlägt als eine klare Form nach hinten."""
	a, _ = old.wisp(elite)
	lick = f_lick = a.fig.parts[0]['deform']
	f, P = bare(a, 7.4, 'c79cff', 'c9a0ff')
	flame = P.glow('flame', '3a10b8', '6a2cf4', 'a070ff', 'e8d8ff')
	hot = P.glow('hot', '8a4cff', 'c09aff', 'f0e4ff')
	bone = P.tone('bone', '1c1040', '6450a4', 'd8cef4', 'ffffff')
	dark = P.tone('dark', '08041a', '100830', '1c0e4a', '2c1a70')
	iron = P.tone('iron', '1c0c10', '7a3a10', 'f0ac2c', 'fff0a0') if elite else P.tone('iron', '08081a', '1e1f44', '4a4f86', '9aa4d4')
	eye = P.glow('eye', 'ff9cf0', 'ffd8ff', 'ffffff')
	T = lambda pts, w, d=.8: loft(pts, w, d, 6)
	put(f, flame, ['hips', 'top'], [T([(0, .6, 5.6), (0, .8, 7.8), (.5, 1.3, 10.6), (-.5, 2.0, 13.0), (.5, 2.8, 15.6)], [1.9, 2.5, 1.9, 1.0, .03]),
		T([(1.4, .5, 6.4), (2.7, .9, 8.6), (2.2, 1.3, 10.4), (3.2, 1.8, 12.4)], [1.0, 1.1, .7, .03]), T([(-1.4, .5, 6.4), (-2.8, .9, 8.2), (-2.5, 1.3, 9.8), (-3.3, 1.8, 11.4)], [1.0, 1.1, .7, .03]), T([(0, 1.8, 6.4), (.2, 3.4, 8.2), (-.2, 3.6, 10.2), (.3, 4.8, 12.0)], [1.2, 1.2, .8, .03])], deform=lick)
	put(f, hot, ['hips', 'top'], [T([(0, -.5, 8.2), (.4, -.1, 10.0), (-.2, .6, 12.4)], [1.3, .9, .03], .5)], deform=lick)
	n = len(f.parts)
	skull(f, bone, dark, eye, (0, -.9, 4.9), 1.38, 'jaw')
	for p in f.parts[n:]:
		p['bones'] = ['hips' if b == 'head' else b for b in p['bones']]
	put(f, iron, 'hips', [loft([(0, 0, 2.9), (0, 0, 3.5), (0, 0, 4.0)], [2.0, 2.75, 2.5], 1, 6), loft([(0, 0, 1.7), (0, 0, 2.9)], [.5, 1.5], 1, 6)])
	for i, q in enumerate((.75, 2.4, 3.9, 5.55)):
		c, s = math.cos(q), math.sin(q)
		h = (9.4, 9.8, 9.0, 9.6)[i] if s > 0 else 7.6
		put(f, iron, 'hips', loft([(2.4 * c, 2.4 * s, 3.8), (3.0 * c, 3.0 * s, 5.8), (2.7 * c, 2.7 * s, h), (3.9 * c, 3.9 * s, h + (3.0 if elite else 1.9))], [.34, .34, .42, .03], 1, 4))
	for i in range(3):
		put(f, iron, f'c{i}', loft([(0, 0, 1.9 - i * 1.0), (0, 0, 1.4 - i), (0, 0, .9 - i)], [.1, .42 - .06 * i, .1], 1, 4))
	if elite:
		put(f, iron, 'hips', [blade((math.cos(q) * 2.4, math.sin(q) * 2.4, 3.5), (math.cos(q) * 4.6, math.sin(q) * 4.6, 2.9), .6, .6) for q in np.arange(6) * TAU / 6 + .3])
	return a, P


def guard(elite=False):
	"""Grabwächter: umgedrehtes Dreieck aus Bronze, winzige Beine, Glockenhelm mit einem Glutschlitz, Hammer aus einem ganzen Grabstein."""
	a, _ = old.guard(elite)
	f, P = bare(a, 6.7, 'ffd24a' if elite else 'ffb060', 'ffc070')
	bronze = P.tone('bronze', '1a0812', '6a2618', 'd07a2c', 'ffcf74')
	deep = P.tone('deep', '10060e', '3a1418', '84401e', 'c47a38')
	cloth = P.tone('cloth', '050818', '0c1c40', '1c4474', '3f7cae')
	stone = P.tone('stone', '0c0e1e', '343c5c', '8290a8', 'd4dce0')
	iron = P.tone('iron', '1c0c10', '8a4410', 'ffc03a', 'fff4b0') if elite else P.tone('iron', '080a18', '222a48', '56688c', 'a8c0d4')
	dark = P.tone('dark', '04040c', '0a0c1a', '14182e', '262e50')
	eye = P.glow('eye', 'ff5a10', 'ffa030', 'fff0a0') if not elite else P.glow('eye', 'e01820', 'ff4a30', 'ffd080')
	j = f.joints
	put(f, dark, ['hips', 'spine', 'chest'], loft([(0, 0, 6.2), (0, 0, 8.4), (0, 0, 11)], [2.0, 2.2, 3.4], .8, 6))
	S = lambda pts: hull(pts, True)
	# Brustplatte: breite Schultern, spitz zum Gürtel
	put(f, bronze, 'chest', S([(3.7, -.6, 13.4), (4.0, 1.6, 13.0), (1.5, 2.4, 13.6), (1.6, -1.6, 14.0), (3.2, -2.3, 12.2), (1.0, -3.5, 12.4), (1.0, -3.1, 9.8), (2.4, -1.6, 9.6), (2.4, 1.6, 9.8), (3.4, 1.9, 11.4)]))
	put(f, deep, ['spine', 'chest'], loft([(0, -.1, 7.4), (0, -.2, 8.6), (0, -.3, 9.9)], [2.6, 2.4, 2.9], .95, 8))
	put(f, iron, 'chest', [loft([(0, -3.2, 13.1), (0, -3.75, 11.9), (0, -3.3, 9.9)], [.2, .55, .1], .8, 4), loft([(-1.3, -3.2, 12.3), (1.3, -3.2, 12.3)], .34, .8, 4, (0, 0, 1))])
	put(f, iron, 'hips', [loft([(0, -.1, 6.9), (0, -.1, 7.8)], [2.9, 2.8], .95, 8), block((0, -2.9, 7.4), (1.0, .4, 1.0), (0, 45, 0))])
	sheet(f, cloth, 'hips', gown(7.2, 1.9, 2.5, 3.3, 6, .16), 48, 4, sway(.3), True, spikes(7, .3, 4), dark)
	put(f, bronze, 'hips', [slab([(-1.1, 1.8), (1.1, 1.8), (.9, -1.2), (0, -2.4), (-.9, -1.2)], .22, ((math.sin(q) * 3.0, -math.cos(q) * 2.8, 5.8), (0, 0, math.degrees(q))), .3) for q in (-1.05, 0, 1.05)])
	wide = lambda u, q: (lambda s: (s * (3.0 + 1.6 * q), 2.4 + 2.2 * q + .5 * q * zig(s * math.pi * 3), 13.2 - 10.4 * q))(2 * u - 1)
	sheet(f, cloth, ['chest'], wide, 26, 6, sway(.5), cutout=spikes(5, .3, 7), inner=dark)
	for q, s in (('L', 1), ('R', -1)):
		o = j['uarm' + q][0]
		O = lambda *p: hull([o + V(s * x, y, z) for x, y, z in p])
		# Schulterplatten: zwei Keile, gestaffelt
		put(f, deep, 'uarm' + q, O((-.8, -2.0, -1.2), (-.8, 2.0, -1.2), (2.6, -1.8, -1.6), (2.8, 1.6, -1.6), (2.9, -.2, -2.9), (.6, -2.6, -.6), (.6, 2.4, -.6), (2.4, 0, .4)))
		put(f, bronze, 'uarm' + q, O((-1.4, -1.9, 1.0), (-1.4, 1.9, 1.0), (-.4, -.9, 2.5), (-.2, 1.1, 2.5), (1.9, -1.4, 1.9), (2.1, 1.2, 1.9), (3.6, -1.5, -.5), (3.7, 1.2, -.5), (1.2, -2.7, -.5), (1.2, 2.5, -.5), (-1.0, -2.2, -.2)))
		put(f, iron, 'uarm' + q, blade(o + V(s * 1.6, -.2, 1.6), o + V(s * (4.0 if elite else 3.0), -.2, 6.0 if elite else 4.0), .9, .8, (s * .3, 0, 0)))
		if elite:
			put(f, iron, 'uarm' + q, blade(o + V(s * 2.6, 0, .8), o + V(s * 6.0, 0, 3.0), .8, .8, (0, 0, -.4)))
		b, c = j['farm' + q]
		put(f, bronze, 'farm' + q, loft([b + (c - b) * .05, b + (c - b) * .55, b + (c - b) * 1.05], [1.25, 1.75, 2.1], 1, 6))
		put(f, iron, 'farm' + q, loft([b + (c - b) * .92, b + (c - b) * 1.12], [2.25, 2.25], 1, 6))
		h, t = j['hand' + q]
		put(f, dark, 'hand' + q, loft([h, h + unit(t - h) * 1.0, h + unit(t - h) * 1.9], [1.0, 1.5, 1.0], 1, 6))
	limbs(f, dark, 'uarm', 'farm', [1.4, 1.4, 1.2, 1.3, 1.2], 1)
	limbs(f, dark, 'thigh', 'shin', [1.3, 1.2, .9, 1.0, .9], 1)
	for q in 'LR':
		k, m = j['shin' + q]
		put(f, bronze, 'shin' + q, loft([k + (m - k) * .0, k + (m - k) * .9], [1.05, 1.55], 1.1, 6))
	foot(f, dark, 1.2, 1.9)
	# Glockenhelm
	z, y = 13.6, -.7
	put(f, bronze, 'head', loft([(0, y, z), (0, y, z + 1.1), (0, y, z + 2.9), (0, y, z + 4.3), (0, y, z + 4.9)], [3.0, 2.35, 2.05, 1.6, .7], 1, 8, turn=.5))
	put(f, iron, 'head', [loft([(0, y, z - .35), (0, y, z + .35)], [3.15, 3.05], 1, 8, turn=.5), loft([(0, y, z + 4.7), (-.9, y, z + 5.7), (0, y, z + 6.5), (.9, y, z + 5.7), (0, y, z + 4.7)], .26, 1, 4, (0, 1, 0))])
	put(f, dark, 'head', hull([(s * x, yy, zz) for s in (1, -1) for x, yy, zz in ((1.75, y - 1.55, z + 2.55), (.2, y - 2.15, z + 2.2), (.2, y - 2.3, z + 1.3), (1.9, y - 1.65, z + 1.75), (.5, y - 1.0, z + 2))]))
	put(f, eye, 'head', hull([(s * x, yy, zz) for s in (1, -1) for x, yy, zz in ((1.6, y - 1.85, z + 2.35), (0, y - 2.42, z + 2.0), (0, y - 2.5, z + 1.6), (1.6, y - 1.95, z + 2.0), (.5, y - 1.0, z + 2))]))
	if elite:
		put(f, iron, 'head', [blade((math.sin(q) * 1.9, y - math.cos(q) * 1.9, z + 3.3), (math.sin(q) * 3.0, y - math.cos(q) * 3.0, z + 6.4), .7, .6) for q in np.linspace(-2.2, 2.2, 6)])
	# Grabstein-Hammer
	g = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * .7
	U = lambda x, yy, zz: g + V(x, yy, zz)
	put(f, dark, 'handR', loft([U(0, 0, -3.0), U(0, 0, 8.2)], .46, 1, 6))
	top = [(-1.9, -2.6), (1.9, -2.6), (1.9, 1.5), (0, 3.3), (-1.9, 1.5)]
	h_ = [U(x * 1.2, yy, 8.8 + zz * 1.0) for yy in (-3.4, 3.4) for x, zz in ((-1.7, -2.1), (1.7, -2.1), (1.7, 1.3), (.7, 2.3), (-.7, 2.3), (-1.7, 1.3))]
	put(f, stone, 'handR', hull(h_))
	put(f, iron, 'handR', [hull([U(x * 1.38, yy + e, 8.8 + zz * 1.12) for e in (-.35, .35) for x, zz in ((-1.7, -2.1), (1.7, -2.1), (1.7, 1.3), (.7, 2.3), (-.7, 2.3), (-1.7, 1.3))]) for yy in (-2.7, 2.7)] + [loft([U(0, 0, 5.6), U(0, 0, 6.9)], [.7, 1.1], 1, 6), block(U(0, 0, -3.0), (.65, .65, .65), (45, 45, 0))])
	return a, P


def nightmare(elite=False):
	"""Alb: ein einziger großer Stofffetzen in Magenta, darüber der bleiche Pferdeschädel mit weiten Hörnern."""
	a, _ = old.nightmare(elite)
	f, P = bare(a, 6.7, 'ff7ad8', 'ff9ae6')
	robe = P.tone('robe', '18041e', '5c0c58', 'c02490', 'ff6cc0')
	lining = P.tone('lining', '06020e', '12061e', '260c38', '461860')
	bone = P.tone('bone', '1c1430', '7c6c84', 'ecdcc0', 'fffbe8')
	horn = P.tone('horn', '1c0c10', '8a4410', 'ffc03a', 'fff4b0') if elite else P.tone('horn', '0a0618', '2c2048', '665488', 'b0a0c8')
	skin = P.tone('skin', '0a0620', '2a1c50', '5a4490', 'a088d0')
	eye = P.glow('eye', 'e0208c', 'ff58b8', 'ffd0f0')
	j = f.joints
	sheet(f, robe, ['hips', 'spine'], gown(12.0, 1.0, 1.4, 4.4, 5, .28, .9, 2.6, 1.4), 60, 8, sway(1.0, 2, .2), True, spikes(7, .55, 3), lining)
	sheet(f, lining, ['hips', 'spine'], gown(11.4, -.4, 1.1, 3.0, 4, .28, .9, 3.8, 1.3), 40, 7, sway(1.2, 3, .2), True, spikes(5, .5, 8))
	put(f, robe, ['spine', 'chest'], [hull([(2.6, -.9, 13.2), (2.7, 1.0, 13.2), (1.2, 1.4, 14.2), (1.2, -1.3, 14.0), (1.2, -1.2, 10.8), (1.2, 1.1, 10.8), (1.8, -1.7, 12.4)], True)])
	# Kragen: große Zacken nach außen
	put(f, robe, 'chest', [blade((math.sin(q) * 1.0, -math.cos(q) * .9 + .2, 14.4), (math.sin(q) * 4.6, -math.cos(q) * 3.0 + .4, 12.6 + .9 * abs(math.sin(q))), 1.25, .3, (0, 0, .7), (math.cos(q), math.sin(q), 0), .4, .8) for q in (-2.6, -1.75, -.95, 0, .95, 1.75, 2.6)])
	put(f, horn, 'spine', hull([(.8, -2.0, 11.9), (0, -2.3, 12.8), (0, -2.1, 10.6), (0, -1.0, 11.8)], True))
	put(f, eye, 'spine', hull([(.36, -2.38, 11.9), (0, -2.5, 12.3), (0, -2.45, 11.4), (0, -1.6, 11.8)], True))
	limbs(f, robe, 'uarm', 'farm', [1.1, 1.0, .9, 1.2, .5], .9)
	for q in 'LR':
		b, c = j['farm' + q]
		put(f, robe, 'farm' + q, [blade(b + (c - b) * .35 + V(0, y, 0), b + (c - b) * .75 + V(0, y * 2.2 + .6, -3.4), .8, .35, side=(0, 1, 0)) for y in (-.3, .6)])
		put(f, skin, 'farm' + q, loft([b + (c - b) * .4, c], [.55, .42], 1, 6))
		hand(f, skin, bone, q, 1.25, 2.1, 3, .7, -.3)
		h = j['hand' + q]
		o = h[1] + unit(h[1] - h[0]) * 1.5
		put(f, eye, 'hand' + q, hull([o + V(*p) * .95 for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1.3))]))
	z = 14.2
	put(f, lining, 'head', hull([(1.6, .4, z + 3.2), (1.9, 1.2, z + 1.6), (1.5, .6, z - .4), (.6, 2.2, z + 2.8), (.6, 2.2, z + .2), (.8, -.8, z + 3.4), (1.5, -.9, z + 1)], True))
	# Pferdeschädel
	put(f, bone, 'head', [hull([(1.45, -.9, z + 2.9), (.7, -.4, z + 3.7), (1.6, -1.6, z + 1.8), (.9, -3.0, z + .8), (1.2, -.2, z + 1.4), (.45, -2.4, z + 2.3), (.7, -3.0, z + .3)], True), hull([(.85, -2.8, z + 1.0), (.4, -2.6, z + 1.8), (.95, -4.8, z - 1.0), (.5, -5.1, z - .7), (.8, -4.6, z - 1.7), (.75, -2.7, z + .1)], True)])
	for s in (1, -1):
		put(f, lining, 'head', hull([(s * x, y, zz) for x, y, zz in ((.75, -2.05, z + 2.55), (1.55, -1.1, z + 2.5), (1.72, -1.6, z + 1.7), (1.15, -2.55, z + 1.5), (.9, -1.0, z + 2))]))
		put(f, eye, 'head', hull([(s * x, y, zz) for x, y, zz in ((.85, -2.2, z + 2.6), (1.7, -1.2, z + 2.6), (1.85, -1.75, z + 1.75), (1.2, -2.55, z + 1.6), (1.0, -1.0, z + 2))]))
		put(f, lining, 'head', hull([(s * x, y, zz) for x, y, zz in ((.3, -5.12, z - .75), (.75, -4.95, z - .85), (.6, -5.05, z - 1.3), (.5, -4.4, z - .9))]))
		put(f, horn, 'head', loft([(s * .9, -.4, z + 3.2), (s * 2.9, 0, z + 4.6), (s * 4.1, .6, z + 6.6), (s * 3.6, .6, z + 8.6), (s * 2.4, .0, z + 9.8)], [.85, .85, .7, .45, .03], 1, 6))
	put(f, lining, 'head', loft([(0, -2.6, z + 2.15), (0, -4.0, z + .75), (0, -5.0, z - .5)], [.05, .22, .05], .8, 4))
	put(f, bone, 'jaw', hull([(.95, -1.0, z + .3), (.6, -3.9, z - 1.9), (.4, -3.9, z - 2.4), (.8, -1.2, z - .8)], True))
	if elite:
		put(f, horn, 'chest', [blade((s * 2.2, .0, 13.6), (s * 5.4, .2, 16.6), .9, .7, (s * .3, 0, -.6)) for s in (1, -1)])
		put(f, horn, 'head', loft([(0, -.4, z + 3.1), (0, -.4, z + 3.7)], [1.75, 1.7], 1, 8))
	return a, P


NEW = {n + e: (lambda fn=fn, x=bool(e): fn(x)) for n, fn in (('dead', revenant), ('wisp', wisp), ('guard', guard), ('nightmare', nightmare)) for e in ('', '_elite')}
