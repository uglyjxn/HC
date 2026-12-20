class_name OldTown
extends "res://scripts/rooms/arena.gd"

signal completed
const LAYOUTS := [
	preload("res://scenes/rooms/old_town/alley.tscn"),
	preload("res://scenes/rooms/old_town/court.tscn"),
	preload("res://scenes/rooms/old_town/market.tscn")
]
var layout: Node2D
var doors: Array[TownDoor] = []
var enemies: Array[Revenant] = []
var warnings: Array[Line2D] = []
var build := BuildManager.new()
var wave := 0
var delay := 0.0
var lamp: GasLamp

func _ready() -> void:
	RunManager.begin()
	hero = PLAYER.instantiate()
	$Entities.add_child(hero)
	GameState.apply_to(hero)
	add_child(build)
	build.setup(self)
	enter()

func enter() -> void:
	build.executor.reset_room()
	if layout:
		layout.free()
		for child: Node in $Entities.get_children():
			if child != hero:
				child.free()
	doors.clear()
	enemies.clear()
	layout = LAYOUTS[RunManager.current.layout].instantiate()
	add_child(layout)
	move_child(layout,0)
	var edge: float = layout.get_node("Edge").position.x
	var bounds: Array[Rect2] = [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,edge,570),Rect2(1280-edge,80,edge,570)]
	for marker: Node in layout.get_children():
		if marker.name.begins_with("Block"):
			bounds.append(Rect2(marker.position - Vector2(68,28),Vector2(136,56)))
	build_walls(layout,bounds)
	hero.position = layout.get_node("PlayerStart").position
	hero.push = Vector2.ZERO
	hero.ammo = hero.max_ammo
	hero.dash.remaining = 0
	hero.dash.window = 0
	hero.attack.windup = 0
	hero.attack.buffer = 0
	hero.attack.combo = 0
	var exits := RunManager.current.exits
	for i: int in exits.size():
		var door := TownDoor.new()
		door.target = exits[i]
		var slot := i if exits.size() == 3 else (1 if exits.size() == 1 else i*2)
		door.position = layout.get_node("Door%d" % slot).position
		layout.add_child(door)
		doors.append(door)
	lamp = GasLamp.new()
	lamp.position = layout.get_node("Lamp").position
	layout.add_child(lamp)
	wave = 0
	announce(0.8)

func announce(seconds: float) -> void:
	delay = seconds
	for slot: int in RunManager.current.waves[wave]:
		var ring := Line2D.new()
		ring.position = layout.get_node("Spawn%d" % slot).position
		ring.default_color = Color("ef8169")
		ring.width = 3
		ring.closed = true
		for i: int in 24:
			ring.add_point(Vector2.from_angle(i * TAU / 24) * 25)
		layout.add_child(ring)
		warnings.append(ring)

func clear_warnings() -> void:
	for ring: Line2D in warnings:
		ring.queue_free()
	warnings.clear()

func spawn_wave() -> void:
	clear_warnings()
	var slots := RunManager.current.waves[wave]
	wave += 1
	for slot: int in slots:
		var enemy := ENEMY.instantiate() as Revenant
		if not GameState.bells.is_empty():
			enemy.data = enemy.data.duplicate() as EnemyData
			if "hunger" in GameState.bells:
				enemy.data.damage = roundi(enemy.data.damage*1.2)
			if "iron" in GameState.bells:
				enemy.data.armor += 20
			if "wrath" in GameState.bells and doors.is_empty():
				enemy.data.warning *= 0.75
		enemy.position = layout.get_node("Spawn%d" % slot).position
		enemy.target = hero
		enemy.paths = paths
		$Entities.add_child(enemy)
		enemy.build = build
		enemy.health.setup(roundi(enemy.data.life*build.multiplier("enemy_hp")),enemy.data.armor,enemy.data.elite)
		enemies.append(enemy)
		enemy.health.died.connect(on_kill.bind(enemy))
	foe = enemies.front()

func on_kill(enemy: Revenant) -> void:
	enemies.erase(enemy)
	build.executor.killed(enemy)
	if RunManager.cleared:
		return
	if not enemies.is_empty():
		foe = enemies.front()
		return
	foe = null
	if wave < RunManager.current.waves.size():
		announce(1.15)
	else:
		finish_room()

func finish_room() -> void:
	if RunManager.cleared or hero.health.current <= 0:
		return
	clear_warnings()
	RunManager.claim(hero)
	delay = 0
	lamp.hide()
	for door: TownDoor in doors:
		door.unlocked = true
		door.queue_redraw()
	if not doors.is_empty():
		build.offer(RunManager.current.bonus)
	else:
		completed.emit()

func skip() -> void:
	if RunManager.cleared:
		return
	for enemy: Revenant in enemies:
		enemy.cancel_preview()
		enemy.queue_free()
	enemies.clear()
	foe = null
	finish_room()

func _physics_process(dt: float) -> void:
	if hero.health.current <= 0:
		return
	if RunManager.expired:
		return
	if "short" in GameState.bells:
		RunManager.remaining = maxf(0,RunManager.remaining-dt)
		if RunManager.remaining <= 0:
			RunManager.expired = true
			EventBus.finished.emit()
			return
	if not build.choices.is_empty():
		return
	if RunManager.cleared:
		for door: TownDoor in doors:
			door.near = hero.position.distance_to(door.position) < 88
			door.queue_redraw()
			if door.near and Input.is_action_just_pressed("interact") and RunManager.advance(door.target):
				enter()
				return
	elif delay > 0:
		delay -= dt
		for ring: Line2D in warnings:
			ring.scale = Vector2.ONE * (0.8 + delay * 0.6)
		if delay <= 0:
			spawn_wave()
	else:
		lamp.tick(dt,hero)