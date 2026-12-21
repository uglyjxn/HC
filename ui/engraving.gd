extends Node2D
const Brass:=preload("res://district/brass.gd")
var kind:=""
var time:=0.0
func _process(dt:float)->void:
	if is_visible_in_tree():
		time+=dt
		queue_redraw()
func _draw()->void:
	var hue:Color={"shop":Color("f6bd63"),"event":Color("d4a0fe"),"rest":Color("80ecd3"),"treasure":Color("ffda7c")}.get(kind,Brass.GOLD)
	var p:=Vector2(307,347)
	draw_rect(Rect2(96,72,1088,576),Color("0d121ef7"))
	draw_rect(Rect2(96,72,1088,576),hue,false,1)
	Brass.frame(self,Rect2(96,72,1088,576),2.4,hue)
	draw_rect(Rect2(121,98,373,524),Color("151e2a"))
	for i in 30:draw_circle(p,187-i*5,Color(hue,.012))
	for r in [116,125,155]:
		draw_arc(p,r,0,TAU,96,Color(hue,.64),1,true)
	for j in 60:
		var d:=Vector2.from_angle(j*TAU/60)
		draw_line(p+d*127,p+d*(150 if j%5==0 else 134),hue,1.3,true)
		if j%5==0:Brass.point(self,p+d*155,3,hue)
	for j in 12:
		var d:=Vector2.from_angle(j*TAU/12+time*.12)
		Brass.point(self,p+d*104,2,hue)
	Brass.emblem(self,kind,p,5,hue)
	for k in [-1,1]:
		var y:float=p.y+k*201
		draw_line(Vector2(183,y),Vector2(431,y),hue,1)
		Brass.point(self,Vector2(307,y),7,hue)
	Brass.frame(self,Rect2(121,98,373,524),1.8,hue)
