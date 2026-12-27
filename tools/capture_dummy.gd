extends Node

# Übungsskelett im Hof, Film und Bilder nach user://dummy/. Jede Waffenform schlägt zu.
# Aufruf mit Fenster: <godot> --path . --fixed-fps 60 res://tools/capture_dummy.tscn
# Nur ein Stück davon: -- intro oder -- sabre, die Bilder liegen dann in user://dummy/<Stück>/.
# Film: ffmpeg -framerate 30 -i %05d.jpg film.mp4
var folder := "user://dummy/"
var runner := false
var tower: Node
var hero: Hunter
var count := 0

# Wie lange welche Taste: [Taste, Bilder gedrückt, Bilder danach].
const PLAY: Dictionary[String,Array] = {
	"sabre": [["attack",75,10],["special",3,45]],
	"spear": [["attack",60,10],["special",3,65]],
	"gun": [["attack",3,25],["attack",3,60],["special",66,35]],
	"door": [["attack",3,25],["attack",60,45],["special",3,60]],
	"pair": [["attack",90,8],["special",3,50]],
	"vane": [["attack",60,8],["special",3,75]],
	"dragon": [["special",3,45],["attack",80,30]],
	"turnstile": [["attack",30,20],["special",60,50]],
}

func film(frames: int) -> void:
	for i: int in frames:
		# Nur gespeicherte Bilder zeichnen, geht nur mit --fixed-fps.
		RenderingServer.render_loop_enabled = i % 2 == 1
		await get_tree().process_frame
		if i % 2:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(folder+"%05d.jpg" % count,0.9)
			count += 1

func hof() -> void:
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	tower = get_tree().current_scene
	hero = tower.hero

func _ready() -> void:
	if not runner:
		var copy: Node = get_script().new()
		copy.runner = true
		get_tree().root.add_child.call_deferred(copy)
		return
	var only := OS.get_cmdline_user_args()
	if not only.is_empty():
		folder += only[0]+"/"
	DirAccess.make_dir_recursive_absolute(folder)
	HitFeel.fixed = 1.0/60.0
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.load_profile()
	GameState.settle(0,false)
	# Erste Rückkehr: Das Skelett stellt sich vor.
	if only.is_empty() or only[0] == "intro":
		GameState.fresh.assign(["dummy"])
		await hof()
		await film(190)
	Ledger.open_all()
	GameState.fresh.clear()
	await hof()
	for id: String in PLAY:
		if not only.is_empty() and only[0] != id:
			continue
		if id in GameState.FORMS:
			GameState.select_form(id)
		else:
			GameState.select_weapon(id)
		GameState.apply_to(hero)
		hero.controls.mouse = false
		hero.position = tower.DUMMY+(Vector2(-190,40) if id in ["gun","dragon"] else Vector2(-92,30))
		hero.facing = hero.position.direction_to(tower.DUMMY)
		tower.view.snap()
		await film(14)
		for step: Array in PLAY[id]:
			hero.facing = hero.position.direction_to(tower.DUMMY)
			Input.action_press(step[0])
			await film(step[1])
			Input.action_release(step[0])
			await film(step[2])
		await film(16)
	get_tree().quit()
