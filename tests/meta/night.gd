extends Node

# Laufende Nacht: sichern, über das Hauptmenü fortsetzen, alte und kaputte Stände, Ende der Nacht.

var main: Node
var town: OldTown

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func go(scene: String) -> void:
	get_tree().change_scene_to_file(scene)
	await arrive()

func arrive() -> void:
	await get_tree().scene_changed
	main = get_tree().current_scene
	town = main.get_node_or_null("Room") as OldTown
	await frames(2)

func snapshot() -> String:
	var data := NightSave.capture(town)
	# JSON trifft bei Kommazahlen die letzte Stelle nicht immer.
	data.hero.power = snappedf(data.hero.power,0.001)
	return JSON.stringify(data)

# Über das Pausemenü hinaus und mit „Fortsetzen“ wieder hinein.
func leave_and_continue() -> void:
	main.quit_run()
	await arrive()
	assert(main.name == "Title" and RunManager.current == null)
	assert(main.buttons[0].text == "Fortsetzen" and main.whereabouts().contains(", Raum "))
	main.start()
	await arrive()
	assert(town != null and get_tree().paused == main.builds.visible)

# Schließt den Raum ab und nimmt jede angebotene Auswahl.
func clear_room() -> void:
	town.skip()
	while not town.build.choices.is_empty():
		assert(town.build.equip(town.build.choices[0],true))
	await frames(1)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		var copy: Node = get_script().new()
		get_tree().root.add_child.call_deferred(copy)
		return
	SaveManager.path = "res://.godot/night_test_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	# Ein Fortschritt ohne laufende Nacht und führt in den Glockenturm.
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string('{"version":2,"pieces":["clock","book","spear","bells"],"memories":300,"runs":4,"wins":1,"best":0,"weapon":"spear","talents":{"blood":1,"breath":1},"bells":["restless"],"echo":3}')
	file.close()
	await go("res://scenes/title/title.tscn")
	assert(main.night.is_empty() and main.whereabouts() == "Zurück in den Glockenturm" and GameState.memories == 300)
	main.start()
	await arrive()
	assert(main.name == "ClockTower" and not FileAccess.file_exists(SaveManager.night_path()))
	RunManager.pending_seed = 7
	await go("res://scenes/main/old_town.tscn")
	assert(FileAccess.file_exists(SaveManager.night_path()))
	# Mitten im Kampf: Der Raum beginnt von vorn, mit dem Leben vom Eingang.
	var before := snapshot()
	var life := town.hero.health.current
	town.delay = 0.01
	await frames(4)
	assert(not town.enemies.is_empty() and not town.steady())
	town.hero.health.current -= 30
	RNG.combat.randi()
	await leave_and_continue()
	assert(snapshot() == before and town.hero.health.current == life and town.enemies.is_empty() and town.wave == 0)
	assert(town.hero.attack.weapon.returning and town.hero.health.maximum == 110 and town.hero.health.lives == 1)
	# Raum geschafft, Auswahl noch offen: Es liegen dieselben Karten da, die Türen sind auf.
	town.skip()
	await frames(2)
	assert(town.build.choices.size() == 3)
	before = snapshot()
	await leave_and_continue()
	assert(snapshot() == before and town.build.choices.size() == 3 and main.builds.visible)
	assert(RunManager.cleared and town.doors[0].unlocked and not town.lamp.lit)
	main.builds.choose(town.build.choices[0])
	await frames(2)
	assert(town.build.active.size() == 1 and town.build.queue.is_empty())
	RunManager.toggle_mark(RunManager.rows[3][0])
	RunManager.chalk.append(PackedVector2Array([Vector2(10,20),Vector2(30,40),Vector2(50.5,60)]))
	before = snapshot()
	await leave_and_continue()
	assert(snapshot() == before and RunManager.marked == [RunManager.rows[3][0]] and RunManager.chalk[0].size() == 3)
	# Nachtmarkt: Gekauftes bleibt gekauft.
	RunManager.gold = 500
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == "shop":
				RunManager.current = stop
	RunManager.cleared = false
	town.enter()
	town.goods = ["tonic","augment","power"]
	town.hero.health.current = 20
	main.station.open()
	main.station.choose("tonic")
	main.station.choose("augment")
	await frames(2)
	before = snapshot()
	await leave_and_continue()
	assert(snapshot() == before and town.stock == ["tonic","augment"] and RunManager.gold == 400 and town.hero.health.current == 55)
	town.build.equip(town.build.choices[0],true)
	main.station.open()
	assert(not main.station.actions.has("tonic") and main.station.actions.has("power"))
	main.station.hide()
	main.sync_pause()
	# Eine ganze Nacht: Jeder Raum übersteht den Weg über die Datei, je Gebiet auch über das Menü.
	RunManager.pending_seed = 13
	RunManager.begin()
	town.enter()
	var kinds := {}
	var total := MapGenerator.offset(MapGenerator.AREAS.size())
	for room: int in total:
		var stop := RunManager.current
		before = snapshot()
		assert(SaveManager.load_night().current == JSON.parse_string(before).current)
		assert(NightSave.restore(JSON.parse_string(before)))
		assert(snapshot() == before,"Raum %d" % room)
		if not kinds.has([stop.area,stop.kind]):
			kinds[[stop.area,stop.kind]] = true
			await leave_and_continue()
			assert(snapshot() == before,"Fortsetzen in Raum %d" % room)
			assert(RunManager.reached() == room and RunManager.area() == stop.area)
		if room == total-1:
			break
		await clear_room()
		assert(not RunManager.routes().is_empty() and RunManager.advance(RunManager.routes()[0]))
		if room == 4:
			RunManager.sorrow = 3
			RunManager.toast = true
		town.enter()
	assert(kinds.has([1,"boss"]) and kinds.has([2,"boss"]))
	# Sieg: abgerechnet wird genau einmal, danach gibt es keine Nacht mehr.
	var runs := GameState.runs
	town.skip()
	await frames(2)
	assert(main.get_node("Result").visible and GameState.runs == runs+1 and GameState.wins == 2)
	assert(not FileAccess.file_exists(SaveManager.night_path()))
	# Aufgeben beendet die Nacht ebenfalls.
	await go("res://scenes/main/old_town.tscn")
	var leftover := NightSave.capture(town)
	main.finish_run(false)
	assert(not FileAccess.file_exists(SaveManager.night_path()))
	# Ein Rest aus einer schon abgerechneten Nacht oder eine kaputte Datei führt in den Glockenturm.
	assert(SaveManager.save_night(leftover) and SaveManager.load_night().is_empty())
	leftover.runs = GameState.runs
	assert(SaveManager.save_night(leftover) and not SaveManager.load_night().is_empty())
	leftover.rows[0][0].roster = [["gibt_es_nicht"]]
	assert(SaveManager.save_night(leftover) and SaveManager.load_night().is_empty())
	file = FileAccess.open(SaveManager.night_path(),FileAccess.WRITE)
	file.store_string("kaputt")
	file.close()
	await go("res://scenes/title/title.tscn")
	assert(main.night.is_empty())
	main.start()
	await arrive()
	assert(main.name == "ClockTower")
	# Neues Spiel legt auch die laufende Nacht beiseite.
	await go("res://scenes/main/old_town.tscn")
	assert(town.keep())
	await go("res://scenes/title/title.tscn")
	main.new_game()
	main.confirm()
	assert(GameState.runs == 0 and not FileAccess.file_exists(SaveManager.night_path()))
	await arrive()
	assert(main.name == "ClockTower")
	var old := SaveManager.path.get_basename()
	for path: String in [SaveManager.path,SaveManager.path+".bak",old+"_alt.json",old+"_alt_nacht.json"]:
		assert(DirAccess.remove_absolute(path) == OK)
	print("PASS: night save resume fight choice shop map whole night victory give up broken new game")
	get_tree().quit()
