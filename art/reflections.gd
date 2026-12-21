extends Node2D
var age := 0.0
func _process(delta: float) -> void:
	age += delta
	queue_redraw()

func _draw() -> void:
	# Buntglas auf dem Boden unter dem nördlichen Fenster.
	for i in 3:
		var x := 381.0+70*i
		var col := [Color("ffb448"),Color("fc7552"),Color("ffc067")][i] as Color
		for j in 6:
			var y := 55.0+j*38
			var a := Vector2(x+0.38*y,y)
			var b := Vector2(26,0)
			var d := Vector2(13,35)
			var tint := Color(col,(.18-j*.018)*(.95+.05*sin(age*2)))
			draw_colored_polygon(PackedVector2Array([a-b,a+b,a+b+d,a-b+d]),tint)
			draw_line(a-b,a+b+d,Color("14142a4c"),3)
			draw_line(a+b,a-b+d,Color("14142a4c"),3)
	# Bewegliche Glanzstriche auf der nassen Prozessionsachse
	for lamp:Vector2 in [Vector2(330,330),Vector2(1270,330),Vector2(1500,820),Vector2(520,1180),Vector2(1080,1180)]:
		for i in 47:
			var y := 9+fposmod(i*31.21,142)
			var x := sin(i*32.1+lamp.x)*(12.0+y*.14)+sin(age*1.6+i)*2
			var start := lamp+Vector2(x,y)
			var alpha := (.18+.13*sin(age*3.0+i*4.156))*(1-y/171.)
			draw_line(start,start+Vector2(6+cos(i*13.4)*5,0),Color(1,.66,.29,alpha),2,true)
