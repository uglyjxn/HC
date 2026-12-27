class_name SluiceChannel
extends Node2D

# Rinne quer durch einen Raum der Siele. Bei Ebbe ist sie begehbar, die Flut reißt alles mit,
# was nicht auf einem Steg steht. Schwimmer sammeln sich beim Grollen in der Rinne und liegen
# nach der Flut eine Weile gestrandet da. Sohle, Ränder und Stege stecken im Raumbild. Der Ertrunkene wird fortgespült, der Kettenkrebs steht fest.
enum Tide { EBB, SURGE, FLOOD }
const CALM := 7.5
const SURGE := 1.6
const RUSH := 4.4
const DAMAGE := 8
const SHOVE := 430.0
const STRAND := 3.0
const BRIDGE := 132.0
# Wie weit die Stege auf jeder Seite über die Rinne hinausragen.
const LAP := 26.0
const WATER := preload("res://art/siel_water.gdshader")
# Mittellinie von Kante zu Kante und die Stellen (x), an denen ein Steg liegt.
@export var path := PackedVector2Array()
@export var width := 170.0
@export var bridges := PackedFloat32Array()
var tide := Tide.EBB
var clock := CALM
# 0 = Rinnsal, 1 = randvoll.
var level := 0.0
var surf: Array[Polygon2D] = []
var paint := ShaderMaterial.new()

func _ready() -> void:
	add_to_group(&"channel")
	z_index = -9
	paint.shader = WATER
	paint.set_shader_parameter("clear",true)
	for i: int in path.size()-1:
		var water := Polygon2D.new()
		water.material = paint
		water.texture = preload("res://assets/siele/floor.png")
		water.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		add_child(water)
		surf.append(water)
	settle()

# Der Wasserspiegel liegt bei Ebbe unten auf der Sohle und steigt mit der Flut. Von schräg oben gesehen
# rückt damit nur sein hinterer Rand nach unten, vorn verdeckt ihn die Uferkante.
func settle() -> void:
	var sunk := lerpf(56.0,6.0,level)
	for i: int in surf.size():
		var way := path[i].direction_to(path[i+1])
		# An beiden Enden schließt das Wasser quer zur Rinne ab: hinten die Mauer, vorn die Bruchkante.
		var slant := way*(width-sunk)*way.y
		var lip := slant if i == surf.size()-1 else Vector2.ZERO
		var root := slant*0.7 if i == 0 else Vector2.ZERO
		surf[i].polygon = PackedVector2Array([rim(i,-1)+Vector2(0,sunk),rim(i+1,-1)+Vector2(0,sunk)+lip,rim(i+1,1),rim(i,1)-root])
		var from := path[0].distance_to(path[i])
		var to := path[0].distance_to(path[i+1])
		var near := 1.0-sunk/width
		surf[i].uv = PackedVector2Array([Vector2(from,0),Vector2(to+lip.length(),0),Vector2(to,near),Vector2(from-root.length(),near)])

# Eckpunkt des Streifens am Wegpunkt index, side = -1 oben, 1 unten.
func rim(index: int, side: float) -> Vector2:
	return path[index]+Vector2(0,side*width*0.5)

# Punkt der Mittellinie auf Höhe x.
func middle(x: float) -> Vector2:
	for i: int in path.size()-1:
		if x <= path[i+1].x or i == path.size()-2:
			return path[i].lerp(path[i+1],clampf((x-path[i].x)/(path[i+1].x-path[i].x),0,1))
	return path[0]

# Richtung der Rinne auf Höhe x.
func along(x: float) -> Vector2:
	for i: int in path.size()-1:
		if x <= path[i+1].x or i == path.size()-2:
			return path[i].direction_to(path[i+1])
	return Vector2.RIGHT

# Breite quer zur Strömung. width misst senkrecht im Bild.
func breadth() -> float:
	return width*along(path[0].x).x

# Lage eines Punkts: x = Weltpixel entlang der Rinne ab ihrem Anfang, y = Abstand von der Mittellinie quer dazu.
func locate(point: Vector2) -> Vector2:
	var way := along(point.x)
	var from := point-middle(point.x)
	return Vector2(path[0].distance_to(middle(point.x))+from.dot(way),way.cross(from))

func on_bridge(point: Vector2) -> bool:
	var spot := locate(point)
	for x: float in bridges:
		if absf(spot.x-path[0].distance_to(middle(x))) < BRIDGE*0.5 and absf(spot.y) < breadth()*0.5+LAP:
			return true
	return false

# Liegt der Punkt im Wasserlauf? Auf den Stegen nicht.
func holds(point: Vector2) -> bool:
	var spot := locate(point)
	return absf(spot.y) < breadth()*0.5 and spot.x > 0 and spot.x < path[0].distance_to(path[-1]) and not on_bridge(point)

# Richtung zum näheren Ufer.
func bank(point: Vector2) -> Vector2:
	return along(point.x).orthogonal()*(1.0 if locate(point).y < 0 else -1.0)

func calling() -> bool:
	return tide != Tide.EBB

func flooding() -> bool:
	return tide == Tide.FLOOD

# Holt die Flut sofort: das Schleusenrad und der Hakenmann.
func call_flood() -> bool:
	if tide != Tide.EBB:
		return false
	tide = Tide.SURGE
	clock = SURGE
	return true

# Der Raum ist geschafft: Das Wasser läuft ab.
func rest() -> void:
	tide = Tide.EBB
	clock = CALM

func tick(dt: float, town: OldTown) -> void:
	clock -= dt
	if clock <= 0:
		match tide:
			Tide.EBB: call_flood()
			Tide.SURGE:
				tide = Tide.FLOOD
				clock = RUSH
			Tide.FLOOD:
				rest()
				for unit: Revenant in town.enemies:
					if unit.data.swims and holds(unit.position):
						unit.strand(STRAND)
	if tide == Tide.FLOOD:
		sweep(town)

func sweep(town: OldTown) -> void:
	var hero := town.hero
	if holds(hero.position) and hero.dash.remaining <= 0:
		hero.receive(DAMAGE,Vector2.ZERO)
		hero.push = bank(hero.position)*SHOVE
	for unit: Revenant in town.enemies.duplicate():
		if not is_instance_valid(unit) or unit.data.swims or unit.data.firm or unit.health.current <= 0 or not holds(unit.position):
			continue
		if unit.data.second.is_empty():
			preload("res://district/ink.gd").spawn(unit.get_parent(),unit.position,"ring",Color("6ff0dc"),110,.5)
			unit.fall()
		else:
			unit.pattern.washed(unit)

func _process(dt: float) -> void:
	var goal: float = [0.0,0.3,1.0][tide]
	if level != goal:
		level = move_toward(level,goal,dt*(3.2 if tide == Tide.FLOOD else 0.9))
		settle()
	paint.set_shader_parameter("level",level)
	paint.set_shader_parameter("rage",move_toward(paint.get_shader_parameter("rage") if paint.get_shader_parameter("rage") != null else 0.0,float(tide != Tide.EBB),dt*2.0))
	queue_redraw()

func _draw() -> void:
	# Grollen: Der Rand der Rinne leuchtet auf, bevor das Wasser kommt.
	var beat := 0.5+0.5*sin(clock*16)
	if tide != Tide.SURGE:
		return
	for side: float in [-1.0,1.0]:
		var line := PackedVector2Array()
		for i: int in path.size():
			line.append(rim(i,side))
		draw_polyline(line,Color("ff5a4a").lerp(Color("ffe2aa"),beat),6,true)
