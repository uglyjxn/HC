extends "res://tools/capture_hits.gd"

# Waffenformen und Augments in Aktion: <godot> --path . --write-movie film.avi --fixed-fps 60 res://tools/capture_forms.tscn -- <name>
# Formen: pair, vane, dragon, turnstile. Augments: sabre, spear, gun, door, forged, hops.
var origin := Vector2.ZERO
var facing_foe := false

func _physics_process(dt: float) -> void:
	if runner and is_instance_valid(hero) and is_instance_valid(room):
		if facing_foe:
			var best: Revenant
			for foe: Revenant in room.enemies:
				if foe.health.current > 0 and (best == null or foe.position.distance_to(hero.position) < best.position.distance_to(hero.position)): best = foe
			if best: hero.facing = hero.position.direction_to(best.position)
		elif target != Vector2.INF: hero.facing = hero.position.direction_to(target)

func look(x: float, y := 0.0) -> void: target = hero.position+Vector2(x,y)
func hold(action: String, count: int) -> void:
	Input.action_press(action)
	await wait(count)
	Input.action_release(action)
func combo(count: int, gap: int) -> void:
	for i: int in count: await press("attack",gap-4)
func walk(way: Vector2, count: int) -> void:
	var keys := {"move_left":-way.x,"move_right":way.x,"move_up":-way.y,"move_down":way.y}
	for key: String in keys:
		if keys[key] > 0.3: Input.action_press(key)
	await wait(count)
	for key: String in keys: Input.action_release(key)
func hoard(places: Array, life := 300, kinds := ["revenant","grave_guard","revenant","will_o_wisp"], still := 20.0) -> void:
	for foe: Revenant in room.enemies.duplicate():
		room.enemies.erase(foe)
		foe.queue_free()
	for i: int in places.size():
		var foe := room.spawn(kinds[i % kinds.size()],origin+places[i],false)
		foe.health.setup(life,0,false)
		foe.facing = foe.position.direction_to(hero.position)
		if still > 0: foe.stagger(still)
	RunManager.cleared = false
func home() -> void:
	hero.position = origin
	hero.push = Vector2.ZERO

func wear(id: String, augment := "") -> void:
	room.build.active.clear()
	room.build.rebuild()
	hero.attack.weapon = GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
	hero.attack.refresh()
	hero.attack.cooldown = 0
	home()
	look(400)
	if augment:
		room.build.equip(room.build.make_entry(load("res://data/augments/%s.tres" % augment)))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	var form: String = OS.get_cmdline_user_args()[0]
	seed(11)
	HitFeel.fixed = 1.0/60.0
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	get_tree().change_scene_to_file("res://scenes/main/old_town.tscn")
	await get_tree().scene_changed
	room = get_tree().current_scene.get_node("Room")
	hero = room.hero
	hero.stats.crit = 0
	hero.health.setup(400)
	RunManager.current.bonus = ""
	room.skip()
	room.build.choices.clear()
	get_tree().paused = false
	for layer: Node in get_tree().current_scene.get_children():
		if layer is BuildMenu: layer.close()
		elif layer is Banner: layer.hide()
	RunManager.cleared = false
	room.wave = 99
	room.delay = 0
	origin = open_spot()
	home()
	if form not in ["forged","hops","gait","gait_old"]:
		wear(form)
	get_tree().current_scene.view.snap()
	look(400,60)
	await wait(30)
	print("MARK start ",Engine.get_process_frames())
	await call(form)
	await wait(35)
	print("MARK end ",Engine.get_process_frames())
	get_tree().quit()

func pair() -> void:
	hoard([Vector2(110,10),Vector2(150,85),Vector2(270,-60),Vector2(300,110),Vector2(-170,60),Vector2(60,-150)],420)
	await wait(24)
	await hold("attack",165)
	await wait(8)
	await press("special",80)
	facing_foe = true
	await hold("attack",50)

func vane() -> void:
	hoard([Vector2(135,10),Vector2(170,70)],600)
	await wait(20)
	await combo(3,21)
	await wait(12)
	home()
	look(400,30)
	hoard([Vector2(135,10),Vector2(170,70),Vector2(400,0),Vector2(440,75),Vector2(350,80)],300)
	await hold("special",44)
	await wait(55)
	look(-400,-20)
	await hold("special",27)
	await wait(65)

func dragon() -> void:
	hoard([Vector2(190,0),Vector2(270,60),Vector2(250,-60),Vector2(330,10)],420)
	await wait(18)
	look(400,-90)
	await press("special",30)
	look(400,120)
	await press("special",34)
	look(400,-90)
	Input.action_press("attack")
	await wait(45)
	for i: int in 40:
		target = hero.position+Vector2(400,-90+i*5)
		await wait(1)
	await wait(50)
	Input.action_release("attack")
	await wait(40)

func turnstile() -> void:
	hoard([Vector2(120,10),Vector2(60,110),Vector2(-90,-90),Vector2(-120,50)],420,["revenant","grave_guard","revenant"])
	await wait(18)
	await combo(1,34)
	Input.action_press("special")
	await wait(20)
	for i: int in 3:
		var shot := EnemyProjectile.new()
		hero.get_parent().add_child(shot)
		shot.launch(room.enemies[0],Vector2.LEFT.rotated(-0.25+i*0.25))
		shot.position = hero.position+Vector2(420+i*30,-90+i*90)
	await wait(75)
	Input.action_release("special")
	await wait(75)

func sabre() -> void:
	wear("sabre","headsman")
	hoard([Vector2(240,0),Vector2(260,80)],300)
	await wait(20)
	await hold("special",60)
	await wait(60)
	wear("sabre","gyre")
	hoard([Vector2(90,0),Vector2(-90,20),Vector2(20,100)],500)
	await combo(5,22)
	await wait(40)

func spear() -> void:
	wear("spear","rope")
	hoard([Vector2(360,0),Vector2(380,90)],400)
	await wait(20)
	await press("special",30)
	await press("special",60)
	wear("spear","barb")
	hoard([Vector2(330,0)],400)
	await wait(20)
	await press("special",30)
	await press("special",70)
	wear("spear","skewer")
	hoard([Vector2(110,0),Vector2(190,10)],400)
	await combo(3,24)
	await wait(50)

func gun() -> void:
	wear("gun","bayonet")
	hoard([Vector2(230,0),Vector2(300,40)],400)
	await wait(20)
	for i: int in 2:
		Input.action_press("move_right")
		await press("dash",8)
		await press("attack",40)
		Input.action_release("move_right")
	wear("gun","knack")
	hoard([Vector2(280,0)],600)
	await combo(2,26)
	while hero.attack.gun.reload > 0 and hero.attack.gun.ready() < 0.5:
		await wait(1)
	await press("attack",50)

func door() -> void:
	wear("door","house_right")
	hoard([Vector2(330,0),Vector2(360,70)],400)
	await wait(20)
	for i: int in 3:
		var shot := EnemyProjectile.new()
		hero.get_parent().add_child(shot)
		shot.launch(room.enemies[0],Vector2.LEFT)
		shot.position = hero.position+Vector2(300+i*25,-50+i*50)
	Input.action_press("move_right")
	await press("dash",8)
	Input.action_release("move_right")
	await press("attack",70)
	wear("door","church_glass")
	hoard([Vector2(260,-60),Vector2(300,60)],400)
	await hold("attack",80)
	await wait(60)

func forged() -> void:
	wear("pair","last_waltz")
	hoard([Vector2(90,0),Vector2(110,80),Vector2(-90,40)],500)
	await hold("attack",150)
	wear("vane","plunge")
	hoard([Vector2(210,0),Vector2(260,60)],500)
	await hold("special",60)
	await wait(50)
	wear("dragon","overpressure")
	hoard([Vector2(130,0),Vector2(-100,30),Vector2(150,80)],700)
	await hold("attack",190)
	wear("dragon","pitch_trail")
	hoard([Vector2(300,0),Vector2(330,60)],400)
	Input.action_press("move_left")
	await press("dash",24)
	Input.action_release("move_left")
	await hold("attack",70)
	wear("turnstile","carousel")
	hoard([Vector2(100,0),Vector2(-100,40),Vector2(40,110)],700)
	await hold("special",110)
	await wait(60)

# Stiche der Silberlanze, dann der Dreisprung: Nur der erste Sprung wird gezielt.
func hops() -> void:
	wear("spear")
	hoard([Vector2(165,0),Vector2(195,55)],600)
	await combo(3,24)
	await wait(20)
	wear("vane","skip_jump")
	hoard([Vector2(300,20),Vector2(60,-190),Vector2(-190,90)],500)
	look(300,20)
	await hold("special",24)
	look(4000,20)
	for i: int in 2:
		await wait(48)
		await press("special",4)
	await wait(50)
