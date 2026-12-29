class_name WorldView
extends Node

# Gemeinsame Weltprojektion für Kampfräume und Hub.
# Die Welt wird in Y auf PROJECTION gestaucht. Das Artwork ist für 0,65 gerendert (asin(0,65) ≈ 40,5°).
# Menüs und HUD liegen auf CanvasLayern und bleiben davon unberührt.
const PROJECTION := 0.65
# Bildausschnitt: kleiner als 1 zeigt mehr vom Raum. HUD und Menüs skalieren nicht mit.
const ZOOM := 0.75
# Kritisch gedämpfte Annäherung: je größer, desto straffer folgt die Kamera.
const STIFFNESS := 4.5
var stiffness := STIFFNESS
# Vorausblick in Laufrichtung, in Sekunden Weg.
var lead := 0.0
var drift := Vector2.ZERO

# Schneller zählt für den Vorausblick nicht, sonst reißt jeder Dash die Kamera mit.
const LEAD_SPEED := 260.0
# So schnell schwenkt der Vorausblick in eine neue Richtung.
const SWAY := 2.5

var target: Node2D
var bounds := Rect2(0,0,1280,720)
# Vorausblick in Weltpixeln entlang der Blickrichtung des Ziels.
var lookahead := 0.0
var shake := Vector2.ZERO
# Kurzer Zoom zur Bildmitte bei harten Treffern (0,03 = 3 % näher).
var punch := 0.0
var focus := Vector2.ZERO
var speed := Vector2.ZERO
var started := false

# Bildschirmversatz einer Weltposition ohne Kamera.
static func project(point: Vector2) -> Vector2:
	return Vector2(point.x, point.y*PROJECTION)

func setup(actor: Node2D, room_bounds: Rect2) -> void:
	target = actor
	bounds = room_bounds
	snap()

func snap() -> void:
	if is_instance_valid(target):
		focus = goal()
	speed = Vector2.ZERO
	drift = Vector2.ZERO
	started = true
	apply()

func goal() -> Vector2:
	var point := (target as Fighter).seen() if target is Fighter else target.global_position
	if lookahead > 0 and "facing" in target:
		point += (target.facing as Vector2) * lookahead
	return point+drift

# Echtzeit übergeben, damit die Kamera während der Zeitlupe nicht hängen bleibt.
func step(dt: float) -> void:
	if not started:
		snap()
	if is_instance_valid(target) and dt > 0:
		if lead > 0 and target is Hunter:
			drift = drift.lerp(target.velocity.limit_length(LEAD_SPEED)*lead,1.0-exp(-SWAY*dt))
		var error := focus - goal()
		var accel := -stiffness*stiffness*error - 2.0*stiffness*speed
		speed += accel*dt
		focus += speed*dt
	apply()

func screen_size() -> Vector2:
	return get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(1280,720)

func origin() -> Vector2:
	var screen := screen_size()
	var area := Rect2(project(bounds.position)*ZOOM, bounds.size*Vector2(1,PROJECTION)*ZOOM)
	var center := project(focus)*ZOOM
	var result := Vector2.ZERO
	for axis: int in 2:
		if area.size[axis] <= screen[axis]:
			result[axis] = (screen[axis]-area.size[axis])*0.5 - area.position[axis]
		else:
			var lowest := area.position[axis] + screen[axis]*0.5
			var highest := area.end[axis] - screen[axis]*0.5
			result[axis] = screen[axis]*0.5 - clampf(center[axis],lowest,highest)
	return result

func current() -> Transform2D:
	var middle := screen_size()*0.5
	var near := 1.0 + punch
	return Transform2D(Vector2(ZOOM*near,0), Vector2(0,PROJECTION*ZOOM*near), middle + (origin()-middle)*near + shake)

func apply() -> void:
	if is_inside_tree():
		get_viewport().canvas_transform = current()

func to_screen(point: Vector2) -> Vector2:
	return current() * point

func _exit_tree() -> void:
	get_viewport().canvas_transform = Transform2D.IDENTITY
