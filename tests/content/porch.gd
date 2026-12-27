extends Node

# Kreuzgang: Jede Nacht beginnt dort ohne Gegner, eine von zwei Gaben ist frei, danach geht das Tor auf.
# Dazu Sichern und Fortsetzen, die Münze aus dem Brunnen, Geläut und Kutsche.
var main: Node
var room: OldTown
var failed := 0

func check(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
		push_error("FEHLT: "+what)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

# Eine frische Nacht aus dem Hof heraus.
func start(saat: int, area := 0) -> void:
	if main:
		main.free()
	get_tree().paused = false
	RunManager.pending_seed = saat
	RunManager.pending_area = area
	RunManager.pending_porch = true
	await begin()

func begin() -> void:
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	await frames(2)

func press(at: Vector2) -> void:
	room.hero.position = at
	Input.action_press("interact")
	await frames(2)
	Input.action_release("interact")
	await frames(2)

# Durch das Tor: Elias geht erst hinaus, dann beginnt der nächste Raum.
func pass_gate() -> void:
	await press(room.layout.get_node("Door1").position+Vector2(0,40))
	await frames(20)

func reachable(at: Vector2) -> bool:
	var cell := func(p: Vector2) -> Vector2i: return Vector2i((p/room.paths.cell_size).round())
	return not room.paths.is_point_solid(cell.call(at)) and not room.paths.get_id_path(cell.call(room.hero.position),cell.call(at)).is_empty()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await start(18800217)
	var first: MapGenerator.Stop = RunManager.rows[0][0]
	check(RunManager.current.kind == "porch" and room.layout.scene_file_path.ends_with("gang.tscn"),"Nacht beginnt im Kreuzgang")
	check(RunManager.routes() == [first] and not first.visited and RunManager.reached() == 0,"erster Raum dahinter")
	check(room.gifts.size() == 2 and room.doors.size() == 1 and not room.doors[0].unlocked,"zwei Gaben, Tor zu")
	var gate: Vector2 = room.layout.get_node("Door1").position
	check(room.doors[0].position == gate and gate.y < room.hero.position.y,"Tor am Ende des Gangs")
	for spot: Vector2 in [room.gifts[0].position,room.gifts[1].position,gate+Vector2(0,60)]:
		check(reachable(spot),"Weg zu %s" % spot)
	await frames(180)
	check(room.enemies.is_empty() and room.warnings.is_empty() and room.wave == 0 and not RunManager.cleared,"keine Gegner")
	await press(gate+Vector2(0,40))
	check(RunManager.current.kind == "porch","Tor bleibt ohne Gabe zu")
	# Nicht gewählt: Die Nacht setzt im Gang fort.
	var saved: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.restore(saved) and RunManager.current.kind == "porch" and RunManager.current.exits == [RunManager.rows[0][0]],"Fortsetzen im Gang")
	RunManager.resumed = saved
	main.free()
	await begin()
	check(room.gifts.size() == 2 and not RunManager.cleared,"beide Gaben noch da")
	# Segen nehmen: genau eine Karte, keine Erinnerungen, die zweite Gabe ist weg.
	await press(room.gifts[0].position)
	check(room.build.choices.size() == 1 and BuildManager.shelf(room.build.choices[0].item) == "Segen" and main.builds.visible,"ein Segen")
	check(RunManager.cleared and RunManager.base_memories == 0 and room.doors[0].unlocked and not room.build.can_reroll(),"Tor auf, nichts sonst")
	saved = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	var card := room.build.choices[0].item
	RunManager.resumed = saved
	check(NightSave.restore(saved),"Stand mit offener Karte")
	main.free()
	get_tree().paused = false
	await begin()
	check(room.build.choices.size() == 1 and room.build.choices[0].item == card and room.doors[0].unlocked,"dieselbe Karte nach dem Fortsetzen")
	main.builds.choose(room.build.choices[0])
	await frames(2)
	check(room.build.active.size() == 1 and not get_tree().paused,"Segen getragen")
	await press(room.gifts[1].position)
	check(room.build.choices.is_empty() and room.build.active.size() == 1,"nur eine Gabe")
	await pass_gate()
	check(RunManager.current == RunManager.rows[0][0] and RunManager.current.visited and not RunManager.cleared and RunManager.reached() == 0,"weiter in den ersten Raum")
	check(room.gifts.is_empty() and room.delay > 0,"dort beginnt der Kampf")
	# Augment: passt zur Waffe, Zufall je Nacht verschieden.
	var seen := {}
	for saat: int in 5:
		await start(saat)
		await press(room.gifts[1].position)
		var item := room.build.choices[0].item
		seen[item] = true
		check(room.build.choices.size() == 1 and item.slot == "Augment" and item.fits(room.hero.attack.weapon),"ein Augment")
	check(seen.size() > 1,"nicht immer dasselbe Augment")
	# Alle Gaben sind sofort brauchbar.
	for i: int in 200:
		for kind: String in ["Segen","Augment"]:
			room.build.prepare_gift(kind)
			check(room.build.prepared.size() == 1 and room.build.useful(room.build.prepared[0].item) and room.build.prepared[0].item.slot != "Duo","brauchbar")
	# Münze im Brunnen: Der Segen kommt von diesem Gott, ein Augment verbraucht sie nicht.
	for i: int in 2:
		GameState.patron = "Veles"
		await start(20+i)
		await press(room.gifts[i].position)
		check(RunManager.favor == ("" if i == 0 else "Veles") and (i == 1 or room.build.choices[0].item.patron == "Veles"),"Münze")
	# Kutsche: Erst ihr Fund, dann die Gabe, dahinter das spätere Gebiet.
	await start(4,1)
	check(RunManager.current.kind == "porch" and RunManager.area() == 1 and RunManager.current.exits[0].area == 1 and room.layout.scene_file_path.ends_with("gang.tscn"),"Kutsche hält am Kreuzgang")
	check(not room.build.choices.is_empty(),"Fund der Fahrt")
	saved = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.restore(saved) and RunManager.current.kind == "porch" and RunManager.area() == 1,"Fortsetzen nach der Fahrt")
	RunManager.resumed = saved
	main.free()
	get_tree().paused = false
	await begin()
	check(not room.build.choices.is_empty(),"Fund der Fahrt liegt noch da")
	while not room.build.choices.is_empty():
		room.build.equip(room.build.choices[0],true)
	await frames(2)
	check(not RunManager.cleared,"Gabe steht noch aus")
	await press(room.gifts[0].position)
	check(room.build.choices.size() == 1 and RunManager.cleared,"Gabe nach der Fahrt")
	room.build.equip(room.build.choices[0],true)
	await frames(2)
	await pass_gate()
	check(RunManager.reached() == 13 and room.layout.scene_file_path.contains("catacombs"),"weiter in die Katakomben")
	# Geläut: Seine Geschenke kommen zuerst, Kurze Nacht läuft erst hinter dem Tor.
	GameState.bells.assign({"short":3,"wrath":3,"hunger":2})
	await start(9)
	check(GameState.points() >= 8 and room.build.choices.size() == 3,"Geschenk des Geläuts")
	while not room.build.choices.is_empty():
		room.build.equip(room.build.choices[0],true)
	var left := RunManager.remaining
	await frames(30)
	check(RunManager.remaining == left and not RunManager.cleared and room.gifts.size() == 2,"Uhr steht im Kreuzgang")
	GameState.bells.clear()
	if failed == 0:
		print("PASS: porch gifts save well coach peal")
	get_tree().quit(failed)
