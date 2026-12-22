extends Node2D
const Brass:=preload("res://district/brass.gd")
const metal:=Color("ad6c37")
const light:=Color("ffdb88")
const black:=Color("100f1b")
const moon:=Color("86f7ec")
var kind:=0
var time:=0.0
var viewer:Hunter
var illustration:=false
# Waffenbild statt der gekreuzten Klingen.
var picture:Texture2D
func _process(delta:float)->void:
	time+=delta
	if viewer:
		var d:=viewer.position-position
		modulate.a=move_toward(modulate.a,.36 if absf(d.x)<93 and d.y<0 and d.y>-285 else 1.0,delta*5)
	queue_redraw()

func poly(coords:Array,col:Color)->void:
	var pts:=PackedVector2Array()
	for i in range(0,coords.size(),2):pts.append(Vector2(coords[i],coords[i+1]))
	draw_colored_polygon(pts,col)

func beam(a:Vector2,b:Vector2,w:float)->void:
	draw_line(a,b,black,w+5,true)
	draw_line(a,b,metal,w,true)
	draw_line(a+Vector2(-1,-1),b+Vector2(-1,-1),light,1.6,true)

func bell()->void:
	for side in [-1,1]:
		var x:=float(side*70)
		beam(Vector2(x,45),Vector2(x,-106),12)
		beam(Vector2(x,-43),Vector2(x*.36,-93),6)
		for y in [-82,-53,18,33]:
			draw_rect(Rect2(x-10,y,20,6),black)
			draw_rect(Rect2(x-9,y,18,3),light)
		Brass.point(self,Vector2(x,-115),6)
	beam(Vector2(-83,-94),Vector2(83,-94),13)
	beam(Vector2(0,-95),Vector2(0,-56),14)
	draw_circle(Vector2(0,33),14,black)
	draw_circle(Vector2(0,33),11,metal)
	draw_circle(Vector2(-3,36),6,light)
	poly([-62,31,-60,18,-49,7,-38,-41,-30,-57,-12,-67,12,-67,30,-57,38,-41,49,7,60,18,62,31],black)
	poly([-56,24,-46,8,-35,-39,-26,-55,-10,-62,10,-62,26,-55,35,-39,46,8,56,24],Color("78412b"))
	poly([-54,19,-43,6,-34,-38,-22,-55,-9,-59,4,-59,-7,-43,-8,4,0,20],Color("c8833d"))
	poly([-39,5,-30,-37,-20,-52,-15,-54,-21,-32,-26,5],light)
	poly([18,-55,32,-38,43,9,51,19,24,17,14,-10],Color("422334"))
	for y in [-37,-32,7,12,23]:
		var x:=34 if y<0 else (55 if y==23 else 46)
		draw_line(Vector2(-x,y),Vector2(x,y),black,5)
		draw_line(Vector2(-x,y-1),Vector2(x,y-1),light,2)
	draw_arc(Vector2(0,-12),14,0,TAU,32,light,2,true)
	Brass.point(self,Vector2(0,-12),6,moon)
	for i in 7:
		Brass.point(self,Vector2(-39+13*i,17),1.75,moon)
	for side in [-1,1]:
		for i in 4:
			var p:=Vector2(side*70,-76+i*26)
			draw_circle(p,3,black)
			draw_circle(p-Vector2.ONE,1.8,light)
		for j in 3:
			draw_line(Vector2(side*(28+j*2),-25),Vector2(side*(34+j*2),2),Color("e89346"),1,true)
	for i in 9:draw_circle(Vector2(0,29),8+i*4,Color(1,.55,.13,.048))

func blade(spear:bool)->void:
	beam(Vector2(0,71 if spear else 45),Vector2(0,-43 if spear else 27),6)
	if spear:
		poly([0,-105,13,-56,0,-38,-13,-56],black)
		poly([0,-98,10,-55,0,-43,-10,-55],moon)
		poly([0,-98,0,-43,-10,-55],Color("358caa"))
		beam(Vector2(-9,-42),Vector2(9,-42),4)
	else:
		poly([-7,28,-7,-40,-1,-68,17,-92,11,-63,8,-39,8,28],black)
		poly([-4,27,-4,-38,1,-67,13,-85,6,-40,5,27],Color("dffffa"))
		poly([-4,27,-4,-38,1,-67,5,-71,0,-41,0,27],Color("5596ab"))
		beam(Vector2(-17,28),Vector2(17,28),5)
		Brass.point(self,Vector2(0,29),5,moon)

func _draw()->void:
	if not illustration:
		draw_set_transform(Vector2.ZERO,0,Vector2(1,.34))
		draw_circle(Vector2.ZERO,91,Color("080914ab"))
		draw_arc(Vector2.ZERO,86,0,TAU,64,metal,3,true)
	draw_set_transform(Vector2(0,-64 if not illustration else 0))
	if kind==2:bell()
	elif kind==1 and picture:
		var wide:=picture.get_size()*(212.0/picture.get_width())
		draw_texture_rect(picture,Rect2(-wide*.5,wide),false)
	elif kind==1:
		if not illustration:
			for x in [-49,49]:beam(Vector2(x,50),Vector2(x,-39),7)
			for y in [33,-25]:beam(Vector2(-60,y),Vector2(60,y),8)
		for i in 2:
			draw_set_transform(Vector2(0,-50 if not illustration else 0),-.64 if i==0 else .64)
			blade(i==1)
	else:
		for i in 24:draw_circle(Vector2.ZERO,95-i*3,Color(.13,.96,.93,.018))
		for r in [55,66,79]:
			draw_arc(Vector2.ZERO,r,0,TAU,80,metal,5,true)
			draw_arc(Vector2.ZERO,r-2,0,TAU,80,light,1,true)
		if kind==3:Brass.emblem(self,"boss",Vector2.ZERO,2.7,moon)
		else:
			beam(Vector2.ZERO,Vector2(0,-43),3)
			beam(Vector2.ZERO,Vector2(32,-19),5)
		for i in 12:Brass.point(self,Vector2.from_angle(i*TAU/12)*67,4,moon)
	draw_set_transform(Vector2.ZERO)
	for i in 18:
		var t:=fposmod(time*.24+i*.137,1)
		draw_circle(Vector2(sin(i*12.7+t)*87,44-t*190),1+i%2,Color(moon,sin(t*PI)*.74))
