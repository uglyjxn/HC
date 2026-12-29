class_name MapGenerator
extends RefCounted

const NAMES := ["Domplatz", "Eingestürzte Gasse", "Einsturzmarkt", "Friedhofsgasse", "Brunnenplatz", "Richtplatz", "Brauhof", "Zimmerplatz", "Alte Brücke", "Gauklerhof"]
const LANES := 5
const LAST := 12
const WALKS := 6
# Der Fluss liegt zwischen dieser und der nächsten Reihe.
const RIVER := 6
# So viele Reihen vor dem Boss liegt der Zwischenboss. Die ganze Reihe gehört ihm, darum führt jeder Weg zu ihm.
const LAIR := 3
const FIXED := {0:"fight",1:"fight",RIVER:"treasure",LAST-LAIR:"mini",LAST-1:"rest",LAST:"boss"}
const WEIGHTS := {"fight":42.0,"event":24.0,"elite":15.0,"shop":9.0,"curse":6.0,"rest":7.0}
const MINIMUM := {"shop":2,"elite":3,"event":4,"curse":1}
# Diese Räume folgen nie direkt auf ihresgleichen.
const UNIQUE := ["shop","rest","elite","treasure","curse"]
# Die Gebiete einer Nacht. Hinter dem Domtor führt die Treppe in die Katakomben, unter der Gussgrube liegen die Siele.
# "early": bis zu dieser Tiefe weder Elite noch Zuflucht noch Fluch. "swell" macht die Wellen größer.
const AREAS: Array[Dictionary] = [
	{
		"name": "Altstadt", "names": NAMES, "last": LAST, "river": RIVER, "early": 4, "swell": 0, "minimum": MINIMUM,
		"pool": ["revenant","will_o_wisp","grave_guard","nightmare"], "minion": "revenant",
		"mini": "church_grim", "mini_title": "Kirchengrimm", "boss": "ancient_vampire", "boss_title": "Domtor", "without": [],
	},
	{
		"name": "Katakomben", "names": ["Gebeinkammer","Kerzengang","Versunkene Zisterne","Gruft der Domherren","Knochenmühle","Weinkeller","Wurzelkammer","Glockengrab","Totenarchiv","Klagespalt"],
		"last": 9, "river": 4, "early": 2, "swell": 6, "minimum": {"shop":1,"elite":2,"event":2,"curse":1},
		"pool": ["aufhocker","nachzehrer","basilisk","weisse_frau","pestmaid","lehmgolem"], "minion": "aufhocker",
		"mini": "rattenkoenig_alt", "mini_title": "Rattenkönig", "boss": "glockengiesser", "boss_title": "Gussgrube",
		# Kutsche und Severins Tafel gehören nach oben.
		"without": ["kutsche","severin"],
	},
	{
		"name": "Die Siele", "names": ["Schleusenkammer","Kahnfahrt","Rohrgewirr","Porzellankabinett"],
		"last": 9, "river": 4, "early": 2, "swell": 7, "minimum": {"shop":1,"elite":2,"event":2,"curse":1},
		"pool": ["ertrunkener","unke","tatzelwurm","nixe","wasserross","kettenkrebs"], "minion": "unke",
		"mini": "hakenmann", "mini_title": "Hakenmann", "boss": "wassermann", "boss_title": "Strudelbecken",
		"without": ["kutsche","severin"],
	},
]
# Von diesen steht höchstens einer in jeder Welle.
const SOLO := ["pestmaid","lehmgolem","wasserross","kettenkrebs"]
# Gegner -> Elite, die aus ihm wird (data/enemies). Ohne Eintrag bleibt es beim verstärkten Gegner mit Augment.
const CHAMPIONS: Dictionary[String,String] = {"revenant":"sargtraeger","will_o_wisp":"laternenfrau","grave_guard":"kuester","nightmare":"nachtmahr"}
# Wie viele Schützen in einer Welle stehen dürfen, sagt Tuning ("shooters"). Mehr Geschosse gleichzeitig lassen sich kaum noch lesen.
const SHOOTERS := ["will_o_wisp","basilisk","nixe"]
# Größe einer Welle: Grundstock, dazu die Nummer der Welle und je GROWTH Stufen einer mehr. Die Zwischenwelle bleibt kleiner.
const BASE := 4
const GROWTH := 2.0
const CROWD := 18
# Die Räume sind groß, darum kommt ein Drittel mehr. Eine Welle verteilt sich in Gruppen auf so viele Lager (OldTown.scatter).
const MASS := 4.0/3.0
const CAMPS := 6
const GROUP := 3
# So viele Gegner stehen in einem Lager, bevor ein weiteres aufgemacht wird.
const SQUAD := 2
const MIDDLE := 5
# Ab Stufe 4 wächst auch die Zwischenwelle, je MIDDLE_GROWTH Stufen um einen.
const MIDDLE_GROWTH := 3.0
# Was hinter einem normalen Kampf liegen kann und wie oft. In einer Reihe kommt nichts doppelt vor, Segen nur von verschiedenen Göttern.
const LOOT := {"Segen":58.0,"Augment":24.0,"Stufe":6.0,"Herz":8.0,"Gold":6.0}
# Am Anfang der Altstadt stehen Ambosse öfter und mindestens einer, damit die Waffe bald umgebaut ist.
const EARLY := 4
const EARLY_ANVIL := 40.0
# Was schon im Raum davor lag, kommt so viel seltener.
const STALE := 0.25
# Vor dieser Tiefe der Altstadt trägt Elias noch zu wenig, das eine Stufe verdient.
const FIRST_STEP := 4

class Stop:
	var kind := "fight"
	var event_id := 0
	var roster: Array[PackedStringArray] = []
	var area := 0
	var depth: int
	var lane: int
	var layout: int
	# Der eine Lohn dieses Raums: Segen, Augment, Stufe, Herz, Gold, Selten (Segen ab Selten) oder Trophäe. Leer in ruhigen Räumen.
	var bonus := ""
	# Der Gott, von dem der Segen kommt.
	var patron := ""
	var waves: Array[PackedInt32Array] = []
	var exits: Array[Stop] = []
	var visited := false
	# Versatz auf der Karte (−1 bis 1) und Echo der letzten Nacht.
	var jitter := Vector2.ZERO
	var echo := false
	# Die beiden Alben aus dem Koffer eröffnen diesen Raum.
	var ambush := false
	# Glocke „Totentanz“: In der letzten Welle wartet eine Elite, ihr Lohn kommt zum Lohn des Raums dazu.
	var dance := false
	# Wellen und Gegner, bevor die Balance-Regler sie ändern (Tuning.muster).
	var plain := []

	func title() -> String:
		if kind == "event" and visited:
			return Encounters.at(event_id).title
		if champion():
			return champion().alias
		var region := AREAS[area]
		if kind == "porch":
			return "Kreuzgang"
		if area > 0 and depth == 0 and not visited:
			return "Treppe in die Tiefe"
		return {"elite":"Elite","mini":region.mini_title,"boss":region.boss_title,"shop":"Nachtmarkt","event":"Begegnung","rest":"Zuflucht","treasure":"Schatz","curse":"Fluch"}.get(kind,region.names[layout])

	func peaceful() -> bool:
		return kind in ["shop","event","rest","treasure","porch"]

	func factor() -> int:
		return 2 if kind in ["curse","elite","mini"] else 1

	# Der kleine Sold, den jeder Kampf zusätzlich bringt.
	func wage() -> int:
		return 0 if peaceful() else RunManager.wage()*factor()

	# Die Elite dieses Raums. Sie steht vorn in der letzten Welle.
	func champion() -> EnemyData:
		if not (kind == "elite" or dance) or roster.is_empty() or roster[-1][0] not in CHAMPIONS.values():
			return null
		return load("res://data/enemies/%s.tres" % roster[-1][0]) as EnemyData

	# Was es hinter der Tür wirklich gibt: Sind die Augments aufgebraucht, ist der Amboss kalt, und ohne Segen gibt es nichts zu stärken.
	func lure() -> String:
		if bonus == "Augment" and RunManager.forged >= RunManager.FORGE_LIMIT or bonus == "Stufe" and RunManager.finds.is_empty():
			return "Segen"
		return bonus

	# Auswahl für BuildManager.offer. Leer, wenn es nichts zu wählen gibt.
	func order() -> String:
		match lure():
			"Segen","Selten": return lure()+(":"+patron if patron else "")
			"Augment","Stufe": return lure()
		return ""

	func prize() -> String:
		if peaceful():
			return {"event":"Entscheidung","shop":"Handel","rest":"Heilung / Stufe","treasure":"Freie Wahl","porch":"Segen oder Augment"}[kind]
		var text: String = {"Stufe":"Stufe für einen Segen","Herz":"+%d Max-LP" % RunManager.HEART,"Gold":"+%d Gold" % RunManager.hoard()}.get(lure(),lure())
		if lure() in ["Segen","Selten"]:
			text = ("Segen von "+patron if patron else "Segen")+(", ab Selten" if lure() == "Selten" else "")
		elif bonus == "Trophäe" and champion():
			text = champion().trophy.title
		return text+" · "+spoil() if dance else text

	# Was die Elite des Totentanzes zusätzlich hergibt.
	func spoil() -> String:
		return champion().trophy.title if champion() else "Augment"

# Der Kreuzgang vor dem ersten Raum der Nacht. Er steht nicht auf der Karte und zählt nicht als Raum.
static func porch(first: Stop) -> Stop:
	var stop := Stop.new()
	stop.kind = "porch"
	stop.area = first.area
	stop.depth = -1
	stop.lane = first.lane
	stop.visited = true
	stop.exits.append(first)
	return stop

static func last(area: int) -> int:
	return AREAS[area].last

# Räume, die vor diesem Gebiet liegen. Damit zählt eine ganze Nacht durch.
static func offset(area: int) -> int:
	var total := 0
	for i: int in area:
		total += last(i)+1
	return total

# Feste Reihen: Anfang, Schatz vor dem Fluss, Zwischenboss, Zuflucht vor dem Boss.
static func fixed(area: int) -> Dictionary:
	if area == 0:
		return FIXED
	return {0:"fight",1:"fight",AREAS[area].river:"treasure",last(area)-LAIR:"mini",last(area)-1:"rest",last(area):"boss"}

static func generate(area := 0) -> Array[Array]:
	var final := last(area)
	var rows: Array[Array] = []
	var starts := [0,1,2,3,4]
	while starts.size() > 3:
		starts.remove_at(RNG.map.randi_range(0,starts.size()-1))
	for depth: int in final + 1:
		rows.append([])
	var start := stop_at(rows,0,2,area)
	# Sechs Spaziergänge vom Domplatz zum Domtor ergeben das Wegenetz.
	for walk: int in WALKS:
		var from := start
		for depth: int in range(1,final + 1):
			var lane := 2
			if depth == 1:
				lane = starts[walk % starts.size()]
			elif depth < final:
				lane = next_lane(rows[depth-1],from)
			var to := stop_at(rows,depth,lane,area)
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
	assign_layouts(rows)
	for node: Stop in all:
		fill(node)
	assign_champions(all)
	assign_loot(rows)
	assign_events(all)
	return rows

# Jeder Kampfraum bekommt den Grundriss, den man auf den Wegen dorthin am seltensten gesehen hat.
# Räume derselben Reihe unterscheiden sich, damit zwei Türen auch zwei Orte sind.
static func assign_layouts(rows: Array[Array]) -> void:
	var count: int = AREAS[rows[0][0].area].names.size()
	# Je Raum: Zahl der Wege dorthin und wie viele davon schon durch welchen Grundriss führten.
	var ways := {}
	var seen := {}
	for row: Array in rows:
		var taken: Array[int] = []
		for node: Stop in row:
			if not ways.has(node):
				ways[node] = 1
				seen[node] = PackedInt32Array()
				seen[node].resize(count)
			# Sonderräume haben eigene Räume und verbrauchen keinen Grundriss.
			if not (node.peaceful() or node.kind in ["mini","boss"]):
				if node.depth > 0:
					var open: Array[int] = []
					for id: int in count:
						if id in taken and taken.size() < count:
							continue
						if open.is_empty() or seen[node][id] < seen[node][open[0]]:
							open = [id]
						elif seen[node][id] == seen[node][open[0]]:
							open.append(id)
					node.layout = open[RNG.map.randi_range(0,open.size()-1)]
				taken.append(node.layout)
				seen[node][node.layout] = ways[node]
			for next: Stop in node.exits:
				if not ways.has(next):
					ways[next] = 0
					seen[next] = PackedInt32Array()
					seen[next].resize(count)
				ways[next] += ways[node]
				for id: int in count:
					seen[next][id] += seen[node][id]

static func stop_at(rows: Array[Array], depth: int, lane: int, area := 0) -> Stop:
	for node: Stop in rows[depth]:
		if node.lane == lane:
			return node
	var node := Stop.new()
	node.area = area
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
	if node.depth < AREAS[node.area].early and kind in ["elite","rest","curse"]:
		return false
	if kind == "rest" and node.depth >= last(node.area)-2:
		return false
	if kind in UNIQUE:
		for other: Stop in neighbours(all,node):
			if other.kind == kind:
				return false
	return true

static func assign_kinds(rows: Array[Array], all: Array[Stop]) -> void:
	var open: Array[Stop] = []
	var area := all[0].area
	var least: Dictionary = AREAS[area].minimum
	var set_rows := fixed(area)
	for node: Stop in all:
		node.kind = set_rows.get(node.depth,"")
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
	for kind: String in least:
		var have := all.filter(func(n: Stop) -> bool: return n.kind == kind).size()
		while have < least[kind]:
			var spots := open.filter(func(n: Stop) -> bool: return n.kind == "fight" and allowed(all,n,kind))
			if spots.is_empty():
				break
			spots[RNG.map.randi_range(0,spots.size()-1)].kind = kind
			have += 1

# Reihum verteilt, damit auf einem Weg möglichst verschiedene Eliten warten.
static func assign_champions(all: Array[Stop]) -> void:
	var bag: Array[String] = []
	for node: Stop in all:
		if node.kind != "elite":
			continue
		if bag.is_empty():
			for id: String in AREAS[node.area].pool:
				if CHAMPIONS.has(id):
					bag.append(CHAMPIONS[id])
		if bag.is_empty():
			return
		# Zwei Türen nebeneinander führen nicht zu derselben Elite.
		var beside := all.filter(func(other: Stop) -> bool: return other.depth == node.depth and other.bonus == "Trophäe").map(func(other: Stop) -> String: return other.roster[-1][0])
		var open := bag.filter(func(id: String) -> bool: return id not in beside)
		if open.is_empty():
			open = CHAMPIONS.values().filter(func(id: String) -> bool: return id not in beside)
		var id: String = open[RNG.encounters.randi_range(0,open.size()-1)]
		bag.erase(id)
		node.roster[-1][0] = id
		node.bonus = "Trophäe"

# Der eine Lohn je Kampfraum. Räume derselben Reihe geben nie dasselbe, damit auch zwei Türen nebeneinander eine Wahl sind.
static func assign_loot(rows: Array[Array]) -> void:
	var area: int = rows[0][0].area
	var before := {}
	for row: Array in rows:
		var gods := RunManager.gods(area)
		var taken := {}
		for node: Stop in row:
			match node.kind:
				"mini": bless(node,"Selten",gods)
				# Nach dem letzten Boss endet die Nacht, sonst lässt er ein Augment zurück.
				"boss": node.bonus = "Augment" if area < AREAS.size()-1 else ""
				"elite","curse":
					if node.bonus == "Trophäe":
						continue
					if taken.has("Augment"):
						bless(node,"Selten",gods)
					else:
						node.bonus = "Augment"
						taken.Augment = true
		for node: Stop in row:
			if node.kind != "fight":
				continue
			var odds := LOOT.duplicate()
			if area == 0 and node.depth <= EARLY:
				odds.Augment = EARLY_ANVIL
			for kind: String in LOOT:
				if taken.has(kind) or kind == "Segen" and gods.is_empty() or kind == "Stufe" and area == 0 and node.depth < FIRST_STEP:
					odds.erase(kind)
				elif kind != "Segen" and before.values().any(func(old: Array) -> bool: return node in old[1] and old[0] == kind):
					odds[kind] *= STALE
			# Die Nacht beginnt mit einem Gott.
			var pick := "Segen" if node.depth == 0 else draw(odds)
			if pick == "Segen":
				bless(node,pick,gods)
			else:
				node.bonus = pick
				taken[pick] = true
		before.clear()
		for node: Stop in row:
			before[node] = [node.bonus,node.exits]
	if area > 0:
		return
	var start: Array[Stop] = []
	for row: Array in rows.slice(1,EARLY+1):
		# Neben einem Fluch mit Augment kein zweites.
		if row.any(func(node: Stop) -> bool: return node.bonus == "Augment" and node.kind != "fight"):
			continue
		start.append_array(row.filter(func(node: Stop) -> bool: return node.kind == "fight"))
	if not start.is_empty() and not start.any(func(node: Stop) -> bool: return node.bonus == "Augment"):
		var node := start[RNG.rewards.randi_range(0,start.size()-1)]
		node.bonus = "Augment"
		node.patron = ""

static func draw(odds: Dictionary) -> String:
	var roll: float = RNG.rewards.randf()*odds.values().reduce(func(sum: float, part: float) -> float: return sum+part,0.0)
	for kind: String in odds:
		roll -= odds[kind]
		if roll < 0:
			return kind
	return odds.keys()[-1]

# Ein Segen von einem Gott, den in dieser Reihe noch keiner hat. Der erste Gott der Nacht, nach einer Münze der aus dem Brunnen,
# meldet sich doppelt so oft.
static func bless(node: Stop, kind: String, gods: Array) -> void:
	node.bonus = kind
	if gods.is_empty():
		return
	var lots := gods.duplicate()
	if RunManager.pantheon[0] in gods:
		lots.append(RunManager.pantheon[0])
	node.patron = lots[RNG.rewards.randi_range(0,lots.size()-1)]
	gods.erase(node.patron)

# Reihum verteilt: Eine Begegnung kehrt erst wieder, wenn alle anderen auf der Karte liegen.
static func assign_events(all: Array[Stop]) -> void:
	var bag: Array[int] = []
	for node: Stop in all:
		if node.kind != "event":
			continue
		var fits := func(id: int) -> bool: return Encounters.fits(Encounters.at(id),node)
		if not bag.any(fits):
			for id: int in Encounters.LIST.size():
				bag.append(id)
		var pool := bag.filter(fits)
		node.event_id = pool[RNG.map.randi_range(0,pool.size()-1)]
		bag.erase(node.event_id)

# Führt ein Weg von hier noch zu einem Raum dieser Art?
static func leads_to(from: Stop, kind: String) -> bool:
	var reach: Array[Stop] = from.exits.duplicate()
	while not reach.is_empty():
		var stop: Stop = reach.pop_back()
		if stop.kind == kind:
			return true
		for next: Stop in stop.exits:
			if next not in reach:
				reach.append(next)
	return false

static func fill(node: Stop) -> void:
	if node.peaceful():
		return
	var depth := node.depth
	var region := AREAS[node.area]
	var final: int = region.last
	# Unten sind die Wellen von Anfang an so groß wie oben kurz vor dem Domtor.
	var level: int = depth + region.swell
	for wave: int in (3 if depth == final else 2):
		node.waves.append(places(BASE + wave + floori(level / GROWTH)))
	if node.kind in ["mini","boss"]:
		node.waves.clear()
		node.waves.append(PackedInt32Array([0]))
		node.roster.append(PackedStringArray([region[node.kind]]))
		return
	if node.kind == "curse":
		node.waves.append(places(BASE + 1 + floori(level / GROWTH)))
	elif node.kind == "fight" and level >= 4:
		# Spätere Kampfräume bekommen eine Zwischenwelle aus normalen Gegnern.
		node.waves.insert(1,places(middle(level)))
		if level >= 8:
			vary(node,level)
	for wave: PackedInt32Array in node.waves:
		var types := PackedStringArray()
		for slot: int in wave:
			var pool: Array = region.pool
			if node.area > 0:
				types.append(delve(pool,types,level > region.swell))
				continue
			var pick := RNG.encounters.randi_range(0,mini(3,depth))
			# Schwere Gegner werden seltener, damit die Masse aus normalen besteht.
			if pick >= 2 and RNG.encounters.randf() < 0.35:
				pick = RNG.encounters.randi_range(0,1)
			if pick == 3 and "nightmare" in types:
				pick = 0
			if pool[pick] in SHOOTERS and crowded(types):
				pick = 0
			types.append(pool[pick])
		node.roster.append(types)

static func middle(level: int) -> int:
	return MIDDLE + floori((level-4) / MIDDLE_GROWTH)

# Damit späte Kämpfe nicht alle gleich ablaufen: drei Wellen wie bisher, zwei große oder vier kleine mit gleich vielen Gegnern.
# Tief unten passen die Gegner nicht mehr in zwei Wellen (CROWD), dort bleiben drei oder vier.
static func vary(node: Stop, level: int) -> void:
	var parts: int = ([2,3,4] if level < 12 else [3,4])[RNG.encounters.randi_range(0,2 if level < 12 else 1)]
	if parts == 3:
		return
	var total := 2*(BASE + floori(level / GROWTH)) + 1 + middle(level)
	node.waves.clear()
	for i: int in parts:
		node.waves.append(places((total + i) / parts))

# Zufällige Plätze für eine Welle: mindestens zwei Lager, je Lager etwa zwei Gegner. Platz = Lager + Ring*CAMPS (OldTown.scatter).
static func places(count: int) -> PackedInt32Array:
	return spread(mini(CROWD,ceili(count*MASS)),RNG.encounters)

static func spread(count: int, dice: RandomNumberGenerator) -> PackedInt32Array:
	var camps := range(CAMPS)
	var open := []
	for i: int in clampi(ceili(count/float(SQUAD)),2,CAMPS):
		open.append(camps.pop_at(dice.randi_range(0,camps.size()-1)))
	var group := PackedInt32Array()
	for i: int in count:
		group.append(open[i % open.size()]+CAMPS*(i/open.size()))
	return group

static func crowded(group: PackedStringArray) -> bool:
	var count := 0
	for id: String in group:
		count += int(id in SHOOTERS)
	return count >= int(Tuning.value("shooters"))

# Unten gibt es keine Rangfolge, nur bleiben die Einzelgänger je Welle allein.
static func delve(pool: Array, group: PackedStringArray, settled: bool) -> String:
	var full := crowded(group)
	var open := pool.filter(func(id: String) -> bool: return (id not in SOLO or id not in group and settled) and not (full and id in SHOOTERS))
	return open[RNG.encounters.randi_range(0,open.size()-1)]
