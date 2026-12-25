extends Node2D
# Ausstattung der Katakomben: Gewölbe unter den Kanten, Deckung, Kleinkram, Licht und die Gussgrube.
var folder := "res://assets/crypt/"
var glows := {"ossuary": "ff9a3c", "candles": "ffb04a", "cistern": "4fd9c4", "canons": "ff9a3c", "mill": "9fd06a", "cellar": "ff8a4a", "roots": "4fd9a4", "belfry": "ffb04a", "archive": "c39bff", "chasm": "5fb4ff", "foundry": "ff6a1e", "nest": "9fd06a", "rest": "ffb868", "shop": "ffb868", "event": "c39bff", "treasure": "ffd36a"}
# Welches Bild ein Deckungsblock trägt. Fehlt der Raum, stehen dort Schädelmauern.
var covers := {"candles": ["pillar"], "cistern": ["pillar"], "canons": ["bishop","bishop","bonewall"], "ossuary": ["bonewall","castoff"], "mill": ["mill"], "cellar": ["casks"], "roots": ["roots"], "belfry": ["castoff"], "archive": ["archive","archive","archive","bonewall"], "chasm": ["pillar","bonewall"]}
var litter := ["bones","urns","wax","bones","wax"]
# Die Uhr der Gussgrube hat dreizehn Stunden.
const HOURS: Array[String] = ["XIII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"]
# Gedämpfter Kleinkram und Randsteine.
var muted := Color("a89c90")
var curb: Array[Color] = [Color("6c5844"),Color("170f14"),Color("b89c6c")]
var plain := "bonewall"
var layout: RoomLayout
var key := ""
var rng := RandomNumberGenerator.new()

func sprite(id: String, at: Vector2, size: Vector2, layer: int) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = load(folder+id+".png")
	node.position = at
	node.z_index = layer
	node.scale = size/node.texture.get_size()
	add_child(node)
	return node

func light(at: Vector2, radius: float, tint: Color) -> void:
	var glow := CourtGlow.new()
	glow.radius = radius
	glow.position = at
	glow.tint = tint
	glow.z_index = 4
	add_child(glow)

func _ready() -> void:
	layout = get_parent() as RoomLayout
	key = layout.scene_file_path.get_file().get_basename()
	reseed()
	z_index = -10
	var box := layout.area()
	var below := preload("res://district/depths.gd").new()
	below.area = box
	below.kind = layout.region()
	below.z_index = -5
	add_child(below)
	Carve.flanks(self,load(folder+"vault.png"),layout.outline)
	var tint := Color(glows[key])
	var blocks: Array = covers.get(key,[plain])
	var count := 0
	for node: Node in layout.get_children():
		if node is CourtBlock:
			node.set_meta("cover",load(folder+blocks[count % blocks.size()]+".png"))
			node.queue_redraw()
			count += 1
		elif node is CourtProp and node.lantern:
			light(node.position,400,Color(tint,0.2))
	for pit: AbyssPit in layout.pits():
		var middle := Vector2.ZERO
		for point: Vector2 in pit.outline:
			middle += point/pit.outline.size()
		# Der Schachtrand ist sonst violett wie das Pflaster oben.
		pit.modulate = Color(1.12,1.0,0.76)
		light(pit.position+middle,330,Color(tint,0.26))
	accent(tint)
	scatter()

func accent(tint: Color) -> void:
	if key == "foundry":
		light(Vector2(800,620),620,Color(tint,0.34))

func draw_floor(tint: Color) -> void:
	if key == "foundry":
		draw_foundry()
	elif key in ["rest","shop","event","treasure","nest"]:
		draw_seal(Vector2(640,350),tint)

func reseed() -> void:
	rng.seed = int(RunManager.run_seed) ^ key.hash() ^ (RunManager.current.depth+100)

# Knochen, Urnen und Kerzenstummel an den Rändern, gedämpft, damit nichts wie Beute wirkt.
func scatter() -> void:
	var inner := Geometry2D.offset_polygon(layout.outline,-75)
	if inner.is_empty():
		return
	var marks: Array[Vector2] = []
	for child: Node in layout.get_children():
		if child is Marker2D or child is CourtProp or child is CourtBlock:
			marks.append((child as Node2D).position)
	var box := layout.area()
	var placed := 0
	for attempt: int in 60:
		if placed >= 9 or layout.saucers:
			return
		var at := box.position+Vector2(rng.randf(),rng.randf())*box.size
		if not Geometry2D.is_point_in_polygon(at,inner[0]) or marks.any(func(p: Vector2) -> bool: return p.distance_to(at) < 150):
			continue
		if layout.pits().any(func(pit: AbyssPit) -> bool: return Geometry2D.offset_polygon(pit.outline,90).any(func(shape: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(at-pit.position,shape))):
			continue
		if layout.channel and absf(at.y-layout.channel.middle(at.x).y) < layout.channel.width*0.5+70:
			continue
		marks.append(at)
		var piece := sprite(litter[placed % litter.size()],at,Vector2(168,121)*rng.randf_range(0.8,1.05),2)
		piece.modulate = muted
		piece.flip_h = rng.randf() < 0.5
		placed += 1

func _draw() -> void:
	reseed()
	var tint := Color(glows[key])
	draw_colored_polygon(layout.outline,Color(tint.darkened(0.7),0.22))
	var box := layout.area()
	# Splitter am Boden, einzeln und klein.
	for i: int in 40:
		var p := box.position+Vector2(rng.randf(),rng.randf())*box.size
		if Geometry2D.is_point_in_polygon(p,layout.outline):
			Carve.shard(self,p,Vector2.from_angle(rng.randf()*TAU)*rng.randf_range(4,10),rng.randf_range(2,4.5),curb[2],curb[1])
	draw_floor(tint)
	Carve.curb(self,layout.outline,rng,curb[0],curb[1],curb[2])

# Bodenkreis der Sonderräume.
func draw_seal(at: Vector2, tint: Color) -> void:
	draw_colored_polygon(Carve.ngon(at,258,32),curb[1])
	draw_colored_polygon(Carve.ngon(at,250,32),curb[2])
	draw_colored_polygon(Carve.ngon(at,238,32),curb[1])
	draw_colored_polygon(Carve.ngon(at,232,32),curb[0].darkened(0.45))
	Carve.star(self,at,176,13,curb[0].lightened(0.08),curb[0].darkened(0.35),0.5)
	Carve.hoop(self,at,180,6,curb[2],curb[1])
	Carve.star(self,at,108,13,tint.darkened(0.25),tint.darkened(0.65),0.45,-PI/2+PI/13)
	for i: int in 13:
		var ray := Vector2.from_angle(i*TAU/13-PI/2)
		Carve.shard(self,at+ray*207,ray*15,8,tint,tint.darkened(0.5))
	draw_colored_polygon(Carve.ngon(at,34,8),curb[1])
	draw_colored_polygon(Carve.ngon(at,26,8),curb[2])

# Die Gussform der dreizehnten Glocke, eingelassen in den Boden der Bosshalle.
func draw_foundry() -> void:
	var at := Vector2(800,620)
	draw_colored_polygon(Carve.ngon(at,478,40),Color("120a0a"))
	draw_colored_polygon(Carve.ngon(at,462,40),Color("35201c"))
	Carve.star(self,at,368,13,Color("4a2c22"),Color("241414"),0.62,-PI/2+PI/13)
	for ring: Array in [[470.0,12],[372.0,8],[212.0,8]]:
		Carve.hoop(self,at,ring[0],ring[1],Color("b8803c"),Color("120a0a"),40)
	# Gussrinnen: noch heiß von der letzten Schmelze.
	for i: int in 13:
		var angle := i*TAU/13-PI/2
		var ray := Vector2.from_angle(angle)
		Carve.shard(self,at+ray*292,ray*74,15,Color("120a0a"),Color("120a0a"))
		Carve.shard(self,at+ray*292,ray*66,10,Color("ff8c2c"),Color("b03414"))
		Carve.shard(self,at+ray*292,ray*42,4,Color("ffe08c"),Color("ffb04c"))
		draw_set_transform(at+ray*421,angle+PI/2)
		var font := UiStyle.font("titel")
		draw_string(font,Vector2(-60,16),HOURS[i],HORIZONTAL_ALIGNMENT_CENTER,120,42,Color("ff8a4a") if i == 0 else Color("e6c27a"))
		draw_set_transform(Vector2.ZERO)
	draw_colored_polygon(Carve.ngon(at,196,26),Color("2a120e"))
	for step: Array in [[178,"5c1c10"],[140,"8c2c12"],[98,"c04c18"]]:
		draw_colored_polygon(Carve.ngon(at,step[0],15,step[0]*0.1),Color(step[1]))
	# Umriss der Glocke, die hier entstand.
	var bell := PackedVector2Array()
	for point: Vector2 in [Vector2(-22,-140),Vector2(-62,-112),Vector2(-78,-40),Vector2(-88,34),Vector2(-124,88)]:
		bell.append(point)
	for i: int in range(4,-1,-1):
		bell.append(Vector2(-bell[i].x,bell[i].y))
	bell.append(bell[0])
	draw_polyline(at_all(bell,at),Color("1b0a0a"),20)
	draw_polyline(at_all(bell,at),Color("ffc060"),6)
	draw_arc(at+Vector2(0,96),20,0,PI,6,Color("ffc060"),6)

func at_all(points: PackedVector2Array, at: Vector2) -> PackedVector2Array:
	return Transform2D(0,at)*points
