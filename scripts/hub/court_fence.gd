class_name CourtFence
extends StaticBody2D

# Eisengitter an den vorderen Kanten des Hofs. Es liegt vor den Figuren und
# blendet weich auf etwa 35 % aus, solange Elias dahinter steht.
@export var length := 300.0
const FADED := 0.35
var viewer: Node2D

func _ready() -> void:
	add_to_group(&"court_occluder")
	collision_layer = 1
	collision_mask = 0
	var shape := RectangleShape2D.new()
	shape.size = Vector2(length + 24, 24)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	add_child(collider)

func hides(point: Vector2) -> bool:
	var edge := Vector2.from_angle(global_rotation) * length
	var local := point - global_position
	return absf(local.x) < absf(edge.x)*0.5 + 50 and absf(local.y) < absf(edge.y)*0.5 + 210 and local.y < absf(edge.y)*0.5 + 20

func _process(delta: float) -> void:
	var goal := FADED if is_instance_valid(viewer) and hides(viewer.global_position) else 1.0
	modulate.a = move_toward(modulate.a, goal, delta*3.0)

func _draw() -> void:
	# Zeichnen in Bildschirmpixeln um den Mittelpunkt der Kante, wie barrier() in court.js.
	var q := WorldView.PROJECTION
	var h := CourtWall.upright()
	draw_set_transform_matrix(global_transform.affine_inverse() * Transform2D(Vector2.RIGHT, Vector2(0, 1.0/q), global_position))
	var edge := Vector2.from_angle(global_rotation) * length
	var dx := edge.x
	var dy := edge.y*q
	for j: int in 16:
		var u := j/16.0 - 0.5 + 1.0/32.0
		var x := dx*u
		var y := dy*u
		var tall := h*(119 if j % 4 else 144)
		draw_rect(Rect2(x-4, y-tall, 8, tall), Color("110e1c"))
		draw_rect(Rect2(x-3, y-tall, 1.5, tall), Color("8483a0"))
		var tip := PackedVector2Array([Vector2(x-8,y-tall),Vector2(x,y-tall-19),Vector2(x+8,y-tall)])
		draw_colored_polygon(tip, Color("332634"))
		draw_polyline(tip, Color("c59962"), 1)
	for b: int in [0, 32, 93]:
		var from := Vector2(-dx*0.5, -dy*0.5 - h*b)
		var to := Vector2(dx*0.5, dy*0.5 - h*b)
		draw_line(from, to, Color("171329"), 8 if b else 33)
		draw_line(from, to, Color("998488"), 2)
