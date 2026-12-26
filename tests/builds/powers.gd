extends Node

# Funktionstest für die Segen, Duos und Relikte vom 22.12.2026, die das Spielgefühl ändern.
# Prüft nur, ob jeder Effekt greift. Die Werte sind kein Balancing.
var items: Dictionary[String,BuildItem] = {}
var main: Node
var build: BuildManager
var room: OldTown
var hero: Hunter
var fx: EffectExecutor
var powers: WildPowers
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

func clear_foes() -> void:
	for unit: Revenant in room.enemies.duplicate():
		room.enemies.erase(unit)
		unit.cancel_preview()
		unit.queue_free()

func fresh(ids: Array[String], offset := Vector2(60,0)) -> void:
	build.active.clear()
	build.queue.clear()
	build.choices.clear()
	build.rebuild()
	fx.reset_room()
	powers.crows.clear()
	powers.gallop = 0
	clear_foes()
	for child: Node in hero.get_parent().get_children():
		if child is SilverChain or child is EnemyProjectile:
			child.queue_free()
	for action: String in ["dash","cast","move_right"]:
		Input.action_release(action)
	await frames(14)
	hero.position = Vector2(600,460)
	hero.facing = Vector2.RIGHT
	hero.push = Vector2.ZERO
	hero.status.stacks.clear()
	hero.stats.power = 1.0
	hero.stats.crit = 0.0
	hero.health.setup(100)
	hero.health.immune = 0
	hero.dash.charges = hero.dash.maximum
	hero.dash.remaining = 0
	hero.dash.window = 0
	hero.ammo = 2
	hero.reeling = 0
	build.charge = 0
	RunManager.gold = 0
	RunManager.cleared = false
	room.clear_warnings()
	room.delay = 0
	foe = target(offset)
	for id: String in ids:
		check(build.equip(build.make_entry(items[id]),true),id)
	await frames(2)

func target(offset: Vector2, life := 1000, id := "revenant") -> Revenant:
	var unit := room.spawn(id,hero.position+offset)
	unit.health.setup(life)
	unit.stagger(60)
	unit.facing = unit.position.direction_to(hero.position)
	return unit

func hit(unit: Revenant, amount: int, kind := "attack", step := 0) -> int:
	var before := unit.health.current
	build.strike(unit,amount,Vector2.ZERO,kind,step)
	return before-unit.health.current

func lost(unit: Revenant) -> int:
	return 1000-unit.health.current

func dash() -> void:
	hero.facing = Vector2.RIGHT
	Input.action_press("dash")
	await frames(2)
	Input.action_release("dash")

func cast() -> void:
	Input.action_press("cast")
	await frames(1)
	Input.action_release("cast")
	await frames(1)

func _ready() -> void:
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	hero = room.hero
	fx = build.executor
	powers = build.powers
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
	await speed()
	await impact()
	await tricks()
	await duos()
	await relics()
	check(done.size() == 27,"alle 27 Funde geprüft, sind "+str(done.size()))
	if failed:
		get_tree().quit(1)
		return
	print("PASS: ",done.size()," Funde fürs Spielgefühl: ",", ".join(done))
	get_tree().quit()

func speed() -> void:
	await fresh(["eight_hooves"],Vector2(60,-200))
	# Freie Strecke quer über den Platz.
	hero.position = Vector2(450,320)
	var start := hero.position.x
	Input.action_press("move_right")
	await frames(15)
	var slow := hero.position.x-start
	await frames(65)
	check(powers.gallop == 1 and is_equal_approx(powers.swiftness(),1.45),"Acht Hufe Galopp")
	start = hero.position.x
	await frames(15)
	check(hero.position.x-start > slow*1.25,"Acht Hufe läuft schneller")
	Input.action_release("move_right")
	var near := target(Vector2(60,0))
	check(hit(foe,100) == 200 and hit(near,100) == 200,"Acht Hufe Hieb trifft alle doppelt")
	build.strike(near,1,Vector2(100,0),"attack")
	check(powers.gallop == 0 and near.push.length() >= 600,"Acht Hufe schleudert")
	near.push = Vector2.ZERO
	await frames(12)
	check(hit(near,100) == 100,"Acht Hufe danach normal")
	done.append("Acht Hufe")

	await fresh(["stampede"],Vector2(110,14))
	start = hero.position.x
	await dash()
	await frames(20)
	check(lost(foe) == 24 and hero.position.x-start > 190,"Sturmlauf "+str([lost(foe),hero.position.x-start]))
	done.append("Sturmlauf")

	await fresh(["blink"],Vector2(120,10))
	start = hero.position.x
	await dash()
	check(lost(foe) == 28 and hero.position.x-start > 200,"Blitzschritt "+str([lost(foe),hero.position.x-start]))
	done.append("Blitzschritt")

	await fresh(["black_ice"],Vector2(120,0))
	await dash()
	await frames(12)
	check(powers.lanes.size() == 1 and powers.lanes[0].slipped.size() == 1,"Glatteis rutscht")
	check(is_equal_approx(powers.swiftness(),1.6),"Glatteis Tempo "+str(powers.swiftness()))
	await frames(310)
	check(powers.lanes.is_empty() and powers.swiftness() == 1,"Glatteis endet")
	done.append("Glatteis")

	await fresh(["war_drum"])
	for i: int in 25:
		hit(foe,1)
	check(powers.drum == 20 and is_equal_approx(hero.attack.tempo(hero),1.6),"Kriegstrommel")
	hero.receive(5,Vector2.ZERO)
	check(powers.drum == 0,"Kriegstrommel verstummt")
	hit(foe,1)
	await frames(160)
	check(powers.drum == 0,"Kriegstrommel klingt ab")
	done.append("Kriegstrommel")

	await fresh(["hairbreadth"])
	await dash()
	var charges := hero.dash.charges
	hero.receive(30,Vector2.ZERO)
	check(hero.health.current == 100 and fx.pace() == 0.25 and hero.dash.charges == charges+1,"Um Haaresbreite")
	hero.receive(30,Vector2.ZERO)
	check(hero.dash.charges == charges+1,"Um Haaresbreite einmal je Dash")
	await frames(110)
	check(fx.pace() == 1,"Um Haaresbreite endet")
	hero.receive(30,Vector2.ZERO)
	check(hero.health.current == 70 and fx.pace() == 1,"Um Haaresbreite nur im Dash")
	done.append("Um Haaresbreite")

	await fresh(["white_heat"])
	for i: int in 11:
		powers.swung(0)
	check(hero.attack.tempo(hero) > 1.55 and lost(foe) == 0,"Überhitzt wird schneller")
	powers.swung(1)
	check(lost(foe) == 60 and powers.heat == 0,"Überhitzt entlädt")
	done.append("Überhitzt")

func impact() -> void:
	await fresh(["circling_axes"],Vector2(105,0))
	fx.special()
	await frames(60)
	check(lost(foe) >= 28 and powers.axes.size() == 2,"Kreisende Äxte")
	await frames(320)
	check(powers.axes.is_empty(),"Kreisende Äxte enden")
	done.append("Kreisende Äxte")

	await fresh(["rumble"],Vector2(330,0))
	hero.attack.strike(hero,0)
	await frames(40)
	check(lost(foe) == 0,"Donnergrollen nur beim Schlusshieb")
	hero.attack.strike(hero,2)
	await frames(45)
	check(lost(foe) == 32,"Donnergrollen "+str(lost(foe)))
	done.append("Donnergrollen")

	await fresh(["blood_edge"])
	check(hit(foe,100) == 160 and hero.health.current == 98,"Blutklinge kostet")
	hero.health.current = 20
	hit(foe,100)
	check(hero.health.current == 23,"Blutklinge heilt")
	done.append("Blutklinge")

	await fresh(["murder"],Vector2(200,0))
	for i: int in 9:
		hit(foe,1)
	await frames(3)
	check(powers.crows.size() == 3 and lost(foe) == 9,"Krähenschwarm sammelt")
	fx.special()
	await frames(50)
	check(powers.crows.is_empty() and lost(foe) == 9+66,"Krähenschwarm "+str(lost(foe)))
	done.append("Krähenschwarm")

	await fresh(["ice_bloom"])
	var other := target(Vector2(60,0)+Vector2.from_angle(0.3)*140)
	hit(foe,1,"special",3)
	await frames(35)
	check(lost(foe) == 1 and lost(other) == 14,"Eisblüte "+str([lost(foe),lost(other)]))
	done.append("Eisblüte")

	await fresh(["ambush"])
	check(hit(foe,100) == 100,"Hinterhalt von vorn")
	foe.facing = Vector2.RIGHT
	check(hit(foe,100) == 180,"Hinterhalt von hinten")
	done.append("Hinterhalt")

	await fresh(["bear_skin"])
	fx.fire("ultimate",hero)
	check(hit(foe,100) == 150 and powers.reach() == 1.4,"Bärenhaut")
	hero.receive(10,Vector2(500,0))
	check(hero.push == Vector2.ZERO,"Bärenhaut steht fest")
	await frames(490)
	var sprite := hero.get_node("Sprite") as Node2D
	check(hit(foe,100) == 100 and sprite.modulate == Color.WHITE,"Bärenhaut endet")
	await frames(20)
	check(sprite.scale.is_equal_approx(HunterSprite.full_size()),"Bärenhaut schrumpft")
	done.append("Bärenhaut")

func tricks() -> void:
	# Der Zweite steht erst nach dem Wurf im Weg.
	await fresh(["recall"],Vector2(300,0))
	hero.facing = Vector2.RIGHT
	await cast()
	await frames(12)
	var between := target(Vector2(150,20))
	await frames(40)
	check(hero.ammo == 1 and lost(foe) == 25 and lost(between) == 35,"Rückruf "+str([hero.ammo,lost(foe),lost(between)]))
	done.append("Rückruf")

	await fresh(["ember_wedge"],Vector2(260,0))
	hero.facing = Vector2.RIGHT
	await cast()
	await frames(60)
	check(lost(foe) == 77,"Glutkette "+str(lost(foe)))
	done.append("Glutkette")

	await fresh([],Vector2(300,0))
	var heavy := target(Vector2(-220,0),1000,"lehmgolem")
	await frames(2)
	hero.facing = Vector2.RIGHT
	await cast()
	await frames(45)
	check(foe.position.distance_to(hero.position) < 110 and foe.state == Revenant.State.STUNNED,"Kette zieht heran "+str(foe.position.distance_to(hero.position)))
	check(hero.position.distance_to(Vector2(600,460)) < 2,"Elias bleibt stehen")
	hero.facing = Vector2.LEFT
	var spot := heavy.position
	await cast()
	await frames(30)
	check(heavy.position.distance_to(spot) < 25 and hero.position.distance_to(heavy.position) < 110,"Kette zieht Elias hin "+str(hero.position))
	check(hero.ammo == 0 and hero.reeling <= 0,"Zwei Würfe")
	await cast()
	check(hero.ammo == 0,"Leere Kette")
	await frames(360)
	check(hero.ammo == 2,"Kette lädt nach")

	await fresh(["serpent_grasp"],Vector2(300,0))
	hero.facing = Vector2.RIGHT
	fx.special()
	await frames(45)
	check(lost(foe) == 15 and foe.position.distance_to(hero.position) < 130,"Schlingen "+str(foe.position.distance_to(hero.position)))
	done.append("Schlingen")

	await fresh(["fire_wheel"],Vector2(150,0))
	hero.facing = Vector2.RIGHT
	fx.special()
	await frames(40)
	check(lost(foe) >= 22 and powers.missiles.size() == 1,"Feuerrad rollt")
	var way: Vector2 = powers.missiles[0].way
	await frames(150)
	check(powers.missiles.size() == 1 and powers.missiles[0].way != way,"Feuerrad prallt ab")
	await frames(70)
	check(powers.missiles.is_empty(),"Feuerrad endet")
	done.append("Feuerrad")

	await fresh(["rewind"])
	await frames(10)
	var home := hero.position
	hero.receive(40,Vector2.ZERO)
	hero.position += Vector2(200,0)
	await frames(30)
	foe.position = home+Vector2(60,0)
	fx.fire("ultimate",hero)
	check(hero.position.distance_to(home) < 2 and hero.health.current == 100,"Zurückgedreht")
	check(lost(foe) >= 100,"Zurückgedreht trifft "+str(lost(foe)))
	done.append("Zurückgedreht")

func duos() -> void:
	await fresh(["eight_hooves","rumble","thunder_ride"],Vector2(150,0))
	await frames(20)
	check(lost(foe) == 0,"Donnerritt braucht Galopp")
	Input.action_press("move_right")
	powers.gallop = 1
	await frames(2)
	Input.action_release("move_right")
	check(lost(foe) == 20,"Donnerritt "+str(lost(foe)))
	done.append("Donnerritt")

	await fresh(["recall","murder","twin_ravens"],Vector2(260,0))
	var flank := target(Vector2(255,56))
	await frames(2)
	hero.facing = Vector2.RIGHT
	await cast()
	await frames(5)
	var chains := hero.get_parent().get_children().filter(func(n: Node) -> bool: return n is SilverChain)
	check(chains.size() == 3 and hero.ammo == 1,"Hugin und Munin")
	await frames(80)
	chains = hero.get_parent().get_children().filter(func(n: Node) -> bool: return n is SilverChain)
	check(chains.is_empty() and flank.position.distance_to(hero.position) < 140,"Hugin und Munin ziehen "+str(flank.position.distance_to(hero.position)))
	done.append("Hugin und Munin")

	await fresh(["rumble","fire_wheel","sky_forge"],Vector2(260,0))
	fx.fire("ultimate",hero)
	await frames(130)
	check(lost(foe) >= 105 and powers.stones.is_empty(),"Himmelsschmiede "+str(lost(foe)))
	done.append("Himmelsschmiede")

	await fresh(["gust","ambush","skittles"],Vector2(80,0))
	var pin := target(Vector2(160,0))
	foe.receive(1,Vector2(700,0))
	await frames(12)
	check(lost(foe) >= 31 and lost(pin) >= 30,"Kegelbahn "+str([lost(foe),lost(pin)]))
	done.append("Kegelbahn")

func relics() -> void:
	await fresh(["spring"])
	check(hero.dash.maximum == 1,"Sprungfeder Dash")
	await dash()
	check(hero.dash.charges == 0,"Sprungfeder verbraucht")
	hit(foe,1,"attack",4)
	check(hero.dash.charges == 1,"Sprungfeder lädt")
	done.append("Sprungfeder")

	await fresh(["glass_heart"])
	check(hit(foe,100) == 160 and hero.health.maximum == 50,"Gläsernes Herz")
	done.append("Gläsernes Herz")

	await fresh(["tuning_fork"],Vector2(260,0))
	var shot := EnemyProjectile.new()
	hero.get_parent().add_child(shot)
	shot.launch(foe,Vector2.LEFT)
	shot.position = hero.position+Vector2(70,0)
	await dash()
	await frames(30)
	check(lost(foe) == 40 and hero.health.current == 100,"Stimmgabel "+str([lost(foe),hero.health.current]))
	done.append("Stimmgabel")

	await fresh(["metronome"])
	powers.beat = 0
	check(hit(foe,100) == 85 and hit(foe,100) == 85 and hit(foe,100) == 85 and hit(foe,100) == 255,"Metronom")
	done.append("Metronom")
