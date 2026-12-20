extends Node2D

func _process(_delta: float) -> void:
	if RunManager.cleared:
		hide()

func _draw() -> void:
	var kind := RunManager.current.kind
	var tint := Color("71e4c8") if kind == "rest" else Color("f6ce88")
	draw_circle(Vector2.ZERO,110,Color("d4b67016"))
	draw_circle(Vector2.ZERO,110,tint,false,2)
	draw_rect(Rect2(-48,-35,96,55),Color("373148"))
	draw_rect(Rect2(-48,-35,96,55),tint,false,3)
	if kind == "treasure":
		draw_line(Vector2(-48,-9),Vector2(48,-9),tint,4)
		draw_circle(Vector2(0,-9),9,tint)
	elif kind == "rest":
		draw_line(Vector2(0,-26),Vector2(0,12),tint,8)
		draw_line(Vector2(-18,-7),Vector2(18,-7),tint,8)
	else:
		draw_string(ThemeDB.fallback_font,Vector2(-40,5),"?" if kind == "event" else "G",HORIZONTAL_ALIGNMENT_CENTER,80,34,tint)
	draw_string(ThemeDB.fallback_font,Vector2(-160,-65),RunManager.current.title(),HORIZONTAL_ALIGNMENT_CENTER,320,26,tint)
	draw_string(ThemeDB.fallback_font,Vector2(-160,66),"E / A   ·   Benutzen",HORIZONTAL_ALIGNMENT_CENTER,320,21,Color.WHITE)