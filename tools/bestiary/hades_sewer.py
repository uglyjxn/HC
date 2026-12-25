"""Siele im neuen Stil: Ertrunkener, Unke, Tatzelwurm, Nixe, Wasserross, Kettenkrebs, dazu Hakenmann und Wassermann."""
import models_water as old
import bosses
from carve import *
from rig import sway
from motion import flow, swing, upright
from hades_crypt import BONE, GOLD, DARK, at

IRON = ('080a18', '222a48', '56688c', 'b4ccdc')
WEED = ('04181c', '0a4438', '1f9050', '8ce060')


def H(c, k, *p):
	c = V(c)
	return hull([c + V(s * x, y, z) * k for s in (1, -1) for x, y, z in p])


def ertrunkener():
	"""Ertrunkener: aufgedunsener Matrose, Ringelhemd, ein Anker als Halskette, algengrünes Haar über leeren Leuchtaugen."""
	a, _ = old.ertrunkener()
	f, P = bare(a, 6.9, '58ffd8', 'a0ffe0')
	skin = P.tone('skin', '14183c', '44608c', '94bcc0', 'dcf0dc')
	shirt = P.tone('shirt', '1c2048', '7884ac', 'e8e8e4', 'ffffff')
	navy = P.tone('navy', '060824', '12205c', '2c4ca0', '5c8ce0')
	red = P.tone('red', '28041a', '88102c', 'e4343c', 'ff8060')
	weed = P.tone('weed', *WEED)
	iron = P.tone('iron', *IRON)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', '10c090', '50ffd0', 'c8ffec')
	j = f.joints
	put(f, shirt, ['hips', 'spine', 'chest'], loft([(0, -.2, 6.2), (0, -.8, 7.6), (0, -.7, 9.2), (0, 0, 10.8), (0, .1, 12.2)], [2.2, 3.1, 3.0, 3.4, 1.8], .88, 8, turn=.5))
	put(f, navy, ['hips', 'spine', 'chest'], [loft([(0, -.8 + .15 * i, 6.9 + i * 1.35), (0, -.78 + .15 * i, 7.5 + i * 1.35)], [3.0 + (.14 if i else -.1), 3.12 if i else 3.05], .9, 8, turn=.5) for i in range(3)])
	put(f, navy, 'chest', [hull([(s * x, y, z) for x, y, z in ((.2, -2.7, 10.2), (2.9, -1.6, 12.0), (3.1, .6, 12.4), (1.0, -2.1, 12.4), (2.6, -2.0, 11.0), (1, -.5, 12))]) for s in (1, -1)])
	put(f, red, 'chest', [blade((0, -2.7, 10.6), (s * 1.0, -3.4, 7.6), .7, .4) for s in (1, -1)] + [hull([(.6, -2.8, 10.7), (0, -3.2, 11.2), (0, -3.2, 10.0), (0, -2.2, 10.6)], True)])
	limbs(f, skin, 'uarm', 'farm', [1.6, 1.5, 1.0, 1.7, 1.05])
	for q in 'LR':
		o, b = j['uarm' + q]
		put(f, shirt, 'uarm' + q, loft([o + (b - o) * -.1, o + (b - o) * .6], [1.75, 1.6], 1, 6))
		put(f, navy, 'uarm' + q, loft([o + (b - o) * .52, o + (b - o) * .68], [1.72, 1.7], 1, 6))
		hand(f, skin, skin, q, 1.8, 1.4, 3, .45, .4)
	limbs(f, navy, 'thigh', 'shin', [1.6, 1.5, 1.2, 1.4, 1.5])
	foot(f, skin, 1.0, 2.1)
	# Anker am Fußknöchel
	m = j['shinR'][1]
	put(f, iron, 'shinR', loft([m + V(0, 0, .1), m + V(0, 0, .8)], [1.5, 1.45], 1, 6))
	c, k = V(0, -.3, 11.6), 1.35
	put(f, skin, 'head', [H(c, k, (1.4, -.7, 2.4), (1.3, .7, 2.4), (.7, -1.1, 3.0), (1.6, -.9, 1.0), (.8, -1.6, .8), (1.2, .6, .4), (.7, -1.4, 0), (.6, -1.4, 2.3))])
	put(f, dark, 'head', H(c, k, (.75, -1.62, .85), (.6, -1.55, .05), (.3, -1.7, .95), (.3, -.8, .4)))
	for s in (1, -1):
		put(f, dark, 'head', at(c, (.2, -1.55, 2.0), (1.4, -1.0, 2.2), (1.5, -1.05, 1.3), (.5, -1.65, 1.1), (.8, -.5, 1.7), s=s, k=k))
		put(f, eye, 'head', at(c, (.4, -1.68, 1.85), (1.25, -1.25, 2.0), (1.3, -1.25, 1.45), (.65, -1.7, 1.3), (.8, -.5, 1.7), s=s, k=k))
		put(f, weed, 'head', [blade(c + V(s * 1.3, -.9 + .9 * i, 2.8) * k, c + V(s * (2.1 + .2 * i), -1.6 + 1.2 * i, -1.2 + .6 * i) * k, .75, .4, (s * .5, 0, .3), (0, 1, 0)) for i in range(3)])
	put(f, navy, 'head', [loft([c + V(0, .2, 2.5) * k, c + V(0, .3, 3.1) * k], [1.7 * k, 1.65 * k], 1, 8, turn=.5), loft([c + V(-.1, .3, 3.0) * k, c + V(-.3, .6, 3.6) * k, c + V(-.4, .8, 4.1) * k], [1.7 * k, 2.2 * k, 1.7 * k], 1, 8, turn=.5)])
	put(f, red, 'head', block(c + V(-.4, .8, 4.3) * k, (.5, .5, .4), (0, 0, 45)))
	return a, P


def unke():
	"""Rotbauchunke: breites, flaches Maul über die ganze Figur, dunkler Rücken mit Zacken, Bauch wie glühende Kohle."""
	a, _ = old.unke()
	f, P = bare(a, 7.4, '90ff70', 'ffb070')
	back = P.tone('back', '040c18', '0e3038', '1f6450', '5cb468')
	belly = P.tone('belly', '3c0418', 'b01c18', 'ff6420', 'ffb848')
	spot = P.tone('spot', '04060e', '0a1220', '16243a', '2a4458')
	dark = P.tone('dark', *DARK)
	gold = P.glow('gold', 'e08800', 'ffc020', 'fff060')
	j = f.joints
	put(f, back, ['hips', 'spine', 'chest'], hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((3.6, .4, 5.0), (3.2, 2.6, 4.4), (1.6, 3.6, 5.0), (2.0, 2.4, 2.4), (3.0, -.6, 7.6), (2.2, 1.8, 8.2), (1.2, 2.8, 7.4), (2.6, -.4, 2.8))]))
	put(f, belly, ['hips', 'spine', 'chest'], hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((3.1, -.8, 5.0), (2.4, -2.8, 4.2), (1.2, -3.5, 5.0), (1.4, -2.6, 2.2), (2.8, -1.2, 7.2), (1.6, -2.8, 7.6), (2.2, -.4, 2.4))]))
	put(f, spot, ['hips', 'spine'], [block((x, y, z), (w, .5, h), (0, r, 0)) for x, y, z, w, h, r in ((-1.2, -3.1, 5.6, .75, .45, 20), (1.1, -3.2, 4.4, .6, .5, -30), (-.6, -2.95, 3.4, .5, .4, 0), (2.2, -2.4, 5.9, .45, .6, 10))])
	put(f, belly, ['hips', 'spine'], [blade((x, y, z), (x * 1.35, y + 1.6, z + 1.3), .8, .8) for x, y, z in ((2.4, 1.6, 7.0), (-2.4, 1.6, 7.0), (0, 2.8, 7.4), (2.8, 2.4, 5.0), (-2.8, 2.4, 5.0), (1.2, 3.4, 5.6), (-1.2, 3.4, 5.6))])
	limbs(f, back, 'uarm', 'farm', [1.6, 1.4, .9, 1.0, .7])
	limbs(f, back, 'thigh', 'shin', [2.0, 2.0, 1.2, 1.0, .7])
	for q, s in (('L', 1), ('R', -1)):
		p = j['foot' + q][0]
		put(f, belly, 'foot' + q, [loft([p + V(0, .3, .1), p + V(x * .8, -1.4, -.3), p + V(x * 1.9, -3.2 + abs(x) * .5, -.6)], [.7, .5, .75], .5, 6) for x in (-1, 0, 1)])
		hand(f, back, belly, q, 1.3, 1.6, 3, .8, .0, False)
	c, k = V(0, -.6, 7.4), 1.12
	put(f, back, 'head', H(c, k, (3.2, -.6, 1.1), (2.6, 1.4, 1.2), (2.2, -2.2, 1.2), (1.0, -2.9, 1.2), (2.4, .2, 2.4), (1.2, -1.6, 2.3), (.8, 1.0, 2.6)))
	put(f, belly, 'jaw', H(c, k, (3.0, -.6, .7), (2.1, -2.1, .75), (.9, -2.75, .75), (2.2, 1.0, .6), (2.0, -1.4, -.6), (.8, -2.0, -.8), (1.6, .6, -.6)))
	put(f, dark, 'head', H(c, k, (3.15, -.6, 1.12), (2.18, -2.3, 1.15), (.95, -3.0, 1.15), (3.1, -.6, .75), (2.1, -2.2, .8), (.9, -2.85, .8), (1, 0, 1)))
	for s in (1, -1):
		put(f, back, 'head', at(c, (.8, -1.2, 2.0), (2.7, -1.0, 2.0), (.9, .4, 2.2), (2.6, .4, 2.0), (1.2, -.6, 3.9), (2.3, -.5, 3.8), (1.8, .4, 3.3), s=s, k=k))
		put(f, gold, 'head', at(c, (.9, -1.55, 2.5), (2.6, -1.35, 2.6), (1.4, -1.25, 3.6), (2.4, -1.1, 3.6), (1.7, -1.5, 2.1), (1.7, 0, 2.9), s=s, k=k))
		put(f, dark, 'head', at(c, (1.55, -1.75, 3.5), (1.9, -1.7, 3.5), (1.5, -1.8, 2.3), (1.95, -1.75, 2.3), (1.7, -.8, 2.9), s=s, k=k))
	return a, P


def tatzelwurm():
	"""Tatzelwurm: tiefschwarzer Lurch mit gelben Blitzstreifen, Katzenohren und zwei fächerförmigen roten Kiemen."""
	a, _ = old.tatzelwurm()
	f, P = bare(a, 7.2, '58f0d0', 'fff080')
	skin = P.tone('skin', '04040e', '12142e', '2a2e58', '565c94')
	yel = P.tone('yel', '5c1c08', 'c86408', 'ffc818', 'fff490')
	gill = P.tone('gill', '34042c', 'a01450', 'f83c60', 'ff9c94')
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', '10c080', '40ffb0', 'c0ffe0')
	j = f.joints
	T = [j[f'tail{i}'] for i in range(f.tail)]
	bones = ['hips'] + [f'tail{i}' for i in range(f.tail)]
	put(f, skin, ['hips', 'spine', 'chest', 'neck'], loft([(0, 4.4, 2.6), (0, 2.4, 3.2), (0, 0, 3.8), (0, -2.2, 4.8), (0, -3.6, 6.2), (0, -4.8, 7.4)], [1.8, 2.5, 2.1, 2.8, 1.9, 1.6], .95, 6))
	put(f, skin, bones, loft([(0, 3.6, 2.6), T[0][0], T[1][0], T[2][0], T[3][0], T[3][1]], [2.0, 1.9, 1.5, 1.15, .8, .1], 1, 6))
	put(f, yel, ['hips', 'spine', 'chest'], [loft([(-2.6 * w, y + .9, z - 1.6), (-.9, y - .3, z + .35), (.9, y + .4, z + .4), (2.6 * w, y - .7, z - 1.6)], [.12, .6, .6, .12], .5, 4, (0, 1, 0)) for y, z, w in ((-2.0, 7.0, 1.05), (.4, 5.9, .85), (2.8, 5.3, .95))])
	put(f, yel, bones, [loft([T[i][0] + V(-1.6 + .3 * i, .8, .1), T[i][0] + V(0, .4, 1.65 - .32 * i), T[i][0] + V(1.6 - .3 * i, .8, .1)], [.1, .5, .1], .5, 4, (0, 1, 0)) for i in (0, 1, 2)])
	put(f, gill, bones, [blade(T[i][0] + V(0, 0, .8 - .1 * i), T[i][1] + V(0, .4, 3.0 - .3 * i), 1.3 - .15 * i, .3, side=(0, 1, 0)) for i in range(4)])
	limbs(f, skin, 'uarm', 'farm', [1.7, 1.5, 1.0, 1.4, 1.2])
	limbs(f, skin, 'thigh', 'shin', [1.5, 1.3, .8, .8, .6])
	for q, s in (('L', 1), ('R', -1)):
		c, m = j['farm' + q][1], j['shin' + q][1]
		e = V(c[0], c[1] - .6, .8)
		put(f, yel, 'farm' + q, loft([c + V(0, .1, .5), c + V(0, .15, 1.2)], [1.45, 1.4], 1, 6))
		put(f, skin, 'hand' + q, hull([e + V(x, y, z) for x, y, z in ((1.3, .8, .7), (-1.3, .8, .7), (1.7, -1.6, .2), (-1.7, -1.6, .2), (1.7, -1.8, -.7), (-1.7, -1.8, -.7), (1.4, 1.0, -.7), (-1.4, 1.0, -.7), (0, -2.2, .1))]))
		put(f, bone, 'hand' + q, [blade(e + V(x, -1.4, .2), e + V(x * 1.3, -3.8, -.6), .5, .8) for x in (-1.1, 0, 1.1)])
		e = V(m[0], m[1] - .3, .4)
		put(f, skin, 'foot' + q, loft([m, e, e + V(0, -1.6, -.1)], [.65, .8, .8], .7, 6))
	h, k = j['head'][0], 1.4
	put(f, skin, 'head', [H(h, k, (1.9, -.4, .6), (1.6, .8, .5), (.9, .2, 1.8), (1.7, -1.0, -.5), (.8, -2.6, .4), (.8, -2.8, -.4), (.8, -1.4, 1.4), (1.0, .8, -.8))])
	put(f, yel, 'head', hull([h + V(x, y, z) * k for x, y, z in ((0, -2.6, .75), (.55, -1.2, 1.6), (-.55, -1.2, 1.6), (0, .5, 2.0), (0, -1, .9))]))
	put(f, skin, 'jaw', H(h, k, (1.4, -.6, -.6), (.7, -2.5, -.55), (1.1, -.6, -1.2), (.5, -2.3, -1.0)))
	for s in (1, -1):
		put(f, skin, 'head', at(h, (.5, .3, 1.3), (1.9, .5, .9), (1.2, -.7, 1.3), (2.0, .5, 3.6), (1.2, .9, 1.4), s=s, k=k))
		put(f, gill, 'head', at(h, (.95, -.6, 1.5), (1.65, -.1, 1.3), (1.9, .2, 3.0), (1.3, .4, 1.5), s=s, k=k))
		put(f, dark, 'head', at(h, (.35, -2.15, .95), (1.75, -.75, 1.15), (1.8, -1.0, .1), (.8, -2.25, .0), (.8, -.8, .5), s=s, k=k))
		put(f, eye, 'head', at(h, (.5, -2.22, .8), (1.65, -1.05, 1.0), (1.75, -1.15, .3), (.9, -2.2, .18), (.8, -.8, .5), s=s, k=k))
		put(f, dark, 'head', at(h, (1.0, -2.05, .95), (1.2, -1.85, .95), (1.1, -2.1, .15), (1.0, -1, .5), s=s, k=k))
		put(f, bone, 'head', blade(h + V(s * .65, -2.5, -.3) * k, h + V(s * .7, -2.7, -1.7) * k, .35, .7))
		put(f, gill, 'head', [blade(h + V(s * 1.5, .5, .4 - .4 * i) * k, h + V(s * (4.0 - .3 * i), 1.7, 2.3 - 1.7 * i) * k, .95, .3, (0, 0, .4), (0, .5, 1), .5, .5) for i in range(3)])
	return a, P


def nixe():
	"""Nixe: hoher S-Bogen aus violettem Schwanz, eine einzige rote Haarwelle, Harpune mit großer Perlmuttspitze."""
	a, _ = old.nixe()
	f0 = a.fig
	wag = f0.parts[0]['deform']
	f, P = bare(a, 6.9, 'ff9cd0', 'ffc0e0')
	skin = P.tone('skin', '241458', '6c58b0', 'd0c4f0', 'fff8ff')
	tail = P.tone('tail', '18063c', '4c1890', '9c38d8', 'e888f0')
	fin = P.tone('fin', '480840', 'b02880', 'ff6ca8', 'ffc4c0')
	hair = P.tone('hair', '30041c', '981030', 'f43c2c', 'ff9450')
	pearl = P.tone('pearl', '4c4880', 'a49cd0', 'f4ecfc', 'ffffff')
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', '10c0c8', '58fff0', 'd8ffff')
	j = f.joints
	path = [(0, 0, 9.2), (0, -.5, 7.0), (0, -.6, 4.4), (1.0, -.2, 2.0), (3.0, .8, 1.3), (5.2, 1.8, 2.4), (6.2, 2.4, 4.4)]
	put(f, tail, 'hips', loft(path, [1.5, 2.3, 2.1, 1.8, 1.4, .95, .5], 1, 6), deform=wag)
	put(f, fin, 'hips', [blade((6.1, 2.3, 4.0), (6.4 + s * l, 3.0, z), 1.5, .25, (0, 0, .5), (0, .3, 1)) for s in (1, -1) for l, z in ((4.4, 7.4), (1.6, 9.0))], deform=wag)
	put(f, fin, 'hips', [blade((s * 1.7, -.4, 7.6), (s * 5.0, .9, 4.4), 1.5, .25, (0, 0, .8), (0, 1, .3)) for s in (1, -1)])
	put(f, pearl, 'hips', loft([(0, -.1, 8.2), (0, -.1, 8.9)], [2.0, 1.8], .95, 8))
	put(f, skin, ['hips', 'spine', 'chest'], loft([(0, 0, 8.4), (0, 0, 9.9), (0, 0, 11.6), (0, 0, 12.8)], [1.5, 1.1, 1.9, .8], .75, 6))
	put(f, tail, 'chest', hull([(1.7, -.7, 11.8), (1.6, -1.1, 10.7), (.8, -1.9, 11.2), (1.6, .8, 11.2), (.3, -1.4, 10.4), (.3, -1.4, 11.8)], True))
	limbs(f, skin, 'uarm', 'farm', [.85, .75, .5, .7, .42])
	for q, s in (('L', 1), ('R', -1)):
		b, c = j['farm' + q]
		put(f, fin, 'farm' + q, [blade(b + (c - b) * u, b + (c - b) * u + V(s * .9, 3.0, 1.2), .85, .3, side=(0, 0, 1)) for u in (.25, .7)])
		hand(f, skin, fin, q, 1.0, 1.7, 3, .5, .1)
	c, k = V(0, 0, 12.5), 1.45
	put(f, skin, 'head', H(c, k, (1.05, -.8, 2.3), (1.1, -.7, 1.3), (.3, -1.35, .1), (.3, -.5, .0), (.5, -1.4, 2.4), (.8, .4, 1.4), (.35, -1.45, 1.1)))
	for s in (1, -1):
		put(f, dark, 'head', at(c, (.2, -1.5, 1.6), (1.05, -.95, 2.05), (1.1, -.95, 1.45), (.5, -1.42, 1.15), (.5, -.6, 1.5), s=s, k=k))
		put(f, eye, 'head', at(c, (.36, -1.56, 1.55), (.95, -1.12, 1.85), (.98, -1.12, 1.5), (.55, -1.5, 1.25), (.5, -.6, 1.5), s=s, k=k))
		put(f, fin, 'head', [blade(c + V(s * 1.0, .1, 1.7 - .3 * i) * k, c + V(s * (3.0 - .3 * i), .9, 3.2 - 1.3 * i) * k, .8, .3, side=(0, .3, 1)) for i in range(2)])
	put(f, hair, 'head', hull([c + V(x, y, z) * k for x, y, z in ((.35, -1.55, .72), (-.35, -1.55, .72), (0, -1.55, .5), (0, -1, .6), (0, -1.6, .85))]))
	hw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * .6) * .35, np.cos(TAU * float(p.get('t', 0)) + v[:, 2] * .5) * .25, 0 * v[:, 0]], 1) * np.clip((13.5 - v[:, 2:3]) / 4, 0, 1.2)
	put(f, hair, 'head', H(c, k, (1.25, -.8, 2.4), (1.4, .5, 2.2), (.7, -1.0, 3.3), (.6, .8, 3.4), (0, -1.6, 2.5), (1.1, 1.1, 1.0)))
	put(f, hair, 'head', [loft([c + V(x * .9, .7 - abs(x) * .5, 2.4) * k, c + V(x * 2.0, 1.4 - abs(x) * .6, .4) * k, c + V(x * 1.6 - .5, 2.0 - abs(x) * .7, -2.0) * k, c + V(x * 2.4 - .3, 2.4 - abs(x) * .7, -4.6 + abs(x) * .6) * k], [1.0, 1.35, 1.0, .03], .55, 6) for x in (-1, 0, 1)], deform=hw)
	put(f, pearl, 'head', [blade(c + V(x, -1.3 + abs(x) * .4, 2.9) * k, c + V(x * 1.7, -1.2 + abs(x) * .4, 4.6 - abs(x) * .6) * k, .4, .7) for x in (-.8, 0, .8)])
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * .9
	put(f, bone, 'handR', loft([h + V(0, 0, -6.4), h + V(0, 0, 8.0)], [.4, .45], 1, 6))
	put(f, bone, 'handR', [blade(h + V(s * .3, 0, q), h + V(s * 1.4, 0, q + 1.1), .35, .6) for q in (3.0, 4.8, -4.4) for s in (1, -1)])
	put(f, pearl, 'handR', [blade(h + V(0, 0, 7.4), h + V(0, 0, 13.0), 1.2, .4, belly=.3), blade(h + V(.3, 0, 8.6), h + V(2.4, 0, 6.6), .6, .5), blade(h + V(-.3, 0, 8.6), h + V(-2.4, 0, 6.6), .6, .5)])
	return a, P


def wasserross():
	"""Wasserross: dunkler Pferdeleib aus Keilen, Mähne, Schweif und Fesseln sind schäumende helle Wellenzacken."""
	a, _ = old.wasserross()
	w = a.fig.parts[1]['deform']
	f, P = bare(a, 7.6, '58f0d0', 'c0fff0')
	hide = P.tone('hide', '020612', '08263c', '12566c', '34a0a4')
	foam = P.tone('foam', '1c5c98', '58c0dc', 'c8fcf4', 'ffffff')
	hoof = P.tone('hoof', *IRON)
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', 'e81810', 'ff5020', 'ffb050')
	j = f.joints
	put(f, hide, ['hips', 'spine', 'chest'], loft([(0, 6.2, 8.4), (0, 4.6, 8.8), (0, 1.6, 8.6), (0, -1.6, 8.8), (0, -4.0, 9.2), (0, -5.2, 9.6)], [1.4, 2.7, 2.1, 2.5, 2.4, 1.2], 1.05, 6))
	put(f, hide, ['chest', 'neck'], loft([(0, -2.6, 9.8), (0, -4.6, 11.8), (0, -6.5, 14.6)], [2.0, 1.6, 1.2], 1.25, 6))
	put(f, foam, ['neck', 'chest'], [loft([(0, -6.2 + .95 * i, 15.6 - 1.4 * i), (s * .8, -4.4 + 1.0 * i, 17.4 - 1.5 * i), (s * 1.8, -2.4 + 1.0 * i, 16.6 - 1.7 * i), (s * 2.2, .2 + .8 * i, 17.8 - 1.9 * i)], [1.0, 1.35, 1.0, .03], .6, 6, (0, 0, 1)) for i, s in enumerate((1, -1, 1, -1, 1))], deform=w)
	T = [j[f'tail{i}'] for i in range(3)]
	put(f, foam, ['tail0', 'tail1', 'tail2'], [loft([(0, 5.6, 9.2), T[1][0] + V(x * .9, .4, .8), T[2][0] + V(x * 1.7, .8, .4), T[2][1] + V(x * 2.6, 2.6 + abs(x) * -.6, -2.0 + 1.6 * abs(x))], [.8, 1.35, 1.1, .03], .7, 6) for x in (-1, 0, 1)], deform=w)
	put(f, foam, 'spine', [blade((s * 2.0, 1.6 * i - 1.0, 9.0), (s * (4.6 - .2 * i), 1.8 * i + 2.0, 11.4), 1.3, .3, (0, 0, .4), (0, 1, .4)) for s in (1, -1) for i in range(2)])
	limbs(f, hide, 'uarm', 'farm', [1.7, 1.4, .8, .7, .5], 1.1)
	limbs(f, hide, 'thigh', 'shin', [2.1, 1.9, 1.0, .7, .55], 1.2)
	for q in 'LR':
		for bn, p in (('hand' + q, j['farm' + q][1]), ('foot' + q, j['shin' + q][1])):
			put(f, hide, bn, loft([p, (p[0], p[1] - .15, 1.2)], [.55, .65], 1, 6))
			put(f, hoof, bn, loft([(p[0], p[1] - .1, 1.4), (p[0], p[1] - .5, 0)], [.8, 1.25], 1, 6))
			put(f, foam, bn, [blade((p[0] + math.sin(o) * .5, p[1] + math.cos(o) * .5, 2.6), (p[0] + math.sin(o) * 1.6, p[1] + math.cos(o) * 1.8 + .3, .5), .75, .4, side=(math.cos(o), -math.sin(o), 0)) for o in np.arange(5) * TAU / 5 + .3])
	h, k = j['head'][0], 1.25
	put(f, hide, 'head', [H(h, k, (1.3, -.2, 1.0), (1.2, .8, .2), (.7, .2, 1.7), (1.3, -1.2, .2), (.8, -.2, -1.2), (.6, -1.8, .9), (.9, -1.8, -.9)), H(h, k, (.9, -1.6, .4), (.5, -1.6, .9), (.75, -4.4, -.9), (.4, -4.5, -.5), (.7, -4.2, -1.7), (.9, -1.6, -.9))])
	put(f, hide, 'jaw', H(h, k, (.8, -.6, -1.0), (.8, -.8, -1.8), (.5, -3.7, -1.9), (.4, -3.6, -2.4)))
	put(f, bone, 'head', [blade(h + V(s * .6, -y, -1.3) * k, h + V(s * .65, -y - .2, -2.7) * k, .32, .7) for s in (1, -1) for y in (4.0, 3.1)])
	for s in (1, -1):
		put(f, hide, 'head', blade(h + V(s * .8, .3, 1.0) * k, h + V(s * 1.6, .7, 3.6) * k, .75, .5))
		put(f, foam, 'head', [blade(h + V(s * 1.1, .2, .4 - .7 * i) * k, h + V(s * (3.2 - .5 * i), 1.8, 2.0 - 1.5 * i) * k, .9, .3, side=(0, .3, 1)) for i in range(2)])
		put(f, dark, 'head', at(h, (.55, -1.85, .85), (1.25, -.6, 1.0), (1.35, -.9, .1), (.95, -1.9, .1), (.6, -.8, .5), s=s, k=k))
		put(f, eye, 'head', at(h, (.7, -1.85, .7), (1.28, -.85, .85), (1.35, -1.0, .25), (1.0, -1.85, .25), (.6, -.8, .5), s=s, k=k))
		put(f, dark, 'head', at(h, (.25, -4.65, -.7), (.7, -4.5, -.9), (.4, -4.55, -1.2), (.4, -4, -.9), s=s, k=k))
	put(f, foam, 'head', loft([h + V(0, .4, 1.5) * k, h + V(.2, -1.0, 2.1) * k, h + V(.5, -2.8, .7) * k], [.8, .85, .03], .6, 6), deform=w)
	return a, P


def kettenkrebs():
	"""Kettenkrebs: roter Panzerkeil mit einer riesigen und einer kleineren Schere, um den Leib ein Eisenring mit Kette."""
	a, _ = old.kettenkrebs()
	f, P = bare(a, 8.3, 'ffb868', 'ffb090')
	sh = P.tone('shell', '28041c', '8c1024', 'e43824', 'ff8c50')
	deep = P.tone('deep', '1c0418', '5c0c24', 'a82028', 'e85838')
	un = P.tone('under', '28102c', '80404c', 'e09c78', 'ffdcac')
	iron = P.tone('iron', *IRON)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', '10c080', '40ffb0', 'c0ffe0')
	j = f.joints
	put(f, sh, ['spine', 'chest'], H((0, 0, 0), 1, (3.6, -1.6, 4.6), (3.2, -2.8, 5.8), (1.6, -4.0, 6.6), (1.6, -4.2, 4.6), (2.4, -.4, 7.6), (.8, -1.6, 8.0), (3.6, 1.2, 5.0), (2.4, 1.4, 7.4), (0, -5.8, 6.4)))
	put(f, deep, ['hips', 'spine'], H((0, 0, 0), 1, (3.4, 1.0, 4.8), (2.4, 1.0, 7.0), (2.8, 3.6, 4.4), (1.8, 3.6, 6.2), (.6, 3.8, 6.6), (.6, .8, 7.4)))
	put(f, un, ['hips', 'spine', 'chest'], H((0, 0, 0), 1, (2.8, -3.0, 4.4), (2.8, 2.8, 4.0), (1.8, -3.0, 2.6), (1.8, 2.6, 2.6)))
	put(f, sh, ['spine', 'chest'], [blade((s * x, y, z), (s * x * 1.5, y - 1.0, z + 2.6), .85, .8) for s in (1, -1) for x, y, z in ((1.7, -2.6, 6.8), (2.2, -.2, 7.0))])
	for i in range(3):
		p, q = j[f'tail{i}']
		m = (p + q) / 2
		w = 2.6 - .5 * i
		put(f, (sh, deep, sh)[i], f'tail{i}', hull([m + V(s * x, y, z) for s in (1, -1) for x, y, z in ((w, -.9, -.2), (w * .9, 1.2, -.4), (w * .55, -1.0, 1.5 - .2 * i), (w * .6, 1.3, 1.5 - .2 * i), (w * 1.3, .9, -.9), (w * .6, 0, -1.2))]))
	e = j['tail2'][1]
	put(f, deep, 'tail2', [blade(e + V(0, -.6, 0), e + V(x * 3.6, 3.2 - abs(x) * 1.2, .2), 1.4, .3, belly=.55) for x in (-1, -.5, 0, .5, 1)])
	for s in (1, -1):
		for i in range(4):
			q = V(s * 2.5, -1.6 + 1.35 * i, 4.0)
			mid = q + V(s * 2.9, (i - 1.5) * .9, 2.2)
			ph = i * .3 + (.5 if s > 0 else 0)
			step = (lambda ph, s: lambda v, p, uv: v + np.stack([0 * v[:, 0], np.sin(TAU * (float(p.get('t', 0)) + ph)) * .5 * np.clip(s * v[:, 0] - 3, 0, 4) * (.5 if 'vel' in p else .12), np.maximum(0, np.cos(TAU * (float(p.get('t', 0)) + ph))) * .4 * np.clip(s * v[:, 0] - 4, 0, 3) * (1 if 'vel' in p else 0)], 1))(ph, s)
			put(f, deep, 'spine' if i < 2 else 'hips', [loft([q, mid], [.7, .55], 1, 4), blade(mid + V(0, 0, .2), q + V(s * 4.6, (i - 1.5) * 1.6, -3.9), .7, .8)], deform=step)
	for q, s in (('L', 1), ('R', -1)):
		c = j['farm' + q][1]
		k = 1.55 if s < 0 else 1.1
		o, b = j['uarm' + q]
		put(f, sh, ['uarm' + q, 'farm' + q], loft([o, (o + b) / 2, b, c], [1.0, 1.25, .8, 1.0], 1, 6))
		C = lambda *p: hull([c + V(s * x, y, z) * k for x, y, z in p])
		put(f, sh, 'hand' + q, [C((-1.4, -.8, .4), (1.4, -.8, .4), (-.8, .4, 0), (.8, .4, 0), (-1.7, -2.4, .3), (1.8, -2.4, .3), (0, -1.6, 1.4), (0, -1.6, -1.0), (0, -2.8, .9)),
			C((.2, -2.2, .9), (.2, -2.2, -.7), (1.9, -2.2, .2), (2.2, -4.0, .1), (1.3, -4.2, .8), (.7, -6.4, .3), (1.6, -5.2, .1)), C((-.4, -2.0, .8), (-.4, -2.0, -.5), (-1.7, -2.2, .2), (-2.1, -3.6, .2), (-1.3, -3.6, .7), (-.5, -5.4, .3))])
		put(f, un, 'hand' + q, [blade(c + V(s * x, y, .3) * k, c + V(s * (x + d), y - .3, .3) * k, .34 * k, .8, side=(0, 1, 0)) for x, y, d in ((.95, -3.4, -.8), (1.0, -4.6, -.7), (-.9, -3.2, .7))])
	h, k = j['head'][0], 1.25
	for s in (1, -1):
		put(f, sh, 'head', loft([h + V(s * .8, 0, .6) * k, h + V(s * 1.3, -.8, 1.9) * k], [.5, .45], 1, 6))
		put(f, eye, 'head', at(h, (.7, -1.3, 2.0), (2.0, -1.2, 2.2), (1.0, -.9, 3.0), (1.8, -.8, 3.0), (1.3, -1.6, 2.3), (1.3, -.2, 2.3), (1.3, -1.0, 1.6), s=s, k=k))
		put(f, dark, 'head', at(h, (1.2, -1.75, 2.9), (1.45, -1.7, 2.9), (1.2, -1.8, 1.8), (1.45, -1.75, 1.8), (1.3, -1, 2.3), s=s, k=k))
	aw = lambda v, p, uv: v + np.stack([np.sin(TAU * float(p.get('t', 0)) + v[:, 2] * .4) * .5, 0 * v[:, 0], 0 * v[:, 0]], 1) * np.clip((v[:, 2:3] - 7) / 4, 0, 1.5)
	put(f, un, 'head', [loft([h + V(s * .5, -1.2, .6), h + V(s * 2.4, -3.6, 4.0), h + V(s * 5.2, -2.4, 6.6), h + V(s * 7.6, .4, 6.4)], [.42, .36, .28, .03], 1, 4) for s in (1, -1)], deform=aw)
	put(f, un, 'jaw', [blade(h + V(s * .6, -1.3, -.2), h + V(s * .3, -2.8, -2.0), .5, .7) for s in (1, -1)])
	put(f, iron, 'spine', [loft([(math.sin(q) * 3.7, .6 + .12 * math.cos(q), 5.2 + math.cos(q) * 3.0), (math.sin(r) * 3.7, .6 + .12 * math.cos(r), 5.2 + math.cos(r) * 3.0)], .6, .7, 4, (0, 1, 0)) for q, r in zip(np.linspace(-2.0, 2.0, 7), np.linspace(-2.0, 2.0, 7)[1:])], line=902)
	link = lambda p, r: [loft([V(p) + r @ V(math.sin(q) * .75, 0, math.cos(q) * 1.0) for q in np.linspace(0, TAU, 7)], .26, 1, 4, r @ V(0, 1, 0))]
	for i in range(4):
		put(f, iron, 'spine' if i < 2 else 'hips', link((.4 * i, 1.6 + 1.35 * i, 8.8 - .75 * i), euler(70, 0, 90 * (i % 2))))
	return a, P


def hakenmann():
	"""Hakenmann: gelber Ölmantel als spitzer Kegel, unter dem breiten Südwester nur zwei grüne Lichter, der Haken übergroß."""
	a, _ = bosses.hakenmann()
	f, P = bare(a, 8.8, '58ffc0', 'a0ffe0')
	oil = P.tone('oil', '1c0a10', '743c10', 'e09820', 'ffe060')
	dark = P.tone('dark', '04060e', '0c1424', '1c2c44', '3c5878')
	weed = P.tone('weed', *WEED)
	skin = P.tone('skin', '081c38', '20586c', '64a89c', 'c4f0c8')
	iron = P.tone('iron', *IRON)
	wood = P.tone('wood', '180810', '4c1c20', '94482c', 'd88c4c')
	gas = P.glow('gas', '18c068', '50ff90', 'c0ffb0')
	j = f.joints
	put(f, oil, ['hips', 'spine', 'chest'], loft([(0, 0, 9.0), (0, 0, 10.9), (0, .3, 13.4), (0, .5, 15.4)], [2.0, 1.7, 3.0, 1.9], .8, 8, turn=.5))
	put(f, oil, 'chest', H((0, 0, 0), 1, (3.6, -.4, 14.2), (3.4, 1.4, 14.2), (1.4, -1.6, 15.4), (1.4, 2.2, 15.6), (2.6, -1.8, 12.8), (2.4, 2.2, 12.6), (.8, 2.8, 14.0)))
	put(f, dark, ['spine', 'chest'], hull([(.9, -2.2, 14.6), (0, -2.8, 13.0), (.35, -1.9, 10.8), (0, -1.0, 13)], True))
	sheet(f, oil, 'hips', gown(11.0, 1.2, 1.9, 5.0, 6, .2, .9, 1.6), 72, 8, flow('coat', .34, 1.6, 1.0), True, lambda u: (.42 + .58 * min(1, abs(((u + .5) % 1) - .5) * 5)) * (1 - .28 * abs(zig(u * TAU * 5))), dark)
	put(f, dark, 'spine', loft([(0, 0, 10.3), (0, 0, 11.2)], [2.15, 2.0], .88, 8, turn=.5))
	limbs(f, oil, 'uarm', 'farm', [1.5, 1.35, .95, 1.3, 1.7])
	limbs(f, dark, 'thigh', 'shin', [1.3, 1.2, .85, 1.1, .85])
	foot(f, dark, 1.1, 2.7)
	for q in 'LR':
		hand(f, skin, skin, q, 1.6, 2.0, 3, .5, .5)
	net = lambda u, q: (1.4 + 2.8 * u, 2.2 - 4.8 * u, 16.0 - .8 * abs(u - .4) - (5.0 + 3.0 * zig(u * 9)) * q)
	sheet(f, weed, 'chest', net, 9, 5, flow('net', .3, 1.2), cutout=spikes(3, .4, 3), inner=dark)
	c, k = V(0, -.1, 15.2), 1.25
	put(f, dark, 'head', H(c, k, (1.5, -.9, 2.4), (1.6, .8, 2.4), (1.2, -1.3, .4), (1.2, .8, .0)))
	put(f, skin, 'head', [H(c, k, (1.0, -1.2, 1.4), (.6, -1.9, 1.3), (.8, -1.5, .5), (.5, -1.0, .3)), hull([c + V(x, y, z) * k for x, y, z in ((.35, -1.7, 1.7), (-.35, -1.7, 1.7), (0, -2.9, .8), (.3, -1.7, .8), (-.3, -1.7, .8))])])
	put(f, gas, 'head', [at(c, (.25, -1.75, 1.75), (1.5, -1.25, 2.4), (1.6, -1.3, 1.5), (.65, -1.85, 1.15), (.8, -.6, 1.7), s=s, k=k) for s in (1, -1)])
	# Südwester: Krempe als flache, vorn gebrochene Platte
	brim = [(math.sin(q) * 3.7, .5 - math.cos(q) * (2.9 if math.cos(q) > 0 else 4.6), 2.7 + 1.5 * max(0, math.cos(q)) ** 2 - 1.3 * max(0, -math.cos(q))) for q in np.arange(10) * TAU / 10 + TAU / 20]
	n = 10
	V0 = [c + V(*p) * k for p in brim] + [c + V(p[0] * .5, .2 + (p[1] - .2) * .45, 3.1) * k for p in brim]
	fc = [(i, (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, n + i) for i in range(n)]
	i0 = len(f.parts)
	put(f, oil, 'head', split(V0, fc))
	f.parts[i0]['both'] = 2 + dark
	put(f, oil, 'head', loft([c + V(0, .2, 2.7) * k, c + V(0, .3, 4.0) * k, c + V(0, .5, 5.0) * k], [1.7 * k, 1.55 * k, .6 * k], 1, 8, turn=.5))
	put(f, dark, 'head', loft([c + V(0, .2, 2.75) * k, c + V(0, .2, 3.3) * k], [1.78 * k, 1.72 * k], 1, 8, turn=.5))
	bw = lambda v: np.clip((15.4 + .7 - v[:, 2]) / 5.0, 0, 1)
	put(f, weed, 'head', [blade(c + V(x * .8, -1.6 + abs(x) * .3, .8) * k, c + V(x * 1.6, -2.6 + abs(x) * .4, -2.8 + abs(x) * .8) * k, .8, .5, belly=.4) for x in (-1.2, 1.2, -.5, .5)], deform=flow('beard', .24, 0, .8, 1.5, weight=bw))
	h = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.2
	A = lambda x, zz, y=0: h + V(x, y, zz)
	put(f, wood, 'handR', loft([A(0, -9.4), A(0, 11)], .5, 1, 6))
	put(f, iron, 'handR', [loft([A(0, 9.4), A(0, 12.2)], [.95, .8], 1, 6), blade(A(0, 11.6), A(.2, 18.0), 1.0, .5), loft([A(0, 12.2), A(2.0, 15.2), A(4.6, 15.4), A(6.0, 13.2), A(5.4, 10.8), A(3.6, 9.4)], [.7, 1.0, 1.15, 1.0, .75, .03], .5, 4, (0, 0, 1)), loft([A(0, -10.8), A(0, -9.2)], [.1, .6], 1, 6)])
	q = A(-1.4, 6.2, -.2)
	lamp = swing('lamp', A(0, 9.6), A(-1.4, 5.4))
	put(f, iron, 'handR', [loft([A(0, 9.6), q + V(0, 0, 2.8)], .2, 1, 4), loft([q + V(0, 0, 1.5), q + V(0, 0, 3.2)], [1.8, .2], 1, 6), loft([q + V(0, 0, -1.4), q + V(0, 0, -.6)], [1.1, 1.6], 1, 6)] + [loft([q + V(math.sin(o) * 1.3, math.cos(o) * 1.3, -.7), q + V(math.sin(o) * 1.4, math.cos(o) * 1.4, 1.6)], .2, 1, 4) for o in np.arange(4) * TAU / 4 + .4], deform=lamp)
	put(f, gas, 'handR', loft([q + V(0, 0, -.6), q + V(0, 0, 1.6)], [1.1, 1.25], 1, 6), deform=lamp)
	return a, P


def wassermann():
	"""Der Wassermann: kugelrunder Gastgeber, Froschmaul so breit wie der Zylinder, roter Bauch, der Rock läuft in Wellen aus."""
	a, _ = bosses.wassermann()
	f, P = bare(a, 8.9, '58ffd8', 'a0ffe0')
	coat = P.tone('coat', '04121c', '0a3c40', '16785c', '4cc48c')
	inn = P.tone('inn', '200418', '780c30', 'd42840', 'ff7460')
	skin = P.tone('skin', '082438', '1c6c6c', '58b890', 'c0f4a8')
	belly = P.tone('belly', '1c5058', '74a890', 'e0f0b8', 'fffff0')
	weed = P.tone('weed', *WEED)
	gold = P.tone('gold', *GOLD)
	black = P.tone('black', '050816', '0e1c34', '1e3a58', '4878a0')
	por = P.tone('por', '3c2c50', 'a89cb0', 'fff4e0', 'ffffff')
	blau = P.tone('blau', '0c1450', '1c3ca0', '3c78e0', '90c4ff')
	water = P.tone('water', '0a4c74', '18a0b0', '58e8d8', 'e0fff8')
	soul = P.glow('soul', '10d090', '58ffc0', 'd0ffec')
	eye = P.glow('eye', 'f09000', 'ffc828', 'fff480')
	j = f.joints
	wob = flow('belly', 0, 0, 0, weight=lambda v: np.clip((-v[:, 1] - .2) / 3.0, 0, 1) * np.clip((13.6 - v[:, 2]) / 2.5, 0, 1))
	put(f, inn, ['hips', 'spine', 'chest'], loft([(0, -.4, 7.2), (0, -1.2, 8.6), (0, -1.4, 10.6), (0, -.7, 12.6), (0, 0, 14.0)], [2.4, 3.4, 3.6, 3.0, 1.8], .9, 8, turn=.5), deform=wob)
	put(f, gold, 'spine', [block((s * .8, -4.65 + .25 * abs(i - 1), 11.8 - i * 1.4), (.4, .3, .4), (0, 45, 0)) for s in (1, -1) for i in range(3)], deform=wob)
	put(f, coat, ['spine', 'chest'], [hull([(s * x, y, z) for x, y, z in ((1.6, -2.6, 14.0), (3.9, -1.2, 13.8), (3.9, 1.4, 13.6), (3.7, -2.6, 11.0), (2.6, -3.5, 12.0), (3.5, -2.6, 8.0), (4.1, .4, 10.0), (1.0, 2.6, 13.8), (1.0, 3.2, 9.0), (3.4, 2.0, 8.4))]) for s in (1, -1)])
	put(f, gold, ['spine', 'chest'], [loft([(s * 1.5, -2.8, 14.2), (s * 2.6, -3.7, 12.0), (s * 3.5, -2.9, 8.2)], [.2, .34, .2], .8, 4) for s in (1, -1)])
	cut = lambda n, amt: lambda u: .1 + .9 * min(1, abs(((u + .5) % 1) - .5) * 4.0) * (1 - amt * abs(zig(u * TAU * n)))
	sheet(f, water, 'hips', gown(9.0, .15, 2.8, 6.8, 7, .18, .9, 1.8), 84, 8, flow('tails', .42, 2.0, 1.0), True, cut(5, .15))
	sheet(f, coat, 'hips', gown(9.6, 1.6, 3.0, 6.2, 7, .18, .9, 1.6), 84, 8, flow('tails', .40, 2.0, 1.0), True, cut(4, .3), inn)
	pud = lambda v, pose, uv: v + np.stack([.35 * np.sin(TAU * float(pose.get('t', 0)) + v[:, 1]), .3 * np.cos(TAU * float(pose.get('t', 0)) + v[:, 0]), 0 * v[:, 0]], 1)
	for q in 'LR':
		p = j['foot' + q][0]
		put(f, water, 'foot' + q, hull([(p[0] + math.sin(o) * r, p[1] - .9 - math.cos(o) * r, z) for r, z in ((2.9, 0), (2.2, .4)) for o in np.arange(8) * TAU / 8]), deform=pud)
	limbs(f, black, 'thigh', 'shin', [1.6, 1.4, 1.0, 1.3, .9])
	foot(f, black, 1.2, 3.0)
	limbs(f, coat, 'uarm', 'farm', [1.8, 1.6, 1.1, 1.4, 1.3])
	for q in 'LR':
		b, c = j['farm' + q]
		d = unit(c - b)
		put(f, inn, 'farm' + q, loft([b + d * 2.0, c], [1.4, 2.2], 1, 8))
		put(f, gold, 'farm' + q, loft([c - d * .3, c + d * .1], [2.25, 2.3], 1, 8))
		hand(f, skin, skin, q, 1.6, 1.3, 3, .5, .4)
	z = 14.5
	put(f, por, 'chest', [hull([(1.8, -2.0, z), (.4, -3.0, z + .2), (.2, -3.2, z - 1.4), (1.2, -2.6, z - 1.8), (0, -2, z - .5)], True), hull([(.9, -3.0, z - 1.0), (0, -3.6, z - 1.6), (0, -3.6, z - 2.8), (0, -2.6, z - 1.6)], True)])
	put(f, blau, 'chest', block((0, -3.4, z - .3), (.6, .35, .6), (0, 45, 0)))
	c, k = V(0, -.3, z), 1.12
	puffer = lambda v, pose, uv: (v - V(0, -1.2, z + .5)) * (1 + float(pose.get('puff', 0)) * np.clip((z + 1.0 - v[:, 2:3]) / 1.2, 0, 1)) + V(0, -1.2, z + .5)
	put(f, skin, 'head', H(c, k, (3.3, -.6, 1.5), (2.8, .9, 1.6), (2.4, -2.2, 1.5), (1.0, -3.1, 1.5), (2.4, .2, 3.0), (1.2, -2.0, 2.8), (1.0, 1.4, 2.8)))
	put(f, inn, 'head', H(c, k, (3.15, -.6, 1.5), (2.3, -2.15, 1.5), (.95, -3.0, 1.5), (2.9, -.6, .9), (2.0, -1.9, .9), (.9, -2.6, .9)))
	put(f, skin, 'jaw', H(c, k, (3.2, -.6, .95), (2.3, -2.15, .95), (.95, -2.95, .95), (2.4, .8, .8), (2.4, -.6, .1), (1.6, -1.8, .1)))
	put(f, belly, 'jaw', H(c, k, (2.4, -.6, .4), (1.8, -2.0, .45), (.8, -2.6, .45), (1.8, -1.0, -.9), (.8, -1.8, -1.1)), deform=puffer)
	for s in (1, -1):
		put(f, skin, 'head', at(c, (.8, -1.6, 2.4), (2.8, -1.2, 2.4), (.9, .2, 2.6), (2.7, .4, 2.4), (1.1, -.9, 4.3), (2.6, -.7, 4.1), s=s, k=k))
		put(f, eye, 'head', at(c, (1.0, -1.85, 2.9), (2.7, -1.5, 3.0), (1.3, -1.6, 3.7), (2.6, -1.3, 3.8), (1.8, -1.9, 2.5), (1.8, -.4, 3.2), s=s, k=k))
		put(f, black, 'head', at(c, (1.4, -2.1, 3.2), (2.3, -1.9, 3.2), (1.8, -2.1, 2.9), (1.8, -1.95, 3.45), (1.8, -1, 3.2), s=s, k=k))
		put(f, weed, 'head', blade(c + V(s * .4, -3.0, 1.9) * k, c + V(s * 5.2, -2.2, 3.6) * k, .8, .5, (0, -.3, -.9), (0, 0, 1)))
	bw = lambda v: np.clip((z + 2.2 - v[:, 2]) / 5.0, 0, 1)
	put(f, weed, 'head', [blade((s * 2.9, -.8 + .9 * i, z + 2.6), (s * (3.6 + .5 * i), -1.6 + 1.0 * i, z - 3.4 + .4 * i), 1.1, .4, (s * .6, 0, 0), (0, 1, 0)) for s in (1, -1) for i in range(2)], deform=flow('beard', .22, 0, .8, 1.5, weight=bw))
	h = V(.1, 1.3, z + 4.5)
	put(f, black, 'head', [loft([h, h + V(0, 0, .5)], [2.9, 2.8], 1, 8, turn=.5), loft([h + V(0, 0, .4), h + V(.5, .3, 5.4)], [1.8, 2.6], 1, 8, turn=.5)])
	put(f, inn, 'head', loft([h + V(.05, 0, .5), h + V(.15, .05, 1.6)], [1.95, 2.12], 1, 8, turn=.5))
	put(f, gold, 'head', block(h + V(.1, -2.05, 1.05), (.75, .25, .75), (0, 45, 0)))
	rw = lambda v: np.clip((v[:, 2] - h[2] - 1.0) / 5.5, 0, 1)
	put(f, weed, 'head', [blade(h + V(2.0, -.6, 1.0), h + V(2.4 + q, -.4, 7.2 - .7 * q), .7, .5) for q in (.4, 2.6)], deform=flow('reed', .10, 0, .4, 1.5, weight=rw))
	# Tasse rechts, Kanne links
	i0 = len(f.parts)
	cr = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.3
	q = cr + V(-.2, -1.1, .7)
	put(f, por, 'handR', [loft([q, q + V(0, 0, .5)], [1.3, 3.0], 1, 8), loft([q + V(0, 0, 3.4), q + V(0, 0, 2.2), q + V(0, 0, 1.0)], [1.0, 2.0, 2.2], 1, 8)])
	put(f, soul, 'handR', [loft([q + V(0, 0, .5), q + V(0, 0, 1.2)], [2.4, 2.2], 1, 8), loft([q + V(1.0, -1.6, .9), q + V(2.4, -2.2, 2.6), q + V(1.6, -2.0, 4.8)], [.5, .6, .03], .8, 6)])
	put(f, blau, 'handR', loft([q + V(0, 0, 1.6), q + V(0, 0, 2.1)], [2.25, 2.12], 1, 8))
	i1 = len(f.parts)
	cl = j['handL'][0] + unit(j['handL'][1] - j['handL'][0]) * 1.3
	e = cl + V(2.0, -.9, .1)
	put(f, por, 'handL', [loft([e + V(0, 0, z_) for z_ in (-1.8, -.8, .6, 1.7, 2.1)], [1.3, 2.4, 2.5, 1.5, 1.4], 1, 8), loft([e + V(1.6, -.3, -.4), e + V(3.6, -.7, .4), e + V(4.4, -.8, 2.4)], [.85, .6, .45], 1, 6), loft([e + V(-2.0, .2, 1.0), e + V(-3.6, .2, .8), e + V(-3.4, .2, -.8), e + V(-2.0, .2, -1.0)], .35, 1, 4, (0, 1, 0))])
	put(f, blau, 'handL', [loft([e + V(0, 0, -.3), e + V(0, 0, .3)], [2.55, 2.6], 1, 8), loft([e + V(0, 0, 2.0), e + V(0, 0, 2.5), e + V(0, 0, 3.2)], [1.6, 1.3, .1], 1, 8)])
	i2 = len(f.parts)
	upright(a, [(i0, i1, 'handR', cr), (i1, i2, 'handL', cl)])
	return a, P


NEW = {n: globals()[n] for n in ('ertrunkener', 'unke', 'tatzelwurm', 'nixe', 'wasserross', 'kettenkrebs', 'hakenmann', 'wassermann')}
