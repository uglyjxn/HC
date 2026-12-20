class_name TownDoor
extends Node2D

var target: MapGenerator.Stop
var unlocked := false
var near := false

func _draw() -> void:
	var tint := Color("71e4c8") if unlocked else Color("b59570")
	draw_rect(Rect2(-49,-24,98,57), Color("101321"))
	draw_rect(Rect2(-49,-24,98,57), tint, false, 3)
	draw_line(Vector2(0,-24),Vector2(0,32),tint,2)
	draw_circle(Vector2(0,7),6,tint)
	draw_rect(Rect2(-115,-80,230,54), Color("0d1120"))
	var font := ThemeDB.fallback_font
	draw_string(font, Vector2(-115,-59),target.title(),HORIZONTAL_ALIGNMENT_CENTER,230,18,Color.WHITE)
	draw_string(font, Vector2(-115,-34),target.prize(),HORIZONTAL_ALIGNMENT_CENTER,230,21,tint)
	if near and unlocked:
		draw_string(font,Vector2(-95,65),"E / A   •   Betreten",HORIZONTAL_ALIGNMENT_CENTER,190,20,tint)