class_name TollBell
extends Node2D

# Eine Domglocke fällt auf die markierte Stelle. Den Schaden macht AttackPattern.
var radius := 84.0
var fuse := 0.85
var age := 0.0
# Gesetzt, solange die Glocke zur Warnzeit des Gegners gehört.
var actor: Revenant
const BRONZE := Color("c98a3c")
const DROP := 0.4

func progress() -> float:
	if is_instance_valid(actor):
		return clampf(1.0-actor.timer/maxf(0.01,actor.data.warning),0,1)
	return clampf(age/fuse,0,1)

func _process(_dt: float) -> void:
	queue_redraw()

func _draw() -> void:
	var p := progress()
	draw_circle(Vector2.ZERO,radius,Color(1,0.03,0.095,0.12+p*0.2))
	draw_arc(Vector2.ZERO,radius,0,TAU,56,Color("510e25"),6,true)
	draw_arc(Vector2.ZERO,radius,0,TAU,56,Color("ff4a56"),3,true)
	draw_arc(Vector2.ZERO,radius*(0.15+0.85*p),0,TAU,56,Color("ffe2aa"),2,true)
	# Der Schatten wächst, dann kommt die Glocke.
	draw_circle(Vector2.ZERO,radius*0.6*p,Color(0,0,0,0.4*p))
	var fall := (p-(1.0-DROP))/DROP
	if fall <= 0:
		return
	# Die Welt ist senkrecht gestaucht, die Glocke gleicht das aus.
	var tall := 1.0/WorldView.PROJECTION
	draw_set_transform(Vector2(0,-560.0*(1.0-fall*fall)),0,Vector2(1,tall))
	var shape := PackedVector2Array()
	for point: Vector2 in [Vector2(-9,-78),Vector2(-24,-70),Vector2(-31,-48),Vector2(-34,-24),Vector2(-42,-8),Vector2(-52,0)]:
		shape.append(point)
	for i: int in range(5,-1,-1):
		shape.append(Vector2(-shape[i].x,shape[i].y))
	draw_arc(Vector2(0,-84),8,0,TAU,20,BRONZE.darkened(0.3),5,true)
	draw_circle(Vector2(0,3),9,BRONZE.darkened(0.55))
	draw_colored_polygon(shape,BRONZE.darkened(0.25))
	draw_colored_polygon(PackedVector2Array([Vector2(-20,-68),Vector2(-6,-72),Vector2(-10,-24),Vector2(-16,-6),Vector2(-38,-6),Vector2(-28,-24)]),BRONZE.lightened(0.18))
	shape.append(shape[0])
	draw_polyline(shape,Color("2a1510"),3,true)
	for y: float in [-52.0,-12.0]:
		draw_line(Vector2(-31 if y < -20 else -40,y),Vector2(31 if y < -20 else 40,y),Color("ffd58a"),2,true)
