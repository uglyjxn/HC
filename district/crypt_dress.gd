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
var curb: Array[Color] = [Color("5b5040"),Color("17110e"),Color("a3916c")]
var plain := "bonewall"
var deep := Color("0d0b12")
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
	var dark := ColorRect.new()
	dark.position = box.position-Vector2(350,550)
	dark.size = box.size+Vector2(700,1100)
	dark.color = deep
	dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dark.z_index = -5
	add_child(dark)
	hang_vaults()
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

# Unter jeder vorderen Kante hängt das Gewölbe des Stockwerks darunter.
func hang_vaults() -> void:
	for i: int in layout.outline.size():
		var a := layout.outline[i]
		var b := layout.outline[(i+1) % layout.outline.size()]
		if b.x >= a.x:
			continue
		var parts := maxi(1,roundi((a.x-b.x)/390))
		for j: int in parts:
			var step := (a-b)/parts
			var start := b+step*j
			var node := sprite("vault",start,Vector2(400,324),-2)
			node.centered = false
			node.transform = Transform2D(step/400.0,Vector2.DOWN,start)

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
	# Risse und Staub brechen die Platten auf.
	for i: int in 60:
		var p := box.position+Vector2(rng.randf(),rng.randf())*box.size
		if not Geometry2D.is_point_in_polygon(p,layout.outline):
			continue
		var line := PackedVector2Array([p])
		for j: int in 4:
			line.append(line[-1]+Vector2(rng.randf_range(-26,26),rng.randf_range(-16,16)))
		if i % 3 == 0:
			draw_polyline(line,Color("100b0980"),3,true)
		else:
			draw_circle(p,rng.randf_range(1.5,4),Color("cbb58a40"))
	draw_floor(tint)
	draw_curb()

# Bodenkreis der Sonderräume.
func draw_seal(at: Vector2, tint: Color) -> void:
	for ring: Array in [[250.0,10,Color("17100d")],[250.0,4,Color("9a8253")],[232.0,2,Color(tint,0.7)],[176.0,2,Color("9a825380")]]:
		draw_arc(at,ring[0],0,TAU,96,ring[2],ring[1],true)
	for i: int in 13:
		var ray := Vector2.from_angle(i*TAU/13-PI/2)
		draw_line(at+ray*178,at+ray*230,Color("9a825390"),2,true)
		draw_circle(at+ray*241,5,Color(tint,0.8))

# Die Gussform der dreizehnten Glocke, eingelassen in den Boden der Bosshalle.
func draw_foundry() -> void:
	var at := Vector2(800,620)
	draw_circle(at,470,Color("140c0a70"))
	for ring: Array in [[470.0,16],[372.0,9],[212.0,9]]:
		draw_arc(at,ring[0],0,TAU,128,Color("140c0a"),ring[1]+6,true)
		draw_arc(at,ring[0],0,TAU,128,Color("8d6a35"),ring[1]*0.6,true)
		draw_arc(at,ring[0]+2,0,TAU,128,Color("f0c878"),1.6,true)
	# Gussrinnen: noch heiß von der letzten Schmelze.
	for i: int in 13:
		var angle := i*TAU/13-PI/2
		var ray := Vector2.from_angle(angle)
		draw_line(at+ray*222,at+ray*362,Color("1b0f0a"),17,true)
		draw_line(at+ray*226,at+ray*358,Color("b8401466"),9,true)
		draw_line(at+ray*230,at+ray*354,Color("ff9a3aa0"),3,true)
		draw_set_transform(at+ray*421,angle+PI/2)
		var font := UiStyle.font("titel")
		draw_string(font,Vector2(-60,16),HOURS[i],HORIZONTAL_ALIGNMENT_CENTER,120,42,Color("ff8a4a") if i == 0 else Color("e6c27a"))
		draw_set_transform(Vector2.ZERO)
	draw_circle(at,196,Color("2a130b"))
	for step: int in 6:
		draw_circle(at,186-step*29,Color(1,0.36+step*0.07,0.08+step*0.03,0.1))
	# Umriss der Glocke, die hier entstand.
	var bell := PackedVector2Array()
	for point: Vector2 in [Vector2(-22,-140),Vector2(-62,-112),Vector2(-78,-40),Vector2(-88,34),Vector2(-124,88)]:
		bell.append(point)
	for i: int in range(4,-1,-1):
		bell.append(Vector2(-bell[i].x,bell[i].y))
	bell.append(bell[0])
	draw_polyline(at_all(bell,at),Color("1b0f0a"),14,true)
	draw_polyline(at_all(bell,at),Color("d9742a"),4,true)
	draw_arc(at+Vector2(0,96),20,0,PI,20,Color("d9742a"),4,true)

func at_all(points: PackedVector2Array, at: Vector2) -> PackedVector2Array:
	return Transform2D(0,at)*points

# Randsteine.
func draw_curb() -> void:
	for i: int in layout.outline.size():
		var a := layout.outline[i]
		var b := layout.outline[(i+1) % layout.outline.size()]
		var inward := a.direction_to(b).orthogonal()*-1
		var count := ceili(a.distance_to(b)/58)
		for j: int in count:
			var start := a.lerp(b,float(j)/count)
			var end := a.lerp(b,float(j+1)/count)
			var depth := inward*rng.randf_range(20,32)
			var strip := PackedVector2Array([start,end,end+depth,start+depth,start])
			draw_colored_polygon(strip,curb[0].darkened(rng.randf_range(0,0.22)))
			draw_polyline(strip,curb[1],2)
			draw_line(start+depth,end+depth,curb[2],1.7)
