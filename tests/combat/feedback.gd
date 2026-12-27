extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	add_child(main)
	var room: Node = main.get_node("Room")
	var hero: Hunter = room.hero
	var foe: Revenant = room.foe
	hero.stats.crit = 0
	foe.position = hero.position + Vector2(125,0)
	foe.health.setup(200)
	await frames(3)
	Input.action_press("cast")
	await frames(2)
	Input.action_release("cast")
	await frames(30)
	assert(hero.ammo == 1 and foe.status.count(&"mark") == 1)
	assert(foe.position.distance_to(hero.position) < 100)
	assert(foe.health.current == 175)
	foe.receive(20,Vector2.ZERO)
	assert(foe.health.current == 152 and main.shake > 0)
	# Ein leichter Treffer hält nur den Getroffenen an, nicht das Spiel.
	assert(foe.hold > 0 and main.stop == 0)
	await frames(1)
	assert(is_equal_approx(Engine.time_scale,1.0) and not get_tree().paused)
	await frames(16)
	assert(foe.hold <= 0 and main.shake == 0)
	foe.stagger(8)
	await frames(310)
	assert(foe.status.count(&"mark") == 0)
	assert(hero.ammo == 2)
	hero.position = Vector2(1040,365)
	foe.position = Vector2(1150,365)
	foe.health.setup(100)
	Input.action_press("special")
	await frames(2)
	Input.action_release("special")
	await frames(48)
	assert(foe.health.current == 45)
	var event := InputEventKey.new()
	event.physical_keycode = KEY_F1
	event.pressed = true
	main._input(event)
	assert(main.menu.visible and get_tree().paused)
	main._input(event)
	assert(not main.menu.visible and not get_tree().paused)
	hero.position = Vector2(160,365)
	hero.facing = Vector2.LEFT
	Input.action_press("cast")
	await frames(2)
	Input.action_release("cast")
	await frames(30)
	assert(hero.ammo == 1)
	# Auch ein Fehlwurf lädt von selbst nach.
	await frames(170)
	assert(hero.ammo == 2)
	hero.position = Vector2(460,205)
	foe.position = Vector2(820,205)
	foe.stagger(0.1)
	await frames(385)
	assert(foe.position.distance_to(hero.position) < 100)
	# Blickrichtung kommt nur von Maus/Stick: WASD ändert den Schritt, aber nie facing oder die Richtung des Clips.
	foe.stagger(30)
	hero.position = Vector2(460,365)
	hero.facing = Vector2.RIGHT
	await frames(40)
	# Jeden Clipwechsel mitschreiben: Headless laufen viele Bilder pro Physik-Schritt, kurze Dreher fielen sonst nicht auf.
	var sprite: AnimatedSprite2D = hero.get_node("Sprite")
	var seen: Array[String] = []
	sprite.animation_changed.connect(func() -> void: seen.append(String(sprite.animation)))
	var steps := {"move_left":"run_back_E","move_right":"run_E","move_up":"run_l90_E","move_down":"run_r90_E"}
	for key: String in steps:
		Input.action_press(key)
		await frames(12)
		assert(hero.facing == Vector2.RIGHT and String(sprite.animation) == steps[key], "Falscher Schritt: " + sprite.animation)
		Input.action_release(key)
	for clip: String in seen:
		assert(clip.ends_with("_E"), "WASD dreht die Figur: " + clip)
	print("PASS: navigation bolt mark timeout pickup wall slam hitstop shake F1")
	get_tree().quit()