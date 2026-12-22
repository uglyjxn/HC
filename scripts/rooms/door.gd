class_name TownDoor
extends Node2D

# Ausgang eines Raums. Die Torgrafik kommt aus der Wand (CourtWall.GATE).
# Name und Lohn des nächsten Raums zeigt DoorSign.
var target: MapGenerator.Stop
var unlocked := false
var near := false
var time := 0.0

func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func _process(delta: float) -> void:
	time += delta
	queue_redraw()

func _draw() -> void:
	# In Bildschirmpixeln zeichnen, damit Schild und Schrift nicht mitgestaucht werden.
	draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1.0/WorldView.PROJECTION))
	DoorSign.draw(self, target, unlocked, near, time)
	if target in RunManager.marked:
		# Kreidekreuz: Dieses Ziel ist auf der Karte markiert.
		var spot := Vector2(-98, -176)
		for arm: Vector2 in [Vector2(20,22),Vector2(-20,22)]:
			draw_line(spot-arm*0.6,spot+arm*0.6,Color("ff5b4d55"),8,true)
			draw_line(spot-arm*0.6,spot+arm*0.6,Color("ff5b4d"),4,true)
	if near and unlocked:
		# Unterhalb von Elias, der höchstens 57 Pixel vor der Schwelle steht.
		DoorSign.write(self, "E / A   •   Betreten", UiStyle.font("fett"), 20, Vector2(0, 84), 260, DoorSign.CREAM, 6)
