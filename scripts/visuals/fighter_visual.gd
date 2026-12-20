extends Node2D

@onready var actor := get_parent() as Fighter

func _process(_delta: float) -> void:
	queue_redraw()

func _draw() -> void:
	var hero := actor as Hunter
	var color := Color("40e7ce") if hero else Color("f25d60")
	if actor.flash > 0:
		color = Color.WHITE
	elif hero and hero.health.immune > 0:
		color.a = 0.5
	draw_circle(Vector2.ZERO, 21, Color("00000080"))
	draw_colored_polygon(PackedVector2Array([Vector2(-19,0),Vector2(-10,-39),Vector2(10,-39),Vector2(19,0)]), color.darkened(0.35))
	draw_line(Vector2(0,-35), Vector2(-4,-6), color, 5)
	draw_circle(Vector2(0,-44), 12, color)
	if hero:
		draw_line(Vector2(-17,-50),Vector2(17,-50),Color("111826"),6)
		draw_rect(Rect2(-10,-66,20,16),Color("111826"))
	else:
		draw_line(Vector2(-6,-45), Vector2(6,-45), Color("ffddb0"), 3)
	var front := actor.facing
	var side := front.orthogonal()
	draw_colored_polygon(PackedVector2Array([front*27, front*8+side*7, front*8-side*7]), Color("fff3db"))
	if hero:
		var spear := hero.attack.weapon.returning
		draw_line(side*18-front*(35 if spear else 0), side*20+front*(72 if spear else 33), Color("eee3cb"), 4)
		if hero.attack.windup > 0:
			if spear:
				draw_line(Vector2.ZERO,front*hero.attack.weapon.reach[3],Color("7ef6d4"),2)
			else:
				draw_circle(Vector2.ZERO, 154, Color("7ef6d4"), false, 2)
		if hero.dash.remaining > 0:
			draw_line(Vector2.ZERO, -hero.dash.direction * 55, Color("59eacd70"), 18)
	for i: int in actor.status.count(&"mark"):
		draw_circle(Vector2(-10+i*10,-63),4,Color("ffe7a2"))
	var marks := ""
	for kind: String in ["poison","burn","frost","vulnerable","weak","rage"]:
		var n := actor.status.count(kind)
		if n > 0:
			var names := {"poison":"Gift","burn":"Glut","frost":"Frost","vulnerable":"Mal","weak":"Schwäche","rage":"Wut"}
			marks += "%s %d  " % [names[kind],n]
	if marks != "":
		draw_string(ThemeDB.fallback_font,Vector2(-120,-92),marks,HORIZONTAL_ALIGNMENT_CENTER,240,16,Color("ffe5a0"))
	var hp := actor.health
	bar(-78, float(hp.current)/hp.maximum, color)
	if hp.max_armor > 0:
		bar(-85, float(hp.armor)/hp.max_armor, Color("ffce68"))

func bar(y: int, ratio: float, color: Color) -> void:
	draw_rect(Rect2(-23,y,46,5),Color("0c0d13"))
	if ratio > 0:
		draw_rect(Rect2(-22,y+1,44*ratio,3),color)