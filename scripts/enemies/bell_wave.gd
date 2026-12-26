class_name BellWave
extends Node2D

# Schallring einer Glocke. Er läuft über den Boden nach außen und trifft genau einmal.
# Wer im richtigen Moment hindurchspringt, bleibt unverletzt.
const SPEED := 380.0
const REACH := 1200.0
const THICK := 20.0
const BRONZE := Color("ffb552")
const FRIEND := Color("7ff3e4")
var source: Revenant
var damage := 0
var size := 30.0
var spent := false
# Aus der Trophäe des Küsters: Die Welle läuft dann für Elias und trifft jeden Gegner einmal.
var ally: BuildManager
var reach := REACH
var struck: Array[int] = []

static func launch(actor: Revenant, at: Vector2) -> BellWave:
	var wave := BellWave.new()
	wave.source = actor
	wave.damage = roundi(actor.data.damage*actor.weakness())
	wave.position = at
	wave.z_index = -1
	actor.get_parent().add_child(wave)
	return wave

static func answer(build: BuildManager, at: Vector2, amount: int, reach: float, skip: int) -> BellWave:
	var wave := BellWave.new()
	wave.ally = build
	wave.damage = amount
	wave.position = at
	wave.reach = reach
	wave.struck.append(skip)
	wave.z_index = -1
	build.town.get_node("Entities").add_child(wave)
	return wave

func sweep(dt: float) -> void:
	size += SPEED*1.7*dt
	if size > reach:
		queue_free()
		return
	for foe: Revenant in ally.powers.foes():
		if foe.get_instance_id() not in struck and position.distance_to(foe.position) <= size:
			struck.append(foe.get_instance_id())
			foe.receive(damage,position.direction_to(foe.position)*260)
	queue_redraw()

func _physics_process(dt: float) -> void:
	if ally:
		sweep(dt)
		return
	if not is_instance_valid(source) or source.health.current <= 0 or RunManager.cleared:
		queue_free()
		return
	size += SPEED*dt*(source.build.executor.pace() if source.build else 1.0)
	if size > REACH:
		queue_free()
		return
	var hero := source.target
	if not spent and absf(position.distance_to(hero.position)-size) < THICK:
		spent = true
		hero.receive(damage,position.direction_to(hero.position)*180)
	queue_redraw()

func _draw() -> void:
	var fade := clampf((reach-size)/minf(260.0,reach*0.5),0,1)
	var tone := FRIEND if ally else BRONZE
	draw_arc(Vector2.ZERO,size,0,TAU,96,Color(0.16,0.05,0.02,0.55*fade),18,true)
	draw_arc(Vector2.ZERO,size,0,TAU,96,Color(tone,0.95*fade),7,true)
	draw_arc(Vector2.ZERO,size+3,0,TAU,96,Color(1,0.95,0.78,fade),2,true)
	for echo: int in 2:
		var inner := size-26.0*(echo+1)
		if inner > 12:
			draw_arc(Vector2.ZERO,inner,0,TAU,72,Color(tone,(0.32-echo*0.14)*fade),3,true)
