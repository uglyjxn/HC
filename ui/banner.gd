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
func announce(heading: String, name := "", icon := "") -> void:
	queue.append([heading, name, icon])
	if not (tween and tween.is_running()):
		next()

func next() -> void:
	if queue.is_empty():
		return
	var item: Array = queue.pop_front()
	UiStyle.clear(page)
	UiStyle.sprite(page, "banner", Vector2(640, 74))
	UiStyle.title(page, item[0], 36, Vector2(150, 34 if item[1] else 48), 980)
	if item[1]:
		UiStyle.label(page, item[1], "menu_fett", 21, UiStyle.GOLD, Vector2(150, 84), 980, HORIZONTAL_ALIGNMENT_CENTER)
	if item[2]:
		UiStyle.sprite(page, item[2], Vector2(640, 158), 0.62 if str(item[2]).begins_with("relikt") else 0.5)
	if tween:
		tween.kill()
	tween = create_tween()
	tween.set_ignore_time_scale(true)
	tween.tween_property(page, "modulate:a", 1.0, SHOW).from(0.0)
	tween.tween_interval(HOLD if queue.is_empty() else HOLD * 0.6)
	tween.tween_property(page, "modulate:a", 0.0, FADE)
	tween.finished.connect(next)
