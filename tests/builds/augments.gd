extends Node

# Augments: nur für die getragene Waffe und Form, achtzehn je Form, passende Partner, Amboss auf der Karte, Rüstkammer und Spielstand.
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
	assert(all.size() == 80)
	var gear: Array[String] = []
	gear.assign(GameState.WEAPONS.keys()+GameState.FORMS.keys())
	for id: String in gear:
		var data := GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
		room.hero.attack.weapon = data
		build.active.clear()
		build.rebuild()
		build.note_finds()
		var fitting := all.filter(func(item: BuildItem) -> bool: return item.fits(data))
		assert(fitting.size() == 18 and fitting.filter(func(item: BuildItem) -> bool: return item.rebuild).size() >= 9 and fitting.all(func(item: BuildItem) -> bool: return item.weapon == data.family and item.form in ["",data.variant] and item.icon and item.part and not item.partners.is_empty()))
		for turn: int in RunManager.FORGE_LIMIT:
			build.offer("Augment")
			assert(offered(room) == ["Augment","Augment","Augment"])
			for entry: BuildManager.Entry in build.choices:
				assert(entry.item in fitting and not build.owned(entry.item) and build.conflict(entry.item) == null)
				assert(build.catalog.filter(func(other: BuildItem) -> bool: return BuildManager.key(other) in entry.item.partners).size() == entry.item.partners.size())
				assert(entry.origin() == GameState.weapon_named(data.family).title and entry.label() != "")
			# Gibt es noch einen passenden Partner, liegt er mit aus.
			if fitting.any(func(item: BuildItem) -> bool: return build.eligible(item) and not build.partners(item).is_empty()):
				assert(build.choices.any(func(entry: BuildManager.Entry) -> bool: return not build.partners(entry.item).is_empty()))
			# Mindestens eine Karte baut die Waffe um, solange es noch eine gibt.
			if fitting.any(func(item: BuildItem) -> bool: return item.rebuild and build.eligible(item)):
				assert(build.choices.any(func(entry: BuildManager.Entry) -> bool: return entry.item.rebuild))
			assert(build.equip(build.choices[0]) and RunManager.forged == turn+1 and not build.eligible(build.active[turn].item))
		# Sind keine drei mehr übrig, gibt es am Amboss einen Segen, und die Tür sagt das auch.
		build.offer("Augment")
		assert("Augment" not in offered(room))
		var door := MapGenerator.Stop.new()
		door.bonus = "Augment"
		assert(door.lure() == "Segen" and RunManager.finds.is_empty())
		# Andere Waffe: Die alten Augments passen nicht mehr.
		room.hero.attack.weapon = GameState.weapon_named("spear" if data.family != "spear" else "gun")
		assert(fitting.all(func(item: BuildItem) -> bool: return not build.eligible(item)))
	for kind: String in ["Segen","Stufe"]:
		for i: int in 20:
			build.offer(kind)
			assert("Augment" not in offered(room))
	# Begegnungen verbessern keine Augments, nur das Gericht nimmt sie als Pfand.
	assert(Encounters.upgradable(build).is_empty() and Encounters.evidence(build,false).is_empty() and Encounters.evidence(build,true).size() == 3)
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
			plans.append(plan)
		for plan: Array in plans:
			var count := 0
			for row: Array in plan:
				for stop: MapGenerator.Stop in row:
					if stop.bonus == "Augment":
						assert(stop.kind in ["fight","elite","curse","mini","boss"] and stop.prize().contains("Augment") and DoorSign.LOOT.has(stop.lure()))
						count += int(stop.kind == "fight" and stop.area == 0 and stop.depth in range(1,MapGenerator.EARLY+1))
			met += int(count > 0)
	# Früh in der Altstadt steht in jeder Nacht ein Amboss.
	assert(met >= 60)

# Schreibt und lädt einen Spielstand mit diesen Stücken.
func stand(pieces: String, held: String) -> void:
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string('{"version":2,"memories":100,"runs":4,"wins":1,"best":0,"talents":{},"bells":[],"pieces":%s,%s}' % [pieces,held])
	file.close()
	GameState.load_profile()

func armoury() -> void:
	# Am Ständer hängt nur, was das Auftragsbuch gebracht hat.
	stand('["clock","book","spear","gun"]','"weapon":"gun"')
	assert(GameState.form == "base" and GameState.weapon_data().gun)
	var panel := UnlockMenu.new()
	add_child(panel)
	panel.open(1)
	assert(panel.chosen == "gun" and panel.keys() == ["sabre","spear","gun"])
	GameState.select_form("pair")
	GameState.select_weapon("door")
	assert(GameState.weapon == "gun" and GameState.form == "base")
	Ledger.open_all()
	panel.open(1)
	var keys := panel.keys()
	assert(keys == ["sabre","pair","spear","vane","gun","dragon","door","turnstile"] and panel.rows.size() == 8)
	panel.pick("pair")
	assert(panel.usable() and panel.verb() == "Ausrüsten")
	panel.use()
	assert(GameState.memories == 100 and GameState.weapon == "sabre" and GameState.form == "pair" and panel.verb() == "Ausgerüstet" and not panel.usable())
	for key: String in keys:
		panel.pick(key)
		assert(panel.stats(key).all(func(value: float) -> bool: return value > 0 and value <= 1))
		await get_tree().process_frame
	panel.pick("sabre")
	panel.use()
	assert(GameState.form == "base" and GameState.weapon_data().variant == "base")
	panel.pick("pair")
	panel.use()
	GameState.load_profile()
	assert(GameState.form == "pair" and GameState.weapon_data().variant == "pair")
	# Unbekanntes im Spielstand fällt weg, eine Form ohne ihre Waffe auch.
	stand('["pair","blitz",3,"gun"]','"weapon":"gun","form":"pair"')
	assert(GameState.pieces == ["pair","gun"] and GameState.form == "base" and GameState.weapon == "gun")
	stand('[]','"weapon":"gun"')
	assert(GameState.weapon == "sabre")
	assert(GameState.start_over() and GameState.pieces.is_empty())
