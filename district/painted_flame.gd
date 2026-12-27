class_name PaintedFlame
extends Node2D

# Kerzenflamme mit Tuscherand und Rauchfaden, dazu ein weicher Schein. height = Docht über dem Boden in Weltpixeln.
var height := 0.0
var colors: Array = [Color("1fd98a"),Color("e6fff0")]
var time := randf()*20.0
var size := randf_range(0.85,1.2)
# Dreißigmal je Sekunde reicht fürs Flackern, jede Flamme in ihrem eigenen Takt.
const BEAT := 1.0/30.0
var wait := randf()*BEAT
# Halbe Breite der Flamme je Stützpunkt, von unten nach oben.
static var girth := PackedFloat32Array(range(10).map(func(i: int) -> float: return sin(PI*pow(i/9.0,0.55))*(1.0-i/9.0*0.35)*7.0))

func _ready() -> void:
	var halo := CourtGlow.new()
	halo.radius = 70
	halo.tint = Color(colors[0],0.11)
	halo.upright = true
	halo.position.y = -height-14.0/WorldView.PROJECTION
	add_child(halo)

func _process(delta: float) -> void:
	time += delta
	wait -= delta
	if wait > 0:
		return
	wait = maxf(0.0,wait+BEAT)
	# Ein Raum hat über hundert Flammen, die meisten liegen außerhalb des Bilds.
	if get_viewport_rect().grow(150).has_point(get_global_transform_with_canvas().origin):
		queue_redraw()

func tongue(k: float, h: float) -> PackedVector2Array:
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for i: int in 10:
		var t := i/9.0
		var wide := girth[i]*k
		var sway := (sin(time*7.0-t*4.0)*2.4+sin(time*12.3-t*6.0)*1.2)*t*t
		left.append(Vector2(sway-wide,-t*h))
		right.append(Vector2(sway+wide,-t*h))
	right.reverse()
	left.append_array(right.slice(1,9))
	return left

func _draw() -> void:
	draw_set_transform(Vector2(0,-height),0,Vector2(size,size/WorldView.PROJECTION))
	var h := 27.0+sin(time*9.0)*2.5
	var shape := tongue(1.0,h)
	var edge := shape.duplicate()
	edge.append(shape[0])
	draw_colored_polygon(shape,colors[0])
	draw_colored_polygon(tongue(0.55,h*0.62),colors[1])
	draw_polyline(edge,Color("05070b"),1.6,true)
	# Rauchfaden aus dem Bild gezogen, wird nach oben dünner.
	var last := Vector2(0,-h-3)
	for i: int in 9:
		var t := (i+1)/9.0
		var next := Vector2(sin(time*2.1-t*7.0+size*9.0)*6.0*t,-h-3-t*46.0)
		draw_line(last,next,Color(colors[0],0.5*(1.0-t)),2.4*(1.0-t)+0.4,true)
		last = next
