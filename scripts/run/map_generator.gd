class_name MapGenerator
extends RefCounted

const NAMES := ["Krämergasse", "Laternenhof", "Dommarkt"]
const REWARDS := ["+40 Gold", "+15 Max-LP", "+10 % Schaden"]

class Stop:
	var depth: int
	var lane: int
	var layout: int
	var reward: int
	var bonus := ""
	var waves: Array[PackedInt32Array] = []
	var exits: Array[Stop] = []
	var visited := false

	func title() -> String:
		return "Domtor" if exits.is_empty() else NAMES[layout]

	func base_prize() -> String:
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
		if depth == 0 or depth == length:
			width = 1
		var first := RNG.rewards.randi_range(0,2)
		var offset := RNG.map.randi_range(0,2)
		for lane: int in width:
			var node := Stop.new()
			node.depth = depth
			node.lane = lane
			node.layout = (offset + lane) % 3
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
				var count := mini(4, 1 + wave + floori(depth / 4.0))
				for i: int in count:
					var pick := RNG.encounters.randi_range(0, slots.size()-1)
					group.append(slots[pick])
					slots.remove_at(pick)
				node.waves.append(group)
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