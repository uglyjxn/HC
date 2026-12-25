class_name PaintedRoom
extends RoomLayout

# Raum aus einem fertig gemalten Bild. tools/atelier/scene.py rendert ihn in Blender und schreibt nach art/atelier/<name>/:
# raum.png (alles), v_*.png (Verdecker, liegen noch einmal über den Figuren), licht_*.png (Zugabe beim Flackern),
# lichtkarte.png (Farbe des Lichts am Boden, färbt die Figuren), tiefe.png (wo Nebel zieht), raum.json (Maße).
@export_dir var folder := ""
# Breite der Streifen, in die ein Verdecker zerfällt. Jeder sortiert sich an seiner eigenen Vorderkante,
# darum stimmt die Reihenfolge auch neben schräg stehenden Dingen.
const STRIP := 24
const FADED := 0.4
const SWAY := {"teal": [0.40,5.3], "amber": [0.55,6.1], "fenster": [0.30,0.7], "lohn": [0.55,1.6]}
const FLAME := {"teal": [Color("1fd98a"),Color("e6fff0")], "amber": [Color("ff7a26"),Color("fff2c4")]}
var info := {}
var feet: Array[PackedVector2Array] = []
var covers: Array[Dictionary] = []
var glows := {}
var halos: Array[CourtGlow] = []
var shadows: Node2D
var lightmap: Image
var time := 0.0
var viewer: Node2D

func _ready() -> void:
	y_sort_enabled = true
	add_to_group(&"room_layout")
	set_meta("painted",true)
	info = JSON.parse_string(FileAccess.get_file_as_string(folder+"/raum.json"))
	var plate := sprite("raum",-10)
	plate.scale = pixel()
	add_child(plate)
	for id: String in SWAY:
		var glow := sprite("licht_"+id,-9)
		glow.scale = pixel()*2.0
		glow.material = CourtGlow.shared_material()
		add_child(glow)
		glows[id] = glow
	add_mist()
	for i: int in outline.size():
		var guard := edge_guard(outline[i],outline[(i+1) % outline.size()])
		if i in wall_edges:
			guard.collision_layer = 1 | AbyssPit.LAYER
		add_child(guard)
	for item: Dictionary in info.props:
		add_cover(item)
	for item: Array in info.flames:
		add_flame(item)
	for item: Dictionary in info.shafts:
		add_shaft(item)
	for item: Array in info.halos:
		var halo := CourtGlow.new()
		halo.position = Vector2(item[0],item[1])
		halo.radius = item[2]
		halo.tint = Color(Color(item[3] as String),0.34)
		halo.upright = true
		halo.z_index = 5
		add_child(halo)
		halos.append(halo)
	var shade := Node2D.new()
	shade.z_index = -5
	shade.draw.connect(draw_shadows.bind(shade))
	add_child(shade)
	shadows = shade
	lightmap = (load(folder+"/lichtkarte.png") as Texture2D).get_image()
	if lightmap.is_compressed():
		lightmap.decompress()

# Ein Bildpunkt des Raumbilds in Weltpixeln.
func pixel() -> Vector2:
	return Vector2(1.0,1.0/WorldView.PROJECTION)/float(info.ppu)

func start() -> Vector2:
	return Vector2(info.origin[0],info.origin[1])

func sprite(file: String, layer: int) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = load("%s/%s.png" % [folder,file])
	node.centered = false
	node.position = start()
	node.z_index = layer
	return node

static func points(raw: Array) -> PackedVector2Array:
	var result := PackedVector2Array()
	for p: Array in raw:
		result.append(Vector2(p[0],p[1]))
	return result

# Vorderste Bodenkante eines Grundrisses an der Stelle x.
static func front(foot: PackedVector2Array, x: float) -> float:
	var left := INF
	var right := -INF
	for p: Vector2 in foot:
		left = minf(left,p.x)
		right = maxf(right,p.x)
	x = clampf(x,left+0.5,right-0.5)
	var best := -INF
	for i: int in foot.size():
		var a := foot[i]
		var b := foot[(i+1) % foot.size()]
		if minf(a.x,b.x) <= x and maxf(a.x,b.x) >= x and absf(a.x-b.x) > 0.01:
			best = maxf(best,lerpf(a.y,b.y,(x-a.x)/(b.x-a.x)))
	return best

func add_cover(item: Dictionary) -> void:
	var foot := points(item.foot)
	if item.solid:
		feet.append(foot)
		var body := StaticBody2D.new()
		body.collision_layer = 1
		body.collision_mask = 0
		var shape := CollisionPolygon2D.new()
		shape.polygon = foot
		body.add_child(shape)
		add_child(body)
	var art: Texture2D = load("%s/v_%s.png" % [folder,item.name])
	var size := art.get_size()
	var corner := start()+Vector2(item.at[0],item.at[1])*pixel()
	var group: Array[Sprite2D] = []
	var x := 0.0
	while x < size.x:
		var strip := Sprite2D.new()
		strip.texture = art
		strip.centered = false
		strip.region_enabled = true
		strip.region_rect = Rect2(x,0,minf(STRIP,size.x-x),size.y)
		strip.scale = pixel()
		var left := corner.x+x*pixel().x
		var line := front(foot,left+STRIP*0.5*pixel().x)
		strip.position = Vector2(left,line)
		strip.offset = Vector2(0,(corner.y-line)/pixel().y)
		add_child(strip)
		group.append(strip)
		x += STRIP
	covers.append({"strips":group,"box":Rect2(corner,size*pixel()),"foot":foot,"alpha":1.0})

func add_flame(item: Array) -> void:
	var flame := PaintedFlame.new()
	flame.position = Vector2(item[0],item[1])
	flame.height = item[2]
	flame.colors = FLAME[item[3]]
	add_child(flame)

func add_shaft(item: Dictionary) -> void:
	var shaft := PaintedShaft.new()
	shaft.tint = Color("8f6bff") if item.hue == "violet" else Color("ff9d4f")
	for ray: Array in item.rays:
		shaft.rays.append(points(ray))
	shaft.z_index = 6
	add_child(shaft)

func add_mist() -> void:
	var mist := sprite("tiefe",-8)
	mist.scale = pixel()*4.0
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://district/mist.gdshader")
	mist.material = paint
	add_child(mist)

func walkable(point: Vector2, inner: Array[PackedVector2Array], holes: Array[PackedVector2Array], props: Array[CourtProp], blocks: Array[Rect2]) -> bool:
	for foot: PackedVector2Array in feet:
		for grown: PackedVector2Array in Geometry2D.offset_polygon(foot,CLEARANCE):
			if Geometry2D.is_point_in_polygon(point,grown):
				return false
	return super(point,inner,holes,props,blocks)

# Licht am Boden unter einer Figur, 0 bis 1 je Kanal.
func light_at(point: Vector2) -> Color:
	var spot := (point-start())/pixel()/9.0
	return lightmap.get_pixel(clampi(int(spot.x),0,lightmap.get_width()-1),clampi(int(spot.y),0,lightmap.get_height()-1))

# Schlagschatten wie mit dem Pinsel: weg vom hellsten Licht in der Nähe, lang wo das Licht steil abfällt.
const SHADE: Array[Vector2] = [Vector2(0,13),Vector2(0.14,17),Vector2(0.32,13),Vector2(0.5,19),Vector2(0.64,17),Vector2(0.71,7),Vector2(0.76,15),Vector2(0.8,14),Vector2(0.88,8),Vector2(1.0,3)]

func draw_shadows(canvas: Node2D) -> void:
	if not is_instance_valid(viewer):
		return
	for actor: Node in viewer.get_parent().get_children():
		if not actor is Fighter or not (actor as Fighter).visible:
			continue
		var at: Vector2 = (actor as Node2D).global_position
		var slope := Vector2.ZERO
		for i: int in 8:
			var way := Vector2.from_angle(TAU*i/8)
			slope += way*(light_at(at+way*70).get_luminance()+light_at(at+way*150).get_luminance())
		if slope.length() < 0.02:
			continue
		var along := -slope.normalized()
		var side := along.orthogonal()
		var length := 70.0+90.0*minf(slope.length()*1.4,1.0)
		var left := PackedVector2Array()
		var right := PackedVector2Array()
		for step: Vector2 in SHADE:
			left.append(at+along*length*step.x+side*step.y)
			right.append(at+along*length*step.x-side*step.y)
		right.reverse()
		left.append_array(right)
		canvas.draw_colored_polygon(left,Color(0.008,0.01,0.02,0.72))

# Figuren nehmen die Farbe des Lichts an, in dem sie stehen, bleiben aber immer lesbar.
func tint(actor: Node2D, delta: float) -> void:
	var light := light_at(actor.global_position)
	var goal := Color(0.62+light.r*0.75,0.62+light.g*0.62,0.66+light.b*0.72)
	for node: Node in actor.get_children():
		if node is HunterSprite or node is EnemySprite:
			node.self_modulate = (node.self_modulate as Color).lerp(goal,minf(1.0,delta*6.0))

func _process(delta: float) -> void:
	time += delta
	if viewer == null and get_parent() is OldTown:
		viewer = (get_parent() as OldTown).hero
	for id: String in glows:
		var pace: float = SWAY[id][1]
		var wave := 0.5+0.5*sin(time*pace)*0.55+0.5*sin(time*pace*2.3+1.7)*0.3+0.5*sin(time*pace*5.1+0.4)*0.15
		glows[id].modulate.a = SWAY[id][0]*clampf(wave,0.0,1.0)
	for i: int in halos.size():
		var pace: float = info.halos[i][4]
		halos[i].modulate.a = 0.26+0.08*sin(time*pace)+0.04*sin(time*pace*2.7)
	shadows.queue_redraw()
	if is_instance_valid(viewer):
		for cover: Dictionary in covers:
			var spot := viewer.global_position
			var behind: bool = (cover.box as Rect2).has_point(spot-Vector2(0,70)) and spot.y < front(cover.foot,spot.x)
			cover.alpha = move_toward(cover.alpha,FADED if behind else 1.0,delta*3.0)
			for strip: Sprite2D in cover.strips:
				strip.modulate.a = cover.alpha
		for actor: Node in viewer.get_parent().get_children():
			if actor is Fighter:
				tint(actor,delta)

# Kamerabereich: oben die hohe Rückwand, unten die Pfeiler in der Tiefe.
func camera_bounds() -> Rect2:
	var box := area()
	return Rect2(box.position-Vector2(110,640),box.size+Vector2(220,1090))
