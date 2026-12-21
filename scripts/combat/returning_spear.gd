class_name ReturningSpear
extends Node2D

var hero: Hunter
var direction: Vector2
var remaining: float
var returning := false
var hits: Array[int] = []
var weapon: WeaponData
# Unter 1 wirft eine Schattenschwester: nur anteiliger Schaden, keine Segen.
var share := 1.0

func launch(actor: Fighter, data: WeaponData) -> void:
	hero = actor as Hunter
	weapon = data
	position = hero.position
	direction = hero.facing
	remaining = data.reach[3]
	z_index = 2

func _physics_process(dt: float) -> void:
	if returning:
		direction = position.direction_to(hero.position)
		if position.distance_to(hero.position) <= 16:
			queue_free()
			return
	var step := minf(920*dt, position.distance_to(hero.position) if returning else remaining)
	var end := position+direction*step
	var wall := get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(position,end,1))
	if not wall.is_empty():
		if returning:
			queue_free()
			return
		end = wall.position + wall.normal*2
		remaining = 0
	rotation = direction.angle()
	for child: Node in get_parent().get_children():
		if not child is Revenant or child.get_instance_id() in hits or child.health.current <= 0:
			continue
		if Geometry2D.get_closest_point_to_segment(child.position,position,end).distance_to(child.position) > 34:
			continue
		hits.append(child.get_instance_id())
		var amount := hero.stats.roll(weapon.damage[3])
		if share < 1:
			child.receive(roundi(amount*share),Vector2.ZERO,false,true)
		elif hero.build:
			hero.build.strike(child,amount,direction*weapon.push[3],"special",3,hero.stats.critical)
		else:
			child.receive(amount,direction*weapon.push[3])
	position = end
	remaining -= step
	if remaining <= 0 and not returning:
		returning = true
		hits.clear()

func _draw() -> void:
	draw_line(Vector2(-67,0),Vector2(21,0),Color("100e1a"),7,true)
	draw_line(Vector2(-67,0),Vector2(21,0),Color("915039"),4,true)
	for x in [-65,-36,8,17]:
		draw_line(Vector2(x,-4),Vector2(x,4),Color("ffda83"),4)
	draw_colored_polygon(PackedVector2Array([Vector2(14,0),Vector2(26,-8),Vector2(51,0),Vector2(26,8)]),Color("83dfde"))
	draw_colored_polygon(PackedVector2Array([Vector2(14,0),Vector2(26,-8),Vector2(51,0)]),Color.WHITE)
