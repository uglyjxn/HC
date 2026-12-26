class_name TitleView
extends Node2D

# Titelbild in Ebenen: der Dom, Grabsteine und Laternen davor, Elias von hinten. Bilder aus tools/title/build.py (doppelte Auflösung).
# Die Ebenen folgen leicht der Maus. Das Rosenfenster ist eine Uhr mit dreizehn Stunden und steht kurz vor der letzten.

const ART := "res://assets/title/"
const DIAL := Vector2(826.9, 152.0)
# Ein Schritt nach rechts und nach oben auf dem Zifferblatt, das leicht schräg zur Kamera steht.
const ACROSS := Vector2(44.1, 0.4)
const UPWARD := Vector2(-2.0, -40.7)
const GATE := Vector2(834, 560)
const HOURS := 13
const TICKS := 65
const START_TICK := 41
# Rand der Bilder außerhalb des Fensters, so weit dürfen die Ebenen wandern.
const MARGIN := 40.0
const HERO := Vector2(851, 756)
# Fußpunkt und Größe einer Zelle in elias.webp.
const HERO_FOOT := Vector2(173.5, 656)
const HERO_CELL := Vector2(460, 676)
const BRASS := Color("ffd873")
const INK := Color("05050c")

# Ebene -> Weg in Pixeln bei voller Mausauslenkung.
var layers: Dictionary[Node2D, float] = {}
var hour := Node2D.new()
var minute := Node2D.new()
# Lichtschein -> Grundgröße. Laternen flackern, Tor und Uhr atmen.
var lamps: Dictionary[Sprite2D, float] = {}
var calm: Dictionary[Sprite2D, float] = {}
var tick := START_TICK
var clock := 0.0
var time := 0.0
var striking := false
var drift := Vector2.ZERO

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var dome := layer(4)
	sprite(dome, "dom.webp", Vector2(-MARGIN, -MARGIN))
	calm[shine(dome, GATE, Color(0.85, 0.45, 1, 0.34))] = 2.2
	calm[shine(dome, DIAL, Color(1, 0.72, 0.5, 0.2))] = 2.0
	build_clock(dome)
	flurry(layer(6), 90, 0.5, 26)
	mist(layer(8), 560, 0.35)
	var yard := layer(12)
	sprite(yard, "front.webp", Vector2(-MARGIN, -MARGIN))
	for spot: Vector2 in [Vector2(652, 486), Vector2(1293, 484)]:
		lamps[shine(yard, spot, Color(1, 0.72, 0.34, 0.5))] = 0.9
	flurry(layer(14), 60, 0.9, 48)
	build_hero(layer(20))
	flurry(layer(28), 26, 1.5, 90)
	pose()

func layer(depth: float) -> Node2D:
	var node := Node2D.new()
	add_child(node)
	layers[node] = depth
	return node

func sprite(parent: Node2D, file: String, at: Vector2) -> void:
	var node := Sprite2D.new()
	node.texture = load(ART + file)
	node.centered = false
	node.scale = Vector2(0.5, 0.5)
	node.position = at
	parent.add_child(node)

func build_hero(parent: Node2D) -> void:
	var frames := SpriteFrames.new()
	frames.set_animation_speed(&"default", 9)
	var sheet: Texture2D = load(ART + "elias.webp")
	for i: int in 12:
		var cell := AtlasTexture.new()
		cell.atlas = sheet
		cell.region = Rect2(Vector2(i % 4, i / 4) * HERO_CELL, HERO_CELL)
		cell.filter_clip = true
		frames.add_frame(&"default", cell)
	var elias := AnimatedSprite2D.new()
	elias.sprite_frames = frames
	elias.centered = false
	elias.offset = -HERO_FOOT
	elias.scale = Vector2(0.5, 0.5)
	elias.position = HERO
	elias.play()
	parent.add_child(elias)

# Zeiger in Einheiten des Zifferblatts (Halbmesser 2,6), nach oben gerichtet.
func build_clock(parent: Node2D) -> void:
	var face := Node2D.new()
	face.transform = Transform2D(ACROSS, -UPWARD, DIAL)
	parent.add_child(face)
	for entry: Array in [[hour, 1.4, 0.1], [minute, 2.15, 0.075]]:
		var reach: float = entry[1]
		var w: float = entry[2]
		# Schmaler Schaft, darauf eine lange Raute wie eine Klinge.
		var shape := PackedVector2Array([Vector2(-w * 1.5, 0.5), Vector2(w * 1.5, 0.5), Vector2(w * 0.6, 0.2), Vector2(w * 0.6, -reach * 0.5), Vector2(w * 1.9, -reach * 0.68), Vector2(0, -reach), Vector2(-w * 1.9, -reach * 0.68), Vector2(-w * 0.6, -reach * 0.5), Vector2(-w * 0.6, 0.2)])
		var needle: Node2D = entry[0]
		needle.draw.connect(func() -> void:
			needle.draw_colored_polygon(Geometry2D.offset_polygon(shape, 0.06)[0], INK)
			needle.draw_colored_polygon(shape, BRASS)
			needle.draw_circle(Vector2.ZERO, 0.2, INK)
			needle.draw_circle(Vector2.ZERO, 0.13, BRASS))
		face.add_child(needle)

func shine(parent: Node2D, at: Vector2, tint: Color) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = radial(tint)
	var mix := CanvasItemMaterial.new()
	mix.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	node.material = mix
	node.position = at
	parent.add_child(node)
	return node

func radial(tint: Color, extent := 256) -> GradientTexture2D:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0, 0.35, 1])
	ramp.colors = PackedColorArray([tint, Color(tint, tint.a * 0.4), Color(tint, 0)])
	var texture := GradientTexture2D.new()
	texture.gradient = ramp
	texture.width = extent
	texture.height = extent
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1, 0.5)
	return texture

func flurry(parent: Node2D, amount: int, size: float, speed: float) -> void:
	var snow := CPUParticles2D.new()
	snow.texture = radial(Color(0.92, 0.96, 1, 0.95), 8)
	snow.amount = amount
	snow.lifetime = 900.0 / speed
	snow.preprocess = snow.lifetime
	snow.position = Vector2(640, -30)
	snow.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	snow.emission_rect_extents = Vector2(820, 10)
	snow.direction = Vector2(-0.3, 1)
	snow.spread = 9
	snow.gravity = Vector2.ZERO
	snow.initial_velocity_min = speed * 0.8
	snow.initial_velocity_max = speed * 1.3
	snow.scale_amount_min = size * 0.5
	snow.scale_amount_max = size
	parent.add_child(snow)

func mist(parent: Node2D, y: float, strength: float) -> void:
	var veil := ColorRect.new()
	veil.position = Vector2(-MARGIN, y)
	veil.size = Vector2(1280 + MARGIN * 2, 200)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look := ShaderMaterial.new()
	look.shader = preload("res://scripts/title/mist.gdshader")
	look.set_shader_parameter("strength", strength)
	veil.material = look
	parent.add_child(veil)

func _process(dt: float) -> void:
	time += dt
	var goal := Vector2(sin(time * 0.13), sin(time * 0.17) * 0.3) * 0.35
	if DisplayServer.get_name() != "headless":
		var mouse := get_viewport().get_mouse_position() / get_viewport_rect().size
		goal += (mouse.clamp(Vector2.ZERO, Vector2.ONE) - Vector2(0.5, 0.5)) * 1.3
	drift = drift.lerp(goal, 1.0 - exp(-2.5 * dt))
	for node: Node2D in layers:
		node.position = -drift * layers[node] * Vector2(1, 0.4)
	for node: Sprite2D in lamps:
		node.scale = Vector2.ONE * lamps[node] * (1.0 + 0.07 * sin(time * 7.1 + node.position.x) + 0.05 * sin(time * 17.3))
	for node: Sprite2D in calm:
		node.scale = Vector2.ONE * calm[node] * (1.0 + 0.06 * sin(time * 0.9 + node.position.y))
	if striking:
		return
	clock += dt
	if clock >= 1.0:
		clock -= 1.0
		tick += 1
		# Kurz vor der dreizehnten Stunde springt die Uhr zurück: die Nacht beginnt von vorn.
		if tick >= TICKS:
			tick = START_TICK
	pose()

# Minutenzeiger springt je Sekunde einen Strich weiter und federt nach.
func pose() -> void:
	var bounce := 1.0 - exp(-14.0 * clock) * cos(clock * 42.0)
	var from := TICKS - 1 if tick == START_TICK and time > 2.0 else tick - 1
	minute.rotation = lerpf(from, tick, bounce) * TAU / TICKS
	hour.rotation = (HOURS - 1 + float(tick) / TICKS) * TAU / HOURS

# Beide Zeiger laufen auf die Dreizehn.
func strike(seconds: float) -> void:
	striking = true
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(minute, "rotation", TAU, seconds)
	tween.tween_property(hour, "rotation", TAU, seconds)
