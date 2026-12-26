extends Control
# Ende einer Nacht: wie weit es ging, was Elias bei sich hatte und was bleibt.
# Die Abrechnung erfolgt ausschließlich im RunManager.
const Brass := preload("res://district/brass.gd")
const Seal := preload("res://district/seal.gd")
const DIAL := Vector2(640,132)
const PATH := Vector2(170,1110)
const ROAD := 392.0
const SHELF := 494.0
# Mehr Funde passen nicht nebeneinander, der Rest steht als Zahl dahinter.
const SHOWN := 14
var victory := false
# Was die Nacht im Hof oder im Auftragsbuch verändert hat.
var news := ""
var elapsed := 0.0
var accent := Color("76dfd1")
var kills := 0
var finds: Array[BuildManager.Entry] = []

func present(won: bool, build: BuildManager) -> void:
	victory = won
	news = headline()
	kills = build.kills
	finds = build.active.duplicate()
	accent = UiStyle.GOLD if won else (Color("ceabff") if RunManager.expired else Color("84e5d6"))
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var page := UiStyle.root(self)
	var heading := "Die dreizehnte Glocke schweigt" if victory else ("Die Stunde ist verstrichen" if RunManager.expired else "Die Uhr schlägt wieder zwei")
	UiStyle.title(page,heading,30,Vector2(40,246),1200)
	var place := RunManager.current.title()
	var under := "Raum %d von %d  ·  %s, %s" % [RunManager.reached()+1,MapGenerator.offset(MapGenerator.AREAS.size()),place,RunManager.region().name]
	if RunManager.parting:
		UiStyle.label(page,RunManager.parting,"kursiv",20,Color("ffb3bd"),Vector2(215,300),850,HORIZONTAL_ALIGNMENT_CENTER)
	else:
		UiStyle.label(page,under,"text",20,UiStyle.SOFT,Vector2(215,300),850,HORIZONTAL_ALIGNMENT_CENTER)
	var back := UiStyle.button(page,"Zurück zum Glockenturm",Vector2(440,640),400,leave,27)
	back.grab_focus.call_deferred()
	if SaveManager.warning:
		UiStyle.label(page,SaveManager.warning,"text",15,UiStyle.ORANGE,Vector2(215,692),850,HORIZONTAL_ALIGNMENT_CENTER)
	else:
		UiStyle.label(page,"Saat %d" % RunManager.run_seed,"text",14,UiStyle.MUTED,Vector2(960,690),296,HORIZONTAL_ALIGNMENT_RIGHT)

func headline() -> String:
	if GameState.topped > 0:
		var rank := GameState.seal(GameState.topped)
		return "Neuer Rekord mit %s: %d %s" % [GameState.weapon_data().title,GameState.topped,"Schlag" if GameState.topped == 1 else "Schläge"]+("   ·   Siegel in "+UnlockMenu.WAX_NAMES[rank-1] if rank > 0 else "")
	if not GameState.fresh.is_empty():
		return "Neu im Hof: "+", ".join(GameState.fresh.map(func(id: String) -> String: return Ledger.PIECES[id].title))
	if not Ledger.owns("book"):
		return ""
	var open := Ledger.PIECES.keys().filter(Ledger.can_buy)
	if open.is_empty():
		return ""
	return "Im Auftragsbuch wartet: "+Ledger.PIECES[open[0]].title if open.size() == 1 else "Im Auftragsbuch warten %d Stücke auf dich" % open.size()

func leave() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")

func _process(dt: float) -> void:
	elapsed += dt
	queue_redraw()

func write(x: float, y: float, value: String, kind: String, size: int, tint: Color) -> void:
	var font := UiStyle.font(kind)
	draw_string(font,Vector2(x-200,y+1),value,HORIZONTAL_ALIGNMENT_CENTER,400,size,Color(0,0,0,0.8*tint.a))
	draw_string(font,Vector2(x-200,y),value,HORIZONTAL_ALIGNMENT_CENTER,400,size,tint)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0a0812b0"))
	for i: int in 30:
		draw_rect(Rect2(0,196+i*4,1280,328-i*8),Color(0.03,0.025,0.05,0.022))
	draw_dial()
	draw_road()
	draw_shelf()
	draw_gain()

func draw_dial() -> void:
	for i: int in 18:
		draw_circle(DIAL,112-i*4,Color(accent,0.014))
	draw_circle(DIAL,78,Color("0d0f1a"))
	for r: float in [62,68,82]:
		draw_arc(DIAL,r,0,TAU,96,Brass.GOLD,1.3,true)
	for i: int in 60:
		var ray := Vector2.from_angle(i*TAU/60)
		draw_line(DIAL+ray*70,DIAL+ray*(80 if i % 5 == 0 else 74),Color(accent,1.0 if i % 5 == 0 else 0.5),1.6,true)
		if i % 5 == 0:
			Brass.point(self,DIAL+ray*87,2.6,accent)
	# Der Zeiger läuft zurück auf zwei, nur nach einem Sieg springt er auf drei.
	var turn := smoothstep(0.0,1.15,elapsed)
	draw_line(DIAL,DIAL+Vector2.UP.rotated(lerpf(TAU,0,turn))*54,accent,2.5,true)
	draw_line(DIAL,DIAL+Vector2.UP.rotated(PI/3+turn*PI/6*int(victory))*37,Brass.GOLD,5,true)
	Brass.point(self,DIAL,5,accent)
	for side: int in [-1,1]:
		var from := DIAL+Vector2(116*side,0)
		draw_line(from,from+Vector2(side*250,0),Color(Brass.GOLD,0.5),1)
		Brass.point(self,from,4)
		Brass.point(self,from+Vector2(side*250,0),2.5)

# Der Weg der Nacht: jeder Raum ein Strich, jeder Boss eine Raute.
func draw_road() -> void:
	var total := MapGenerator.offset(MapGenerator.AREAS.size())
	var end := RunManager.reached()
	var walk := smoothstep(0.4,1.6,elapsed)*end
	var step := (PATH.y-PATH.x)/(total-1)
	draw_line(Vector2(PATH.x,ROAD),Vector2(PATH.y,ROAD),Color("4c4350"),2)
	draw_line(Vector2(PATH.x,ROAD),Vector2(PATH.x+walk*step,ROAD),accent,3,true)
	for area: int in MapGenerator.AREAS.size():
		var first := MapGenerator.offset(area)
		var last := first+MapGenerator.last(area)
		for i: int in range(first,last+1):
			var at := Vector2(PATH.x+i*step,ROAD)
			var lit := i <= walk+0.01
			if i == last:
				if lit:
					Brass.point(self,at,8,accent)
				else:
					draw_colored_polygon(PackedVector2Array([at-Vector2(8,0),at-Vector2(0,13),at+Vector2(8,0),at+Vector2(0,13)]),Color("5d5361"))
			else:
				draw_line(at-Vector2(0,5),at+Vector2(0,5),accent if lit else Color("5d5361"),2)
		write(PATH.x+(first+last)*0.5*step,ROAD+34,MapGenerator.AREAS[area].name,"menu_fett",18,UiStyle.TEXT if first <= end else UiStyle.MUTED)
	var here := Vector2(PATH.x+walk*step,ROAD)
	var beat := 0.5+0.5*sin(elapsed*3.2)
	draw_circle(here,13+beat*4,Color(accent,0.16))
	draw_circle(here,8,Color("100f18"))
	draw_arc(here,8,0,TAU,24,accent,2,true)
	draw_circle(here,3,UiStyle.TEXT)

# Was er bei sich trug.
func draw_shelf() -> void:
	if finds.is_empty():
		write(640,SHELF+6,"Mit leeren Taschen","kursiv",18,UiStyle.MUTED)
		return
	var count := mini(finds.size(),SHOWN)
	var gap := 58.0
	var left := 640-(count-1)*gap*0.5
	for i: int in count:
		var k := smoothstep(0.0,0.22,elapsed-1.1-i*0.06)
		if k <= 0:
			continue
		var entry := finds[i]
		var at := Vector2(left+i*gap,SHELF+(1.0-k)*14)
		var hue := UiStyle.rarity_color(entry) if entry.item.patron else Brass.GOLD
		draw_circle(at,24,Color(0.04,0.04,0.075,0.95*k))
		draw_arc(at,24,0,TAU,40,Color(hue,0.85*k),1.8,true)
		if entry.item.icon:
			draw_texture_rect(entry.item.icon,Rect2(at-Vector2(19,19),Vector2(38,38)),false,Color(1,1,1,k))
		else:
			var gods := entry.item.patron.split(" + ")
			for j: int in gods.size():
				var shift := Vector2.ZERO if gods.size() == 1 else Vector2(-7+j*14,-5+j*10)
				Seal.glyph(self,gods[j],at+shift,1.0 if gods.size() == 1 else 0.62,Color(Seal.tone(gods[j]),k))
	if finds.size() > SHOWN:
		write(left+count*gap,SHELF+6,"+%d" % (finds.size()-SHOWN),"zahl",18,UiStyle.SOFT)

func draw_gain() -> void:
	var gain := RunManager.payout()
	var count := roundi(gain*smoothstep(1.2,2.0,elapsed))
	write(640,574,"+%d Erinnerungen" % count,"zahl",32,accent)
	var line := "%d besiegt  ·  %d Funde  ·  %d Erinnerungen gesamt" % [kills,finds.size(),GameState.memories]
	write(640,602,line,"text",17,UiStyle.SOFT)
	if news:
		write(640,626,news,"fett",17,UiStyle.GOLD)
