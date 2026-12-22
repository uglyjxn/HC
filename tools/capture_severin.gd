extends Node

# Screenshots des Kampfes gegen Severin nach art_preview_ingame/severin/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_severin.tscn
const OUT := "res://art_preview_ingame/severin/"
var main: Node
var room: OldTown

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT,file)

func begin(kind: String, seconds := 1.0) -> void:
	var boss := room.boss
	boss.cancel_preview()
	boss.position = Vector2(640,420)
	room.hero.position = Vector2(500,640)
	boss.pattern.index = boss.data.third.find(kind)
	boss.facing = boss.position.direction_to(room.hero.position)
	boss.state = Revenant.State.TELEGRAPH
	boss.timer = seconds
	boss.data.warning = seconds
	boss.pattern.prepare(boss)

# Wartet in Spielzeit, damit langsame Rechner dieselben Bilder liefern.
func play(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		await get_tree().physics_frame

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	GameState.met = {SeverinFeud.LAST: 1, SeverinFeud.DEATHS: 13, SeverinFeud.REST: 40, SeverinFeud.ACT: 2, SeverinFeud.FIGHTS: 13, SeverinFeud.FAR: 2}
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	main.menu.jump_to(main,room,"boss")
	while not main.station.visible:
		await get_tree().process_frame
	await wait(1.5)
	await shot("1_wortwechsel")
	main.station.talk.skip()
	await play(0.2)
	room.boss.health.current = 1200
	await play(0.8)
	await shot("2_zweiter_akt")
	room.boss.health.current = 600
	await play(1.2)
	await shot("3_letzter_akt")
	await play(5)
	begin("hands")
	await play(0.8)
	await shot("4_zeiger_warnung")
	await play(1.0)
	await shot("5_zeiger")
	begin("toll")
	await play(1.1)
	Input.action_press("move_right")
	await play(1.12)
	await shot("6_glocken_a")
	await play(0.1)
	await shot("6_glocken_b")
	Input.action_release("move_right")
	begin("waltz")
	await play(1.45)
	await shot("7_walzer")
	room.boss.cancel_preview()
	room.hero.health.invincible = false
	room.hero.health.immune = 0
	room.hero.receive(9999,Vector2.ZERO)
	await wait(2)
	await shot("8_abrechnung")
	get_tree().quit()
