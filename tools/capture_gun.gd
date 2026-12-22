extends Node

# Spielt eine Runde mit der Bockbüchse vor und legt Bilder nach art_preview_ingame/bockbuechse/.
# Aufruf (mit Fenster): <godot> --path . res://tools/capture_gun.tscn
# Als Film:             <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_gun.tscn
# Nutzt ein Wegwerf-Profil, der echte Spielstand bleibt unberührt.
const OUT := "res://art_preview_ingame/bockbuechse/"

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
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	var tower := get_tree().current_scene
	await wait(0.8)
	tower.open(1)
	await wait(0.7)
	tower.select("gun")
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
	await wait(2.0)
	var step := 0
	while not room.enemies.is_empty() and step < 14:
		var foe := nearest()
		var gap := foe.position.distance_to(hero.position)
		if gap > 270:
			await walk(hero.facing,0.35)
			continue
		if step % 5 == 2:
			Input.action_press("special")
			await wait(0.8)
			await shot("4_zielen_%d.png" % step)
			await wait(0.3)
			Input.action_release("special")
			await wait(0.05)
			await shot("5_vollkugel_%d.png" % step)
			await wait(0.45)
		elif step % 5 == 4 or gap < 90:
			Input.action_press("dash")
			await walk(-hero.facing if gap < 90 else hero.facing.orthogonal(),0.1)
			Input.action_release("dash")
			await wait(0.05)
			await press("attack",0.05)
			await shot("6_dash_%d.png" % step)
			await wait(0.35)
		else:
			await press("attack",0.04)
			await shot("3_schrot_%d.png" % step)
			await wait(0.38)
			if hero.attack.gun.shells == 0:
				await wait(0.35)
				await shot("7_nachladen_%d.png" % step)
		step += 1
	await wait(0.8)
	get_tree().quit()
