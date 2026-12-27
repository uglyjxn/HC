class_name EnemyProjectile
extends Area2D

var direction: Vector2
var damage: int
var distance := 670.0
var consumed := false
var town: OldTown
var shooter := ""

func launch(source: Revenant, heading: Vector2) -> void:
	town = source.build.town if source.build else null
	shooter = source.id
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	position = source.position
	reset_physics_interpolation()
	direction = heading
	damage = roundi(source.data.damage*source.weakness())
	collision_layer = 2048
	collision_mask = 9
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 8
	shape.shape = circle
	add_child(shape)
	body_entered.connect(func(_body: Node2D) -> void: queue_free())
	area_entered.connect(contact)

func contact(area: Area2D) -> void:
	if consumed or not area is HurtboxComponent or (town and RunManager.cleared):
		return
	consumed = true
	if shooter and area.get_parent() is Hunter:
		RunManager.slayer = shooter
	(area.get_parent() as Fighter).receive(damage,direction*124)
	queue_free()

func _physics_process(dt: float) -> void:
	if town:
		dt *= town.build.executor.pace()
	dt *= Tuning.value("shots")
	position += direction*315*dt
	distance -= 315*dt
	if distance <= 0 or (town and RunManager.cleared):
		queue_free()

func _draw() -> void:
	draw_set_transform(Vector2.ZERO,direction.angle())
	draw_colored_polygon(PackedVector2Array([Vector2(-54,0),Vector2(-6,-8),Vector2(8,0),Vector2(-6,8)]),Color("ee174599"))
	draw_line(Vector2(-28,0),Vector2.ZERO,Color("ff882d"),3)
	draw_circle(Vector2.ZERO,15,Color("ff334958"))
	draw_circle(Vector2.ZERO,10,Color("370f2b"))
	draw_circle(Vector2.ZERO,7,Color("ff5465"))
	draw_circle(Vector2.ZERO,3,Color("fff0b0"))
