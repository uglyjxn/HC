extends Node

# Balance-Werkzeug (F2): Werte wirken, bleiben gespeichert, lassen sich weitergeben, und ein Raum lässt sich neu starten.
var room: OldTown
var main: Node
# Ein Fehler bricht nur courtyard ab, nicht den ganzen Test.
var courtyard_done := false

func frames(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame

func start() -> void:
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	room.hero.health.invincible = true

func visit(kind: String) -> void:
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == kind and stop.depth >= 4:
				RunManager.current = stop
				RunManager.cleared = false
				room.enter()
				return

# Im Hof öffnet F2 dasselbe Fenster. Ziffern im Zahlenfeld öffnen keine Station, der neue Schaden gilt sofort am Skelett.
func courtyard() -> void:
	main.free()
	get_tree().paused = false
	var tower: Node = load("res://scenes/hub/clock_tower.tscn").instantiate()
	GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	add_child(tower)
	await frames(5)
	while tower.showing:
		await frames(5)
	await press(KEY_F2)
	var balance: BalanceMenu = tower.balance
	assert(balance.visible and not balance.again.visible and not tower.hero.is_physics_processing())
	for index: int in Tuning.TABS.size()+BalanceMenu.EXTRA.size():
		balance.turn_to(index)
	await press(KEY_1)
	assert(balance.visible and not tower.panel.visible)
	Tuning.put("power",2.0)
	Tuning.put("start",200)
	await press(KEY_F2)
	assert(not balance.visible and tower.hero.is_physics_processing() and tower.hero.health.maximum >= 200)
	var dummy := tower.built.dummy as TrainingDummy
	dummy.receive(10,Vector2.ZERO)
	assert(dummy.total == 20)
	assert(FileAccess.file_exists(Tuning.path()))
	DirAccess.remove_absolute(Tuning.path())
	Tuning.reset()
	courtyard_done = true

func press(code: Key) -> void:
	var key := InputEventKey.new()
	key.physical_keycode = code
	key.keycode = code
	key.pressed = true
	Input.parse_input_event(key)
	for i: int in 3:
		await get_tree().process_frame
	await frames(5)

func _ready() -> void:
	SaveManager.path = "res://.godot/balance_%d.json" % OS.get_process_id()
	Tuning.reset()
	assert(Tuning.changes() == 0)
	# Jeder Regler gehört in genau einen Reiter, jeder Standard liegt im Bereich.
	var seen: Array = []
	for entry: Array in Tuning.TABS:
		seen.append_array(entry[1])
	assert(seen.size() == Tuning.ROWS.size() and Tuning.ROWS.keys().all(func(key: String) -> bool: return seen.count(key) == 1 and Tuning.ROWS[key][1] >= Tuning.ROWS[key][2] and Tuning.ROWS[key][1] <= Tuning.ROWS[key][3]))
	RunManager.pending_seed = 18800217
	start()
	visit("fight")
	var stop := RunManager.current
	var plain := stop.waves.map(func(wave: PackedInt32Array) -> int: return wave.size())
	var types := stop.roster.duplicate()
	assert(stop.plain.is_empty())
	# Doppelt so viele, eine Welle mehr. Schützen und Einzelgänger bleiben begrenzt, jeder hat einen Platz.
	Tuning.put("foes",2.0)
	Tuning.put("waves",1)
	Tuning.put("shooters",1)
	room.enter()
	assert(stop.waves.size() == plain.size()+1 and stop.roster.size() == stop.waves.size())
	assert(stop.waves[-1].size() == plain[-1]*2)
	for turn: int in stop.waves.size():
		var group := stop.roster[turn]
		assert(group.size() == stop.waves[turn].size() and Array(group).filter(func(id: String) -> bool: return id in MapGenerator.SHOOTERS).size() <= 1)
		for slot: int in stop.waves[turn]:
			assert(slot < room.spots.size())
	await frames(60)
	assert(room.enemies.size() == stop.waves[0].size())
	# Gesichert werden die ursprünglichen Wellen, sonst zählte der Regler nach dem Laden doppelt.
	var saved := NightSave.write_plan(RunManager.rows)
	assert(saved[stop.depth].any(func(place: Dictionary) -> bool: return place.lane == stop.lane and place.waves.size() == plain.size()))
	# Ganz große Wellen finden auch Platz.
	Tuning.put("waves",0)
	Tuning.put("foes",4.0)
	Tuning.put("crowd",40)
	room.enter()
	await frames(60)
	assert(room.enemies.size() == mini(40,plain[0]*4))
	Tuning.reset()
	room.enter()
	assert(stop.waves.map(func(wave: PackedInt32Array) -> int: return wave.size()) == plain and stop.roster == types)
	# Einzelner Gegner und Regler für alle rechnen aufeinander.
	Tuning.put_trait("revenant","life",100)
	Tuning.put_trait("revenant","armor",30)
	Tuning.put("life0",1.5)
	Tuning.put("damage",2.0)
	Tuning.put("warning",0.5)
	Tuning.put("life_elite",3.0)
	Tuning.put("life_boss",0.5)
	var foe := room.spawn("revenant",Vector2.ZERO)
	assert(foe.health.maximum == 150 and foe.health.armor == 30 and foe.data.damage == 30 and is_equal_approx(foe.data.warning,0.28))
	assert(room.catalog["revenant"].life == 68)
	assert(room.spawn("revenant",Vector2.ZERO,true).health.maximum == 450)
	assert(room.spawn("sargtraeger",Vector2.ZERO).health.maximum == 2340)
	assert(room.spawn("church_grim",Vector2.ZERO).health.maximum == 1000)
	# Treffer auf Gegner und Lohn.
	Tuning.put("power",2.0)
	foe.health.setup(500)
	foe.receive(10,Vector2.ZERO)
	assert(foe.health.current == 480)
	Tuning.put("gold",1.5)
	Tuning.put("prices",2.0)
	assert(RunManager.purse() == 60 and RunManager.price(45) == 90)
	# Weitergeben: Text hin und zurück, Unsinn ändert nichts, Grenzen gelten.
	var text := Tuning.write()
	var count := Tuning.changes()
	Tuning.reset()
	assert(Tuning.read(text) and Tuning.changes() == count and Tuning.value("gold") == 1.5 and Tuning.trait_of("revenant","life") == 100)
	assert(not Tuning.read("Hallo") and not Tuning.read("{\"werte\":3}") and Tuning.changes() == count)
	assert(Tuning.read("{\"werte\":{\"foes\":99,\"quatsch\":1},\"gegner\":{\"niemand\":{\"life\":3}}}") and Tuning.value("foes") == 4.0 and Tuning.changes() == 1)
	# Ohne Profil bleibt die Festplatte unberührt, mit Profil kommt der Stand wieder.
	Tuning.store()
	assert(not FileAccess.file_exists(Tuning.path()))
	GameState.loaded = true
	Tuning.store()
	Tuning.reset()
	Tuning.restore()
	assert(Tuning.value("foes") == 4.0)
	GameState.loaded = false
	DirAccess.remove_absolute(Tuning.path())
	# F2 öffnet und schließt, das Spiel steht so lange. Jeder Reiter lässt sich zeigen, Schieber und Zahlenfeld schreiben den Wert.
	Tuning.reset()
	var key := InputEventKey.new()
	key.physical_keycode = KEY_F2
	key.pressed = true
	Input.parse_input_event(key)
	await get_tree().process_frame
	await get_tree().process_frame
	assert(main.balance.visible and get_tree().paused)
	for index: int in Tuning.TABS.size()+BalanceMenu.EXTRA.size():
		main.balance.turn_to(index)
	main.balance.choose("wassermann")
	assert(Tuning.changes() == 0)
	main.balance.turn_to(0)
	var bars: Array = main.balance.page.get_children().filter(func(item: Node) -> bool: return item is HSlider)
	bars[0].value = 1.5
	assert(Tuning.value("foes") == 1.5)
	var fields: Array = main.balance.page.get_children().filter(func(item: Node) -> bool: return item is LineEdit)
	fields[0].grab_focus()
	fields[0].text = "225"
	main.balance.close()
	assert(Tuning.value("foes") == 2.25 and not get_tree().paused)
	# Raum neu starten: Leben und Gold vom Eingang, aber mit den neuen Werten.
	Tuning.reset()
	visit("fight")
	RunManager.gold = 7
	visit("fight")
	room.hero.health.current = 12
	RunManager.gold = 500
	room.build.choices.clear()
	Tuning.put("foes",2.0)
	assert(room.rewind())
	main.free()
	start()
	assert(RunManager.gold == 7 and room.hero.health.current == 100 and RunManager.current.kind == "fight")
	assert(RunManager.current.waves[0].size() == plain[0]*2 and not room.entry.is_empty())
	# Die Messung hält den Kampf fest.
	Tuning.fights.clear()
	await frames(80)
	room.hero.health.invincible = false
	room.hero.health.immune = 0
	room.hero.receive(9,Vector2.ZERO)
	room.skip()
	assert(Tuning.fights.size() == 1 and Tuning.fights[0].toll >= 9 and Tuning.fights[0].foes == plain[0]*2 and Tuning.fights[0].time > 0)
	Tuning.reset()
	await courtyard()
	assert(courtyard_done)
	print("PASS: tuning scales waves and foes, saves originals, round trips, menu works in night and courtyard, room restarts")
	get_tree().quit()
