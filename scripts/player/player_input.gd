class_name PlayerInput
extends Node

var mouse := false

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton or (event is InputEventMouseMotion and event.relative.length() > 1):
		mouse = true
	elif event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.25):
		mouse = false

func aim(actor: Fighter, movement: Vector2) -> Vector2:
	var stick := Input.get_vector("aim_left","aim_right","aim_up","aim_down")
	if mouse and actor.get_local_mouse_position().length() > 3:
		return actor.get_local_mouse_position().normalized()
	if stick.length() > 0:
		return (stick / actor.get_canvas_transform().get_scale()).normalized()
	return movement.normalized() if movement.length() else actor.facing