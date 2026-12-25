class_name BellWave
extends Node2D

# Schallring einer Glocke. Er läuft über den Boden nach außen und trifft genau einmal.
# Wer im richtigen Moment hindurchspringt, bleibt unverletzt.
const SPEED := 380.0
const REACH := 1200.0
const THICK := 20.0
const BRONZE := Color("ffb552")
var source: Revenant
var damage := 0
var size := 30.0
var spent := false

static func launch(actor: Revenant, at: Vector2) -> BellWave:
	var wave := BellWave.new()
	wave.source = actor
	wave.damage = roundi(actor.data.damage*actor.weakness())
	wave.position = at
	wave.z_index = -1
	actor.get_parent().add_child(wave)
	return wave

func _physics_process(dt: float) -> void:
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
	var fade := clampf((REACH-size)/260.0,0,1)
	draw_arc(Vector2.ZERO,size,0,TAU,96,Color(0.16,0.05,0.02,0.55*fade),18,true)
	draw_arc(Vector2.ZERO,size,0,TAU,96,Color(BRONZE,0.95*fade),7,true)
	draw_arc(Vector2.ZERO,size+3,0,TAU,96,Color(1,0.95,0.78,fade),2,true)
	for echo: int in 2:
		var inner := size-26.0*(echo+1)
		if inner > 12:
			draw_arc(Vector2.ZERO,inner,0,TAU,72,Color(BRONZE,(0.32-echo*0.14)*fade),3,true)
