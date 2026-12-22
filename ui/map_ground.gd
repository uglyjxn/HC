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

# Unter der Erde läuft die Karte von oben nach unten: die Treppe oben, die Gussgrube ganz unten.
const STAIRS := 58.0
const DEEP_STEP := 58.0
const PIT := Vector2(480,642)
const ROCK := Color("17130f")
const MOLD := Color("2a2018")
const BRICK := Color("0e1c1e")
const JOINT := Color("142a2c")
const TILE := Color("1d3a3a")
const CANAL := Color("1c5254")
var area := 0

func refresh() -> void:
	queue_redraw()

static func at(stop: MapGenerator.Stop) -> Vector2:
	if stop.area > 0:
		if stop.depth == MapGenerator.last(stop.area):
			return PIT
		if stop.depth == 0:
			return Vector2(CENTER,STAIRS)
		var down := STAIRS + stop.depth*DEEP_STEP + (22 if stop.depth > MapGenerator.AREAS[stop.area].river else 0)
		return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*10,down + stop.jitter.y*4)
	if stop.depth == MapGenerator.LAST:
		return BOSS
	if stop.depth == 0:
		return Vector2(CENTER,START)
	var y := START - stop.depth*STEP - (22 if stop.depth > MapGenerator.RIVER else 0)
	return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*10,y + stop.jitter.y*4)

static func river(x: float) -> float:
	return START - (MapGenerator.RIVER + 0.5)*STEP - 11 + sin(x/140.0)*6

# Der Grundwasserlauf quert die Katakomben, in den Sielen ist es der Hauptkanal.
static func undertow(x: float, area := 1) -> float:
	return STAIRS + (MapGenerator.AREAS[area].river + 0.5)*DEEP_STEP + 11 + sin(x/90.0)*9

func draw_below() -> void:
	draw_rect(Rect2(Vector2.ZERO,SIZE),FLOOR)
	# Erdreich: Schichten, die nach unten dunkler werden, und das Fundament des Doms darüber.
	for i: int in 5:
		var top := 150.0*i
		var edge := PackedVector2Array([Vector2(0,top+150)])
		for x: int in 25:
			edge.append(Vector2(x*40.0,top+sin(x*0.9+i*2.0)*8))
		edge.append(Vector2(960,top+150))
		draw_colored_polygon(edge,ROCK.darkened(i*0.09))
	for x: int in 9:
		draw_rect(Rect2(120*x-20,0,40,20),SHADOW)
	draw_rect(Rect2(0,0,960,9),SHADOW)
	var flow := PackedVector2Array()
	for i: int in 49:
		flow.append(Vector2(i*20.0,undertow(i*20.0)))
	draw_polyline(flow,WATER,20)
	# Die Glockenform um die Gussgrube.
	var bell := PackedVector2Array([Vector2(-26,-92),Vector2(-62,-74),Vector2(-78,-20),Vector2(-92,30),Vector2(-128,66),Vector2(128,66),Vector2(92,30),Vector2(78,-20),Vector2(62,-74),Vector2(26,-92)])
	draw_colored_polygon(Transform2D(0,PIT)*bell,MOLD)
	draw_arc(PIT+Vector2(0,-98),13,0,TAU,24,MOLD,7,true)

# Kanalnetz im Schnitt: Sammler mit Zuläufen, unten das Strudelbecken.
func draw_sewers() -> void:
	draw_rect(Rect2(Vector2.ZERO,SIZE),BRICK)
	for row: int in 25:
		var y := row*30.0
		draw_line(Vector2(0,y),Vector2(960,y),JOINT,1.5)
		for x: int in 17:
			var at := x*60.0+(30.0 if row % 2 else 0.0)
			draw_line(Vector2(at,y),Vector2(at,y+30),JOINT,1.5)
	# Die Gussgrube sitzt als Schatten über der Decke.
	draw_rect(Rect2(0,0,960,12),MOLD)
	draw_colored_polygon(PackedVector2Array([Vector2(410,0),Vector2(550,0),Vector2(530,24),Vector2(430,24)]),MOLD)
	for side: int in [-1,1]:
		for j: int in 3:
			var from := Vector2(480+side*480,110+j*62)
			var pipe := PackedVector2Array([from,from-Vector2(side*(70-j*14),0),Vector2(from.x-side*(100-j*14),undertow(from.x,2))])
			draw_polyline(pipe,TILE,30,true)
			draw_polyline(pipe,CANAL,13,true)
	var flow := PackedVector2Array()
	for i: int in 49:
		flow.append(Vector2(i*20.0,undertow(i*20.0,2)))
	draw_polyline(flow,TILE,42,true)
	draw_polyline(flow,CANAL,24,true)
	draw_circle(PIT,112,TILE)
	draw_circle(PIT,98,CANAL.darkened(0.35))
	for arm: int in 13:
		var line := PackedVector2Array()
		for i: int in 14:
			line.append(PIT+Vector2.from_angle(arm*TAU/13+i*0.13)*lerpf(98,30,i/13.0))
		draw_polyline(line,CANAL,4,true)

func _draw() -> void:
	if area > 0:
		if area == 1:
			draw_below()
		else:
			draw_sewers()
		return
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
