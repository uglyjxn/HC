class_name EnemySprite
extends AnimatedSprite2D

# Gegnerdarstellung. Blätter, SpriteFrames und Zeiten erzeugt tools/bestiary/build.py.
# Ausholen: die Bilder bis zum Trefferbild werden über die echte Warnzeit gestreckt.
# Danach laufen die Bilder mit 20 fps, bei den Bossen mit 30 (fps in timing.json). Sprung und Schattensprung verschieben nur das Bild.
const TIMING := "res://assets/foes/timing.json"
const MODELS := {
	"Wiedergänger": "dead",
	"Irrlicht": "wisp",
	"Der andere Elias": "doppel",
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
	"Übungsskelett": "dummy",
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
var fps := 20.0
var clip := "idle"
var direction := 0
var clock := 0.0
var last_state := -1
var last_beat := 0
var last_flash := 0.0
var last_position := Vector2.ZERO
var travel := 0.0
var fade: Crossfade
# Drehen über Zwischenrichtungen: so lange dauert eine Achteldrehung.
const TURN := 0.045
var turning := 0.0
# Schrittzähler, läuft mit dem echten Tempo.
var strides := 0.0
var hurt := 0.0
# Wie tief er im Wasser steckt, 0 bis 1.
var sunk := 0.0
const DIP := 30.0
# Fortschritt der Warnzeit 0..1, für die Telegraph-Anzeige.
var telegraph := 0.0
# Nachfedern nach einem Treffer: Richtung im Bild, Stärke, Spielzeit und Echtzeit seither.
var jolt := Vector2.ZERO
var bend := 0.0
var since := 9.0
var held := 9.0
var hot := Color.WHITE
# Zeit seit dem Erscheinen. So lange steigt er aus dem Boden, nur im Bild.
var age := 0.0
const RISE := 0.45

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

# Eliten mit Namen stehen etwas größer im Raum.
func full_size() -> Vector2:
	return size_for(model)*actor.data.bulk

func _ready() -> void:
	actor = get_parent() as Revenant
	model = model_for(actor.data)
	var entry: Dictionary = load_timing().models.get(model, {})
	clips = entry.get("clips", {})
	head = float(entry.get("head", 100))
	fps = float(entry.get("fps", 20))
	sprite_frames = frames_for(model)
	scale = full_size()
	offset = foot_offset(clips, "idle")
	fade = Crossfade.on(self)
	if actor.facing.length_squared() > 0.001:
		direction = side()
	material = ShaderMaterial.new()
	material.shader = shader
	(actor.get_node("Health") as HealthComponent).died.connect(leave_corpse)
	last_position = actor.global_position
	animation = &"idle_S"
	actor.struck.connect(on_struck)

func head_height() -> float:
	return head * HunterSprite.SIZE * actor.data.bulk

func clip_time(key: String) -> float:
	return float(clips.get(key, {}).get("frames", 1)) / fps

func hurt_time() -> float:
	return clip_time("hit")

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

func on_struck(impulse: Vector2, grade: int) -> void:
	jolt = HitFeel.screen(impulse)
	# Große Bosse biegen sich weniger, sonst wirken sie wie aus Gummi.
	bend = HitFeel.BEND[grade]*(1.0 if actor.data.second.is_empty() else 0.4)
	since = 0.0
	held = 0.0
	hot = Color("ffc44c") if actor.health.armor > 0 else actor.data.tint.lightened(0.45)
	# Auch in einer laufenden Betäubung beginnt die Trefferbewegung neu.
	if actor.state == Revenant.State.STUNNED:
		clock = 0.0

# Biegt, staucht und schüttelt das Bild nach einem Treffer. Der Fußpunkt bleibt stehen.
func recoil(delta: float) -> void:
	since += 0.0 if actor.hold > 0 else minf(delta,1.0/60.0)
	held += HitFeel.real
	scale = full_size()
	skew = 0.0
	if since > 0.6:
		return
	var k := HitFeel.spring(since)*bend
	skew = clampf(jolt.x*0.3*k,-0.32,0.32)
	scale *= Vector2(1.0+0.13*k,1.0-0.13*k)
	position += Vector2(jolt.x,jolt.y/WorldView.PROJECTION)*13.0*k
	if Engine.time_scale < 0.1 or actor.hold > 0:
		position.x += HitFeel.tremble(held)*4.0*bend

func side() -> int:
	return posmod(roundi(atan2(actor.facing.x,actor.facing.y)*8/TAU),8)

# Dreht auf dem kürzeren Weg über die Zwischenrichtungen. Im Schlag selbst stimmt die Richtung sofort.
func turn(delta: float) -> void:
	if actor.facing.length_squared() <= 0.001:
		return
	if actor.state == Revenant.State.ATTACK:
		direction = side()
	var gap := posmod(side()-direction+4,8)-4
	if gap == 0:
		turning = 0.0
		return
	turning += delta
	while turning >= TURN and gap != 0:
		turning -= TURN
		direction = posmod(direction+signi(gap),8)
		gap -= signi(gap)

func pose(key: String, index: int) -> void:
	var next := StringName(key+"_"+HunterSprite.DIRECTIONS[direction])
	if animation != next:
		if key == "hit":
			fade.cut()
		elif key != clip:
			fade.catch_frame()
		clip = key
		animation = next
		offset = foot_offset(clips, key)
	var count: int = clips[key].frames if clips.has(key) else sprite_frames.get_frame_count(animation)
	frame = clampi(index, 0, count - 1)

func _physics_process(delta: float) -> void:
	if actor == null:
		return
	var moved := actor.global_position - last_position
	last_position = actor.global_position
	if actor.hold > 0 or moved.length() > Fighter.JUMP:
		return
	travel = lerpf(travel, moved.length() / maxf(delta, 0.0001), 0.3)

func _process(real: float) -> void:
	if actor == null or sprite_frames == null:
		return
	# In der Trefferpause steht das Bild, außer bei Warnung und Schlag: die laufen in der Logik weiter.
	var delta := real
	if actor.hold > 0 and actor.state != Revenant.State.TELEGRAPH and actor.state != Revenant.State.ATTACK:
		delta = 0.0
	turn(delta)
	strides += delta*clampf(travel/maxf(1.0,actor.data.speed),0.4,1.6)
	var state := actor.state
	if state != last_state or actor.pattern.beat != last_beat:
		last_state = state
		last_beat = actor.pattern.beat
		clock = 0.0
	clock += delta * (actor.build.executor.pace(actor) if actor.build else 1.0)
	if actor.flash > last_flash + 0.001 and state != Revenant.State.TELEGRAPH and state != Revenant.State.ATTACK:
		hurt = hurt_time()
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
				pose(key, strike + floori(clock * fps))
			if key == "blink":
				alpha = minf(1.0, absf(u + 0.09) * 10.0)
		Revenant.State.STUNNED:
			pose("hit", floori(clock * fps))
		_:
			if hurt > 0:
				pose("hit", floori((hurt_time() - hurt) * fps))
			elif travel > 12:
				pose("walk", floori(strides * fps) % int(clips.walk.frames))
			else:
				pose("idle", floori(clock * fps) % int(clips.idle.frames))
	sunk = move_toward(sunk,float(actor.submerged and state != Revenant.State.ATTACK and position == Vector2.ZERO),delta*5)
	(material as ShaderMaterial).set_shader_parameter("waterline",sunk*DIP/full_size().y)
	(material as ShaderMaterial).set_shader_parameter("dry",1.0-sunk)
	position.y += sunk*DIP
	modulate = Color(1,0.93,0.72,alpha) if actor.stranded > 0 else Color(1,1,1,alpha)
	recoil(delta)
	rise(delta)
	(material as ShaderMaterial).set_shader_parameter("plate",1.0 if actor.health.armor > 0 and actor.data.second.is_empty() else 0.0)
	# Erst weiß, dann in der Farbe des Gegners (Rüstung: Gold) ausglühen.
	(material as ShaderMaterial).set_shader_parameter("flash_color", Color.WHITE if held < 0.05 else hot)
	(material as ShaderMaterial).set_shader_parameter("flash", clampf(actor.flash/0.06,0.0,1.0) if held < 0.05 else clampf(actor.flash/0.09,0.0,1.0)*0.75)

# Schnell heraus, mit einem kleinen Satz über den Boden. Bosse haben eigene Auftritte.
func rise(delta: float) -> void:
	if age >= RISE or not actor.data.second.is_empty():
		return
	age += delta
	var t := clampf(age/RISE,0,1)
	var depth := head_height()/WorldView.PROJECTION*pow(1.0-t,2)
	position.y += depth-sin(PI*t)*9.0
	(material as ShaderMaterial).set_shader_parameter("buried",depth/full_size().y if t < 1 else 0.0)

# Der Gegner verschwindet sofort aus der Logik. Die Todesanimation läuft als eigenes Bild weiter.
func leave_corpse() -> void:
	var parent := actor.get_parent()
	var actor_fell := actor.fell
	var lasting := maxf(0.0, clip_time("death") - 0.1)
	var hurl := throw.bind(actor.blow if actor.data.second.is_empty() else Vector2.ZERO,actor_fell,hot_for_death())
	if parent == null or not clips.has("death"):
		return
	var corpse := AnimatedSprite2D.new()
	corpse.sprite_frames = sprite_frames
	corpse.animation = StringName("death_"+HunterSprite.DIRECTIONS[direction])
	corpse.scale = full_size()
	corpse.material = material
	(material as ShaderMaterial).set_shader_parameter("buried",0.0)
	corpse.offset = foot_offset(clips, "death")
	corpse.flip_h = flip_h
	corpse.position = actor.position + position
	corpse.speed_scale = 1.0
	parent.add_child.call_deferred(corpse)
	corpse.ready.connect(func() -> void:
		corpse.play(corpse.animation)
		hurl.call(corpse)
		var fade := corpse.create_tween()
		fade.tween_interval(0.12 if actor_fell else lasting)
		fade.tween_property(corpse, "modulate:a", 0.0, 0.2)
		fade.tween_callback(corpse.queue_free))

func hot_for_death() -> Color:
	return actor.data.tint.lightened(0.45)

# Der letzte Schlag schleudert die Leiche weg, höchstens bis zur nächsten Wand oder Kante.
# Statisch, weil der Gegner selbst dann schon weg ist.
static func throw(corpse: AnimatedSprite2D, blow: Vector2, fell: bool, tone: Color) -> void:
	var glow := corpse.material as ShaderMaterial
	glow.set_shader_parameter("flash_color",Color.WHITE)
	glow.set_shader_parameter("flash",1.0)
	glow.set_shader_parameter("dry",1.0)
	var cool := corpse.create_tween()
	cool.tween_interval(0.03)
	cool.tween_callback(func() -> void: glow.set_shader_parameter("flash_color",tone))
	cool.tween_method(func(value: float) -> void: glow.set_shader_parameter("flash",value),0.8,0.0,0.16)
	if fell:
		var drop := corpse.create_tween().set_parallel()
		drop.tween_property(corpse,"position:y",corpse.position.y+150,0.32).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		drop.tween_property(corpse,"scale",corpse.scale*0.45,0.32)
		return
	if blow.length() < 1:
		return
	var from := corpse.position
	var way := blow.normalized()
	var reach := clampf(28.0+blow.length()*0.17,40.0,135.0)
	var ray := PhysicsRayQueryParameters2D.create(corpse.global_position,corpse.global_position+way*(reach+30),1 | AbyssPit.LAYER)
	var wall := corpse.get_world_2d().direct_space_state.intersect_ray(ray)
	if not wall.is_empty():
		reach = maxf(0.0,corpse.global_position.distance_to(wall.position)-30)
	var hop := clampf(blow.length()*0.07,8.0,40.0)
	var lean := clampf(HitFeel.screen(blow).x*0.4,-0.4,0.4)
	var flight := corpse.create_tween()
	flight.tween_method(func(t: float) -> void:
		corpse.position = from+way*reach*(1.0-pow(1.0-t,2.2))-Vector2(0,hop*4.0*t*(1.0-t)/WorldView.PROJECTION)
		corpse.skew = lean*(1.0-t),0.0,1.0,0.42)
