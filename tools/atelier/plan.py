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
room('court', 'kirche', U((4, 4, 18, 16.6), (11, 0, 21.4, 8), (0, 9, 8, 18), (8, 16, 15, 19.4), (18, 8, 21.4, 15)), [('L0', 13.6), ('R4', 7.4), ('R0', 16.6)], (11.5, 17.6), (12.4, 14.0), (7.2, 13.4),
	[(2.6, 15.6), (19.0, 4.2), (8.4, 7.4), (19.4, 11.8), (13.4, 3.6), (15.6, 14.4)], '38c884 34f0b4 ff8a34 8a5cff a45cff',
	[('shrine', 5.3, 6.6, 0), ('statue', 12.0, .95, 0, dict(who='mourner')), ('statue', 20.4, .95, 0, dict(who='bearer')), ('statue', 15.8, 11.0, 30, dict(who='kneeler')), ('tomb', 4.4, 17.1, 0), ('broken_tomb', 20.4, 13.6, 90),
	 ('tree', 1.0, 10.2, 0), ('candles', 14.2, 18.6, 0), ('candles', 13.9, .95, 0, dict(group='B')), ('candles', 11.9, 3.2, 0, dict(group='B'))],
	centre=('uhr', 11.2, 9.4, 2.4), glass=('violet', 'amber', 'teal'), shift=(640, -985), edge=.45)
room('alley', 'haus', U((0, 12.4, 13, 18.4), (7, 7, 22, 13), (17, 1, 30, 7.2), (13, 12.4, 25, 20.4)), [('L0', 15.8), ('R7', 13.6), ('R1', 26.4)], (22.6, 18.4), (15.4, 14.6), (11.0, 16.4),
	[(3.4, 16.0), (26.4, 4.2), (9.8, 10.2), (19.4, 9.0), (16.4, 18.0), (7.6, 15.2)], '4a7ae0 ffa040 ffb868 5a7cff 5ab0ff',
	[('cart', 9.4, 8.0, 0), ('stall', 18.0, 3.8, 90, dict(col='rot')), ('cart', 4.6, 17.5, 0), ('cart', 19.6, 12.6, 24), ('crates', 28.9, 6.2, 0), ('kegs', 23.8, 13.4, 0), ('gargoyle', 29.2, 1.8, 0), ('lamppost', 7.7, 11.6, 0), ('lamppost', 14.0, 19.7, 0), ('lamppost', 22.8, 6.5, 0)], edge=.45)
room('market', 'haus', U((0, 0, 19, 17), (4.6, 17, 14.4, 20.6)), [('L0', 9.6), ('R0', 6.0), ('R0', 14.0)], (9.6, 18.8), (13.6, 14.2), (4.4, 13.4),
	[(3.0, 14.6), (16.4, 3.6), (3.6, 4.0), (16.4, 11.6), (10.0, 4.6), (7.6, 11.8)], '5a6ad8 ff9a3c ffc060 ff7a4a ffb040',
	[('well', 9.4, 8.8, 0), ('stall', 14.6, 8.2, 0, dict(col='violett')), ('stall', 1.0, 5.2, 90, dict(col='gelb')), ('stall', 1.0, 14.2, 90, dict(col='rot')), ('stall', 10.0, 1.0, 0, dict(col='rot')), ('stall', 17.6, 1.0, 0, dict(col='gelb')),
	 ('cart', 17.9, 14.4, 82), ('lamppost', .6, .6, 0), ('lamppost', 18.4, 8.6, 0), ('lamppost', 5.2, 20.0, 0)], edge=.45)
room('churchyard', 'kirche', U((0, 6, 14, 21), (10, 0, 22, 10), (14, 10, 18, 14)), [('L0', 13.8), ('R6', 5.0), ('R0', 15.8)], (11.6, 19.2), (10.6, 11.0), (9.4, 14.6),
	[(3.0, 18.0), (19.4, 3.6), (3.4, 9.4), (18.2, 7.4), (12.6, 4.6), (7.2, 12.4)], '2ab8a0 3cffb0 ffb060 5a7cff 40e0c0',
	[('graves', 1.0, 18.4, 90), ('graves', 5.0, 20.4, 0), ('graves', 8.4, 6.9, 0), ('graves', 15.4, 7.2, 8), ('tomb', 6.6, 16.4, 0), ('tree', 13.0, 20.0, 0), ('tree', 21.2, 8.8, 0), ('angel', 10.95, 2.6, 90), ('coffin', 20.4, 1.3, 0), ('broken_tomb', 16.2, 13.0, 0)], power=dict(mond=.62), edge=.45)
room('fountain', 'kirche', U((0, 0, 15, 19), (15, 0, 19, 15)), [('L0', 5.8), ('L0', 13.6), ('R0', 11.4)], (12.0, 17.2), (13.6, 13.2), (4.2, 15.4),
	[(3.4, 17.2), (16.0, 4.0), (4.0, 3.6), (16.4, 11.6), (8.6, 4.2), (4.4, 9.8)], '3a8ae0 40e8ff ff6a9a ff5a90 40d0ff',
	[('fountain', 9.4, 9.4, 0), ('statue', .95, 9.7, 90, dict(who='mourner')), ('statue', 6.6, .95, 0, dict(who='bearer')), ('statue', 17.2, .95, 0, dict(who='kneeler')), ('lamppost', 13.6, 6.0, 0), ('lamppost', 5.8, 13.0, 0), ('lamppost', .7, .7, 0), ('lamppost', 14.4, 18.4, 0),
	 ('broken_tomb', 6.6, 18.1, 0), ('gargoyle', 18.2, 13.6, 90)], glass=('violet', 'teal'), edge=.45)
room('gallows', 'haus', U((4, 0, 18, 16), (0, 8, 10, 20)), [('L0', 13.8), ('R0', 7.4), ('R0', 14.6)], (6.8, 18.2), (8.0, 12.8), (12.4, 13.2),
	[(2.4, 10.8), (15.8, 3.6), (6.6, 4.0), (15.4, 11.4), (11.0, 4.6), (10.6, 14.4)], '7a5ae0 b070ff ffa050 9a5cff c060ff',
	[('gallows', 11.4, 8.8, 0), ('tree', 4.9, 5.6, 0), ('tree', 17.2, 8.4, 0), ('cart', 17.1, 13.4, 90), ('coffin', 11.0, 1.3, 0), ('graves', 1.0, 17.6, 90), ('lamppost', 13.4, 15.4, 0), ('lamppost', 4.7, .7, 0), ('lamppost', 9.3, 19.3, 0)], edge=.45)
room('brewery', 'haus', U((4, 0, 20, 10.4), (0, 9, 10, 21), (10, 10.4, 16, 19)), [('L0', 15.4), ('R0', 8.4), ('R0', 16.4)], (13.4, 16.6), (9.6, 7.4), (5.4, 17.4),
	[(2.8, 18.6), (17.4, 4.0), (6.8, 4.4), (17.4, 8.0), (12.0, 4.4), (7.6, 13.0)], 'd07a3a ff9a34 ffb050 ffa040 ff9030',
	[('kettle', 13.2, 8.4, 0), ('kettle', 1.7, 11.0, 0), ('cask', 11.4, .95, 0), ('cask', 13.4, .95, 0), ('cask', 5.0, 2.6, 90), ('cask', 5.0, 5.0, 90), ('kegs', 18.9, 9.5, 0), ('kegs', 14.9, 18.1, 0), ('cart', 5.4, 20.1, 0), ('lamppost', 9.3, 20.3, 0), ('lamppost', 19.4, 5.8, 0)], edge=.45)
room('timber', 'haus', U((0, 0, 25, 10), (0, 10, 12, 19.6)), [('L0', 13.0), ('R0', 8.0), ('R0', 20.0)], (6.4, 17.8), (10.6, 6.6), (4.6, 10.6),
	[(3.0, 15.8), (22.4, 3.6), (4.0, 4.0), (22.0, 7.0), (14.0, 4.4), (8.0, 11.4)], '7a8ad0 ff9c40 ffb458 ffa850 ffa040',
	[('saw', 17.0, 6.4, 20), ('logs', 12.4, 1.0, 0), ('logs', 15.4, 1.0, 0), ('logs', 1.0, 3.4, 90), ('logs', 1.0, 6.4, 90), ('logs', 8.6, 14.6, 90), ('logs', 2.0, 18.7, 0), ('tree', 24.1, 1.1, 0), ('cart', 23.0, 9.1, 0), ('lamppost', 3.8, .7, 0), ('lamppost', 11.3, 18.9, 0), ('lamppost', 14.4, 9.3, 0)], edge=.45)
room('bridge', 'kirche', U((0, 8, 10, 22), (10, 9.6, 16, 17), (16, 0, 26, 17)), [('L0', 17.8), ('R8', 4.6), ('R0', 21.6)], (23.4, 14.2), (13.0, 14.8), (6.4, 18.0),
	[(3.4, 20.2), (23.4, 3.6), (3.0, 10.8), (19.6, 5.4), (12.8, 12.2), (7.6, 13.0)], '3a5ae0 ffc040 5a8aff 4a70ff ffc850',
	[('statue', 10.9, 10.55, 0, dict(who='bearer')), ('statue', 15.1, 10.55, 0, dict(who='mourner')), ('statue', 10.9, 16.1, 0, dict(who='mourner')), ('statue', 15.1, 16.1, 0, dict(who='bearer')), ('carriage', 21.0, 8.8, 14), ('fountain', 4.6, 14.4, 0), ('tomb', 17.9, 16.1, 0), ('candles', 16.9, .9, 0), ('gargoyle', 25.2, 1.0, 0),
	 ('lamppost', 25.3, 9.4, 0, dict(group='A')), ('lamppost', 9.0, 8.8, 0, dict(group='A'))], glass=('blue', 'amber'), edge=.45)
room('stage', 'haus', U((0, 4, 16, 18), (8, 0, 20.4, 10), (4, 17.9, 13, 21)), [('L0', 11.4), ('R4', 4.0), ('R0', 14.0)], (8.0, 19.4), (12.6, 14.4), (5.0, 14.6),
	[(2.8, 15.6), (17.6, 4.0), (3.4, 7.2), (14.2, 11.6), (11.2, 4.4), (6.4, 10.6)], 'b04ac8 ff50a8 ffc050 ff5ac0 ff60c0',
	[('booth', 10.2, .9, 0), ('booth', .9, 7.4, 90), ('stall', 18.0, 1.0, 0, dict(col='violett')), ('stall', 1.0, 15.0, 90, dict(col='gelb')), ('stall', 13.6, 8.2, 0, dict(col='rot')), ('crates', 9.0, 11.6, 20), ('cart', 14.6, 17.1, 0), ('lamppost', 19.7, 9.3, 0), ('lamppost', .7, 17.3, 0), ('lamppost', 12.3, 20.3, 0)], edge=.45)
room('graveyard', 'kirche', U((0, 0, 20, 16), (3, 16, 13, 19.8)), [('L0', 8.0), ('R0', 6.0), ('R0', 15.4)], (8.0, 18.2), (15.6, 13.0), (9.6, 8.4),
	[(9.6, 5.2), (17.2, 4.0), (3.4, 4.0), (16.0, 9.6), (3.4, 13.0), (12.8, 4.0)], '3ab860 5aff70 ffb060 40d0a0 70ff80',
	[('angel', 10.6, .95, 0), ('graves', 1.0, 3.6, 90), ('graves', 1.0, 12.4, 90), ('graves', 17.6, 15.3, 0), ('graves', 15.0, 6.6, -10, dict(n=2)), ('graves', 5.4, 13.6, 0, dict(n=2)), ('tomb', 19.0, 9.0, 90), ('coffin', 11.4, 18.8, 0), ('tree', 19.2, 1.0, 0), ('tree', 3.8, 18.8, 0), ('candles', .9, .9, 0)],
	centre=('siegel', 10.0, 9.0, 2.6), power=dict(mond=.62), edge=.4)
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
room('ossuary', 'gruft', U((6, 6, 18, 18), (18, 0, 26, 10.4), (0, 17.4, 9.6, 26), (9.6, 18, 20, 25), (18, 10.4, 25, 17)), [('L0', 22.0), ('R6', 10.6), ('R0', 22.0)], (16.6, 22.8), (11.2, 11.2), (9.0, 15.0),
	[(3.2, 23.4), (23.6, 5.2), (9.0, 8.8), (22.8, 14.0), (13.4, 14.2), (20.4, 3.4)], '5a5ac8 ff9a3c ffc070 7a5cff ff8a40',
	[('altar', 15.6, 12.2, 0), ('bonewall', 14.6, 6.7, 0), ('bonewall', 6.7, 9.6, 90), ('bonewall', 6.7, 12.4, 90), ('bonewall', 18.7, 3.6, 90), ('bonewall', 12.6, 24.3, 0), ('bishop', 24.6, 1.0, 0), ('bishop', 1.0, 24.6, 90), ('pillar', 11.0, 19.6, 0), ('pillar', 19.6, 9.0, 0), ('bonepile', 24.0, 16.0, 0, dict(n=36)), ('candles', 8.6, 25.0, 0), ('candles', 25.0, 9.4, 0)], edge=.45)
room('candles', 'gruft', U((0, 3, 10, 25), (9, 0, 19, 9), (10, 9, 18, 18)), [('L0', 9.0), ('L0', 20.6), ('R0', 14.6)], (5.0, 23.0), (5.0, 14.4), (6.6, 19.4),
	[(4.2, 17.6), (16.6, 4.8), (4.4, 6.6), (15.6, 14.6), (5.0, 11.4), (12.4, 12.0)], '6a4ac0 ffb04a ff8a40 8a5cff ffb050',
	[('pillar', .95, 5.4, 0), ('pillar', .95, 12.6, 0), ('pillar', .95, 16.8, 0), ('pillar', 6.4, 3.95, 0), ('pillar', 8.0, 9.4, 0), ('pillar', 8.0, 16.6, 0), ('altar', 14.4, 8.8, 0), ('altar', 14.0, 17.1, 0), ('bishop', 11.0, .95, 0), ('candles', .9, 3.9, 0), ('candles', .9, 14.7, 0), ('candles', 9.2, 24.2, 0), ('candles', .9, 24.2, 0), ('candles', 18.1, .9, 0), ('candles', 18.2, 8.1, 0), ('candles', 17.2, 11.6, 0), ('candles', 10.9, 16.6, 0)], edge=.4)
room('cistern', 'gruft', U((0, 0, 19, 20), (19, 7, 24.6, 15)), [('L0', 10.5), ('R0', 5.6), ('R0', 14.6)], (15.6, 17.8), (9.8, 13.8), (3.6, 16.0),
	[(6.0, 17.0), (16.6, 4.2), (3.8, 3.8), (21.8, 11.2), (10.4, 3.8), (6.0, 12.0)], '2a8ac0 4fd9c4 ffb060 40c0e0 40e0d0',
	[('sluice', 9.6, 9.4, 0), ('waterwheel', 10.1, .95, 0), ('pillar', 5.2, 7.4, 0), ('pillar', 14.4, 12.6, 0), ('bonewall', .7, 6.4, 90), ('bonewall', .7, 14.6, 90), ('coffin', 17.8, 1.3, 0), ('urns', 1.0, 1.0, 0), ('candles', 18.2, 19.1, 0, dict(group='B')), ('candles', .9, 19.1, 0, dict(group='B')), ('candles', 23.8, 14.1, 0), ('candles', 23.8, 7.9, 0)], edge=.45, shift=(437, -971))
room('canons', 'gruft', U((5, 5, 17, 14), (17, 0, 26, 10), (0, 14, 9, 25), (9, 14, 20, 24), (17, 10, 22, 15)), [('L0', 19.4), ('R5', 10.0), ('R0', 21.6)], (16.6, 21.8), (10.4, 10.0), (7.4, 12.6),
	[(3.4, 22.6), (23.6, 3.8), (8.0, 8.0), (23.2, 7.6), (13.4, 11.4), (13.4, 19.4)], '6050c8 ff9a3c ff6a5a 8050e0 ff7a50',
	[('bishop', 14.4, 5.95, 0), ('bishop', 5.95, 9.4, 90), ('bishop', .95, 15.6, 90), ('bishop', .95, 23.4, 90), ('bishop', 17.95, 2.8, 90), ('bishop', 12.6, 15.6, 20), ('altar', 19.0, 10.6, 90), ('altar', 24.8, 9.2, 0), ('candles', 10.2, 23.2, 0), ('candles', 21.2, 14.2, 0), ('candles', 5.9, 6.0, 0), ('candles', 19.2, 16.0, 0)], glass=('violet',), edge=.4)
room('mill', 'gruft', U((0, 6, 17, 19), (17, 0, 26.4, 10), (17, 10, 24, 18), (3, 19, 11, 25.4)), [('L0', 13.4), ('R6', 5.0), ('R0', 22.0)], (7.0, 23.6), (12.0, 16.4), (5.8, 17.4),
	[(2.8, 16.4), (23.6, 5.0), (3.4, 9.0), (21.8, 15.6), (12.4, 9.6), (19.8, 4.6)], '4a9a50 9fd06a ffb060 60b070 a0e060',
	[('mill', 8.4, 12.0, 0), ('waterwheel', 11.8, 6.95, 0), ('bonewall', 17.7, 3.2, 90), ('bonewall', 19.0, 12.4, 0), ('bonepile', 15.9, 18.0, 0, dict(n=36)), ('bonepile', 1.0, 18.0, 0, dict(n=36)), ('kegs', 4.0, 24.7, 0), ('crates', 25.4, 1.1, 0), ('bonepile', 15.4, 7.0, 0), ('candles', 25.5, 9.2, 0, dict(group='B')), ('candles', 10.2, 24.6, 0), ('candles', 23.2, 17.2, 0)], edge=.45)
room('cellar', 'gruft', U((5, 5, 15, 16), (15, 0, 25, 10), (0, 15, 10, 26), (10, 14, 20, 24), (15, 10, 20, 14)), [('L0', 20.6), ('R5', 9.0), ('R0', 20.4)], (17.6, 22.2), (9.4, 11.4), (7.4, 13.4),
	[(3.4, 23.6), (22.4, 3.8), (7.4, 7.6), (22.6, 8.0), (14.4, 18.8), (17.6, 5.0)], '8a4ab0 ff8a4a ffc060 a050d0 ff9050',
	[('cask', 6.0, 8.6, 90), ('cask', 6.0, 11.0, 90), ('cask', 12.6, 6.0, 0), ('cask', 16.4, 1.0, 0), ('cask', 23.8, 1.0, 0), ('cask', 1.0, 24.6, 90), ('cask', 1.0, 17.0, 90), ('cask', 14.2, 12.6, 0), ('table', 6.6, 20.6, 90), ('candles', 14.4, 5.7, 0), ('candles', 24.4, 8.8, 0), ('candles', 19.2, 23.2, 0), ('kegs', 9.0, 25.0, 0)], edge=.45)
room('roots', 'gruft', U((4, 4, 16, 14), (15, 0, 24.6, 9), (16, 9, 25, 17), (0, 12, 9, 23), (9, 14, 16, 23)), [('L0', 17.0), ('R4', 8.6), ('R0', 18.8)], (13.0, 21.0), (9.4, 10.4), (7.0, 14.0),
	[(3.4, 20.6), (21.8, 4.0), (7.0, 7.0), (22.6, 14.2), (12.4, 8.0), (17.0, 5.0)], '2a9a80 4fd9a4 b0ff70 40c090 50ffb0',
	[('roots', 5.0, 9.6, 0), ('roots', 12.8, 5.0, 40), ('roots', 23.4, 1.1, 0), ('roots', 1.1, 13.4, 0), ('roots', 12.0, 15.6, 0), ('roots', 19.4, 10.6, 80), ('broken_tomb', 22.6, 16.1, 0), ('coffin', 4.8, 22.2, 0), ('tree', 15.0, 22.0, 0), ('tree', 15.9, 1.0, 0), ('bonepile', 24.1, 9.9, 0)], edge=.4)
room('belfry', 'gruft', U((0, 14, 11, 23), (11, 7, 22, 19), (22, 0, 31, 10), (11, 19, 20, 25), (22, 10, 28, 16)), [('L0', 19.4), ('R7', 17.4), ('R0', 27.0)], (17.4, 22.8), (14.6, 16.0), (18.4, 15.6),
	[(3.4, 20.8), (28.2, 5.4), (14.2, 10.0), (25.2, 13.6), (19.8, 11.2), (6.6, 16.8)], '6a6ac8 ffb04a ff9040 7a60ff ffc050',
	[('hangbell', 16.6, 12.6, 0), ('bell', 24.6, 7.2, 0), ('bell', 12.1, 12.4, 30, dict(k=1.2)), ('bell', 1.2, 15.2, 30), ('bell', 30.0, 1.1, 0, dict(k=1.0)), ('bell', 12.2, 23.9, 100, dict(k=1.2)), ('hangbell', 6.0, 22.2, 0), ('hangbell', 22.8, 2.6, 90), ('candles', 21.1, 18.2, 0), ('candles', 30.1, 9.1, 0), ('candles', 27.2, 15.2, 0), ('candles', 11.9, 7.9, 0)], edge=.4, shift=(282, -1833))
room('archive', 'gruft', U((5, 8, 22, 17), (11, 0, 26, 8), (0, 16.8, 17, 25)), [('L0', 21.2), ('R8', 7.6), ('R0', 20.8)], (15.0, 22.6), (13.4, 14.6), (8.4, 14.0),
	[(3.0, 23.0), (23.4, 4.0), (7.6, 11.2), (19.4, 13.2), (14.6, 5.0), (8.0, 21.4)], '7a5ad0 c39bff ffb060 9a70ff b080ff',
	[('books', 14.8, 10.2, 0), ('books', 8.6, 18.4, 0), ('books', 13.4, .6, 0), ('books', 16.4, .6, 0), ('books', 24.4, .6, 0), ('books', 11.6, 3.0, 90), ('books', 11.6, 5.8, 90), ('books', 5.6, 12.4, 90), ('books', 5.6, 15.2, 90), ('books', .6, 18.0, 90), ('bookpile', 21.0, 16.2, 20), ('bookpile', 25.0, 5.4, 60), ('table', 24.0, 7.3, 0), ('candles', 21.2, 9.2, 0), ('candles', 16.1, 24.2, 0), ('candles', 1.0, 24.1, 0)], walls=['pfeiler', 'nische', 'grab'], edge=.4)
room('chasm', 'gruft', U((0, 0, 22, 19), (22, 8, 26, 16), cut=[(8.5, 6.5, 14.5, 11)]), [('L0', 9.6), ('R0', 6.0), ('R0', 16.0)], (12.6, 17.2), (11.6, 13.8), (5.6, 14.6),
	[(3.0, 16.6), (19.6, 4.0), (3.6, 3.6), (23.4, 12.0), (11.0, 3.6), (17.6, 15.0)], '3a6ae0 5fb4ff ff9a50 4a80ff 60b8ff',
	[('statue', .95, .95, 45, dict(who='mourner')), ('statue', 20.9, .95, 0, dict(who='bearer')), ('pillar', 11.0, .9, 0), ('pillar', .9, 5.0, 0), ('bonewall', .7, 14.4, 90), ('bonewall', 18.0, 9.2, 90), ('broken_tomb', 18.4, 18.2, 0), ('coffin', 6.4, 18.2, 0), ('candles', 25.2, 8.9, 0), ('candles', 25.2, 15.1, 0), ('candles', 21.1, 18.1, 0), ('candles', .9, 18.1, 0)], edge=.4, shift=(861, -1423))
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
room('lock', 'klinker', U((5, 5, 21, 20), (21, 0, 31, 10), (21, 14.8, 29, 23), (0, 20, 10, 30), (10, 20, 21, 28)), [('L0', 25.4), ('R5', 11.4), ('R0', 26.4)], (17.4, 26.0), (12.8, 8.4), (8.6, 16.8),
	[(4.6, 26.6), (27.4, 5.4), (16.4, 8.6), (25.4, 19.0), (13.6, 17.4), (17.4, 22.0)], '2a8a80 8dffb4 ffb850 50d0b0 70ffc0',
	[('pier', 8.6, 8.8, 0), ('pier', 19.0, 17.2, 0), ('pipes', 17.4, 5.75, 0), ('pipes', 21.75, 2.4, 90), ('pipes', .75, 22.0, 90), ('pipes', .75, 28.4, 90), ('boat', 14.6, 27.3, 0), ('crates', 28.0, 22.1, 0), ('cups', 29.9, 1.0, 40), ('cups', 8.8, 29.2, 0)],
	channel=dict(b=12.4, w=2.0, a=(5, 21), bridges=[7.4, 13.0, 18.4]), sluice=(8.5, 10.8), shift=(650, -291), edge=.45)
room('ferry', 'klinker', U((0, 0, 21, 14), (.03, 14, 10, 25), (10, 14, 21, 24), (21, 9, 29, 18)), [('L.03', 20.0), ('R0', 6.0), ('R0', 15.4)], (17.6, 21.8), (10.6, 10.6), (13.0, 3.2),
	[(4.0, 22.4), (25.4, 12.0), (3.0, 3.2), (25.0, 15.8), (9.6, 3.4), (13.6, 17.4)], '2a80a0 7ff0d0 ffb450 50b0e0 60e8ff',
	[('boat', 6.0, 13.0, 10), ('boat', 17.8, 15.4, 10), ('boat', 4.6, 24.3, 0), ('boat', 26.8, 17.3, 0), ('hooks', 10.6, .65, 0), ('hooks', .65, 11.4, 90), ('pier', 19.9, 1.0, 0), ('pier', 1.0, 1.0, 0), ('kegs', 19.9, 23.2, 0), ('crates', 27.9, 10.0, 0)],
	channel=dict(b=6.6, w=2.0, a=(0, 21), bridges=[4.4, 10.4, 17.0]), sluice=(7.3, 5.0), edge=.45)
room('pipes', 'klinker', U((6, 6, 20, 24), (20, 0, 31, 10), (20, 14, 29, 22), (0, 23.8, 10, 33), (10, 24, 20, 31)), [('L0', 28.4), ('R6', 11.6), ('R0', 25.6)], (16.8, 28.6), (12.0, 16.4), (8.6, 20.6),
	[(4.6, 30.4), (27.4, 4.6), (15.2, 8.8), (25.4, 18.4), (13.4, 20.4), (11.6, 26.4)], '3a8a50 9cf08a ffb050 70d080 a0ff80',
	[('pipes', 16.8, 16.8, 30), ('pipes', 16.6, 6.75, 0), ('pipes', 6.75, 8.6, 90), ('pipes', 6.75, 17.0, 90), ('pipes', 20.75, 2.4, 90), ('pipes', .75, 25.2, 90), ('pipes', .75, 31.6, 90), ('waterwheel', 7.9, 6.7, 0), ('pier', 10.4, 22.6, 0), ('kegs', 29.9, 9.2, 0), ('crates', 19.0, 30.1, 0)],
	channel=dict(b=12.0, w=2.0, a=(6, 20), bridges=[8.4, 13.0, 17.6]), sluice=(10.7, 10.3), edge=.45)
room('china', 'klinker', U((6, 6, 23, 19), (23, 0, 33, 10.4), (23, 14, 31, 21), (0, 18.8, 10, 28), (10, 19, 22, 27)), [('L0', 23.4), ('R6', 12.4), ('R0', 28.4)], (18.4, 24.6), (15.6, 9.4), (9.2, 16.2),
	[(4.2, 25.2), (29.4, 5.0), (19.8, 9.0), (27.2, 17.6), (14.6, 16.4), (12.6, 22.6)], '3a90b0 a8ffd8 ff9a70 60c8d0 b0ffe0',
	[('table', 19.0, 17.0, 0), ('table', 7.0, 27.2, 0), ('pier', 9.0, 21.0, 0), ('pier', 26.0, 8.6, 0), ('cups', 16.6, 6.8, 0), ('cups', 20.0, 6.8, 40), ('cups', 6.9, 9.0, 80), ('cups', 24.0, 1.8, 90), ('cups', 32.0, 1.0, 40), ('cups', 1.0, 26.8, 90), ('cups', 20.9, 26.1, 0), ('cups', 29.9, 20.1, 0), ('cups', 1.0, 19.9, 40)],
	channel=dict(b=12.4, w=2.0, a=(6, 23), bridges=[8.4, 14.4, 20.4]), sluice=(10.4, 10.7), edge=.5)
room('hookyard', 'klinker', U((0, 3, 21, 22), (21, 0, 31, 10.6), (7, 21.9, 18, 29)), [('L0', 18.6), ('R3', 7.6), ('R0', 27.0)], (12.6, 27.0), (18.4, 18.8), (10.6, 17.4),
	[(10.4, 7.6), (28.0, 5.0), (3.8, 7.2), (17.0, 8.6), (4.4, 17.4), (16.0, 16.6)], '6a8a40 e0d060 ff9a40 a0c060 f0e060',
	[('hooks', 13.4, 3.65, 0), ('hooks', .65, 9.0, 90), ('hooks', 17.35, 25.4, 90), ('pier', 7.0, 9.8, 0), ('pier', 13.6, 17.0, 0), ('boat', 4.0, 21.3, 0), ('boat', 28.6, 9.9, 0), ('kegs', 1.0, 4.0, 40), ('crates', 20.0, 21.1, 0), ('kegs', 8.0, 28.1, 0)],
	channel=dict(b=13.0, w=2.2, a=(0, 21), bridges=[3.0, 8.0, 13.0, 18.0]), sluice=(5.5, 11.2), edge=.45)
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
