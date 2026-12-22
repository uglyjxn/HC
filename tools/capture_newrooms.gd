extends Node

# Screenshots der Kampfräume beider Gebiete nach art_preview_ingame/kampfraeume/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_newrooms.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
# Pro Raum: der ganze Raum von weiter weg und ein Kampf in der Spielansicht.
const OUT := "res://art_preview_ingame/kampfraeume/"
var room: OldTown
var main: Node

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT+file)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await wait(0.3)
	for area: int in 2:
		if area == 1:
			main.menu.go_down(main,room)
		var region := MapGenerator.AREAS[area]
		for i: int in region.names.size():
			RunManager.current.layout = i
			RunManager.cleared = false
			room.enter()
			room.clear_warnings()
			room.delay = 0
			for slot: int in 4:
				room.spawn(region.pool[(i+slot) % region.pool.size()],room.layout.get_node("Spawn%d" % slot).position)
			for unit: Revenant in room.enemies:
				unit.timer = 60
				unit.state = Revenant.State.IDLE
			room.hero.position = room.layout.get_node("Station").position
			room.hero.facing = Vector2(0.4,-1).normalized()
			main.view.snap()
			await wait(0.5)
			var id := room.layout.scene_file_path.get_file().get_basename()
			await shot("%d_%d_%s" % [area,i,id])
			await overview("%d_%d_%s_ganz" % [area,i,id])
	get_tree().quit()

# Der ganze Raum in einem Bild: Die Spielkamera ruht so lange.
func overview(file: String) -> void:
	main.set_process(false)
	main.set_physics_process(false)
	var box := room.layout.camera_bounds()
	var screen := get_viewport().get_visible_rect().size
	var q := WorldView.PROJECTION
	var k := minf(screen.x/box.size.x,screen.y/(box.size.y*q))
	var target := Transform2D(Vector2(k,0),Vector2(0,k*q),screen*0.5-box.get_center()*Vector2(k,k*q))
	get_viewport().canvas_transform = target
	await wait(0.1)
	get_viewport().canvas_transform = target
	await shot(file)
	main.set_process(true)
	main.set_physics_process(true)
