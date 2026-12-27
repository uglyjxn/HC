extends "res://tools/capture_fight.gd"

# Filmt die Eliten mit Namen und danach ihre Trophäen im Einsatz, der Balancing-Bot spielt Elias.
# Film: <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_elites.tscn -- champion=kuester seconds=14
# trophy=grave_bell,night_shade zeigt stattdessen eine normale Welle mit diesen Trophäen. shots=ordner legt Bilder von Tür und Übersicht ab.
# boss=0 (Gebiet 0 bis 2) filmt die Zugabe des Gebietsbosses bei Zorn der Alten mit drei Schlägen.
# tough=5 gibt den normalen Gegnern fünffaches Leben, damit man die Trophäen länger sieht.

func _ready() -> void:
	process_physics_priority = -100
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	options.merge({"champion":"","trophy":"","seconds":"14","layout":"0","shots":"","level":"1","tough":"1","boss":""})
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
	mute(room.completed)
	if options.shots:
		await pictures()
		get_tree().quit()
		return
	if options.boss:
		await encore(int(options.boss))
		get_tree().quit()
		return
	var stop: MapGenerator.Stop
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "elite" and stop == null:
				stop = node
	stop.layout = int(options.layout)
	if options.champion:
		stop.waves[-1] = PackedInt32Array([0,6,12])
		stop.roster[-1] = PackedStringArray([options.champion,"revenant","revenant"])
	else:
		stop.kind = "fight"
		stop.bonus = ""
		stop.waves[-1] = PackedInt32Array([0,6,12,1,7,13])
		stop.roster[-1] = PackedStringArray(["revenant","revenant","revenant","revenant","will_o_wisp","revenant"])
		for id: String in options.trophy.split(","):
			for i: int in int(options.level):
				room.build.claim_trophy(load("res://data/trophies/%s.tres" % id))
	RunManager.current = stop
	RunManager.cleared = false
	room.enter()
	# Nur die letzte Welle, sie beginnt gleich um Elias herum.
	room.clear_warnings()
	room.delay = 0
	room.wave = stop.waves.size()-1
	# Die Gruppe steht für die Aufnahme mitten auf dem Platz.
	var middle := Vector2.ZERO
	for spot: Vector2 in room.spots:
		middle += spot/room.spots.size()
	for spot: Vector2 in room.spots.duplicate():
		if spot.distance_to(middle) < room.spots[0].distance_to(middle):
			room.spots[0] = spot
	for i: int in 5:
		room.spots[[6,12,1,7,13][i]] = room.spots[0]+Vector2.from_angle(i*TAU/5)*150
	room.announce(1.0)
	# Elias steht gleich vor der Gruppe.
	for i: int in 16:
		var at := room.spots[0]+Vector2.from_angle(PI*0.5+i*TAU/16)*280
		if room.free_way(room.spots[0],at):
			hero.position = at
			break
	main.view.snap()
	set_physics_process(true)
	await frames_later(34)
	for unit: Revenant in room.enemies:
		room.rouse(unit.squad)
		if options.trophy:
			unit.health.setup(unit.data.life*float(options.tough),0,false)
	var from := frame
	while not RunManager.cleared and frame-from < 60*int(options.seconds):
		# Für den Nachtschatten springt Elias regelmäßig von selbst.
		if options.trophy.contains("night_shade") and (frame-from) % 75 == 40:
			tap("dash")
		await get_tree().physics_frame
	print("Dauer: %.1f s, Schaden an Elias: %d, geschafft: %s" % [(frame-from)/60.0,lost,RunManager.cleared])
	await frames_later(75)
	get_tree().quit()

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(options.shots+"/"+file+".png")

# Türen zu allen vier Eliten, Karte, HUD und Übersicht.
func pictures() -> void:
	var ids := MapGenerator.CHAMPIONS.values()
	for set: int in 2:
		var from: MapGenerator.Stop
		for row: Array in RunManager.rows:
			for node: MapGenerator.Stop in row:
				if node.exits.size() == 3:
					from = node
		from.kind = "fight"
		from.layout = 0
		RunManager.current = from
		RunManager.cleared = false
		for i: int in 3:
			var stop := from.exits[i]
			stop.kind = "mini" if i == 2 else "elite"
			stop.bonus = "Selten" if i == 2 else "Trophäe"
			stop.patron = "Veles" if i == 2 else ""
			stop.roster.assign([PackedStringArray([ids[(set*2+i) % 4]])])
		room.enter()
		RunManager.claim(hero)
		room.unlock()
		await frames_later(200)
		for i: int in 3:
			hero.position = room.doors[i].position+Vector2(0,84)
			main.view.snap()
			await frames_later(4)
			await shot("tuer_%d_%d" % [set,i])
	for id: String in ids:
		room.build.claim_trophy(room.catalog[id].trophy)
	for kind: String in ["Segen","Augment","Segen","Augment","Selten"]:
		room.build.offer(kind)
		if kind == "Selten":
			await frames_later(8)
			await shot("auswahl_selten")
		take()
	room.build.claim_trophy(room.catalog["kuester"].trophy)
	await frames_later(20)
	await shot("hud")
	main.builds.overview()
	await frames_later(5)
	await shot("uebersicht")

# Der Boss beginnt knapp über einem Fünftel seines Lebens.
func encore(area: int) -> void:
	GameState.bells.assign({"wrath":3})
	main.menu.go_down(main,room,area)
	RunManager.current = RunManager.rows[-1][0]
	RunManager.cleared = false
	room.enter()
	room.clear_warnings()
	room.delay = 0
	room.wave = 0
	room.spawn_wave()
	var foe := room.boss
	hero.health.maximum = 400
	hero.health.current = 400
	hero.position = foe.position+Vector2(0,190)
	main.view.snap()
	if main.station.visible:
		main.station.talk.skip()
	foe.dozing = false
	foe.health.maximum *= int(options.tough)
	foe.health.current = roundi(foe.health.maximum*0.225)
	foe.health.armor = 0
	set_physics_process(true)
	var from := frame
	while not RunManager.cleared and frame-from < 60*int(options.seconds):
		await get_tree().physics_frame
	print("Dauer: %.1f s, Schaden an Elias: %d, geschafft: %s" % [(frame-from)/60.0,lost,RunManager.cleared])
	await frames_later(75)
