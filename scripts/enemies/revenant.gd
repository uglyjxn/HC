class_name Revenant
extends Fighter

enum State { IDLE, CHASE, TELEGRAPH, ATTACK, STUNNED, DEAD }
@export var data: EnemyData
var state := State.IDLE
var timer := 0.8
var paths: AStarGrid2D
var target: Hunter
var pattern := AttackPattern.new()
var minion := false

func _ready() -> void:
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	health.died.connect(die)

func cancel_preview() -> void:
	pattern.clear()

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

func fall() -> void:
	if data.second.is_empty():
		super.fall()

func stagger(duration: float) -> void:
	if not data.second.is_empty():
		push *= 0.1
		return
	cancel_preview()
	state = State.STUNNED
	timer = duration

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	pattern.update_phase(self)
	timer -= dt
	var motion := Vector2.ZERO
	match state:
		State.IDLE, State.STUNNED:
			if timer <= 0:
				state = State.CHASE
		State.ATTACK:
			motion = pattern.advance(self,dt)
			if timer <= 0:
				state = State.CHASE
		State.CHASE:
			facing = global_position.direction_to(target.global_position)
			var distance := position.distance_to(target.position)
			var ray := PhysicsRayQueryParameters2D.create(position,target.position,1)
			var visible_target := get_world_2d().direct_space_state.intersect_ray(ray).is_empty()
			if distance < pattern.range_for(self) and visible_target:
				state = State.TELEGRAPH
				timer = data.warning
				pattern.prepare(self)
			else:
				motion = pursuit() * stats.speed
		State.TELEGRAPH:
			if timer <= 0:
				state = State.ATTACK
				timer = 0.54 if data.reach < 200 else 1.15
				pattern.execute(self)
	if state == State.ATTACK and data.second.is_empty() and data.reach > 200 and position.distance_to(target.position) < 225:
		motion = -facing*stats.speed
	travel(motion,dt)

func pursuit() -> Vector2:
	# Freie Sicht erlaubt direkte Verfolgung ohne Rasterbewegung.
	if paths == null:
		return facing
	var blocked := false
	for offset: int in [-15,0,15]:
		var shift := facing.orthogonal() * offset
		# Abgründe zählen für den Weg als Hindernis, nicht für die Sicht.
		var ray := PhysicsRayQueryParameters2D.create(global_position + shift, target.global_position + shift, 1 | AbyssPit.LAYER)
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
	if not paths.is_in_boundsv(start) or not paths.is_in_boundsv(goal):
		return facing
	var route := paths.get_point_path(start, goal, true)
	for point: Vector2 in route:
		if global_position.distance_to(point) > 12:
			return global_position.direction_to(point)
	return facing