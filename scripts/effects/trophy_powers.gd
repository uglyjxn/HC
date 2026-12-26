class_name TrophyPowers
extends Node

# Die Kräfte besiegter Eliten: Druckwelle des Küsters, Licht der Laternenfrau, Deckel des Sargträgers, Schatten des Nachtmahrs.
const RING := 330.0
const LID_HITS := 4
const SHADE_FUSE := 0.45
const SHADE_SIZE := 120.0
const SHADE_TONE := Color("e16bcc")
const ORBIT := 62.0
const LIGHT_PAUSE := 1.2
const LIGHT_REACH := 520.0

var build: BuildManager
var hero: Hunter
# Läutet je Schlag nur einmal, egal wie viele er trifft.
var tolled := false
var hits := 0
var lamps: Array[LanternLight] = []
var waits: Array[float] = []
var turn := 0.0
# Schatten: {node, left, at}.
var shades: Array[Dictionary] = []

func setup(manager: BuildManager) -> void:
	build = manager
	hero = build.hero
	hero.attack.struck.connect(func(_index: int) -> void: tolled = false)

func reset_room() -> void:
	for shade: Dictionary in shades:
		build.powers.drop(shade.node)
	shades.clear()
	for lamp: Variant in lamps:
		build.powers.drop(lamp)
	lamps.clear()
	waits.clear()

func lights() -> int:
	return 0 if build.stat("lantern") <= 0 else 1+roundi(build.hoard.get("lights",0.0))

# Eine Elite ist besiegt. Trägt Elias schon die Laterne, kommt ein Licht dazu.
func triumph() -> void:
	if build.stat("lantern") > 0:
		build.collect("lights",1)

func landed(target: Fighter, kind: String, step: int) -> void:
	if kind not in ["attack","special","cast"]:
		return
	if build.stat("grave_bell") > 0 and kind == "attack" and step == 2 and not tolled:
		tolled = true
		BellWave.answer(build,target.position,build.powers.scaled(build.stat("grave_bell")),RING,target.get_instance_id())
		Sound.play("toll",target.global_position,-6)
	if build.stat("coffin_lid") > 0:
		hits += 1
		if hits % LID_HITS == 0:
			build.powers.throw("lid","",target.position,hero.position.direction_to(target.position),{"speed":720.0,"left":2.6,"amount":build.powers.scaled(build.stat("coffin_lid")),"radius":38.0,"homing":10.0,"again":0.35,"bites":roundi(build.stat("lid_hits")),"force":120.0,"ghostly":true,"hits":{target.get_instance_id():0.35}})
			Sound.play("spear_throw",target.global_position)

func dashed() -> void:
	if build.stat("night_shade") <= 0:
		return
	var shade := ForgeProp.new()
	shade.kind = "phantom"
	shade.position = hero.position
	build.town.get_node("Entities").add_child(shade)
	shades.append({"node":shade,"left":SHADE_FUSE,"at":hero.position})

func _physics_process(dt: float) -> void:
	for shade: Dictionary in shades.duplicate():
		shade.left -= dt
		if shade.left <= 0:
			shades.erase(shade)
			build.powers.drop(shade.node)
			WildPowers.Ink.spawn(build.town.layout,shade.at,"ring",SHADE_TONE,SHADE_SIZE,0.45)
			build.executor.pulse(shade.at,SHADE_SIZE,roundi(build.stat("night_shade")),260)
			Sound.play("blast",hero.get_parent().to_global(shade.at),-5)
	tick_lights(dt)

func tick_lights(dt: float) -> void:
	while lamps.size() < lights():
		var lamp := LanternLight.new()
		lamp.tone = LanternLight.FRIEND
		build.town.get_node("Entities").add_child(lamp)
		lamps.append(lamp)
		# Versetzt, damit sie nicht alle im selben Augenblick schießen.
		waits.append(LIGHT_PAUSE*(0.4+fmod(lamps.size()*0.37,1.0)))
	turn += dt*2.4
	for i: int in lamps.size():
		var lamp := lamps[i]
		# Je acht Lichter ein Ring.
		var ring := i/8
		var count := mini(8,lamps.size()-ring*8)
		lamp.position = hero.position+Vector2.from_angle(turn*(1 if ring % 2 == 0 else -1)+TAU*(i % 8)/count)*(ORBIT+ring*34)
		waits[i] = maxf(0,waits[i]-dt)
		lamp.glow = 1.0-clampf(waits[i]/0.3,0,1)
		if waits[i] > 0:
			continue
		var prey := build.powers.closest(lamp.position,LIGHT_REACH)
		if prey == null or prey.dozing:
			continue
		waits[i] = LIGHT_PAUSE
		build.powers.throw("shot","",lamp.position,lamp.position.direction_to(prey.position),{"speed":780.0,"left":0.8,"amount":build.powers.scaled(build.stat("lantern")),"radius":34.0,"single":true})
		build.powers.missiles[-1].node.tone = LanternLight.FRIEND
		Sound.play("shot",lamp.global_position,-8)
