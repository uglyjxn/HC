class_name HunterSprite
extends AnimatedSprite2D

# Elias mit Glutkapuze. Wählt Clip und Richtung aus dem Zustand des Jägers.
# Die Spiellogik bleibt unberührt: Treffer und Schaden kommen weiter aus AttackController.
const DIRECTIONS: Array[String] = ["S","SE","E","NE","N","NW","W","SW"]
# Laufclips nach Laufrichtung relativ zum Blick, in Achteldrehungen zu Elias' linker Seite.
# Oberkörper und Waffe bleiben beim Blick, nur die Beine folgen dem Weg.
const GAITS: Array[String] = ["run","run_l45","run_l90","run_l135","run_back","run_r135","run_r90","run_r45"]
const TIMING := "res://assets/elias/timing.json"
# Gesamtgröße der Figur auf dem Bildschirm (Elias ist so etwa 100 px hoch).
const SIZE := 1.1
# Bildpunkte je Einheit in den Bildbögen (FINE in tools/bestiary/hunter_build.py).
const DENSITY := 1.5
# Bildmitte über dem Fußpunkt, in Bildpunkten.
const LIFT := Vector2(0,-41*DENSITY)
# Höhe vom Fußpunkt bis über die Kapuze im 256er-Bild (169 - 79).
const HEAD := 90.0
const COMBO: Array[String] = ["slash","reverse","finish","special","dash_attack"]
# Elias ohne Domschild.
const BARE: SpriteFrames = preload("res://assets/elias/elias_door_bare.tres")
const UNINTERRUPTIBLE: Array[String] = ["special","ultimate","death"]
# Schläge und Schüsse sitzen sofort, ohne Überblenden.
const INSTANT: Array[String] = ["slash","reverse","finish","special","dash_attack","shoot","slug","dash_shot","hit"]
# Drehen beim Laufen und Stehen: so lange dauert eine Achteldrehung.
const TURN := 0.03
# Bei diesem Tempo passen die Schritte in Originalgeschwindigkeit.
const GAIT_SPEED := 260.0

var actor: Hunter
var clips: Dictionary = {}
var action := ""
# Zeiten der Grundclips. Jede Form bringt ihre eigenen mit.
var basis: Dictionary = {}
var still_time := 0.0
var direction := 0
var last_position := Vector2.ZERO
var last_flash := 0.0
var last_windup := 0.0
var last_dash := 0.0
var echo_at:=Vector2.ZERO
var travel := 0.0
var way := Vector2.ZERO
var gait := "run"
var turning := 0.0
var fade: Crossfade
# Clip ohne Richtung, der gerade zu sehen ist.
var shown := ""
var gait_time := 0.0
# Ausfallschritt beim Schlag, Rückstoß beim Schuss, Nachfedern beim Treffer. Verschiebt nur das Bild.
const LUNGE: Array[float] = [11.0,13.0,22.0,0.0,16.0]
var step := Vector2.ZERO
var stepped := 9.0
var jolt := Vector2.ZERO
var since := 9.0
var held := 9.0
@onready var standard := sprite_frames
# Getragene Waffe und ihre Clips. Festgehalten, auch während der Schild fliegt.
var worn: WeaponData
var suit: SpriteFrames

static var shader: Shader = preload("res://scripts/visuals/flash.gdshader")

func _ready() -> void:
	actor = get_parent() as Hunter
	scale = full_size()
	offset = LIFT
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(TIMING))
	clips = data.clips if data is Dictionary else {}
	basis = clips
	fade = Crossfade.on(self)
	material = ShaderMaterial.new()
	material.shader = shader
	(actor.get_node("Attack") as AttackController).struck.connect(on_struck)
	var gun := (actor.get_node("Attack") as AttackController).gun
	gun.fired.connect(on_fired)
	gun.reloading.connect(func(seconds: float) -> void:
		if action in ["","shoot","slug","dash_shot"]:
			perform("reload",0,seconds))
	var door := (actor.get_node("Attack") as AttackController).door
	door.swung.connect(on_swung)
	door.absorbed.connect(func(amount: int) -> void: DoorBlast.absorb(actor,amount))
	(actor.get_node("Attack") as AttackController).acted.connect(func(clip: String, seconds: float, toward: Vector2) -> void:
		perform(clip,0,seconds,toward))
	actor.cast_fired.connect(perform.bind("cast"))
	actor.ultimate_called.connect(perform.bind("ultimate"))
	actor.ultimate_called.connect(func()->void:
		var power=preload("res://district/ink.gd").spawn(actor.get_parent(),actor.position,"ring",Color("ffcb58"),310,.65)
		power.patron=preload("res://district/seal.gd").for_slot(actor,"Ultimate")
		if power.patron!="":power.ink=preload("res://district/seal.gd").tone(power.patron)
	)
	animation_finished.connect(on_finished)
	actor.struck.connect(func(impulse: Vector2, _grade: int) -> void:
		jolt = HitFeel.screen(impulse)
		since = 0.0
		held = 0.0)
	last_position = actor.global_position
	show_clip("idle")
	play()

static func full_size() -> Vector2:
	return Vector2(SIZE,SIZE/WorldView.PROJECTION)/DENSITY

# Bildschirmhöhe über dem Fußpunkt, für Balken und Texte.
func head_height() -> float:
	return HEAD * SIZE

func heading(vector: Vector2) -> int:
	if vector.length() < 0.01:
		return direction
	return (roundi(atan2(vector.x, vector.y) * 8 / TAU) + 8) % 8

# Dreht über die Zwischenrichtungen, auf dem kürzeren Weg.
func turn(delta: float) -> void:
	var gap := posmod(heading(actor.facing)-direction+4,8)-4
	if gap == 0:
		turning = 0.0
		return
	turning += delta
	while turning >= TURN and gap != 0:
		turning -= TURN
		direction = posmod(direction+signi(gap),8)
		gap -= signi(gap)

func blend(clip: String) -> void:
	if clip == shown:
		return
	if clip in INSTANT:
		fade.cut()
	elif shown != "":
		fade.catch_frame()
	shown = clip

func clip_name(clip: String) -> StringName:
	var attack := actor.get_node("Attack") as AttackController
	if worn != attack.weapon:
		worn = attack.weapon
		suit = worn.frames if worn else null
	var wanted := suit if suit else standard
	# Solange der Schild fliegt, läuft Elias mit leeren Händen.
	if attack.weapon and attack.weapon.door and attack.door.away() and BARE.has_animation(clip+"_"+DIRECTIONS[direction]):
		wanted = BARE
	if sprite_frames != wanted:
		sprite_frames = wanted
		clips = basis
		if attack.form:
			clips = basis.merged(JSON.parse_string(FileAccess.get_file_as_string(wanted.resource_path.replace(".tres",".json"))),true)
		play()
	var prefix := "lance_" if attack.weapon and attack.weapon.returning else ""
	# Direkt nach einem Waffen- oder Schildwechsel kann der neue Satz den alten Schritt noch nicht kennen.
	if clip in GAITS and not sprite_frames.has_animation(StringName(prefix + clip + "_S")):
		clip = "run"
	return StringName(prefix + clip + "_" + DIRECTIONS[direction])

func show_clip(clip: String) -> void:
	var next := clip_name(clip)
	if animation == next:
		return
	# Alle Laufclips teilen denselben Takt: beim Wechsel läuft der Schritt weiter.
	var keep := animation.begins_with(clip + "_") or (clip in GAITS and String(animation).trim_prefix("lance_").begins_with("run"))
	blend(clip)
	var index := frame
	var progress := frame_progress
	play(next)
	if keep:
		set_frame_and_progress(index, progress)

# Passender Schritt zur Laufrichtung. Ein neuer Schritt muss kurz anliegen, damit nichts flackert.
func stride(delta: float) -> String:
	var wanted := GAITS[posmod(heading(way) - direction, 8)]
	if not sprite_frames.has_animation(StringName(wanted + "_S")):
		wanted = "run"
	gait_time = gait_time + delta if wanted != gait else 0.0
	if gait_time > 0.05 or not String(animation).trim_prefix("lance_").begins_with("run"):
		gait = wanted
		gait_time = 0.0
	return gait

# Einmal-Animation. start überspringt das Ausholen, duration staucht den Rest bei Bedarf.
# toward: Richtung des Clips, sonst die Blickrichtung (Maus).
func perform(clip: String, start := 0, duration := 0.0, toward := Vector2.ZERO) -> void:
	if not clips.has(clip) or action == "death":
		return
	# Ein Dash bricht alles ab, sonst gleitet Elias in der Hiebpose davon.
	if action in UNINTERRUPTIBLE and action != clip and clip not in ["death","dash"] and is_playing():
		return
	action = clip
	still_time = 0.0
	direction = heading(toward if toward.length() > 0 else actor.facing)
	var info: Dictionary = clips[clip]
	var remaining := float(info.length - start)
	speed_scale = 1.0
	if duration > 0:
		speed_scale = maxf(1.0, remaining / info.fps / duration)
	blend(clip)
	play(clip_name(clip))
	set_frame_and_progress(start, 0.0)

func on_struck(index: int) -> void:
	var weapon := (actor.get_node("Attack") as AttackController).weapon
	if weapon.family != "gun":
		lunge(LUNGE[index])
	if weapon.gun or weapon.door or weapon.form:
		return
	if index == 3 and (weapon.returning or action == "special" or actor.dash.remaining > 0):
		return
	var clip := COMBO[index]
	var info: Dictionary = clips[clip]
	# Der Hitbox-Zeitpunkt liegt beim Auslösen. Das Ausholen wird daher übersprungen,
	# damit das Trefferbild aus timing.json fast sofort erscheint.
	var hit: int = info.event[0] if info.event is Array else 0
	var attack := actor.get_node("Attack") as AttackController
	perform(clip, maxi(0, hit - 1), maxf(0.12, attack.cooldown))

# Schüsse beginnen direkt vor dem Trefferbild, damit Mündungsfeuer und Rückstoß zusammenfallen.
func on_fired(clip: String) -> void:
	perform(clip,1)
	lunge(-18.0 if clip == "slug" else -9.0)

# Die Stöße des Domschilds holen sichtbar aus, der Treffer sitzt auf dem Trefferbild.
func on_swung(clip: String, seconds: float) -> void:
	perform(clip,0,seconds,actor.attack.door.rush_direction if clip in ["charge","release"] else Vector2.ZERO)

func lunge(reach: float) -> void:
	step = actor.facing*reach
	stepped = 0.0

func sway(delta: float) -> void:
	if actor.hold > 0:
		delta = 0.0
	stepped += delta
	since += minf(delta,1.0/60.0)
	held += HitFeel.real
	# In zwei Bildern nach vorn, dann weich zurück.
	position = step*minf(1.0,stepped/0.035)*exp(-9.0*maxf(0.0,stepped-0.05))
	scale = full_size()
	skew = 0.0
	if actor.attack.form:
		position.y -= actor.attack.form.lift
	if since > 0.6 or actor.health.current <= 0:
		return
	var k := HitFeel.spring(since)
	skew = jolt.x*0.2*k
	scale *= Vector2(1.0+0.08*k,1.0-0.08*k)
	if Engine.time_scale < 0.1 or actor.hold > 0:
		position.x += HitFeel.tremble(held)*4.0

func on_finished() -> void:
	if action != "death":
		action = ""
		speed_scale = 1.0

# Das echte Tempo steht nur in den Physikschritten fest, nicht in jedem Bild.
func _physics_process(delta: float) -> void:
	if actor == null:
		return
	var moved := actor.global_position - last_position
	last_position = actor.global_position
	if actor.hold > 0 or moved.length() > Fighter.JUMP:
		return
	travel = lerpf(travel, moved.length() / maxf(delta, 0.0001), 0.35)
	way = way.lerp(moved / maxf(delta, 0.0001), 0.35)

func _process(delta: float) -> void:
	if actor == null:
		return
	# In der Trefferpause steht auch das Bild.
	set_process_internal(actor.hold <= 0)
	if actor.health.current <= 0:
		if action != "death":
			perform("death")
	else:
		var attack := actor.get_node("Attack") as AttackController
		var dash := actor.get_node("Dash") as DashController
		if attack.windup > maxf(0,last_windup) + 0.001:
			perform("special", 0, attack.windup + attack.weapon.recovery[3])
		elif dash.remaining > last_dash + 0.001:
			perform("dash", 0, dash.remaining, dash.direction)
		elif actor.flash > last_flash + 0.001 and action == "":
			perform("hit")
		last_windup = attack.windup
		last_dash = dash.remaining
		var gun := attack.gun
		if attack.weapon.gun and gun.aiming >= 0 and action not in UNINTERRUPTIBLE and action != "dash":
			action = ""
			speed_scale = 1.0
			direction = heading(actor.facing)
			still_time = 0.0
			show_clip("aim")
		elif attack.weapon.door and attack.door.bracing >= 0 and action not in UNINTERRUPTIBLE and action != "dash":
			action = ""
			speed_scale = 1.0
			direction = heading(actor.facing)
			still_time = 0.0
			show_clip("brace")
		elif attack.form and attack.form.stance() != "" and action != "dash":
			action = ""
			speed_scale = 1.0
			direction = heading(actor.facing)
			show_clip(attack.form.stance())
		elif action == "":
			if travel > 25:
				turn(delta)
				still_time = 0.0
				# Die Laufrichtung (WASD) wählt nur den Schritt, der Blick bleibt bei der Maus.
				show_clip(stride(delta))
				speed_scale = clampf(travel/GAIT_SPEED,0.4,1.6)
			else:
				still_time += delta
				speed_scale = 1.0
				turn(delta)
				var focus := not attack.weapon.returning and not attack.weapon.gun and not attack.weapon.door and not attack.form and fmod(still_time,7.0)>5.29
				show_clip("focus" if focus else "idle")
	if (actor.dash.remaining>0 or actor.attack.door.bull>0) and actor.seen().distance_to(echo_at)>25:
			echo_at=actor.seen()
			var echo=preload("res://district/ink.gd").spawn(actor.get_parent(),echo_at,"echo",Color("49edec"),0,.21)
			var id:=preload("res://district/seal.gd").for_slot(actor,"Dash")
			if id!="":echo.ink=preload("res://district/seal.gd").tone(id)
			echo.ghost=sprite_frames.get_frame_texture(animation,frame)
			echo.ghost_scale=scale
			echo.z_index=0
	last_flash = actor.flash
	sway(delta)
	(material as ShaderMaterial).set_shader_parameter("flash_color", Color("ffe9e2") if held < 0.05 else Color("ff4a4f"))
	(material as ShaderMaterial).set_shader_parameter("flash", clampf(actor.flash/0.06,0.0,1.0)*(1.0 if held < 0.05 else 0.75))
	# Hinter dem Schild blinkt Elias nicht.
	var form := actor.attack.form
	var braced := (actor.attack.weapon.door and actor.attack.door.guarding()) or (form != null and (form.bound() or form.stance() != ""))
	modulate.a = 0.5 if actor.health.immune > 0 and actor.health.current > 0 and not braced else 1.0
