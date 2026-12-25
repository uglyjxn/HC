extends Node

# Mauszeiger: in der Nacht das Fadenkreuz, in jedem Menü und im Glockenturm die Silberspitze.
# Alle Menüs der Nacht halten das Spiel an, daran ist der Wechsel zu erkennen.

# Kantenlänge bei 720 Bildzeilen. Systemzeiger wachsen nicht mit dem Fenster, darum die Umrechnung.
const SIZE := 40.0
const LIMIT := 128
# Klickpunkt als Anteil der Kantenlänge.
const TIP := Vector2(0.032, 0.046)
const MIDDLE := Vector2(0.5, 0.5)
const ARROW: Texture2D = preload("res://assets/pointers/silberspitze.png")
const CROSS: Texture2D = preload("res://assets/pointers/fadenkreuz.png")

var aiming := false
var pixels := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	refresh()

func _process(_delta: float) -> void:
	refresh()

func refresh() -> void:
	var fight := in_fight()
	var wanted := edge(get_window().size)
	if fight == aiming and wanted == pixels:
		return
	aiming = fight
	pixels = wanted
	var image := (CROSS if aiming else ARROW).get_image()
	image.resize(pixels, pixels, Image.INTERPOLATE_LANCZOS)
	var hotspot := (MIDDLE if aiming else TIP) * pixels
	for shape: Input.CursorShape in [Input.CURSOR_ARROW, Input.CURSOR_POINTING_HAND]:
		Input.set_custom_mouse_cursor(image, shape, hotspot)

func in_fight() -> bool:
	var scene := get_tree().current_scene
	return scene != null and scene.scene_file_path.begins_with("res://scenes/main/") and not get_tree().paused

static func edge(window: Vector2i) -> int:
	return clampi(roundi(SIZE * minf(window.x / 1280.0, window.y / 720.0)), 24, LIMIT)
