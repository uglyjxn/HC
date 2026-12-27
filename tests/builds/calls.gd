extends "res://tests/builds/gods.gd"

# Die Anrufung in Vierteln: jede von ihnen klein und voll. Klein wirkt, voll ist stärker als vier kleine.
const DEALT: Dictionary[String,int] = {"tempest":10,"ghost_host":10,"spear_storm":10,"world_snake":10,"crow_storm":10,"blizzard":10,"dragon_breath":10,"sun":10,"sky_forge":10}
const PLACES: Array = [Vector2(110,0),Vector2(-110,20)]

func ring(id: String, charge: int, wait := 0) -> void:
	await give(id,PLACES,9000)
	if build.active.is_empty():
		# Ein Duo braucht sonst seine beiden Götter.
		build.active.append(build.make_entry(items[id]))
		build.rebuild()
	build.charge = charge
	build.call_power()
	await frames(wait)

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
	gauge()
	await strikes()
	await spells()
	await others()
	var ultimates := items.keys().filter(func(id: String) -> bool: return items[id].effects.any(func(rule: EffectRule) -> bool: return rule.trigger == "ultimate"))
	check(ultimates.all(func(id: String) -> bool: return id in blessed),"alle geprüft",[ultimates.size(),blessed.size()])
	OS.remove_logger(log_count)
	check(log_count.count == 0,"meldungen",log_count.count)
	if failed == 0:
		print("PASS: %d calls in quarters" % ultimates.size())
	get_tree().quit(failed)

# Es zählen nur volle Viertel, der Rest bleibt stehen.
func gauge() -> void:
	for row: Array in [[10,0,10],[24.9,0,24.9],[25,1,0],[60,2,10],[99,3,24],[100,4,0]]:
		build.charge = row[0]
		check(build.quarters() == row[1],"viertel bei %s" % row[0],build.quarters())
		build.call_power()
		check(is_equal_approx(build.charge,row[2]),"rest von %s" % row[0],build.charge)
	check(build.executor.quarters == 4,"danach wieder voll")

func strikes() -> void:
	for id: String in DEALT:
		var done: Array[int] = []
		for charge: int in [25,50,100]:
			await ring(id,charge,340)
			# Ohne die Grundwelle, die jede Anrufung schlägt.
			check(build.charge < 0.5,"%s lädt sich nicht selbst" % id,build.charge)
			var wave := roundi(45*EffectExecutor.PART[charge/25-1]*hero.stats.force())*2
			done.append(total()-wave)
		print(id," ",done)
		proof(done[0] >= DEALT[id] and done[0] < done[1] and done[1] < done[2] and done[2] > done[0]*4*0.95,id,done)

func spells() -> void:
	var fx := build.executor
	var clocks: Dictionary[String,Callable] = {
		"between_years":func() -> float: return fx.slow_time,"sisters":func() -> float: return fx.sister_time,
		"bear_skin":func() -> float: return build.powers.bear,"wrath":func() -> float: return build.divine.wrath}
	for id: String in clocks:
		await ring(id,100)
		var full: float = clocks[id].call()
		await ring(id,25)
		var small: float = clocks[id].call()
		proof(small > 0.9 and absf(small-full*0.2) < 0.05,id,[small,full])
	build.powers.calm()
	fx.dismiss_sisters()

func others() -> void:
	# Wiedergänger: einer kurz, zwei lang.
	for row: Array in [[25,1],[100,2]]:
		await ring("shepherd",row[0],3)
		var ghouls := hero.get_parent().get_children().filter(func(node: Node) -> bool: return node is Ghoul)
		proof(ghouls.size() == row[1],"shepherd",ghouls.size())
		for ghoul: Node in ghouls:
			ghoul.free()
	# Zurückgedreht: eine Sekunde je Viertel.
	for row: Array in [[25,60],[100,20]]:
		await give("rewind",PLACES,9000)
		build.powers.past.clear()
		for i: int in 40:
			build.powers.past.append({"at":hero.position,"life":20+roundi(i*40/30.0)})
		hero.health.current = 5
		build.charge = row[0]
		build.call_power()
		proof(hero.health.current == row[1],"rewind",[row,hero.health.current])
