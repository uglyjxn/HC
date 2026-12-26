class_name MarketBoard
extends Control

# Martas Auslage als Karten: Bild, Name, Wirkung und Preis. Unterseiten fragen nach dem Gott oder dem Fund.
# Kauft selbst nichts, jede Karte ruft StationMenu.choose().
const Seal := preload("res://district/seal.gd")
const GOLD := Color("f6bd63")
const RARE := Color("ffe17c")
const RED := Color("ff8a80")
const FRAME := Rect2(60,40,1160,640)
const CARD := Vector2(360,206)
const GAP := 14.0

var menu: StationMenu
# Knöpfe nach Kennung, damit der Fokus nach dem Kauf an derselben Stelle bleibt.
var buttons: Dictionary[String,Button] = {}
var kept := ""

func _init(owner_menu: StationMenu) -> void:
	menu = owner_menu
	size = Vector2(1280,720)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	hide()

func start(rect: Rect2, heading: String, words: String) -> void:
	UiStyle.clear(self)
	buttons.clear()
	UiStyle.panel(self,"inventar",rect,GOLD)
	var hp := menu.town.hero.health
	UiStyle.label(self,"%d Gold" % RunManager.gold,"fett",24,GOLD,rect.position+Vector2(34,24),260)
	UiStyle.label(self,"%d / %d LP" % [hp.current,hp.maximum],"fett",19,UiStyle.TEXT,rect.position+Vector2(rect.size.x-294,28),260,HORIZONTAL_ALIGNMENT_RIGHT)
	UiStyle.title(self,heading,30,rect.position+Vector2(260,16),rect.size.x-520,Color("fff1d2"))
	UiStyle.label(self,words,"kursiv",19,UiStyle.SOFT,rect.position+Vector2(120,64),rect.size.x-240,HORIZONTAL_ALIGNMENT_CENTER)
	show()

# Nach dem Aufbau: Fokus auf die zuletzt gewählte oder die erste offene Karte.
func finish() -> void:
	var goal: Button = buttons.get(kept)
	if goal == null or goal.disabled:
		goal = null
		for button: Button in buttons.values():
			if not button.disabled:
				goal = button
				break
	if goal:
		goal.grab_focus()

func shelf(words: String) -> void:
	var town := menu.town
	var stop := RunManager.current
	var stall := town.goods.size() <= 3
	var rect := Rect2(60,166,1160,388) if stall else FRAME
	start(rect,"Martas kleiner Stand" if stall else "Martas Auslage",words)
	for i: int in town.goods.size():
		var id := town.goods[i]
		var at := rect.position+Vector2(26+(i % 3)*(CARD.x+GAP),102+(i/3)*(CARD.y+GAP))
		var price := Market.price(id)
		# Politur gibt es, solange das Gold reicht.
		var sold := id in town.stock and id != "polish"
		var hurdle := "Ausverkauft" if sold else Market.hurdle(id,town.build)
		var tone := RARE if id in Market.RARE else (Seal.tone(Market.patron(stop)) if id == "blessing" else GOLD)
		var card := ware(id,at,tone,not hurdle and price <= RunManager.gold,price)
		if id in Market.RARE:
			UiStyle.label(card,"Rarität","menu_fett",14,RARE,Vector2(250,CARD.y-32),92,HORIZONTAL_ALIGNMENT_RIGHT)
		UiStyle.label(card,Market.title(id,stop),"titel",22,Color("fff1d2"),Vector2(122,14),226)
		passage(card,Market.text(id,stop),17,Vector2(122,50 if Market.title(id,stop).length() < 22 else 74),226)
		if hurdle:
			UiStyle.label(card,hurdle,"fett",15,UiStyle.SOFT if sold else RED,Vector2(122,CARD.y-32),226)
		else:
			UiStyle.label(card,"%d Gold" % price,"fett",19,GOLD if price <= RunManager.gold else RED,Vector2(122,CARD.y-36),130)
	leave("Zurück" if stall else "Weiterziehen",rect)
	finish()

# Erst Umbruch und Breite, dann der Text, sonst wächst das Feld auf die volle Textlänge.
func passage(parent: Node, words: String, extent: int, at: Vector2, width: float) -> void:
	var note := UiStyle.label(parent,"","text",extent,UiStyle.TEXT,at)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.size = Vector2(width,0)
	note.text = words

func ware(id: String, at: Vector2, tone: Color, open: bool, price: int) -> Button:
	var card := button(id,at,CARD,tone,open,price)
	var art: Texture2D = load("res://assets/wares/%s.png" % id)
	card.draw.connect(func() -> void:
		var fade := 1.0 if open else 0.35
		var c := Vector2(62,84)
		for i: int in 10:
			card.draw_circle(c,58-i*5,Color(tone,0.022*fade))
		card.draw_texture_rect(art,Rect2(c-Vector2(50,50),Vector2(100,100)),false,Color(1,1,1,fade)))
	return card

func button(id: String, at: Vector2, extent: Vector2, tone: Color, open: bool, price := 0) -> Button:
	var card := Button.new()
	card.position = at
	card.size = extent
	card.disabled = not open
	for state: String in ["normal","hover","focus","pressed","disabled"]:
		var box := StyleBoxFlat.new()
		var lit := state in ["hover","focus","pressed"]
		box.bg_color = Color("141a27") if state == "disabled" else (tone.darkened(0.72) if lit else tone.darkened(0.84))
		box.border_color = Color(tone,0.25) if state == "disabled" else (tone if lit else Color(tone,0.6))
		box.set_border_width_all(3 if lit else 1)
		card.add_theme_stylebox_override(state,box)
	add_child(card)
	buttons[id] = card
	if open:
		menu.actions[id] = price
		card.pressed.connect(func() -> void:
			kept = id
			menu.choose(id))
	return card

func leave(value: String, rect: Rect2, id := "leave") -> void:
	var exit := button(id,Vector2(490,rect.end.y-60),Vector2(300,42),UiStyle.Brass.GOLD,true)
	exit.text = value
	exit.add_theme_font_override("font",UiStyle.font("menu_fett"))
	exit.add_theme_font_size_override("font_size",20)

# Brief: An welchen Gott soll er gehen?
func gods() -> void:
	var rect := Rect2(140,170,1000,380)
	start(rect,"An wen?","Marta leckt die Marke an. „Schreib deutlich, die sehen schlecht.“")
	for i: int in Seal.NAMES.size():
		var god: String = Seal.NAMES[i]
		var tone := Seal.tone(god)
		var card := button("god:"+god,rect.position+Vector2(26+i*159,108),Vector2(152,190),tone,true)
		card.draw.connect(func() -> void:
			card.draw_arc(Vector2(76,76),48,0,TAU,48,Color(tone,0.6),1.5,true)
			Seal.glyph(card,god,Vector2(76,76),2.4,tone))
		UiStyle.label(card,god,"titel",22,Color("fff1d2"),Vector2(4,142),144,HORIZONTAL_ALIGNMENT_CENTER)
	leave("Doch nicht",rect,"back")
	finish()

# Politur und Spiegelscherbe: Welcher Fund?
func finds(id: String) -> void:
	var double := id == "mirror"
	start(FRAME,"Welches Augment?" if double else "Welcher Fund?","Es wirkt danach doppelt, die ganze Nacht." if double else "Er steigt um eine Seltenheit und wird damit stärker.")
	var scroll := ScrollContainer.new()
	scroll.position = FRAME.position+Vector2(26,102)
	scroll.size = Vector2(1108,456)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",12)
	grid.add_theme_constant_override("v_separation",10)
	scroll.add_child(grid)
	var build := menu.town.build
	for entry: BuildManager.Entry in (Market.doubles(build) if double else Market.shiny(build)):
		var after := BuildManager.Entry.new()
		after.item = entry.item
		after.tier = entry.tier if double else entry.tier+1
		after.level = Market.DOUBLE if double else entry.level
		var tone := FactCard.rank_tone(after)
		var row := button("find:%d" % build.active.find(entry),Vector2.ZERO,Vector2(540,124),tone,true)
		row.reparent(grid)
		row.custom_minimum_size = Vector2(540,124)
		row.draw.connect(func() -> void:
			var c := Vector2(48,62)
			var hue := Seal.tone(entry.item.patron)
			row.draw_circle(c,34,Color("090d17"))
			row.draw_arc(c,34,0,TAU,40,Color(hue,0.8),1.5,true)
			if entry.item.icon:
				row.draw_texture_rect(entry.item.icon,Rect2(c-Vector2(31,31),Vector2(62,62)),false)
			else:
				Seal.glyph(row,entry.item.patron,c,1.6,hue))
		UiStyle.label(row,entry.item.title,"titel",21,Color("fff1d2"),Vector2(96,8),250)
		UiStyle.label(row,"doppelt" if double else "%s → %s" % [BuildManager.TIERS[entry.tier],BuildManager.TIERS[after.tier]],"menu",15,tone,Vector2(300,13),228,HORIZONTAL_ALIGNMENT_RIGHT)
		var note := after.info() if entry.item.slot == "Augment" else after.info(entry)
		if after.gift() and not entry.gift():
			note += " Geschenk: "+after.gift()+"."
		passage(row,note,15,Vector2(96,40),434)
	leave("Doch nicht",FRAME,"back")
	finish()
