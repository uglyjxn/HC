extends Node2D

# DangerGround: Rangfolge, Verschmelzen, gleiche Fläche wie der Treffer, Aufräumen.
func enemy(hero: Hunter, at: Vector2) -> Revenant:
	var unit := preload("res://scenes/enemies/revenant.tscn").instantiate() as Revenant
	unit.data = (load("res://data/enemies/lehmgolem.tres") as EnemyData).duplicate()
	unit.position = at
	unit.target = hero
	add_child(unit)
	unit.set_physics_process(false)
	unit.timer = unit.data.warning*0.5
	return unit

func _ready() -> void:
	var hero := preload("res://scenes/player/player.tscn").instantiate() as Hunter
	add_child(hero)
	hero.set_physics_process(false)
	hero.position = Vector2(500,400)
	var close := enemy(hero,Vector2(540,400))
	var next := enemy(hero,Vector2(440,400))
	var far := enemy(hero,Vector2(1500,400))
	for unit: Revenant in [close,next,far]:
		unit.pattern.clear()
		unit.pattern.kind = "smash"
		unit.pattern.area(unit,unit.position,135)
	await get_tree().process_frame
	await get_tree().process_frame
	var grounds := get_children().filter(func(n: Node) -> bool: return n is DangerGround)
	assert(grounds.size() == 1)
	var ground := grounds[0] as DangerGround
	assert(ground.marks.map(func(m: DangerGround.Mark) -> bool: return m.loud) == [true,true,false])
	assert(is_equal_approx(DangerGround.progress(ground.marks[0]),0.5))
	# Zusammen so groß wie die Vereinigung, nichts doppelt gefüllt.
	var filled := 0.0
	for fill: Array in ground.fills:
		if fill[1]:
			filled += DangerGround.span(fill[0])
	var merged := Geometry2D.merge_polygons(ground.marks[0].parts[0],ground.marks[1].parts[0])
	assert(merged.size() == 1 and absf(filled-DangerGround.span(merged[0])) < 20)
	# Die gezeichnete Fläche deckt sich mit dem echten Treffer, auch als gedrehter Kegel.
	var cone := HitboxComponent.create(close,Vector2(1,1).normalized(),150,155,0,0,true)
	var solid: PackedVector2Array = (cone.get_child(0) as CollisionPolygon2D).polygon
	var shown := DangerGround.shapes(cone)[0]
	for i: int in 200:
		var at := cone.position+Vector2.from_angle(i*2.4)*(i%18)*10.0
		var hit := Geometry2D.is_point_in_polygon(cone.transform.affine_inverse()*at,solid)
		if absf(DangerGround.distance(cone,at)) > 4:
			assert(hit == Geometry2D.is_point_in_polygon(at,shown))
			assert(hit == (DangerGround.distance(cone,at) < 0))
	cone.free()
	# Schusslinien färben keine Fläche, Bahnen schon.
	far.pattern.clear()
	far.pattern.kind = "charge"
	far.pattern.ray(far,Vector2.LEFT,46)
	far.pattern.ray(far,Vector2.LEFT,5)
	await get_tree().process_frame
	await get_tree().process_frame
	assert(ground.marks.size() == 4 and ground.marks[2].parts.size() == 1 and ground.marks[3].parts.is_empty())
	# Viele gleichzeitig: Verschmelzen darf kein Bild kosten.
	for i: int in 16:
		close.pattern.area(close,Vector2(500,400)+Vector2.from_angle(i*TAU/16)*90,80+i*3)
	await get_tree().process_frame
	var from := Time.get_ticks_usec()
	ground.blend()
	var took := (Time.get_ticks_usec()-from)/1000.0
	from = Time.get_ticks_usec()
	ground._process(0.016)
	print("Verschmelzen von %d Warnungen: %.2f ms, danach je Bild %.3f ms" % [ground.marks.size(),took,(Time.get_ticks_usec()-from)/1000.0])
	for unit: Revenant in [close,next,far]:
		unit.pattern.clear()
	await get_tree().process_frame
	await get_tree().process_frame
	assert(ground.marks.is_empty() and ground.fills.is_empty() and ground.edges.is_empty())
	print("PASS: Warnungen")
	get_tree().quit()
