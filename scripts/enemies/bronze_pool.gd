class_name BronzePool
extends Node2D

# Pfütze aus flüssiger Bronze. Sie brennt, solange sie glüht, und erstarrt dann.
const COOL := 0.7
var source: Revenant
var damage := 0
var radius := 40.0
var delay := 0.0
var life := 2.6
var age := 0.0

static func pour(actor: Revenant, at: Vector2, size: float, wait: float, seconds: float) -> BronzePool:
	var pool := BronzePool.new()
	pool.source = actor
	pool.damage = roundi(actor.data.damage*0.6*actor.weakness())
	pool.position = at
	pool.radius = size
	pool.delay = wait
	pool.life = seconds
	pool.z_index = -2
	actor.get_parent().add_child(pool)
	return pool

func hot() -> bool:
	return age > 0 and age < life

func _physics_process(dt: float) -> void:
	if not is_instance_valid(source) or source.health.current <= 0 or RunManager.cleared:
		queue_free()
		return
	dt *= source.build.executor.pace() if source.build else 1.0
	if delay > 0:
		delay -= dt
		return
	age += dt
	if age > life+COOL:
		queue_free()
		return
	var hero := source.target
	if hot() and hero.position.distance_to(position) < radius:
		hero.receive(damage,Vector2.ZERO)
	queue_redraw()

func blob(size: float, color: Color) -> void:
	var points := PackedVector2Array()
	for i: int in 22:
		var a := i*TAU/22
		points.append(Vector2.from_angle(a)*size*(1.0+0.09*sin(a*3+position.x)+0.06*sin(a*5+position.y)))
	draw_colored_polygon(points,color)

func _draw() -> void:
	if age <= 0:
		return
	var grow := clampf(age/0.14,0.2,1)*radius
	var heat := clampf((life+COOL-age)/(COOL+0.5),0,1)
	var fade := clampf((life+COOL-age)/0.4,0,1)
	blob(grow*1.45,Color(1,0.42,0.08,0.16*heat))
	blob(grow*1.1,Color(Color("2a120c"),fade))
	blob(grow*0.98,Color(Color("5c4028").lerp(Color("e2571a"),heat),fade))
	blob(grow*0.72,Color(Color("6b5334").lerp(Color("ffa733"),heat),fade))
	var swirl := Vector2(sin(age*3+position.x),cos(age*2.3))*grow*0.12
	draw_circle(swirl,grow*0.36,Color(Color("7d6440").lerp(Color("fff0b4"),heat),fade))
