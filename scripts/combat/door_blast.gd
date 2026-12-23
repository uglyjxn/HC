class_name DoorBlast
extends Node2D

# Glassplitter, Staub und Druckwelle des Domschilds. Nur Darstellung.
const Ink := preload("res://district/ink.gd")
const Seal := preload("res://district/seal.gd")
const AMBER := Color("ffb63c")
const RUBY := Color("ff4a32")
const DARK := Color("111323")
# Mitte der Fensterrose relativ zum Fußpunkt je Richtung (S, SE, E, …), beim Rendern aus dem 3D-Modell gemessen.
const ROSE: Array[Vector2] = [Vector2(1,-32),Vector2(23,-42),Vector2(32,-65),Vector2(22,-87),Vector2(-1,-96),Vector2(-23,-86),Vector2(-32,-63),Vector2(-22,-41)]

var kind := "slam"
var aim := Vector2.RIGHT
var ink := AMBER
var strength := 1.0
# Anteil des vollen Speichers.
var fury := 0.0
var age := 0.0
var duration := 0.4

static func rose(actor: Fighter) -> Vector2:
	return ROSE[posmod(roundi(atan2(actor.facing.x,actor.facing.y)*8/TAU),8)]

static func make(actor: Fighter, mode: String, seconds: float, slot: String) -> DoorBlast:
	var fx := DoorBlast.new()
	fx.kind = mode
	fx.aim = actor.facing
	fx.duration = seconds
	fx.position = actor.position
	fx.z_index = 3
	var patron := Seal.for_slot(actor as Hunter,slot)
	if patron != "":
		fx.ink = Seal.tone(patron)
	return fx

# Wucht eines Schildstoßes: Staub am Boden und kurze Druckwelle.
static func slam(actor: Fighter, power: float) -> void:
	var fx := make(actor,"slam",0.42,"Attack")
	fx.strength = power
	actor.get_parent().add_child(fx)

# Loslassen nach dem Decken. rage: gesammelter Schaden als Anteil des vollen Speichers.
static func burst(actor: Fighter, charge: float, rage: float) -> void:
	var fx := make(actor,"burst",0.6,"Attack")
	fx.strength = 0.55+0.45*charge
	fx.fury = rage
	actor.get_parent().add_child(fx)
	Ink.spawn(actor.get_parent(),actor.position+rose(actor),"hit",fx.ink,90+150*rage+50*charge,0.3,fx.aim.angle())
	if rage > 0.3:
		Ink.spawn(actor.get_parent(),actor.position,"ring",fx.ink,120+110*rage,0.4)

# Gefangener Treffer: Splitter ziehen in die Rose.
static func absorb(actor: Fighter, amount: int) -> void:
	var fx := make(actor,"absorb",0.34,"Attack")
	fx.position += rose(actor)
	fx.strength = clampf(amount/30.0,0.6,1.6)
	actor.get_parent().add_child(fx)

func _process(dt: float) -> void:
	age += dt
	if age >= duration:
		queue_free()
	else:
		queue_redraw()

func shard(from: Vector2, along: Vector2, width: float, color: Color) -> void:
	if along.length_squared() < 1 or width < 0.1:
		return
	var side := along.normalized().orthogonal()*width
	draw_colored_polygon(PackedVector2Array([from,from+along*0.4+side,from+along,from+along*0.4-side]),color)

func wave(radius: float, half: float, width: float, color: Color) -> void:
	var points := PackedVector2Array()
	for i: int in 25:
		var u := i/24.0
		var way := aim.rotated(lerpf(-half,half,u))
		var thick := width*sin(PI*clampf(u,0.02,0.98))
		points.append(way*(radius+thick*0.4))
		points.insert(0,way*(radius-thick))
	draw_colored_polygon(points,color)

func _draw() -> void:
	var t := age/duration
	var out := 1.0-pow(1.0-t,3)
	var fade := 1.0-t
	match kind:
		"slam":
			dust(9,t,out,strength)
			wave(56+46*out*strength,0.75,9*fade*strength,Color(DARK,0.6*fade))
			wave(58+48*out*strength,0.7,5*fade*strength,Color("fff0c8",fade))
		"burst":
			dust(14,t,out,strength)
			var far := 60+105*out*strength
			for i: int in 3:
				var back := far*(1.0-i*0.2)
				wave(back,0.92-i*0.1,(17-4*i)*fade*(0.7+fury),Color(DARK,0.65*fade))
				wave(back+2,0.9-i*0.1,(12-3*i)*fade*(0.7+fury),Color(ink if i < 2 else RUBY,fade))
				wave(back+4,0.84-i*0.1,(4-i)*fade,Color(1,0.97,0.84,fade))
			# Farbige Scherben, je mehr gesammelt wurde, desto dichter.
			for i: int in 12+int(30*fury):
				var way := aim.rotated(sin(i*7.3)*0.95)
				var spot := way*(46+(60+i%7*20)*out*strength)+Vector2(0,-34*fade+30*t*t)
				var long := (13+i%4*5)*fade
				var tone: Color = [ink,RUBY,Color("fff0b8")][i % 3]
				shard(spot,way.rotated(sin(i*3.1+age*9)*0.7)*(long+3),4.2*fade+1.2,Color(DARK,0.8*fade))
				shard(spot,way.rotated(sin(i*3.1+age*9)*0.7)*long,3.0*fade+0.4,tone)
		"absorb":
			for i: int in 5:
				draw_circle(Vector2.ZERO,(34-i*6)*strength*(0.4+0.6*sin(PI*t)),Color(ink,0.09))
			for i: int in 14:
				var way := Vector2.from_angle(i*2.39996)
				var spot := way*(74-i%4*11)*strength*pow(1.0-t,1.6)
				shard(spot,way*(15-i%3*3)*fade,2.6*fade+0.5,[ink,RUBY,Color("fff0b8")][i % 3])

# Kantige Staubfetzen, die nach vorn über den Boden ziehen.
func dust(count: int, t: float, out: float, power: float) -> void:
	for i: int in count:
		var way := aim.rotated(sin(i*2.7)*0.95)*(34+(26+i%4*17)*out*power)
		var at := way+Vector2(0,-9*t*(1+i%3))
		var radius := (6.0+i%3*4.0)*(0.6+0.9*out)*power
		var points := PackedVector2Array()
		for k: int in 7:
			points.append(at+Vector2.from_angle(k*TAU/7+i*1.3+t)*radius*(1.0 if k % 2 == 0 else 0.74))
		draw_colored_polygon(points,Color(Color("8d86a4") if i % 2 == 0 else Color("4a4766"),0.42*pow(1.0-t,1.3)))
