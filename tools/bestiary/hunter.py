"""Elias als kantige Figur im Stil der Gegner. Bewegung kommt aus dem Blender-Skelett (Matrizen je Bild).

Jeder Knochen hat seinen eigenen Raum: Ursprung am Gelenk, Glieder zeigen nach -z, vorn ist -y, 10 Einheiten = 1 Meter.
"""
import numpy as np
from carve import *

BONES = ['hips', 'chest', 'head', 'silk0', 'silk1', 'silk2', 'arm-1', 'hand-1', 'sabre', 'arm1', 'hand1', 'tail-1', 'thigh-1', 'shin-1', 'boot-1', 'tail1', 'thigh1', 'shin1', 'boot1', 'world']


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
	P = Tones(rim='58f0d4', dissolve='9dffe8')
	for n, c in dict(coat='020a12 0a3038 17706c 45c4ac', lining='0a0410 2c0a1c 6a182c b43a38', coal='05050c 14152a 303456 7078a4', red='28040e 86101e e8242e ff7a50', gold='1c0c10 8a4a10 f4b830 fff4b0',
		skin='1c0c14 6a3a34 c07c54 f4bc86', shirt='1c1c34 6c7090 ccd0dc ffffff', hair='04040a 0c0a14 1e1826 443848', leather='12060a 40201a 86502c c88c50', trouser='05060e 12162a 262e4c 4c5a84', steel='0a1424 4a6a88 b8d4e4 ffffff').items():
		P.tone(n, *c.split())
	return P


def body(k=1.24):
	"""k = Größe des Kopfes gegenüber dem alten Modell."""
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
