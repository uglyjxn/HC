extends Node

# Domtür: Stöße, Laden mit 30 % Schaden, Vergeltung, Abbruch durch Dash, Sturmlauf.
var hero: Hunter
var foe: Revenant

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func reset(distance: float) -> void:
	for action: String in ["attack","special","dash"]:
		Input.action_release(action)
	await frames(1)
	var door := hero.attack.door
	door.drop()
	door.rush = 0
	door.second = false
	hero.attack.cooldown = 0
	hero.attack.buffer = 0
	hero.attack.special_buffer = 0
	hero.dash.window = 0
	hero.dash.remaining = 0
	hero.push = Vector2.ZERO
	hero.position = Vector2(300,365)
	hero.facing = Vector2.RIGHT
	hero.health.setup(100)
	hero.health.immune = 0
	foe.push = Vector2.ZERO
	foe.position = hero.position + Vector2(distance,0)
	foe.health.setup(400)
	foe.stagger(20)
	await frames(1)

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	hero = main.get_node("Room").hero
	foe = main.get_node("Room").foe
	hero.stats.crit = 0
	hero.attack.weapon = load(GameState.WEAPONS["door"])
	var door := hero.attack.door
	var sprite: AnimatedSprite2D = hero.get_node("Sprite")
	await get_tree().process_frame
	await get_tree().process_frame
	for clip: String in ["idle","run","dash","hit","death","cast","ultimate","bash_a","bash_b","brace","release","charge"]:
		for direction: String in HunterSprite.DIRECTIONS:
			assert(sprite.sprite_frames.has_animation(clip+"_"+direction))
	# Der erste Stoß trifft erst nach dem Ausholen, der zweite ist stärker.
	await reset(70)
	Input.action_press("attack")
	await frames(3)
	assert(foe.health.current == 400 and door.windup > 0)
	await frames(8)
	assert(foe.health.current == 400-28)
	foe.push = Vector2.ZERO
	foe.position = hero.position + Vector2(70,0)
	await frames(26)
	Input.action_release("attack")
	assert(foe.health.current == 400-28-38)
	# Laden: 40 Schaden kommen an, Elias verliert 12, 28 werden gesammelt. Voll: 55 + 28 = 83.
	await reset(100)
	Input.action_press("special")
	await frames(4)
	assert(door.bracing >= 0 and is_equal_approx(hero.attack.pace(),CathedralDoor.PACE))
	hero.receive(40,Vector2.ZERO)
	assert(hero.health.current == 88 and door.stored == 28)
	# Während der kurzen Unverwundbarkeit wird nichts gesammelt.
	hero.receive(40,Vector2.ZERO)
	assert(hero.health.current == 88 and door.stored == 28)
	await get_tree().process_frame
	await get_tree().process_frame
	assert(String(sprite.animation).begins_with("brace"))
	await frames(74)
	Input.action_release("special")
	await frames(5)
	assert(foe.health.current == 400-83 and door.stored == 0 and door.bracing < 0)
	# Rüstung zählt erst nach der Minderung.
	await reset(300)
	hero.health.setup(100,10)
	Input.action_press("special")
	await frames(4)
	hero.receive(40,Vector2.ZERO)
	assert(hero.health.armor == 0 and hero.health.current == 98 and door.stored == 28)
	# Speicher ist gedeckelt.
	hero.health.setup(1000)
	hero.health.immune = 0
	hero.receive(500,Vector2.ZERO)
	assert(hero.health.current == 850 and door.stored == CathedralDoor.STORE)
	# Dash bricht ab und löscht den Speicher.
	Input.action_press("dash")
	await frames(3)
	assert(door.stored == 0 and door.bracing < 0)
	# Kurz getippt: schwacher Stoß.
	await reset(100)
	Input.action_press("special")
	await frames(3)
	Input.action_release("special")
	await frames(5)
	assert(foe.health.current == 400-20)
	# Ohne Laden kommt der volle Schaden an.
	await reset(300)
	hero.receive(40,Vector2.ZERO)
	assert(hero.health.current == 60 and door.stored == 0)
	# Nach 3 s löst die Tür von selbst aus.
	await reset(300)
	Input.action_press("special")
	await frames(190)
	assert(door.bracing < 0)
	# Sturmlauf schiebt den Gegner mit und stößt ihn am Ende weg.
	await reset(90)
	var before := foe.position.x
	hero.dash.window = 0.3
	hero.dash.direction = Vector2.RIGHT
	hero.attack.buffer = 0.12
	await frames(8)
	assert(foe.health.current == 400 and foe.position.x > before+30)
	await frames(10)
	assert(foe.health.current == 400-26 and door.rush <= 0)
	print("PASS: door bash brace store release dash rush clips")
	get_tree().quit()
