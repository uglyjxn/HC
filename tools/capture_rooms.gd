extends Node

# Screenshots der vier Kampfräume nach art_preview_ingame/raeume/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_rooms.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/raeume/"
const NAMES := ["domplatz", "gasse", "markt", "friedhof"]

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ", OUT + file)

func place(main: Node, room: OldTown, at: Vector2) -> void:
	room.hero.position = at
	room.hero.facing = Vector2(0.4, 1).normalized()
	main.view.snap()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	var main: Node = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room: OldTown = main.get_node("Room")
	await wait(0.5)
	var fight: MapGenerator.Stop
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight" and fight == null:
				fight = node
	for i: int in NAMES.size():
		fight.layout = i
		RunManager.current = fight
		RunManager.cleared = false
		room.enter()
		await wait(1.4)
		await shot("%d_%s_start.png" % [i, NAMES[i]])
		var pits := room.layout.get_children().filter(func(n: Node) -> bool: return n is AbyssPit)
		if not pits.is_empty():
			var pit: AbyssPit = pits[0]
			var top := Vector2(0, INF)
			for p: Vector2 in pit.outline:
				if p.y < top.y:
					top = p
			place(main, room, pit.position + top + Vector2(0, -45))
			await wait(0.8)
			await shot("%d_%s_abgrund.png" % [i, NAMES[i]])
		room.skip()
		if room.build.choices.size() > 0:
			main.builds.choose(room.build.choices.front())
			if main.builds.pending:
				main.builds.confirm()
		var marker := room.layout.get_node_or_null("Door0")
		if marker:
			place(main, room, marker.position + Vector2(0, 110))
			await wait(0.8)
			await shot("%d_%s_tor.png" % [i, NAMES[i]])
	get_tree().quit()
