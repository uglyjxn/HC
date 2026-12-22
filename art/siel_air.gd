extends "res://art/crypt_air.gd"
# Luft der Siele: Dunst über dem Wasser, Gaslicht darin und viel mehr Tropfen.

func _draw() -> void:
	if not flags[4]:
		return
	var room := get_parent() as RoomLayout
	var box := room.area()
	for i: int in 90:
		var size := 0.5+fposmod(i*0.618,1.0)
		var x := box.position.x+fposmod(313.71*i+14*time*size+30*sin(time*0.4+i),box.size.x)
		var y := box.position.y+fposmod(543.17*i-20*time*size,box.size.y)
		var glow := 0.5+0.5*sin(time*1.1+i*2.1)
		draw_circle(Vector2(x,y),size*1.9,Color(0.6,1,0.78,0.04+0.16*glow*size/1.5))
	for i: int in 34:
		var beat := time*0.7+i*0.37
		var t := fposmod(beat,1.0)
		var turn := floori(beat)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		if not Geometry2D.is_point_in_polygon(at,room.outline):
			continue
		if t < 0.4:
			var high := (0.4-t)*1500
			draw_line(at-Vector2(0,high+26),at-Vector2(0,high),Color(0.6,0.95,0.88,0.42),1.7,true)
		else:
			var ring := (t-0.4)/0.6
			draw_arc(at,4+ring*30,0,TAU,24,Color(0.6,0.95,0.88,0.42*(1-ring)),1.7,true)
