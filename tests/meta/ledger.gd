extends Node

# Auftragsbuch: Ereignisse, Preise, Aufträge, Brunnen, Kutsche und der Umzug alter Spielstände.

func write(file: String, text: String) -> void:
	var out := FileAccess.open(file,FileAccess.WRITE)
	out.store_string(text)
	out.close()

func offered() -> Array:
	return Ledger.PIECES.keys().filter(Ledger.offered)

func retire() -> void:
	# Ein Stand aus der Zeit davor wird aufgehoben, auch neben einer älteren Sicherung. Danach beginnt alles bei null.
	var base := SaveManager.path.get_basename()
	var old := '{"version":1,"memories":77,"runs":9,"wins":2,"best":3,"weapon":"spear","talents":{"blood":2},"bells":[]}'
	write(SaveManager.path,old)
	write(SaveManager.path+".bak",old)
	write(SaveManager.night_path(),'{"version":3,"runs":9}')
	write(base+"_alt.json","früher")
	GameState.load_profile()
	assert(GameState.memories == 0 and GameState.runs == 0 and GameState.weapon == "sabre" and GameState.ranks.is_empty() and GameState.pieces.is_empty())
	assert(not SaveManager.blocked and SaveManager.warning.contains("Sicherung") and not SaveManager.exists())
	assert(int(SaveManager.parse(base+"_vor_auftragsbuch.json").memories) == 77 and FileAccess.file_exists(base+"_vor_auftragsbuch_nacht.json"))
	assert(FileAccess.get_file_as_string(base+"_alt.json") == "früher" and SaveManager.load_night().is_empty())
	GameState.persist()
	GameState.load_profile()
	assert(SaveManager.warning.is_empty() and SaveManager.exists())
	for file: String in ["_alt.json","_vor_auftragsbuch.json","_vor_auftragsbuch_nacht.json"]:
		assert(DirAccess.remove_absolute(base+file) == OK)

func table() -> void:
	var total := 0
	for id: String in Ledger.PIECES:
		var piece := Ledger.PIECES[id]
		total += piece.cost
		assert(piece.title and piece.task and piece.use and (piece.has("latest") != piece.has("held")))
		for other: String in piece.get("after",[]):
			assert(Ledger.PIECES.has(other))
	assert(total == 420)
	for id: String in GameState.WEAPONS:
		assert(id == "sabre" or Ledger.PIECES.has(id))
	for id: String in GameState.FORMS:
		assert(Ledger.PIECES[id].held == GameState.form_data(id).family)
	# Jedes Wesen des Spiels steht genau einmal im Nachschlagewerk.
	var titles: Array[String] = []
	for file: String in ResourceLoader.list_directory("res://data/enemies/"):
		var foe := load("res://data/enemies/"+file) as EnemyData
		# Eliten mit Namen sind besondere Fassungen eines Wesens und zählen zu ihm.
		if foe.alias == "":
			titles.append(foe.title)
	var known: Array[String] = []
	for group: Array in OrderBook.FOES:
		known.append_array(Array(group,TYPE_STRING,"",null))
	titles.sort()
	known.sort()
	assert(titles == known)
	for title: String in known:
		assert(OrderBook.LORE.has(title) and ResourceLoader.exists("res://assets/unlock/wesen/%s.png" % EnemySprite.MODELS[title]))

func progress() -> void:
	# Aufträge zählen erst mit dem Bücherschrank.
	Ledger.work("echo")
	assert(offered().is_empty() and Ledger.progress("echo") == 0)
	GameState.settle(50,false)
	assert(GameState.pieces == ["clock","dummy"] and GameState.fresh == ["clock","dummy"])
	GameState.settle(0,false)
	assert(GameState.pieces == ["clock","dummy","book"] and offered().is_empty())
	var heard: Array[String] = []
	var ear := func(heading: String, name: String) -> void: heard.append(heading+": "+name)
	EventBus.notice.connect(ear)
	Ledger.note("reach_grim")
	assert(offered() == ["spear"] and heard == ["Neu im Auftragsbuch: Silberlanze und Waffenständer"])
	GameState.settle(0,false)
	GameState.settle(0,false)
	assert(offered() == ["spear","well"])
	assert(not GameState.can_ring("cold") and not GameState.carries("spear"))
	assert(Ledger.buy("spear") and GameState.memories == 30 and GameState.carries("spear"))
	# Je Rückkehr nur ein bezahltes Stück.
	assert(not Ledger.buy("well"))
	GameState.settle(0,false)
	assert(Ledger.buy("well") and GameState.memories == 10)
	Ledger.note("beat_grim")
	# Mit dem Säbel besiegt: Büchse und Säbelpaar stehen offen, das Geld reicht nicht.
	assert(offered() == ["gun","pair"])
	GameState.settle(0,false)
	assert(not Ledger.buy("gun"))
	for i: int in 7:
		Ledger.work("pit")
	assert(GameState.memories == 20 and Ledger.done("pit") and heard.back().begins_with("Auftrag erfüllt"))
	var gods: Array[BuildItem] = []
	for item: BuildItem in OrderBook.shelf():
		if item.slot != "Augment":
			gods.append(item)
	Ledger.carry(gods.slice(0,1))
	assert(Ledger.progress("gods") >= 1 and not Ledger.done("gods"))
	Ledger.carry(gods)
	assert(Ledger.done("gods") and GameState.memories == 40)
	Ledger.carry(gods)
	assert(GameState.memories == 40 and Ledger.knows("item:"+BuildManager.key(gods[5])))
	GameState.load_profile()
	assert(GameState.memories == 40 and Ledger.owns("well") and Ledger.done("gods") and GameState.bought == 5)
	# Ohne ein einziges Ereignis steht nach zwölf Nächten trotzdem alles außer den fremden Formen offen.
	GameState.start_over()
	for i: int in 12:
		GameState.settle(100,false)
		for id: String in offered():
			if Ledger.buy(id):
				break
	assert(["spear","well","gun","door","coach","bells","pair"].all(Ledger.owns))
	assert(not Ledger.offered("vane"))
	# Eine Kutsche ohne Sieg über Severin hat trotzdem ein Ziel.
	var coach := CoachMenu.new()
	add_child(coach)
	coach.open()
	assert(coach.keys() == ["1"] and coach.rows.size() == 1)
	coach.free()
	GameState.select_weapon("spear")
	for i: int in 3:
		GameState.settle(0,false)
	assert(Ledger.offered("vane"))
	EventBus.notice.disconnect(ear)

func night() -> void:
	# Die Münze: drei Karten von einem Gott, danach wieder alle.
	for god: String in UiStyle.Seal.NAMES:
		for saat: int in 25:
			GameState.patron = god
			RunManager.pending_seed = saat
			RunManager.begin()
			assert(RunManager.favor == god and GameState.patron == "")
			var build := BuildManager.new()
			var hero := preload("res://scenes/player/player.tscn").instantiate() as Hunter
			add_child(hero)
			hero.set_physics_process(false)
			add_child(build)
			build.hero = hero
			build.catalog = OrderBook.shelf()
			build.offer("Augment")
			assert(RunManager.favor == god)
			build.offer("Segen")
			assert(build.choices.size() == 3 and RunManager.favor == "")
			for entry: BuildManager.Entry in build.choices:
				assert(entry.item.patron == god)
			build.free()
			hero.free()
	# Die Münze ist mit Beginn der Nacht ausgegeben, auch wenn das Spiel danach neu startet.
	GameState.patron = "Wodan"
	GameState.persist()
	RunManager.begin()
	GameState.load_profile()
	assert(GameState.patron == "")
	# Die Kutsche: gleicher Weg bei gleicher Saat, keine Erinnerungen, das Echo bleibt liegen.
	GameState.echo = 3
	for goal: int in [1,2]:
		for saat: int in 40:
			RunManager.pending_seed = saat
			RunManager.pending_area = goal
			RunManager.begin()
			assert(RunManager.area() == goal and RunManager.current.depth == 0 and not RunManager.cleared and RunManager.pending_area == 0)
			assert(RunManager.aboard and RunManager.base_memories == 0 and GameState.echo == 3)
			assert(RunManager.haul.size() >= 5*goal and RunManager.haul.size() <= 13*goal and "Augment" in RunManager.haul)
			assert(RunManager.gold > 0 and not RunManager.current.exits.is_empty())
			var haul := RunManager.haul.duplicate()
			RunManager.pending_seed = saat
			RunManager.pending_area = goal
			RunManager.begin()
			assert(haul == RunManager.haul)

func ride() -> void:
	# Die Fahrt im Spiel: Auswahl vor dem ersten Kampf, und sie übersteht Beenden und Fortsetzen.
	RunManager.pending_seed = 4
	RunManager.pending_area = 1
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	await get_tree().process_frame
	var main := get_tree().current_scene
	var town := main.get_node("Room") as OldTown
	var trophies := RunManager.haul.filter(func(what: String) -> bool: return what in MapGenerator.CHAMPIONS.values()).size()
	var count := RunManager.haul.size()-trophies
	assert(town.build.active.reduce(func(sum: int, entry: BuildManager.Entry) -> int: return sum+entry.level,0) == trophies)
	var kept := town.build.active.size()
	assert(town.build.choices.size() == 3 and town.build.queue.size() == count-1 and main.builds.visible and town.steady())
	assert(town.build.equip(town.build.choices[0],true))
	await get_tree().process_frame
	await get_tree().process_frame
	assert(town.keep())
	get_tree().paused = false
	assert(RunManager.resume())
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	await get_tree().process_frame
	main = get_tree().current_scene
	town = main.get_node("Room")
	assert(RunManager.aboard and town.build.active.size() == kept+1 and town.build.queue.size() == count-2 and town.build.choices.size() == 3)
	while not town.build.choices.is_empty():
		assert(town.build.equip(town.build.choices[0],true))
	main.builds.hide()
	get_tree().paused = false
	town.delay = 0.01
	for i: int in 6:
		await get_tree().physics_frame
	assert(not RunManager.aboard and town.wave == 1 and not town.steady() and Ledger.reachable(1))
	assert(Ledger.knows("foe:"+town.enemies[0].data.title))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		var copy: Node = get_script().new()
		get_tree().root.add_child.call_deferred(copy)
		return
	SaveManager.path = "res://.godot/ledger_test_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	retire()
	table()
	progress()
	night()
	await ride()
	for file: String in [SaveManager.path,SaveManager.path+".bak",SaveManager.path.get_basename()+"_alt.json",SaveManager.night_path()]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(file)
	print("PASS: ledger retire pieces tasks patron coach resume")
	get_tree().quit()
