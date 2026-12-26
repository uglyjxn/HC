class_name FactCard
extends "res://district/seal.gd"

# Karte eines Funds. Der Rahmen und das Band oben zeigen die Seltenheit, der Schein den Gott.
# Nur Duos haben keine Seltenheit. Augments nennen zusätzlich, ob die Combo leicht oder schwer ist.
const SIZE := Vector2(368,462)
const BAND := 44.0
const EASY := Color("8fe3a0")
const HARD := Color("ff9a5a")

var entry: BuildManager.Entry

static func rank(of: BuildManager.Entry) -> String:
	return of.item.slot if of.item.slot in ["Duo","Trophäe"] else BuildManager.TIERS[of.tier]

static func effort(of: BuildManager.Entry) -> String:
	return "Schwere Combo" if of.item.hard else "Einfache Combo"

static func effort_tone(of: BuildManager.Entry) -> Color:
	return HARD if of.item.hard else EASY

static func rank_tone(of: BuildManager.Entry) -> Color:
	if of.item.slot == "Trophäe":
		return UiStyle.TROPHY
	return UiStyle.DUO if of.item.slot == "Duo" else UiStyle.RARITY[of.tier]

func _draw() -> void:
	var ids := patron.split(" + ")
	var col := tone(ids[0])
	var rare := rank_tone(entry)
	var ranked := entry.item.slot != "Duo"
	# Ab Episch leuchtet der Rand, Legendär pulsiert.
	var glow := entry.tier if ranked else 0
	if glow >= 2:
		var pulse := 0.75+0.25*sin(sweep*8) if glow == 3 else 0.7
		for i: int in 8:
			draw_rect(Rect2(Vector2.ZERO,SIZE).grow(2+i*2),Color(rare,(0.16 if glow == 3 else 0.09)*pulse*(1-i/8.0)),false,2)
	draw_rect(Rect2(Vector2.ZERO,SIZE),Color("101522"))
	for i: int in 40:
		draw_rect(Rect2(0,BAND+i*10,SIZE.x,10),Color(col,0.16*pow(1-i*0.025,3)))
	draw_rect(Rect2(0,0,SIZE.x,BAND),Color(rare,0.2+0.05*glow))
	draw_line(Vector2(0,BAND),Vector2(SIZE.x,BAND),Color(rare,0.8),1.5)
	draw_rect(Rect2(Vector2.ZERO,SIZE).grow(-1),rare,false,2.0+glow*0.7)
	preload("res://district/brass.gd").frame(self,Rect2(Vector2(5,5),SIZE-Vector2(10,10)),1.25,rare)
	if ranked:
		# Eine bis vier Rauten auf beiden Seiten des Namens.
		for side: int in [-1,1]:
			for i: int in 4:
				var v := Vector2(SIZE.x*0.5+side*(84+i*15),BAND*0.5+2)
				var gem := PackedVector2Array([v+Vector2(0,-6),v+Vector2(5,0),v+Vector2(0,6),v+Vector2(-5,0)])
				if i <= entry.tier:
					draw_colored_polygon(gem,rare)
				else:
					gem.append(gem[0])
					draw_polyline(gem,Color(rare,0.35),1,true)
	for j: int in ids.size():
		var p := Vector2(SIZE.x*0.5+(j-(ids.size()-1)*0.5)*96,107)
		var hue := tone(ids[j])
		for i: int in 14:
			draw_circle(p,56-i*3,Color(hue,0.018))
		for r: int in [38,44]:
			draw_arc(p,r,0,TAU,64,Color(hue,0.7),1,true)
		for i: int in 4:
			var a := sweep+i*PI*0.5
			draw_arc(p,49,a,a+0.93,20,Color(hue,0.56),1,true)
			preload("res://district/brass.gd").point(self,p+Vector2.from_angle(a)*49,2.4,hue)
		if icon:
			draw_texture_rect(icon,Rect2(p-Vector2(38,38),Vector2(76,76)),false)
		else:
			glyph(self,ids[j],p,1.9,hue)
	if entry.item.slot != "Augment":
		draw_line(Vector2(50,264),Vector2(318,264),Color(col,0.44),1)
