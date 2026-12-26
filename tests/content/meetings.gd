extends Node

# Die neun neuen Begegnungen: wo sie auftauchen, jede Wahl, jede Aufgabe gewonnen und verloren, Folgen in späteren Räumen.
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

func index(id: String) -> int:
	for i: int in Encounters.LIST.size():
		if Encounters.LIST[i].id == id:
			return i
	return -1

# Betritt eine Begegnung und springt zur Auswahl.
func meet(id: String, keep := false) -> void:
	if not keep:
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

func ask() -> void:
	station.talk.ask(Encounters.choices(station.talk.entry,room))

func enabled(id: String) -> bool:
	return station.talk.offered.any(func(o: Dictionary) -> bool: return o.id == id and o.enabled)

func enter_kind(kind: String) -> MapGenerator.Stop:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind and not node.visited:
				node.visited = true
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return node
	check(false,"kein Raum: "+kind)
	return null

func fight() -> void:
	room.clear_warnings()
	room.delay = 0
	room.spawn_wave()

func take() -> void:
	main.builds.choose(room.build.choices[0])
	if main.builds.pending:
		main.builds.confirm()

# Wartet, bis die Aufgabe vorbei ist, höchstens so viele Sekunden.
func until_over(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		if RunManager.cleared:
			return
		await get_tree().physics_frame

func open_doors(what: String) -> void:
	check(RunManager.cleared and room.enemies.is_empty() and room.doors.all(func(d: TownDoor) -> bool: return d.unlocked),what+": Türen offen")

func equip(count: int) -> void:
	room.build.active.clear()
	for item: BuildItem in room.build.catalog:
		if room.build.active.size() < count and BuildManager.shelf(item) == "Segen" and item.slot in ["Attack","Dash","Cast"] and room.build.eligible(item) and not room.build.conflict(item):
			room.build.equip(room.build.make_entry(item,0),true)
	check(room.build.active.size() == count,"Segen ausgerüstet")

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Verteilung: jede Begegnung kommt vor, und nur dort, wo sie hingehört.
	var seen := {}
	for value: int in 120:
		RNG.reset(value)
		for area: int in MapGenerator.AREAS.size():
			for row: Array in MapGenerator.generate(area):
				for node: MapGenerator.Stop in row:
					if node.kind == "event":
						var entry := Encounters.at(node.event_id)
						seen[entry.id] = seen.get(entry.id,0)+1
						check(Encounters.fits(entry,node),"falscher Ort: "+entry.id)
	for entry: Dictionary in Encounters.LIST:
		check(seen.has(entry.id),"kommt nie vor: "+entry.id)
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
	# Heinzelmann: Ohne Segen nichts zu leihen. Einer fehlt zwei Räume und kommt eine Seltenheit höher zurück.
	meet("heinzelmann")
	build.active.clear()
	ask()
	check(not enabled("lend") and not enabled("pair"),"Werkstatt ohne Segen")
	equip(3)
	RunManager.gold = 40
	ask()
	pick("pair")
	check(RunManager.gold == 0 and station.talk.offered.size() == 3,"Werkstatt fragt nach dem ersten")
	var first := build.active[int(station.talk.offered[0].id.get_slice(":",1))].item
	pick(station.talk.offered[0].id)
	check(station.talk.offered.size() == 2,"Werkstatt fragt nach dem zweiten")
	pick(station.talk.offered[0].id)
	check(RunManager.cleared and build.active.size() == 1 and RunManager.workshop.size() == 2 and RunManager.omens().size() == 2,"zwei Segen verliehen")
	# Sichern und Laden behält die Werkstatt.
	var copy: Variant = JSON.parse_string(JSON.stringify(RunManager.workshop))
	check(copy is Array and copy[0].item == first.resource_path,"Werkstatt speicherbar")
	RunManager.workshop = copy
	room.enter()
	room.enter()
	check(build.active.size() == 1 and RunManager.workshop.size() == 2,"zwei Räume ohne Segen")
	room.enter()
	check(build.active.size() == 3 and RunManager.workshop.is_empty() and build.owned(first).tier == 1,"Segen zurück")
	# Ist der Platz inzwischen belegt, wählt Elias.
	meet("heinzelmann")
	pick("lend")
	pick(station.talk.offered[0].id)
	var slot: String = (load(RunManager.workshop[0].item) as BuildItem).slot
	for item: BuildItem in build.catalog:
		if item.slot == slot and item.resource_path != RunManager.workshop[0].item and build.eligible(item) and build.conflict(item) == null:
			build.equip(build.make_entry(item),true)
			break
	for i: int in 3:
		room.enter()
	await frames(2)
	check(build.choices.size() == 2 and main.builds.visible,"Werkstatt fragt bei belegtem Platz")
	take()
	check(RunManager.workshop.is_empty() and build.choices.is_empty(),"Werkstatt fertig")
	# Hund: Knochen kostet Gold, halbes Leben. Schwanz: doppelter Lohn.
	meet("hund")
	RunManager.gold = 10
	ask()
	check(not enabled("bone"),"Knochen zu teuer")
	RunManager.gold = 20
	ask()
	pick("bone")
	var stop := enter_kind("mini")
	fight()
	check(RunManager.gold == 0 and room.boss.health.current == ceili(room.boss.data.life*0.5),"satter Grimm")
	room.enemies.clear()
	stop.visited = false
	meet("hund")
	pick("tail")
	stop = enter_kind("mini")
	fight()
	check(room.boss.data.patterns == room.boss.data.second and room.boss.health.current == room.boss.health.maximum,"wütender Grimm")
	for wave: int in 6:
		for enemy: Revenant in room.enemies.duplicate():
			enemy.receive(99999,Vector2.ZERO)
			if is_instance_valid(enemy) and enemy in room.enemies:
				enemy.receive(99999,Vector2.ZERO)
		await frames(3)
		if RunManager.cleared:
			break
		fight()
	var offers := 0
	while not build.choices.is_empty() and offers < 6:
		offers += 1
		take()
	check(RunManager.cleared and offers == 2 and RunManager.hound == "","doppelter Lohn: %d" % offers)
	# Irrlichter: alle gefangen, dann keines.
	for won: bool in [true,false]:
		meet("irrlichter")
		RunManager.gold = 0
		pick("chase")
		check(room.trial is WispTrial and room.enemies.size() == 6 and not get_tree().paused and not RunManager.cleared,"Irrlichter fliegen")
		hero.position = room.layout.get_node("HeroStart").position if room.layout.has_node("HeroStart") else hero.position
		await frames(20)
		if won:
			for unit: Revenant in room.enemies.duplicate():
				unit.receive(999,Vector2.ZERO)
			check(RunManager.gold == 6*WispTrial.GOLD and build.choices.size() == 3,"alle Irrlichter")
			take()
		else:
			await until_over(WispTrial.TIME+1)
			check(RunManager.gold == 0 and build.choices.is_empty(),"kein Irrlicht")
		open_doors("Irrlichter")
	# Vorhang: der letzte Tod bestimmt die Elite, Bosse vertritt der Kleindarsteller.
	for part: Array in [["will_o_wisp","laternenfrau"],["laternenfrau","laternenfrau"],["aufhocker","aufhocker"],["ancient_vampire","kuester"],["doppel","kuester"],["","kuester"]]:
		GameState.nemesis = part[0]
		check(not TheatreTrial.villain().is_empty() and TheatreTrial.actor() == part[1],"Besetzung "+part[0])
	# Erst die Trophäe, wer sie schon trägt oder gegen eine Elite ohne Trophäe spielt, bekommt ein Augment.
	for part: Array in [["will_o_wisp",true],["will_o_wisp",false],["aufhocker",false]]:
		GameState.nemesis = part[0]
		var talk := Encounters.greet(Encounters.at(index("vorhang")))
		check(talk.all(func(line: Array) -> bool: return "{" not in line[1]),"Name im Text")
		meet("vorhang")
		var trophies := build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == "Trophäe").size()
		pick("join")
		check(room.enemies.size() == 1 and room.enemies[0].data.elite and room.enemies[0].id == TheatreTrial.actor(),"Bühne")
		room.enemies[0].receive(99999,Vector2.ZERO)
		check(build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == "Trophäe").size() == trophies+int(part[1]),"Trophäe der Bühne")
		check(build.choices.is_empty() == part[1],"Lohn der Bühne")
		if not build.choices.is_empty():
			take()
		open_doors("Vorhang")
	RunManager.gold = 0
	meet("vorhang")
	pick("boo")
	check(RunManager.gold == 20 and RunManager.cleared,"Buh")
	GameState.nemesis = ""
	# Marta: Ohne Hilfe fällt der Stand, mit Hilfe halbiert sie die Preise.
	meet("marta")
	pick("hold")
	check(room.trial.stays(),"Marta bleibt")
	hero.position = room.doors[0].position
	await until_over(StandTrial.TIME+1)
	check(room.trial.life == 0 and not RunManager.favour,"Stand verloren: %d" % room.trial.life)
	open_doors("Marta")
	await frames(60)
	check(not RunManager.favour,"Kein Rabatt nach der Niederlage")
	meet("marta")
	pick("hold")
	for i: int in roundi((StandTrial.TIME+1)*4):
		if RunManager.cleared:
			break
		for unit: Revenant in room.enemies.duplicate():
			if unit.position.distance_to(room.trial.position) < 260:
				unit.receive(9999,Vector2.ZERO)
		await frames(15)
	check(RunManager.favour and room.trial.life == StandTrial.LIFE and RunManager.price(45) == 23,"Halbe Preise")
	open_doors("Marta")
	# Ein Treffer lenkt den Angreifer auf Elias.
	meet("marta")
	pick("hold")
	await frames(40)
	var biter := room.enemies[0]
	check(biter.quarry != null and biter.aim() == room.trial.global_position,"Ziel ist der Stand")
	biter.receive(1,Vector2.ZERO)
	check(biter.quarry == null and biter.aim() == hero.global_position,"Ziel ist Elias")
	room.trial.complete("","","")
	# Kegel: Jeder Wurf rollt, prallt nicht aus dem Raum und wird gezählt.
	RunManager.gold = 0
	meet("kegler")
	pick("play")
	var lane: SkittleTrial = room.trial
	check(lane.pins.size() == 9 and lane.pins.all(func(p: SkittleTrial.Pin) -> bool: return room.free_way(lane.start,p.position)),"neun Kegel, freie Bahn")
	for i: int in SkittleTrial.THROWS:
		if RunManager.cleared:
			break
		hero.facing = lane.start.direction_to(lane.pins[4].position).rotated(0.03*i)
		lane.ball.receive(10,Vector2.ZERO)
		check(lane.rolling and lane.thrown == i+1,"Wurf %d" % i)
		for j: int in 600:
			await get_tree().physics_frame
			if not lane.rolling and lane.rest <= 0:
				break
	print("Kegel nach geraden Würfen: ",lane.down()," in ",lane.thrown)
	check(RunManager.cleared and lane.down() >= 4 and RunManager.gold == lane.down()*SkittleTrial.GOLD,"Kegel gezählt")
	if not build.choices.is_empty():
		take()
	open_doors("Kegel")
	meet("kegler")
	pick("play")
	lane = room.trial
	for pin: SkittleTrial.Pin in lane.pins:
		pin.topple(Vector2.RIGHT)
	lane.ball.receive(10,Vector2.ZERO)
	await until_over(12)
	check(not build.choices.is_empty() and build.choices[0].item.slot == "Augment","Alle neune")
	take()
	# Spiegel: Angriffe aus der letzten Nacht, Lohn sind alte Segen. Oder er kämpft mit.
	GameState.past.clear()
	check(MirrorTrial.patterns(build).size() == 2,"Spiegelbild ohne Vergangenheit")
	for item: BuildItem in build.catalog:
		if item.patron == "Perun" and not build.owned(item) and build.eligible(item) and build.useful(item) and BuildManager.shelf(item) == "Segen":
			GameState.past[BuildManager.key(item)] = 1
	check("blasts" in MirrorTrial.patterns(build),"Spiegelbild mit Perun")
	meet("spiegel")
	pick("duel")
	await frames(120)
	check(room.enemies.size() == 1 and room.enemies[0].id == "doppel" and not RunManager.cleared,"Duell im Spiegel")
	room.enemies[0].receive(99999,Vector2.ZERO)
	check(not build.choices.is_empty() and build.choices.all(func(e: BuildManager.Entry) -> bool: return GameState.past.has(BuildManager.key(e.item))),"Segen aus dem Spiegel")
	take()
	open_doors("Spiegel")
	meet("spiegel")
	pick("hand")
	check(RunManager.twin and RunManager.omens().size() == 1,"Verabredung")
	enter_kind("fight")
	fight()
	var ally := room.get_node("Entities").get_children().filter(func(n: Node) -> bool: return n is MirrorAlly)
	check(ally.size() == 1,"Verbündeter da")
	for enemy: Revenant in room.enemies:
		enemy.dozing = false
	var total := func() -> int: return room.enemies.reduce(func(sum: int, e: Revenant) -> int: return sum+e.health.current+e.health.armor,0)
	var before: int = total.call()
	hero.position = room.doors[0].position
	var hurt := false
	for i: int in 900:
		await get_tree().physics_frame
		hurt = hurt or total.call() < before
	check(hurt,"Verbündeter trifft")
	for wave: int in 8:
		for enemy: Revenant in room.enemies.duplicate():
			enemy.receive(99999,Vector2.ZERO)
		await frames(3)
		if RunManager.cleared:
			break
		fight()
	await frames(3)
	check(RunManager.cleared and not RunManager.twin and not is_instance_valid(ally[0]),"Verbündeter geht")
	build.choices.clear()
	build.queue.clear()
	main.builds.close()
	# Fährmann: Der nächste Kampfraum gibt, was bezahlt ist, und die Schilder zeigen es.
	for choice: Array in [["boon","Segen"],["forge","Augment"],["step","Stufe"]]:
		meet("faehrmann")
		RunManager.gold = 39
		ask()
		check(not enabled(choice[0]),"Fähre zu teuer")
		RunManager.gold = 40
		ask()
		pick(choice[0])
		check(RunManager.gold == 0 and RunManager.ferry == choice[1],"Fähre bezahlt")
		check(room.doors.all(func(d: TownDoor) -> bool: return d.target.kind not in ["fight","elite","curse"] or d.target.bonus not in ["Segen","Augment","Stufe"] or d.target.bonus == choice[1]),"Fähre Türen")
	# Tasse: Die behaltene Seele zählt mit.
	meet("tasse")
	pick("free")
	check(RunManager.soul == "free","Seele frei")
	meet("tasse")
	pick("keep")
	var power := hero.stats.power
	enter_kind("fight")
	fight()
	var count := room.enemies.size()
	for enemy: Revenant in room.enemies.duplicate():
		enemy.receive(99999,Vector2.ZERO)
	check(RunManager.souls == count and is_equal_approx(hero.stats.power,power+0.01*count),"Seele zählt")
	if not failed:
		print("PASS: nine meetings, placement, workshop, hound, wisps, theatre, stand, skittles, mirror, ferry, cup")
	get_tree().quit(1 if failed else 0)
