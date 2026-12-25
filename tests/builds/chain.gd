extends Node

# Funktionstest für die Segen, Duos und Relikte, die die Silberkette verändern.
# Prüft nur, ob jeder Effekt greift. Die Werte sind kein Balancing.
const HOME := Vector2(600,460)
var items: Dictionary[String,BuildItem] = {}
var build: BuildManager
var room: OldTown
var hero: Hunter
var foe: Revenant
var done: Array[String] = []
var failed := 0

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
		print("FEHLER: ",label)

func target(offset: Vector2, life := 1000, id := "revenant", elite := false) -> Revenant:
	var unit := room.spawn(id,hero.position+offset,elite)
	unit.health.setup(life,unit.health.max_armor,elite)
	unit.stagger(60)
	unit.facing = unit.position.direction_to(hero.position)
	return unit

func fresh(ids: Array[String], offset := Vector2(300,0)) -> void:
	build.active.clear()
	build.queue.clear()
	build.choices.clear()
	build.rebuild()
	build.executor.reset_room()
	for unit: Revenant in room.enemies.duplicate():
		room.enemies.erase(unit)
		unit.cancel_preview()
		unit.queue_free()
	for child: Node in hero.get_parent().get_children():
		if child is SilverChain or child is EnemyProjectile:
			child.queue_free()
	await frames(5)
	hero.position = HOME
	hero.facing = Vector2.RIGHT
	hero.push = Vector2.ZERO
	hero.reeling = 0
	hero.status.stacks.clear()
	hero.stats.power = 1.0
	hero.stats.crit = 0.0
	hero.health.setup(100)
	RunManager.cleared = false
	room.clear_warnings()
	room.delay = 0
	foe = target(offset)
	for id: String in ids:
		check(build.equip(build.make_entry(items[id]),true),id)
	hero.ammo = hero.max_ammo
	hero.chain_wait = 0
	await frames(2)

func lost(unit: Revenant) -> int:
	return unit.health.maximum-unit.health.current

func gap(unit: Revenant) -> float:
	return unit.position.distance_to(hero.position)

func cast(wait := 45) -> void:
	hero.throw_chain()
	await frames(wait)

func hit(unit: Revenant, amount: int) -> int:
	var before := unit.health.current
	build.strike(unit,amount,Vector2.ZERO,"attack",0)
	return before-unit.health.current

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	hero = room.hero
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
	await blessings()
	await duos()
	await relics()
	check(done.size() == 13,"alle 13 Funde geprüft, sind "+str(done.size()))
	if failed > 0:
		print("FAIL: ",failed)
		get_tree().quit(1)
		return
	print("PASS: ",done.size()," Funde für die Silberkette: ",", ".join(done))
	get_tree().quit()

func blessings() -> void:
	await fresh(["slipstream"])
	var calm := hero.attack.tempo(hero)
	await cast(30)
	check(is_equal_approx(hero.attack.tempo(hero),calm+0.4),"Sogwind")
	await frames(160)
	check(is_equal_approx(hero.attack.tempo(hero),calm),"Sogwind endet")
	done.append("Sogwind")

	await fresh(["live_links"])
	var beside := target(Vector2(150,40))
	await cast()
	check(lost(foe) == 25+roundi(22*1.15) and lost(beside) == 22,"Geladene Glieder "+str([lost(foe),lost(beside)]))
	done.append("Geladene Glieder")

	await fresh(["gallows"])
	foe.health.current = 280
	await cast(20)
	check(is_instance_valid(foe) and foe.health.current == 255,"Galgenstrick verschont")
	await fresh(["gallows"])
	foe.health.current = 270
	await cast(25)
	check(not is_instance_valid(foe) or foe.health.current <= 0,"Galgenstrick")
	done.append("Galgenstrick")

	await fresh(["ice_links"])
	await cast(50)
	check(foe.state == Revenant.State.STUNNED and foe.modulate != Color.WHITE,"Eiskette")
	done.append("Eiskette")

	await fresh(["brood"])
	var second := target(Vector2(300,150))
	var third := target(Vector2(300,-150))
	await cast()
	check(gap(foe) < 130 and int(gap(second) < 150)+int(gap(third) < 150) == 1,"Natternbrut "+str([gap(foe),gap(second),gap(third)]))
	done.append("Natternbrut")

	await fresh(["annealed"])
	await cast(40)
	check(hit(foe,100) == roundi(170*1.15),"Ausgeglüht")
	await frames(15)
	check(hit(foe,100) == 115,"Ausgeglüht nur einmal")
	done.append("Ausgeglüht")

func duos() -> void:
	check(not build.eligible(items["fate_bond"]) and not build.eligible(items["sky_ride"]),"Duos brauchen beide Götter")
	await fresh(["gallows","brood","fate_bond"])
	var mate := target(Vector2(300,120))
	await cast()
	var before := lost(mate)
	check(hit(foe,100) == 115 and lost(mate)-before == 46,"Schicksalsband "+str(lost(mate)-before))
	done.append("Schicksalsband")

	await fresh(["slipstream","live_links","sky_ride"],Vector2(0,200))
	var golem := target(Vector2(-240,0),1000,"lehmgolem")
	golem.health.setup(1000)
	hero.facing = Vector2.LEFT
	await cast()
	check(lost(golem) == 25+roundi(22*1.15)+roundi(60*1.15),"Himmelfahrt "+str(lost(golem)))
	done.append("Himmelfahrt")

func relics() -> void:
	await fresh(["chain_hook"],Vector2(-240,0))
	var chain := SilverChain.new()
	hero.get_parent().add_child(chain)
	chain.launch(hero)
	check(is_equal_approx(chain.left,700) and hero.health.maximum == 90,"Flößerhaken")
	chain.queue_free()
	done.append("Flößerhaken")

	await fresh(["grapnel"],Vector2(0,200))
	var golem := target(Vector2(-240,0),1000,"lehmgolem")
	hero.facing = Vector2.LEFT
	await cast()
	check(hero.position.distance_to(HOME) < 3 and gap(golem) < 130 and is_equal_approx(hero.chain_refill(),4.0),"Enterdraggen "+str(gap(golem)))
	await fresh(["grapnel"],Vector2(0,200))
	var knight := target(Vector2(-240,0),1000,"grave_guard",true)
	hero.facing = Vector2.LEFT
	await cast()
	check(hero.position.distance_to(HOME) > 80,"Elite in Rüstung stemmt sich dagegen")
	knight.health.armor = 0
	await fresh(["grapnel"],Vector2(0,200))
	knight = target(Vector2(-240,0),1000,"grave_guard",true)
	knight.health.armor = 0
	hero.facing = Vector2.LEFT
	await cast()
	check(hero.position.distance_to(HOME) < 3 and gap(knight) < 130,"Elite ohne Rüstung "+str(gap(knight)))
	done.append("Enterdraggen")

	await fresh(["pulley"])
	check(hero.max_ammo == 1,"Flaschenzug nur ein Wurf")
	await cast(80)
	check(hero.ammo == 0,"Flaschenzug lädt")
	await frames(15)
	check(hero.ammo == 1,"Flaschenzug")
	done.append("Flaschenzug")

	await fresh(["shackle"])
	foe.state = Revenant.State.IDLE
	foe.timer = 9
	await cast(20+90)
	check(foe.state == Revenant.State.STUNNED,"Handschelle")
	done.append("Rostige Handschelle")

	await fresh(["broken_link"])
	await cast(40)
	check(hero.ammo == 1,"Glied verbraucht")
	hit(foe,2000)
	await frames(2)
	check(hero.ammo == 2,"Gesprungenes Glied")
	done.append("Gesprungenes Glied")
