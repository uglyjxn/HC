class_name Revenant
extends Fighter

enum State { IDLE, CHASE, TELEGRAPH, ATTACK, STUNNED, DEAD }
@export var data: EnemyData
var state := State.IDLE
var timer := 0.8
var paths: AStarGrid2D
var target: Hunter
var preview: HitboxComponent

func _ready() -> void:
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	health.died.connect(die)

func cancel_preview() -> void:
	if is_instance_valid(preview):
		preview.queue_free()
		preview = null

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

func stagger(duration: float) -> void:
	cancel_preview()
	state = State.STUNNED
	timer = duration

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	timer -= dt
	var motion := Vector2.ZERO
	match state:
		State.IDLE, State.STUNNED, State.ATTACK:
			if timer <= 0:
				state = State.CHASE
		State.CHASE:
			facing = global_position.direction_to(target.global_position)
			if global_position.distance_to(target.global_position) < data.reach - 18:
				state = State.TELEGRAPH
				timer = data.warning
				preview = HitboxComponent.create(self, facing, data.reach, 105, 0, 0, true)
			else:
				motion = pursuit() * stats.speed
		State.TELEGRAPH:
			if timer <= 0:
				cancel_preview()
				HitboxComponent.create(self, facing, data.reach, 105, data.damage, 190)
				state = State.ATTACK
				timer = 0.54
	travel(motion, dt)
	if is_instance_valid(preview):
		preview.global_position = global_position

func pursuit() -> Vector2:
	# Freie Sicht erlaubt direkte Verfolgung ohne Rasterbewegung.
	if paths == null:
		return facing
	var blocked := false
	for offset: int in [-15,0,15]:
		var shift := facing.orthogonal() * offset
		var ray := PhysicsRayQueryParameters2D.create(global_position + shift, target.global_position + shift, 1)
		if not get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
			blocked = true
			break
	if not blocked:
		return facing
	var start := Vector2i((global_position / paths.cell_size).round())
	var goal := Vector2i((target.global_position / paths.cell_size).round())
	if paths.is_point_solid(start):
		for neighbor: Vector2i in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			if not paths.is_point_solid(start + neighbor):
				start += neighbor
				break
	var route := paths.get_point_path(start, goal, true)
	for point: Vector2 in route:
		if global_position.distance_to(point) > 12:
			return global_position.direction_to(point)
	return facing