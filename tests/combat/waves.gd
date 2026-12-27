extends Node

# Nachrücken der Wellen und die Gaslaterne, die auch Gegner trifft.
var room: OldTown

func frames(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame

func fight(kind: String) -> void:
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			# Späte Kämpfe haben auch zwei oder vier Wellen, hier zählt der Ablauf mit drei.
			if stop.depth >= 4 and stop.kind == kind and (kind != "fight" or stop.waves.size() == 3):
				RunManager.current = stop
				RunManager.cleared = false
				room.enter()
				return

func freeze() -> void:
	for foe: Revenant in room.enemies:
		foe.timer = 60
		foe.state = Revenant.State.IDLE

func slay(foe: Revenant) -> void:
	foe.receive(9999,Vector2.ZERO)

# Liegt das Ziel in einer gesperrten Rinne, endet der Weg am Ufer auf der eigenen Seite.
func banks() -> void:
	var grid := AStarGrid2D.new()
	grid.region = Rect2i(0,0,30,30)
	grid.update()
	grid.fill_solid_region(Rect2i(0,10,30,10))
	assert(Revenant.open_cell(grid,Vector2i(15,15),Vector2i(15,2)) == Vector2i(15,9))
	assert(Revenant.open_cell(grid,Vector2i(15,14),Vector2i(15,28)) == Vector2i(15,20))
	assert(Revenant.open_cell(grid,Vector2i(3,3),Vector2i(15,28)) == Vector2i(3,3))

func _ready() -> void:
	banks()
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	room.hero.health.invincible = true
	# Im allerersten Raum kommt die nächste Welle erst, wenn alle liegen.
	await frames(60)
	assert(room.wave == 1)
	while room.enemies.size() > 1:
		slay(room.enemies[0])
	assert(room.delay <= 0 and room.warnings.is_empty())
	# Später rückt sie nach, sobald nur noch einer steht, nach einer großen Welle schon bei zweien.
	fight("fight")
	await frames(60)
	freeze()
	var count := RunManager.current.waves[1].size()
	var rest := room.rest()
	assert(rest == (2 if RunManager.current.waves[0].size() >= OldTown.HORDE else 1))
	while room.enemies.size() > rest+1:
		slay(room.enemies[0])
	assert(room.delay <= 0 and room.warnings.is_empty())
	slay(room.enemies[0])
	assert(room.delay > 0 and room.warnings.size() == count and room.wave == 1)
	await frames(75)
	assert(room.wave == 2 and room.enemies.size() == count+rest)
	# Fällt der letzte während des Vorlaufs, kommt die Welle trotzdem nur einmal.
	while room.enemies.size() > 1:
		slay(room.enemies[0])
	slay(room.enemies[0])
	assert(room.warnings.size() == RunManager.current.waves[2].size() and not RunManager.cleared)
	await frames(75)
	assert(room.wave == 3 and room.enemies.size() == RunManager.current.waves[2].size())
	# Die Stichflamme trifft Gegner im Ring, die anderen nicht.
	freeze()
	var near := room.enemies[0]
	var far := room.enemies[1]
	near.health.setup(500)
	far.health.setup(500)
	near.position = room.lamp.position+Vector2(0,60)
	far.position = room.lamp.position+Vector2(0,GasLamp.REACH+60)
	room.lamp.timer = 0.01
	await frames(2)
	assert(near.health.current == 500-GasLamp.SCORCH and far.health.current == 500)
	# Früh im Ausholen bricht ein leichter Treffer den Angriff ab, spät nur noch ein schwerer.
	for case: Array in [[0.9,150.0,true],[0.3,150.0,false],[0.3,520.0,true]]:
		far.state = Revenant.State.TELEGRAPH
		far.timer = far.data.warning*case[0]
		far.health.armor = 0
		far.receive(5,Vector2(case[1],0))
		assert((far.state == Revenant.State.STUNNED) == case[2])
	# Nach dem Kampf bleibt die Laterne stehen, ist aber harmlos.
	while not room.enemies.is_empty():
		slay(room.enemies[0])
	assert(RunManager.cleared and not room.lamp.lit and is_instance_valid(room.lamp.prop))
	room.build.choices.clear()
	get_tree().paused = false
	# Gruppen warten im Lager, bis Elias kommt oder einen trifft. Dann ist die ganze Gruppe wach, die andere nicht.
	fight("fight")
	room.hero.position = room.layout.get_node("PlayerStart").position
	await frames(60)
	for unit: Revenant in room.enemies:
		unit.dozing = true
		unit.position += Vector2(5000,0)
	var hit := room.enemies[0]
	hit.receive(1,Vector2.ZERO)
	var squads := {}
	for unit: Revenant in room.enemies:
		squads[unit.squad] = true
		assert(unit.dozing == (unit.squad != hit.squad))
	assert(squads.size() >= 2)
	for unit: Revenant in room.enemies:
		unit.dozing = true
	# Ist es zu lange still, bricht die nächste Gruppe von selbst auf.
	room.notice(Tuning.value("patience"))
	assert(room.enemies.any(func(unit: Revenant) -> bool: return not unit.dozing))
	# Eine Elite darf man erst zu Ende bringen.
	fight("elite")
	await frames(60)
	assert(not room.enemies.any(func(unit: Revenant) -> bool: return unit.data.elite))
	while room.wave < RunManager.current.waves.size():
		while not room.enemies.is_empty():
			slay(room.enemies[-1])
		await frames(80)
	while room.enemies.size() > 1:
		slay(room.enemies[-1])
	assert(room.enemies[0].data.elite and room.delay <= 0)
	print("PASS: waves close up, camps wake by group, last kill counts once, lamp burns foes, late windups hold, elite stays alone")
	get_tree().quit()
