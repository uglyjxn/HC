class_name FactCard
extends "res://district/seal.gd"

# Karte eines Funds. Rand, Band und Rauten zeigen die Seltenheit, der Ring den Gott.
# Nur Duos haben keine Seltenheit. Augments nennen zusätzlich, ob sie die Waffe umbauen oder einen Umbau verstärken.
const SIZE := Vector2(368,462)
const BAND := 44.0
const BOOST := Color("8fe3a0")
const REBUILD := Color("ff9a5a")

var entry: BuildManager.Entry
# Nur die gewählte Karte leuchtet.
var lit := true

static func rank(of: BuildManager.Entry) -> String:
	return of.item.slot if of.item.slot in ["Duo","Trophäe"] else BuildManager.TIERS[of.tier]

static func nature(of: BuildManager.Entry) -> String:
	return "Umbau" if of.item.rebuild else "Verstärker"

static func nature_tone(of: BuildManager.Entry) -> Color:
	return REBUILD if of.item.rebuild else BOOST

static func rank_tone(of: BuildManager.Entry) -> Color:
	if of.item.slot == "Trophäe":
		return UiStyle.TROPHY
	return UiStyle.DUO if of.item.slot == "Duo" else UiStyle.RARITY[of.tier]

func _draw() -> void:
	var ids := patron.split(" + ")
	var col := tone(ids[0])
	var rare := rank_tone(entry)
	if lit:
		for i: int in 8:
			draw_rect(Rect2(Vector2.ZERO,SIZE).grow(2+i*2),Color(rare,0.12*(1-i/8.0)),false,2)
	draw_rect(Rect2(Vector2.ZERO,SIZE),Color("101522"))
	for i: int in 20:
		draw_rect(Rect2(0,BAND+i*10,SIZE.x,10),Color(col,0.1*pow(1-i*0.05,2)))
	draw_rect(Rect2(0,0,SIZE.x,BAND),Color(rare,0.2))
	draw_rect(Rect2(Vector2.ZERO,SIZE).grow(-1),Color(rare,1.0 if lit else 0.5),false,2.5 if lit else 1.5)
	draw_line(Vector2(0,BAND),Vector2(SIZE.x,BAND),Color(rare,0.5),1)
	# Eine bis vier Rauten auf der Linie, Duos und Trophäen haben keine.
	if entry.item.slot not in ["Duo","Trophäe"]:
		for i: int in entry.tier+1:
			var v := Vector2(SIZE.x*0.5+(i-entry.tier*0.5)*20,BAND)
			draw_colored_polygon(diamond(v,9),Color("101522"))
			draw_colored_polygon(diamond(v,6),rare)
	for j: int in ids.size():
		var p := Vector2(SIZE.x*0.5+(j-(ids.size()-1)*0.5)*112,120)
		var hue := tone(ids[j])
		draw_circle(p,50,Color("0a0e18"),true,-1,true)
		draw_arc(p,50,0,TAU,64,Color(hue,0.6),1.5,true)
		if icon:
			draw_texture_rect(icon,Rect2(p-Vector2(46,46),Vector2(92,92)),false)
		else:
			glyph(self,ids[j],p,2.5,hue)

static func diamond(at: Vector2, half: float) -> PackedVector2Array:
	return PackedVector2Array([at+Vector2(0,-half),at+Vector2(half,0),at+Vector2(0,half),at+Vector2(-half,0)])
