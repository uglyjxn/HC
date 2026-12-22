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
	var sky := ColorRect.new()
	sky.position = box.position-Vector2(350,550)
	sky.size = box.size+Vector2(700,1100)
	sky.color = Color("101321")
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sky.z_index = -5
	add_child(sky)
	for i in layout.outline.size():
		var a := layout.outline[i]
		var b := layout.outline[(i+1)%layout.outline.size()]
		if b.x>=a.x:continue
		var n := maxi(1,roundi((a.x-b.x)/390))
		for j in n:
			var start := b.lerp(a,float(j)/n)
			var step := (a-b)/n
			var node := sprite("art/vault400",start,Vector2(400,324),-2,false)
			node.transform = Transform2D(step/400.0,Vector2.DOWN,start)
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
		sprite("district/rug_"+rug,at,Vector2(1120,830) if hall else Vector2(770,570),1).modulate.a=.86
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
	for i in 105:
		var p := bounds.position+Vector2(rng.randf(),rng.randf())*bounds.size
		if not Geometry2D.is_point_in_polygon(p,layout.outline):continue
		var size := Vector2(114,66)*rng.randf_range(.45,1.3)
		if i%4==0 and Geometry2D.is_point_in_polygon(p+size,layout.outline):
			draw_texture_rect(tex["pool"+str(i%3)],Rect2(p,size),false,Color(1,1,1,.6))
		if key in ["market","alley","brewery","timber","stage"]:
			for j in 6:
				var pos := p+Vector2(rng.randf_range(-18,18),rng.randf_range(-24,24))
				draw_line(pos,pos+Vector2(rng.randf_range(3,14),-5),Color("8a736170"),3)
		if key=="churchyard" or key=="graveyard":
			for j in 7:
				var pos := p+Vector2(rng.randf_range(-17,17),rng.randf_range(-11,11))
				draw_circle(pos,rng.randf_range(1,5),Color("64998d65"))
	if key in ["event","shop","rest","treasure","cathedral_gate","graveyard"]:
		if key=="treasure":
			for j in 470:
				var pos := Vector2(640,350)+Vector2.from_angle(j*2.39)*rng.randf_range(70,327)
				if not Geometry2D.is_point_in_polygon(pos,layout.outline):continue
				draw_circle(pos,5,Color("3b2334"))
				draw_circle(pos-Vector2(0,2),4,Color("cea056"))
		if key=="event":
			for j in 38:
				var pos := Vector2(640,338)+Vector2.from_angle(j*2.39)*rng.randf_range(173,375)
				if not Geometry2D.is_point_in_polygon(pos,layout.outline):continue
				var axis := Vector2.from_angle(j)*15
				draw_line(pos-axis,pos+axis,Color("23162e"),18)
				draw_line(pos-axis,pos+axis,Color("736182"),13)
				draw_circle(pos,4,Color("ebbf86"))
		var tint := Color(TINT[key]).lightened(.36)
		for side in [-1,1]:
			for j in 9:
				var p := Vector2(640+side*405,84+j*82)
				if not Geometry2D.is_point_in_polygon(p+Vector2(42*side,42),layout.outline):continue
				draw_arc(p,38,0,TAU,16,tint,2,true)
				draw_arc(p,29,0,TAU,16,tint,1,true)
				draw_line(p-Vector2(14,0),p+Vector2(14,0),tint,2)
				draw_line(p-Vector2(0,14),p+Vector2(0,14),tint,2)
	for i in layout.outline.size():
		var a := layout.outline[i]
		var b := layout.outline[(i+1)%layout.outline.size()]
		var v := a.direction_to(b).orthogonal()*-1
		var count := ceili(a.distance_to(b)/54)
		for j in count:
			var start := a.lerp(b,float(j)/count)
			var end := a.lerp(b,float(j+1)/count)
			var d := v*rng.randf_range(20,33)
			var strip := PackedVector2Array([start,end,end+d,start+d,start])
			draw_colored_polygon(strip,Color("3b394d"))
			draw_polyline(strip,Color("121221"),2)
			draw_line(start+d,end+d,Color("898598"),1.7)
			if rng.randf()<.4:
				draw_texture_rect(tex["snow"+str(j%3)],Rect2(start+d-Vector2(25,13),Vector2(60,30)),false)
