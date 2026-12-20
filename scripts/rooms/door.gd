class_name TownDoor
extends Node2D

# Ausgang eines Raums. Die Torgrafik kommt aus der Wand (CourtWall.GATE),
# hier wird nur die Vorschau auf den nächsten Raum über dem Tor gezeichnet.
var target: MapGenerator.Stop
var unlocked := false
var near := false

func _draw() -> void:
	# In Bildschirmpixeln zeichnen, damit Schrift und Plakette nicht mitgestaucht werden.
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/WorldView.PROJECTION))
	var tint := Color("71e4c8") if unlocked else Color("b59570")
	var top := -CourtWall.HEIGHT*CourtWall.upright() - 24
	if unlocked:
		draw_rect(Rect2(-110,-150,220,150), Color(0.44,0.89,0.78,0.10))
		draw_line(Vector2(-110,0), Vector2(110,0), tint, 4)
	draw_circle(Vector2(0,top-40), 30, Color("0c1020"))
	draw_circle(Vector2(0,top-40), 26, tint, false, 4)
	draw_rect(Rect2(-125,top-4,250,58), Color("0d1120"))
	draw_rect(Rect2(-125,top-4,250,58), Color("c9a76a"), false, 2)
	var font := ThemeDB.fallback_font
	var initial := target.title().left(1)
	draw_string(font, Vector2(-30,top-31), initial, HORIZONTAL_ALIGNMENT_CENTER, 60, 26, tint)
	draw_string(font, Vector2(-125,top+19), target.title(), HORIZONTAL_ALIGNMENT_CENTER, 250, 18, Color.WHITE)
	draw_string(font, Vector2(-125,top+43), target.prize(), HORIZONTAL_ALIGNMENT_CENTER, 250, 16, tint)
	if near and unlocked:
		draw_string(font, Vector2(-95,48), "E / A   •   Betreten", HORIZONTAL_ALIGNMENT_CENTER, 190, 20, tint)
