class_name BossBark
extends CanvasLayer

# Einwurf im laufenden Kampf: kleines Porträt und ein Satz, ohne das Spiel anzuhalten.
const BOX := Rect2(300,516,680,84)
const TINT := Color("ff6d86")
# Wer unter der Erde spricht: Porträt und Farbe je Gebiet.
const BELOW := {1: ["res://assets/portraits/glockengiesser.png",Color("ffab52")], 2: ["res://assets/portraits/wassermann.png",Color("58f0d0")]}
const SHOW := 0.18
const FADE := 0.35

var page := Control.new()
var face := TextureRect.new()
var body: Label
var tint := TINT
var left := 0.0
var age := 0.0

static func seconds_for(text: String) -> float:
	return clampf(1.8+text.length()*0.045,3.0,6.5)

func _ready() -> void:
	layer = 2
	# Pausiert das Spiel, wartet auch der Satz.
	process_mode = Node.PROCESS_MODE_PAUSABLE
	page.size = Vector2(1280,720)
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.theme = UiStyle.theme()
	page.draw.connect(paint)
	add_child(page)
	var window := Control.new()
	window.position = BOX.position+Vector2(4,-26)
	window.size = Vector2(104,106)
	window.clip_contents = true
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(window)
	face.texture = Encounters.portrait("severin")
	face.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Ausschnitt: nur Kopf und Krone aus dem großen Porträt (1080 × 1120).
	face.size = Vector2(1080,1120)*0.226
	face.position = Vector2(-75,-58)
	window.add_child(face)
	body = UiStyle.label(page,"","text",20,UiStyle.TEXT,BOX.position+Vector2(124,8),BOX.size.x-148)
	body.size.y = BOX.size.y-16
	body.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	page.modulate.a = 0

func say(text: String) -> void:
	body.text = text
	left = seconds_for(text)
	# Oben spricht Severin.
	var deep: Array = BELOW.get(RunManager.area(),[])
	var small := not deep.is_empty()
	tint = deep[1] if small else TINT
	face.texture = load(deep[0]) if small else Encounters.portrait("severin")
	face.size = Vector2(104,106) if small else Vector2(1080,1120)*0.226
	face.position = Vector2.ZERO if small else Vector2(-75,-58)
	page.queue_redraw()
	age = 0

func _process(dt: float) -> void:
	left -= dt
	age += dt
	page.modulate.a = minf(clampf(age/SHOW,0,1),clampf(left/FADE,0,1))
	page.position.x = -14.0*(1.0-clampf(age/SHOW,0,1))

func paint() -> void:
	page.draw_rect(BOX,Color("0b0f1ae8"))
	page.draw_rect(BOX,Color(tint,0.8),false,1.5)
	page.draw_rect(Rect2(BOX.position,Vector2(4,BOX.size.y)),tint)
	UiStyle.Brass.point(page,Vector2(BOX.end.x,BOX.get_center().y),7,tint)
