extends Node

# Führt das Treffergefühl vor: Säbel-Combo, letzter Gegner, Lanze, Elite mit Rüstung, Treffer auf Elias.
# Film: <godot> --path . --write-movie film.avi --fixed-fps 60 res://tools/capture_hits.tscn
# Nutzt ein Wegwerf-Profil, der echte Spielstand bleibt unberührt.
var runner := false
var room: OldTown
var hero: Hunter
var target := Vector2.INF

func wait(count: int) -> void:
	for i: int in count:
		await get_tree().process_frame

func _physics_process(_dt: float) -> void:
	if runner and is_instance_valid(hero) and target != Vector2.INF:
		hero.facing = hero.position.direction_to(target)

func press(action: String, after: int) -> void:
	Input.action_press(action)
	await wait(4)
	Input.action_release(action)
	await wait(after)

func stage(places: Array, kinds: Array, life: int, elite := false) -> void:
	for foe: Revenant in room.enemies.duplicate():
		room.enemies.erase(foe)
		foe.queue_free()
	for i: int in places.size():
		var foe := room.spawn(kinds[i % kinds.size()],hero.position+places[i],elite)
		foe.health.setup(life,50 if elite else 0,elite)
		foe.facing = foe.position.direction_to(hero.position)
		foe.stagger(20)
	await wait(24)

# Begehbarer Punkt mit möglichst viel freiem Boden ringsum.
func open_spot() -> Vector2:
	var best := hero.position
	var score := -1
	var area: Rect2 = room.layout.area()
	for i: int in 400:
		var at := area.position+Vector2(fmod(i*0.618034,1.0),i/400.0)*area.size
		var free := 0
		for x: int in range(-300,340,40):
			for y: int in [-170,-70,0,70,140]:
				var cell := Vector2i(((at+Vector2(x,y))/room.paths.cell_size).round())
				if room.paths.is_in_boundsv(cell) and not room.paths.is_point_solid(cell):
					free += 1
		if free > score:
			score = free
			best = at
	return best

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	seed(7)
	HitFeel.fixed = 1.0/60.0
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	room = get_tree().current_scene.get_node("Room")
	hero = room.hero
	hero.stats.crit = 0
	hero.health.setup(400)
	RunManager.current.bonus = ""
	room.skip()
	room.build.choices.clear()
	get_tree().paused = false
	for layer: Node in get_tree().current_scene.get_children():
		if layer is BuildMenu:
			layer.close()
		elif layer is Banner:
			layer.hide()
	# Der leere Raum gilt als geschafft. Für normale Treffer muss er wieder umkämpft sein.
	RunManager.cleared = false
	room.wave = 99
	room.delay = 0
	hero.position = open_spot()
	get_tree().current_scene.view.snap()
	target = hero.position+Vector2(400,40)
	var start := hero.position
	await wait(20)
	print("MARK combo ",Engine.get_process_frames())
	await stage([Vector2(82,0),Vector2(96,62)],["revenant","revenant"],600)
	for i: int in 6:
		await press("attack",20 if i % 3 < 2 else 34)
		for foe: Revenant in room.enemies:
			foe.stagger(20)
			if i == 2:
				foe.position = hero.position+Vector2(84,10+50*room.enemies.find(foe))
	print("MARK kill ",Engine.get_process_frames())
	RunManager.current.bonus = ""
	await stage([Vector2(84,4),Vector2(98,66)],["revenant","revenant"],75)
	for i: int in 3:
		await press("attack",20 if i < 2 else 80)
	room.build.choices.clear()
	RunManager.cleared = false
	get_tree().paused = false
	print("MARK spear ",Engine.get_process_frames())
	hero.position = start
	hero.attack.weapon = load("res://data/weapons/silver_spear.tres")
	await stage([Vector2(110,5),Vector2(330,10)],["grave_guard","will_o_wisp"],400)
	for i: int in 3:
		await press("attack",22 if i < 2 else 40)
	print("MARK elite ",Engine.get_process_frames())
	hero.position = start
	hero.attack.weapon = load("res://data/weapons/hunter_sabre.tres")
	await stage([Vector2(100,0),Vector2(400,150)],["grave_guard"],300,true)
	for i: int in 3:
		await press("attack",20 if i < 2 else 40)
	print("MARK hurt ",Engine.get_process_frames())
	hero.health.immune = 0
	hero.receive(20,Vector2(-240,-40))
	await wait(50)
	print("MARK end ",Engine.get_process_frames())
	get_tree().quit()
