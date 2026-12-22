class_name MapGenerator
extends RefCounted

const NAMES := ["Domplatz", "Eingestürzte Gasse", "Einsturzmarkt", "Friedhofsgasse"]
const LANES := 5
const LAST := 12
const WALKS := 6
# Der Fluss liegt zwischen dieser und der nächsten Reihe.
const RIVER := 6
const FIXED := {0:"fight",1:"fight",RIVER:"treasure",LAST-1:"rest",LAST:"boss"}
const WEIGHTS := {"fight":42.0,"event":24.0,"elite":15.0,"shop":9.0,"curse":6.0,"rest":7.0}
const MINIMUM := {"shop":2,"elite":3,"event":4,"curse":1}
# Diese Räume folgen nie direkt auf ihresgleichen.
const UNIQUE := ["shop","rest","elite","treasure","curse"]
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
	# Versatz auf der Karte (−1 bis 1) und Echo der letzten Nacht.
	var jitter := Vector2.ZERO
	var echo := false
	# Die beiden Alben aus dem Koffer eröffnen diesen Raum.
	var ambush := false

	func title() -> String:
		if kind == "event" and visited:
			return Encounters.at(event_id).title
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
	var starts := [0,1,2,3,4]
	while starts.size() > 3:
		starts.remove_at(RNG.map.randi_range(0,starts.size()-1))
	for depth: int in LAST + 1:
		rows.append([])
	var start := stop_at(rows,0,2)
	# Sechs Spaziergänge vom Domplatz zum Domtor ergeben das Wegenetz.
	for walk: int in WALKS:
		var from := start
		for depth: int in range(1,LAST + 1):
			var lane := 2
			if depth == 1:
				lane = starts[walk % starts.size()]
			elif depth < LAST:
				lane = next_lane(rows[depth-1],from)
			var to := stop_at(rows,depth,lane)
			if to not in from.exits:
				from.exits.append(to)
			from = to
	var all: Array[Stop] = []
	for row: Array in rows:
		row.sort_custom(func(a: Stop, b: Stop) -> bool: return a.lane < b.lane)
		for node: Stop in row:
			# Links auf der Karte ist auch im Raum die linke Tür.
			node.exits.sort_custom(func(a: Stop, b: Stop) -> bool: return a.lane < b.lane)
			all.append(node)
	assign_kinds(rows,all)
	for row: Array in rows:
		var first := RNG.rewards.randi_range(0,2)
		var offset := RNG.map.randi_range(0,NAMES.size()-1)
		for i: int in row.size():
			var node: Stop = row[i]
			node.layout = 0 if node.depth == 0 else (offset + i) % NAMES.size()
			node.reward = (first + i) % 3
			fill(node)
	assign_events(all)
	return rows

static func stop_at(rows: Array[Array], depth: int, lane: int) -> Stop:
	for node: Stop in rows[depth]:
		if node.lane == lane:
			return node
	var node := Stop.new()
	node.depth = depth
	node.lane = lane
	node.jitter = Vector2(RNG.map.randf_range(-1,1),RNG.map.randf_range(-1,1))
	rows[depth].append(node)
	return node

# Geradeaus oder eine Spalte zur Seite, nie über einen bestehenden Weg.
static func next_lane(row: Array, from: Stop) -> int:
	var options: Array[int] = []
	for lane: int in range(maxi(0,from.lane-1),mini(LANES-1,from.lane+1)+1):
		var crossed := false
		if lane != from.lane:
			for other: Stop in row:
				if other.lane == lane and other.exits.any(func(n: Stop) -> bool: return n.lane == from.lane):
					crossed = true
		if not crossed:
			options.append(lane)
	return options[RNG.map.randi_range(0,options.size()-1)]

static func neighbours(all: Array[Stop], node: Stop) -> Array[Stop]:
	var found := node.exits.duplicate()
	for other: Stop in all:
		if node in other.exits:
			found.append(other)
	return found

static func allowed(all: Array[Stop], node: Stop, kind: String) -> bool:
	if node.depth < 4 and kind in ["elite","rest","curse"]:
		return false
	if kind == "rest" and node.depth >= LAST-2:
		return false
	if kind in UNIQUE:
		for other: Stop in neighbours(all,node):
			if other.kind == kind:
				return false
	return true

static func assign_kinds(rows: Array[Array], all: Array[Stop]) -> void:
	var open: Array[Stop] = []
	for node: Stop in all:
		node.kind = FIXED.get(node.depth,"")
		if node.kind == "":
			open.append(node)
	for node: Stop in open:
		var siblings := {}
		for parent: Stop in rows[node.depth-1]:
			if node in parent.exits:
				for other: Stop in parent.exits:
					siblings[other.kind] = true
		var total := 0.0
		var odds := {}
		for kind: String in WEIGHTS:
			if allowed(all,node,kind):
				# Zwei gleiche Türen nebeneinander sind keine Wahl.
				odds[kind] = WEIGHTS[kind] * (0.15 if siblings.has(kind) else 1.0)
				total += odds[kind]
		var roll := RNG.map.randf() * total
		node.kind = "fight"
		for kind: String in odds:
			roll -= odds[kind]
			if roll < 0:
				node.kind = kind
				break
	for kind: String in MINIMUM:
		var have := all.filter(func(n: Stop) -> bool: return n.kind == kind).size()
		while have < MINIMUM[kind]:
			var spots := open.filter(func(n: Stop) -> bool: return n.kind == "fight" and allowed(all,n,kind))
			if spots.is_empty():
				break
			spots[RNG.map.randi_range(0,spots.size()-1)].kind = kind
			have += 1
	# Genau ein Elite-Raum hinter dem Fluss wird zum Kirchengrimm.
	var lairs := open.filter(func(n: Stop) -> bool: return n.kind == "elite" and n.depth > RIVER)
	if lairs.is_empty():
		lairs = open.filter(func(n: Stop) -> bool: return n.kind == "fight" and n.depth > RIVER)
	if lairs.is_empty():
		lairs = open.filter(func(n: Stop) -> bool: return n.depth > RIVER)
	lairs[RNG.map.randi_range(0,lairs.size()-1)].kind = "mini"

# Reihum verteilt: Eine Begegnung kehrt erst wieder, wenn alle anderen auf der Karte liegen.
static func assign_events(all: Array[Stop]) -> void:
	var bag: Array[int] = []
	for node: Stop in all:
		if node.kind != "event":
			continue
		var fits := func(id: int) -> bool: return node.depth >= Encounters.at(id).get("from",0)
		if not bag.any(fits):
			for id: int in Encounters.LIST.size():
				bag.append(id)
		var pool := bag.filter(fits)
		node.event_id = pool[RNG.map.randi_range(0,pool.size()-1)]
		bag.erase(node.event_id)

static func fill(node: Stop) -> void:
	var depth := node.depth
	if depth < LAST:
		node.bonus = "Relikt" if node.kind == "elite" else ("Stufe" if depth == 5 else "Segen")
	for wave: int in (3 if depth == LAST else 2):
		var slots := PackedInt32Array([0,1,2,3])
		var group := PackedInt32Array()
		for i: int in mini(4,2 + wave + floori(depth / 4.0)):
			var pick := RNG.encounters.randi_range(0,slots.size()-1)
			group.append(slots[pick])
			slots.remove_at(pick)
		node.waves.append(group)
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