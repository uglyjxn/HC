extends Node2D
var fx:Node2D
static var pool:GradientTexture2D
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
	if not pool:
		# In der Mitte voll, dann gleichmäßig bis an den Rand auslaufend.
		pool=GradientTexture2D.new()
		pool.width=128
		pool.height=128
		pool.fill=GradientTexture2D.FILL_RADIAL
		pool.fill_from=Vector2(.5,.5)
		pool.fill_to=Vector2(1,.5)
		pool.gradient=Gradient.new()
		pool.gradient.offsets=PackedFloat32Array([.2,1])
		pool.gradient.colors=PackedColorArray([Color.WHITE,Color(1,1,1,0)])
	draw_texture_rect(pool,Rect2(p-Vector2.ONE*r*1.12,Vector2.ONE*r*2.24),false,Color(c,.336*f*f))
	for i in 19:
		var q:=p+Vector2(sin(i*47.2)*.57,cos(i*13.8)*.49)*r
		draw_line(q,q+Vector2(1,-.12)*r*(.035+.035*(i%4)),Color(c,.3*f*f),1.2,true)
