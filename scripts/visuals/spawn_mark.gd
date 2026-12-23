class_name SpawnMark
extends Node2D

# Zeigt am Boden, wo gleich ein Gegner aus dem Pflaster steigt. Eliten kündigen sich größer und in Gold an.
const TONES := ["7fe0c8","ffb66a","5fe6c0"]
const GOLD := Color("ffcf5e")
var tone := Color(TONES[0])
var elite := false
var span := 1.0
var left := 1.0
var cracks: Array[PackedVector2Array] = []
# Ausgebrochener Rand des Lochs, als Vielfaches des Radius.
var rim := PackedVector2Array()
var light: CourtGlow
const CLOSE := 0.4
var closing := -1.0

static func create(area: int, seconds: float, strong: bool, variant: int) -> SpawnMark:
	var mark := SpawnMark.new()
	mark.elite = strong
	mark.tone = GOLD if strong else Color(TONES[area])
	mark.span = seconds
	mark.left = seconds
	mark.z_index = -2
	# Eigener Zufall, der Lauf bleibt davon unberührt.
	var dice := RandomNumberGenerator.new()
	dice.seed = 77+variant
	var count := 7 if strong else 5
	for i: int in count:
		var way := (i+dice.randf_range(-0.3,0.3))*TAU/count
		var crack := PackedVector2Array([Vector2.ZERO])
		for step: int in 3:
			crack.append(crack[-1]+Vector2.from_angle(way)*dice.randf_range(15,24)*mark.size())
			way += dice.randf_range(-0.6,0.6)
		mark.cracks.append(crack)
	for i: int in 13:
		mark.rim.append(Vector2.from_angle(i*TAU/13)*dice.randf_range(0.72,1.12))
	var light := CourtGlow.new()
	light.radius = 105*mark.size()
	light.tint = Color(mark.tone,0.0)
	mark.light = light
	mark.add_child(light)
	return mark

func size() -> float:
	return 1.45 if elite else 1.0

# Der Gegner ist draußen, der Riss glüht nach.
func close() -> void:
	left = 0.0
	closing = CLOSE

func _process(dt: float) -> void:
	if closing >= 0:
		closing -= dt
		modulate.a = clampf(closing/CLOSE,0,1)
		if closing <= 0:
			queue_free()
	left = maxf(0,left-dt)
	light.modulate = Color(tone,0.15+0.6*(1.0-left/span))
	queue_redraw()

func _draw() -> void:
	var t := 1.0-left/span
	var grow := 1.0-pow(1.0-t,2)
	for crack: PackedVector2Array in cracks:
		var reach := grow*(crack.size()-1)
		for i: int in range(1,crack.size()):
			var k := clampf(reach-(i-1),0,1)
			if k <= 0.02:
				break
			# Die Risse laufen spitz aus.
			var wide := (4-i)*1.7*size()
			var from := crack[i-1]
			var to := from.lerp(crack[i],k)
			draw_line(from,to,Color("07040c"),wide+3.5)
			draw_line(from,to,Color(tone,(0.35+0.65*t)*(1.0-i*0.18)),wide*0.7,true)
	# In der Mitte bricht das Pflaster auf.
	var r := 25.0*size()*grow
	if r < 2:
		return
	var hole := PackedVector2Array()
	for point: Vector2 in rim:
		hole.append(point*r)
	draw_colored_polygon(hole,Color("08050f"))
	var inner := PackedVector2Array()
	for point: Vector2 in rim:
		inner.append(point*r*0.62)
	draw_colored_polygon(inner,Color(tone,0.2+0.55*t))
	hole.append(hole[0])
	draw_polyline(hole,Color(tone,0.35+0.65*t),2.2,true)
	if elite and closing < 0:
		draw_arc(Vector2.ZERO,lerpf(130,48,t),0,TAU,48,Color(tone,0.15+0.7*t),3,true)
