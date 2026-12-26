extends "res://tools/balance/night_bot.gd"

# Spielt die Aufgabe einer neuen Begegnung von Ansprechen bis Lohn, der Balancing-Bot führt Elias.
# Film: <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_meetings.tscn -- id=marta seed=3
# id: irrlichter, vorhang, marta, kegler, spiegel, begleiter (der andere Elias kämpft mit), grimm (nach dem Knochen), tasse (Wassermann mit Seele)
# Ohne Film misst derselbe Aufruf mit --headless --fixed-fps 60, wie die Aufgabe ausgeht.
const PLAYS := {"irrlichter":"chase","vorhang":"join","marta":"hold","kegler":"play","spiegel":"duel","begleiter":"hand"}
var aimed := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_physics_priority = -100
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	options.merge({"id":"marta","foe":"nightmare","gear":"3"})
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		if pair.size() == 2:
			options[pair[0]] = pair[1]
	set_physics_process(false)
	HitFeel.fixed = 1.0/30.0
	GameState.weapon = options.weapon
	GameState.nemesis = options.foe
	GameState.past = {"ice":1,"raven":1}
	dice.seed = int(options.seed)
	RunManager.pending_seed = int(options.seed)
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	hero = room.hero
	mute(room.completed)
	for i: int in int(options.gear):
		room.build.offer("Segen")
		take()
	while not room.build.choices.is_empty():
		take()
	main.builds.close()
	var id: String = options.id
	match id:
		"grimm":
			RunManager.hound = "bone"
			enter("mini",3)
		"tasse":
			RunManager.soul = "free"
			for i: int in 2:
				main.menu.go_down(main,room)
			enter("boss",0)
		_:
			await parley("spiegel" if id == "begleiter" else id,PLAYS[id])
			if id == "begleiter":
				await later(60)
				enter("fight",4)
	set_physics_process(true)
	var from := frame
	var gold := RunManager.gold
	while not RunManager.cleared and frame-from < 60*(24 if id == "tasse" else 75):
		await get_tree().physics_frame
	print("%s seed=%s: %.1f s, Schaden an Elias %d, Gold +%d, %s, Auswahl %d, Preise %s" % [id,options.seed,(frame-from)/60.0,lost,RunManager.gold-gold,room.service_result,room.build.choices.size(),RunManager.price(100)])
	await later(130)
	get_tree().quit()

func later(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame

func enter(kind: String, depth: int) -> void:
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == kind and stop.depth >= depth:
				RunManager.current = stop
				RunManager.cleared = false
				room.enter()
				main.view.snap()
				return

func parley(id: String, choice: String) -> void:
	for i: int in Encounters.LIST.size():
		if Encounters.LIST[i].id == id:
			while RunManager.area() not in Encounters.LIST[i].areas:
				main.menu.go_down(main,room)
			main.menu.open_talk(main,room,i)
	hero.position = room.layout.get_node("Station").position+Vector2(-150,60)
	main.view.snap()
	await later(60)
	main.station.open()
	await later(130)
	main.station.talk.skip()
	await later(100)
	main.station.choose(choice)
	await later(70)
	main.station.talk.skip()

func observe() -> void:
	for unit: Revenant in room.enemies:
		var id := unit.get_instance_id()
		if not units.has(id):
			units[id] = {"seen":false}
		elif unit.state != STATE.TELEGRAPH:
			units[id].seen = false

func strike(target: Revenant) -> void:
	if room.trial is SkittleTrial:
		bowl(room.trial)
	else:
		super.strike(target)

# Hinter den Schädel stellen, auf die stehenden Kegel zielen, zuschlagen.
func bowl(lane: SkittleTrial) -> void:
	press("attack",false)
	if lane.rolling or lane.rest > 0:
		walk(Vector2.ZERO)
		return
	var standing := lane.pins.filter(func(pin: SkittleTrial.Pin) -> bool: return not pin.fallen)
	var goal: Vector2 = standing.reduce(func(sum: Vector2, pin: SkittleTrial.Pin) -> Vector2: return sum+pin.position,Vector2.ZERO)/standing.size()
	if lane.thrown > 0:
		goal = standing[0].position
	var way := lane.ball.position.direction_to(goal).rotated(dice.randf_range(-0.04,0.04) if aimed == 0 else 0.0)
	var spot := lane.ball.position-way*62
	if hero.position.distance_to(spot) > 14:
		aimed = 0
		walk(hero.position.direction_to(spot))
		return
	walk(Vector2.ZERO)
	hero.facing = way
	aimed += 1
	if aimed > 25:
		aimed = 0
		tap("attack")
