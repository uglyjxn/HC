class_name Market
extends RefCounted

# Martas Auslage: zwei feste Waren, drei wechselnde aus einem Topf und eine teure Rarität.
# In der Zuflucht vor dem Boss steht ein kleiner Stand mit Politur und zwei Waren aus demselben Topf.
# Was eine Ware über den Raum hinaus bewirkt, zählt RunManager.bag.
const PICKS := 3
const STALL_PICKS := 2
# Bilder: tools/props/wares.py. "say" sagt Marta nach dem Kauf.
const WARES: Dictionary[String,Dictionary] = {
	"tonic": {"title":"Nachtelixier","price":25,"text":"Heilt sofort 35 LP.","say":"Nicht dran riechen. Runter damit."},
	"blessing": {"title":"Segen von %s","price":55,"text":"Wähle einen von drei Segen, alle von %s.","say":"Ist vom Laster gefallen. Vom himmlischen."},
	"fuse": {"title":"Zündschnur","price":60,"text":"+1 Ladung für dein Spezial, die ganze Nacht.","say":"Anzünden, weglaufen, umdrehen, lachen."},
	"hook": {"title":"Kettenglied","price":50,"text":"+1 Ladung für die Silberkette, die ganze Nacht.","say":"Echtes Silber. Frag nicht, wessen."},
	"heel": {"title":"Federabsatz","price":65,"text":"+1 Dash, die ganze Nacht.","say":"Rechts drücken heißt springen. Links weiß ich auch nicht."},
	"dice": {"title":"Würfelbecher","price":40,"text":"Dreimal kannst du alle Karten einer Auswahl neu ziehen.","say":"Gezinkt. Aber zu deinen Gunsten, glaube ich."},
	"letter": {"title":"Brief an einen Gott","price":50,"text":"Du wählst den Gott. Die nächsten drei Segenswahlen enthalten sicher eine Karte von ihm.","say":"Porto ist drin. Antwort kommt meistens als Wetter."},
	"polish": {"title":"Politur","price":70,"text":"Hebt einen Fund um eine Seltenheit. Jede weitere Dose kostet 30 Gold mehr.","say":"Na bitte. Glänzt wie neu gestohlen."},
	"crackers": {"title":"Knallfrösche","price":45,"text":"Drei Kämpfe lang explodiert jeder zehnte Gegner, den du tötest, mit 90 Schaden.","say":"Nicht in der Tasche schütteln. Zu spät? Gut, dann geh schnell."},
	"tooth": {"title":"Goldzahn","price":55,"text":"Je 100 Gold in der Tasche +5 % Schaden, ohne Obergrenze.","say":"Der Vorbesitzer beißt nicht mehr."},
	"power": {"title":"Silberschliff","price":45,"text":"+15 % Schaden, die ganze Nacht.","say":"Scharf genug für ein schlechtes Gewissen."},
	"augment": {"title":"Augment","price":75,"text":"Wähle eins von drei Augments für deine Waffe.","say":"Der Schmied schläft. Ich habe leise gefragt."},
	"candle": {"title":"Totenkerze","price":110,"text":"+1 Leben. Fällst du, stehst du mit halben LP wieder auf.","say":"Brennt einmal. Wie du."},
	"heart": {"title":"Lebkuchenherz","price":50,"text":"+25 maximale LP.","say":"Vom letzten Jahrmarkt. Hält ewig, schmeckt auch so."},
	"duo": {"title":"Doppelte Handschrift","price":160,"text":"Wähle ein Duo aus zwei Göttern, deren Segen du schon trägst.","say":"Zwei Götter, ein Blatt Papier. Das wird laut."},
	"seal": {"title":"Goldenes Siegel","price":180,"text":"Wähle einen von drei Segen, alle legendär und mit Geschenk ihres Gottes.","say":"Das vermisst jemand. Sehr weit oben."},
	"mirror": {"title":"Spiegelscherbe","price":170,"text":"Ein Augment deiner Wahl wirkt ab jetzt doppelt.","say":"Schau nicht zu lange rein. Der andere schaut zurück."},
}
const FIXED: Array[String] = ["tonic","blessing"]
const POOL: Array[String] = ["fuse","hook","heel","dice","letter","polish","crackers","tooth","power","augment","candle","heart"]
const RARE: Array[String] = ["duo","seal","mirror"]
const HELLO: Array[String] = [
	"Alles echt. Das meiste sogar von mir.",
	"Anfassen kostet nichts. Fast nichts.",
	"Wieder nicht gestorben? Dann hast du ja noch Gold.",
	"Für dich mache ich den Sonderpreis. Er ist höher.",
	"Kein Umtausch nach Mitternacht. Es ist immer nach Mitternacht.",
	"Wer nichts kauft, wird beim nächsten Mal gegrüßt wie ein Fremder.",
]
const REROLLS := 3
const LETTERS := 3
const BANG_FIGHTS := 3
const BANG_EVERY := 10
const BANG := 90.0
const POLISH_STEP := 30
# Stufe eines Augments, das doppelt wirkt (BuildManager.Entry.factor).
const DOUBLE := 5

# Eigener Würfel je Raum: Die Karte kennt die Rarität schon vorher, und kein Zufall der Nacht verschiebt sich.
static func dice(stop: MapGenerator.Stop, what: String) -> RandomNumberGenerator:
	var roll := RandomNumberGenerator.new()
	roll.seed = hash([RunManager.run_seed,stop.area,stop.depth,stop.lane,what])
	return roll

static func rarity(stop: MapGenerator.Stop) -> String:
	return RARE[dice(stop,"Rarität").randi_range(0,RARE.size()-1)]

# Der Gott, dessen Segen Marta hier verkauft.
static func patron(stop: MapGenerator.Stop) -> String:
	return UiStyle.Seal.NAMES[dice(stop,"Gott").randi_range(0,UiStyle.Seal.NAMES.size()-1)]

static func hello(stop: MapGenerator.Stop) -> String:
	return HELLO[dice(stop,"Gruß").randi_range(0,HELLO.size()-1)]

# Was in diesem Raum ausliegt. Wird beim Betreten einmal bestimmt und mit der Nacht gesichert.
static func lay_out(stop: MapGenerator.Stop, build: BuildManager) -> Array[String]:
	var goods: Array[String] = []
	if stop.kind not in ["shop","rest"]:
		return goods
	var stall := stop.kind == "rest"
	goods.assign(["polish"] if stall else FIXED)
	var open := POOL.filter(func(id: String) -> bool: return offered(id,build) and not (stall and id == "polish"))
	var roll := dice(stop,"Auslage")
	for i: int in mini(STALL_PICKS if stall else PICKS,open.size()):
		goods.append(open.pop_at(roll.randi_range(0,open.size()-1)))
	if not stall:
		goods.append(rarity(stop))
	return goods

# Einmaliges und Aufgebrauchtes kommt nicht in den Topf.
static func offered(id: String, build: BuildManager) -> bool:
	match id:
		"tooth": return RunManager.count("tooth") == 0
		"letter": return RunManager.count("letters") == 0
		"augment": return build.can_forge()
	return true

static func price(id: String) -> int:
	return RunManager.price(WARES[id].price+(POLISH_STEP*RunManager.count("polish") if id == "polish" else 0))

static func title(id: String, stop: MapGenerator.Stop) -> String:
	return WARES[id].title % patron(stop) if id == "blessing" else WARES[id].title

static func text(id: String, stop: MapGenerator.Stop) -> String:
	return WARES[id].text % patron(stop) if id == "blessing" else WARES[id].text

# Warum sich eine Ware gerade nicht lohnt oder nicht wirkt, sonst leer.
static func hurdle(id: String, build: BuildManager) -> String:
	match id:
		"tonic":
			return "Du hast volle LP" if build.hero.health.current >= build.hero.health.maximum else ""
		"polish":
			return "Kein Fund lässt sich noch heben" if shiny(build).is_empty() else ""
		"mirror":
			return "Du trägst noch kein passendes Augment" if doubles(build).is_empty() else ""
		"duo":
			return "Dir fehlen Segen für ein Duo" if build.duos().is_empty() else ""
		"augment":
			return "Der Amboss ist kalt" if not build.can_forge() else ""
	return ""

# Funde, die noch eine Seltenheit steigen können.
static func shiny(build: BuildManager) -> Array[BuildManager.Entry]:
	return build.active.filter(func(entry: BuildManager.Entry) -> bool: return entry.item.slot not in ["Duo","Trophäe"] and entry.tier < BuildManager.TIERS.size()-1)

static func doubles(build: BuildManager) -> Array[BuildManager.Entry]:
	return build.active.filter(func(entry: BuildManager.Entry) -> bool: return entry.item.slot == "Augment" and entry.level < DOUBLE)

# Knallfrösche: jeder zehnte Gegner, der fällt, reißt die anderen mit.
static func popped(build: BuildManager, foe: Revenant) -> void:
	if RunManager.count("crackers") <= 0:
		return
	RunManager.add("pops",1)
	if RunManager.count("pops") % BANG_EVERY == 0:
		build.combos.word("Knallfrosch!",foe.position)
		build.combos.boom(foe.position,180,BANG,420)
