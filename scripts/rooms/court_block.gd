class_name CourtBlock
extends StaticBody2D

# Freistehender Mauerblock als Deckung mitten im Raum.
# Der Ursprung liegt in der Mitte der Vorderkante (Fußpunkt für die Y-Sortierung),
# die Grundfläche reicht nach Norden. Die Vorderseite ist ein Ausschnitt aus wall.png,
# der Deckel nimmt die Farben der Mauerkrone der Hofwände auf.
const ART := preload("res://assets/hub/wall.png")
const TILE := 724.0
const FADED := 0.35
# Weltpixel: Breite und Tiefe der Grundfläche.
@export var size := Vector2(220, 140)
# Bildschirmpixel: sichtbare Höhe der Vorderseite.
@export var height := 150.0
@export var kind := CourtWall.Kind.NICHE
var viewer: Node2D

func _ready() -> void:
	add_to_group(&"court_occluder")
	collision_layer = 1
	collision_mask = 0
	var shape := RectangleShape2D.new()
	shape.size = size
	var collider := CollisionShape2D.new()
	collider.shape = shape
	collider.position = Vector2(0, -size.y*0.5)
	add_child(collider)

func footprint() -> Rect2:
	return Rect2(position + Vector2(-size.x*0.5, -size.y), size)

# Elias steht hinter dem Block und wird von ihm verdeckt.
func hides(point: Vector2) -> bool:
	var local := point - global_position
	var q := WorldView.PROJECTION
	return absf(local.x) < size.x*0.5 + 24 and local.y < -size.y + 4 and -local.y*q < size.y*q + height + 40

func _process(delta: float) -> void:
	var goal := FADED if is_instance_valid(viewer) and hides(viewer.global_position) else 1.0
	modulate.a = move_toward(modulate.a, goal, delta*3.0)

func _draw() -> void:
	var q := WorldView.PROJECTION
	# In Bildschirmpixeln um die Vorderkante zeichnen.
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/q))
	if has_meta("cover"):
		var img: Texture2D = get_meta("cover")
		var k := size.x/219.0
		draw_texture_rect(img,Rect2(-160*k,-280*k,320*k,304*k),false)
		return
	if get_parent().has_meta("dom"):
		var img: Texture2D = preload("res://art/tomb.png") if position.y < 800 else preload("res://art/brazier.png")
		draw_texture_rect(img,Rect2(-126,-220,252,252),false)
		return
	var w := size.x
	var depth := size.y*q
	draw_rect(Rect2(-w*0.5 + 14, -depth + 10, w + 22, depth + 16), Color("090c2190"))
	# Vorderseite: unterer Teil der Wandkachel im Maßstab der Hofwände, bei Bedarf wiederholt.
	var ratio := TILE / (CourtWall.HEIGHT*CourtWall.upright())
	var source_height := minf(TILE, height*ratio)
	var piece := TILE / ratio
	var x := -w*0.5
	while x < w*0.5 - 0.5:
		var span := minf(piece, w*0.5 - x)
		draw_texture_rect_region(ART, Rect2(x, -height, span, height), Rect2(TILE*int(kind), TILE - source_height, span*ratio, source_height))
		x += span
	draw_rect(Rect2(-w*0.5, -height, w, height), Color("0c1020"), false, 3)
	# Deckel
	var top := Rect2(-w*0.5, -height - depth, w, depth)
	draw_rect(top, Color("221d34"))
	draw_rect(top.grow(-8), Color("383346"))
	draw_rect(top.grow(-16), Color("2b2539"))
	var stone := preload("res://assets/hub/floor.png")
	draw_texture_rect_region(stone, top.grow(-16), Rect2(0, 0, 300, 300*top.size.y/maxf(1.0, top.size.x)), Color(0.75, 0.72, 0.85))
	draw_rect(Rect2(-w*0.5, -height - 4, w, 4), Color("a3a6bc"))
	draw_rect(top, Color("0c1020"), false, 3)
