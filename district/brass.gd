extends RefCounted
const INK:=Color("100f18")
const GOLD:=Color("dfa963")
const IVORY:=Color("ffe7aa")

static func point(c:CanvasItem,p:Vector2,s:float,col:=GOLD)->void:
	var v:=Vector2(s,0)
	var u:=Vector2(0,s*1.6)
	c.draw_colored_polygon(PackedVector2Array([p-v,p-u,p+v,p+u]),col)
	c.draw_colored_polygon(PackedVector2Array([p-v,p-u,p]),IVORY)

static func frame(c:CanvasItem,rect:Rect2,s:float,col:=GOLD)->void:
	for x in [-1,1]:
		for y in [-1,1]:
			var d:=Vector2(x,y)
			var p:=rect.get_center()-rect.size*d*.5
			var a:=Color(col,.78)
			for k in 2:
				var u:=Vector2(x,0) if k==0 else Vector2(0,y)
				var v:=d-u
				var path:=PackedVector2Array()
				for q in [Vector2(5,16),Vector2(5,10),Vector2(11,5),Vector2(24,5),Vector2(30,2),Vector2(47,2)]:
					path.append(p+(u*q.x+v*q.y)*s)
				c.draw_polyline(path,a,1.35,true)
				c.draw_line(p+(u*12+v*8)*s,p+(u*21+v*8)*s,Color(IVORY,.67),1,true)
			point(c,p+d*8*s,2.7*s,col)

static func emblem(c:CanvasItem,id:String,p:Vector2,s:float,col:Color)->void:
	var paths:Array=[]
	match id:
		"shop":paths=[[-10,13,-10,-6,10,-6,10,13,-10,13],[-14,-6,0,-15,14,-6,-14,-6],[-4,-3,-4,9],[4,-3,4,9],[-14,15,14,15]]
		"treasure":paths=[[-15,11,-15,-6,-10,-11,10,-11,15,-6,15,11,-15,11],[-15,-2,15,-2],[-3,-3,-3,4,3,4,3,-3],[-10,0,-10,10],[10,0,10,10]]
		"rest":paths=[[-5,10,-5,-3,5,-3,5,10],[-12,8,-8,13,8,13,12,8],[0,-5,-3,-9,2,-17,4,-10,0,-5]]
		"event":paths=[[-16,0,-7,-7,0,-9,7,-7,16,0,7,7,0,9,-7,7,-16,0],[0,-15,0,-12],[0,12,0,15]]
		"mini","elite":paths=[[-12,-11,0,-7,12,-11,10,5,0,14,-10,5,-12,-11],[0,-6,0,12],[-9,-2,0,3,9,-2]]
		"boss":paths=[[-13,13,-13,-10,-7,-4,-7,6,0,-16,7,6,7,-4,13,-10,13,13,-13,13]]
		"curse":paths=[[-10,-12,9,10,0,15,-9,10,10,-12],[0,-14,0,-6]]
		_:paths=[[-13,12,11,-12,7,-4],[-11,4,-5,10],[13,12,-11,-12,-7,-4],[11,4,5,10]]
	for path:Array in paths:
		var pts:=PackedVector2Array()
		for j in range(0,path.size(),2):pts.append(p+Vector2(path[j],path[j+1])*s)
		c.draw_polyline(pts,col,maxf(1.35,1.45*s),true)
	if id=="event":c.draw_arc(p,5*s,0,TAU,32,col,2*s,true)
	if id in ["event","shop"]:point(c,p,2*s,col)

static func sky(c:CanvasItem,y:float)->void:
	for i in 46:
		var x:=float(i*29)
		var h:=21+absf(sin(i*3.71))*48
		var b:=Vector2(x,y-h)
		var peak:=b+Vector2(15,-13 if i%7 else -58)
		c.draw_rect(Rect2(b,Vector2(31,h)),Color("111722"))
		c.draw_colored_polygon(PackedVector2Array([b,peak,b+Vector2(31,0)]),Color("111722"))
		c.draw_line(b,peak,Color("586171"),1,true)
		if i%7==0:c.draw_line(peak,peak-Vector2(0,14),GOLD,1)
		for j in 3:
			c.draw_rect(Rect2(b+Vector2(5+j*8,6),Vector2(3,6)),Color("c68c51") if (i+j)%5==0 else Color("273140"))
