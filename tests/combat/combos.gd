extends Node

# Die Augments, die für alle Formen einer Waffe gelten: jedes einmal genau, die wichtigsten gestapelt, danach alle zusammen mit jeder Form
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
		build.active.append(build.make_entry(items[augment]))
		build.rebuild()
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
	print("geprüft: ",done.size())
	if "quick" not in OS.get_cmdline_user_args():
		await brawl()
	check(log_count.count == 0,"meldungen",log_count.count)
	if failed:
		print("FAIL: ",failed)
		get_tree().quit(1)
		return
	print("PASS: rebuilds stack, every form in a real fight")
	get_tree().quit()

# Was gerade fliegt.
func flying() -> int:
	return build.powers.missiles.size()

# Echter Schlag mit der Taste, dann warten.
func press(action := "attack", wait := 40) -> void:
	Input.action_press(action)
	await frames(3)
	Input.action_release(action)
	await frames(wait)

func still() -> void:
	for unit: Revenant in held:
		unit.set_physics_process(false)

func sabre() -> void:
	var base: int = GameState.weapon_named("sabre").damage[0]
	var far := [Vector2(230,0)]
	await stage("sabre","air_cut",far)
	still()
	await press()
	check(lost() == roundi(base*0.6),"air_cut",lost())
	await stage("sabre","air_cut",far)
	still()
	build.equip(build.make_entry(items.homecoming))
	await press("attack",110)
	check(lost() == 2*roundi(base*0.6),"homecoming",lost())
	await stage("sabre","air_cut",[Vector2(200,0),Vector2(290,85),Vector2(290,-85)])
	still()
	build.equip(build.make_entry(items.splinter))
	await press("attack",60)
	var part := roundi(roundi(base*0.6)*0.6)
	check(lost(0) == roundi(base*0.6) and lost(1) == part and lost(2) == part,"splinter",[lost(0),lost(1),lost(2)])
	await stage("sabre","double_edge")
	still()
	await press("attack",25)
	check(lost() == base+roundi(base*0.6),"double_edge",lost())
	await stage("sabre","backhand",[Vector2(80,0),Vector2(-80,0)])
	still()
	await press("attack",25)
	check(lost(0) == base and lost(1) == roundi(base*0.8),"backhand",[lost(0),lost(1)])
	# Alles zusammen: zwei Richtungen, zweimal, mit Klingen.
	await stage("sabre","backhand",[Vector2(-230,0)])
	still()
	for id: String in ["air_cut","double_edge"]:
		build.equip(build.make_entry(items[id]))
	await press("attack",45)
	check(lost() >= roundi(base*0.8*0.6)+roundi(base*0.8*0.6*0.6)-1,"backhand","mit Klinge und Doppelschneide: %d" % lost())
	await stage("sabre","long_blade",[Vector2(135,0)])
	still()
	await press("attack",10)
	check(lost() == base,"long_blade",lost())
	await stage("sabre","throwing_sabre",[Vector2(260,0),Vector2(-260,0)])
	still()
	await press("special",60)
	var cross := roundi(hero.attack.weapon.damage[3]*0.7)
	check(lost(0) == cross and lost(1) == cross,"throwing_sabre",[lost(0),lost(1)])
	await stage("sabre","dash_cut",[Vector2(70,0)])
	still()
	check(hero.dash.maximum == 2+1+GameState.level("shadow"),"dash_cut",hero.dash.maximum)
	Input.action_press("move_right")
	await press("dash",14)
	Input.action_release("move_right")
	check(lost() == 45,"dash_cut",lost())
	await stage("sabre","bloodrush",[Vector2(80,0)],5000)
	var calm := hero.attack.tempo(hero)
	for i: int in 25:
		blow()
	check(is_equal_approx(hero.attack.tempo(hero),calm+0.8),"bloodrush",hero.attack.tempo(hero))
	await stage("sabre","open_wounds",[Vector2(80,0),Vector2(150,50),Vector2(150,-50)])
	check(blow(2) == BLOW and lost(1) == 38 and lost(2) == 38,"open_wounds",[lost(1),lost(2)])
	await stage("sabre","flurry")
	blow(3)
	check(count("orbit") == 3,"flurry",count("orbit"))
	await frames(60)
	check(lost() >= BLOW+44,"flurry",lost())
	await stage("sabre","ghost_blades",[Vector2(60,0)])
	combos.swung(2)
	check(count("blade") == 0,"ghost_blades ohne Treffer",count("blade"))
	for i: int in 6:
		blow(2)
	check(count("blade") == 5,"ghost_blades",count("blade"))
	build.executor.special()
	await frames(30)
	check(lost() == 6*BLOW+5*50 and count("blade") == 0,"ghost_blades",lost())

func spear() -> void:
	var base: int = GameState.weapon_named("spear").damage[0]
	await stage("spear","trident",[Vector2(120,0),Vector2(120,0).rotated(0.42),Vector2(120,0).rotated(-0.42)])
	still()
	await press("attack",20)
	check(lost(0) >= base and lost(1) >= roundi(base*0.6) and lost(2) >= roundi(base*0.6),"trident",[lost(0),lost(1),lost(2)])
	await stage("spear","javelin",[Vector2(360,0)])
	still()
	await press()
	check(lost() == roundi(base*0.7),"javelin",lost())
	await stage("spear","javelin",[Vector2(360,0)])
	still()
	build.equip(build.make_entry(items.recalled))
	await press("attack",110)
	check(lost() == 2*roundi(base*0.7),"recalled",lost())
	await stage("spear","javelin",[Vector2(300,0)])
	still()
	build.equip(build.make_entry(items.fork))
	Input.action_press("attack")
	var most := 0
	for i: int in 24:
		await frames(1)
		most = maxi(most,flying())
		if i == 3:
			Input.action_release("attack")
	check(most >= 3,"fork",most)
	await stage("spear","long_shaft",[Vector2(235,0)])
	still()
	await press("attack",10)
	check(lost() == base,"long_shaft",lost())
	await stage("spear","lance_ride",[Vector2(70,0)])
	still()
	Input.action_press("move_right")
	await press("dash",14)
	Input.action_release("move_right")
	check(lost() == 45 and hero.dash.maximum == 3+GameState.level("shadow"),"lance_ride",lost())
	await stage("spear","triple")
	still()
	combos.swung(4)
	await frames(28)
	check(lost() == 2*roundi(hero.attack.weapon.damage[4]*0.8),"triple",lost())
	await stage("spear","rod",[Vector2(80,0),Vector2(160,0),Vector2(240,0)])
	blow(3,[2])
	blow()
	check(count("rod") == 1 and lost(0) == 132 and lost(1) == 32,"rod",[lost(0),lost(1)])
	await stage("spear","windmill",[Vector2(-120,0)])
	blow(2)
	await frames(16)
	check(lost() == BLOW+roundi(hero.attack.weapon.damage[2]),"windmill",lost())
	await stage("spear","rain",[Vector2(80,0)])
	still()
	blow(3)
	check(count("lance") == 4,"rain",count("lance"))
	await frames(70)
	check(lost() >= BLOW+3*45,"rain",lost())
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

func gun() -> void:
	var shot: int = GameState.weapon_named("gun").damage[0]*5
	await stage("gun","silver_slugs",[Vector2(380,0)])
	still()
	await press()
	check(lost() == roundi(shot*0.7*0.7),"silver_slugs",lost())
	await stage("gun","silver_slugs",[Vector2(330,0),Vector2(420,85),Vector2(420,-85)])
	still()
	build.equip(build.make_entry(items.shrapnel))
	await press("attack",50)
	check(lost(1) > 0 and lost(2) > 0,"shrapnel",[lost(0),lost(1),lost(2)])
	await stage("gun","breech",[Vector2(-100,0)])
	still()
	await press("attack",10)
	check(lost() > 0,"breech",lost())
	await stage("gun","buckshot",[Vector2(60,0)])
	check(hero.attack.gun.pellets(0) == 9,"buckshot",hero.attack.gun.pellets(0))
	await stage("gun","autofire",[Vector2(100,0)],5000)
	hero.attack.gun.shells = hero.attack.gun.capacity()
	check(hero.attack.gun.shells == 6,"autofire",hero.attack.gun.shells)
	Input.action_press("attack")
	await frames(60)
	Input.action_release("attack")
	check(hero.attack.gun.shells <= 1,"autofire",hero.attack.gun.shells)
	await stage("gun","tracer")
	still()
	blow(3)
	await frames(60)
	check(lost() == BLOW+105,"tracer",lost())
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
	check(flying() == 8,"hot_shells",flying())
	await stage("gun","fast_hands")
	hero.attack.gun.shells = 0
	dash()
	check(hero.attack.gun.shells == hero.attack.gun.capacity(),"fast_hands")
	await stage("dragon","fast_hands")
	hero.attack.form.set("heat",0.9)
	dash()
	check(hero.attack.form.gauge() <= 0,"fast_hands","Pechdrache")
	await stage("gun","trip_mine",[Vector2(200,0)])
	for i: int in 4:
		dash()
	check(count("mine") == 3,"trip_mine",count("mine"))
	foe().position = spot+Vector2(10,0)
	await frames(50)
	check(count("mine") == 0 and lost() >= 80,"trip_mine",lost())

func door() -> void:
	var base: int = GameState.weapon_named("door").damage[0]
	await stage("door","quake",[Vector2(260,0)])
	still()
	await press("attack",50)
	check(lost() == roundi(base*0.7),"quake",lost())
	await stage("door","quake",[Vector2(260,0)])
	still()
	build.equip(build.make_entry(items.echo_chamber))
	await press("attack",120)
	check(lost() == 2*roundi(base*0.7),"echo_chamber",lost())
	await stage("door","double_knock")
	still()
	await press("attack",30)
	check(lost() == base+roundi(base*0.6),"double_knock",lost())
	await stage("door","great_portal",[Vector2(135,0)])
	still()
	await press("attack",15)
	check(lost() == base,"great_portal",lost())
	await stage("door","three_shields",[Vector2(500,0)])
	Input.action_press("special")
	await frames(14)
	Input.action_release("special")
	check(hero.get_parent().get_children().filter(func(child: Node) -> bool: return child is ThrownShield).size() == 3,"three_shields")
	await frames(120)
	check(not hero.attack.door.away(),"three_shields","kommt nicht zurück")
	await stage("door","battering_ram",[Vector2(70,0)])
	Input.action_press("move_right")
	await press("dash",14)
	Input.action_release("move_right")
	check(lost() >= 45,"battering_ram",lost())
	await stage("door","squash",[Vector2(100,0)])
	foe().slam()
	check(foe().push.x < -300 and blow() == 200,"squash",foe().push)
	foe().slam()
	check(blow() == 250,"squash","zweiter Ballwechsel")
	await stage("door","ghost_door",[Vector2(100,0)])
	blow(2)
	foe().push = Vector2(700,0)
	await frames(12)
	check(count("door") == 1 and lost() == BLOW+55,"ghost_door",lost())
	await stage("door","stained_glass",[Vector2(80,0),Vector2(200,40),Vector2(180,-60)])
	blow(3)
	check(flying() == 3,"stained_glass",flying())
	await stage("door","wrecking",[Vector2(80,0),Vector2(170,0)])
	combos.swung(2)
	build.strike(foe(),BLOW,Vector2(800,0),"attack",2)
	await frames(20)
	check(lost(1) == 60 and lost(0) >= 160,"wrecking",[lost(0),lost(1)])
	await stage("door","foundation")
	dash()
	combos.called()
	check(lost() == 95 and foe().push.length() > 300,"foundation",lost())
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
		check(is_equal_approx(build.hoard.get(id,0.0),2.0 if id == "notches" else 1.0),id,build.hoard)
		build.hoard[id] = 40.0
		check(blow(2,[1]) == 140,id,lost(1))
	await stage("door","brick_by_brick",[Vector2(80,0)])
	foe().slam()
	foe().slam()
	build.hoard.brick_by_brick = build.hoard.brick_by_brick*10
	check(blow() == 140,"brick_by_brick",build.hoard)
	await stage("spear","whetted_tip")
	foe().position = spot+Vector2(hero.attack.weapon.reach[0]*0.95,0)
	check(blow() == 100 and blow() == 105 and blow() == 110,"whetted_tip")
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
		await stage("sabre","",[Vector2(80,0),Vector2(150,50)])
		var entry := build.make_entry(items.open_wounds,tier)
		build.equip(entry)
		var extra := roundi(38*BuildManager.SCALE[tier])
		blow(2)
		check(lost(1) == extra and entry.info().contains("%d Schaden" % extra),"seltenheit",[tier,lost(1),entry.info()])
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
					build.active.append(build.make_entry(items[each]))
				build.rebuild()
			# Einer überlebt alles, sonst ist der Raum geschafft und die Auswahl hält das Spiel an.
			foe().health.setup(100000)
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
