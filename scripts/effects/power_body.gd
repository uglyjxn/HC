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
# Schneeball: wächst beim Rollen und trifft entsprechend härter.
var size := 1.0
# Fällt von oben und zeigt dabei nach unten.
var falling := false
# Geisterwolf: läuft er gerade?
var moving := false
var age := 0.0
var skin: FxSkin

const DARK := Color("14101f")
const LIT: Array[String] = ["warm","spear","tornado","raven","snake","ghost","phoenix","flame","fireball","wolf","guard","statue","serpent","paw","hand","hammer","feather"]
const PALE := Color("fff6da")

# Ein Material für alle leuchtenden Körper. Es bleibt immer bestehen: Sonst verwirft Godot den Shader mit
# dem letzten Körper und übersetzt ihn beim nächsten Wurf neu, das Bild bleibt dann kurz stehen.
static var unlit: CanvasItemMaterial

static func unlit_material() -> CanvasItemMaterial:
	if unlit == null:
		unlit = CanvasItemMaterial.new()
		unlit.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	return unlit

func _ready() -> void:
	z_index = 2
	if kind == "warm":
		# Mit Licht übersetzt Godot die Shader ein zweites Mal, sonst beim ersten Treffer.
		var lamp := PointLight2D.new()
		lamp.texture = CourtGlow.shared_texture()
		lamp.texture_scale = 4
		lamp.energy = 0.004
		lamp.range_z_max = 2
		add_child(lamp)
		# Der Lichtfleck, den jeder Treffer auf den Boden wirft.
		var pool := Polygon2D.new()
		pool.polygon = PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)])
		pool.color = Color(1,1,1,0.004)
		pool.material = CourtGlow.shared_material()
		add_child(pool)
	if kind in LIT:
		# Leuchtet von selbst, sonst verschluckt das Raumlicht Geister und Flammen.
		material = unlit_material()
	# Aufrecht trotz gestauchter Welt.
	if kind not in ["wave","arc","ice"]:
		scale.y = 1.0/WorldView.PROJECTION
	skin = FxSkin.dress(self,"crow" if kind == "raven" else kind,tone if tone != Color("efc686") else Color("ffd27a"))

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
	if skin:
		if kind != "arc":
			shadow(20)
		return
	match kind:
		"warm": warm()
		"axe": axe()
		"crow": crow()
		"icicle": icicle()
		"wheel": wheel()
		"wave": wave()
		"arc": arc()
		"ice": ice()
		"stone": stone()
		"shot": shot()
		"lid": CoffinLid.paint(self,age,0.85)
		"glass": glass()
		"spear": spear()
		"tornado": tornado()
		"raven": crow()
		"snake": snake()
		"ghost": ghost()
		"phoenix": phoenix()
		"flame": flame()
		"fireball": fireball()
		"wolf": wolf()
		"guard": guard()
		"statue": statue()
		"serpent": serpent()
		"paw": paw()
		"hand": hand()
		"hammer": hammer()
		"feather": feather()
		"anvil": anvil()
		"snowball": snowball()
		"bread": bread()

# Zeichnet fast unsichtbar alles, was leuchtende Körper brauchen, damit der erste Wurf im Kampf nicht ruckelt.
# Zählt gezeichnete Bilder statt Sekunden, das Laden des Raums dauert länger als jede Frist.
var drawn := 0
func warm() -> void:
	var faint := Color(1,1,1,0.004)
	draw_rect(Rect2(0,0,2,2),faint)
	draw_circle(Vector2.ZERO,2,faint)
	draw_polyline(PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)]),faint,2,true)
	draw_colored_polygon(PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)]),faint)
	drawn += 1
	if drawn > 20:
		queue_free()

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
	draw_set_transform(Vector2(0,-26-height),seen().angle(),Vector2.ONE*(1.9 if falling else 1.0))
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
	# Im ersten Bild hat die Bahn noch keine Fläche.
	if age <= 0 or reach.is_zero_approx():
		return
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

# ---- Körper aus DivinePowers ----

func shape(points: PackedVector2Array, tint: Color, edge := 2.5) -> void:
	draw_colored_polygon(points,tint)
	points.append(points[0])
	draw_polyline(points,Color(DARK,tint.a),edge,true)

# Verschwindet gegen Ende der Lebenszeit.
func fade(seconds := 0.2) -> float:
	return clampf((life-age)/seconds,0,1) if life > 0 else 1.0

# Geisterspeer: fliegt waagerecht oder fällt senkrecht.
func spear() -> void:
	shadow(10)
	draw_set_transform(Vector2(0,-34-height),seen().angle())
	var see := fade()
	for i: int in 4:
		draw_line(Vector2(-120+i*22,0),Vector2(20,0),Color(tone,0.14*see),15-i*3,true)
	draw_line(Vector2(-58,0),Vector2(30,0),Color(DARK,see),7,true)
	draw_line(Vector2(-58,0),Vector2(30,0),Color(tone.lerp(Color.WHITE,0.35),see),3.4,true)
	shape(PackedVector2Array([Vector2(24,0),Vector2(33,-10),Vector2(62,0),Vector2(33,10)]),Color(PALE,see))
	draw_set_transform(Vector2.ZERO)

func tornado() -> void:
	shadow(40)
	for i: int in 9:
		var share := i/8.0
		var at := Vector2(sin(age*5+i*0.7)*9*share,-6-i*15)
		var wide := lerpf(16,62,share)
		for j: int in 2:
			var from := age*(13-i)+j*PI+i
			var arc := PackedVector2Array()
			for k: int in 14:
				var a := from+k*0.19
				arc.append(at+Vector2(cos(a)*wide,sin(a)*wide*0.32))
			draw_polyline(arc,Color(DARK,0.35),9,true)
			draw_polyline(arc,Color(tone.lerp(Color.WHITE,0.3 if j else 0.0),0.85-0.4*share),5,true)

func snake() -> void:
	shadow(8)
	var way := seen()
	var side := way.orthogonal()
	var line := PackedVector2Array()
	for i: int in 16:
		line.append(Vector2(0,-16)-way*i*5.5+side*sin(age*22-i*0.8)*(2+i*0.5))
	draw_polyline(line,DARK,13,true)
	draw_polyline(line,tone.darkened(0.35),9,true)
	draw_polyline(line.slice(0,12),tone,4,true)
	var head := line[0]
	shape(PackedVector2Array([head+way*17,head+side*9+way*3,head-way*7+side*5,head-way*7-side*5,head-side*9+way*3]),tone)
	for turn: int in [-1,1]:
		draw_circle(head+way*6+side*4*turn,2,DARK)
		draw_line(head+way*16,head+way*24+side*4*turn,Color("ff5a4d"),1.6,true)

# Seele: heller Kopf mit wehendem Schweif. Als Schattenbild steht sie nur da und glüht auf.
func ghost() -> void:
	shadow(9)
	var way := seen() if life <= 0 else Vector2.UP
	var big := 1.0 if life <= 0 else 1.7+0.5*age/life
	var at := Vector2(0,-40)
	var side := way.orthogonal()
	for i: int in 7:
		draw_circle(at-way*i*9*big+side*sin(age*14-i)*i*1.6,(13-i*1.6)*big,Color(tone,0.5-0.055*i))
	draw_circle(at,12*big,PALE)
	for turn: int in [-1,1]:
		draw_circle(at+Vector2(4.5*turn,-1)*big,2.6*big,DARK)
	draw_circle(at+Vector2(0,5)*big,2.2*big,DARK)

func phoenix() -> void:
	shadow(16)
	var way := seen()
	var side := way.orthogonal()
	var at := Vector2(0,-52)
	var flap := sin(age*16)
	for i: int in 8:
		draw_circle(at-way*(10+i*9)+side*sin(age*19-i)*4,11-i*1.2,Color(Color("ffd25e").lerp(Color("ff4a1c"),i/7.0),0.6-i*0.06))
	for turn: int in [-1,1]:
		var tip := at+side*turn*(40+6*flap)-way*(10+12*flap)
		shape(PackedVector2Array([at+way*8,at+side*turn*20+way*10,tip,at+side*turn*24-way*13,at-way*10]),Color("ff7a28"))
		draw_line(at+side*turn*6,tip,Color("ffe27a"),3,true)
	shape(PackedVector2Array([at+way*26,at+side*8+way*8,at-way*14,at-side*8+way*8]),Color("ffd25e"))
	draw_circle(at+way*12,2.4,DARK)

# Flammensäule, die aus dem Boden schlägt.
func flame() -> void:
	var see := fade(0.25)
	var rise := minf(1,age/0.08)
	for i: int in 3:
		var wide := (34-i*9)*see
		var high := (118-i*30)*rise*(0.6+0.4*see)
		var tip := Vector2(sin(age*30+i)*8,-high)
		draw_colored_polygon(PackedVector2Array([Vector2(-wide,4),Vector2(-wide*0.8,-high*0.4+sin(age*41+i)*5),tip,Vector2(wide*0.7,-high*0.45),Vector2(wide,4),Vector2(0,10)]) if wide > 1 else PackedVector2Array([Vector2(-1,0),Vector2(0,-1),Vector2(1,0)]),[Color("e8401c"),Color("ff9a34"),Color("fff0a8")][i])

func fireball() -> void:
	shadow(10)
	var way := seen()
	var at := Vector2(0,-32)
	for i: int in 6:
		draw_circle(at-way*i*9+Vector2(0,sin(age*31+i*2)*2.5),14-i*2,Color(Color("ffb63e").lerp(Color("e8401c"),i/5.0),0.8-i*0.11))
	draw_circle(at,11,Color("ff8a2c"))
	draw_circle(at+way*2,6,PALE)

func wolf() -> void:
	shadow(18)
	var way := -1.0 if seen().x < -0.05 else 1.0
	var run := age*(15.0 if moving else 0.0)
	var bob := sin(run)*3
	draw_set_transform(Vector2(0,-26+bob),sin(run)*0.06*way,Vector2(way,1)*1.15)
	var fur := Color("3f6b3a")
	for i: int in 4:
		var hip := Vector2(-17 if i < 2 else 13,4)
		var swing := sin(run+i*PI*0.5+(PI if i%2 else 0.0))*11
		draw_line(hip,hip+Vector2(swing,20-bob),DARK,8,true)
		draw_line(hip,hip+Vector2(swing,19-bob),fur.darkened(0.2),4.5,true)
	shape(PackedVector2Array([Vector2(-22,-2),Vector2(-44,-14-bob),Vector2(-38,-1),Vector2(-24,6)]),fur)
	shape(PackedVector2Array([Vector2(-24,-4),Vector2(-8,-10),Vector2(8,-15),Vector2(19,-19),Vector2(22,-31),Vector2(28,-21),Vector2(37,-17),Vector2(46,-10),Vector2(43,-5),Vector2(29,-4),Vector2(20,7),Vector2(-2,6),Vector2(-20,9)]),fur)
	draw_polyline(PackedVector2Array([Vector2(-24,-4),Vector2(-8,-10),Vector2(8,-15),Vector2(19,-19),Vector2(22,-31)]),tone,2.6,true)
	draw_circle(Vector2(31,-14),2.6,PALE)
	draw_set_transform(Vector2.ZERO)

# Eispanzer: vier Schollen kreisen um Elias.
func guard() -> void:
	for i: int in 4:
		var a := age*2.2+TAU*i/4
		var at := Vector2(cos(a)*40,-38+sin(a)*13)
		var see := 0.55+0.4*(0.5+0.5*sin(a))
		shape(PackedVector2Array([at+Vector2(0,-17),at+Vector2(8,-4),at+Vector2(4,15),at+Vector2(-5,13),at+Vector2(-8,-5)]),Color(tone,see),2)
		draw_line(at+Vector2(0,-14),at+Vector2(-1,10),Color(1,1,1,see),2,true)

# Eisfigur: ein grober Umriss mit Kapuze, der vor dem Zerspringen zittert.
func statue() -> void:
	shadow(20)
	var shake := Vector2(sin(age*90)*3*maxf(0,age/life-0.5),0) if life > 0 else Vector2.ZERO
	draw_set_transform(shake)
	shape(PackedVector2Array([Vector2(-19,0),Vector2(-15,-46),Vector2(-21,-58),Vector2(-8,-68),Vector2(8,-68),Vector2(21,-58),Vector2(15,-46),Vector2(19,0)]),Color(tone,0.9))
	shape(PackedVector2Array([Vector2(-15,-64),Vector2(-16,-84),Vector2(-9,-97),Vector2(0,-103),Vector2(9,-97),Vector2(16,-84),Vector2(15,-64)]),Color(tone.lerp(Color.WHITE,0.4),0.95))
	shape(PackedVector2Array([Vector2(-9,-68),Vector2(-10,-82),Vector2(0,-92),Vector2(10,-82),Vector2(9,-68)]),tone.darkened(0.45))
	for line: Array in [[Vector2(-12,-10),Vector2(-6,-56)],[Vector2(6,-14),Vector2(11,-50)],[Vector2(-13,-72),Vector2(-12,-86)]]:
		draw_line(line[0],line[1],Color(1,1,1,0.85),2.4,true)
	draw_set_transform(Vector2.ZERO)

# Weltenschlange: schießt aus dem Boden hoch und schnappt zu.
func serpent() -> void:
	var up := 1.0-height/480.0 if life <= 0 else fade(0.3)
	shadow(46)
	if up < 0.05:
		return
	var hide := Color("1f3b2a")
	var left := PackedVector2Array()
	var right := PackedVector2Array()
	for i: int in 18:
		var share := i/17.0
		var mid := Vector2(sin(share*5+age*7)*24*(1-share*0.4),-share*172*up)
		var wide := lerpf(34,20,share)
		left.append(mid-Vector2(wide,0))
		right.append(mid+Vector2(wide,0))
	var skin := left.duplicate()
	for i: int in range(17,-1,-1):
		skin.append(right[i])
	shape(skin,hide,5)
	# Bauchschuppen und Mondlicht auf der linken Flanke.
	for i: int in range(1,17):
		draw_line(left[i].lerp(right[i],0.42),left[i].lerp(right[i],0.86)+Vector2(0,5),Color("6d8f4c"),5,true)
	draw_polyline(left,tone,3.4,true)
	var head := left[17].lerp(right[17],0.5)
	shape(PackedVector2Array([head+Vector2(-20,12),head+Vector2(-39,-6),head+Vector2(-33,-27),head+Vector2(-14,-44),head+Vector2(0,-49),head+Vector2(14,-44),head+Vector2(33,-27),head+Vector2(39,-6),head+Vector2(20,12)]),hide,4)
	shape(PackedVector2Array([head+Vector2(-21,8),head+Vector2(-13,30),head+Vector2(0,36),head+Vector2(13,30),head+Vector2(21,8),head+Vector2(0,2)]),Color("a3263c"),3)
	draw_polyline(PackedVector2Array([head+Vector2(-39,-6),head+Vector2(-33,-27),head+Vector2(-14,-44),head+Vector2(0,-49)]),tone,3.4,true)
	for turn: int in [-1,1]:
		var eye := head+Vector2(18*turn,-17)
		shape(PackedVector2Array([eye+Vector2(-9*turn,5),eye+Vector2(-3*turn,-3),eye+Vector2(11*turn,-7),eye+Vector2(6*turn,4)]),Color("ffe27a"),2)
		draw_line(eye+Vector2(turn,-4),eye+Vector2(turn,4),DARK,2.4,true)
		draw_line(eye+Vector2(-11*turn,1),eye+Vector2(13*turn,-11),tone,3,true)
		shape(PackedVector2Array([head+Vector2(8*turn,4),head+Vector2(17*turn,3),head+Vector2(13*turn,27)]),PALE,2)

# Bärentatze: fällt flach herab, dunkles Fell mit hellem Rand und langen Krallen.
func paw() -> void:
	shadow(60)
	var at := Vector2(0,-18-height)
	var see := fade(0.25)
	var fur := Color(Color("24402c"),see)
	var palm := PackedVector2Array()
	for i: int in 26:
		var a := TAU*i/26
		palm.append(at+Vector2(cos(a)*47,sin(a)*37+6)*(1.0+(0.09 if i%2 else -0.03)))
	shape(palm,fur,4)
	shape(PackedVector2Array([at+Vector2(0,-14),at+Vector2(24,2),at+Vector2(27,20),at+Vector2(11,28),at+Vector2(0,23),at+Vector2(-11,28),at+Vector2(-27,20),at+Vector2(-24,2)]),Color(tone.darkened(0.25),see),3)
	for i: int in 4:
		var toe := at+Vector2(-45+i*30,-32-(13 if i in [1,2] else 0))
		var lean := Vector2((i-1.5)*5,0)
		shape(PackedVector2Array([toe+Vector2(-8,-12),toe+Vector2(-3,-31)+lean,toe+Vector2(3,-45)+lean*1.8,toe+Vector2(6,-28)+lean,toe+Vector2(8,-10)]),Color(PALE,see),3)
		draw_circle(toe,18,Color(DARK,see))
		draw_circle(toe,14.5,fur)
		draw_circle(toe+Vector2(0,4),7,Color(tone.darkened(0.25),see))
		draw_arc(toe,14,PI,TAU,14,Color(tone,see),3,true)

# Knochenhand: fünf Finger krallen sich aus dem Boden.
func hand() -> void:
	shadow(34)
	var up := minf(1,age/0.1)*fade(0.2)
	var grip := clampf((age-0.12)/0.2,0,1)
	for i: int in 5:
		var root := Vector2(-28+i*14,0)
		var mid := root+Vector2((i-2)*9,-52-(8 if i in [1,2,3] else 0))*up
		var tip := mid+Vector2(-(i-2)*17*grip,-30+44*grip)*up
		for layer: Array in [[12,DARK],[7,Color("e8e4c4")]]:
			draw_polyline(PackedVector2Array([root,mid,tip]),layer[1],layer[0],true)
		draw_circle(mid,6,Color("e8e4c4"))

func hammer() -> void:
	shadow(36)
	draw_set_transform(Vector2(0,-30-height),0.0,Vector2.ONE*1.5)
	var see := fade(0.2)
	draw_line(Vector2(0,-12),Vector2(0,-72),Color(DARK,see),13,true)
	draw_line(Vector2(0,-12),Vector2(0,-70),Color(Color("8a5a36"),see),8,true)
	shape(PackedVector2Array([Vector2(-34,-16),Vector2(-28,-22),Vector2(28,-22),Vector2(34,-16),Vector2(34,14),Vector2(28,20),Vector2(-28,20),Vector2(-34,14)]),Color(Color("8fa3b8"),see),3)
	draw_line(Vector2(-27,-15),Vector2(27,-15),Color(1,1,1,see),4,true)
	draw_polyline(PackedVector2Array([Vector2(5,-9),Vector2(-7,2),Vector2(5,2),Vector2(-5,14)]),Color(tone,see),4,true)
	draw_set_transform(Vector2.ZERO)

func feather() -> void:
	shadow(6)
	draw_set_transform(Vector2(0,-34),seen().angle())
	draw_line(Vector2(-46,0),Vector2(-16,0),Color(tone,0.35),7,true)
	shape(PackedVector2Array([Vector2(26,0),Vector2(8,-7),Vector2(-20,-6),Vector2(-14,0),Vector2(-20,6),Vector2(8,7)]),Color("3d2c68"),2)
	draw_line(Vector2(-24,0),Vector2(24,0),tone,2.2,true)
	draw_set_transform(Vector2.ZERO)

func anvil() -> void:
	shadow(36)
	draw_set_transform(Vector2(0,-6-height),0,Vector2.ONE*1.35)
	shape(PackedVector2Array([Vector2(-24,0),Vector2(-18,-9),Vector2(-9,-13),Vector2(-10,-24),Vector2(-24,-28),Vector2(-46,-37),Vector2(-24,-42),Vector2(32,-42),Vector2(32,-28),Vector2(12,-24),Vector2(10,-13),Vector2(18,-9),Vector2(24,0)]),Color("5d6472"),3)
	draw_line(Vector2(-23,-39),Vector2(30,-39),Color("c9d4e2"),3.4,true)
	draw_line(Vector2(-9,-13),Vector2(9,-13),tone,2.4,true)
	draw_set_transform(Vector2.ZERO)

func snowball() -> void:
	shadow(24*size)
	var r := 23.0*size
	var at := Vector2(0,-r)
	draw_circle(at,r+3,DARK)
	draw_circle(at,r,Color("bfe6ff"))
	draw_circle(at+Vector2(-r*0.22,-r*0.26),r*0.68,Color("f4fbff"))
	# Rollende Furchen und was unterwegs hängen blieb.
	for i: int in 5:
		var a := age*9*(1.0 if heading.x >= 0 else -1.0)+i*TAU/5
		draw_arc(at,r*0.62,a,a+0.7,8,Color("8fc4ea"),3,true)
	draw_line(at,at+Vector2.from_angle(age*9)*r*1.25,Color("6b4630"),3,true)

func bread() -> void:
	shadow(19)
	var hop := absf(sin(age*3))*5
	var at := Vector2(0,-15-hop)
	for i: int in 3:
		var y := fmod(age*22+i*13,38)
		draw_arc(at+Vector2(-9+i*9,-16-y),4,-PI*0.5,PI*0.5,6,Color(1,0.95,0.8,0.5*(1-y/38)),2,true)
	shape(PackedVector2Array([at+Vector2(-25,5),at+Vector2(-23,-7),at+Vector2(-11,-14),at+Vector2(11,-14),at+Vector2(23,-7),at+Vector2(25,5),at+Vector2(14,10),at+Vector2(-14,10)]),Color("c57a34"))
	for i: int in 3:
		draw_line(at+Vector2(-15+i*12,-9),at+Vector2(-9+i*12,2),Color("ffe0a0"),3.4,true)
