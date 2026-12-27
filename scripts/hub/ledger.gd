class_name Ledger
extends RefCounted

# Das Auftragsbuch: was im Hof und am Waffenständer freigeschaltet wird, wodurch und für wie viel.
# Erst kommt das Ereignis, dann steht das Stück im Buch und kostet Erinnerungen. Je Rückkehr geht ein bezahltes Stück.
# Den Stand hält GameState: pieces (gekauft), deeds (was schon geschehen ist), codex (Nachschlagewerk).

# deed: Ereignis, das die Zeile öffnet. latest: spätestens nach so vielen Nächten. held: spätestens nach HELD Nächten mit dieser Waffe.
# after: Stücke, die schon im Hof sein müssen. Ohne cost kommt das Stück von selbst.
const PIECES: Dictionary[String,Dictionary] = {
	"clock": {"title": "Domuhr", "cost": 0, "latest": 1, "task": "Kehre zum ersten Mal in den Hof zurück", "use": "Hier verstärkst du Elias mit sieben Talenten."},
	"dummy": {"title": "Übungsskelett", "cost": 0, "latest": 1, "task": "Kehre zum ersten Mal in den Hof zurück", "use": "Schlag zu, es hält still. Hier probierst du jede deiner Waffen aus."},
	"book": {"title": "Bücherschrank", "cost": 0, "latest": 2, "task": "Kehre zum zweiten Mal in den Hof zurück", "use": "Aufträge, Neues für den Hof und alles, was dir begegnet ist."},
	"spear": {"title": "Silberlanze und Waffenständer", "cost": 20, "deed": "reach_grim", "latest": 3, "after": ["book"], "task": "Komm bis zum Kirchengrimm", "use": "Am Ständer wechselst du die Waffe. Die Lanze hängt schon dran."},
	"well": {"title": "Brunnen", "cost": 20, "latest": 4, "after": ["book"], "task": "Spiele vier Nächte", "use": "Wirf eine Münze für einen Gott. Dein erster Segen der Nacht kommt sicher von ihm."},
	"gun": {"title": "Bockbüchse", "cost": 30, "deed": "beat_grim", "latest": 6, "after": ["book","spear"], "task": "Besiege den Kirchengrimm", "use": "Zwei Läufe Silberschrot und eine gezielte Vollkugel."},
	"door": {"title": "Domschild", "cost": 40, "deed": "reach_severin", "latest": 8, "after": ["book","spear"], "task": "Komm bis zu Graf Severin", "use": "Halten deckt und stürmt an, der Wurf springt weiter."},
	"coach": {"title": "Kutsche", "cost": 40, "deed": "beat_severin", "latest": 10, "after": ["book"], "task": "Besiege Graf Severin", "use": "Fährt dich direkt in ein Gebiet, das du schon erreicht hast."},
	"bells": {"title": "Glockenseile", "cost": 30, "deed": "beat_severin", "latest": 12, "after": ["book"], "task": "Besiege Graf Severin", "use": "Mach dir die Nacht schwerer und bring mehr Erinnerungen heim."},
	"pair": {"title": "Säbelpaar", "cost": 60, "deed": "beat_grim_sabre", "held": "sabre", "after": ["book","spear"], "task": "Besiege den Kirchengrimm mit dem Jägersäbel", "use": "Zweite Form des Säbels. Treffer geben Takt, der Totentanz gibt ihn aus."},
	"vane": {"title": "Wetterhahn", "cost": 60, "deed": "beat_grim_spear", "held": "spear", "after": ["book","spear"], "task": "Besiege den Kirchengrimm mit der Silberlanze", "use": "Zweite Form der Lanze. Sprung über Gegner und Abgründe, harte Landung."},
	"dragon": {"title": "Pechdrache", "cost": 60, "deed": "reach_severin_gun", "held": "gun", "after": ["book","gun"], "task": "Komm mit der Bockbüchse bis zu Graf Severin", "use": "Zweite Form der Büchse. Feuerstrahl, dazu Pech, das in Flammen aufgeht."},
	"turnstile": {"title": "Drehtür", "cost": 60, "deed": "reach_severin_door", "held": "door", "after": ["book","door"], "task": "Komm mit dem Domschild bis zu Graf Severin", "use": "Zweite Form des Schilds. Dreht Gegner und Geschosse mit, wirft sie hinaus."},
}
const HELD := 3
# Aufträge, die nur Erinnerungen bringen. Sie zählen, sobald der Bücherschrank im Hof steht.
const TASKS: Dictionary[String,Dictionary] = {
	"flawless": {"task": "Schließe einen Kampfraum ohne Treffer ab", "goal": 1, "pay": 10},
	"pit": {"task": "Stürze fünf Gegner in den Abgrund", "goal": 5, "pay": 10},
	"echo": {"task": "Hole dein Echo zurück", "goal": 1, "pay": 10},
	"gods": {"task": "Nimm Segen von allen sechs Göttern an", "goal": 6, "pay": 20},
}

# ---------- Stücke ----------

static func owns(id: String) -> bool:
	return id in GameState.pieces

# Ist das Ereignis geschehen, das diese Zeile im Buch öffnet?
static func earned(id: String) -> bool:
	var piece := PIECES[id]
	if GameState.deeds.get(piece.get("deed",""),0) > 0:
		return true
	return late(id) <= 0

# Wie viele Nächte es noch dauert, bis das Stück auch ohne sein Ereignis kommt.
static func late(id: String) -> int:
	var piece := PIECES[id]
	if piece.has("held"):
		return HELD-GameState.deeds.get("nights_"+piece.held,0)
	return piece.latest-GameState.runs

# Steht die Zeile rechts im Buch und wartet auf Bezahlung?
static func offered(id: String) -> bool:
	return not owns(id) and earned(id) and PIECES[id].get("after",[]).all(owns)

# Ein bezahltes Stück je Rückkehr.
static func served() -> bool:
	return GameState.bought == GameState.runs

static func can_buy(id: String) -> bool:
	return PIECES.has(id) and offered(id) and not served() and GameState.memories >= PIECES[id].cost

static func buy(id: String) -> bool:
	if not can_buy(id):
		return false
	GameState.memories -= PIECES[id].cost
	GameState.bought = GameState.runs
	add(id)
	GameState.persist()
	return true

static func add(id: String) -> void:
	if not owns(id):
		GameState.pieces.append(id)
		GameState.fresh.append(id)

# Nach jeder Nacht: Was nichts kostet, kommt von selbst.
static func settle() -> void:
	count("nights_"+GameState.weapon)
	for id: String in PIECES:
		if PIECES[id].cost == 0 and offered(id):
			add(id)

# Spielstände von früher: Was seither gratis dazukam, steht einfach da.
static func catch_up() -> void:
	if offered("dummy"):
		GameState.pieces.append("dummy")

# Testhilfe: der volle Hof auf einen Schlag.
static func open_all() -> void:
	for id: String in PIECES:
		add(id)
	for area: int in range(1,MapGenerator.AREAS.size()):
		GameState.deeds["area_%d" % area] = maxi(1,GameState.deeds.get("area_%d" % area,0))
	GameState.persist()

# Wo ein Stück im Hof steht. Alle Waffen hängen am selben Ständer.
static func place(id: String) -> String:
	return "rack" if id in GameState.WEAPONS or id in GameState.FORMS else id

# Fährt die Kutsche in dieses Gebiet? In die Katakomben immer, auch wenn sie erst nach zehn Nächten ohne Sieg über Severin kam.
static func reachable(area: int) -> bool:
	return area == 0 or (area == 1 and owns("coach")) or GameState.deeds.get("area_%d" % area,0) > 0

# ---------- Ereignisse ----------

static func count(deed: String, amount := 1) -> void:
	GameState.deeds[deed] = mini(9999,GameState.deeds.get(deed,0)+amount)

# Hält ein Ereignis fest und meldet, was dadurch neu ins Buch kommt.
static func note(deed: String) -> void:
	var before := PIECES.keys().filter(offered)
	count(deed)
	count(deed+"_"+GameState.weapon)
	for id: String in PIECES:
		if offered(id) and id not in before:
			EventBus.notice.emit("Neu im Auftragsbuch",PIECES[id].title)
	GameState.persist()

# Elias betritt einen Raum.
static func arrive(stop: MapGenerator.Stop) -> void:
	if stop.area > 0 and stop.depth == 0:
		note("area_%d" % stop.area)
	elif stop.area == 0 and stop.kind in ["mini","boss"]:
		note("reach_grim" if stop.kind == "mini" else "reach_severin")

# Ein Raum ist geschafft.
static func clear(stop: MapGenerator.Stop) -> void:
	if stop.area == 0 and stop.kind in ["mini","boss"]:
		note("beat_grim" if stop.kind == "mini" else "beat_severin")

# ---------- Aufträge für Erinnerungen ----------

static func progress(id: String) -> int:
	return mini(TASKS[id].goal,GameState.deeds.get("task_"+id,0))

static func done(id: String) -> bool:
	return progress(id) >= TASKS[id].goal

# Setzt den Stand eines Auftrags. Der Lohn kommt sofort und nur einmal.
static func work(id: String, reached := -1) -> void:
	if not owns("book") or done(id):
		return
	GameState.deeds["task_"+id] = reached if reached >= 0 else progress(id)+1
	if done(id):
		GameState.memories += TASKS[id].pay
		EventBus.notice.emit("Auftrag erfüllt","%s   ·   +%d Erinnerungen" % [TASKS[id].task,TASKS[id].pay])
	GameState.persist()

# ---------- Nachschlagewerk ----------

static func met_foe(title: String) -> void:
	GameState.codex["foe:"+title] = maxi(0,GameState.codex.get("foe:"+title,0))

static func beat_foe(title: String) -> void:
	GameState.codex["foe:"+title] = mini(9999,GameState.codex.get("foe:"+title,0)+1)

# Merkt sich Segen und Augments beim ersten Tragen und zählt die Götter für den Auftrag.
static func carry(items: Array) -> void:
	for item: BuildItem in items:
		GameState.codex["item:"+BuildManager.key(item)] = 1
	if owns("book") and not done("gods"):
		var gods := {}
		for item: BuildItem in items:
			for god: String in item.patron.split(" + ",false):
				gods[god] = true
				GameState.deeds["god_"+god] = 1
		var known := 0
		for god: String in UiStyle.Seal.NAMES:
			known += int(GameState.deeds.get("god_"+god,0) > 0)
		if known > progress("gods"):
			work("gods",known)

static func knows(key: String) -> bool:
	return GameState.codex.has(key)
