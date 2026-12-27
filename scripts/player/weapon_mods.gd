class_name WeaponMods
extends RefCounted

# Umbauten der Waffen, die aufeinander wirken. Zwei Regeln reichen für alle Combos:
# 1. Jeder Hieb, Stoß oder Schuss läuft durch multiply(). Dort kommen Richtungen und Wiederholungen dazu,
#    und jede davon verschießt auch alles, was die Waffe fliegen lässt.
# 2. Alles, was fliegt, startet in fly(). Dort lernt es, sich zu teilen, abzuspringen und zurückzukehren.
# Ein neuer Umbau muss deshalb nur in eine der Tabellen unten.

# Richtung und Wiederholung: Anteil am Schaden des ersten Schlags.
const SIDE: Dictionary[String,float] = {"trident":0.6}
const BACK: Dictionary[String,float] = {"backhand":0.8,"breech":0.8}
const TWICE: Dictionary[String,float] = {"double_edge":0.6,"double_knock":0.6}
const SIDE_TURN := 0.42
const TWICE_WAIT := 0.11
# Was bei jedem Schlag losfliegt: [Bild, Anteil am Schaden, Tempo, Sekunden, Radius].
const FLIGHT: Dictionary[String,Array] = {
	"air_cut":["blade",0.6,860.0,0.55,50.0],
	"javelin":["spear",0.7,1050.0,0.5,40.0],
	"silver_slugs":["shot",0.7,1100.0,0.6,34.0],
	"quake":["wave",0.7,700.0,0.6,60.0],
}
# Verstärker für alles, was fliegt.
const RETURN: Dictionary[String,float] = {"homecoming":1.0,"recalled":1.0,"echo_chamber":1.0}
const SPLIT: Dictionary[String,float] = {"splinter":0.6,"fork":0.6,"shrapnel":0.6}
const HOP: Dictionary[String,float] = {"ricochet":0.8}
const LONG: Dictionary[String,float] = {"long_blade":0.35,"long_shaft":0.35,"great_portal":0.35}
# Der Dash wird selbst zur Waffe: Schaden an allem auf dem Weg.
const DASH: Dictionary[String,float] = {"dash_cut":45.0,"lance_ride":45.0,"battering_ram":45.0}
# Mehr Körper zugleich machen nur noch das Bild voll.
const LIMIT := 70

var combos: WeaponCombos
var hero: Hunter

func _init(owner: WeaponCombos) -> void:
	combos = owner
	hero = combos.hero

# Stärke des getragenen Augments aus einer Tabelle, 0 ohne.
func of(table: Dictionary) -> float:
	for key: String in table:
		if combos.has(key):
			return combos.n(key,table[key])
	return 0.0

func reach() -> float:
	return 1.0+of(LONG)

# ---- Schläge ----

# Der erste Schlag in Blickrichtung ist schon gefallen. copy(Drehung, Anteil) führt ihn noch einmal aus.
func multiply(index: int, copy: Callable, share := 1.0) -> void:
	var fan: Array[Vector2] = [Vector2(0,share)]
	var side := of(SIDE)
	if side > 0:
		fan.append(Vector2(-SIDE_TURN,share*side))
		fan.append(Vector2(SIDE_TURN,share*side))
	var back := of(BACK)
	if back > 0:
		for ray: Vector2 in fan.duplicate():
			fan.append(Vector2(ray.x+PI,ray.y*back))
	for i: int in fan.size():
		if i > 0:
			copy.call(fan[i].x,fan[i].y)
		shoot(index,hero.facing.rotated(fan[i].x),fan[i].y)
	var twice := of(TWICE)
	if twice > 0:
		combos.after(TWICE_WAIT,func() -> void:
			for ray: Vector2 in fan:
				copy.call(ray.x,ray.y*twice)
				shoot(index,hero.facing.rotated(ray.x),ray.y*twice))

# Noch ein Hieb mit den Werten der Waffe: zählt als Treffer und löst Segen aus.
func slash(turn: float, share: float, index: int, step := -1) -> void:
	var data := hero.attack.weapon
	var box := HitboxComponent.create(hero,hero.facing.rotated(turn),data.reach[index],data.arc[index],hero.stats.roll(roundi(data.damage[index]*share)),data.push[index]*0.6,false,data.lane(index))
	box.step = index if step < 0 else step
	box.critical = hero.stats.critical
	if data.family == "spear":
		ghost(hero.facing.rotated(turn),data.reach[index])

# Eine Geisterlanze zeigt jeden zusätzlichen Stich, sie trifft selbst nichts.
func ghost(way: Vector2, far: float) -> void:
	var lance := combos.build.powers.body("spear","",hero.position+way*far*0.35)
	lance.heading = way
	lance.life = 0.3
	lance.create_tween().tween_property(lance,"position",hero.position+way*far*0.8,0.09).set_ease(Tween.EASE_OUT)

# ---- Was fliegt ----

# Voller Schaden eines Schlags. Beim Schrot zählt die ganze Ladung.
func weight(index: int) -> float:
	var data := hero.attack.weapon
	return data.damage[index]*(hero.attack.gun.pellets(index)*0.7 if data.gun else 1.0)

func shoot(index: int, way: Vector2, share := 1.0, at := Vector2.INF) -> void:
	for key: String in FLIGHT:
		if combos.has(key):
			var form: Array = FLIGHT[key]
			fly(form[0],(at if at.is_finite() else hero.position)+way*40,way,weight(index)*share*combos.n(key,form[1]),{"speed":form[2],"left":form[3],"radius":form[4]})

func fly(kind: String, at: Vector2, way: Vector2, amount: float, traits := {}) -> void:
	var powers := combos.build.powers
	if powers.missiles.size() >= LIMIT:
		return
	var long := reach()
	var own := {"speed":780.0,"left":0.6,"radius":40.0,"force":60.0,"returns":of(RETURN),"split":of(SPLIT),"hop":of(HOP)}
	own.merge(traits,true)
	own.amount = combos.scaled(amount)
	own.left *= long
	own.radius *= sqrt(long)
	powers.throw(kind,"",at,way,own)

# Ein Geschoss hat getroffen: Es teilt sich, danach springt es weiter.
func struck(missile: Dictionary, foe: Revenant) -> void:
	var powers := combos.build.powers
	if missile.split > 0:
		var share: float = missile.split
		missile.split = 0.0
		for turn: float in [-0.75,0.75]:
			if powers.missiles.size() < LIMIT:
				powers.throw(missile.node.kind,missile.patron,missile.at,missile.way.rotated(turn),{"speed":missile.speed,"left":0.4,"radius":missile.radius*0.8,"amount":maxi(1,roundi(missile.amount*share)),"force":missile.force,"single":missile.single,"skip":foe.get_instance_id(),"returns":missile.returns,"hop":missile.hop})
	if missile.hop > 0:
		var next := combos.closest(missile.at,340,foe.get_instance_id())
		if next:
			missile.way = missile.at.direction_to(next.position)
			missile.left = maxf(missile.left,0.4)
			missile.amount = maxi(1,roundi(missile.amount*missile.hop))
			missile.hop = 0.0
			missile.hits.clear()
			missile.skip = foe.get_instance_id()
			missile.bent = true

# Am Ende der Bahn: Kehrt es um? Der Rückweg führt durch Wände und trifft alle noch einmal.
func turned(missile: Dictionary) -> bool:
	if missile.returns <= 0:
		return false
	missile.amount = maxi(1,roundi(missile.amount*missile.returns))
	missile.returns = 0.0
	missile.home = true
	missile.left = 1.5
	missile.homing = 0.0
	missile.single = false
	missile.bites = 0
	missile.ghostly = true
	missile.skip = 0
	missile.hits.clear()
	return true

# ---- Dash ----

func ram(done: Array[int]) -> void:
	var amount := of(DASH)
	if amount <= 0:
		return
	var data := hero.attack.weapon
	for foe: Revenant in combos.near(hero.position,78 if data.family == "door" else 66):
		if foe.get_instance_id() in done:
			continue
		done.append(foe.get_instance_id())
		var way := hero.dash.direction
		if data.family == "door":
			way = way.rotated(0.7*signf(way.cross(foe.position-hero.position)))
		foe.receive(combos.scaled(amount),way*(720.0 if data.family == "door" else 160.0))
		Sound.play("crit",foe.global_position,-6)

# Auch der Dash lässt fliegen, was die Waffe fliegen lässt.
func dashed() -> void:
	if of(DASH) > 0:
		shoot(4,hero.dash.direction)
