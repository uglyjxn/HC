class_name NightSave
extends RefCounted

# Schreibt die laufende Nacht in ein Dictionary und baut sie daraus wieder auf.
# Gesichert wird am Eingang jedes Raums, nach jedem geschafften Raum und nach jedem Einkauf.
# Kämpfe selbst werden nicht festgehalten, ein angefangener Raum beginnt von vorn.

# Erhöhen, sobald alte Nächte nicht mehr passen. Der Fortschritt (meta_save.json) bleibt davon unberührt.
const VERSION := 9
const RUN_KEYS := ["run_seed","base_memories","remaining","gold","receipt","cleared","waiting","soaked","ride","ambush","foresight","sorrow","toast","parting","favor","pantheon","aboard","pen","favour","workshop","hound","ferry","twin","soul","souls"]
const STOP_KEYS := ["kind","event_id","area","depth","lane","layout","bonus","patron","visited","echo","ambush","dance"]
const DICE := ["builds","combat","cosmetic","map","rewards","encounters"]
const KINDS := ["fight","event","elite","shop","curse","rest","treasure","mini","boss"]

static func capture(town: OldTown) -> Dictionary:
	var run := {}
	for key: String in RUN_KEYS:
		run[key] = RunManager.get(key)
	var dice := {}
	for key: String in DICE:
		# Als Text, weil JSON große Zahlen rundet.
		dice[key] = str(RNG.get(key).state)
	var hero := town.hero
	var build := town.build
	return {
		"version": VERSION, "runs": GameState.runs, "echo": GameState.echo, "met": GameState.met,
		"run": run, "bag": RunManager.bag, "dice": dice,
		"rows": write_plan(RunManager.rows), "deeper": write_plan(RunManager.deeper),
		"current": spot(RunManager.current),
		"marked": RunManager.marked.map(spot),
		"chalk": RunManager.chalk.map(write_line),
		"hero": {"maximum": hero.health.maximum, "current": hero.health.current, "lives": hero.health.lives,
			"power": hero.stats.power, "dashes": hero.dash.charges},
		"build": {"asked": build.asked, "active": build.active.map(write_entry), "choices": build.choices.map(write_entry), "queue": build.queue,
			"charge": build.charge, "kills": build.kills, "hits": build.hits,
			"crow_hits": build.powers.crow_hits, "crows": build.powers.crows.size(), "hoard": build.hoard},
		"stock": town.stock, "goods": town.goods,
	}

# Karte, Zufall und Folgen der Begegnungen. Ändert nichts, wenn der Stand unbrauchbar ist.
static func restore(data: Dictionary) -> bool:
	if not usable(data):
		return false
	var rows := read_plan(data.rows)
	var deeper := read_plan(data.deeper)
	var current := MapGenerator.porch(rows[0][0]) if data.current.size() == 2 and data.current[0] < 0 else find(rows,data.current)
	if current == null:
		return false
	RunManager.clear_omens()
	RunManager.rows = rows
	RunManager.deeper = deeper
	RunManager.current = current
	RunManager.expired = false
	RunManager.settled = false
	RunManager.pending_seed = -1
	for key: String in RUN_KEYS:
		RunManager.set(key,type_convert(data.run[key],typeof(RunManager.get(key))))
	RunManager.bag = GameState.counts(data.bag,999999)
	RunManager.marked.clear()
	for place: Variant in data.marked:
		var stop := find(rows,place)
		if stop:
			RunManager.marked.append(stop)
	RunManager.chalk.clear()
	for points: Array in data.chalk:
		var line := PackedVector2Array()
		for i: int in range(0,points.size()-1,2):
			line.append(Vector2(points[i],points[i+1]))
		RunManager.chalk.append(line)
	for key: String in DICE:
		RNG.get(key).state = String(data.dice[key]).to_int()
	GameState.echo = int(data.echo)
	GameState.met = GameState.counts(data.met,9999)
	return true

# Elias und seine Funde. Läuft nach GameState.apply_to, Talente und Waffe kommen also aus dem Fortschritt.
static func dress(town: OldTown, data: Dictionary) -> void:
	var hero := town.hero
	var build := town.build
	var saved: Dictionary = data.build
	build.active.assign(read_entries(build,saved.active))
	build.rebuild()
	build.note_finds()
	build.choices.assign(read_entries(build,saved.choices))
	build.queue.assign(saved.queue)
	# JSON macht aus der Seltenheit eine Kommazahl.
	build.asked = [] if saved.asked.is_empty() else saved.asked.slice(0,2)+[int(saved.asked[2])]
	build.charge = saved.charge
	build.kills = int(saved.kills)
	build.hits = int(saved.hits)
	build.powers.crow_hits = int(saved.crow_hits)
	for i: int in int(saved.crows):
		build.powers.crows.append({"node":null,"prey":null,"at":Vector2.ZERO,"angle":TAU*i/WildPowers.CROW_LIMIT})
	for what: String in saved.hoard:
		build.hoard[what] = float(saved.hoard[what])
	hero.health.maximum = maxi(1,int(data.hero.maximum))
	hero.health.current = clampi(int(data.hero.current),1,hero.health.maximum)
	hero.health.lives = int(data.hero.lives)
	hero.stats.power = data.hero.power
	hero.dash.charges = clampi(int(data.hero.dashes),0,hero.dash.maximum)

# Passt der Stand zu diesem Spiel und zu diesem Fortschritt?
static func usable(data: Dictionary) -> bool:
	if data.get("version") != VERSION or data.get("runs") != GameState.runs:
		return false
	for key: String in ["run","bag","dice","hero","build","met"]:
		if not data.get(key) is Dictionary:
			return false
	for key: String in ["rows","deeper","current","marked","chalk","stock","goods"]:
		if not data.get(key) is Array:
			return false
	if not data.run.has_all(RUN_KEYS) or not data.dice.has_all(DICE) or data.rows.is_empty() or typeof(data.get("echo")) not in [TYPE_INT,TYPE_FLOAT]:
		return false
	if not data.hero.has_all(["maximum","current","lives","power","dashes"]):
		return false
	if not data.build.has_all(["asked","active","choices","queue","charge","kills","hits","crow_hits","crows","hoard"]):
		return false
	for plan: Array in [data.rows,data.deeper]:
		for row: Variant in plan:
			if not row is Array or row.is_empty() or not row.all(sound):
				return false
	return true

# Ein Raum mit unbekanntem Gegner, Grundriss oder Typ ließe sich nicht betreten.
static func sound(saved: Variant) -> bool:
	if not saved is Dictionary or not saved.has_all(STOP_KEYS+["waves","roster","exits","jitter"]):
		return false
	if saved.kind not in KINDS or saved.area < 0 or saved.area >= MapGenerator.AREAS.size():
		return false
	if saved.layout < 0 or saved.layout >= MapGenerator.AREAS[int(saved.area)].names.size() or saved.waves.size() != saved.roster.size():
		return false
	for group: Array in saved.roster:
		for id: String in group:
			if not ResourceLoader.exists("res://data/enemies/%s.tres" % id):
				return false
	return true

static func write_plan(plan: Array[Array]) -> Array:
	var rows := []
	for depth: int in plan.size():
		var row := []
		for stop: MapGenerator.Stop in plan[depth]:
			var saved := {"jitter": [stop.jitter.x,stop.jitter.y], "waves": stop.plain[0] if stop.plain else stop.waves, "roster": stop.plain[1] if stop.plain else stop.roster,
				"exits": stop.exits.map(func(next: MapGenerator.Stop) -> int: return plan[depth+1].find(next))}
			for key: String in STOP_KEYS:
				saved[key] = stop.get(key)
			row.append(saved)
		rows.append(row)
	return rows

static func read_plan(saved: Array) -> Array[Array]:
	var plan: Array[Array] = []
	for row: Array in saved:
		var stops := []
		for source: Dictionary in row:
			var stop := MapGenerator.Stop.new()
			for key: String in STOP_KEYS:
				stop.set(key,type_convert(source[key],typeof(stop.get(key))))
			stop.jitter = Vector2(source.jitter[0],source.jitter[1])
			for wave: Array in source.waves:
				stop.waves.append(PackedInt32Array(wave))
			for group: Array in source.roster:
				stop.roster.append(PackedStringArray(group))
			stops.append(stop)
		plan.append(stops)
	for depth: int in plan.size()-1:
		for i: int in plan[depth].size():
			for next: float in saved[depth][i].exits:
				plan[depth][i].exits.append(plan[depth+1][int(next)])
	return plan

# Ein Raum auf der Karte als [Reihe, Spalte]. Der Kreuzgang davor hat die Reihe -1.
static func spot(stop: MapGenerator.Stop) -> Array:
	return [stop.depth,stop.lane]

static func find(plan: Array[Array], place: Array) -> MapGenerator.Stop:
	if place.size() == 2 and place[0] >= 0 and place[0] < plan.size():
		for stop: MapGenerator.Stop in plan[int(place[0])]:
			if stop.lane == int(place[1]):
				return stop
	return null

static func write_line(line: PackedVector2Array) -> Array:
	var points := []
	for point: Vector2 in line:
		points.append(snappedf(point.x,0.1))
		points.append(snappedf(point.y,0.1))
	return points

static func write_entry(entry: BuildManager.Entry) -> Dictionary:
	return {"item": entry.item.resource_path, "tier": entry.tier, "level": entry.level}

# Funde, die es im Spiel nicht mehr gibt, fallen weg.
static func read_entries(build: BuildManager, saved: Array) -> Array[BuildManager.Entry]:
	var found: Array[BuildManager.Entry] = []
	for source: Dictionary in saved:
		for item: BuildItem in build.catalog:
			if item.resource_path == source.item:
				var entry := BuildManager.Entry.new()
				entry.item = item
				entry.tier = clampi(int(source.tier),0,BuildManager.TIERS.size()-1)
				entry.level = int(source.level)
				found.append(entry)
	return found
