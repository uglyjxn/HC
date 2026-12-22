extends Node

# Augments: nur für die getragene Waffe und Form, höchstens zwei je Nacht, Amboss auf der Karte, Rüstkammer und Spielstand.
func offered(room: OldTown) -> Array:
	return room.build.choices.map(func(e: BuildManager.Entry) -> String: return e.item.slot)

func _ready() -> void:
	SaveManager.path = "res://.godot/augment_test_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 7
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room: OldTown = main.get_node("Room")
	var build := room.build
	var all := build.catalog.filter(func(item: BuildItem) -> bool: return item.slot == "Augment")
	assert(all.size() == 24)
	var gear: Array[String] = []
	gear.assign(GameState.WEAPONS.keys()+GameState.FORMS.keys())
	for id: String in gear:
		var data := GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
		room.hero.attack.weapon = data
		build.active.clear()
		build.rebuild()
		build.note_finds()
		var fitting := all.filter(func(item: BuildItem) -> bool: return build.eligible(item))
		assert(fitting.size() == 4 and fitting.all(func(item: BuildItem) -> bool: return item.weapon == data.family and item.form in ["",data.variant] and item.icon))
		for turn: int in 2:
			build.offer("Augment")
			assert(offered(room) == ["Augment","Augment","Augment"])
			for entry: BuildManager.Entry in build.choices:
				assert(entry.item in fitting and entry.tier == 0 and not build.owned(entry.item) and build.conflict(entry.item) == null)
				assert(entry.origin() == GameState.weapon_named(data.family).title and entry.label() != "")
			assert(build.equip(build.choices[0]) and RunManager.forged == turn+1 and not build.eligible(build.active[turn].item))
		# Nach zweien gibt es am Amboss einen Segen, und die Tür sagt das auch.
		build.offer("Augment")
		assert("Augment" not in offered(room) and "Relikt" not in offered(room))
		var door := MapGenerator.Stop.new()
		door.bonus = "Augment"
		assert(door.lure() == "Segen" and RunManager.finds.is_empty())
		# Andere Waffe: Die alten Augments passen nicht mehr.
		room.hero.attack.weapon = GameState.weapon_named("spear" if data.family != "spear" else "gun")
		assert(fitting.all(func(item: BuildItem) -> bool: return not build.eligible(item)))
	for kind: String in ["Segen","Relikt","Stufe","Siegel"]:
		for i: int in 20:
			build.offer(kind)
			assert("Augment" not in offered(room))
	# Begegnungen handeln nicht mit Augments.
	assert(Encounters.upgradable(build).is_empty() and Encounters.evidence(build,true).is_empty() and Encounters.evidence(build,false).is_empty())
	maps()
	await armoury()
	print("PASS: augments offers anvils armoury save")
	get_tree().quit()

func maps() -> void:
	var met := 0
	for saat: int in 60:
		RunManager.pending_seed = saat
		RunManager.begin()
		var plans: Array = [RunManager.rows]
		for area: int in [1,2]:
			var plan := MapGenerator.generate(area)
			RunManager.place_anvils(plan)
			plans.append(plan)
		for plan: Array in plans:
			var count := 0
			for row: Array in plan:
				for stop: MapGenerator.Stop in row:
					if stop.bonus == "Augment":
						assert(stop.kind == "fight" and stop.prize().contains("Augment") and DoorSign.BONUS.has(stop.lure()))
						count += 1
			met += int(count > 0)
	assert(met > 170)

func armoury() -> void:
	# Ein Spielstand ohne Formen lädt weiter.
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string('{"version":1,"memories":100,"runs":4,"wins":1,"best":0,"weapon":"gun","talents":{},"bells":[]}')
	file.close()
	GameState.load_profile()
	assert(GameState.form == "base" and GameState.forms.is_empty() and GameState.weapon_data().gun)
	var panel := UnlockMenu.new()
	add_child(panel)
	panel.open(1)
	assert(panel.chosen == "gun" and panel.rows.size() == 8)
	var keys := panel.keys()
	assert(keys == ["sabre","pair","spear","vane","gun","dragon","door","turnstile"])
	panel.pick("pair")
	assert(panel.usable() and panel.verb() == "Freischalten")
	panel.use()
	assert(GameState.memories == 40 and GameState.weapon == "sabre" and GameState.form == "pair" and panel.verb() == "Ausgerüstet" and not panel.usable())
	# Zu wenig Erinnerungen für die nächste.
	panel.pick("dragon")
	assert(not panel.usable())
	panel.use()
	GameState.buy_form("dragon")
	assert(GameState.memories == 40 and GameState.forms == ["pair"])
	for key: String in keys:
		panel.pick(key)
		assert(panel.stats(key).all(func(value: float) -> bool: return value > 0 and value <= 1))
		await get_tree().process_frame
	panel.pick("sabre")
	panel.use()
	assert(GameState.form == "base" and GameState.weapon_data().variant == "base")
	panel.pick("pair")
	assert(panel.verb() == "Ausrüsten")
	panel.use()
	GameState.load_profile()
	assert(GameState.memories == 40 and GameState.forms == ["pair"] and GameState.form == "pair" and GameState.weapon_data().variant == "pair")
	# Unbekanntes im Spielstand fällt weg.
	file = FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string('{"version":1,"memories":1,"runs":4,"wins":1,"best":0,"weapon":"gun","talents":{},"bells":[],"form":"pair","forms":["pair","blitz",3]}')
	file.close()
	GameState.load_profile()
	assert(GameState.forms == ["pair"] and GameState.form == "base" and GameState.weapon == "gun")
	assert(GameState.start_over() and GameState.forms.is_empty())
