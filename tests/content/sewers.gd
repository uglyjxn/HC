extends Node

# Drittes Gebiet: Abstieg, alle Räume, Flut mit Stegen und Stranden, alle Gegner, Hakenmann und Wassermann in drei Akten.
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

func calm() -> void:
	for unit: Revenant in room.enemies.duplicate():
		if unit != room.boss:
			unit.free()
	room.enemies.assign(room.enemies.filter(func(unit: Variant) -> bool: return is_instance_valid(unit)))

func act(boss: Revenant, id: String) -> void:
	boss.state = Revenant.State.IDLE
	boss.timer = 9
	boss.cancel_preview()
	boss.facing = boss.position.direction_to(hero.position)
	boss.pattern.index = AttackPattern.acts(boss.data)[boss.pattern.phase-1].find(id)
	boss.state = Revenant.State.TELEGRAPH
	boss.timer = 0.1
	boss.pattern.prepare(boss)
	assert(boss.pattern.kind == id and not boss.pattern.warnings.is_empty(),id)
	await frames(9)
	assert(boss.state == Revenant.State.ATTACK,id)

# Flut: trifft in der Rinne, nicht auf dem Steg. Schwimmer sammeln sich, stranden und nehmen doppelten Schaden.
func tides() -> void:
	enter("fight",0)
	room.clear_warnings()
	room.delay = 0
	room.wave = 1
	calm()
	hero.health.invincible = false
	hero.health.setup(500)
	var channel := room.layout.channel
	var wheel := room.layout.get_node("Sluice1") as CourtProp
	var swimmer := room.spawn("tatzelwurm",channel.middle(560)+Vector2(0,-60))
	# Zwischen den Stegen liegt offenes Wasser.
	var open := func(gap: int) -> Vector2: return channel.middle((channel.bridges[gap]+channel.bridges[gap+1])*0.5)
	var walker := room.spawn("ertrunkener",open.call(0))
	var crab := room.spawn("kettenkrebs",open.call(1))
	for unit: Revenant in [swimmer,walker,crab]:
		unit.timer = 60
	hero.position = channel.middle(channel.bridges[0])
	(wheel.get_children().filter(func(n: Node) -> bool: return n is SluiceWheel)[0] as SluiceWheel).turn()
	assert(channel.tide == SluiceChannel.Tide.SURGE)
	channel.clock = 0.05
	hero.health.immune = 0
	var before := hero.health.current
	await frames(12)
	assert(channel.flooding() and hero.health.current == before)
	assert(not is_instance_valid(walker) or walker.health.current <= 0)
	assert(crab.health.current > 0 and swimmer.health.current > 0)
	hero.position = open.call(1)-Vector2(30,30)
	hero.health.immune = 0
	await frames(12)
	assert(hero.health.current < before)
	hero.position = room.layout.get_node("PlayerStart").position
	assert(channel.holds(swimmer.position) and swimmer.submerged)
	channel.clock = 0.02
	await frames(4)
	assert(not channel.calling() and swimmer.stranded > 2 and swimmer.state == Revenant.State.STUNNED)
	# Gestrandet zählt doppelt, der Panzer hält von vorn und bricht von hinten.
	swimmer.health.armor = 0
	var life := swimmer.health.current
	swimmer.receive(5,Vector2.ZERO)
	assert(life-swimmer.health.current >= 10)
	crab.health.armor = 0
	crab.health.immune = 0
	crab.facing = Vector2.DOWN
	life = crab.health.current
	crab.receive(20,Vector2.UP)
	var front := life-crab.health.current
	crab.health.immune = 0
	life = crab.health.current
	crab.receive(20,Vector2.DOWN)
	assert(front < 20 and life-crab.health.current > 20)
	hero.health.invincible = true

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	hero.health.invincible = true
	await frames(2)
	main.menu.go_down(main,room,2)
	assert(RunManager.area() == 2 and RunManager.current.depth == 0 and RunManager.reached() == 23)
	assert(RunManager.region().name == "Die Siele" and RunManager.chalk.is_empty())
	main.chart.show()
	for i: int in 3:
		await get_tree().process_frame
	assert(main.chart.get_child(0).ground.area == 2)
	main.chart.hide()
	assert(not room.doors.is_empty() and room.doors.size() == RunManager.current.exits.size())
	# Jeder Raum lädt, alle wichtigen Punkte sind frei und vom Start aus erreichbar.
	for kind: String in ["fight","fight","fight","fight","mini","boss","rest","shop","event","treasure"]:
		var layout := RunManager.current.layout+1 if kind == "fight" and RunManager.current.kind == "fight" else 0
		enter(kind,layout % 4)
		assert("/sewers/" in room.layout.scene_file_path)
		var start: Vector2 = room.layout.get_node("PlayerStart").position
		for spot: String in ["Lamp","Spawn0","Spawn1","Spawn2","Spawn3"]:
			var goal: Vector2 = room.layout.get_node(spot).position
			if spot == "Lamp":
				# Die Laterne selbst steht im Weg, vor ihr muss Platz sein.
				goal.y += 56
			assert(walkable(goal),room.layout.scene_file_path+" "+spot)
			assert(not room.paths.get_id_path(Vector2i((start/16).round()),Vector2i((goal/16).round())).is_empty(),room.layout.scene_file_path+" Weg zu "+spot)
		# Alle Stege sind begehbar, die Rinne ist bei Ebbe offen.
		var brook := room.layout.channel
		assert((brook != null) == (kind in ["fight","mini"]) and (room.layout.saucers != null) == (kind == "boss"))
		if brook:
			for x: float in brook.bridges:
				assert(walkable(brook.middle(x)) and brook.on_bridge(brook.middle(x)) and not brook.holds(brook.middle(x)),room.layout.scene_file_path)
				for side: int in [-1,1]:
					assert(walkable(brook.middle(x)+Vector2(0,side*(brook.width*0.5+45))),room.layout.scene_file_path)
			for spot: String in ["Lamp","PlayerStart","Station","Spawn0","Spawn1","Spawn2","Spawn3"]:
				assert(not brook.holds(room.layout.get_node(spot).position))
		await frames(2)
	await tides()
	# Jeder neue Gegner hat sein eigenes Bild, holt aus und schlägt zu.
	enter("fight",0)
	room.clear_warnings()
	room.delay = 0
	for id: String in MapGenerator.AREAS[2].pool:
		# Ohne die Wellen des Raums, sonst drängen andere Gegner ihn in die Rinne.
		calm()
		room.clear_warnings()
		room.delay = 0
		var unit := room.spawn(id,room.layout.get_node("Spawn2").position)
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
	# Hakenmann: Der Haken zieht heran, daneben steckt er fest, und die Flut wirft ihn um.
	enter("mini")
	await frames(55)
	var boss := room.boss
	assert(boss.data.title == "Der Hakenmann" and boss.pattern is HookPattern)
	var yard: Vector2 = room.layout.get_node("Spawn0").position
	boss.position = yard-Vector2(180,0)
	hero.position = yard+Vector2(180,0)
	await act(boss,"hook")
	await frames(45)
	assert(hero.position.distance_to(boss.position) < 230)
	hero.position = yard+Vector2(180,0)
	boss.state = Revenant.State.IDLE
	boss.cancel_preview()
	boss.facing = Vector2.RIGHT
	boss.pattern.index = 0
	boss.state = Revenant.State.TELEGRAPH
	boss.timer = 0.1
	boss.pattern.prepare(boss)
	hero.position = boss.position+Vector2(0,150)
	await frames(36)
	assert(boss.stranded > 0)
	await act(boss,"smash")
	boss.health.armor = 0
	boss.health.current = floori(boss.health.maximum*0.5)
	boss.pattern.update_phase(boss)
	assert(boss.pattern.phase == 2)
	await act(boss,"tide")
	var channel := room.layout.channel
	assert(channel.tide == SluiceChannel.Tide.SURGE)
	boss.position = channel.middle((channel.bridges[1]+channel.bridges[2])*0.5)
	boss.health.immune = 0
	var life := boss.health.current
	channel.clock = 0.02
	await frames(5)
	assert(channel.flooding() and boss.stranded > 0 and boss.health.current < life and not channel.holds(boss.position))
	# Wassermann
	enter("boss")
	await frames(55)
	boss = room.boss
	assert(boss.data.title == "Der Wassermann" and boss.pattern is HostPattern and room.feud == null)
	assert(AttackPattern.acts(boss.data).size() == 3)
	var barks: Array[String] = []
	room.bark.connect(func(line: String) -> void: barks.append(line))
	for phase: int in [1,2,3]:
		if phase > 1:
			boss.health.immune = 0
			boss.health.current = floori(boss.health.maximum*[0,1.0,0.55,0.25][phase])
			boss.pattern.update_phase(boss)
			await frames(120)
		assert(boss.pattern.phase == phase)
		for id: String in AttackPattern.acts(boss.data)[phase-1]:
			boss.position = Vector2(800,480)
			hero.position = Vector2(860,790)
			await act(boss,id)
			await frames(24)
			match id:
				"pour": assert(effects(TideWave) >= 1)
				"cups": await cups(boss)
				"flood":
					await frames(70)
					assert(room.layout.saucers.flooded())
					hero.health.invincible = false
					hero.health.setup(500)
					hero.health.immune = 0
					hero.position = Vector2(800,900)
					var dry := room.layout.saucers.dry(hero.position)
					await frames(6)
					assert((hero.health.current == 500) == dry)
					hero.health.invincible = true
			boss.cancel_preview()
	assert(barks.size() >= 2)
	# Die Kreiswelle trifft, in der Lücke und im Ausweichschritt nicht.
	hero.health.invincible = false
	boss.position = Vector2(800,300)
	boss.timer = 9
	boss.state = Revenant.State.IDLE
	room.layout.saucers.ebb()
	for how: String in ["treffer","luecke","sprung"]:
		for node: Node in room.get_node("Entities").get_children():
			if node is TideWave or node is EnemyProjectile:
				node.free()
		hero.position = Vector2(800,560)
		hero.health.setup(500)
		hero.health.immune = 5.0 if how == "sprung" else 0.0
		TideWave.launch(boss,PI/2 if how == "luecke" else -PI/2)
		await frames(75)
		assert((hero.health.current < 500) == (how == "treffer"),how)
	# Erst mit ihm ist die Nacht gewonnen.
	boss.health.immune = 0
	boss.receive(9999,Vector2.ZERO)
	boss.receive(9999,Vector2.ZERO)
	await frames(3)
	assert(not main.get_node("Result").visible)
	# Das Ergebnis wartet, bis der letzte Schlag gewirkt hat.
	await frames(110)
	assert(effects(TideWave) == 0 and main.get_node("Result").visible and RunManager.parting == boss_line())
	print("PASS: descent, ten rooms, tide, bridges, stranding, six foes, hook man, water man in three acts, cups, flood, victory")
	get_tree().quit()

func boss_line() -> String:
	return (load("res://data/enemies/wassermann.tres") as EnemyData).barks[-1]

# Unter der falschen Tasse knallt es, wer die richtige trifft, erwischt ihn im Freien.
func cups(boss: Revenant) -> void:
	assert(not boss.visible)
	var all: Array[SoulCup] = boss.pattern.cups
	assert(all.size() >= 5 and all.filter(func(c: SoulCup) -> bool: return c.real).size() == 1)
	await frames(200)
	assert(boss.pattern.swaps == 0)
	var wrong := all[1]
	hero.position = wrong.position+Vector2(0,90)
	hero.facing = Vector2.UP
	hero.attack.struck.emit(0)
	assert(boss.pattern.warnings.size() == 1)
	await frames(45)
	assert(not is_instance_valid(wrong))
	boss.health.immune = 0
	boss.receive(5,Vector2.ZERO)
	await frames(3)
	assert(boss.visible and boss.stranded > 1 and boss.pattern.cups.is_empty())
	boss.stranded = 0
