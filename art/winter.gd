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
	var box := (get_parent() as RoomLayout).area()
	veil.position = box.position-Vector2(900,900)
	veil.size = box.size+Vector2(1800,2000)
	var middle := box.get_center()*Vector2(1,WorldView.PROJECTION)
	var half := box.size*Vector2(0.5,0.5*WorldView.PROJECTION)
	shader.set_shader_parameter("room",Vector4(middle.x,middle.y,half.x,half.y))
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

# Raute, die Grundform aller Flocken, Funken und Tropfen. Höhe gegen die Weltstauchung gestreckt.
func flake(at: Vector2, axis: Vector2, width: float, color: Color) -> void:
	var side := axis.orthogonal().normalized()*width
	draw_primitive(PackedVector2Array([at-axis,at+side,at+axis,at-side]),PackedColorArray([color,color,color,color]),PackedVector2Array())

func _draw() -> void:
	if not flags[4]:return
	var box := (get_parent() as RoomLayout).area().grow(260)
	# Drei Tiefen: feiner Schnee, Flocken, wenige große ganz vorn. Alle treiben mit demselben Wind.
	var gust := 1.0+0.5*sin(time*0.35)
	for layer: Array in [[230,2.2,70.0,0.50],[110,4.6,125.0,0.78],[16,13.0,300.0,0.42]]:
		var size: float = layer[1]
		for i: int in layer[0]:
			var k := 0.7+0.6*fposmod(i*0.618,1.0)
			var x := box.position.x+fposmod(313.71*i+time*layer[2]*0.55*gust*k+14*sin(time*1.3+i),box.size.x)
			var y := box.position.y+fposmod(543.17*i+time*layer[2]*k,box.size.y)
			var axis := Vector2.from_angle(time*(0.6+k)+i)*size*k
			flake(Vector2(x,y),Vector2(axis.x,axis.y*1.4),size*0.5*k,Color(0.86,0.93,1,layer[3]))
	# Windstriche ziehen einzeln durchs Bild.
	for i: int in 7:
		var u := fposmod(time*0.33+i*0.371,1.0)
		var turn := floori(time*0.33+i*0.371)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		flake(at+Vector2(520,250)*u,Vector2(105,50)*sin(u*PI),2.4,Color(0.8,0.9,1,0.32*sin(u*PI)))
	for actor in actors:
		if is_instance_valid(actor) and actor is Hunter:
			var u := fposmod(time*.48,1.0)
			if u>.42:continue
			for i in 4:
				var at := actor.global_position+actor.facing*(14+u*50)+Vector2(9*sin(i*2.4),-99-u*62+cos(i*4.7)*9)
				flake(at,Vector2(7+u*22,-3).rotated(i*0.8),4+u*11,Color(.84,.91,1,.30*(1.0-u/.42)))
