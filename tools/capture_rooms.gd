extends Node

# Screenshots der vier Kampfräume und der Halle nach art_preview_ingame/raeume/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_rooms.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
# Pro Raum: Startpunkt, Abbruchkante, Abgrund (falls vorhanden) und Tor. Im Domplatz zusätzlich
# eine Aufnahme mit der ersten Gegnerwelle für die Größenverhältnisse.
const OUT := "res://art_preview_ingame/raeume/"
const NAMES := ["domplatz", "gasse", "markt", "friedhof", "halle"]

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

func walkable(room: OldTown, point: Vector2) -> bool:
	var cell := Vector2i((point / room.paths.cell_size).round())
	return room.paths.is_in_boundsv(cell) and not room.paths.is_point_solid(cell)

# Schiebt einen Punkt in Schritten, bis er auf begehbarem Boden liegt.
func settle(room: OldTown, point: Vector2, step: Vector2) -> Vector2:
	for i: int in 20:
		if walkable(room, point + step * i):
			return point + step * i
	return room.layout.get_node("PlayerStart").position

# Längste Abbruchkante mit Boden darüber, möglichst weit weg vom Startpunkt.
func cliff_spot(room: OldTown) -> Vector2:
	var layout := room.layout
	var start: Vector2 = layout.get_node("PlayerStart").position
	var best := Vector2.INF
	var best_score := -1.0
	for i: int in layout.outline.size():
		if i in layout.wall_edges:
			continue
		var from := layout.outline[i]
		var to := layout.outline[(i + 1) % layout.outline.size()]
		var mid := (from + to) * 0.5
		if absf(to.x - from.x) < 1.0 or not Geometry2D.is_point_in_polygon(mid - Vector2(0, 8), layout.outline):
			continue
		var score := from.distance_to(to) + (400.0 if mid.distance_to(start) > 300 else 0.0)
		if score > best_score:
			best_score = score
			best = mid
	if best == Vector2.INF:
		return start
	return settle(room, best + Vector2(0, -60), Vector2(0, -16))

func choose_reward(main: Node, room: OldTown) -> void:
	if room.build.choices.size() > 0:
		main.builds.choose(room.build.choices.front())
		if main.builds.pending:
			main.builds.confirm()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var folder := ProjectSettings.globalize_path(OUT)
	DirAccess.make_dir_recursive_absolute(folder)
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
		var hall := i == 4
		fight.layout = mini(i, 3)
		if hall:
			fight.kind = "rest"
		RunManager.current = fight
		RunManager.cleared = false
		room.enter()
		var prefix := "%d_%s_" % [i, NAMES[i]]
		if i == 0:
			# Erste Welle abwarten (Ankündigung 0,8 s), dann kurz vor dem ersten Angriff aufnehmen.
			choose_reward(main, room)
			for t: int in 40:
				if not room.enemies.is_empty():
					break
				await wait(0.1)
			# Elias zwischen die Gegner stellen, damit sie im Bild sind.
			var middle := Vector2.ZERO
			for enemy: Revenant in room.enemies:
				middle += enemy.position / room.enemies.size()
			place(main, room, settle(room, middle + Vector2(0, 120), Vector2(0, 16)))
			await wait(0.25)
			await shot(prefix + "gegner.png")
		if not hall:
			room.skip()
			choose_reward(main, room)
		place(main, room, room.layout.get_node("PlayerStart").position)
		await wait(1.0)
		await shot(prefix + "start.png")
		place(main, room, cliff_spot(room))
		await wait(0.8)
		await shot(prefix + "kante.png")
		var pits := room.layout.pits()
		if not pits.is_empty():
			var pit: AbyssPit = pits[0]
			var top := Vector2(0, INF)
			for p: Vector2 in pit.outline:
				if p.y < top.y:
					top = p
			place(main, room, settle(room, pit.position + top + Vector2(0, -50), Vector2(0, -16)))
			await wait(0.8)
			await shot(prefix + "abgrund.png")
		# Ein echtes Tor mit Kugel, sonst der Marker Door1 bzw. Door0.
		var marker: Node2D = room.doors[0] if not room.doors.is_empty() else room.layout.get_node_or_null("Door1")
		if marker == null:
			marker = room.layout.get_node_or_null("Door0")
		if marker:
			place(main, room, settle(room, marker.position + Vector2(0, 120), Vector2(0, 16)))
			await wait(0.8)
			await shot(prefix + "tor.png")
		if hall:
			fight.kind = "fight"
	get_tree().quit()
