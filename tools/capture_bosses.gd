extends Node

# Alle sechs Bosse im echten Raum: Stand, Gang, jeder Angriff in drei Bildern, Tod. Nach art_preview_ingame/bosse/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_bosses.tscn [-- church_grim ...]
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/bosse/"
const BOSSES: Array[String] = ["church_grim","ancient_vampire","rattenkoenig_alt","glockengiesser","hakenmann","wassermann"]
var main: Node
var room: OldTown

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT,file)

# Wartet in Spielzeit, damit langsame Rechner dieselben Bilder liefern.
func play(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		await get_tree().physics_frame

func clear() -> void:
	for enemy: Revenant in room.enemies.duplicate():
		enemy.cancel_preview()
		enemy.queue_free()
	room.enemies.clear()
	room.boss = null

func show_boss(id: String) -> void:
	var center: Vector2 = room.layout.camera_bounds().get_center()
	clear()
	room.hero.position = center+Vector2(150,130)
	main.view.snap()
	var boss := room.spawn(id,center+Vector2(-170,-60))
	boss.state = Revenant.State.IDLE
	boss.timer = 1.0
	boss.facing = Vector2(1,0.8).normalized()
	await play(0.5)
	await shot(id+"_0_stand")
	await play(0.8)
	await shot(id+"_1_gang")
	var number := 2
	for kind: String in boss.data.patterns:
		boss.cancel_preview()
		boss.position = center+Vector2(-130,-40)
		boss.facing = boss.position.direction_to(room.hero.position)
		boss.pattern.index = boss.data.patterns.find(kind)
		boss.state = Revenant.State.TELEGRAPH
		boss.timer = boss.data.warning
		boss.pattern.prepare(boss)
		await play(boss.data.warning-0.1)
		await shot("%s_%d_%s_a" % [id,number,kind])
		await play(0.17)
		await shot("%s_%d_%s_b" % [id,number,kind])
		await play(0.3)
		await shot("%s_%d_%s_c" % [id,number,kind])
		await play(0.7)
		number += 1
	boss.cancel_preview()
	# Sonst gilt der Raum als geschafft und die Segenswahl geht auf.
	RunManager.cleared = true
	boss.health.current = 1
	boss.health.armor = 0
	boss.health.hurt(9999,0)
	await play(0.7)
	await shot("%s_%d_tod" % [id,number])
	await play(1.2)
	RunManager.cleared = false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await play(1)
	var wanted := OS.get_cmdline_user_args()
	for id: String in BOSSES:
		if wanted.is_empty() or id in wanted:
			await show_boss(id)
	get_tree().quit()
