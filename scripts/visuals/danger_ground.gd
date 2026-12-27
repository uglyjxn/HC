class_name DangerGround
extends Node2D

# Zeichnet alle Warnungen der Gegner gemeinsam auf den Boden, unter Figuren und Requisiten.
# Überlappende Flächen verschmelzen zu einer mit einem Rand. Was Elias gerade treffen würde, leuchtet,
# alles andere bleibt gedämpft. Die Füllung erreicht den Rand im Moment des Schlags.
const FILL := Color(1,0.06,0.13)
const EDGE := Color("ff4a56")
const SHADE := Color("2a0714")
# Ab diesem Abstand zur Fläche gilt eine Warnung Elias, ab dem zweiten nicht mehr.
const NEAR := 45.0
const AWAY := 85.0
# Schmale Linien sind nur Schussrichtungen: ein kurzer Strich, bis zu Elias nur, wenn sie ihn treffen.
const THIN := 8.0
const STUB := 120.0
# Vorschau der drei Fassungen: 0 ruhig, 1 verschmolzen und gleich stark, 2 nur Ränder.
static var style := 0

class Mark:
	var node: Node2D
	var actor: Revenant
	var loud := false
	var parts: Array[PackedVector2Array] = []

var marks: Array[Mark] = []
var key := PackedInt64Array()
# [Vieleck, leuchtet] ohne Überlappung und [Randstück, leuchtet].
var fills: Array[Array] = []
var edges: Array[Array] = []

static func add(actor: Revenant, node: Node2D) -> void:
	var ground: DangerGround
	for child: Node in actor.get_parent().get_children():
		if child is DangerGround and not child.is_queued_for_deletion():
			ground = child
			break
	if ground == null:
		ground = DangerGround.new()
		ground.z_index = -1
		actor.get_parent().add_child(ground)
	var mark := Mark.new()
	mark.node = node
	mark.actor = actor
	ground.marks.append(mark)

static func ring(at: Vector2, size: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i: int in 48:
		points.append(at+Vector2.from_angle(i*TAU/48)*size)
	return points

static func lane(from: Vector2, to: Vector2, width: float) -> PackedVector2Array:
	var side := from.direction_to(to).orthogonal()*width*0.5
	return PackedVector2Array([from-side,to-side,to+side,from+side])

static func sector(box: HitboxComponent, size: float) -> PackedVector2Array:
	if box.angle_fx >= TAU-0.01:
		return ring(box.position,size)
	var points := PackedVector2Array([box.position])
	for i: int in 33:
		points.append(box.position+Vector2.from_angle(box.rotation+box.angle_fx*(i/32.0-0.5))*size)
	return points

static func thin(node: Node2D) -> bool:
	return node is Line2D and node.width <= THIN

static func track(line: Line2D) -> PackedVector2Array:
	var points := line.points
	for i: int in points.size():
		points[i] += line.position
	return points

static func progress(mark: Mark) -> float:
	if mark.node is TollBell:
		return mark.node.progress()
	if mark.node is HitboxComponent and mark.node.fuse > 0:
		return clampf(mark.node.burnt/mark.node.fuse,0,1)
	return clampf(1.0-mark.actor.timer/maxf(0.01,mark.actor.data.warning),0,1)

# Abstand eines Punkts zur gefährlichen Fläche, innen negativ.
static func distance(node: Node2D, at: Vector2) -> float:
	if node is Line2D:
		var points := track(node)
		var best := INF
		for i: int in points.size()-1:
			best = minf(best,at.distance_to(Geometry2D.get_closest_point_to_segment(at,points[i],points[i+1])))
		return best-node.width*0.5
	if node is TollBell:
		return at.distance_to(node.position)-node.radius
	var box := node as HitboxComponent
	var away := at.distance_to(box.position)
	var turn := maxf(0,absf(angle_difference(box.rotation,box.position.angle_to_point(at)))-box.angle_fx*0.5)
	return maxf(away-box.size_fx,away*sin(minf(turn,PI*0.5)))

static func shapes(node: Node2D) -> Array[PackedVector2Array]:
	var found: Array[PackedVector2Array] = []
	if node is TollBell:
		found.append(ring(node.position,node.radius))
	elif node is HitboxComponent:
		found.append(sector(node,node.size_fx))
	elif node is Line2D:
		var points := track(node)
		for i: int in points.size()-1:
			# An Abprallern greifen die Stücke ineinander.
			var ahead: Vector2 = points[i].direction_to(points[i+1])*node.width*0.5
			found.append(lane(points[i]-(ahead if i > 0 else Vector2.ZERO),points[i+1]+(ahead if i < points.size()-2 else Vector2.ZERO),node.width))
	return found

func _process(_dt: float) -> void:
	marks = marks.filter(func(mark: Mark) -> bool:
		return is_instance_valid(mark.node) and not mark.node.is_queued_for_deletion() and is_instance_valid(mark.actor))
	var now := PackedInt64Array()
	for mark: Mark in marks:
		if mark.parts.is_empty() and not thin(mark.node):
			mark.parts = shapes(mark.node)
		var away := distance(mark.node,mark.actor.target.position) if is_instance_valid(mark.actor.target) else INF
		mark.loud = style > 0 or away < (AWAY if mark.loud else NEAR)
		now.append_array([mark.node.get_instance_id(),int(mark.loud)])
	if now != key:
		key = now
		blend()
	queue_redraw()

static func span(shape: PackedVector2Array) -> float:
	var total := 0.0
	for i: int in shape.size():
		total += shape[i].cross(shape[(i+1) % shape.size()])
	return absf(total)*0.5

# Nur wenn eine Warnung dazukommt, verschwindet oder ihre Stärke wechselt.
func blend() -> void:
	fills.clear()
	edges.clear()
	var all: Array[Array] = []
	for mark: Mark in marks:
		for part: PackedVector2Array in mark.parts:
			# Mehrere Gegner zielen oft auf genau dieselbe Stelle.
			var twin := all.any(func(other: Array) -> bool:
				return other[0].size() == part.size() and other[0][0].distance_to(part[0]) < 2 and other[0][part.size()/2].distance_to(part[part.size()/2]) < 2 and (other[1] or not mark.loud))
			if not twin:
				all.append([part,mark.loud,span(part)])
	all.sort_custom(func(a: Array, b: Array) -> bool:
		return a[2] > b[2] if a[1] == b[1] else a[1])
	for i: int in all.size():
		var shape: PackedVector2Array = all[i][0]
		var pieces: Array[PackedVector2Array] = [shape]
		for j: int in i:
			var rest: Array[PackedVector2Array] = []
			for piece: PackedVector2Array in pieces:
				var cut := Geometry2D.clip_polygons(piece,all[j][0])
				if cut.any(Geometry2D.is_polygon_clockwise):
					# Ein Loch kann Godot nicht füllen, dann bleibt das Stück ganz.
					rest.append(piece)
				else:
					rest.append_array(cut)
			pieces = rest
		for piece: PackedVector2Array in pieces:
			if span(piece) > 12:
				fills.append([piece,all[i][1]])
		var closed := shape.duplicate()
		closed.append(shape[0])
		var lines: Array[PackedVector2Array] = [closed]
		for j: int in all.size():
			# Der Rand einer leuchtenden Fläche läuft über gedämpfte hinweg.
			if j == i or (all[i][1] and not all[j][1]):
				continue
			var rest: Array[PackedVector2Array] = []
			for line: PackedVector2Array in lines:
				rest.append_array(Geometry2D.clip_polyline_with_polygon(line,all[j][0]))
			lines = rest
		for line: PackedVector2Array in lines:
			if line.size() > 1:
				edges.append([line,all[i][1]])

func _draw() -> void:
	if style < 2:
		for fill: Array in fills:
			draw_colored_polygon(fill[0],Color(FILL,0.14 if fill[1] else 0.09))
		for mark: Mark in marks:
			if mark.loud and not mark.parts.is_empty():
				swell(mark)
	for edge: Array in edges:
		if edge[1]:
			draw_polyline(edge[0],Color(SHADE,0.55),6,true)
	for edge: Array in edges:
		draw_polyline(edge[0],EDGE if edge[1] else Color(EDGE,0.38),2.5 if edge[1] else 1.5,true)
	for mark: Mark in marks:
		if thin(mark.node):
			aim(mark)
		elif style == 2:
			swell(mark)

# Die Füllung wächst vom Gegner oder von der Mitte aus bis zum Rand.
func swell(mark: Mark) -> void:
	var t := progress(mark)
	if t < 0.04:
		return
	var tone := Color(FILL,0.16+0.2*t)
	var grown: PackedVector2Array
	if mark.node is Line2D:
		var points := track(mark.node)
		var total := 0.0
		for i: int in points.size()-1:
			total += points[i].distance_to(points[i+1])
		var left := total*t
		for i: int in points.size()-1:
			var part := minf(left,points[i].distance_to(points[i+1]))
			if part > 1:
				grown = lane(points[i],points[i].move_toward(points[i+1],part),mark.node.width)
				show_swell(grown,tone)
			left -= part
		return
	if mark.node is TollBell:
		grown = ring(mark.node.position,mark.node.radius*t)
	else:
		grown = sector(mark.node,mark.node.size_fx*t)
	show_swell(grown,tone)

func show_swell(shape: PackedVector2Array, tone: Color) -> void:
	if style < 2:
		draw_colored_polygon(shape,tone)
	else:
		shape.append(shape[0])
		draw_polyline(shape,Color("ffe2aa",0.7),1.5,true)

func aim(mark: Mark) -> void:
	var points := track(mark.node)
	var t := progress(mark)
	var from := points[0].move_toward(points[1],34)
	var to := from.move_toward(points[1],STUB)
	if mark.loud:
		var ahead: float = points[0].distance_to(mark.actor.target.position)+30 if style == 0 else INF
		to = points[0].move_toward(points[1],maxf(STUB,ahead))
	var tone := Color(EDGE,(0.35+0.5*t) if mark.loud else 0.5)
	draw_polyline_colors(PackedVector2Array([from,to]),PackedColorArray([tone,Color(EDGE,tone.a*0.25)]),3.0 if mark.loud else 2.0,true)
