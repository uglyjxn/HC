extends Node

# Martas Auslage: Zusammenstellung, jede Ware mit ihrer Wirkung, Unterseiten, Sichern und der Stand in der Zuflucht.
var main: Node
var room: OldTown
var hero: Hunter
var build: BuildManager
var station: StationMenu
var failed := 0

func check(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
		push_error("FEHLT: "+what)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func visit(kind: String, goods: Array[String] = []) -> void:
	station.hide()
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
	RunManager.cleared = false
	room.enter()
	if goods:
		room.goods = goods
	RunManager.gold = 2000
	station.open_market()

func buy(id: String) -> void:
	var before := RunManager.gold
	var price := Market.price(id)
	station.choose(id)
	check(RunManager.gold == before-price,"Preis "+id)

func give(id: String, tier := 0) -> BuildManager.Entry:
	var shelf := "blessings" if ResourceLoader.exists("res://data/blessings/%s.tres" % id) else "augments"
	var entry := build.make_entry(load("res://data/%s/%s.tres" % [shelf,id]),tier)
	check(build.equip(entry,true),"trägt "+id)
	return entry

func take() -> void:
	build.equip(build.choices[0],true)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	station = main.station
	room = main.get_node("Room")
	hero = room.hero
	build = room.build
	hero.health.invincible = true
	await frames(2)
	# Auslage: sechs verschiedene Waren, je Nacht andere, jede kommt vor, zweimal fragen gibt dasselbe.
	var seen := {}
	var real := RunManager.run_seed
	for i: int in 200:
		RunManager.run_seed = i
		for row: Array in RunManager.rows:
			for stop: MapGenerator.Stop in row:
				if stop.kind == "shop":
					var goods := Market.lay_out(stop,build)
					check(goods.size() == 6 and goods == Market.lay_out(stop,build) and goods[5] == Market.rarity(stop),"sechs feste Waren")
					for id: String in goods:
						check(goods.count(id) == 1,"nichts doppelt")
						seen[id] = true
	RunManager.run_seed = real
	check(seen.size() == Market.WARES.size(),"jede Ware kommt vor")
	for id: String in Market.WARES:
		check(ResourceLoader.exists("res://assets/wares/%s.png" % id),"Bild "+id)
	# Alles, was sofort zählt.
	visit("shop",["heart","candle","power","fuse","hook","heel"])
	var life := hero.health.maximum
	var spares := build.combos.spares()
	var chains := hero.chains()
	var dashes := hero.dash.maximum
	for id: String in ["heart","candle","power","fuse","hook","heel"]:
		buy(id)
		check(not station.actions.has(id),"nur einmal "+id)
	check(hero.health.maximum == life+25 and hero.health.lives == 1 and is_equal_approx(hero.stats.power,1.15),"Herz, Kerze, Schliff")
	check(build.combos.spares() == spares+1 and hero.chains() == chains+1 and hero.dash.maximum == dashes+1,"drei Ladungen")
	build.rebuild()
	check(hero.dash.maximum == dashes+1,"Absatz bleibt")
	# Goldzahn wächst mit dem Gold und verschwindet aus dem Topf.
	visit("shop",["tooth","dice","letter","crackers"])
	buy("tooth")
	RunManager.gold = 1000
	station.hide()
	main.sync_pause()
	await frames(2)
	check(is_equal_approx(hero.stats.greed,1.5) and not Market.offered("tooth",build),"Goldzahn")
	station.open_market()
	# Brief: Gott wählen, bezahlt wird erst danach.
	station.choose("letter")
	check(RunManager.gold == 1000 and station.page == "letter" and station.actions.has("god:Veles"),"Götterseite")
	station.choose("back")
	check(station.page == "" and RunManager.gold == 1000,"doch nicht")
	station.choose("letter")
	station.choose("god:Veles")
	check(RunManager.gold == 950 and RunManager.pen == "Veles","Brief bezahlt")
	buy("dice")
	for i: int in 3:
		build.offer("Segen")
		var shown := build.choices.map(func(e: BuildManager.Entry) -> BuildItem: return e.item)
		build.reroll()
		check(build.choices.size() == 3 and not build.choices.any(func(e: BuildManager.Entry) -> bool: return e.item in shown),"drei neue Karten")
		build.choices.clear()
		main.builds.close()
	check(not build.can_reroll(),"Becher leer")
	# Der Brief lenkt die Türen und zählt erst, wenn Elias den Segen dahinter holt.
	var stop := MapGenerator.Stop.new()
	var other := MapGenerator.Stop.new()
	stop.bonus = "Gold"
	other.bonus = "Segen"
	other.patron = "Perun"
	var here := RunManager.current
	RunManager.steer([stop,other] as Array[MapGenerator.Stop])
	check(other.patron == "Veles" and stop.bonus == "Gold","Tür von Veles")
	RunManager.current = other
	RunManager.cleared = false
	RunManager.claim(hero)
	RunManager.collect(hero)
	check(RunManager.count("letters") == 2,"Ein Brief beantwortet")
	RunManager.current = here
	RunManager.cleared = false
	RunManager.gold = 950
	RunManager.add("letters",-2)
	buy("crackers")
	station.choose("leave")
	check(RunManager.cleared and not station.visible,"Weiterziehen")
	# Segen vom angeschlagenen Gott, Siegel nur legendär.
	visit("shop",["blessing","seal","duo","mirror","polish"])
	check(not station.actions.has("duo") and not station.actions.has("mirror") and not station.actions.has("polish"),"ohne Funde gesperrt")
	buy("blessing")
	check(build.choices.all(func(e: BuildManager.Entry) -> bool: return e.item.patron == Market.patron(RunManager.current)),"Segen eines Gottes")
	take()
	check(station.visible and get_tree().paused,"Auslage bleibt offen")
	buy("seal")
	check(build.choices.all(func(e: BuildManager.Entry) -> bool: return e.tier == 3),"alle legendär")
	take()
	# Politur: steigende Preise, beliebig oft, der gewählte Fund steigt.
	build.active.clear()
	var fang := give("fang")
	var flurry := give("flurry")
	station.refresh()
	check(Market.price("polish") == 70,"erste Dose")
	for i: int in 3:
		var cost := Market.price("polish")
		var gold := RunManager.gold
		station.choose("polish")
		station.choose("find:%d" % build.active.find(fang))
		check(fang.tier == i+1 and RunManager.gold == gold-cost and cost == 70+30*i,"Politur %d" % (i+1))
	station.choose("polish")
	check(not station.actions.has("find:%d" % build.active.find(fang)),"Legendär ist blank")
	station.choose("back")
	# Spiegelscherbe verdoppelt genau ein Augment.
	var single := build.stat("forge_flurry")
	station.choose("mirror")
	station.choose("find:%d" % build.active.find(flurry))
	check(is_equal_approx(build.stat("forge_flurry"),single*2) and Market.doubles(build).is_empty(),"doppelt")
	# Duo aus getragenen Göttern.
	build.active.clear()
	give("gust")
	give("thunder")
	RunManager.gold = 2000
	station.refresh()
	check(station.actions.has("duo"),"Duo möglich")
	buy("duo")
	check(not build.choices.is_empty() and build.choices.all(func(e: BuildManager.Entry) -> bool: return e.item.slot == "Duo"),"nur Duos")
	check(not build.can_reroll(),"Duos würfelt man nicht")
	take()
	RunManager.favour = true
	check(Market.price("polish") == 80 and Market.price("tonic") == 13,"halbe Preise")
	RunManager.favour = false
	# Sichern: Beutel, Auslage und Götterpost überstehen den Weg über JSON.
	RunManager.pen = "Perun"
	RunManager.add("letters",2)
	var saved: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	var bag := RunManager.bag.duplicate()
	RunManager.clear_omens()
	check(RunManager.count("fuse") == 0,"neue Nacht ohne Beutel")
	check(NightSave.restore(saved) and RunManager.bag == bag and RunManager.pen == "Perun","Beutel gesichert")
	var goods := room.goods.duplicate()
	room.enter(saved)
	NightSave.dress(room,saved)
	check(room.goods == goods and "polish" in room.stock,"Auslage gesichert")
	RunManager.add("letters",-2)
	# Knallfrösche: Der zehnte Kill sprengt die Umstehenden, nach drei Kämpfen ist Schluss.
	RunManager.bag.erase("pops")
	station.hide()
	main.sync_pause()
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight":
				RunManager.current = node
	RunManager.cleared = false
	build.active.clear()
	build.rebuild()
	room.enter()
	room.delay = 99
	for i: int in 9:
		room.spawn("revenant",Vector2(600,600)).receive(9999,Vector2.ZERO)
	var last := room.spawn("revenant",Vector2(600,600))
	var near := room.spawn("revenant",Vector2(680,600))
	var far := room.spawn("revenant",Vector2(1100,600))
	var full := near.health.current
	last.receive(9999,Vector2.ZERO)
	check(near.health.current < full and far.health.current == far.health.maximum,"Knall beim zehnten")
	RunManager.claim(hero)
	check(RunManager.count("crackers") == 2,"ein Kampf weniger")
	# Zuflucht: kleiner Stand mit Politur und zwei Waren, die Kerze bleibt davon unberührt, danach ist er noch offen.
	visit("rest")
	var home := RunManager.current.area
	for area: int in 3:
		RunManager.current.area = area
		room.enter()
		check(room.stall != null,"Platz für den Stand in Gebiet %d" % area)
	RunManager.current.area = home
	visit("rest")
	check(room.goods.size() == 3 and room.goods[0] == "polish" and "polish" not in room.goods.slice(1),"kleiner Stand")
	station.choose("leave")
	check(not station.visible and not RunManager.cleared,"Stand beendet den Raum nicht")
	hero.health.current = 10
	station.open()
	check(station.list.visible and not station.board.visible,"Kerze")
	station.choose("rest")
	check(RunManager.cleared,"gerastet")
	hero.position = room.stall.position
	main.sync_pause()
	Input.action_press("interact")
	await frames(2)
	Input.action_release("interact")
	check(station.visible and station.market,"Stand nach der Rast")
	station.choose("leave")
	if failed == 0:
		print("PASS: market shelf, every ware, god letter, reroll, polish, mirror, duo, save, crackers and the rest stall")
	get_tree().quit(failed)
