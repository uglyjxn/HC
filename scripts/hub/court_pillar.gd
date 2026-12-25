class_name CourtPillar
extends Node2D

# Eckpfeiler zwischen zwei Wandsegmenten, aufrecht gezeichnet. Jedes Feld in wall.png endet mit einem
# halben Strebepfeiler, zwei Felder nebeneinander ergeben an ihrer Naht den ganzen.
const WIDTH := 46.0
const SOURCE := Rect2(724*2 - 56, 0, 112, 724)
# Die Pfeiler der Katakomben sind schmaler.
@export var width := 44.0
const CRYPT_SOURCE := Rect2(724*2 - 48, 0, 96, 724)

func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/WorldView.PROJECTION))
	var height := CourtWall.HEIGHT * CourtWall.upright()
	var id: String = get_parent().get_parent().get_meta("district","")
	var deep: Array = CourtWall.DEEP.get(id.get_slice("_",0),[])
	if not deep.is_empty():
		height += 22
		draw_texture_rect_region(deep[0], Rect2(-width*0.5, -height, width, height), CRYPT_SOURCE)
		return
	draw_texture_rect_region(CourtWall.ART, Rect2(-WIDTH*0.5, -height, WIDTH, height), SOURCE)
	# Deckplatte mit Schnee
	draw_rect(Rect2(-WIDTH*0.5-2, -height-9, WIDTH+4, 10), Color("0c0a18"))
	draw_rect(Rect2(-WIDTH*0.5, -height-7, WIDTH, 7), Color("5a3e58"))
	draw_rect(Rect2(-WIDTH*0.5, -height-10, WIDTH, 4), Color("e4e8fa"))
