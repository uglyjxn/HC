class_name KeyRow
extends Control

# Tastenfolge eines Augments als Plättchen mit Pfeilen dazwischen, bei Bedarf in zwei Zeilen.
const WIDTH := 340.0
const HEIGHT := 26.0
const GAP := 18.0

var keys: PackedStringArray

func _init(combo: String) -> void:
	keys = combo.split(" › ")
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _draw() -> void:
	var font := UiStyle.font("fett")
	var rows: Array[Array] = [[]]
	var widths: Array[float] = [0.0]
	for key: String in keys:
		var wide := font.get_string_size(key,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+16
		if widths[-1] > 0 and widths[-1]+GAP+wide > WIDTH:
			rows.append([])
			widths.append(0.0)
		widths[-1] += wide+(GAP if not rows[-1].is_empty() else 0.0)
		rows[-1].append([key,wide])
	var y := 0.0 if rows.size() > 1 else 15.0
	var first := true
	for i: int in rows.size():
		var x := (WIDTH-widths[i])*0.5
		for chip: Array in rows[i]:
			if not first:
				var tip := Vector2(x-GAP*0.5+3 if chip != rows[i][0] else x-7,y+HEIGHT*0.5)
				draw_polyline(PackedVector2Array([tip+Vector2(-5,-5),tip,tip+Vector2(-5,5)]),Color("dfa963"),2,true)
			first = false
			var box := Rect2(x,y,chip[1],HEIGHT)
			draw_rect(box,Color("26303f"))
			draw_rect(Rect2(x,y+HEIGHT-3,chip[1],3),Color("0b0f18"))
			draw_rect(box,Color("8b7650"),false,1)
			draw_string(font,Vector2(x+8,y+18),chip[0],HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("fff1d2"))
			x += chip[1]+GAP
		y += HEIGHT+6
