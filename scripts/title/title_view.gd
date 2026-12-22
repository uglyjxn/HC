class_name TitleView
extends Node2D

# Titelbild in Ebenen: Himmel, Stadt, Uhrturm, Brüstung. Bilder aus tools/title/build.py (doppelte Auflösung).
# Die Ebenen folgen leicht der Maus. Die Uhr hat dreizehn Stunden und steht kurz vor der letzten.

const ART := "res://assets/title/"
const DIAL := Vector2(900, 325)
const HOURS := 13
const TICKS := 65
const START_TICK := 41
# Rand der Bilder außerhalb des Fensters, so weit dürfen die Ebenen wandern.
const MARGIN := 40.0

# Ebene -> Weg in Pixeln bei voller Mausauslenkung.
var layers: Dictionary[Node2D, float] = {}
var hour := Sprite2D.new()
var minute := Sprite2D.new()
var glow := Sprite2D.new()
var tick := START_TICK
var clock := 0.0
var time := 0.0
var striking := false
var drift := Vector2.ZERO

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	sprite(layer(2), "sky.webp", Vector2(-MARGIN, -MARGIN))
	flurry(layer(3), 90, 0.5, 26)
	sprite(layer(5), "city_far.png", Vector2(-MARGIN, 300))
	mist(layer(6), 470, 0.55)
	var dome := layer(8)
	sprite(dome, "nave.png", DIAL + Vector2(15, 5))
	sprite(dome, "city_mid.png", Vector2(-MARGIN, 372))
	mist(dome, 540, 0.42)
	sprite(dome, "tower.png", DIAL - Vector2(185, 360))
	build_clock(dome)
	sprite(layer(12), "city_near.png", Vector2(-MARGIN, 430))
	flurry(layer(14), 70, 0.8, 48)
	var front := layer(18)
	sprite(front, "ledge.png", Vector2(470, 596))
	sprite(front, "gargoyle.png", Vector2(497, 361))
	var elias := AnimatedSprite2D.new()
	elias.sprite_frames = load("res://assets/elias/elias.tres")
	elias.position = Vector2(902, 583)
	elias.play(&"idle_N")
	front.add_child(elias)
	flurry(layer(26), 34, 1.5, 90)
	pose()

func layer(depth: float) -> Node2D:
	var node := Node2D.new()
	add_child(node)
	layers[node] = depth
	return node

func sprite(parent: Node2D, file: String, at: Vector2) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = load(ART + file)
	node.centered = false
	node.scale = Vector2(0.5, 0.5)
	node.position = at
	parent.add_child(node)
	return node

func build_clock(parent: Node2D) -> void:
	for entry: Array in [[hour, "hand_hour.png", 80.0], [minute, "hand_minute.png", 108.0]]:
		var needle: Sprite2D = entry[0]
		needle.texture = load(ART + entry[1])
		needle.centered = false
		# Drehpunkt ist die Achse im Bild.
		needle.offset = -Vector2(needle.texture.get_width() * 0.5, entry[2] * 2.0)
		needle.scale = Vector2(0.5, 0.5)
		needle.position = DIAL
		parent.add_child(needle)
	glow.texture = radial(Color(1, 0.88, 0.62, 0.2))
	glow.material = additive()
	glow.position = DIAL
	parent.add_child(glow)

func additive() -> CanvasItemMaterial:
	var mix := CanvasItemMaterial.new()
	mix.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return mix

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
	glow.scale = Vector2.ONE * (2.75 + sin(time * 0.9) * 0.08)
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
