extends Node

# Bilder vom Geläut, den Siegeln in der Rüstkammer, der Karte und einer Tür mit Totentanz.
# Aufruf mit Fenster: <godot> --path . res://tools/capture_peal.tscn -- ordner=/tmp/bilder
var folder := "user://"
var runner := false

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(folder.path_join(file+".png"))

func _ready() -> void:
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("ordner="):
			folder = argument.trim_prefix("ordner=")
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	GameState.ranks.assign({"breath":3})
	GameState.records.assign({"sabre":13,"pair":4,"spear":21,"gun":2,"dragon":9,"door":12})
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	await wait(1.0)
	var tower: Node = get_tree().current_scene
	tower.open("bells")
	await wait(0.4)
	await shot("gelaeut_stumm")
	for step: Array in [["hunger",2],["iron",1],["restless",1],["dance",3],["wrath",3],["cold",2],["short",1]]:
		GameState.ring(step[0],step[1])
	tower.panel.build()
	tower.panel.rows["dance"].grab_focus()
	await wait(0.4)
	await shot("gelaeut_13")
	GameState.ring("hunger",3)
	GameState.ring("iron",3)
	GameState.ring("restless",3)
	GameState.ring("broken",3)
	tower.panel.build()
	tower.panel.rows["wrath"].grab_focus()
	await wait(0.4)
	await shot("gelaeut_voll")
	tower.panel.close()
	tower.open("rack")
	await wait(0.4)
	await shot("ruestkammer")
	tower.panel.close()
	RunManager.pending_seed = 11
	tower.open("gate")
	RunManager.pending_porch = false
	await get_tree().scene_changed
	await wait(1.6)
	var main: Node = get_tree().current_scene
	var room: OldTown = main.get_node("Room")
	await shot("geschenk_1")
	var gift := 1
	while not room.build.choices.is_empty():
		main.builds.choose(room.build.choices[0])
		if main.builds.pending:
			main.builds.confirm()
		await wait(1.0)
		gift += 1
		if not room.build.choices.is_empty():
			await shot("geschenk_%d" % gift)
	main.chart.show()
	await wait(0.4)
	await shot("karte")
	main.chart.hide()
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.exits.any(func(next: MapGenerator.Stop) -> bool: return next.dance):
				RunManager.current = stop
	RunManager.current.layout = 0
	RunManager.cleared = false
	room.enter()
	RunManager.claim(room.hero)
	room.unlock()
	await wait(2.6)
	for door: TownDoor in room.doors:
		if door.target.dance:
			room.hero.position = door.position+Vector2(0,84)
	main.view.snap()
	await wait(0.2)
	await shot("tuer")
	get_tree().quit()
