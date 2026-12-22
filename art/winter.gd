extends Node2D
# Licht und Wetter im Weltmaßstab des Domplatzes.
static var flags := [true,true,true,true,true]
var shader := ShaderMaterial.new()
var time := 0.0
var lamps: Array[CourtGlow] = []
var ash: Array[Node2D] = []
var reflections := preload("res://art/reflections.gd").new()
var shadows := Node2D.new()
var posts := [Vector2(330,330),Vector2(1270,330),Vector2(1500,820),Vector2(520,1150),Vector2(1080,1150)]
var actors: Array[Fighter] = []

func _ready() -> void:
	z_index = 7
	reflections.z_index = -13
	if get_parent().has_meta("district"):
		posts.clear()
		for lamp in get_parent().get_children():
			if lamp is CourtProp and lamp.lantern: posts.append(lamp.position)
	add_child(reflections)
	shadows.z_index = -5
	get_parent().call_deferred("add_child",shadows)
	shadows.draw.connect(draw_shadows)
	var veil := ColorRect.new()
	shader.shader = preload("res://art/night.gdshader")
	veil.material = shader
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.position = Vector2(-220,-600)
	veil.size = Vector2(2160,2800)
	veil.z_index = -1
	add_child(veil)
	for n in get_parent().get_children():
		if n is CourtBlock and n.position.y>800 and get_parent().has_meta("dom"):
			var fire := preload("res://art/ember.gd").new()
			fire.position = Vector2(0,-137.0/0.65)
			n.add_child(fire)
			ash.append(fire)
	for n in get_parent().find_children("*","Sprite2D",true,false):
		if n is CourtGlow and n.get_parent() is CourtProp: lamps.append(n)

func _process(delta: float) -> void:
	time += delta
	shader.set_shader_parameter("origin",get_viewport().canvas_transform.origin)
	shader.set_shader_parameter("zoom",WorldView.ZOOM)
	shader.set_shader_parameter("moon",flags[0])
	shader.set_shader_parameter("mist",flags[3])
	for a in ash: a.visible = flags[1]
	for a in lamps:
		var t := a.global_position.x+time*8
		a.modulate.a = a.tint.a*(0.86+sin(t)*0.13+cos(t*2.6)*0.054) if flags[1] else 0
	actors.clear()
	var room := get_parent().get_parent() as OldTown
	if room:
		actors.append(room.hero)
		for a in room.enemies:
			if is_instance_valid(a):actors.append(a)
	reflections.visible = flags[1] and get_parent().has_meta("dom")
	shadows.visible = flags[2]
	shadows.queue_redraw()
	queue_redraw()

func draw_shadows() -> void:
	for a in actors:
		if not is_instance_valid(a):continue
		var body := a.get_node_or_null("Sprite") as AnimatedSprite2D
		if not body or not body.sprite_frames:continue
		var tex := body.sprite_frames.get_frame_texture(body.animation,body.frame)
		if not tex:continue
		var direction := Vector2(.46,.79)
		if flags[1]:
			for source:Vector2 in posts:
				var v := a.global_position-source
				direction+=v.normalized()*1.7*pow(maxf(0,1-v.length()/385.0),2)
		var basis := Transform2D(Vector2(-.97 if body.flip_h else .97,0),-direction,a.global_position)
		shadows.draw_set_transform_matrix(basis)
		shadows.draw_texture(tex,-tex.get_size()*0.5 + body.offset,Color(.018,.012,.055,.59))
	shadows.draw_set_transform_matrix(Transform2D.IDENTITY)

func _draw() -> void:
	if not flags[4]:return
	for i in 590:
		var size := 0.48+fposmod(i*0.618,1.0)
		var s := time*size
		var x := fposmod(313.71*i + 19*s + 13*sin(time*1.4+i),2050)-205
		var y := fposmod(543.17*i + 73*s,2500)-520
		draw_line(Vector2(x,y),Vector2(x+size*.7,y+size*2.7),Color(.79,.91,1,.26*size),size,true)
	for actor in actors:
		if actor is Hunter:
			var u := fposmod(time*.48,1.0)
			if u>.42:continue
			for i in 6:
				var at := actor.global_position+actor.facing*(12+u*47)+Vector2(4*sin(i),-99-u*59+cos(i*4.7)*7)
				draw_circle(at,2.0+u*13.0,Color(.8,.88,1,.08*(1.0-u/.42)))
