class_name CourtDial
extends Node2D

# Zifferblatt-Intarsie im Boden. Wird in Weltkoordinaten gezeichnet und mit der Welt gestaucht.
const NUMERALS: Array[String] = ["XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"]

func ring(radius: float, width: float, color: Color) -> void:
	draw_arc(Vector2.ZERO, radius, 0, TAU, 60, color, width)

func _draw() -> void:
	draw_colored_polygon(Carve.ngon(Vector2.ZERO, 300, 60), Color("100c1e"))
	draw_colored_polygon(Carve.ngon(Vector2.ZERO, 284, 60), Color("1e1a38"))
	draw_colored_polygon(Carve.ngon(Vector2.ZERO, 186, 60), Color("2c2650"))
	Carve.star(self, Vector2.ZERO, 180, 12, Color("4c4478"), Color("221c40"), 0.42, -PI/2 + TAU/24)
	for band: Array in [[290, 9, "a87c4c"], [252, 4, "a87c4c"], [186, 7, "a87c4c"]]:
		ring(band[0], band[1]+6, Color("100c1e"))
		ring(band[0], band[1], Color(band[2]))
	var font := UiStyle.font("titel")
	for i: int in 60:
		draw_set_transform(Vector2.ZERO, i*TAU/60)
		var major := i % 5 == 0
		draw_rect(Rect2(-2, -279, 4, 21 if major else 10), Color("fde2a1") if major else Color("b6945c"))
		if major:
			var text := NUMERALS[i/5]
			var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
			draw_string(font, Vector2(-width*0.5, -211), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color("fde2a1"))
	draw_set_transform(Vector2.ZERO)
	Carve.star(self, Vector2.ZERO, 120, 4, Color("a87c4c"), Color("5c4048"), 0.26, -PI/4)
	for tip:Vector2 in [Vector2(0,-184),Vector2(117,-68)]:
		var side:=tip.normalized().orthogonal()*9
		draw_line(-tip*.16,tip,Color("141522"),16)
		draw_line(-tip*.16,tip,Color("edc174"),7)
		draw_colored_polygon(PackedVector2Array([tip,tip*.7+side,tip*.51,tip*.7-side]),Color("ffe2a0"))
	draw_colored_polygon(Carve.ngon(Vector2.ZERO,20,8),Color("161629"))
	draw_colored_polygon(Carve.ngon(Vector2.ZERO,14,8),Color("d89f58"))
	draw_colored_polygon(Carve.ngon(Vector2.ZERO,8,6),Color("87e4da"))
