extends Node

var items: Dictionary[String,BuildItem] = {}
var build: BuildManager
var room: OldTown

func give(id: String) -> void:
	var ok := build.equip(build.make_entry(items[id]),true)
	assert(ok,id)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	var hero := room.hero
	var patrons: Dictionary = {}
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
		assert(not item.effects.is_empty() and not build.make_entry(item).info().contains("{"))
		if item.slot not in ["Duo","Relikt"]:
			patrons[item.patron] = patrons.get(item.patron,0)+1
	assert(items.size() == 30 and patrons.size() == 6)
	for n: int in patrons.values():
		assert(n == 3)
	for duo: String in ["sleet","hunt","alchemy","thaw"]:
		assert(not build.eligible(items[duo]))
	for i: int in 60:
		build.offer("Segen")
		assert(build.choices.size() == 3)
		var unique := {}
		for entry: BuildManager.Entry in build.choices:
			assert(entry.item.slot not in ["Relikt","Duo"])
			unique[entry.item] = true
		assert(unique.size() == 3)
	give("fang")
	assert(not build.eligible(items.alchemy))
	give("embers")
	build.offer("Segen")
	assert(build.choices[0].item == items.alchemy)
	give("alchemy")
	give("ice")
	give("thaw")
	give("sky")
	give("sleet")
	give("wind_ride")
	give("carrion")
	give("hunt")
	var old := build.owned(items.fang)
	var replacement := build.make_entry(items.thunder,2)
	assert(not build.equip(replacement))
	main.builds.choose(replacement)
	assert(main.builds.pending and build.owned(items.fang) == old)
	main.builds.confirm()
	assert(build.owned(items.thunder) and not build.owned(items.fang))
	give("thunder")
	assert(build.owned(items.thunder).level == 2 and build.owned(items.thunder).tier == 2)
	give("watch")
	assert(hero.dash.maximum == 3 and hero.health.maximum == 80)
	give("mirror")
	assert(hero.max_ammo == 5 and hero.ammo == 5 and build.stat("haste") == -15)
	give("vial")
	give("heart")
	give("gloves")
	give("rosary")
	give("ducat")
	give("whistle")
	assert(RunManager.gold_value() == 70)
	assert(hero.health.maximum == 140 and hero.stats.speed == 221 and build.stat("gold") == 75)
	assert(not build.eligible(items.watch))
	give("sun")
	give("roots")
	give("wild_hunt")
	await frames(55)
	var foe := room.foe
	assert(foe.health.maximum == 54)
	foe.health.setup(1000)
	foe.stagger(8)
	var fx := build.executor
	fx.inflict(foe,"poison",1,4)
	assert(foe.status.count(&"poison") == 2)
	fx.inflict(foe,"burn",1,4)
	assert(foe.health.current == 972)
	fx.inflict(foe,"frost",1,4)
	assert(foe.health.current == 940)
	fx.fire("dash",hero)
	assert(hero.status.count(&"rage") == 2)
	fx.inflict(foe,"weak",1,4)
	build.strike(foe,100,Vector2.ZERO,"attack")
	assert(foe.health.current == 768)
	hero.health.current = 80
	build.charge = 100
	Input.action_press("ultimate")
	await frames(3)
	Input.action_release("ultimate")
	assert(build.charge < 100 and hero.health.current == 91)
	await frames(33)
	assert(foe.health.current < 768)
	give("embers")
	foe.position = hero.position + Vector2(60,0)
	fx.special()
	await frames(3)
	assert(foe.status.count(&"burn") >= 2)
	main.builds.overview()
	assert(get_tree().paused)
	main.builds.close()
	assert(not get_tree().paused)
	print("PASS: 18 blessings, 4 duo gates, 8 relics, replacement, levels, stacks, reactions, ultimate, fields, overview")
	get_tree().quit()