class_name ForgeProp
extends Node2D

# Was Augments in den Raum stellen: Geisterklinge, Pulverfass, Mine, Blitzableiter, Geistertür, fallende Lanze,
# Schatten und der Ruf über dem Kopf. Regeln stehen in WeaponCombos, hier wird nur gezeichnet.
const DARK := Color("0d0f1c")
const GOLD := Color("ffc452")
const PALE := Color("fff3c8")
const GHOST := Color("7ff3e4")
const STEEL := Color("bcd8ff")
const UP := 1.0/WorldView.PROJECTION

var kind := ""
var text := ""
var aim := Vector2.RIGHT
var left := 1.0
var age := 0.0
# Nur für fallende Lanzen: ganze Fallzeit.
var fall := 1.0
var uses := 0
# Nur Roter Faden: ID des Gegners am anderen Ende.
var host := 0
var homing := false
var hit: Array[int] = []
var shake := 0.0
var sprite: AnimatedSprite2D
var skin: FxSkin

func _ready() -> void:
	# Aufrecht trotz gestauchter Welt. Die Tür liegt mit ihrer Schwelle am Boden.
	if kind != "door":
		scale.y = UP
	if kind in ["word","blade","orbit","thread","rod","door","lance"]:
		# Leuchtet von selbst, sonst verschluckt das Raumlicht Schrift und Geisterklingen.
		material = PowerBody.unlit_material()
	z_index = 4 if kind == "word" else (3 if kind in ["blade","lance"] else 0)
	skin = FxSkin.dress(self,kind)
	if kind == "phantom":
		var original := get_parent().get_node("Player/Sprite") if get_parent().has_node("Player/Sprite") else null
		for child: Node in get_parent().get_children():
			if child is Hunter:
				original = child.get_node("Sprite")
		if original:
			sprite = AnimatedSprite2D.new()
			sprite.sprite_frames = original.sprite_frames
			sprite.scale = original.scale/scale
			sprite.offset = original.offset
			sprite.animation = original.animation
			sprite.frame = original.frame
			sprite.modulate = Color(0.25,0.2,0.5,0.75)
			add_child(sprite)

func _process(dt: float) -> void:
	age += dt
	shake = maxf(0,shake-dt)
	if kind == "word":
		left -= dt
		if left <= 0:
			queue_free()
			return
	if sprite:
		sprite.modulate.a = 0.75*minf(1,left*2)
	queue_redraw()

func shape(points: Array, tone: Color, edge := 3.0) -> void:
	var packed := PackedVector2Array(points)
	draw_colored_polygon(packed,tone)
	packed.append(packed[0])
	draw_polyline(packed,Color(DARK,tone.a),edge,true)

func shadow(width: float) -> void:
	draw_set_transform(Vector2.ZERO,0,Vector2(1,0.5))
	draw_circle(Vector2.ZERO,width,Color(0,0,0,0.35))
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	var fade := clampf(left*2.5,0,1)
	if skin:
		ground(fade)
		return
	match kind:
		"word":
			var pop := 1.0+0.5*pow(maxf(0,1.0-age/0.14),2)
			var size := roundi(30*pop)
			var at := Vector2(-200,-150-age*40)
			var font := UiStyle.font("fett")
			var tone := Color(GOLD,clampf(left*3,0,1))
			draw_string_outline(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,400,size,9,Color(DARK,tone.a))
			draw_string(font,at,text,HORIZONTAL_ALIGNMENT_CENTER,400,size,tone)
		"blade":
			var way := Vector2(aim.x,aim.y*WorldView.PROJECTION).normalized() if homing else Vector2(0.18,1).normalized()
			var side := way.orthogonal()
			var tip := way*(34 if homing else 4)+Vector2(0,-40 if homing else 0)
			var root := tip-way*74
			if not homing:
				shadow(13)
			draw_line(root,tip,Color(GHOST,0.3*fade),24)
			shape([tip,tip-way*20+side*6,root+side*4,root-side*4,tip-way*20-side*5],Color(GHOST,0.75*fade),2.5)
			shape([root+side*13,root+side*13-way*5,root-side*13-way*5,root-side*13],Color(GOLD,fade),2.5)
			draw_line(root-way*5,root-way*20,Color("6b3f33",fade),7)
		"orbit":
			# Kreisende Klinge: zeigt in Laufrichtung, mit Schweif.
			var way := Vector2(-aim.y,aim.x*WorldView.PROJECTION).normalized()
			var side := way.orthogonal()
			var mid := Vector2(0,-36)
			for i: int in 4:
				draw_line(mid-way*(18+i*13),mid-way*(5+i*13),Color(GHOST,(0.45-i*0.1)*fade),15-i*3)
			shape([mid+way*38,mid+way*16+side*7,mid-way*24+side*5,mid-way*24-side*5,mid+way*16-side*6],Color(GHOST,0.85*fade),2.5)
			shape([mid-way*24+side*13,mid-way*29+side*13,mid-way*29-side*13,mid-way*24-side*13],Color(GOLD,fade),2.5)
		"thread":
			# Der Faden hängt zwischen Elias und dem Gegner, je näher, desto tiefer.
			var foe := instance_from_id(host) as Fighter
			if foe == null or foe.health.current <= 0:
				return
			var end := (foe.position-position)*Vector2(1,WorldView.PROJECTION)+Vector2(0,-44)
			var start := Vector2(0,-46)
			var sag := maxf(6,50-end.length()*0.12)
			var line := PackedVector2Array()
			for i: int in 15:
				var share := i/14.0
				line.append(start.lerp(end,share)+Vector2(0,sin(share*PI)*sag))
			draw_polyline(line,Color(DARK,0.8*fade),6,true)
			draw_polyline(line,Color("ff3f5a",fade),3,true)
			draw_arc(end,15,age*5,age*5+5,14,Color("ff3f5a",fade),3,true)
		"keg":
			shadow(24)
			shape([Vector2(-15,0),Vector2(-20,-18),Vector2(-15,-37),Vector2(15,-37),Vector2(20,-18),Vector2(15,0)],Color("8a4a2c"),4)
			for y: float in [-8.0,-29.0]:
				draw_line(Vector2(-17,y),Vector2(17,y),Color("2a2d3d"),5)
			shape([Vector2(-7,-13),Vector2(0,-25),Vector2(7,-13)],Color("ff5a34"),2)
			draw_line(Vector2(4,-37),Vector2(9,-47),PALE,3)
			draw_circle(Vector2(9,-48),3.5+1.5*sin(age*22),GOLD)
		"mine":
			var armed := age > 0.4
			shadow(20)
			shape([Vector2(-17,-2),Vector2(-11,-11),Vector2(11,-11),Vector2(17,-2),Vector2(10,4),Vector2(-10,4)],Color("4b5268"),3)
			for x: float in [-9.0,0.0,9.0]:
				draw_line(Vector2(x,-11),Vector2(x*1.3,-18),Color(DARK),4)
			draw_circle(Vector2(0,-5),4,Color("ff3b3b") if armed and fmod(age,0.6) < 0.3 else Color("5a1d24"))
		"rod":
			shadow(12)
			draw_line(Vector2(0,4),Vector2(5,-92),Color(DARK,fade),9)
			draw_line(Vector2(0,3),Vector2(5,-90),Color("915039",fade),5)
			shape([Vector2(5,-118),Vector2(13,-94),Vector2(5,-86),Vector2(-3,-94)],Color(STEEL,fade),3)
			for i: int in 3:
				var way := Vector2.from_angle(age*9+i*2.1)*(16+5*sin(age*17+i))
				draw_polyline(PackedVector2Array([Vector2(5,-100),Vector2(5,-100)+way*0.5+way.orthogonal()*0.3,Vector2(5,-100)+way]),Color("ffe97a",0.9*fade),2.5,true)
		"lance":
			var high := maxf(0,left/fall)*520
			var glow := 1.0-left/fall
			draw_set_transform(Vector2.ZERO,0,Vector2(1,WorldView.PROJECTION))
			draw_circle(Vector2.ZERO,70,Color(GOLD,0.06+0.12*glow))
			draw_arc(Vector2.ZERO,70,0,TAU,40,Color(GOLD,0.4+0.5*glow),2.5,true)
			draw_set_transform(Vector2.ZERO)
			draw_line(Vector2(0,-high-20),Vector2(0,-high-130),Color(DARK),9)
			draw_line(Vector2(0,-high-20),Vector2(0,-high-129),Color("915039"),5)
			shape([Vector2(0,-high),Vector2(9,-high-26),Vector2(0,-high-34),Vector2(-9,-high-26)],Color.WHITE,3)
		"door":
			var rise := minf(1,age*6)*fade
			if rise < 0.02:
				return
			var side := aim.orthogonal()*WeaponCombos.DOOR_HALF
			# Quer zum Blick wäre die Tür nur ein Strich, deshalb steht sie immer etwas schräg.
			side.x += (1.0 if side.x >= 0 else -1.0)*(WeaponCombos.DOOR_HALF-absf(side.x))*0.4
			var tall := Vector2(0,-120*UP*rise)
			var jolt := aim*sin(age*70)*14*shake
			var tone := Color(GHOST,0.32+0.5*shake/0.3)
			for half: float in [-1.0,1.0]:
				var hinge := side*half+jolt
				shape([hinge,side*half*0.03+jolt,side*half*0.03+jolt+tall*1.18,hinge*0.6+jolt*0.4+tall*1.08,hinge+tall*0.8],Color(tone,tone.a*rise),4)
				for i: int in 2:
					var y := tall*(0.25+0.4*i)
					draw_line(hinge*0.9+y,side*half*0.12+jolt+y,Color(GHOST,0.8*rise),4,true)
			draw_line(-side,side,Color(GHOST,0.7*rise),5,true)

# Neue Effekt-Stile: hier bleibt nur, was auf dem Boden liegt.
func ground(fade: float) -> void:
	if kind != "lance":
		shadow({"keg":40,"mine":46,"rod":20}.get(kind,16)*fade)
		return
	var near := 1.0-left/fall
	draw_set_transform(Vector2.ZERO,0,Vector2(1,WorldView.PROJECTION))
	draw_circle(Vector2.ZERO,70,Color(GOLD,0.08+0.16*near))
	if FxSkin.style == "tusche":
		draw_arc(Vector2.ZERO,70,0,TAU,40,DARK,8,true)
	draw_arc(Vector2.ZERO,70,0,TAU,40,Color(GOLD,0.5+0.5*near),4,true)
	draw_set_transform(Vector2.ZERO)
