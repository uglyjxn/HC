class_name DoorSign
extends RefCounted

# Schild an einem Raumausgang: Name und Lohn des nächsten Raums.
# Vier Fassungen zur Auswahl. Maße in Bildschirmpixeln vor dem Kamera-Zoom, Ursprung = Torschwelle.
# Grafiken aus tools/props/signs.py, Schilder dort mit zwei Bildpunkten je Spielpunkt.
enum Look { MEDAL, BOARD, STREET, NOTICE }
static var look := Look.MEDAL

const ART := "res://assets/signs/%s.png"
const CREAM := Color("ffeccb")
const LOCKED := Color(0.5,0.49,0.62)
const INK := Color("24141e")
const REWARDS: Array[String] = ["gold","life","blade"]
const BONUS: Dictionary[String,String] = {"Segen":"boon","Relikt":"relic","Stufe":"step"}
# Hält die Bilder fest, sonst sind sie vor dem Zeichnen schon wieder entladen.
static var cache: Dictionary[String,Texture2D] = {}
# Mitte der Uhr über dem Tor
const CLOCK := Vector2(0,-180)

# Kampfräume zeigen ihren Lohn, alle anderen ihr eigenes Zeichen.
static func icon(stop: MapGenerator.Stop) -> String:
	if stop.peaceful() or stop.kind in ["mini","boss"]:
		return stop.kind
	return REWARDS[stop.reward]

# Warnzeichen für gefährliche Räume.
static func danger(stop: MapGenerator.Stop) -> String:
	return {"elite":"skull","curse":"curse"}.get(stop.kind,"")

static func draw(c: CanvasItem, stop: MapGenerator.Stop, open: bool, near: bool, time: float) -> void:
	var light := Color.WHITE if open else LOCKED
	match look:
		Look.MEDAL: medal(c,stop,open,near,time,light)
		Look.BOARD: board(c,stop,open,time,light)
		Look.STREET: street(c,stop,light)
		Look.NOTICE: notice(c,stop,light)

static func put(c: CanvasItem, id: String, at: Vector2, light: Color, size := 0.0) -> void:
	if not cache.has(id):
		cache[id] = load(ART % id)
	var art := cache[id]
	var area := art.get_size()*0.5 if size <= 0 else Vector2.ONE*size
	c.draw_texture_rect(art,Rect2(at-area*0.5,area),false,light)

# Zeichen in color, Breite wird bei langen Namen eingehalten.
static func write(c: CanvasItem, value: String, font: Font, size: int, at: Vector2, width: float, color: Color, edge := 0) -> void:
	while size > 10 and font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x > width:
		size -= 1
	var from := at-Vector2(width*0.5,0)
	if edge > 0:
		c.draw_string_outline(font,from,value,HORIZONTAL_ALIGNMENT_CENTER,width,size,edge,Color("0b0814"))
	c.draw_string(font,from,value,HORIZONTAL_ALIGNMENT_CENTER,width,size,color)

# 1: Das Medaillon ersetzt die Uhr. Der Name erscheint erst, wenn Elias davorsteht.
static func medal(c: CanvasItem, stop: MapGenerator.Stop, open: bool, near: bool, time: float, light: Color) -> void:
	if open:
		var pulse := 0.5+0.5*sin(time*2.4)
		for i: int in 5:
			c.draw_circle(CLOCK,54+i*7+pulse*4,Color(1.0,0.78,0.36,0.075))
	put(c,"medal",CLOCK,light)
	put(c,icon(stop),CLOCK+Vector2(0,sin(time*2.4)*1.5 if open else 0.0),light,70)
	if danger(stop):
		put(c,danger(stop),CLOCK+Vector2(0,-50),light,46)
	if BONUS.has(stop.bonus):
		put(c,"coinlet",CLOCK+Vector2(41,34),light)
		put(c,BONUS[stop.bonus],CLOCK+Vector2(41,34),light,37)
	if near and open:
		write(c,stop.title(),UiStyle.font("menu_fett"),30,Vector2(0,-86),300,Color.WHITE,9)
		write(c,stop.prize(),UiStyle.font("fett"),22,Vector2(0,-60),300,CREAM,8)

# 2: Holzschild an Ketten, schwingt leicht, sobald der Weg frei ist.
static func board(c: CanvasItem, stop: MapGenerator.Stop, open: bool, time: float, light: Color) -> void:
	var hook := Vector2(0,-160)
	var base := Transform2D(Vector2(1,0),Vector2(0,1.0/WorldView.PROJECTION),Vector2.ZERO)
	var sway := sin(time*1.7+stop.lane)*0.022 if open else 0.0
	c.draw_set_transform_matrix(base*Transform2D(sway,hook))
	put(c,"board",Vector2(0,80),light)
	put(c,icon(stop),Vector2(0,50),light,50)
	if danger(stop):
		put(c,danger(stop),Vector2(0,17),light,36)
	write(c,stop.title(),UiStyle.font("menu_fett"),25,Vector2(0,102),168,CREAM*light,4)
	write(c,stop.prize(),UiStyle.font("fett"),18,Vector2(0,124),168,UiStyle.GOLD*light,4)
	c.draw_set_transform_matrix(base)

# 3: Straßenschild aus Emaille, Zusatzschild mit dem Lohn, rundes Schild mit dem Zeichen.
static func street(c: CanvasItem, stop: MapGenerator.Stop, light: Color) -> void:
	put(c,"number",Vector2(0,-50),light)
	put(c,icon(stop),Vector2(0,-50),light,50)
	put(c,"tag",Vector2(0,-98),light)
	write(c,stop.prize(),UiStyle.font("zahl"),18,Vector2(0,-92),124,Color("14286a")*light)
	put(c,"street",Vector2(0,-134),light)
	write(c,stop.title(),UiStyle.font("menu_fett",1),26,Vector2(0,-126),176,Color.WHITE*light)
	if danger(stop):
		put(c,danger(stop),Vector2(36,-62),light,36)

# 4: Aushang im Holzschnitt, die zweite Belohnung als Siegel.
static func notice(c: CanvasItem, stop: MapGenerator.Stop, light: Color) -> void:
	var base := Transform2D(Vector2(1,0),Vector2(0,1.0/WorldView.PROJECTION),Vector2.ZERO)
	var lean: float = [-0.03,0.02,0.035,-0.018,0.026][stop.lane % 5]
	c.draw_set_transform_matrix(base*Transform2D(lean,Vector2(0,-74)))
	put(c,"notice",Vector2.ZERO,light)
	write(c,stop.title(),UiStyle.font("zahl"),24,Vector2(0,-31),142,INK)
	c.draw_line(Vector2(-66,-24),Vector2(66,-24),INK,1.8,true)
	c.draw_line(Vector2(-66,-20.5),Vector2(66,-20.5),INK,1.0,true)
	put(c,icon(stop)+"_ink",Vector2(0,9),light,60)
	for side: int in ([-1,1] if danger(stop) else []):
		put(c,danger(stop)+"_ink",Vector2(side*52,9),light,36)
	# Neben dem Siegel bleibt weniger Platz.
	var sealed := BONUS.has(stop.bonus)
	write(c,stop.base_prize(),UiStyle.font("zahl"),19,Vector2(-14 if sealed else 0,50),112 if sealed else 136,INK)
	if sealed:
		put(c,"seal",Vector2(74,40),light)
		put(c,BONUS[stop.bonus],Vector2(74,40),light,32)
	c.draw_set_transform_matrix(base)
