extends Node2D
const NAMES:=["Wodan","Perun","Morrígan","Perchta","Veles","Brigid"]
const TONES:=["53efd8","ffdb68","ce92ff","98dfff","b1ed65","ff8244"]
var patron:=""
var icon:Texture2D
var sweep:=0.0
# Hält die Bilder fest, sonst sind sie vor dem Zeichnen schon wieder entladen.
static var held:Dictionary={}
func _init()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func _process(dt:float)->void:
	sweep=fmod(sweep+dt*.3,TAU)
	queue_redraw()

static func tone(id:String)->Color:
	var i:=NAMES.find(id)
	return Color(TONES[i]) if i>=0 else Color("efc686")

static func for_slot(hero:Hunter,slot:String)->String:
	if hero.build:
		for e in hero.build.active:
			if e.item.slot==slot:return e.item.patron
	return ""

# Gemaltes Zeichen eines Gottes aus tools/props/gods.py, von col zählt nur die Deckkraft.
static func glyph(c:CanvasItem,id:String,p:Vector2,s:float,col:Color)->void:
	if id not in NAMES:
		rune(c,id,p,s,col)
		return
	c.draw_texture_rect(art(id),Rect2(p-Vector2(16,16)*s,Vector2(32,32)*s),false,Color(1,1,1,col.a))

static func art(id:String)->Texture2D:
	if not held.has(id):held[id]=load("res://assets/gods/%s.png"%id.to_lower().replace("í","i"))
	return held[id]

# Dasselbe als Strichzeichen in einer Farbe, für Treffer und Ringe im Kampf.
static func rune(c:CanvasItem,id:String,p:Vector2,s:float,col:Color)->void:
	var paths:Array=[]
	match id:
		"Wodan":paths=[[-10,-6,5,-6,8,-9,5,-12,2,-11],[-13,-1,11,-1,5,4,-3,4],[-8,8,2,8,0,12]]
		"Perun":paths=[[2,-14,-9,2,-2,2,-5,14,10,-4,3,-4,6,-14,2,-14]]
		"Morrígan":paths=[[-13,-9,-3,-5,0,0,3,-5,13,-9,9,0,3,5,0,12,-3,5,-9,0,-13,-9],[-10,-3,0,4,10,-3]]
		"Perchta":
			for i in 6:
				var v:=Vector2.from_angle(PI*i/3+PI*.5)
				c.draw_line(p,p+v*13*s,col,1.55*s,true)
				for k in [-1,1]:c.draw_line(p+v*7*s,p+v.rotated(.36*k)*11*s,col,1.25*s,true)
		"Veles":paths=[[-11,-10,-10,-3,0,6,10,-3,11,-10],[0,-9,5,-4,0,1,-5,-4,0,-9],[0,6,0,13],[-5,9,5,9]]
		"Brigid":paths=[[0,-14,8,-3,9,4,5,10,0,12,-7,9,-10,2,-7,-6,-5,0,0,-14],[-3,9,1,1,4,9]]
		_:paths=[[0,-13,10,0,0,13,-10,0,0,-13],[0,-5,3,0,0,5,-3,0,0,-5]]
	for path:Array in paths:
		var pts:=PackedVector2Array()
		for j in range(0,path.size(),2):pts.append(p+Vector2(path[j],path[j+1])*s)
		c.draw_polyline(pts,col,1.7*s,true)

func _draw()->void:
	var ids:=patron.split(" + ")
	var col:=tone(ids[0])
	draw_rect(Rect2(0,0,368,418),Color("101522"))
	for i in 40:
		draw_rect(Rect2(0,i*10,368,10),Color(col,.16*pow(1-i*.025,3)))
	for margin in [1,7]:
		draw_rect(Rect2(margin,margin,368-2*margin,418-2*margin),Color(col,.64 if margin==1 else .27),false,1)
	for x in [9,359]:
		for y in [9,409]:
			var v:=Vector2(x,y)
			var d:=(Vector2(184,209)-v).sign()
			draw_polyline(PackedVector2Array([v+Vector2(0,27*d.y),v+d*9,v+Vector2(27*d.x,0)]),col,2,true)
	preload("res://district/brass.gd").frame(self,Rect2(5,5,358,408),1.25,col)
	for side in [-1,1]:
		var origin:=Vector2(184+side*94,73)
		for k in 6:
			var v:=origin+Vector2(side*k*10,8*sin(k*.7+sweep))
			var tip:=v+Vector2(side*17,-18+k*3)
			draw_polyline(PackedVector2Array([v,v+Vector2(side*4,-11),tip,v+Vector2(side*9,-3),v]),Color(col,.39),1,true)
			draw_line(v,v+Vector2(side*12,2),Color(col,.65),1,true)
	for j in ids.size():
		var p:=Vector2(184+(j-(ids.size()-1)*.5)*96,77)
		var hue:=tone(ids[j])
		for i in 16:draw_circle(p,62-i*3,Color(hue,.018))
		for r in [40,46]:draw_arc(p,r,0,TAU,64,Color(hue,.7),1,true)
		for i in 32:
			var v:=Vector2.from_angle(TAU*i/32)
			draw_line(p+v*43,p+v*(54 if i%4==0 else 47),hue,1,true)
		for i in 4:
			var a:=sweep+i*PI*.5
			draw_arc(p,52,a,a+.93,20,Color(hue,.56),1,true)
			preload("res://district/brass.gd").point(self,p+Vector2.from_angle(a)*52,2.4,hue)
		if icon:draw_texture_rect(icon,Rect2(p-Vector2(39,39),Vector2(78,78)),false)
		else:glyph(self,ids[j],p,2,hue)
	draw_line(Vector2(50,247),Vector2(318,247),Color(col,.44),1)
