extends Node

# Screenshots der Oberfläche nach art_preview_ingame/ui/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_ui.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/ui/"

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ", OUT + file)

func give(build: BuildManager, slot: String, patron: String, tier := 0, level := 1) -> void:
	for item: BuildItem in build.catalog:
		if item.slot == slot and (patron == "" or item.patron.begins_with(patron)) and build.eligible(item) and not build.owned(item):
			var entry := build.make_entry(item, tier)
			entry.level = level
			build.equip(entry, true)
			return

var runner := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		# Eigener Knoten unter root, damit der Szenenwechsel ihn nicht freigibt.
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	var main: Node = get_tree().current_scene
	var room: OldTown = main.get_node("Room")
	await wait(1.0)
	var build := room.build
	give(build, "Attack", "Perun", 1, 2)
	give(build, "Special", "Brigid", 2)
	give(build, "Cast", "Perchta", 0)
	give(build, "Passiv", "", 0)
	give(build, "Augment", "", 0)
	build.charge = 65
	room.hero.health.max_armor = 30
	room.hero.health.armor = 18
	room.hero.health.lives = 2
	room.hero.health.current = 74
	RunManager.gold = 140
	await wait(1.2)
	await shot("1_hud.png")
	main.hud.say("Elias: „Die Uhr schlägt zwei. Wieder einmal.“", 4)
	main.hud.banner.announce("Umgeschmiedet", "Klingensturm", "")
	await wait(0.6)
	await shot("2_banner.png")
	build.offer("Segen")
	await wait(0.4)
	await shot("3_segenswahl.png")
	main.builds.close()
	build.choices.clear()
	build.offer("Augment")
	await wait(0.4)
	await shot("4_augmentwahl.png")
	main.builds.close()
	build.choices.clear()
	main.builds.overview()
	await wait(0.4)
	await shot("5_inventar.png")
	main.builds.close()
	for item: BuildItem in build.catalog:
		if item.slot == "Attack" and not build.owned(item) and build.conflict(item):
			main.builds.choose(build.make_entry(item, 2))
			break
	await wait(0.4)
	await shot("5b_ersetzen.png")
	main.builds.close()
	main.pause_menu.open()
	await wait(0.4)
	await shot("6_pause.png")
	main.pause_menu.choose(1)
	await wait(0.4)
	await shot("7_einstellungen.png")
	main.pause_menu.settings.close()
	main.pause_menu.choose(2)
	await wait(0.4)
	await shot("8_steuerung.png")
	main.pause_menu.close()
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "shop":
				RunManager.current = node
	main.station.room.goods = Market.lay_out(RunManager.current,main.station.room.build)
	main.station.open()
	await wait(0.4)
	await shot("9_station.png")
	main.station.hide()
	get_tree().paused = false
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await wait(1.5)
	var tower: Node = get_tree().current_scene
	await shot("10_hof.png")
	tower.open("clock")
	await wait(0.4)
	await shot("11_talente.png")
	get_tree().quit()
