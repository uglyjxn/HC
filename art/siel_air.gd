extends "res://art/crypt_air.gd"
# Luft der Siele: Dunst über dem Wasser, Gaslicht darin und viel mehr Tropfen.

func _ready() -> void:
	super()
	air(Color("2c6c6c"),Color("06141c"))

func _draw() -> void:
	if not flags[4]:
		return
	var box := (get_parent() as RoomLayout).area()
	for i: int in 60:
		var size := 0.6+fposmod(i*0.618,1.0)
		var x := box.position.x+fposmod(313.71*i+14*time*size+30*sin(time*0.4+i),box.size.x)
		var y := box.position.y+fposmod(543.17*i-24*time*size,box.size.y)
		var glow := 0.5+0.5*sin(time*1.1+i*2.1)
		flake(Vector2(x,y),Vector2.from_angle(time*0.5+i)*size*4.6,size*2.1,Color(0.56,1,0.74,0.08+0.38*glow))
	drips(box,34,0.7,Color("a4f0dc"))
