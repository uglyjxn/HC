extends CanvasLayer

# Bilder pro Sekunde in jeder Szene, an- und abschaltbar in den Einstellungen.

var label: Label

func _ready() -> void:
	# Zwischenbilder gibt es nur für Knoten, die es selbst einschalten (Figuren und Geschosse).
	# Alles andere bewegt sich ohnehin in _process, also schon in jedem Bild.
	get_tree().root.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS
	label = UiStyle.label(self, "", "zahl", 14, UiStyle.TEXT, Vector2(28, 2))

func _process(_delta: float) -> void:
	visible = SettingsMenu.value("fps")
	if visible:
		label.text = "%d FPS" % Engine.get_frames_per_second()
