class_name FxZone
extends Node2D

# Fläche am Boden im Tusche-Stil: Frost, Gift und Glut, die liegen bleiben, oder die Marke vor einem Einschlag.
var kind := "mark"
var radius := 80.0
var tone := Color.WHITE
var seconds := 1.0
var age := 0.0
var things: Array[Sprite2D] = []

static func lay(parent: Node, at: Vector2, size: float, time: float, color: Color, what := "mark") -> FxZone:
	var zone := FxZone.new()
	zone.position = at
	zone.radius = size
	zone.seconds = time
	zone.tone = Color(color,1)
	zone.kind = what
	parent.add_child(zone)
	return zone

func _ready() -> void:
	material = PowerBody.unlit_material()
	var what: String = {"frost":"shards","burn":"flame"}.get(kind,"")
	if what == "":
		return
	for i: int in 7:
		var thing := FxSkin.picture(self,what,tone)
		thing.position = Vector2.from_angle(i*TAU/6+0.3)*radius*(0.78 if i < 6 else 0.0)
		thing.offset = Vector2(0,-42 if kind == "frost" else -165)
		thing.frame = i%3
		things.append(thing)

func _process(dt: float) -> void:
	age += dt
	if age >= seconds:
		queue_free()
		return
	var grown := minf(1,age*6)
	modulate.a = clampf((seconds-age)*4,0,1)
	for i: int in things.size():
		var big := (0.9 if kind == "frost" else 0.42)*(1.25 if i == 6 else 0.85+0.12*(i%3))
		things[i].scale = Vector2(big,big*grown/WorldView.PROJECTION)*FxSkin.PIXEL
		if kind == "burn":
			things[i].frame = int(age*16+i*3)%8
	queue_redraw()

# Unruhiger Rand, wie mit dem Pinsel gezogen.
func rim(size: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i: int in 41:
		var a := TAU*(i%40)/40
		points.append(Vector2.from_angle(a)*size*(1+0.035*sin(a*5+1)+0.03*sin(a*9)))
	return points

func _draw() -> void:
	var size := radius*minf(1,0.5+age*4)
	var edge := rim(size)
	draw_colored_polygon(edge.slice(0,40),Color(tone.darkened(0.2),0.42))
	draw_polyline(edge,FxSkin.INK,11,true)
	draw_polyline(edge,tone,5,true)
	match kind:
		"mark":
			# Der innere Ring läuft zu, bis es einschlägt.
			var left := 1.0-age/seconds
			var inner := rim(size*(0.12+0.82*left))
			draw_polyline(inner,FxSkin.INK,8,true)
			draw_polyline(inner,tone.lerp(Color.WHITE,0.6),3.5,true)
		"poison":
			for i: int in 9:
				var t := fmod(age*0.9+i*0.37,1.0)
				var at := Vector2.from_angle(i*2.4)*size*sqrt((i+0.6)/9.0)*0.85
				var r := (6.0+i%3*4)*sin(minf(1,t*1.15)*PI*0.5)
				if t > 0.87:
					continue
				draw_circle(at,r+3,FxSkin.INK)
				draw_circle(at,r,tone)
				draw_circle(at-Vector2(r,r)*0.3,r*0.35,tone.lerp(Color.WHITE,0.8))
