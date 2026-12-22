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
	fill(outline, Color("0d0b18"))
	for inset: Array in [[-45.0, Color("08070f")], [-110.0, Color("040308")]]:
		for shape: PackedVector2Array in Geometry2D.offset_polygon(outline, inset[0]):
			fill(shape, inset[1])
	var box := Rect2(outline[0], Vector2.ZERO)
	for p: Vector2 in outline:
		box = box.expand(p)
	var depth := minf(DEPTH, box.size.y*0.45)
	# Abbruchkante: Unter Kanten mit Boden darüber sieht man die Steinwand des Bodens.
	for i: int in outline.size():
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		if absf(to.x - from.x) < 1.0 or not Geometry2D.is_point_in_polygon((from + to) * 0.5 + Vector2(0, 6), outline):
			continue
		for band: Array in [[1.0, Color("1a1626")], [0.62, Color("2b2539")], [0.3, Color("3b3350")]]:
			var drop := Vector2(0, depth * band[0])
			var face := PackedVector2Array([from, to, to + drop, from + drop])
			for piece: PackedVector2Array in Geometry2D.intersect_polygons(face, outline):
				fill(piece, band[1])
	var closed := outline.duplicate()
	closed.append(outline[0])
	for i in outline.size():
		var a := outline[i]
		var b := outline[(i+1)%outline.size()]
		if a.y>box.get_center().y or absf(a.x-b.x)<6:continue
		for j in 4:
			var lo := Vector2(0,depth*(j+1)*.23)
			var hi := Vector2(0,depth*j*.23)
			var quad := PackedVector2Array([a+hi,b+hi,b+lo,a+lo])
			for clipped: PackedVector2Array in Geometry2D.intersect_polygons(quad,outline):
				fill(clipped,Color("58465c").darkened(j*.19))
				draw_polyline(clipped,Color("151427"),2)
	draw_polyline(closed, Color("0c1020"), 16, true)
	draw_polyline(closed, Color("807681"), 4, true)
	var mid := box.get_center()
	for i in outline.size():
		var a := outline[i]
		var b := outline[(i+1)%outline.size()]
		var offset := mid.direction_to(a)*18
		var stones := PackedVector2Array([a,b,b+offset,a+offset,a])
		draw_colored_polygon(stones,Color("3b3546"))
		draw_polyline(stones,Color("0d0e18"),2)
		if a.y<mid.y and i%3==0:
			for j in 8:
				draw_arc(a+Vector2(3*j,10*j+3),6,0,TAU,10,Color("796567"),1.7)
	for i in 45:
		var dot := mid+Vector2(sin(i*47.3),cos(i*8.98))*box.size*.27
		draw_circle(dot,1.3,Color("63daf584"))
