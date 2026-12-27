extends Node

# Treffergefühl: Trefferpause, Reaktion im Bild, fliegende Leichen, und die Segenswahl wartet den letzten Schlag ab.
func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func corpses(parent: Node) -> Array[AnimatedSprite2D]:
	var found: Array[AnimatedSprite2D] = []
	for node: Node in parent.get_children():
		if node is AnimatedSprite2D and String(node.animation).begins_with("death"):
			found.append(node)
	return found

func _ready() -> void:
	SaveManager.path = "res://.godot/test_hits_%d.json" % OS.get_process_id()
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = true
	main.shake_enabled = true
	main.shake_scale = 1.0
	var room: OldTown = main.get_node("Room")
	var hero: Hunter = room.hero
	await frames(3)
	for foe: Revenant in room.enemies.duplicate():
		room.enemies.erase(foe)
		foe.queue_free()
	room.delay = 0
	room.wave = 99
	RunManager.cleared = false
	RunManager.current.bonus = "Segen"
	var home := hero.position
	var foe := room.spawn("revenant",home+Vector2(90,0))
	var other := room.spawn("revenant",home+Vector2(0,-60))
	foe.health.setup(100)
	other.stagger(20)
	await frames(2)
	# Harter Treffer: hält an, stößt die Kamera in Schlagrichtung, biegt den Gegner.
	foe.receive(10,Vector2(570,0))
	assert(main.stop > 0.04 and main.kick.x > 5 and main.punch > 0)
	await get_tree().process_frame
	await get_tree().process_frame
	var sprite := foe.get_node("Sprite") as EnemySprite
	assert(sprite.skew > 0.05 and Engine.time_scale < 0.1)
	await frames(60)
	assert(is_equal_approx(Engine.time_scale,1.0) and is_zero_approx(sprite.skew) and main.kick.length() < 0.5)
	# Ohne Wackeln und Trefferpause bleibt alles ruhig.
	main.hitstop_enabled = false
	main.shake_enabled = false
	foe.receive(10,Vector2(570,0))
	assert(main.stop == 0 and main.shake == 0)
	main.hitstop_enabled = true
	main.shake_enabled = true
	await frames(40)
	# Die Leiche fliegt weg und landet auf begehbarem Boden.
	var at := foe.position
	var entities := foe.get_parent()
	foe.receive(500,Vector2(570,0))
	await frames(3)
	assert(corpses(entities).size() == 1 and not RunManager.cleared)
	var corpse := corpses(entities)[0]
	await frames(34)
	assert(is_instance_valid(corpse) and corpse.position.x >= at.x-1)
	var query := PhysicsPointQueryParameters2D.new()
	query.position = corpse.global_position
	query.collision_mask = 1
	assert(room.get_world_2d().direct_space_state.intersect_point(query).is_empty())
	# Letzter Gegner: erst Zeitlupe, dann liegt der Lohn da, und erst mit ihm kommt die Auswahl.
	other.receive(500,Vector2(0,-570))
	assert(RunManager.cleared and RunManager.waiting and room.build.choices.is_empty())
	assert(not main.builds.visible and not get_tree().paused and main.slow > 0)
	await frames(75)
	assert(not main.builds.visible and is_equal_approx(Engine.time_scale,1.0))
	room.take_reward()
	assert(room.build.choices.size() == 3)
	assert(main.builds.visible and get_tree().paused and is_equal_approx(Engine.time_scale,1.0))
	print("PASS: hitstop kick bend corpse savor")
	get_tree().quit()
