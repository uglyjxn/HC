class_name Carve
# Kantiger Bausatz für alles, was der Raum selbst zeichnet: Randsteine, Klippen, Splitter, Kreise mit wenigen Ecken.

# Randsteine aus großen Blöcken mit Lichtkante. snow = Bilder, die auf manchen Steinen liegen.
static func curb(canvas: Node2D, outline: PackedVector2Array, rng: RandomNumberGenerator, tone: Color, ink: Color, light: Color, snow: Array = []) -> void:
	for i: int in outline.size():
		var a := outline[i]
		var b := outline[(i+1) % outline.size()]
		var along := a.direction_to(b)
		var inward := along.orthogonal()*-1
		var count := maxi(1,roundi(a.distance_to(b)/84))
		for j: int in count:
			var start := a.lerp(b,float(j)/count)
			var end := a.lerp(b,float(j+1)/count)
			var depth := rng.randf_range(30,40)
			quad(canvas,start,end,inward*(depth+3),ink)
			start += along*2+inward*3
			end += inward*3-along*2
			quad(canvas,start,end,inward*(depth-3),tone.darkened(rng.randf_range(0,0.2)))
			quad(canvas,start+inward*(depth-10),end+inward*(depth-10),inward*7,light)
			if not snow.is_empty() and rng.randf() < 0.4:
				var at := start.lerp(end,0.5)+inward*10
				canvas.draw_texture_rect(snow[j % snow.size()],Rect2(at-Vector2(38,26),Vector2(76,42)),false)

static func quad(canvas: Node2D, a: Vector2, b: Vector2, depth: Vector2, color: Color) -> void:
	canvas.draw_colored_polygon(PackedVector2Array([a,b,b+depth,a+depth]),color)

# Unter jeder vorderen Kante steht die Steinflanke des Stockwerks darunter, aufrecht wie die Wände.
static func flanks(parent: Node2D, art: Texture2D, outline: PackedVector2Array) -> void:
	for i: int in outline.size():
		var a := outline[i]
		var b := outline[(i+1) % outline.size()]
		if b.x >= a.x:
			continue
		var parts := maxi(1,roundi((a.x-b.x)/390))
		var step := (a-b)/parts
		for j: int in parts:
			var node := Sprite2D.new()
			node.texture = art
			node.centered = false
			node.z_index = -2
			node.transform = Transform2D(step/art.get_width(),Vector2(0,324.0/WorldView.PROJECTION/art.get_height()),b+step*j)
			parent.add_child(node)

static func ngon(at: Vector2, radius: float, corners: int, turn := 0.0) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i: int in corners:
		points.append(at+Vector2.from_angle(turn+TAU*i/corners)*radius)
	return points

# Ring mit Tuscherand.
static func hoop(canvas: Node2D, at: Vector2, radius: float, width: float, color: Color, ink := Color("0e0b16"), corners := 32) -> void:
	canvas.draw_arc(at,radius,0,TAU,corners,ink,width+8)
	canvas.draw_arc(at,radius,0,TAU,corners,color,width)

# Stern aus geteilten Strahlen, je eine helle und eine dunkle Hälfte.
static func star(canvas: Node2D, at: Vector2, radius: float, rays: int, light: Color, dark: Color, inner := 0.4, turn := -PI/2) -> void:
	for i: int in rays:
		var angle := turn+TAU*i/rays
		var tip := at+Vector2.from_angle(angle)*radius
		var half := PI/rays
		canvas.draw_colored_polygon(PackedVector2Array([at,tip,at+Vector2.from_angle(angle-half)*radius*inner]),light)
		canvas.draw_colored_polygon(PackedVector2Array([at,tip,at+Vector2.from_angle(angle+half)*radius*inner]),dark)

# Splitter: Raute aus zwei Flächen.
static func shard(canvas: Node2D, at: Vector2, axis: Vector2, width: float, light: Color, dark: Color) -> void:
	var side := axis.orthogonal().normalized()*width
	canvas.draw_colored_polygon(PackedVector2Array([at-axis,at+side,at+axis]),light)
	canvas.draw_colored_polygon(PackedVector2Array([at-axis,at-side,at+axis]),dark)
