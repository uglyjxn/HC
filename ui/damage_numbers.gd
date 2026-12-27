class_name DamageNumbers
extends RefCounted

# Schadenszahlen am Ziel, für die Nacht (hud.gd) und den Hof.
const LASTING := 0.85
# In dieser Zeit und Nähe gehört ein Treffer noch zur selben Schadenszahl.
const COUNT_UP := 0.4
const COUNT_NEAR := 60.0
const PAPER := Color("fff0d4")
var list: Array[Dictionary] = []

func hit(at: Vector2, amount: int, heavy: bool, friendly: bool) -> void:
	# Schnelle Treffer auf dieselbe Figur zählen in einer Zahl hoch, statt sich zu stapeln.
	for f: Dictionary in list:
		if f.get("sum",0) > 0 and f.friendly == friendly and f.t < COUNT_UP and f.at.distance_to(at) < COUNT_NEAR:
			f.sum += amount
			f.text = "−"+str(f.sum)
			f.heavy = f.heavy or heavy
			f.at = at
			f.t = 0.0
			return
	list.append({"at":at,"text":"−"+str(amount),"sum":amount,"heavy":heavy,"friendly":friendly,"t":0.0,"dx":randf_range(-14,14)})

func slam(at: Vector2) -> void:
	list.append({"at":at,"text":"Wandaufprall","heavy":true,"friendly":false,"t":0.0,"dx":0.0})

func shatter(at: Vector2) -> void:
	list.append({"at":at+Vector2(0,-60),"text":"Rüstung bricht","heavy":false,"friendly":false,"t":0.0,"dx":0.0})

func step(dt: float) -> void:
	for f: Dictionary in list:
		f.t += dt
	list = list.filter(func(f: Dictionary) -> bool: return f.t < LASTING)

func paint(canvas: CanvasItem, view: WorldView) -> void:
	var font := UiStyle.font("zahl")
	for f: Dictionary in list:
		var at := view.to_screen(f.at)+Vector2(f.dx,-40-f.t*46)
		var col := Color("ff6a5a") if f.friendly else (Color("ffd27a") if f.heavy else PAPER)
		col.a = clampf(1.6-f.t*1.9,0,1)
		# Springt groß auf und zieht sich in 0,12 s zusammen.
		var size := roundi((28 if f.heavy else 20)*(1.0+(0.7 if f.heavy else 0.4)*pow(maxf(0.0,1.0-f.t/0.12),2)))
		canvas.draw_string_outline(font,at-Vector2(60,0),f.text,HORIZONTAL_ALIGNMENT_CENTER,240,size,5,Color(0,0,0,col.a))
		canvas.draw_string(font,at-Vector2(60,0),f.text,HORIZONTAL_ALIGNMENT_CENTER,240,size,col)
