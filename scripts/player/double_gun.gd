class_name DoubleGun
extends RefCounted

# Bockbüchse: zwei Läufe Silberschrot, gehaltenes Spezial zielt und schießt eine Vollkugel.
signal fired(clip: String)
signal reloading(seconds: float)

const SHELLS := 2
const RELOAD := 0.8
# Ohne Schuss wird nach dieser Zeit auch ein halb leerer Lauf aufgefüllt.
const IDLE := 1.6
const AIM_MIN := 0.3
const AIM_FULL := 1.0
const AIM_PACE := 0.4
const SLUG_MIN := 40
const SLUG_TARGETS := 3
# Bis zu diesem Abstand macht Schrot anderthalbfachen Schaden.
const CLOSE := 120.0
# So weit neben der Bahn trifft eine Schrotkugel noch den Körper.
const BODY := 32.0
const RECOIL := 450.0
# Drehlauf: So viel schneller fällt der nächste Schuss.
const RAPID := 2.2
# Grobschrot streut breiter.
const BROAD := 1.7

var owner: AttackController
var shells := SHELLS
var reload := 0.0
var quiet := 0.0
# Unter 0: es wird nicht gezielt.
var aiming := -1.0
var pellet_count := 5
# Handgriff: Klick in diesem Abschnitt des Nachladens, ein Versuch je Mal.
const KNACK := Vector2(0.45,0.72)
var span := RELOAD
var tried := false
var swift := false

func _init(controller: AttackController) -> void:
	owner = controller

# Dritter Lauf: ein Schuss mehr vor dem Nachladen.
func capacity() -> int:
	return SHELLS+int(owner.forge.has("third_barrel"))+roundi(owner.forge.n("autofire",4))

# Schrotkugeln je Schuss, mit Grobschrot mehr.
func pellets(index: int) -> int:
	return (3 if index == 4 else pellet_count)+roundi(owner.forge.n("buckshot",4))

func ready() -> float:
	return 1.0-clampf(reload/span,0,1)

func knack() -> void:
	if tried or not Input.is_action_just_pressed("attack") or not owner.forge.has("knack"):
		return
	tried = true
	if ready() < KNACK.x or ready() > KNACK.y:
		return
	reload = 0
	shells = capacity()
	swift = true
	owner.forge.glint()

# Faktor für den Schuss, der jetzt fällt.
func boost() -> float:
	var factor := (1.0+owner.forge.n("knack",0.9) if swift else 1.0)*(1.0+owner.forge.n("third_barrel",0.2))
	swift = false
	return factor

func focus() -> float:
	return clampf((aiming-AIM_MIN)/(AIM_FULL-AIM_MIN),0,1)

func pace() -> float:
	return AIM_PACE if aiming >= 0 else 1.0

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	quiet += dt
	if reload > 0:
		reload -= dt
		if reload <= 0:
			shells = capacity()
		else:
			knack()
	elif owner.cooldown <= 0 and aiming < 0 and (shells == 0 or (shells < capacity() and quiet > IDLE)):
		load_shells(actor)
	if dash.remaining > 0:
		aiming = -1
	if owner.buffer > 0 and dash.window > 0 and owner.forge.has("bayonet"):
		dash.window = 0
		aiming = -1
		owner.forge.bayonet()
		return
	if owner.buffer > 0 and dash.window > 0 and shells > 0 and reload <= 0:
		dash.window = 0
		scatter(actor,4)
		actor.push = -actor.facing*RECOIL
		return
	if aiming >= 0:
		aiming += dt
		if aiming >= AIM_MIN and not Input.is_action_pressed("special"):
			slug(actor)
		return
	if owner.cooldown > 0 or reload > 0 or shells == 0 or dash.remaining > 0:
		return
	if owner.special_buffer > 0 or Input.is_action_pressed("special"):
		owner.special_buffer = 0
		aiming = 0.0
	elif owner.buffer > 0 or Input.is_action_pressed("attack"):
		# Der letzte Lauf zählt als Schlusshieb der Combo.
		scatter(actor,2 if shells == 1 else 0)

func load_shells(actor: Fighter) -> void:
	span = RELOAD/owner.tempo(actor)
	reload = span
	tried = false
	GunBlast.eject(actor,capacity()-shells)
	reloading.emit(reload)
	if actor.build:
		actor.build.combos.reloaded()

func spend(actor: Fighter, index: int, clip: String) -> void:
	shells -= 1
	quiet = 0
	owner.buffer = 0
	owner.cooldown = owner.weapon.recovery[index]/(1.0 if index == 3 else owner.tempo(actor)*(RAPID if owner.forge.has("autofire") else 1.0))
	fired.emit(clip)
	owner.struck.emit(index)

func wall(actor: Fighter, direction: Vector2, reach: float) -> float:
	var query := PhysicsRayQueryParameters2D.create(actor.position,actor.position+direction*reach,1)
	var hit := actor.get_world_2d().direct_space_state.intersect_ray(query)
	return reach if hit.is_empty() else actor.position.distance_to(hit.position)

# Gegner auf der Bahn, die nächsten zuerst.
func along(actor: Fighter, direction: Vector2, reach: float, half: float) -> Array[Fighter]:
	var end := actor.position+direction*reach
	var found: Array[Fighter] = []
	for child: Node in actor.get_parent().get_children():
		if child is Revenant and child.health.current > 0 and Geometry2D.get_closest_point_to_segment(child.position,actor.position,end).distance_to(child.position) <= half:
			found.append(child)
	found.sort_custom(func(a: Fighter, b: Fighter) -> bool:
		return actor.position.distance_squared_to(a.position) < actor.position.distance_squared_to(b.position))
	return found

func scatter(actor: Fighter, index: int) -> void:
	var weapon := owner.weapon
	var factor := boost()
	spend(actor,index,"dash_shot" if index == 4 else "shoot")
	pepper(0,factor,index,actor)
	if actor.build:
		actor.build.executor.echo(weapon,index,weapon.damage[index]*pellets(index))
		actor.build.combos.mods.multiply(index,pepper.bind(index,actor),factor)

# Eine Ladung Schrot in diese Richtung, von der Blickrichtung aus gedreht.
func pepper(turn: float, factor: float, index: int, actor: Fighter) -> void:
	var weapon := owner.weapon
	var count := pellets(index)
	var spread := deg_to_rad(weapon.arc[index])*(BROAD if owner.forge.has("buckshot") else 1.0)
	var hits: Dictionary[Fighter,int] = {}
	var tips := PackedVector2Array()
	for i: int in count:
		var direction := actor.facing.rotated(turn+spread*(float(i)/(count-1)-0.5))
		var reach := wall(actor,direction,weapon.reach[index])
		var struck := along(actor,direction,reach,BODY)
		if not struck.is_empty():
			hits[struck[0]] = hits.get(struck[0],0)+1
			reach = minf(reach,actor.position.distance_to(struck[0].position))
		tips.append(direction*reach)
	GunBlast.shot(actor,tips,"dash_shot" if index == 4 else "shoot",1.0,turn)
	# Alle Kugeln eines Schusses zählen als ein Treffer, sonst lösen Segen fünfmal aus.
	for foe: Fighter in hits:
		var close := actor.position.distance_to(foe.position) <= CLOSE
		hurt(actor,foe,roundi(weapon.damage[index]*hits[foe]*(1.5 if close else 1.0)*factor),weapon.push[index]*hits[foe],"attack",index)

func slug(actor: Fighter) -> void:
	var weapon := owner.weapon
	var charge := focus()
	var factor := boost()
	aiming = -1
	spend(actor,3,"slug")
	if actor.build:
		actor.build.executor.special()
	var reach := wall(actor,actor.facing,weapon.reach[3])
	var power := roundi(lerpf(SLUG_MIN,weapon.damage[3],charge)*factor)
	var line := along(actor,actor.facing,reach,weapon.lane(3)*0.5).slice(0,SLUG_TARGETS)
	if line.size() == SLUG_TARGETS:
		reach = actor.position.distance_to(line.back().position)
	GunBlast.shot(actor,PackedVector2Array([actor.facing*reach]),"slug",0.6+0.4*charge)
	for foe: Fighter in line:
		hurt(actor,foe,power,lerpf(300,weapon.push[3],charge),"special",3)
	if actor.build:
		actor.build.executor.echo(weapon,3,power)

func hurt(actor: Fighter, foe: Fighter, base: int, force: float, kind: String, index: int) -> void:
	var amount := actor.stats.roll(base)
	var impulse := actor.position.direction_to(foe.position)*force
	if actor.build:
		actor.build.strike(foe,amount,impulse,kind,index)
	else:
		foe.receive(amount,impulse)
