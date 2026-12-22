class_name CourtFloor
extends Node2D

# Boden des Hofs als frei formbares Polygon. floor.png ist eine Draufsicht und wird
# wie in court.js um 45° gedreht, auf 48 % verkleinert und endlos wiederholt.
# Die Weltprojektion staucht den Boden, daher braucht er keine eigene Y-Skalierung.
const ART := preload("res://assets/hub/floor.png")
const DEEP := {"crypt": preload("res://assets/crypt/floor.png"), "siel": preload("res://assets/siele/floor.png")}
const TILE_SCALE := 0.48
@export var outline := PackedVector2Array()
@export var tint := Color("21183161")

func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED

func uv(point: Vector2) -> Vector2:
	return point.rotated(-PI/4) / (ART.get_width()*TILE_SCALE)

func _draw() -> void:
	if outline.size() < 3:
		return
	var uvs := PackedVector2Array()
	for point: Vector2 in outline:
		uvs.append(uv(point))
	var id: String = get_parent().get_parent().get_meta("district","")
	draw_colored_polygon(outline, Color.WHITE, uvs, DEEP.get(id.get_slice("_",0),ART))
	draw_colored_polygon(outline, tint)
	if get_parent().get_parent().has_meta("district"): return
	if get_parent().get_parent().has_meta("dom"):
		draw_texture(preload("res://art/paving.png"), Vector2.ZERO)
		return
	# Eingelegte Messinglinien, auf die Bodenfläche beschnitten.
	for turn: int in 2:
		for offset: float in [-124, -119, 119, 124]:
			var line := PackedVector2Array([Vector2(offset,-1600), Vector2(offset,1600)])
			for i: int in 2:
				line[i] = line[i].rotated(PI/4 + turn*PI/2)
			for piece: PackedVector2Array in Geometry2D.intersect_polyline_with_polygon(line, outline):
				draw_polyline(piece, Color("b5956666"), 2)
	# Randbänder von außen nach innen, wie die Konturstriche in court.js.
	var closed := outline.duplicate()
	closed.append(outline[0])
	for band: Array in [[102.0, Color("0c1020")], [84.0, Color("ac885b")], [66.0, Color("242030")], [21.0, Color("0c1020")], [17.0, Color("ac885b")]]:
		draw_polyline(closed, band[1], band[0], true)
