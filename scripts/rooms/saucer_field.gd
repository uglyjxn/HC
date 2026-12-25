class_name SaucerField
extends Node2D

# Boden der Halle des Wassermanns: Untertassen in drei Ringen. Steht das Becken unter Wasser, trägt nur Porzellan,
# und auch das nicht lange.
const SPOTS := 25
const SIZE := 82.0
const DISH := preload("res://assets/siele/saucer.png")
const MIDDLE := Vector2(800,620)
# Aus so vielen nahen Tassen werden die tragenden gewählt, sonst lägen sie im großen Becken unerreichbar weit weg.
const NEAR := 12
# Sekunden, die eine Tasse vor dem Sinken zittert.
const SHAKE := 0.9
const BEAT := 1.25
const DAMAGE := 9
# So viele bleiben bis zum Schluss oben.
const LEAST := 2
var dishes: Array[Sprite2D] = []
var sinking: Array[float] = []
var order: Array[int] = []
var left := 0.0
var beat := 0.0
var level := 0.0
var water := Polygon2D.new()
var paint := ShaderMaterial.new()

func _ready() -> void:
	z_index = -9
	var layout := get_parent() as RoomLayout
	paint.shader = preload("res://art/siel_water.gdshader")
	paint.set_shader_parameter("broad",true)
	water.polygon = layout.outline
	water.uv = layout.outline
	water.texture = preload("res://assets/siele/floor.png")
	water.material = paint
	add_child(water)
	for i: int in SPOTS:
		var dish := Sprite2D.new()
		dish.texture = DISH
		dish.scale = Vector2.ONE*SIZE*2/DISH.get_width()
		dish.position = spot(i)
		dish.rotation = i*0.9
		add_child(dish)
		dishes.append(dish)
		sinking.append(0.0)

# Eine in der Mitte, vier innen, acht dahinter, zwölf außen.
static func spot(index: int) -> Vector2:
	if index == 0:
		return MIDDLE
	if index < 5:
		return MIDDLE+Vector2.from_angle((index-1)*TAU/4+PI/4)*Vector2(285,235)
	if index < 13:
		return MIDDLE+Vector2.from_angle((index-5)*TAU/8+PI/8)*Vector2(560,445)
	return MIDDLE+Vector2.from_angle((index-13)*TAU/12+PI/12)*Vector2(850,690)

func flooded() -> bool:
	return left > 0

# Welche Tassen tragen, entscheidet sich beim Ausholen. Eine nahe bei Elias ist immer dabei.
func announce(hero: Vector2, count: int) -> void:
	order.clear()
	var pool: Array[int] = []
	for i: int in SPOTS:
		pool.append(i)
	pool.sort_custom(func(a: int, b: int) -> bool: return spot(a).distance_to(hero) < spot(b).distance_to(hero))
	pool.resize(NEAR)
	order.append(pool.pop_at(RNG.combat.randi_range(0,2)))
	while order.size() < count:
		order.append(pool.pop_at(RNG.combat.randi_range(0,pool.size()-1)))
	# Die letzte in der Reihe sinkt zuerst.
	for i: int in SPOTS:
		sinking[i] = 0.0 if i in order else 0.001

func flood(seconds: float) -> void:
	left = seconds
	beat = BEAT

func ebb() -> void:
	left = 0
	order.clear()
	for i: int in SPOTS:
		sinking[i] = 0

func dry(point: Vector2) -> bool:
	for i: int in order:
		if sinking[i] < SHAKE and spot(i).distance_to(point) < SIZE+8:
			return true
	return false

func tick(dt: float, hero: Hunter) -> void:
	for i: int in SPOTS:
		if sinking[i] > 0:
			sinking[i] += dt
	if left <= 0:
		return
	left -= dt
	beat -= dt
	if beat <= 0:
		beat = BEAT
		var steady := order.filter(func(i: int) -> bool: return sinking[i] == 0)
		if steady.size() > LEAST:
			sinking[steady.back()] = 0.001
	if hero.dash.remaining <= 0 and level > 0.6 and not dry(hero.position):
		hero.receive(DAMAGE,Vector2.ZERO)
	if left <= 0:
		ebb()

func _process(dt: float) -> void:
	level = move_toward(level,float(flooded()),dt*(1.6 if flooded() else 0.9))
	water.visible = level > 0
	paint.set_shader_parameter("level",level)
	paint.set_shader_parameter("rage",level*0.5)
	for i: int in SPOTS:
		var t := sinking[i]
		var gone := clampf((t-SHAKE)/0.45,0,1)
		var dish := dishes[i]
		dish.position = spot(i)+(Vector2(sin(t*70),cos(t*61))*4 if t > 0 and gone < 1 else Vector2.ZERO)
		var tone := Color(0.5,0.58,0.6)
		if i in order:
			tone = Color(1.25,1.3,1.2) if t == 0 else Color(1.35,0.75,0.6)
		dish.modulate = dish.modulate.lerp(Color(tone,1.0-gone*(0.9 if flooded() else 0.35)),minf(1,dt*8))
