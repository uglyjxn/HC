class_name CourtGlow
extends Sprite2D

# Additiver Lichtfleck. Der Compatibility-Renderer braucht dafür keine 2D-Lichter.
# Liegt in Weltkoordinaten und wird mit der Welt gestaucht, wie die Lichter in court.js.
@export var radius := 325.0
@export var tint := Color("ff912a")
# Aufrechte Lichter (Laternenflamme) bleiben auf dem Bildschirm rund.
@export var upright := false

static var falloff: GradientTexture2D

static func shared_texture() -> GradientTexture2D:
	if falloff == null:
		var ramp := Gradient.new()
		ramp.set_color(0, Color(1,1,1,1))
		ramp.set_color(1, Color(1,1,1,0))
		ramp.add_point(0.45, Color(1,1,1,0.38))
		falloff = GradientTexture2D.new()
		falloff.gradient = ramp
		falloff.fill = GradientTexture2D.FILL_RADIAL
		falloff.fill_from = Vector2(0.5,0.5)
		falloff.fill_to = Vector2(1.0,0.5)
		falloff.width = 256
		falloff.height = 256
	return falloff

# Ein Material für alle Lichter. Es bleibt über Raumwechsel hinweg bestehen: Sonst verwirft Godot
# den Shader mit dem letzten Licht und übersetzt ihn im nächsten Raum neu (fast 1 s Standbild).
static var additive: CanvasItemMaterial

static func shared_material() -> CanvasItemMaterial:
	if additive == null:
		additive = CanvasItemMaterial.new()
		additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return additive

func _ready() -> void:
	texture = shared_texture()
	modulate = tint
	scale = Vector2(1.0, 1.0/WorldView.PROJECTION if upright else 1.0) * radius / 128.0
	material = shared_material()
