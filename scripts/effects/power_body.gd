class_name PowerBody
extends Node2D

# Sichtbarer Körper eines Segens: Axt, Krähe, Eiszapfen, Feuerrad, Donnerwelle, Blitzbogen, Eisbahn, Glutstein.
# Bewegung und Treffer rechnet WildPowers, hier wird nur gezeichnet.
var kind := "axe"
var tone := Color.WHITE
var heading := Vector2.RIGHT
# Nur für Blitzbogen und Eisbahn: Weg vom Start zum Ziel.
var reach := Vector2.ZERO
# Fallhöhe in Bildpunkten.
var height := 0.0
# Über 0 verschwindet der Körper nach dieser Zeit von selbst.
var life := 0.0
var age := 0.0

const DARK := Color("14101f")
const PALE := Color("fff6da")

func _ready() -> void:
	z_index = 2
	# Aufrecht trotz gestauchter Welt.
	if kind not in ["wave","arc","ice"]:
		scale.y = 1.0/WorldView.PROJECTION

func _process(dt: float) -> void:
	age += dt
	if life > 0 and age >= life:
		queue_free()
		return
	queue_redraw()

# Blickrichtung auf dem Bildschirm, weil die Welt gestaucht gezeichnet wird.
func seen() -> Vector2:
	return Vector2(heading.x,heading.y*WorldView.PROJECTION).normalized()

func shadow(width: float) -> void:
	draw_set_transform(Vector2.ZERO,0,Vector2(1,0.42))
	draw_circle(Vector2.ZERO,width,Color(0,0,0,0.3))
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	match kind:
		"axe": axe()
		"crow": crow()
		"icicle": icicle()
		"wheel": wheel()
		"wave": wave()
		"arc": arc()
		"ice": ice()
		"stone": stone()
		"shot": shot()
		"glass": glass()

func axe() -> void:
	shadow(17)
	for i: int in 5:
		draw_arc(Vector2(0,-34),29,age*19-0.5*i-0.5,age*19-0.5*i,8,Color(tone,0.5-0.09*i),5-i*0.7,true)
	draw_set_transform(Vector2(0,-34),age*19)
	draw_line(Vector2(-23,0),Vector2(24,0),DARK,8,true)
	draw_line(Vector2(-22,0),Vector2(23,0),Color("8a5a36"),4,true)
	var blade := PackedVector2Array([Vector2(9,-3),Vector2(4,-21),Vector2(17,-26),Vector2(30,-20),Vector2(24,-3)])
	draw_colored_polygon(blade,Color("9fb2c4"))
	draw_colored_polygon(PackedVector2Array([Vector2(4,-21),Vector2(17,-26),Vector2(30,-20),Vector2(17,-20)]),PALE)
	draw_polyline(blade,DARK,2.5,true)
	draw_set_transform(Vector2.ZERO)

func crow() -> void:
	shadow(9)
	# Jede Krähe schlägt in ihrem eigenen Takt.
	var flap := sin(age*17+get_instance_id()%7)
	var way := -1.0 if seen().x < -0.05 else 1.0
	draw_set_transform(Vector2(0,-54+flap*3),0,Vector2(way,1)*1.15)
	var tip := -26*flap-4
	var trunk := PackedVector2Array([Vector2(-20,3),Vector2(-10,-4),Vector2(4,-7),Vector2(10,-11),Vector2(16,-10),Vector2(19,-6),Vector2(12,2),Vector2(0,7),Vector2(-11,4),Vector2(-27,9)])
	feathers(Vector2(8,-4),Vector2(19,-7+tip*0.95),0.6,Color("35275a"))
	draw_colored_polygon(trunk,Color("2b1f49"))
	draw_colored_polygon(PackedVector2Array([Vector2(17,-9),Vector2(27,-4),Vector2(17,-5)]),Color("d8c48e"))
	feathers(Vector2(4,-3),Vector2(-20,-6+tip),1.0,Color("3d2c68"))
	# Mondlicht nur auf Kopf und Rücken.
	draw_polyline(PackedVector2Array([Vector2(-10,-4),Vector2(4,-7),Vector2(10,-11),Vector2(16,-10)]),tone,1.6,true)
	draw_circle(Vector2(14,-7),1.6,PALE)
	draw_set_transform(Vector2.ZERO)

# Flügel aus fünf Schwungfedern, von der Schulter zur Spitze.
func feathers(shoulder: Vector2, tip: Vector2, size: float, tint: Color) -> void:
	var elbow := shoulder.lerp(tip,0.45)+Vector2(2,-7)*size
	for i: int in 5:
		var share := i/4.0
		var root := shoulder.lerp(elbow,share*2) if share < 0.5 else elbow.lerp(tip,share*2-1)
		var end := root+Vector2(-13+3*share,13-6*share)*size
		var lead := shoulder.lerp(elbow,minf(1,share*2+0.5)) if share < 0.5 else elbow.lerp(tip,minf(1,share*2-0.5))
		draw_primitive(PackedVector2Array([root,lead,end]),PackedColorArray([tint,tint,tint.darkened(0.35)]),PackedVector2Array())
		draw_primitive(PackedVector2Array([shoulder,root,end]),PackedColorArray([tint,tint,tint.darkened(0.35)]),PackedVector2Array())
	draw_polyline(PackedVector2Array([shoulder,elbow,tip]),tone,2.0*size,true)

func icicle() -> void:
	shadow(8)
	draw_set_transform(Vector2(0,-26),seen().angle())
	draw_line(Vector2(-42,0),Vector2(-10,0),Color(tone,0.4),5,true)
	draw_colored_polygon(PackedVector2Array([Vector2(-14,0),Vector2(-4,-7),Vector2(22,0),Vector2(-4,7)]),tone)
	draw_colored_polygon(PackedVector2Array([Vector2(-14,0),Vector2(-4,-7),Vector2(22,0)]),Color.WHITE)
	draw_set_transform(Vector2.ZERO)

func wheel() -> void:
	shadow(26)
	var hub := Vector2(0,-33)
	for i: int in 7:
		draw_circle(hub-seen()*i*9+Vector2(0,sin(age*23+i)*4),25-i*2.6,Color(Color("ff5a1c").lerp(Color("ffd25e"),0.5+0.5*sin(age*17+i*2)),0.2))
	for i: int in 12:
		var a := TAU*i/12-age*9
		var out := Vector2.from_angle(a)
		draw_colored_polygon(PackedVector2Array([hub+out.rotated(-0.17)*25,hub+out.rotated(-0.35)*(36+5*sin(age*31+i*2)),hub+out.rotated(0.17)*25]),Color("ff7a28"))
	draw_arc(hub,25,0,TAU,40,DARK,9,true)
	draw_arc(hub,25,0,TAU,40,Color("7c4526"),5,true)
	for i: int in 8:
		var out := Vector2.from_angle(TAU*i/8+age*11*(signf(heading.x) if heading.x != 0 else 1.0))
		draw_line(hub,hub+out*24,DARK,6,true)
		draw_line(hub,hub+out*24,Color("c27a3c"),2.6,true)
	draw_arc(hub,28,0,TAU,40,Color("ffd878"),1.8,true)
	draw_circle(hub,6.5,DARK)
	draw_circle(hub,4,PALE)

func wave() -> void:
	var fade := clampf(1.3-age/0.6,0,1)
	draw_set_transform(Vector2.ZERO,heading.angle())
	var glow := PackedVector2Array()
	for i: int in 13:
		glow.append(Vector2.from_angle(-1.15+2.3*i/12)*Vector2(58,66)-Vector2(34,0))
	for i: int in 13:
		glow.append(Vector2.from_angle(1.15-2.3*i/12)*Vector2(18,58)-Vector2(34,0))
	draw_colored_polygon(glow,Color(tone,0.28*fade))
	for j: int in 3:
		var points := PackedVector2Array()
		for i: int in 15:
			var a := -1.15+2.3*i/14
			var jag := (9.0 if i%2 == 0 else -7.0)*(0.6+0.4*sin(floorf(age*30)*2.1+i*3.7+j))
			points.append(Vector2.from_angle(a)*Vector2(58-j*22+jag,66-j*6)-Vector2(34,0))
		draw_polyline(points,Color(DARK,0.55*fade),13-j*3,true)
		draw_polyline(points,Color(tone,fade),8-j*2,true)
		draw_polyline(points,Color(1,1,1,fade),3-j*0.7,true)
	draw_set_transform(Vector2.ZERO)

func arc() -> void:
	var fade := clampf(1.0-age/0.3,0,1)
	for j: int in 3:
		var points := PackedVector2Array()
		var side := reach.normalized().orthogonal()
		for i: int in 12:
			var edge := 0.0 if i == 0 or i == 11 else 1.0
			points.append(reach*i/11.0+side*sin(i*9.7+j*4.1+floorf(age*40))*19*edge+Vector2(0,-34))
		draw_polyline(points,Color(tone,0.3*fade),15,true)
		draw_polyline(points,Color(tone,fade),5,true)
		draw_polyline(points,Color(1,1,1,fade),2,true)

func ice() -> void:
	# Friert in einer Fünftelsekunde vom Start bis zum Ziel zu.
	var way := reach.normalized()
	var side := way.orthogonal()
	var width := WildPowers.LANE_WIDTH
	var full := reach.length()+width*1.2
	var grown := full*minf(1,age/0.2)
	var top := PackedVector2Array()
	var low := PackedVector2Array()
	for i: int in 11:
		var at := way*(grown*i/10.0-width*0.6)
		var bulge := sqrt(maxf(0.08,1.0-pow(absf(i-5)/5.0,6)))
		top.append(at-side*width*bulge*(0.86+0.2*sin(i*5.1)))
		low.append(at+side*width*bulge*(0.86+0.2*sin(i*3.7+2)))
	var edge := top.duplicate()
	low.reverse()
	edge.append_array(low)
	low.reverse()
	draw_colored_polygon(edge,Color(tone.lerp(Color("2f5f9c"),0.45),0.55))
	# Helle Bruchflächen und Risse statt eines glatten Balkens.
	for i: int in range(1,10,2):
		var mid := top[i].lerp(low[i],0.35+0.3*(0.5+0.5*sin(i*2.3)))
		draw_colored_polygon(PackedVector2Array([top[i-1].lerp(low[i-1],0.12),top[i+1].lerp(low[i+1],0.12),mid]),Color(tone.lerp(Color.WHITE,0.5),0.38))
		draw_polyline(PackedVector2Array([top[i-1].lerp(low[i-1],0.12),mid,low[i+1].lerp(top[i+1],0.15)]),Color(1,1,1,0.55),1.6,true)
	edge.append(edge[0])
	draw_polyline(edge,Color(DARK,0.6),5,true)
	draw_polyline(edge,Color(tone.lerp(Color.WHITE,0.6),0.95),2.4,true)
	for i: int in 4:
		var at := top[2+i*2].lerp(low[2+i*2],0.5+0.3*sin(i*4.0))
		var size := 7.0*maxf(0,sin(age*2.4+i*1.7))
		draw_line(at-Vector2(size,0),at+Vector2(size,0),Color.WHITE,1.6,true)
		draw_line(at-Vector2(0,size*1.4),at+Vector2(0,size*1.4),Color.WHITE,1.6,true)

func stone() -> void:
	shadow(26-height*0.03)
	var at := Vector2(height*0.35,-20-height)
	for i: int in 8:
		draw_circle(at+Vector2(i*6,-i*17),20-i*2.1,Color(Color("ff5a1c").lerp(Color("ffe27a"),i%2*0.5),0.42-i*0.045))
	draw_colored_polygon(PackedVector2Array([at+Vector2(-18,2),at+Vector2(-10,-15),at+Vector2(7,-18),at+Vector2(19,-4),at+Vector2(12,14),at+Vector2(-8,17)]),DARK)
	draw_colored_polygon(PackedVector2Array([at+Vector2(-12,2),at+Vector2(-6,-10),at+Vector2(6,-12),at+Vector2(13,-2),at+Vector2(6,10),at+Vector2(-6,11)]),Color("ff8a34"))
	draw_circle(at+Vector2(-1,-1),5,PALE)

func shot() -> void:
	shadow(9)
	draw_set_transform(Vector2(0,-26),seen().angle())
	draw_line(Vector2(-55,0),Vector2.ZERO,Color(tone,0.45),9,true)
	draw_circle(Vector2.ZERO,11,DARK)
	draw_circle(Vector2.ZERO,8,tone)
	draw_circle(Vector2.ZERO,4,PALE)
	draw_set_transform(Vector2.ZERO)

# Scherbe aus dem Kirchenfenster, jede in einer anderen Farbe.
func glass() -> void:
	var tint: Color = [Color("ff5a4d"),Color("ffc452"),Color("5fd0ff"),Color("8f6bff")][get_instance_id()%4]
	var way := seen()
	var side := way.orthogonal()
	var at := Vector2(0,-52)
	for layer: Array in [[1.35,DARK],[1.0,tint]]:
		var k: float = layer[0]
		draw_colored_polygon(PackedVector2Array([at+way*26*k,at+side*9*k-way*4,at-way*20*k,at-side*7*k+way*3]),layer[1])
	draw_colored_polygon(PackedVector2Array([at+way*20,at+side*3,at-way*8]),PALE)
