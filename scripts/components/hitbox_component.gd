class_name HitboxComponent
extends Area2D

var struck: Array[int] = []
var life := 0.13
var kind := "attack"
var power: int
var force: float
var source: Fighter
var warning := false

static func create(actor: Fighter, direction: Vector2, radius: float, degrees: float, damage: int, strength: float, preview := false) -> HitboxComponent:
	var box := HitboxComponent.new()
	box.source = actor
	box.warning = preview
	box.power = damage
	box.force = strength
	box.collision_layer = 0 if preview else (32 if actor.collision_layer == 2 else 64)
	box.collision_mask = 0 if preview else (16 if actor.collision_layer == 2 else 8)
	var polygon := CollisionPolygon2D.new()
	var points := PackedVector2Array()
	if degrees < 360:
		points.append(Vector2.ZERO)
	for i: int in (33 if degrees < 360 else 32):
		points.append(Vector2.from_angle(deg_to_rad(degrees * (i / 32.0 - 0.5))) * radius)
	polygon.polygon = points
	polygon.disabled = preview
	box.add_child(polygon)
	var art := Polygon2D.new()
	art.polygon = points
	art.color = Color("ff384668") if preview else (Color("65ffe68a") if actor.collision_layer == 2 else Color("ff4141ca"))
	box.add_child(art)
	var line := Line2D.new()
	line.points = points
	line.closed = true
	line.width = 2
	line.default_color = Color("ffe6a5") if actor.collision_layer == 2 else Color("ff6262")
	box.add_child(line)
	actor.get_parent().add_child(box)
	box.global_position = actor.global_position
	box.rotation = direction.angle()
	box.area_entered.connect(box.contact)
	return box

func contact(area: Area2D) -> void:
	if not area is HurtboxComponent or not is_instance_valid(source) or source.health.current == 0:
		return
	var target := area.get_parent() as Fighter
	if target.get_instance_id() in struck:
		return
	struck.append(target.get_instance_id())
	var impulse := global_position.direction_to(target.global_position) * force
	if source is Hunter and source.build:
		source.build.strike(target,power,impulse,kind)
	else:
		target.receive(roundi(power*(1.0-0.15*source.status.count(&"weak"))),impulse)

func _physics_process(delta: float) -> void:
	if warning:
		return
	life -= delta
	if life <= 0:
		queue_free()