extends Node

# Spielt eine Runde mit dem Domschild vor und legt Bilder nach art_preview_ingame/domschild/.
# Aufruf (mit Fenster): <godot> --path . res://tools/capture_door.tscn
# Als Film:             <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_door.tscn
# Nutzt ein Wegwerf-Profil, der echte Spielstand bleibt unberührt.
const OUT := "res://art_preview_ingame/domschild/"

var runner := false
var room: OldTown
var hero: Hunter
var target := Vector2.INF

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file))

func nearest() -> Revenant:
	var best: Revenant
	for foe: Revenant in room.enemies:
		if best == null or foe.position.distance_to(hero.position) < best.position.distance_to(hero.position):
			best = foe
	return best

func _physics_process(_dt: float) -> void:
	if not runner or not is_instance_valid(hero):
		return
	var foe := nearest() if is_instance_valid(room) else null
	if target != Vector2.INF:
		hero.facing = hero.position.direction_to(target)
	elif foe:
		hero.facing = hero.position.direction_to(foe.position)

func walk(direction: Vector2, seconds: float) -> void:
	var keys := {"move_left":-direction.x,"move_right":direction.x,"move_up":-direction.y,"move_down":direction.y}
	for key: String in keys:
		if keys[key] > 0.3:
			Input.action_press(key)
	await wait(seconds)
	for key: String in keys:
		Input.action_release(key)

func press(action: String, seconds: float) -> void:
	Input.action_press(action)
	await wait(seconds)
	Input.action_release(action)

func blast(action: String, seconds: float, file: String) -> void:
	await press(action,seconds)
	await shot(file)

# Gegner relativ zu Elias, stunned Sekunden lang still.
func stage(places: Array, stunned := 9.0) -> void:
	for foe: Revenant in room.enemies.duplicate():
		foe.fall()
	for i: int in places.size():
		var at: Vector2 = hero.position+places[i]
		var foe := room.spawn(["revenant","grave_guard","revenant"][i % 3],at)
		foe.health.setup(foe.health.maximum)
		if stunned > 0:
			foe.stagger(stunned)
	await wait(0.35)

# Begehbarer Punkt mit möglichst viel freiem Boden ringsum.
func open_spot() -> Vector2:
	var best := hero.position
	var score := -1
	var area: Rect2 = room.layout.area()
	for i: int in 400:
		var at := area.position+Vector2(fmod(i*0.618034,1.0),i/400.0)*area.size
		var free := 0
		for x: int in range(-360,300,40):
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
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	var tower := get_tree().current_scene
	await wait(0.8)
	tower.open("rack")
	await wait(0.7)
	tower.panel.rows["door"].grab_focus()
	tower.panel.use()
	await wait(0.9)
	await shot("1_ruestkammer.png")
	tower.close()
	hero = tower.hero
	hero.position = Vector2(0,330)
	for i: int in 8:
		hero.facing = Vector2.DOWN.rotated(-i*TAU/8)
		await wait(0.28)
		if i == 1:
			await shot("2_hof.png")
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	room = get_tree().current_scene.get_node("Room")
	hero = room.hero
	hero.stats.crit = 0
	hero.health.setup(400)
	# Bühne: Raum leeren, dann Gegner gezielt aufstellen.
	RunManager.current.bonus = ""
	room.skip()
	room.build.choices.clear()
	get_tree().paused = false
	for layer: Node in get_tree().current_scene.get_children():
		if layer is BuildMenu:
			layer.close()
		elif layer is Banner:
			layer.hide()
	var spot := open_spot()
	hero.position = spot
	get_tree().current_scene.view.snap()
	target = spot+Vector2(420,330)
	await wait(0.9)
	await stage([Vector2(98,14),Vector2(80,74),Vector2(260,60)])
	for i: int in 4:
		Input.action_press("attack")
		await wait(0.06)
		Input.action_release("attack")
		await wait(0.06)
		await shot("3_stoss_%d.png" % i)
		await wait(0.36)
	# Decken: drei echte Treffer landen auf dem Schild, dann der Ansturm durch die Reihe.
	await stage([Vector2(170,60),Vector2(200,130),Vector2(290,190)])
	hero.health.setup(400)
	Input.action_press("attack")
	await wait(0.75)
	for i: int in 3:
		hero.receive(60,Vector2(-150,-118))
		await wait(0.1)
		await shot("4_decken_%d.png" % i)
		await wait(0.25)
	await wait(0.25)
	await shot("4_decken_voll.png")
	Input.action_release("attack")
	for i: int in 6:
		await wait(0.05)
		await shot("5_ansturm_%d.png" % i)
	await wait(0.9)
	# Wurf: von Gegner zu Gegner und zurück.
	hero.position = spot
	await stage([Vector2(190,110),Vector2(330,20),Vector2(120,250),Vector2(-60,190)])
	for round: int in 2:
		await press("special",0.05)
		for i: int in 8:
			await wait(0.08)
			await shot("6_wurf_%d%d.png" % [round,i])
		await wait(0.9)
	await stage([Vector2(-130,70),Vector2(-190,120)])
	target = hero.position+Vector2(-500,300)
	await wait(0.4)
	Input.action_press("dash")
	await walk(Vector2(-1,0.6).normalized(),0.1)
	Input.action_release("dash")
	await press("attack",0.05)
	for i: int in 5:
		await shot("7_sturmlauf_%d.png" % i)
		await wait(0.05)
	await wait(0.7)
	# Freier Kampf gegen wache Gegner.
	hero.health.setup(400)
	target = Vector2.INF
	await stage([Vector2(-150,-110),Vector2(170,-90),Vector2(-190,90),Vector2(180,110)],0.0)
	for i: int in 3:
		await walk(Vector2.from_angle(i*1.9),0.25)
		await press("attack",1.3)
		await shot("8_kampf_%d.png" % i)
		await wait(0.55)
		await press("special",0.05)
		await wait(0.25)
		await shot("8_kampf_%db.png" % i)
		await wait(0.7)
	await wait(0.6)
	get_tree().quit()
