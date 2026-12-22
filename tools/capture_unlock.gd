extends Node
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
	pass
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	GameState.memories = 145
	GameState.wins = 1
	GameState.ranks.assign({"blood":3,"aim":1,"pocket":2,"breath":1})
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await wait(1.0)
	var t: Node = get_tree().current_scene
	await shot("hof.png")
	for b in t.buttons:
		b.hide()
	t.overlay.hide()
	for n in t.get_node("Interface").get_children():
		if n is Label:
			n.hide()
	var m := UnlockMenu.new()
	t.get_node("Interface").add_child(m)
	for d in [1, 2, 3]:
		m.design = d
		for k in 2:
			m.open(k, "aim" if k == 0 else ["", "spear", "sabre", "gun"][d])
			await wait(0.25)
			await shot("d%d_%d.png" % [d, k])
	get_tree().quit()
