extends Node

# Führt die Silberkette vor. Aufruf mit Szenenname dahinter: pull, big, pit, finds, links, ice, bond, sky, grapnel oder cards.
# Film: <godot> --path . --write-movie film.avi --fixed-fps 60 res://tools/capture_chain.tscn -- pull
# Nutzt ein Wegwerf-Profil, der echte Spielstand bleibt unberührt.
var runner := false
var room: OldTown
var hero: Hunter
var target := Vector2.INF

func wait(count: int) -> void:
	for i: int in count:
		await get_tree().physics_frame

func _physics_process(_dt: float) -> void:
	if runner and is_instance_valid(hero) and target != Vector2.INF:
		hero.facing = hero.position.direction_to(target)

func press(action: String, after: int) -> void:
	Input.action_press(action)
	await wait(3)
	Input.action_release(action)
	await wait(after)

func stage(at: Array[Vector2], kinds: Array[String], life := 0, elite := false) -> void:
	for foe: Revenant in room.enemies.duplicate():
		room.enemies.erase(foe)
		foe.queue_free()
	for i: int in at.size():
		var foe := room.spawn(kinds[i % kinds.size()],at[i],elite)
		if life > 0:
			foe.health.setup(life,foe.health.max_armor,elite)
		foe.facing = foe.position.direction_to(hero.position)
		foe.stagger(20)
	target = at[0]
	hero.ammo = hero.max_ammo
	await wait(35)

func combo() -> void:
	for i: int in 3:
		if not room.enemies.is_empty():
			target = room.enemies[0].position
		await press("attack",19 if i < 2 else 34)

# Freie Bahn von at aus, ganz auf festem Boden.
func lane(at: Vector2, length: float) -> bool:
	for i: int in 9:
		if not Footing.open(hero,at+Vector2(length*i/8.0,0)):
			return false
	return true

func open_spot(length: float) -> Vector2:
	var area: Rect2 = room.layout.area()
	var best := hero.position
	for i: int in 900:
		var at := area.position+Vector2(fmod(i*0.618034,1.0),i/900.0)*area.size
		if lane(at,length) and lane(at+Vector2(0,75),length) and (best == hero.position or at.distance_to(area.get_center()) < best.distance_to(area.get_center())):
			best = at
	return best

# Zwei Ufer eines Abgrunds mit freier Wurfbahn.
func shores() -> Array[Vector2]:
	var area: Rect2 = room.layout.area()
	for i: int in 3000:
		var at := area.position+Vector2(fmod(i*0.618034,1.0),i/3000.0)*area.size
		var there := at+Vector2(370,0)
		if AbyssPit.swallows_at(get_tree(),at+Vector2(185,0)) and AbyssPit.swallows_at(get_tree(),at+Vector2(150,0)) and Footing.open(hero,at) and Footing.open(hero,there) and Footing.clear(hero,at,there) > 369:
			return [at,there]
	return []

func fund(id: String, shelf := "blessings") -> void:
	room.build.equip(room.build.make_entry(load("res://data/%s/%s.tres" % [shelf,id])),true)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	seed(7)
	HitFeel.fixed = 1.0/60.0
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	var part := OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args() else "pull"
	await get_tree().process_frame
	RunManager.pending_seed = 18800217
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	room = get_tree().current_scene.get_node("Room")
	hero = room.hero
	if part == "pit":
		RunManager.current.layout = 1
		room.enter()
	hero.stats.crit = 0
	hero.health.setup(400)
	RunManager.current.bonus = ""
	room.skip()
	room.build.choices.clear()
	get_tree().paused = false
	for layer: Node in get_tree().current_scene.get_children():
		if layer is BuildMenu:
			layer.close()
		elif layer is Banner:
			layer.hide()
	# Der leere Raum gilt als geschafft. Für normale Treffer muss er wieder umkämpft sein.
	RunManager.cleared = false
	room.wave = 99
	room.delay = 0
	await wait(5)
	hero.position = open_spot(420)
	var at := hero.position
	if part == "pit":
		var banks := shores()
		print("Ufer ",banks)
		hero.position = banks[0]
		at = banks[1]
	get_tree().current_scene.view.snap()
	await wait(20)
	print("MARK ",Engine.get_process_frames())
	match part:
		"pull":
			await stage([at+Vector2(400,0)],["revenant"],200)
			await press("cast",26)
			await combo()
			await stage([at+Vector2(390,40)],["will_o_wisp"],200)
			await press("cast",26)
			await combo()
		"big":
			await stage([at+Vector2(410,0)],["lehmgolem"])
			await press("cast",24)
			await combo()
			hero.position = at
			await stage([at+Vector2(400,30)],["grave_guard"],0,true)
			await press("cast",24)
			await combo()
		"pit":
			await stage([at],["revenant"],200)
			await press("cast",80)
			await stage([at],["lehmgolem"])
			await press("cast",26)
			await combo()
		"finds":
			fund("spear_rune")
			await stage([at+Vector2(230,0),at+Vector2(320,14),at+Vector2(405,-6)],["revenant","revenant","nightmare"],160)
			await press("cast",60)
			await combo()
		"links":
			fund("live_links")
			fund("brood")
			await stage([at+Vector2(390,0),at+Vector2(330,140),at+Vector2(190,34)],["revenant","revenant","will_o_wisp"],260)
			await press("cast",50)
			await combo()
		"ice":
			fund("ice_links")
			fund("annealed")
			await stage([at+Vector2(390,0)],["revenant"],400)
			await press("cast",36)
			await combo()
		"bond":
			fund("gallows")
			fund("brood")
			fund("fate_bond")
			await stage([at+Vector2(360,0),at+Vector2(330,150)],["revenant","revenant"],400)
			await press("cast",40)
			room.enemies[1].position = at+Vector2(330,150)
			await combo()
		"sky":
			fund("slipstream")
			fund("live_links")
			fund("sky_ride")
			await stage([at+Vector2(400,0),at+Vector2(330,95)],["lehmgolem","revenant"],400)
			await press("cast",30)
			await combo()
		"grapnel":
			fund("grapnel","relics")
			await stage([at+Vector2(400,0)],["lehmgolem"],600)
			await press("cast",36)
			await combo()
		"cards":
			var decks := [["live_links","brood","gallows"],["ice_links","annealed","slipstream"],["fate_bond","sky_ride","ember_wedge"],["chain_hook","grapnel","pulley"],["shackle","broken_link","mirror"]]
			for i: int in decks.size():
				room.build.choices.clear()
				for id: String in decks[i]:
					for shelf: String in ["blessings","relics"]:
						if ResourceLoader.exists("res://data/%s/%s.tres" % [shelf,id]):
							room.build.choices.append(room.build.make_entry(load("res://data/%s/%s.tres" % [shelf,id])))
				room.build.offer_ready.emit()
				for k: int in 50:
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("user://karten_%d.png" % (i+1))
				for layer: Node in get_tree().current_scene.get_children():
					if layer is BuildMenu:
						layer.close()
				get_tree().paused = false
	await wait(25)
	print("MARK end ",Engine.get_process_frames())
	get_tree().quit()
