extends Node

# Bilder vom Auftragsbuch und vom wachsenden Hof nach user://.
# Aufruf mit Fenster: <godot> --path . --fixed-fps 60 res://tools/capture_ledger.tscn
var runner := false
var tower: Node

func wait(s: float) -> void:
	# Nur die letzten Bilder vor der Aufnahme werden gezeichnet. Das geht nur mit --fixed-fps.
	RenderingServer.render_loop_enabled = false
	for i: int in roundi(s*60):
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for i: int in 4:
		await get_tree().process_frame

func shown() -> void:
	while tower.showing:
		await wait(0.1)

func shot(f: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://"+f)

func hof() -> void:
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	tower = get_tree().current_scene

func _ready() -> void:
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	await get_tree().process_frame
	await hof()
	await wait(1.0)
	await shot("hof_0_anfang.png")
	# Zweite Rückkehr: Uhr und Bücherschrank stellen sich vor.
	GameState.memories = 55
	GameState.runs = 1
	GameState.settle(0,false)
	await hof()
	await wait(1.4)
	await shot("hof_1_uhr.png")
	await wait(2.9)
	await shot("hof_2_buch.png")
	await shown()
	GameState.runs = 4
	for deed: String in ["reach_grim","beat_grim","beat_grim_sabre"]:
		GameState.deeds[deed] = 1
	GameState.deeds["task_pit"] = 3
	GameState.deeds["task_flawless"] = 1
	tower.open("book")
	await wait(0.4)
	await shot("buch_0_auftraege.png")
	tower.panel.pick("well")
	tower.panel.use()
	await wait(1.6)
	await shot("hof_3_brunnen.png")
	await shown()
	Ledger.open_all()
	GameState.fresh.clear()
	for id: String in tower.STATIONS:
		tower.place(id,1.0)
	for item: BuildItem in OrderBook.shelf():
		if hash(item.title) % 3:
			GameState.codex["item:"+BuildManager.key(item)] = 1
	for group: Array in OrderBook.FOES:
		for title: String in group.slice(0,6):
			GameState.codex["foe:"+title] = 14
	await wait(0.3)
	await shot("hof_4_voll.png")
	tower.open("book")
	for tab: int in [0,1,2,3]:
		tower.panel.turn(tab)
		await wait(0.3)
		await shot("buch_%d.png" % (tab+1))
	tower.panel.browse(1)
	await wait(0.3)
	await shot("buch_5.png")
	tower.close()
	tower.open("well")
	tower.panel.pick("Veles")
	tower.panel.use()
	await wait(0.4)
	await shot("brunnen.png")
	tower.close()
	tower.open("coach")
	await wait(0.4)
	await shot("kutsche.png")
	tower.close()
	for spot: Array in [["well",Vector2(-360,250)],["coach",Vector2(580,170)],["book",Vector2(250,340)]]:
		tower.hero.position = spot[1]
		tower.view.snap()
		await wait(0.4)
		await shot("station_%s.png" % spot[0])
	tower.depart(1)
	await get_tree().scene_changed
	await wait(1.2)
	await shot("fahrt.png")
	get_tree().quit()
