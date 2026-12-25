"""Baupläne aller Räume. Ein Raum = Grundriss, Tore, Marker, Requisiten und Farben.

a läuft nach rechts unten, b nach links unten, Einheit = 100 Weltpixel. Hinten (kleines a und b) stehen die Wände.
Grundriss: nur hinten und vorne in der Mitte Stufen aussparen, sonst verdecken Wände den Boden.
Requisiten: (Name aus props.py, a, b, Drehung, Werte). Drehung 0 schaut von der rechten, 90 von der linken Wand in den Raum.
"""

import colorsys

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


def room(key, style, floor, doors, start, lamp, station, spawns, hue, items, **more):
	names = ('mond', 'A', 'B', 'fenster', 'tor')
	r = dict(floor=floor, doors=doors, start=start, lamp=lamp, station=station, spawns=spawns, hue=dict(zip(names, hue.split())), items=items)
	s = STYLE[style]
	r['power'] = s['power'] | more.pop('power', {})
	# Das Torlicht setzt sich vom Hauptlicht ab, sonst wird der Raum einfarbig.
	h = lambda c: colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)))
	gap = lambda x, y: abs((h(x)[0] - h(y)[0] + .5) % 1 - .5)
	if gap(r['hue']['tor'], r['hue']['A']) < .09:
		c = h(r['hue']['mond'])
		cool = colorsys.hsv_to_rgb(c[0], .62, 1)
		r['hue']['tor'] = 'a45cff' if gap(r['hue']['mond'], r['hue']['A']) < .12 else ''.join(f'{round(x * 255):02x}' for x in cool)
	# Ohne eigenen Versatz liegt die Raummitte bei (720, 500), dort suchen Spiel und Tests nach freiem Boden.
	x, y = [(a - b) * 70.711 for a, b in floor], [(a + b) * 70.711 for a, b in floor]
	more.setdefault('shift', (round(720 - (min(x) + max(x)) / 2), round(500 - (min(y) + max(y)) / 2)))
	ROOMS[f"{s['region']}/{key}"] = r | more | {'_style': s, 'region': s['region'], 'key': f"{s['region']}/{key}"}


def items(r):
	for t in r['items']:
		name, a, b, yaw, *kw = t
		yield name, a, b, yaw, kw[0] if kw else {}


# ---------------------------------------------------------------- Altstadt
room('court', 'kirche', L(14, 11.5, 11.2, 7.6), [('L', 4), ('R', 3.6), ('R', 10.4)], (8.6, 10.2), (7, 7.9), (5, 9.9),
	[(2.2, 6.2), (12.3, 2.6), (7.0, 2.4), (12.4, 6.6)], '38c884 34f0b4 ff8a34 8a5cff a45cff',
	[('shrine', 4.6, 7.6, 0), ('tomb', 1.4, 9.0, 90), ('broken_tomb', 11.6, 4.9, 12), ('statue', 7.0, .85, 0, dict(who='mourner')), ('statue', 9.9, 9.6, 30, dict(who='kneeler')),
	 ('candles', .8, 1.0, 40), ('candles', 13.2, .9, 0), ('urns', .85, 6.7, 90), ('bell', 1.2, 10.7, 60, dict(k=.9))],
	centre=('uhr', 7.0, 4.9, 1.9), glass=('violet', 'amber', 'teal'), shift=(712, -250))
room('alley', 'haus', L(15.5, 9.6, 12.4, 6.6, 3.2, 2.2), [('L', 5.5), ('R', 6.2), ('R', 12.6)], (10.8, 8.4), (8.2, 6.1), (6.6, 8.4),
	[(2.0, 4.1), (13.6, 2.4), (9.4, 1.9), (14.2, 5.2)], '4a7ae0 ffa040 ffb868 5a7cff 5ab0ff',
	[('lamppost', 4.4, 5.2, 0), ('crates', 4.4, .95, 0), ('cart', 10.4, 3.9, 24), ('kegs', 9.4, .85, 0), ('kegs', 1.0, 7.6, 90), ('lamppost', 11.2, 7.4, 0), ('crates', 3.6, 8.4, 60), ('gargoyle', 14.8, 1.0, 0)])
room('market', 'haus', L(15, 12.5, 11.6, 9), [('L', 6.2), ('R', 4.0), ('R', 11.0)], (9.6, 11.3), (7.4, 9.2), (4.8, 11.2),
	[(2.2, 8.6), (13.2, 3.0), (7.6, 2.0), (13.0, 7.6)], '5a6ad8 ff9a3c ffc060 ff7a4a ffb040',
	[('stall', 7.4, 4.3, 0, dict(col='rot')), ('stall', 3.4, 6.2, 90, dict(col='gelb')), ('stall', 11.2, 5.6, 0, dict(col='violett')), ('well', 7.3, 6.8, 0), ('lamppost', 1.0, 4.2, 0), ('crates', 1.0, 10.6, 90),
	 ('cart', 13.4, .95, 0), ('kegs', 7.4, .85, 0), ('lamppost', 11.0, 8.3, 0), ('crates', 3.2, 9.8, 20)])
room('churchyard', 'kirche', L(14.5, 12, 11, 8.4, 2.6, 2.4), [('L', 5.4), ('R', 5.4), ('R', 11.4)], (9.2, 10.8), (6.8, 8.0), (4.2, 10.4),
	[(1.9, 8.0), (12.8, 2.8), (8.4, 2.2), (12.8, 6.8)], '2ab8a0 3cffb0 ffb060 5a7cff 40e0c0',
	[('graves', 6.8, 4.4, 0), ('graves', 6.8, 6.0, 0), ('graves', 10.9, 5.2, 8), ('tree', 4.2, 3.6, 0), ('angel', 8.4, .85, 0), ('tomb', 3.6, 6.9, 90), ('statue', 1.2, 10.8, 60, dict(who='bearer')),
	 ('candles', 3.4, .8, 0, dict(group='B')), ('coffin', 9.6, 7.5, 24), ('urns', 13.8, .8, 0), ('candles', .8, 3.2, 90)], power=dict(mond=.62))
room('fountain', 'kirche', L(14, 13, 10.8, 9.6), [('L', 3.4), ('L', 9.4), ('R', 7.0)], (9.0, 11.6), (7.0, 9.4), (4.4, 11.4),
	[(2.4, 6.4), (11.6, 2.4), (3.6, 1.8), (12.4, 7.4)], '3a8ae0 40e8ff ff6a9a ff5a90 40d0ff',
	[('fountain', 6.8, 6.0, 0), ('statue', .85, 6.4, 90, dict(who='mourner')), ('statue', 10.4, .85, 0, dict(who='bearer')), ('lamppost', 10.6, 4.2, 0), ('lamppost', 3.2, 8.2, 0), ('candles', .8, .9, 40),
	 ('urns', 13.2, .9, 0), ('broken_tomb', 1.4, 11.8, 100), ('gargoyle', 13.3, 4.8, 90), ('candles', 9.9, 8.8, 0)], glass=('violet', 'teal'))
room('gallows', 'haus', L(14, 11.8, 10.6, 8.2, 2.4, 2.4), [('L', 5.6), ('R', 5.0), ('R', 11.0)], (9.0, 10.6), (6.8, 8.5), (4.4, 10.4),
	[(2.0, 8.4), (12.6, 3.2), (8.0, 2.0), (12.4, 6.8)], '7a5ae0 b070ff ffa050 9a5cff c060ff',
	[('gallows', 7.6, 5.0, 0), ('crates', 3.4, .9, 0), ('tree', 3.8, 7.0, 0), ('cart', 11.2, 5.5, 60), ('coffin', 8.0, .8, 0), ('graves', .5, 9.9, 90), ('lamppost', 10.0, 7.6, 0), ('kegs', .95, 3.4, 90), ('coffin', 4.6, 4.4, 80)])
room('brewery', 'haus', L(14.5, 11.6, 11.2, 7.8), [('L', 5.0), ('R', 3.6), ('R', 11.2)], (9.2, 10.2), (6.8, 8.2), (4.6, 10.2),
	[(2.0, 7.6), (12.8, 2.8), (7.2, 2.4), (12.8, 6.4)], 'd07a3a ff9a34 ffb050 ffa040 ff9030',
	[('kettle', 7.4, 5.0, 0), ('cask', 6.2, .9, 0), ('cask', 8.0, .9, 0), ('kegs', 11.2, 5.0, 30), ('cask', 1.0, 2.0, 90), ('kegs', 3.6, 7.0, 90), ('crates', 1.0, 10.2, 90), ('lamppost', 10.4, 8.0, 0), ('kegs', 13.6, .9, 0)])
room('timber', 'haus', L(15, 12, 11.6, 8.6, 3, 2), [('L', 5.2), ('R', 5.8), ('R', 12.0)], (9.6, 10.8), (7.4, 8.8), (4.8, 10.6),
	[(2.0, 8.2), (13.4, 3.0), (8.8, 2.2), (13.4, 7.0)], '7a8ad0 ff9c40 ffb458 ffa850 ffa040',
	[('saw', 7.6, 5.2, 20), ('logs', 4.6, 6.8, 90), ('logs', 11.2, 5.4, 0), ('logs', 9.2, .95, 0), ('tree', 14.2, 1.0, 0), ('crates', 4.0, .9, 0), ('cart', 1.0, 10.2, 90), ('lamppost', 10.6, 8.2, 0), ('lamppost', 4.4, 3.8, 0)])
room('bridge', 'kirche', L(17, 10, 13.2, 7.0), [('L', 5.0), ('R', 5.2), ('R', 12.4)], (11.4, 8.8), (8.6, 7.6), (6.2, 8.7),
	[(2.0, 7.6), (14.8, 2.6), (8.8, 1.9), (15.2, 5.6)], '3a5ae0 ffc040 5a8aff 4a70ff ffc850',
	[('statue', 4.6, 6.7, 40, dict(who='bearer')), ('statue', 11.2, 6.2, 0, dict(who='mourner')), ('carriage', 8.6, 5.6, 14), ('lamppost', 6.8, 2.6, 0, dict(group='A')), ('lamppost', 10.6, 3.0, 0, dict(group='A')), ('gargoyle', 1.0, 1.0, 45),
	 ('gargoyle', 16.2, 1.0, 0), ('candles', .8, 9.0, 90)],
	pits=[(3.3, 1.9, 4.2, 3.5), (13.4, 4.0, 14.3, 5.2)], glass=('blue', 'amber'))
room('stage', 'haus', L(14.5, 12, 11, 8.6), [('L', 3.6), ('L', 9.4), ('R', 9.8)], (9.2, 10.8), (6.8, 8.8), (4.4, 10.8),
	[(2.4, 6.4), (12.4, 3.0), (5.2, 2.6), (12.6, 7.4)], 'b04ac8 ff50a8 ffc050 ff5ac0 ff60c0',
	[('booth', 6.4, 5.4, 0), ('booth', 4.4, .85, 0), ('lamppost', 1.0, 6.4, 0), ('crates', 10.6, 5.0, 20), ('stall', 13.2, .9, 0, dict(col='violett')), ('kegs', 3.4, 8.2, 90), ('lamppost', 10.0, 7.8, 0), ('crates', 1.0, .95, 45), ('cart', 1.6, 11.1, 0)])
room('graveyard', 'kirche', L(14.5, 13, 11.4, 9.8), [('L', 5.6), ('R', 3.8), ('R', 10.8)], (9.6, 11.6), (7.2, 10.2), (4.4, 11.4),
	[(2.4, 8.4), (12.6, 3.4), (7.2, 2.6), (12.6, 8.2)], '3ab860 5aff70 ffb060 40d0a0 70ff80',
	[('angel', 7.3, .9, 0), ('graves', 4.2, 4.0, 20), ('graves', 10.6, 6.6, -10), ('tree', 11.6, 4.6, 0), ('tree', 3.0, 6.9, 0), ('tomb', 1.0, 10.8, 90), ('coffin', 4.2, 8.6, 60), ('graves', 13.0, .8, 0), ('candles', .8, 3.0, 90, dict(group='B')), ('urns', .8, .9, 40)],
	centre=('siegel', 7.2, 6.4, 1.8), power=dict(mond=.62))
room('cathedral_gate', 'kirche', L(15.5, 14, 13, 11.6), [('L', 7.0), ('R', 4.4), ('R', 11.0)], (9.8, 12.6), (7.4, 11.4), (4.6, 12.4),
	[(7.6, 3.4), (3.0, 9.2), (12.2, 3.6), (12.6, 9.4)], 'c8405a ff4a5a ff9a50 b040ff ff4060',
	[('bloodwell', 1.3, 1.4, 0), ('statue', 7.7, .9, 0, dict(who='bearer', s=1.1)), ('statue', .9, 4.2, 90, dict(who='mourner')), ('statue', .9, 9.8, 90, dict(who='mourner')), ('candles', 14.6, .9, 0, dict(group='B')), ('candles', .9, 12.8, 90, dict(group='B')),
	 ('gargoyle', 14.8, 4.4, 90), ('gargoyle', 5.0, 13.2, 0), ('brazier', 14.4, 8.0, 0), ('brazier', 2.4, 12.4, 0)],
	centre=('uhr', 7.6, 7.0, 3.0), glass=('violet', 'rose'), snow=.35)
room('rest', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.4), (9.0, 5.7)], '3ac0b8 40ffd8 ffb060 4090ff 50ffe0',
	[('brazier', 5.9, 1.05, 0), ('statue', .85, 7.5, 90, dict(who='kneeler')), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('tree', 1.6, 9.2, 0), ('candles', 8.2, 6.8, 0, dict(group='B')), ('urns', 10.6, 5.6, 0)],
	centre=('siegel', 6.0, 4.6, 1.5))
room('treasure', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], 'c8983a ffc040 ff9040 ffb040 ffd060',
	[('statue', 5.9, .85, 0, dict(who='bearer')), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('mint', 1.0, 7.8, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('crates', 1.4, 9.4, 40), ('urns', 10.6, 5.4, 0)],
	centre=('siegel', 6.0, 4.6, 1.5), glass=('amber', 'violet'))
room('shop', 'haus', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], 'c88a50 ffa040 ffc070 ffa050 ffb050',
	[('carriage', 6.2, 1.0, 0), ('stall', 1.0, 8.2, 90, dict(col='gelb')), ('crates', 1.0, 2.0, 90), ('kegs', 11.0, .9, 0), ('lamppost', 8.6, 6.8, 0), ('lamppost', 3.4, 6.8, 0), ('crates', 11.1, 5.2, 0), ('rug', 6.2, 4.8, 0)])
room('event', 'kirche', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '8a5ae0 c060ff 60c0ff a050ff c070ff',
	[('statue', 5.9, .85, 0, dict(who='mourner')), ('bookpile', .9, 7.6, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('tree', 1.5, 9.2, 0), ('statue', 10.6, 5.6, 100, dict(who='kneeler')), ('candles', 8.0, 6.9, 0, dict(group='B'))],
	centre=('uhr', 6.0, 4.6, 1.7), glass=('violet', 'blue'))

# Hof der Uhr zwischen den Nächten. Uhr, Waffenständer, Glocke und Tor liegen, wo clock_tower.gd sie erwartet.
room('hof', 'kirche', L(13.6, 13.2, 10.6, 10.2), [('R', 6.3)], (4.4, 4.4), (12.4, 5.0), (7.2, 9.4),
	[(9.0, 5.0), (11.6, 3.0), (5.0, 9.8), (9.0, 8.8)], '4a80d8 40e8d0 ffa850 6a7cff ffb860',
	[('lamppost', 4.1, .8, 0), ('lamppost', 8.5, .8, 0), ('statue', .85, 3.4, 90, dict(who='bearer')), ('statue', .85, 8.6, 90, dict(who='mourner')), ('carriage', 11.4, 1.3, 0), ('fountain', 3.0, 10.4, 0), ('lamppost', 9.8, 9.6, 0),
	 ('candles', .8, .9, 40), ('tree', 12.6, 7.6, 0), ('books', 11.2, 6.2, 90), ('urns', .8, 12.3, 0), ('gargoyle', 12.9, 4.0, 90)],
	centre=('uhr', 5.87, 5.87, 2.1), shift=(0, -830), glass=('teal', 'violet', 'amber'))

# ---------------------------------------------------------------- Katakomben
room('ossuary', 'gruft', L(14, 12, 10.8, 8.4), [('L', 5.0), ('R', 3.6), ('R', 10.4)], (9.0, 10.7), (6.8, 8.6), (4.4, 10.6),
	[(2.0, 8.0), (12.4, 3.0), (7.0, 2.4), (12.4, 7.0)], '5a5ac8 ff9a3c ffc070 7a5cff ff8a40',
	[('bonewall', 5.0, 4.6, 0), ('bonewall', 9.4, 5.4, 90), ('bonewall', 4.2, 7.0, 0), ('bonepile', 7.0, .8, 0), ('bishop', 1.0, 10.4, 90), ('candles', .8, 1.0, 40), ('candles', 13.2, .9, 0), ('bonepile', .9, 7.0, 0, dict(n=20)), ('urns', 10.0, 7.7, 0)])
room('candles', 'gruft', L(14, 11.8, 11, 8.2, 2.6, 2.2), [('L', 5.4), ('R', 5.2), ('R', 11.2)], (9.2, 10.6), (6.8, 8.4), (4.4, 10.4),
	[(2.0, 8.4), (12.6, 3.0), (8.2, 2.0), (12.4, 6.8)], '6a4ac0 ffb04a ff8a40 8a5cff ffb050',
	[('pillar', 4.6, 4.2, 0), ('pillar', 10.2, 4.6, 0), ('pillar', 4.0, 7.2, 0), ('altar', 8.2, .85, 0), ('candles', 5.7, 6.6, 0), ('candles', 9.4, 6.9, 0), ('candles', 3.4, .8, 0), ('candles', 1.0, 10.4, 90), ('candles', 13.2, .9, 0), ('candles', .8, 3.2, 90)],
	pits=[(7.4, 5.2, 1.05)])
room('cistern', 'gruft', L(15, 12, 11.4, 8.6), [('L', 5.6), ('R', 4.0), ('R', 11.2)], (9.4, 10.8), (7.0, 8.9), (4.6, 10.6),
	[(2.2, 8.4), (13.2, 3.0), (7.6, 2.2), (13.0, 7.0)], '2a8ac0 4fd9c4 ffb060 40c0e0 40e0d0',
	[('pillar', 7.2, 5.4, 0), ('pillar', 4.0, 7.6, 0), ('pillar', 11.4, 3.2, 0), ('urns', .9, 1.0, 40), ('candles', 7.6, .8, 0, dict(group='B')), ('sluice', 10.8, 7.8, 0), ('candles', 1.0, 10.6, 90, dict(group='B')), ('urns', 14.1, 1.0, 0)],
	pits=[(3.6, 3.4, 5.6, 4.6), (8.8, 5.0, 10.6, 6.6)])
room('canons', 'gruft', L(14, 11.6, 10.8, 8), [('L', 5.4), ('R', 3.8), ('R', 10.4)], (9.0, 10.4), (6.8, 8.6), (4.4, 10.4),
	[(2.2, 7.8), (12.4, 3.0), (7.1, 3.2), (12.4, 6.6)], '6050c8 ff9a3c ff6a5a 8050e0 ff7a50',
	[('bishop', 7.1, 1.0, 0), ('bishop', 5.0, 5.4, 0), ('bishop', 9.4, 5.4, 0), ('bishop', 1.0, 9.4, 90), ('altar', 1.0, 2.4, 90), ('candles', 13.2, .9, 0), ('candles', 7.2, 6.4, 0), ('bonepile', 12.0, 5.0, 0)], glass=('violet',))
room('mill', 'gruft', L(14.6, 12, 11.2, 8.6), [('L', 4.0), ('R', 5.2), ('R', 11.4)], (9.4, 10.8), (7.0, 9.0), (4.6, 10.6),
	[(2.2, 7.4), (12.8, 3.2), (8.2, 2.4), (12.8, 7.2)], '4a9a50 9fd06a ffb060 60b070 a0e060',
	[('mill', 6.6, 5.8, 0), ('bonepile', 8.4, .8, 0, dict(n=36)), ('waterwheel', 2.4, .95, 0), ('kegs', 1.0, 9.4, 90), ('bonewall', 3.6, 8.4, 90), ('candles', 13.8, .8, 0, dict(group='B')), ('bonepile', 9.0, 7.6, 0), ('crates', 1.0, 6.4, 90)],
	pits=[(10.2, 4.4, 11.6, 5.8)])
room('cellar', 'gruft', L(14, 11, 10.8, 7.6), [('L', 5.0), ('R', 3.6), ('R', 10.4)], (9.0, 9.8), (6.8, 7.9), (4.4, 9.8),
	[(2.0, 7.2), (12.4, 2.8), (7.0, 2.6), (12.4, 6.4)], '8a4ab0 ff8a4a ffc060 a050d0 ff9050',
	[('cask', 6.1, .9, 0), ('cask', 7.9, .9, 0), ('cask', 5.0, 5.0, 90), ('cask', 9.4, 4.8, 0), ('kegs', 1.0, 2.0, 90), ('kegs', 1.0, 9.0, 90), ('table', 4.4, 7.0, 0), ('kegs', 13.0, .9, 0), ('candles', 10.0, 6.8, 0)])
room('roots', 'gruft', L(14, 12, 10.8, 8.6, 2.4, 2.4), [('L', 5.6), ('R', 5.2), ('R', 11.0)], (9.0, 10.8), (6.6, 8.8), (4.4, 10.6),
	[(1.9, 8.6), (12.6, 3.0), (8.2, 2.2), (12.4, 7.0)], '2a9a80 4fd9a4 b0ff70 40c090 50ffb0',
	[('roots', 4.8, 4.2, 0), ('roots', 9.6, 5.2, 40), ('roots', 3.8, 7.4, 80), ('coffin', 8.2, .8, 0), ('roots', 1.1, 10.8, 0), ('broken_tomb', 6.8, 6.5, 14), ('candles', 3.2, .8, 0, dict(group='B')), ('bonepile', 13.0, .9, 0), ('roots', .9, 3.4, 90, dict(n=6, h=1.2))],
	pits=[(11.2, 4.9, .8)])
room('belfry', 'gruft', L(14.4, 12, 11.2, 8.6), [('L', 3.6), ('L', 9.2), ('R', 9.4)], (9.4, 10.8), (7.0, 9.0), (4.8, 10.8),
	[(2.4, 6.4), (12.6, 3.0), (4.8, 2.4), (12.6, 7.2)], '6a6ac8 ffb04a ff9040 7a60ff ffc050',
	[('hangbell', 6.4, 5.4, 0), ('bell', 10.2, 5.4, 30, dict(k=1.3)), ('bell', 3.8, 7.8, 100), ('hangbell', 4.4, .85, 0), ('bell', 13.2, 1.1, 0, dict(k=1.0)), ('candles', .8, .9, 40), ('candles', .8, 6.4, 90), ('crates', 1.2, 11.1, 60), ('candles', 9.8, 7.6, 0)])
room('archive', 'gruft', L(14, 11.8, 10.8, 8.2), [('L', 5.2), ('R', 3.6), ('R', 10.4)], (9.0, 10.6), (6.8, 8.6), (4.4, 10.4),
	[(2.0, 8.0), (12.4, 3.0), (7.0, 2.2), (12.4, 6.8)], '7a5ad0 c39bff ffb060 9a70ff b080ff',
	[('books', 5.0, 4.4, 0), ('books', 9.0, 4.4, 0), ('books', 5.0, 6.8, 0), ('books', 7.0, .55, 0), ('books', .55, 2.4, 90), ('books', .55, 9.0, 90), ('bookpile', 9.8, 7.2, 20), ('bookpile', 13.0, .9, 0), ('candles', 11.6, 5.2, 0)], walls=['pfeiler', 'nische', 'grab'])
room('chasm', 'gruft', L(16, 12, 12, 9), [('L', 5.4), ('R', 4.6), ('R', 12.0)], (10.4, 10.8), (7.4, 9.6), (4.8, 10.8),
	[(2.2, 8.2), (14.2, 3.0), (8.2, 2.0), (14.0, 7.6)], '3a6ae0 5fb4ff ff9a50 4a80ff 60b8ff',
	[('pillar', 4.0, 7.6, 0), ('pillar', 11.2, 6.8, 0), ('bonewall', 8.2, .7, 0), ('bonewall', 1.0, 10.2, 90), ('candles', .8, 1.0, 40), ('candles', 15.2, .9, 0), ('statue', 14.9, 5.2, 100, dict(who='mourner'))],
	pits=[(4.2, 3.6, 7.4, 6.0), (9.4, 3.8, 11.6, 5.6)])
room('nest', 'gruft', L(14.5, 13, 11.4, 9.8), [('L', 5.6), ('R', 3.8), ('R', 10.8)], (9.6, 11.6), (7.2, 10.2), (4.4, 11.4),
	[(2.4, 8.4), (12.6, 3.4), (7.2, 3.0), (12.6, 8.2)], '4a8a40 9fd06a ffa050 70a050 a0e060',
	[('bonepile', 7.2, .8, 0, dict(n=40)), ('bonepile', 3.8, 3.8, 0), ('bonewall', 10.9, 5.4, 60), ('bonewall', 3.6, 8.2, 90), ('bonepile', 1.0, 10.6, 0, dict(n=36)), ('kegs', 13.4, .9, 0), ('bonepile', .9, 1.0, 0, dict(n=34)), ('candles', 10.6, 8.6, 0), ('nest', 7.2, 6.4, 0)])
room('foundry', 'gruft', L(13.6, 13.6, 11.4, 11.4), [('L', 7.0), ('R', 3.8), ('R', 9.8)], (9.6, 11.6), (6.5, 12.1), (3.6, 12.2),
	[(6.5, 2.4), (2.4, 9.8), (11.4, 3.6), (11.4, 8.8)], 'a04a50 ff6a1e ffb040 ff5a30 ff7a30',
	[('hangbell', 6.8, .8, 0), ('bell', 1.1, 1.2, 40, dict(k=1.3)), ('bell', 1.0, 4.0, 90, dict(k=.9)), ('bell', 12.6, 1.0, 0, dict(k=1.1)), ('brazier', 12.8, 6.4, 0), ('brazier', 1.0, 11.0, 0), ('crates', 1.0, 9.5, 90), ('candles', 12.9, 10.7, 0)],
	centre=('guss', 6.5, 6.5, 4.4), shift=(800, -299), walls=['pfeiler', 'nische', 'pfeiler', 'grab'])
room('rest', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '6a60c0 ffb868 ff8a40 9070ff ffc070',
	[('altar', 5.9, .8, 0), ('candles', .8, 7.4, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('statue', 1.2, 9.4, 90, dict(who='kneeler')), ('candles', 8.1, 6.9, 0), ('bonepile', 10.6, 5.6, 0)], centre=('siegel', 6.0, 4.6, 1.5))
room('treasure', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.2), (9.0, 5.7)], 'b0703a ffd36a ff9040 ffb050 ffd36a',
	[('bishop', 5.9, .85, 0), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('coffin', 1.1, 8.2, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('urns', 1.3, 9.6, 0), ('urns', 10.6, 5.4, 0)], centre=('siegel', 6.0, 4.6, 1.5))
room('shop', 'gruft', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], '7a50b0 ffb868 ff9050 a070ff ffb868',
	[('counter', 6.2, 1.0, 0), ('books', .6, 8.2, 90), ('urns', .9, 2.2, 90), ('kegs', 11.0, .9, 0), ('candles', 8.4, 6.8, 0), ('candles', 3.6, 6.8, 0), ('crates', 11.1, 5.2, 0), ('rug', 6.2, 4.8, 0)])
room('event', 'gruft', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.2), (9.0, 5.7)], '7050d8 c39bff ff9a50 a070ff c39bff',
	[('altar', 5.9, .8, 0), ('bonepile', .9, 7.6, 0), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('candles', 1.2, 9.4, 0), ('bishop', 10.6, 5.6, 100), ('candles', 8.0, 6.9, 0, dict(group='B'))], centre=('siegel', 6.0, 4.6, 1.5))

# ---------------------------------------------------------------- Siele
room('lock', 'klinker', L(15, 13, 12.8, 10.6), [('L', 3.0), ('R', 3.4), ('R', 11.0)], (10.6, 11.8), (7.4, 9.0), (6.6, 11.4),
	[(2.6, 8.8), (13.2, 3.6), (7.2, 1.8), (13.4, 8.6)], '2a8a80 8dffb4 ffb850 50d0b0 70ffc0',
	[('pier', 9.0, 3.2, 0), ('pier', 5.0, 8.9, 0), ('pipes', 7.2, .8, 0), ('cups', 1.1, 1.1, 40), ('pipes', 1.0, 10.6, 90), ('crates', 14.0, 1.0, 0), ('pier', 9.4, 9.9, 0)],
	channel=dict(b=6.0, w=1.7, bridges=[3.2, 12.4]), sluice=(1.2, 4.6), shift=(650, -291))
room('ferry', 'klinker', L(16, 12.4, 13.2, 10), [('L', 2.8), ('R', 4.6), ('R', 12.2)], (11.4, 11.2), (8.0, 9.2), (6.0, 11.0),
	[(2.4, 9.2), (14.2, 3.4), (8.4, 1.9), (14.4, 8.4)], '2a80a0 7ff0d0 ffb450 50b0e0 60e8ff',
	[('boat', 8.4, 3.6, 10), ('boat', 4.4, 9.4, 80), ('pipes', 8.4, .8, 0), ('crates', 1.0, 1.0, 40), ('hooks', 1.0, 10.9, 90), ('kegs', 15.0, 1.0, 0), ('crates', 10.2, 9.0, 20)],
	channel=dict(b=6.3, w=1.8, bridges=[3.4, 12.0]), sluice=(1.2, 4.7))
room('pipes', 'klinker', L(15, 12.6, 12.2, 10.2), [('L', 3.0), ('R', 4.0), ('R', 11.2)], (10.4, 11.4), (7.2, 9.4), (5.2, 11.2),
	[(2.4, 9.2), (13.4, 3.4), (7.6, 2.2), (13.4, 8.8)], '3a8a50 9cf08a ffb050 70d080 a0ff80',
	[('pipes', 7.6, .8, 0), ('pipes', 6.0, 3.7, 0), ('pipes', 10.0, 9.1, 90), ('pier', 9.8, 3.4, 0), ('pipes', 1.0, 10.8, 90), ('pipes', 4.2, 9.4, 0), ('kegs', 14.0, 1.0, 0), ('urns', .9, .9, 40)],
	channel=dict(b=6.3, w=1.7, bridges=[3.4, 11.8]), sluice=(1.2, 4.8))
room('china', 'klinker', L(15, 12.6, 12.4, 10.2), [('L', 3.0), ('R', 3.6), ('R', 10.8)], (10.4, 11.4), (7.2, 9.4), (5.2, 11.2),
	[(2.4, 9.2), (13.2, 3.4), (7.2, 2.0), (13.4, 8.8)], '3a90b0 a8ffd8 ff9a70 60c8d0 b0ffe0',
	[('cups', 7.2, .85, 0), ('cups', 5.8, 3.6, 0), ('cups', 9.8, 3.5, 40), ('cups', 4.2, 9.4, 80), ('table', 9.8, 9.2, 90), ('cups', 1.0, 1.0, 40), ('cups', 1.0, 11.0, 90), ('crates', 14.0, 1.0, 0)],
	channel=dict(b=6.3, w=1.7, bridges=[3.4, 11.8]), sluice=(1.2, 4.8))
room('hookyard', 'klinker', L(15.5, 14, 13.2, 11.8), [('L', 3.6), ('R', 3.4), ('R', 11.2)], (11.0, 13.0), (7.4, 10.8), (5.2, 12.8),
	[(2.6, 10.6), (13.8, 4.6), (8.4, 4.6), (13.8, 9.8)], '6a8a40 e0d060 ff9a40 a0c060 f0e060',
	[('hooks', 7.4, .7, 0), ('hooks', 1.0, 11.2, 90), ('hooks', 14.6, 2.6, 90), ('kegs', 1.0, 1.0, 40), ('crates', 13.2, 1.0, 0), ('boat', 4.6, 11.0, 80)],
	channel=dict(b=7.5, w=1.8, bridges=[3.2, 12.6]), sluice=(1.2, 5.9), shift=(650, -291))
room('basin', 'klinker', L(13.6, 13.6, 11.4, 11.4), [('L', 7.0), ('R', 3.8), ('R', 9.8)], (9.6, 11.6), (6.5, 12.1), (3.6, 12.2),
	[(6.5, 2.4), (2.4, 9.8), (11.4, 3.6), (11.4, 8.8)], '2a90b0 68f0d8 ffc060 40c0d0 60ffe8',
	[('waterwheel', 6.8, .8, 0), ('cups', 1.1, 1.1, 40), ('cups', 1.0, 11.2, 90), ('cups', 12.6, 1.0, 0), ('pier', 12.8, 6.6, 0), ('urns', 12.8, 10.6, 0)],
	centre=('strudel', 6.5, 6.5, 5.0), shift=(800, -299))
room('rest', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '2a90a0 8dffc4 ffb860 50c0c0 80ffd0',
	[('table', 5.9, .75, 0), ('candles', .8, 7.4, 90), ('cups', .95, 2.4, 90), ('candles', 10.7, .8, 0), ('boat', 1.7, 9.5, 0), ('candles', 8.1, 6.9, 0, dict(group='B')), ('urns', 10.6, 5.6, 0)], centre=('siegel', 6.0, 4.6, 1.5))
room('treasure', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.6), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 2.0), (9.0, 5.7)], '3a90a0 ffe28a ffa850 a0d080 ffe28a',
	[('mint', 5.9, .8, 0), ('gold', 4.0, 4.0, 0), ('gold', 7.9, 5.4, 0), ('crates', 1.0, 8.0, 90), ('cups', .95, 2.4, 90), ('kegs', 10.5, .9, 0), ('urns', 1.3, 9.6, 0), ('candles', 10.6, 5.4, 0)], centre=('siegel', 6.0, 4.6, 1.5))
room('shop', 'klinker', L(12, 10.4, 9.2, 7.6), [('L', 5.0), ('R', 3.2), ('R', 9.2)], (7.8, 9.2), (6.2, 7.6), (6.2, 4.8),
	[(2.0, 7.4), (10.6, 3.0), (6.2, 2.6), (9.3, 5.3)], '3a9070 b8ffb0 ffb060 70d090 c0ffb0',
	[('counter', 6.2, 1.0, 0), ('cups', 1.0, 8.2, 90), ('crates', 1.0, 2.0, 90), ('kegs', 11.0, .9, 0), ('candles', 8.4, 6.8, 0), ('candles', 3.6, 6.8, 0), ('boat', 11.0, 5.4, 90), ('rug', 6.2, 4.8, 0, dict(cols=('24605c', 'b09a4c', '2c3a48')))])
room('event', 'klinker', L(11.5, 10.4, 8.8, 7.6), [('L', 5.0), ('R', 3.2), ('R', 8.6)], (7.4, 9.2), (5.8, 7.8), (6.0, 4.6),
	[(2.3, 6.6), (10.0, 3.0), (5.9, 1.9), (9.0, 5.7)], '4a70d0 b0c8ff ffa860 7090ff b0c8ff',
	[('pipes', 5.9, .8, 0), ('cups', .95, 7.6, 90), ('candles', .8, 2.4, 90), ('candles', 10.7, .8, 0), ('urns', 1.2, 9.4, 0), ('statue', 10.6, 5.6, 100, dict(who='mourner')), ('candles', 8.0, 6.9, 0, dict(group='B'))], centre=('siegel', 6.0, 4.6, 1.5))
