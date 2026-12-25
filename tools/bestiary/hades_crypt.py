"""Katakomben im neuen Stil: Aufhocker, Basilisk, Lehmgolem, Weiße Frau, Nachzehrer, Pestmaid, dazu Rattenkönig und Meister Veit."""
import models_new as old
import bosses
from carve import *
from rig import sway
from motion import flow
from hades_town import skull

BONE = ('1a1224', '7c6664', 'e8d8b4', 'fffbe6')
GOLD = ('1c0c10', '8a4410', 'f4b030', 'fff0a0')
DARK = ('04040c', '0a0c1a', '141830', '262e54')


def sym(*p):
	return hull(p, True)


def at(o, *p, s=1, k=1.0):
	return hull([V(o) + V(s * x, y, z) * k for x, y, z in p])


def aufhocker():
	"""Aufhocker: roter Kobold unter einem viel zu großen Felsbuckel, riesige Pranken, Grinsen bis zu den Ohren."""
	a, _ = old.aufhocker()
	f, P = bare(a, 6.9, 'ff9a5a', 'ffb080')
	skin = P.tone('skin', '1c0614', '6c1424', 'd4402c', 'ff8c50')
	stone = P.tone('stone', '0a0e20', '2a3458', '5c7298', 'b0c8d8')
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', '06040c', '10081a', '241030', '3c1c48')
	eye = P.glow('eye', 'ffa010', 'ffd030', 'fff080')
	j = f.joints
	put(f, skin, ['hips', 'spine', 'chest'], loft([(0, 0, 5.0), (0, -.2, 6.6), (0, 0, 8.4), (0, 0, 9.6)], [1.5, 1.6, 2.6, 1.6], .8, 6))
	# Felsbuckel: ein großer Block mit zwei Splittern
	put(f, stone, 'chest', [hull([(-2.6, 1.0, 9.0), (2.8, .8, 9.2), (-3.0, 3.2, 8.4), (3.0, 3.4, 8.0), (-2.2, 1.2, 12.0), (1.4, .8, 12.8), (-1.6, 3.4, 12.6), (2.4, 3.0, 11.6), (0, 4.6, 9.8), (-1.2, 3.4, 6.4), (1.4, 3.4, 6.2)]),
		blade((-1.4, 2.4, 11.6), (-2.6, 3.4, 15.4), 1.2, .8), blade((1.4, 2.4, 11.4), (3.2, 3.4, 14.2), 1.0, .8), blade((.2, 3.2, 12.0), (.4, 5.4, 14.8), 1.0, .8)])
	put(f, bone, 'chest', loft([(2.3, 1.4, 9.8), (2.0, -1.4, 9.2), (0, -2.3, 7.6), (-1.8, -1.2, 6.8)], .34, .5, 4, (0, 0, 1)))
	sheet(f, dark, 'hips', gown(6.0, 2.8, 1.6, 2.4, 5, .2), 40, 4, sway(.3), True, spikes(6, .5, 6))
	limbs(f, skin, 'uarm', 'farm', [1.15, 1.05, .65, 1.15, .7], .95)
	limbs(f, skin, 'thigh', 'shin', [1.2, 1.0, .6, .7, .45])
	foot(f, skin, .9, 2.0, bone)
	for q in 'LR':
		hand(f, skin, bone, q, 1.75, 1.6, 3, .5, .4)
	c = V(0, -.6, 9.3)
	k = 1.25
	H = lambda *p: hull([c + V(*q) * k for q in p] + [c + V(-q[0], q[1], q[2]) * k for q in p])
	put(f, skin, 'head', [H((1.7, -.6, 1.7), (1.2, .8, 2.2), (.8, -1.2, 2.6), (1.5, -1.2, .7), (.6, -1.8, .9), (1.2, .6, .4)), H((.3, -1.6, 1.6), (.35, -1.7, .9), (0, -3.0, .9), (0, -1.6, 1.9))])
	put(f, skin, 'head', [blade(c + V(s * 1.6, 0, 1.3) * k, c + V(s * 4.6, 1.0, 3.0) * k, 1.0, .4, (0, 0, -.4), (0, 0, 1)) for s in (1, -1)])
	put(f, dark, 'head', H((1.4, -1.35, .65), (.6, -1.9, .55), (1.1, -1.4, -.2), (.4, -1.8, -.2), (.5, -.6, .2)))
	put(f, skin, 'jaw', H((1.45, -.9, .1), (.7, -1.85, -.05), (.9, -1.4, -.8), (.4, -1.9, -.7), (1.1, -.2, -.5)))
	put(f, bone, 'head', [blade(c + V(x, -1.9 + abs(x) * .35, .75) * k, c + V(x, -1.95 + abs(x) * .35, .0) * k, .3 * k, .6) for x in (-1.05, -.55, .55, 1.05)])
	put(f, bone, 'jaw', [blade(c + V(x, -1.8 + abs(x) * .3, -.1) * k, c + V(x, -1.95 + abs(x) * .3, .65) * k, .3 * k, .6) for x in (-.8, 0, .8)])
	for s in (1, -1):
		put(f, dark, 'head', at(c, (.3, -1.6, 1.5), (1.5, -1.1, 2.3), (1.6, -1.05, 1.4), (.7, -1.65, 1.0), (.8, -.6, 1.6), s=s, k=k))
		put(f, eye, 'head', at(c, (.45, -1.75, 1.5), (1.4, -1.3, 2.05), (1.45, -1.25, 1.5), (.75, -1.75, 1.15), (.8, -.6, 1.6), s=s, k=k))
	return a, P


def basilisk():
	"""Basilisk: Hahnenkopf mit einem Kamm wie eine rote Axt, darunter grüner Echsenleib mit Zackengrat."""
	a, _ = old.basilisk()
	f, P = bare(a, 6.7, 'c0ff50', 'e0ff80')
	scale = P.tone('scale', '04121c', '08404a', '12866a', '5cdc84')
	fea = P.tone('feather', '1a0620', '5a1048', 'a82460', 'f46484')
	comb = P.tone('comb', '2a0410', '88101c', 'ec3024', 'ff8a50')
	beak = P.tone('beak', *GOLD)
	dark = P.tone('dark', *DARK)
	eye = P.glow('eye', 'c0d800', 'f0ff30', 'ffffa0')
	j = f.joints
	put(f, scale, ['hips', 'spine', 'chest', 'neck'], loft([(0, 4.6, 5.0), (0, 2.6, 5.4), (0, -.4, 5.8), (0, -2.8, 6.0), (0, -4.0, 7.6), (0, -4.3, 9.4)], [1.6, 2.4, 2.1, 2.5, 1.4, 1.1], 1, 6))
	T = [j[f'tail{i}'] for i in range(f.tail)]
	names = [f'tail{i}' for i in range(f.tail)]
	put(f, scale, ['hips'] + names, loft([(0, 3.8, 5.0), T[0][0], T[1][0], T[2][0], T[3][0], T[3][1]], [1.6, 1.5, 1.05, .75, .6, .1], 1, 6))
	put(f, comb, names[-1:], [blade(T[3][1] - V(0, 1.2, .8), T[3][1] + V(.4, 1.6, 2.4), 1.0, .4, side=(0, 1, -.5))])
	put(f, comb, ['hips', 'spine', 'chest', 'tail0', 'tail1'], [blade((0, y, z), (0, y + 1.8, z + h), 1.1, .3, side=(0, 1, 0)) for y, z, h in ((-1.8, 7.6, 3.0), (.6, 7.2, 3.0), (3.0, 6.8, 2.7), (5.4, 5.4, 2.2), (7.8, 4.2, 1.7))])
	put(f, fea, 'neck', [blade((math.sin(q) * (.9 + .5 * r), -4.2 + .8 * r + math.cos(q) * .9, 10.0 - 1.4 * r), (math.sin(q) * (3.0 + .5 * r), -4.2 + 1.0 * r + math.cos(q) * 2.8, 7.6 - 1.3 * r), 1.0, .35, (0, 0, .5), (math.cos(q), -math.sin(q), 0), .45, .7) for r in (1, 0) for q in np.linspace(-2.9, 2.9, 7 if r else 6)])
	for q, s in (('L', 1), ('R', -1)):
		put(f, fea, 'wing' + q, [blade((s * (1.8 + .4 * i), -1.8 + .2 * i, 6.8 + .5 * i), (s * (3.4 + 1.5 * i), 4.2 - .8 * i, 6.0 + 2.0 * i), 1.15, .3, (0, 0, .5), (0, .3, 1), .45, .7) for i in range(4)])
		put(f, comb, 'wing' + q, loft([(s * 1.6, -2.0, 6.8), (s * 3.0, -1.6, 8.4), (s * 4.6, .4, 9.8)], [.8, .7, .1], 1, 6))
		put(f, scale, ['thigh' + q, 'shin' + q], loft([j['thigh' + q][0], (j['thigh' + q][0] + j['thigh' + q][1]) / 2, j['shin' + q][0], j['shin' + q][1]], [1.5, 1.6, .8, .5], 1.1, 6))
		put(f, scale, ['uarm' + q, 'farm' + q], loft([j['uarm' + q][0], (j['uarm' + q][0] + j['uarm' + q][1]) / 2, j['farm' + q][0], j['farm' + q][1]], [1.3, 1.25, .7, .5], 1.1, 6))
		for bn, p in (('hand' + q, j['farm' + q][1]), ('foot' + q, j['shin' + q][1])):
			e = V(p[0], p[1] - .4, .5)
			put(f, scale, bn, loft([p + V(0, .2, .3), e, e + V(0, -1.2, -.2)], [.6, .8, .7], .7, 6))
			put(f, beak, bn, [blade(e + V(x, -.8, .0), e + V(x * 1.7, -2.9, -.4), .45, .8) for x in (-.7, 0, .7)] + [blade(e + V(0, .3, 0), e + V(0, 1.9, -.3), .4, .8)])
	h, k = j['head'][0], 1.35
	put(f, fea, 'head', hull([h + V(s * x, y, z) * k for s in (1, -1) for x, y, z in ((1.2, -.4, 1.1), (1.3, .3, -.2), (.5, .9, 1.2), (.5, -1.4, .9), (.8, -1.4, -.4), (.4, 1.0, -.6))]))
	put(f, beak, 'head', hull([h + V(s * x, y, z) * k for s in (1, -1) for x, y, z in ((.85, -1.2, .5), (.85, -1.1, -.35), (.3, -1.5, .9), (.3, -2.6, .7), (0, -3.6, -.7), (.35, -2.5, -.2))]))
	put(f, beak, 'jaw', hull([h + V(s * x, y, z) * k for s in (1, -1) for x, y, z in ((.7, -1.0, -.4), (.6, -1.0, -.95), (0, -2.7, -1.1), (.2, -2.4, -.75))]))
	put(f, comb, 'head', [blade(h + V(0, y, .7) * k, h + V(0, y + d, z) * k, .95, .3, side=(0, 1, 0), root=.8) for y, d, z in ((-1.1, -.9, 2.8), (-.4, -.1, 4.2), (.4, 1.0, 3.9), (.9, 2.0, 2.7))])
	put(f, comb, 'jaw', [blade(h + V(s * .4, -1.2, -.8) * k, h + V(s * .5, -1.4, -3.0) * k, .6, .6) for s in (1, -1)])
	for s in (1, -1):
		put(f, dark, 'head', at(h, (.7, -1.45, .8), (1.3, -.3, .9), (1.4, -.5, .1), (.95, -1.35, .1), (.6, -.5, .4), s=s, k=k))
		put(f, eye, 'head', at(h, (.85, -1.4, .68), (1.38, -.55, .75), (1.4, -.7, .22), (1.0, -1.35, .22), (.6, -.5, .4), s=s, k=k))
	return a, P


def lehmgolem():
	"""Lehmgolem: gestapelte Tonblöcke, riesige Fäuste, winziger Kopf. In den Fugen glüht es blau."""
	a, _ = old.lehmgolem()
	f, P = bare(a, 6.9, '7af0ff', 'a0f4ff')
	clay = P.tone('clay', '1a0a18', '5c2a34', 'b06a48', 'eab47c')
	fired = P.tone('fired', '16061a', '561428', 'a83430', 'ec7448')
	dark = P.tone('dark', '0a0510', '180a1c', '34162a', '54283c')
	glow = P.glow('glow', '0c80e0', '28d0ff', 'a0f4ff')
	j = f.joints
	put(f, glow, ['hips', 'spine', 'chest'], loft([(0, 0, 6.2), (0, 0, 8.2), (0, -.2, 10.0)], [1.7, 1.6, 2.6], .75, 6))
	put(f, clay, 'hips', hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((2.5, -1.5, 7.2), (2.5, 1.5, 7.2), (1.6, -1.6, 5.0), (1.6, 1.4, 5.0), (.6, -2.2, 6.6))]))
	put(f, fired, 'spine', block((0, -.1, 8.4), (1.9, 1.6, .55), cut=.3))
	put(f, clay, 'chest', hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((4.0, -1.6, 13.0), (4.0, 1.8, 13.0), (2.4, 2.4, 13.8), (2.6, -1.9, 13.8), (3.6, -2.6, 11.6), (2.4, -2.4, 9.3), (2.4, 1.8, 9.3), (3.4, 2.4, 11.0))]))
	put(f, fired, 'chest', [hull([(s * x, y, z) for x, y, z in ((.35, -2.8, 13.2), (3.4, -2.3, 13.0), (3.3, -2.9, 11.3), (.35, -3.3, 11.0), (1.0, -2.0, 12), (3.2, -1.8, 12))]) for s in (1, -1)])
	put(f, glow, 'chest', hull([(.55, -3.3, 12.2), (0, -3.5, 13.4), (0, -3.6, 10.6), (0, -2.6, 12.0)], True))
	put(f, fired, 'chest', hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((2.6, 2.4, 13.0), (2.2, 2.9, 10.4), (.8, 3.3, 12.6), (.8, 3.3, 10.8), (2.0, 1.8, 11.6))]))
	for q, s in (('L', 1), ('R', -1)):
		o, b = j['uarm' + q]
		c = j['farm' + q][1]
		d = unit(c - b)
		t = j['hand' + q][1]
		put(f, glow, ['uarm' + q, 'farm' + q], loft([o, b, c], [.95, .85, .95], 1, 6))
		put(f, clay, 'uarm' + q, loft([o + (b - o) * .2, o + (b - o) * .85], [1.4, 1.25], 1, 6))
		put(f, fired, 'uarm' + q, at(o, (-1.6, -1.8, 1.4), (-1.6, 1.8, 1.4), (1.6, -1.7, 1.9), (1.6, 1.7, 1.9), (3.0, -1.6, .2), (3.0, 1.6, .2), (2.2, -1.7, -1.4), (2.2, 1.7, -1.4), (-.8, -2.0, -.8), (-.8, 2.0, -.8), s=s))
		put(f, clay, 'farm' + q, loft([b + d * .5, b + d * 2.2, c + d * .1], [1.3, 2.1, 1.9], 1, 6))
		put(f, fired, 'farm' + q, loft([b + d * 2.0, c + d * .0], [2.3, 2.25], 1, 6))
		g = c + d * 1.9
		put(f, clay, 'hand' + q, at(g, (-1.9, -1.9, 1.3), (1.9, -1.9, 1.3), (-1.9, 1.9, 1.3), (1.9, 1.9, 1.3), (-2.2, -2.1, -.6), (2.2, -2.1, -.6), (-2.2, 2.1, -.6), (2.2, 2.1, -.6), (-1.6, -1.6, -1.8), (1.6, -1.6, -1.8), (-1.6, 1.6, -1.8), (1.6, 1.6, -1.8)))
		put(f, dark, 'hand' + q, [loft([g + V(x * s, -2.15, .9), g + V(x * s, -2.2, -1.5)], .14, 1, 4) for x in (-.8, .1, 1.0)])
		u, k = j['thigh' + q]
		m = j['shin' + q][1]
		put(f, glow, ['thigh' + q, 'shin' + q], loft([u, k, m], [1.0, .9, 1.0], 1, 6))
		put(f, clay, 'thigh' + q, loft([u, u + (k - u) * .8], [1.7, 1.5], 1, 6))
		put(f, fired, 'shin' + q, loft([k + (m - k) * .2, m], [1.5, 2.0], 1, 6))
		p = j['foot' + q][0]
		put(f, clay, 'foot' + q, at(p, (-1.5, 1.2, .5), (1.5, 1.2, .5), (-1.6, 1.4, -.9), (1.6, 1.4, -.9), (-1.7, -2.8, -.9), (1.7, -2.8, -.9), (-1.2, -2.0, .1), (1.2, -2.0, .1)))
	z = 12.9
	put(f, clay, 'head', hull([(s * x, y, zz) for s in (1, -1) for x, y, zz in ((1.6, -2.4, z + 3.0), (1.6, .6, z + 3.0), (1.1, -1.8, z + 3.6), (1.1, .4, z + 3.6), (1.8, -2.4, z + .5), (1.8, .4, z + .3), (1.1, -2.9, z + 1.0), (1.1, -2.8, z + .1))]))
	put(f, fired, 'head', hull([(s * x, y, zz) for s in (1, -1) for x, y, zz in ((1.85, -2.6, z + 3.1), (1.7, -2.9, z + 2.4), (.3, -3.2, z + 2.5), (.3, -2.7, z + 3.3), (1.0, -2, z + 2.7))]))
	for s in (1, -1):
		put(f, dark, 'head', at((0, 0, z), (.25, -2.75, 2.3), (1.6, -2.5, 2.4), (1.6, -2.65, 1.4), (.35, -2.95, 1.4), (.8, -2, 1.8), s=s))
		put(f, glow, 'head', at((0, 0, z), (.4, -2.95, 2.1), (1.45, -2.7, 2.25), (1.45, -2.85, 1.55), (.6, -3.0, 1.55), (.8, -2, 1.8), s=s))
	return a, P


def weisse_frau():
	"""Weiße Frau: weißer Kegel aus Schleier, darin nur ein schwarzes Gesichtsloch mit zwei Lichtern und offenem Mund."""
	a, _ = old.weisse_frau()
	f, P = bare(a, 6.9, '6ad8ff', 'e0f8ff')
	dress = P.tone('dress', '14285c', '5484b8', 'd4ecfa', 'ffffff')
	inner = P.tone('inner', '08102c', '14306c', '2c60a8', '5a9cdc')
	skin = P.tone('skin', '14285c', '5c94c0', 'b8e4ec', 'f0ffff')
	void = P.tone('void', '03040e', '050818', '0a1028', '101a40')
	silver = P.tone('silver', '101a34', '4a6490', 'a8c4e0', 'ffffff')
	eye = P.glow('eye', '30a8ff', '88e4ff', 'e8ffff')
	j = f.joints
	sheet(f, dress, ['hips', 'spine'], gown(11.6, .6, 1.2, 4.8, 6, .22, .9, 3.4, 1.5), 72, 8, sway(1.1, 2, .2), True, spikes(8, .5, 3), inner)
	sheet(f, inner, ['hips', 'spine'], gown(11.0, -.8, 1.0, 3.4, 4, .22, .9, 5.2, 1.4), 40, 7, sway(1.4, 3, .2), True, spikes(5, .5, 9))
	put(f, dress, ['spine', 'chest'], loft([(0, 0, 10.6), (0, 0, 11.8), (0, 0, 13.4), (0, 0, 14.0)], [1.2, 1.1, 2.0, .9], .75, 6))
	limbs(f, dress, 'uarm', 'farm', [.95, .8, .65, .9, .5])
	for q, s in (('L', 1), ('R', -1)):
		b, c = j['farm' + q]
		put(f, dress, 'farm' + q, [blade(b + (c - b) * .3 + V(0, y, 0), c + V(s * .3, y * 2.0 + 1.0, -4.4), 1.3, .3, side=(0, 1, 0), belly=.45) for y in (-.2, .7)])
		hand(f, skin, skin, q, 1.05, 2.0, 3, .5, .1)
	put(f, silver, 'spine', loft([(0, 0, 10.7), (0, 0, 11.3)], [1.45, 1.4], .85, 8))
	z, k = 13.6, 1.35
	c = V(0, 0, z)
	H = lambda *p: hull([c + V(s * x, y, zz) * k for s in (1, -1) for x, y, zz in p])
	put(f, skin, 'head', H((1.0, -.9, 2.2), (1.05, -.8, 1.2), (.35, -1.35, .0), (.4, -1.45, 2.3), (.4, -.5, .1), (.8, .4, 1.4), (.5, 0, 2.9)))
	for s in (1, -1):
		put(f, void, 'head', at(c, (.15, -1.5, 1.95), (1.0, -1.0, 2.1), (.95, -1.05, 1.2), (.45, -1.45, 1.15), (.5, -.6, 1.6), s=s, k=k))
		put(f, eye, 'head', at(c, (.35, -1.6, 1.75), (.75, -1.35, 1.8), (.7, -1.4, 1.4), (.45, -1.55, 1.4), (.5, -.6, 1.6), s=s, k=k))
	put(f, void, 'head', hull([c + V(x, y, zz) * k for x, y, zz in ((.32, -1.45, .8), (-.32, -1.45, .8), (.25, -1.5, .1), (-.25, -1.5, .1), (0, -.8, .4))]))
	# Schleier: große Haube, vorn offen
	veil = lambda u, q: (math.sin((u - .5) * 4.4) * (1.5 + 2.6 * q) * (1 + .14 * q * zig(u * TAU * 4)), math.cos((u - .5) * 4.4) * (1.3 + 1.7 * q) + .3 + 3.0 * q * q, z + 4.7 - 10.5 * q ** 1.25 + .5 * math.cos((u - .5) * 3))
	sheet(f, dress, 'head', veil, 33, 7, sway(.7), cutout=spikes(6, .35, 4), inner=inner)
	put(f, dress, 'head', H((1.25, -1.0, 2.6), (1.3, .5, 2.4), (.6, -.9, 3.6), (.5, .8, 3.6), (0, -1.55, 2.6), (1.0, .9, 2.0)))
	put(f, silver, 'head', [blade(c + V(x * k, -1.6 * k + abs(x) * .7, 2.6 * k), c + V(x * 1.7 * k, -1.8 * k + abs(x) * .8, (5.2 - abs(x) * 1.1) * k), .42, .6) for x in (-1.0, -.5, 0, .5, 1.0)])
	return a, P


def nachzehrer():
	"""Nachzehrer: runder Leib, der fast nur aus einem senkrecht gezähnten Bauchmaul besteht, Leichentuch wie eine lange Zunge."""
	a, _ = old.nachzehrer()
	f, P = bare(a, 6.9, 'd890ff', 'f0b0ff')
	flesh = P.tone('flesh', '1c0e34', '5c3478', 'b484b4', 'f0ccd4')
	linen = P.tone('linen', '1c1630', '645880', 'c8bcb0', 'fff8e4')
	maw = P.tone('maw', '18020c', '5c0820', 'b81c34', 'ff5450')
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', '08040e', '140a1e', '281638', '40285a')
	eye = P.glow('eye', 'a028e8', 'd868ff', 'f8c8ff')
	j = f.joints
	put(f, flesh, ['hips', 'spine', 'chest'], hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((3.6, -1.0, 7.4), (3.2, 2.0, 7.4), (2.4, -3.0, 8.2), (2.2, -2.8, 5.6), (2.0, 1.8, 5.0), (3.4, -.6, 10.6), (3.0, 1.8, 10.6), (1.6, -2.2, 11.4), (1.4, 1.6, 12.2), (1.0, -3.7, 7.0))]))
	put(f, maw, 'spine', hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((2.3, -3.15, 7.6), (1.3, -3.4, 9.4), (1.3, -3.6, 5.7), (0, -3.9, 9.8), (0, -4.0, 5.3), (1, -2, 7.5))]))
	put(f, dark, 'spine', hull([(s * x, y, z) for s in (1, -1) for x, y, z in ((1.7, -3.55, 7.6), (.9, -3.8, 8.9), (.9, -3.95, 6.2), (0, -3, 7.5))]))
	put(f, bone, 'spine', [blade((x, -3.7 + abs(x) * .28, 9.7 - abs(x) * .7), (x * .9, -4.3 + abs(x) * .3, 7.5), .48, .6) for x in (-1.5, -.5, .5, 1.5)] + [blade((x, -3.8 + abs(x) * .28, 5.4 + abs(x) * .7), (x * .9, -4.4 + abs(x) * .3, 7.5), .48, .6) for x in (-1.0, 0, 1.0)])
	tongue = lambda u, q: ((u - .5) * (1.8 + 1.6 * q) + .3 * q, -3.6 - 1.7 * math.sin(q * 1.8) - .2 * zig(u * TAU * 1.5), 6.6 - 6.0 * q)
	sheet(f, linen, 'spine', tongue, 7, 7, sway(.4, .6), cutout=spikes(2, .25, 5))
	put(f, linen, 'chest', [loft([(3.8, .4, 11.4), (1.8, -2.6, 11.0), (-1.4, -3.0, 10.2), (-3.9, -.6, 9.2)], [.8, 1.0, 1.0, .7], .35, 4, (0, 0, 1))])
	wide = lambda u, q: (lambda s: (s * (3.4 + 1.2 * q), 2.0 + 1.6 * q - 1.0 * s * s * (1 - q) + .5 * q * zig(s * math.pi * 3), 12.2 - 8.8 * q))(2 * u - 1)
	sheet(f, linen, 'chest', wide, 26, 6, sway(.5), cutout=spikes(5, .35, 7), inner=dark)
	limbs(f, flesh, 'uarm', 'farm', [1.7, 1.6, 1.1, 1.5, .9])
	limbs(f, flesh, 'thigh', 'shin', [1.7, 1.5, 1.0, 1.1, .8])
	foot(f, flesh, 1.05, 2.0)
	for q in 'LR':
		b, c = j['farm' + q]
		put(f, linen, 'farm' + q, [loft([b + (c - b) * t, b + (c - b) * (t + .2)], [1.45 - .3 * t, 1.4 - .3 * t], 1, 6) for t in (.35, .72)])
		hand(f, flesh, dark, q, 1.75, 1.5, 3, .45, .4)
	c, k = V(0, -.8, 10.9), 1.25
	H = lambda *p: hull([c + V(s * x, y, z) * k for s in (1, -1) for x, y, z in p])
	put(f, flesh, 'head', H((1.4, -.8, 2.2), (1.2, .8, 2.2), (.7, -.9, 3.0), (1.5, -1.0, .8), (.8, -1.6, .7), (1.2, .6, .4), (.5, -1.5, 2.2)))
	put(f, maw, 'head', H((1.1, -1.5, .7), (.9, -1.4, .0), (.3, -1.75, .6), (.3, -.8, .2)))
	put(f, flesh, 'jaw', H((1.5, -.8, .2), (1.0, -1.7, .1), (1.1, -1.5, -.7), (.4, -1.8, -.7), (1.2, -.2, -.5)))
	put(f, bone, 'jaw', [blade(c + V(s * .7, -1.7, .0) * k, c + V(s * .75, -1.85, 1.0) * k, .36, .7) for s in (1, -1)])
	put(f, linen, 'head', H((1.55, -.8, 2.6), (1.45, .9, 2.4), (.7, -1.4, 2.8), (.5, .4, 3.7), (1.5, .8, 1.2), (.6, 1.3, 1.6)))
	put(f, linen, 'head', hull([c + V(x, y, z) * k for x, y, z in ((-1.55, -.9, 2.5), (.1, -1.75, 2.6), (.1, -1.8, 1.9), (-1.6, -1.0, 1.0), (-.5, -1.75, 1.2), (-.8, -.5, 1.8))]))
	put(f, dark, 'head', at(c, (.1, -1.65, 2.2), (1.45, -1.0, 2.5), (1.5, -1.05, 1.2), (.5, -1.65, 1.1), (.8, -.5, 1.7), k=k))
	put(f, eye, 'head', at(c, (.3, -1.8, 2.05), (1.3, -1.25, 2.25), (1.35, -1.25, 1.4), (.6, -1.75, 1.3), (.8, -.5, 1.7), k=k))
	return a, P


def pestmaid():
	"""Pestmaid: großer Zylinder, langer weißer Schnabel, giftgrün leuchtendes Räucherfass, eine rote Schalfahne."""
	a, _ = old.pestmaid()
	h = V(a.fig.bones['censer'][1])
	f, P = bare(a, 6.7, 'b0ff40', 'd0ff70')
	robe = P.tone('robe', '06101c', '0e3040', '1e6460', '4cac8c')
	black = P.tone('black', '05050e', '10122a', '22264a', '444c7c')
	bone = P.tone('bone', *BONE)
	brass = P.tone('brass', *GOLD)
	scarf = P.tone('scarf', '28041a', '84102a', 'e03030', 'ff7c50')
	glow = P.glow('glow', '48b000', '90f020', 'd8ff70')
	j = f.joints
	sheet(f, robe, ['hips', 'spine'], gown(11.6, .4, 1.4, 4.4, 6, .2, .92, .8, 1.2), 72, 7, sway(.5), True, spikes(8, .2, 3), black)
	put(f, robe, ['spine', 'chest'], loft([(0, 0, 10.4), (0, 0, 11.6), (0, 0, 13.4), (0, 0, 14.4)], [1.5, 1.4, 2.3, 1.0], .75, 6))
	put(f, black, 'chest', [blade((math.sin(q) * .8, -math.cos(q) * .7, 14.6), (math.sin(q) * 3.8, -math.cos(q) * 2.8, 11.4), 1.5, .3, (0, 0, .6), (math.cos(q), math.sin(q), 0), .5, .7) for q in (-2.6, -1.6, -.65, .65, 1.6, 2.6)])
	put(f, brass, 'spine', [loft([(0, 0, 10.4), (0, 0, 11.2)], [1.7, 1.6], .9, 8), hull([(.6, -1.6, 10.8), (0, -1.8, 11.6), (0, -1.8, 10.0), (0, -1, 10.8)], True)])
	limbs(f, robe, 'uarm', 'farm', [1.1, 1.0, .8, 1.25, 1.3])
	for q in 'LR':
		hand(f, black, black, q, 1.15, 1.2, 3, .4, .5)
	z, k = 13.8, 1.3
	c = V(0, 0, z)
	H = lambda *p: hull([c + V(s * x, y, zz) * k for s in (1, -1) for x, y, zz in p])
	put(f, scarf, 'chest', loft([(0, -.1, 13.6), (0, -.2, 14.4), (0, -.2, 15.2)], [1.6, 2.0, 1.5], .95, 6))
	flag = lambda u, q: (1.0 + (u - .5) * (1.8 + 1.4 * q) + .8 * q, 1.0 + 7.5 * q, 14.6 - 2.0 * q + .9 * zig(q * 7) * q)
	sheet(f, scarf, 'chest', flag, 5, 9, sway(1.2, .3, .3), cutout=spikes(2, .3, 1))
	put(f, black, 'head', H((1.2, .3, 2.4), (1.3, .5, .4), (.6, 1.4, 1.8), (.7, 1.2, 0), (1.0, -.6, .2), (1.0, -.6, 2.4)))
	put(f, bone, 'head', [H((1.05, -.7, 2.2), (1.15, -.8, 1.2), (.6, -1.5, 2.2), (.7, -1.3, .5), (.3, -.5, .3)), hull([c + V(s * x, y, zz) * k for s in (1, -1) for x, y, zz in ((.65, -1.3, 1.7), (.75, -1.2, .8), (.4, -2.7, 1.3), (.45, -2.6, .5), (0, -4.9, -1.2), (.15, -4.0, .1))])])
	for s in (1, -1):
		put(f, brass, 'head', at(c, (.2, -1.55, 2.2), (1.15, -.9, 2.35), (1.3, -.95, 1.35), (.5, -1.6, 1.1), (.6, -.5, 1.8), s=s, k=k))
		put(f, glow, 'head', at(c, (.38, -1.68, 2.02), (1.02, -1.2, 2.1), (1.12, -1.2, 1.5), (.6, -1.68, 1.35), (.6, -.5, 1.8), s=s, k=k))
	T = lambda *q: [c + V(*p) * k for p in q]
	put(f, black, 'head', [loft(T((0, .1, 2.2), (0, .2, 2.6)), [3.0, 2.8], 1, 8, turn=.5), loft(T((0, .3, 2.5), (0, .5, 5.2)), [1.5, 1.75], 1, 8, turn=.5)])
	put(f, scarf, 'head', [loft(T((0, .3, 2.55), (0, .35, 3.2)), [1.68, 1.72], 1, 8, turn=.5), blade(c + V(1.4, .2, 3.0) * k, c + V(3.2, 1.0, 5.0) * k, .8, .3)])
	# Räucherfass
	for i in range(5):
		put(f, brass, 'censer', loft([h + V(0, 0, -.2 - .8 * i), h + V(0, 0, -.6 - .8 * i), h + V(0, 0, -1.0 - .8 * i)], [.08, .34, .08], 1, 4))
	o = h + V(0, 0, -5.2)
	put(f, glow, 'censer', loft([o + V(0, 0, -.6), o + V(0, 0, .8)], [1.45, 1.3], 1, 6))
	put(f, brass, 'censer', [loft([o + V(0, 0, -1.7), o + V(0, 0, -.3)], [.7, 1.8], 1, 6), loft([o + V(0, 0, .5), o + V(0, 0, 1.7)], [1.75, .4], 1, 6)] + [loft([o + V(math.sin(q) * 1.6, math.cos(q) * 1.6, -.5), o + V(math.sin(q) * 1.55, math.cos(q) * 1.55, .7)], .24, 1, 4) for q in np.arange(6) * TAU / 6])
	put(f, glow, 'censer', [loft([o + V(x, y, 1.0), o + V(x * 3, y * 2 + .8, 2.8), o + V(x * 1.6, y + 1.8, 5.2)], [.5, .8, .03], .8, 6) for x, y in ((.5, .2), (-.6, .5))], deform=old.flames)
	return a, P


def bell(c, r, h, t=1.0):
	c = V(c)
	return loft([c, c + V(0, 0, h * .18), c + V(0, 0, h * .55), c + V(0, 0, h * .85), c + V(0, 0, h)], [r, r * .8, r * .66, r * .55, r * .25], 1, 8, turn=.5)


def rattenkoenig():
	"""Rattenkönig: geduckter Keil mit rotem Königsmantel, riesige Schneidezähne, Zackenkrone, hinten das Knäuel der Brut."""
	a, _ = bosses.rattenkoenig()
	f, P = bare(a, 8.7, 'ff90b0', 'ffb0c0')
	fur = P.tone('fur', '120816', '442434', '8c5c50', 'cc9c74')
	grey = P.tone('grey', '0c0818', '2c2444', '605078', 'a090ac')
	pink = P.tone('pink', '2c0c20', '8c3050', 'ec7c84', 'ffc4b0')
	robe = P.tone('robe', '180318', '5a0828', 'b01838', 'f44c48')
	erm = P.tone('erm', '28244c', '8078a8', 'ece8f0', 'ffffff')
	black = P.tone('black', *DARK)
	bone = P.tone('bone', *BONE)
	gold = P.tone('gold', *GOLD)
	eye = P.glow('eye', 'e01030', 'ff3848', 'ffb0a0')
	j = f.joints
	put(f, fur, ['hips', 'spine', 'chest', 'neck'], loft([(0, 5.8, 4.4), (0, 3.6, 5.4), (0, .8, 6.6), (0, -2.2, 6.4), (0, -4.4, 6.8), (0, -5.6, 7.4)], [1.6, 3.4, 3.3, 3.0, 2.1, 1.6], .95, 8))
	put(f, fur, ['hips', 'spine', 'chest'], [blade((s * 2.6, y, 5.2), (s * 4.3, y + 2.4, 3.4), 1.0, .5) for s in (1, -1) for y in (-1.8, .6, 3.0)])

	def mantle(u, q):
		s = 2 * u - 1
		b = s * (1.3 + .25 * q)
		R = (2.7 + 1.75 * math.sin(min(1, q * 1.15 + .05) * math.pi * .62)) * (1 + (.05 + .13 * q) * zig(s * math.pi * 4))
		top = 6.9 + 1.2 * math.sin(math.pi * min(1, q * 1.1)) - 4.4 * max(0, q - .45) ** 1.3
		return math.sin(b) * R * (1 + .22 * q), -3.4 + 10.6 * q, max(.6, top + math.cos(b) * R * .98 - .1)
	sheet(f, robe, ['hips', 'spine', 'chest'], mantle, 33, 9, flow('robe', .22, 1.5, .9), cutout=spikes(6, .25, 6), inner=black)
	hem = [(math.sin(q) * 2.9, -3.2 - .8 * math.cos(q), 6.8 + math.cos(q) * 2.5) for q in np.linspace(-1.9, 1.9, 8)]
	put(f, erm, ['chest', 'neck'], [loft([p, r], [1.15, 1.15], .9, 6, (0, 1, 0)) for p, r in zip(hem, hem[1:])], line=901)
	put(f, black, ['chest', 'neck'], [blade(V(p) * V(1.2, 1, 1) + V(0, -1.0, .7), V(p) * V(1.25, 1, 1) + V(0, -1.05, -.8), .34, .5) for p in hem[1:-1]])
	T = [j[f'tail{i}'] for i in range(f.tail)]
	names = [f'tail{i}' for i in range(f.tail)]
	put(f, pink, ['hips'] + names, loft([T[0][0] - V(0, .8, 0)] + [t[0] for t in T] + [T[-1][1]], [1.0, .9, .8, .7, .6, .45, .05], 1, 6))
	knot = V(T[2][1])
	put(f, pink, 'tail2', [loft([knot + V(math.sin(q) * 1.3, math.cos(q) * 1.1, .7 * math.sin(q * 2 + t)) for q in np.linspace(0, TAU, 7)], .42, 1, 4, (0, 0, 1)) for t in (0, 2)])

	def rat(mat, bn, c, yaw, k, i, cable=None):
		R = euler(0, 0, yaw)
		c = V(c)
		q = lambda x, y, z: c + R @ V(x, y, z) * k
		wig = lambda v, pose, uv: (v - c) @ euler(0, 7 * math.sin(TAU * (2 * float(pose.get('t', 0)) + i * .37)), 12 * math.sin(TAU * (2 * float(pose.get('t', 0)) + i * .23))).T + c
		put(f, mat, bn, hull([q(s * x, y, z) for s in (1, -1) for x, y, z in ((.9, .9, .6), (1.0, .8, -.6), (.8, -.8, .8), (.8, -.8, -.5), (.2, -2.8, -.2), (.2, 1.6, .0), (.3, .4, 1.2))]), deform=wig)
		put(f, pink, bn, [blade(q(s * .5, -.6, .8), q(s * 1.3, -.2, 2.0), .5 * k, .4) for s in (1, -1)], deform=wig)
		put(f, eye, bn, [hull([q(s * x, y, z) for x, y, z in ((.25, -1.9, .5), (.7, -1.3, .8), (.75, -1.3, .3), (.4, -1.4, .3))]) for s in (1, -1)], deform=wig)
		if cable is not None:
			put(f, pink, bn, loft([q(0, 1.4, 0), (q(0, 1.6, 0) + cable) / 2 + V(0, 0, .5), cable], .3, 1, 4))
	for i, (m, x, y, z, yaw) in enumerate(((grey, 3.2, 11.0, 1.7, 100), (fur, -3.1, 10.6, 1.7, -110), (grey, 1.9, 13.6, 2.2, 160), (fur, -2.0, 13.2, 2.2, -160))):
		rat(m, 'tail2', (x, y, z), yaw, 1.25, i, knot)
	for q, s in (('L', 1), ('R', -1)):
		for u, l, w in (('uarm', 'farm', [1.5, 1.4, .8, .8, .6]), ('thigh', 'shin', [1.9, 1.8, .9, .7, .6])):
			o, b = j[u + q]
			c = j[l + q][1]
			put(f, fur, [u + q, l + q], loft([o, (o + b) / 2, b, (b + c) / 2, c], w, 1.1, 6))
		for bn, p in (('hand' + q, j['farm' + q][1]), ('foot' + q, j['shin' + q][1])):
			e = V(p[0], p[1] - .4, .55)
			put(f, pink, bn, loft([p + V(0, .2, .2), e, e + V(0, -1.4, -.1)], [.65, .9, .85], .7, 6))
			put(f, bone, bn, [blade(e + V(x, -1.0, .1), e + V(x * 1.6, -3.4, -.5), .42, .8) for x in (-.8, 0, .8)])
		put(f, gold, 'farm' + q, loft([j['farm' + q][1] + V(0, .1, .6), j['farm' + q][1] + V(0, .1, 1.4)], [1.0, 1.05], 1, 6))
	h, k = j['head'][0], 1.35
	H = lambda *p: hull([h + V(s * x, y, z) * k for s in (1, -1) for x, y, z in p])
	put(f, fur, 'head', H((1.5, -.3, .8), (1.4, .8, .4), (.8, .2, 1.6), (1.4, -.6, -.6), (.7, -1.8, 1.0), (.35, -3.6, .1), (.4, -3.7, -.5), (.9, -1.8, -.6)))
	put(f, pink, 'head', [H((.3, -3.4, .35), (.4, -3.6, -.1), (0, -4.1, .1), (0, -3.4, .5))] + [at(h, (.8, .2, 1.0), (1.4, .4, .6), (2.7, .3, 1.6), (2.4, .5, 2.8), (1.3, .4, 2.7), (1.7, .9, 1.7), s=s, k=k) for s in (1, -1)])
	put(f, bone, 'head', [at(h, (.03, -3.6, -.4), (.42, -3.5, -.4), (.05, -3.85, -2.1), (.4, -3.7, -2.0), (.2, -3.2, -.6), s=s, k=k) for s in (1, -1)])
	put(f, fur, 'jaw', H((1.0, -.4, -.6), (.8, -.4, -1.2), (.25, -2.9, -.9), (.25, -2.8, -1.3)))
	for s in (1, -1):
		put(f, black, 'head', at(h, (.55, -2.0, .95), (1.45, -.6, 1.1), (1.4, -.9, .2), (.8, -2.0, .2), (.7, -.8, .5), s=s, k=k))
		put(f, eye, 'head', at(h, (.72, -2.0, .78), (1.42, -.95, .92), (1.42, -1.1, .38), (.9, -1.95, .35), (.7, -.8, .5), s=s, k=k))
	put(f, gold, 'head', loft([h + V(0, -.1, 1.25) * k, h + V(0, -.05, 1.9) * k], [1.45, 1.5], 1, 8))
	put(f, gold, 'head', [blade(h + V(math.sin(q) * 1.0, -.05 - math.cos(q) * 1.0, 1.7) * k, h + V(math.sin(q) * 1.6, -.05 - math.cos(q) * 1.6, 3.9 - .3 * abs(q)) * k, .75, .4, side=(math.cos(q), math.sin(q), 0), root=.9, belly=.1) for q in (-2.2, -1.1, 0, 1.1, 2.2)])
	return a, P


def veit():
	"""Meister Veit: Riese mit gesprungener grüner Glocke über dem Kopf, glühendem Riss in der Brust, der Klöppel ist seine Keule."""
	a, _ = bosses.veit()
	f, P = bare(a, 9.0, 'ff9a48', 'ffb050')
	skin = P.tone('skin', '180a18', '5c2c34', 'b87450', 'f0b880')
	soot = P.tone('soot', '06050c', '16101e', '30223a', '54406a')
	leather = P.tone('leather', '14060e', '441a24', '84402c', 'c87c44')
	bronze = P.tone('bronze', '04141c', '0e403c', '2c8468', '94d090')
	gold = P.tone('gold', *GOLD)
	iron = P.tone('iron', '080a18', '222a48', '56688c', 'a8c0d4')
	beard = P.tone('beard', '1c1830', '645c84', 'c4b8c4', 'fff4e8')
	molten = P.glow('molten', 'e83808', 'ff7414', 'ffc040')
	void = P.tone('void', '04030a', '08060e', '120a1c', '1e1430')
	j = f.joints
	put(f, skin, ['hips', 'spine', 'chest'], loft([(0, 0, 7.4), (0, -.4, 9.4), (0, -.2, 11.4), (0, .2, 13.4), (0, .6, 15.0)], [2.6, 3.0, 3.1, 4.4, 2.6], .82, 8, turn=.5))
	put(f, skin, 'chest', [hull([(s * x, y, z) for x, y, z in ((.5, -3.2, 13.8), (3.6, -2.2, 14.2), (3.4, -2.6, 12.0), (1.6, -3.7, 11.6), (.4, -3.4, 12.2), (2.0, -1, 13))]) for s in (1, -1)])
	put(f, molten, 'chest', [hull([(.0, -3.7, 14.4), (.75, -3.4, 12.8), (.2, -3.8, 10.6), (-.7, -3.5, 12.4), (0, -2.6, 12.4)]), blade((.4, -3.5, 12.9), (3.2, -2.6, 14.0), .42, .5), blade((-.4, -3.5, 12.6), (-3.2, -2.7, 13.2), .42, .5), blade((.1, -3.5, 11.0), (.5, -3.2, 8.8), .4, .5)])
	put(f, leather, 'hips', loft([(0, -.1, 7.6), (0, -.1, 9.0)], [3.2, 3.1], .9, 8, turn=.5))
	put(f, gold, 'hips', hull([(1.1, -3.0, 8.3), (0, -3.3, 9.5), (0, -3.3, 7.1), (0, -2.4, 8.3)], True))
	apron = lambda u, q: ((u - .5) * (4.6 + 1.8 * q), -3.0 - .5 * q + abs(u - .5) * 1.7 - .2 * zig(u * TAU * 2) * q, 8.6 - 6.8 * q)
	sheet(f, leather, 'hips', apron, 9, 6, flow('apron', .12, .5), cutout=spikes(3, .18, 3), inner=soot)
	sheet(f, soot, 'hips', gown(8.6, 2.8, 2.8, 3.9, 6, .16), 48, 5, flow('kilt', .14, 1.5), True, spikes(7, .35, 5))
	limbs(f, skin, 'uarm', 'farm', [2.1, 2.3, 1.4, 2.0, 1.2], .95)
	limbs(f, soot, 'thigh', 'shin', [2.0, 1.8, 1.2, 1.4, 1.0])
	foot(f, leather, 1.35, 2.8)
	for q, s in (('L', 1), ('R', -1)):
		o, b = j['uarm' + q]
		c = j['farm' + q][1]
		d, e = unit(c - b), unit(b - o)
		put(f, molten, 'uarm' + q, blade(o + e * .8 + V(s * .5, -1.95, 0), o + e * 4.2 + V(s * .6, -1.5, 0), .45, .5))
		put(f, iron, 'farm' + q, loft([b + d * 1.4, c + d * .2], [2.4, 1.7], 1, 8))
		put(f, gold, 'farm' + q, [loft([b + d * 1.2, b + d * 1.9], [2.55, 2.45], 1, 8), blade(b + d * 2.6 + V(s * 1.7, 0, 0), b + d * 1.4 + V(s * 4.2, .4, .6), .8, .7)])
		k, m = j['shin' + q]
		put(f, iron, 'shin' + q, loft([k + (m - k) * .25, m], [1.5, 1.45], 1, 6))
		hand(f, leather, leather, q, 1.8, 1.25, 3, .35, .5)
	o = j['uarmL'][0]
	put(f, bronze, 'uarmL', hull([o + V(*p) for p in ((-1.6, -2.4, .6), (-1.6, 2.4, .6), (-.4, -1.2, 2.8), (-.4, 1.4, 2.8), (2.4, -1.8, 2.0), (2.4, 1.8, 2.0), (3.8, -1.8, -.6), (3.8, 1.8, -.6), (1.4, -3.0, -.4), (1.4, 3.0, -.4))]))
	put(f, bronze, 'uarmL', [blade(o + V(1.0, y, 2.0), o + V(3.6 + abs(y) * .6, y * 2.4, 5.4 - abs(y)), 1.0, .6) for y in (-1.0, .9)])
	put(f, gold, 'uarmL', loft([o + V(.4, -2.7, .9), o + V(2.6, -2.5, .8), o + V(4.0, -1.6, -.5)], .32, 1, 4))
	o = j['uarmR'][0]
	put(f, iron, 'uarmR', [loft([o + V(-.5 - .3 * i, 0, 1.6 - .95 * i), o + V(-.8 - .3 * i, 0, .7 - .95 * i)], [2.2 + .15 * i, 2.55 + .15 * i], 1, 8, turn=.5) for i in (2, 1, 0)])
	# Schmelzofen: ein Kessel, zwei Essen
	put(f, iron, 'chest', [loft([(0, 2.6, 11.2), (0, 3.2, 13.4), (0, 3.6, 15.4)], [2.0, 2.8, 2.5], 1, 8), loft([(-2.4, 2.8, 13.4), (-3.6, 3.8, 18.8)], [.9, 1.05], 1, 6), loft([(2.3, 2.8, 13.4), (3.3, 4.0, 17.4)], [.9, 1.05], 1, 6)])
	put(f, molten, 'chest', [loft([(0, 3.6, 15.3), (0, 3.7, 15.9)], [2.2, 1.6], 1, 8), blade((-3.6, 3.8, 18.4), (-3.6, 4.6, 21.4), .85, .8), blade((3.3, 4.0, 17.0), (3.4, 4.8, 19.6), .85, .8), block((0, 5.9, 13.4), (.9, .3, .9), (10, 45, 0))])
	put(f, gold, 'chest', [loft([(0, 3.5, 14.9), (0, 3.6, 15.5)], [2.75, 2.7], 1, 8)])
	z = 14.6
	bw = lambda v: np.clip((z + .6 - v[:, 2]) / 4.5, 0, 1)
	put(f, beard, 'head', [blade((x * .9, -2.2 + abs(x) * .4, z + 1.2), (x * 1.5, -3.6 + abs(x) * .3, z - 5.0 + abs(x) * 1.3), 1.0, .6, (x * .3, -.5, 0), belly=.4, root=.7) for x in (-1.5, 1.5, -.75, .75, 0)], deform=flow('beard', .14, 0, .6, 2, weight=bw))
	put(f, skin, 'head', hull([(1.6, -1.6, z + 1.8), (1.4, .4, z + 1.8), (1.3, -1.8, z + .6), (1.5, .6, z - .6), (0, -2.5, z + 1.2)], True))
	B = V(0, -.35, z + 1.1)
	put(f, bronze, 'head', loft([B, B + V(0, 0, 1.1), B + V(0, 0, 3.0), B + V(0, 0, 4.9), B + V(0, 0, 5.6)], [3.7, 3.0, 2.5, 2.0, .9], 1, 8, turn=.5))
	put(f, gold, 'head', [loft([B + V(0, 0, -.1), B + V(0, 0, .55)], [3.85, 3.55], 1, 8, turn=.5), loft([B + V(0, 0, 3.9), B + V(0, 0, 4.4)], [2.4, 2.3], 1, 8, turn=.5)])
	put(f, iron, 'head', loft([B + V(0, 0, 5.3), B + V(-1.1, 0, 6.4), B + V(0, 0, 7.4), B + V(1.1, 0, 6.4), B + V(0, 0, 5.3)], .4, 1, 4, (0, 1, 0)))
	for s in (1, -1):
		put(f, void, 'head', hull([B + V(s * x, y, zz) for x, y, zz in ((.3, -2.95, 1.5), (2.3, -2.2, 2.5), (2.4, -2.35, 1.2), (.7, -3.05, .8), (1, -1.5, 1.6))]))
		put(f, molten, 'head', hull([B + V(s * x, y, zz) for x, y, zz in ((.55, -3.08, 1.45), (2.15, -2.45, 2.2), (2.2, -2.55, 1.45), (.9, -3.1, 1.0), (1, -1.5, 1.6))]))
	put(f, molten, 'head', [blade(B + V(.5, -2.75, 2.3), B + V(1.3, -1.7, 5.0), .4, .5), blade(B + V(.8, -2.4, 3.4), B + V(-.5, -2.2, 4.4), .28, .5)])
	g = j['handR'][0] + unit(j['handR'][1] - j['handR'][0]) * 1.5
	A = lambda zz: g + V(0, 0, zz)
	put(f, iron, 'handR', [loft([A(-3.6), A(7.8)], [.7, .75], 1, 6), loft([A(-4.6), A(-3.9), A(-3.2)], [.5, 1.2, .5], 1, 6), loft([A(6.2), A(8.4)], [.9, 2.0], 1, 8)])
	put(f, bronze, 'handR', loft([A(7.6), A(8.8), A(10.4), A(12.0), A(13.4)], [1.6, 3.0, 3.3, 2.3, .8], 1, 8))
	put(f, gold, 'handR', loft([A(9.6), A(10.5)], [3.5, 3.5], 1, 8))
	return a, P


NEW = {n: globals()[n] for n in ('aufhocker', 'basilisk', 'lehmgolem', 'weisse_frau', 'nachzehrer', 'pestmaid', 'rattenkoenig')}
NEW['glockengiesser'] = veit
