extends Node

# Alle Gegner im echten Raum: Aufstellungen und Angriffe nach art_preview_ingame/gegner_neu/.
# Aufruf (mit Fenster):  <godot> --resolution 2560x1440 --path . res://tools/capture_foes.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/gegner_neu/"
const OLD: Array[String] = ["revenant","will_o_wisp","grave_guard","nightmare","church_grim","ancient_vampire"]
const NEW: Array[String] = ["aufhocker","nachtkrapp","roggenmuhme","feuermann","wasserspeier","kopfloser","basilisk","lehmgolem","weisse_frau","rattenkoenig","bilwis","nachzehrer","habergeiss","pestmaid","werwolf"]
var main: Node
var room: OldTown

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ", OUT + file)

func clear() -> void:
	for enemy: Revenant in room.enemies.duplicate():
		enemy.cancel_preview()
		enemy.queue_free()
	room.enemies.clear()
	room.boss = null
	for child: Node in room.get_node("Entities").get_children():
		if child != room.hero:
			child.queue_free()

func line_up(ids: Array[String], file: String, elite := false, gap := 175.0) -> void:
	clear()
	var center: Vector2 = room.layout.camera_bounds().get_center()
	room.hero.position = center + Vector2(0, 300)
	room.hero.facing = Vector2(0.4, 1).normalized()
	main.view.snap()
	for i: int in ids.size():
		var enemy := room.spawn(ids[i], center + Vector2((i - (ids.size() - 1) * 0.5) * gap, 120), elite)
		enemy.target = null
		enemy.facing = [Vector2(0.75, 1), Vector2(0, 1), Vector2(-0.75, 1)][i % 3].normalized()
	await wait(1.2)
	await shot(file)

func fight(id: String) -> void:
	clear()
	var center: Vector2 = room.layout.camera_bounds().get_center()
	room.hero.position = center + Vector2(80, 150)
	room.hero.health.setup(9999, 0)
	main.view.snap()
	var enemy := room.spawn(id, center + Vector2(-80, 90))
	var seen := {}
	for i: int in 240:
		await get_tree().process_frame
		if not is_instance_valid(enemy):
			break
		seen[enemy.state] = true
		if enemy.state == Revenant.State.TELEGRAPH and enemy.timer < 0.12 and not seen.has("a"):
			seen["a"] = true
			await shot("angriff/%s_1.png" % id)
		if enemy.state == Revenant.State.ATTACK and seen.has("a"):
			await get_tree().process_frame
			await shot("angriff/%s_2.png" % id)
			break

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + "angriff"))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	await wait(0.5)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight":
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
	await wait(0.6)
	await line_up(OLD.slice(0, 4), "1_bestehend.png")
	await line_up(OLD.slice(0, 4), "2_elite.png", true)
	await line_up(OLD.slice(4), "3_bosse.png", false, 300)
	# Neue Gegner nur, wenn ihre Dateien eingebaut sind.
	var added := NEW.filter(func(id: String) -> bool: return room.catalog.has(id))
	for i: int in ceili(added.size() / 5.0):
		await line_up(added.slice(i * 5, i * 5 + 5), "%d_neu.png" % (4 + i), false, 160)
	for id: String in OLD + added:
		await fight(id)
	get_tree().quit()
