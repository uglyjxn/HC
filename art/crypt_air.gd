extends "res://art/winter.gd"
# Luft der Katakomben: kein Mond und kein Schnee, dafür Staub im Kerzenlicht und fallende Tropfen.

func _ready() -> void:
	super()
	air(Color("6c4c44"),Color("1c0e12"))

func air(haze: Color, shade: Color) -> void:
	shader.set_shader_parameter("haze",haze)
	shader.set_shader_parameter("shade",shade)

func _process(delta: float) -> void:
	super(delta)
	shader.set_shader_parameter("moon",false)

func _draw() -> void:
	if not flags[4]:
		return
	var box := (get_parent() as RoomLayout).area()
	for i: int in 90:
		var size := 0.6+fposmod(i*0.618,1.0)
		var x := box.position.x+fposmod(313.71*i+12*time*size+22*sin(time*0.5+i),box.size.x)
		var y := box.position.y+fposmod(543.17*i-26*time*size,box.size.y)
		var glow := 0.5+0.5*sin(time*1.3+i*2.1)
		flake(Vector2(x,y),Vector2.from_angle(time*0.7+i)*size*4.4,size*2.0,Color(1,0.72,0.36,0.12+0.5*glow))
	drips(box,14,0.55,Color("9ad4d0"))

# Tropfen lösen sich vom Gewölbe und zerspringen auf dem Boden in Splitter.
func drips(box: Rect2, count: int, pace: float, color: Color) -> void:
	for i: int in count:
		var clock := time*pace+i*0.37
		var t := fposmod(clock,1.0)
		var turn := floori(clock)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		if not Geometry2D.is_point_in_polygon(at,(get_parent() as RoomLayout).outline):
			continue
		if t < 0.45:
			flake(at-Vector2(0,(0.45-t)*1300+16),Vector2(0,17),2.6,Color(color,0.75))
			continue
		var u := (t-0.45)/0.55
		if u < 0.5:
			for j: int in 5:
				var ray := Vector2.from_angle(PI+PI*(j+0.5)/5)
				flake(at+ray*(5+u*44)+Vector2(0,u*u*70),ray*6*(1-u),2.2,Color(color,0.9-u*1.6))
		draw_arc(at,5+u*28,0,TAU,8,Color(color,0.55*(1-u)),2.6)
