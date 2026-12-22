extends Node

# Screenshots des Hauptmenüs nach art_preview_ingame/titel/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_title.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/titel/"
var runner := false

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ", OUT + file)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/title/title.tscn")
	await get_tree().scene_changed
	await wait(2.5)
	await shot("1_erster_start.png")
	GameState.memories = 140
	GameState.runs = 12
	GameState.wins = 3
	GameState.persist()
	get_tree().change_scene_to_file("res://scenes/title/title.tscn")
	await get_tree().scene_changed
	await wait(3.0)
	await shot("2_hauptmenue.png")
	var title: Node = get_tree().current_scene
	title.new_game()
	await wait(0.4)
	await shot("3_neues_spiel.png")
	title.cancel()
	title.open_settings()
	await wait(0.4)
	await shot("4_einstellungen.png")
	title.settings.close()
	title.open_controls()
	await wait(0.4)
	await shot("5_steuerung.png")
	title.controls.close()
	title.start()
	await get_tree().scene_changed
	await wait(1.0)
	get_tree().current_scene.pause_menu.open()
	await wait(0.4)
	await shot("6_hof_menue.png")
	for suffix: String in ["", ".bak"]:
		DirAccess.remove_absolute(SaveManager.path + suffix)
	get_tree().quit()
