class_name EnemyProjectile
extends Area2D

var direction: Vector2
var damage: int
var distance := 670.0
var consumed := false
var town: OldTown

func launch(source: Revenant, heading: Vector2) -> void:
	town = source.build.town if source.build else null
	position = source.position
	direction = heading
	damage = roundi(source.data.damage*(1.0-0.15*source.status.count(&"weak")))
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
	(area.get_parent() as Fighter).receive(damage,direction*124)
	queue_free()

func _physics_process(dt: float) -> void:
	position += direction*315*dt
	distance -= 315*dt
	if distance <= 0 or (town and RunManager.cleared):
		queue_free()

func _draw() -> void:
	draw_circle(Vector2.ZERO,11,Color("ff334978"))
	draw_circle(Vector2.ZERO,7,Color("ff5465"))
	draw_circle(Vector2.ZERO,3,Color("fff0b0"))