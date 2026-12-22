class_name FormFx
extends Node2D

# Zeichnet alles, was die Waffen-Formen zusätzlich zeigen. Nur Darstellung.
# duration 0: bleibt, bis die Form es entfernt.
const DARK := Color("0d0f1c")
const GOLD := Color("ffc452")
const PALE := Color("fff3c8")
const MINT := Color("6ff0dc")
const FIRE: Array[Color] = [Color("7a1420"),Color("d8391c"),Color("ff7a22"),Color("ffc23c"),Color("fff2ae")]
const STEAM := Color("d9e4ee")
const UP := 1.0/0.65

var kind := ""
var age := 0.0
var duration := 0.4
var aim := Vector2.RIGHT
var tip := Vector2.ZERO
var ink := MINT
var amount := 0.0
var lit := false
var radius := 90.0
var beat := 0.3
var shots := 0
var follow: Node2D
var glow := 0.0
var parts: Array[Dictionary] = []
var lamp: PointLight2D
static var blur: GradientTexture2D

static func spawn(hero: Hunter, what: String, at: Vector2, seconds: float, under := false) -> FormFx:
	var node := FormFx.new()
	node.kind = what
	node.position = at
	node.duration = seconds
	node.aim = hero.facing
	node.z_index = -1 if under else 3
	hero.get_parent().add_child(node)
	return node

func _ready() -> void:
	if kind in ["breath","blaze","verdict","pitch","impact"]:
		if blur == null:
			blur = GradientTexture2D.new()
			blur.gradient = Gradient.new()
			blur.gradient.colors = [Color.WHITE,Color(1,1,1,0)]
			blur.fill = GradientTexture2D.FILL_RADIAL
			blur.fill_from = Vector2(0.5,0.5)
			blur.fill_to = Vector2(1,0.5)
			blur.width = 256
			blur.height = 256
		lamp = PointLight2D.new()
		lamp.texture = blur
		lamp.texture_scale = 2.4
		lamp.color = Color("ff8c33")
		lamp.energy = 0
		add_child(lamp)

func _process(dt: float) -> void:
	age += dt
	if is_instance_valid(follow):
		position = follow.position
	if duration > 0 and age >= duration:
		queue_free()
		return
	if lamp: lamp.energy = light()
	if kind == "breath": puff(dt)
	queue_redraw()

func light() -> float:
	var fade := 1.0-age/duration if duration > 0 else 1.0
	match kind:
		"breath":
			glow = lerpf(glow,1.0 if lit else 0.0,0.2)
			lamp.position = aim*130
			return glow*(1.3+0.25*sin(age*41))
		"pitch": return (1.1+0.2*sin(age*31))*minf(1,fade*3) if lit else 0.0
	return 1.7*fade

# ---- Hilfen
# Sehr schmale oder verdrehte Flächen kann Godot nicht zerlegen, die fallen weg.
func fill(points: PackedVector2Array, tone: Color) -> void:
	if not Geometry2D.triangulate_polygon(points).is_empty():
		draw_colored_polygon(points,tone)

func shard(from: Vector2, to: Vector2, width: float, tone: Color) -> void:
	var way := to-from
	if way.length_squared() < 1 or width < 0.15: return
	var side := way.normalized().orthogonal()*width
	var mid := from+way*0.35
	fill(PackedVector2Array([from,mid+side,to,mid-side]),tone)

func blob(at: Vector2, r: float, tone: Color, turn := 0.0, corners := 7, squash := 1.0) -> void:
	if r < 0.8: return
	var points := PackedVector2Array()
	for k: int in corners*2:
		points.append(at+Vector2.from_angle(k*PI/corners+turn)*Vector2(1,squash)*r*(1.0 if k % 2 == 0 else 0.8))
	fill(points,tone)

func band(r: float, from: float, sweep: float, width: float, tone: Color) -> void:
	draw_arc(Vector2.ZERO,r,from,from+sweep,maxi(8,int(absf(sweep)*14)),tone,width,true)


func out(t: float) -> float: return 1.0-pow(1.0-t,3)

func _draw() -> void:
	var t := clampf(age/duration,0,1) if duration > 0 else 0.0
	var f := 1.0-t
	match kind:
		"takt":
			for i: int in 9:
				var a := -PI/2+(i-4)*0.42
				var at := Vector2.from_angle(a+PI)*58
				var on := i < int(amount)
				blob(at,8,DARK,a,4)
				blob(at,5.5,(MINT if i % 2 == 0 else Color("ff6a4d")) if on else Color("39405c"),a,4)
		"cut":
			var up := Vector2(0,-58*UP)
			var side := tip.normalized().orthogonal()
			for layer: Array in [[30.0,Color(DARK,0.8*f)],[21.0,Color(ink,f)],[8.0,Color(1,1,1,f)]]:
				var points := PackedVector2Array()
				for i: int in 13:
					var u := i/12.0
					points.append(tip*(u*1.25-0.12)+up+side*(sin(u*PI)*30+sin(u*PI)*layer[0]*0.5*f))
				for i: int in range(12,-1,-1):
					var u := i/12.0
					points.append(tip*(u*1.25-0.12)+up+side*(sin(u*PI)*30-sin(u*PI)*layer[0]*0.5*f))
				fill(points,layer[1])
		"verdict":
			# Klingen brechen der Reihe nach aus dem Riss.
			var way := tip.normalized()
			var side := way.orthogonal()
			var count := 9 if lit else 5
			for i: int in count:
				var u := (i+0.6)/count
				var grow := clampf(t*3.4-u*1.3,0,1)
				var gone := clampf((t-0.45-u*0.2)*3.2,0,1)
				if grow <= 0 or gone >= 1: continue
				var root := tip*u+side*sin(i*5.1)*20
				var high := (70.0+75.0*sin(u*PI*0.85)+20*sin(i*3.3))*(1.0 if lit else 0.6)*out(grow)*(1.0-gone)
				var top := root+Vector2(way.x*high*0.45+sin(i*7.3)*10,-high*UP)
				var w := high*0.12
				for layer: Array in [[1.5,DARK],[1.0,GOLD if lit else Color("8d95b4")],[0.3,Color.WHITE]]:
					var wide: float = w*layer[0]
					fill(PackedVector2Array([root+Vector2(-wide,0),root+Vector2(-wide*0.7,-high*0.5*UP)+(top-root)*0.1,top+(top-root)*(layer[0]-1.0)*0.12,root+Vector2(wide*0.8,-high*0.4*UP)+(top-root)*0.1,root+Vector2(wide,0),root+Vector2(0,wide*0.5)]),layer[1])
				for k: int in 2: blob(root+side*(30+k*8)*(1 if k == 0 else -1)*grow-Vector2(0,40*sin(grow*PI)),7*(1.0-gone),Color("4d5474"),i+k,5)
		"landing":
			for i: int in 14:
				var u := (i+fmod(age*3,1.0))/14.0
				var at := tip*u-Vector2(0,sin(u*PI)*120*UP)
				blob(at,6,DARK,0,4)
				blob(at,4,GOLD,0,4)
			draw_circle(tip,72,Color(GOLD,0.14))
			draw_arc(tip,72,0,TAU,48,DARK,7,true)
			draw_arc(tip,72,0,TAU,48,GOLD,3,true)
			for i: int in 4:
				var way := Vector2.from_angle(i*PI/2+age*1.5)
				shard(tip+way*52,tip+way*96,9,DARK)
				shard(tip+way*54,tip+way*92,5.5,PALE)
		"impact":
			var r := 160*out(t)
			draw_circle(Vector2.ZERO,r,Color(GOLD,0.16*f))
			for layer: Array in [[24.0,DARK],[15.0,GOLD],[6.0,Color.WHITE]]: band(r,0,TAU,layer[0]*f,Color(layer[1],f))
			for i: int in 8:
				# Windrose im Pflaster
				var way := Vector2.from_angle(i*TAU/8)
				shard(way*12,way*(150 if i % 2 == 0 else 92)*out(minf(1,t*2)),13 if i % 2 == 0 else 8,Color(DARK,minf(1,f*1.8)))
				shard(way*12,way*(140 if i % 2 == 0 else 84)*out(minf(1,t*2)),8 if i % 2 == 0 else 5,Color(PALE,minf(1,f*1.8)))
			for i: int in 12:
				var way := Vector2.from_angle(i*TAU/12+0.2)
				blob(way*(70+90*out(t))-Vector2(0,sin(t*PI)*(40+i%3*24)),(13-i%4*2)*f,Color("4d5474"),i,5)
		"chip":
			for i: int in 9:
				var at := Vector2.from_angle(i*TAU/9+0.4)*(16+i%3*16)*out(t)-Vector2(0,30*t)
				blob(at,(13-i%3*3)*f*0.7,Color(DARK,0.7),i,5)
				blob(at,(9-i%3*2)*f*0.7,Color("cfe4f5"),i,5)
		"steam":
			for layer: int in 2:
				for i: int in 16:
					var way := Vector2.from_angle(i*TAU/16+0.2)*(50+i%3*20+130*out(t))
					var r := (30.0-i%4*5)*(0.6+0.8*out(t))*(1.0-t*t)
					blob(way-Vector2(0,40+60*t),r*(1.0 if layer == 0 else 0.72),Color(DARK,0.7*f) if layer == 0 else Color(STEAM,f),i+age*2,6)
			band(190*out(t),0,TAU,9*f,Color(STEAM,f))
		"pin":
			# Eine Lanzenspitze hält den Gegner an der Wand.
			var chest := Vector2(0,-52*UP)
			var from := chest-aim*(58.0+30*maxf(0,1.0-age*12))
			draw_line(from,chest+aim*20,DARK,9,true)
			draw_line(from,chest+aim*20,Color("915039"),5,true)
			for x: float in [0.1,0.45]:
				draw_line(from.lerp(chest,x)-aim.orthogonal()*5,from.lerp(chest,x)+aim.orthogonal()*5,GOLD,4)
			band(0.1+40*minf(1,age*6),0,TAU,3*maxf(0,1.0-age*4),PALE)
		"ready":
			for i: int in 6:
				var way := Vector2.from_angle(i*TAU/6+age)
				shard(Vector2(0,-62)+way*(20+50*out(t)),Vector2(0,-62)+way*(44+50*out(t)),5*f,PALE)
		"breath": draw_breath()
		"blob":
			var at := tip*t-Vector2(0,sin(t*PI)*90)
			for i: int in 5: blob(at-tip.normalized()*i*13+Vector2(0,sin(i*3+age*30)*3),20-i*3.2,DARK,age*9+i,6)
			blob(at,14,Color("4a2a2c"),age*9,6)
			blob(at+Vector2(-4,-6),5,Color("ff9a3c"),age*9,5)
		"pitch":
			var grow := out(minf(1,age*5)) if not lit else 1.0
			var gone := minf(1,(duration-age)*2)
			for layer: Array in [[1.0,Color("08060c")],[0.92,Color("241319")],[0.6,Color("3a1c20")]]:
				var points := PackedVector2Array()
				for i: int in 22:
					points.append(Vector2.from_angle(i*TAU/22)*radius*grow*gone*layer[0]*(0.9+0.12*sin(i*2.7)+0.06*sin(i*5.1)))
				fill(points,layer[1])
			if not lit:
				for i: int in 5: blob(Vector2(sin(i*4.1),cos(i*2.9))*radius*0.55,3+4*absf(sin(age*3+i)),Color("7d4636"),i,5)
			else:
				for i: int in 17:
					var at := Vector2.from_angle(i*2.4)*radius*sqrt((i+0.5)/17.0)*0.95
					flame(at,(26+i%4*11)*gone*(0.75+0.35*sin(age*13+i*1.9)),i)
		"blaze":
			for layer: Array in [[30.0,FIRE[0]],[20.0,FIRE[2]],[8.0,FIRE[4]]]: band(150*out(t),0,TAU,layer[0]*f,Color(layer[1],f))
			for i: int in 14:
				var way := Vector2.from_angle(i*TAU/14)*(40+i%4*26)*out(t)
				blob(way-Vector2(0,120*t),(26-i%3*5)*f,FIRE[1+i%3],i+age*3,6)
		"vortex":
			var tones: Array[Color] = [MINT,GOLD,Color("ff5a40"),GOLD]
			for i: int in 4:
				var a := amount+i*PI/2
				for j: int in 3:
					var r := 74.0+j*32
					var high := Vector2(0,-(24+j*26)*1.2)
					draw_set_transform(high,0,Vector2.ONE)
					band(r,a-1.15+j*0.2,1.15,15-j*2,DARK)
					band(r,a-1.0+j*0.2,1.0,8-j,Color(tones[i],0.92))
					band(r,a-0.35+j*0.2,0.35,3.5,Color.WHITE)
			draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
			for k: int in shots:
				var at := Vector2.from_angle(amount*1.4+k*TAU/maxi(1,shots))*118-Vector2(0,62)
				blob(at,11,DARK,age*5,6)
				blob(at,7.5,Color("cfe4f5"),age*5,6)

func flame(at: Vector2, high: float, i: int) -> void:
	var lean := Vector2(sin(age*9+i)*7,0)
	for k: int in 3:
		var w: float = [0.36,0.26,0.14][k]*high
		var h: float = high*[1.5,1.15,0.7][k]
		fill(PackedVector2Array([at+Vector2(-w,-h*0.22),at+Vector2(0,h*0.04),at+Vector2(w,-h*0.22),at+Vector2(w*0.45,-h*0.6)+lean*0.5,at+Vector2(0,-h)+lean,at+Vector2(-w*0.6,-h*0.5)+lean*0.4]),[FIRE[1],FIRE[2],FIRE[4]][k])

func puff(dt: float) -> void:
	for p: Dictionary in parts:
		p.age += dt
		p.at += p.way*dt
		p.way *= exp(-1.7*dt)
		p.way.y -= 90*dt
	parts = parts.filter(func(p: Dictionary) -> bool: return p.age < p.life)
	if lit:
		for i: int in 3:
			parts.append({"at":global_offset()+aim*8,"way":aim.rotated(randf_range(-0.27,0.27))*randf_range(560,760),"age":0.0,"life":randf_range(0.3,0.5),"turn":randf()*6})

func global_offset() -> Vector2: return position

func draw_breath() -> void:
	# Kantige Feuerballen, außen dunkel, innen hell. Alle Ränder zuerst.
	for layer: int in 4:
		for p: Dictionary in parts:
			var u: float = p.age/p.life
			var r := (9.0+44.0*pow(u,0.7))*(1.0-pow(u,4))
			var tone: Color
			match layer:
				0: tone = Color("2a0c16")
				1: tone = FIRE[1] if u < 0.75 else FIRE[0]
				2: tone = FIRE[2] if u < 0.6 else FIRE[1]
				_: tone = FIRE[4] if u < 0.35 else FIRE[3]
			if layer == 3 and u > 0.62: continue
			blob(p.at-position,r*[1.14,1.0,0.7,0.4][layer],tone,p.turn+age*4,6)
	if lit:
		for i: int in 5: shard(Vector2.ZERO,aim.rotated((i-2)*0.16)*(74+16*sin(age*40+i)),8,FIRE[4])
