class_name MapGround
extends Node2D

# Der ruhige Grund der Karte in Tusche: eine Fläche, der Fluss als Band und der Dom.
# Bilder aus tools/atelier/mapground.py, die Maße hier und dort gehören zusammen.
const ART: Array[String] = ["altstadt","katakomben","siele"]
const SIZE := Vector2(960,720)
const CENTER := 480.0
const START := 676.0
const SPREAD := 92.0
const STEP := 46.0
const BOSS := Vector2(480,72)
const FLOOR := Color("111622")
const SHADOW := Color("1a2030")

# Unter der Erde läuft die Karte von oben nach unten: die Treppe oben, die Gussgrube ganz unten.
const STAIRS := 58.0
const DEEP_STEP := 58.0
const PIT := Vector2(480,642)
var area := 0
var art: Texture2D

func _init() -> void:
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func refresh() -> void:
	art = load("res://assets/map/%s.webp" % ART[area])
	queue_redraw()

static func at(stop: MapGenerator.Stop) -> Vector2:
	if stop.depth < 0:
		# Der Kreuzgang liegt neben dem ersten Raum.
		return Vector2(CENTER-70,STAIRS if stop.area > 0 else START)
	if stop.area > 0:
		if stop.depth == MapGenerator.last(stop.area):
			return PIT
		if stop.depth == 0:
			return Vector2(CENTER,STAIRS)
		var down := STAIRS + stop.depth*DEEP_STEP + (22 if stop.depth > MapGenerator.AREAS[stop.area].river else 0)
		return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*10,down + stop.jitter.y*4)
	if stop.depth == MapGenerator.LAST:
		return BOSS
	if stop.depth == 0:
		return Vector2(CENTER,START)
	var y := START - stop.depth*STEP - (22 if stop.depth > MapGenerator.RIVER else 0)
	return Vector2(CENTER + (stop.lane-2)*SPREAD + stop.jitter.x*10,y + stop.jitter.y*4)

func _draw() -> void:
	if art:
		draw_texture_rect(art,Rect2(Vector2.ZERO,SIZE),false)
