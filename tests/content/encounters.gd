extends Node

var main: Node
var room: OldTown
var hero: Hunter
var station: StationMenu

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func visit(kind: String) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return
	assert(false,kind)

func accept() -> void:
	assert(room.build.choices.size() == 3)
	main.builds.choose(room.build.choices.front())
	if main.builds.pending:
		main.builds.confirm()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	station = main.station
	room = main.get_node("Room")
	hero = room.hero
	await frames(2)
	visit("shop")
	room.goods = ["tonic","power","blessing","augment"]
	station.open()
	station.choose("power")
	assert(RunManager.gold == 0 and hero.stats.power == 1)
	RunManager.gold = 200
	hero.health.current = 40
	station.refresh()
	station.choose("tonic")
	station.choose("tonic")
	assert(hero.health.current == 75 and RunManager.gold == 175)
	station.choose("power")
	assert(is_equal_approx(hero.stats.power,1.15))
	station.choose("blessing")
	accept()
	assert(station.visible and get_tree().paused and RunManager.gold == 75)
	station.choose("augment")
	accept()
	assert(RunManager.gold == 0)
	station.choose("leave")
	assert(RunManager.cleared and not get_tree().paused)
	visit("event")
	RunManager.current.event_id = 0
	var before := hero.health.current
	station.open()
	station.choose("blood")
	station.talk.skip()
	accept()
	assert(hero.health.current == before-20)
	visit("event")
	RunManager.current.event_id = 1
	before = hero.health.maximum
	station.open()
	station.choose("bargain")
	station.talk.skip()
	assert(hero.health.maximum == before-10 and RunManager.gold == 100)
	visit("rest")
	hero.health.current = 1
	station.open()
	station.choose("rest")
	assert(hero.health.current == 1+ceili(hero.health.maximum*0.5))
	visit("treasure")
	station.open()
	station.choose("augment")
	accept()
	visit("curse")
	assert(RunManager.current.factor() == 2 and RunManager.current.waves.size() == 3)
	visit("elite")
	room.wave = RunManager.current.waves.size()-1
	await frames(55)
	assert(room.foe.health.elite and room.foe.health.armor >= 50)
	hero.health.invincible = true
	for id: String in ["will_o_wisp","grave_guard","nightmare"]:
		visit("elite")
		room.clear_warnings()
		room.delay = 0
		hero.position = Vector2(640,365)
		var unit := room.spawn(id,Vector2(550,365),true)
		assert(unit.health.elite and unit.health.armor >= 50)
		unit.timer = 0
		await frames(5)
		assert(unit.state == Revenant.State.TELEGRAPH)
		assert(not unit.pattern.warnings.is_empty())
		await frames(60)
		match id:
			"will_o_wisp":
				assert(unit.pattern.kind == "shot" and unit.pattern.headings.size() == 3)
			"grave_guard": assert(unit.pattern.kind == "smash")
			"nightmare":
				assert(room.minions() == 1)
				for i: int in 5:
					room.summon(room.summon_point())
				assert(room.minions() == 3)
	main.menu.jump_to(main,room,"mini")
	await frames(55)
	assert(room.boss.data.title == "Kirchengrimm")
	assert(main.menu.list.size.y < 695)
	for kind: String in ["mini","boss"]:
		visit(kind)
		await frames(55)
		if kind == "boss":
			assert(main.station.visible and get_tree().paused)
			main.station.talk.skip()
			assert(not get_tree().paused)
		var boss := room.boss
		assert(boss.pattern.phase == 1)
		for phase: int in range(1,AttackPattern.acts(boss.data).size()+1):
			if phase > 1:
				boss.health.current = floori(boss.health.maximum*AttackPattern.marks(boss.data)[phase-2])
				boss.pattern.update_phase(boss)
			assert(boss.pattern.phase == phase)
			var sequence := AttackPattern.acts(boss.data)[phase-1]
			for i: int in sequence.size():
				boss.position = Vector2(640,260)
				hero.position = Vector2(640,350)
				boss.pattern.index = i
				boss.facing = Vector2.DOWN
				boss.state = Revenant.State.TELEGRAPH
				boss.timer = 0.1
				boss.pattern.prepare(boss)
				assert(not boss.pattern.warnings.is_empty())
				await frames(10)
				assert(boss.state == Revenant.State.ATTACK)
				if sequence[i] == "spiral" or sequence[i] == "claws":
					await frames(77)
				boss.cancel_preview()
		if kind == "boss":
			assert(room.minions() >= 1)
			boss.health.immune = 0
			boss.receive(9999,Vector2.ZERO)
			assert(not RunManager.cleared)
			for unit: Revenant in room.enemies.duplicate():
				unit.receive(9999,Vector2.ZERO)
			await frames(3)
			# Hinter dem Domtor geht es weiter: Augment nehmen, die Treppe steht offen.
			assert(not main.get_node("Result").visible)
			room.take_reward()
			accept()
			assert(room.doors.size() == 1 and room.doors[0].unlocked and room.doors[0].target.area == 1)
	print("PASS: shop stock, event prices, rest, treasure, curse, elite, all boss phases, summons and the stairs down")
	get_tree().quit()