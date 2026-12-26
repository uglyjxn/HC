class_name MareShade
extends Node2D

# Zurückgelassener Schatten des Nachtmahrs. Er bläht sich auf und platzt.
const FUSE := 0.95
const SIZE := 112.0
const TONE := Color("e16bcc")
var source: Revenant
var left := FUSE
var sprite := AnimatedSprite2D.new()

static func leave(actor: Revenant) -> void:
	var shade := MareShade.new()
	shade.source = actor
	shade.position = actor.position
	var original := actor.get_node("Sprite") as AnimatedSprite2D
	shade.sprite.sprite_frames = original.sprite_frames
	shade.sprite.animation = original.animation
	shade.sprite.frame = original.frame
	shade.sprite.offset = original.offset
	shade.sprite.scale = original.scale
	shade.sprite.modulate = Color(0.32,0.12,0.45,0.8)
	shade.add_child(shade.sprite)
	actor.get_parent().add_child(shade)

func _physics_process(dt: float) -> void:
	if RunManager.cleared or not is_instance_valid(source) or source.health.current <= 0:
		queue_free()
		return
	left -= dt*(source.build.executor.pace() if source.build else 1.0)
	sprite.modulate.a = 0.55+0.35*sin(left*30)
	queue_redraw()
	if left <= 0:
		HitboxComponent.create(source,Vector2.RIGHT,SIZE,360,source.data.damage,240).position = position
		preload("res://district/ink.gd").spawn(get_parent(),position,"ring",TONE,SIZE,.45)
		Sound.play("blast",global_position,-4)
		queue_free()

func _draw() -> void:
	var share := 1.0-left/FUSE
	draw_circle(Vector2.ZERO,SIZE,Color(TONE,0.12))
	draw_circle(Vector2.ZERO,SIZE*share,Color(TONE,0.2))
	draw_arc(Vector2.ZERO,SIZE,0,TAU,64,Color(TONE,0.9),3,true)
