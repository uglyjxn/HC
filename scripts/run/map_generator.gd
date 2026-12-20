class_name MapGenerator
extends RefCounted

const NAMES := ["Domplatz", "Eingestürzte Gasse", "Einsturzmarkt", "Friedhofsgasse"]
const REWARDS := ["+40 Gold", "+15 Max-LP", "+10 % Schaden"]

class Stop:
	var kind := "fight"
	var event_id := 0
	var roster: Array[PackedStringArray] = []
	var depth: int
	var lane: int
	var layout: int
	var reward: int
	var bonus := ""
	var waves: Array[PackedInt32Array] = []
	var exits: Array[Stop] = []
	var visited := false

	func title() -> String:
		return {"elite":"Elite","mini":"Kirchengrimm","boss":"Domtor","shop":"Nachtmarkt","event":"Begegnung","rest":"Zuflucht","treasure":"Schatz","curse":"Fluch"}.get(kind,NAMES[layout])

	func peaceful() -> bool:
		return kind in ["shop","event","rest","treasure"]

	func factor() -> int:
		return 2 if kind in ["curse","elite","mini"] else 1

	func base_prize() -> String:
		if peaceful():
			return {"event":"Entscheidung","shop":"Handel","rest":"Heilung / Stufe","treasure":"Freie Wahl"}[kind]
		if factor() == 2:
			return ["+%d Gold" % (2*RunManager.gold_value()),"+30 Max-LP","+20 % Schaden"][reward]
		if reward == 0:
			return "+%d Gold" % RunManager.gold_value()
		return REWARDS[reward]

	func prize() -> String:
		return base_prize() + (" · " + bonus if bonus != "" else "")

static func generate() -> Array[Array]:
	var rows: Array[Array] = []
	var length := RNG.map.randi_range(8,12)
	for depth: int in range(length + 1):
		var row: Array[Stop] = []
		var width := RNG.map.randi_range(2,3)
		if depth in [0,length,length >> 1]:
			width = 1
		elif depth == length-1:
			width = 2
		elif depth in [2,3]:
			width = 3
		var first := RNG.rewards.randi_range(0,2)
		var offset := RNG.map.randi_range(0,NAMES.size()-1)
		for lane: int in width:
			var node := Stop.new()
			node.depth = depth
			node.lane = lane
			node.layout = (offset + lane) % NAMES.size()
			if depth == 0:
				node.layout = 0
			elif depth >= length - 1:
				node.layout = 2 if depth == length else 1 + lane % 2
			if depth < length:
				node.bonus = "Relikt" if depth in [2,6] else ("Stufe" if depth == 4 else "Segen")
			node.reward = (first + lane) % 3
			for wave: int in (3 if depth == length else 2):
				var slots := PackedInt32Array([0,1,2,3])
				var group := PackedInt32Array()
				var count := mini(4, 2 + wave + floori(depth / 4.0))
				for i: int in count:
					var pick := RNG.encounters.randi_range(0, slots.size()-1)
					group.append(slots[pick])
					slots.remove_at(pick)
				node.waves.append(group)
			configure(node,length)
			row.append(node)
		if depth > 0:
			var previous: Array = rows.back()
			# Überlappende Intervalle verbinden alle Spuren ohne Sackgassen.
			for parent: Stop in previous:
				for child: Stop in row:
					if parent.lane * width <= (child.lane+1) * previous.size() and child.lane * previous.size() <= (parent.lane+1) * width:
						parent.exits.append(child)
		rows.append(row)
	return rows

static func configure(node: Stop, length: int) -> void:
	var depth := node.depth
	var lane := node.lane
	if depth == length:
		node.kind = "boss"
	elif depth == (length >> 1):
		node.kind = "mini"
	elif depth == length-1:
		node.kind = ["rest","shop"][lane]
	elif depth == 1 and lane == 1:
		node.kind = "event"
	elif depth == 2:
		node.kind = ["fight","shop","elite"][lane]
	elif depth == 3:
		node.kind = ["fight","treasure","curse"][lane]
	elif depth > 3 and lane > 0:
		node.kind = ["elite","event","curse","treasure","shop"][RNG.map.randi_range(0,4)]
	node.event_id = RNG.map.randi_range(0,1)
	if depth == 0:
		node.reward = 0
	if node.peaceful():
		node.reward = -1
		node.waves.clear()
		node.bonus = ""
		return
	if node.kind in ["mini","boss"]:
		node.waves.clear()
		node.waves.append(PackedInt32Array([0]))
		node.roster.append(PackedStringArray(["church_grim" if node.kind == "mini" else "ancient_vampire"]))
		if node.kind == "mini":
			node.bonus = "Relikt"
		return
	if node.kind == "curse":
		node.waves.append(PackedInt32Array([0,1,2,3]))
		node.bonus = "Relikt"
	elif node.kind == "fight" and depth >= 4:
		# Spätere Kampfräume bekommen eine Zwischenwelle aus normalen Gegnern.
		node.waves.insert(1,PackedInt32Array([0,2,3]))
	for wave: PackedInt32Array in node.waves:
		var types := PackedStringArray()
		for slot: int in wave:
			var pool := ["revenant","will_o_wisp","grave_guard","nightmare"]
			var pick := RNG.encounters.randi_range(0,mini(3,depth))
			# Schwere Gegner werden seltener, damit die Masse aus normalen besteht.
			if pick >= 2 and RNG.encounters.randf() < 0.35:
				pick = RNG.encounters.randi_range(0,1)
			if pick == 3 and "nightmare" in types:
				pick = 0
			types.append(pool[pick])
		node.roster.append(types)