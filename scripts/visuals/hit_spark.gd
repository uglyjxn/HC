class_name HitSpark
extends "res://district/ink.gd"

# Treffer am Körper: Schnittspur, Stern, Spritzer in Schlagrichtung, Bodenring und Tintenflecken.
# Steht aufrecht im Bild (gleicht die gestauchte Welt aus). Nur Darstellung.
const DARK := Color("12101f")
const WHITE := Color("fffbe6")
# In dieser Zeit wächst der Treffer auf volle Größe, auch während der Trefferpause.
const GROW := 0.03
const LIGHT_BLOW := HitFeel.LIGHT

var way := Vector2.ZERO
var chest := Vector2(0,-46)
var grade := 0
var plated := false
var pierce := false
var tilt := 0.0
var born := 0.0
# Spritzer: Geschwindigkeit, Dicke, Farbe.
var drops: Array[Array] = []
var spikes: Array[float] = []

static func burst(target: Fighter, impulse: Vector2, power: int, armored: bool, broken: bool) -> void:
	var dice := RNG.cosmetic
	var hero := target is Hunter
	var fx := HitSpark.new()
	fx.mode = "hit"
	fx.grade = power
	fx.plated = armored
	fx.way = HitFeel.screen(impulse)
	var sprite := target.get_node_or_null("Sprite")
	if sprite:
		fx.chest = Vector2(0,-sprite.head_height()*0.55)
	var blood := Color("ff404d") if hero else (target as Revenant).data.tint
	fx.ink = Color("ff404d") if hero else (Color("ffc44c") if armored or power > LIGHT_BLOW else Color("69efe2"))
	if not hero and target.build:
		var weapon := target.build.hero.attack.weapon
		fx.pierce = weapon.family in ["spear","gun"]
	fx.radius = [32.0,46.0,56.0][power]
	fx.duration = [0.24,0.34,0.42][power]
	fx.position = target.position
	fx.z_index = 3
	fx.tilt = dice.randf_range(0.25,0.6)*(1.0 if dice.randf() < 0.5 else -1.0)
	for i: int in 5:
		fx.spikes.append(dice.randf_range(0.55,1.0))
	for i: int in [5,10,15][power]+(12 if broken else 0):
		# Ohne Richtung und bei zerbrechender Rüstung fliegt es nach allen Seiten.
		var around := fx.way == Vector2.ZERO or i % 5 == 0 or (broken and i % 2 == 0)
		var angle := dice.randf()*TAU if around else fx.way.angle()+dice.randfn(0.0,0.34)
		var speed: float = dice.randf_range(240,640)*[0.8,1.15,1.35][power]
		var tone: Color = [blood,blood.darkened(0.4),blood.lightened(0.35),WHITE][i % 4]
		if armored:
			tone = [Color("ffd873"),Color("c98a35"),WHITE,DARK][i % 4]
		fx.drops.append([Vector2.from_angle(angle)*speed+Vector2(0,-70),dice.randf_range(1.4,3.4)*(1.2 if power > 0 else 1.0),tone])
	target.get_parent().add_child(fx)
	fx.kindle()
	fx.lamp.position = fx.chest*0.6
	# Farbiger Schein auf dem Boden, wie bei den anderen Tinteneffekten.
	var pool := preload("res://district/reflection.gd").new()
	pool.fx = fx
	pool.position = target.position+fx.chest
	pool.z_index = -1
	pool.material = CourtGlow.shared_material()
	target.get_parent().add_child(pool)
	if not armored:
		Stain.leave(target,fx.way,blood,power)

func _process(dt: float) -> void:
	# Der Anfang läuft in Echtzeit, damit die Trefferpause das volle Bild zeigt und nicht das leere.
	if born < GROW:
		born += HitFeel.real
		dt = 0.0
	age += dt
	var t := clampf(age/duration,0,1)
	lamp.color = ink
	lamp.energy = [0.35,0.65,0.85][grade]*pow(1-t,2)*share()
	if age >= duration:
		queue_free()
	else:
		queue_redraw()

func _draw() -> void:
	var t := clampf(age/duration,0,1)
	var fade := 1.0-t
	var grow := clampf(0.55+0.45*born/GROW,0,1)
	if grade > 0:
		ripple(t,fade)
	draw_set_transform(Vector2(chest.x,chest.y/WorldView.PROJECTION),0,Vector2(1,1/WorldView.PROJECTION))
	var core := way*3.0
	# Weicher Schein hinter dem Einschlag, damit er leuchtet und nicht klebt.
	var heat := pow(fade,3)
	for i: int in 6:
		draw_circle(core,radius*(0.95-0.14*i)*grow,Color(ink,0.05*heat))
	var star := pow(maxf(0.0,1.0-t*3.4),1.3)
	if star > 0.02:
		for i: int in spikes.size():
			var ray := Vector2.from_angle(TAU*i/spikes.size()+tilt)*radius*0.75*spikes[i]*grow*(0.5+0.5*star)
			shard(core,ray,radius*0.075*star,ink)
			shard(core,ray*0.7,radius*0.045*star,WHITE)
		draw_circle(core,radius*0.13*star,WHITE)
	var cut := pow(fade,2.6)
	if cut > 0.03 and way != Vector2.ZERO:
		var line := way if pierce else way.rotated(PI/2+tilt)
		var length := radius*(2.7 if pierce else 2.3)*grow*(1+0.2*t)
		var from := core-line*length*(0.35 if pierce else 0.5)+way*16*t
		blade(from-line*2,line*(length+4),radius*0.075*cut+1.4*fade,Color(DARK,0.8))
		blade(from,line*length,radius*0.075*cut,ink)
		blade(from+line*length*0.06,line*length*0.88,radius*0.042*cut,WHITE)
	# Abstand des Bildes zum Boden, damit Spritzer nicht unter die Füße fallen.
	var time := age+born*0.5
	for drop: Array in drops:
		var v: Vector2 = drop[0]
		var drag := (1.0-exp(-6.0*time))/6.0
		var at := core+v*drag*1.6+Vector2(0,430*time*time)
		var flow := v*exp(-6.0*time)+Vector2(0,540*time)
		shard(at,flow*(0.045 if plated else 0.055)+way*2,drop[1]*fade,drop[2])

# Schmale Klinge, in der Mitte am dicksten.
func blade(from: Vector2, along: Vector2, width: float, color: Color) -> void:
	if width < 0.3:
		return
	var side := along.normalized().orthogonal()*width
	draw_colored_polygon(PackedVector2Array([from,from+along*0.32+side*0.8,from+along*0.55+side,from+along,from+along*0.5-side*0.8,from+along*0.28-side*0.6]),color)

# Staubring auf dem Boden, liegt in der gestauchten Ebene.
func ripple(t: float, fade: float) -> void:
	var out := 1.0-pow(fade,3)
	var r := radius*(0.35+0.75*out)
	# Zu dünne Striche kann Godot nicht mehr füllen.
	for i: int in 5 if fade > 0.45 else 0:
		stroke(r,TAU*i/5+tilt,0.95,4.0*fade*fade,Color(WHITE if i % 2 == 0 else ink,0.75*fade))
	for i: int in 8:
		var ray := Vector2.from_angle(TAU*i/8+tilt*2)
		draw_circle(ray*r*0.92,(5+3*(i % 3))*(0.5+out)*sqrt(fade),Color(0.75,0.72,0.82,0.13*fade))

# Tintenflecken bleiben kurz auf dem Boden liegen.
class Stain extends Node2D:
	const LIFE := 3.0
	var spots: Array[Array] = []
	var age := 0.0

	static func leave(target: Fighter, way: Vector2, color: Color, power: int) -> void:
		var dice := RNG.cosmetic
		var stain := Stain.new()
		stain.position = target.position
		stain.z_index = -1
		for i: int in [1,3,5][power]:
			var spread := Vector2.from_angle(way.angle()+dice.randfn(0.0,0.5)) if way != Vector2.ZERO else Vector2.from_angle(dice.randf()*TAU)
			var far := dice.randf_range(14,[52,84,104][power])
			stain.spots.append([spread*far,dice.randf_range(2.5,5.0)*(1.0+0.35*power),spread.angle(),dice.randf_range(1.2,2.2)])
		stain.modulate = color.darkened(0.72)
		stain.modulate.a = 0.0
		target.get_parent().add_child(stain)

	func _process(dt: float) -> void:
		age += dt
		# Erst landen die Spritzer, dann trocknen sie weg.
		modulate.a = 0.6*smoothstep(0.08,0.2,age)*(1.0-smoothstep(LIFE*0.55,LIFE,age))
		if age >= LIFE:
			queue_free()

	func _draw() -> void:
		for spot: Array in spots:
			draw_set_transform(spot[0],spot[2],Vector2(spot[3],1))
			draw_circle(Vector2.ZERO,spot[1],Color.WHITE)
