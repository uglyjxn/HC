class_name RoomLayout
extends Node2D

# Gemeinsame Grundlage der Räume: Grundriss als Polygon in Weltkoordinaten, Sperren an den Rändern und das
# Raster für die Wegsuche. Bild, Wände und Licht kommen aus PaintedRoom.
# Die in wall_edges genannten Kanten (Index i = Kante von Punkt i zu Punkt i+1) sind Mauern, alle anderen
# Bruchkanten: Sie sperren wie ein Abgrund (Ebene AbyssPit.LAYER), Schüsse fliegen darüber.
# Abgründe im Inneren sind AbyssPit-Kinder.
@export var outline := PackedVector2Array()
@export var wall_edges := PackedInt32Array()
const CELL := 16
# Freiraum der Wegsuche zu Rändern, Abgründen und Requisiten.
const CLEARANCE := 20.0
# Rinne der Siele, falls der Raum eine hat.
var channel: SluiceChannel
# Untertassen in der Halle des Wassermanns.
var saucers: SaucerField

# Unsichtbare Sperre an einer Abbruchkante.
func edge_guard(from: Vector2, to: Vector2) -> StaticBody2D:
	var body := StaticBody2D.new()
	body.collision_layer = AbyssPit.LAYER
	body.collision_mask = 0
	body.position = (from + to) * 0.5
	body.rotation = (to - from).angle()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(from.distance_to(to) + 24, 24)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	body.add_child(collider)
	return body

func pits() -> Array[AbyssPit]:
	var result: Array[AbyssPit] = []
	for child: Node in get_children():
		if child is AbyssPit:
			result.append(child)
	return result

func area() -> Rect2:
	var box := Rect2(outline[0], Vector2.ZERO)
	for point: Vector2 in outline:
		box = box.expand(point)
	return box

# Kamerabereich, PaintedRoom nimmt Mauern und Tiefe dazu.
func camera_bounds() -> Rect2:
	return area()

func contains(point: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(point - global_position, outline)

# Raster für die Wegsuche der Gegner: Rand, Abgründe und Requisiten sind gesperrt.
func navigation() -> AStarGrid2D:
	var box := area()
	var grid := AStarGrid2D.new()
	var first := Vector2i(floori(box.position.x / CELL) - 1, floori(box.position.y / CELL) - 1)
	var last := Vector2i(ceili(box.end.x / CELL) + 1, ceili(box.end.y / CELL) + 1)
	grid.region = Rect2i(first, last - first + Vector2i.ONE)
	grid.cell_size = Vector2(CELL, CELL)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	var inner := Geometry2D.offset_polygon(outline, -CLEARANCE)
	var holes: Array[PackedVector2Array] = []
	for pit: AbyssPit in pits():
		var shape := Transform2D(0, pit.position) * pit.outline
		holes.append_array(Geometry2D.offset_polygon(shape, CLEARANCE))
	var props: Array[CourtProp] = []
	for child: Node in get_children():
		if child is CourtProp:
			props.append(child)
	for x: int in range(first.x, last.x + 1):
		for y: int in range(first.y, last.y + 1):
			var point := Vector2(x, y) * CELL
			if not walkable(point, inner, holes, props):
				grid.set_point_solid(Vector2i(x, y))
	return grid

func walkable(point: Vector2, inner: Array[PackedVector2Array], holes: Array[PackedVector2Array], props: Array[CourtProp]) -> bool:
	var inside := false
	for shape: PackedVector2Array in inner:
		if Geometry2D.is_point_in_polygon(point, shape):
			inside = true
			break
	if not inside:
		return false
	for shape: PackedVector2Array in holes:
		if Geometry2D.is_point_in_polygon(point, shape):
			return false
	for prop: CourtProp in props:
		if point.distance_to(prop.position) < prop.radius + CLEARANCE:
			return false
	return true
