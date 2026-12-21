class_name SilverBolt
extends Node2D

enum State { FLYING, EMBEDDED, GROUND }
var state := State.FLYING
var shooter: Hunter
var target: Fighter
var direction: Vector2
var remaining := 1.1
var refundable: bool
# Speerrune: bereits durchschlagene Ziele.
var pierced: Array[RID] = []
var burn := 0.0

func launch(actor: Hunter, spent: bool) -> void:
	shooter = actor
	refundable = spent
	global_position = actor.global_position
	direction = actor.facing
	rotation = direction.angle()
	z_index = 3

func drop() -> void:
	state = State.GROUND
	remaining = 0.18
	queue_redraw()

func _physics_process(delta: float) -> void:
	remaining -= delta
	match state:
		State.FLYING:
			# Segmentprüfung verhindert das Überspringen dünner Ziele.
			var end := global_position + direction * 650 * delta
			var query := PhysicsRayQueryParameters2D.create(global_position, end, 17)
			query.collide_with_areas = true
			query.hit_from_inside = true
			query.exclude = pierced
			var hit := get_world_2d().direct_space_state.intersect_ray(query)
			if hit.is_empty():
				global_position = end
				if remaining <= 0:
					drop()
			elif hit.collider is HurtboxComponent:
				target = hit.collider.get_parent() as Fighter
				var through := shooter.build != null and pierced.size() < roundi(shooter.build.stat("pierce"))
				global_position = hit.position if through else target.global_position
				if shooter.build:
					var id:=preload("res://district/seal.gd").for_slot(shooter,"Cast")
					if id!="":
						var spark=preload("res://district/ink.gd").spawn(get_parent(),position,"hit",preload("res://district/seal.gd").tone(id),56,.33)
						spark.patron=id
					var amount := shooter.stats.roll(25)
					shooter.build.strike(target,amount, direction * 90,"cast",-1,shooter.stats.critical)
				else:
					target.receive(shooter.stats.roll(25), direction * 90)
				if through:
					pierced.append(hit.rid)
					return
				target.status.add(&"mark", get_instance_id(), 5)
				state = State.EMBEDDED
			else:
				global_position = hit.position + hit.normal * 10
				drop()
		State.EMBEDDED:
			if is_instance_valid(target) and target.status.active(&"mark", get_instance_id()):
				global_position = target.global_position - direction * 12 - Vector2(0,20)
				burn -= delta
				if burn <= 0 and shooter.build:
					burn = 0.65
					shooter.build.executor.candle(target.position)
			else:
				global_position += Vector2(0,20)
				drop()
		State.GROUND:
			if remaining <= 0 and global_position.distance_to(shooter.global_position) < 42:
				if refundable:
					shooter.ammo = mini(shooter.max_ammo, shooter.ammo + 1)
				queue_free()

func _draw() -> void:
	if state == State.GROUND:
		draw_circle(Vector2.ZERO, 16, Color("fada82"), false, 2)
	if state==State.FLYING:
		draw_line(Vector2(-57,0),Vector2.ZERO,Color("67e7ff66"),7)
		draw_line(Vector2(-35,0),Vector2.ZERO,Color("afffff"),2)
	draw_colored_polygon(PackedVector2Array([Vector2(-15,-6),Vector2(16,0),Vector2(-15,6),Vector2(-9,0)]),Color("85dbef"))
	draw_line(Vector2(-12,-4),Vector2(15,0),Color.WHITE,3)
	draw_circle(Vector2(-10,0),3,Color("ffbc50"))
