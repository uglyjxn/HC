extends Node

# Die Probeszene im Blender-Stil mit Elias und Gegnern. Nach art_preview_ingame/atelier/.
# Fotos (mit Fenster):  <godot> --resolution 2560x1440 --path . res://tools/capture_atelier.tscn
# Film:                 <godot> --resolution 1280x720 --fixed-fps 30 --write-movie film.avi --path . res://tools/capture_atelier.tscn -- film
# Nutzt ein Wegwerf-Profil.
const OUT := "res://art_preview_ingame/atelier/"
var main: Node
var room: OldTown
var hud_layers: Array[Node] = []

func play(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		await get_tree().physics_frame

func shot(file: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT,file)

func clear() -> void:
	for enemy: Revenant in room.enemies.duplicate():
		enemy.cancel_preview()
		enemy.queue_free()
	room.enemies.clear()
	room.boss = null

func spot(a: float, b: float) -> Vector2:
	return Vector2(a-b,a+b)*70.71

# at: Raumachsen von Elias, dann [Gegner, a, b, Blickrichtung]
func still(file: String, hero_at: Vector2, foes: Array, facing := Vector2(0.4,1), hud := false) -> void:
	clear()
	room.hero.position = spot(hero_at.x,hero_at.y)
	room.hero.facing = facing.normalized()
	main.view.snap()
	for foe: Array in foes:
		var enemy := room.spawn(foe[0],spot(foe[1],foe[2]))
		enemy.target = null
		enemy.facing = (foe[3] as Vector2).normalized()
	await play(1.0)
	for layer: Node in main.get_children():
		if layer is CanvasLayer:
			layer.visible = hud and layer in hud_layers
	await shot(file)

# Rundgang an allen Lichtern vorbei, Elias schlägt zu, sobald jemand nah genug ist.
func film() -> void:
	clear()
	room.hero.position = spot(3.3,10.0)
	main.view.snap()
	for layer: Node in hud_layers:
		layer.show()
	for foe: Array in [["revenant",8.2,2.6],["revenant",6.6,3.4],["revenant",10.6,6.2]]:
		room.spawn(foe[0],spot(foe[1],foe[2]))
	print("Filmbeginn: ",Engine.get_frames_drawn())
	for goal: Vector2 in [Vector2(3.3,6.0),Vector2(3.4,3.0),Vector2(7.0,2.6),Vector2(10.3,3.0),Vector2(10.2,6.6),Vector2(8.6,9.0),Vector2(8.6,9.0)]:
		var end := spot(goal.x,goal.y)
		for i: int in 170:
			var way: Vector2 = end-room.hero.position
			var near: Revenant = null
			for enemy: Revenant in room.enemies:
				if is_instance_valid(enemy) and enemy.position.distance_to(room.hero.position) < 170:
					near = enemy
			if near:
				room.hero.facing = room.hero.position.direction_to(near.position)
				steer(room.hero.facing*0.4)
				if i % 14 == 0:
					Input.action_press("attack")
				elif i % 14 == 3:
					Input.action_release("attack")
			else:
				Input.action_release("attack")
				if way.length() < 26:
					break
				steer(way.normalized())
			await get_tree().physics_frame
	Input.action_release("attack")
	steer(Vector2.ZERO)
	await play(1.2)

func steer(way: Vector2) -> void:
	for row: Array in [["move_right",way.x],["move_left",-way.x],["move_down",way.y],["move_up",-way.y]]:
		if row[1] > 0.05:
			Input.action_press(row[0],row[1])
		else:
			Input.action_release(row[0])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	var args := OS.get_cmdline_user_args()
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await play(0.3)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight" and node.depth > 0:
				RunManager.current = node
	RunManager.current.kind = "probe"
	RunManager.current.waves.clear()
	RunManager.current.waves.append(PackedInt32Array())
	RunManager.current.roster.clear()
	RunManager.current.roster.append(PackedStringArray())
	RunManager.cleared = false
	room.enter()
	room.delay = 99999.0
	room.build.choices.clear()
	for layer: Node in main.get_children():
		if layer is CanvasLayer:
			if layer.visible:
				hud_layers.append(layer)
			layer.hide()
	await play(0.4)
	for door: Node in room.doors:
		door.hide()
	room.lamp.hide()
	if "film" in args:
		await film()
	else:
		await still("1_tor",Vector2(5.6,4.2),[["revenant",9.6,3.4,Vector2(-1,0.4)],["revenant",9.0,4.6,Vector2(-1,0.2)]],Vector2(1,0.1),true)
		await still("2_fenster",Vector2(3.4,3.1),[["revenant",2.6,5.0,Vector2(0.6,-1)]],Vector2(0.2,1))
		await still("3_tiefe",Vector2(8.6,9.0),[["revenant",10.0,8.2,Vector2(-1,0)]],Vector2(1,0))
	get_tree().quit()
