extends Node

# Fotografiert alle Requisiten im laufenden Spiel nach art_preview_ingame/props/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_props.tscn
# Nutzt ein Wegwerf-Profil, der echte Spielstand bleibt unberührt.
const OUT := "res://art_preview_ingame/props/"
const LAYOUTS := ["domplatz", "gasse", "markt", "friedhof"]
# Standpunkte von Elias je Kampfraum.
const SPOTS := [
	[Vector2(800,760), Vector2(800,1290), Vector2(330,1330)],
	[Vector2(330,1090), Vector2(1240,520), Vector2(520,1290)],
	[Vector2(350,980), Vector2(850,1420), Vector2(1330,980)],
	[Vector2(350,790), Vector2(350,1120), Vector2(1330,900), Vector2(1330,1330)],
]

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + file + ".png"))
	print("Bild: ", OUT + file)

func bare(root: Node) -> void:
	for layer: Node in root.get_children():
		if layer is CanvasLayer and layer.layer >= 0:
			layer.hide()

func place(view: WorldView, hero: Hunter, at: Vector2) -> void:
	hero.position = at
	hero.facing = Vector2(0.4, 1).normalized()
	view.snap()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	var tower: Node = preload("res://scenes/hub/clock_tower.tscn").instantiate()
	add_child(tower)
	bare(tower)
	await wait(0.6)
	var stops := {"hof_stationen": Vector2(0,-150), "hof_mitte": Vector2(0,330), "hof_kutsche": Vector2(-700,130), "hof_brunnen": Vector2(640,60)}
	for id: String in stops:
		place(tower.view, tower.hero, stops[id])
		await wait(0.7)
		await shot(id)
	tower.queue_free()
	await wait(0.2)
	RunManager.pending_seed = 18800217
	var main: Node = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room: OldTown = main.get_node("Room")
	await wait(0.4)
	var stop: MapGenerator.Stop
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight" and stop == null:
				stop = node
	for i: int in LAYOUTS.size():
		stop.layout = i
		RunManager.current = stop
		RunManager.cleared = false
		room.enter()
		room.skip()
		room.build.choices.clear()
		bare(main)
		for j: int in SPOTS[i].size():
			place(main.view, room.hero, SPOTS[i][j])
			# Beim ersten Bild wartet die Aufnahme das Banner ab.
			await wait(3.2 if j == 0 else 0.6)
			bare(main)
			await shot("%s_%d" % [LAYOUTS[i], j])
	for kind: String in ["shop", "event", "rest", "treasure", "boss"]:
		stop.kind = kind
		RunManager.current = stop
		RunManager.cleared = false
		room.enter()
		place(main.view, room.hero, Vector2(500,470))
		await wait(0.7)
		bare(main)
		await shot("raum_" + kind)
		place(main.view, room.hero, Vector2(460,120))
		await wait(0.6)
		await shot("wand_" + kind)
	get_tree().quit()
