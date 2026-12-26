class_name LanternLight
extends Node2D

# Ein schwebendes Licht: Drei kreisen um die Laternenfrau, nach dem Sieg kreist eines um Elias.
const DARK := Color("14101f")
const FOE := Color("a584fa")
const FRIEND := Color("7ff3e4")
var tone := FOE
var age := 0.0
# 0 bis 1: Es flackert auf, bevor es schießt.
var glow := 0.0

func _ready() -> void:
	scale.y = 1.0/WorldView.PROJECTION
	z_index = 2
	material = PowerBody.unlit_material()

func _process(dt: float) -> void:
	age += dt
	queue_redraw()

func _draw() -> void:
	draw_set_transform(Vector2.ZERO,0,Vector2(1,0.42))
	draw_circle(Vector2.ZERO,11,Color(tone,0.25))
	var at := Vector2(0,-38+sin(age*3.1)*3)
	draw_set_transform(at)
	for i: int in 5:
		draw_circle(Vector2.ZERO,(15+i*6)*(1.0+glow*0.5),Color(tone,0.07+0.07*glow))
	# Kleine Laterne: Bügel, Dach, Glas, Fuß.
	draw_arc(Vector2(0,-13),5,PI,TAU,10,Color("e8b45a"),2.5,true)
	draw_colored_polygon(PackedVector2Array([Vector2(-10,-8),Vector2(-4,-15),Vector2(4,-15),Vector2(10,-8)]),DARK)
	draw_colored_polygon(PackedVector2Array([Vector2(-8,-9),Vector2(-3,-13),Vector2(3,-13),Vector2(8,-9)]),Color("e8b45a"))
	draw_rect(Rect2(-8,-8,16,18),DARK)
	draw_rect(Rect2(-6,-7,12,16),tone.darkened(0.35))
	draw_circle(Vector2(0,2),5.0+glow*2,tone.lightened(0.35))
	draw_circle(Vector2(0,3),2.6+glow*2,Color.WHITE)
	draw_rect(Rect2(-9,9,18,4),Color("e8b45a"))
	draw_set_transform(Vector2.ZERO)
