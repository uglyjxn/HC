class_name PlayerInput
extends Node

# Blickrichtung kommt nur von Maus oder rechtem Stick, nie aus der Bewegung.
var mouse := false
# Gezielt wird von Brusthöhe aus: Wer auf den Körper eines Gegners klickt, trifft ihn auch.
# 45 Bildschirmpixel über dem Fußpunkt, in Weltmaß umgerechnet.
const CHEST := Vector2(0, -45.0 / WorldView.PROJECTION)

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton or (event is InputEventMouseMotion and event.relative.length() > 1):
		mouse = true
	elif event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.25):
		mouse = false

func aim(actor: Fighter) -> Vector2:
	var stick := Input.get_vector("aim_left","aim_right","aim_up","aim_down")
	if stick.length() > 0:
		return (stick / actor.get_canvas_transform().get_scale()).normalized()
	# Lokale Mausposition berücksichtigt Kamera und Projektion schon.
	var pointer := actor.get_local_mouse_position() - CHEST
	if mouse and pointer.length() > 3:
		return pointer.normalized()
	return actor.facing