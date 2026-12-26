extends Node

# Die 56 Augments, die Tastenfolgen belohnen: jede Combo einmal genau, danach alle zusammen mit jeder Form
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
	build.hoard.clear()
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
	await endless()
	await charges()
	await tiers()
	check(done.size() == 56,"anzahl",done.size())
	if "quick" not in OS.get_cmdline_user_args():
		await brawl()
	check(log_count.count == 0,"meldungen",log_count.count)
	if failed:
		print("FAIL: ",failed)
		get_tree().quit(1)
		return
	print("PASS: 56 combos, every form in a real fight")
	get_tree().quit()

func sabre() -> void:
	await stage("sabre","open_wounds",[Vector2(80,0),Vector2(150,50),Vector2(150,-50)])
	check(blow(2) == BLOW and lost(1) == 38 and lost(2) == 38,"open_wounds",[lost(1),lost(2)])
	await stage("sabre","red_thread")
	blow(4)
	check(count("thread") == 1 and blow(3) == BLOW,"red_thread")
	await frames(20)
	check(lost() == BLOW*2+60 and count("thread") == 0,"red_thread",lost())
	await stage("sabre","riposte")
	build.powers.dodged()
	check(blow() == 350,"riposte")
	await frames(30)
	check(blow() == BLOW,"riposte","nur einmal")
	await stage("sabre","art_pause",[Vector2(-100,0)])
	hero.attack.combo = 2
	hero.attack.timeout = 0.9
	hero.attack.cooldown = 0
	await frames(14)
	combos.swung(2)
	await frames(8)
	check(lost() == roundi(hero.attack.weapon.damage[2]*1.4),"art_pause",lost())
	await stage("sabre","air_cut",[Vector2(300,0)])
	combos.swung(2)
	await frames(40)
	check(lost() == 0,"air_cut ohne Treffer",lost())
	blow(2)
	await frames(40)
	check(lost() == BLOW+38,"air_cut",lost())
	await stage("sabre","cross_step",[Vector2(40,0)])
	hero.dash.remaining = 0.05
	dash()
	await frames(5)
	check(blow() == 250 and blow() == BLOW,"cross_step")
	await stage("sabre","hook_cut")
	combos.caught(foe())
	check(blow() == BLOW+120 and blow() == BLOW,"hook_cut")
	await stage("sabre","flurry")
	blow(3)
	check(count("orbit") == 3,"flurry",count("orbit"))
	await frames(60)
	check(lost() >= BLOW+44,"flurry",lost())
	await stage("sabre","coup",[Vector2(80,0),Vector2(160,0)])
	hero.dash.charges = 0
	foe(1).health.current = 345
	check(blow(4) == BLOW and blow(4,[1]) == 345 and hero.dash.charges == 1,"coup")
	await stage("sabre","ghost_blades",[Vector2(60,0)])
	combos.swung(2)
	check(count("blade") == 0,"ghost_blades ohne Treffer",count("blade"))
	for i: int in 6:
		blow(2)
	check(count("blade") == 5,"ghost_blades",count("blade"))
	build.executor.special()
	await frames(30)
	check(lost() == 6*BLOW+5*42 and count("blade") == 0,"ghost_blades",lost())
	await stage("sabre","encore")
	combos.swung(3)
	dash()
	await frames(4)
	check(lost() == roundi(hero.attack.weapon.damage[3]),"encore",lost())

func spear() -> void:
	await stage("spear","bullseye",[Vector2(130,0)])
	foe().position = spot+Vector2(hero.attack.weapon.reach[0]*0.95,0)
	blow()
	blow()
	check(blow() == BLOW+95,"bullseye",lost())
	await stage("spear","shish",[Vector2(80,0),Vector2(120,0),Vector2(160,0)])
	blow(0,[0,1,2])
	check(lost(0) == 100 and lost(1) == 160 and lost(2) == 220,"shish",[lost(1),lost(2)])
	await stage("spear","triple")
	combos.swung(4)
	await frames(28)
	check(lost() == 2*roundi(hero.attack.weapon.damage[4]*0.8),"triple",lost())
	await stage("spear","backstep")
	dash(Vector2.LEFT)
	check(is_equal_approx(build.powers.reach(),1.5) and blow() == 220,"backstep")
	await stage("spear","rod",[Vector2(80,0),Vector2(160,0),Vector2(240,0)])
	blow(3,[2])
	blow()
	check(count("rod") == 1 and lost(0) == 132 and lost(1) == 32,"rod",[lost(0),lost(1)])
	await stage("spear","windmill",[Vector2(-120,0)])
	blow(2)
	await frames(16)
	check(lost() == BLOW+roundi(hero.attack.weapon.damage[2]),"windmill",lost())
	await stage("spear","pitchfork",[Vector2(80,0),Vector2(170,0)])
	combos.caught(foe())
	blow()
	await frames(20)
	check(lost(0) >= 180 and lost(1) == 80,"pitchfork",[lost(0),lost(1)])
	await stage("spear","rain",[Vector2(80,0),Vector2(120,60),Vector2(120,-60)])
	blow(3,[0,1,2])
	await frames(70)
	check(lost(0)+lost(1)+lost(2) >= 300+5*50,"rain",[lost(0),lost(1),lost(2)])
	await stage("spear","sewing",[Vector2(80,0)],5000)
	var calm := hero.attack.tempo(hero)
	for i: int in 12:
		blow(0)
	check(is_equal_approx(hero.attack.tempo(hero),calm+0.96) and lost() == 12*BLOW+2*75,"sewing",[hero.attack.tempo(hero),lost()])
	await stage("spear","phantom",[Vector2(120,0)])
	dash()
	for i: int in 4:
		combos.swung(0)
		await frames(12)
	check(lost() == 3*roundi(hero.attack.weapon.damage[0]*0.9),"phantom",lost())
	await stage("spear","counter")
	foe().state = Revenant.State.TELEGRAPH
	check(blow() == 280 and foe().state == Revenant.State.STUNNED,"counter")

func gun() -> void:
	await stage("gun","tracer")
	blow(3)
	await frames(50)
	check(lost() == BLOW+90,"tracer",lost())
	await stage("gun","powder_keg",[Vector2(200,0),Vector2(240,0),Vector2(150,-300)])
	foe(0).receive(5000,Vector2.ZERO)
	await frames(2)
	check(count("keg") == 1,"powder_keg",count("keg"))
	combos.swung(0)
	await frames(6)
	check(count("keg") == 0 and lost(1) == 95,"powder_keg",lost(1))
	await stage("gun","rocket_jump")
	hero.dash.charges = 0
	combos.swung(4)
	check(lost() == 70 and hero.dash.charges == 1,"rocket_jump")
	await stage("gun","ricochet",[Vector2(80,0),Vector2(160,60)])
	blow()
	check(lost(0) == 100 and lost(1) == roundi(hero.attack.weapon.damage[0]*2.4),"ricochet",lost(1))
	await stage("gun","hot_shells")
	combos.reloaded()
	check(lost() == 45,"hot_shells")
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
	check(blow() == 350,"skeet")
	await stage("gun","last_shell")
	check(blow(0) == 100 and blow(2) == 250,"last_shell")
	await stage("gun","trip_mine",[Vector2(200,0)])
	for i: int in 4:
		dash()
	check(count("mine") == 3,"trip_mine",count("mine"))
	foe().position = spot+Vector2(10,0)
	await frames(50)
	check(count("mine") == 0 and lost() >= 80,"trip_mine",lost())
	await stage("gun","quickdraw")
	blow()
	check(combos.quickdraw() and not combos.quickdraw(),"quickdraw")
	await stage("gun","high_noon",[Vector2(120,0)])
	build.powers.dodged()
	check(blow() == 180,"high_noon")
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
	check(blow() == 230 and lost(1) == 40 and foe(1).push.length() > 300,"stand_firm")
	await stage("door","big_bell")
	blow(2)
	check(blow(3) == roundi(BLOW*2.2) and lost() == 385,"big_bell",lost())
	await stage("door","plow",[Vector2(80,0),Vector2(80,60)])
	blow(4,[0,1])
	check(blow(2) == 180 and blow(2) == 100,"plow")
	await stage("door","ghost_door",[Vector2(100,0)])
	blow(2)
	foe().push = Vector2(700,0)
	await frames(12)
	check(count("door") == 1 and lost() == BLOW+55,"ghost_door",lost())
	await stage("door","stained_glass",[Vector2(80,0),Vector2(200,40),Vector2(180,-60)])
	blow(3)
	await frames(50)
	check(lost(0)+lost(1)+lost(2) >= 126,"stained_glass",[lost(0),lost(1),lost(2)])
	await stage("door","wrecking",[Vector2(80,0),Vector2(170,0)])
	combos.swung(2)
	build.strike(foe(),BLOW,Vector2(800,0),"attack",2)
	await frames(20)
	check(lost(1) == 60 and lost(0) >= 160,"wrecking",[lost(0),lost(1)])
	await stage("door","foundation")
	dash()
	combos.called()
	check(lost() == 95 and foe().push.length() > 300,"foundation",lost())
	await stage("door","liturgy")
	check(blow(0) == 100 and blow(0) == 100 and blow(3) == 100 and blow(4) == 120 and blow(0) == 140,"liturgy",lost())
	await stage("door","bouncer")
	combos.caught(foe())
	combos.hauled(foe())
	check(lost() == 60 and foe().state == Revenant.State.STUNNED,"bouncer")
	await stage("door","tithe")
	hero.health.current = 50
	foe().slam()
	check(RunManager.gold == 4 and hero.health.current == 53,"tithe")

# Boni ohne Grenze.
func endless() -> void:
	for id: String in ["notches","bounty_list"]:
		await stage("sabre" if id == "notches" else "gun",id,[Vector2(80,0),Vector2(120,0)],150)
		foe(0).health.current = 50
		blow(2)
		check(is_equal_approx(build.hoard.get(id,0.0),1.0 if id == "notches" else 0.5),id,build.hoard)
		build.hoard[id] = 40.0
		check(blow(2,[1]) == 140,id,lost(1))
	await stage("door","brick_by_brick",[Vector2(80,0)])
	foe().slam()
	foe().slam()
	build.hoard.brick_by_brick = build.hoard.brick_by_brick*10
	check(blow() == 120,"brick_by_brick",build.hoard)
	await stage("spear","whetted_tip")
	foe().position = spot+Vector2(hero.attack.weapon.reach[0]*0.95,0)
	check(blow() == 100 and blow() == 103 and blow() == 106,"whetted_tip")
	await stage("door","open_house")
	hero.dash.charges = 0
	foe().slam()
	check(hero.dash.charges == 1 and blow() == 150,"open_house")

# Ladungen und Resets.
func charges() -> void:
	for pair: Array in [["sabre","da_capo"],["spear","spare_lance"],["gun","double_load"],["door","second_wing"]]:
		await stage(pair[0],pair[1])
		check(combos.spares() == 1 and combos.spare == 1,pair[1],"Ladung")
		hero.attack.cooldown = 0.9
		combos.called()
		check(combos.spare == 0 and hero.attack.cooldown <= 0 and blow(3) == 130,pair[1],lost())
		combos.called()
		await frames(250)
		check(combos.spare == 1,pair[1],"kommt nicht zurück")
	await stage("sabre","ovation",[Vector2(80,0),Vector2(120,0),Vector2(160,0)])
	for i: int in 2:
		foe(i).health.current = 10
	hero.attack.cooldown = 0.9
	blow(3)
	check(hero.attack.cooldown <= 0 and combos.applause == 1,"ovation",combos.applause)
	blow(3,[1])
	check(blow(3,[2]) == 170,"ovation",lost(2))
	await stage("spear","second_wind",[Vector2(80,0),Vector2(80,40)])
	hero.dash.charges = 0
	hero.attack.cooldown = 0.9
	blow(4,[0,1])
	check(hero.dash.charges == hero.dash.maximum and hero.attack.cooldown <= 0 and blow(3) == 150,"second_wind")
	await stage("gun","lucky_round",[Vector2(80,0),Vector2(120,0)])
	foe().health.current = 10
	hero.attack.gun.shells = 0
	blow()
	check(hero.attack.gun.shells == hero.attack.gun.capacity() and blow(0,[1]) == 170,"lucky_round",lost(1))

# Höhere Seltenheit trifft wirklich härter, und die Karte sagt das auch.
func tiers() -> void:
	for tier: int in 4:
		await stage("sabre","")
		var entry := build.make_entry(items.hook_cut,tier)
		build.equip(entry)
		combos.caught(foe())
		var extra := roundi(60*BuildManager.SCALE[tier])
		check(blow() == BLOW+2*extra and entry.info().contains("%d Schaden extra" % extra),"seltenheit",[tier,lost(),entry.info()])
	for item: BuildItem in build.catalog:
		for tier: int in 4:
			check(not build.make_entry(item,tier).info().contains("{"),"text",item.title)

# Echte Tasten: alle achtzehn zugleich, für jede Form. Mit dem Namen einer Form hinter -- vorher auch jedes Augment einzeln.
func brawl() -> void:
	var gear: Array[String] = []
	gear.assign(GameState.WEAPONS.keys()+GameState.FORMS.keys())
	var picked := OS.get_cmdline_user_args()
	for id: String in gear:
		if not picked.is_empty() and id not in picked:
			continue
		var data := GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
		var fitting: Array = items.keys().filter(func(key: String) -> bool: return items[key].slot == "Augment" and items[key].fits(data))
		check(fitting.size() == 18,"passend",[id,fitting.size()])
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
