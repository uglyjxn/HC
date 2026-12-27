class_name ForgeProp
extends Node2D

# Was Augments in den Raum stellen: Geisterklinge, Pulverfass, Mine, Blitzableiter, Geistertür, fallende Lanze,
# Schatten und der Ruf über dem Kopf. Regeln stehen in WeaponCombos, das Bild zeigt FxSkin.
const DARK := Color("0d0f1c")
const GOLD := Color("ffc452")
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
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	reset_physics_interpolation()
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
			draw_polyline(line,Color(DARK,fade),11,true)
			draw_polyline(line,Color("ff3f5a",fade),5,true)
			draw_arc(end,18,age*5,age*5+5,14,Color(DARK,fade),10,true)
			draw_arc(end,18,age*5,age*5+5,14,Color("ff3f5a",fade),4.5,true)

# Was unter dem Bild auf dem Boden liegt.
func ground(fade: float) -> void:
	if kind != "lance":
		if kind != "door":
			shadow({"keg":40,"mine":46,"rod":20}.get(kind,16)*fade)
		return
	var near := 1.0-left/fall
	draw_set_transform(Vector2.ZERO,0,Vector2(1,WorldView.PROJECTION))
	draw_circle(Vector2.ZERO,70,Color(GOLD,0.08+0.16*near))
	draw_arc(Vector2.ZERO,70,0,TAU,40,DARK,8,true)
	draw_arc(Vector2.ZERO,70,0,TAU,40,Color(GOLD,0.5+0.5*near),4,true)
	draw_set_transform(Vector2.ZERO)
