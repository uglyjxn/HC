extends Node

# Das Geläut: Schläge je Glocke, ihre Wirkung, die Geschenke zum Start, Zugabe der Bosse, Rekorde und Siegel.
var main: Node
var room: OldTown
var hero: Hunter
var failed := 0

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
		print("FEHLER: ",label)

func ring(strokes: Dictionary) -> void:
	GameState.bells.clear()
	GameState.bells.assign(strokes)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	GameState.pieces.append("bells")
	ropes()
	profile()
	dances()
	RunManager.pending_seed = 5
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	await frames(3)
	check(room.build.choices.is_empty() and RunManager.count("fuse") == 0,"Ohne Schläge kein Geschenk")
	foes()
	graves()
	ending()
	saving()
	gifts()
	await bosses()
	if failed == 0:
		print("PASS: strokes, old profile, dance, foes, graves, gifts, tricks, encores, records and seals")
	get_tree().quit(failed)

func ropes() -> void:
	check(GameState.modifiers.size() == 8 and GameState.modifiers.values().all(func(option: MetaOption) -> bool: return option.strokes.size() == 3),"Acht Glocken mit drei Schlägen")
	for i: int in 3:
		GameState.toggle("hunger")
		check(GameState.rung("hunger") == i+1 and GameState.points() == i+1,"Ein Schlag mehr")
	GameState.toggle("hunger")
	check(GameState.bells.is_empty(),"Danach schweigt sie")
	GameState.ring("broken",3)
	check(GameState.rung("broken") == 0,"Ohne Letzter Atemzug kein Gebrochener Morgen")
	GameState.ranks["breath"] = 2
	GameState.ring("broken",3)
	check(GameState.rung("broken") == 2,"Nur so viele Leben, wie er hat")
	GameState.ranks.clear()
	for id: String in UnlockMenu.BELLS:
		check(GameState.modifiers.has(id) and UnlockMenu.TALK.has(id) and ResourceLoader.exists("res://assets/unlock/%s.png" % id),"Bild und Spruch "+id)
	ring({})

# Alte Profile kennen nur an und aus, neue merken sich Schläge und Rekorde.
func profile() -> void:
	var before := SaveManager.path
	SaveManager.path = "res://.godot/peal_%d.json" % OS.get_process_id()
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string('{"version":2,"pieces":["clock","book","bells","spear","vane"],"memories":0,"runs":4,"wins":1,"best":3,"weapon":"spear","form":"vane","talents":{},"bells":["cold","iron"]}')
	file.close()
	GameState.load_profile()
	check(GameState.bells == {"cold":1,"iron":1} and GameState.records.is_empty() and GameState.worn() == "vane","Altes Profil")
	GameState.ring("cold",3)
	GameState.settle(0,false)
	check(GameState.records.is_empty() and GameState.topped == 0,"Niederlage zählt nicht")
	GameState.settle(0,true)
	check(GameState.records == {"vane":4} and GameState.topped == 4,"Rekord der Form")
	GameState.ring("cold",1)
	GameState.settle(0,true)
	check(GameState.records == {"vane":4} and GameState.topped == 0,"Schwächerer Sieg ändert nichts")
	GameState.load_profile()
	check(GameState.bells == {"cold":1,"iron":1} and GameState.records == {"vane":4},"Gespeichert")
	check([3,4,11,12,19,20].map(GameState.seal) == [0,1,1,2,2,3],"Siegel ab 4, 12 und 20")
	for suffix: String in ["",".bak"]:
		if FileAccess.file_exists(SaveManager.path+suffix):
			DirAccess.remove_absolute(SaveManager.path+suffix)
	SaveManager.path = before
	GameState.loaded = false
	GameState.pieces.assign(["bells"])
	GameState.weapon = "sabre"
	GameState.form = "base"
	GameState.runs = 0
	GameState.wins = 0
	GameState.records.clear()
	ring({})

# In jedem vierten, dritten oder zweiten normalen Kampf eine Elite, oben mit Namen.
func dances() -> void:
	for strokes: int in 4:
		ring({"dance":strokes} if strokes else {})
		for area: int in 3:
			var fights := 0
			var chosen := 0
			for saat: int in 20:
				RunManager.run_seed = saat
				RNG.reset(saat)
				var plan := MapGenerator.generate(area)
				RunManager.strike_up(plan)
				for row: Array in plan:
					for stop: MapGenerator.Stop in row:
						fights += int(stop.kind == "fight" and stop.depth > 1)
						chosen += int(stop.dance)
						if stop.dance:
							check(stop.kind == "fight" and (stop.champion() != null) == (area == 0) and stop.prize().ends_with(stop.spoil()),"Elite im Kampf")
			var share := float(chosen)/fights
			check(share == 0.0 if strokes == 0 else absf(share-1.0/(5-strokes)) < 0.04,"Anteil Totentanz %d: %.2f" % [strokes,share])
	ring({})

func foes() -> void:
	room.skip()
	room.build.choices.clear()
	for strokes: int in 4:
		ring({"hunger":strokes,"iron":strokes,"cold":strokes,"short":strokes})
		var plain := room.catalog["revenant"]
		var unit := room.spawn("revenant",Vector2.ZERO)
		check(unit.data.damage == roundi(plain.damage*(1+0.15*strokes)) and unit.health.armor == plain.armor+20*strokes,"Schaden und Rüstung %d" % strokes)
		room.enemies.erase(unit)
		unit.free()
		hero.health.maximum = 1000
		hero.health.current = 100
		room.build.heal(100)
		check(hero.health.current == 200-25*strokes,"Heilung %d" % strokes)
		check(RunManager.hours() == [540.0,540.0,480.0,420.0][strokes],"Zeit %d" % strokes)
	ring({})

func graves() -> void:
	for strokes: int in 4:
		ring({"restless":strokes})
		RunManager.bag.clear()
		var extra := 0
		for i: int in 12:
			var stop := MapGenerator.Stop.new()
			stop.waves.append(PackedInt32Array([0]))
			stop.roster.append(PackedStringArray(["revenant"]))
			RunManager.current = stop
			RunManager.settle_omens()
			extra += stop.waves.size()-1
			check(stop.waves.size() == stop.roster.size(),"Welle und Gegner passen")
		check(extra == [0,4,6,12][strokes],"Extrawellen %d: %d" % [strokes,extra])
	ring({})
	RunManager.bag.clear()
	RunManager.current = RunManager.rows[0][0]

# Ein Kampf mit Totentanz gibt seinen eigenen Lohn und den der Elite.
func ending() -> void:
	for below: bool in [false,true]:
		var stop := MapGenerator.Stop.new()
		stop.depth = 5
		stop.bonus = "Segen"
		stop.dance = true
		stop.waves.assign([PackedInt32Array([0,1]),PackedInt32Array([0,1])])
		stop.roster.assign([PackedStringArray(["revenant","revenant"]),PackedStringArray(["revenant" if below else "kuester","revenant"])])
		stop.exits = RunManager.current.exits if RunManager.current.exits else RunManager.rows[0][0].exits
		RunManager.current = stop
		RunManager.cleared = false
		room.enter()
		check(not room.strong(0,0) and room.strong(0,1) and not room.strong(1,1),"Elite vorn in der letzten Welle")
		var had := room.build.active.size()
		room.skip()
		check(not room.build.choices.is_empty() and room.build.shelf(room.build.choices[0].item) == "Segen","Lohn des Raums")
		check(room.build.queue == ["Augment"] if below else (room.build.queue.is_empty() and room.build.active.size() == had+1 and room.build.active[-1].item.title == "Totenglocke"),"Lohn der Elite")
		room.build.choices.clear()
		room.build.queue.clear()
	RunManager.current = RunManager.rows[0][0]

func saving() -> void:
	RunManager.rows[2][0].dance = true
	var data: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.usable(data) and NightSave.restore(data) and RunManager.rows[2][0].dance and not RunManager.rows[1][0].dance,"Totentanz im Spielstand")

func gifts() -> void:
	var build := room.build
	for case: Array in [[3,[]],[4,["Augment"]],[8,["Augment","Selten"]],[12,["Augment","Selten"]],[16,["Augment","Selten","Episch"]],[24,["Augment","Selten","Episch","Duo"]]]:
		var strokes := {}
		for i: int in case[0]:
			var id: String = GameState.modifiers.keys()[i/3]
			strokes[id] = strokes.get(id,0)+1
		ring(strokes)
		RunManager.clear_omens()
		build.active.clear()
		build.rebuild()
		room.unload()
		check(([] if build.choices.is_empty() else [case[1][0]]+build.queue) == case[1],"Geschenke ab %d" % case[0])
		check(RunManager.count("fuse") == int(case[0] >= 12) and RunManager.count("hook") == int(case[0] >= 12),"Ladungen ab %d" % case[0])
		for kind: String in case[1]:
			var least: int = {"Selten":1,"Episch":2}.get(kind,0)
			check(build.choices.size() == 3 and build.choices.all(func(entry: BuildManager.Entry) -> bool: return entry.item.slot == "Duo" if kind == "Duo" else (entry.tier >= least or entry.item.slot == "Duo")),"Auswahl "+kind)
			check(build.equip(build.choices[0],true),"Nehmen "+kind)
		check(build.choices.is_empty() and build.active.size() == case[1].size(),"Alles genommen")
	RunManager.base_memories = 100
	check(RunManager.payout() == 220,"5 % je Schlag")
	RunManager.base_memories = 0
	build.active.clear()
	build.rebuild()
	RunManager.clear_omens()

# Zwischenbosse nutzen ihren neuen Angriff, große Bosse spielen die Zugabe und lassen sich danach besiegen.
func bosses() -> void:
	ring({"wrath":3})
	hero.health.maximum = 100000
	for area: int in 3:
		if area > 0:
			main.menu.go_down(main,room,area)
		for kind: String in ["mini","boss"]:
			for row: Array in RunManager.rows:
				for stop: MapGenerator.Stop in row:
					if stop.kind == kind:
						RunManager.current = stop
			RunManager.cleared = false
			RunManager.foresight = false
			RunManager.ambush = false
			room.enter()
			room.clear_warnings()
			room.delay = 0
			room.wave = 0
			room.spawn_wave()
			var foe := room.boss
			if is_instance_valid(room.feud):
				room.feud.talking = false
			get_tree().paused = false
			main.process_mode = Node.PROCESS_MODE_ALWAYS
			foe.dozing = false
			check(foe.data.warning < room.catalog[RunManager.current.roster[0][0]].warning,"%s holt schneller aus" % foe.data.title)
			var kinds := {}
			var goal: PackedStringArray = foe.data.encore
			if kind == "mini":
				goal = [OldTown.TRICKS[RunManager.current.roster[0][0]]]
				check(foe.data.encore.is_empty(),"Zwischenboss ohne Zugabe")
			else:
				check(AttackPattern.marks(foe.data)[-1] == AttackPattern.ENCORE,"Zugabe bei 20 %")
				foe.health.current = roundi(foe.health.maximum*0.19)
				foe.health.armor = 0
			for i: int in 60*(14 if kind == "mini" else 45):
				hero.health.current = hero.health.maximum
				if foe.state == Revenant.State.ATTACK:
					kinds[foe.pattern.kind] = true
				if Array(goal).all(func(id: String) -> bool: return kinds.has(id)):
					break
				if foe.position.distance_to(hero.position) > 330:
					hero.position = foe.position+foe.position.direction_to(hero.position)*200
				await get_tree().physics_frame
			for id: String in goal:
				check(kinds.has(id),"%s: %s" % [foe.data.title,id])
			if kind == "boss":
				check(foe.pattern.phase == AttackPattern.acts(foe.data).size(),"%s in der Zugabe" % foe.data.title)
				check(foe.health.max_armor >= foe.health.maximum/10,"Rüstung zur Zugabe")
			foe.health.immune = 0
			foe.health.armor = 0
			foe.receive(99999,Vector2.ZERO)
			await frames(2)
			for unit: Revenant in room.enemies.duplicate():
				unit.receive(99999,Vector2.ZERO)
			await frames(2)
			check(RunManager.cleared,"%s besiegt" % kind)
			room.build.choices.clear()
			room.build.queue.clear()
	ring({})
