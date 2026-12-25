class_name CourtGlow
extends Sprite2D

# Additiver Lichtfleck. Der Compatibility-Renderer braucht dafür keine 2D-Lichter.
# Liegt in Weltkoordinaten und wird mit der Welt gestaucht, wie die Lichter in court.js.
@export var radius := 325.0
@export var tint := Color("ff912a")
# Aufrechte Lichter (Laternenflamme) bleiben auf dem Bildschirm rund.
@export var upright := false

# Harte, eckige Lichtstufen statt eines weichen Verlaufs (tools/scenery/ground.py glow).
const FALLOFF := preload("res://art/glow.png")

# Ein Material für alle Lichter. Es bleibt über Raumwechsel hinweg bestehen: Sonst verwirft Godot
# den Shader mit dem letzten Licht und übersetzt ihn im nächsten Raum neu (fast 1 s Standbild).
static var additive: CanvasItemMaterial

static func shared_material() -> CanvasItemMaterial:
	if additive == null:
		additive = CanvasItemMaterial.new()
		additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return additive

func _ready() -> void:
	texture = FALLOFF
	modulate = tint
	scale = Vector2(1.0, 1.0/WorldView.PROJECTION if upright else 1.0) * radius * 2.0 / FALLOFF.get_width()
	material = shared_material()
