class_name CourtPillar
extends Node2D

# Eckpfeiler zwischen zwei Wandsegmenten. Ausschnitt eines Pilasters aus wall.png, aufrecht gezeichnet.
const ART := preload("res://assets/hub/wall.png")
@export var width := 34.0
const CRYPT := preload("res://assets/crypt/wall.png")
const SOURCE := Rect2(724 + 696, 0, 28, 724)

func _draw() -> void:
	var height := CourtWall.HEIGHT * CourtWall.upright() + 22
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/WorldView.PROJECTION))
	var crypt := (get_parent().get_parent().get_meta("district","") as String).begins_with("crypt")
	draw_texture_rect_region(CRYPT if crypt else ART, Rect2(-width*0.5, -height, width, height), SOURCE)
	if crypt:
		return
	draw_rect(Rect2(-width*0.5-3, -height-10, width+6, 10), Color("221d34"))
	draw_rect(Rect2(-width*0.5-3, -height-11, width+6, 3), Color("a3a6bc"))
