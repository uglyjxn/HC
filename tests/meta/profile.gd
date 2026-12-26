extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

# Aus dem Kreuzgang in den ersten Raum, ohne eine Gabe zu nehmen.
func leave_porch(town: OldTown) -> void:
	assert(RunManager.current.kind == "porch" and town.gifts.size() == 2)
	town.skip()
	assert(town.build.choices.is_empty() and RunManager.base_memories == 0 and RunManager.advance(town.doors[0].target))
	town.enter()

# Zeile wählen und auslösen, wie mit Tastatur oder Gamepad.
func act(tower: Node, key: String) -> void:
	tower.panel.rows[key].grab_focus()
	tower.panel.rows[key].pressed.emit()

# Alles im Hof, ohne es einzeln vorzuführen. Die Aufträge für Erinnerungen gelten als erledigt.
func furnish(tower: Node) -> void:
	Ledger.open_all()
	GameState.fresh.clear()
	for id: String in Ledger.TASKS:
		GameState.deeds["task_"+id] = Ledger.TASKS[id].goal
	for id: String in tower.STATIONS:
		tower.place(id,1.0)

func click(at: Vector2) -> void:
	for down: bool in [true,false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = get_tree().root.get_final_transform() * at
		event.global_position = event.position
		event.pressed = down
		Input.parse_input_event(event)
		Input.flush_buffered_events()
	await get_tree().process_frame

func return_to_tower(main: Node) -> void:
	var event := InputEventAction.new()
	event.action = &"interact"
	event.pressed = true
	main._unhandled_input(event)
	await get_tree().scene_changed
	assert(get_tree().current_scene.name == "ClockTower")
	assert(not get_tree().paused and RunManager.gold == 0 and RunManager.rows.is_empty())

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var folder := "user://" if "--user-test" in OS.get_cmdline_user_args() else "res://.godot/"
	SaveManager.path = folder+"meta_test_%d_%d.json" % [OS.get_process_id(),Time.get_ticks_usec()]
	assert(not FileAccess.file_exists(SaveManager.path))
	await get_tree().process_frame
	var tower := preload("res://scenes/hub/clock_tower.tscn").instantiate()
	get_tree().root.add_child(tower)
	get_tree().current_scene = tower
	await frames(2)
	assert(GameState.memories == 0 and GameState.talents.size() == 7 and GameState.modifiers.size() == 8)
	GameState.toggle("short")
	assert(GameState.bells.is_empty())
	# Am ersten Abend steht nur das Tor offen.
	assert(tower.stations() == ["gate"])
	tower.open("clock")
	assert(not tower.panel.visible)
	furnish(tower)
	assert(tower.stations().size() == 7)
	tower.open("clock")
	act(tower,"blood")
	assert(GameState.level("blood") == 0)
	tower.close()
	tower.open("rack")
	# Durchblättern lädt keine Clips, sonst ruckelt die Rüstkammer.
	for id: String in tower.panel.rows:
		tower.panel.rows[id].grab_focus()
		await frames(2)
		var data: WeaponData = tower.panel.weapon(id)
		assert(data.clips == "" or not ResourceLoader.has_cached(data.clips))
	act(tower,"spear")
	tower.close()
	# Der FPS-Schalter wirkt sofort in jeder Szene.
	for shown: bool in [true,false]:
		SettingsMenu.values = SettingsMenu.DEFAULTS.duplicate()
		SettingsMenu.values["fps"] = shown
		await frames(2)
		assert(FrameRate.visible == shown)
	tower.open("bells")
	tower.close()
	tower.open("gate")
	await get_tree().scene_changed
	var main := get_tree().current_scene
	var town := main.get_node("Room") as OldTown
	main.hitstop_enabled = false
	leave_porch(town)
	await frames(55)
	assert(town.hero.attack.weapon.returning)
	town.foe.position = town.hero.position + Vector2(180,0)
	town.foe.stagger(5)
	town.foe.health.setup(250)
	town.hero.stats.crit = 0
	town.hero.facing = Vector2.RIGHT
	Input.action_press("special")
	await frames(2)
	Input.action_release("special")
	await frames(85)
	assert(town.foe.health.current == 160)
	town.skip()
	main.builds.choose(town.build.choices[0])
	town.hero.receive(9999,Vector2.ZERO)
	await frames(3)
	assert(GameState.memories == 5 and GameState.runs == 1 and GameState.wins == 0)
	RunManager.finish(false)
	assert(GameState.memories == 5)
	await return_to_tower(main)
	tower = get_tree().current_scene
	tower.open("gate")
	await get_tree().scene_changed
	main = get_tree().current_scene
	town = main.get_node("Room")
	leave_porch(town)
	for room: int in MapGenerator.offset(MapGenerator.AREAS.size()):
		town.skip()
		if town.doors.is_empty():
			break
		if not town.build.choices.is_empty():
			main.builds.choose(town.build.choices[0])
		if main.builds.pending:
			main.builds.confirm()
		assert(RunManager.advance(town.doors[0].target))
		town.enter()
	assert(GameState.wins == 1 and GameState.memories == 30 + 5*MapGenerator.offset(MapGenerator.AREAS.size()))
	await return_to_tower(main)
	GameState.memories = 1000
	tower = get_tree().current_scene
	tower.open("clock")
	for id: String in GameState.talents:
		act(tower,id)
	act(tower,"blood")
	var balance := GameState.memories
	assert(balance == 750)
	tower.close()
	tower.open("bells")
	for id: String in GameState.modifiers:
		act(tower,id)
	tower.close()
	GameState.load_profile()
	assert(GameState.memories == balance and GameState.weapon == "spear" and GameState.points() == 8)
	assert(GameState.runs == 2 and GameState.wins == 1)
	tower.open("gate")
	await get_tree().scene_changed
	main = get_tree().current_scene
	town = main.get_node("Room")
	await frames(4)
	# Acht Schläge schenken ein Augment und einen Segen. Für die Werte danach legt er beides wieder ab.
	assert(town.build.choices.size() == 3 and town.build.queue == ["Selten"])
	while not town.build.choices.is_empty():
		main.builds.choose(town.build.choices[0])
		if main.builds.pending:
			main.builds.confirm()
		await frames(2)
	assert(town.build.active.size() == 2)
	town.build.active.clear()
	town.build.rebuild()
	leave_porch(town)
	await frames(60)
	assert(town.hero.health.maximum == 120 and town.hero.health.lives == 0)
	assert(town.hero.dash.maximum == 3 and RunManager.gold == 15)
	for item: BuildItem in town.build.catalog:
		# Das Geschenk einer legendären Perchta ist ein weiterer Dash.
		if item.title == "Starre":
			town.build.equip(town.build.make_entry(item,3))
	assert(town.hero.dash.maximum == 4)
	RunManager.base_memories = 10
	assert(RunManager.payout() == 14)
	RunManager.base_memories = 0
	assert(RunManager.current.waves.size() == 2 and town.foe.health.armor == 20)
	assert(town.foe.data.damage == 17 and RunManager.remaining < 540)
	RunManager.remaining = 0.001
	await frames(4)
	assert(RunManager.expired and main.get_node("Result").visible)
	await return_to_tower(main)
	tower = get_tree().current_scene
	tower.open("clock")
	act(tower,"reset")
	assert(GameState.memories == balance)
	act(tower,"reset")
	assert(GameState.memories == 1000 and not "broken" in GameState.bells)
	# Maus: der erste Klick wählt nur, der zweite kauft, der Knopf rechts ebenso.
	await click(Vector2(300,150))
	assert(tower.panel.chosen == "blood" and GameState.memories == 1000)
	await click(Vector2(300,150))
	assert(GameState.level("blood") == 1 and tower.hero.health.maximum == 110)
	await click(Vector2(891,617))
	assert(GameState.level("blood") == 2 and tower.hero.health.maximum == 120)
	act(tower,"reset")
	act(tower,"reset")
	assert(GameState.memories == 1000)
	# Tastatur und Gamepad: abwärts wählt, Bestätigen kauft.
	tower.panel.rows["blood"].grab_focus()
	for id: StringName in [&"ui_down",&"ui_accept"]:
		for down: bool in [true,false]:
			var event := InputEventAction.new()
			event.action = id
			event.pressed = down
			Input.parse_input_event(event)
			Input.flush_buffered_events()
	assert(tower.panel.chosen == "aim" and GameState.level("aim") == 1)
	act(tower,"reset")
	act(tower,"reset")
	await click(Vector2(1190,694))
	assert(not tower.panel.visible)
	GameState.load_profile()
	assert(GameState.ranks.is_empty())
	GameState.persist()
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string("invalid")
	file.close()
	GameState.load_profile()
	assert(GameState.memories == 1000 and not SaveManager.warning.is_empty())
	for suffix: String in ["",".bak"]:
		assert(DirAccess.remove_absolute(SaveManager.path+suffix) == OK)
	print("PASS: tower spear death victory memories talents bells timeout refund reload backup")
	get_tree().quit()