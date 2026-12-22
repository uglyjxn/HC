extends Control
# Die Abrechnung erfolgt ausschließlich im RunManager.
const Brass := preload("res://district/brass.gd")
const GOLD := Color("efc889")
const CREAM := Color("fff0d9")
var victory := false
var first_win := false
var elapsed := 0.0
var accent := Color("76dfd1")
var kills := 0
var finds := 0

func present(won: bool, first: bool, build: BuildManager) -> void:
	victory = won
	first_win = first
	kills = build.kills
	finds = build.active.size()
	accent = GOLD if won else (Color("ceabff") if RunManager.expired else Color("84e5d6"))
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := Button.new()
	back.position = Vector2(452,546)
	back.size = Vector2(376,52)
	back.text = "Zum Glockenturm    ·    Enter / A"
	back.add_theme_font_size_override("font_size",18)
	for state in ["normal","focus","hover","pressed"]:
		var box := StyleBoxFlat.new()
		box.bg_color = Color("172331") if state=="normal" else Color("304053")
		box.border_color = accent
		box.set_border_width_all(1)
		box.set_corner_radius_all(4)
		back.add_theme_stylebox_override(state,box)
	back.pressed.connect(func() -> void:
		back.disabled = true
		get_tree().paused = false
		get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn"))
	add_child(back)
	back.grab_focus.call_deferred()

func _process(dt: float) -> void:
	elapsed += dt
	queue_redraw()

func text_at(x: float, y: float, width: float, value: String, size: int, tint: Color) -> void:
	draw_string(ThemeDB.fallback_font,Vector2(x-width/2,y),value,HORIZONTAL_ALIGNMENT_CENTER,width,size,tint)

func _draw() -> void:
	var panel := Rect2(192,62,896,596)
	draw_rect(panel,Color("0c1220f9"))
	draw_rect(panel,GOLD,false,1)
	Brass.frame(self,panel,2.4)
	var center := Vector2(640,181)
	for i in 18:
		draw_circle(center,103-i*4,Color(accent,.012))
	for r in [64,70,83]:
		draw_arc(center,r,0,TAU,96,GOLD,1.3,true)
	for j in 60:
		var ray := Vector2.from_angle(j*TAU/60)
		draw_line(center+ray*71,center+ray*(82 if j%5==0 else 76),accent,1.6,true)
		if j%5==0:Brass.point(self,center+ray*88,2.6,accent)
	var phase := smoothstep(0.0,1.15,elapsed)
	var hand := Vector2.UP.rotated(lerpf(TAU,0,phase))*54
	draw_line(center,center+hand,accent,2.5,true)
	draw_line(center,center+Vector2.UP.rotated(PI/3+phase*PI/6*int(victory))*37,GOLD,5,true)
	Brass.point(self,center,5,accent)
	for side in [-1,1]:
		var start := center+Vector2(119*side,0)
		draw_line(start,start+Vector2(side*224,0),Color(GOLD,.65),1)
		Brass.point(self,start,4)
		for j in 9:
			var p := start+Vector2(side*(21+j*20),0)
			Brass.point(self,p,1.7+sin(j+elapsed*2),accent)
	text_at(640,302,800,"03:00   ·   KATAKOMBEN" if victory else "02:00   ·   FALKENBRÜCK",16,accent)
	var title := "Die dreizehnte Glocke schweigt" if victory else ("Die Stunde ist verstrichen" if RunManager.expired else "Die Uhr schlägt wieder zwei")
	text_at(640,354,840,title,35,CREAM)
	var values := [str(RunManager.reached()+1)+" / "+str(MapGenerator.offset(MapGenerator.AREAS.size())),str(kills),str(finds),"+"+str(RunManager.payout())]
	for i in 4:
		var x := 352+i*192
		text_at(x,417,184,values[i],25,accent if i==3 else CREAM)
		text_at(x,445,184,["Raum","Besiegt","Segen & Relikte","Erinnerungen"][i],15,GOLD)
		if i<3:draw_line(Vector2(x+96,390),Vector2(x+96,450),Color("66503b"),1)
	text_at(640,505,830,("Glockenschläge freigeschaltet" if first_win else "Gold und Funde vergehen")+"    ·    Erinnerungen gesamt  "+str(GameState.memories),18,accent)
	if RunManager.parting:
		draw_string(UiStyle.font("text"),Vector2(215,476),RunManager.parting,HORIZONTAL_ALIGNMENT_CENTER,850,18,Color("ff9aac"))
	text_at(640,633,842,SaveManager.warning if SaveManager.warning else "Saat  "+str(RunManager.run_seed),14,GOLD)
