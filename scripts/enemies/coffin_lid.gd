class_name CoffinLid
extends Node2D

# Der geworfene Sargdeckel. Er folgt der angezeigten Bahn samt Abprallern und trifft Elias je Wurf einmal.
const SPEED := 640.0
const TOUCH := 38.0
const BOUNCES := 2
var source: Revenant
var damage := 0
var track := PackedVector2Array()
var goal := 1
var spent := false
var age := 0.0

# Bahn mit bis zu zwei Abprallern an Wänden.
static func path(body: Node2D, from: Vector2, heading: Vector2, reach: float) -> PackedVector2Array:
	var line := PackedVector2Array([from])
	var space := body.get_world_2d().direct_space_state
	for i: int in BOUNCES+1:
		var end := from+heading*reach
		var hit := space.intersect_ray(PhysicsRayQueryParameters2D.create(from,end,1))
		if hit.is_empty() or hit.normal == Vector2.ZERO:
			line.append(end)
			break
		var stop: Vector2 = hit.position+hit.normal*14
		line.append(stop)
		reach -= from.distance_to(stop)
		from = stop
		heading = heading.bounce(hit.normal)
	return line

static func fling(actor: Revenant, heading: Vector2, reach: float) -> void:
	var lid := CoffinLid.new()
	lid.source = actor
	lid.damage = roundi(actor.data.damage*actor.weakness())
	lid.track = path(actor,actor.position,heading,reach)
	lid.position = actor.position
	lid.scale.y = 1.0/WorldView.PROJECTION
	lid.z_index = 2
	actor.get_parent().add_child(lid)

func _physics_process(dt: float) -> void:
	if RunManager.cleared or not is_instance_valid(source):
		queue_free()
		return
	dt *= source.build.executor.pace() if source.build else 1.0
	age += dt
	var step := SPEED*dt
	while step > 0 and goal < track.size():
		var left := position.distance_to(track[goal])
		position = position.move_toward(track[goal],step)
		step -= left
		if step >= 0:
			goal += 1
			if goal < track.size():
				Sound.play("wall_slam",global_position,-8)
				preload("res://district/ink.gd").spawn(get_parent(),position+Vector2(0,-30),"hit",Color("ffb552"),60,.25)
	if goal >= track.size():
		queue_free()
		return
	var hero := source.target
	if not spent and hero.position.distance_to(position) < TOUCH and hero.health.immune <= 0:
		spent = true
		hero.receive(damage,position.direction_to(track[goal])*260)
	queue_redraw()

func _draw() -> void:
	paint(self,age,1.0)

# Dreht sich flach wie eine Scheibe. Auch die Trophäe wirft diesen Deckel.
static func paint(canvas: CanvasItem, time: float, size: float) -> void:
	canvas.draw_set_transform(Vector2.ZERO,0,Vector2(1,0.42))
	canvas.draw_circle(Vector2.ZERO,20*size,Color(0,0,0,0.32))
	for layer: int in 4:
		# Erst dunkler Rand, dann Holz, Leiste und Kreuz.
		var grow: float = [1.22,1.0,0.78,0.0][layer]
		canvas.draw_set_transform_matrix(Transform2D(0,Vector2(size,size*0.62),0,Vector2(0,-30*size))*Transform2D(time*13,Vector2.ZERO))
		if layer < 3:
			var shape := PackedVector2Array([Vector2(-9,-36),Vector2(9,-36),Vector2(17,-14),Vector2(10,36),Vector2(-10,36),Vector2(-17,-14)])
			for i: int in shape.size():
				shape[i] *= grow
			canvas.draw_colored_polygon(shape,[Color("14101f"),Color("7a4a2c"),Color("a86c3e")][layer])
		else:
			canvas.draw_line(Vector2(0,-24),Vector2(0,18),Color("f0c878"),5,true)
			canvas.draw_line(Vector2(-9,-13),Vector2(9,-13),Color("f0c878"),5,true)
	canvas.draw_set_transform(Vector2.ZERO)
