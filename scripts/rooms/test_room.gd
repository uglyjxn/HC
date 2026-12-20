extends Node2D

const PLAYER := preload("res://scenes/player/player.tscn")
const ENEMY := preload("res://scenes/enemies/revenant.tscn")
var paths := AStarGrid2D.new()
var hero: Hunter
var foe: Revenant

func _ready() -> void:
	RNG.reset()
	paths.region = Rect2i(0,0,80,45)
	paths.cell_size = Vector2(16,16)
	paths.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	paths.update()
	for rect: Rect2 in [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,54,570),Rect2(1226,80,54,570),Rect2(564,175,152,56),Rect2(564,499,152,56)]:
		for cell: Vector2i in grid_cells(rect.grow(16)):
			paths.set_point_solid(cell)
		var wall := StaticBody2D.new()
		wall.position = rect.get_center()
		var collider := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = rect.size
		collider.shape = shape
		wall.add_child(collider)
		add_child(wall)
		var art := Polygon2D.new()
		var half := rect.size/2
		art.polygon = PackedVector2Array([-half,Vector2(half.x,-half.y),half,Vector2(-half.x,half.y)])
		art.color = Color("30354a")
		wall.add_child(art)
		if rect.size.x > 100 and rect.size.y < 60:
			var top := art.duplicate() as Polygon2D
			top.position.y = -22
			top.color = Color("66617a")
			wall.add_child(top)
			art.color = Color("403b50")
	hero = PLAYER.instantiate()
	hero.position = $PlayerStart.position
	$Entities.add_child(hero)
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func respawn() -> void:
	await get_tree().create_timer(1.4, false).timeout
	if not is_inside_tree() or hero.health.current <= 0:
		return
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position if hero.position.x < 640 else $PlayerStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func grid_cells(bounds: Rect2) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for x: int in range(80):
		for y: int in range(45):
			if bounds.has_point(Vector2(x,y) * 16):
				cells.append(Vector2i(x,y))
	return cells

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("191d2b"))
	for i: int in range(-12, 24):
		for slope: int in [-1,1]:
			draw_line(Vector2(i*96,0), Vector2(i*96+slope*960,720), Color("282b3c"))
	for r: int in [100,109]:
		draw_circle(Vector2(640,365), r, Color("55483d"), false, 2)