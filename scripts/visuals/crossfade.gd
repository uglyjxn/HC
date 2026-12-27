class_name Crossfade
extends Sprite2D

# Weicher Übergang zwischen zwei Bewegungen: Das letzte Bild der alten liegt noch kurz über der neuen.
const TIME := 0.07
var left := 0.0

static func on(body: AnimatedSprite2D) -> Crossfade:
	var fade := Crossfade.new()
	fade.use_parent_material = true
	fade.visible = false
	body.add_child(fade)
	return fade

# Vor dem Wechsel aufrufen, solange der Körper noch das alte Bild zeigt.
func catch_frame() -> void:
	var body := get_parent() as AnimatedSprite2D
	if body.sprite_frames == null or not body.sprite_frames.has_animation(body.animation):
		return
	texture = body.sprite_frames.get_frame_texture(body.animation,body.frame)
	offset = body.offset
	flip_h = body.flip_h
	left = TIME
	modulate.a = 1.0
	visible = true

func cut() -> void:
	left = 0.0
	visible = false
	# Sonst hält das alte Bild einen ganzen Bogen im Speicher.
	texture = null

func _process(delta: float) -> void:
	if left <= 0:
		return
	left -= delta
	if left <= 0:
		cut()
	else:
		modulate.a = left/TIME
