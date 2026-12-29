class_name OldTown
extends "res://scripts/rooms/arena.gd"

signal completed
signal station_requested
# Martas kleiner Stand in der Zuflucht.
signal stall_requested
# Neuer Raum geladen: Kamera bekommt neue Grenzen.
signal layout_changed
# Kurze Zeile am unteren Bildrand.
signal remark(text: String)
# Severin spricht: vor dem Kampf als Gespräch, währenddessen als Einwurf.
signal parley_requested(lines: Array)
signal bark(text: String)
# Ab dieser Wellengröße rückt die nächste schon bei zwei Übrigen nach.
const HORDE := 5
# Duell mit Severin an seiner Tafel.
const DUEL_TIME := 30.0
const DUEL_LIFE := 300
var duel := 0.0
# Aufgabe einer Begegnung, bei der Elias zur Waffe greift.
var trial: RoomTrial
var boss: Revenant
var feud: SeverinFeud
# In diesem Raum gekauft und was überhaupt ausliegt (Market).
var stock: Array[String] = []
var goods: Array[String] = []
var stall: Node2D
# Die beiden Gaben im Kreuzgang, eine davon darf Elias nehmen.
var gifts: Array[Node2D] = []
# Der Lohn dieses Kampfraums, solange er noch daliegt.
var reward: RoomReward
var service_result := ""
const SPECIAL := {
	"porch": preload("res://scenes/rooms/old_town/gang.tscn"),
	"mini": preload("res://scenes/rooms/old_town/graveyard.tscn"),
	"boss": preload("res://scenes/rooms/old_town/cathedral_gate.tscn"),
	"rest": preload("res://scenes/rooms/old_town/rest.tscn"),
	"treasure": preload("res://scenes/rooms/old_town/treasure.tscn"),
	"shop": preload("res://scenes/rooms/old_town/shop.tscn"),
	"event": preload("res://scenes/rooms/old_town/event.tscn")
}
# Räume unter der Erde, je Gebiet: Ordner, Kampfräume, Sonderräume. Sie laden erst beim Betreten, die meisten Nächte enden vorher.
const BELOW := ["ossuary","candles","cistern","canons","mill","cellar","roots","belfry","archive","chasm"]
const BELOW_SPECIAL := {"mini": "nest", "boss": "foundry", "rest": "rest", "treasure": "treasure", "shop": "shop", "event": "event"}
const SEWERS := ["lock","ferry","pipes","china"]
const SEWERS_SPECIAL := {"mini": "hookyard", "boss": "basin", "rest": "rest", "treasure": "treasure", "shop": "shop", "event": "event"}
const DEPTHS := {1: ["catacombs",BELOW,BELOW_SPECIAL], 2: ["sewers",SEWERS,SEWERS_SPECIAL]}
var catalog: Dictionary[String,EnemyData] = {}
# Reihenfolge wie MapGenerator.NAMES.
const LAYOUTS := [
	preload("res://scenes/rooms/old_town/court.tscn"),
	preload("res://scenes/rooms/old_town/alley.tscn"),
	preload("res://scenes/rooms/old_town/market.tscn"),
	preload("res://scenes/rooms/old_town/churchyard.tscn"),
	preload("res://scenes/rooms/old_town/fountain.tscn"),
	preload("res://scenes/rooms/old_town/gallows.tscn"),
	preload("res://scenes/rooms/old_town/brewery.tscn"),
	preload("res://scenes/rooms/old_town/timber.tscn"),
	preload("res://scenes/rooms/old_town/bridge.tscn"),
	preload("res://scenes/rooms/old_town/stage.tscn")
]
var layout: RoomLayout
var doors: Array[TownDoor] = []
var enemies: Array[Revenant] = []
var warnings: Array[SpawnMark] = []
var build := BuildManager.new()
var wave := 0
# Plätze, an denen Gegner aufsteigen: sechs Lager, je Lager drei Plätze (MapGenerator.places, scatter).
var spots: Array[Vector2] = []
# Gruppen warten in ihrem Lager, bis Elias nah genug ist (Tuning „notice“) oder einen von ihnen trifft.
# Kämpft gerade niemand, bricht nach einer Weile (Tuning „patience“) die nächste Gruppe von selbst auf.
var lull := 0.0
var delay := 0.0
var lamp: GasLamp
# Elias wurde in diesem Raum noch nicht getroffen.
var unscathed := true
# Messung für die Balance: Dauer des Kampfes, verlorene LP und erschienene Gegner.
var clock := 0.0
var toll := 0
var met := 0
# Stand am Eingang dieses Raums, damit man ihn mit anderen Werten noch einmal spielen kann (nur Entwicklungsbuild).
var entry := {}
# Eine Sicherung steht für das Ende des Bilds an.
var due := false

# Gang durch die Tür: erst hinaus, während es dunkel wird, dann im neuen Raum herein.
const LEAVE := 0.24
const ARRIVE := 0.3
const STROLL := 0.2
var exit_door: TownDoor
var leaving := 0.0
var arriving := 0.0

func dimness() -> float:
	if exit_door:
		return smoothstep(0.25,1.0,1.0-leaving/LEAVE)
	return clampf(arriving/ARRIVE,0,1)

func leave_through(door: TownDoor) -> void:
	exit_door = door
	leaving = LEAVE
	hero.guiding = true
	hero.guided = hero.position.direction_to(door.position)*0.8

# Wahr, solange Elias noch durch die Tür geht.
func passing(dt: float) -> bool:
	if exit_door:
		leaving -= dt
		if hero.position.distance_to(exit_door.position) < 12:
			hero.guided = Vector2.ZERO
		if leaving <= 0:
			var target := exit_door.target
			exit_door = null
			hero.guiding = false
			if RunManager.advance(target):
				enter()
				arriving = ARRIVE
				hero.guiding = true
				hero.guided = hero.position.direction_to(world_bounds.get_center())*0.7
		return true
	if arriving > 0:
		arriving = maxf(0,arriving-dt)
		if arriving <= ARRIVE-STROLL:
			hero.guiding = false
	return false

func _ready() -> void:
	for file: String in ResourceLoader.list_directory("res://data/enemies/"):
		if file.ends_with(".tres"):
			catalog[file.get_basename()] = load("res://data/enemies/"+file)
	var saved := RunManager.resumed
	RunManager.resumed = {}
	if saved.is_empty():
		RunManager.begin()
	# Raum, Requisiten und Figuren werden gemeinsam nach Fußpunkt sortiert.
	y_sort_enabled = true
	var sky := CanvasLayer.new()
	sky.layer = -1
	var night := ColorRect.new()
	night.color = Color("0c0b18")
	night.set_anchors_preset(Control.PRESET_FULL_RECT)
	night.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sky.add_child(night)
	add_child(sky)
	hero = PLAYER.instantiate()
	$Entities.add_child(hero)
	GameState.apply_to(hero)
	hero.health.died.connect(func() -> void: record("gefallen"))
	add_child(build)
	build.setup(self)
	build.changed.connect(checkpoint)
	if not saved.is_empty():
		NightSave.dress(self,saved)
	else:
		unload()
	enter(saved)
	if saved.is_empty() and not build.choices.is_empty():
		build.offer_ready.emit.call_deferred()

# Was die Kutsche unterwegs eingesammelt hat: LP sofort, Segen und Augments nacheinander zur Wahl.
func unload() -> void:
	# Erst die Geschenke des Geläuts, dann der Fund der Fahrt.
	var offers := RunManager.unwrap()
	if offers.is_empty() and RunManager.haul.is_empty():
		return
	RunManager.aboard = true
	hero.health.maximum += RunManager.spoils
	hero.health.current = hero.health.maximum
	for what: String in RunManager.haul:
		if what in MapGenerator.CHAMPIONS.values():
			build.trophies.triumph()
			build.claim_trophy(catalog[what].trophy)
		else:
			offers.append(what)
	build.offer_all(offers)

# Mit saved geht es in einem gesicherten Raum weiter, dessen Eintritt schon abgerechnet ist.
func enter(saved := {}) -> void:
	clear_warnings()
	build.executor.reset_room()
	if layout:
		layout.free()
		for child: Node in $Entities.get_children():
			if child != hero:
				child.free()
	doors.clear()
	enemies.clear()
	boss = null
	trial = null
	end_feud()
	stock.clear()
	goods = Market.lay_out(RunManager.current,build)
	stall = null
	gifts.clear()
	reward = null
	service_result = ""
	duel = 0
	if RunManager.sorrow > 0 and saved.is_empty():
		RunManager.sorrow -= 1
	hero.stats.burden = Encounters.DRINK_FACTOR if RunManager.sorrow > 0 else 1.0
	if saved.is_empty():
		RunManager.waiting = false
		RunManager.settle_omens()
	Tuning.muster(RunManager.current)
	EnemySprite.prepare(enemy_models())
	layout = room_scene().instantiate()
	add_child(layout)
	move_child(layout,0)
	lamp = GasLamp.new()
	lamp.position = layout.get_node("Lamp").position
	layout.add_child(lamp)
	if not (RunManager.current.peaceful() or RunManager.current.kind in ["mini","boss"]):
		lamp.plant(layout,hero,RunManager.current.area)
	paths = layout.navigation()
	settle_spots()
	world_bounds = layout.camera_bounds()
	for node: Node in get_tree().get_nodes_in_group(&"court_occluder"):
		if layout.is_ancestor_of(node):
			node.viewer = hero
	hero.position = layout.get_node("PlayerStart").position
	hero.push = Vector2.ZERO
	hero.ammo = Hunter.MAX_AMMO
	hero.reeling = 0
	hero.dash.remaining = 0
	hero.dash.tail = 0
	hero.drive = Vector2.ZERO
	hero.hold = 0
	hero.guiding = false
	hero.settle()
	hero.dash.window = 0
	hero.attack.refresh()
	place_doors()
	var wheel := layout.get_node_or_null("Sluice1") as CourtProp
	if wheel:
		SluiceWheel.attach(self,wheel)
	wave = 0
	unscathed = true
	clock = 0
	toll = 0
	met = 0
	if RunManager.current.kind == "porch":
		place_gifts()
		delay = 0
	elif RunManager.current.peaceful():
		var station := preload("res://scripts/rooms/station.gd").new()
		station.position = layout.get_node("Station").position
		layout.add_child(station)
		if RunManager.current.kind == "rest":
			place_stall(station.position)
		delay = 0
	elif RunManager.cleared:
		lamp.rest()
		delay = 0
	else:
		announce(0.8)
		if RunManager.twin:
			MirrorAlly.new().join(self)
	if saved.is_empty():
		collect_work()
		store()
		entry = JSON.parse_string(JSON.stringify(NightSave.capture(self),"",true,true)) if OS.is_debug_build() else {}
		if not build.choices.is_empty():
			build.offer_ready.emit.call_deferred()
	else:
		entry = {} if RunManager.cleared else saved
		stock.assign(saved.stock)
		goods.assign(saved.goods)
		if RunManager.waiting:
			place_reward()
		elif RunManager.cleared:
			unlock()
		if not build.choices.is_empty():
			# Die Auswahl hört erst zu, wenn auch die Oberfläche steht.
			build.offer_ready.emit.call_deferred()
	layout_changed.emit()

# Heinzelmann: Verliehene Segen rücken mit jedem Raum näher und kommen eine Seltenheit höher zurück.
func collect_work() -> void:
	var waiting: Array = []
	var news: Array[String] = []
	for job: Dictionary in RunManager.workshop:
		job.rooms = int(job.rooms)-1
		if job.rooms > 0:
			waiting.append(job)
			continue
		var entry := build.make_entry(load(job.item),int(job.tier))
		entry.level = maxi(entry.level,int(job.level))
		var rival := build.conflict(entry.item)
		if rival:
			# Der Platz ist inzwischen belegt: Elias wählt, der andere steigt sonst eine Stufe. Ein zweiter wartet einen Raum.
			if not build.choices.is_empty():
				job.rooms = 1
				waiting.append(job)
				continue
			build.choices.assign([entry,build.make_entry(rival.item,rival.tier)])
			# Hier gibt es nichts neu zu ziehen, der Würfelbecher bleibt zu.
			build.asked = []
		else:
			var same := build.owned(entry.item)
			if same:
				build.active.erase(same)
			build.active.append(entry)
		news.append("%s (%s)" % [entry.item.title,BuildManager.TIERS[entry.tier]])
	RunManager.workshop = waiting
	if news.is_empty():
		return
	build.rebuild()
	build.note_finds()
	build.changed.emit()
	remark.emit.call_deferred("Der Heinzelmann liefert: "+", ".join(news))

# Hält die Nacht fest. Ohne geladenes Profil (Testszenen, F6) bleibt die Festplatte unberührt.
func store() -> void:
	if GameState.loaded:
		SaveManager.save_night(NightSave.capture(self))

# Im Kampf und im Gespräch gilt weiter der Stand vom Eingang des Raums.
func steady() -> bool:
	return RunManager.cleared or RunManager.current.kind in ["shop","rest"] or (RunManager.aboard and wave == 0)

# Sichert am Ende des Bilds, damit Lohn und folgende Auswahl zusammen im Stand landen.
func checkpoint() -> void:
	if not due:
		due = true
		settle_checkpoint.call_deferred()

func settle_checkpoint() -> void:
	due = false
	if is_inside_tree() and RunManager.current and not RunManager.settled and not doors.is_empty() and hero.health.current > 0 and steady():
		store()

# Vor dem Weg ins Hauptmenü. False, wenn diese Nacht nicht gesichert ist.
func keep() -> bool:
	settle_checkpoint()
	return GameState.loaded and not SaveManager.load_night().is_empty()

func unlock() -> void:
	RunManager.steer(RunManager.routes())
	for door: TownDoor in doors:
		door.unlocked = true
		door.queue_redraw()

func room_scene() -> PackedScene:
	var stop := RunManager.current
	if stop.area > 0 and stop.kind != "porch":
		var deep: Array = DEPTHS[stop.area]
		return load("res://scenes/rooms/%s/%s.tscn" % [deep[0],deep[2].get(stop.kind,deep[1][stop.layout])])
	return SPECIAL.get(stop.kind,LAYOUTS[stop.layout])

# Türen zu den nächsten Räumen. Die Kutsche ruft das ein zweites Mal für ihre Ziele auf.
func place_doors() -> void:
	for door: TownDoor in doors:
		door.free()
	doors.clear()
	var exits := RunManager.routes()
	if RunManager.current.kind != "porch":
		RunManager.steer(exits)
	for i: int in exits.size():
		var door := TownDoor.new()
		door.target = exits[i]
		var slot := i if exits.size() == 3 else (1 if exits.size() == 1 else i*2)
		door.position = layout.get_node("Door%d" % slot).position
		layout.add_child(door)
		doors.append(door)

# Alle Gegnermodelle, die in diesem Raum auftreten können.
func enemy_models() -> Array[String]:
	var models: Array[String] = []
	var stop := RunManager.current
	for turn: int in stop.roster.size():
		var types := stop.roster[turn]
		for i: int in types.size():
			var data := catalog[types[i]]
			if strong(i,turn):
				data = data.duplicate() as EnemyData
				data.elite = true
			var found: Array[String] = [EnemySprite.model_for(data)]
			# Alb und die Bosse beschwören, was in ihrem Gebiet umgeht.
			if "summon" in data.patterns or "summon" in data.second:
				found.append(EnemySprite.model_for(catalog[RunManager.region().minion]))
			for id: String in found:
				if id not in models:
					models.append(id)
	if stop.kind == "event":
		if Encounters.at(stop.event_id).id == "severin":
			models.append(EnemySprite.model_for(catalog["ancient_vampire"]))
		models.append_array(Encounters.models(Encounters.at(stop.event_id),self))
	elif RunManager.twin and not stop.peaceful():
		models.append(MirrorAlly.MODEL)
	# Hirte der Toten ruft auch in fremden Räumen Wiedergänger.
	var risen := EnemySprite.model_for(catalog["revenant"])
	if build.find("undead") and risen not in models:
		models.append(risen)
	return models

func _exit_tree() -> void:
	EnemySprite.prepare([] as Array[String])

# Feste Lager an den Markern haben nur Bosse und ruhige Räume. In Kämpfen sucht jede Welle ihre Lager selbst:
# eine Gruppe steigt nahe bei Elias auf, die übrigen verteilen sich über den Raum.
const NEAR := Vector2(380,600)
const NEXT := Vector2(550,950)
const FAR := Vector2(500,1600)
# Weiter als so müssen zwei Lager nicht auseinanderliegen, dann entscheidet der Zufall.
const APART := 700.0
# Raster der Stellen, an denen ein Lager Platz hat und Elias hinkommt. Leer heißt: Marker benutzen.
const STEP := 6
var ground: Array[Vector2] = []

func settle_spots() -> void:
	var rings := MapGenerator.GROUP
	for slots: PackedInt32Array in RunManager.current.waves:
		for slot: int in slots:
			rings = maxi(rings,slot/MapGenerator.CAMPS+1)
	spots.clear()
	spots.resize(MapGenerator.CAMPS*rings)
	ground.clear()
	if RunManager.current.kind in ["fight","elite","curse"]:
		ground = campsites()
	scatter(range(spots.size()),0)

# Alle Stellen mit Platz ringsum, die vom Eingang aus zu Fuß erreichbar sind.
func campsites() -> Array[Vector2]:
	var found: Array[Vector2] = []
	var start := Vector2i((layout.get_node("PlayerStart").position/paths.cell_size).round())
	var seen := {start:true}
	var open: Array[Vector2i] = [start]
	while not open.is_empty():
		var cell: Vector2i = open.pop_back()
		if cell.x % STEP == 0 and cell.y % STEP == 0 and roomy(Vector2(cell)*paths.cell_size,110):
			found.append(Vector2(cell)*paths.cell_size)
		for way: Vector2i in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var next := cell+way
			if not seen.has(next) and paths.is_in_boundsv(next) and not paths.is_point_solid(next):
				seen[next] = true
				open.append(next)
	return found

# Legt die Plätze dieser Nummern fest: erst die Lager, dann daneben die übrigen Plätze der Gruppen,
# begehbar, vom Lager aus erreichbar, weg von Elias und von den anderen.
func scatter(slots: Array, turn: int) -> void:
	var from: Vector2 = layout.get_node("PlayerStart").position if turn == 0 else hero.position
	var dice := RandomNumberGenerator.new()
	var stop := RunManager.current
	dice.seed = hash([RunManager.run_seed,stop.area,stop.depth,stop.lane,turn,"Lager"])
	# Die Lager der Welle zuerst, das vorderste liegt am nächsten.
	var order: Array[int] = []
	for slot: int in (Array(stop.waves[turn]) if turn < stop.waves.size() else [])+slots:
		if slot % MapGenerator.CAMPS not in order:
			order.append(slot % MapGenerator.CAMPS)
	var taken: Array[Vector2] = []
	for camp: int in order:
		spots[camp] = pitch(taken,from,dice) if not ground.is_empty() else marker(camp)
		taken.append(spots[camp])
	for slot: int in slots:
		if slot < MapGenerator.CAMPS:
			continue
		var base := spots[slot % MapGenerator.CAMPS]
		var best := base
		var score := 0.0
		for reach: float in [90.0,130.0,170.0,210.0] if slot < MapGenerator.CAMPS*MapGenerator.GROUP else [130.0,190.0,250.0,310.0]:
			for step: int in 16:
				var point := base+Vector2.from_angle(step*TAU/16)*reach
				if not free_way(base,point) or point.distance_to(from) < 300:
					continue
				var room_left := 160.0
				for other: Vector2 in taken:
					room_left = minf(room_left,point.distance_to(other))
				if room_left > score:
					score = room_left
					best = point
		spots[slot] = best
		taken.append(best)

# Kleine Räume haben vier Marker, dort teilen sich die letzten Lager die ersten.
func marker(camp: int) -> Vector2:
	return (layout.get_node("Spawn%d" % camp if layout.has_node("Spawn%d" % camp) else "Spawn%d" % (camp % 4)) as Node2D).position

func pitch(taken: Array[Vector2], from: Vector2, dice: RandomNumberGenerator) -> Vector2:
	var band: Vector2 = [NEAR,NEXT,FAR][mini(taken.size(),2)]
	for limit: Vector2 in [band,FAR,Vector2(NEAR.x,INF)]:
		var best := Vector2.INF
		var score := 0.0
		for point: Vector2 in ground:
			var gap := point.distance_to(from)
			if gap < limit.x or gap > limit.y:
				continue
			var free := APART
			for other: Vector2 in taken:
				free = minf(free,point.distance_to(other))
			free *= dice.randf_range(0.8,1.0)
			# Unter zwei Gruppenbreiten wäre es kein eigenes Lager mehr.
			if free > maxf(score,180):
				score = free
				best = point
		if best != Vector2.INF:
			return best
	return marker(taken.size() % MapGenerator.CAMPS)

# Marta stellt sich neben die Kerze: ein freier Platz in Reichweite, weg von Türen und Eingang.
func place_stall(station: Vector2) -> void:
	var best := Vector2.INF
	var score := -INF
	for reach: float in [300.0,350.0,400.0]:
		for turn: int in 24:
			var point := station+Vector2.from_angle(turn*TAU/24)*reach
			if not roomy(point,90):
				continue
			var gap := minf(point.distance_to(layout.get_node("PlayerStart").position),point.distance_to(lamp.position))
			for door: TownDoor in doors:
				gap = minf(gap,point.distance_to(door.position))
			# Lieber neben als vor oder hinter der Kerze.
			var value := minf(gap,260)-absf(point.y-station.y)*0.4-reach*0.2
			if value > score:
				score = value
				best = point
	if best == Vector2.INF:
		return
	stall = preload("res://scripts/rooms/station.gd").new()
	stall.stall = true
	stall.position = best
	layout.add_child(stall)

func place_gifts() -> void:
	for i: int in 2:
		var station := preload("res://scripts/rooms/station.gd").new()
		station.gift = ["Segen","Augment"][i]
		station.position = layout.get_node(["Station","Station2"][i]).position
		layout.add_child(station)
		gifts.append(station)

# Elias nimmt eine Gabe, das Tor in die Stadt geht auf.
func take_gift(kind: String) -> void:
	if RunManager.cleared:
		return
	build.prepare_gift(kind)
	service_result = kind
	finish_room("Bereit")

func roomy(at: Vector2, radius: float) -> bool:
	for turn: int in 12:
		if not free_way(at,at+Vector2.from_angle(turn*TAU/12)*radius):
			return false
	return true

# Gerade Strecke ohne Loch, Wand, Requisit oder Rinne.
func free_way(from: Vector2, to: Vector2) -> bool:
	for step: int in range(1,13):
		var point := from.lerp(to,step/12.0)
		var cell := Vector2i((point/paths.cell_size).round())
		if not paths.is_in_boundsv(cell) or paths.is_point_solid(cell):
			return false
	return layout.channel == null or not layout.channel.holds(to)

func announce(seconds: float) -> void:
	delay = seconds
	var stop := RunManager.current
	var slots := stop.waves[wave]
	# Spätere Wellen steigen dort auf, wo Elias gerade ist.
	if wave > 0 and not ground.is_empty():
		scatter(Array(slots),wave)
	for i: int in slots.size():
		var mark := SpawnMark.create(stop.area,seconds,strong(i,wave),slots[i])
		mark.position = spots[slots[i]]
		layout.add_child(mark)
		warnings.append(mark)

# Die Elite steht vorn in der letzten Welle. Wo es keine mit Namen gibt, ist der erste Gegner jeder Welle verstärkt.
# Die Alben aus dem Koffer kommen davor und bleiben normal.
func strong(place: int, turn: int) -> bool:
	var stop := RunManager.current
	if stop.dance:
		return place == 0 and turn == stop.roster.size()-1
	return stop.kind == "elite" and place == 0 and not (stop.ambush and turn == 0) and (stop.champion() == null or turn == stop.roster.size()-1)

# Wer in dieser Welle eine Rüstung über seinem Leben trägt: die Vorderen, die nicht ohnehin stark oder gepanzert sind.
# Höchstens die halbe Welle. Leben und Zahl der Gegner ändert das nicht.
const PLATED_FROM := 5
func plated(turn: int) -> Array[int]:
	var stop := RunManager.current
	var places: Array[int] = []
	var wanted := int(Tuning.value("plated"))
	if stop.kind not in ["fight","elite","curse"] or wanted == 0 or (stop.area == 0 and stop.depth < PLATED_FROM) or (stop.ambush and turn == 0):
		return places
	var types := stop.roster[turn]
	for i: int in types.size():
		if places.size() >= mini(wanted+stop.area,types.size()/2):
			break
		if not strong(i,turn) and catalog[types[i]].armor == 0 and types[i] not in MapGenerator.SHOOTERS and types[i] not in MapGenerator.SOLO:
			places.append(i)
	return places

func clear_warnings() -> void:
	for mark: SpawnMark in warnings:
		mark.close()
	warnings.clear()

func spawn_wave() -> void:
	RunManager.aboard = false
	clear_warnings()
	var slots := RunManager.current.waves[wave]
	var types := RunManager.current.roster[wave]
	var turn := wave
	var shells := plated(turn)
	wave += 1
	for i: int in slots.size():
		var at := spots[slots[i]]
		var unit := spawn(types[i],at,strong(i,turn) and RunManager.current.champion() == null)
		if i in shells:
			unit.health.setup(unit.health.maximum,unit.health.max_armor+ceili(unit.health.maximum*Tuning.value("plate")*(1.0+0.5*RunManager.area())),unit.health.elite)
		unit.squad = turn*MapGenerator.CAMPS+slots[i] % MapGenerator.CAMPS
		unit.dozing = unit.data.second.is_empty()
	lull = 0
	notice(0)
	if RunManager.current.kind == "mini" and is_instance_valid(boss):
		hound(boss)
	foe = enemies.front()
	if is_instance_valid(boss) and not boss.data.barks.is_empty():
		bark.emit(boss.data.barks[0])
	if RunManager.current.kind == "boss" and is_instance_valid(boss) and "ancient_vampire" in types:
		feud = SeverinFeud.new()
		add_child(feud)
		feud.start(self,boss)
		RunManager.feud = feud

# Der Kirchengrimm ist satt vom Knochen oder hat den Griff an seinen Schwanz nicht vergessen.
func hound(grim: Revenant) -> void:
	if RunManager.hound == "bone":
		grim.health.setup(ceili(grim.data.life*0.5),grim.data.armor,grim.data.elite)
		remark.emit("Der Kirchengrimm hat Bauchweh. Es war ein großer Knochen.")
	elif RunManager.hound == "tail":
		grim.data.patterns = grim.data.second
		grim.data.warning *= 0.85
		grim.stats.speed *= 1.15
		grim.data.tint = Color("ff4a3a")
		remark.emit("Der Kirchengrimm erinnert sich an deine Hand.")

# Weckt Gruppen, denen Elias zu nahe kommt. Ist es zu lange still, kommt die nächste zu ihm.
func notice(dt: float) -> void:
	var nearest: Revenant = null
	var fighting := false
	for unit: Revenant in enemies:
		if not unit.dozing:
			fighting = true
			continue
		if unit.position.distance_to(hero.position) < Tuning.value("notice"):
			rouse(unit.squad)
			fighting = true
		elif nearest == null or unit.position.distance_to(hero.position) < nearest.position.distance_to(hero.position):
			nearest = unit
	lull = 0.0 if fighting else lull+dt
	if lull >= Tuning.value("patience") and nearest:
		rouse(nearest.squad)

func rouse(squad: int) -> void:
	for unit: Revenant in enemies:
		if unit.squad == squad:
			unit.dozing = false

func end_feud() -> void:
	RunManager.feud = null
	if is_instance_valid(feud):
		feud.queue_free()
	feud = null

func spawn(id: String, at: Vector2, enhanced := false, summoned := false) -> Revenant:
	var enemy := ENEMY.instantiate() as Revenant
	enemy.id = id
	enemy.data = catalog[id].duplicate() as EnemyData
	var data := enemy.data
	Tuning.shape(id,data,RunManager.area(),enhanced)
	met += 1
	if enhanced:
		data.elite = true
		data.armor += 50
		data.life = ceili(data.life*1.5)
		data.damage = roundi(data.damage*1.2)
		data.warning *= 0.9
	data.damage = roundi(data.damage*(1.0+0.15*GameState.rung("hunger")))
	data.armor += 20*GameState.rung("iron")
	if id == "ancient_vampire" and RunManager.toast:
		data.armor = 0
	if not data.second.is_empty():
		boss = enemy
		vex(id,data)
	enemy.minion = summoned
	enemy.position = at
	enemy.target = hero
	enemy.paths = paths
	enemy.collision_mask |= AbyssPit.LAYER
	$Entities.add_child(enemy)
	enemy.build = build
	enemy.health.setup(data.life,data.armor,data.elite)
	enemies.append(enemy)
	enemy.health.died.connect(on_kill.bind(enemy))
	Ledger.met_foe(data.title)
	return enemy

# Glocke „Zorn der Alten“: Alle Bosse holen schneller aus, Zwischenbosse können mehr, und die großen geben eine Zugabe.
const TRICKS: Dictionary[String,String] = {"church_grim":"blasts","rattenkoenig_alt":"spiral","hakenmann":"swarm"}
const ENCORES: Dictionary[String,PackedStringArray] = {
	"ancient_vampire":["toll","waltz","hands","blasts","spiral","swarm"],
	"glockengiesser":["toll","bells","charge","pour","charge","smash"],
	"wassermann":["cups","pour","flood","fan","pour","smash"],
}
func vex(id: String, data: EnemyData) -> void:
	var strokes := GameState.rung("wrath")
	if strokes > 0:
		data.warning *= 0.75
	if strokes > 1 and RunManager.current.kind == "mini" and TRICKS.has(id):
		data.patterns.insert(1,TRICKS[id])
		data.second.insert(1,TRICKS[id])
	if strokes > 2 and RunManager.current.kind == "boss" and ENCORES.has(id):
		data.encore = ENCORES[id]

# Severin steht vom Tisch auf: kurzer Kampf auf Zeit statt bis zum Ende.
func start_duel() -> void:
	duel = DUEL_TIME
	foe = spawn("ancient_vampire",layout.get_node("Spawn0").position)
	# Eine zweite Phase hebt er sich für das Domtor auf.
	foe.data.second = foe.data.patterns
	foe.data.third = PackedStringArray()
	foe.health.setup(DUEL_LIFE)

func end_duel(won: bool) -> void:
	remark.emit(Encounters.DUEL_WON if won else Encounters.DUEL_LOST)
	for enemy: Revenant in enemies:
		enemy.cancel_preview()
		enemy.queue_free()
	enemies.clear()
	foe = null
	boss = null
	service_result = "Andenken" if won else "Weg frei"
	finish_room("Augment" if won else "")

# Eine Begegnung, bei der Elias zur Waffe greift. Der Raum bleibt zu, bis die Aufgabe vorbei ist.
func start_trial(id: String) -> void:
	trial = load("res://scripts/story/trials/%s.gd" % {"chase":"wisps","join":"theatre","hold":"stand","play":"skittles","duel":"mirror"}[id]).new()
	layout.add_child(trial)
	trial.begin(self)
	foe = enemies.front() if not enemies.is_empty() else null

func minions() -> int:
	var count := 0
	for unit: Revenant in enemies:
		if unit.minion:
			count += 1
	return count

func summon_point() -> Vector2:
	var best := Vector2.ZERO
	var score := -1.0
	for slot: int in 4:
		var point: Vector2 = layout.get_node("Spawn%d" % slot).position
		var distance := hero.position.distance_to(point)
		for unit: Revenant in enemies:
			distance = minf(distance,unit.position.distance_to(point))
		if distance > score:
			score = distance
			best = point
	return best

func summon(at: Vector2) -> void:
	if not RunManager.cleared and minions() < 3:
		spawn(RunManager.region().minion,at,false,true)

func on_kill(enemy: Revenant) -> void:
	enemies.erase(enemy)
	Ledger.beat_foe(enemy.data.title)
	if boss == enemy:
		boss = null
		if enemy.data.barks.size() > 2 and RunManager.final_boss():
			RunManager.parting = enemy.data.barks[-1]
		if feud:
			feud.won()
			end_feud()
	build.executor.killed(enemy)
	if RunManager.soul == "keep":
		RunManager.souls += 1
		hero.stats.power += 0.01
	if enemy.data.elite and enemy.data.second.is_empty():
		build.trophies.triumph()
	if RunManager.cleared:
		return
	if trial:
		foe = enemies.front() if not enemies.is_empty() else null
		trial.fell(enemy)
		return
	if not enemies.is_empty():
		foe = enemies.front()
		if hurry():
			announce(Tuning.value("gap"))
		return
	foe = null
	if duel > 0:
		build.savor = true
		end_duel(true)
		build.savor = false
		return
	if delay > 0:
		# Die nächste Welle ist schon unterwegs.
		return
	if wave < RunManager.current.waves.size():
		announce(Tuning.value("gap"))
	else:
		# Am Ende der Nacht wartet das Ergebnis, bis der letzte Schlag gewirkt hat.
		build.savor = doors.is_empty()
		finish_room()
		build.savor = false

# Steht nur noch ein Gegner, nach einer großen Welle zwei, rückt die nächste schon nach. Der allererste Raum einer Nacht
# bleibt ruhig, und wer eine Elite vor sich hat, darf sie erst zu Ende bringen.
func hurry() -> bool:
	return enemies.size() <= rest() and delay <= 0 and duel <= 0 and wave < RunManager.current.waves.size() and RunManager.reached() > 0 and not enemies.any(func(unit: Revenant) -> bool: return unit.data.elite)

func rest() -> int:
	return int(Tuning.value("rest")) if wave > 0 and wave <= RunManager.current.waves.size() and RunManager.current.waves[wave-1].size() >= HORDE else 1

func finish_room(extra := "") -> void:
	if RunManager.cleared or hero.health.current <= 0:
		return
	clear_warnings()
	record("")
	RunManager.claim(hero)
	if unscathed and wave > 0:
		Ledger.work("flawless")
	build.divine.cleared()
	if service_result != "":
		RunManager.receipt = service_result
	delay = 0
	duel = 0
	lamp.rest()
	if doors.is_empty():
		completed.emit()
	elif RunManager.current.peaceful():
		unlock()
		var offers: Array[String] = []
		if extra:
			offers.append(extra)
		build.offer_all(offers)
		checkpoint()
	else:
		RunManager.waiting = true
		place_reward()
		checkpoint()

# Elias nimmt den Lohn: Gold, Herz und Trophäe sofort, alles andere kommt zur Wahl. Dann gehen die Türen auf.
func take_reward() -> void:
	if not RunManager.waiting:
		return
	var stop := RunManager.current
	var offers: Array[String] = []
	if stop.lure() == "Trophäe":
		build.claim_trophy(stop.champion().trophy)
	elif stop.order():
		offers.append(stop.order())
		if stop.kind == "mini" and RunManager.hound == "tail":
			offers.append(stop.order())
	if stop.kind == "mini":
		RunManager.hound = ""
	if stop.dance:
		if stop.champion():
			build.claim_trophy(stop.champion().trophy)
		else:
			offers.append("Augment")
	if stop.order() == "":
		build.combos.word(stop.prize(),hero.position)
	RunManager.collect(hero)
	if is_instance_valid(reward):
		reward.queue_free()
	reward = null
	unlock()
	build.offer_all(offers)
	checkpoint()

func place_reward() -> void:
	reward = RoomReward.new()
	reward.stop = RunManager.current
	reward.hero = hero
	reward.position = reward_spot()
	layout.add_child(reward)

# Freier Platz, der Raummitte am nächsten: rundum Boden, zu Fuß erreichbar, weg von Türen, Laterne und Wasser.
# Davor soll nichts Hohes stehen, das ihn verdeckt. Nur wenn es solchen Platz nicht gibt, geht es auch ohne freie Sicht.
func reward_spot() -> Vector2:
	var middle := world_bounds.get_center()
	var cell := func(at: Vector2) -> Vector2i: return Vector2i((at/paths.cell_size).round())
	var start: Vector2 = layout.get_node("PlayerStart").position
	for need: Array in [[75.0,true],[50.0,true],[75.0,false],[30.0,false]]:
		var radius: float = need[0]
		for ring: int in 30:
			for turn: int in maxi(1,ring*4):
				var point := middle+Vector2.from_angle(turn*TAU/maxi(1,ring*4))*ring*40
				if not paths.is_in_boundsv(cell.call(point)) or paths.is_point_solid(cell.call(point)) or not roomy(point,radius):
					continue
				if need[1] and not (roomy(point+Vector2(0,90),radius) and roomy(point+Vector2(0,180),radius) and roomy(point+Vector2(0,270),30)):
					continue
				if point.distance_to(lamp.position) < 130 or doors.any(func(door: TownDoor) -> bool: return door.position.distance_to(point) < 170):
					continue
				if not paths.get_id_path(cell.call(start),cell.call(point)).is_empty():
					return point
	return start

func record(ending: String) -> void:
	if met > 0:
		Tuning.note({"title":RunManager.current.title(),"area":RunManager.region().name,"foes":met,"time":clock,"toll":toll,"changes":Tuning.changes(),"ending":ending})

# Derselbe Raum noch einmal, mit Leben, Funden und Gold vom Eingang. False, wenn es keinen Stand gibt.
func rewind() -> bool:
	var saved: Dictionary = entry.duplicate(true)
	if saved.is_empty() or not NightSave.restore(saved):
		return false
	RunManager.resumed = saved
	if GameState.loaded:
		SaveManager.save_night(saved)
	return true

func skip() -> void:
	if RunManager.cleared:
		return
	for enemy: Revenant in enemies:
		enemy.cancel_preview()
		enemy.queue_free()
	enemies.clear()
	foe = null
	boss = null
	finish_room()
	take_reward()

func _physics_process(dt: float) -> void:
	if hero.health.current <= 0:
		return
	if RunManager.expired:
		return
	if wave > 0 and not RunManager.cleared:
		clock += dt
	if GameState.rung("short") > 0 and RunManager.current.kind != "porch":
		RunManager.remaining = maxf(0,RunManager.remaining-dt)
		if RunManager.remaining <= 0:
			RunManager.expired = true
			EventBus.finished.emit()
			return
	if not build.choices.is_empty():
		return
	if passing(dt):
		return
	flow(dt)
	if is_instance_valid(stall) and Input.is_action_just_pressed("interact") and hero.position.distance_to(stall.position) <= 115:
		stall_requested.emit()
		return
	if RunManager.waiting:
		if is_instance_valid(reward) and reward.near() and Input.is_action_just_pressed("interact"):
			take_reward()
	elif RunManager.cleared:
		for door: TownDoor in doors:
			door.near = hero.position.distance_to(door.position) < 88
			door.queue_redraw()
			if door.near and door.unlocked and Input.is_action_just_pressed("interact"):
				leave_through(door)
				return
	elif duel > 0:
		duel -= dt
		if duel <= 0:
			end_duel(false)
	elif RunManager.current.kind == "porch":
		if Input.is_action_just_pressed("interact"):
			for gift: Node2D in gifts:
				if hero.position.distance_to(gift.position) <= 130:
					take_gift(gift.gift)
					return
	elif trial:
		trial.tick(dt)
	elif RunManager.current.peaceful():
		if Input.is_action_just_pressed("interact") and hero.position.distance_to(layout.get_node("Station").position) <= 115:
			station_requested.emit()
	else:
		if delay > 0:
			delay -= dt
			if delay <= 0:
				spawn_wave()
		notice(dt)
		if lamp.lit and not enemies.is_empty():
			lamp.tick(dt,hero,enemies)

# Rinne und Becken der Siele. Das Wasser steht still, bis die erste Welle da ist, und läuft nach dem Kampf ab.
func flow(dt: float) -> void:
	var running := not RunManager.cleared and wave > 0
	if layout.saucers:
		layout.saucers.tick(dt,hero)
	if layout.channel == null:
		return
	if not running:
		if layout.channel.calling():
			layout.channel.rest()
		return
	var before := layout.channel.tide
	layout.channel.tick(dt,self)
	if before == SluiceChannel.Tide.EBB and layout.channel.calling() and not RunManager.soaked:
		RunManager.soaked = true
		remark.emit("Es grollt in den Rohren. Rauf auf den Steg oder weg von der Rinne!")

# Der alte Arena-Boden entfällt, den Raum zeichnet RoomLayout.
func _draw() -> void:
	pass
