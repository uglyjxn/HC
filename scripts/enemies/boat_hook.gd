class_name BoatHook
extends Node2D

# Der geworfene Bootshaken an seinem Tau.
var heading := Vector2.RIGHT
var length := 40.0
var done := false
var caught: Hunter
var age := 0.0

func _process(dt: float) -> void:
	age += dt
	if is_instance_valid(caught):
		length = maxf(60,position.distance_to(caught.position))
		heading = position.direction_to(caught.position)
	queue_redraw()

func _draw() -> void:
	# Auf Brusthöhe über dem Boden.
	draw_set_transform(Vector2(0,-58),0)
	var tip := heading*length
	var rope := PackedVector2Array()
	for i: int in 15:
		var t := i/14.0
		rope.append(tip*t+Vector2(0,sin(t*PI)*(10 if done else 4)+sin(t*22+age*40)*(0.0 if done else 5.0)))
	draw_polyline(rope,Color("160c10"),9,true)
	draw_polyline(rope,Color("c89c60"),5,true)
	draw_polyline(rope,Color("ecd098"),1.6,true)
	draw_set_transform(Vector2(0,-58)+tip,heading.angle())
	for layer: Array in [[Color("0b0c18"),13],[Color("8c9cb4"),7],[Color("eaf6fa"),2]]:
		draw_line(Vector2(-34,0),Vector2(20,0),layer[0],layer[1],true)
		draw_arc(Vector2(4,-15),17,-1.7,1.55,18,layer[0],layer[1],true)
		draw_line(Vector2(20,0),Vector2(38,0),layer[0],layer[1]*0.7,true)
