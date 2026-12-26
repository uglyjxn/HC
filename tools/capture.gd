extends Node

# Screenshots aus dem laufenden Spiel nach art_preview_ingame/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture.tscn
# Nutzt ein Wegwerf-Profil, das echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/"

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ", OUT + file)

func scene() -> Node:
	return get_tree().current_scene

var runner := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		# Eigener Knoten unter root, damit der Szenenwechsel ihn nicht freigibt.
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	var tower := scene()
	await wait(1.6)
	await shot("hub_start.png")
	for spot: Array in [[Vector2(0,820),"hub_gitter.png"],[Vector2(530,-215),"hub_brunnen.png"],[Vector2(760,-420),"hub_tor.png"],[Vector2(-700,250),"hub_kutsche.png"]]:
		tower.hero.position = spot[0]
		tower.hero.facing = Vector2(0.4,1).normalized()
		tower.view.snap()
		await wait(1.2)
		await shot(spot[1])
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	var main := scene()
	var room: OldTown = main.get_node("Room")
	await wait(2.4)
	await shot("kampf_1.png")
	await wait(1.1)
	await shot("kampf_2.png")
	if not room.enemies.is_empty():
		var foe: Revenant = room.enemies[0]
		room.hero.position = foe.position + Vector2(-70, 10)
		await wait(0.45)
		await shot("kampf_telegraph.png")
		Input.action_press("attack")
		await wait(0.12)
		await shot("kampf_schlag.png")
		Input.action_release("attack")
	# Aufstellung aller Gegner, oben Grundform, unten Elite.
	room.skip()
	room.build.choices.clear()
	for child: Node in room.get_node("Entities").get_children():
		if child is CanvasItem and child != room.hero:
			child.hide()
	room.hero.position = Vector2(110,600)
	var ids := ["revenant","will_o_wisp","grave_guard","nightmare","church_grim","ancient_vampire"]
	for i: int in ids.size():
		for elite: int in 2:
			if elite and i >= 4:
				continue
			var enemy := room.spawn(ids[i], Vector2(170+i*190, 250+elite*250), elite == 1)
			enemy.target = null
	for layer: Node in main.get_children():
		if layer is CanvasLayer:
			layer.hide()
	await wait(1.0)
	await shot("gegner.png")
	get_tree().quit()
