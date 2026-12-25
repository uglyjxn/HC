class_name RoomLayout
extends Node2D

# Modularer Kampfraum nach dem Hades-Prinzip: ein Plateau über dem Abgrund.
# Der Grundriss ist ein Polygon in Weltkoordinaten. Die in wall_edges genannten Kanten
# (Index i = Kante von Punkt i zu Punkt i+1) werden Wände aus den Hof-Modulen, ein Door-Marker
# darauf wird zum Tor. Alle anderen Kanten sind Abbruchkanten: Sie zeigen die Steinflanke
# des Plateaus und sperren wie ein Abgrund (Ebene AbyssPit.LAYER), Schüsse fliegen darüber.
# Abgründe im Inneren sind AbyssPit-Kinder, Deckung sind CourtBlock- und CourtProp-Kinder.
@export var outline := PackedVector2Array()
@export var wall_edges := PackedInt32Array()
@export var floor_tint := Color("130f2190")
@export var segment := 300.0
const GATE := 300.0
const CELL := 16
# Freiraum der Wegsuche zu Rändern, Abgründen und Requisiten.
const CLEARANCE := 20.0
# Sichtbare Höhe der Plateauflanke unter einer Abbruchkante (Weltpixel).
const CLIFF := 150.0
# Höhe über der hintersten Kante, die die Kamera für die Wände mit zeigt (Weltpixel).
const HEADROOM := 420.0
# Rinne der Siele, falls der Raum eine hat.
var channel: SluiceChannel
# Untertassen in der Halle des Wassermanns.
var saucers: SaucerField

func _ready() -> void:
	y_sort_enabled = true
	if scene_file_path.ends_with("/court.tscn"):
		set_meta("dom",true)
		var below := preload("res://district/depths.gd").new()
		below.area = area()
		below.z_index = -15
		add_child(below)
		var flank := Node2D.new()
		flank.z_index = -10
		add_child(flank)
		Carve.flanks(flank,preload("res://art/vault400.png"),outline)
		add_child(preload("res://art/winter.gd").new())
	elif "/catacombs/" in scene_file_path:
		set_meta("district","crypt_"+scene_file_path.get_file().get_basename())
		floor_tint = Color("1d120a3d")
		add_child(preload("res://art/crypt_air.gd").new())
	elif "/sewers/" in scene_file_path:
		set_meta("district","siel_"+scene_file_path.get_file().get_basename())
		floor_tint = Color("04181c4a")
		add_child(preload("res://art/siel_air.gd").new())
	else:
		set_meta("district",scene_file_path.get_file().get_basename())
		add_child(preload("res://art/winter.gd").new())
	add_to_group(&"room_layout")
	channel = get_node_or_null("Channel") as SluiceChannel
	if scene_file_path.ends_with("/basin.tscn"):
		saucers = SaucerField.new()
		add_child(saucers)
	var ground := Node2D.new()
	ground.name = "Ground"
	ground.z_index = -10
	add_child(ground)
	var floor_art := CourtFloor.new()
	floor_art.outline = outline
	floor_art.tint = floor_tint
	ground.add_child(floor_art)
	if has_meta("district"):
		match region():
			"crypt": add_child(preload("res://district/crypt_dress.gd").new())
			"siel": add_child(preload("res://district/siel_dress.gd").new())
			_: add_child(preload("res://district/dress.gd").new())
	var cliffs := Node2D.new()
	cliffs.name = "Cliffs"
	cliffs.z_index = -9
	cliffs.draw.connect(draw_cliffs.bind(cliffs))
	add_child(cliffs)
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
		if i in wall_edges:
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
			add_child(edge_guard(from, to))
	for point: Vector2 in pillars:
		var pillar := CourtPillar.new()
		pillar.position = point
		walls.add_child(pillar)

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

# Plateauflanke: unter jeder Kante, über der Boden liegt, hängt die Steinwand ins Dunkel.
func draw_cliffs(canvas: Node2D) -> void:
	if has_meta("dom") or has_meta("district"):
		return
	for i: int in outline.size():
		if i in wall_edges:
			continue
		var from := outline[i]
		var to := outline[(i + 1) % outline.size()]
		if absf(to.x - from.x) < 1.0 or not Geometry2D.is_point_in_polygon((from + to) * 0.5 - Vector2(0, 8), outline):
			continue
		for band: Array in [[1.0, Color("0a0812")], [0.72, Color("1a1626")], [0.42, Color("2b2539")], [0.16, Color("3b3350")]]:
			var drop := Vector2(0, CLIFF * band[0])
			var face := PackedVector2Array([from, to, to + drop, from + drop])
			# Nur ins Leere zeichnen, nie über tiefer liegenden Boden.
			for piece: PackedVector2Array in Geometry2D.clip_polygons(face, outline):
				if piece.size() >= 3 and not Geometry2D.triangulate_polygon(piece).is_empty():
					canvas.draw_colored_polygon(piece, band[1])
		canvas.draw_line(from, to, Color("ac885b"), 5)

func is_back(index: int) -> bool:
	return index in wall_edges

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

# Bauweise des Raums: "crypt" für die Katakomben, "siel" für die Siele, sonst leer.
func region() -> String:
	var id: String = get_meta("district","")
	return id.get_slice("_",0) if id.begins_with("crypt_") or id.begins_with("siel_") else ""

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

func contains(point: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(point - global_position, outline)

# Kamerabereich: Grundriss plus Wandhöhe oben und die Plateauflanke unten.
func camera_bounds() -> Rect2:
	var box := area()
	return Rect2(box.position - Vector2(90, HEADROOM), box.size + Vector2(180, HEADROOM + CLIFF + 140))

# Raster für die Wegsuche der Gegner: Rand, Abgründe, Blöcke und Requisiten sind gesperrt.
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
	var blocks: Array[Rect2] = []
	for child: Node in get_children():
		if child is CourtProp:
			props.append(child)
		elif child is CourtBlock:
			blocks.append((child as CourtBlock).footprint().grow(CLEARANCE))
	for x: int in range(first.x, last.x + 1):
		for y: int in range(first.y, last.y + 1):
			var point := Vector2(x, y) * CELL
			if not walkable(point, inner, holes, props, blocks):
				grid.set_point_solid(Vector2i(x, y))
	return grid

func walkable(point: Vector2, inner: Array[PackedVector2Array], holes: Array[PackedVector2Array], props: Array[CourtProp], blocks: Array[Rect2]) -> bool:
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
	for rect: Rect2 in blocks:
		if rect.has_point(point):
			return false
	for prop: CourtProp in props:
		if point.distance_to(prop.position) < prop.radius + CLEARANCE:
			return false
	return true
