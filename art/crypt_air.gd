extends "res://art/winter.gd"
# Luft der Katakomben: kein Mond und kein Schnee, dafür Staub im Kerzenlicht und fallende Tropfen.

func _process(delta: float) -> void:
	super(delta)
	shader.set_shader_parameter("moon",false)

func _draw() -> void:
	if not flags[4]:
		return
	var box := (get_parent() as RoomLayout).area()
	for i: int in 150:
		var size := 0.5+fposmod(i*0.618,1.0)
		var x := box.position.x+fposmod(313.71*i+9*time*size+22*sin(time*0.5+i),box.size.x)
		var y := box.position.y+fposmod(543.17*i-13*time*size,box.size.y)
		var glow := 0.5+0.5*sin(time*1.3+i*2.1)
		draw_circle(Vector2(x,y),size*1.7,Color(1,0.8,0.5,0.05+0.2*glow*size/1.5))
	# Tropfen lösen sich vom Gewölbe und zerspringen auf dem Boden.
	for i: int in 14:
		var clock := time*0.55+i*0.37
		var t := fposmod(clock,1.0)
		var turn := floori(clock)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		if not Geometry2D.is_point_in_polygon(at,(get_parent() as RoomLayout).outline):
			continue
		if t < 0.5:
			var high := (0.5-t)*1100
			draw_line(at-Vector2(0,high+22),at-Vector2(0,high),Color(0.62,0.85,0.85,0.4),1.6,true)
		else:
			var ring := (t-0.5)*2
			draw_arc(at,4+ring*26,0,TAU,24,Color(0.62,0.85,0.85,0.4*(1-ring)),1.6,true)
