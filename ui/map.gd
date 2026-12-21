extends Node2D

# Die Karte der Nacht: ein scrollender Stadtplan mit Legende, Kreide und Raumbeschreibung.
# Gewählt wird weiterhin an den Türen. Hier plant Elias nur seinen Weg.
const Brass := preload("res://district/brass.gd")
const BOSS_SEAL := preload("res://assets/map/seal_boss.png")
const GRIM_SEAL := preload("res://assets/map/seal_grim.png")
const FACE := preload("res://assets/map/elias.png")
const GOLD := Color("dfa963")
const MINT := Color("79f6dc")
const TEXT := Color("f0ebe2")
const SOFT := Color("bdb5a8")
const DARK := Color("0d121e")
const CHALK := Color("ff5b4d")
const ECHO := Color("b9a2ff")
const HUES: Dictionary[String,Color] = {
	"fight": Color("c9d3df"), "elite": Color("ff8a62"), "curse": Color("f0557a"), "mini": Color("5fc3aa"),
	"event": Color("d4a0fe"), "shop": Color("f6bd63"), "treasure": Color("ffe17c"), "rest": Color("80ecd3"),
	"boss": Color("ff6a70"), "echo": Color("b9a2ff"),
}
const LEGEND: Dictionary[String,String] = {
	"fight": "Kampf", "elite": "Elite", "curse": "Fluch", "mini": "Kirchengrimm", "event": "Begegnung",
	"shop": "Nachtmarkt", "treasure": "Schatz", "rest": "Zuflucht", "echo": "Echo der letzten Nacht",
}
const VIEW := Rect2(24,24,942,672)
const RADIUS := 23.0
const LEGEND_TOP := 178.0
const LEGEND_STEP := 29.0

var window := Control.new()
var sheet := Node2D.new()
var ground := MapGround.new()
var marks := Node2D.new()
var side := Node2D.new()
var hover: MapGenerator.Stop
var highlight := ""
var reach: Dictionary[MapGenerator.Stop,bool] = {}
var scroll := 0.0
var goal := 0.0
var time := 0.0
var drawing := false
var dragging := false
var drag_start := Vector2.ZERO
var drag_goal := 0.0
var drag_moved := false
var drawn_seed := -1
var shown := false

func _ready() -> void:
	window.position = VIEW.position
	window.size = VIEW.size
	window.clip_contents = true
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(window)
	window.add_child(sheet)
	sheet.add_child(ground)
	marks.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	marks.draw.connect(draw_marks)
	sheet.add_child(marks)
	side.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	side.draw.connect(draw_side)
	add_child(side)

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		shown = false
		return
	if not RunManager.current:
		return
	if not shown:
		open()
	time += delta
	goal = clampf(goal + Input.get_joy_axis(0,JOY_AXIS_RIGHT_Y)*620*delta if absf(Input.get_joy_axis(0,JOY_AXIS_RIGHT_Y)) > 0.25 else goal,0,limit())
	scroll = goal if drag_moved else lerpf(scroll,goal,1-exp(-delta*14))
	sheet.position.y = -scroll
	marks.queue_redraw()
	side.queue_redraw()

func open() -> void:
	shown = true
	hover = null
	highlight = ""
	drawing = false
	dragging = false
	drag_moved = false
	reach.clear()
	spread(RunManager.current)
	if drawn_seed != RunManager.run_seed:
		drawn_seed = RunManager.run_seed
		ground.refresh()
	goal = clampf(MapGround.at(RunManager.current).y - 480,0,limit())
	scroll = goal
	sheet.position.y = -scroll
	queue_redraw()

func limit() -> float:
	return MapGround.SIZE.y - VIEW.size.y

func spread(stop: MapGenerator.Stop) -> void:
	for next: MapGenerator.Stop in stop.exits:
		if not reach.has(next):
			reach[next] = true
			spread(next)

# ---------- Eingabe ----------

func on_sheet(p: Vector2) -> Vector2:
	return p - VIEW.position + Vector2(0,scroll)

func pick(p: Vector2) -> MapGenerator.Stop:
	if not VIEW.has_point(p):
		return null
	var q := on_sheet(p)
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if MapGround.at(stop).distance_to(q) < (58.0 if stop.kind == "boss" else RADIUS*1.4):
				return stop
	return null

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or not RunManager.current or RunManager.rows.is_empty():
		return
	if event is InputEventMouseButton:
		press(make_input_local(event))
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion:
		move(make_input_local(event).position)
	elif event is InputEventKey and event.pressed and event.physical_keycode == KEY_C or event is InputEventJoypadButton and event.pressed and event.button_index == JOY_BUTTON_Y:
		wipe()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_accept"):
		if hover:
			RunManager.toggle_mark(hover)
		get_viewport().set_input_as_handled()
	else:
		for step: Array in [["ui_left",Vector2.LEFT],["ui_right",Vector2.RIGHT],["ui_up",Vector2.UP],["ui_down",Vector2.DOWN]]:
			if event.is_action_pressed(step[0]):
				walk(step[1])
				get_viewport().set_input_as_handled()
				return

func press(event: InputEventMouseButton) -> void:
	match event.button_index:
		MOUSE_BUTTON_WHEEL_UP:
			if event.pressed: goal = clampf(goal-90,0,limit())
		MOUSE_BUTTON_WHEEL_DOWN:
			if event.pressed: goal = clampf(goal+90,0,limit())
		MOUSE_BUTTON_RIGHT:
			drawing = event.pressed and VIEW.has_point(event.position)
			if drawing:
				RunManager.chalk.append(PackedVector2Array([on_sheet(event.position)]))
			elif not event.pressed and not RunManager.chalk.is_empty() and RunManager.chalk.back().size() < 3:
				RunManager.chalk.pop_back()
		MOUSE_BUTTON_LEFT:
			if event.pressed:
				dragging = VIEW.has_point(event.position)
				drag_moved = false
				drag_start = event.position
				drag_goal = goal
			else:
				if dragging and not drag_moved:
					var stop := pick(event.position)
					if stop and not stop.visited:
						RunManager.toggle_mark(stop)
				dragging = false
				drag_moved = false

func move(p: Vector2) -> void:
	if drawing:
		sketch(on_sheet(p.clamp(VIEW.position,VIEW.end)))
		return
	if dragging and (drag_moved or absf(p.y-drag_start.y) > 6):
		drag_moved = true
		goal = clampf(drag_goal - p.y + drag_start.y,0,limit())
		return
	hover = pick(p)
	highlight = ""
	if p.x > 990 and p.x < 1250:
		var line := floori((p.y - LEGEND_TOP + LEGEND_STEP*0.5)/LEGEND_STEP)
		if line >= 0 and line < LEGEND.size():
			highlight = LEGEND.keys()[line]

# Freier Kreidestrich. Räume, durch die er läuft, gelten als geplant.
func sketch(p: Vector2) -> void:
	var line: PackedVector2Array = RunManager.chalk.pop_back()
	if line[-1].distance_to(p) > 5:
		line.append(p)
		for row: Array in RunManager.rows:
			for stop: MapGenerator.Stop in row:
				if not stop.visited and stop not in RunManager.marked and MapGround.at(stop).distance_to(p) < RADIUS:
					RunManager.marked.append(stop)
	RunManager.chalk.append(line)

func wipe() -> void:
	RunManager.chalk.clear()
	RunManager.marked.clear()

# Auswahl mit Pfeiltasten oder Steuerkreuz: nächster Raum in dieser Richtung.
func walk(direction: Vector2) -> void:
	var from := hover if hover else RunManager.current
	var best := INF
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			var v := MapGround.at(stop) - MapGround.at(from)
			var along := v.dot(direction)
			if stop == from or along < 20:
				continue
			var cost := along + absf(v.dot(direction.orthogonal()))*2.2
			if cost < best:
				best = cost
				hover = stop
	if hover:
		goal = clampf(goal,MapGround.at(hover).y-560,MapGround.at(hover).y-110)
		goal = clampf(goal,0,limit())

# ---------- Zeichnen: Rahmen ----------

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0a0e18"))

func board(rect: Rect2, hue := GOLD, size := 1.0) -> void:
	side.draw_rect(rect,Color(DARK,0.97))
	for i: int in 20:
		side.draw_rect(Rect2(rect.position+Vector2(0,i*6),Vector2(rect.size.x,6)),Color(hue,0.10*pow(1-i/20.0,2)))
	side.draw_rect(rect,Color(hue,0.8),false,1.3)
	Brass.frame(side,rect,size,hue)

func write(on: CanvasItem, value: String, p: Vector2, width: float, size: int, tint: Color, kind := "fett", centered := false, spacing := 0) -> void:
	on.draw_string(UiStyle.font(kind,spacing),p,value,HORIZONTAL_ALIGNMENT_CENTER if centered else HORIZONTAL_ALIGNMENT_LEFT,width,size,tint)

func draw_side() -> void:
	if not RunManager.current:
		return
	side.draw_rect(VIEW,Color(GOLD,0.85),false,1.5)
	Brass.frame(side,VIEW,2.2)
	side.draw_line(Vector2(952,70),Vector2(952,650),Color(GOLD,0.35),1.4)
	Brass.point(side,Vector2(952,70+580*scroll/limit()),6)
	board(Rect2(984,24,272,112))
	write(side,"FALKENBRÜCK",Vector2(984,66),272,24,Color("f3d9a4"),"titel",true,7)
	write(side,"Altstadt · Februar 1880",Vector2(984,90),272,15,SOFT,"fett",true)
	write(side,"Raum %d von %d" % [RunManager.current.depth+1,RunManager.rows.size()],Vector2(984,116),272,17,MINT,"fett",true)
	board(Rect2(984,146,272,294))
	var y := LEGEND_TOP
	for kind: String in LEGEND:
		var fade := 0.4 if highlight != "" and highlight != kind else 1.0
		if highlight == kind:
			side.draw_rect(Rect2(996,y-14,248,28),Color(GOLD,0.16))
		if kind == "echo":
			draw_echo(side,Vector2(1016,y),fade)
		else:
			badge(side,kind,Vector2(1016,y),10.5,fade)
		write(side,LEGEND[kind],Vector2(1042,y+6),200,17,Color(TEXT,fade),"text")
		y += LEGEND_STEP
	draw_detail()
	board(Rect2(984,606,272,90))
	for i: int in 3:
		var pair: Array = [["Klick","Ziel ankreuzen"],["Rechts ziehen","Kreide"],["C  ·  Tab","Wischen  ·  Zurück"]][i]
		write(side,pair[0],Vector2(1004,633+i*23),112,15,GOLD)
		write(side,pair[1],Vector2(1114,633+i*23),134,15,TEXT,"text")

func draw_detail() -> void:
	var stop := hover if hover else RunManager.current
	var here := stop == RunManager.current
	board(Rect2(984,450,272,146),MINT if here else HUES[stop.kind])
	var status := "hier steht Elias" if here else ("schon besucht" if stop.visited else ("nächste Tür" if stop in RunManager.current.exits else ("erreichbar" if reach.has(stop) else "nicht mehr erreichbar")))
	write(side,stop.title(),Vector2(1004,488),236,25,MINT if here else HUES[stop.kind],"titel")
	write(side,"Raum %d · %s" % [stop.depth+1,status],Vector2(1004,511),236,15,SOFT)
	side.draw_multiline_string(UiStyle.font("text"),Vector2(1004,537),"Ende der Nacht" if stop.kind == "boss" else stop.prize(),HORIZONTAL_ALIGNMENT_LEFT,236,17,2,TEXT)
	if stop.echo:
		write(side,"Echo: +%d Erinnerungen" % RunManager.ECHO_MEMORIES,Vector2(1004,581),236,15,ECHO)

# ---------- Zeichnen: Plan ----------

func draw_marks() -> void:
	if not RunManager.current:
		return
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			for next: MapGenerator.Stop in stop.exits:
				draw_way(stop,next)
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop != RunManager.current:
				draw_stop(stop)
	draw_here()
	draw_chalk()
	# Leiser Schneefall über der Stadt
	for i: int in 46:
		var speed := 16.0 + i%5*7
		var flake := Vector2(fposmod(i*197.3 + sin(time*0.6+i)*22 - time*6,MapGround.SIZE.x),scroll + fposmod(i*131.7 + time*speed,VIEW.size.y))
		marks.draw_circle(flake,1.0+i%3*0.5,Color(0.88,0.93,1,0.5))

func draw_way(from: MapGenerator.Stop, to: MapGenerator.Stop) -> void:
	var path := MapGround.way(from,to)
	var fade := 0.35 if highlight != "" else 1.0
	if from.visited and to.visited:
		marks.draw_polyline(path,Color(0.03,0.04,0.08,0.8*fade),8,true)
		marks.draw_polyline(path,Color(MINT,fade),3.4,true)
		return
	var next := from == RunManager.current
	var open_way := next or (reach.has(from) and reach.has(to))
	var tint := Color(GOLD if next else Color("efe0bd"),(1.0 if next else 0.9 if open_way else 0.22)*fade)
	# Punkte in gleichem Abstand, bei den nächsten Türen als wandernde Striche
	var gap := 16.0 if next else 11.0
	var left := fmod(time*18,gap) if next else 5.0
	for i: int in path.size()-1:
		var v := path[i+1]-path[i]
		var length := v.length()
		while left < length:
			var p := path[i] + v*(left/length)
			if next:
				var d := v.normalized()*4.5
				marks.draw_line(p-d,p+d,Color(0.03,0.04,0.08,0.85*fade),7)
				marks.draw_line(p-d,p+d,tint,3.6)
			else:
				marks.draw_circle(p,3.6,Color(0.03,0.04,0.08,0.7*tint.a))
				marks.draw_circle(p,2.1,tint)
			left += gap
		left -= length

func glow(p: Vector2, radius: float, tint: Color) -> void:
	marks.draw_texture_rect(CourtGlow.shared_texture(),Rect2(p-Vector2(radius,radius),Vector2(radius,radius)*2),false,tint)

func draw_stop(stop: MapGenerator.Stop) -> void:
	var p := MapGround.at(stop)
	var next := stop in RunManager.current.exits
	var fade := 1.0 if stop.visited or reach.has(stop) else 0.34
	var lit := highlight != "" and (highlight == stop.kind or (highlight == "echo" and stop.echo))
	if highlight != "":
		fade = 1.0 if lit else 0.16
	if lit:
		glow(p,64,Color(HUES[stop.kind],0.8))
	elif next and highlight == "":
		glow(p,58+4*sin(time*3),Color(GOLD,0.6))
	if stop.kind == "boss":
		seal(marks,BOSS_SEAL,p,54,HUES.boss,fade)
	elif stop.visited:
		marks.draw_circle(p,20,Color(DARK,fade))
		marks.draw_circle(p,18.5,Color(Color("143039"),fade))
		marks.draw_arc(p,18.5,0,TAU,40,Color(MINT,fade),1.8,true)
		Brass.emblem(marks,stop.kind,p,0.68,Color(MINT,fade))
	else:
		badge(marks,stop.kind,p,RADIUS,fade)
	if next and highlight == "":
		marks.draw_arc(p,RADIUS*1.45,0,TAU,48,Color(GOLD,0.8),1.5,true)
		for i: int in 4:
			Brass.point(marks,p+Vector2.from_angle(i*PI*0.5+time*0.35)*RADIUS*1.45,3.2)
	if stop == hover:
		marks.draw_arc(p,62.0 if stop.kind == "boss" else RADIUS*1.6,0,TAU,48,Color.WHITE,1.8,true)
	if stop.echo:
		draw_echo(marks,p+Vector2(22,-22),fade)

# Zeichen eines Raumtyps. Gefahr ist gezackt, Ruhe ist rund mit doppeltem Ring.
func badge(on: CanvasItem, kind: String, p: Vector2, r: float, fade := 1.0) -> void:
	var hue := Color(HUES[kind],fade)
	if kind == "mini":
		seal(on,GRIM_SEAL,p,r*1.22,HUES.mini,fade)
		return
	var fine := r > 16
	if kind in ["elite","curse"]:
		var star := PackedVector2Array()
		for i: int in 16:
			star.append(p + Vector2.from_angle(i*PI/8-PI*0.5)*r*(1.0 if i%2 else 1.27))
		var rim := star.duplicate()
		rim.append(star[0])
		on.draw_polyline(rim,Color(MapGround.INK,fade),6 if fine else 3,true)
		on.draw_colored_polygon(star,Color(DARK.lerp(HUES[kind],0.1),fade))
		on.draw_polyline(rim,hue,2 if fine else 1.4,true)
		on.draw_arc(p,r*0.86,0,TAU,40,Color(hue,0.45*fade),1,true)
	else:
		on.draw_circle(p,r+(3.0 if fine else 1.5),Color(MapGround.INK,fade))
		on.draw_circle(p,r,Color(DARK.lerp(HUES[kind],0.08),fade))
		on.draw_arc(p,r,0,TAU,48,hue,2 if fine else 1.4,true)
		if kind != "fight" and fine:
			on.draw_arc(p,r-4,0,TAU,40,Color(hue,0.45*fade),1,true)
	if fine:
		for i: int in 24:
			var ray := Vector2.from_angle(i*TAU/24)
			on.draw_line(p+ray*(r-3.4),p+ray*(r-(0.5 if i%6 else -2.5)),Color(hue,0.55*fade),1,true)
	Brass.emblem(on,kind,p,r/22.0*(0.8 if fine else 0.95),hue)

func seal(on: CanvasItem, art: Texture2D, p: Vector2, r: float, hue: Color, fade: float) -> void:
	on.draw_circle(p,r+(5.0 if r > 20 else 2.0),Color(MapGround.INK,fade))
	on.draw_texture_rect(art,Rect2(p-Vector2(r,r),Vector2(r,r)*2),false,Color(1,1,1,fade))
	on.draw_arc(p,r+(3.0 if r > 20 else 1.0),0,TAU,56,Color(hue,fade),1.8,true)
	if r > 20:
		for i: int in 4:
			Brass.point(on,p+Vector2.from_angle(i*PI*0.5)*(r+3),3.4,Color(GOLD,fade))

func draw_echo(on: CanvasItem, p: Vector2, fade: float) -> void:
	on.draw_circle(p,11.5,Color(MapGround.INK,fade))
	on.draw_circle(p,9.5,Color(Color("241d46"),fade))
	on.draw_arc(p,9.5,0,TAU,28,Color(ECHO,fade),1.6,true)
	on.draw_polyline(PackedVector2Array([p+Vector2(-4,-5),p+Vector2(4,-5),p+Vector2(-4,5),p+Vector2(4,5),p+Vector2(-4,-5)]),Color(ECHO,fade),1.6,true)

func draw_here() -> void:
	var p := MapGround.at(RunManager.current)
	glow(p,76+5*sin(time*2.4),Color(MINT,0.62))
	marks.draw_circle(p,33,MapGround.INK)
	marks.draw_texture_rect(FACE,Rect2(p-Vector2(29,29),Vector2(58,58)),false)
	marks.draw_arc(p,30,0,TAU,56,MINT,2.6,true)
	Brass.point(marks,p-Vector2(0,31),4.5,MINT)

func draw_chalk() -> void:
	for line: PackedVector2Array in RunManager.chalk:
		if line.size() > 1:
			stroke(line)
	for stop: MapGenerator.Stop in RunManager.marked:
		if stop.visited:
			continue
		var p := MapGround.at(stop)
		var r := 66.0 if stop.kind == "boss" else 38.0
		var loop := PackedVector2Array()
		for i: int in 34:
			var a := i/33.0*6.9 - 1.1
			loop.append(p + Vector2.from_angle(a)*(r + i*0.12 + sin(a*3+stop.lane)*1.3))
		stroke(loop)

func stroke(line: PackedVector2Array) -> void:
	marks.draw_polyline(line,Color(CHALK,0.28),7,true)
	marks.draw_polyline(line,Color(CHALK,0.9),3.4,true)
	for i: int in range(1,line.size(),2):
		marks.draw_line(line[i-1]+Vector2(1,-0.8),line[i]+Vector2(1,-0.8),Color(1,0.86,0.8,0.55),1)
