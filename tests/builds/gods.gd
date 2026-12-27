extends "res://tests/combat/combos.gd"

# Die Segen, die zuschlagen, laden, zurücksetzen oder ohne Grenze wachsen: jeder einmal für sich,
# danach mit jedem Gott ein kurzer echter Kampf. Fehlermeldungen des Spiels zählen als Fehlschlag.
const NEW: Array[String] = [
	"spear_echo","whirlwind","gale_leap","straggler","recoil_wind","spear_storm","insatiable","third_chain",
	"sky_hammer","thunder_rings","spark_flight","storm_anchor","discharge","thunderclap","wrath","conductor","backlash",
	"raven_strike","feather_fan","shadow_double","banshee","soul_harvest","throng","crow_storm","ledger","open_grave",
	"ice_lance","snowball","ice_statue","icicle_fall","shatter","snow_guard","blizzard","year_rings","light_step",
	"vipers","bear_paw","burrow","bone_hand","wolves","gravedigger","world_snake","fatten","fifth_bite",
	"forge_hammer","fire_fan","flame_steps","anvil","phoenix","bread","dragon_breath","reforge","second_bellows",
]
var blessed: Array[String] = []

func proof(ok: bool, id: String, note: Variant = "") -> void:
	if id not in blessed:
		blessed.append(id)
	check(ok,id,note)

func give(id: String, places: Array = [Vector2(90,0)], life := 1000) -> void:
	await stage("sabre","",places,life)
	build.divine.kills = 0
	build.kills = 0
	build.equip(build.make_entry(items[id]),true)

func blow(step := 0, who: Array = [0]) -> int:
	build.divine.swung(step)
	return super(step,who)

func total() -> int:
	var sum := 0
	for unit: Variant in held:
		if is_instance_valid(unit):
			sum += unit.health.maximum-unit.health.current
	return sum

func fell(i: int) -> void:
	foe(i).receive(5000,Vector2.ZERO)
	held.remove_at(i)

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
	await finishers()
	await specials()
	await dashes()
	await chains()
	await kills()
	await rest()
	await ultimates()
	await growth()
	check(NEW.all(func(id: String) -> bool: return id in blessed),"anzahl",blessed.size())
	await brawls()
	check(log_count.count == 0,"meldungen",log_count.count)
	if failed:
		print("FAIL: ",failed)
		get_tree().quit(1)
		return
	print("PASS: %d blessings that hit, reload or grow" % NEW.size())
	get_tree().quit()

func finishers() -> void:
	for row: Array in [["spear_echo",46],["ice_lance",26],["raven_strike",66],["vipers",40],["forge_hammer",28]]:
		await give(row[0],[Vector2(110,0)])
		combos.swung(2)
		build.divine.swung(2)
		await frames(30)
		check(total() == 0,row[0]+" ohne Treffer",total())
		blow(2)
		await frames(60)
		proof(total() >= BLOW+row[1],row[0],total())
	await give("sky_hammer")
	for i: int in 4:
		blow()
	await frames(30)
	proof(total() == 4*BLOW+52,"sky_hammer",total())

func specials() -> void:
	for row: Array in [["whirlwind",42],["thunder_rings",48],["feather_fan",20],["snowball",26],["bear_paw",52],["fire_fan",18]]:
		await give(row[0],[Vector2(110,0),Vector2(150,20)])
		build.executor.special()
		await frames(90)
		proof(total() >= row[1],row[0],total())

func dashes() -> void:
	for row: Array in [["gale_leap",34],["spark_flight",32],["shadow_double",48],["ice_statue",36],["burrow",32],["flame_steps",20]]:
		await give(row[0],[Vector2(70,0)])
		dash()
		await frames(70)
		proof(total() >= row[1],row[0],total())

func chains() -> void:
	for row: Array in [["storm_anchor",88],["banshee",84],["icicle_fall",24],["bone_hand",72],["anvil",124]]:
		await give(row[0],[Vector2(90,0),Vector2(130,20)])
		build.executor.fire("cast",foe())
		await frames(90)
		proof(total() >= row[1],row[0],total())

func kills() -> void:
	for row: Array in [["straggler",4,40],["discharge",1,30],["soul_harvest",1,36],["shatter",1,20],["phoenix",3,50]]:
		var places: Array = []
		for i: int in row[1]:
			places.append(Vector2(90,-30+i*20))
		await give(row[0],places+[Vector2(140,0)])
		for i: int in row[1]:
			fell(0)
		await frames(90)
		proof(total() >= row[2],row[0],total())
	await give("gravedigger",[Vector2(60,0),Vector2(70,40),Vector2(70,-40),Vector2(90,0),Vector2(200,0)])
	for i: int in 4:
		fell(0)
	await frames(1)
	proof(hero.get_parent().get_children().any(func(child: Node) -> bool: return child is Ghoul),"gravedigger")
	await give("bread",[Vector2(30,0),Vector2(30,10),Vector2(30,-10),Vector2(20,0),Vector2(20,10),Vector2(120,0)])
	hero.health.current = 50
	for i: int in 5:
		fell(0)
	await frames(4)
	proof(hero.health.current == 57 and lost() == 35,"bread",[hero.health.current,lost()])

func rest() -> void:
	await give("recoil_wind",[Vector2(90,0),Vector2(150,0)])
	foe().slam()
	proof(lost(1) == 36,"recoil_wind",lost(1))
	await give("thunderclap")
	build.powers.dodged()
	proof(lost() == 65,"thunderclap",lost())
	await give("throng",[Vector2(90,0),Vector2(100,40),Vector2(100,-40)])
	proof(blow() == 124,"throng",lost())
	await give("snow_guard")
	await frames(3)
	hero.health.setup(100)
	hero.health.immune = 0
	hero.receive(30,Vector2(10,0))
	proof(hero.health.current == 100 and lost() >= 55,"snow_guard",[hero.health.current,lost()])
	hero.health.immune = 0
	hero.receive(30,Vector2(10,0))
	proof(hero.health.current == 70,"snow_guard","nur einmal")
	await give("wolves",[Vector2(140,0)])
	await frames(120)
	proof(lost() >= 44,"wolves",lost())

func ultimates() -> void:
	for row: Array in [["spear_storm",300],["crow_storm",200],["blizzard",100],["world_snake",200],["dragon_breath",100]]:
		await give(row[0],[Vector2(110,0),Vector2(150,40)],5000)
		build.charge = 100
		build.call_power()
		await frames(150)
		proof(total() >= row[1],row[0],total())
	await give("wrath")
	build.charge = 100
	build.call_power()
	var before := lost()
	blow()
	proof(lost()-before == BLOW+30,"wrath",lost()-before)

func growth() -> void:
	await give("insatiable")
	var calm := hero.attack.tempo(hero)
	for i: int in 50:
		blow()
	proof(is_equal_approx(hero.attack.tempo(hero),calm+0.5),"insatiable",hero.attack.tempo(hero))
	hero.health.immune = 0
	hero.receive(1,Vector2.ZERO)
	proof(is_equal_approx(hero.attack.tempo(hero),calm+0.25),"insatiable",["halbiert",hero.attack.tempo(hero)-calm,hero.health.current])
	await give("conductor")
	for i: int in 3:
		build.executor.lightning(foe(),100)
	proof(lost() == 100+102+104,"conductor",lost())
	await give("backlash")
	proof(is_equal_approx(hero.stats.crit,0.1),"backlash",hero.stats.crit)
	hero.dash.charges = 0
	hero.ammo = 0
	hero.stats.critical = true
	blow()
	hero.stats.critical = false
	proof(hero.dash.charges == hero.dash.maximum and hero.ammo == hero.chains(),"backlash")
	await give("ledger",[Vector2(90,0),Vector2(90,20),Vector2(90,40),Vector2(140,0)])
	for i: int in 3:
		fell(0)
	build.hoard.ledger = build.hoard.ledger*30
	proof(blow() == 130,"ledger",build.hoard)
	proof(build.collected(items.ledger).contains("30"),"ledger",build.collected(items.ledger))
	await give("open_grave",[Vector2(90,0),Vector2(140,0)])
	hero.dash.charges = 0
	hero.ammo = 0
	fell(0)
	proof(hero.dash.charges == hero.dash.maximum and hero.ammo == hero.chains() and build.charge >= 4,"open_grave")
	await give("year_rings")
	build.divine.cleared()
	build.divine.hurt()
	build.divine.cleared()
	proof(is_equal_approx(build.hoard.year_rings,12.0) and blow() == 112,"year_rings",build.hoard)
	await give("light_step")
	proof(hero.dash.maximum == 3+GameState.level("shadow"),"light_step",hero.dash.maximum)
	hero.dash.charges = 0
	build.powers.dodged_now = false
	build.powers.dodged()
	proof(hero.dash.charges == hero.dash.maximum,"light_step")
	await give("fatten",[Vector2(90,0),Vector2(90,20),Vector2(90,40),Vector2(90,60),Vector2(90,80),Vector2(140,0)])
	var full := hero.health.maximum
	for i: int in 5:
		fell(0)
	proof(hero.health.maximum == full+2,"fatten",hero.health.maximum)
	await give("fifth_bite")
	hero.attack.cooldown = 0.9
	for i: int in 5:
		blow()
	proof(hero.attack.cooldown <= 0 and blow(3) == 150,"fifth_bite",lost())
	await give("reforge")
	for i: int in 4:
		blow(2)
	proof(is_equal_approx(build.hoard.reforge,2.0),"reforge",build.hoard)
	await give("second_bellows")
	proof(combos.spares() == 1,"second_bellows")
	await give("third_chain")
	hero.ammo = 0
	await frames(100)
	proof(hero.chains() == Hunter.MAX_AMMO+1 and hero.ammo == 1,"third_chain",hero.ammo)
	# Der Sammelwert übersteht Speichern und Laden.
	build.hoard = {"ledger":7.5}
	var saved: Dictionary = JSON.parse_string(JSON.stringify(NightSave.capture(room)))
	build.hoard = {}
	NightSave.dress(room,saved)
	check(build.hoard == {"ledger":7.5},"speichern",build.hoard)

# Echte Tasten mit allen Segen eines Gottes, die sich nicht verdrängen, für jede Waffe einmal.
func brawls() -> void:
	var gear: Array[String] = []
	gear.assign(GameState.WEAPONS.keys()+GameState.FORMS.keys())
	for turn: int in gear.size():
		var god: String = BuildManager.GIFTS.keys()[turn % 6]
		await stage(gear[turn],"",[Vector2(90,0),Vector2(140,70),Vector2(140,-70),Vector2(-120,30)],700)
		var own: Array = items.keys().filter(func(key: String) -> bool: return items[key].patron == god)
		own.sort_custom(func(a: String, b: String) -> bool: return a in NEW and b not in NEW)
		for id: String in own:
			var entry := build.make_entry(items[id],3)
			if build.conflict(entry.item) == null:
				build.equip(entry)
		for unit: Revenant in room.enemies:
			unit.timer = 0.5
		build.charge = 100
		var before := log_count.count
		for step: int in 30:
			var action: String = ["attack","attack","special","dash","attack"][randi() % 5]
			if step % 9 == 4:
				hero.throw_chain()
			if step == 6:
				build.call_power()
			Input.action_press(action)
			await frames(randi_range(3,14))
			Input.action_release(action)
			await frames(4)
		check(log_count.count == before,"kampf",[gear[turn],god,log_count.count-before])
