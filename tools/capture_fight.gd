extends "res://tools/balance/night_bot.gd"

# Filmt ganze Kampfräume, der Balancing-Bot spielt Elias. Für Vergleiche: gleicher Aufruf auf zwei Ständen.
# Film: <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_fight.tscn -- area=0 depth=5 kind=fight seed=3
# finds=14 gibt Elias vorher so viele zufällige Funde, wie spät in der Nacht.
# result=win oder result=loss zeigt stattdessen den Ergebnisbildschirm.
# Das Wegwerf-Profil lässt den echten Spielstand unberührt.

func _ready() -> void:
	process_physics_priority = -100
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	options.merge({"area":"0","depth":"5","kind":"fight","result":"","finds":"0"})
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		if pair.size() == 2:
			options[pair[0]] = pair[1]
	set_physics_process(false)
	HitFeel.fixed = 1.0/30.0
	GameState.weapon = options.weapon
	dice.seed = int(options.seed)
	RunManager.pending_seed = int(options.seed)
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	hero = room.hero
	mute(room.build.offer_ready)
	mute(room.completed)
	for area: int in int(options.area):
		main.menu.go_down(main,room)
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.depth >= int(options.depth) and stop.kind == options.kind and RunManager.current.depth < int(options.depth):
				RunManager.current = stop
	RunManager.cleared = false
	for i: int in int(options.finds):
		room.build.offer("Augment" if i % 2 == 0 else "Segen")
		take()
	room.enter()
	main.view.snap()
	if options.result:
		room.build.kills = 47
		RunManager.base_memories = 18
		for i: int in 9:
			room.build.offer("Augment" if i % 3 == 0 else "Segen")
			take()
		await frames_later(20)
		main.finish_run(options.result == "win")
		await frames_later(60)
		get_tree().quit()
		return
	print("Raum: ",RunManager.current.title(),", Wellen ",RunManager.current.roster)
	set_physics_process(true)
	var from := frame
	while not RunManager.cleared and frame-from < 60*60:
		await get_tree().physics_frame
	print("Dauer: %.1f s, Schaden an Elias: %d" % [(frame-from)/60.0,lost])
	await frames_later(45)
	get_tree().quit()

func frames_later(count: int) -> void:
	for i: int in count:
		await get_tree().process_frame
