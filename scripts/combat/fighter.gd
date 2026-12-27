class_name Fighter
extends CharacterBody2D

@onready var health: HealthComponent = $Health
@onready var stats: StatsComponent = $Stats
@onready var status: StatusEffectComponent = $Status
var build: BuildManager
var facing := Vector2.RIGHT
var push := Vector2.ZERO
var flash := 0.0
# Letzter Treffer, nur für die Darstellung: Rückstoß der Leiche und Sturz in den Abgrund.
var blow := Vector2.ZERO
var fell := false
# So lange klebt er im Pech und kommt kaum voran.
var mired := 0.0
const MIRE := 0.4
# So lange taumelt ein Gegner, dessen Rüstung gerade zerbricht.
const SHATTER := 0.6
# Trefferpause nur für diese Figur, in Sekunden.
var hold := 0.0
# Lage im letzten Physikschritt, für die Bilder dazwischen.
const JUMP := 48.0
var was := Vector2.ZERO
var spot := Vector2.INF
var stamp := -9

# Nur für die Darstellung.
signal struck(impulse: Vector2, grade: int)

# Stärke eines Status, abhängig von den aktiven Segen.
func potency(kind: StringName) -> float:
	return build.potency(kind) if build else 1.0

func weakness() -> float:
	return 1.0 - minf(0.8, 0.15 * status.count(&"weak") * potency(&"weak"))

func receive(base: int, impulse: Vector2, slam := false, secondary := false, armor_scale := 1.0) -> void:
	var hero := collision_layer == 2
	var amount := roundi(base * (1.0 + 0.15 * status.count(&"mark") + 0.15 * status.count(&"vulnerable") * potency(&"vulnerable")))
	if not hero and status.count(&"mark") > 0:
		amount = roundi(amount*(1.0+0.1*GameState.level("silver")))
	if not hero:
		amount = roundi(amount*Tuning.value("power"))
	var dealt := mini(amount, health.current + health.armor)
	var shielded := health.armor > 0
	# Vor hurt() merken, denn die Leiche entsteht schon beim Signal died.
	if health.immune <= 0 and not health.invincible:
		blow = impulse
	if not health.hurt(amount, Tuning.value("grace") if hero else 0.0, armor_scale):
		return
	if build:
		if hero or build.executor.muted <= 0:
			build.gain(dealt * (1.0 if hero else 0.2))
		if hero:
			build.executor.wounded()
			build.town.unscathed = false
			if not secondary:
				build.powers.hurt()
	flash = 0.09
	var broken := shielded and health.armor <= 0 and health.current > 0
	var strong := slam or broken or impulse.length() > 400
	var grade := HitFeel.KILL if health.current <= 0 else (HitFeel.HEAVY if strong else HitFeel.LIGHT)
	if secondary:
		var tint:=Color("ff404d") if hero else (Color("ffc44c") if health.armor>0 else Color("69efe2"))
		preload("res://district/ink.gd").spawn(get_parent(),position+Vector2(0,-46),"hit",tint,54,.26,impulse.angle())
	else:
		HitSpark.burst(self,impulse,grade,shielded,broken)
	if slam:preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ffae52"),92,.35)
	if secondary:
		return
	struck.emit(impulse,grade)
	EventBus.hit.emit(self,impulse,grade)
	EventBus.impact.emit(global_position, amount, slam or impulse.length() > 400, hero)
	if slam:
		EventBus.wall_slam.emit(global_position)
	if broken and not hero:
		EventBus.armor_broken.emit(global_position)
		preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ffd873"),120,.45)
	if health.elite and health.armor > 0:
		push = impulse * 0.2
		return
	push = impulse
	if not hero and health.current > 0:
		stagger(SHATTER if broken else (0.25 if slam else 0.14))

# Ruft das Bild nach jedem Physikschritt auf. Wer springt statt zu laufen, soll nicht durch den Raum wischen.
func note() -> void:
	was = spot
	spot = position
	stamp = Engine.get_physics_frames()
	if was.distance_squared_to(spot) > JUMP*JUMP:
		settle()

func settle() -> void:
	was = position
	spot = position
	reset_physics_interpolation()

# Wo die Figur in diesem Bild zu sehen ist, zwischen zwei Physikschritten.
func seen() -> Vector2:
	if not is_physics_interpolated_and_enabled() or spot != position or Engine.get_physics_frames()-stamp > 1:
		return global_position
	return global_position-spot+was.lerp(spot,Engine.get_physics_interpolation_fraction())

func stagger(_duration: float) -> void:
	pass

func travel(motion: Vector2, delta: float) -> void:
	flash = maxf(0, flash - delta)
	mired = maxf(0,mired-delta)
	velocity = motion * (MIRE if mired > 0 else 1.0) * maxf(0.2, 1.0 - 0.12 * status.count(&"frost") * potency(&"frost")) + push
	var enemy := collision_layer == 4
	if enemy:
		# Weggeschleuderte Gegner fliegen über Abgründe, laufende halten an der Kante.
		collision_mask = (collision_mask & ~AbyssPit.LAYER) if push.length() > 220 else (collision_mask | AbyssPit.LAYER)
	move_and_slide()
	# Nur die senkrechte Komponente des Rückstoßes zählt.
	if collision_layer == 4 and push.length() > 220:
		for i: int in get_slide_collision_count():
			var hit := get_slide_collision(i)
			if hit.get_collider() is StaticBody2D and -push.dot(hit.get_normal()) > 220:
				slam()
				break
	push = push.move_toward(Vector2.ZERO, 1650 * delta)
	if enemy and health.current > 0 and AbyssPit.swallows(self):
		fall()

# Aufprall an einer Wand oder Geistertür.
func slam() -> void:
	push = Vector2.ZERO
	receive(15 + (roundi(build.stat("slam")) if build else 0), Vector2.ZERO, true)
	if build:
		build.executor.fire("slam",self)
		build.hero.attack.forge.slammed(self)
		build.combos.slammed(self)

# Sturz in einen Abgrund: sofort besiegt, unabhängig von Rüstung.
func fall() -> void:
	health.immune = 0
	blow = Vector2.ZERO
	fell = true
	if collision_layer == 4:
		Ledger.work("pit")
	health.hurt(health.current + health.armor + 1, 0.0)
