extends Node2D
var fx:Node2D
func _process(_dt:float)->void:
	if not is_instance_valid(fx):
		queue_free()
	else:queue_redraw()
func _draw()->void:
	if not is_instance_valid(fx):return
	var t:float=fx.age/fx.duration
	var r:float=fx.radius
	var c:Color=fx.ink
	var p:=Vector2.ZERO if fx.mode in ["ring","hit"] else Vector2.from_angle(fx.rotation)*r*.58
	var f:=maxf(0,1-t)
	for i in 3:
		draw_colored_polygon(Carve.ngon(p,r*(1.1-.32*i),14,i),Color(c,.09*f*f))
	for i in 19:
		var q:=p+Vector2(sin(i*47.2)*.57,cos(i*13.8)*.49)*r
		draw_line(q,q+Vector2(1,-.12)*r*(.035+.035*(i%4)),Color(c,.3*f*f),1.2,true)
