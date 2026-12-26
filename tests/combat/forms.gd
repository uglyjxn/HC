extends Node

# Die vier freischaltbaren Formen und jedes Augment einmal in Aktion, im echten Raum.
class ErrorCount extends Logger:
	var count := 0
	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1

var room: OldTown
var hero: Hunter
var spot := Vector2.ZERO
var items: Dictionary[String,BuildItem] = {}

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func tap(action: String, hold := 2) -> void:
	Input.action_press(action)
	await frames(hold)
	Input.action_release(action)

# Freie Fläche, auf der um Elias herum 200 Schritt Platz sind.
func clearing() -> Vector2:
	var box := room.layout.area()
	var best := Vector2.ZERO
	var score := -1.0
	for x: int in range(int(box.position.x)+100,int(box.end.x)-100,60):
		for y: int in range(int(box.position.y)+100,int(box.end.y)-100,60):
			var at := Vector2(x,y)
			# Nach rechts stehen Ziele bis 500 entfernt, dort darf keine Wand sein.
			if not Footing.open(hero,at) or Footing.clear(hero,at,at+Vector2(540,0),1 | AbyssPit.LAYER) < 539:
				continue
			var free := 600.0
			for i: int in 16:
				free = minf(free,Footing.clear(hero,at,at+Vector2.from_angle(i*TAU/16)*600,1 | AbyssPit.LAYER))
			if free > score:
				score = free
				best = at
	assert(score > 170,"zu eng: %.0f" % score)
	return best

# Neue Waffe, neue Gegner, keine alten Funde.
func stage(weapon: String, places: Array, augment := "", life := 1000) -> void:
	Input.action_release("attack")
	Input.action_release("special")
	for child: Node in hero.get_parent().get_children():
		if child != hero:
			if child is Revenant:
				room.enemies.erase(child)
			child.free()
	room.build.executor.reset_room()
	room.build.active.clear()
	room.build.rebuild()
	hero.attack.weapon = GameState.form_data(weapon) if weapon in GameState.FORMS else GameState.weapon_named(weapon)
	hero.attack.refresh()
	hero.attack.gun.shells = DoubleGun.SHELLS
	hero.attack.gun.reload = 0
	hero.attack.cooldown = 0
	hero.attack.timeout = 0
	hero.dash.window = 0
	hero.dash.remaining = 0
	hero.dash.charges = 2
	hero.health.immune = 0
	hero.stats.crit = 0
	hero.position = spot
	hero.push = Vector2.ZERO
	hero.facing = Vector2.RIGHT
	if augment:
		assert(room.build.equip(room.build.make_entry(items[augment])),augment)
	for at: Vector2 in places:
		var foe := room.spawn("revenant",spot+at)
		foe.health.setup(life,0,false)
		foe.stagger(20)
	RunManager.cleared = false
	await frames(2)

func foe(i := 0) -> Revenant:
	return room.enemies[i]

func lost(i := 0) -> int:
	return foe(i).health.maximum-foe(i).health.current

func shoot(at: Vector2, way: Vector2) -> EnemyProjectile:
	var shot := EnemyProjectile.new()
	hero.get_parent().add_child(shot)
	shot.launch(foe(),way)
	shot.position = spot+at
	return shot

# Klick kurz nach dem Dash, ohne den Weg des Dashs.
func rush() -> void:
	hero.dash.direction = Vector2.RIGHT
	hero.dash.window = 0.3
	hero.attack.buffer = 0.12
	await frames(2)

func _ready() -> void:
	RunManager.pending_seed = 7
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	main.shake_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	for item: BuildItem in room.build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
	room.wave = 99
	room.delay = 0
	room.clear_warnings()
	room.lamp.rest()
	hero.health.setup(100000)
	await frames(3)
	spot = clearing()
	await clips()
	await sabres()
	await spears()
	await guns()
	await doors()
	await seams()
	print("PASS: forms augments clips jumps heat doors reset")
	get_tree().quit()

func clips() -> void:
	var own: Dictionary[String,Array] = {
		"pair":["duo_a","duo_b","duo_x","dance"],"vane":["stab_a","stab_b","sweep","vault_aim","vault","land"],
		"dragon":["slug","spray"],"turnstile":["bash_a","bash_b","whirl","fling"]}
	for id: String in GameState.FORMS:
		await stage(id,[Vector2(140,0)])
		await get_tree().process_frame
		await get_tree().process_frame
		var sprite := hero.get_node("Sprite") as HunterSprite
		for clip: String in ["idle","run","dash","hit","death","cast","ultimate"]+own[id]:
			assert(sprite.clips.has(clip))
			for direction: String in HunterSprite.DIRECTIONS:
				assert(sprite.sprite_frames.has_animation(clip+"_"+direction),id+clip)
		var data := hero.attack.weapon
		assert(data.variant == id and data.picture and data.price == 60)
		assert(data.damage.size() == 5 and data.reach.size() == 5 and data.arc.size() == 5 and data.push.size() == 5 and data.recovery.size() == 5)

func sabres() -> void:
	# Schleifstein: ein Dash, ein doppelter Hieb.
	await stage("sabre",[Vector2(90,0)],"whetstone")
	Input.action_press("dash")
	await frames(2)
	Input.action_release("dash")
	await frames(14)
	assert(hero.attack.forge.honed)
	hero.position = spot
	hero.dash.window = 0
	foe().position = spot+Vector2(90,0)
	await tap("attack")
	await frames(2)
	assert(lost() == hero.attack.weapon.damage[0]*2 and not hero.attack.forge.honed)
	# Parierkorb: Das Geschoss kehrt um.
	for id: String in ["sabre","pair"]:
		await stage(id,[Vector2(260,0)],"basket")
		var shot := shoot(Vector2(110,0),Vector2.LEFT)
		await tap("attack")
		await frames(40)
		assert(not is_instance_valid(shot) and lost() == WeaponAugments.RETURNED)
	# Henkershieb: Hieb, Schlusshieb, Hieb.
	await stage("sabre",[Vector2(500,0)],"headsman")
	var steps: Array[int] = []
	var note := func(index: int) -> void: steps.append(index)
	hero.attack.struck.connect(note)
	await tap("attack",95)
	hero.attack.struck.disconnect(note)
	assert(steps.slice(0,3) == [0,2,0])
	# Kreiselschritt: dreimal 45 %.
	await stage("sabre",[Vector2(80,0)],"gyre")
	foe().set_physics_process(false)
	await tap("special")
	await frames(60)
	assert(lost() == 3*roundi(hero.attack.weapon.damage[3]*0.45))
	# Säbelpaar: Treffer geben Takt, der Tanz gibt ihn wieder aus.
	await stage("pair",[Vector2(80,0),Vector2(160,60)])
	foe(0).set_physics_process(false)
	foe(1).set_physics_process(false)
	await tap("attack",70)
	var form := hero.attack.form
	assert(form.takt >= 4)
	await frames(24)
	var before := lost(0)+lost(1)
	var leaps: int = form.takt
	hero.health.immune = 0
	await tap("special",3)
	assert(form.dancing and hero.attack.bound() and hero.health.immune > 0)
	await frames(8*leaps+20)
	assert(not form.dancing and lost(0)+lost(1)-before == leaps*24)
	# Letzter Walzer: voller Takt, doppelte Treffer.
	await stage("pair",[Vector2(80,0)],"last_waltz")
	hero.attack.form.takt = 9
	await tap("special")
	await frames(90)
	assert(lost() == 2*9*24)
	# Der erste Hieb besiegt schon: Der zweite darf nicht nach dem verschwundenen Gegner greifen.
	await stage("pair",[Vector2(80,0),Vector2(110,60),Vector2(120,-60)],"last_waltz")
	for enemy: Revenant in room.enemies:
		enemy.health.setup(1 if enemy != foe(2) else 1000,0,false)
	var errors := ErrorCount.new()
	OS.add_logger(errors)
	hero.attack.form.takt = 9
	await tap("special")
	await frames(90)
	OS.remove_logger(errors)
	assert(room.enemies.size() == 1 and errors.count == 0)
	# Vorgetanzt: fünf zu Beginn, nichts verfällt.
	await stage("pair",[Vector2(500,0)],"upbeat")
	hero.attack.refresh()
	await frames(240)
	assert(hero.attack.form.takt == 5)

func spears() -> void:
	# Federstahl: Spitze kritisch, ganz nah schwächer.
	await stage("spear",[Vector2(150,0)],"steel_spring")
	await tap("attack")
	await frames(2)
	assert(lost() == roundi(hero.attack.weapon.damage[0]*1.5))
	await stage("spear",[Vector2(50,0)],"steel_spring")
	await tap("attack")
	await frames(2)
	assert(lost() == roundi(hero.attack.weapon.damage[0]*0.8))
	# Spießgeselle: Wand dicht hinter dem Gegner.
	await stage("spear",[Vector2(100,0)],"skewer")
	var wall := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = Vector2(30,200)
	shape.shape = box
	wall.add_child(shape)
	wall.position = spot+Vector2(180,0)
	hero.get_parent().add_child(wall)
	foe().timer = 0
	await frames(2)
	await tap("attack")
	await frames(3)
	assert(foe().state == Revenant.State.STUNNED and foe().timer > 1.2 and foe().position.x > spot.x+130 and foe().push == Vector2.ZERO)
	# Seilwurf: stecken bleiben, hinziehen.
	await stage("spear",[Vector2(330,0)],"rope")
	foe().set_physics_process(false)
	await tap("special")
	await frames(40)
	assert(is_instance_valid(hero.attack.lance) and hero.attack.lance.stuck)
	await tap("special")
	await frames(26)
	assert(hero.position.distance_to(foe().position) < 110 and hero.attack.pull <= 0)
	# Widerhaken: Der Gegner kommt mit.
	await stage("spear",[Vector2(320,0)],"barb")
	await tap("special")
	await frames(100)
	assert(foe().position.distance_to(hero.position) < 190)
	# Stirbt er am Haken, lässt die Lanze ihn ohne Fehler los.
	var watch := ErrorCount.new()
	OS.add_logger(watch)
	await stage("spear",[Vector2(320,0),Vector2(500,0)],"barb")
	var spear := ReturningSpear.new()
	hero.get_parent().add_child(spear)
	spear.launch(hero,hero.attack.weapon)
	spear.set_physics_process(false)
	spear.hooked.append(foe())
	foe().fall()
	await frames(2)
	spear.drag()
	assert(spear.hooked.is_empty())
	OS.remove_logger(watch)
	assert(watch.count == 0)
	# Wetterhahn: weit gehalten, Landung trifft, in der Luft unverwundbar.
	await stage("vane",[Vector2(330,40)])
	await tap("special",48)
	await frames(6)
	assert(hero.attack.bound() and hero.attack.form.lift > 20 and hero.health.immune > 0)
	await frames(40)
	assert(not hero.attack.bound() and hero.attack.form.lift == 0 and Footing.open(hero,hero.position))
	assert(hero.position.distance_to(spot) > 120 and lost() == 64)
	# Dash bricht das Zielen ab.
	await stage("vane",[Vector2(500,0)])
	Input.action_press("special")
	await frames(12)
	assert(hero.attack.form.held >= 0)
	await tap("dash")
	assert(hero.attack.form.held < 0 and not hero.attack.bound())
	Input.action_release("special")
	await frames(20)
	# Sturzflug.
	await stage("vane",[Vector2(200,0)],"plunge")
	await tap("special",48)
	while hero.attack.form.flight < 0.2:
		await frames(1)
	await tap("attack")
	await frames(10)
	assert(not hero.attack.bound() and lost() == 128)
	# Dreisprung: nach dem Treffer sofort weiter, der dritte ist der letzte.
	await stage("vane",[Vector2(170,0)],"skip_jump",5000)
	foe().set_physics_process(false)
	var form := hero.attack.form
	await tap("special",9)
	await frames(3)
	for jump: int in [1,2,3]:
		while hero.attack.bound():
			await frames(1)
		assert(form.jumps == jump and (hero.attack.cooldown <= 0) == (jump < 3))
		if jump < 3:
			# Kurz tippen reicht. Elias schaut weg, der Sprung sucht den Gegner trotzdem.
			foe().position = spot+(Vector2.LEFT if hero.position.x > spot.x else Vector2.RIGHT)*120
			hero.facing = -hero.position.direction_to(foe().position)
			await frames(2)
			assert(form.prey == foe() and is_instance_valid(form.mark))
			var hurt := lost()
			await tap("special",3)
			await frames(3)
			assert(hero.attack.bound() and not is_instance_valid(form.mark))
			# Das Ziel weicht aus, der Sprung zieht nach.
			foe().position += Vector2(0,60)
			while hero.attack.bound():
				await frames(1)
			assert(lost() > hurt and hero.position.distance_to(foe().position) < 60)
	# Danach zielt wieder die Maus.
	await frames(2)
	assert(form.prey == null and form.again <= 0)
	# Ohne Gegner in Reichweite zielt auch der Folgesprung mit der Maus.
	await stage("vane",[Vector2(170,0)],"skip_jump",5000)
	form = hero.attack.form
	form.again = 0.9
	foe().set_physics_process(false)
	foe().position = spot+Vector2(3000,0)
	await tap("special",3)
	assert(form.prey == null and (form.held >= 0 or hero.attack.bound()))
	await frames(60)

func guns() -> void:
	# Bajonett: Stich ohne Munition.
	await stage("gun",[Vector2(100,0)],"bayonet")
	await rush()
	await frames(3)
	assert(lost() == 72 and hero.attack.gun.shells == 2)
	await stage("dragon",[Vector2(100,0)],"bayonet")
	await rush()
	await frames(3)
	assert(lost() == 72)
	# Ruhiger Atem.
	await stage("gun",[Vector2(100,0)],"breath")
	await frames(125)
	await tap("attack")
	assert(lost() == 90)
	# Dritter Lauf: drei Schuss am Stück.
	await stage("gun",[Vector2(100,0)],"third_barrel")
	foe().set_physics_process(false)
	hero.attack.gun.shells = hero.attack.gun.capacity()
	await tap("attack",55)
	assert(hero.attack.gun.shells == 0 and lost() == 3*45)
	# Handgriff: im Feld klicken, einmal je Nachladen.
	await stage("gun",[Vector2(100,0)],"knack")
	var gun := hero.attack.gun
	gun.shells = 0
	await frames(3)
	assert(gun.reload > 0)
	while gun.ready() < 0.5:
		await frames(1)
	await tap("attack")
	assert(gun.reload <= 0 and lost() == roundi(45*1.5))
	await stage("gun",[Vector2(100,0)],"knack")
	gun.shells = 0
	await frames(3)
	await tap("attack")
	while gun.ready() < 0.5:
		await frames(1)
	await tap("attack")
	assert(gun.reload > 0 and lost() == 0)
	# Pechdrache: Strahl trifft, überhitzt, kühlt ab.
	await stage("dragon",[Vector2(150,0)])
	var form := hero.attack.form
	await tap("attack",60)
	assert(lost() >= 3*16 and form.heat > 0.9 and not form.hot)
	# Die Flammen dürfen die Zeitlupe nicht hängen lassen.
	assert(Engine.time_scale == 1.0)
	await tap("attack",120)
	assert(form.hot and not form.spraying)
	await frames(160)
	assert(not form.hot)
	# Pech klebt, Feuer steckt es an.
	await stage("dragon",[Vector2(240,0)])
	form = hero.attack.form
	await tap("special")
	await frames(40)
	assert(form.pools.size() == 1 and foe().mired > 0 and lost() == 0)
	await tap("attack",24)
	assert(form.pools[0].lit and lost() >= 45)
	# Eine abgelaufene Lache verschwindet, auch wenn das Feuer gerade auf sie überspringt.
	var watch := ErrorCount.new()
	OS.add_logger(watch)
	await stage("dragon",[Vector2(500,0)])
	form = hero.attack.form
	form.pour(spot+Vector2(100,0),88,8)
	form.pour(spot+Vector2(200,0),88,8)
	form.ignite(form.pools[0])
	form.pools[1].age = 7.95
	await frames(20)
	assert(form.pools.size() == 1 and form.pools[0].lit)
	form.pools[0].age = 10
	await frames(4)
	assert(form.pools.is_empty())
	form.pour(spot,88,8)
	assert(form.pools.size() == 1)
	OS.remove_logger(watch)
	assert(watch.count == 0)
	# Überdruck: stößt weg statt zu überhitzen.
	await stage("dragon",[Vector2(-90,0)],"overpressure")
	await tap("attack",175)
	assert(not hero.attack.form.hot and lost() == 40 and foe().position.x < spot.x-120)
	# Pechspur.
	await stage("dragon",[Vector2(500,0)],"pitch_trail")
	await tap("dash")
	await frames(14)
	assert(hero.attack.form.pools.size() >= 2)

func doors() -> void:
	# Mauerbrecher: Der Nachbar fällt mit.
	await stage("door",[Vector2(100,0),Vector2(100,90)],"wallbreaker")
	hero.attack.forge.slammed(foe(0))
	assert(lost(1) == 20 and lost(0) == 0 and foe(1).push.length() > 300)
	# Hausrecht: Der Sturmlauf wirft Geschosse zurück.
	for id: String in ["door","turnstile"]:
		await stage(id,[Vector2(420,0)],"house_right")
		var shot := shoot(Vector2(130,0),Vector2.LEFT)
		await rush()
		await frames(14)
		assert(not is_instance_valid(shot) and hero.health.current == hero.health.maximum,id)
	# Sicherer Riegel: Der Speicher übersteht den Dash.
	for id: String in ["","latch"]:
		await stage("door",[Vector2(500,0)],id)
		Input.action_press("attack")
		await frames(30)
		hero.receive(100,-hero.facing*190)
		assert(hero.attack.door.stored == 70 and hero.health.current == hero.health.maximum)
		await tap("dash")
		Input.action_release("attack")
		assert(hero.attack.door.stored == (70 if id else 0))
		hero.health.current = hero.health.maximum
	# Kirchenglas: acht Splitter, auch hinter Elias.
	await stage("door",[Vector2(-70,-29)],"church_glass")
	Input.action_press("attack")
	await frames(46)
	Input.action_release("attack")
	await frames(24)
	assert(lost() == 18)
	# Drehtür: nimmt Gegner und Geschosse mit, wirft sie nach vorn.
	await stage("turnstile",[Vector2(100,0),Vector2(-100,20),Vector2(330,0)])
	var shot := shoot(Vector2(-140,-30),Vector2.RIGHT)
	Input.action_press("special")
	await frames(30)
	var form := hero.attack.form
	assert(form.guests.size() == 2 and form.shots == 1 and not is_instance_valid(shot) and lost(0) > 0)
	assert(is_equal_approx(hero.attack.pace(),0.55) and foe(0).position.distance_to(hero.position) < 110)
	Input.action_release("special")
	await frames(3)
	assert(form.held < 0 and foe(1).position.x > spot.x and foe(1).push.x > 500)
	await stage("turnstile",[Vector2(90,0)])
	form = hero.attack.form
	Input.action_press("special")
	await frames(20)
	await tap("dash")
	assert(form.held < 0 and form.guests.is_empty())
	# Stirbt ein Mitfahrer, wird sein Platz ohne Fehler frei.
	var watch := ErrorCount.new()
	OS.add_logger(watch)
	await stage("turnstile",[Vector2(90,0),Vector2(500,0)])
	form = hero.attack.form
	Input.action_press("special")
	await frames(20)
	assert(form.guests.size() == 1)
	foe().health.current = 1
	await frames(30)
	assert(form.held >= 0 and form.guests.is_empty())
	Input.action_release("special")
	OS.remove_logger(watch)
	assert(watch.count == 0)
	# Karussell: acht Plätze, wer nicht mitfährt, wird angerempelt.
	var ring := []
	for i: int in 9:
		ring.append(Vector2.from_angle(i*TAU/9)*110)
	await stage("turnstile",ring,"carousel")
	Input.action_press("special")
	await frames(40)
	assert(hero.attack.form.guests.size() == 8)
	Input.action_release("special")
	await stage("turnstile",[Vector2(90,0),Vector2(0,110)],"carousel")
	foe(1).health.elite = true
	Input.action_press("special")
	await frames(60)
	Input.action_release("special")
	assert(lost(1) >= 18)
	await stage("turnstile",[Vector2(500,0)],"free_ride")
	Input.action_press("special")
	await frames(4)
	assert(hero.attack.pace() > 1)
	Input.action_release("special")

# Raumwechsel mitten im Angriff und Sprünge über den Rand.
func seams() -> void:
	for id: String in GameState.FORMS:
		await stage(id,[Vector2(80,0)])
		Input.action_press("special")
		await frames(16)
		hero.attack.refresh()
		Input.action_release("special")
		await frames(2)
		assert(not hero.attack.bound() and hero.attack.form.stance() == "" and is_equal_approx(hero.attack.pace(),1.0))
	await stage("vane",[Vector2(500,0)])
	for i: int in 16:
		var to := Footing.furthest(hero,spot,spot+Vector2.from_angle(i*TAU/16)*2000)
		assert(room.layout.contains(to) and Footing.open(hero,to))
	# Tod mitten im Strahl: nichts bleibt hängen.
	await stage("dragon",[Vector2(80,0)])
	Input.action_press("attack")
	await frames(8)
	hero.health.immune = 0
	hero.receive(9999999,Vector2.ZERO)
	Input.action_release("attack")
	await frames(6)
	await get_tree().process_frame
	await get_tree().process_frame
	assert(hero.get_parent().get_children().filter(func(n: Node) -> bool: return n is FormFx and not n.is_queued_for_deletion()).is_empty())
