class_name CourtWall
extends StaticBody2D

# Ein Wandsegment des Laternenhofs. Die Kante verläuft entlang der lokalen X-Achse,
# Richtung über die Drehung des Knotens. Die Wand steht aufrecht: Ihre Höhe wird
# mit cos(asin(PROJECTION)) projiziert, wie in court.js.
enum Kind { GATE, WINDOWS, NICHE }
const ART := preload("res://assets/hub/wall.png")
const CRYPT := preload("res://assets/crypt/wall.png")
const TILE := 724.0
const HEIGHT := 335.0
@export var kind := Kind.WINDOWS
@export var length := 340.0
# Fenster und Tor werfen warmes Licht auf den Boden.
@export var lit := true

static func upright() -> float:
	return sqrt(1.0 - WorldView.PROJECTION*WorldView.PROJECTION)

func _ready() -> void:
	collision_layer = 1
	collision_mask = 0
	var shape := RectangleShape2D.new()
	shape.size = Vector2(length + 24, 24)
	var collider := CollisionShape2D.new()
	collider.shape = shape
	add_child(collider)
	if lit and kind != Kind.NICHE:
		var glow := CourtGlow.new()
		glow.radius = 325
		glow.tint = Color(1.0, 0.57, 0.16, 0.42)
		glow.z_index = -3
		add_child(glow)

# Zeichenraum: X entlang der Kante in Bildschirmpixeln, Y senkrecht nach oben in Bildschirmpixeln.
func edge_space() -> Transform2D:
	var dir := Vector2.from_angle(global_rotation)
	var screen := Transform2D(Vector2(dir.x, dir.y*WorldView.PROJECTION), Vector2(0, upright()), Vector2.ZERO)
	var unsquash := Transform2D(Vector2.RIGHT, Vector2(0, 1.0/WorldView.PROJECTION), global_position)
	return global_transform.affine_inverse() * unsquash * screen

func _draw() -> void:
	draw_set_transform_matrix(edge_space())
	var half := length*0.5
	var id: String = get_parent().get_parent().get_meta("district","")
	if id in ["graveyard","churchyard"] and kind != Kind.GATE:
		for j in ceili(length/19):
			var x := -half+j*19
			draw_rect(Rect2(x,-219,6,219),Color("121423"))
			draw_line(Vector2(x,-216),Vector2(x,-7),Color("638b88"),2)
			draw_colored_polygon(PackedVector2Array([Vector2(x+3,-247),Vector2(x-6,-211),Vector2(x+12,-211)]),Color("9d896a"))
		for y in [-190,-160,-35]:
			draw_rect(Rect2(-half,y,length,10),Color("141723"))
			draw_rect(Rect2(-half,y,length,2),Color("788982"))
		return
	var crypt := id.begins_with("crypt")
	draw_texture_rect_region(CRYPT if crypt else ART, Rect2(-half-1, -HEIGHT, length+2, HEIGHT), Rect2(TILE*int(kind), 0, TILE, TILE))
	if crypt:
		# Unter der Erde gibt es keine Zinnen: Die Wand verliert sich im Gewölbe.
		for band: int in 5:
			draw_rect(Rect2(-half-1, -HEIGHT-16*(band+1), length+2, 17), Color("2c241f").darkened(0.18+band*0.17))
		draw_rect(Rect2(-half-1, -HEIGHT-2, length+2, 3), Color("8a7a5c"))
		return
	draw_rect(Rect2(-half, -HEIGHT-8, length, 10), Color("181428"))
	draw_rect(Rect2(-half, -HEIGHT-10, length, 3), Color("b9ccdc"))
	for n: int in 6:
		var x := -half + n*length/6.0
		draw_rect(Rect2(x, -HEIGHT-27, 27, 19), Color("221d34"))
		draw_rect(Rect2(x, -HEIGHT-28, 27, 3), Color("a3a6bc"))
		draw_rect(Rect2(x+3, -HEIGHT-24, 19, 12), Color("423751"))
