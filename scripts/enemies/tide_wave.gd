class_name TideWave
extends Node2D

# Kreiswelle des Wassermanns. Sie hat eine Lücke: Wer dort steht oder hindurchspringt, bleibt trocken.
const SPEED := 300.0
const REACH := 1200.0
const THICK := 22.0
const GAP := 0.42
var source: Revenant
var damage := 0
var size := 40.0
var gap := 0.0
var spent := false

static func launch(actor: Revenant, heading: float) -> TideWave:
	var wave := TideWave.new()
	wave.source = actor
	wave.damage = roundi(actor.data.damage*0.8*actor.weakness())
	wave.position = actor.position
	wave.gap = heading
	wave.z_index = -1
	actor.get_parent().add_child(wave)
	return wave

func open(at: Vector2) -> bool:
	return absf(angle_difference(position.angle_to_point(at),gap)) < GAP

func _physics_process(dt: float) -> void:
	if not is_instance_valid(source) or source.health.current <= 0 or RunManager.cleared:
		queue_free()
		return
	size += SPEED*dt*(source.build.executor.pace() if source.build else 1.0)
	if size > REACH:
		queue_free()
		return
	var hero := source.target
	if not spent and absf(position.distance_to(hero.position)-size) < THICK and not open(hero.position):
		spent = true
		hero.receive(damage,position.direction_to(hero.position)*200)
	queue_redraw()

func _draw() -> void:
	var fade := clampf((REACH-size)/240.0,0,1)
	var from := gap+GAP
	var to := gap+TAU-GAP
	draw_arc(Vector2.ZERO,size,from,to,96,Color(0.01,0.09,0.12,0.6*fade),30,true)
	draw_arc(Vector2.ZERO,size-3,from,to,96,Color(0.09,0.6,0.62,0.95*fade),19,true)
	draw_arc(Vector2.ZERO,size+3,from,to,96,Color(0.4,0.95,0.85,fade),8,true)
	draw_arc(Vector2.ZERO,size+8,from,to,96,Color(0.93,1,0.97,fade),3,true)
	draw_arc(Vector2.ZERO,size-26,from+0.08,to-0.08,72,Color(0.3,0.9,0.85,0.3*fade),4,true)
	# Gischt entlang des Kamms und an den Enden der Lücke
	for i: int in 26:
		var a := lerpf(from,to,(i+0.5)/26.0)
		draw_circle(Vector2.from_angle(a)*(size+7+5*sin(i*2.4+size*0.06)),4.5+2*sin(i*1.7),Color(0.86,1,0.95,0.9*fade))
	for edge: float in [from,to]:
		draw_circle(Vector2.from_angle(edge)*size,14,Color(0.9,1,0.96,fade))
