class_name Revenant
extends Fighter

# Ein Boss beginnt seinen nächsten Akt.
signal act_changed(act: int)

# Nur Schützen weichen nach dem Angriff zurück. Stürmer und Springer bleiben dran.
const RANGED: Array[String] = ["shot","fan","summon","spiral","blasts","swarm"]
enum State { IDLE, CHASE, TELEGRAPH, ATTACK, STUNNED, DEAD }
@export var data: EnemyData
var state := State.IDLE
var timer := 0.8
var paths: AStarGrid2D
var target: Hunter
var pattern := AttackPattern.new()
var minion := false
# So lange ist ein großer Boss zwischen zwei Akten unverwundbar.
const TURN := 1.7

func _ready() -> void:
	if data.brain:
		pattern = data.brain.new()
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	health.died.connect(die)

func cancel_preview() -> void:
	pattern.clear()

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

# Aktwechsel: Severin löst sich auf, steht wieder in der Mitte des Tors und schiebt Elias zurück.
func turn(act: int) -> void:
	act_changed.emit(act)
	if build and data.barks.size() > 1:
		build.town.bark.emit(data.barks[1])
	if data.third.is_empty():
		return
	cancel_preview()
	state = State.IDLE
	timer = TURN
	push = Vector2.ZERO
	health.immune = TURN
	if build:
		position = build.town.layout.get_node("Station").position
	for shot: Node in get_parent().get_children():
		if shot is EnemyProjectile:
			shot.queue_free()
	preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ffc861"),260,.9)
	if position.distance_to(target.position) < 230:
		target.push = position.direction_to(target.position)*620

func fall() -> void:
	if data.second.is_empty():
		super.fall()

func stagger(duration: float) -> void:
	if not data.second.is_empty():
		push *= 0.1
		return
	cancel_preview()
	# Ein kurzer Treffer verkürzt keine längere Betäubung.
	timer = maxf(timer,duration) if state == State.STUNNED else duration
	state = State.STUNNED

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	pattern.update_phase(self)
	var pace := build.executor.pace(self) if build else 1.0
	if pace == 0:
		travel(Vector2.ZERO,dt)
		return
	timer -= dt*pace
	var motion := Vector2.ZERO
	match state:
		State.IDLE, State.STUNNED:
			if timer <= 0:
				state = State.CHASE
		State.ATTACK:
			motion = pattern.advance(self,dt*pace)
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
			# Totenstille: geschwächte, frostige Gegner holen langsamer aus.
			if build and build.stat("hush") > 0 and status.count(&"weak") and status.count(&"frost"):
				timer += dt*pace*(1.0-1.0/build.multiplier("hush"))
			if timer <= 0:
				state = State.ATTACK
				timer = 0.54 if data.reach < 200 else 1.15
				pattern.execute(self)
	if state == State.ATTACK and data.second.is_empty() and data.reach > 200 and pattern.kind in RANGED and position.distance_to(target.position) < 225:
		motion = -facing*stats.speed
	travel(motion*pace,dt)

func pursuit() -> Vector2:
	return steer(self,target.global_position,paths,facing)

# Weg zum Ziel, auch für verbündete Wiedergänger.
static func steer(body: Node2D, to: Vector2, paths: AStarGrid2D, facing: Vector2) -> Vector2:
	# Freie Sicht erlaubt direkte Verfolgung ohne Rasterbewegung.
	if paths == null:
		return facing
	var blocked := false
	for offset: int in [-15,0,15]:
		var shift := facing.orthogonal() * offset
		# Abgründe zählen für den Weg als Hindernis, nicht für die Sicht.
		var ray := PhysicsRayQueryParameters2D.create(body.global_position + shift, to + shift, 1 | AbyssPit.LAYER)
		if not body.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
			blocked = true
			break
	if not blocked:
		return facing
	var start := Vector2i((body.global_position / paths.cell_size).round())
	var goal := Vector2i((to / paths.cell_size).round())
	if paths.is_point_solid(start):
		for neighbor: Vector2i in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			if not paths.is_point_solid(start + neighbor):
				start += neighbor
				break
	if not paths.is_in_boundsv(start) or not paths.is_in_boundsv(goal):
		return facing
	var route := paths.get_point_path(start, goal, true)
	for point: Vector2 in route:
		if body.global_position.distance_to(point) > 12:
			return body.global_position.direction_to(point)
	return facing