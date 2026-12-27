class_name ThrownShield
extends Node2D

# Der geworfene Domschild: trifft, springt zum nächsten Gegner und kehrt zu Elias zurück.
const SHEET := preload("res://assets/turns/shield_spin.png")
const PHASES := 6
const SPEED := 940.0
const HOME_SPEED := 1250.0
# So viele Gegner trifft ein Wurf höchstens.
const TARGETS := 4
const HOP := 300.0
const RADIUS := 40.0
# Flughöhe in Bildschirmpixeln.
const HEIGHT := 48.0
const LONGEST := 3.0

var hero: Hunter
var weapon: WeaponData
# Unter 1 wirft eine Schattenschwester: nur anteiliger Schaden, keine Segen.
var share := 1.0
var direction := Vector2.RIGHT
var remaining := 0.0
var returning := false
var prey: Revenant
var hits: Array[int] = []
# Von einer Wand prallt er einmal ab.
var banked := false
var age := 0.0
var trail: Array[Vector2] = []

func launch(actor: Fighter, data: WeaponData) -> void:
	hero = actor as Hunter
	weapon = data
	physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
	position = hero.position+hero.facing*20
	reset_physics_interpolation()
	direction = hero.facing
	remaining = data.reach[3]*(hero.build.powers.reach() if hero.build else 1.0)
	z_index = 2

# Nächster noch nicht getroffener Gegner mit freier Bahn.
func seek() -> Revenant:
	var best: Revenant
	for child: Node in get_parent().get_children():
		if not child is Revenant or child.get_instance_id() in hits or child.health.current <= 0:
			continue
		var gap := position.distance_to(child.position)
		if gap <= HOP and (best == null or gap < position.distance_to(best.position)) and Footing.clear(self,position,child.position) >= gap-1:
			best = child
	return best

func hop() -> void:
	prey = seek() if hits.size() < TARGETS else null
	if prey:
		remaining = HOP*1.4
	else:
		returning = true

func strike(foe: Revenant) -> void:
	hits.append(foe.get_instance_id())
	var amount := hero.stats.roll(weapon.damage[3])
	if share < 1:
		foe.receive(roundi(amount*share),Vector2.ZERO,false,true)
	elif hero.build:
		hero.build.strike(foe,amount,direction*weapon.push[3],"special",3)
	else:
		foe.receive(amount,direction*weapon.push[3])
	Sound.play("door_guard",foe.global_position)

func finish() -> void:
	if share >= 1:
		hero.attack.door.caught()
	queue_free()

func _physics_process(dt: float) -> void:
	if not is_instance_valid(hero):
		queue_free()
		return
	age += dt
	trail.push_front(position)
	if trail.size() > 7:
		trail.pop_back()
	queue_redraw()
	if returning or age > LONGEST:
		# Der Rückweg führt durch alles hindurch.
		position = position.move_toward(hero.position,HOME_SPEED*dt)
		if position.distance_to(hero.position) <= 24:
			finish()
		return
	if is_instance_valid(prey) and prey.health.current > 0:
		direction = position.direction_to(prey.position)
	var end := position+direction*minf(SPEED*dt,remaining)
	var wall := get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(position,end+direction*16,1))
	var goal: Revenant
	for child: Node in get_parent().get_children():
		if not child is Revenant or child.get_instance_id() in hits or child.health.current <= 0:
			continue
		if Geometry2D.get_closest_point_to_segment(child.position,position,end).distance_to(child.position) > RADIUS:
			continue
		if goal == null or child.position.distance_to(position) < goal.position.distance_to(position):
			goal = child
	if goal:
		position = Geometry2D.get_closest_point_to_segment(goal.position,position,end)
		strike(goal)
		hop()
		return
	if not wall.is_empty():
		position = wall.position+wall.normal*18
		Sound.play("door_guard",global_position,-4)
		if banked:
			returning = true
			return
		banked = true
		prey = seek()
		direction = position.direction_to(prey.position) if prey else direction.bounce(wall.normal)
		remaining = HOP
		return
	position = end
	remaining -= SPEED*dt
	if remaining <= 0:
		returning = true

func _draw() -> void:
	draw_circle(Vector2.ZERO,24,Color(0.03,0.03,0.08,0.35))
	var rise := Vector2(0,-HEIGHT/WorldView.PROJECTION)
	for i: int in range(trail.size()-1,0,-1):
		var fade := 1.0-float(i)/trail.size()
		var from := trail[i]-position+rise
		var to := trail[i-1]-position+rise
		draw_line(from,to,Color(1,0.62,0.2,0.30*fade),34*fade,true)
		draw_line(from,to,Color(1,0.9,0.6,0.5*fade),9*fade,true)
	var side := SHEET.get_height()
	draw_set_transform(rise,0,HunterSprite.full_size())
	draw_texture_rect_region(SHEET,Rect2(-side*0.5,-side*0.5,side,side),Rect2(int(age*40)%PHASES*side,0,side,side),Color(1,1,1,1 if share >= 1 else 0.5))
