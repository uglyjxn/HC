extends Node

# Funktionstest für die 14 Segen, und 4 Duos vom 21.12.2026.
# Prüft nur, ob jeder Effekt greift. Die Werte sind kein Balancing.
var items: Dictionary[String,BuildItem] = {}
var main: Node
var build: BuildManager
var room: OldTown
var hero: Hunter
var fx: EffectExecutor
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

# Leerer Build, ein festes Ziel rechts neben Elias.
func fresh(ids: Array[String], life := 1000) -> void:
	build.active.clear()
	build.queue.clear()
	build.choices.clear()
	build.rebuild()
	fx.reset_room()
	for unit: Revenant in room.enemies.duplicate():
		room.enemies.erase(unit)
		unit.cancel_preview()
		unit.queue_free()
	# Alte Ziele und Hiebe erst verschwinden lassen, sonst verschieben sie das neue Ziel.
	await frames(12)
	hero.position = Vector2(600,360)
	hero.facing = Vector2.RIGHT
	hero.push = Vector2.ZERO
	hero.status.stacks.clear()
	hero.stats.power = 1.0
	hero.stats.crit = 0.0
	hero.health.setup(100)
	hero.health.immune = 0
	hero.dash.charges = hero.dash.maximum
	hero.dash.remaining = 0
	build.charge = 0
	RunManager.gold = 0
	RunManager.cleared = false
	room.clear_warnings()
	room.delay = 0
	foe = target(Vector2(60,0),life)
	for id: String in ids:
		check(build.equip(build.make_entry(items[id]),true),id)
	await frames(2)

func target(offset: Vector2, life := 1000, id := "revenant") -> Revenant:
	var unit := room.spawn(id,hero.position+offset)
	unit.health.setup(life)
	unit.stagger(60)
	return unit

func hit(unit: Revenant, amount: int, kind := "attack", step := 0) -> int:
	var before := unit.health.current
	build.strike(unit,amount,Vector2.ZERO,kind,step)
	return before-unit.health.current

func _ready() -> void:
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	hero = room.hero
	fx = build.executor
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
	await blessings()
	await duos()
	check(done.size() == 18,"alle 18 Funde geprüft, sind "+str(done.size()))
	if failed:
		get_tree().quit(1)
		return
	print("PASS: ",done.size()," neue Funde: ",", ".join(done))
	get_tree().quit()

func blessings() -> void:
	await fresh(["one_eye"])
	check(hit(foe,100) == 160 and hit(foe,100) == 100,"Einauge")
	done.append("Einauge")

	await fresh(["spear_rune"])
	var line: Array[Revenant] = [foe,target(Vector2(130,0)),target(Vector2(200,0)),target(Vector2(270,0))]
	await frames(2)
	hero.throw_chain()
	await frames(50)
	for i: int in 3:
		check(line[i].health.current == 975,"Speerrune trifft %d: %d" % [i,line[i].health.current])
	check(line[3].health.current == 1000,"Speerrune endet im dritten")
	check(line[2].position.distance_to(hero.position) < 170,"Speerrune zieht alle")
	done.append("Speerrune")

	await fresh(["ball_lightning"])
	foe.position = hero.position+Vector2(200,0)
	fx.special()
	check(fx.orbs.size() == 1,"Kugelblitz entsteht")
	await frames(175)
	check(foe.health.current < 1000 and foe.health.current >= 950,"Kugelblitz folgt und trifft")
	await frames(15)
	check(fx.orbs.is_empty(),"Kugelblitz endet")
	done.append("Kugelblitz")

	await fresh(["storm_front"])
	build.hits = 0
	for i: int in 7:
		check(hit(foe,10) == 10,"Gewitterfront vor dem achten")
	check(hit(foe,10) == 45 and hit(foe,10) == 10,"Gewitterfront")
	done.append("Gewitterfront")

	await fresh(["sisters","fang"])
	fx.fire("ultimate",hero)
	check(fx.sisters.size() == 2,"Dreigestalt ruft zwei")
	hero.attack.strike(hero,0)
	await frames(6)
	# 21 vom Säbel, dazu zweimal 35 Prozent. Nur Elias vergiftet.
	check(foe.health.current == 1000-21-7-7,"Dreigestalt Schaden "+str(foe.health.current))
	check(foe.status.count(&"poison") == 1,"Dreigestalt ohne weitere Segen")
	hero.attack.weapon = preload("res://data/weapons/silver_spear.tres")
	foe.status.stacks.clear()
	foe.health.setup(1000)
	foe.position = fx.sisters[0].position+Vector2(60,0)
	hero.attack.strike(hero,3)
	await frames(8)
	check(foe.health.current == 1000-16,"Dreigestalt wirft Lanzen "+str(foe.health.current))
	await frames(52)
	hero.attack.weapon = preload("res://data/weapons/hunter_sabre.tres")
	await frames(320)
	check(fx.sisters.is_empty(),"Dreigestalt endet")
	done.append("Dreigestalt")

	await fresh(["lament"])
	var others: Array[Revenant] = [target(Vector2(0,60)),target(Vector2(0,-60)),target(Vector2(-250,0))]
	fx.inflict(foe,"weak",2,4)
	foe.receive(9999,Vector2.ZERO)
	check(others[0].status.count(&"weak") == 2 and others[1].status.count(&"weak") == 2 and others[2].status.count(&"weak") == 0,"Klagelied")
	done.append("Klagelied")

	await fresh(["spinning_room"])
	hero.dash.direction = Vector2.RIGHT
	foe.position = hero.position+Vector2(70,120)
	fx.fire("dash",hero)
	await frames(5)
	check(foe.status.count(&"frost") == 0,"Spinnstube nur am Faden")
	foe.position = hero.position+Vector2(70,0)
	await frames(3)
	check(foe.status.count(&"frost") == 3,"Spinnstube")
	await frames(190)
	check(fx.threads.is_empty(),"Spinnstube endet")
	done.append("Spinnstube")

	await fresh(["rigor"])
	foe.state = Revenant.State.CHASE
	fx.inflict(foe,"frost",4,3)
	check(foe.state == Revenant.State.CHASE,"Starre erst bei fünf")
	fx.inflict(foe,"frost",1,3)
	check(foe.state == Revenant.State.STUNNED and foe.timer == 1.0 and foe.status.count(&"frost") == 0,"Starre")
	hit(foe,1)
	check(foe.timer == 1.0,"Starre bleibt bei Treffern")
	var count := target(Vector2(0,90),1000,"ancient_vampire")
	fx.inflict(count,"frost",5,3)
	check(count.health.current == 960 and count.state != Revenant.State.STUNNED,"Starre am Boss")
	done.append("Starre")

	await fresh(["between_years"])
	foe.timer = 60
	fx.fire("ultimate",hero)
	await frames(60)
	check(absf(foe.timer-59.5) < 0.05 and fx.pace() == 0.5,"Zwischen den Jahren "+str(foe.timer))
	await frames(250)
	check(fx.pace() == 1.0,"Zwischen den Jahren endet")
	done.append("Zwischen den Jahren")

	await fresh(["shedding"])
	hero.receive(60,Vector2.ZERO)
	check(foe.status.count(&"poison") == 0,"Häutung zu früh")
	hero.health.immune = 0
	hero.receive(15,Vector2.ZERO)
	check(hero.health.current == 25 and foe.status.count(&"poison") == 5 and hero.health.immune >= 1.0,"Häutung")
	foe.status.stacks.clear()
	hero.health.immune = 0
	hero.receive(5,Vector2.ZERO)
	check(foe.status.count(&"poison") == 0,"Häutung nur einmal")
	done.append("Häutung")

	await fresh(["shepherd"])
	check("dead" in room.enemy_models(),"Hirte lädt Bilder vor")
	foe.position = hero.position+Vector2(180,0)
	fx.fire("ultimate",hero)
	await frames(200)
	check(foe.health.current <= 1000-44,"Hirte der Toten beißt "+str(foe.health.current))
	await frames(290)
	var left := 0
	for child: Node in room.get_node("Entities").get_children():
		if child is Ghoul:
			left += 1
	check(left == 0 and hero.health.current == 100,"Hirte endet")
	done.append("Hirte der Toten")

	await fresh(["third_flame"])
	hit(foe,1,"attack",0)
	hit(foe,1,"attack",1)
	check(foe.status.count(&"burn") == 0,"Dritte Flamme zu früh")
	hero.attack.strike(hero,2)
	await frames(4)
	check(foe.status.count(&"burn") == 3,"Dritte Flamme")
	done.append("Dritte Flamme")

	await fresh(["candle_rite"])
	var near := target(Vector2(60,60))
	hero.throw_chain()
	await frames(20)
	check(foe.status.count(&"burn") >= 1 and near.status.count(&"burn") >= 1,"Kerzenweihe")
	done.append("Kerzenweihe")

	await fresh(["spark_strike"])
	Input.action_press("dash")
	await frames(3)
	Input.action_release("dash")
	check(foe.status.count(&"burn") == 0,"Funkenschlag erst am Ende")
	await frames(15)
	check(foe.status.count(&"burn") == 2,"Funkenschlag")
	done.append("Funkenschlag")

func duos() -> void:
	await fresh(["storm_hand","adder","soul_escort"])
	hero.status.stack(&"rage",2,0.2,5)
	fx.inflict(foe,"poison",1,1)
	await frames(30)
	check(hero.status.count(&"rage") == 2,"Seelengeleit hält")
	await frames(60)
	check(hero.status.count(&"rage") == 0,"Seelengeleit endet mit dem Gift")
	done.append("Seelengeleit")

	await fresh(["gust","hearth","forge_storm"])
	var wall := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2(20,300)
	shape.shape = box
	wall.add_child(shape)
	wall.position = hero.position+Vector2(130,0)
	room.layout.add_child(wall)
	await frames(2)
	foe.receive(1,Vector2(700,0))
	await frames(20)
	check(foe.status.count(&"burn") == 3,"Schmiedesturm")
	done.append("Schmiedesturm")

	wall.queue_free()

	await fresh(["storm_front","beak","battle_storm"])
	var other := target(Vector2(60,60))
	foe.receive(9999,Vector2.ZERO)
	check(other.health.current == 1000,"Schlachtgewitter braucht Schwäche")
	foe = target(Vector2(60,0))
	fx.inflict(foe,"weak",1,4)
	foe.receive(9999,Vector2.ZERO)
	check(other.health.current == 962,"Schlachtgewitter "+str(other.health.current))
	done.append("Schlachtgewitter")

	await fresh(["beak","ice","dead_silence"])
	fx.inflict(foe,"weak",1,9)
	fx.inflict(foe,"frost",1,9)
	foe.state = Revenant.State.TELEGRAPH
	foe.timer = 1.4
	await frames(60)
	check(absf(foe.timer-(1.4-1.0/1.4)) < 0.05,"Totenstille "+str(foe.timer))
	done.append("Totenstille")
