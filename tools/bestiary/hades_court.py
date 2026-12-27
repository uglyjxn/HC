"""Hof des Glockenturms: das Übungsskelett, an dem Elias seine Waffen ausprobiert."""
from carve import *
from hades_crypt import BONE, GOLD, DARK
from hades_town import skull
from rig import Biped, humanoid, plus


class Dummy(Biped):
	"""Hängt am Pfahl: Nur was lose ist, bewegt sich."""

	def idle(self, t, p=None):
		s, c = math.sin(TAU * t), math.cos(TAU * t)
		q = plus(self.stance, dict(chest=V(0, 0, 1.5 * s), head=V(2.0 * c, 3.0 * s, 3 * c), jaw=V(3 + 3 * s, 0, 0),
			hl=V(.22 * s, .12 * c, 0), hr=V(.22 * c, -.12 * s, 0), fl=V(.14 * s, .18 * c, 0), fr=V(.14 * c, .18 * s, 0)))
		q['t'] = t
		return q

	def hit(self, t):
		k = math.exp(-t * 5) * math.cos(t * 16)
		return plus(self.idle(0), dict(hip=V(0, .35, 0), hipr=V(-7, 0, 6), spine=V(-8, 0, 8), chest=V(-10, 0, 12), head=V(-26, 16, -20), jaw=V(30, 0, 0),
			hl=V(1.9, .9, 1.5), hr=V(-1.9, -.6, 1.7), fl=V(.9, -1.9, 1.0), fr=V(-.7, -1.3, .7)), k)

	def out(self, p):
		q = super().out(p)
		q['feet']['base'] = (V(0, 0, 0), V(0, 0, 0))
		return q


def dummy():
	f = Figure(6.7)
	f.height = 18
	P = Tones(rim='7fd8ff', dissolve='ffffff')
	bone = P.tone('bone', *BONE)
	dark = P.tone('dark', *DARK)
	wood = P.tone('wood', '12070c', '3c1c1c', '7c4428', 'c08448')
	stone = P.tone('stone', '0c0e1e', '30375a', '66709a', 'aebcd4')
	rope = P.tone('rope', '1c1010', '6a4a28', 'b08c4c', 'e8cc88')
	hat = P.tone('hat', '05050c', '12142a', '272c4c', '4c5680')
	red = P.tone('red', '1c0410', '6c1020', 'c42c30', 'ff7450')
	steel = P.tone('steel', '080a18', '2a3450', '7288a4', 'd8ecf4')
	eye = P.glow('eye', '1888a0', '4cd8e0', 'c0fff4')
	j = humanoid(f, hip=8.4, waist=9.7, neck=14.0, sw=2.1, arm=(3.0, 3.3), leg=.95, hand=1.5)
	f.bone('base', None, (0, 0, 0), (0, 0, 1))
	# Sockel und Pfahl drehen sich mit, sind aber rundum gleich
	put(f, stone, 'base', [loft([(0, 0, 0), (0, 0, .75)], [4.3, 4.0], 1, 12), loft([(0, 0, .75), (0, 0, 1.35)], [2.7, 2.3], 1, 12)])
	put(f, wood, 'base', loft([(0, 1.25, .9), (.05, 1.25, 9), (0, 1.25, 17.0)], [.72, .62, .66], 1, 6))
	put(f, wood, 'base', [loft([(s * 2.7, 1.25 + y, 1.0), (0, 1.25, 4.4)], [.36, .3], 1, 4) for s, y in ((1, 0), (-1, 0))])
	put(f, wood, 'base', loft([(-6.1, 1.0, 13.0), (0, .95, 13.35), (6.0, 1.0, 12.8)], [.5, .58, .5], .9, 6, (0, 0, 1)))
	put(f, steel, 'base', [loft([(s * 5.4, 1.0, 12.95), (s * 5.85, 1.0, 12.9)], .68, 1, 6, (0, 0, 1)) for s in (1, -1)])
	# Wirbelsäule, Brustkorb, Becken
	put(f, dark, ['spine', 'chest'], loft([(0, .25, 9.2), (0, .2, 11.2), (0, .2, 13.4)], [.75, 1.35, 1.15], .55, 6))
	put(f, bone, ['hips', 'spine', 'chest'], [loft([(0, .0, z), (0, -.1, z + .34), (0, 0, z + .62)], [.42, .62, .42], .9, 6) for z in (8.9, 9.65)])
	put(f, bone, 'chest', [loft([(s * .2, .6, z + .55), (s * w, .45, z + .35), (s * (w * .93), -.95, z), (s * .22, -1.5, z - .22)], [.14, .3, .3, .2], .75, 4, (0, 0, 1)) for s in (1, -1) for z, w in ((13.0, 1.55), (12.1, 1.85), (11.2, 1.8), (10.35, 1.5))])
	put(f, bone, 'chest', blade((0, -1.45, 13.3), (0, -1.6, 10.2), .42, .55))
	put(f, bone, 'chest', [loft([(s * .2, -1.1, 13.7), (s * 1.3, -.9, 14.0), (s * 2.35, 0, 13.4)], [.24, .3, .36], .8, 4, (0, 0, 1)) for s in (1, -1)])
	put(f, bone, 'hips', [hull([(s * x, y, z) for x, y, z in ((.15, -.5, 8.5), (.2, .7, 8.8), (1.9, .5, 9.5), (2.0, -.6, 9.3), (1.5, -.9, 8.2), (1.2, .3, 7.5), (.35, -.7, 7.5))]) for s in (1, -1)])
	put(f, dark, 'hips', [hull([(s * x, y, z) for x, y, z in ((.55, -.95, 8.7), (1.3, -.98, 8.8), (1.0, -.9, 7.95), (.8, -.5, 8.4))]) for s in (1, -1)])
	# Glieder: dicke Gelenke, schmale Schäfte
	def shaft(b, a, c, w):
		a, c = V(a), V(c)
		put(f, bone, b, loft([a, a + (c - a) * .16, a + (c - a) * .5, a + (c - a) * .84, c], [w * 1.5, w * 1.15, w * .72, w * 1.1, w * 1.45], .9, 6))
	for q in 'LR':
		shaft('uarm' + q, *j['uarm' + q], .44)
		shaft('farm' + q, *j['farm' + q], .4)
		shaft('thigh' + q, *j['thigh' + q], .52)
		shaft('shin' + q, *j['shin' + q], .46)
		hand(f, bone, bone, q, .95, 1.7, 3, .6, .35)
	foot(f, bone, .62, 1.7)
	# Strick an Ellbogen, Brust und Knien
	for q in 'LR':
		e = j['uarm' + q][1]
		put(f, rope, 'uarm' + q, loft([e + V(0, 0, .5), e + V(0, .3, -.5)], .85, 1, 6))
	put(f, rope, 'spine', [loft([(0, .45, z), (0, .45, z + .36)], [1.35, 1.35], 1.0, 8) for z in (9.75, 10.2)])
	# Rote Schärpe quer über die Brust: das Ziel ist gut zu sehen
	put(f, red, 'chest', loft([(2.0, .5, 13.9), (1.75, -1.35, 13.4), (.1, -2.0, 11.6), (-1.7, -1.4, 10.2), (-1.8, .6, 9.9)], .52, .32, 4, (0, 0, 1)))
	put(f, red, 'chest', [blade((-1.7, -1.35, 10.5), (-2.7, -1.6, 7.0), .62, .3), blade((-1.4, -1.5, 10.4), (-1.3, -1.9, 7.8), .5, .3)])
	# Vergessener Säbel zwischen den Rippen
	put(f, steel, 'chest', blade((1.1, -1.2, 11.9), (-.9, 3.6, 10.6), .4, .3, (0, 0, 0), (0, 0, 1)))
	put(f, steel, 'chest', loft([(1.2, -1.9, 12.0), (1.45, -3.6, 12.5)], [.2, .2], 1, 6))
	put(f, wood, 'chest', loft([(1.38, -2.7, 12.3), (1.6, -4.3, 12.75)], [.34, .4], 1, 6))
	put(f, rope, 'chest', loft([(1.35, -2.5, 11.5), (1.4, -2.6, 13.1)], [.28, .28], 1, 6))
	skull(f, bone, dark, eye, (0, -.35, 14.1), 1.36, 'jaw')
	# Zylinder, eingedrückt und schief
	T = euler(-6, 14, 0)
	h = lambda x, y, z: V(.25, .1, 17.1) + T @ V(x, y, z)
	put(f, hat, 'head', [loft([h(0, 0, 0), h(0, 0, .34)], [2.75, 2.65], .95, 10), loft([h(0, 0, .3), h(-.05, 0, 1.7), h(.2, 0, 3.4)], [1.65, 1.6, 1.95], .95, 10)])
	put(f, red, 'head', loft([h(0, 0, .35), h(0, 0, 1.05)], [1.78, 1.74], .95, 10))
	stance = dict(hl=V(5.3, -.5, 9.9) - j['handL'][0], hr=V(-5.2, -.6, 9.7) - j['handR'][0], el=V(1, .1, 1.4) - f.rest['el'], er=V(-1, .1, 1.4) - f.rest['er'],
		fl=V(-.1, -.5, 1.4), fr=V(.15, .0, 1.2), fpl=V(38, 0, 6), fpr=V(46, 0, -8), head=V(-10, 8, 9), spine=V(2, 0, 0))
	a = Dummy(f, stance, {})
	return a, P


NEW = {'dummy': dummy}
