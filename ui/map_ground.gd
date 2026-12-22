class_name MapGround
extends Node2D

# Der ruhige Grund der Karte: eine Fläche, der Fluss als Band und der Dom als Schattenriss.
const SIZE := Vector2(960,720)
const CENTER := 480.0
const START := 676.0
const SPREAD := 92.0
const STEP := 46.0
const BOSS := Vector2(480,72)
const FLOOR := Color("111622")
const WATER := Color("182a38")
const SHADOW := Color("1a2030")

func refresh() -> void:
	queue_redraw()

static func at(stop: MapGenerator.Stop) -> Vector2:
	if stop.depth == MapGenerator.LAST:
		return BOSS
	if stop.depth == 0:
		return Vector2(CENTER,START)
	var y := START - stop.depth*STEP - (22 if stop.depth > MapGenerator.RIVER else 0)
	return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*10,y + stop.jitter.y*4)

static func river(x: float) -> float:
	return START - (MapGenerator.RIVER + 0.5)*STEP - 11 + sin(x/140.0)*6

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,SIZE),FLOOR)
	var flow := PackedVector2Array()
	for i: int in 49:
		flow.append(Vector2(i*20.0,river(i*20.0)))
	draw_polyline(flow,WATER,20)
	# Dom: Schiff mit Giebel und zwei Türmen
	for shape: PackedVector2Array in [
		PackedVector2Array([Vector2(-80,75),Vector2(-80,-20),Vector2(0,-90),Vector2(80,-20),Vector2(80,75)]),
		PackedVector2Array([Vector2(-140,75),Vector2(-140,-50),Vector2(-108,-125),Vector2(-76,-50),Vector2(-76,75)]),
		PackedVector2Array([Vector2(76,75),Vector2(76,-50),Vector2(108,-125),Vector2(140,-50),Vector2(140,75)])]:
		draw_colored_polygon(Transform2D(0,Vector2(0.55,0.55),0,BOSS)*shape,SHADOW)
