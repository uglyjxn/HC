class_name SilverBolt
extends Node2D

enum State { FLYING, EMBEDDED, GROUND, RETURN }
var state := State.FLYING
var shooter: Hunter
var target: Fighter
var direction: Vector2
var remaining := 1.1
var refundable: bool
# Speerrune: bereits durchschlagene Ziele.
var pierced: Array[RID] = []
var burn := 0.0
# Unter 1: Seitenkeil von Hugin und Munin. Er bleibt nicht stecken und liegt nicht herum.
var share := 1.0
# Glutkeil: Zeit bis zur Explosion.
var fuse := 0.8
# Rückruf: Schaden auf dem Heimweg und schon getroffene Gegner.
var homeward := 0
var passed: Array[int] = []

func launch(actor: Hunter, spent: bool) -> void:
	shooter = actor
	refundable = spent
	global_position = actor.global_position
	direction = actor.facing
	rotation = direction.angle()
	z_index = 3

func lend(angle: float, part: float) -> void:
	direction = direction.rotated(angle)
	rotation = direction.angle()
	share = part

# Fliegt zu Elias zurück und trifft unterwegs alles auf seinem Weg.
func comeback(power: int) -> void:
	if state not in [State.EMBEDDED,State.GROUND] or share < 1:
		return
	state = State.RETURN
	homeward = power
	passed.clear()
	queue_redraw()

func drop() -> void:
	if share < 1:
		queue_free()
		return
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
					var amount := roundi(shooter.stats.roll(25)*share)
					shooter.build.strike(target,amount, direction * 90,"cast",-1,shooter.stats.critical)
				else:
					target.receive(shooter.stats.roll(25), direction * 90)
				if through:
					pierced.append(hit.rid)
					return
				if share < 1:
					queue_free()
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
				if shooter.build and shooter.build.stat("bomb") > 0:
					fuse -= delta
					if fuse <= 0:
						burst()
			else:
				global_position += Vector2(0,20)
				drop()
		State.RETURN:
			fly_home(delta)
		State.GROUND:
			if remaining <= 0 and global_position.distance_to(shooter.global_position) < 42:
				if refundable:
					shooter.ammo = mini(shooter.max_ammo, shooter.ammo + 1)
				queue_free()

func burst() -> void:
	var at := target.position
	preload("res://district/ink.gd").spawn(get_parent(),at,"ring",Color("ff8244"),115,0.4).patron = "Brigid"
	Sound.play("blast",target.global_position)
	shooter.build.executor.pulse(at,115,roundi(shooter.build.stat("bomb")),420)
	comeback(0)

func fly_home(delta: float) -> void:
	var from := position
	position = position.move_toward(shooter.position,1050*delta)
	rotation = from.angle_to_point(shooter.position)
	if homeward > 0:
		for foe: Revenant in shooter.build.powers.foes():
			if foe.get_instance_id() in passed or Geometry2D.get_closest_point_to_segment(foe.position,from,position).distance_to(foe.position) > 40:
				continue
			passed.append(foe.get_instance_id())
			foe.receive(homeward,from.direction_to(shooter.position)*260)
	if position.distance_to(shooter.position) < 24:
		if refundable:
			shooter.ammo = mini(shooter.max_ammo,shooter.ammo+1)
		queue_free()

func _draw() -> void:
	if state == State.GROUND:
		draw_circle(Vector2.ZERO, 16, Color("fada82"), false, 2)
	if state==State.FLYING or state==State.RETURN:
		draw_line(Vector2(-57,0),Vector2.ZERO,Color("67e7ff66"),7)
		draw_line(Vector2(-35,0),Vector2.ZERO,Color("afffff"),2)
	draw_colored_polygon(PackedVector2Array([Vector2(-15,-6),Vector2(16,0),Vector2(-15,6),Vector2(-9,0)]),Color("85dbef"))
	draw_line(Vector2(-12,-4),Vector2(15,0),Color.WHITE,3)
	draw_circle(Vector2(-10,0),3,Color("ffbc50"))
