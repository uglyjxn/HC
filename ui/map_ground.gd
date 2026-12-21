class_name MapGround
extends Node2D

# Der Stadtplan unter der Karte: Pflaster, Fluss, Brücken, Häuser und Dom.
# Wird einmal je Nacht gezeichnet. Häuser stehen nur dort, wo kein Weg und kein Raum liegt.
const SIZE := Vector2(942,1430)
const CENTER := 471.0
const SPREAD := 164.0
const STEP := 81.0
const BOSS := Vector2(471,238)
const STEPS := 22
const CELL := Vector2(160,200)
const HOUSE := 0.43
const INK := Color("100f18")
const SNOW := Color("c4d4ec")
const PAVING := preload("res://assets/hub/floor.png")
const HOUSES := preload("res://assets/map/houses.png")
const CATHEDRAL := preload("res://assets/map/cathedral.png")
# Zellen in houses.png: 0–11 Häuser, 12–15 Bäume, danach Requisiten aus dem Hof.
const LAMP := 16
const SIGHTS: Array[int] = [17,18,19]
var glows := Node2D.new()
var lights: Array[Vector3] = []

func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	glows.material = CourtGlow.shared_material()
	glows.draw.connect(draw_glows)
	add_child(glows)

func refresh() -> void:
	queue_redraw()

static func at(stop: MapGenerator.Stop) -> Vector2:
	if stop.depth == MapGenerator.LAST:
		return BOSS
	if stop.depth == 0:
		return Vector2(CENTER,1348)
	var y := 1348 - stop.depth*STEP - (44 if stop.depth > MapGenerator.RIVER else 0)
	return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*26,y + stop.jitter.y*11)

static func way(from: MapGenerator.Stop, to: MapGenerator.Stop) -> PackedVector2Array:
	var a := at(from)
	var b := at(to)
	var bend := (from.jitter.x + to.jitter.y)*13
	var path := PackedVector2Array()
	for i: int in STEPS + 1:
		var t := float(i)/STEPS
		path.append(a.lerp(b,t) + Vector2(sin(t*PI)*bend,sin(t*TAU)*3))
	return path

static func river(x: float) -> float:
	return 1348 - (MapGenerator.RIVER + 0.5)*STEP - 22 + sin(x/140.0)*13

# Gepflastertes Band. Die Textur liegt in Plan-Koordinaten, Nähte fallen so nicht auf.
func pave(path: PackedVector2Array, half: float, tint: Color) -> void:
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for i: int in path.size():
		var edge := (path[mini(i+1,path.size()-1)] - path[maxi(i-1,0)]).normalized().orthogonal()*half
		left.append(path[i]+edge)
		right.append(path[i]-edge)
	for i: int in path.size() - 1:
		stone(PackedVector2Array([left[i],left[i+1],right[i+1],right[i]]),tint)

func stone(shape: PackedVector2Array, tint: Color) -> void:
	var uv := PackedVector2Array()
	for p: Vector2 in shape:
		uv.append(p/430.0)
	draw_colored_polygon(shape,tint,uv,PAVING)

func disc(center: Vector2, radius: float) -> PackedVector2Array:
	var shape := PackedVector2Array()
	for i: int in 28:
		shape.append(center + Vector2.from_angle(i*TAU/28)*radius)
	return shape

func _draw() -> void:
	if RunManager.rows.is_empty():
		return
	lights.clear()
	var dice := RandomNumberGenerator.new()
	dice.seed = RunManager.run_seed + 77
	var stops: Array[MapGenerator.Stop] = []
	var paths: Array[PackedVector2Array] = []
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			stops.append(stop)
			for next: MapGenerator.Stop in stop.exits:
				paths.append(way(stop,next))
	draw_soil(dice)
	draw_streets(stops,paths)
	draw_river(dice,paths)
	draw_town(dice,stops,paths)
	draw_dom()
	glows.queue_redraw()

func draw_soil(dice: RandomNumberGenerator) -> void:
	stone(PackedVector2Array([Vector2.ZERO,Vector2(SIZE.x,0),SIZE,Vector2(0,SIZE.y)]),Color("2b3350"))
	# Himmel hinter dem Dom läuft nach unten in die Stadt aus.
	var top := Color("0c0b18")
	draw_rect(Rect2(0,0,SIZE.x,210),top)
	draw_polygon(PackedVector2Array([Vector2(0,210),Vector2(SIZE.x,210),Vector2(SIZE.x,400),Vector2(0,400)]),PackedColorArray([top,top,Color(top,0),Color(top,0)]))
	for i: int in 70:
		draw_circle(Vector2(dice.randf()*SIZE.x,dice.randf()*190),dice.randf_range(0.6,1.5),Color(0.85,0.91,1,dice.randf_range(0.25,0.7)))
	# Schneeverwehungen und Pinselkratzer
	for i: int in 90:
		var p := Vector2(dice.randf()*SIZE.x,dice.randf_range(330,SIZE.y))
		draw_set_transform(p,0,Vector2(1,0.3))
		draw_circle(Vector2.ZERO,dice.randf_range(14,46),Color(0.55,0.65,0.85,0.07))
	draw_set_transform(Vector2.ZERO)
	for i: int in 600:
		var p := Vector2(dice.randf()*SIZE.x,dice.randf_range(300,SIZE.y))
		draw_line(p,p+Vector2(dice.randf_range(4,13),dice.randf_range(-1,1)),Color(0.62,0.72,0.9,0.13) if i%2 else Color(0.03,0.03,0.08,0.4),1)

func draw_streets(stops: Array[MapGenerator.Stop], paths: Array[PackedVector2Array]) -> void:
	for pass_id: int in 3:
		for path: PackedVector2Array in paths:
			match pass_id:
				0: draw_polyline(path,INK,35)
				1: draw_polyline(path,Color("8795b8"),30)
				2: pave(path,13,Color("a6add6"))
		for stop: MapGenerator.Stop in stops:
			if stop.depth == MapGenerator.LAST:
				continue
			match pass_id:
				0: draw_circle(at(stop),39.5,INK)
				1: draw_circle(at(stop),37,Color("8795b8"))
				2: stone(disc(at(stop),35),Color("a6add6"))

func draw_river(dice: RandomNumberGenerator, paths: Array[PackedVector2Array]) -> void:
	var bank := PackedVector2Array()
	var shore := PackedVector2Array()
	for i: int in 49:
		var x := i*20.0 - 10
		bank.append(Vector2(x,river(x)-23))
		shore.append(Vector2(x,river(x)+23))
	for i: int in 6:
		# Tonbänder wie bei den Wasserflächen im Hof
		var band := PackedVector2Array()
		for p: Vector2 in bank: band.append(p + Vector2(0,i*7.7))
		for j: int in range(bank.size()-1,-1,-1): band.append(bank[j] + Vector2(0,(i+1)*7.7))
		draw_colored_polygon(band,Color("123a4c").lerp(Color("2a7f86"),[0.15,0.55,0.85,0.7,0.4,0.1][i]))
	for i: int in 120:
		var x := dice.randf()*SIZE.x
		var y := river(x) + dice.randf_range(-18,18)
		draw_line(Vector2(x,y),Vector2(x+dice.randf_range(6,26),y),Color("9ff2e6",0.34) if i%3 else Color("0a1c2a",0.5),1.3)
	for i: int in 16:
		# Eisschollen
		var p := Vector2(dice.randf()*SIZE.x,0)
		p.y = river(p.x) + dice.randf_range(-13,13)
		var floe := PackedVector2Array()
		for k: int in 6:
			floe.append(p + Vector2.from_angle(k*TAU/6)*Vector2(dice.randf_range(6,14),dice.randf_range(2.5,5)))
		draw_colored_polygon(floe,Color("b9d3ea",0.75))
	draw_polyline(bank,INK,7)
	draw_polyline(bank,SNOW,3.5)
	draw_polyline(shore,INK,7)
	draw_polyline(shore,Color("8fa6cc"),3)
	for path: PackedVector2Array in paths:
		var span := PackedVector2Array()
		for p: Vector2 in path:
			if absf(p.y-river(p.x)) < 32:
				span.append(p)
		if span.size() < 2:
			continue
		draw_polyline(span,INK,43)
		draw_polyline(span,Color("6f6a94"),38)
		pave(span,14,Color("b9b4dc"))
		for side: int in [-1,1]:
			var rail := PackedVector2Array()
			for i: int in span.size():
				var ahead := (span[mini(i+1,span.size()-1)] - span[maxi(i-1,0)]).normalized().orthogonal()
				rail.append(span[i] + ahead*16.5*side)
			draw_polyline(rail,INK,8)
			draw_polyline(rail,Color("8d86b4"),5)
			draw_polyline(rail,SNOW,1.8)
			for p: Vector2 in [rail[0],rail[-1]]:
				draw_circle(p,6,INK)
				draw_circle(p,4.4,Color("a79fce"))
				draw_circle(p-Vector2(0,1.5),2.6,SNOW)

func draw_town(dice: RandomNumberGenerator, stops: Array[MapGenerator.Stop], paths: Array[PackedVector2Array]) -> void:
	var blocked: Array[Vector3] = []
	for path: PackedVector2Array in paths:
		for p: Vector2 in path:
			blocked.append(Vector3(p.x,p.y,18))
	for stop: MapGenerator.Stop in stops:
		var p := at(stop)
		blocked.append(Vector3(p.x,p.y,0.0 if stop.depth == MapGenerator.LAST else 40.0))
	var sights := SIGHTS.duplicate()
	var y := 392.0
	while y < SIZE.y + 50:
		var x := dice.randf_range(-20,14)
		while x < SIZE.x + 30:
			var foot := Vector2(x,y) + Vector2(dice.randf_range(-6,6),dice.randf_range(-7,7))
			x += dice.randf_range(46,56)
			var core := foot - Vector2(0,24)
			var room := INF
			for b: Vector3 in blocked:
				room = minf(room,core.distance_to(Vector2(b.x,b.y))-b.z)
			if absf(core.y-river(core.x)) < 50 or room < 14:
				continue
			if room < 27:
				# Schmale Lücken füllen Bäume.
				if dice.randf() < 0.6:
					building(12+dice.randi_range(0,3),foot,0.33)
			elif room > 40 and not sights.is_empty() and dice.randf() < 0.12:
				building(sights.pop_back(),foot,HOUSE)
			elif dice.randf() < 0.1:
				building(12+dice.randi_range(0,3),foot,0.4)
			else:
				building(dice.randi_range(0,11),foot,HOUSE)
		y += 45
	# Laternen am Wegrand
	for path: PackedVector2Array in paths:
		if dice.randf() < 0.42:
			var k := dice.randi_range(8,14)
			var side := (path[k+1]-path[k]).normalized().orthogonal()*(21 if dice.randf() < 0.5 else -21)
			var foot := path[k] + side
			if absf(foot.y-river(foot.x)) < 44 or foot.y < 400:
				continue
			building(LAMP,foot,0.27)
			lights.append(Vector3(foot.x,foot.y-39,58))

func building(id: int, foot: Vector2, scaling: float) -> void:
	var tint := Color(0.80,0.82,1.0).lerp(Color(0.95,0.93,1.0),clampf(foot.y/SIZE.y,0,1))
	@warning_ignore("integer_division")
	draw_texture_rect_region(HOUSES,Rect2(foot-Vector2(80,194)*scaling,CELL*scaling),Rect2(Vector2(id%8,id/8)*CELL,CELL),tint)

func draw_dom() -> void:
	var wide := 408.0
	var tall := wide*CATHEDRAL.get_height()/CATHEDRAL.get_width()
	draw_set_transform(Vector2(CENTER,356),0,Vector2(1,0.1))
	draw_circle(Vector2.ZERO,235,Color(0.03,0.03,0.08,0.75))
	draw_set_transform(Vector2.ZERO)
	draw_texture_rect(CATHEDRAL,Rect2(CENTER-wide*0.5,360-tall,wide,tall),false)

func draw_glows() -> void:
	var soft := CourtGlow.shared_texture()
	glows.draw_texture_rect(soft,Rect2(CENTER-330,-90,660,560),false,Color(0.55,0.1,0.2,0.42))
	for l: Vector3 in lights:
		glows.draw_texture_rect(soft,Rect2(l.x-l.z,l.y-l.z,l.z*2,l.z*2),false,Color(1.0,0.56,0.18,0.5))
