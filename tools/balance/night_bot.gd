extends Node

# Balancing-Messung: Ein Bot spielt ganze Nächte im echten Spiel und schreibt je Gegner und je Raum eine Zeile CSV.
# Aufruf: godot --headless --fixed-fps 60 --path . res://tools/balance/night_bot.tscn -- weapon=sabre seed=1 nights=3 talents=0 life=1,1,1 out=/tmp/messung
# talents: 0 = frisches Profil, 1 = alle Talente zur Hälfte, 2 = alles gekauft. life: Faktor auf das Leben normaler Gegner je Gebiet.
# Elias stirbt nicht, sein Leben wird nach jedem Treffer aufgefüllt und der Verlust gezählt.
const LIMIT := 60*150
const SKILL := 0.75
const REACH := {"sabre":95.0,"spear":150.0,"gun":150.0,"door":85.0}
const STATE := Revenant.State

var options := {"weapon":"sabre","seed":"1","nights":"1","talents":"0","life":"1,1,1","out":"/tmp/messung"}
var main: Node
var room: OldTown
var hero: Hunter
var frame := 0
var lost := 0
var units := {}
var rows: PackedStringArray = []
var stays: PackedStringArray = []
var held := {}
var special_until := 0
var next_special := 0
var next_cast := 0
var dodge := Vector2.ZERO
var dice := RandomNumberGenerator.new()

func _ready() -> void:
	process_physics_priority = -100
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		if pair.size() == 2:
			options[pair[0]] = pair[1]
	GameState.weapon = options.weapon
	for key: String in GameState.talents:
		GameState.ranks[key] = [0,ceili(GameState.talents[key].limit*0.5),GameState.talents[key].limit][int(options.talents)]
	GameState.ranks["breath"] = 0
	set_physics_process(false)
	for night: int in int(options.nights):
		await play(int(options.seed)+night)
	save("gegner",rows)
	save("raeume",stays)
	print("PASS: nights=",options.nights)
	get_tree().quit()

func save(kind: String, lines: PackedStringArray) -> void:
	var file := FileAccess.open("%s_%s.csv" % [options.out,kind],FileAccess.WRITE)
	file.store_string("\n".join(lines)+"\n")

func mute(source: Signal) -> void:
	for link: Dictionary in source.get_connections():
		source.disconnect(link.callable)

func play(night_seed: int) -> void:
	dice.seed = night_seed
	RunManager.pending_seed = night_seed
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	# Menüs bleiben zu, die Wahl trifft der Bot selbst.
	mute(room.build.offer_ready)
	mute(room.station_requested)
	mute(room.parley_requested)
	mute(room.completed)
	room.parley_requested.connect(func(_lines: Array) -> void: room.feud.ready_to_fight.call_deferred())
	var life: PackedStringArray = options.life.split(",")
	for area: int in MapGenerator.AREAS.size():
		for id: String in MapGenerator.AREAS[area].pool:
			room.catalog[id] = room.catalog[id].duplicate()
			room.catalog[id].life = roundi(room.catalog[id].life*float(life[area]))
	set_physics_process(true)
	while true:
		await fight()
		await choose()
		if RunManager.final_boss():
			break
		var ways := RunManager.routes()
		RunManager.advance(ways[dice.randi_range(0,ways.size()-1)])
		room.enter()
	set_physics_process(false)
	release_all()
	main.free()
	Engine.time_scale = 1.0
	await get_tree().physics_frame

func fight() -> void:
	units.clear()
	lost = 0
	var stop := RunManager.current
	if stop.peaceful():
		visit(stop.kind)
		return
	var start := frame
	var first := -1
	while not RunManager.cleared:
		await get_tree().physics_frame
		if first < 0 and not room.enemies.is_empty():
			first = frame
		if frame-start > LIMIT:
			print("Zeitlimit ",options.weapon," ",stop.kind," Gebiet ",stop.area," Raum ",stop.layout)
			room.skip()
	stays.append(",".join([options.weapon,options.talents,stop.area,stop.depth,stop.kind,"%.2f" % ((frame-first)/60.0),lost,hero.health.maximum,"%.2f" % hero.stats.power,room.build.active.size(),int(frame-start > LIMIT)]))

func visit(kind: String) -> void:
	match kind:
		"rest": room.finish_room("Stufe")
		"treasure": room.finish_room("Relikt")
		"event": room.finish_room("Segen" if dice.randf() < 0.5 else "")
		"shop":
			for ware: Array in [["Segen",55],["Relikt",75]]:
				if RunManager.gold >= ware[1]:
					RunManager.gold -= ware[1]
					room.build.offer(ware[0])
					take()
			if RunManager.gold >= 45:
				RunManager.gold -= 45
				hero.stats.power += 0.15
			room.finish_room()

func choose() -> void:
	while not room.build.choices.is_empty():
		take()
	for i: int in 20:
		await get_tree().physics_frame

# Nimmt, was ein vernünftiger Spieler nimmt: Duos und Verbesserungen vor Neuem, tauscht einen Platz nur gegen Besseres.
func take() -> void:
	var build := room.build
	var best: BuildManager.Entry
	var score := -INF
	for entry: BuildManager.Entry in build.choices:
		var value := entry.factor()+dice.randf()*0.5
		if entry.item.slot == "Duo":
			value += 1
		var rival := build.conflict(entry.item)
		if rival:
			value -= rival.factor()+0.5
		if value > score:
			score = value
			best = entry
	if not build.equip(best,true):
		build.choices.clear()

func press(action: String, on: bool) -> void:
	if held.get(action,false) == on:
		return
	held[action] = on
	if on:
		Input.action_press(action)
	else:
		Input.action_release(action)

func tap(action: String) -> void:
	held[action] = true
	Input.action_press(action)

func release_all() -> void:
	for action: String in held:
		Input.action_release(action)
	held.clear()
	walk(Vector2.ZERO)

func walk(way: Vector2) -> void:
	for pair: Array in [["move_right",way.x],["move_left",-way.x],["move_down",way.y],["move_up",-way.y]]:
		if pair[1] > 0.02:
			Input.action_press(pair[0],pair[1])
		else:
			Input.action_release(pair[0])

func _physics_process(_dt: float) -> void:
	frame += 1
	var health := hero.health
	if health.current < health.maximum:
		lost += health.maximum-health.current
		health.current = health.maximum
	observe()
	for action: String in ["dash","cast","ultimate"]:
		press(action,false)
	if RunManager.cleared or room.enemies.is_empty():
		press("attack",false)
		press("special",false)
		gather()
		return
	var target: Revenant
	for unit: Revenant in room.enemies:
		if target == null or hero.position.distance_to(unit.position) < hero.position.distance_to(target.position):
			target = unit
	# Nach einem Ausweichschritt sofort der Dash-Angriff.
	if hero.dash.remaining > 0:
		walk(dodge)
		hero.facing = hero.position.direction_to(target.position)
		press("attack",false)
		return
	var threat := danger()
	if threat != Vector2.ZERO and hero.dash.charges > 0:
		dodge = threat
		walk(dodge)
		tap("dash")
		return
	strike(target)

func strike(target: Revenant) -> void:
	var weapon: String = options.weapon
	var distance := hero.position.distance_to(target.position)
	var way := hero.position.direction_to(target.position)
	hero.facing = way
	var clear := sight(target.position)
	var near := 0
	for unit: Revenant in room.enemies:
		if hero.position.distance_to(unit.position) < 150:
			near += 1
	if distance > REACH[weapon]*0.8 or not clear:
		walk(Revenant.steer(hero,target.position,room.paths,way))
	elif weapon == "gun" and distance < 90:
		walk(-way)
	else:
		walk(Vector2.ZERO)
	if frame < special_until:
		press("attack",false)
		return
	press("special",false)
	var want := near >= 2 or target.health.elite
	if weapon == "gun":
		want = clear and distance > 170 and distance < 600
	elif weapon == "spear":
		want = clear and distance < 380
	if want and frame > next_special and distance < 600 and (weapon in ["gun","spear"] or distance < 130):
		tap("special")
		special_until = frame+{"sabre":3,"spear":3,"gun":62,"door":45}[weapon]
		next_special = special_until+dice.randi_range(120,240)
		return
	if hero.ammo > 0 and clear and distance < 500 and frame > next_cast:
		tap("cast")
		next_cast = frame+dice.randi_range(50,110)
	if room.build.charge >= 100 and distance < 200:
		tap("ultimate")
	press("attack",clear and distance < REACH[weapon]*(1.6 if weapon == "gun" else 1.1))

func gather() -> void:
	for node: Node in room.get_node("Entities").get_children():
		if node is SilverBolt and hero.ammo < hero.max_ammo:
			walk(Revenant.steer(hero,node.position,room.paths,hero.position.direction_to(node.position)))
			return
	walk(Vector2.ZERO)

func sight(at: Vector2) -> bool:
	var ray := PhysicsRayQueryParameters2D.create(hero.position,at,1)
	return hero.get_world_2d().direct_space_state.intersect_ray(ray).is_empty()

# Ausweichrichtung, wenn gleich ein Treffer kommt. Je Angriff würfelt der Bot einmal, ob er ihn sieht.
func danger() -> Vector2:
	for unit: Revenant in room.enemies:
		var note: Dictionary = units[unit.get_instance_id()]
		if unit.state != STATE.TELEGRAPH or unit.timer > 0.13 or note.seen:
			continue
		note.seen = true
		if hero.position.distance_to(unit.position) < unit.data.reach+70 and dice.randf() < SKILL:
			return escape(unit.position.direction_to(hero.position))
	for node: Node in room.get_node("Entities").get_children():
		if node is EnemyProjectile and node.position.distance_to(hero.position) < 75 and not node.has_meta("seen"):
			node.set_meta("seen",true)
			if dice.randf() < SKILL:
				return escape(node.position.direction_to(hero.position))
	return Vector2.ZERO

func escape(away: Vector2) -> Vector2:
	var side := 1.0 if dice.randf() < 0.5 else -1.0
	for turn: float in [1.3,-1.3,0.6,-0.6,2.2,-2.2]:
		var way := away.rotated(turn*side)
		if not hero.test_move(hero.global_transform,way*110):
			return way
	return away

func observe() -> void:
	for unit: Revenant in room.enemies:
		var id := unit.get_instance_id()
		if not units.has(id):
			units[id] = {"born":frame,"hit":-1,"swings":0,"state":unit.state,"seen":false}
			var stop := RunManager.current
			var pool: Array = MapGenerator.AREAS[stop.area].pool
			var kind := "boss" if not unit.data.second.is_empty() else ("elite" if unit.data.elite else "normal")
			var name_id: String = room.catalog.find_key(room.catalog.values().filter(func(d: EnemyData) -> bool: return d.title == unit.data.title)[0])
			unit.health.died.connect(func() -> void:
				var note: Dictionary = units[id]
				var hit: int = note.hit if note.hit >= 0 else frame
				rows.append(",".join([options.weapon,options.talents,stop.area,stop.depth,stop.kind,name_id,kind,int(name_id in pool),unit.health.maximum+unit.health.max_armor,"%.2f" % ((frame-note.born)/60.0),"%.2f" % ((frame-hit)/60.0),note.swings,int(unit.fell),int(unit.minion)])))
		var note: Dictionary = units[id]
		if note.hit < 0 and unit.health.current+unit.health.armor < unit.health.maximum+unit.health.max_armor:
			note.hit = frame
		if unit.state != note.state:
			if unit.state == STATE.ATTACK:
				note.swings += 1
			if unit.state != STATE.TELEGRAPH:
				note.seen = false
			note.state = unit.state
