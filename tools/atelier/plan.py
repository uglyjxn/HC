"""Baupläne aller Räume. Ein Raum = Grundriss, Tore, Marker, Requisiten und Farben.

a läuft nach rechts unten, b nach links unten, Einheit = 100 Weltpixel. Hinten (kleines a und b) stehen die Wände.
Grundriss: L() für einfache Räume, U() aus Rechtecken für Plätze mit Nischen, Kammern und Inseln. Eine hintere Kante
bekommt nur dann eine hohe Wand, wenn dahinter kein Boden liegt, sonst bleibt sie offen (room.edges).
Maß: Altstadt rund 300, Katakomben rund 390, Siele rund 570 Flächeneinheiten, ruhige Räume rund 160.
Requisiten: (Name aus props.py, a, b, Drehung, Werte). Drehung 0 schaut von der rechten, 90 von der linken Wand in den Raum.
"""

import colorsys
import math
import random
import zlib

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

STYLE = {
	'kirche': dict(power=dict(mond=.56), region='old_town', wall='mauer', stones=['5a6a6c', '4e5e64', '66726e', '535f5e'], trims=['6c787c', '87949a', '74828a', '98a4a6'], trim='8c989a',
		floor=['566068', '5e6a6e', '4d5862', '646c6c'], path=['8e7c60', '7d6c56', '9a8a6a', '86745c'], rim=['727c80', '7e888a'],
		stone=((.6, 1.15), .66), row=(.36, .6), rich=True, broken=.3, blocks=.07, inlay='pass', snow=.55,
		rail=['bruestung', 'bruestung', 'gitter'], giant='6a767c', giant2='8c989c', walls=['fenster', 'pfeiler', 'fenster', 'pfeiler', 'nische']),
	'haus': dict(power=dict(mond=.66), region='old_town', wall='haus', stones=['66605e', '585458', '746a62', '5e5a5c'], trims=['7c7670', '968c80', '86807a', 'a89c8c'], trim='9a9084',
		floor=['5e6068', '686a6e', '545862', '6c6a6a'], path=['90785a', '7e6a52', '9c8866', '887058'], rim=['7c7874', '88827c'],
		stone=((.42, .8), .46), row=(.34, .52), rich=False, broken=.2, blocks=.06, inlay='bogen', snow=.75,
		rail=['gitter', 'bruestung', 'gitter'], giant='6a727c', giant2='8c989c', walls=['haus', 'haus', 'pfeiler']),
	'gruft': dict(power=dict(mond=.8, A=.6, B=.6), region='catacombs', wall='mauer', stones=['6a5c50', '5c5048', '766658', '62564e'], trims=['7e6e5c', '9a8870', '88765f', 'a8967c'], trim='9c8a70',
		floor=['5e544e', '6a5e54', '524a48', '706454'], path=['8a7454', '786248', '987f5c', '826c50'], rim=['7c6c5a', '887862'],
		stone=((.55, 1.2), .6), row=(.4, .7), rich=False, broken=.35, blocks=.1, inlay='raute', snow=0,
		rail=['knochen', 'bruestung', 'knochen'], giant='6e6258', giant2='a0907c', walls=['grab', 'pfeiler', 'grab', 'nische', 'pfeiler']),
	'klinker': dict(power=dict(mond=.8, A=.68, B=.65), region='sewers', wall='mauer', stones=['6a4a44', '5a403e', '785650', '64504a'], trims=['66786e', '7a8e84', '708278', '8a9c90'], trim='7e9288',
		floor=['465a56', '506660', '3e504e', '586a62'], path=['6e8074', '5e7068', '7a8c7c', '66786c'], rim=['5c7068', '6a7e74'],
		stone=((.5, .95), .5), row=(.2, .24), rich=False, broken=.2, blocks=.03, inlay='bogen', snow=0,
		rail=['rohr', 'rohr', 'gitter'], giant='5a706a', giant2='8aa098', walls=['schacht', 'gitter', 'pfeiler', 'gitter']),
}

ROOMS = {}


def L(A, B, a1=None, b1=None, a0=0, b0=0):
	"""Rechteck A mal B, vorne ab (a1, b1) und hinten bis (a0, b0) ausgespart."""
	back = [(0, b0), (a0, b0), (a0, 0)] if a0 and b0 else [(0, 0)]
	front = [(A, b1), (a1, b1), (a1, B)] if a1 else [(A, B)]
	return back + [(A, 0)] + front + [(0, B)]


def U(*rects, cut=()):
	"""Grundriss aus Rechtecken (a0, b0, a1, b1): Rand und eingeschlossene Löcher. Übergänge mindestens 2,4 breit."""
	g = unary_union([box(*q) for q in rects]).difference(unary_union([box(*q) for q in cut]))
	if g.geom_type != 'Polygon':
		raise SystemExit(f'Grundriss zerfällt in Teile: {rects}')
	ring = lambda c: [(round(x, 2), round(y, 2)) for x, y in c.simplify(0).coords[:-1]]
	return ring(g.exterior), [ring(i) for i in g.interiors]


def room(key, style, floor, doors, start, lamp, station, spawns, hue, items, **more):
	floor, voids = floor if isinstance(floor, tuple) else (floor, [])
	names = ('mond', 'A', 'B', 'fenster', 'tor')
	r = dict(floor=floor, voids=voids, doors=doors, start=start, lamp=lamp, station=station, spawns=spawns, hue=dict(zip(names, hue.split())), items=items)
	s = STYLE[style]
	r['power'] = s['power'] | more.pop('power', {})
	# Das Torlicht setzt sich vom Hauptlicht ab, sonst wird der Raum einfarbig.
	h = lambda c: colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)))
	gap = lambda x, y: abs((h(x)[0] - h(y)[0] + .5) % 1 - .5)
	if gap(r['hue']['tor'], r['hue']['A']) < .09:
		c = h(r['hue']['mond'])
		cool = colorsys.hsv_to_rgb(c[0], .62, 1)
		r['hue']['tor'] = 'a45cff' if gap(r['hue']['mond'], r['hue']['A']) < .12 else ''.join(f'{round(x * 255):02x}' for x in cool)
	r |= more
	if r.get('grow'):
		grow(r['grow'], r)
	if r.get('edge'):
		busy = [(*q, 2.0) for q in r['spawns'] + [r['station'], r['lamp']]] + [(*r['start'], 2.4)]
		for side, at in r['doors']:
			line = float(side[1:]) if side[1:] else min(q[1 if side[0] == 'R' else 0] for q in r['floor'])
			busy += [((at, line + .9) if side[0] == 'R' else (line + .9, at)) + (2.3,)]
		if 'channel' in r:
			c = r['channel']
			busy.append((*r['sluice'], 2.0))
			busy += [(a + q, c['b'] + q, 2.3) for a in c['bridges'] for q in (0, 1.6, -1.6)]
			busy += [(a / 2, c['b'], c['w'] / 2 + 1.0) for a in range(2 * int(r['floor'] and min(q[0] for q in r['floor'])), 2 * int(max(q[0] for q in r['floor'])))]
		r['items'] = items + dress(style, r['floor'], r['voids'], busy, items, zlib.crc32(key.encode()), r['edge'])
	floor = r['floor']
	# Ohne eigenen Versatz liegt die Raummitte bei (720, 500), dort suchen Spiel und Tests nach freiem Boden.
	x, y = [(a - b) * 70.711 for a, b in floor], [(a + b) * 70.711 for a, b in floor]
	r.setdefault('shift', (round(720 - (min(x) + max(x)) / 2), round(500 - (min(y) + max(y)) / 2)))
	ROOMS[f"{s['region']}/{key}"] = r | {'_style': s, 'region': s['region'], 'key': f"{s['region']}/{key}"}


# Kleinkram für den Rand, den dress() verteilt: (Name, Werte). Jedes dritte Stück ist ein Licht.
EDGE = {
	'kirche': ([('candles', {}), ('candles', dict(group='B')), ('lamppost', {})], [('urns', {}), ('graves', dict(n=2)), ('statue', dict(who='mourner')), ('tomb', {}), ('urns', {}), ('statue', dict(who='kneeler')), ('coffin', {})]),
	'haus': ([('lamppost', {}), ('lamppost', dict(group='A'))], [('crates', {}), ('kegs', {}), ('cask', {}), ('crates', {}), ('logs', {}), ('kegs', {}), ('urns', {})]),
	'gruft': ([('candles', {}), ('candles', dict(group='B'))], [('bonepile', {}), ('urns', {}), ('coffin', {}), ('bonepile', dict(n=34)), ('bookpile', {}), ('bishop', {}), ('kegs', {})]),
	'klinker': ([('candles', dict(group='B')), ('candles', {})], [('cups', {}), ('kegs', {}), ('crates', {}), ('pipes', {}), ('urns', {}), ('boat', {}), ('cups', {})]),
}


def dress(style, floor, voids, busy, taken, seed, density):
	"""Füllt die Ränder großer Räume. busy = (a, b, Abstand) freizuhaltender Punkte, taken = gesetzte Requisiten."""
	F = Polygon(floor, voids)
	wide = F.buffer(-1.6, join_style=2)
	dice = random.Random(seed)
	lights, stuff = EDGE[style]
	spots = []
	for ring in [floor] + voids:
		for p, q in zip(ring, ring[1:] + ring[:1]):
			L = math.dist(p, q)
			u = (q[0] - p[0]) / L, (q[1] - p[1]) / L
			n = (-u[1], u[0])
			if not F.contains(Point((p[0] + q[0]) / 2 + n[0] * .1, (p[1] + q[1]) / 2 + n[1] * .1)):
				n = (u[1], -u[0])
			back = n[0] + n[1] > 0
			t = 1.3 + dice.random() * .5
			while t < L - 1.25:
				spots.append((round(p[0] + u[0] * t + n[0] * .95, 2), round(p[1] + u[1] * t + n[1] * .95, 2), 90 if abs(n[0]) > .5 else 0, back, n))
				t += dice.uniform(1.9, 2.8)
	dice.shuffle(spots)
	res, lamps = [], [(a, b) for name, a, b, *_ in taken if name in ('candles', 'lamppost', 'brazier', 'fountain', 'sluice')]
	for a, b, yaw, back, n in spots:
		at = Point(a, b)
		if wide.distance(at) > .95 or any(math.dist((a, b), q[:2]) < q[2] for q in busy) or any(math.dist((a, b), q[1:3]) < 2.2 for q in taken + res):
			continue
		if all(math.dist((a, b), q) > 5.2 for q in lamps):
			name, kw = dice.choice(lights)
			lamps.append((a, b))
		elif dice.random() < density * (1 if back else .55):
			name, kw = dice.choice(stuff)
		else:
			continue
		if name in ('boat', 'bishop', 'logs', 'coffin', 'tomb', 'statue', 'pipes'):
			a, b = round(a + n[0] * .4, 2), round(b + n[1] * .4, 2)
		res.append((name, a, b, yaw, kw))
	return res


def grow(k, r):
	"""Ruhige Räume wachsen im Ganzen, die Dinge darin behalten ihre Größe."""
	m = lambda q: tuple(round(x * k, 2) for x in q)
	r['floor'] = [m(q) for q in r['floor']]
	r['doors'] = [(s, round(at * k, 2)) for s, at in r['doors']]
	for n in ('start', 'lamp', 'station'):
		r[n] = m(r[n])
	r['spawns'] = [m(q) for q in r['spawns']]
	r['items'] = [(n, *(round(x * k, 2) if x > 1.6 else x for x in (a, b)), *rest) for n, a, b, *rest in r['items']]
	if 'centre' in r:
		kind, a, b, rad = r['centre']
		r['centre'] = kind, *m((a, b)), round(rad * k, 2)


def items(r):
	for t in r['items']:
		name, a, b, yaw, *kw = t
		yield name, a, b, yaw, kw[0] if kw else {}


# ---------------------------------------------------------------- Altstadt
room('court', 'kirche', U((4, 4, 18, 16), (11, 0, 21, 8), (0, 9, 8, 18), (9, 16, 14, 19), (18, 10, 21.6, 15)), [('L0', 13.6), ('R4', 7.4), ('R0', 16.6)], (11.5, 17.6), (12.6, 12.4), (7.2, 13.4),
	[(2.6, 15.6), (19.0, 4.2), (7.0, 7.2), (19.8, 12.8), (13.4, 3.4), (15.8, 13.8)], '38c884 34f0b4 ff8a34 8a5cff a45cff',
	[('shrine', 6.2, 11.4, 0), ('statue', 14.2, 6.6, 0, dict(who='mourner')), ('statue', 14.2, 11.4, 30, dict(who='kneeler')), ('statue', 8.6, 14.2, 60, dict(who='bearer')), ('broken_tomb', 16.4, 8.6, 12), ('tomb', 5.2, 16.4, 0),
	 ('graves', 16.4, 4.4, 8), ('tree', 3.4, 11.4, 0), ('bell', 12.2, 1.2, 40, dict(k=.9)), ('candles', 8.4, 8.4, 0)],
	centre=('uhr', 11.2, 9.4, 2.4), glass=('violet', 'amber', 'teal'), shift=(640, -985), edge=.8)
room('alley', 'haus', U((0, 13, 12.4, 18.4), (7, 7, 12.4, 13), (12.4, 7, 22, 12.2), (17, 1, 22, 7), (22, 1, 30, 6.6), (13, 12.2, 17.8, 20.4), (17.8, 15.4, 25, 20.4)), [('L0', 15.8), ('R7', 13.6), ('R1', 26.4)], (23.0, 18.6), (15.4, 14.6), (11.0, 17.0),
	[(3.4, 16.4), (26.4, 4.2), (9.8, 9.8), (19.4, 9.6), (15.6, 17.6), (8.6, 15.2)], '4a7ae0 ffa040 ffb868 5a7cff 5ab0ff',
	[('cart', 16.4, 10.6, 24), ('cart', 5.6, 17.2, 10), ('stall', 20.9, 4.2, 90, dict(col='rot')), ('lamppost', 11.4, 12.2, 0), ('lamppost', 21.0, 8.0, 0), ('crates', 14.0, 18.8, 90), ('kegs', 23.4, 16.4, 0), ('gargoyle', 29.2, 2.0, 0), ('lamppost', 24.0, 5.6, 0)], edge=.8)
room('market', 'haus', U((0, 0, 19, 17), (6, 17, 13, 20.4)), [('L0', 9.6), ('R0', 6.0), ('R0', 14.0)], (9.6, 18.8), (13.4, 13.4), (4.4, 13.4),
	[(3.0, 14.6), (16.4, 3.6), (3.6, 4.0), (16.4, 11.6), (10.0, 4.6), (7.6, 11.8)], '5a6ad8 ff9a3c ffc060 ff7a4a ffb040',
	[('well', 9.8, 8.4, 0), ('stall', 5.8, 6.8, 90, dict(col='gelb')), ('stall', 13.4, 6.4, 0, dict(col='rot')), ('stall', 13.4, 9.8, 0, dict(col='violett')), ('stall', 5.4, 10.6, 90, dict(col='rot')), ('stall', 10.6, 14.8, 0, dict(col='gelb')),
	 ('lamppost', 7.8, 4.4, 0), ('lamppost', 16.8, 8.4, 0), ('lamppost', 6.4, 15.4, 0), ('cart', 16.2, 15.0, 20), ('cart', 2.6, 11.8, 70)], edge=.85)
room('churchyard', 'kirche', U((0, 6, 14, 22), (10, 0, 22, 9)), [('L0', 13.8), ('R6', 5.0), ('R0', 15.8)], (11.6, 20.2), (10.6, 11.0), (9.2, 15.4),
	[(3.0, 18.8), (19.8, 3.2), (2.8, 9.0), (18.6, 6.6), (12.6, 4.6), (7.2, 13.0)], '2ab8a0 3cffb0 ffb060 5a7cff 40e0c0',
	[('graves', 5.8, 10.6, 0), ('graves', 9.2, 8.8, 0), ('graves', 15.8, 5.4, 8), ('graves', 4.6, 14.4, 0), ('graves', 5.2, 16.8, 0), ('graves', 9.0, 18.0, 0), ('tree', 12.4, 14.0, 0), ('tree', 20.4, 6.4, 0), ('angel', 10.95, 2.6, 90), ('tomb', 5.0, 20.4, 0), ('coffin', 12.0, 16.8, 24),
	 ('broken_tomb', 13.6, 7.6, 14)], power=dict(mond=.62), edge=.7)
room('fountain', 'kirche', U((0, 0, 15, 19), (15, 0, 19, 15)), [('L0', 5.8), ('L0', 13.6), ('R0', 11.4)], (12.6, 17.4), (14.4, 13.0), (4.2, 16.4),
	[(3.2, 16.0), (16.4, 4.0), (4.0, 3.6), (16.6, 11.6), (8.6, 4.2), (4.4, 9.8)], '3a8ae0 40e8ff ff6a9a ff5a90 40d0ff',
	[('fountain', 9.4, 9.4, 0), ('statue', 5.6, 6.6, 45, dict(who='mourner')), ('statue', 13.4, 6.2, 0, dict(who='bearer')), ('statue', 6.2, 13.4, 60, dict(who='kneeler')), ('lamppost', 14.0, 9.4, 0), ('lamppost', 9.4, 14.6, 0), ('lamppost', 6.4, 9.6, 0), ('lamppost', 10.8, 5.4, 0),
	 ('broken_tomb', 1.6, 9.8, 100), ('gargoyle', 18.2, 13.6, 90)], glass=('violet', 'teal'), edge=.75)
room('gallows', 'haus', U((4, 0, 18, 16), (0, 8, 4, 20), (4, 16, 9.4, 20)), [('L0', 13.8), ('R0', 7.4), ('R0', 14.6)], (6.8, 18.2), (8.6, 12.4), (12.0, 13.4),
	[(2.4, 10.8), (15.8, 3.6), (6.6, 4.0), (15.4, 11.4), (11.0, 4.6), (12.4, 14.2)], '7a5ae0 b070ff ffa050 9a5cff c060ff',
	[('gallows', 11.0, 9.0, 0), ('tree', 6.0, 8.4, 0), ('tree', 16.6, 7.6, 0), ('cart', 14.2, 7.6, 60), ('coffin', 8.8, 6.6, 20), ('coffin', 14.4, 14.6, 80), ('graves', 6.4, 14.4, 90), ('lamppost', 10.0, 14.8, 0), ('lamppost', 11.4, 2.8, 0)], edge=.8)
room('brewery', 'haus', U((4, 0, 20, 10), (0, 9, 10, 22), (10, 14, 16, 19), (12, 10, 15, 14)), [('L0', 15.4), ('R0', 8.4), ('R0', 16.4)], (13.4, 17.0), (9.6, 7.4), (5.4, 17.4),
	[(2.8, 19.8), (17.6, 4.0), (6.4, 4.0), (17.4, 8.0), (12.0, 5.0), (7.6, 13.0)], 'd07a3a ff9a34 ffb050 ffa040 ff9030',
	[('kettle', 12.6, 7.4, 0), ('kettle', 4.6, 12.6, 0), ('cask', 11.4, .95, 0), ('cask', 13.4, .95, 0), ('cask', 5.0, 2.0, 90), ('cask', 5.0, 6.6, 90), ('kegs', 9.0, 4.4, 30), ('kegs', 15.0, 5.6, 0), ('cart', 4.6, 19.8, 70), ('lamppost', 8.6, 10.6, 0), ('lamppost', 15.0, 9.2, 0), ('kegs', 7.6, 16.6, 90)], edge=.85)
room('timber', 'haus', U((0, 0, 26, 8.8), (0, 8.8, 9.4, 20)), [('L0', 13.0), ('R0', 8.0), ('R0', 20.0)], (6.4, 18.2), (10.6, 6.2), (6.0, 11.4),
	[(3.0, 16.0), (23.4, 3.4), (3.8, 4.0), (22.6, 6.8), (14.0, 4.0), (6.6, 10.4)], '7a8ad0 ff9c40 ffb458 ffa850 ffa040',
	[('saw', 16.8, 5.4, 20), ('logs', 6.4, 6.4, 90), ('logs', 12.0, 1.0, 0), ('logs', 19.8, 5.0, 0), ('logs', 3.8, 9.8, 0), ('logs', 7.6, 14.0, 90), ('saw', 4.6, 13.2, 80), ('tree', 25.0, 1.2, 0), ('cart', 13.2, 7.4, 10), ('lamppost', 10.6, 3.4, 0), ('lamppost', 2.4, 18.4, 0), ('lamppost', 18.4, 7.8, 0)], edge=.8)
room('bridge', 'kirche', U((0, 8, 9, 22), (9, 11, 17, 16.6), (17, 0, 26, 16.6)), [('L0', 17.8), ('R8', 4.6), ('R0', 21.6)], (23.4, 14.6), (13.0, 14.8), (6.4, 17.0),
	[(3.0, 20.4), (23.8, 3.4), (3.0, 11.4), (19.6, 5.4), (12.6, 13.0), (7.0, 13.8)], '3a5ae0 ffc040 5a8aff 4a70ff ffc850',
	[('statue', 9.9, 11.8, 40, dict(who='bearer')), ('statue', 16.1, 11.8, 0, dict(who='mourner')), ('statue', 9.9, 15.8, 40, dict(who='mourner')), ('statue', 16.1, 15.8, 0, dict(who='bearer')), ('carriage', 21.8, 8.6, 14), ('fountain', 5.0, 15.0, 0), ('lamppost', 18.2, 9.8, 0, dict(group='A')), ('lamppost', 7.8, 10.0, 0, dict(group='A')),
	 ('tomb', 20.0, 13.0, 90), ('gargoyle', 25.0, 1.0, 0)], glass=('blue', 'amber'), edge=.7)
room('stage', 'haus', U((0, 4, 16, 18), (8, 0, 20, 4), (16, 4, 20, 9), (4, 18, 12, 21.4)), [('L0', 11.4), ('R4', 4.0), ('R0', 14.0)], (8.0, 19.8), (12.6, 14.4), (4.4, 15.4),
	[(2.8, 15.2), (17.6, 3.4), (2.8, 7.0), (13.8, 11.0), (11.2, 3.6), (6.0, 12.0)], 'b04ac8 ff50a8 ffc050 ff5ac0 ff60c0',
	[('booth', 9.4, 9.0, 0), ('booth', 6.0, 7.2, 90), ('stall', 13.8, 6.6, 0, dict(col='violett')), ('stall', 6.2, 15.4, 90, dict(col='gelb')), ('stall', 18.6, 6.8, 60, dict(col='rot')), ('crates', 11.8, 11.6, 20), ('lamppost', 11.0, 6.4, 0), ('lamppost', 14.6, 16.6, 0), ('lamppost', 4.0, 13.4, 0), ('cart', 11.4, 16.6, 0)], edge=.85)
room('graveyard', 'kirche', U((0, 0, 20, 16), (3, 16, 13, 19.8)), [('L0', 8.0), ('R0', 6.0), ('R0', 15.4)], (8.0, 18.2), (15.6, 13.0), (9.6, 8.4),
	[(9.6, 5.2), (17.2, 4.0), (3.4, 4.0), (16.0, 9.6), (3.4, 13.0), (12.8, 4.0)], '3ab860 5aff70 ffb060 40d0a0 70ff80',
	[('angel', 10.6, .95, 0), ('graves', 4.6, 10.4, 20), ('graves', 15.6, 7.2, -10), ('graves', 5.8, 14.6, 0), ('tree', 18.0, 6.4, 0), ('tree', 2.6, 6.6, 0), ('tomb', 11.0, 17.6, 0), ('coffin', 12.6, 13.8, 60), ('broken_tomb', 18.0, 14.2, 10), ('graves', 6.8, 3.4, 0)],
	centre=('siegel', 10.0, 9.0, 2.6), power=dict(mond=.62), edge=.6)
room('cathedral_gate', 'kirche', U((3, 3, 22, 21), (15, 0, 24, 7), (0, 14, 7, 23)), [('L0', 18.8), ('R3', 8.6), ('R0', 19.6)], (13.4, 19.6), (18.6, 18.2), (11.8, 11.6),
	[(12.0, 6.8), (5.4, 12.6), (18.6, 6.4), (18.4, 14.4), (6.6, 18.0), (6.4, 6.4)], 'c8405a ff4a5a ff9a50 b040ff ff4060',
	[('bloodwell', 4.5, 4.6, 0), ('statue', 12.2, 4.0, 0, dict(who='bearer', s=1.1)), ('statue', 3.95, 8.2, 90, dict(who='mourner')), ('statue', 3.95, 12.0, 90, dict(who='mourner')), ('candles', 4.4, 10.1, 90, dict(group='B')), ('candles', 7.6, 7.6, 0), ('pillar', 7.4, 9.4, 0), ('pillar', 16.4, 9.0, 0), ('pillar', 7.6, 15.6, 0), ('pillar', 16.4, 15.4, 0),
	 ('gargoyle', 23.2, 5.8, 90), ('gargoyle', 5.6, 22.2, 0), ('brazier', 20.8, 10.0, 0), ('brazier', 9.4, 19.8, 0), ('brazier', 20.6, 19.6, 0)],
	centre=('uhr', 11.8, 11.8, 4.2), glass=('violet', 'rose'), snow=.35, edge=.5)
room('rest', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.4), (9.0, 5.7)], '3ac0b8 40ffd8 ffb060 4090ff 50ffe0',
	[('brazier', 5.9, 1.05, 0), ('statue', .85, 7.5, 90, dict(who='kneeler')), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('tree', 1.6, 9.2, 0), ('candles', 8.2, 6.8, 0, dict(group='B')), ('urns', 10.6, 5.6, 0)],
	centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
room('treasure', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], 'c8983a ffc040 ff9040 ffb040 ffd060',
	[('statue', 5.9, .85, 0, dict(who='bearer')), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('mint', 1.0, 7.8, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('crates', 1.4, 9.4, 40), ('urns', 10.6, 5.4, 0)],
	centre=('siegel', 6.0, 4.6, 1.5), glass=('amber', 'violet'), grow=1.19)
room('shop', 'haus', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], 'c88a50 ffa040 ffc070 ffa050 ffb050',
	[('carriage', 6.2, 1.0, 0), ('stall', 1.0, 8.2, 90, dict(col='gelb')), ('crates', 1.0, 2.0, 90), ('kegs', 11.0, .9, 0), ('lamppost', 8.6, 6.8, 0), ('lamppost', 3.4, 6.8, 0), ('crates', 11.1, 5.2, 0), ('rug', 6.2, 4.8, 0)], grow=1.19)
room('event', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '8a5ae0 c060ff 60c0ff a050ff c070ff',
	[('statue', 5.9, .85, 0, dict(who='mourner')), ('bookpile', .9, 7.6, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('tree', 1.5, 9.2, 0), ('statue', 10.6, 5.6, 100, dict(who='kneeler')), ('candles', 8.0, 6.9, 0, dict(group='B'))],
	centre=('uhr', 6.0, 4.6, 1.7), glass=('violet', 'blue'), grow=1.19)

# Hof der Uhr zwischen den Nächten. Uhr, Waffenständer, Glocke und Tor liegen, wo clock_tower.gd sie erwartet.
room('hof', 'kirche', L(16.2, 15.8, 12.6, 12.2), [('R', 6.3)], (4.4, 4.4), (12.4, 5.0), (7.2, 9.4),
	[(9.0, 5.0), (11.6, 3.0), (5.0, 9.8), (9.0, 8.8)], '4a80d8 40e8d0 ffa850 6a7cff ffb860',
	[('lamppost', 4.1, .8, 0), ('lamppost', 8.5, .8, 0), ('statue', .85, 3.4, 90, dict(who='bearer')), ('statue', .85, 8.6, 90, dict(who='mourner')), ('carriage', 11.4, 1.3, 0), ('fountain', 3.0, 10.4, 0), ('lamppost', 9.8, 9.6, 0),
	 ('candles', .8, .9, 40), ('tree', 13.6, 8.6, 0), ('books', 11.2, 6.2, 90), ('urns', .8, 12.3, 0), ('gargoyle', 15.4, 4.0, 90), ('statue', 15.0, 10.6, 30, dict(who='kneeler')), ('lamppost', 14.9, 1.0, 0), ('crates', 1.2, 14.6, 90), ('lamppost', 5.6, 14.6, 0), ('graves', 10.4, 13.2, 0)],
	centre=('uhr', 5.87, 5.87, 2.1), shift=(0, -830), glass=('teal', 'violet', 'amber'))

# Kreuzgang: der Weg aus dem Hof in die Nacht. Links das Tor zum Hof, hinten das in die Stadt. Zwei Gaben stehen am Weg.
room('gang', 'kirche', U((0, 0, 5.6, 20.4), (5.6, 5.4, 9.2, 13.0)), [('L0', 17.4), ('R0', 2.8)], (2.4, 17.4), (2.6, 14.6), (2.9, 10.9),
	[(2.8, 4.6), (7.4, 11.4), (4.6, 6.0), (4.2, 12.4)], '4a78e0 ffb050 40e8d0 7a6cff ffb860',
	[('pillar', 4.9, 4.3, 0), ('pillar', 4.9, 16.2, 0), ('statue', .9, 13.4, 90, dict(who='bearer')), ('statue', .9, 6.6, 90, dict(who='mourner')),
	 ('statue', 8.3, 12.1, 40, dict(who='kneeler')), ('candles', .8, 8.4, 90, dict(group='B')), ('candles', .8, 15.0, 90), ('candles', .8, 4.2, 90), ('candles', 8.4, 6.2, 0), ('bell', 1.3, 19.4, 30, dict(k=.85)), ('urns', 5.0, 19.6, 0)],
	centre=('uhr', 4.75, 9.05, 1.5), station2=(6.6, 7.2), glass=('violet', 'teal', 'amber'))

# ---------------------------------------------------------------- Katakomben
room('ossuary', 'gruft', U((6, 6, 16, 16), (18, 0, 26, 9), (16, 6, 18, 9), (0, 18, 9, 26), (6, 16, 9, 18), (11, 19, 22, 26), (12, 16, 15, 19), (19, 11, 27, 18), (16, 12, 19, 15), (19.2, 18, 21.8, 19)),
	[('L0', 22.0), ('R6', 10.6), ('R0', 22.0)], (16.6, 24.2), (11.2, 11.2), (9.0, 13.4),
	[(3.2, 23.4), (23.6, 5.2), (9.0, 8.6), (24.4, 15.2), (14.0, 13.6), (20.0, 3.4)], '5a5ac8 ff9a3c ffc070 7a5cff ff8a40',
	[('bonewall', 8.6, 11.6, 90), ('bonewall', 13.4, 9.0, 0), ('bonewall', 22.0, 4.6, 90), ('bonewall', 4.6, 20.8, 0), ('bonewall', 22.8, 14.0, 90), ('bonewall', 18.4, 22.0, 0), ('pillar', 7.2, 7.2, 0), ('pillar', 14.8, 14.8, 0),
	 ('bishop', 24.8, 1.2, 0), ('bishop', 1.2, 24.8, 90), ('bonepile', 13.8, 22.6, 0, dict(n=36)), ('altar', 13.8, 6.95, 0), ('candles', 6.4, 23.0, 0), ('candles', 25.0, 13.0, 0)], edge=.6)
room('candles', 'gruft', U((0, 3, 8, 27), (10, 0, 19, 8), (8, 4, 10, 7), (11, 11, 19, 18), (8, 13, 11, 16), (11, 21, 18, 27), (8, 22.6, 11, 25.4)), [('L0', 9.0), ('L0', 20.6), ('R0', 14.6)], (4.4, 25.0), (4.4, 14.4), (3.4, 23.4),
	[(4.2, 17.6), (16.6, 4.8), (4.4, 6.6), (16.8, 15.4), (4.4, 11.4), (15.4, 24.6)], '6a4ac0 ffb04a ff8a40 8a5cff ffb050',
	[('pillar', 2.2, 5.6, 0), ('pillar', 6.4, 9.4, 0), ('pillar', 1.6, 12.4, 0), ('pillar', 6.6, 12.2, 0), ('pillar', 1.6, 16.8, 0), ('pillar', 6.6, 17.6, 0), ('pillar', 6.4, 21.6, 0), ('altar', 14.8, 11.95, 0), ('altar', 14.4, 22.4, 0), ('candles', 4.0, 9.0, 0), ('candles', 4.2, 20.6, 0),
	 ('candles', 14.0, 5.8, 0), ('candles', 14.0, 15.8, 0), ('candles', 12.4, 25.6, 0), ('bishop', 17.8, 1.2, 0)], edge=.6)
room('cistern', 'gruft', U((0, 0, 21, 21), (21, 8, 26, 15), cut=[(6, 6, 15, 9.2), (6, 11.8, 15, 15)]), [('L0', 10.5), ('R0', 5.6), ('R0', 15.6)], (17.8, 18.4), (10.5, 10.5), (3.4, 17.0),
	[(3.2, 17.4), (18.2, 4.2), (3.6, 3.8), (23.4, 11.6), (11.0, 3.6), (9.6, 18.2)], '2a8ac0 4fd9c4 ffb060 40c0e0 40e0d0',
	[('pillar', 5.0, 5.0, 0), ('pillar', 16.0, 5.2, 0), ('pillar', 5.0, 16.0, 0), ('pillar', 16.2, 16.0, 0), ('sluice', 12.4, 17.6, 0), ('waterwheel', 11.0, .95, 0), ('bonewall', 3.6, 8.0, 90), ('bonewall', 18.0, 9.4, 90), ('coffin', 13.4, 4.4, 30), ('urns', 3.0, 14.6, 0), ('candles', 8.4, 4.8, 0, dict(group='B')), ('candles', 8.0, 16.4, 0, dict(group='B')), ('candles', 18.6, 13.4, 0)], edge=.6)
room('canons', 'gruft', U((5, 5, 15, 13), (17, 0, 26, 10), (15, 6, 17, 9), (0, 15, 8, 25), (5.2, 13, 8, 15), (11, 16, 20, 25), (12, 13, 15, 16), (8, 19, 11, 22), (17.4, 10, 20, 16)), [('L0', 19.4), ('R5', 10.0), ('R0', 21.6)], (17.6, 23.0), (10.4, 10.0), (7.4, 11.0),
	[(3.4, 23.0), (23.6, 3.8), (7.6, 7.6), (23.6, 8.0), (13.0, 10.8), (14.4, 18.8)], '6050c8 ff9a3c ff6a5a 8050e0 ff7a50',
	[('bishop', 13.4, 6.6, 0), ('bishop', 21.4, 5.4, 0), ('bishop', 4.0, 19.4, 90), ('bishop', 13.4, 21.6, 0), ('bishop', 17.2, 18.8, 60), ('altar', 24.9, 6.2, 90), ('altar', 4.2, 16.5, 0), ('bonewall', 10.0, 7.8, 0), ('candles', 12.4, 24.0, 0), ('candles', 18.4, 8.8, 0), ('candles', 6.4, 9.6, 0)], glass=('violet',), edge=.6)
room('mill', 'gruft', U((0, 6, 15, 20), (17, 0, 27, 9), (15, 6, 17, 9), (17, 13, 26, 20), (15, 15, 17, 18), (3, 22, 11, 27.6), (5, 20, 8, 22)), [('L0', 13.4), ('R6', 5.0), ('R0', 22.0)], (7.0, 25.8), (11.0, 16.8), (4.4, 17.4),
	[(3.0, 17.0), (24.4, 5.0), (3.0, 9.0), (23.0, 16.6), (11.6, 9.0), (19.8, 4.6)], '4a9a50 9fd06a ffb060 60b070 a0e060',
	[('mill', 7.4, 12.4, 0), ('waterwheel', 9.6, 6.95, 0), ('bonepile', 12.4, 13.0, 0, dict(n=36)), ('bonepile', 6.6, 17.4, 0, dict(n=36)), ('bonewall', 22.0, 5.4, 90), ('bonewall', 20.4, 16.4, 0), ('kegs', 4.4, 26.2, 0), ('crates', 25.6, 1.4, 0), ('candles', 13.8, 11.0, 0, dict(group='B')), ('candles', 9.8, 23.2, 0), ('candles', 24.6, 18.6, 0)], edge=.65)
room('cellar', 'gruft', U((5, 5, 13, 14), (15, 0, 25, 10), (13, 6, 15, 9), (0, 16, 9, 26), (5.4, 14, 8.4, 16), (12, 16, 20, 24), (9, 18, 12, 21), (16, 10, 18.6, 16)), [('L0', 20.6), ('R5', 9.0), ('R0', 20.4)], (17.6, 22.2), (9.0, 10.4), (7.0, 12.0),
	[(3.4, 23.6), (22.4, 3.8), (7.4, 7.6), (22.6, 8.0), (14.4, 18.8), (17.6, 5.0)], '8a4ab0 ff8a4a ffc060 a050d0 ff9050',
	[('cask', 11.6, 12.6, 0), ('cask', 6.2, 10.4, 90), ('cask', 20.4, 6.4, 90), ('cask', 23.9, 5.2, 90), ('cask', 5.0, 19.6, 0), ('cask', 7.4, 24.8, 0), ('cask', 1.7, 24.9, 90), ('kegs', 19.4, 3.4, 30), ('kegs', 18.6, 17.4, 0), ('kegs', 11.4, 7.0, 0), ('table', 16.0, 20.4, 0), ('table', 5.2, 22.4, 90), ('candles', 13.2, 22.8, 0), ('candles', 16.2, 9.0, 0)], edge=.7)
room('roots', 'gruft', U((4, 4, 14, 13), (13, 0, 24, 7), (17, 10, 26, 18), (19, 7, 22, 10), (0, 12, 7, 23), (9, 16, 16, 24), (7, 18, 9, 21), (10, 13, 13, 16)), [('L0', 17.0), ('R4', 8.6), ('R0', 18.8)], (13.6, 22.0), (9.4, 10.4), (7.0, 8.4),
	[(3.2, 21.0), (21.8, 4.0), (6.6, 6.8), (23.4, 15.4), (12.0, 7.6), (15.6, 4.4)], '2a9a80 4fd9a4 b0ff70 40c090 50ffb0',
	[('roots', 6.6, 10.4, 0), ('roots', 11.8, 10.6, 40), ('roots', 20.6, 13.6, 80), ('roots', 4.0, 18.0, 0), ('roots', 11.2, 18.4, 0), ('roots', 18.8, 4.0, 0), ('roots', 23.0, 1.2, 0), ('broken_tomb', 24.0, 12.0, 14), ('coffin', 2.6, 13.6, 20), ('coffin', 11.0, 22.4, 80), ('tree', 18.6, 16.4, 0), ('bonepile', 12.8, 5.2, 0)], edge=.6)
room('belfry', 'gruft', U((0, 14, 10, 24), (12, 7, 22, 18), (10, 15, 12, 18), (24, 0, 33, 10), (22, 7, 24, 10), (13, 20, 21, 27.6), (15, 18, 18, 20), (24, 12, 31, 18.4), (22, 13, 24, 16)), [('L0', 19.4), ('R7', 17.4), ('R0', 28.8)], (18.8, 25.6), (14.6, 14.8), (18.4, 15.0),
	[(3.2, 21.6), (30.6, 5.4), (14.4, 9.8), (28.0, 16.4), (19.8, 11.0), (6.4, 16.4)], '6a6ac8 ffb04a ff9040 7a60ff ffc050',
	[('hangbell', 17.0, 12.6, 0), ('bell', 13.4, 12.4, 30, dict(k=1.3)), ('bell', 27.2, 5.0, 0), ('hangbell', 27.0, 13.8, 0), ('hangbell', 5.6, 19.4, 0), ('bell', 15.4, 23.8, 100, dict(k=1.3)), ('bell', 20.4, 16.6, 60), ('bell', 31.8, 1.2, 0, dict(k=1.0)), ('candles', 20.8, 8.4, 0), ('candles', 16.6, 16.6, 0), ('candles', 8.6, 22.4, 0)], edge=.6)
room('archive', 'gruft', U((10, 0, 27, 7), (5, 9, 22, 16), (5, 8, 10, 9), (0, 18, 17, 25), (0, 17, 5, 18), (12, 7, 15, 9), (18, 7, 21, 9), (7, 16, 10, 18), (13, 16, 16, 18)), [('L0', 21.2), ('R8', 7.4), ('R0', 20.8)], (15.0, 23.0), (13.4, 14.2), (6.8, 14.4),
	[(3.0, 23.2), (24.6, 4.0), (7.4, 11.4), (19.6, 13.4), (13.6, 4.6), (8.0, 21.8)], '7a5ad0 c39bff ffb060 9a70ff b080ff',
	[('books', 16.6, 3.6, 0), ('books', 21.6, 3.6, 0), ('books', 10.4, 12.8, 0), ('books', 16.4, 12.0, 0), ('books', 5.0, 20.6, 90), ('books', 11.6, 20.6, 0), ('books', 13.4, .65, 0), ('books', 16.4, 1.15, 0), ('books', 24.3, .6, 0), ('books', 10.55, 3.6, 90), ('books', .55, 18.6, 90), ('bookpile', 19.0, 5.6, 20), ('bookpile', 14.0, 10.6, 60), ('table', 24.4, 5.2, 0), ('candles', 21.0, 10.2, 0), ('candles', 10.6, 24.0, 0), ('candles', 17.6, 14.8, 0)], walls=['pfeiler', 'nische', 'grab'], edge=.6)
room('chasm', 'gruft', U((0, 0, 24, 19), (9, 19, 18, 24), (24, 9, 28, 16), cut=[(5, 6, 11, 13), (14, 5, 20, 11)]), [('L0', 9.6), ('R0', 6.0), ('R0', 17.0)], (13.4, 22.2), (12.6, 15.8), (3.0, 15.0),
	[(3.0, 16.2), (22.0, 3.6), (3.4, 3.6), (25.4, 12.4), (12.4, 4.2), (18.4, 15.4)], '3a6ae0 5fb4ff ff9a50 4a80ff 60b8ff',
	[('pillar', 4.0, 5.0, 0), ('pillar', 12.4, 14.0, 0), ('pillar', 21.2, 5.6, 0), ('pillar', 12.6, 8.2, 0), ('bonewall', 8.0, 15.4, 0), ('bonewall', 16.2, 13.0, 0), ('bonewall', 3.0, 12.4, 90), ('statue', 12.4, 11.0, 45, dict(who='mourner')), ('statue', 21.6, 12.0, 100, dict(who='bearer')), ('broken_tomb', 21.6, 17.2, 0), ('coffin', 5.6, 17.4, 60), ('candles', 9.4, 4.6, 0), ('candles', 21.0, 14.4, 0)], edge=.65)
room('nest', 'gruft', U((6, 0, 25, 19), (0, 10, 6, 24), (6, 19, 10, 24)), [('L0', 17.0), ('R0', 11.0), ('R0', 20.4)], (5.4, 22.0), (21.4, 15.6), (14.8, 14.6),
	[(15.0, 6.0), (22.2, 4.2), (8.6, 4.4), (20.4, 12.0), (3.0, 13.0), (10.6, 15.8)], '4a8a40 9fd06a ffa050 70a050 a0e060',
	[('nest', 14.8, 10.6, 0), ('bonepile', 8.6, 7.4, 0, dict(n=40)), ('bonepile', 11.0, 11.6, 0), ('bonepile', 18.6, 8.4, 0, dict(n=36)), ('bonepile', 13.0, 16.8, 0, dict(n=36)), ('bonewall', 21.6, 8.0, 60), ('bonewall', 8.0, 12.4, 90), ('bonewall', 17.6, 15.4, 0), ('bonepile', 3.2, 20.2, 0, dict(n=40)), ('candles', 8.0, 20.6, 0), ('candles', 18.6, 3.4, 0), ('candles', 23.4, 13.4, 0)], edge=.7)
room('foundry', 'gruft', U((3, 3, 22, 22), (14, 0, 25, 8), (0, 14, 8, 25)), [('L0', 19.6), ('R3', 8.4), ('R0', 19.8)], (15.6, 20.0), (20.0, 20.0), (11.8, 18.8),
	[(12.0, 6.0), (6.0, 16.6), (18.6, 6.0), (18.8, 14.6), (6.0, 7.0), (4.0, 22.4)], 'a04a50 ff6a1e ffb040 ff5a30 ff7a30',
	[('hangbell', 11.6, 4.5, 0), ('hangbell', 4.0, 11.8, 90), ('bell', 4.6, 4.8, 40, dict(k=1.3)), ('bell', 23.4, 1.6, 0, dict(k=1.3)), ('bell', 1.4, 23.4, 90, dict(k=1.1)), ('bell', 20.6, 9.6, 60, dict(k=1.1)), ('brazier', 20.8, 12.0, 0), ('brazier', 9.4, 20.8, 0), ('brazier', 23.6, 6.8, 0), ('crates', 4.4, 9.6, 90), ('candles', 21.0, 16.6, 0)],
	centre=('guss', 12.0, 12.0, 6.0), shift=(800, -1077), walls=['pfeiler', 'nische', 'pfeiler', 'grab'], edge=.6)
room('rest', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '6a60c0 ffb868 ff8a40 9070ff ffc070',
	[('table', 5.55, 1.3, 0), ('candles', 1.3, 7.6, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, 1.4, 0), ('statue', 1.2, 9.4, 90, dict(who='kneeler')), ('candles', 8.1, 6.9, 0), ('bonepile', 10.6, 5.6, 0)], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
room('treasure', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.2), (9.0, 5.7)], 'b0703a ffd36a ff9040 ffb050 ffd36a',
	[('bishop', 5.9, 1.55, 0), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('coffin', 1.1, 8.2, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, 1.4, 0), ('urns', 1.3, 9.6, 0), ('urns', 10.6, 5.4, 0)], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
room('shop', 'gruft', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], '7a50b0 ffb868 ff9050 a070ff ffb868',
	[('cask', 6.2, 1.0, 0), ('books', .7, 8.5, 90), ('urns', .9, 2.2, 90), ('kegs', 11.1, 1.4, 0), ('candles', 8.4, 6.8, 0), ('candles', 3.6, 6.8, 0), ('crates', 11.1, 5.2, 0), ('rug', 6.2, 4.8, 0)], grow=1.19)
room('event', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.2), (9.0, 5.7)], '7050d8 c39bff ff9a50 a070ff c39bff',
	[('altar', 5.55, .9, 0), ('bonepile', 1.1, 7.8, 0), ('candles', .8, 2.4, 90), ('candles', 10.7, 1.4, 0), ('candles', 1.2, 9.4, 0), ('bishop', 10.6, 5.6, 100), ('candles', 8.0, 6.9, 0, dict(group='B'))], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)

# ---------------------------------------------------------------- Siele
room('lock', 'klinker', U((6, 6, 20, 20), (23, 0, 32, 10), (20, 7, 23, 9.6), (0, 23, 10, 32), (7, 20, 9.6, 23), (14, 23, 26, 31), (16, 20, 18.6, 23), (23, 13, 31, 21), (20, 15.4, 23, 18), (23.3, 21, 25.8, 23), (25, 10, 27.6, 13)),
	[('L0', 27.4), ('R6', 11.4), ('R0', 27.4)], (18.6, 29.2), (12.8, 9.6), (9.6, 17.4),
	[(4.6, 28.4), (28.4, 5.4), (15.6, 8.4), (27.4, 17.0), (13.4, 17.4), (23.4, 27.4)], '2a8a80 8dffb4 ffb850 50d0b0 70ffc0',
	[('pier', 17.6, 9.8, 0), ('pier', 9.4, 9.8, 0), ('pier', 16.8, 17.2, 0), ('pipes', 26.0, 4.0, 0), ('pipes', 6.4, 26.0, 90), ('pier', 28.6, 15.0, 0), ('pier', 20.2, 26.0, 0), ('crates', 24.4, 15.0, 20), ('boat', 3.4, 25.0, 80), ('cups', 30.0, 3.0, 40), ('pipes', 15.4, 26.4, 90)],
	channel=dict(b=13.0, w=2.0, a=(6, 20), bridges=[8.2, 13.0, 17.8]), sluice=(9.3, 11.4), shift=(650, -291), edge=.6)
room('ferry', 'klinker', U((0, 0, 20, 13), (.03, 16, 10, 26), (3, 13, 5.6, 16), (13, 16, 23, 25), (15, 13, 17.6, 16), (23, 3, 31, 12), (20, 8.4, 23, 11), (10, 19, 13, 21.6)), [('L.03', 21.0), ('R0', 6.0), ('R0', 15.4)], (18.4, 23.2), (10.6, 10.4), (9.6, 3.0),
	[(3.4, 24.0), (28.4, 6.0), (2.8, 3.2), (27.0, 10.2), (11.4, 3.6), (16.4, 19.0)], '2a80a0 7ff0d0 ffb450 50b0e0 60e8ff',
	[('boat', 7.6, 3.8, 10), ('boat', 16.6, 10.6, 10), ('boat', 25.6, 5.6, 80), ('boat', 5.0, 19.2, 10), ('boat', 20.4, 20.0, 80), ('hooks', 10.4, .8, 0), ('hooks', 28.0, 7.9, 0), ('kegs', 7.2, 10.2, 0), ('crates', 13.8, 11.4, 20), ('pier', 18.4, 3.0, 0), ('pier', 1.8, 10.4, 0), ('pier', 7.8, 23.4, 0)],
	channel=dict(b=6.6, w=2.0, a=(0, 20), bridges=[4.4, 10.0, 16.4]), sluice=(7.3, 5.0), edge=.6)
room('pipes', 'klinker', U((6, 6, 18, 22), (21, 0, 31, 9), (18, 6.2, 21, 8.8), (21, 12, 31, 20), (18, 15.4, 21, 18), (25, 9, 27.6, 12), (0, 25, 10, 34), (6.4, 22, 9, 25), (13, 25, 23, 33), (14.4, 22, 17, 25), (10, 28, 13, 30.6)), [('L0', 29.4), ('R6', 11.6), ('R0', 26.0)], (20.4, 31.0), (12.0, 16.4), (8.4, 19.6),
	[(4.4, 32.0), (28.0, 4.0), (14.6, 8.8), (27.6, 16.8), (14.4, 19.0), (16.6, 28.6)], '3a8a50 9cf08a ffb050 70d080 a0ff80',
	[('pipes', 9.0, 9.4, 0), ('pipes', 16.2, 15.6, 90), ('pipes', 9.0, 15.6, 0), ('pipes', 23.6, 4.4, 90), ('pipes', 24.6, 15.0, 0), ('pipes', 5.6, 28.0, 0), ('pipes', 19.4, 27.6, 90), ('pier', 12.0, 20.4, 0), ('pier', 29.4, 13.8, 0), ('pier', 3.0, 27.0, 0), ('kegs', 29.4, 7.4, 0), ('waterwheel', 23.0, 13.4, 0)],
	channel=dict(b=12.0, w=2.0, a=(6, 18), bridges=[8.0, 12.0, 16.0]), sluice=(12.7, 10.3), edge=.6)
room('china', 'klinker', U((7, 7, 25, 18), (28, 0, 36, 10), (25, 7.2, 28, 9.8), (0, 21, 11, 29), (7.2, 18, 9.8, 21), (15, 21, 27, 29), (17, 18, 19.6, 21), (11, 24, 15, 26.6), (28, 13, 35, 20), (25, 14.4, 28, 17), (30.6, 10, 33.2, 13)), [('L0', 25.0), ('R7', 13.0), ('R0', 32.0)], (24.4, 27.0), (16.0, 10.0), (10.2, 16.2),
	[(4.0, 27.0), (33.4, 4.6), (20.4, 9.4), (32.0, 17.4), (15.0, 16.0), (18.4, 26.6)], '3a90b0 a8ffd8 ff9a70 60c8d0 b0ffe0',
	[('cups', 10.8, 9.2, 0), ('cups', 18.0, 9.6, 40), ('cups', 21.4, 15.8, 0), ('cups', 12.4, 15.8, 80), ('cups', 30.4, 6.6, 0), ('cups', 5.8, 23.4, 40), ('cups', 21.4, 23.6, 0), ('cups', 33.4, 14.6, 0), ('table', 24.0, 24.0, 90), ('table', 8.0, 26.4, 0), ('pier', 23.4, 9.0, 0), ('pier', 29.6, 18.4, 0)],
	channel=dict(b=12.6, w=2.0, a=(7, 25), bridges=[9.6, 16.0, 22.4]), sluice=(11.5, 10.9), edge=.65)
room('hookyard', 'klinker', U((0, 3, 21, 23), (24, 0, 34, 11), (21, 6, 24, 8.6), (8, 26, 18, 33), (11, 23, 13.6, 26)), [('L0', 18.6), ('R3', 7.6), ('R0', 29.4)], (13.6, 31.0), (18.4, 19.4), (10.6, 17.4),
	[(10.4, 7.6), (31.0, 5.0), (3.6, 6.8), (17.0, 9.0), (4.4, 17.4), (16.4, 17.0)], '6a8a40 e0d060 ff9a40 a0c060 f0e060',
	[('hooks', 13.0, 3.8, 0), ('hooks', .8, 8.4, 90), ('hooks', 28.6, 7.0, 0), ('boat', 6.6, 20.6, 10), ('boat', 18.4, 5.6, 70), ('pier', 7.0, 9.4, 0), ('pier', 14.2, 9.8, 0), ('pier', 7.6, 16.8, 0), ('pier', 14.4, 17.2, 0), ('kegs', 2.6, 5.0, 40), ('crates', 11.8, 21.0, 0), ('hooks', 14.0, 28.2, 0)],
	channel=dict(b=13.0, w=2.2, a=(0, 21), bridges=[3.0, 8.0, 13.0, 18.0]), sluice=(5.5, 11.2), edge=.65)
room('basin', 'klinker', U((3, 3, 24, 24), (17, 0, 27, 8), (0, 17, 8, 27)), [('L0', 22.0), ('R3', 9.6), ('R0', 22.0)], (17.0, 22.2), (22.2, 22.2), (12.8, 21.4),
	[(13.4, 6.0), (6.0, 18.4), (21.0, 5.6), (20.6, 16.2), (6.4, 7.4), (4.0, 24.4)], '2a90b0 68f0d8 ffc060 40c0d0 60ffe8',
	[('waterwheel', 13.4, 3.95, 0), ('waterwheel', 3.95, 13.4, 90), ('cups', 4.6, 4.8, 40), ('cups', 25.4, 1.4, 0), ('cups', 1.4, 25.2, 90), ('pier', 22.8, 10.6, 0), ('pier', 10.6, 22.8, 0), ('urns', 22.9, 13.6, 0), ('pier', 25.6, 6.6, 0)],
	centre=('strudel', 13.5, 13.5, 7.4), shift=(800, -1289), edge=.6)
room('rest', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '2a90a0 8dffc4 ffb860 50c0c0 80ffd0',
	[('table', 5.9, .75, 0), ('candles', .8, 7.4, 90), ('cups', .95, 2.4, 90), ('candles', 10.7, .8, 0), ('boat', 1.7, 9.5, 0), ('candles', 8.1, 6.9, 0, dict(group='B')), ('urns', 10.6, 5.6, 0)], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
room('treasure', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.0), (9.0, 5.7)], '3a90a0 ffe28a ffa850 a0d080 ffe28a',
	[('mint', 5.9, .8, 0), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('crates', 1.0, 8.0, 90), ('cups', .95, 2.4, 90), ('kegs', 10.5, .9, 0), ('urns', 1.3, 9.6, 0), ('candles', 10.6, 5.4, 0)], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
room('shop', 'klinker', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], '3a9070 b8ffb0 ffb060 70d090 c0ffb0',
	[('counter', 6.2, 1.0, 0), ('cups', 1.0, 8.2, 90), ('crates', 1.0, 2.0, 90), ('kegs', 11.0, .9, 0), ('candles', 8.4, 6.8, 0), ('candles', 3.6, 6.8, 0), ('boat', 11.0, 5.4, 90), ('rug', 6.2, 4.8, 0, dict(cols=('24605c', 'b09a4c', '2c3a48')))], grow=1.19)
room('event', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '4a70d0 b0c8ff ffa860 7090ff b0c8ff',
	[('pipes', 5.9, .8, 0), ('cups', .95, 7.6, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('urns', 1.2, 9.4, 0), ('statue', 10.6, 5.6, 100, dict(who='mourner')), ('candles', 8.0, 6.9, 0, dict(group='B'))], centre=('siegel', 6.0, 4.6, 1.5), grow=1.19)
