class_name TownDoor
extends Node2D

# Ausgang eines Raums. Die Torgrafik kommt aus der Wand (CourtWall.GATE).
# Vor dem Tor schwebt die Belohnungskugel des nächsten Raums, darüber steht sein Name.
var target: MapGenerator.Stop
var unlocked := false
var near := false
var time := 0.0

func _process(delta: float) -> void:
	time += delta
	queue_redraw()

func _draw() -> void:
	# In Bildschirmpixeln zeichnen, damit Kugel und Schrift nicht mitgestaucht werden.
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/WorldView.PROJECTION))
	var tint := Color("71e4c8") if unlocked else Color("b59570")
	var font := ThemeDB.fallback_font
	var bob := sin(time*2.4)*4.0
	var orb := Vector2(0, -95 + bob)
	draw_circle(Vector2(0, -6), 30, Color("090c2190"))
	draw_circle(orb, 44, Color(tint, 0.16))
	draw_circle(orb, 34, Color("0c1020"))
	draw_circle(orb, 31, Color("1b1730"))
	draw_circle(orb, 31, tint, false, 4)
	draw_arc(orb, 24, PI*1.1, PI*1.6, 12, Color(1,1,1,0.35), 3)
	draw_string(font, orb + Vector2(-30, 10), target.title().left(1), HORIZONTAL_ALIGNMENT_CENTER, 60, 30, tint)
	var top := -CourtWall.HEIGHT*CourtWall.upright() + 40
	draw_rect(Rect2(-120, top-4, 240, 52), Color("0d1120e6"))
	draw_rect(Rect2(-120, top-4, 240, 52), Color("c9a76a"), false, 2)
	draw_string(font, Vector2(-120, top+17), target.title(), HORIZONTAL_ALIGNMENT_CENTER, 240, 17, Color.WHITE)
	draw_string(font, Vector2(-120, top+39), target.prize(), HORIZONTAL_ALIGNMENT_CENTER, 240, 15, tint)
	if near and unlocked:
		draw_string(font, Vector2(-95, 40), "E / A   •   Betreten", HORIZONTAL_ALIGNMENT_CENTER, 190, 20, tint)
