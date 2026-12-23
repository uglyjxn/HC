class_name CourtDial
extends Node2D

# Zifferblatt-Intarsie im Boden. Wird in Weltkoordinaten gezeichnet und mit der Welt gestaucht.
const NUMERALS: Array[String] = ["XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"]

func ring(radius: float, width: float, color: Color) -> void:
	draw_arc(Vector2.ZERO, radius, 0, TAU, 128, color, width, true)

func _draw() -> void:
	draw_circle(Vector2.ZERO, 292, Color("19202c79"))
	for radius: float in [43, 49, 185, 194, 249, 256, 281, 292]:
		ring(radius, 7, Color("161326"))
		ring(radius, 3, Color("997952"))
		ring(radius+1, 1, Color("e1c88a"))
	var font := UiStyle.font("titel")
	var ray := PackedVector2Array([Vector2(0,-184),Vector2(15,-70),Vector2(0,-43),Vector2(-15,-70)])
	var outline := ray.duplicate()
	outline.append(ray[0])
	for i: int in 60:
		draw_set_transform(Vector2.ZERO, i*TAU/60)
		var major := i % 5 == 0
		draw_rect(Rect2(-2, -279, 4, 21 if major else 10), Color("fde2a1") if major else Color("b6945c"))
		if major:
			var text := NUMERALS[i/5]
			var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
			draw_string(font, Vector2(-width*0.5, -211), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("fde2a1"))
			draw_colored_polygon(ray, Color("44363291"))
			draw_polyline(outline, Color("c19c60"), 1)
	draw_set_transform(Vector2.ZERO)

	for tip:Vector2 in [Vector2(0,-184),Vector2(117,-68)]:
		var side:=tip.normalized().orthogonal()*9
		draw_line(-tip*.16,tip,Color("141522"),14,true)
		draw_line(-tip*.16,tip,Color("edc174"),6,true)
		draw_colored_polygon(PackedVector2Array([tip,tip*.7+side,tip*.51,tip*.7-side]),Color("ffe2a0"))
	draw_circle(Vector2.ZERO,18,Color("161629"))
	draw_circle(Vector2.ZERO,13,Color("d89f58"))
	draw_circle(Vector2.ZERO,8,Color("87e4da"))
