extends Node

var items: Dictionary[String,BuildItem] = {}
var build: BuildManager
var room: OldTown

func give(id: String) -> void:
	var ok := build.equip(build.make_entry(items[id]),true)
	assert(ok,id)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	var hero := room.hero
	var patrons: Dictionary = {}
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
		assert(not item.effects.is_empty() and not build.make_entry(item).info().contains("{"))
		if item.slot not in ["Duo","Augment","Trophäe"]:
			patrons[item.patron] = patrons.get(item.patron,0)+1
	assert(items.size() == 226)
	assert(patrons == {"Wodan":20,"Perun":21,"Morrígan":21,"Veles":20,"Perchta":20,"Brigid":19})
	for duo: String in ["sleet","hunt","alchemy","thaw","feud","rough_nights","pyre","storm_night","moor_frost","soul_toll","elmo_fire","soul_escort","forge_storm","battle_storm","dead_silence","thunder_ride","twin_ravens","sky_forge","skittles","fate_bond","sky_ride"]:
		assert(not build.eligible(items[duo]))
	for i: int in 60:
		build.offer("Segen")
		assert(build.choices.size() == 3)
		var unique := {}
		for entry: BuildManager.Entry in build.choices:
			assert(entry.item.slot not in ["Duo","Augment"])
			# Ohne Quelle kein Segen, der einen Status nur verändert.
			assert(entry.item not in [items.carrion,items.lament,items.wild_hunt,items.rigor,items.roots,items.oak])
			unique[entry.item] = true
		assert(unique.size() == 3)
		assert(build.choices.filter(func(e: BuildManager.Entry) -> bool: return build.about_status(e.item)).size() <= BuildManager.MAX_STATUS_CARDS)
	for pair: Array in [["carrion","beak"],["lament","doom_call"],["wild_hunt","horn"],["rigor","winter"],["roots","adder"],["oak","sky"]]:
		assert(not build.useful(items[pair[0]]))
		build.active.append(build.make_entry(items[pair[1]]))
		assert(build.useful(items[pair[0]]))
		build.active.clear()
	# Häutung und Klagelied allein sind keine verlässliche Quelle.
	build.active.append(build.make_entry(items.shedding))
	build.active.append(build.make_entry(items.lament))
	assert(not build.useful(items.roots) and not build.useful(items.carrion))
	build.active.clear()
	drafts()
	give("fang")
	assert(not build.eligible(items.alchemy))
	give("embers")
	build.offer("Segen")
	assert(build.choices[0].item == items.alchemy)
	give("alchemy")
	give("ice")
	give("thaw")
	# Duos brauchen passende Segen, der Patron allein reicht nicht.
	give("sky")
	assert(not build.eligible(items.sleet))
	give("wind_ride")
	give("carrion")
	assert(not build.eligible(items.hunt))
	give("doom_call")
	give("hunt")
	give("sky")
	var old := build.owned(items.fang)
	var replacement := build.make_entry(items.thunder,2)
	assert(not build.equip(replacement))
	main.builds.choose(replacement)
	assert(main.builds.pending and build.owned(items.fang) == old)
	main.builds.confirm()
	assert(build.owned(items.thunder) and not build.owned(items.fang))
	give("sleet")
	give("thunder")
	assert(build.owned(items.thunder).level == 2 and build.owned(items.thunder).tier == 2)
	# Eine bessere Karte hebt die Seltenheit mit, der alte Wert steht daneben.
	var better := build.make_entry(items.thunder,3)
	assert(better.tier == 3 and better.info(build.owned(items.thunder)).contains("→"))
	rarity()
	give("sun")
	give("roots")
	give("wild_hunt")
	await frames(55)
	var foe := room.foe
	assert(foe.health.maximum == foe.data.life)
	foe.health.setup(1000)
	foe.stagger(8)
	var fx := build.executor
	fx.inflict(foe,"poison",1,4)
	assert(foe.status.count(&"poison") == 1)
	fx.inflict(foe,"burn",1,4)
	assert(foe.health.current == 932)
	fx.inflict(foe,"frost",1,4)
	assert(foe.health.current == 864)
	fx.fire("dash",hero)
	assert(hero.status.count(&"rage") == 2)
	fx.inflict(foe,"weak",1,4)
	build.strike(foe,100,Vector2.ZERO,"attack")
	assert(foe.health.current == 610)
	hero.health.current = 80
	build.charge = 100
	Input.action_press("ultimate")
	await frames(3)
	Input.action_release("ultimate")
	assert(build.charge < 100 and hero.health.current == 95)
	await frames(33)
	assert(foe.health.current < 610)
	give("embers")
	foe.position = hero.position + Vector2(60,0)
	fx.special()
	await frames(3)
	assert(foe.status.count(&"burn") >= 2)
	main.builds.overview()
	assert(get_tree().paused)
	main.builds.close()
	assert(not get_tree().paused)
	# Der Rückgabewert fehlt, wenn ein Assert die Funktion abbricht.
	assert(await new_content(foe) == true)
	print("PASS: 121 blessings, 19 duo gates, potency, secondary power, rarity, replacement, levels, stacks, reactions, ultimate, fields, overview")
	get_tree().quit()

# Was hinter den Türen zur Wahl steht: ein Gott, zwei Karten für aktive Plätze, bessere Karten beim Tausch, bei „Stufe“ nur Eigenes.
func drafts() -> void:
	var in_slot := func(e: BuildManager.Entry) -> bool: return e.item.slot in BuildManager.SLOT_NAMES
	for god: String in UiStyle.Seal.NAMES:
		for i: int in 40:
			build.offer("Segen:"+god)
			assert(build.choices.size() == 3 and build.choices.all(func(e: BuildManager.Entry) -> bool: return e.item.patron == god))
			assert(build.choices.filter(in_slot).size() >= 2)
			assert(build.choices.any(func(e: BuildManager.Entry) -> bool: return e.item.slot in ["Attack","Special"]))
		build.offer("Selten:"+god)
		assert(build.choices.all(func(e: BuildManager.Entry) -> bool: return e.tier >= 1))
	# Ohne eigene Segen führt „Stufe“ zu einer normalen Wahl.
	build.offer("Stufe")
	assert(build.choices.size() == 3 and build.asked[0] == "Segen")
	give("fang")
	build.owned(items.fang).tier = 1
	build.offer("Stufe")
	assert(build.choices.size() == 1 and build.choices[0].item == items.fang and build.choices[0].level == 2)
	var traded := 0
	for i: int in 60:
		build.offer("Segen:Perun")
		for entry: BuildManager.Entry in build.choices:
			if entry.item.slot == "Attack":
				traded += 1
				assert(entry.tier >= 2)
	assert(traded > 0)
	build.choices.clear()
	build.active.clear()
	build.rebuild()
	build.note_finds()

# Tiefer in der Nacht fällt Besseres, Duos haben keine Seltenheit, Legendäre schenken etwas.
func rarity() -> void:
	var share: Array[float] = []
	for area: int in 3:
		assert(BuildManager.ODDS[area].reduce(func(a: int, b: int) -> int: return a+b) == 100)
		RunManager.current.area = area
		var good := 0
		for i: int in 1500:
			good += int(build.roll_tier() >= 2)
		share.append(good/1500.0)
	RunManager.current.area = 0
	assert(share[0] < share[1] and share[1] < share[2])
	assert(build.make_entry(items.alchemy,3).tier == 0 and is_equal_approx(build.make_entry(items.pyre).factor(),BuildManager.DUO_SCALE))
	for god: String in BuildManager.GIFTS:
		var item: BuildItem = items.values().filter(func(each: BuildItem) -> bool: return each.patron == god and each.slot == "Passiv")[0]
		var held := build.active.duplicate()
		build.active.clear()
		build.rebuild()
		var before := build.stat(BuildManager.GIFTS[god][0])
		var entry := build.make_entry(item,3)
		assert(entry.gift() != "" and build.make_entry(item,2).gift() == "")
		build.active.append(entry)
		build.rebuild()
		assert(build.stat(BuildManager.GIFTS[god][0]) >= before+BuildManager.GIFTS[god][1])
		build.active.assign(held)
		build.rebuild()

# Leerer Build und ein einzelnes, gesundes Ziel.
func fresh(foe: Revenant, ids: Array[String]) -> void:
	build.active.clear()
	build.rebuild()
	build.executor.reset_room()
	room.hero.status.stacks.clear()
	room.hero.stats.power = 1.0
	room.hero.health.current = room.hero.health.maximum
	foe.status.stacks.clear()
	foe.health.setup(1000)
	for id: String in ids:
		give(id)

func new_content(foe: Revenant) -> bool:
	var hero := room.hero
	var fx := build.executor
	for unit: Revenant in room.enemies.duplicate():
		if unit != foe:
			room.enemies.erase(unit)
			unit.queue_free()
	# Seltenheit verstärkt den Status, die Dauer bleibt. Schadensboni gelten auch für Ticks und Blitze.
	fresh(foe,[])
	var epic := build.make_entry(items.fang,2)
	assert(build.equip(epic) and is_equal_approx(build.potency(&"poison"),1.9) and epic.info().contains("8 Schaden/s"))
	build.strike(foe,0,Vector2.ZERO,"attack")
	assert(foe.status.stacks[&"poison"].values() == [4.0])
	foe.status.tick = 0
	foe.status._physics_process(0)
	assert(foe.health.current == 996)
	hero.stats.power = 2.0
	foe.status.tick = 0
	foe.status._physics_process(0)
	assert(foe.health.current == 988)
	fx.lightning(foe,20)
	assert(foe.health.current == 948)
	fx.pulse(foe.position,50,20)
	assert(foe.health.current == 908)
	# Rückstoß, Rüstungsbruch und Hinrichtung.
	fresh(foe,["gust","oak","death_bird"])
	build.strike(foe,1,Vector2(100,0),"special")
	assert(is_equal_approx(foe.push.x,160) and build.stat("slam") == 20)
	foe.health.setup(1000,100,true)
	fx.lightning(foe,20)
	assert(foe.health.armor == 60 and foe.health.current == 1000)
	foe.health.setup(1000,30,true)
	fx.lightning(foe,20)
	assert(foe.health.armor == 0 and foe.health.current == 995)
	foe.health.setup(100,0,true)
	build.strike(foe,90,Vector2.ZERO,"attack")
	assert(foe.health.current == 10)
	foe.health.setup(1000)
	var other := room.spawn("revenant",foe.position+Vector2(60,0))
	other.health.setup(100)
	build.strike(other,80,Vector2.ZERO,"attack")
	assert(other.health.current == 20)
	build.strike(other,6,Vector2.ZERO,"attack")
	assert(other.health.current == 0 and foe.health.current == 1000)
	# Flächen- und Statussegen.
	fresh(foe,["thunderbolt","doom_call","beak"])
	build.strike(foe,0,Vector2.ZERO,"cast")
	assert(foe.health.current == 958)
	build.strike(foe,0,Vector2.ZERO,"special")
	assert(foe.status.count(&"weak") == 2 and is_equal_approx(foe.weakness(),0.7))
	build.strike(foe,0,Vector2.ZERO,"attack")
	assert(foe.status.count(&"weak") == 3)
	fresh(foe,["marsh_light","adder"])
	other = room.spawn("revenant",foe.position+Vector2(60,0))
	other.health.setup(1000)
	build.strike(foe,0,Vector2.ZERO,"cast")
	assert(foe.status.count(&"poison") == 2 and other.status.count(&"poison") == 2)
	build.strike(foe,0,Vector2.ZERO,"special")
	assert(foe.status.count(&"poison") == 5)
	fresh(foe,["horn"])
	build.strike(foe,0,Vector2.ZERO,"cast")
	assert(hero.status.count(&"rage") == 2)
	# Kettenblitz mit Ewiger Fehde, Elmsfeuer und Sturmnacht.
	fresh(foe,["thunder","adder","feud","hearth","elmo_fire","wind_ride","storm_night"])
	other.status.stacks.clear()
	other.health.setup(1000)
	fx.inflict(foe,"poison",1,4)
	build.strike(foe,0,Vector2.ZERO,"attack")
	assert(other.health.current == 982 and other.status.count(&"poison") == 2 and other.status.count(&"burn") == 1)
	build.strike(foe,0,Vector2.ZERO,"attack")
	assert(other.health.current == 950)
	hero.status.stack(&"rage",2,4,5)
	fx.lightning(foe,20)
	assert(foe.health.current == 954)
	# Moorfrost: 4 Stapel Gift machen 14 statt 8 Schaden.
	fresh(foe,["adder","ice","moor_frost"])
	fx.inflict(foe,"poison",4,4)
	fx.inflict(foe,"frost",1,4)
	foe.status.tick = 0
	foe.status._physics_process(0)
	assert(foe.health.current == 986)
	# Todeseffekte: Scheiterhaufen, Raunachtzug und Seelenzoll.
	fresh(foe,["beak","embers","pyre","wind_ride","ice","rough_nights","miasma"])
	assert(not build.eligible(items.storm_night))
	give("soul_toll")
	give("wind_ride")
	hero.status.stack(&"rage",1,4,5)
	for kind: String in ["burn","weak","poison"]:
		fx.inflict(other,kind,1,4)
	other.health.setup(1)
	build.charge = 0
	other.receive(1,Vector2.ZERO)
	assert(foe.health.current == 937 and foe.status.count(&"frost") == 2)
	assert(build.charge >= 20 and build.charge < 27)
	# Verzögerter Blitz am Startpunkt des Dashs.
	fresh(foe,["sheet_lightning"])
	foe.position = hero.position+Vector2(50,0)
	foe.stagger(2)
	fx.fire("dash",hero)
	await frames(10)
	assert(foe.health.current == 1000)
	await frames(20)
	assert(foe.health.current == 960)
	# Drei Durchritte des Geisterheers, außerhalb der Grundwelle.
	fresh(foe,["ghost_host"])
	hero.position = Vector2(300,360)
	foe.position = Vector2(760,360)
	foe.stagger(2)
	build.charge = 100
	build.call_power()
	await frames(3)
	assert(foe.health.current == 955 and foe.push.x > 0)
	await frames(55)
	assert(foe.health.current == 865)
	return true
