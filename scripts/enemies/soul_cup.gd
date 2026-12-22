class_name SoulCup
extends Node2D

# Mannshohe Tasse auf dem Boden der Halle. Unter einer sitzt der Wassermann, unter den anderen eine wütende Seele.
const ART := preload("res://assets/siele/soul_cup.png")
const HEIGHT := 150.0
const TOUCH := 125.0
var real := false
var goal := Vector2.ZERO
var from := Vector2.ZERO
var time := 0.0
var glide := 0.0
var span := 1.0
var struck := 0.0

func slide(to: Vector2, seconds: float) -> void:
	from = position
	goal = to
	glide = seconds
	span = seconds

func _process(dt: float) -> void:
	time += dt
	struck = maxf(0,struck-dt)
	if glide > 0:
		glide = maxf(0,glide-dt)
		position = from.lerp(goal,smoothstep(0,1,1-glide/span))
	queue_redraw()

func _draw() -> void:
	var hop := absf(sin(time*9))*(7.0 if glide > 0 else (3.5 if real and fposmod(time,1.5) < 0.35 else 0.0))
	draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
	var wide := HEIGHT*ART.get_width()/ART.get_height()
	draw_circle(Vector2(0,2),74,Color(0.2,1,0.75,0.13+0.06*sin(time*4)))
	draw_texture_rect(ART,Rect2(-wide*0.5,18-HEIGHT-hop,wide,HEIGHT),false,Color(1.6,1.6,1.6) if struck > 0 else Color.WHITE)
	# Nur unter der richtigen Tasse steigen Blasen auf: Seelen atmen nicht.
	if real and glide <= 0:
		for i: int in 5:
			var t := fposmod(time*0.7+i*0.23,1.0)
			draw_arc(Vector2(-52+i*26+5*sin(time*3+i),-18-t*76),3.0+3.5*t,0,TAU,14,Color(0.8,1,0.94,0.95*(1-t)),2,true)
