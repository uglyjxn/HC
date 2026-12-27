extends Node

# Zwischenboss auf jedem Weg, Eliten mit eigenen Angriffen und die Trophäen, die sie hergeben.
var room: OldTown
var hero: Hunter
var build: BuildManager
var failed := 0

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
		print("FEHLER: ",label)

func _ready() -> void:
	maps()
	carriage()
	RunManager.pending_seed = 7
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	hero = room.hero
	build = room.build
	await frames(3)
	for id: String in ["kuester","laternenfrau","sargtraeger","nachtmahr"]:
		await champion(id)
	await sexton()
	await lantern()
	await lid()
	await shade()
	saving()
	if failed == 0:
		print("PASS: every way meets the lair, champions fight and lose, trophies strike, stack and save")
	get_tree().quit(failed)

# Zählt je Raum, wie viele Zwischenbosse auf dem dünnsten und dem vollsten Weg liegen.
func maps() -> void:
	var seen: Dictionary[String,int] = {}
	for saat: int in 60:
		RNG.reset(saat)
		for area: int in 3:
			var plan := MapGenerator.generate(area)
			var lairs := {}
			for row: Array in plan:
				for stop: MapGenerator.Stop in row:
					lairs[stop] = lairs.get(stop,0)+int(stop.kind == "mini")
					for next: MapGenerator.Stop in stop.exits:
						check(lairs.get(next,lairs[stop]) == lairs[stop],"Wege treffen gleich oft auf den Zwischenboss")
						lairs[next] = lairs[stop]
					if stop.kind == "mini":
						check(stop.lure() == "Selten" and stop.prize().contains("ab Selten"),"Lohn des Zwischenbosses")
					if stop.kind != "elite":
						check(stop.champion() == null,"Nur Eliteräume haben eine Elite")
					elif area == 0:
						var foe := stop.champion()
						check(foe != null and stop.title() == foe.alias and stop.prize().contains(foe.trophy.title) and foe.trophy.icon != null,"Elite an der Tür")
						if foe:
							seen[foe.alias] = seen.get(foe.alias,0)+1
					else:
						check(stop.lure() in ["Augment","Selten"],"Unten bleibt das Augment")
			check(plan[-1].all(func(stop: MapGenerator.Stop) -> bool: return lairs[stop] == 1),"Genau ein Zwischenboss je Weg")
	check(seen.size() == 4 and seen.values().min()*2 > seen.values().max(),"Alle vier Eliten gleich oft %s" % seen)

# Die Kutsche überspringt eine Reihe, aber nie den Zwischenboss.
func carriage() -> void:
	RunManager.pending_seed = 3
	RunManager.begin()
	var lair := MapGenerator.LAST-MapGenerator.LAIR
	while RunManager.current.depth < lair-1:
		RunManager.current = RunManager.current.exits[0]
	RunManager.ride = true
	check(RunManager.routes().all(func(stop: MapGenerator.Stop) -> bool: return stop.kind == "mini") and not RunManager.omens().is_empty(),"Kutsche hält am Zwischenboss")
	RunManager.cleared = true
	check(RunManager.advance(RunManager.routes()[0]) and RunManager.ride,"Fahrt bleibt offen")
	RunManager.cleared = true
	check(RunManager.advance(RunManager.routes()[0]) and RunManager.current.depth == lair+2 and not RunManager.ride,"Fahrt dahinter")
	RunManager.clear_omens()

func empty() -> void:
	for unit: Revenant in room.enemies.duplicate():
		room.enemies.erase(unit)
		unit.cancel_preview()
		unit.free()
	for child: Node in hero.get_parent().get_children():
		if child is BellWave or child is CoffinLid or child is MareShade or child is EnemyProjectile:
			child.free()
	room.clear_warnings()
	room.delay = 0
	RunManager.cleared = false

func visit(id: String) -> void:
	empty()
	var stop := MapGenerator.Stop.new()
	stop.kind = "elite"
	stop.depth = 5
	stop.bonus = "Trophäe"
	stop.waves.assign([PackedInt32Array([0,1]),PackedInt32Array([0,1,2])])
	stop.roster.assign([PackedStringArray(["revenant","revenant"]),PackedStringArray([id,"revenant","revenant"])])
	stop.exits = RunManager.current.exits
	RunManager.current = stop
	room.enter()

# Ein ganzer Raum: Die Elite kommt in der letzten Welle, trifft mit jedem ihrer Angriffe und gibt ihre Kraft her.
func champion(id: String) -> void:
	visit(id)
	room.delay = 0
	room.spawn_wave()
	check(room.enemies.all(func(unit: Revenant) -> bool: return not unit.data.elite),"%s: erste Welle ohne Elite" % id)
	empty()
	room.delay = 0
	room.spawn_wave()
	var foe := room.enemies[0]
	var data := foe.data
	check(data.elite and data.alias != "" and foe.health.maximum == data.life and room.enemies[1].data.elite == false,"%s: steht vorn" % id)
	for unit: Revenant in room.enemies.slice(1):
		room.enemies.erase(unit)
		unit.free()
	foe.dozing = false
	hero.position = room.spots[0]+Vector2(0,150)
	foe.position = room.spots[0]
	var kinds := {}
	for half: int in 2:
		# Zweite Runde mit halbem Leben, dann greifen sie doppelt an.
		foe.health.armor = 0
		foe.health.current = foe.health.maximum if half == 0 else foe.health.maximum/2
		for i: int in 60*7:
			hero.health.current = hero.health.maximum
			hero.push = Vector2.ZERO
			if foe.state == Revenant.State.ATTACK:
				kinds[foe.pattern.kind] = true
			await get_tree().physics_frame
	for kind: String in data.patterns:
		check(kinds.has(kind),"%s greift mit %s an" % [data.alias,kind])
	check(not room.unscathed,"%s trifft" % data.alias)
	var level := build.owned(data.trophy).level if build.owned(data.trophy) else 0
	foe.receive(9999,Vector2.ZERO)
	await frames(3)
	check(RunManager.waiting,"%s lässt etwas zurück" % data.alias)
	room.take_reward()
	check(RunManager.cleared and build.owned(data.trophy) and build.owned(data.trophy).level == level+1 and build.choices.is_empty(),"%s gibt die Trophäe" % data.alias)
	check(BuildManager.shelf(data.trophy) == "Trophäe" and not RunManager.finds.has(BuildManager.key(data.trophy)),"Trophäe ist kein Segen")
	await frames(60)
	check(hero.get_parent().get_children().all(func(child: Node) -> bool: return not (child is CoffinLid or child is MareShade or (child is LanternLight and child.tone == LanternLight.FOE))),"%s räumt auf" % data.alias)

# Nur diese eine Trophäe, dazu Übungsgegner.
func only(id: String, places: Array[Vector2]) -> Array[Revenant]:
	empty()
	build.active.clear()
	build.hoard.clear()
	build.rebuild()
	build.executor.reset_room()
	build.claim_trophy(load("res://data/trophies/%s.tres" % id))
	hero.position = room.spots[0]
	hero.facing = Vector2.RIGHT
	hero.stats.crit = 0
	var units: Array[Revenant] = []
	for place: Vector2 in places:
		var unit := room.spawn("revenant",hero.position+place)
		unit.health.setup(5000)
		unit.stagger(60)
		units.append(unit)
	return units

func lost(unit: Revenant) -> int:
	return 5000-unit.health.current

func sexton() -> void:
	var units: Array[Revenant] = await only("grave_bell",[Vector2(60,0),Vector2(200,0),Vector2(700,0)])
	build.trophies.tolled = false
	build.strike(units[0],10,Vector2.ZERO,"attack",0)
	await frames(60)
	check(lost(units[1]) == 0,"Glocke nur beim Schlusshieb")
	build.strike(units[0],10,Vector2.ZERO,"attack",2)
	build.strike(units[1],10,Vector2.ZERO,"attack",2)
	await frames(60)
	check(lost(units[0]) == 20 and lost(units[1]) > 40 and lost(units[1]) < 70 and lost(units[2]) == 0,"Druckwelle trifft einmal und nur in Reichweite")

func lantern() -> void:
	var units: Array[Revenant] = await only("wisp_lantern",[Vector2(200,0)])
	units[0].dozing = false
	await frames(150)
	var one := lost(units[0])
	check(one > 0 and build.trophies.lamps.size() == 1,"Licht schießt")
	for i: int in 9:
		build.trophies.triumph()
	await frames(150)
	check(build.trophies.lamps.size() == 10 and lost(units[0]) > one*5 and build.collected(build.active[0].item) == "Lichter: 10","Mehr Lichter ohne Grenze")

func lid() -> void:
	var units: Array[Revenant] = await only("coffin_lid",[Vector2(80,0),Vector2(220,60)])
	for i: int in 3:
		build.strike(units[0],10,Vector2.ZERO,"attack",0)
	check(build.powers.missiles.is_empty(),"Deckel erst beim vierten Treffer")
	build.strike(units[0],10,Vector2.ZERO,"attack",0)
	check(build.powers.missiles.size() == 1,"Deckel fliegt")
	await frames(170)
	check(lost(units[0])+lost(units[1]) == 40+4*32 and lost(units[1]) >= 64,"Deckel springt viermal %d %d" % [lost(units[0]),lost(units[1])])

func shade() -> void:
	var units: Array[Revenant] = await only("night_shade",[Vector2(60,0),Vector2(500,0)])
	build.executor.fire("dash",hero)
	check(lost(units[0]) == 0,"Schatten wartet")
	await frames(40)
	check(lost(units[0]) == 55 and lost(units[1]) == 0,"Schatten platzt")
	var item := load("res://data/trophies/night_shade.tres") as BuildItem
	for i: int in 9:
		build.claim_trophy(item)
	check(build.active.size() == 1 and build.active[0].level == 10 and is_equal_approx(build.stat("night_shade"),55*5.5),"Stapelt ohne Grenze")

func saving() -> void:
	RunManager.current = RunManager.rows[0][0]
	var data: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.usable(data) and NightSave.restore(data),"Nacht lässt sich fortsetzen")
	var found := NightSave.read_entries(build,data.build.active)
	check(found.size() == 1 and found[0].level == 10 and found[0].item.slot == "Trophäe","Trophäe im Spielstand")
	# Kein Angebot zieht je eine Trophäe, das des Zwischenbosses nichts Gewöhnliches.
	for kind: String in ["Segen","Stufe","Augment","Selten"]:
		for i: int in 40:
			build.offer(kind)
			check(build.choices.all(func(entry: BuildManager.Entry) -> bool: return entry.item.slot != "Trophäe" and (kind != "Selten" or entry.tier >= 1 or entry.item.slot == "Duo")),"Angebot "+kind)
	build.choices.clear()
