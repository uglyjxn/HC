class_name WeaponAugments
extends RefCounted

# Augments, die in den Ablauf eines Schlags eingreifen. Was nur eine Form betrifft, steht dort:
# DoubleGun, CathedralDoor, ReturningSpear und scripts/forms. Belohnungen für Tastenfolgen stehen in WeaponCombos.
# Abgefragt wird überall mit has().
const TIP := 0.72
const PIN := 1.5
# Erst danach lässt sich derselbe Gegner wieder festnageln.
const PIN_REST := 4.0
const PIN_REACH := 115.0
const CALM := 2.0
const RETURNED := 30.0

var owner: AttackController
# Schleifstein: Der nächste Hieb zählt doppelt.
var honed := false
var last_dash := 0.0
# Ruhiger Atem: Sekunden seit dem letzten Schuss.
var calm := 0.0
# Geschosse kehren um, solange der Hieb durch die Luft geht.
var parrying := 0.0
var parry_reach := 0.0
var parry_cone := 0.0
var parry_power := RETURNED
# Gegner-ID -> Sekunden, bis er wieder dran sein kann.
var pinned: Dictionary[int,float] = {}
var toppled: Dictionary[int,float] = {}

func _init(controller: AttackController) -> void:
	owner = controller

func hero() -> Hunter:
	return owner.get_parent() as Hunter

func has(key: String) -> bool:
	var who := hero()
	return who != null and who.build != null and who.build.stat("forge_"+key) > 0

# Grundwert mal Seltenheit, 0 ohne das Augment. Derselbe Grundwert steht im Text in Klammern.
func n(key: String, base: float) -> float:
	var who := hero()
	return base*who.build.stat("forge_"+key) if who and who.build else 0.0

func reset() -> void:
	honed = false
	last_dash = 0
	calm = 0
	parrying = 0
	pinned.clear()
	toppled.clear()

func update(dash: DashController, dt: float) -> void:
	if dash.remaining > last_dash and has("whetstone"):
		honed = true
	last_dash = dash.remaining
	var before := calm
	calm += dt
	if before < CALM and calm >= CALM and has("breath"):
		glint()
	for list: Dictionary in [pinned,toppled]:
		for id: int in list.keys():
			list[id] -= dt
			if list[id] <= 0:
				list.erase(id)
	if parrying > 0:
		parrying -= dt
		if hero().build.powers.turn_back(parry_reach,parry_power,parry_cone) > 0:
			Sound.play("door_guard",hero().global_position)

# Kurzes Aufblitzen über Elias: Der nächste Schuss oder Hieb ist etwas Besonderes.
func glint() -> void:
	var fx := FormFx.spawn(hero(),"ready",hero().position,0.35)
	fx.follow = hero()
	Sound.play("tick",hero().global_position,6)

func edge(damage: int) -> int:
	if not honed:
		return damage
	honed = false
	glint()
	return roundi(damage*(1.0+n("whetstone",1.3)))

# Faktor für den Schuss, der jetzt fällt.
func breath() -> float:
	var ready := calm >= CALM and has("breath")
	calm = 0
	return 1.0+n("breath",1.8) if ready else 1.0

func parry(reach: float, degrees: float, seconds := 0.13, key := "basket") -> void:
	parrying = seconds
	parry_reach = reach+20
	parry_power = n(key,55)
	parry_cone = deg_to_rad(degrees)*0.5

# Bajonett: Stich statt Schuss, viel mehr Schaden, keine Munition.
func bayonet() -> void:
	var who := hero()
	var data := owner.weapon
	owner.buffer = 0
	owner.cooldown = data.recovery[4]/owner.tempo(who)
	owner.struck.emit(4)
	who.push = who.facing*380
	# Drei Schrotkugeln trifft der Dash-Schuss sonst, die Flamme zählt einfach.
	var base := data.damage[4]*(3 if data.gun else 1)*(1.0+n("bayonet",2.5))
	var box := HitboxComponent.create(who,who.facing,165,0,who.stats.roll(roundi(base)),440,false,72)
	box.step = 4
	box.critical = who.stats.critical
	owner.acted.emit("dash_shot" if data.gun else "slug",0.3,Vector2.ZERO)
	Sound.play("spear",who.global_position)

# Spießgeselle: Steht eine Wand dicht hinter dem Gegner, hängt er daran fest.
func pin(foe: Fighter) -> void:
	if not has("skewer") or not foe is Revenant or foe.health.current <= 0 or not foe.data.second.is_empty() or pinned.has(foe.get_instance_id()):
		return
	var way := hero().position.direction_to(foe.position)
	var hit := foe.get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(foe.position,foe.position+way*PIN_REACH,1 | AbyssPit.LAYER))
	if hit.is_empty() or hit.collider is AbyssPit:
		return
	pinned[foe.get_instance_id()] = PIN_REST
	foe.position = hit.position-way*26
	foe.push = Vector2.ZERO
	foe.stagger(PIN)
	foe.receive(roundi(n("skewer",55)*hero().stats.force()),Vector2.ZERO,false,true)
	var fx := FormFx.spawn(hero(),"pin",foe.position,PIN)
	fx.aim = way
	fx.follow = foe
	Sound.play("wall_slam",foe.global_position,-4)

# Mauerbrecher: Wer gegen die Wand kracht, reißt die Umstehenden um.
func slammed(foe: Fighter) -> void:
	if not has("wallbreaker"):
		return
	toppled[foe.get_instance_id()] = 0.8
	for other: Revenant in hero().build.town.enemies.duplicate():
		if other == foe or toppled.has(other.get_instance_id()) or other.position.distance_to(foe.position) > 125:
			continue
		toppled[other.get_instance_id()] = 0.8
		other.receive(roundi(n("wallbreaker",45)*hero().stats.force()),foe.position.direction_to(other.position)*430)
		other.stagger(0.5)
