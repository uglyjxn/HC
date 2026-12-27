class_name DoorSign
extends RefCounted

# Schild an einem Raumausgang: Name und Lohn des nächsten Raums.
# Ein Medaillon ersetzt die Uhr über dem Tor und zeigt den Lohn. Der Name erscheint erst, wenn
# Elias davorsteht. Maße in Bildschirmpixeln vor dem Kamera-Zoom, Ursprung = Torschwelle.
# Grafiken aus tools/props/signs.py, Schilder dort mit vier Bildpunkten je Spielpunkt.

const ART := "res://assets/signs/%s.png"
const CREAM := Color("ffeccb")
const LOCKED := Color(0.5,0.49,0.62)
const LOOT: Dictionary[String,String] = {"Segen":"boon","Selten":"boon","Augment":"anvil","Stufe":"step","Herz":"life","Gold":"gold"}
const Seal := preload("res://district/seal.gd")
# Licht im Tor, wo kein Gott wartet.
const GLOW := Color(1.0,0.78,0.36)
# Hält die Bilder fest, sonst sind sie vor dem Zeichnen schon wieder entladen.
static var cache: Dictionary[String,Texture2D] = {}
# Mitte der Uhr über dem Tor
const CLOCK := Vector2(0,-180)

# Kampfräume zeigen ihren einen Lohn, alle anderen ihr eigenes Zeichen.
static func icon(stop: MapGenerator.Stop) -> String:
	if stop.peaceful() or stop.kind in ["mini","boss"]:
		return stop.kind
	return LOOT.get(stop.lure(),"gold")

# Der Gott, der hinter der Tür wartet, sonst leer.
static func god(stop: MapGenerator.Stop) -> String:
	return stop.patron if stop.lure() in ["Segen","Selten"] else ""

# Warnzeichen für gefährliche Räume.
static func danger(stop: MapGenerator.Stop) -> String:
	return "skull" if stop.dance else {"elite":"skull","curse":"curse"}.get(stop.kind,"")

static func art(id: String) -> Texture2D:
	if not cache.has(id):
		cache[id] = load(ART % id)
	return cache[id]

static func put(c: CanvasItem, id: String, at: Vector2, light: Color, size := 0.0) -> void:
	var picture := art(id)
	var area := picture.get_size()*0.25 if size <= 0 else Vector2.ONE*size
	c.draw_texture_rect(picture,Rect2(at-area*0.5,area),false,light)

# Zeichen in color, Breite wird bei langen Namen eingehalten.
static func write(c: CanvasItem, value: String, font: Font, size: int, at: Vector2, width: float, color: Color, edge := 0) -> void:
	while size > 10 and font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x > width:
		size -= 1
	var from := at-Vector2(width*0.5,0)
	if edge > 0:
		c.draw_string_outline(font,from,value,HORIZONTAL_ALIGNMENT_CENTER,width,size,edge,Color("0b0814"))
	c.draw_string(font,from,value,HORIZONTAL_ALIGNMENT_CENTER,width,size,color)

static func draw(c: CanvasItem, stop: MapGenerator.Stop, open: bool, near: bool, time: float) -> void:
	var light := Color.WHITE if open else LOCKED
	var patron := god(stop)
	if open:
		var pulse := 0.5+0.5*sin(time*2.4)
		var tone := Seal.tone(patron) if patron else GLOW
		for i: int in 5:
			c.draw_circle(CLOCK,54+i*7+pulse*4,Color(tone,0.11 if patron else 0.075))
		if patron:
			# Sein Licht fällt durch das Tor auf die Schwelle.
			for i: int in 8:
				c.draw_circle(Vector2(0,-46),84-i*9+pulse*5,Color(tone,0.035))
	put(c,"medal",CLOCK,light)
	var bob := Vector2(0,sin(time*2.4)*1.5 if open else 0.0)
	var champion := stop.champion() if not stop.dance else null
	if champion:
		c.draw_texture_rect(champion.trophy.icon,Rect2(CLOCK+bob-Vector2(38,38),Vector2(76,76)),false,light)
	elif patron and stop.kind != "mini":
		c.draw_texture_rect(Seal.art(patron),Rect2(CLOCK+bob-Vector2(37,37),Vector2(74,74)),false,light)
	else:
		put(c,icon(stop),CLOCK+bob,light,70)
	if danger(stop):
		put(c,danger(stop),CLOCK+Vector2(0,-50),light,46)
	if stop.kind in ["mini","boss"] and stop.lure():
		# Zwischenboss und Boss zeigen sich selbst, ihr Lohn hängt daneben.
		put(c,"coinlet",CLOCK+Vector2(41,34),light)
		if patron:
			c.draw_texture_rect(Seal.art(patron),Rect2(CLOCK+Vector2(23,16),Vector2(36,36)),false,light)
		else:
			put(c,LOOT[stop.lure()],CLOCK+Vector2(41,34),light,37)
	if stop.dance:
		# Links hängt, was die Elite des Totentanzes dazugibt.
		put(c,"coinlet",CLOCK+Vector2(-41,34),light)
		if stop.champion():
			c.draw_texture_rect(stop.champion().trophy.icon,Rect2(CLOCK+Vector2(-59,16),Vector2(36,36)),false,light)
		else:
			put(c,"anvil",CLOCK+Vector2(-41,34),light,37)
	if near and open:
		write(c,stop.title(),UiStyle.font("menu_fett"),30,Vector2(0,-86),300,Color.WHITE,9)
		write(c,stop.prize(),UiStyle.font("fett"),22,Vector2(0,-60),300,CREAM,8)
