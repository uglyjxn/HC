class_name EnemySprite
extends AnimatedSprite2D

# Gegnerdarstellung. Blätter, SpriteFrames und Zeiten erzeugt tools/bestiary/build.py.
# Ausholen: die Bilder bis zum Trefferbild werden über die echte Warnzeit gestreckt.
# Danach laufen die Bilder mit 20 fps. Sprung und Schattensprung verschieben nur das Bild.
const TIMING := "res://assets/foes/timing.json"
const FPS := 20.0
const MODELS := {
	"Wiedergänger": "dead",
	"Irrlicht": "wisp",
	"Grabwächter": "guard",
	"Alb": "nightmare",
	"Kirchengrimm": "dog",
	"Graf Severin von Rabenau": "count",
	"Aufhocker": "aufhocker",
	"Basilisk": "basilisk",
	"Lehmgolem": "lehmgolem",
	"Weiße Frau": "weisse_frau",
	"Rattenkönig": "rattenkoenig",
	"Nachzehrer": "nachzehrer",
	"Pestmaid": "pestmaid",
	"Ertrunkener": "ertrunkener",
	"Rotbauchunke": "unke",
	"Tatzelwurm": "tatzelwurm",
	"Nixe": "nixe",
	"Wasserross": "wasserross",
	"Kettenkrebs": "kettenkrebs",
	"Der Hakenmann": "hakenmann",
	"Der Wassermann": "wassermann",
	"Meister Veit, der Glockengießer": "glockengiesser",
}
const BY_PATTERN := {"bite": "dead", "shot": "wisp", "smash": "guard", "summon": "nightmare", "charge": "dog", "blink": "count"}
# Angriffe ohne eigenes Blatt leihen sich die Bewegung eines anderen.
const BORROWED := {"waltz": "blink", "hands": "spiral", "toll": "blasts", "fan": "cups"}
const BASIC: Array[String] = ["idle","walk","hit","death"]

static var timing: Dictionary = {}
# Vorgeladene SpriteFrames des aktuellen Raums (Modellname -> SpriteFrames). Solange sie hier
# liegen, gibt Godot die Bilder zwischen zwei Wellen nicht frei.
static var ready_frames: Dictionary[String,SpriteFrames] = {}
# Modelle, die gerade im Hintergrund laden.
static var pending: Array[String] = []
static var shader: Shader = preload("res://scripts/visuals/flash.gdshader")

var actor: Revenant
var model := ""
var clips: Dictionary = {}
var head := 100.0
var clip := "idle"
var direction := 0
var clock := 0.0
var last_state := -1
var last_beat := 0
var last_flash := 0.0
var last_position := Vector2.ZERO
var travel := 0.0
var hurt := 0.0
# Wie tief er im Wasser steckt, 0 bis 1.
var sunk := 0.0
const DIP := 30.0
# Fortschritt der Warnzeit 0..1, für die Telegraph-Anzeige.
var telegraph := 0.0

static func load_timing() -> Dictionary:
	if timing.is_empty():
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(TIMING))
		timing = data if data is Dictionary else {"models": {}}
	return timing

static func model_for(data: EnemyData) -> String:
	var base: String = MODELS.get(data.title, "")
	if base == "" and not data.patterns.is_empty():
		base = BY_PATTERN.get(data.patterns[0], "dead")
	if base == "":
		base = "dead"
	if data.elite and load_timing().models.has(base + "_elite"):
		return base + "_elite"
	return base

static func frames_path(id: String) -> String:
	return "res://assets/foes/%s.tres" % id

# Behält nur die genannten Modelle und lädt fehlende im Hintergrund.
static func prepare(models: Array[String]) -> void:
	for id: String in pending.duplicate():
		if id not in models:
			# Abholen, sonst hält der ResourceLoader die Bilder weiter fest.
			ResourceLoader.load_threaded_get(frames_path(id))
			pending.erase(id)
	for id: String in ready_frames.keys():
		if id not in models:
			ready_frames.erase(id)
	for id: String in models:
		if id not in ready_frames and id not in pending and ResourceLoader.load_threaded_request(frames_path(id)) == OK:
			pending.append(id)

static func frames_for(id: String) -> SpriteFrames:
	if id in pending:
		pending.erase(id)
		ready_frames[id] = ResourceLoader.load_threaded_get(frames_path(id)) as SpriteFrames
	if ready_frames.get(id) == null:
		ready_frames[id] = load(frames_path(id)) as SpriteFrames
	return ready_frames[id]

# Die Blätter sind feiner als die von Elias (density Bildpunkte je Einheit).
static func size_for(id: String) -> Vector2:
	var density := float(load_timing().models.get(id, {}).get("density", 1))
	return Vector2(HunterSprite.SIZE, HunterSprite.SIZE / WorldView.PROJECTION) / density

# Jeder Clip hat eine eigene Zellgröße, der Fußpunkt bleibt dadurch an derselben Stelle.
static func foot_offset(entry: Dictionary, key: String) -> Vector2:
	return Vector2(0, -float(entry.get(key, {}).get("foot", 0)))

func _ready() -> void:
	actor = get_parent() as Revenant
	model = model_for(actor.data)
	var entry: Dictionary = load_timing().models.get(model, {})
	clips = entry.get("clips", {})
	head = float(entry.get("head", 100))
	sprite_frames = frames_for(model)
	scale = size_for(model)
	offset = foot_offset(clips, "idle")
	material = ShaderMaterial.new()
	material.shader = shader
	(actor.get_node("Health") as HealthComponent).died.connect(leave_corpse)
	last_position = actor.global_position
	animation = &"idle_S"

func head_height() -> float:
	return head * HunterSprite.SIZE

func attack_clip() -> String:
	if clips.has(actor.pattern.kind):
		return actor.pattern.kind
	var kind: String = BORROWED.get(actor.pattern.kind,actor.pattern.kind)
	if clips.has(kind):
		return kind
	for key: String in clips:
		if not key in BASIC:
			return key
	return "idle"

func pose(key: String, index: int) -> void:
	var facing := actor.facing
	if facing.length_squared() > 0.001:
		direction = posmod(roundi(atan2(facing.x,facing.y)*8/TAU),8)
	var next := StringName(key+"_"+HunterSprite.DIRECTIONS[direction])
	if animation != next:
		clip = key
		animation = next
		offset = foot_offset(clips, key)
	var count: int = clips[key].frames if clips.has(key) else sprite_frames.get_frame_count(animation)
	frame = clampi(index, 0, count - 1)

func _process(delta: float) -> void:
	if actor == null or sprite_frames == null:
		return
	var moved := actor.global_position - last_position
	last_position = actor.global_position
	travel = lerpf(travel, moved.length() / maxf(delta, 0.0001), 0.3)
	var state := actor.state
	if state != last_state or actor.pattern.beat != last_beat:
		last_state = state
		last_beat = actor.pattern.beat
		clock = 0.0
	clock += delta * (actor.build.executor.pace(actor) if actor.build else 1.0)
	if actor.flash > last_flash + 0.001 and state != Revenant.State.TELEGRAPH and state != Revenant.State.ATTACK:
		hurt = 0.3
	last_flash = actor.flash
	hurt = maxf(0, hurt - delta)
	position = Vector2.ZERO
	var alpha := 1.0
	telegraph = 0.0
	match state:
		Revenant.State.TELEGRAPH, Revenant.State.ATTACK:
			var key := attack_clip()
			var info: Dictionary = clips.get(key, {"frames": 1, "strike": 0})
			var strike: int = info.strike
			# u ist wie in studio.js die Zeit relativ zum Auslösen (negativ während des Ausholens).
			var u := clock
			if state == Revenant.State.TELEGRAPH:
				var total := maxf(0.01, actor.data.warning)
				telegraph = clampf(1.0 - actor.timer / total, 0.0, 1.0)
				u = -maxf(0.0, actor.timer)
				pose(key, mini(strike - 1, floori(strike * telegraph)))
				var points := actor.pattern.points
				if not points.is_empty():
					var goal := points[0] - actor.position
					if key == "leap":
						position = goal * clampf(1.0 + u / 0.4, 0.0, 1.0)
					elif key == "blink" and u > -0.09:
						position = goal
			else:
				pose(key, strike + floori(clock * FPS))
			if key == "blink":
				alpha = minf(1.0, absf(u + 0.09) * 10.0)
		Revenant.State.STUNNED:
			pose("hit", floori(clock * FPS))
		_:
			if hurt > 0:
				pose("hit", floori((0.3 - hurt) * FPS))
			elif travel > 12:
				pose("walk", floori(clock * FPS) % int(clips.walk.frames))
			else:
				pose("idle", floori(clock * FPS) % int(clips.idle.frames))
	(material as ShaderMaterial).set_shader_parameter("flash", 1.0 if actor.flash > 0 else 0.0)
	sunk = move_toward(sunk,float(actor.submerged and state != Revenant.State.ATTACK and position == Vector2.ZERO),delta*5)
	(material as ShaderMaterial).set_shader_parameter("waterline",sunk*DIP/scale.y)
	(material as ShaderMaterial).set_shader_parameter("dry",1.0-sunk)
	position.y += sunk*DIP
	modulate = Color(1,0.93,0.72,alpha) if actor.stranded > 0 else Color(1,1,1,alpha)

# Der Gegner verschwindet sofort aus der Logik. Die Todesanimation läuft als eigenes Bild weiter.
func leave_corpse() -> void:
	var parent := actor.get_parent()
	if parent == null or not clips.has("death"):
		return
	var corpse := AnimatedSprite2D.new()
	corpse.sprite_frames = sprite_frames
	corpse.animation = StringName("death_"+HunterSprite.DIRECTIONS[direction])
	corpse.scale = scale
	corpse.offset = foot_offset(clips, "death")
	corpse.flip_h = flip_h
	corpse.position = actor.position + position
	corpse.speed_scale = 1.0
	parent.add_child.call_deferred(corpse)
	corpse.ready.connect(func() -> void:
		corpse.play(corpse.animation)
		var fade := corpse.create_tween()
		fade.tween_interval(0.5)
		fade.tween_property(corpse, "modulate:a", 0.0, 0.2)
		fade.tween_callback(corpse.queue_free))
