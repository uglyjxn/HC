extends Node2D
var age := 0.0
var glow := CourtGlow.new()
var pool := CourtGlow.new()

func _ready() -> void:
	age = global_position.x * 0.016
	glow.radius = 133
	glow.upright = true
	glow.tint = Color("ff60174a")
	add_child(glow)
	pool.radius = 248
	pool.position.y = 191
	pool.tint = Color("ff591732")
	pool.z_index = -4
	add_child(pool)

func _process(dt: float) -> void:
	age += dt
	var k := 0.88 + sin(age*8.6)*0.07 + sin(age*17.1)*0.07 + sin(age*3.1)*0.12
	glow.modulate.a = k*0.34
	pool.modulate.a = k*0.22
	queue_redraw()

func _draw() -> void:
	draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/0.65))
	for i in 15:
		var t := age*6.7+i*2.47
		var x := (i-7)*6.55
		var y := 2.0+cos(t*0.65)*2.5
		var h := (40.0 - absf(x)*0.46)*(1+0.29*sin(t)+0.23*sin(t*0.67))
		var sway := sin(t*0.57)*6.0+6.0+sin(age*3.5)*5.0
		for j in 3:
			var a: float = [1.32,0.93,0.48][j]
			var w := (10.0-j*2.7)
			var tip := Vector2(x+sway*a,y-h*a)
			var bend := sin(t)*5.0
			var pts := PackedVector2Array([Vector2(x-w,y),Vector2(x-w+bend,y-h*a*0.34),Vector2(x-w*0.4-bend,y-h*a*0.61),tip,Vector2(x+w*0.78-bend,y-h*a*0.5),Vector2(x+w+bend,y-h*a*0.27),Vector2(x+w,y)])
			draw_colored_polygon(pts,[Color("fa4216ab"),Color("ff9420ed"),Color("fff5a8")][j])
	for i in 31:
		var u := fposmod(age*(0.43+0.18*sin(i))+i*0.618,1.0)
		var a := Vector2(41*sin(i*25.2)+u*(17.0+sin(age*4+i)*12),-12-u*(55+45*cos(i*7.41)))
		draw_line(a,a+Vector2(-1,2+2*sin(i)),Color(1,0.7,0.22,1-u),1.5,true)
