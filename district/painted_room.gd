class_name PaintedRoom
extends RoomLayout

# Raum aus einem fertig gemalten Bild. tools/atelier/room.py rendert ihn in Blender und schreibt nach art/raeume/<gebiet>/<raum>/:
# raum.webp (alles), v_*.webp (Verdecker, liegen noch einmal über den Figuren), licht_*.webp (Zugabe beim Flackern und
# je Tor), lichtkarte.png (Farbe des Lichts am Boden, färbt die Figuren), tiefe.png (wo Nebel zieht), raum.json (Maße).
@export_dir var folder := ""
# Breite der Streifen, in die ein Verdecker zerfällt. Jeder sortiert sich an seiner eigenen Vorderkante,
# darum stimmt die Reihenfolge auch neben schräg stehenden Dingen.
const STRIP := 24
const FADED := 0.4
# Stärke und Tempo des Flackerns je Lichtgruppe.
const SWAY := {"A": [0.42,5.3], "B": [0.5,6.1], "fenster": [0.30,0.7]}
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
	set_meta("district",{"catacombs": "crypt_", "sewers": "siel_"}.get(info.region,"")+scene_file_path.get_file().get_basename())
	channel = get_node_or_null("Channel") as SluiceChannel
	if scene_file_path.ends_with("/basin.tscn"):
		saucers = SaucerField.new()
		add_child(saucers)
	var plate := sprite(plate_file(),-10)
	plate.scale = pixel()
	add_child(plate)
	# Vor den Untertassen und dem Wasser, damit die auf dem Boden liegen.
	move_child(plate,0)
	for item: Dictionary in info.glows:
		var glow := sprite("licht_%s.webp" % item.name,-7)
		glow.scale = pixel()*2.0
		glow.position += Vector2(item.at[0],item.at[1])*pixel()
		glow.material = CourtGlow.shared_material()
		glow.modulate.a = 0.0
		add_child(glow)
		glows[item.name] = glow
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
	var air := PaintedAir.new()
	air.region = info.region
	add_child(air)
	var shade := Node2D.new()
	shade.z_index = -5
	shade.draw.connect(draw_shadows.bind(shade))
	add_child(shade)
	shadows = shade
	lightmap = (load(folder+"/lichtkarte.png") as Texture2D).get_image()
	if lightmap.is_compressed():
		lightmap.decompress()

# Bild, auf dem der ganze Raum steht.
func plate_file() -> String:
	return "raum.webp"

# Ein Bildpunkt des Raumbilds in Weltpixeln.
func pixel() -> Vector2:
	return Vector2(1.0,1.0/WorldView.PROJECTION)/float(info.ppu)

func start() -> Vector2:
	return Vector2(info.origin[0],info.origin[1])

func sprite(file: String, layer: int) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = load(folder+"/"+file)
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
	# Was sperrt, ist etwas kleiner als das Bild, damit man an Ecken nicht hängen bleibt. Kleinkram sperrt nicht.
	var solid := points(item.get("body",item.foot))
	if item.solid and not solid.is_empty():
		feet.append(solid)
		var body := StaticBody2D.new()
		body.collision_layer = 1
		body.collision_mask = 0
		var shape := CollisionPolygon2D.new()
		shape.polygon = solid
		body.add_child(shape)
		body.name = "Fuss_"+item.name
		add_child(body)
	var art: Texture2D = load("%s/v_%s.webp" % [folder,item.name])
	var size := art.get_size()
	var corner := start()+Vector2(item.at[0],item.at[1])*pixel()
	if item.flat:
		# Stege liegen auf dem Boden über dem Wasser, Figuren laufen darüber.
		var deck := sprite("v_%s.webp" % item.name,-8)
		deck.position = corner
		deck.scale = pixel()
		add_child(deck)
		return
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
	covers.append({"name":item.name,"strips":group,"box":Rect2(corner,size*pixel()),"foot":foot,"alpha":1.0})

func add_flame(item: Array) -> void:
	var flame := PaintedFlame.new()
	flame.position = Vector2(item[0],item[1])
	flame.height = item[2]
	var tone := Color(item[3] as String)
	flame.colors = [tone,tone.lerp(Color.WHITE,0.82)]
	flame.size *= float(item[4])
	add_child(flame)

func add_shaft(item: Dictionary) -> void:
	var shaft := PaintedShaft.new()
	shaft.tint = Color(item.hue as String)
	for ray: Array in item.rays:
		shaft.rays.append(points(ray))
	shaft.z_index = 6
	add_child(shaft)

func add_mist() -> void:
	var mist := sprite("tiefe.png",-8)
	mist.scale = pixel()*4.0
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://district/mist.gdshader")
	mist.material = paint
	add_child(mist)

func obstacles() -> Array[PackedVector2Array]:
	var result := super()
	for foot: PackedVector2Array in feet:
		result.append_array(Geometry2D.offset_polygon(foot,CLEARANCE))
	return result

# Licht am Boden unter einer Figur, 0 bis 1 je Kanal.
func light_at(point: Vector2) -> Color:
	var spot := (point-start())/pixel()/9.0
	return lightmap.get_pixel(clampi(int(spot.x),0,lightmap.get_width()-1),clampi(int(spot.y),0,lightmap.get_height()-1))

# Schlagschatten wie mit dem Pinsel: weg vom hellsten Licht in der Nähe, lang wo das Licht steil abfällt.
const SHADE: Array[Vector2] = [Vector2(0,13),Vector2(0.14,17),Vector2(0.32,13),Vector2(0.5,19),Vector2(0.64,17),Vector2(0.71,7),Vector2(0.76,15),Vector2(0.8,14),Vector2(0.88,8),Vector2(1.0,3)]

func draw_shadows(canvas: Node2D) -> void:
	if not is_instance_valid(viewer):
		return
	var holes := pits()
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
		for part: PackedVector2Array in on_floor(left,holes):
			# Ausgefranste Schnittstücke kann Godot nicht zerlegen, die fallen weg.
			if not Geometry2D.triangulate_polygon(part).is_empty():
				canvas.draw_colored_polygon(part,Color(0.008,0.01,0.02,0.72))

# Schatten enden an der Bruchkante und am Rand der Schächte, darunter ist Leere.
func on_floor(shape: PackedVector2Array, holes: Array[AbyssPit]) -> Array[PackedVector2Array]:
	var parts: Array[PackedVector2Array] = Geometry2D.intersect_polygons(shape,outline)
	for pit: AbyssPit in holes:
		var hole := Transform2D(0,pit.position)*pit.outline
		var rest: Array[PackedVector2Array] = []
		for part: PackedVector2Array in parts:
			rest.append_array(Geometry2D.clip_polygons(part,hole))
		parts = rest
	return parts

# Figuren nehmen die Farbe des Lichts an, in dem sie stehen, bleiben aber immer lesbar.
func tint(actor: Node2D, delta: float) -> void:
	var light := light_at(actor.global_position)
	var goal := Color(0.62+light.r*0.75,0.62+light.g*0.62,0.66+light.b*0.72)
	for node: Node in actor.get_children():
		if node is HunterSprite or node is EnemySprite:
			# Elias behält mehr von seinen eigenen Farben, damit er im bunten Licht sofort zu finden ist.
			var own := goal.lerp(Color(1.06,1.06,1.06),0.6) if node is HunterSprite else goal
			node.self_modulate = (node.self_modulate as Color).lerp(own,minf(1.0,delta*6.0))

func _process(delta: float) -> void:
	time += delta
	if viewer == null and get_parent() is OldTown:
		viewer = (get_parent() as OldTown).hero
	for id: String in SWAY:
		if glows.has(id):
			var pace: float = SWAY[id][1]
			var wave := 0.5+0.5*sin(time*pace)*0.55+0.5*sin(time*pace*2.3+1.7)*0.3+0.5*sin(time*pace*5.1+0.4)*0.15
			glows[id].modulate.a = SWAY[id][0]*clampf(wave,0.0,1.0)
	light_doors(delta)
	for i: int in halos.size():
		halos[i].modulate.a = 0.26+0.08*sin(time*5.3+i*1.9)+0.04*sin(time*14.3+i)
	shadows.queue_redraw()
	if is_instance_valid(viewer):
		for cover: Dictionary in covers:
			var spot := viewer.global_position
			var behind: bool = (cover.box as Rect2).has_point(spot-Vector2(0,70)) and spot.y < front(cover.foot,spot.x)
			var alpha := move_toward(cover.alpha,FADED if behind else 1.0,delta*3.0)
			if alpha == cover.alpha:
				continue
			cover.alpha = alpha
			for strip: Sprite2D in cover.strips:
				strip.modulate.a = cover.alpha
		for actor: Node in viewer.get_parent().get_children():
			if actor is Fighter:
				tint(actor,delta)

# Offene Tore leuchten in den Raum, gesperrte bleiben dunkel.
func light_doors(delta: float) -> void:
	for i: int in 3:
		var glow: Sprite2D = glows.get("tor%d" % i)
		if glow == null:
			continue
		var goal := 0.0
		if not get_parent() is OldTown:
			goal = 0.86+0.14*sin(time*1.6+i)
		elif viewer:
			for door: TownDoor in (get_parent() as OldTown).doors:
				if door.unlocked and door.position.distance_to((get_node("Door%d" % i) as Node2D).position) < 5:
					goal = 0.86+0.14*sin(time*1.6+i)
		glow.modulate.a = move_toward(glow.modulate.a,goal,delta*1.2)

# Kamerabereich: oben die hohe Rückwand, unten die Pfeiler in der Tiefe.
func camera_bounds() -> Rect2:
	var box := area()
	return Rect2(box.position-Vector2(110,640),box.size+Vector2(220,880))
