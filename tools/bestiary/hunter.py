"""Elias als kantige Figur im Stil der Gegner. Bewegung kommt aus dem Blender-Skelett (Matrizen je Bild).

Jeder Knochen hat seinen eigenen Raum: Ursprung am Gelenk, Glieder zeigen nach -z, vorn ist -y, 10 Einheiten = 1 Meter.
"""
import os

import numpy as np
from carve import *

BONES = ['hips', 'chest', 'head', 'silk0', 'silk1', 'silk2', 'arm-1', 'hand-1', 'sabre', 'arm1', 'hand1', 'tail-1', 'thigh-1', 'shin-1', 'boot-1', 'tail1', 'thigh1', 'shin1', 'boot1', 'W1', 'W2']


class Hero(Figure):
	"""Skelett ohne eigene Rechnung: die Haltung bringt fertige Matrizen mit."""
	def __init__(self):
		super().__init__()
		for n in BONES:
			self.bone(n, None, (0, 0, 0), (0, 0, -3))

	def solve(self, pose):
		m = pose['m']
		eye = np.eye(4)
		return {n: m.get(n, eye)[:3, :3] for n in BONES}, {n: m.get(n, eye)[:3, 3] * 10 for n in BONES}


def tones():
	# Warmes Gegenlicht: hebt Elias in grünen, violetten und blauen Räumen ab.
	P = Tones(rim='ffe8b8', dissolve='9dffe8')
	for n, c in dict(coat='03141c 0c4648 1f9488 70f0d0', lining='0a0410 2c0a1c 6a182c b43a38', coal='07071a 1e2142 464e86 a4b0e4', red='28040e 86101e e8242e ff7a50', gold='1c0c10 8a4a10 f4b830 fff4b0',
		skin='1c0c14 6a3a34 c07c54 f4bc86', shirt='1c1c34 6c7090 ccd0dc ffffff', hair='04040a 0c0a14 1e1826 443848', leather='12060a 40201a 86502c c88c50', trouser='05060e 12162a 262e4c 4c5a84', steel='0a1424 4a6a88 b8d4e4 ffffff').items():
		P.tone(n, *c.split())
	return P


def body(k=1.24):
	"""k = Größe des Kopfes gegenüber dem alten Modell. Im Spiel ist die Glutkapuze aus hunter_looks.py; ELIAS=<entwurf> nimmt eine andere, ELIAS=hut die alte Figur mit Hut."""
	look = os.environ.get('ELIAS', 'glut')
	if look != 'hut':
		import hunter_looks
		return hunter_looks.build(look, Hero)
	f, P = Hero(), tones()
	f.height = 18.0
	f.scale = 5.818

	def c(bone, mat, *shapes):
		for s in shapes:
			put(f, P.names[mat], bone, s, line=900 if bone.startswith('silk') else None)
	S = lambda *p: hull(p, True)
	# Beine: schmal, dunkel, dazu hohe Stiefel mit Stulpe
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		c('thigh' + n, 'trouser', loft([(0, 0, .6), (0, -.1, -1.4), (0, 0, -4.4)], [1.05, 1.0, .68], 1, 6))
		c('shin' + n, 'trouser', loft([(0, 0, .4), (0, .1, -1.6)], [.7, .8], 1, 6))
		c('shin' + n, 'coal', loft([(0, 0, -.9), (0, .15, -2.0), (0, 0, -4.3)], [1.15, .98, .66], 1, 6))
		c('shin' + n, 'leather', loft([(0, 0, -.55), (0, .05, -1.35)], [1.28, 1.12], 1, 6))
		c('boot' + n, 'coal', hull([(x * .75, y, z) for x in (1, -1) for y, z in ((.8, .5), (.9, -.85), (-.4, .55), (-1.5, -.2), (-1.7, -.85))] + [(0, -2.5, -.85), (0, -2.1, -.45)]))
	# Rumpf: V-Form, Weste, Hemd, Gürtel
	c('hips', 'coal', loft([(0, 0, -1.2), (0, 0, .2), (0, 0, 1.4)], [1.35, 1.55, 1.3], .8, 8, turn=.5))
	c('hips', 'leather', loft([(0, 0, .45), (0, 0, 1.15)], [1.68, 1.55], .82, 8, turn=.5))
	c('hips', 'gold', hull([(.55, -1.35, 1.2), (-.55, -1.35, 1.2), (.55, -1.35, .35), (-.55, -1.35, .35), (0, -1.75, .8)]))
	c('chest', 'coat', loft([(0, .1, -.3), (0, .1, 1.6), (0, .1, 3.4), (0, .1, 4.5)], [1.35, 1.75, 2.35, 1.1], .72, 8, turn=.5))
	c('chest', 'shirt', S((.95, -1.35, 4.1), (0, -1.9, 3.4), (0, -1.75, .6), (.55, -1.5, 2), (0, -.6, 3)))
	c('chest', 'coal', S((.75, -1.55, 2.0), (.8, -1.35, -.2), (0, -2.0, 1.2), (0, -1.8, -.4), (.2, -1, 1)))
	c('chest', 'leather', loft([(-1.7, -1.45, 3.8), (-.3, -2.05, 1.9), (1.4, -1.45, .1)], .36, .5, 4, (.7, 0, .7)))
	for s in (1, -1):
		c('chest', 'gold', loft([(s * 1.25, -1.45, 4.2), (s * 1.5, -1.65, 2.4), (s * 1.0, -1.5, -.2)], [.12, .26, .12], .8, 4))
	# Arme: weiße Ärmel, große dunkle Handschuhe mit Goldrand, Schulterplatten
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		c('arm' + n, 'shirt', loft([(0, 0, .5), (0, 0, -1.2), (0, 0, -3.3)], [.85, .95, .62], 1, 6))
		c('chest', 'coat', hull([(s * 1.4, -1.0, 4.4), (s * 1.4, 1.1, 4.4), (s * 3.5, -1.2, 3.5), (s * 3.7, 1.0, 3.5), (s * 3.0, -1.2, 2.4), (s * 3.1, 1.1, 2.4), (s * 2.4, 0, 4.9)]))
		c('chest', 'coal', hull([(s * 1.5, -1.15, 4.8), (s * 1.5, 1.2, 4.8), (s * 3.4, -1.25, 4.3), (s * 3.8, 0, 3.7), (s * 3.4, 1.25, 4.3), (s * 2.6, 0, 5.5), (s * 3.5, -1.2, 3.3)]))
		c('chest', 'gold', loft([(s * 1.6, -1.5, 4.4), (s * 3.0, -1.5, 3.6), (s * 3.95, -.2, 3.4), (s * 3.5, 1.4, 3.9)], [.12, .24, .24, .12], .8, 4))
		c('hand' + n, 'shirt', loft([(0, 0, .3), (0, 0, -1.2)], [.64, .66], 1, 6))
		c('hand' + n, 'coal', loft([(0, 0, -.7), (0, 0, -1.7), (0, 0, -3.0)], [.98, .8, .6], 1, 6))
		c('hand' + n, 'gold', loft([(0, 0, -.55), (0, 0, -1.0)], [1.06, 1.0], 1, 6))
		c('hand' + n, 'leather', hull([(x, y, z) for x in (.5, -.5) for y, z in ((.6, -2.8), (-.6, -2.8), (.75, -3.5), (-.9, -3.4), (.4, -4.2), (-.6, -4.2))]))
	# Mantelschöße: zwei große Zungen mit dunklem Futter
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		b = 'tail' + n
		def skirt(u, v, s=s):
			w = u if s > 0 else 1 - u
			x = (w - .38) * (2.5 + 3.0 * v) * s
			return x, .25 + .35 * zig(w * TAU * 1.5) * v - 1.5 * max(0, w - .55) * (1 - .3 * v), .9 - 8.6 * v
		sheet(f, P.names['coat'], b, skirt, 13, 6, cutout=lambda u: 1 - .30 * abs(2 * ((u * 1.5) % 1) - 1) - .10 * u, inner=P.names['lining'])
	# Vordere Mantelbahnen: hängen seitlich an der Hüfte und schwingen halb mit den Oberschenkeln
	for s in (1, -1):
		n = '1' if s > 0 else '-1'
		c('hips', 'coat', hull([(s * .75, -1.35, 1.3), (s * 1.9, -.2, 1.3), (s * 1.0, -1.7, -1.2), (s * 2.3, -.6, -1.4), (s * 1.8, .6, 1.2), (s * 2.2, .7, -1.2)]))
		c('thigh' + n, 'coat', hull([(s * .1, -1.35, -.2), (s * 1.3, -.7, .3), (s * .2, -1.45, -3.0), (s * 1.6, -.5, -3.6), (s * 1.2, -1.0, -5.0), (s * 1.3, .8, -.2), (s * 1.6, .6, -3.0)]))
		c('thigh' + n, 'gold', loft([(s * .05, -1.45, -.2), (s * .15, -1.6, -3.0), (s * 1.2, -1.1, -5.1)], [.1, .18, .08], .8, 4))
	# Schal: dicker Wulst, dahinter drei Glieder Band
	c('chest', 'red', hull([(1.7, -1.2, 5.3), (-1.7, -1.2, 5.3), (1.5, 1.3, 5.5), (-1.5, 1.3, 5.5), (0, -2.25, 4.9), (.9, -1.9, 4.1), (-.9, -1.9, 4.1), (1.9, -.2, 4.5), (-1.9, -.2, 4.5), (0, 1.8, 4.8)]))
	for i, (a, w) in enumerate(((0, (.75, 1.05)), (1, (1.05, 1.2)))):
		c(f'silk{i}', 'red', loft([(0, -.5, 0), (0, 2.9, 0)], w, .28, 4, (1, 0, .35)))
	c('silk2', 'red', blade((-.1, -.3, 0), (.5, 3.9, .3), 1.2, .25, (0, 0, .2), (1, 0, .35), .1, .95), blade((-.3, -.3, 0), (-1.3, 2.8, -.5), .8, .25, (0, 0, 0), (1, 0, .35), .1, .95))
	# Kopf: schmales Gesicht zwischen Schal und Krempe
	H = lambda *p: [V(*q) * k for q in p]
	HS = lambda *p: H(*p, *[(-x, y, q) for x, y, q in p])
	c('head', 'skin', hull(HS((.95, -.85, 1.7), (1.0, -.5, .5), (.6, -1.3, .1), (0, -1.45, -.1), (.55, -1.3, 1.7), (.9, .4, 1.5), (.7, .3, .1), (0, -1.75, .75))))
	c('head', 'hair', hull(HS((1.15, -.45, 1.9), (1.2, -.3, .3), (1.0, 1.2, -.1), (1.1, 1.1, 1.9), (.4, 1.6, 1))))
	for s in (1, -1):
		c('head', 'coal', hull(H(*[(s * x, y, q) for x, y, q in ((.16, -1.52, .98), (.85, -1.15, 1.25), (.82, -1.12, .85), (.3, -1.42, .7), (.5, -.8, 1))])))
		c('head', 'shirt', hull(H(*[(s * x, y, q) for x, y, q in ((.32, -1.56, .92), (.76, -1.28, 1.08), (.7, -1.26, .82), (.5, -.9, .9))])))
	c('head', 'red', hull(HS((1.0, -.95, .45), (.0, -1.85, .42), (1.25, -.7, -.7), (0, -1.75, -.8), (1.0, .9, .1), (1.1, .9, -.8))))
	T = euler(-17, -5, 0)
	W = lambda x, y, q: (V(0, .1, 1.62) + T @ V(x, y, q)) * k
	def brim(u, v):
		a = TAU * u
		x, y = math.cos(a), math.sin(a)
		return W(x * (1.1 + 2.0 * v), y * (1.1 + 1.55 * v), .95 * v * v * abs(x) ** 2.2 + .18 * v * max(0, -y) ** 2)
	sheet(f, P.names['coal'], 'head', brim, 20, 4, inner=P.names['hair'])
	c('head', 'coal', loft([brim(q, 1) for q in np.linspace(0, 1, 21)], .17, .8, 4, (0, 0, 1)))
	c('head', 'coal', hull([W(x, y, q) for x, y, q in ((1.3, 0, 0), (.8, -1.15, 0), (-.8, -1.15, 0), (-1.3, 0, 0), (-.8, 1.2, 0), (.8, 1.2, 0), (1.05, 0, 1.8), (-1.05, 0, 1.9), (.6, -.85, 1.6), (-.6, -.85, 1.65), (.6, 1.0, 2.0), (-.6, 1.0, 2.0))]))
	c('head', 'red', hull([W(x * q2, y * q2, q) for q, q2 in ((.05, 1.07), (.65, 1.03)) for x, y in ((1.32, 0), (.82, -1.17), (-.82, -1.17), (-1.32, 0), (-.82, 1.2), (.82, 1.2))]))
	c('head', 'red', blade(W(-.95, -.9, .3), W(-2.5, .9, 3.6), .62, .35, (-.5, 0, .5), (.8, 0, .5), .55, .4, 6))
	c('head', 'gold', hull([W(x - .9, y - 1.0, q + .35) for x, y, q in ((.32, 0, 0), (-.32, 0, 0), (0, 0, .36), (0, 0, -.36), (0, -.32, 0), (0, .3, 0))]))
	return f, P


def sabre(f, P):
	"""Jägersäbel: breite, helle Klinge, damit der Schlag lesbar bleibt."""
	c = lambda mat, *sh: [put(f, P.names[mat], 'sabre', s) for s in sh]
	c('leather', loft([(0, .9, 0), (0, -.9, 0)], .26, 1, 6))
	c('gold', hull([(0, 1.35, 0), (.35, 1.0, 0), (-.35, 1.0, 0), (0, 1.0, .35), (0, 1.0, -.35), (0, .8, 0)]))
	c('gold', loft([(0, -.95, .75), (0, -.95, -.9)], .2, 1.2, 5, (1, 0, 0)), loft([(0, -.9, -.85), (0, .1, -1.15), (0, 1.05, -.35)], [.2, .24, .16], 1, 5))
	path = [(0, -1.0, .0), (0, -3.7, -.35), (0, -6.6, -.15), (0, -9.2, .6), (0, -11.4, 1.8)]
	c('steel', loft(path, [.52, .62, .66, .55, .03], [.13, .13, .12, .1, .03], 4, (0, 0, 1)))


# Die übrigen Waffen. Der Griff liegt im Ursprung, vorn ist -y. W1 und W2 bewegen sich mit eigenen Matrizen.
def lights(P):
	P.glow('amber', 'a85408', 'f09018', 'ffc040', 'ffe890')
	P.glow('ruby', '80081c', 'd01830', 'ff4448', 'ff9080')
	P.glow('teal', '088070', '18c8a8', '60ffdc', 'c8fff0')
	P.tone('iron', '05060e', '1a2038', '465474', '94a8c4')
	P.tone('wood', '10060c', '3c1a1c', '84482a', 'cc8448')


def bind(f, P, bone):
	def c(mat, *shapes):
		for s in shapes:
			put(f, P.names[mat], bone, s)
	return c


def wide(x, *yz):
	"""Platte: Umriss in der Ebene des Laufs, x = halbe Dicke."""
	return hull([(s * x, y, z) for s in (1, -1) for y, z in yz])


def reif(r, w, y=0.0, n=14, d=.7):
	return loft([(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, TAU, n + 1)], w, d, 4, (0, 1, 0))


def fringe(c, p, *ends):
	for q, w in ends:
		c('red', blade(p, q, w, .3, (0, .2, .3), (0, .7, .7), .3, .9, 5))


def twin(f, P):
	"""Säbelpaar: links dunkler Stahl mit rotem Glas, rechts heller Stahl mit grünem."""
	for bone, steel, glass in (('W1', 'steel', 'teal'), ('W2', 'iron', 'ruby')):
		c = bind(f, P, bone)
		c('leather', loft([(0, 1.3, 0), (0, -1.0, 0)], .32, 1, 6))
		c('gold', hull([(x, y, z) for x, y, z in ((0, 1.9, 0), (.45, 1.4, 0), (-.45, 1.4, 0), (0, 1.4, .45), (0, 1.4, -.45), (0, 1.0, 0))]))
		c('gold', wide(.32, (-.9, 1.1), (-1.4, 1.0), (-1.5, -.9), (-.8, -1.3)), loft([(0, -1.0, -1.1), (0, .4, -1.45), (0, 1.5, -.5)], [.24, .3, .18], 1, 5))
		c(steel, loft([(0, -1.2, 0), (0, -4.0, -.2), (0, -6.6, .4), (0, -8.8, 1.5), (0, -10.4, 3.0)], [.55, .72, .78, .68, .03], [.16, .16, .15, .12, .03], 4, (0, 0, 1)))
		c(glass, wide(.2, (-1.7, .25), (-1.7, -.2), (-4.4, -.1), (-4.6, .15)))
		fringe(c, (0, 1.5, -.1), ((.1, 3.6, -1.6), .45))


def spear(f, P, bone='W1'):
	"""Silberlanze: blaue Klinge, roter Wimpel."""
	c = bind(f, P, bone)
	c('leather', loft([(0, 8.4, 0), (0, -9.4, 0)], .34, 1, 6))
	c('gold', *[loft([(0, y, 0), (0, y - .7, 0)], .56, 1, 6) for y in (8.6, 5.8, 2.2, -1.6, -5.8)])
	c('steel', blade((0, 8.6, 0), (0, 10.6, 0), .5, 1, (0, 0, 0), (0, 0, 1)))
	c('gold', hull([(0, -8.6, 0), (.4, -9.4, 0), (-.4, -9.4, 0), (0, -9.4, 1.5), (0, -9.4, -1.5), (0, -10.4, .6), (0, -10.4, -.6)]))
	c('steel', loft([(0, -9.8, 0), (0, -11.0, 0), (0, -12.6, 0), (0, -15.2, 0)], [.6, 1.25, .85, .03], [.3, .34, .24, .03], 4, (0, 0, 1)))
	fringe(c, (0, -8.8, -.3), ((.2, -6.6, -2.6), .6), ((-.3, -5.6, -1.6), .45))


def double_gun(f, P):
	"""Bockbüchse: zwei Läufe übereinander (W2 kippt beim Laden ab)."""
	c = bind(f, P, 'W1')
	c('leather', wide(.5, (-.2, .9), (1.3, .5), (4.6, .3), (4.9, -1.7), (3.0, -1.35), (1.2, -.7), (-.3, -.4)))
	c('gold', wide(.6, (4.3, .45), (5.1, .5), (5.3, -1.9), (4.5, -1.75)))
	c('iron', wide(.7, (-1.9, 2.15), (-.5, 2.0), (.5, 1.1), (.5, .2), (-.2, -.4), (-1.9, -.5)))
	c('gold', wide(.24, (-1.1, -.4), (-.9, -1.0), (.5, -1.0), (.7, -.5)))
	c('teal', wide(.78, (-1.7, .3), (-.8, .3), (-.75, 1.1), (-1.2, 1.6), (-1.7, 1.1)))
	for s in (1, -1):
		c('gold', blade((s * .55, -.1, 1.5), (s * .6, .7, 3.4), .45, .6, (0, -.5, 0), (0, 1, 0)))
	fringe(c, (0, .9, -.4), ((.3, 1.9, -3.0), .5), ((-.3, 2.8, -2.4), .4))
	c = bind(f, P, 'W2')
	for z in (.28, 1.42):
		c('iron', loft([(0, -1.6, z), (0, -2.8, z), (0, -3.0, z), (0, -9.0, z)], [.62, .62, .54, .52], 1, 6))
		c('gold', loft([(0, -8.0, z), (0, -9.3, z)], [.68, .76], 1, 6))
		c('coal', loft([(0, -9.25, z), (0, -9.4, z)], .42, 1, 6))
	c('gold', *[hull([(x * .74, y + q, z) for x in (1, -1) for q in (.3, -.3) for z in (-.3, 2.0)]) for y in (-2.7, -5.5)])
	c('teal', *[wide(.6, (y, 1.12), (y, .56), (y - 1.9, .56), (y - 1.9, 1.12)) for y in (-3.2, -5.95)])
	c('leather', wide(.55, (-1.9, .0), (-1.9, -.5), (-4.6, -.65), (-5.1, -.1)))


def shield(f, P):
	"""Domschild: Fensterrose aus Gold und Glas auf Eiche."""
	c = bind(f, P, 'W1')
	disc = lambda r, y0, y1, n=14: hull([(math.cos(a) * r, y, math.sin(a) * r) for a in np.arange(n) * TAU / n for y in (y0, y1)])
	at = lambda r, a, y: (math.cos(a) * r, y, math.sin(a) * r)
	c('wood', disc(4.5, -.3, .3))
	c('iron', disc(4.0, -.75, -.2))
	c('gold', reif(4.6, .52))
	c('coal', disc(3.5, -.95, -.5))
	for k in range(8):
		a = TAU * k / 8 + TAU / 4
		h = TAU / 16
		c('amber' if k % 2 else 'ruby', hull([at(r, a + h * q, y) for r, q in ((1.15, -.5), (2.2, -.72), (2.95, -.42), (3.35, 0), (2.95, .42), (2.2, .72), (1.15, .5)) for y in (-1.15, -.8)]))
		c('steel', hull([V(*at(4.6, a + h, 0)) + V(*q) for q in ((.42, 0, 0), (-.42, 0, 0), (0, 0, .42), (0, 0, -.42), (0, -.95, 0))]))
	c('gold', loft([(0, -.8, 0), (0, -1.35, 0), (0, -2.0, 0)], [1.15, 1.0, .1], 1, 8))
	c('wood', block((0, .45, 0), (3.9, .2, .5)), block((0, .4, 0), (.5, .2, 3.9)))
	c('gold', *[loft([(x, .5, -1.0), (x, 1.2, -.7), (x, 1.2, .7), (x, .5, 1.0)], .2, 1, 4) for x in (-.84, 1.29)])
	c = bind(f, P, 'W2')
	c('red', blade((0, -.4, .4), (.8, -.5, -4.4), .7, .3, (.3, 0, 0), (1, 0, 0), .25, .9), blade((.2, -.2, .3), (1.8, -.2, -3.2), .55, .3, (.4, 0, 0), (1, 0, 0), .25, .9))


def vane(f, P):
	"""Wetterhahn: Lanze mit goldenem Hahn und Wetterpfeil."""
	c = bind(f, P, 'W1')
	c('wood', loft([(0, 5.0, 0), (0, -6.4, 0)], .36, 1, 6))
	c('iron', blade((0, 4.8, 0), (0, 6.4, 0), .5, 1, (0, 0, 0), (0, 0, 1)))
	c('gold', *[loft([(0, y, 0), (0, y - .6, 0)], .56, 1, 6) for y in (4.6, .9, -2.6)])
	for a in range(4):
		x, z = math.cos(a * TAU / 4), math.sin(a * TAU / 4)
		c('iron', loft([(0, -3.7, 0), (x * 1.4, -3.7, z * 1.4)], .15, 1, 4))
		c('gold', hull([(x * 1.5 + p, -3.7 + q, z * 1.5 + r) for p, q, r in ((.4, 0, 0), (-.4, 0, 0), (0, .4, 0), (0, -.4, 0), (0, 0, .4), (0, 0, -.4))]))
	# Hahn: Leib, Hals und Kopf, drei Schwanzfedern, Kamm
	c('gold', wide(.5, (-4.2, .4), (-6.6, .7), (-7.2, 1.8), (-6.9, 2.6), (-5.2, 2.3), (-3.6, 2.2), (-3.3, 1.2)), wide(.4, (-6.0, 2.2), (-7.2, 1.9), (-7.4, 3.6), (-7.0, 4.4), (-6.3, 4.2), (-6.2, 3.2)))
	c('gold', *[blade((0, -3.9, 1.7), p, .55, .4, (0, -.2, .8), (0, .7, .7), .5, .5) for p in ((0, -1.9, 2.4), (0, -2.0, 3.8), (0, -2.9, 4.8))], blade((0, -7.1, 3.9), (0, -8.3, 3.7), .3, .8, (0, 0, 0), (0, 0, 1)))
	c('red', *[blade((0, -6.4 - .4 * i, 4.1), (0, -6.2 - .55 * i, 5.4 - .15 * abs(i - 1)), .32, .8, (0, 0, 0), (0, 1, 0)) for i in range(3)])
	c('teal', wide(.46, (-6.8, 3.7), (-7.05, 3.9), (-7.1, 3.6), (-6.85, 3.45)))
	c('steel', loft([(0, -6.2, 0), (0, -7.6, 0), (0, -9.4, 0), (0, -11.6, 0)], [.6, 1.15, .7, .03], [.3, .34, .22, .03], 4, (0, 0, 1)))
	fringe(c, (0, -2.8, -.3), ((.2, -1.6, -3.0), .55), ((-.3, -.8, -1.9), .4))


def dragon(f, P):
	"""Pechdrache: Kupferkessel, Rohr und goldenes Drachenmaul."""
	c = bind(f, P, 'W1')
	c('wood', wide(.55, (-.1, .5), (2.2, .1), (3.3, -.4), (3.4, -2.0), (2.6, -1.6), (.6, -.6), (-.2, -.5)))
	c('gold', wide(.65, (3.0, -.1), (3.7, -.3), (3.8, -2.3), (3.2, -2.1)))
	c('iron', wide(.95, (0, 1.2), (-2.9, 1.3), (-2.9, -.2), (0, -.3)))
	c('iron', loft([(0, -2.6, .5), (0, -5.8, .5)], .72, 1, 6))
	c('gold', loft([(0, -.5, -1.1), (0, -1.0, -1.1), (0, -3.9, -1.1), (0, -4.4, -1.1)], [.5, 1.15, 1.15, .5], 1, 8))
	c('iron', *[loft([(0, y, -1.1), (0, y - .35, -1.1)], 1.24, 1, 8) for y in (-1.3, -3.3)])
	c('amber', wide(1.16, (-1.95, -.75), (-2.9, -.75), (-2.9, -1.5), (-1.95, -1.5)))
	# Maul offen, Zähne, Hörner, glühender Schlund
	c('amber', loft([(0, -5.0, .55), (0, -8.2, .5)], [.62, .5], 1, 6))
	c('gold', wide(.85, (-4.8, 1.0), (-5.0, 2.3), (-6.6, 2.4), (-8.9, 1.9), (-9.6, 1.4), (-8.8, 1.0)), wide(.75, (-5.0, .1), (-8.4, .0), (-8.8, -.5), (-5.6, -1.0)))
	for s in (1, -1):
		c('gold', blade((s * .6, -5.4, 2.0), (s * 1.3, -3.4, 3.9), .55, .7, (0, -.5, .1), (0, .7, .7)))
		c('ruby', wide(.1, (-6.6, 2.1), (-7.4, 1.9), (-7.2, 1.55), (-6.5, 1.65)) if 0 else hull([(s * x, y, z) for x in (.7, .98) for y, z in ((-6.5, 2.1), (-7.5, 1.9), (-7.2, 1.55), (-6.5, 1.65))]))
		c('shirt', *[blade((s * .65, y, 1.15), (s * .65, y - .1, .15), .28, .8, (0, 0, 0), (0, 1, 0)) for y in (-7.0, -8.5)], blade((s * .6, -7.8, -.1), (s * .6, -7.9, .75), .26, .8, (0, 0, 0), (0, 1, 0)))
	fringe(c, (0, .3, -.5), ((.3, 1.2, -3.2), .5))


def turnstile(f, P):
	"""Drehtür: vier Flügel mit buntem Glas um eine goldene Säule."""
	c = bind(f, P, 'W1')
	c('gold', loft([(0, 0, -5.0), (0, 0, 4.6)], .55, 1, 6), loft([(0, 0, 4.4), (0, 0, 5.0), (0, 0, 6.4)], [1.0, .8, .05], 1, 6))
	c('iron', loft([(0, 0, -5.2), (0, 0, -4.5)], .9, 1, 6))
	for k, glass in enumerate(('amber', 'ruby', 'teal', 'ruby')):
		a = math.radians(24 + 90 * k)
		u, n = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
		pl = lambda t, *q: hull([u * x + n * s * t + V(0, 0, z) for s in (1, -1) for x, z in q])
		c('wood', pl(.26, (.5, -4.2), (3.9, -4.2), (3.9, 2.6), (3.0, 3.9), (.5, 4.1)))
		c('gold', pl(.36, (3.6, -4.3), (4.1, -4.3), (4.1, 2.6), (3.6, 2.6)), loft([u * 4.0 + V(0, 0, 2.5), u * 3.1 + V(0, 0, 4.0), u * .4 + V(0, 0, 4.2)], .34, 1, 4, n))
		c(glass, pl(.34, (.95, -1.4), (3.2, -1.4), (3.2, 2.2), (2.5, 3.2), (.95, 3.3)))
		c('gold', pl(.42, (1.9, -1.4), (2.2, -1.4), (2.2, 3.2), (1.9, 3.2)), pl(.42, (.9, .7), (3.3, .7), (3.3, 1.0), (.9, 1.0)))
		c('gold', hull([u * 2.1 + V(0, 0, -2.9) + u * x + n * y + V(0, 0, z) for x, y, z in ((.7, 0, 0), (-.7, 0, 0), (0, 0, .7), (0, 0, -.7), (0, .5, 0), (0, -.5, 0))]))


def shield_only(f, P):
	f.parts.clear()
	shield(f, P)


# Satz -> Waffe
ARMS = dict(saebel=sabre, lanze=spear, gun=double_gun, door=shield, door_bare=None, spin=shield_only, saebelpaar=twin, wetterhahn=vane, pechdrache=dragon, drehtuer=turnstile)
