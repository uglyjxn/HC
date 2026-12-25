extends Node

# Mauszeiger: Fadenkreuz nur in der laufenden Nacht, sonst die Silberspitze.

var errors: Array[String] = []

func _ready() -> void:
	run.call_deferred()

func check(ok: bool, text: String) -> void:
	if not ok:
		errors.append(text)

func run() -> void:
	var tree := get_tree()
	SaveManager.path = "res://.godot/pointer_test_%d.json" % OS.get_process_id()
	process_mode = Node.PROCESS_MODE_ALWAYS
	Pointer.refresh()
	check(not Pointer.aiming, "außerhalb der Nacht gilt die Silberspitze")
	RunManager.begin()
	var main: Node = load("res://scenes/main/old_town.tscn").instantiate()
	tree.root.add_child(main)
	tree.current_scene = main
	await tree.process_frame
	Pointer.refresh()
	check(Pointer.aiming, "in der Nacht gilt das Fadenkreuz")
	main.pause_menu.open()
	Pointer.refresh()
	check(not Pointer.aiming, "im Pausemenü gilt die Silberspitze")
	main.pause_menu.close()
	Pointer.refresh()
	check(Pointer.aiming, "nach der Pause gilt wieder das Fadenkreuz")
	main.builds.overview()
	Pointer.refresh()
	check(not Pointer.aiming, "in der Übersicht gilt die Silberspitze")
	main.builds.close()
	check(Pointer.edge(Vector2i(1280, 720)) == 40, "Größe bei 720 Zeilen")
	check(Pointer.edge(Vector2i(1920, 1080)) == 60, "Größe bei 1080 Zeilen")
	check(Pointer.edge(Vector2i(7680, 4320)) == Pointer.LIMIT, "Obergrenze")
	if errors.is_empty():
		print("PASS: pointer")
	else:
		for text in errors:
			printerr("FAIL: ", text)
	tree.quit(errors.size())
