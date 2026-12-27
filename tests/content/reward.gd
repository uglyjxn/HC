extends Node

# Lohn im Raum: In jedem Kampfraum frei und erreichbar, die Türen gehen erst mit ihm auf, und er übersteht das Speichern.
var main: Node
var room: OldTown
var failed := 0

func check(ok: bool, what: String) -> void:
	if not ok:
		failed = 1
		push_error("FAIL: "+what)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func cell(at: Vector2) -> Vector2i:
	return Vector2i((at/room.paths.cell_size).round())

func begin() -> void:
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await frames(2)

func press() -> void:
	Input.action_press("interact")
	await frames(2)
	Input.action_release("interact")
	await frames(1)

# Betritt einen Kampf mit diesem Lohn und lässt den letzten Gegner fallen.
func win(bonus: String, patron := "") -> void:
	var stop := RunManager.current
	stop.kind = "fight"
	stop.bonus = bonus
	stop.patron = patron
	RunManager.cleared = false
	room.enter()
	room.clear_warnings()
	room.delay = 0
	room.wave = stop.waves.size()
	room.hero.position = room.layout.get_node("PlayerStart").position
	room.spawn("revenant",room.spots[0]).receive(9999,Vector2.ZERO)
	await frames(2)

func places() -> void:
	var stop := RunManager.current
	for area: int in 3:
		if area > 0:
			main.menu.go_down(main,room,area)
			stop = RunManager.current
		var kinds := range(MapGenerator.AREAS[area].names.size())+["mini","boss"]
		for kind: Variant in kinds:
			stop.kind = kind if kind is String else "fight"
			stop.layout = kind if kind is int else 0
			RunManager.cleared = false
			room.enter()
			room.clear_warnings()
			var file := room.layout.scene_file_path.get_file()
			var at := room.reward_spot()
			var start: Vector2 = room.layout.get_node("PlayerStart").position
			check(at != start and room.roomy(at,30),"%s: freier Platz" % file)
			check(not room.paths.get_id_path(cell(start),cell(at)).is_empty(),"%s: Weg vom Eingang" % file)
			check(room.layout.channel == null or not room.layout.channel.holds(at),"%s: nicht im Wasser" % file)
			for door: TownDoor in room.doors:
				check(door.position.distance_to(at) >= 170 and not room.paths.get_id_path(cell(at),cell(door.position+Vector2(0,60))).is_empty(),"%s: Weg zur Tür" % file)
			check(at == room.reward_spot(),"%s: immer derselbe Platz" % file)
			print(file," ",at.round()," Abstand zur Mitte ",roundi(at.distance_to(room.world_bounds.get_center())))
			await frames(1)

func _ready() -> void:
	RunManager.pending_seed = 7
	await begin()
	await win("Segen","Perun")
	check(RunManager.cleared and RunManager.waiting and is_instance_valid(room.reward) and room.build.choices.is_empty(),"Lohn liegt da")
	check(not get_tree().paused and room.doors.all(func(door: TownDoor) -> bool: return not door.unlocked),"Türen zu")
	check(not RunManager.advance(room.doors[0].target),"kein Weg ohne Lohn")
	await press()
	check(RunManager.waiting,"zu weit weg")
	# Noch nicht genommen: Er liegt nach dem Fortsetzen an derselben Stelle.
	var at := room.reward.position
	var gold := RunManager.gold
	var saved: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.restore(saved),"Stand vor dem Lohn")
	RunManager.resumed = saved
	main.free()
	await begin()
	check(RunManager.waiting and room.reward.position == at and room.enemies.is_empty() and not room.doors[0].unlocked and RunManager.gold == gold,"Lohn nach dem Fortsetzen")
	room.hero.position = at+Vector2(0,60)
	await press()
	check(not RunManager.waiting and room.reward == null and room.doors[0].unlocked,"genommen, Türen auf")
	check(room.build.choices.size() == 3 and room.build.choices.all(func(e: BuildManager.Entry) -> bool: return e.item.patron == "Perun") and main.builds.visible,"drei Karten von Perun")
	# Genommen, aber noch nicht gewählt: Die Karten liegen da, der Lohn nicht.
	saved = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	check(NightSave.restore(saved),"Stand nach dem Lohn")
	RunManager.resumed = saved
	main.free()
	get_tree().paused = false
	await begin()
	check(not RunManager.waiting and room.reward == null and room.doors[0].unlocked and room.build.choices.size() == 3,"Karten nach dem Fortsetzen")
	main.builds.choose(room.build.choices[0])
	await frames(2)
	# Herz und Gold gehören Elias erst, wenn er sie holt.
	var life := room.hero.health.maximum
	await win("Herz")
	check(room.hero.health.maximum == life,"Herz liegt noch")
	room.take_reward()
	room.take_reward()
	check(room.hero.health.maximum == life+RunManager.HEART and room.build.choices.is_empty() and room.doors[0].unlocked,"Herz genau einmal")
	gold = RunManager.gold
	await win("Gold")
	check(RunManager.gold == gold+RunManager.wage(),"erst nur der Sold")
	room.take_reward()
	check(RunManager.gold == gold+RunManager.wage()+RunManager.hoard(),"Gold geholt")
	await places()
	if failed == 0:
		print("PASS: reward pickup, doors, save before and after, every room")
	get_tree().quit(failed)
