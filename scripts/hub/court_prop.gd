class_name CourtProp
extends StaticBody2D

# Aufrechtes Requisit mit Fußpunkt im Ursprung, Kollision am Fuß und Bodenschatten.
# Die Bilder rendert tools/props für 0,65. Höhe in Bildschirmpixeln wie in court.js.
@export var art: Texture2D
@export var height := 184.0
@export var radius := 22.0
# Bildschirmpixel vom Fußpunkt bis zur Unterkante des Bilds.
@export var foot := 12.0
# 0 = kein Sockel, sonst Eckenzahl der Sockelplatte.
@export var plinth := 4
@export var lantern := false
# Farbe des Lichts, wenn lantern an ist.
@export var glow := Color(1.0, 0.57, 0.16)
const FADED := 0.35
var viewer: Node2D
var sprite := Sprite2D.new()

func _ready() -> void:
	add_to_group(&"court_occluder")
	collision_layer = 1
	collision_mask = 0
	var shape := CircleShape2D.new()
	shape.radius = radius + 2
	var collider := CollisionShape2D.new()
	collider.shape = shape
	add_child(collider)
	var ground := Node2D.new()
	ground.z_index = -2
	ground.draw.connect(draw_ground.bind(ground))
	add_child(ground)
	if lantern:
		var pool := CourtGlow.new()
		pool.radius = 325
		pool.tint = Color(glow, 0.34)
		pool.z_index = -3
		add_child(pool)
	var k := height / art.get_height()
	sprite.texture = art
	sprite.scale = Vector2(k, k / WorldView.PROJECTION)
	sprite.offset = Vector2(0, -art.get_height()*0.5 + foot/k)
	add_child(sprite)
	if lantern:
		var flame := CourtGlow.new()
		flame.radius = 77
		flame.tint = Color(glow.lightened(0.2), 0.45)
		flame.position = Vector2(0, -height*0.74/WorldView.PROJECTION)
		flame.upright = true
		add_child(flame)

func width() -> float:
	return art.get_width() * height / art.get_height()

func hides(point: Vector2) -> bool:
	var local := point - global_position
	return local.y < 0 and absf(local.x) < width()*0.42 + 21 and -local.y*WorldView.PROJECTION < height + 12

func _process(delta: float) -> void:
	var goal := FADED if is_instance_valid(viewer) and hides(viewer.global_position) else 1.0
	sprite.modulate.a = move_toward(sprite.modulate.a, goal, delta*3.0)

func draw_ground(ground: Node2D) -> void:
	ground.draw_set_transform(Vector2(0,35), -0.53, Vector2(radius, radius+52)/64.0)
	ground.draw_circle(Vector2.ZERO, 64, Color("090c2190"))
	ground.draw_set_transform(Vector2.ZERO)
	if plinth <= 0:
		return
	for layer: Array in [[6.0, Color("151326")], [3.0, Color("827678")], [0.0, Color("383346")]]:
		var corners := PackedVector2Array()
		for i: int in plinth:
			corners.append(Vector2.from_angle(TAU*i/plinth) * (radius*1.22 + layer[0]))
		ground.draw_colored_polygon(corners, layer[1])
