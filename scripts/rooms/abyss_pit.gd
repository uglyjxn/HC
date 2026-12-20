class_name AbyssPit
extends StaticBody2D

# Abgrund im Boden. Er sperrt Elias (auch im Dash) und laufende Gegner.
# Weggeschleuderte Gegner fliegen über die Kante und stürzen, wenn ihr Mittelpunkt im Loch landet.
const LAYER := 32
# Sichtbare Tiefe der Abbruchkante in Weltpixeln.
const DEPTH := 120.0
@export var outline := PackedVector2Array()

func _ready() -> void:
	add_to_group(&"abyss")
	z_index = -9
	collision_layer = LAYER
	collision_mask = 0
	var shape := CollisionPolygon2D.new()
	shape.polygon = outline
	add_child(shape)

static func swallows(body: Node2D) -> bool:
	for pit: Node in body.get_tree().get_nodes_in_group(&"abyss"):
		var hole := pit as AbyssPit
		if hole and not hole.is_queued_for_deletion() and Geometry2D.is_point_in_polygon(body.global_position - hole.global_position, hole.outline):
			return true
	return false

func _draw() -> void:
	draw_colored_polygon(outline, Color("0d0b18"))
	for inset: Array in [[-45.0, Color("08070f")], [-110.0, Color("040308")]]:
		for shape: PackedVector2Array in Geometry2D.offset_polygon(outline, inset[0]):
			draw_colored_polygon(shape, inset[1])
	# Abbruchkante: Unter Kanten mit Boden darüber sieht man die Steinwand des Bodens.
	for i: int in outline.size():
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		if absf(to.x - from.x) < 1.0 or not Geometry2D.is_point_in_polygon((from + to) * 0.5 + Vector2(0, 6), outline):
			continue
		for band: Array in [[1.0, Color("1a1626")], [0.62, Color("2b2539")], [0.3, Color("3b3350")]]:
			var drop := Vector2(0, DEPTH * band[0])
			var face := PackedVector2Array([from, to, to + drop, from + drop])
			for piece: PackedVector2Array in Geometry2D.intersect_polygons(face, outline):
				# Entartete Schnittstücke (Löcher, Nullflächen) lassen sich nicht triangulieren.
				if not Geometry2D.triangulate_polygon(piece).is_empty():
					draw_colored_polygon(piece, band[1])
	var closed := outline.duplicate()
	closed.append(outline[0])
	draw_polyline(closed, Color("0c1020"), 16, true)
	draw_polyline(closed, Color("ac885b"), 5, true)
