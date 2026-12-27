class_name FxSkin
extends Node2D

# Bild eines Geschosses, eines Augment-Körpers, eines Blitzes oder einer Explosion in einem der drei Effekt-Stile.
# Hängt am bisherigen Körper und ersetzt nur dessen Zeichnung. Die Bilder kommen aus tools/effects/render.py.
const STYLES: Array[String] = ["tusche","glut","geist"]
# Leer = bisherige Zeichnung. Zum Ausprobieren: Kommandozeile -- fx=tusche|glut|geist
static var style := chosen()

const DIRECTIONS := 16
# Zwei Bildpunkte je Weltpunkt.
const PIXEL := 0.5
# Kopf des Schweifs im Bild.
const TAIL_HEAD := Vector2(390,100)
const TAIL_SIZE := Vector2i(460,200)
const BLAST_SIZE := Vector2i(520,460)
const BOLT_SIZE := Vector2i(820,220)
# Schweif je Art: Länge, Breite, Abstand hinter der Mitte.
const TAILS: Dictionary[String,Array] = {
	"spear":[1.0,0.75,10.0],"icicle":[0.8,0.8,22.0],"glass":[0.65,0.6,14.0],"eshot":[0.75,0.95,-4.0],"fireball":[1.0,1.5,-6.0],
	"shot":[0.85,0.9,0.0],"axe":[0.8,1.1,0.0],"crow":[0.6,0.7,14.0],"blade":[0.95,0.8,20.0],"orbit":[0.7,0.8,20.0],"lance":[1.2,0.9,-20.0]
}
# Feste Farben, wo kein Gott dahintersteht.
const TINTS: Dictionary[String,Color] = {
	"eshot":Color("ff3048"),"blade":Color("53efd8"),"orbit":Color("53efd8"),"lance":Color("ffc452"),"keg":Color("ff8a34"),
	"mine":Color("ff5030"),"rod":Color("ffdb68"),"fireball":Color("ff8244")
}
const GLASS: Array[Color] = [Color("ff5a4d"),Color("ffc452"),Color("5fd0ff"),Color("a47bff")]

static var materials: Dictionary[String,ShaderMaterial] = {}
static var sheets: Dictionary[String,Texture2D] = {}

var kind := ""
var tone := Color.WHITE
var body: Sprite2D
var tail: Sprite2D
var pool: CourtGlow
var sparks: CPUParticles2D
var last := Vector2.INF
var way := Vector2.RIGHT
var age := 0.0

static func chosen() -> String:
	for word: String in OS.get_cmdline_user_args():
		if word.begins_with("fx="):
			return word.trim_prefix("fx=") if word.trim_prefix("fx=") in STYLES else ""
	return ""

static func sheet(name: String) -> Texture2D:
	var key := style+"/"+name
	if key not in sheets:
		sheets[key] = load("res://assets/effects/%s.png" % key)
	return sheets[key]

# Ein Material je Stil und Farbe, das bestehen bleibt: Sonst übersetzt Godot den Shader bei jedem Wurf neu.
static func paint(color: Color) -> ShaderMaterial:
	var key := style+color.to_html()
	if key not in materials:
		var made := ShaderMaterial.new()
		made.shader = load("res://scripts/effects/fx_tone_add.gdshader") if style == "geist" else load("res://scripts/effects/fx_tone.gdshader")
		var deep := Color.from_hsv(fposmod(color.h-0.045,1.0) if color.h < 0.2 else color.h+0.05,minf(1,color.s*1.35+0.05),color.v*0.72)
		if color.s < 0.08:
			deep = Color("7f8fb8")
		made.set_shader_parameter("deep",deep)
		made.set_shader_parameter("mid",Color.from_hsv(color.h,minf(1,color.s*1.1),1.0) if color.s >= 0.08 else Color("d8e4ff"))
		made.set_shader_parameter("pale",color.lerp(Color("fffbe8"),0.82))
		materials[key] = made
	return materials[key]

# Hängt das Bild an einen Körper. Gibt null zurück, wenn es für diese Art keins gibt.
static func dress(owner_node: Node2D, what: String, color := Color.WHITE) -> FxSkin:
	if style == "" or what not in ["spear","icicle","glass","eshot","fireball","shot","axe","snake","crow","blade","orbit","lance","keg","mine","rod","arc"]:
		return null
	var skin := FxSkin.new()
	skin.kind = what
	skin.tone = TINTS.get(what,color)
	if what == "glass":
		skin.tone = GLASS[owner_node.get_instance_id()%4]
	owner_node.add_child(skin)
	return skin

# Explosion am Boden, radius in Weltpunkten.
static func blast(parent: Node, at: Vector2, radius: float, color: Color, seconds := 0.42) -> void:
	var skin := FxSkin.new()
	skin.kind = "blast"
	skin.tone = color
	skin.position = at
	skin.z_index = 3
	skin.scale = Vector2(1,1.0/WorldView.PROJECTION)*radius/100.0
	skin.set_meta("seconds",seconds)
	parent.add_child(skin)

func flat_sprite(name: String, h: int, v: int) -> Sprite2D:
	var made := Sprite2D.new()
	made.texture = sheet(name)
	made.hframes = h
	made.vframes = v
	made.scale = Vector2.ONE*PIXEL
	made.material = PowerBody.unlit_material()
	add_child(made)
	return made

func _ready() -> void:
	if kind == "blast":
		body = flat_sprite("blast",4,3)
		body.material = paint(tone)
		body.offset = Vector2(0,-40)
		glow(130,0.55)
		return
	if kind == "arc":
		body = flat_sprite("bolt",1,4)
		body.material = paint(tone)
		scale.y = 1.0/WorldView.PROJECTION
		return
	if kind in TAILS:
		tail = Sprite2D.new()
		tail.texture = sheet("tail")
		tail.hframes = 2
		tail.vframes = 4
		tail.centered = false
		tail.offset = -TAIL_HEAD
		tail.material = paint(tone)
		add_child(tail)
	match kind:
		"snake": body = flat_sprite("snake",4,16)
		"crow": body = flat_sprite("crow",4,2)
		"lance","keg","mine","rod": body = flat_sprite(kind,1,1)
		"orbit": body = flat_sprite("blade",4,4)
		_: body = flat_sprite(kind,4,4)
	if kind == "glass":
		body.scale *= 0.85
	if kind == "snake" and style != "geist":
		# Das dunkle Grün ginge auf dunklem Pflaster unter.
		body.modulate = Color(1.4,1.35,1.3)
	if kind in ["shot","glass"]:
		body.modulate = tone.lerp(Color.WHITE,0.12)
	if kind in ["keg","rod"]:
		# Brennende Lunte und Funken an der Stange
		tail = Sprite2D.new()
		tail.texture = sheet("tail")
		tail.hframes = 2
		tail.vframes = 4
		tail.centered = false
		tail.offset = -TAIL_HEAD
		tail.rotation = PI/2
		tail.position = Vector2(17,-93) if kind == "keg" else Vector2(2,-128)
		tail.scale = Vector2(0.13,0.16)
		tail.material = paint(tone)
		add_child(tail)
	glow(120 if kind not in ["keg","mine","rod"] else 85,1.0)
	if style != "tusche" and kind in TAILS:
		scatter()

# Farbiger Schein auf dem Boden.
func glow(radius: float, strength: float) -> void:
	pool = CourtGlow.new()
	pool.radius = radius
	pool.tint = Color(tone,{"tusche":0.26,"glut":0.42,"geist":0.55}[style]*strength)
	pool.z_index = -1
	add_child(pool)
	# Der Körper steht schon aufrecht, der Schein liegt flach.
	pool.scale.y *= WorldView.PROJECTION

func scatter() -> void:
	sparks = CPUParticles2D.new()
	sparks.amount = 9 if style == "glut" else 14
	sparks.lifetime = 0.45
	sparks.local_coords = false
	sparks.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	sparks.emission_sphere_radius = 14
	sparks.spread = 180
	sparks.gravity = Vector2(0,60 if style == "glut" else -50)
	sparks.initial_velocity_min = 10
	sparks.initial_velocity_max = 46
	sparks.scale_amount_min = 2.5 if style == "glut" else 3.5
	sparks.scale_amount_max = 5.0 if style == "glut" else 7.0
	var shrink := Curve.new()
	shrink.add_point(Vector2(0,1))
	shrink.add_point(Vector2(1,0))
	sparks.scale_amount_curve = shrink
	sparks.color = tone.lerp(Color.WHITE,0.35)
	sparks.material = CourtGlow.shared_material() if style == "geist" else PowerBody.unlit_material()
	add_child(sparks)

# Setzt das passende Richtungsbild und dreht nur den kleinen Rest.
func point(angle: float, first := 0) -> void:
	var step := TAU/DIRECTIONS
	var index := posmod(roundi(angle/step),DIRECTIONS)
	body.frame = first+index
	body.rotation = angle_difference(index*step,angle)

func _process(dt: float) -> void:
	age += dt
	var host := get_parent() as Node2D
	if kind == "blast":
		var t := age/float(get_meta("seconds"))
		if t >= 1:
			queue_free()
			return
		# Schlägt schnell auf und zerfällt langsam.
		body.frame = mini(10,int(pow(t,0.8)*11))
		body.modulate.a = clampf((1-t)*4,0,1)
		pool.modulate.a = pool.tint.a*pow(1-t,2)
		return
	if kind == "arc":
		stretch(host)
		return
	# Flugrichtung aus der Bewegung, für alles, was keine eigene hat.
	var here := host.position*Vector2(1,WorldView.PROJECTION)
	if last.is_finite() and here.distance_to(last) > 0.5:
		way = (here-last).normalized()
	last = here
	var at := Vector2.ZERO
	var see := 1.0
	match kind:
		"spear","icicle","glass","fireball","shot","snake":
			way = host.seen()
			at = Vector2(0,-36-host.height)
			see = host.fade()
			if kind == "snake":
				point(way.angle(),int(age*14)%4*DIRECTIONS)
			else:
				point(way.angle())
			if host.falling:
				body.scale = Vector2.ONE*PIXEL*1.35
				# Die Spitze steckt im Boden, nicht die Mitte.
				at.y -= 34 if kind == "icicle" else 60
		"eshot":
			way = (host.direction*Vector2(1,WorldView.PROJECTION)).normalized()
			at = Vector2(0,-30)
			point(way.angle())
			body.scale = Vector2.ONE*PIXEL*(0.74+0.04*sin(age*24))
		"axe":
			at = Vector2(0,-38)
			point(age*17)
		"crow":
			at = Vector2(0,-56)
			body.frame = int(age*17+host.get_instance_id()%8)%8
			body.flip_h = way.x < -0.05
		"blade":
			see = clampf(host.left*2.5,0,1)
			if host.homing:
				at = Vector2(0,-42)
				point(way.angle())
			else:
				# Steckt schräg im Pflaster und wiegt sich.
				at = Vector2(-7,-43)
				point(1.42+0.04*sin(age*3))
		"orbit":
			see = clampf(host.left*2.5,0,1)
			way = Vector2(-host.aim.y,host.aim.x*WorldView.PROJECTION).normalized()
			at = Vector2(0,-38)
			point(way.angle())
		"lance":
			at = Vector2(0,-92-maxf(0,host.left/host.fall)*520)
			way = Vector2.DOWN
		"keg","mine","rod":
			at = Vector2(0,-46) if kind != "rod" else Vector2(0,-70)
			see = clampf(host.left*2.5,0,1)
			if kind == "mine":
				var lit: bool = host.age > 0.4 and fmod(host.age,0.6) < 0.3
				body.modulate = Color(1.25,1.0,1.0) if lit else Color(0.72,0.72,0.8)
				pool.modulate.a = pool.tint.a*(1.6 if lit else 0.4)
	body.position = at
	modulate.a = see
	if tail:
		tail.frame = int(age*20)%8
		if kind in TAILS:
			var form: Array = TAILS[kind]
			var long := 1.35 if style == "geist" else 1.0
			tail.visible = kind != "blade" or host.homing
			tail.rotation = way.angle()
			# Wächst beim Abwurf aus dem Körper heraus.
			tail.scale = Vector2(form[0]*long*minf(1,age*7),form[1])*PIXEL
			tail.position = at-way*form[2]
	if sparks:
		sparks.position = at-way*34
		sparks.emitting = kind != "blade" or host.homing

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
