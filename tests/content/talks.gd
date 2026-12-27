extends Node

# Jede Begegnung mit jeder Wahl: Gespräch, Wirkung und Nachwirkung in späteren Räumen.
var main: Node
var room: OldTown
var hero: Hunter
var station: StationMenu
var failed := false

# assert bricht im Headless-Lauf nur die Funktion ab, deshalb zählt der Test selbst.
func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		printerr("FEHLER: ",what)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func tap(action: String) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = true
	Input.parse_input_event(event)
	await get_tree().process_frame
	await get_tree().process_frame
	event = InputEventAction.new()
	event.action = action
	Input.parse_input_event(event)
	await get_tree().process_frame

func index(id: String) -> int:
	for i: int in Encounters.LIST.size():
		if Encounters.LIST[i].id == id:
			return i
	return -1

# Betritt eine Begegnung und springt zur Auswahl.
func meet(id: String) -> void:
	RunManager.clear_omens()
	room.build.choices.clear()
	room.build.queue.clear()
	main.builds.close()
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "event":
				node.event_id = index(id)
				RunManager.current = node
				node.visited = true
				RunManager.cleared = false
				room.enter()
				station.open()
				station.talk.skip()
				return

func pick(id: String) -> void:
	station.choose(id)
	station.talk.skip()

func enabled(id: String) -> bool:
	return station.talk.offered.any(func(o: Dictionary) -> bool: return o.id == id and o.enabled)

func item(slot: String, patron := "") -> BuildItem:
	for found: BuildItem in room.build.catalog:
		if found.slot == slot and (patron == "" or found.patron == patron) and room.build.eligible(found) and not room.build.owned(found):
			return found
	return null

func enter_fight(kind := "fight") -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind and node.depth >= 4 and not node.visited:
				node.visited = true
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return
	check(false,"kein Raum: "+kind)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	station = main.station
	room = main.get_node("Room")
	hero = room.hero
	hero.health.invincible = true
	var build := room.build
	await frames(2)
	# Texte: alle Sprecher bekannt, jede Wahl hat eine Antwort, Bilder vorhanden, Zeilen passen ins Feld.
	var font := UiStyle.font("text")
	for entry: Dictionary in Encounters.LIST:
		check(Encounters.portrait(entry.portrait) != null and load(entry.prop) != null,"Bild "+entry.id)
		var spoken: Array = entry.first.duplicate()
		for version: Array in entry.again:
			spoken.append_array(version)
		for key: String in entry.after:
			spoken.append_array(entry.after[key])
		for line: Array in spoken:
			check(line[0] == Encounters.HERO or entry.speakers.has(line[0]),"Sprecher "+entry.id)
			check(font.get_multiline_string_size(line[1],HORIZONTAL_ALIGNMENT_LEFT,1128,25).y <= 96,"zu lang: "+line[1])
		for option: Dictionary in Encounters.choices(entry,room):
			check(entry.after.has(option.id),"Antwort %s/%s" % [entry.id,option.id])
	# Beim zweiten Treffen kommt ein anderer Text, danach geht es reihum.
	GameState.met.clear()
	var well := Encounters.at(0)
	check(Encounters.greet(well) == well.first and Encounters.greet(well) == well.again[0],"Wiedersehen")
	for i: int in well.again.size()-1:
		Encounters.greet(well)
	check(Encounters.greet(well) == well.again[0],"Wiedersehen reihum")
	# Bedienung mit echten Eingaben: E blättert, S wählt die zweite Möglichkeit, E nimmt sie.
	meet("muenzerin")
	station.talk.play(station.talk.entry.first)
	check(station.visible and get_tree().paused,"Gespräch pausiert")
	for i: int in station.talk.entry.first.size()*2:
		await tap("interact")
	check(station.talk.mode == EncounterTalk.Mode.CHOICES and enabled("gift"),"Auswahl nach dem Text")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_S
	key.pressed = true
	Input.parse_input_event(key)
	await get_tree().process_frame
	await get_tree().process_frame
	RunManager.gold = 0
	await tap("interact")
	check(RunManager.gold == 15,"Wahl per Tastatur")
	await tap("ui_accept")
	await tap("ui_accept")
	check(RunManager.cleared and not station.visible and not get_tree().paused,"Raum offen")
	# Brunnen: nur mit genug Leben.
	meet("brunnen")
	hero.health.current = 20
	station.talk.ask(Encounters.choices(station.talk.entry,room))
	check(not enabled("blood"),"Brunnen gesperrt")
	pick("blood")
	check(hero.health.current == 20 and not RunManager.cleared,"Gesperrte Wahl bleibt wirkungslos")
	pick("leave")
	# Kutsche: überspringt genau eine Reihe.
	meet("kutsche")
	hero.health.current = 10
	pick("ride")
	var from := RunManager.current
	check(hero.health.current == 10+ceili(hero.health.maximum*0.3),"Kutsche heilt")
	check(room.doors.size() >= 1 and room.doors.size() <= 3 and room.doors.all(func(d: TownDoor) -> bool: return d.unlocked and d.target.depth == from.depth+2),"Kutsche Türen")
	check(not RunManager.advance(from.exits[0]),"Kutsche hält nicht nebenan")
	check(RunManager.advance(room.doors[0].target) and not RunManager.ride,"Kutsche fährt")
	check(from.exits.any(func(n: MapGenerator.Stop) -> bool: return n.visited and RunManager.current in n.exits),"Weg auf der Karte")
	for value: int in 60:
		RNG.reset(value)
		RunManager.rows = MapGenerator.generate()
		for row: Array in RunManager.rows:
			for node: MapGenerator.Stop in row:
				if node.kind == "event":
					RunManager.current = node
					RunManager.ride = true
					check(RunManager.routes().size() in [1,2,3],"Kutsche Ziele")
	RunManager.ride = false
	# Koffer: zwei normale Alben vor der ersten Welle, auch im Eliteraum.
	meet("kutsche")
	RunManager.gold = 0
	pick("trunk")
	check(RunManager.gold == 80 and RunManager.omens().size() == 1,"Koffer")
	enter_fight("elite")
	check(not RunManager.ambush and RunManager.current.roster[0] == PackedStringArray(["nightmare","nightmare"]),"Alben warten")
	room.clear_warnings()
	room.delay = 0
	room.spawn_wave()
	check(room.enemies.size() == 2 and room.enemies.all(func(e: Revenant) -> bool: return e.data.title == "Alb" and not e.data.elite),"Alben normal")
	room.wave = RunManager.current.waves.size()-1
	for enemy: Revenant in room.enemies.duplicate():
		enemy.receive(9999,Vector2.ZERO)
	room.clear_warnings()
	room.delay = 0
	room.spawn_wave()
	check(room.enemies[0].data.elite,"Elite danach")
	# Engel: drei Räume schwächer, dann wieder normal.
	hero.stats.power = 1.0
	hero.stats.crit = 0.0
	meet("engel")
	hero.health.current = 5
	pick("drink")
	check(hero.health.current == hero.health.maximum and hero.stats.roll(100) == 80,"Engel trinken")
	for i: int in 3:
		room.enter()
		check(hero.stats.roll(100) == 80 and RunManager.omens().size() == 1,"Engel Raum %d" % i)
	room.enter()
	check(hero.stats.roll(100) == 100 and RunManager.omens().is_empty(),"Engel vorbei")
	meet("engel")
	RunManager.gold = 100
	station.talk.ask(Encounters.choices(station.talk.entry,room))
	check(not enabled("coin"),"Engel ohne Segen")
	build.equip(build.make_entry(item("Attack","Perun")),true)
	station.talk.ask(Encounters.choices(station.talk.entry,room))
	pick("coin")
	check(RunManager.gold == 70 and build.active[0].tier == 1,"Engel Münze")
	# Briefe: Segen der letzten Nacht, Welle weniger, Erinnerungen.
	GameState.past.clear()
	meet("briefe")
	check(not enabled("trust"),"Brief ohne Vergangenheit")
	RunManager.base_memories = 0
	pick("forget")
	check(RunManager.base_memories == 30,"Brief Erinnerungen")
	var old := item("Dash")
	GameState.past[old.resource_path.get_file().get_basename()] = 2
	meet("briefe")
	pick("trust")
	check(build.choices.size() == 1 and build.choices[0].item == old and build.choices[0].tier == 2 and main.builds.visible,"Brief Segen")
	main.builds.choose(build.choices[0])
	check(build.owned(old) != null and not get_tree().paused,"Brief genommen")
	check(RunManager.finds.has(old.resource_path.get_file().get_basename()),"Fund gemerkt")
	meet("briefe")
	pick("path")
	var waves := 0
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if waves == 0 and node.kind == "fight" and node.depth >= 4 and not node.visited:
				waves = node.waves.size()
	enter_fight()
	check(waves > 1 and RunManager.current.waves.size() == waves-1 and RunManager.current.roster.size() == waves-1,"Brief Weg")
	# Gericht: anderer Gott, eine Seltenheit höher. Ein Augment wird zu Schaden.
	meet("gericht")
	check(not enabled("augment"),"Gericht ohne Augment")
	pick("blessing")
	check(station.talk.offered.size() == build.active.size(),"Beweisstücke")
	var given := build.active[int(station.talk.offered[0].id.get_slice(":",1))]
	pick(station.talk.offered[0].id)
	check(given not in build.active and build.choices.size() == 3,"Gericht Tausch")
	for entry: BuildManager.Entry in build.choices:
		check(entry.item.patron != given.item.patron and entry.tier == given.tier+1,"Gericht Ersatz")
	main.builds.choose(build.choices[0])
	if main.builds.pending:
		main.builds.confirm()
	build.equip(build.make_entry(item("Augment")))
	var relics := build.active.size()
	var power := hero.stats.power
	meet("gericht")
	pick("augment")
	pick(station.talk.offered[0].id)
	check(build.active.size() == relics-1 and is_equal_approx(hero.stats.power,power+0.25) and RunManager.cleared,"Gericht Augment")
	# Severin: Trinkspruch, Umstände, Duell gewonnen und verloren.
	meet("severin")
	var maximum := hero.health.maximum
	pick("toast")
	check(hero.health.maximum == maximum-25 and RunManager.toast,"Trinkspruch")
	var boss := room.spawn("ancient_vampire",Vector2(640,210))
	check(boss.health.armor == 0 and boss.health.current == boss.data.life,"Severin ohne Rüstung")
	boss.receive(1,Vector2.ZERO)
	room.enemies.clear()
	boss.free()
	for won: bool in [true,false]:
		meet("severin")
		check(room.enemies.is_empty() and not RunManager.toast,"Tafel leer")
		pick("attack")
		await frames(3)
		check(room.duel > 0 and room.enemies.size() == 1 and room.boss.health.current == 300 and not RunManager.cleared and not get_tree().paused,"Duell läuft")
		if won:
			room.boss.receive(9999,Vector2.ZERO)
			check(build.choices.size() == 3 and build.choices[0].item.slot == "Augment","Duell Augment")
			main.builds.choose(build.choices[0])
		else:
			room.duel = 0.01
			await frames(3)
			check(build.choices.is_empty(),"Duell verloren")
		check(RunManager.cleared and room.duel == 0 and room.enemies.is_empty() and room.doors.all(func(d: TownDoor) -> bool: return d.unlocked),"Duell vorbei")
		await frames(3)
	# Spielstand: Gedächtnis übersteht Laden, Unsinn fällt heraus.
	var kept := GameState.counts({"a":2.0,"b":"x","c":99},3)
	check(kept.size() == 2 and kept.a == 2 and kept.c == 3,"Spielstand")
	check(GameState.counts(null,3).is_empty(),"Alter Spielstand")
	if not failed:
		print("PASS: talks, choices, coach, trunk, angel, letters, court, Severin duel, memory")
	get_tree().quit(1 if failed else 0)
