extends Node2D

const GOLD := Color("e8c689")
const MINT := Color("77e1cc")
const STATIONS := ["Talente","Waffen","Glockenschläge","Nacht beginnen"]
@onready var markers: Array[Marker2D] = [$Clock,$Rack,$Bells,$Gate]
@onready var hero: Hunter = $World/Hunter
const Art:=preload("res://scripts/hub/reliquary.gd")
var buttons: Array[Button] = []
var panel := UnlockMenu.new()
var nearest := 3
var screen := -1
var view := WorldView.new()
# Grenzen des Laternenhofs inklusive Wandhöhe, für die Kamera.
var world_bounds := Rect2(-1160,-1163,2320,2132)
var overlay := Control.new()
var backdrop := Control.new()
var pause_menu := PauseMenu.new()

func _ready() -> void:
	if not GameState.loaded:
		GameState.load_profile()
	RunManager.leave()
	$Clock.position=Vector2(0,40)
	$Rack.position=Vector2(-360,-300)
	$Bells.position=Vector2(0,-442)
	$Gate.position=Vector2(360,-300)
	$World/Gargoyle3.queue_free()
	$World/Lamp1.position.x=-535
	$World/Lamp2.position.x=535
	$Ground.modulate=Color("abbfea")
	$World/Fountain1.plinth=0
	$World/Fountain1.get_child(1).queue_redraw()
	view.lookahead=0
	for i in 3:
		var pool:=CourtGlow.new()
		pool.radius=270
		pool.tint=Color(.19,.88,.92,.35) if i==0 else Color(1,.52,.15,.37)
		pool.position=markers[i].position-Vector2(0,83)
		pool.z_index=-2
		add_child(pool)
	for i in [1,2,3]:
		var station:=Art.new()
		station.kind=i
		station.scale.y=1.0/WorldView.PROJECTION
		station.position=markers[i].position-Vector2(0,63)
		station.viewer=hero
		if i==2:station.scale*=.87
		var body:=StaticBody2D.new()
		body.position=station.position
		var col:=CollisionShape2D.new()
		col.shape=RectangleShape2D.new()
		col.shape.size=Vector2(128,49)
		body.add_child(col)
		add_child(body)
		$World.add_child(station)
	hero.set_physics_process(false)
	GameState.apply_to(hero)
	DialogueHook.request(&"tower_arrival")
	for i: int in markers.size():
		var button := Button.new()
		button.position = markers[i].position - Vector2(104,0)
		button.size = Vector2(208,39)
		style(button)
		button.focus_mode = Control.FOCUS_NONE
		button.add_theme_font_size_override("font_size",18)
		button.pressed.connect(open.bind(i))
		$Interface.add_child(button)
		buttons.append(button)
	panel.changed.connect(func() -> void: GameState.apply_to(hero))
	panel.closed.connect(func() -> void:
		screen = -1
		refresh())
	$Interface.add_child(panel)
	add_child(view)
	view.lookahead = 0
	view.setup(hero, world_bounds)
	for node: Node in get_tree().get_nodes_in_group(&"court_occluder"):
		if is_ancestor_of(node):
			node.viewer = hero
	var sky := CanvasLayer.new()
	sky.layer = -1
	add_child(sky)
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	backdrop.draw.connect(draw_backdrop)
	sky.add_child(backdrop)
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.draw.connect(draw_overlay)
	$Interface.add_child(overlay)
	$Interface.move_child(overlay,0)
	pause_menu.hub = true
	pause_menu.quit.connect(func() -> void: get_tree().change_scene_to_file.call_deferred("res://scenes/title/title.tscn"))
	add_child(pause_menu)
	UiStyle.label(overlay,"Esc  ·  Menü","menu",17,GOLD,Vector2(1166,684))
	place_buttons()
	refresh()

func place_buttons() -> void:
	for i: int in buttons.size():
		var pos:=view.to_screen(markers[i].position)-Vector2(104,0)
		var body:=Rect2(view.to_screen(hero.position)-Vector2(42,112)*WorldView.ZOOM,Vector2(84,123)*WorldView.ZOOM)
		if Rect2(pos,Vector2(208,39)).intersects(body):pos.y=body.position.y-47
		buttons[i].position=pos

func refresh() -> void:
	for i: int in buttons.size():
		# Schild nur an der Station in Reichweite, die Tasten 1 bis 4 gehen immer.
		buttons[i].visible = not panel.visible and i == nearest
		buttons[i].text = ("E / A   ·   " if i == nearest else "") + STATIONS[i]
		buttons[i].modulate = MINT if i == nearest else Color.WHITE
	overlay.visible = not panel.visible
	overlay.queue_redraw()

func _physics_process(dt: float) -> void:
	if panel.visible or pause_menu.visible or screen == 3 or not is_inside_tree():
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	# Wände, Gitter und Requisiten begrenzen den Hof über ihre Kollisionen.
	hero.facing = hero.controls.aim(hero)
	hero.velocity = movement*295
	hero.move_and_slide()
	var next := -1
	var closest := 155.0
	for i: int in markers.size():
		var distance := hero.position.distance_to(markers[i].position)
		if distance < closest:
			closest = distance
			next = i
	view.step(dt)
	place_buttons()
	backdrop.queue_redraw()
	if next != nearest:
		nearest = next
		refresh()
	if nearest >= 0 and Input.is_action_just_pressed("interact"):
		open(nearest)

func _input(event: InputEvent) -> void:
	if pause_menu.visible:
		return
	if event.is_action_pressed("pause") and not panel.visible and screen != 3:
		pause_menu.open()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and not panel.visible:
		if event.keycode in [KEY_1,KEY_2,KEY_3,KEY_4]:
			open(event.keycode-KEY_1)
			get_viewport().set_input_as_handled()
			return
	if panel.visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()

func close() -> void:
	panel.close()

func open(index: int) -> void:
	screen = index
	if index == 3:
		get_tree().change_scene_to_file.call_deferred("res://scenes/main/old_town.tscn")
		return
	panel.open(index)
	refresh()

# Hintergrund hinter dem Hof: Dächer der Domstadt mit leichter Parallaxe.
func draw_backdrop() -> void:
	var cam := WorldView.project(view.focus)
	backdrop.draw_rect(Rect2(0,0,1280,720),Color("0c0b18"))
	for j: int in 40:
		var x := fposmod(j*44 - cam.x*0.25, 1760.0) - 240
		var y := 145 + sin(j*8)*102 - cam.y*0.24 - 150
		var roof := PackedVector2Array([Vector2(x-31,720),Vector2(x-31,y),Vector2(x,y-58-(j%4)*19),Vector2(x+31,y),Vector2(x+31,720)])
		backdrop.draw_colored_polygon(roof, Color("17192a") if j % 3 == 0 else Color("131423"))
		for k: int in 4:
			backdrop.draw_rect(Rect2(x-14+9*k,y+16,3,13),Color("efaa4b66"))

func style(btn:Button)->void:
	btn.add_theme_font_size_override("font_size",16)
	btn.add_theme_color_override("font_color",Color("f1debb"))
	btn.add_theme_color_override("font_disabled_color",Color("93919c"))
	for key in ["normal","focus","pressed","hover","disabled"]:
		var box:=StyleBoxFlat.new()
		var lit:bool=key in ["focus","pressed","hover"]
		box.bg_color=Color("4e3527") if lit else Color("101928f5")
		box.border_color=Color("ffcc75") if lit else Color("484455" if key=="disabled" else "886644")
		box.set_border_width_all(1)
		box.border_width_left=5 if lit else 2
		box.set_corner_radius_all(4)
		btn.add_theme_stylebox_override(key,box)

func draw_overlay()->void:
	for i: int in 24:
		overlay.draw_rect(Rect2(0,720-i*2,1280,2),Color(.02,.03,.06,.6*(1.0-i/24.0)))
	hint(36,"%d Erinnerungen"%GameState.memories,16,MINT,HORIZONTAL_ALIGNMENT_RIGHT)
	hint(704,SaveManager.warning if SaveManager.warning else "WASD   Bewegen      E   Benutzen      1 bis 4   Stationen",14,GOLD,HORIZONTAL_ALIGNMENT_CENTER)

func hint(y: float, value: String, size: int, tint: Color, align: HorizontalAlignment) -> void:
	overlay.draw_string_outline(UiStyle.font("menu_fett"),Vector2(28,y),value,align,1224,size,5,Color(0,0,0,.8))
	overlay.draw_string(UiStyle.font("menu_fett"),Vector2(28,y),value,align,1224,size,tint)
