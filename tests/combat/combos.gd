extends Node

# Die 44 Augments, die Tastenfolgen belohnen: jede Combo einmal genau, danach alle zusammen mit jeder Form
# im echten Kampf. Fehlermeldungen des Spiels zählen als Fehlschlag.
class ErrorCount extends Logger:
	var count := 0
	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1

const BLOW := 100

var room: OldTown
var hero: Hunter
var build: BuildManager
var combos: WeaponCombos
var spot := Vector2.ZERO
var items: Dictionary[String,BuildItem] = {}
var done: Array[String] = []
var failed := 0
var held: Array[Revenant] = []
var log_count := ErrorCount.new()

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func check(ok: bool, id: String, note: Variant = "") -> void:
	if items.has(id) and id not in done:
		done.append(id)
	if not ok:
		failed += 1
		print("FEHLER: ",id," ",note)

# Die freieste Stelle im Raum, nach rechts mindestens 300 Schritt.
func clearing() -> Vector2:
	var box := room.layout.area()
	var best := box.get_center()
	var score := -1.0
	for x: int in range(int(box.position.x)+100,int(box.end.x)-100,60):
		for y: int in range(int(box.position.y)+100,int(box.end.y)-100,60):
			var at := Vector2(x,y)
			if not Footing.open(hero,at) or Footing.clear(hero,at,at+Vector2(420,0),1 | AbyssPit.LAYER) < 419:
				continue
			var free := 600.0
			for i: int in 16:
				free = minf(free,Footing.clear(hero,at,at+Vector2.from_angle(i*TAU/16)*600,1 | AbyssPit.LAYER))
			if free > score:
				score = free
				best = at
	if score < 170:
		print("FEHLER: zu eng ",score)
		failed += 1
	return best

# Neue Waffe, neue feste Ziele, nur dieses Augment.
func stage(weapon: String, augment: String, places: Array = [Vector2(80,0)], life := 1000) -> void:
	for action: String in ["attack","special","dash"]:
		Input.action_release(action)
	for child: Node in hero.get_parent().get_children():
		if child != hero:
			if child is Revenant:
				room.enemies.erase(child)
			child.free()
	build.active.clear()
	build.rebuild()
	hero.attack.weapon = GameState.form_data(weapon) if weapon in GameState.FORMS else GameState.weapon_named(weapon)
	hero.attack.refresh()
	build.executor.reset_room()
	hero.attack.gun.shells = DoubleGun.SHELLS
	hero.attack.gun.reload = 0
	hero.attack.cooldown = 0
	hero.attack.timeout = 0
	hero.dash.window = 0
	hero.dash.remaining = 0
	hero.dash.charges = 1
	hero.health.setup(100000)
	hero.health.immune = 0
	hero.stats.crit = 0
	hero.stats.power = 1.0
	hero.position = spot
	hero.push = Vector2.ZERO
	hero.facing = Vector2.RIGHT
	RunManager.gold = 0
	if augment:
		check(build.equip(build.make_entry(items[augment])),augment,"ausrüsten")
	held.clear()
	for at: Vector2 in places:
		var unit := room.spawn("revenant",spot+at)
		unit.health.setup(life)
		unit.stagger(60)
		held.append(unit)
	RunManager.cleared = false
	await frames(2)

func foe(i := 0) -> Revenant:
	return held[i]

func lost(i := 0) -> int:
	return foe(i).health.maximum-foe(i).health.current

# Ein Schlag der Hiebkette gegen die genannten Ziele, ohne Hitbox. Gibt den direkten Schaden am ersten zurück.
func blow(step := 0, who: Array = [0]) -> int:
	if step == 3:
		build.executor.special()
	combos.swung(step)
	var before := lost(who[0])
	for i: int in who:
		build.strike(foe(i),BLOW,Vector2.ZERO,"special" if step == 3 else "attack",step)
	return lost(who[0])-before

func count(kind: String) -> int:
	return combos.props.filter(func(prop: ForgeProp) -> bool: return prop.kind == kind).size()

# Dash ohne Weg: Er endet sofort.
func dash(way := Vector2.RIGHT) -> void:
	hero.dash.direction = way
	build.executor.fire("dash",hero)

func _ready() -> void:
	seed(5)
	RunManager.pending_seed = 7
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	main.shake_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	build = room.build
	combos = build.combos
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
	room.wave = 99
	room.delay = 0
	room.clear_warnings()
	room.lamp.rest()
	await frames(3)
	spot = clearing()
	OS.add_logger(log_count)
	await sabre()
	await spear()
	await gun()
	await door()
	check(done.size() == 44,"anzahl",done.size())
	if "quick" not in OS.get_cmdline_user_args():
		await brawl()
	check(log_count.count == 0,"meldungen",log_count.count)
	if failed:
		print("FAIL: ",failed)
		get_tree().quit(1)
		return
	print("PASS: 44 combos, every form in a real fight")
	get_tree().quit()

func sabre() -> void:
	await stage("sabre","open_wounds")
	blow(0)
	blow(1)
	check(foe().status.count(&"cut") == 2 and blow(2) == BLOW+24 and foe().status.count(&"cut") == 0,"open_wounds")
	await stage("sabre","red_thread")
	hero.health.current = 100
	blow(4)
	check(blow(3) == BLOW+42 and hero.health.current == 103,"red_thread",hero.health.current)
	await stage("sabre","riposte")
	build.powers.dodged()
	check(blow() == BLOW*3,"riposte")
	await frames(30)
	check(blow() == BLOW,"riposte","nur einmal")
	await stage("sabre","art_pause",[Vector2(-100,0)])
	hero.attack.combo = 2
	hero.attack.timeout = 0.9
	hero.attack.cooldown = 0
	await frames(14)
	combos.swung(2)
	await frames(8)
	check(lost() == hero.attack.weapon.damage[2],"art_pause",lost())
	await stage("sabre","air_cut",[Vector2(300,0)])
	combos.swung(2)
	await frames(40)
	check(lost() == 22,"air_cut",lost())
	await stage("sabre","cross_step",[Vector2(40,0)])
	hero.dash.remaining = 0.05
	dash()
	await frames(5)
	check(blow() == BLOW*2 and foe().status.count(&"cut") == 2 and blow() == BLOW,"cross_step")
	await stage("sabre","hook_cut")
	combos.caught(foe())
	check(blow() == BLOW+40 and foe().status.count(&"cut") == 5 and blow() == BLOW,"hook_cut")
	await stage("sabre","flurry")
	var calm := hero.attack.tempo(hero)
	blow(3)
	check(is_equal_approx(hero.attack.tempo(hero),calm+0.5),"flurry")
	await stage("sabre","coup",[Vector2(80,0),Vector2(160,0)])
	hero.dash.charges = 0
	foe(1).health.current = 345
	check(blow(4) == BLOW and blow(4,[1]) == 345 and hero.dash.charges == 1,"coup")
	await stage("sabre","ghost_blades",[Vector2(60,0)])
	for i: int in 6:
		combos.swung(2)
	check(count("blade") == 5,"ghost_blades",count("blade"))
	build.executor.special()
	await frames(30)
	check(lost() == 5*26 and count("blade") == 0,"ghost_blades",lost())
	await stage("sabre","encore")
	combos.swung(3)
	dash()
	await frames(4)
	check(lost() == roundi(hero.attack.weapon.damage[3]*0.6),"encore",lost())

func spear() -> void:
	await stage("spear","bullseye",[Vector2(130,0)])
	foe().position = spot+Vector2(hero.attack.weapon.reach[0]*0.95,0)
	blow()
	blow()
	check(blow() == BLOW+70,"bullseye",lost())
	await stage("spear","shish",[Vector2(80,0),Vector2(120,0),Vector2(160,0)])
	blow(0,[0,1,2])
	check(lost(0) == 100 and lost(1) == 140 and lost(2) == 180,"shish",[lost(1),lost(2)])
	await stage("spear","triple")
	combos.swung(4)
	await frames(28)
	check(lost() == 2*roundi(hero.attack.weapon.damage[4]*0.5),"triple",lost())
	await stage("spear","backstep")
	dash(Vector2.LEFT)
	check(is_equal_approx(build.powers.reach(),1.5) and blow() == 180,"backstep")
	await stage("spear","rod",[Vector2(80,0),Vector2(160,0),Vector2(240,0)])
	blow(3,[2])
	blow()
	check(count("rod") == 1 and lost(0) == 118 and lost(1) == 18,"rod",[lost(0),lost(1)])
	await stage("spear","windmill",[Vector2(-120,0)])
	combos.swung(2)
	await frames(16)
	check(lost() == roundi(hero.attack.weapon.damage[2]*0.6),"windmill",lost())
	await stage("spear","pitchfork",[Vector2(80,0),Vector2(170,0)])
	combos.caught(foe())
	blow()
	await frames(20)
	check(lost(0) >= 145 and lost(1) == 45,"pitchfork",[lost(0),lost(1)])
	await stage("spear","rain",[Vector2(80,0),Vector2(120,60),Vector2(120,-60)])
	blow(3,[0,1,2])
	await frames(70)
	check(lost(0)+lost(1)+lost(2) >= 300+5*30,"rain",[lost(0),lost(1),lost(2)])
	await stage("spear","sewing")
	var calm := hero.attack.tempo(hero)
	for i: int in 12:
		blow(0)
	check(is_equal_approx(hero.attack.tempo(hero),calm+0.8),"sewing",hero.attack.tempo(hero))
	await stage("spear","phantom",[Vector2(120,0)])
	dash()
	for i: int in 4:
		combos.swung(0)
		await frames(12)
	check(lost() == 3*roundi(hero.attack.weapon.damage[0]*0.6),"phantom",lost())
	await stage("spear","counter")
	foe().state = Revenant.State.TELEGRAPH
	check(blow() == 220 and foe().state == Revenant.State.STUNNED,"counter")

func gun() -> void:
	await stage("gun","tracer")
	blow(3)
	check(blow() == BLOW+45 and blow() == BLOW,"tracer")
	await stage("gun","powder_keg",[Vector2(200,0),Vector2(240,0),Vector2(150,-300)])
	foe(0).receive(5000,Vector2.ZERO)
	await frames(2)
	check(count("keg") == 1,"powder_keg",count("keg"))
	combos.swung(0)
	await frames(6)
	check(count("keg") == 0 and lost(1) == 60,"powder_keg",lost(1))
	await stage("gun","rocket_jump")
	hero.dash.charges = 0
	combos.swung(4)
	check(lost() == 40 and hero.dash.charges == 1,"rocket_jump")
	await stage("gun","ricochet",[Vector2(80,0),Vector2(160,60)])
	blow()
	check(lost(0) == 100 and lost(1) == roundi(hero.attack.weapon.damage[0]*1.5),"ricochet",lost(1))
	await stage("gun","hot_shells")
	combos.reloaded()
	check(lost() == 24,"hot_shells")
	await stage("gun","fast_hands")
	hero.attack.gun.shells = 0
	dash()
	check(hero.attack.gun.shells == hero.attack.gun.capacity(),"fast_hands")
	await stage("dragon","fast_hands")
	hero.attack.form.set("heat",0.9)
	dash()
	check(hero.attack.form.gauge() <= 0,"fast_hands","Pechdrache")
	await stage("gun","skeet")
	foe().push = Vector2(500,0)
	check(blow() == 300,"skeet")
	await stage("gun","last_shell")
	check(blow(0) == 100 and blow(2) == 200,"last_shell")
	await stage("gun","trip_mine",[Vector2(200,0)])
	for i: int in 4:
		dash()
	check(count("mine") == 3,"trip_mine",count("mine"))
	foe().position = spot+Vector2(10,0)
	await frames(50)
	check(count("mine") == 0 and lost() >= 50,"trip_mine",lost())
	await stage("gun","quickdraw")
	blow()
	check(combos.quickdraw() and not combos.quickdraw(),"quickdraw")
	await stage("gun","high_noon",[Vector2(120,0)])
	build.powers.dodged()
	check(blow() == 150,"high_noon")
	Input.action_press("attack")
	await frames(40)
	Input.action_release("attack")
	check(hero.attack.gun.shells == hero.attack.gun.capacity() and lost() > 150,"high_noon",hero.attack.gun.shells)

func door() -> void:
	await stage("door","squash",[Vector2(100,0)])
	foe().slam()
	check(foe().push.x < -300 and blow() == 200,"squash",foe().push)
	foe().slam()
	check(blow() == 250,"squash","zweiter Ballwechsel")
	await stage("door","stand_firm",[Vector2(80,0),Vector2(120,60)])
	foe().state = Revenant.State.TELEGRAPH
	check(blow() == 180 and foe(1).state == Revenant.State.STUNNED,"stand_firm")
	await stage("door","big_bell")
	blow(2)
	check(blow(3) == roundi(BLOW*1.75) and lost() == 305,"big_bell",lost())
	await stage("door","plow",[Vector2(80,0),Vector2(80,60)])
	blow(4,[0,1])
	check(blow(2) == 150 and blow(2) == 100,"plow")
	await stage("door","ghost_door",[Vector2(100,0)])
	combos.swung(2)
	foe().push = Vector2(700,0)
	await frames(12)
	check(count("door") == 1 and lost() == 15,"ghost_door",lost())
	await stage("door","stained_glass",[Vector2(80,0),Vector2(200,40),Vector2(180,-60)])
	blow(3)
	await frames(50)
	check(lost(0)+lost(1)+lost(2) >= 114,"stained_glass",[lost(0),lost(1),lost(2)])
	await stage("door","wrecking",[Vector2(80,0),Vector2(170,0)])
	combos.swung(2)
	build.strike(foe(),BLOW,Vector2(800,0),"attack",2)
	await frames(20)
	check(lost(1) == 35 and lost(0) >= 135,"wrecking",[lost(0),lost(1)])
	await stage("door","foundation")
	dash()
	combos.called()
	check(lost() == 55 and foe().state == Revenant.State.STUNNED,"foundation",lost())
	await stage("door","liturgy")
	check(blow(0) == 100 and blow(0) == 100 and blow(3) == 100 and blow(4) == 115 and blow(0) == 130,"liturgy",lost())
	await stage("door","bouncer")
	combos.caught(foe())
	combos.hauled(foe())
	check(lost() == 35 and foe().state == Revenant.State.STUNNED,"bouncer")
	await stage("door","tithe")
	hero.health.current = 50
	foe().slam()
	check(RunManager.gold == 3 and hero.health.current == 52,"tithe")

# Echte Tasten: alle fünfzehn zugleich, für jede Form. Mit dem Namen einer Form hinter -- vorher auch jedes Augment einzeln.
func brawl() -> void:
	var gear: Array[String] = []
	gear.assign(GameState.WEAPONS.keys()+GameState.FORMS.keys())
	var picked := OS.get_cmdline_user_args()
	for id: String in gear:
		if not picked.is_empty() and id not in picked:
			continue
		var data := GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
		var fitting: Array = items.keys().filter(func(key: String) -> bool: return items[key].slot == "Augment" and items[key].fits(data))
		check(fitting.size() == 15,"passend",[id,fitting.size()])
		for key: String in (fitting if id in picked else [])+["alle"]:
			await stage(id,"" if key == "alle" else key,[Vector2(90,0),Vector2(140,70),Vector2(140,-70),Vector2(-120,30)],400)
			if key == "alle":
				for each: String in fitting:
					build.equip(build.make_entry(items[each]),true)
			for unit: Revenant in room.enemies:
				unit.timer = 0.5
			var before := log_count.count
			var hurt := 0
			for step: int in (24 if key == "alle" else 9):
				var action: String = ["attack","attack","special","dash","attack"][randi() % 5]
				if step == 4:
					hero.throw_chain()
				Input.action_press(action)
				await frames(randi_range(3,14))
				Input.action_release(action)
				await frames(4)
				for unit: Revenant in room.enemies:
					hurt += unit.health.maximum-unit.health.current
				if room.enemies.is_empty():
					hurt += 1
			check(hurt > 0,"kampf",[id,key])
			check(log_count.count == before,"kampf",[id,key,"Meldungen",log_count.count-before])
