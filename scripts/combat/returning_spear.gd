class_name ReturningSpear
extends Node2D

var hero: Hunter
var direction: Vector2
var remaining: float
var returning := false
var hits: Array[int] = []
var weapon: WeaponData
# Unter 1 wirft eine Schattenschwester: nur anteiliger Schaden, keine Segen.
var share := 1.0
# Seilwurf: Die Lanze steckt in einem Gegner oder in der Wand und wartet auf Elias.
const STAY := 3.0
# Flughöhe in Bildschirmpixeln.
const LIFT := 34.0
var stuck := false
var stay := STAY
# Zeit seit dem Einschlag, so lange zittert der Schaft.
var lodged := 0.0
var host: Fighter
var offset := Vector2.ZERO
# Widerhaken: Diese Gegner kommen mit zurück. Ohne Typ, sonst lässt sich ein freigegebener Gegner nicht mehr löschen.
var hooked := []

func launch(actor: Fighter, data: WeaponData) -> void:
	hero = actor as Hunter
	weapon = data
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	position = hero.position
	reset_physics_interpolation()
	direction = hero.facing
	remaining = data.reach[3]*(hero.build.powers.reach() if hero.build else 1.0)
	z_index = 2
	FxSkin.dress(self,"silver").scale.y = 1.0/WorldView.PROJECTION

func forged(key: String) -> bool:
	return share >= 1 and hero.attack.forge.has(key)

func lodge(target: Fighter) -> void:
	stuck = true
	lodged = 0
	host = target
	if host:
		offset = position-host.position

func turn() -> void:
	stuck = false
	host = null
	returning = true
	hits.clear()

# Bis kurz vor Elias, danach lassen die Haken los.
func drag() -> void:
	for foe: Variant in hooked.duplicate():
		if not is_instance_valid(foe) or foe.health.current <= 0 or foe.position.distance_to(hero.position) < 85:
			hooked.erase(foe)
			continue
		foe.push = foe.position.direction_to(hero.position)*620
		foe.stagger(0.3)

func _physics_process(dt: float) -> void:
	queue_redraw()
	if stuck:
		stay -= dt
		lodged += dt
		if is_instance_valid(host):
			position = host.position+offset
			if host.health.current <= 0:
				turn()
		elif offset != Vector2.ZERO:
			turn()
		if stay <= 0:
			turn()
		return
	drag()
	if returning:
		direction = position.direction_to(hero.position)
		if position.distance_to(hero.position) <= 16:
			queue_free()
			return
	var step := minf(920*dt, position.distance_to(hero.position) if returning else remaining)
	var end := position+direction*step
	var wall := get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(position,end,1))
	if not wall.is_empty():
		if returning:
			queue_free()
			return
		end = wall.position + wall.normal*2
		remaining = 0
		if forged("rope"):
			position = end
			lodge(null)
	rotation = direction.angle()
	for child: Node in get_parent().get_children():
		if not child is Revenant or child.get_instance_id() in hits or child.health.current <= 0:
			continue
		if Geometry2D.get_closest_point_to_segment(child.position,position,end).distance_to(child.position) > 34:
			continue
		hits.append(child.get_instance_id())
		var amount := hero.stats.roll(roundi(weapon.damage[3]*(1.0+hero.attack.forge.n("barb",0.7) if returning and share >= 1 else 1.0)))
		if share < 1:
			child.receive(roundi(amount*share),Vector2.ZERO,false,true)
		elif hero.build:
			hero.build.strike(child,amount,direction*weapon.push[3],"special",3)
		else:
			child.receive(amount,direction*weapon.push[3])
		if hero.build and share >= 1 and not returning and forged("fork"):
			# Gabelung: Auch die geworfene Lanze teilt sich an jedem Gegner.
			for turn: float in [-0.6,0.6]:
				hero.build.combos.mods.fly("spear",child.position,direction.rotated(turn),weapon.damage[3]*hero.attack.forge.n("fork",0.6),{"speed":1000.0,"left":0.35,"split":0.0,"skip":child.get_instance_id()})
		if returning and forged("barb") and child.health.current > 0 and child.data.second.is_empty():
			hooked.append(child)
		if not returning and forged("rope") and child.health.current > 0:
			position = child.position-direction*22
			lodge(child)
			return
	position = end
	remaining -= step
	if remaining <= 0 and not returning and not stuck:
		turn()

func _draw() -> void:
	if stuck:
		# Das Seil zurück zu Elias, straff am Schaft.
		var home := to_local(hero.position+Vector2(0,-40))
		var root := Vector2(-80*FxSkin.FLYING,0)+Vector2(0,-LIFT/WorldView.PROJECTION).rotated(-rotation)
		var sag := PackedVector2Array()
		for i: int in 13:
			var u := i/12.0
			sag.append(root.lerp(home,u)+Vector2(0,sin(u*PI)*26).rotated(-rotation))
		draw_polyline(sag,FxSkin.INK,9,true)
		draw_polyline(sag,Color("d8b27a"),4,true)
