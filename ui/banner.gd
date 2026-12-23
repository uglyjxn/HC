class_name Banner
extends CanvasLayer

# Schmales Banner am oberen Rand: großer gesperrter Titel, Name in Gold, Medaillon darunter.
# Einblenden 0,25 s, 2,5 s stehen, ausblenden 0,4 s. Neue Meldungen warten in der Schlange.

const SHOW := 0.25
const HOLD := 2.5
const FADE := 0.4
const SIZE := Vector2(480, 58)
var top := 14.0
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
# hold kürzt Meldungen, die mitten im Kampf kommen.
func announce(heading: String, name := "", patron := "", hold := HOLD) -> void:
	queue.append([heading, name, patron, hold])
	if not (tween and tween.is_running()):
		next()

func next() -> void:
	if queue.is_empty():
		return
	var item: Array = queue.pop_front()
	UiStyle.clear(page)
	var hue: Color = UiStyle.god_color(item[2]) if item[2] else UiStyle.Brass.GOLD
	# Lange Namen verbreitern die Tafel, statt umzubrechen.
	var heading: String = item[0].to_upper()
	var wide := UiStyle.font("titel", 9).get_string_size(heading, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
	wide = maxf(wide, UiStyle.font("menu_fett").get_string_size(item[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x)
	var span := maxf(SIZE.x, wide + 100)
	var r := Rect2(640 - span * 0.5, top, span, SIZE.y)
	var plate := Control.new()
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.draw.connect(func() -> void:
		plate.draw_rect(r, Color("090d17ed"))
		plate.draw_line(r.position, Vector2(r.end.x, r.position.y), hue, 2)
		plate.draw_line(Vector2(r.position.x, r.end.y), r.end, hue, 2)
		UiStyle.Brass.frame(plate, r, 0.85, hue)
		for x: float in [r.position.x + 20, r.end.x - 20]:
			UiStyle.Brass.point(plate, Vector2(x, r.get_center().y), 4, hue)
		if item[2]:
			var p := Vector2(640, r.end.y + 38)
			plate.draw_circle(p, 34, Color("090d17ed"))
			for rad: float in [30.0, 35.0]:
				plate.draw_arc(p, rad, 0, TAU, 48, Color(hue, 0.8), 1.2, true)
			UiStyle.Seal.glyph(plate, UiStyle.god_of(item[2]), p, 1.5, hue))
	page.add_child(plate)
	UiStyle.title(page, item[0], 21, Vector2(r.position.x, r.position.y + (3 if item[1] else 15)), r.size.x)
	if item[1]:
		UiStyle.label(page, item[1], "menu_fett", 15, hue.lightened(0.2), Vector2(r.position.x, r.position.y + 32), r.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if tween:
		tween.kill()
	tween = create_tween()
	tween.set_ignore_time_scale(true)
	tween.tween_property(page, "modulate:a", 1.0, SHOW).from(0.0)
	tween.tween_interval(item[3] if queue.is_empty() else item[3] * 0.6)
	tween.tween_property(page, "modulate:a", 0.0, FADE)
	tween.finished.connect(next)
