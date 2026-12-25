extends CanvasLayer

# Bilder pro Sekunde in jeder Szene, an- und abschaltbar in den Einstellungen.

var label: Label

func _ready() -> void:
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS
	label = UiStyle.label(self, "", "zahl", 14, UiStyle.TEXT, Vector2(28, 2))

func _process(_delta: float) -> void:
	visible = SettingsMenu.value("fps")
	if visible:
		label.text = "%d FPS" % Engine.get_frames_per_second()
