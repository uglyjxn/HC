extends Node

# Bilder des Freischalt-Menüs nach user://. Aufruf mit Fenster: <godot> --path . res://tools/capture_unlock.tscn
var runner := false
func wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout
func shot(f: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://" + f)
func _ready() -> void:
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	GameState.memories = 145
	GameState.ranks.assign({"blood":3,"aim":1,"pocket":2,"breath":1})
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await wait(1.0)
	var t: Node = get_tree().current_scene
	await shot("hof.png")
	for look: Array in [["clock","aim"],["clock","shadow"],["clock","reset"],["rack","door"],["rack","sabre"],["bells","wrath"],["bells","restless"]]:
		t.open(look[0])
		t.panel.rows[look[1]].grab_focus()
		if look[0] == "bells":
			t.panel.use()
		await wait(0.4)
		await shot("%s_%s.png" % look)
		t.close()
	get_tree().quit()
