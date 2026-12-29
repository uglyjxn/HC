extends Node

# Bockbüchse: Schrot nah und fern, Nachladen, gezielte Vollkugel, Dash-Schuss.
var hero: Hunter
var foe: Revenant

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func tap(action: String, hold := 2) -> void:
	Input.action_press(action)
	await frames(hold)
	Input.action_release(action)

func reset(distance: float) -> void:
	hero.push = Vector2.ZERO
	hero.position = Vector2(300,365)
	hero.facing = Vector2.RIGHT
	foe.push = Vector2.ZERO
	foe.position = hero.position + Vector2(distance,0)
	foe.health.setup(400)
	foe.stagger(20)
	hero.attack.gun.shells = DoubleGun.SHELLS
	hero.attack.gun.reload = 0
	hero.attack.cooldown = 0
	hero.attack.buffer = 0
	await frames(1)

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	hero = main.get_node("Room").hero
	foe = main.get_node("Room").foe
	hero.stats.crit = 0
	hero.attack.weapon = load(GameState.WEAPONS["gun"])
	var gun := hero.attack.gun
	var sprite: AnimatedSprite2D = hero.get_node("Sprite")
	await frames(4)
	await get_tree().process_frame
	await get_tree().process_frame
	for clip: String in ["idle","run","dash","hit","death","cast","ultimate","shoot","aim","slug","reload","dash_shot"]:
		for direction: String in HunterSprite.DIRECTIONS:
			assert(sprite.sprite_frames.has_animation(clip+"_"+direction))
	# Nah treffen alle fünf Kugeln mit anderthalbfachem Schaden.
	await reset(100)
	await tap("attack")
	assert(foe.health.current == 400-75 and gun.shells == 1)
	# Fern nur noch die mittleren.
	await reset(280)
	await tap("attack")
	assert(foe.health.current == 400-30)
	# Zwei Schuss, dann lädt Elias von selbst nach.
	await reset(280)
	Input.action_press("attack")
	await frames(28)
	Input.action_release("attack")
	assert(gun.shells == 0)
	await frames(24)
	assert(gun.reload > 0 and String(sprite.animation).begins_with("reload"))
	await frames(52)
	assert(gun.shells == 2 and gun.reload <= 0)
	# Kurz getippt: 64. Voll gezielt: 145. Zielen bremst.
	await reset(400)
	await tap("special")
	assert(gun.aiming >= 0 and is_equal_approx(hero.attack.pace(),DoubleGun.AIM_PACE))
	await frames(24)
	assert(gun.aiming < 0 and foe.health.current >= 400-74 and foe.health.current <= 400-64)
	await reset(400)
	await tap("special",68)
	await frames(3)
	assert(foe.health.current == 400-145 and gun.shells == 1)
	# Hinter Elias trifft nichts.
	await reset(-90)
	await tap("attack")
	assert(foe.health.current == 400)
	# Dash-Schuss mit drei Kugeln und Rückstoß.
	await reset(60)
	hero.dash.window = 0.3
	var before := hero.position.x
	hero.attack.buffer = 0.12
	await frames(2)
	assert(foe.health.current == 400-59)
	await frames(30)
	assert(before-hero.position.x > 45 and before-hero.position.x < 75)
	print("PASS: gun scatter reload slug dash recoil clips")
	get_tree().quit()
