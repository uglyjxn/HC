class_name AbyssPit
extends StaticBody2D

# Abgrund im Boden. Er sperrt Elias (auch im Dash) und laufende Gegner, Schüsse fliegen darüber.
# Weggeschleuderte Gegner fliegen über die Kante und stürzen, wenn ihr Mittelpunkt im Loch
# oder außerhalb des Raumplateaus landet.
const LAYER := 32
# Sichtbare Tiefe der Abbruchkante in Weltpixeln.
const DEPTH := 150.0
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
	return swallows_at(body.get_tree(),body.global_position)

static func swallows_at(tree: SceneTree, point: Vector2) -> bool:
	for pit: Node in tree.get_nodes_in_group(&"abyss"):
		var hole := pit as AbyssPit
		if hole and not hole.is_queued_for_deletion() and Geometry2D.is_point_in_polygon(point - hole.global_position, hole.outline):
			return true
	# Außerhalb des Plateaus ist überall Abgrund.
	var on_floor := true
	for node: Node in tree.get_nodes_in_group(&"room_layout"):
		var room := node as RoomLayout
		if room and not room.is_queued_for_deletion():
			on_floor = room.contains(point)
			if on_floor:
				return false
	return not on_floor

func fill(shape: PackedVector2Array, color: Color) -> void:
	# Ausgefranste Schnittstücke lassen sich manchmal nicht in Dreiecke zerlegen. Diese überspringen.
	if shape.size() >= 3 and not Geometry2D.triangulate_polygon(shape).is_empty():
		draw_colored_polygon(shape, color)

func _draw() -> void:
	fill(outline, Color("0a0816"))
	for inset: Array in [[-60.0, Color("06050e")], [-120.0, Color("020206")]]:
		for shape: PackedVector2Array in Geometry2D.offset_polygon(outline, inset[0]):
			fill(shape, inset[1])
	var box := Rect2(outline[0], Vector2.ZERO)
	for p: Vector2 in outline:
		box = box.expand(p)
	var depth := minf(DEPTH, box.size.y*0.45)
	var turning := 1.0 if Geometry2D.is_polygon_clockwise(outline) else -1.0
	# Unter Kanten mit Boden darüber sieht man die Steinwand: große Blöcke, jede Lage dunkler.
	for i: int in outline.size():
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		if absf(to.x - from.x) < 1.0 or not Geometry2D.is_point_in_polygon((from + to) * 0.5 + Vector2(0, 6), outline):
			continue
		var count := maxi(1, roundi(from.distance_to(to)/92))
		var slope := absf((to - from).normalized().x)
		for row: int in 3:
			for j: int in count:
				var a := from.lerp(to, float(j)/count)
				var b := from.lerp(to, float(j+1)/count)
				if a.x > b.x:
					var keep := a
					a = b
					b = keep
				var top := Vector2(0, depth*row*0.33)
				var low := Vector2(0, depth*(row+1)*0.33)
				var tone := Color("5a4a72").darkened(0.12 + row*0.26 + (1.0-slope)*0.2 + (0.07 if (i+j+row) % 2 else 0.0))
				block(PackedVector2Array([a+top,b+top,b+low,a+low]), Color("0a0816"))
				block(PackedVector2Array([a+top+Vector2(3,3),b+top+Vector2(-3,3),b+low+Vector2(-3,-3),a+low+Vector2(3,-3)]), tone)
				block(PackedVector2Array([a+top+Vector2(3,3),b+top+Vector2(-3,3),b+top+Vector2(-8,10),a+top+Vector2(8,10)]), tone.lightened(0.2))
	# Randsteine rundum, die Lichtkante liegt am Loch.
	for i: int in outline.size():
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		var along := from.direction_to(to)
		var out := along.orthogonal()*turning
		var count := maxi(1, roundi(from.distance_to(to)/78))
		for j: int in count:
			var a := from.lerp(to, float(j)/count)
			var b := from.lerp(to, float(j+1)/count)
			Carve.quad(self,a-out*4,b-out*4,out*34,Color("0e0b1a"))
			Carve.quad(self,a+along*2,b-along*2,out*26,Color("4c4066") if (i+j) % 2 else Color("443a60"))
			Carve.quad(self,a+along*2,b-along*2,out*6,Color("9484b4"))

func block(shape: PackedVector2Array, color: Color) -> void:
	for piece: PackedVector2Array in Geometry2D.intersect_polygons(shape, outline):
		fill(piece, color)
