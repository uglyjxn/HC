class_name FxSkin
extends Node2D

# Bild eines Geschosses, eines Augment-Körpers, eines Blitzes oder einer Explosion im Tusche-Stil.
# Hängt am Körper, der Bewegung und Treffer rechnet. Die Bilder rendert tools/effects/render.py.
const DIRECTIONS := 16
# Zwei Bildpunkte je Weltpunkt.
const PIXEL := 0.5
# Alles, was fliegt, ist kleiner als gerendert. Nur das Bild, die Treffer rechnet der Körper.
const FLYING := 0.6
# Feindgeschosse bleiben etwas größer, ihnen muss man ausweichen.
const HOSTILE := 0.7
# Die Explosion füllt nur die Mitte und wird nie größer als BLOOM_MOST, den wahren Umkreis zeigt ein dünner Ring.
const BLOOM := 0.62
const BLOOM_MOST := 84.0
# So viele Explosionen blühen höchstens zugleich, jede weitere zeigt nur ihren Ring.
const BLOOMS := 3
const INK := Color("0e0a16")
# Kopf des Schweifs im Bild.
const TAIL_HEAD := Vector2(390,100)
# Art: Spalten und Zeilen im Bild.
const SHEETS: Dictionary[String,Vector2i] = {
	"spear":Vector2i(4,4),"icicle":Vector2i(4,4),"glass":Vector2i(4,4),"eshot":Vector2i(4,4),"fireball":Vector2i(4,4),"shot":Vector2i(4,4),
	"axe":Vector2i(4,4),"blade":Vector2i(4,4),"feather":Vector2i(4,4),"silver":Vector2i(4,4),"lid":Vector2i(4,4),"snake":Vector2i(4,8),
	"crow":Vector2i(4,2),"phoenix":Vector2i(4,2),"wolf":Vector2i(4,2),"ghost":Vector2i(4,2),"wheel":Vector2i(4,1),"hand":Vector2i(4,2),
	"snowball":Vector2i(4,3),"serpent":Vector2i(4,1),"door":Vector2i(4,2),"shards":Vector2i(3,1),"floe":Vector2i.ONE,"statue":Vector2i.ONE,
	"stone":Vector2i.ONE,"paw":Vector2i.ONE,"hammer":Vector2i.ONE,"anvil":Vector2i.ONE,"bread":Vector2i.ONE,"lance":Vector2i.ONE,
	"keg":Vector2i.ONE,"mine":Vector2i.ONE,"rod":Vector2i.ONE,
	"tail":Vector2i(2,4),"bolt":Vector2i(1,4),"blast":Vector2i(4,3),"flame":Vector2i(4,2),"tornado":Vector2i(4,2),"wave":Vector2i(4,1),"hit":Vector2i(3,2)
}
# Tonwerte statt fertiger Farben, der Shader färbt sie ein.
const TONED: Array[String] = ["tail","bolt","blast","flame","tornado","wave","hit"]
# Körper, deren Bild anders heißt, und solche ohne eigenes Bild.
const PICTURES: Dictionary[String,String] = {"raven":"crow","orbit":"blade","arc":"bolt","guard":"floe"}
const TAIL_ONLY: Array[String] = ["shield"]
# Schweif je Art: Länge, Breite, Abstand hinter der Mitte.
const TAILS: Dictionary[String,Array] = {
	"spear":[1.0,0.75,10.0],"icicle":[0.8,0.8,22.0],"glass":[0.65,0.6,14.0],"eshot":[0.75,0.95,-4.0],"fireball":[1.0,1.5,-6.0],
	"shot":[0.85,0.9,0.0],"axe":[0.8,1.1,0.0],"crow":[0.6,0.7,14.0],"raven":[0.6,0.7,14.0],"blade":[0.95,0.8,20.0],"orbit":[0.7,0.8,20.0],
	"lance":[1.2,0.9,-20.0],"feather":[0.7,0.6,10.0],"phoenix":[1.0,1.3,10.0],"stone":[1.5,1.9,-8.0],"wheel":[0.9,1.7,4.0],"silver":[1.1,0.9,16.0],
	"shield":[0.8,1.4,-6.0],"lid":[0.7,1.2,0.0]
}
# Feste Farben, wo kein Gott dahintersteht.
const TINTS: Dictionary[String,Color] = {
	"eshot":Color("ff3048"),"blade":Color("53efd8"),"orbit":Color("53efd8"),"lance":Color("ffc452"),"keg":Color("ff8a34"),
	"mine":Color("ff5030"),"rod":Color("ffdb68"),"fireball":Color("ff8244"),"silver":Color("83dfde"),"shield":Color("ffa640"),
	"lid":Color("ffb860"),"door":Color("7ff3e4")
}
const GLASS: Array[Color] = [Color("ff5a4d"),Color("ffc452"),Color("5fd0ff"),Color("a47bff")]

static var materials: Dictionary[Color,ShaderMaterial] = {}
static var sheets: Dictionary[String,Texture2D] = {}
# Blühende Explosionen: Stelle, Radius und Bild, bis zu dem sie zählen.
static var blooms: Array[Vector4] = []
# Variant, weil Elias beim Wechsel der Szene freigegeben wird.
static var hero: Variant

var kind := ""
var tone := Color.WHITE
var body: Sprite2D
var tail: Sprite2D
var pool: CourtGlow
var floes: Array[Sprite2D] = []
var last := Vector2.INF
var way := Vector2.RIGHT
var age := 0.0
# Größe des Bilds im Verhältnis zum gerenderten.
var size := 1.0
# Nur für Explosion und Aufschlag.
var seconds := 0.4

static func path(picture: String) -> String:
	return "res://assets/effects/%s.png" % picture

# Lädt alle Bilder nebenher, sonst stockt der erste Wurf jeder Art.
static func prepare(actor: Node2D) -> void:
	hero = actor
	for picture: String in SHEETS:
		if picture not in sheets:
			ResourceLoader.load_threaded_request(path(picture))

static func sheet(picture: String) -> Texture2D:
	if picture not in sheets:
		var waiting := ResourceLoader.load_threaded_get_status(path(picture)) in [ResourceLoader.THREAD_LOAD_IN_PROGRESS,ResourceLoader.THREAD_LOAD_LOADED]
		sheets[picture] = ResourceLoader.load_threaded_get(path(picture)) if waiting else load(path(picture))
	return sheets[picture]

# Ein Material je Farbe, das bestehen bleibt: Sonst übersetzt Godot den Shader bei jedem Wurf neu.
static func paint(color: Color) -> ShaderMaterial:
	if color not in materials:
		var made := ShaderMaterial.new()
		made.shader = preload("res://scripts/effects/fx_tone.gdshader")
		var deep := Color.from_hsv(fposmod(color.h-0.045,1.0) if color.h < 0.2 else color.h+0.05,minf(1,color.s*1.35+0.05),color.v*0.72)
		if color.s < 0.08:
			deep = Color("7f8fb8")
		made.set_shader_parameter("deep",deep)
		made.set_shader_parameter("mid",Color.from_hsv(color.h,minf(1,color.s*1.1),1.0) if color.s >= 0.08 else Color("d8e4ff"))
		made.set_shader_parameter("pale",color.lerp(Color("fffbe8"),0.82))
		materials[color] = made
	return materials[color]

# Hängt das Bild an einen Körper. Gibt null zurück, wenn es für diese Art keins gibt.
static func dress(host: Node2D, what: String, color := Color.WHITE) -> FxSkin:
	if PICTURES.get(what,what) not in SHEETS and what not in TAIL_ONLY:
		return null
	var skin := FxSkin.new()
	skin.kind = what
	skin.tone = TINTS.get(what,color)
	if what == "glass":
		skin.tone = GLASS[host.get_instance_id()%4]
	host.add_child(skin)
	return skin

# Explosion am Boden, radius in Weltpunkten. Wo gerade schon eine blüht, kommt nur der Ring dazu.
static func blast(parent: Node, at: Vector2, radius: float, color: Color, time := 0.42) -> void:
	var now := Engine.get_physics_frames()
	blooms = blooms.filter(func(other: Vector4) -> bool: return other.w > now and other.w < now+120)
	var crowded := blooms.size() >= BLOOMS
	for other: Vector4 in blooms:
		var near := at.distance_to(Vector2(other.x,other.y))
		if near < 12 and is_equal_approx(other.z,radius):
			return
		crowded = crowded or near < 70
	var made := flash("blast",parent,at,radius,color,time*0.8)
	if crowded:
		made.body.hide()
	else:
		blooms.append(Vector4(at.x,at.y,radius,now+ceili(time*0.5*Engine.physics_ticks_per_second)))
	if is_instance_valid(hero) and at.distance_to(hero.position) < 40:
		# Um Elias herum schlägt es hinter ihm hoch, sonst verschwindet er darin.
		made.z_index = -1

# Zackiger Aufschlag an der Stelle des Treffers.
static func hit(parent: Node, at: Vector2, radius: float, color: Color, time := 0.26, angle := 0.0) -> void:
	flash("hit",parent,at,radius,color,time).body.rotation = angle

static func flash(what: String, parent: Node, at: Vector2, radius: float, color: Color, time: float) -> FxSkin:
	var skin := FxSkin.new()
	skin.kind = what
	skin.tone = color
	skin.position = at
	skin.z_index = 3
	skin.scale = Vector2(1,1.0/WorldView.PROJECTION)*radius/100.0
	skin.seconds = time
	parent.add_child(skin)
	return skin

static func picture(parent: Node, what: String, color: Color) -> Sprite2D:
	var made := Sprite2D.new()
	made.texture = sheet(what)
	made.hframes = SHEETS[what].x
	made.vframes = SHEETS[what].y
	made.scale = Vector2.ONE*PIXEL
	made.material = paint(color) if what in TONED else PowerBody.unlit_material()
	parent.add_child(made)
	return made

func add_tail() -> void:
	tail = picture(self,"tail",tone)
	tail.centered = false
	tail.offset = -TAIL_HEAD

func _ready() -> void:
	# Bewegt sich in jedem Bild selbst, nur der Körper darüber braucht Zwischenbilder.
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_OFF
	if kind in TAILS:
		add_tail()
	if kind in TAILS or kind == "snake":
		size = HOSTILE if kind in ["eshot","lid"] else FLYING
	if kind == "guard":
		for i: int in 4:
			floes.append(picture(self,"floe",tone))
	elif kind not in TAIL_ONLY:
		body = picture(self,PICTURES.get(kind,kind),tone)
		body.scale *= size
	match kind:
		"hit":
			return
		"blast":
			body.offset = Vector2(0,-40)
			var bloom := minf(BLOOM,BLOOM_MOST/(scale.x*100))
			body.scale *= bloom
			glow(150*bloom,0.3)
			return
		"arc":
			return
		"glass":
			body.scale *= 0.85
			body.modulate = tone.lerp(Color.WHITE,0.12)
		"shot":
			body.modulate = tone.lerp(Color.WHITE,0.12)
		"snake","wolf":
			# Das dunkle Grün ginge auf dunklem Pflaster unter.
			body.modulate = Color(1.4,1.35,1.3)
		"wave":
			# Liegt flach auf dem Boden und wird mit ihm gestaucht.
			body.offset = Vector2(-60,0)
		"serpent":
			body.hframes = 1
			body.region_enabled = true
		"keg","rod":
			# Brennende Lunte und Funken an der Stange
			add_tail()
			tail.rotation = PI/2
			tail.position = Vector2(17,-93) if kind == "keg" else Vector2(2,-128)
			tail.scale = Vector2(0.13,0.16)
	glow({"keg":85.0,"mine":85.0,"rod":85.0,"floe":70.0,"bread":60.0,"tornado":190.0,"serpent":170.0,"flame":160.0}.get(kind,110.0),0.55)

# Farbiger Schein auf dem Boden.
func glow(radius: float, strength: float) -> void:
	pool = CourtGlow.new()
	pool.radius = radius
	pool.tint = Color(tone,0.26*strength)
	pool.z_index = -1
	add_child(pool)
	# Der Körper steht schon aufrecht, der Schein liegt flach.
	if kind != "wave":
		pool.scale.y *= WorldView.PROJECTION

# Setzt das passende Richtungsbild und dreht nur den kleinen Rest.
func point(angle: float, count := DIRECTIONS, first := 0) -> void:
	var step := TAU/count
	var index := posmod(roundi(angle/step),count)
	body.frame = first+index
	body.rotation = angle_difference(index*step,angle)

# Seitenansicht: schaut nach links oder rechts und neigt sich in die Flugrichtung.
func fly(lean: float) -> void:
	body.flip_h = way.x < -0.05
	body.rotation = (Vector2(absf(way.x),way.y).angle()*lean)*(-1.0 if body.flip_h else 1.0)

func _process(dt: float) -> void:
	age += dt
	var host := get_parent() as Node2D
	match kind:
		"blast","hit":
			burst()
			return
		"arc":
			stretch(host)
			return
	# Flugrichtung aus der Bewegung, für alles, was keine eigene hat.
	var here := host.position*Vector2(1,WorldView.PROJECTION)
	if last.is_finite() and here.distance_to(last) > 0.5:
		way = (here-last).normalized()
	last = here
	var at := Vector2.ZERO
	var see := 1.0
	if host is PowerBody:
		see = host.fade()
		way = host.seen()
	elif host is ForgeProp:
		see = clampf(host.left*2.5,0,1)
	match kind:
		"spear","icicle","glass","fireball","shot","feather":
			at = Vector2(0,-36-host.height)
			point(way.angle())
			if host.falling:
				body.scale = Vector2.ONE*PIXEL*1.35*size
				# Die Spitze steckt im Boden, nicht die Mitte.
				at.y += 36-(70 if kind == "icicle" else 96)*size
		"snake":
			at = Vector2(0,-36)
			point(way.angle(),8,int(age*14)%4*8)
		"eshot":
			way = (host.direction*Vector2(1,WorldView.PROJECTION)).normalized()
			at = Vector2(0,-30)
			point(way.angle())
			body.scale = Vector2.ONE*PIXEL*size*(0.74+0.04*sin(age*24))
		"silver":
			# Die Lanze selbst dreht sich in Flugrichtung, das Bild bleibt aufrecht.
			rotation = -host.rotation
			way = (host.direction*Vector2(1,WorldView.PROJECTION)).normalized()
			at = Vector2(0,-ReturningSpear.LIFT)
			point(way.angle()+(sin(age*60)*0.05*maxf(0,1-host.lodged*4) if host.stuck else 0.0))
			see = 1.0 if host.share >= 1 else 0.5
		"axe":
			at = Vector2(0,-38)
			point(age*17)
		"lid":
			at = Vector2(0,-46)
			body.frame = int(age*13/TAU*DIRECTIONS)%DIRECTIONS
		"crow","raven":
			at = Vector2(0,-56)
			body.frame = int(age*17+host.get_instance_id()%8)%8
			fly(0.0)
		"phoenix":
			at = Vector2(0,-60)
			body.frame = int(age*15)%8
			fly(0.6)
		"ghost":
			at = Vector2(0,-46)
			body.frame = int(age*12)%6
			if host.life > 0:
				# Das Schattenbild steht nur da und bläht sich auf.
				body.scale = Vector2.ONE*PIXEL*(1.2+0.5*host.age/host.life)
				see = 0.7+0.3*sin(age*30)
			else:
				fly(0.7)
		"wolf":
			at = Vector2(0,-42)
			body.frame = int(age*15)%8 if host.moving else 0
			body.flip_h = way.x < -0.05
		"wheel":
			at = Vector2(0,-46)
			body.frame = int(age*30)%4
			body.flip_h = way.x < 0
		"stone":
			at = Vector2(host.height*0.35,-26-host.height)
			way = Vector2(-0.33,0.94)
		"tornado":
			at = Vector2(0,-77)
			body.frame = int(age*18)%8
		"wave":
			body.rotation = host.heading.angle()
			body.frame = int(age*16)%4
			see = clampf(1.3-age/0.6,0,1)
		"flame":
			var rise := minf(1,age/0.08)*(0.5+0.5*see)
			body.frame = int(age*20)%8
			body.scale = Vector2(1,rise)*PIXEL
			at = Vector2(0,-82*rise)
		"guard":
			at = Vector2.ZERO
			for i: int in 4:
				var a := age*2.2+TAU*i/4
				floes[i].position = Vector2(cos(a)*50,-40+sin(a)*16)
				floes[i].z_index = 0 if sin(a) >= 0 else -3
				floes[i].modulate = Color.WHITE.lerp(Color(0.75,0.8,0.95),0.5-0.5*sin(a))
				floes[i].scale = Vector2.ONE*PIXEL*0.68
		"statue":
			at = Vector2(sin(age*90)*3*maxf(0,host.age/host.life-0.5) if host.life > 0 else 0.0,-54)
		"serpent":
			at = coil(clampf(1.0-host.height/480.0 if host.life <= 0 else see,0.02,1))
			see = 1.0
		"paw":
			at = Vector2(0,-30-host.height)
			body.scale = Vector2.ONE*PIXEL*1.25
		"hand":
			var up := minf(1,age/0.1)*see
			body.frame = int(clampf((age-0.12)/0.2,0,1)*5)
			body.scale = Vector2(1,up)*PIXEL*1.35
			at = Vector2(0,-88*up)
		"hammer":
			at = Vector2(0,-72-host.height)
			body.scale = Vector2.ONE*PIXEL*1.1
		"anvil":
			at = Vector2(0,-52-host.height)
			body.scale = Vector2.ONE*PIXEL*1.25
		"snowball":
			at = Vector2(0,-18*host.size)
			body.scale = Vector2.ONE*PIXEL*0.38*host.size
			body.frame = posmod(int(age*17)*(1 if way.x >= 0 else -1),12)
		"bread":
			at = Vector2(0,-22-absf(sin(age*3))*5)
		"blade":
			if not host is ForgeProp or host.homing:
				at = Vector2(0,-42)
				point(way.angle())
			else:
				# Steckt schräg im Pflaster und wiegt sich.
				at = Vector2(-7,-43)*size
				point(1.42+0.04*sin(age*3))
		"orbit":
			way = Vector2(-host.aim.y,host.aim.x*WorldView.PROJECTION).normalized()
			at = Vector2(0,-38)
			point(way.angle())
		"lance":
			at = Vector2(0,-92*size-maxf(0,host.left/host.fall)*520)
			way = Vector2.DOWN
			see = 1.0
		"keg","rod":
			at = Vector2(0,-46 if kind == "keg" else -70)
		"mine":
			at = Vector2(0,-46)
			var lit: bool = host.age > 0.4 and fmod(host.age,0.6) < 0.3
			body.modulate = Color(1.25,1.0,1.0) if lit else Color(0.72,0.72,0.8)
			pool.modulate.a = 1.6 if lit else 0.4
		"door":
			at = swing(host)
			see *= 0.85*minf(1,age*6)
		"shield":
			at = Vector2(0,-ThrownShield.HEIGHT)
			see = 1.0 if host.share >= 1 else 0.5
	if body:
		body.position = at
	modulate.a = see
	if tail:
		tail.frame = int(age*20)%8
		if kind in TAILS:
			var form: Array = TAILS[kind]
			tail.visible = not (kind == "blade" and host is ForgeProp and not host.homing) and not (kind == "silver" and host.stuck)
			tail.rotation = way.angle()
			# Wächst beim Abwurf aus dem Körper heraus.
			tail.scale = Vector2(form[0]*0.72*minf(1,age*7),form[1]*0.85)*PIXEL*size
			tail.modulate.a = 0.85
			tail.position = at-way*form[2]*size

# Schlägt schnell auf und verblasst, bevor nur noch Splitter übrig sind.
func burst() -> void:
	var t := age/seconds
	if t >= 1:
		queue_free()
		return
	var frames := 7 if kind == "blast" else 5
	body.frame = mini(frames-1,int(pow(t,0.8)*frames))
	body.modulate.a = 0.92*clampf((1-t)*2.2,0,1)
	if pool:
		pool.modulate.a = pow(1-t,2)
		queue_redraw()

# Umkreis der Explosion, liegt flach auf dem Boden.
func _draw() -> void:
	if kind != "blast":
		return
	var t := minf(1,age/seconds)
	var out := 1-pow(1-t,3)
	draw_set_transform(Vector2.ZERO,0,Vector2(1,WorldView.PROJECTION))
	var thin := 100.0/(scale.x*100)
	draw_arc(Vector2.ZERO,100*(0.45+0.55*out),0,TAU,48,Color(INK,0.5*(1-t)),5*thin*(1-t)+0.5,true)
	draw_arc(Vector2.ZERO,100*(0.45+0.55*out),0,TAU,48,Color(tone,0.8*(1-t)),2.2*thin*(1-t)+0.3,true)

# Blitz zwischen zwei Punkten, springt alle paar Bilder um.
func stretch(host: Node2D) -> void:
	var span: Vector2 = host.reach*Vector2(1,WorldView.PROJECTION)
	var long := maxf(30,span.length())
	body.frame = (int(age*22)+host.get_instance_id())%4
	body.flip_v = int(age*22)%2 == 1
	body.position = span*0.5+Vector2(0,-36)
	body.rotation = span.angle()
	body.scale = Vector2(long/390.0,clampf(long/260.0,0.75,1.25))*PIXEL
	body.modulate.a = clampf(1.0-age/0.3,0,1)

# Die Schlange schiebt sich aus dem Boden: Gezeigt wird nur, was schon oben ist.
func coil(up: float) -> Vector2:
	var side := body.texture.get_width()/4.0
	var high := side*0.95*up
	body.region_rect = Rect2(int(age*7)%4*side,0,side,high)
	return Vector2(0,-high*0.5*PIXEL)

# Die Geistertür steht quer zu ihrer Achse, genau von der Seite wäre sie nur ein Strich.
func swing(host: ForgeProp) -> Vector2:
	scale.y = 1.0/WorldView.PROJECTION
	var turn := posmod(roundi(host.aim.orthogonal().angle()/PI*8),8)
	body.frame = 3 if turn == 4 else turn
	body.modulate = Color.WHITE.lerp(Color(1.6,1.6,1.6),host.shake/0.3)
	return Vector2(0,-64)+host.aim*sin(age*70)*14*host.shake
