extends "res://tools/capture_forms.gd"

# Schritte in alle Richtungen: <godot> --path . --write-movie film.avi --fixed-fps 60 res://tools/capture_gait.tscn -- gait|gait_old [Waffe]
func gait_old() -> void:
	var sprite: HunterSprite = hero.get_node("Sprite")
	for name: String in sprite.sprite_frames.get_animation_names():
		if name.begins_with("run_") and name.trim_prefix("run_").to_lower() in ["l45_s","l90_s","l135_s","back_s","r135_s","r90_s","r45_s"]:
			sprite.sprite_frames.remove_animation(name)
	await gait()

func gait() -> void:
	var args := OS.get_cmdline_user_args()
	wear(args[1] if args.size() > 1 else "sabre")
	origin = room.layout.area().get_center()
	home()
	get_tree().current_scene.view.snap()
	hoard([Vector2(190,0)],9999,["revenant"],9999.0)
	var foe: Revenant = room.enemies[0]
	facing_foe = true
	await wait(20)
	# Zurückweichen und wieder heran
	await walk(Vector2(-1,0),45)
	await walk(Vector2(1,0),40)
	await walk(Vector2(-1,0),40)
	await wait(12)
	# Um den Gegner kreisen
	for way: Vector2 in [Vector2(0,1),Vector2(1,1),Vector2(1,0),Vector2(1,-1),Vector2(0,-1),Vector2(-1,-1),Vector2(-1,0),Vector2(-1,1)]:
		await walk(way,30)
	await wait(12)
	# Blick fest nach unten, Schritte in alle Richtungen
	facing_foe = false
	for turn: Vector2 in [Vector2(0,1),Vector2(0,-1)]:
		home()
		target = hero.position+turn*4000
		for way: Vector2 in [Vector2(0,-1),Vector2(1,0),Vector2(0,1),Vector2(-1,0),Vector2(-1,-1),Vector2(1,1)]:
			await walk(way,26)
