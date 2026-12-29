class_name BalanceMenu
extends CanvasLayer

# Balance-Werkzeug (F2 in der Nacht und im Hof, nur im Entwicklungsbuild): Regler für die Werte aus Tuning, einzelne Gegner und eine Messung der letzten Kämpfe.

signal changed
const RECT := Rect2(110,34,1060,652)
const LEFT := 150.0
const LINE := 40.0
const EXTRA: Array[String] = ["Einzelne Gegner","Messung"]

# Leer im Glockenhof.
var town: OldTown
var page: Control
var info: Label
var tally: Label
var again: Button
var tab := 0
var chosen := "revenant"

func setup(room: OldTown = null) -> void:
	town = room
	layer = 7
	process_mode = Node.PROCESS_MODE_ALWAYS
	hide()

func open() -> void:
	build_page()
	show()
	changed.emit()

func close() -> void:
	# Ein Wert, der noch im Feld steht, zählt auch ohne Enter.
	get_viewport().gui_release_focus()
	Tuning.store()
	hide()
	changed.emit()

func build_page() -> void:
	if page:
		page.hide()
		page.queue_free()
	page = UiStyle.root(self)
	UiStyle.veil(page,0.6)
	UiStyle.panel(page,"einstellungen",RECT)
	UiStyle.title(page,"Balance",28,Vector2(RECT.position.x,48),RECT.size.x)
	var names: Array = Tuning.TABS.map(func(entry: Array) -> String: return entry[0])+EXTRA
	for i: int in names.size():
		var head := UiStyle.button(page,names[i],Vector2(LEFT+i*196,96),196,turn_to.bind(i),21)
		head.focus_mode = Control.FOCUS_NONE
		if i == tab:
			head.add_theme_color_override("font_color",UiStyle.GOLD)
	info = UiStyle.footer(page,RECT,"Zahlen lassen sich eintippen   ·   "+("Mengen gelten ab dem nächsten Raum, alles andere sofort für neue Gegner" if town else "Schaden und Tempo von Elias wirken sofort, der Rest in der Nacht"))
	tally = UiStyle.label(page,"","text",16,UiStyle.SOFT,Vector2(LEFT,612))
	if tab < Tuning.TABS.size():
		var keys: Array = Tuning.TABS[tab][1]
		for i: int in keys.size():
			var row: Array = Tuning.ROWS[keys[i]]
			slider(Vector2(LEFT,146+i*LINE),row[0],[row[1],row[2],row[3],row[4]] as Array[float],row[5],row[6],Tuning.value.bind(keys[i]),func(amount: float) -> void: Tuning.put(keys[i],amount))
	elif tab == Tuning.TABS.size():
		show_foes()
	else:
		show_fights()
	var x := 440.0
	for entry: Array in [["Kopieren",copy,100],["Einfügen",paste,100],["Alles auf Standard",clear,180],["Raum neu starten",restart,170],["Zurück",close,90]]:
		var item := UiStyle.button(page,entry[0],Vector2(x,602),entry[2],entry[1],19)
		item.focus_mode = Control.FOCUS_NONE
		x += entry[2]+12
		if entry[0] == "Raum neu starten":
			again = item
	again.visible = town != null
	again.disabled = town == null or town.entry.is_empty()
	hint(again,"Derselbe Raum von vorn, mit Leben, Funden und Gold vom Eingang")
	refresh()

func hint(item: Control, text: String) -> void:
	item.mouse_entered.connect(func() -> void: info.text = text.to_upper())

func turn_to(index: int) -> void:
	get_viewport().gui_release_focus()
	tab = index
	build_page()

func refresh() -> void:
	var count := Tuning.changes()
	tally.text = "Nichts geändert" if count == 0 else ("1 Wert geändert" if count == 1 else "%d Werte geändert" % count)

static func show_number(amount: float, unit: String) -> String:
	return String.num(amount*(100.0 if unit == "%" else 1.0),2).trim_suffix(".0").replace(".",",")

# Eine Zeile: Name, Schieber, Zahlenfeld, Einheit und der Weg zurück zum Standard. limits: Standard, kleinster, größter Wert, Schritt.
func slider(at: Vector2, title: String, limits: Array[float], unit: String, help: String, read: Callable, write: Callable, width := 440.0) -> void:
	var name := UiStyle.label(page,title,"menu_fett",20,UiStyle.TEXT,at+Vector2(0,4))
	name.mouse_filter = Control.MOUSE_FILTER_STOP
	var bar := HSlider.new()
	bar.min_value = limits[1]
	bar.max_value = limits[2]
	bar.step = limits[3]
	bar.focus_mode = Control.FOCUS_NONE
	bar.scrollable = false
	bar.position = at+Vector2(250,7)
	bar.size = Vector2(width,16)
	page.add_child(bar)
	var field := LineEdit.new()
	field.position = at+Vector2(270+width,-1)
	field.size = Vector2(84,32)
	field.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	field.select_all_on_focus = true
	field.add_theme_font_override("font",UiStyle.font("zahl"))
	field.add_theme_font_size_override("font_size",18)
	page.add_child(field)
	UiStyle.label(page,unit,"text",17,UiStyle.SOFT,at+Vector2(362+width,5))
	var back := UiStyle.button(page,"Standard",at+Vector2(412+width,1),100,func() -> void: pass,16)
	back.focus_mode = Control.FOCUS_NONE
	var update := func() -> void:
		var now: float = read.call()
		bar.set_value_no_signal(now)
		field.text = show_number(now,unit)
		var same := is_equal_approx(now,limits[0])
		back.visible = not same
		field.add_theme_color_override("font_color",UiStyle.TEXT if same else UiStyle.GOLD)
		refresh()
	var apply := func(amount: float) -> void:
		write.call(amount)
		update.call()
	bar.value_changed.connect(apply)
	back.pressed.connect(func() -> void: apply.call(limits[0]))
	var typed := func() -> void:
		var text := field.text.strip_edges().replace(",",".")
		if text.is_valid_float() and field.text != show_number(read.call(),unit):
			apply.call(text.to_float()/(100.0 if unit == "%" else 1.0))
		else:
			update.call()
	field.text_submitted.connect(func(_text: String) -> void: field.release_focus())
	field.focus_exited.connect(typed)
	for item: Control in [name,bar,field,back]:
		hint(item,"%s   ·   Standard %s %s" % [help,show_number(limits[0],unit),unit])
	update.call()

# ---------- Einzelne Gegner ----------

static func foe_groups() -> Array[Array]:
	var groups: Array[Array] = []
	for region: Dictionary in MapGenerator.AREAS:
		var ids: Array = region.pool.duplicate()
		for id: String in region.pool:
			if MapGenerator.CHAMPIONS.has(id):
				ids.append(MapGenerator.CHAMPIONS[id])
		groups.append([region.name,ids+[region.mini,region.boss]])
	return groups

static func data_of(id: String) -> EnemyData:
	return load("res://data/enemies/%s.tres" % id)

static func name_of(data: EnemyData) -> String:
	return (data.alias if data.alias else data.title).get_slice(",",0).replace(" von Rabenau","")

func show_foes() -> void:
	var x := LEFT
	for group: Array in foe_groups():
		UiStyle.label(page,group[0],"menu_fett",18,UiStyle.SOFT,Vector2(x,142))
		for i: int in group[1].size():
			var id: String = group[1][i]
			var data := data_of(id)
			var item := UiStyle.button(page,("• " if Tuning.foes.has(id) else "")+name_of(data),Vector2(x+(i/5)*165,168+(i%5)*30),165,choose.bind(id),18,HORIZONTAL_ALIGNMENT_LEFT)
			item.focus_mode = Control.FOCUS_NONE
			item.clip_text = true
			item.size.x = 160
			if id == chosen:
				item.add_theme_color_override("font_color",UiStyle.GOLD)
		x += 340
	var data := data_of(chosen)
	UiStyle.label(page,name_of(data),"titel",28,UiStyle.TEXT,Vector2(LEFT,336))
	var row := 0
	for what: String in Tuning.TRAITS:
		slider(Vector2(LEFT,382+row*LINE),Tuning.TRAITS[what],Tuning.span(chosen,what),{"life":"LP","warning":"s"}.get(what,""),"Nur dieser Gegner. Die Regler für alle rechnen darauf",Tuning.trait_of.bind(chosen,what),func(amount: float) -> void: Tuning.put_trait(chosen,what,amount))
		row += 1

func choose(id: String) -> void:
	get_viewport().gui_release_focus()
	chosen = id
	build_page()

# ---------- Messung ----------

func show_fights() -> void:
	var columns := [["Raum",0,250],["Gebiet",260,150],["Gegner",410,90],["Dauer",510,90],["LP verloren",610,120],["Geänderte Werte",750,150]]
	for column: Array in columns:
		UiStyle.label(page,column[0],"menu_fett",18,UiStyle.SOFT,Vector2(LEFT+column[1],150))
	if Tuning.fights.is_empty():
		UiStyle.label(page,"Noch kein Kampf in dieser Sitzung. Nach jedem Raum steht hier, wie lange er dauerte und was er dich gekostet hat.","text",19,UiStyle.TEXT,Vector2(LEFT,200),900)
	for i: int in Tuning.fights.size():
		var fight := Tuning.fights[i]
		var cells := [fight.title,fight.area,str(fight.foes),"%d s" % roundi(fight.time),"%d%s" % [fight.toll,"  "+fight.ending if fight.ending else ""],str(fight.changes)]
		for k: int in cells.size():
			UiStyle.label(page,cells[k],"text",19,UiStyle.RED if fight.ending else UiStyle.TEXT,Vector2(LEFT+columns[k][1],186+i*40))

# ---------- Knöpfe unten ----------

func copy() -> void:
	DisplayServer.clipboard_set(Tuning.write())
	info.text = "Kopiert. Als Text sichern oder Claude schicken".to_upper()

func paste() -> void:
	var fine := Tuning.read(DisplayServer.clipboard_get())
	build_page()
	info.text = ("Werte übernommen" if fine else "In der Zwischenablage stehen keine Balance-Werte").to_upper()

func clear() -> void:
	Tuning.reset()
	build_page()

func restart() -> void:
	close()
	if town.rewind():
		get_tree().paused = false
		get_tree().reload_current_scene()

func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel") or event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_F2:
		close()
		get_viewport().set_input_as_handled()
