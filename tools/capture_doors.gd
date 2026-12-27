extends Node

# Türen mit Gott und Hauptlohn: Raum geschafft, Wahl von einem Gott, vor den Türen, durch eine davon und die Wahl dahinter.
# Film: <godot> --resolution 1920x1080 --fixed-fps 30 --write-movie film.avi --path . res://tools/capture_doors.tscn
# Zusatz "ordner=/tmp/bilder" legt an jeder Stelle ein Foto ab. Nutzt ein Wegwerf-Profil.
var folder := ""
var room: OldTown
var main: Node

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

# Eine Nacht, in der ein Kampf zu drei Kämpfen mit zwei Göttern und etwas anderem führt.
func crossing() -> MapGenerator.Stop:
	for saat: int in range(1,4000):
		RunManager.pending_seed = saat
		RunManager.begin()
		for row: Array in RunManager.rows:
			for stop: MapGenerator.Stop in row:
				if stop.kind == "fight" and stop.patron and stop.exits.size() == 3 and stop.exits.all(func(next: MapGenerator.Stop) -> bool: return next.kind == "fight") and stop.exits.filter(func(next: MapGenerator.Stop) -> bool: return next.patron != "").size() == 2 and stop.exits[0].patron:
					return stop
	return null

# Keine Welle, Elias steht schon hier.
func still(at: Vector2) -> void:
	room.clear_warnings()
	room.delay = 9999
	room.hero.position = at
	main.view.snap()

# Der letzte Gegner fällt, dann liegt der Lohn bereit.
func win() -> void:
	room.delay = 0
	var foe := room.spawn("revenant",room.hero.position+Vector2(110,-20))
	room.wave = RunManager.current.waves.size()
	foe.stagger(5)
	await frames(20)
	foe.receive(9999,Vector2(300,-60))
	while not is_instance_valid(room.reward):
		await get_tree().process_frame
	await frames(40)
	await walk(room.reward.position)
	await press("interact")
	while not main.builds.visible:
		await get_tree().process_frame

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for word: String in OS.get_cmdline_user_args():
		if word.begins_with("ordner="):
			folder = word.trim_prefix("ordner=")
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	var start := crossing()
	RunManager.current = start
	RunManager.cleared = false
	room.enter()
	still(room.layout.get_node("Door1").position+Vector2(0,300))
	await frames(10)
	await win()
	await frames(50)
	await shot("1_wahl")
	main.builds.choose(room.build.choices[0])
	await frames(20)
	for i: int in [2,1,0]:
		await walk(room.doors[i].position+Vector2(0,62))
		await frames(35)
		await shot("2_tuer%d" % i)
	main.chart.show()
	main.sync_pause()
	await frames(40)
	await shot("3_karte")
	main.chart.hide()
	main.sync_pause()
	await frames(5)
	await press("interact")
	while RunManager.current == start:
		await get_tree().process_frame
	still(room.hero.position)
	await frames(30)
	await win()
	await frames(60)
	await shot("4_wahl")
	get_tree().quit()
