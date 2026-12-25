extends Node2D
# Welches Bild jeder Deckungsblock der neueren Kampfräume trägt, der Reihe nach.
const COVERS := {"fountain":["books","market"],"gallows":["gallows","alley","ruin"],"brewery":["kegs","kegs","alley","kegs","alley"],"timber":["timber"],"bridge":["ruin","alley","ruin"],"stage":["puppets","market","alley"]}
var layout: RoomLayout
var key: String
var rng := RandomNumberGenerator.new()
var tex := {}
const TINT := {"alley":"15324c74","market":"692f1c52","churchyard":"0a453f69","fountain":"0f4a5c5c","gallows":"4a162452","brewery":"6e3f164a","timber":"4d3a1c4c","bridge":"1b3a6a66","stage":"51205a5c","graveyard":"0c554f77","cathedral_gate":"50133188","shop":"75372350","rest":"0c465f67","event":"46184f73","treasure":"5e421751"}

func sprite(id:String,at:Vector2,size:Vector2,layer:int,center:=true) -> Sprite2D:
	var node := Sprite2D.new()
	node.texture = load("res://"+id+".png")
	node.position = at
	node.centered = center
	node.z_index = layer
	node.scale = size/node.texture.get_size()
	add_child(node)
	return node

func _ready() -> void:
	layout = get_parent() as RoomLayout
	key = layout.scene_file_path.get_file().get_basename()
	rng.seed = int(RunManager.run_seed) ^ key.hash() ^ RunManager.current.depth
	z_index = -10
	var box := layout.area()
	var below := preload("res://district/depths.gd").new()
	below.area = box
	below.z_index = -5
	add_child(below)
	Carve.flanks(self,preload("res://art/vault400.png"),layout.outline)
	if key=="rest" or key=="shop":
		for x in [404,882]:
			sprite("district/"+("books" if key=="shop" else "grave"),Vector2(x,-85),Vector2(149,211),8)
	if key=="cathedral_gate":
		for x in [393,893]:sprite("district/canopy",Vector2(x,-182),Vector2(280,409),8)
	var traces := {
		"alley":[["wreck",421,1087],["glass",165,750],["tracks",530,788],["watch",612,760]],
		"market":[["wreck",430,1260],["letters",960,1210],["glass",1124,491]],
		"churchyard":[["watch",346,757],["tracks",346,867],["glass",753,820]],
		"fountain":[["letters",560,560],["watch",1010,1130],["tracks",330,700]],
		"gallows":[["tracks",690,1180],["letters",1010,420],["glass",1560,700]],
		"brewery":[["glass",860,560],["wreck",330,760],["tracks",980,960]],
		"timber":[["wreck",1240,640],["tracks",640,640],["watch",860,1270]],
		"bridge":[["glass",880,330],["tracks",300,740],["letters",1720,760]],
		"stage":[["letters",1080,660],["tracks",250,960],["glass",1420,620]],
		"graveyard":[["tracks",347,502],["watch",935,517]],
		"cathedral_gate":[["glass",383,237],["letters",952,404]],
		"event":[["letters",413,230],["watch",799,492]],
		"treasure":[["watch",942,387],["letters",330,510]],
		"rest":[["glass",339,194],["watch",916,398]],
		"shop":[["letters",352,354],["wreck",1085,433]]
	}
	# Kleinkram am Boden bleibt gedämpft, damit er nicht wie Beute wirkt.
	for item:Array in traces[key]:
		var ratio := .53 if item[0]=="watch" else .85
		sprite("district/"+str(item[0]),Vector2(item[1],item[2]),Vector2(208,150)*ratio,2).modulate=Color("a2a6c0")
	var rug := key if key in ["shop","event","treasure","rest","graveyard","cathedral_gate"] else ""
	if RunManager.current.kind in ["elite","curse"]:rug=RunManager.current.kind
	if rug!="":
		var hall := rug==key
		var at: Vector2 = Vector2(640,415) if hall else (Vector2(350,825) if key=="alley" else (layout.get_node("Lamp").position if key in COVERS else Vector2(850,413)))
		sprite("district/rug_"+rug,at,Vector2(1120,830) if hall else Vector2(770,570),1)
	var covered := 0
	for n in layout.get_children():
		if n is CourtBlock and key in COVERS:
			var pictures: Array = COVERS[key]
			n.set_meta("cover",load("res://district/"+pictures[covered % pictures.size()]+".png"))
			n.queue_redraw()
			covered += 1
		elif n is CourtBlock:
			var what := "grave" if key=="churchyard" else key
			if n.name in [&"Block0",&"Block3"]:
				what = {"alley":"ruin","market":"books","churchyard":"ossuary"}[key]
			n.set_meta("cover",load("res://district/"+what+".png"))
			n.queue_redraw()
		if n is CourtProp and n.lantern:
			var glow := CourtGlow.new()
			glow.radius=400
			glow.position=n.position
			glow.tint = Color("51f6bc38") if key in ["churchyard","graveyard"] else Color("ea7f4e27")
			glow.z_index=4
			add_child(glow)
	for i in 3:
		for id:String in ["snow","pool"]:
			tex[id+str(i)] = load("res://district/"+id+str(i)+".png")

func _draw() -> void:
	rng.seed = int(RunManager.run_seed) ^ key.hash() ^ RunManager.current.depth
	draw_colored_polygon(layout.outline, Color(TINT[key]))
	var bounds := layout.area()
	for i in 70:
		var p := bounds.position+Vector2(rng.randf(),rng.randf())*bounds.size
		if not Geometry2D.is_point_in_polygon(p,layout.outline):continue
		var size := Vector2(150,86)*rng.randf_range(.6,1.35)
		if i%4==0 and Geometry2D.is_point_in_polygon(p+size,layout.outline):
			draw_texture_rect(tex["pool"+str(i%3)],Rect2(p,size),false,Color(1,1,1,.8))
		elif i%4==2 and key in ["market","alley","brewery","timber","stage"]:
			for j in 5:
				var pos := p+Vector2(rng.randf_range(-24,24),rng.randf_range(-20,20))
				Carve.shard(self,pos,Vector2(rng.randf_range(8,17),rng.randf_range(-9,3)),2.4,Color("b48c5c"),Color("5c4040"))
		elif i%4==2 and key in ["churchyard","graveyard"]:
			for j in 5:
				var pos := p+Vector2(rng.randf_range(-24,24),rng.randf_range(-18,18))
				Carve.shard(self,pos,Vector2.from_angle(rng.randf()*TAU)*rng.randf_range(7,15),4.5,Color("4c9c80"),Color("1f5450"))
	if key=="treasure":
		for j in 210:
			var pos := Vector2(640,350)+Vector2.from_angle(j*2.39)*rng.randf_range(225,345)
			if not Geometry2D.is_point_in_polygon(pos,layout.outline):continue
			draw_colored_polygon(Carve.ngon(pos,9,8),Color("1c1022"))
			draw_colored_polygon(Carve.ngon(pos-Vector2(0,1),6.5,8),Color("b87830"))
			draw_colored_polygon(Carve.ngon(pos-Vector2(1,3),4.5,6),Color("ffd060"))
	if key=="event":
		for j in 26:
			var pos := Vector2(640,338)+Vector2.from_angle(j*2.39)*rng.randf_range(230,390)
			if not Geometry2D.is_point_in_polygon(pos,layout.outline):continue
			var axis := Vector2.from_angle(j)*24
			Carve.shard(self,pos,axis*1.25,13,Color("120c20"),Color("120c20"))
			Carve.shard(self,pos,axis,9,Color("a684dc"),Color("4c3478"))
	if key in ["event","shop","rest","treasure","cathedral_gate","graveyard"]:
		var tint := Color(TINT[key],1).lightened(.36)
		for side in [-1,1]:
			for j in 6:
				var p := Vector2(640+side*405,104+j*118)
				if not Geometry2D.is_point_in_polygon(p+Vector2(42*side,42),layout.outline):continue
				draw_colored_polygon(Carve.ngon(p,46,4),Color("120f20"))
				draw_colored_polygon(Carve.ngon(p,40,4),tint.darkened(.5))
				Carve.star(self,p,34,4,tint,tint.darkened(.35),.4)
	Carve.curb(self,layout.outline,rng,Color("463c60"),Color("100c1e"),Color("8c80ac"),[tex["snow0"],tex["snow1"],tex["snow2"]])
