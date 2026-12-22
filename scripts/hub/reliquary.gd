extends Node2D
const Brass:=preload("res://district/brass.gd")
const metal:=Color("ad6c37")
const light:=Color("ffdb88")
const black:=Color("100f1b")
const moon:=Color("86f7ec")
# Gebaute Stationen aus tools/props: Bild und Fußpunkt über der Unterkante in Bildschirmpixeln.
const STANDS:={1:[preload("res://assets/hub/rack.png"),40.0],2:[preload("res://assets/hub/bell.png"),40.0],3:[preload("res://assets/hub/gate.png"),45.0]}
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

# Zeichnet die Station mit dem Fußpunkt bei at.
func stand(at:Vector2)->void:
	var art:Texture2D=STANDS[kind][0]
	var extent:=art.get_size()*.5
	draw_texture_rect(art,Rect2(at-Vector2(extent.x*.5,extent.y-STANDS[kind][1]),extent),false)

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
	if not illustration:stand(Vector2.ZERO)
	draw_set_transform(Vector2(0,-64 if not illustration else 0))
	if kind==2:
		if illustration:stand(Vector2(0,64))
	elif kind==1 and picture:
		var wide:=picture.get_size()*(212.0/picture.get_width())
		draw_texture_rect(picture,Rect2(-wide*.5,wide),false)
	elif kind==1:
		for i in 2:
			draw_set_transform(Vector2(0,-50 if not illustration else 0),-.64 if i==0 else .64)
			blade(i==1)
	elif kind==0:
		for i in 24:draw_circle(Vector2.ZERO,95-i*3,Color(.13,.96,.93,.018))
		for r in [55,66,79]:
			draw_arc(Vector2.ZERO,r,0,TAU,80,metal,5,true)
			draw_arc(Vector2.ZERO,r-2,0,TAU,80,light,1,true)
		beam(Vector2.ZERO,Vector2(0,-43),3)
		beam(Vector2.ZERO,Vector2(32,-19),5)
		for i in 12:Brass.point(self,Vector2.from_angle(i*TAU/12)*67,4,moon)
	draw_set_transform(Vector2.ZERO)
	for i in 18:
		var t:=fposmod(time*.24+i*.137,1)
		draw_circle(Vector2(sin(i*12.7+t)*87,44-t*190),1+i%2,Color(moon,sin(t*PI)*.74))
