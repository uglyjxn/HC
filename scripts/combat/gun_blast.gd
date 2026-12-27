class_name GunBlast
extends Node2D

# Mündungsfeuer, Silberspuren, Pulverrauch und ausgeworfene Hülsen der Bockbüchse. Nur Darstellung.
const Ink := preload("res://district/ink.gd")
const Seal := preload("res://district/seal.gd")
const SILVER := Color("bcd8ff")
const FLASH := Color("ffd27a")
const DARK := Color("111323")
# Mündung relativ zum Fußpunkt je Richtung (S, SE, E, …), beim Rendern aus dem 3D-Modell gemessen.
const MUZZLES: Dictionary[String,Array] = {
	"shoot":[Vector2(-9,-47),Vector2(34,-58),Vector2(58,-96),Vector2(47,-139),Vector2(9,-163),Vector2(-34,-152),Vector2(-58,-114),Vector2(-47,-70)],
	"slug":[Vector2(-10,-77),Vector2(32,-86),Vector2(55,-122),Vector2(45,-163),Vector2(10,-186),Vector2(-32,-177),Vector2(-55,-141),Vector2(-45,-100)],
	"dash_shot":[Vector2(-9,-47),Vector2(33,-56),Vector2(55,-93),Vector2(45,-134),Vector2(9,-157),Vector2(-33,-147),Vector2(-55,-111),Vector2(-45,-69)]
}
const SMOKE := 0.7

var tips := PackedVector2Array()
var aim := Vector2.RIGHT
var ink := SILVER
var slug := false
var strength := 1.0
var shells := 0
var age := 0.0
var duration := SMOKE

# ends: Endpunkte der Kugelbahnen relativ zum Schützen, auf Brusthöhe.
static func shot(actor: Fighter, ends: PackedVector2Array, clip: String, power: float, turn := 0.0) -> void:
	var fx := GunBlast.new()
	fx.slug = clip == "slug"
	fx.strength = power
	var aimed := actor.facing.rotated(turn)
	var direction := posmod(roundi(atan2(aimed.x,aimed.y)*8/TAU),8)
	var mouth: Vector2 = MUZZLES[clip][direction]
	for end: Vector2 in ends:
		fx.tips.append(end+PlayerInput.CHEST-mouth)
	fx.aim = aimed
	var patron := Seal.for_slot(actor as Hunter,"Special" if fx.slug else "Attack")
	if patron != "":
		fx.ink = Seal.tone(patron)
	fx.place(actor,mouth)
	Ink.spawn(actor.get_parent(),fx.position,"hit",FLASH,(150.0 if fx.slug else 105.0)*power,0.24,fx.aim.angle())
	for tip: Vector2 in fx.tips:
		Ink.spawn(actor.get_parent(),fx.position+tip,"hit",fx.ink,64.0 if fx.slug else 26.0,0.28)

static func eject(actor: Fighter, amount: int) -> void:
	var fx := GunBlast.new()
	fx.shells = amount
	fx.aim = actor.facing
	fx.duration = 0.7
	fx.place(actor,Vector2.ZERO)

func place(actor: Fighter, lift: Vector2) -> void:
	position = actor.position+lift
	z_index = 3
	actor.get_parent().add_child(self)

func _process(dt: float) -> void:
	age += dt
	if age >= duration:
		queue_free()
	else:
		queue_redraw()

func shard(from: Vector2, to: Vector2, width: float, color: Color) -> void:
	var along := to-from
	if along.length_squared() < 1 or width < 0.1:
		return
	var side := along.normalized().orthogonal()*width
	var mid := from+along*0.7
	draw_colored_polygon(PackedVector2Array([from,mid+side,to,mid-side]),color)

func _draw() -> void:
	if shells > 0:
		draw_shells()
		return
	draw_smoke()
	var trail := 0.26 if slug else 0.17
	if age < trail:
		var t := age/trail
		var width := (10.0*strength if slug else 4.8)*(1.0-t*t)
		for tip: Vector2 in tips:
			var tail := tip*(t*t*0.9)
			shard(tail,tip,width*2.4,Color(ink,0.22))
			shard(tail,tip,width+3.4,DARK)
			shard(tail,tip,width+0.8,ink)
			shard(tail,tip,width*0.45,Color.WHITE)
		if slug:
			# Druckwellen entlang der Bahn.
			for i: int in 4:
				var at := tips[0]*(0.16+i*0.2)
				var side := tips[0].normalized().orthogonal()*(10+26*t)*(1.0-i*0.14)
				var back := -tips[0].normalized()*(8+20*t)
				draw_polyline(PackedVector2Array([at+side+back,at+side*0.6,at-side*0.6,at-side+back]),Color(ink,0.75*(1.0-t)),2.5*(1.0-t)+0.5,true)
	var flash := 0.14 if slug else 0.11
	if age < flash:
		var u := age/flash
		var burst := (1.0-u*u)*strength*(1.45 if slug else 1.0)
		for i: int in 5:
			draw_circle(aim*14,(58.0-i*11)*burst,Color(1,0.55,0.18,0.09))
		for i: int in 9:
			var spread := (i-4)*0.27
			var long := (78.0-absf(i-4)*13.0)*burst*(1.0 if i % 2 == 0 else 0.72)
			shard(-aim*3,aim.rotated(spread)*long,9.0*burst,Color(DARK,0.85))
			shard(Vector2.ZERO,aim.rotated(spread)*long*0.94,7.0*burst,Color("ff6f2a") if i % 2 == 0 else Color("ffab3d"))
		for i: int in 5:
			shard(Vector2.ZERO,aim.rotated((i-2)*0.2)*(56.0-absf(i-2)*12)*burst,5.0*burst,Color("ffe9a8"))
		shard(Vector2.ZERO,aim*48*burst,6.0*burst,Color.WHITE)
	# Funken fliegen aus und fallen.
	if age < 0.42:
		var v := age/0.42
		for i: int in (18 if slug else 11):
			var way := aim.rotated(sin(i*7.3)*0.62)*(40+i%5*26)*(1.0-pow(1.0-v,2.4))*strength
			var spot := way+Vector2(0,62*v*v)
			shard(spot,spot+way.normalized()*(9-7*v),1.8*(1.0-v)+0.3,Color("fff0b8") if i % 3 == 0 else Color("ff9a3c"))

# Kantige Rauchfetzen in drei Tönen, die aus den Läufen ziehen und aufsteigen.
func draw_smoke() -> void:
	var u := age/duration
	var ease_out := 1.0-pow(1.0-u,2.2)
	for layer: int in 2:
		for i: int in (9 if slug else 6):
			var way := aim.rotated(sin(i*2.7)*0.5)*(10+i*9)*(0.35+ease_out)
			var at := way+Vector2(sin(i*4.0+u*3)*7,-46*u*u-6*(i%3))
			var radius := (7.0+i%3*4.0)*(0.55+1.15*ease_out)*(1.0 if layer == 0 else 0.66)
			var points := PackedVector2Array()
			for k: int in 7:
				points.append(at+Vector2.from_angle(k*TAU/7+i*1.3+u)*radius*(1.0 if k % 2 == 0 else 0.76)-Vector2(0,3*layer))
			var tone := Color("3a4160") if layer == 0 else Color("a9b4d6")
			draw_colored_polygon(points,Color(tone,(0.42 if layer == 0 else 0.3)*pow(1.0-u,1.4)))

# Hülsen fliegen im Bogen nach hinten und springen einmal auf.
func draw_shells() -> void:
	var t := age/duration
	for i: int in shells:
		var side := aim.orthogonal()*(1 if i % 2 == 0 else -1)
		var ground := (-aim*34+side*(16+9*i))*t
		var height := 62.0*(1.0-t)*(1.0+1.2*t) if t < 0.72 else 14.0*sin((t-0.72)/0.28*PI)
		var at := ground+Vector2(0,-height)
		var axis := Vector2.from_angle(age*17+i*2)*6
		var fade := clampf((1.0-t)*5,0,1)
		draw_line(at-axis*1.2,at+axis*1.2,Color(DARK,fade),7)
		draw_line(at-axis,at+axis*0.4,Color(0.83,0.16,0.2,fade),4)
		draw_line(at+axis*0.4,at+axis,Color(1,0.8,0.42,fade),4)
