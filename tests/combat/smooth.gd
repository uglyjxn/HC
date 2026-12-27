extends Node

# Flüssiges Spielgefühl: Bewegung zwischen den Physikschritten, Trefferpause nur für die Beteiligten,
# Dash bricht alles ab, An- und Auslaufen, Drehen über Zwischenrichtungen, gemerkte Tasten, Gang durch die Tür.
func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func tap(key: String) -> void:
	Input.action_press(key)
	await frames(2)
	Input.action_release(key)

func _ready() -> void:
	SaveManager.path = "res://.godot/test_smooth_%d.json" % OS.get_process_id()
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = true
	var room: OldTown = main.get_node("Room")
	var hero: Hunter = room.hero
	var sprite: HunterSprite = hero.get_node("Sprite")
	await frames(3)
	for foe: Revenant in room.enemies.duplicate():
		room.enemies.erase(foe)
		foe.queue_free()
	room.delay = 0
	room.wave = 99
	RunManager.cleared = false
	hero.health.invincible = true
	hero.facing = Vector2.RIGHT
	var home := hero.position
	await frames(20)
	# Anlauf und Ausrollen.
	Input.action_press("move_up")
	await frames(3)
	assert(hero.velocity.length() > 20 and hero.velocity.length() < hero.stats.speed*0.8)
	await frames(8)
	assert(is_equal_approx(hero.velocity.length(),hero.stats.speed))
	# Zwischenbilder: Die sichtbare Lage liegt nie weiter weg als ein Schritt und bewegt sich öfter als die Physik.
	var spots := {}
	var ticks := Engine.get_physics_frames()
	while Engine.get_physics_frames() < ticks+20:
		assert(hero.seen().distance_to(hero.position) <= hero.stats.speed/60.0+0.1)
		spots[hero.seen().snappedf(0.01)] = true
		await get_tree().process_frame
	if Engine.get_frames_per_second() > 90 or DisplayServer.get_name() == "headless":
		assert(spots.size() > 25)
	Input.action_release("move_up")
	await frames(3)
	assert(hero.velocity.length() > 10)
	await frames(8)
	assert(hero.velocity.length() < 1)
	# Weg des Dashs: nahezu wie vorher, danach kein langes Rutschen.
	hero.position = home
	hero.settle()
	var from := hero.position
	await tap("dash")
	await frames(24)
	var way := hero.position.distance_to(from)
	assert(way > 125 and way < 165 and hero.velocity.length() < 1)
	# Drehen: eine halbe Drehung geht über die Zwischenrichtungen.
	hero.position = home
	await frames(20)
	var seen: Array[int] = []
	for i: int in 30:
		if seen.is_empty() or seen[-1] != sprite.direction:
			seen.append(sprite.direction)
		if i == 2:
			hero.facing = -hero.facing
		await frames(1)
	assert(seen.size() == 5)
	# Leichter Treffer: Der Getroffene steht, der andere läuft weiter, die Uhr auch.
	var foe := room.spawn("revenant",home+Vector2(200,0))
	var other := room.spawn("revenant",home+Vector2(0,-120))
	foe.health.setup(500)
	other.health.setup(500)
	await frames(50)
	foe.stagger(9)
	other.stagger(9)
	foe.receive(5,Vector2(90,0))
	assert(foe.hold > 0 and other.hold <= 0 and main.stop == 0 and Engine.time_scale == 1.0)
	var at := foe.position
	await frames(2)
	assert(foe.position == at)
	await frames(6)
	assert(foe.hold <= 0 and foe.position.x > at.x)
	# Ein Dash bricht die Trefferpause und auch das Spezial ab.
	hero.freeze(0.5)
	await tap("dash")
	assert(hero.hold <= 0 and hero.dash.remaining > 0)
	await frames(60)
	await tap("special")
	await frames(20)
	assert(sprite.action == "special")
	await tap("dash")
	await frames(2)
	assert(sprite.action == "dash")
	await frames(60)
	# Tasten in der Trefferpause gehen nicht verloren.
	hero.freeze(0.12)
	hero.ammo = Hunter.MAX_AMMO
	await tap("cast")
	assert(hero.ammo == Hunter.MAX_AMMO)
	await frames(10)
	assert(hero.ammo == Hunter.MAX_AMMO-1)
	await frames(60)
	# Durch die Tür: Es wird dunkel, dann läuft Elias im nächsten Raum ein Stück herein.
	for one: Revenant in room.enemies.duplicate():
		one.receive(9999,Vector2.ZERO)
	# Zeitlupe des letzten Treffers in Echtzeit, danach liegt die Auswahl bereit.
	while main.stop > 0 or main.slow > 0:
		await get_tree().process_frame
	await frames(20)
	room.take_reward()
	while not room.build.choices.is_empty():
		room.build.equip(room.build.choices[0],true)
	get_tree().paused = false
	await frames(3)
	var here := RunManager.current
	hero.position = room.doors[0].position+Vector2(0,50)
	await tap("interact")
	assert(RunManager.current == here and hero.guiding)
	await frames(12)
	assert(room.dimness() > 0.5)
	await frames(6)
	assert(RunManager.current != here)
	var start: Vector2 = room.layout.get_node("PlayerStart").position
	await frames(22)
	assert(room.dimness() == 0 and not hero.guiding and hero.position.distance_to(start) > 15 and hero.position.distance_to(start) < 70)
	print("PASS: interpolation hold run dash turn buffer door")
	get_tree().quit()
