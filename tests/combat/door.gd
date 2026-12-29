extends Node

# Domschild: Stöße, Deckung nach vorn, Ansturm mit gesammeltem Schaden, Wurf mit Sprüngen, Sturmlauf.
var hero: Hunter
var foe: Revenant

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func click(action: String, after: int) -> void:
	Input.action_press(action)
	await frames(2)
	Input.action_release(action)
	await frames(after-2)

func reset(distance: float) -> void:
	for action: String in ["attack","special","dash"]:
		Input.action_release(action)
	await frames(1)
	var door := hero.attack.door
	door.recall()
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
	for clip: String in ["idle","run","dash","hit","death","cast","ultimate","bash_a","bash_b","brace","release","charge","throw","catch"]:
		for direction: String in HunterSprite.DIRECTIONS:
			assert(sprite.sprite_frames.has_animation(clip+"_"+direction))
	# Der erste Stoß trifft erst nach dem Ausholen, der zweite ist stärker.
	await reset(70)
	await click("attack",5)
	assert(foe.health.current == 400 and door.windup > 0)
	await frames(8)
	assert(foe.health.current == 400-36)
	foe.push = Vector2.ZERO
	foe.position = hero.position + Vector2(70,0)
	await frames(14)
	await click("attack",16)
	assert(foe.health.current == 400-36-50)
	# Halten: erst ein Stoß, dann die Deckung. Von vorn kommt nichts an, 70 % werden gesammelt.
	await reset(300)
	Input.action_press("attack")
	await frames(28)
	assert(door.bracing >= 0 and is_equal_approx(hero.attack.pace(),CathedralDoor.PACE))
	hero.receive(40,Vector2(-190,0))
	assert(hero.health.current == 100 and door.stored == 28)
	hero.receive(20,Vector2(-60,-180))
	assert(hero.health.current == 100 and door.stored == 42)
	await get_tree().process_frame
	await get_tree().process_frame
	assert(String(sprite.animation).begins_with("brace"))
	# Von hinten und ohne Richtung trifft es voll.
	hero.receive(10,Vector2(190,0))
	assert(hero.health.current == 90 and door.stored == 42)
	hero.health.immune = 0
	hero.receive(10,Vector2.ZERO)
	assert(hero.health.current == 80 and door.stored == 42)
	# Voll geladen: 72 + 42 = 114, Elias stürmt durch, der Gegner fliegt.
	await frames(66)
	foe.position = hero.position + Vector2(170,0)
	var from := hero.position.x
	Input.action_release("attack")
	await frames(3)
	assert(door.bull > 0 and door.bracing < 0 and door.stored == 0)
	hero.health.immune = 0
	hero.receive(40,Vector2(-190,0))
	assert(hero.health.current == 80)
	await frames(24)
	assert(door.bull <= 0 and foe.health.current == 400-114 and hero.position.x > from+220)
	# Speicher ist gedeckelt, ein Dash löscht ihn.
	await reset(300)
	Input.action_press("attack")
	await frames(28)
	hero.receive(500,Vector2(-190,0))
	assert(hero.health.current == 100 and door.stored == CathedralDoor.STORE)
	Input.action_press("dash")
	await frames(3)
	assert(door.stored == 0 and door.bracing < 0)
	# Kurz angehoben: Der Schild sinkt ohne Ansturm.
	await reset(300)
	Input.action_press("attack")
	while door.bracing < 0:
		await frames(1)
	Input.action_release("attack")
	await frames(3)
	assert(door.bracing < 0 and door.bull <= 0)
	# Ohne Deckung kommt der volle Schaden an.
	await reset(300)
	hero.receive(40,Vector2(-190,0))
	assert(hero.health.current == 60 and door.stored == 0)
	# Wurf: Jeder Gegner wird einmal getroffen, der Schild kehrt zurück. Bis dahin sind die Hände leer.
	await reset(150)
	var others: Array[Revenant] = []
	for at: Vector2 in [Vector2(260,-90),Vector2(330,60),Vector2(210,110),Vector2(120,130)]:
		var other: Revenant = foe.duplicate()
		foe.get_parent().add_child(other)
		other.position = hero.position+at
		other.health.setup(400)
		other.stagger(20)
		others.append(other)
	await click("special",18)
	assert(door.away() and foe.health.current == 400-24)
	await get_tree().process_frame
	await get_tree().process_frame
	Input.action_press("attack")
	await frames(4)
	Input.action_release("attack")
	assert(door.away() and door.windup <= 0 and door.bracing < 0)
	await frames(100)
	var struck := others.filter(func(other: Revenant) -> bool: return other.health.current == 400-24).size()
	assert(not door.away() and struck == ThrownShield.TARGETS-1 and foe.health.current == 400-24)
	for other: Revenant in others:
		other.queue_free()
	# Ins Leere geworfen: kommt trotzdem zurück. Ein Raumwechsel holt ihn sofort.
	await reset(-400)
	await click("special",20)
	assert(door.away())
	await get_tree().process_frame
	await get_tree().process_frame
	assert(sprite.sprite_frames == HunterSprite.BARE or String(sprite.animation).begins_with("throw"))
	await frames(90)
	assert(not door.away())
	await click("special",18)
	hero.attack.refresh()
	assert(not door.away())
	# Sturmlauf schiebt den Gegner mit und stößt ihn am Ende weg.
	await reset(90)
	var before := foe.position.x
	hero.dash.window = 0.3
	hero.dash.direction = Vector2.RIGHT
	hero.attack.buffer = 0.12
	await frames(8)
	assert(foe.health.current == 400 and foe.position.x > before+30)
	await frames(10)
	assert(foe.health.current == 400-34 and door.rush <= 0)
	print("PASS: shield bash cover store bull rush throw ricochet dash clips")
	get_tree().quit()
