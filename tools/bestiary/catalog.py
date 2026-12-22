"""Spielwerte der neuen Gegner und Zeiten aller Clips. Einzige Quelle für build.py."""
BASIC = {'idle': 24, 'walk': 12, 'hit': 6, 'death': 14}

# Bestehende Gegner: Clip -> (Bilder, Trefferbild); Zahlen wie bisher in timing.json.
OLD = {
	'dead': {'bite': (23, 12)}, 'dead_elite': {'bite': (22, 11)},
	'wisp': {'shot': (39, 16)}, 'wisp_elite': {'shot': (37, 14)},
	'guard': {'smash': (31, 20)}, 'guard_elite': {'smash': (29, 18)},
	'nightmare': {'summon': (39, 16), 'shot': (39, 16)}, 'nightmare_elite': {'summon': (37, 14), 'shot': (37, 14)},
	'dog': {'charge': (32, 16), 'bite': (39, 16), 'leap': (39, 16), 'howl': (39, 16)},
	'glockengiesser': {'smash': (42, 20), 'toll': (52, 20), 'pour': (40, 18), 'charge': (40, 18)},
	'hakenmann': {'hook': (48, 18), 'claws': (43, 18), 'smash': (38, 18)},
	'wassermann': {'pour': (44, 20), 'cups': (42, 20), 'flood': (50, 20), 'smash': (40, 20)},
	'count': {'blink': (40, 17), 'claws': (41, 17), 'fan': (40, 17), 'summon': (40, 17), 'spiral': (50, 17)},
}
# Muster, die sich einen Clip teilen
ALIAS = {'count': {'swarm': 'summon', 'blasts': 'summon', 'shot': 'fan'}, 'glockengiesser': {'bells': 'toll', 'summon': 'toll'}}

# id: Titel, Leben, Tempo, Schaden, Reichweite, Warnzeit, Rüstung, Farbe, Muster
NEW = {
	'aufhocker': ('Aufhocker', 55, 112, 15, 300, .80, 0, 'f08a4a', ['leap']),
	'nachtkrapp': ('Nachtkrapp', 40, 128, 13, 330, .75, 0, '5cc4ff', ['charge']),
	'roggenmuhme': ('Roggenmuhme', 70, 74, 9, 440, .95, 0, 'f4cf5e', ['fan']),
	'feuermann': ('Feuermann', 85, 72, 15, 400, 1.05, 0, 'ff8a2c', ['blasts']),
	'wasserspeier': ('Wasserspeier', 80, 84, 19, 320, .90, 40, '5fe0d0', ['leap']),
	'kopfloser': ('Kopfloser Rittmeister', 95, 96, 13, 150, .80, 25, '6f9cff', ['claws']),
	'basilisk': ('Basilisk', 60, 90, 14, 420, .90, 0, '8ee04a', ['shot']),
	'lehmgolem': ('Lehmgolem', 130, 58, 26, 135, 1.10, 60, '62d8ff', ['smash']),
	'weisse_frau': ('Weiße Frau', 55, 88, 15, 230, 1.00, 0, 'c4ecff', ['howl']),
	'rattenkoenig': ('Rattenkönig', 110, 82, 12, 380, 1.00, 0, 'ff9cae', ['swarm']),
	'bilwis': ('Bilwis', 50, 122, 11, 150, .65, 0, 'c6f03c', ['claws']),
	'nachzehrer': ('Nachzehrer', 120, 62, 20, 105, .85, 0, 'cf8cff', ['bite']),
	'habergeiss': ('Habergeiß', 65, 104, 17, 360, .80, 0, 'ffd070', ['charge']),
	'pestmaid': ('Pestmaid', 75, 78, 8, 400, 1.05, 0, 'a4f03c', ['spiral']),
	'werwolf': ('Werwolf', 105, 126, 15, 300, .70, 0, 'a4c0ff', ['claws', 'leap']),
	'ertrunkener': ('Ertrunkener', 140, 58, 18, 150, .85, 0, '58f0d0', ['claws']),
	'unke': ('Rotbauchunke', 80, 100, 16, 300, .80, 0, 'ff8828', ['leap', 'leap', 'croak']),
	'tatzelwurm': ('Tatzelwurm', 75, 118, 14, 320, .75, 0, 'ffdc38', ['charge', 'claws']),
	'nixe': ('Nixe', 70, 84, 14, 440, .95, 0, 'ff9cd0', ['shot', 'shot', 'song']),
	'wasserross': ('Wasserross', 130, 112, 20, 380, .90, 0, 'c0fff0', ['charge', 'stomp']),
	'kettenkrebs': ('Kettenkrebs', 220, 50, 24, 150, 1.00, 70, 'ffb090', ['smash', 'claws']),
}
# Weitere Felder von EnemyData, wo sie vom Üblichen abweichen.
MORE = {
	'unke': {'swims': 'true'}, 'tatzelwurm': {'swims': 'true'}, 'nixe': {'swims': 'true'}, 'wasserross': {'swims': 'true'},
	'kettenkrebs': {'firm': 'true', 'shell': 0.6},
}


def clips(model):
	"""Clip -> (Bilder, Trefferbild) ohne Grundclips."""
	if model in OLD:
		return OLD[model]
	_, _, _, _, reach, warn, _, _, patterns = NEW[model]
	strike = round(warn * 20)
	after = {'spiral': 35, 'song': 35, 'claws': 25}.get
	return {p: (strike + after(p, 23 if reach >= 200 else 14), strike) for p in patterns}
