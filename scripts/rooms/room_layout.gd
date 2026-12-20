class_name RoomLayout
extends Node2D

# Modularer Kampfraum. Der Grundriss ist ein Polygon in Weltkoordinaten.
# Kanten mit Boden darunter (Rückseite) werden Wände aus den Hof-Modulen, alle anderen Gitter.
# Ein Door-Marker auf einer Wand wird zum Tor. Abgründe sind AbyssPit-Kinder.
# Requisiten (Hof-Module) und Marker liegen direkt unter dem Layout, das mit den Figuren y-sortiert wird.
@export var outline := PackedVector2Array()
@export var segment := 300.0
const GATE := 300.0
const CELL := 16
# Freiraum der Wegsuche zu Rändern, Abgründen und Requisiten.
const CLEARANCE := 20.0
# Höhe über der hintersten Kante, die die Kamera für die Wände mit zeigen darf (Weltpixel).
const HEADROOM := 420.0

func _ready() -> void:
	y_sort_enabled = true
	var ground := Node2D.new()
	ground.name = "Ground"
	ground.z_index = -10
	add_child(ground)
	var floor_art := CourtFloor.new()
	floor_art.outline = outline
	ground.add_child(floor_art)
	var walls := Node2D.new()
	walls.name = "Walls"
	walls.z_index = -3
	add_child(walls)
	var gates: Array[Vector2] = []
	for child: Node in get_children():
		if child is Marker2D and child.name.begins_with("Door"):
			gates.append(child.position)
	var pillars := {}
	var windows := 0
	for i: int in outline.size():
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		if is_back(from, to):
			for piece: Array in split(from, to, gates):
				var wall := CourtWall.new()
				if piece[2]:
					wall.kind = CourtWall.Kind.GATE
				else:
					wall.kind = CourtWall.Kind.WINDOWS if windows % 2 == 0 else CourtWall.Kind.NICHE
					windows += 1
				wall.length = piece[0].distance_to(piece[1])
				wall.position = (piece[0] + piece[1]) * 0.5
				wall.rotation = (piece[1] - piece[0]).angle()
				walls.add_child(wall)
			pillars[from] = true
			pillars[to] = true
		else:
			for piece: Array in split(from, to, []):
				var fence := CourtFence.new()
				fence.length = piece[0].distance_to(piece[1])
				fence.position = (piece[0] + piece[1]) * 0.5
				fence.rotation = (piece[1] - piece[0]).angle()
				add_child(fence)
	for point: Vector2 in pillars:
		var pillar := CourtPillar.new()
		pillar.position = point
		walls.add_child(pillar)

# Rückwand: nicht senkrecht und der Boden liegt unterhalb der Kante.
func is_back(from: Vector2, to: Vector2) -> bool:
	if absf(to.x - from.x) < 1.0:
		return false
	return Geometry2D.is_point_in_polygon((from + to) * 0.5 + Vector2(0, 8), outline)

# Zerlegt eine Kante in Abschnitte [von, bis, ist_tor]. Tore werden auf ihre Marker zentriert.
func split(from: Vector2, to: Vector2, gates: Array[Vector2]) -> Array:
	var direction := from.direction_to(to)
	var total := from.distance_to(to)
	var marks: Array[float] = []
	for point: Vector2 in gates:
		var along := (point - from).dot(direction)
		if absf((point - from).cross(direction)) < 40 and along > GATE * 0.5 - 1 and along < total - GATE * 0.5 + 1:
			marks.append(along)
	marks.sort()
	var pieces := []
	var cursor := 0.0
	for along: float in marks:
		fill(pieces, from, direction, cursor, along - GATE * 0.5)
		pieces.append([from + direction * (along - GATE * 0.5), from + direction * (along + GATE * 0.5), true])
		cursor = along + GATE * 0.5
	fill(pieces, from, direction, cursor, total)
	return pieces

func fill(pieces: Array, from: Vector2, direction: Vector2, start: float, end: float) -> void:
	var span := end - start
	if span < 1:
		return
	var count := maxi(1, roundi(span / segment))
	for j: int in count:
		pieces.append([from + direction * (start + span * j / count), from + direction * (start + span * (j + 1) / count), false])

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

# Kamerabereich: Grundriss plus Wandhöhe oben und etwas Rand an den Gittern.
func camera_bounds() -> Rect2:
	var box := area()
	return Rect2(box.position - Vector2(110, HEADROOM), box.size + Vector2(220, HEADROOM + 150))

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
	var blockers: Array[CourtProp] = []
	for child: Node in get_children():
		if child is CourtProp:
			blockers.append(child)
	for x: int in range(first.x, last.x + 1):
		for y: int in range(first.y, last.y + 1):
			var point := Vector2(x, y) * CELL
			if not walkable(point, inner, holes, blockers):
				grid.set_point_solid(Vector2i(x, y))
	return grid

func walkable(point: Vector2, inner: Array[PackedVector2Array], holes: Array[PackedVector2Array], blockers: Array[CourtProp]) -> bool:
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
	for prop: CourtProp in blockers:
		if point.distance_to(prop.position) < prop.radius + CLEARANCE:
			return false
	return true
