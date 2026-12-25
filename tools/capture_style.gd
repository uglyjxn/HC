extends Node

# Gegner und Bosse eines Gebiets im echten Raum, für Vorher/Nachher-Vergleiche. Nach art_preview_ingame/stil/.
# Fotos (mit Fenster):  <godot> --resolution 2560x1440 --path . res://tools/capture_style.tscn -- 0
# Film:                 <godot> --resolution 1280x720 --fixed-fps 30 --write-movie film.avi --path . res://tools/capture_style.tscn -- 0 film
# Die Zahl ist das Gebiet (0 Altstadt, 1 Katakomben, 2 Siele). Nutzt ein Wegwerf-Profil.
const OUT := "res://art_preview_ingame/stil/"
var main: Node
var room: OldTown

func play(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		await get_tree().physics_frame

func shot(file: String) -> void:
	for layer: CanvasLayer in get_tree().root.find_children("*","CanvasLayer",true,false):
		layer.hide()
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

func line_up(ids: Array, file: String, elite := false, gap := 175.0) -> void:
	clear()
	var center: Vector2 = room.layout.camera_bounds().get_center()
	room.hero.position = center+Vector2(0,230)
	room.hero.facing = Vector2(0.4,1).normalized()
	main.view.snap()
	for i: int in ids.size():
		var enemy := room.spawn(ids[i],center+Vector2((i-(ids.size()-1)*0.5)*gap,40 if i%2 else 90),elite)
		enemy.target = null
		enemy.facing = [Vector2(0.75,1),Vector2(0,1),Vector2(-0.75,1)][i%3].normalized()
	await play(1.0)
	await shot(file)

func film(ids: Array, seconds: float) -> void:
	clear()
	var center: Vector2 = room.layout.camera_bounds().get_center()
	room.hero.position = center+Vector2(0,90)
	main.view.snap()
	for i: int in ids.size():
		room.spawn(ids[i],center+Vector2.from_angle(TAU*i/ids.size()+0.5)*Vector2(330,250))
	await play(seconds)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	var args := OS.get_cmdline_user_args()
	var area := int(args[0]) if not args.is_empty() else 0
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await play(0.3)
	if area > 0:
		main.menu.go_down(main,room,area)
		await play(1.2)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight" and node.depth > 0:
				RunManager.current = node
	RunManager.current.layout = 0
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
			layer.hide()
	await play(0.4)
	var region := MapGenerator.AREAS[area]
	if "film" in args:
		await film(region.pool.slice(0,3),6.0)
		if region.pool.size() > 3:
			await film(region.pool.slice(3),6.0)
		await film([region.mini],8.0)
		await film([region.boss],10.0)
	else:
		await line_up(region.pool,"%d_gegner" % area)
		if area == 0:
			await line_up(region.pool,"0_elite",true)
		await line_up([region.mini,region.boss],"%d_bosse" % area,false,330)
	get_tree().quit()
