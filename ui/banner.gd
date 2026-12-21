class_name Banner
extends CanvasLayer

# Breites Banner oben: großer gesperrter Titel, Name in Gold, Medaillon darunter.
# Einblenden 0,25 s, 2,5 s stehen, ausblenden 0,4 s. Neue Meldungen warten in der Schlange.

const SHOW := 0.25
const HOLD := 2.5
const FADE := 0.4
var page: Control
var queue: Array[Array] = []
var tween: Tween

func _ready() -> void:
	layer = 4
	process_mode = Node.PROCESS_MODE_ALWAYS
	page = UiStyle.root(self)
	page.modulate.a = 0

# heading wird gesperrt in Versalien gezeigt, icon ist ein Bild aus assets/ui (optional).
# heading wird gesperrt in Versalien gezeigt. patron zeigt darunter das Götterzeichen (optional).
func announce(heading: String, name := "", patron := "") -> void:
	queue.append([heading, name, patron])
	if not (tween and tween.is_running()):
		next()

func next() -> void:
	if queue.is_empty():
		return
	var item: Array = queue.pop_front()
	UiStyle.clear(page)
	var hue: Color = UiStyle.god_color(item[2]) if item[2] else UiStyle.Brass.GOLD
	var plate := Control.new()
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.draw.connect(func() -> void:
		var r := Rect2(190, 150, 900, 92)
		plate.draw_rect(r, Color("090d17ed"))
		plate.draw_line(r.position, Vector2(r.end.x, r.position.y), hue, 2)
		plate.draw_line(Vector2(r.position.x, r.end.y), r.end, hue, 2)
		UiStyle.Brass.frame(plate, r, 1.4, hue)
		for x: float in [r.position.x + 30, r.end.x - 30]:
			UiStyle.Brass.point(plate, Vector2(x, r.get_center().y), 6, hue)
		if item[2]:
			var p := Vector2(640, 280)
			plate.draw_circle(p, 34, Color("090d17ed"))
			for rad: float in [30.0, 35.0]:
				plate.draw_arc(p, rad, 0, TAU, 48, Color(hue, 0.8), 1.2, true)
			UiStyle.Seal.glyph(plate, UiStyle.god_of(item[2]), p, 1.5, hue))
	page.add_child(plate)
	UiStyle.title(page, item[0], 36, Vector2(190, 156 if item[1] else 170), 900)
	if item[1]:
		UiStyle.label(page, item[1], "menu_fett", 21, hue.lightened(0.2), Vector2(190, 206), 900, HORIZONTAL_ALIGNMENT_CENTER)
	if tween:
		tween.kill()
	tween = create_tween()
	tween.set_ignore_time_scale(true)
	tween.tween_property(page, "modulate:a", 1.0, SHOW).from(0.0)
	tween.tween_interval(HOLD if queue.is_empty() else HOLD * 0.6)
	tween.tween_property(page, "modulate:a", 0.0, FADE)
	tween.finished.connect(next)
