class_name MirrorAlly
extends CharacterBody2D

# Der andere Elias als Verbündeter: Er ficht einen Kampfraum lang mit und tritt dann zurück in den Spiegel.
const MODEL := "doppel"
const DAMAGE := 34
const SPEED := 265.0
const REACH := 118.0
var town: OldTown
var facing := Vector2.DOWN
var sprite := AnimatedSprite2D.new()
var clips: Dictionary
var fps := 24.0
var clip := "idle"
var clock := 0.0
var blows := 0
var wait := 0.0

func join(room: OldTown) -> void:
	town = room
	position = room.hero.position+Vector2(70,40)
	motion_mode = CharacterBody2D.MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = 1 | AbyssPit.LAYER
	var collider := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 14
	collider.shape = circle
	add_child(collider)
	var entry: Dictionary = EnemySprite.load_timing().models[MODEL]
	clips = entry.clips
	fps = entry.fps
	sprite.sprite_frames = EnemySprite.frames_for(MODEL)
	sprite.scale = EnemySprite.size_for(MODEL)
	var glass := ShaderMaterial.new()
	glass.shader = EnemySprite.shader
	glass.set_shader_parameter("mirror",1.0)
	sprite.material = glass
	add_child(sprite)
	pose("idle")
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	town.get_node("Entities").add_child(self)
	town.remark.emit("Der andere Elias: „Wir haben eine Verabredung. Links oder rechts?“")

func pose(next: String) -> void:
	if clip != next:
		clip = next
		clock = 0
	var side := posmod(roundi(atan2(facing.x,facing.y)*8/TAU),8)
	sprite.animation = StringName(clip+"_"+HunterSprite.DIRECTIONS[side])
	sprite.offset = EnemySprite.foot_offset(clips,clip)
	sprite.frame = mini(floori(clock*fps),int(clips[clip].frames)-1) if clip == "claws" else floori(clock*fps) % int(clips[clip].frames)

func prey() -> Revenant:
	var best: Revenant
	for foe: Revenant in town.enemies:
		if not foe.dozing and (best == null or position.distance_to(foe.position) < position.distance_to(best.position)):
			best = foe
	return best

func _physics_process(dt: float) -> void:
	if RunManager.cleared:
		town.build.executor.flare(position,"Morrígan",80)
		town.remark.emit("Der andere Elias: „Schön war es. Wir sehen uns im Spiegel.“")
		queue_free()
		return
	clock += dt
	wait -= dt
	if clip == "claws":
		# Drei Hiebe wie Elias' Säbelfolge, jeder trifft alles vor ihm.
		if blows < 3 and clock*fps >= int(clips.claws.strike)+blows*7.7:
			blows += 1
			swing()
		if clock*fps < int(clips.claws.frames):
			pose("claws")
			return
		wait = 0.35
		clip = ""
	var foe := prey()
	if foe == null:
		# Ohne Gegner bleibt er an Elias' Seite.
		var to := town.hero.position
		if position.distance_to(to) > 130:
			facing = position.direction_to(to)
			velocity = Revenant.steer(self,to,town.paths,facing)*SPEED
			move_and_slide()
			pose("walk")
		else:
			pose("idle")
		return
	facing = position.direction_to(foe.position)
	if position.distance_to(foe.position) < REACH*0.75:
		if wait > 0:
			pose("idle")
			return
		blows = 0
		clip = ""
		pose("claws")
		return
	velocity = Revenant.steer(self,foe.global_position,town.paths,facing)*SPEED
	move_and_slide()
	pose("walk")

func swing() -> void:
	RoomTrial.Ink.spawn(get_parent(),position,"cut",Color("8fb8ff"),REACH,.24,facing.angle()).reverse = blows == 2
	for foe: Revenant in town.enemies.duplicate():
		var to := foe.position-position
		if to.length() < REACH and absf(facing.angle_to(to)) < 1.2:
			foe.receive(roundi(DAMAGE*town.hero.stats.force()*(1.5 if blows == 3 else 1.0)),facing*(260 if blows == 3 else 90),false,true)
