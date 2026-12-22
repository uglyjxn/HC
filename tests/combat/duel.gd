extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	await get_tree().process_frame
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	# Der Combo-Test misst reine Simulationsschritte.
	main.hitstop_enabled = false
	var room: Node = main.get_node("Room")
	var hero: Hunter = room.hero
	var foe: Revenant = room.foe
	await frames(2)
	foe.health.setup(45, 50, true)
	foe.receive(20, Vector2.ZERO)
	assert(foe.health.current == 45 and foe.health.armor == 30 and foe.state == Revenant.State.IDLE)
	foe.receive(35, Vector2.ZERO)
	assert(foe.health.current == 40 and foe.health.armor == 0 and foe.state == Revenant.State.STUNNED)
	Input.action_press("move_right")
	await frames(5)
	Input.action_release("move_right")
	assert(hero.position.x > 365)
	foe.position = hero.position + Vector2(70,0)
	hero.stats.crit = 0
	foe.health.setup(65)
	Input.action_press("attack")
	await frames(6)
	assert(foe.health.current == 44)
	await frames(36)
	Input.action_release("attack")
	assert(not is_instance_valid(foe))
	await frames(90)
	foe = room.foe
	assert(is_instance_valid(foe))
	foe.position = hero.position - Vector2(70,0)
	Input.action_press("special")
	await frames(21)
	Input.action_release("special")
	assert(foe.health.current == 28)
	await frames(50)
	foe.position = hero.position + Vector2(85,0)
	Input.action_press("dash")
	Input.action_press("attack")
	await frames(4)
	Input.action_release("dash")
	Input.action_release("attack")
	assert(hero.dash.charges == 1 and hero.health.immune > 0 and not is_instance_valid(foe))
	await frames(100)
	assert(hero.dash.charges == 2)
	foe = room.foe
	foe.position = hero.position + Vector2(60,0)
	await frames(50)
	assert(foe.state == Revenant.State.TELEGRAPH)
	await frames(47)
	assert(hero.health.current == 86)
	await frames(620)
	assert(main.get_node("Result").visible)
	var retry := InputEventAction.new()
	retry.action = &"interact"
	retry.pressed = true
	main._unhandled_input(retry)
	await get_tree().scene_changed
	var fresh: Hunter = get_tree().current_scene.get_node("Room").hero
	assert(fresh.health.current == 100)
	print("PASS: armor movement combo special dash respawn telegraph damage death restart")
	get_tree().quit()