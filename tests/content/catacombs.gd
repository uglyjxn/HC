extends Node

# Zweites Gebiet: Abstieg, alle Räume, alle Gegner, der Rattenkönig und Meister Veit in beiden Akten.
var main: Node
var room: OldTown
var hero: Hunter

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func enter(kind: String, layout := 0) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				node.layout = layout
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return
	assert(false,kind)

func walkable(at: Vector2) -> bool:
	return not room.paths.is_point_solid(Vector2i((at/room.paths.cell_size).round()))

func effects(type: Variant) -> int:
	return room.get_node("Entities").get_children().filter(func(n: Node) -> bool: return is_instance_of(n,type)).size()

func act(boss: Revenant, index: int) -> void:
	boss.position = Vector2(800,420)
	boss.facing = Vector2.DOWN
	hero.position = Vector2(800,700)
	boss.pattern.index = index
	boss.state = Revenant.State.TELEGRAPH
	boss.timer = 0.1
	boss.pattern.prepare(boss)
	assert(not boss.pattern.warnings.is_empty(),boss.pattern.kind)
	await frames(10)
	assert(boss.state == Revenant.State.ATTACK)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	GameState.echo = 15
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	hero.health.invincible = true
	await frames(2)
	assert(not RunManager.rows.any(func(row: Array) -> bool: return row.any(func(n: MapGenerator.Stop) -> bool: return n.echo)))
	RunManager.chalk.append(PackedVector2Array([Vector2.ZERO,Vector2.ONE]))
	main.menu.go_down(main,room)
	assert(RunManager.area() == 1 and RunManager.current.depth == 0 and RunManager.reached() == 13)
	assert(RunManager.chalk.is_empty() and RunManager.region().name == "Katakomben")
	assert(RunManager.rows.any(func(row: Array) -> bool: return row.any(func(n: MapGenerator.Stop) -> bool: return n.echo)))
	# Karte und Türen des neuen Gebiets.
	main.chart.show()
	for i: int in 3:
		await get_tree().process_frame
	assert(main.chart.get_child(0).ground.area == 1)
	main.chart.hide()
	assert(not room.doors.is_empty() and room.doors.size() == RunManager.current.exits.size())
	# Jeder Raum lädt, alle wichtigen Punkte sind frei und vom Start aus erreichbar.
	var stops: Array = range(OldTown.BELOW.size()).map(func(i: int) -> Array: return ["fight",i])
	for kind: String in ["mini","boss","rest","shop","event","treasure"]:
		stops.append([kind,0])
	assert(OldTown.BELOW.size() == MapGenerator.AREAS[1].names.size())
	for stop: Array in stops:
		enter(stop[0],stop[1])
		assert("/catacombs/" in room.layout.scene_file_path)
		var start: Vector2 = room.layout.get_node("PlayerStart").position
		for spot: String in ["Lamp","Spawn0","Spawn1","Spawn2","Spawn3"]:
			var goal: Vector2 = room.layout.get_node(spot).position
			if spot == "Lamp":
				# Die Laterne selbst steht im Weg, vor ihr muss Platz sein.
				goal.y += 56
			assert(walkable(goal),room.layout.scene_file_path+" "+spot)
			assert(not room.paths.get_id_path(Vector2i((start/16).round()),Vector2i((goal/16).round())).is_empty(),room.layout.scene_file_path+" Weg zu "+spot)
		await frames(2)
	# Jeder neue Gegner hat sein eigenes Bild, holt aus und schlägt zu.
	enter("fight",0)
	room.clear_warnings()
	room.delay = 0
	for id: String in MapGenerator.AREAS[1].pool:
		var unit := room.spawn(id,room.layout.get_node("Spawn0").position)
		assert(EnemySprite.model_for(unit.data) == id)
		hero.position = unit.position+Vector2(0,72)
		unit.timer = 0
		await frames(5)
		assert(unit.state == Revenant.State.TELEGRAPH,id)
		assert(not unit.pattern.warnings.is_empty(),id)
		await frames(70)
		assert(unit.pattern.index >= 1)
		unit.receive(9999,Vector2.ZERO)
		if RunManager.cleared:
			enter("fight",0)
			room.clear_warnings()
			room.delay = 0
	# Rattenkönig
	enter("mini")
	await frames(55)
	assert(room.boss.data.title == "Rattenkönig" and room.boss.health.elite)
	# Meister Veit
	enter("boss")
	await frames(55)
	var boss := room.boss
	assert(boss.data.title == "Meister Veit, der Glockengießer" and boss.pattern is FounderPattern and room.feud == null)
	for phase: int in [1,2]:
		if phase == 2:
			boss.health.current = floori(boss.health.maximum*0.5)
			boss.pattern.update_phase(boss)
		assert(boss.pattern.phase == phase)
		var sequence := AttackPattern.acts(boss.data)[phase-1]
		for i: int in sequence.size():
			await act(boss,i)
			match sequence[i]:
				"smash", "toll": assert(effects(BellWave) >= 1)
				"pour": assert(effects(BronzePool) >= 9)
				"charge":
					await frames(12)
					assert(phase == 1 or effects(BronzePool) >= 1)
			await frames(24)
			boss.cancel_preview()
	assert(room.minions() >= 1)
	for unit: Revenant in room.enemies:
		assert(not unit.minion or unit.data.title == "Aufhocker")
	# Schallring und Bronze treffen, im Ausweichschritt aber nicht.
	hero.health.invincible = false
	hero.health.setup(500)
	boss.position = Vector2(800,300)
	boss.timer = 9
	boss.state = Revenant.State.IDLE
	for unit: Revenant in room.enemies.duplicate():
		if unit != boss:
			unit.receive(9999,Vector2.ZERO)
	for dodge: bool in [true,false]:
		for node: Node in room.get_node("Entities").get_children():
			if node is BellWave or node is BronzePool:
				node.free()
		hero.position = Vector2(800,600)
		hero.health.immune = 5.0 if dodge else 0.0
		var before := hero.health.current
		BellWave.launch(boss,Vector2(800,450))
		await frames(40)
		assert((hero.health.current < before) != dodge)
	hero.health.immune = 0
	var before := hero.health.current
	BronzePool.pour(boss,hero.position,40,0,1)
	await frames(6)
	assert(hero.health.current < before)
	# Der Glockengießer lässt ein Augment zurück und öffnet die Treppe in die Siele.
	boss.health.immune = 0
	boss.receive(9999,Vector2.ZERO)
	boss.receive(9999,Vector2.ZERO)
	await frames(3)
	assert(not main.get_node("Result").visible)
	assert(RunManager.waiting and room.build.choices.is_empty())
	room.take_reward()
	main.builds.choose(room.build.choices.front())
	if main.builds.pending:
		main.builds.confirm()
	await frames(3)
	assert(effects(BellWave) == 0)
	assert(room.doors.size() == 1 and room.doors[0].target.area == 2)
	print("PASS: stairs, echo, map, ten rooms, six foes, rat king, bell founder in two acts, waves, bronze, stairs to the sewers")
	get_tree().quit()
