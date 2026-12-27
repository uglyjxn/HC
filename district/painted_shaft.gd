class_name PaintedShaft
extends Node2D

# Lichtstrahl von einem Fenster zum Boden, mit Streifen vom Maßwerk und treibendem Staub.
# rays: vier Paare [Punkt am Fenster, Punkt am Boden] in der Reihenfolge links unten, links oben, rechts oben, rechts unten.
var rays: Array[PackedVector2Array] = []
var tint := Color("8f6bff")
var time := randf()*30.0
var dust: Array[Vector3] = []
var box := Rect2()
# Je Scheibe zwei Flächen: aufrecht vom Fenster zum Boden und quer. Sie stehen still, nur ihr Licht atmet.
var panes: Array[PackedVector2Array] = []

func _ready() -> void:
	material = CourtGlow.shared_material()
	box = Rect2(rays[0][0],Vector2.ZERO)
	for ray: PackedVector2Array in rays:
		box = box.expand(ray[0]).expand(ray[1])
	for i: int in 7:
		var u := (i+0.5)/7.0
		var w := 0.035+0.045*absf(sin(i*2.7+1.0))
		for v: float in [0.0,0.5]:
			panes.append(PackedVector2Array([at(u-w,v+0.02,0),at(u-w,v+0.48,0),at(u-w,v+0.48,1),at(u-w,v+0.02,1)]))
			panes.append(PackedVector2Array([at(u-w,v+0.25,0),at(u+w,v+0.25,0),at(u+w,v+0.25,1),at(u-w,v+0.25,1)]))
	for i: int in 26:
		dust.append(Vector3(randf(),randf(),randf()))

func _process(delta: float) -> void:
	time += delta
	if (get_global_transform_with_canvas()*box).grow(50).intersects(get_viewport_rect()):
		queue_redraw()

# u quer (0 bis 1), v hoch am Fenster (0 bis 1), t Weg vom Fenster zum Boden.
func at(u: float, v: float, t: float) -> Vector2:
	var low := rays[0][0].lerp(rays[0][1],t).lerp(rays[3][0].lerp(rays[3][1],t),u)
	var high := rays[1][0].lerp(rays[1][1],t).lerp(rays[2][0].lerp(rays[2][1],t),u)
	return low.lerp(high,v)

func _draw() -> void:
	# Mehrere Scheiben hintereinander ergeben einen Körper aus Licht statt einer flachen Fläche.
	for i: int in 7:
		var glow := 0.042+0.018*sin(time*0.5+i*1.9)
		var a := Color(tint,glow*1.5)
		var b := Color(tint,glow*0.12)
		var tones := PackedColorArray([a,a,b,b])
		for k: int in 4:
			draw_primitive(panes[i*4+k],tones,PackedVector2Array())
	for mote: Vector3 in dust:
		var t := fposmod(mote.z+time*0.013*(0.5+mote.x),1.0)
		var spot := at(fposmod(mote.x+sin(time*0.17+mote.y*9.0)*0.06,1.0),mote.y,t)
		var shine := sin(PI*t)*(0.45+0.55*sin(time*1.3+mote.x*40.0))
		if shine > 0:
			var size := 1.4+mote.z*2.2
			draw_set_transform(spot,0,Vector2(1,1.0/WorldView.PROJECTION))
			draw_line(Vector2(-size,size*0.5),Vector2(size,-size*0.5),Color(tint.lightened(0.45),shine*0.9),1.6)
			draw_set_transform(Vector2.ZERO)
