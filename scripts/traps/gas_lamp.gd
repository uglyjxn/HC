class_name GasLamp
extends Node2D

var timer := 5.0
var interval := 5.0

func tick(dt: float, hero: Hunter) -> void:
	timer -= dt
	if timer <= 0:
		if position.distance_to(hero.position) <= 84:
			hero.receive(10,position.direction_to(hero.position)*160)
		interval = maxf(2.5,interval-0.45)
		timer = interval
	queue_redraw()

func _draw() -> void:
	if timer < 1.2:
		draw_circle(Vector2.ZERO,84,Color("d9464266"))
		draw_circle(Vector2.ZERO,84,Color("ff8264"),false,3)
		draw_circle(Vector2.ZERO,84*(1-timer/1.2),Color("ffbe6e"),false,2)
	draw_line(Vector2.ZERO,Vector2(0,-38),Color("987555"),5)
	draw_circle(Vector2(0,-38),18,Color("ffb64c30"))
	draw_circle(Vector2(0,-38),8,Color("ffd285"))