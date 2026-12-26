extends Node

# Der Kreuzgang am Anfang der Nacht: aus dem Hof durch das Tor, eine Gabe nehmen, weiter in den ersten Raum.
# Film: <godot> --resolution 1920x1080 --fixed-fps 30 --write-movie film.avi --path . res://tools/capture_porch.tscn
# Zusatz "augment" nimmt den Amboss statt des Segens, "ordner=/tmp/bilder" legt an jeder Stelle ein Foto ab.
# Nutzt ein Wegwerf-Profil.
var folder := ""
var runner := false
var room: OldTown

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame

func shot(file: String) -> void:
	if folder:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(folder.path_join(file+".png"))

func steer(way: Vector2) -> void:
	for row: Array in [["move_right",way.x],["move_left",-way.x],["move_down",way.y],["move_up",-way.y]]:
		if row[1] > 0.05:
			Input.action_press(row[0],row[1])
		else:
			Input.action_release(row[0])

# Läuft über das Wegraster zu einem Punkt.
func walk(goal: Vector2) -> void:
	var hero := room.hero
	for i: int in 900:
		if hero.position.distance_to(goal) < 24:
			break
		var cell := func(at: Vector2) -> Vector2i: return Vector2i((at/room.paths.cell_size).round())
		var line := room.paths.get_point_path(cell.call(hero.position),cell.call(goal),true)
		steer(hero.position.direction_to(goal if line.size() < 4 else line[3]))
		await get_tree().physics_frame
	steer(Vector2.ZERO)

func press(action: String) -> void:
	Input.action_press(action)
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release(action)

func _ready() -> void:
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	for word: String in args:
		if word.begins_with("ordner="):
			folder = word.trim_prefix("ordner=")
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await frames(12)
	var tower: Node = get_tree().current_scene
	tower.hero.position = tower.STATIONS.gate[1]+Vector2(-40,60)
	await frames(24)
	RunManager.pending_seed = 7
	tower.open("gate")
	await get_tree().scene_changed
	var main: Node = get_tree().current_scene
	room = main.get_node("Room")
	await frames(50)
	await shot("1_eingang")
	var gift: Node2D = room.gifts[int("augment" in args)]
	await walk(room.gifts[0].position.lerp(room.gifts[1].position,0.5)+Vector2(-20,40))
	await frames(25)
	await shot("2_gaben")
	await walk(gift.position+Vector2(0,85))
	await frames(15)
	await shot("3_davor")
	await press("interact")
	await frames(60)
	await shot("4_karte")
	main.builds.choose(room.build.choices[0])
	await frames(30)
	await shot("5_genommen")
	var gate: Vector2 = room.layout.get_node("Door1").position
	await walk(gate+Vector2(-25,50))
	await frames(25)
	await shot("6_tor")
	main.chart.show()
	main.sync_pause()
	await frames(10)
	await shot("7_karte_der_nacht")
	main.chart.hide()
	main.sync_pause()
	await press("interact")
	await frames(20)
	await shot("8_erster_raum")
	get_tree().quit()
