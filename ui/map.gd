extends Node2D

# Die Karte der Nacht: ruhiger Plan mit Wegen und Zeichen, daneben Legende und Raumbeschreibung.
# Gewählt wird weiterhin an den Türen. Hier plant Elias nur seinen Weg.
const Brass := preload("res://district/brass.gd")
const FACE := preload("res://assets/map/elias.png")
const GOLD := Color("dfa963")
const MINT := Color("79f6dc")
const TEXT := Color("f0ebe2")
const SOFT := Color("bdb5a8")
const DARK := Color("0c101a")
const DISC := Color("1c2333")
const PATH := Color("8f9ab3")
const CHALK := Color("ff5b4d")
const ECHO := Color("b9a2ff")
const HUES: Dictionary[String,Color] = {
	"fight": Color("c9d3df"), "elite": Color("ff8a62"), "curse": Color("f0557a"), "mini": Color("5fc3aa"),
	"event": Color("d4a0fe"), "shop": Color("f6bd63"), "treasure": Color("ffe17c"), "rest": Color("80ecd3"),
	"boss": Color("ff6a70"), "echo": Color("b9a2ff"),
}
const LEGEND: Dictionary[String,String] = {
	"fight": "Kampf", "elite": "Elite", "curse": "Fluch", "mini": "Kirchengrimm", "event": "Begegnung",
	"shop": "Nachtmarkt", "treasure": "Schatz", "rest": "Zuflucht", "echo": "Echo",
}
const VIEW := Rect2(0,0,960,720)
const RADIUS := 23.0
const LEGEND_TOP := 150.0
const LEGEND_STEP := 34.0
const COLUMN := 1000.0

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
			if MapGround.at(stop).distance_to(q) < (50.0 if stop.kind == "boss" else RADIUS*1.4):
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
	if p.x > VIEW.end.x:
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

# ---------- Zeichnen: Seitenleiste ----------

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),DARK)

func write(value: String, p: Vector2, size: int, tint: Color, kind := "fett") -> void:
	side.draw_string(UiStyle.font(kind),p,value,HORIZONTAL_ALIGNMENT_LEFT,256,size,tint)

func draw_side() -> void:
	if not RunManager.current:
		return
	write("Altstadt",Vector2(COLUMN,62),30,TEXT,"titel")
	write("Raum %d von %d" % [RunManager.current.depth+1,RunManager.rows.size()],Vector2(COLUMN,90),17,SOFT)
	var y := LEGEND_TOP
	for kind: String in LEGEND:
		var fade := 0.35 if highlight != "" and highlight != kind else 1.0
		badge(side,kind,Vector2(COLUMN+13,y),13,fade)
		write(LEGEND[kind],Vector2(COLUMN+40,y+6),17,Color(TEXT,fade),"text")
		y += LEGEND_STEP
	draw_detail()
	write("Klick: Ziel   ·   Rechts: Kreide   ·   C: Wischen",Vector2(COLUMN,690),13,Color(SOFT,0.7),"text")

func draw_detail() -> void:
	var stop := hover if hover else RunManager.current
	var here := stop == RunManager.current
	var status := "Du bist hier" if here else ("Schon besucht" if stop.visited else ("Nächste Tür" if stop in RunManager.current.exits else ("Erreichbar" if reach.has(stop) else "Nicht mehr erreichbar")))
	write(stop.title(),Vector2(COLUMN,520),25,MINT if here else HUES[stop.kind],"titel")
	write(status,Vector2(COLUMN,545),15,SOFT)
	side.draw_multiline_string(UiStyle.font("text"),Vector2(COLUMN,573),"Ende der Nacht" if stop.kind == "boss" else stop.prize(),HORIZONTAL_ALIGNMENT_LEFT,256,17,2,TEXT)
	if stop.echo:
		write("Echo: +%d Erinnerungen" % RunManager.ECHO_MEMORIES,Vector2(COLUMN,622),15,ECHO)

# ---------- Zeichnen: Plan ----------

func draw_marks() -> void:
	if not RunManager.current:
		return
	# Hellere Wege zuletzt, damit gesperrte sie nicht überdecken
	for layer: int in 3:
		for row: Array in RunManager.rows:
			for stop: MapGenerator.Stop in row:
				for next: MapGenerator.Stop in stop.exits:
					draw_way(stop,next,layer)
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop != RunManager.current:
				draw_stop(stop)
	var p := MapGround.at(RunManager.current)
	marks.draw_circle(p,33,MapGround.FLOOR)
	marks.draw_texture_rect(FACE,Rect2(p-Vector2(28,28),Vector2(56,56)),false)
	marks.draw_arc(p,29,0,TAU,56,MINT,3,true)
	draw_chalk()

func draw_way(from: MapGenerator.Stop, to: MapGenerator.Stop, layer: int) -> void:
	var a := MapGround.at(from)
	var b := MapGround.at(to)
	var fade := 0.4 if highlight != "" else 1.0
	if from.visited and to.visited:
		if layer == 2:
			marks.draw_line(a,b,Color(MINT,fade),4,true)
	elif from == RunManager.current:
		if layer == 2:
			marks.draw_line(a,b,Color(GOLD,fade),4,true)
	elif reach.has(from):
		if layer == 1:
			marks.draw_line(a,b,Color(PATH,0.75*fade),2.5,true)
	elif layer == 0:
		marks.draw_line(a,b,Color(PATH,0.16*fade),2,true)

func draw_stop(stop: MapGenerator.Stop) -> void:
	var p := MapGround.at(stop)
	var r := 44.0 if stop.kind == "boss" else RADIUS
	var fade := 1.0 if reach.has(stop) else 0.25
	if highlight != "":
		fade = 1.0 if highlight == stop.kind or highlight == "echo" and stop.echo else 0.15
	if stop.visited:
		marks.draw_circle(p,8,MINT,true,-1,true)
		return
	# Verdeckt die Wege unter dem Zeichen, auch wenn es selbst blass ist
	marks.draw_circle(p,r+4,MapGround.SHADOW if stop.kind == "boss" else MapGround.FLOOR)
	badge(marks,stop.kind,p,r,fade)
	if stop in RunManager.current.exits:
		marks.draw_arc(p,r+3,0,TAU,48,Color(GOLD,fade),3,true)
	if stop == hover:
		marks.draw_arc(p,r+8,0,TAU,48,TEXT,2,true)
	if stop.echo:
		badge(marks,"echo",p+Vector2(20,-20),10,fade)

# Flache Scheibe mit Zeichen. Nur der Kirchengrimm ist gefüllt, er kommt einmal pro Nacht vor.
func badge(on: CanvasItem, kind: String, p: Vector2, r: float, fade := 1.0) -> void:
	var hue := HUES[kind]
	on.draw_circle(p,r,Color(hue if kind == "mini" else DISC,fade),true,-1,true)
	var ink := Color(DARK if kind == "mini" else hue,fade)
	if kind == "echo":
		var s := r*0.42
		on.draw_polyline(PackedVector2Array([p+Vector2(-s,-s),p+Vector2(s,-s),p+Vector2(-s,s),p+Vector2(s,s),p+Vector2(-s,-s)]),ink,1.6,true)
	else:
		Brass.emblem(on,kind,p,r/25.0,ink)

func draw_chalk() -> void:
	for line: PackedVector2Array in RunManager.chalk:
		if line.size() > 1:
			marks.draw_polyline(line,CHALK,3,true)
	for stop: MapGenerator.Stop in RunManager.marked:
		if not stop.visited:
			marks.draw_arc(MapGround.at(stop),54.0 if stop.kind == "boss" else 33.0,0,TAU,48,CHALK,3.5,true)
