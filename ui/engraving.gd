extends Node2D
# Tafel von Zuflucht und Schatz: links steht das Stück aus dem Raum in einer Nische, rechts ist Platz für die Wahl.
const Brass:=preload("res://district/brass.gd")
const BOARD:=Rect2(96,72,1088,576)
const NICHE:=Rect2(112,88,392,544)
const FOLDERS:=["res://district/","res://assets/crypt/","res://assets/siele/"]
var kind:=""
var time:=0.0
var piece:Texture2D
# Sichtbarer Teil des Bildes, darunter bleibt in den Dateien leerer Rand.
var body:=Rect2()

func _init()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func open(value:String,area:int)->void:
	kind=value
	piece=load(FOLDERS[area]+kind+".png")
	body=Rect2(piece.get_image().get_used_rect())

func tone()->Color:
	return Color("80ecd3") if kind=="rest" else Color("ffda7c")

func _process(dt:float)->void:
	if is_visible_in_tree():
		time+=dt
		queue_redraw()

func _draw()->void:
	if piece==null:return
	var hue:=tone()
	draw_rect(BOARD,Color("0d121e"))
	for i in 24:draw_rect(Rect2(BOARD.position+Vector2(0,i*6),Vector2(BOARD.size.x,6)),Color(hue,.05*pow(1.0-i/24.0,2)))
	draw_rect(NICHE,Color("0a0b16"))
	var mid:=NICHE.get_center().x
	# Spitzbogen wie im Uhrwerk des Hofs
	var arch:=PackedVector2Array([Vector2(NICHE.position.x+22,NICHE.end.y)])
	for side in 2:
		for i in 33:
			var t:=i/32.0 if side==0 else 1-i/32.0
			var reach:=174*sin(t*PI/2)*t
			arch.append(Vector2(NICHE.position.x+22+reach if side==0 else NICHE.end.x-22-reach,300-190*sin(t*PI/2)))
	arch.append(Vector2(NICHE.end.x-22,NICHE.end.y))
	draw_colored_polygon(arch,Color("151a33"))
	var glow:=1.0+.08*sin(time*1.7)
	for i in 14:draw_circle(Vector2(mid,372),210*glow*(1.0-i/14.0),Color(hue,.022),true,-1,true)
	for i in 5:
		var w:=34.0+i*26
		draw_colored_polygon(PackedVector2Array([Vector2(mid-w*.25,118),Vector2(mid+w*.25,118),Vector2(mid+w,560),Vector2(mid-w,560)]),Color(hue,.022))
	draw_polyline(arch,Brass.GOLD,3,true)
	# Boden: Steinstufe, auf der das Stück steht
	for i in 2:
		var y:=560.0+i*34
		var out:=146.0+i*26
		draw_colored_polygon(PackedVector2Array([Vector2(mid-out+16,y-24),Vector2(mid+out-16,y-24),Vector2(mid+out,y),Vector2(mid-out,y)]),Color("39405e") if i==0 else Color("2a304a"))
		draw_rect(Rect2(mid-out,y,out*2,11 if i==0 else NICHE.end.y-y),Color("1b2038"))
		draw_line(Vector2(mid-out,y),Vector2(mid+out,y),Color(hue,.45),1.5,true)
	var extent:=body.size*minf(292.0/body.size.x,392.0/body.size.y)
	draw_texture_rect_region(piece,Rect2(Vector2(mid-extent.x*.5,556-extent.y),extent),body)
	for i in 9:
		# Staub im Licht
		var k:=fposmod(i*.37+time*.05*(1+i%3),1.0)
		draw_circle(Vector2(mid+sin(i*2.4+time*.3)*(60+i*11),540-k*380),1.6+i%3*.5,Color(hue.lightened(.4),.6*sin(k*PI)))
	draw_rect(NICHE,Color(hue,.35),false,1)
	draw_rect(BOARD,Color(hue,.85),false,1.5)
	draw_rect(BOARD.grow(-6),Color(hue,.3),false,1)
	Brass.frame(self,BOARD,1.9,hue)
	for x in [-60,60]:Brass.point(self,Vector2(640+x,72),4,hue)
	Brass.point(self,Vector2(640,72),7,hue)
