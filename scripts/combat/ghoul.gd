class_name Ghoul
extends CharacterBody2D

# Verbündeter Wiedergänger (Hirte der Toten). Gegner beachten ihn nicht.
const FPS := 20.0
const DAMAGE := 22
const SPEED := 150.0
var town: OldTown
var remaining := 0.0
var facing := Vector2.DOWN
var sprite := AnimatedSprite2D.new()
var clips: Dictionary
var clip := "idle"
var clock := 0.0
var victim: Revenant
var bitten := false

# Mit call_deferred aufrufen: Er entsteht oft mitten in einem Treffer, und dort nimmt die Physik keine neuen Körper an.
static func summon(room: OldTown, offset: Vector2, seconds: float) -> void:
	var ghoul := Ghoul.new()
	room.get_node("Entities").add_child(ghoul)
	ghoul.rise(room,offset,seconds)

func rise(room: OldTown, offset: Vector2, seconds: float) -> void:
	town = room
	remaining = seconds
	position = room.hero.position
	motion_mode = CharacterBody2D.MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = 1 | AbyssPit.LAYER
	var collider := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 14
	collider.shape = circle
	add_child(collider)
	move_and_collide(offset)
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	reset_physics_interpolation()
	clips = EnemySprite.load_timing().models.dead.clips
	sprite.sprite_frames = EnemySprite.frames_for("dead")
	sprite.scale = EnemySprite.size_for("dead")
	sprite.modulate = Color("b1ed65")
	add_child(sprite)
	pose("idle")
	town.build.executor.flare(position,"Veles",60)

func pose(next: String) -> void:
	if clip != next:
		clip = next
		clock = 0
	var side := posmod(roundi(atan2(facing.x,facing.y)*8/TAU),8)
	sprite.animation = StringName(clip+"_"+HunterSprite.DIRECTIONS[side])
	sprite.offset = EnemySprite.foot_offset(clips,clip)
	sprite.frame = floori(clock*FPS) % int(clips[clip].frames)

func prey() -> Revenant:
	var best: Revenant
	for foe: Revenant in town.enemies:
		if best == null or position.distance_to(foe.position) < position.distance_to(best.position):
			best = foe
	return best

func _physics_process(dt: float) -> void:
	remaining -= dt
	if remaining <= 0 or RunManager.cleared:
		town.build.executor.flare(position,"Veles",60)
		queue_free()
		return
	clock += dt
	if clip == "bite":
		if not bitten and clock*FPS >= int(clips.bite.strike):
			bitten = true
			if is_instance_valid(victim) and position.distance_to(victim.position) < 105:
				victim.receive(roundi(DAMAGE*town.hero.stats.force()),Vector2.ZERO,false,true)
		if clock*FPS < int(clips.bite.frames):
			pose("bite")
			return
	victim = prey()
	if victim == null:
		pose("idle")
		return
	facing = position.direction_to(victim.position)
	if position.distance_to(victim.position) < 75:
		bitten = false
		clip = ""
		pose("bite")
		return
	velocity = Revenant.steer(self,victim.global_position,town.paths,facing)*SPEED
	move_and_slide()
	pose("walk")
