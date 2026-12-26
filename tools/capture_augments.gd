extends Node

# Amboss-Tür, Augment-Auswahl, Übersicht und Rüstkammer als Bilder nach user://.
# Aufruf mit Fenster: <godot> --path . res://tools/capture_augments.tscn -- <form>
var runner := false

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://" + file)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	var id: String = OS.get_cmdline_user_args()[0]
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	GameState.memories = 145
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await wait(1.0)
	var tower: Node = get_tree().current_scene
	tower.open("rack")
	for row: String in GameState.FORMS:
		tower.panel.rows[row].grab_focus()
		await wait(0.4)
		await shot("kammer_%s.png" % row)
	GameState.select_form(id)
	RunManager.pending_seed = 18800217
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	var main: Node = get_tree().current_scene
	var room: OldTown = main.get_node("Room")
	room.hero.health.invincible = true
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.exits.size() == 3:
				RunManager.current = stop
	RunManager.current.kind = "fight"
	RunManager.current.layout = 0
	RunManager.current.bonus = "Augment"
	RunManager.cleared = false
	room.enter()
	await wait(0.5)
	for gate: Node in room.doors:
		gate.target.kind = "fight"
		gate.target.bonus = "Augment"
	room.skip()
	await wait(2.5)
	await shot("auswahl.png")
	main.builds.choose(room.build.choices.front())
	await wait(6.0)
	room.hero.position = room.doors[1].position+Vector2(0,110)
	main.view.snap()
	await wait(0.3)
	await shot("tuer.png")
	main.builds.overview()
	await wait(0.5)
	await shot("uebersicht.png")
	get_tree().quit()
