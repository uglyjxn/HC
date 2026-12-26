class_name SeverinFeud
extends Node

# Der Kampf am Domtor als fortlaufende Fehde: Severin merkt sich, wie die letzten Nächte ausgingen.
# Gemerkt wird in GameState.met, damit der Spielstand sein Format behält.
# Zeilen vor dem Kampf sind [Sprecher, Text] wie in Encounters, Einwürfe sind einzelne Sätze.
# {tode}/{siege}: "dreimal", {toden}/{siegen}: "dritten", {nacht}: wie oft Elias insgesamt verlor.
# {rest}: Severins Restleben beim letzten Tod in Prozent.
const FIGHTS := "severin:kampf"
const DEATHS := "severin:tod"
const WINS := "severin:sieg"
const FAR := "severin:weit"
const REST := "severin:rest"
const ACT := "severin:akt"
const LAST := "severin:zuletzt"
const TABLE := "severin:tafel"
const GEAR := "severin:waffe"
enum Outcome { NONE, DEATH, WIN, FLIGHT }

const ACTS := [
	["Erster Akt","Der Gastgeber"],
	["Zweiter Akt","Der Hausherr"],
	["Letzter Akt","Die dreizehnte Stunde"],
	["Zugabe","Niemand verlässt den Saal"],
]

const INTRO := [
	["S", "Herr Dorn, nehme ich an. Pünktlich um drei. Die meisten schaffen es nur bis zum Friedhof und bleiben dann gleich dort."],
	["E", "Du stehst vor meiner Tür."],
	["S", "Es ist meine Tür, mein Dom und meine Stunde. Aber bitte, treten Sie ein. Sterben Sie, wo es Ihnen gefällt."],
]
const INTRO_KNOWN := [
	["S", "Herr Dorn! Bei Tisch waren Sie kleiner. Das macht wohl das Mondlicht."],
	["E", "Du hast gesagt, du hast um drei einen Termin."],
	["S", "Das hier ist der Termin. Ich habe Sie mit Tinte eingetragen."],
]
# Wer oft gestorben ist, bevor er das Tor zum ersten Mal sieht.
const INTRO_LATE := [
	["S", "Endlich! {nacht} sind Sie heute Nacht schon gestorben, und nie bei mir. Ich begann es persönlich zu nehmen."],
	["E", "Der Weg war voll."],
	["S", "Mit meinen Angestellten, ja. Ich werde sie tadeln. Nun sind Sie da, und ich habe extra den Umhang gebügelt."],
]

# Nach genau so vielen Niederlagen gegen ihn.
const AFTER_DEATHS := {
	1: [
		["S", "Sie schon wieder! Oder erstmals? Ich habe Sie vorhin noch zusammenkehren lassen."],
		["E", "Einmal ist keinmal."],
		["S", "Eine hübsche Rechnung. Ich führe trotzdem Buch. Seite eins, Herr Dorn."],
	],
	2: [
		["S", "Zweimal tot und immer noch dieselbe Kapuze. Ihre Treue rührt mich."],
		["E", "Die Kapuze kann nichts dafür."],
		["S", "Nein. Wir wissen beide, an wem es liegt."],
	],
	3: [
		["S", "Dreimal. In meiner Familie gilt man ab dem dritten Besuch als Hausfreund."],
		["E", "Bekomme ich einen Schlüssel?"],
		["S", "Sie bekommen einen Haken an der Garderobe. Für die Kapuze. Der Rest fällt ja meist zu Boden."],
	],
	5: [
		["S", "Zum fünften Mal! Ich habe eine kleine Rede vorbereitet. „Lieber Elias.“ Darf ich Elias sagen?"],
		["E", "Nein."],
		["S", "Dann entfällt die Rede. Schade, der Schluss war sehr bewegend. Sie starben darin."],
	],
	7: [
		["S", "Sieben Siege über denselben Mann. Meine Ahnen brauchten dafür sieben Männer."],
		["E", "Deine Ahnen hatten es leichter."],
		["S", "Meine Ahnen hatten keinen Spaß. Kommen Sie, Herr Dorn. Verderben Sie mir den Schnitt."],
	],
	10: [
		["S", "Zehn! Ich habe den Hofmaler bestellt. Er malt uns beide, Sie bitte liegend."],
		["E", "Heute liegt jemand anderes."],
		["S", "Das haben Sie beim sechsten Mal auch gesagt, und es klang damals schon sehr schön."],
	],
	13: [
		["S", "Dreizehnmal. Wissen Sie, was das in diesem Hause bedeutet?"],
		["E", "Pech?"],
		["S", "Jubiläum. Die Uhr da oben schlägt nur Ihretwegen dreizehn. Ich hätte Blumen besorgt, aber sie welken bei mir so rasch."],
	],
	20: [
		["S", "Zwanzigmal, Herr Dorn. Ich kenne Ihre Ausfallschritte inzwischen besser als meine eigenen Kinder."],
		["E", "Du hast Kinder?"],
		["S", "Sehen Sie? Schon vergessen."],
	],
}
# Danach reihum.
const AFTER_DEATH := [
	[
		["S", "{tode} habe ich Sie nun begraben. Der Totengräber grüßt mich schon mit Vornamen."],
		["E", "Dann kennt er den Weg, wenn du dran bist."],
	],
	[
		["S", "Man wird uns noch für ein altes Ehepaar halten. Jede Nacht derselbe Streit, und am Ende liegt einer am Boden."],
		["E", "Heute tauschen wir."],
		["S", "Das versprechen Sie mir jede Nacht."],
	],
	[
		["S", "Beim letzten Mal haben Sie nach links gezuckt, kurz bevor es vorbei war. Nur ein Hinweis unter Freunden."],
		["E", "Wir sind keine Freunde."],
		["S", "Nach {tode} Sterben, Herr Dorn? Näher kommt mir seit 1614 niemand."],
	],
	[
		["E", "Spar dir die Rede."],
		["S", "Beim {toden} Mal hatten Sie noch Geduld für mich. Die Jugend. Stirbt immerzu und hat doch nie Zeit."],
	],
]
# Er war beim letzten Mal fast besiegt.
const CLOSE_CALL := [
	[
		["S", "{rest} Prozent, Herr Dorn. So viel war gestern noch von mir übrig. Ich musste mich setzen."],
		["E", "Heute bringe ich es zu Ende."],
		["S", "Ich habe Ihnen nichts zu trinken angeboten, weil mir die Hand zitterte. Verraten Sie es keinem."],
	],
	[
		["S", "Das war knapp. Ich sage es ungern, aber ich habe kurz an mein Testament gedacht."],
		["E", "Und?"],
		["S", "Sie bekommen die Vorhänge."],
	],
]
# Elias kam nicht über den ersten Akt hinaus.
const QUICK := [
	[
		["S", "Das ging schnell gestern. Ich hatte gerade erst die Handschuhe ausgezogen."],
		["E", "Ich hatte einen schlechten Tag."],
		["S", "Es ist immer derselbe Tag, Herr Dorn. Darin liegt ja die Peinlichkeit."],
	],
	[
		["S", "Bleiben Sie diesmal bis zum zweiten Akt? Ich frage nur, weil ich dafür umdekoriert habe."],
		["E", "Ich bleibe bis zum Schluss."],
		["S", "Bezaubernd. Dann lohnen sich die Kerzen."],
	],
]
const NEW_GEAR := [
	["S", "Oh, ein neues Spielzeug. War das alte schuld?"],
	["E", "Es lag nicht gut in der Hand."],
	["S", "Mir lag es jedes Mal ausgezeichnet in den Rippen. Lassen Sie sehen, was Sie heute mitbringen."],
]
const AFTER_WINS := {
	1: [
		["S", "Sie haben mich umgebracht."],
		["E", "Du stehst wieder."],
		["S", "Das macht es nicht höflicher! Wissen Sie, wie es sich anfühlt, um zwei Uhr aufzuwachen, und der Umhang hat ein Loch?"],
		["E", "Ja. Das weiß ich ziemlich genau."],
	],
	2: [
		["S", "Zweimal kann kein Zufall sein. Ich habe geübt, Herr Dorn. Mit einem Kerzenständer. Er hat gelitten."],
		["E", "Wer hat gewonnen?"],
		["S", "Wir reden nicht darüber."],
	],
	3: [
		["S", "Drei Siege über mich. Früher hat man für einen davon ein Rittergut bekommen."],
		["E", "Ich nehme die Uhr."],
		["S", "Die Uhr ist unverkäuflich. Nehmen Sie den Dackel, er beißt ohnehin nur mich."],
	],
	5: [
		["S", "Fünfmal. Langsam verstehe ich, was Sie an dieser Sache mit dem Sterben finden. Man bekommt den Kopf so frei."],
		["E", "Gern geschehen."],
		["S", "Werden Sie nicht frech. Ich habe noch einen Ruf, irgendwo unter dem Umhang."],
	],
	10: [
		["S", "Zehn Niederlagen, Herr Dorn. Die Fledermäuse tuscheln schon."],
		["E", "Was sagen sie?"],
		["S", "Sehr hoch und sehr viel. Bringen wir es hinter uns, ich möchte sie heute einmal schweigen hören."],
	],
}
const AFTER_WIN := [
	[
		["S", "Der Sieger von gestern! Verzeihen Sie, wenn ich nicht klatsche. Sie haben mir beide Hände ruiniert."],
		["E", "Die sehen heil aus."],
		["S", "Es sind neue."],
	],
	[
		["S", "{siege} haben Sie mich besiegt, {tode} ich Sie. Ich führe Buch, wissen Sie. Es ist mein einziges Vergnügen."],
		["E", "Dann schreib mit."],
	],
	[
		["S", "Ich habe die ganze Nacht über Ihren letzten Hieb nachgedacht. Er war gut. Ich hasse ihn."],
		["E", "Es gibt noch mehr davon."],
		["S", "Das hatte ich befürchtet. Und ein wenig gehofft."],
	],
]
const AFTER_FLIGHT := [
	["S", "Sie sind gegangen, Herr Dorn. Mitten im Satz! Ich stand mit erhobenem Arm da wie ein Kleiderständer."],
	["E", "Mir war etwas dazwischengekommen."],
	["S", "Mir auch. Die Stille. Laufen Sie heute bitte nur im Kreis davon, nicht nach Hause."],
]
const TOASTED := [
	["S", "Und wie versprochen: keine Rüstung. Ein Rabenau hält sein Wort, auch wenn es zieht."],
]

# Einwürfe im Kampf. "neu" gilt, wenn Elias diesen Akt zum ersten Mal erreicht.
const BARKS := {
	"akt2_neu": ["Genug geplaudert. Darf ich bitten? Der Walzer hat drei Schritte, Herr Dorn. Zählen Sie mit."],
	"akt2": [
		"Der zweite Akt! Sie kennen die Schritte. Eins, zwei, drei.",
		"Hier wird es gewöhnlich eng für Sie, nicht wahr?",
		"Oh, Sie sind noch da. Dann räume ich die Möbel zur Seite.",
	],
	"akt3_neu": ["Hören Sie? Drei Uhr. Achten Sie auf meine Zeiger, der lange ist der schnelle. Und auf das, was von oben kommt."],
	"akt3": [
		"Schon wieder drei Uhr. Zeiger, Glocken, Sie wissen Bescheid.",
		"Letzter Akt! Bis hierher waren wir beide immer am besten.",
		"Sie zwingen mich zur Pünktlichkeit, Herr Dorn. Die Uhr, bitte!",
	],
	"akt4_neu": ["Sie haben die Glocken selbst geläutet, Herr Dorn. Dann hören Sie bitte auch bis zum Schluss zu."],
	"akt4": [
		"Zugabe! Setzen Sie sich ruhig. Ach nein, lieber nicht.",
		"Das Publikum ist tot, aber es klatscht noch.",
	],
	"schwach": ["Sie bluten auf meinen Marmor. Der ist aus Carrara."],
	"schwach_tod": [
		"Diesen Blick kenne ich. Den hatten Sie schon {tode}.",
		"Soll ich schon einmal nach dem Besen läuten?",
		"Kurz vor dem {naechsten} Mal, Herr Dorn. Machen Sie es spannend.",
	],
	"nochmal": [
		"Wie, Sie stehen wieder auf? Das ist mein Kunststück!",
		"Unerhört. Sterben Sie gefälligst ordentlich, eins nach dem anderen.",
	],
	"knapp": [
		"Nicht an die Weste, bitte. Die ist von meiner Mutter.",
		"Warten Sie. Warten Sie! Nein? Nun gut.",
	],
	"knapp_sieg": ["Oh nein. Nicht schon wieder. Ich bin gerade erst aufgestanden!"],
}
# Letzter Satz der Nacht, steht auch auf der Abrechnung.
const LOST_FIRST := "Bis gleich, Herr Dorn. Es ist ja gleich wieder zwei Uhr."
const LOST := [
	"Das war Nummer {zahl}. Ich lasse die Tür angelehnt.",
	"{tode}, Herr Dorn. Kehrt bitte jemand die Kapuze zusammen?",
	"Gute Nacht. Wir sehen uns gestern.",
	"Sie werden besser. Es hilft Ihnen nur nichts.",
]
const LOST_CLOSE := "Nur noch {rest} Prozent. Das erzählen wir bitte niemandem."
const FLED := "Herr Dorn? Hallo? Ich war noch nicht fertig!"
const WON_FIRST := "Ach. So fühlt sich das also an. Interessant."
const WON := [
	"Wohl gekämpft. Ich verlange selbstverständlich Revanche.",
	"Der gute Umhang. Schon wieder der gute Umhang.",
	"Gehen Sie nur. Ich liege hier ausgezeichnet.",
]

# Wenn er Elias nach einem Kampf wieder an seine Tafel lädt.
const TABLE_DEATH := [
	["S", "Herr Dorn! Schön, Sie in einem Stück zu sehen. Beim letzten Mal waren es mehrere."],
	["E", "Du hast gewonnen und lädst mich trotzdem ein?"],
	["S", "Gerade dann. Nach dem {toden} Mal gehört das zum guten Ton. Setzen Sie sich, der Stuhl kennt Sie."],
]
const TABLE_WIN := [
	["S", "Der Mann, der mich erschlagen hat. Setzen Sie sich, bitte nicht zu nah."],
	["E", "Nachtragend?"],
	["S", "Seit 1614. Aber der Wein ist offen, und allein trinken nur Leute, die gewonnen haben."],
]

const TIMES := ["keinmal","einmal","zweimal","dreimal","viermal","fünfmal","sechsmal","siebenmal","achtmal","neunmal","zehnmal","elfmal","zwölfmal","dreizehnmal"]
const ORDINALS := ["nullten","ersten","zweiten","dritten","vierten","fünften","sechsten","siebten","achten","neunten","zehnten","elften","zwölften","dreizehnten"]

var town: OldTown
var boss: Revenant
var talking := false
var said: Array[String] = []
var lives := 0

static func recall(key: String) -> int:
	return GameState.met.get(key,0)

static func times(count: int) -> String:
	return TIMES[count] if count < TIMES.size() else "%d-mal" % count

static func ordinal(count: int) -> String:
	return ORDINALS[count] if count < ORDINALS.size() else "%d." % count

static func fill(text: String) -> String:
	var values := {"tode": times(recall(DEATHS)), "toden": ordinal(recall(DEATHS)), "naechsten": ordinal(recall(DEATHS)+1),
		"zahl": str(recall(DEATHS)), "siege": times(recall(WINS)), "nacht": times(GameState.runs-GameState.wins), "rest": str(recall(REST))}
	for key: String in values:
		text = text.replace("{"+key+"}",values[key])
	# Zahlwörter am Satzanfang großschreiben.
	for stop: String in [". ","! ","? "]:
		var parts := text.split(stop)
		for i: int in parts.size():
			parts[i] = parts[i].left(1).to_upper()+parts[i].substr(1)
		text = stop.join(parts)
	return text

static func pick(pool: Array, count: int) -> Variant:
	return pool[posmod(count,pool.size())]

# Welcher Wortwechsel passt zu dem, was zwischen beiden war?
static func opening(toast: bool, weapon: int) -> Array:
	var deaths := recall(DEATHS)
	var wins := recall(WINS)
	var lines: Array
	match recall(LAST):
		Outcome.DEATH:
			if AFTER_DEATHS.has(deaths):
				lines = AFTER_DEATHS[deaths]
			elif recall(REST) <= 15:
				lines = pick(CLOSE_CALL,deaths)
			elif recall(ACT) == 1:
				lines = pick(QUICK,deaths)
			elif recall(GEAR) != weapon:
				lines = NEW_GEAR
			else:
				lines = pick(AFTER_DEATH,deaths)
		Outcome.WIN:
			lines = AFTER_WINS[wins] if AFTER_WINS.has(wins) else pick(AFTER_WIN,wins)
		Outcome.FLIGHT:
			lines = AFTER_FLIGHT
		_:
			if recall("severin") > 0:
				lines = INTRO_KNOWN
			elif GameState.runs-GameState.wins >= 4:
				lines = INTRO_LATE
			else:
				lines = INTRO
	if toast:
		lines = lines+TOASTED
	return lines.map(func(line: Array) -> Array: return [line[0],fill(line[1])])

# Nach jedem Kampf am Domtor genau einmal ein eigener Empfang an der Tafel.
static func table_talk() -> Array:
	if recall(TABLE) == recall(FIGHTS):
		return []
	GameState.met[TABLE] = recall(FIGHTS)
	var lines: Array = []
	match recall(LAST):
		Outcome.DEATH: lines = TABLE_DEATH
		Outcome.WIN: lines = TABLE_WIN
	return lines.map(func(line: Array) -> Array: return [line[0],fill(line[1])])

static func gear() -> int:
	return GameState.WEAPONS.keys().find(GameState.weapon)

func start(room: OldTown, foe: Revenant) -> void:
	town = room
	boss = foe
	lives = town.hero.health.lives
	boss.act_changed.connect(act)
	var lines := opening(RunManager.toast,gear())
	GameState.met[FIGHTS] = recall(FIGHTS)+1
	GameState.met[GEAR] = gear()
	talking = true
	town.parley_requested.emit(lines)

func ready_to_fight() -> void:
	talking = false

func say(key: String, number: int) -> void:
	if key in said:
		return
	said.append(key)
	town.bark.emit(fill(pick(BARKS[key],number)))

func act(number: int) -> void:
	say("akt%d%s" % [number,"_neu" if recall(FAR) < number else ""],recall(FIGHTS))
	GameState.met[FAR] = maxi(recall(FAR),number)

func _physics_process(_dt: float) -> void:
	if talking or not is_instance_valid(boss):
		return
	var hp := town.hero.health
	if hp.lives < lives:
		lives = hp.lives
		say("nochmal",recall(FIGHTS))
	if hp.current > 0 and hp.current <= hp.maximum*0.3:
		# Ein einzelner Tod trägt noch keinen Rückblick auf "die letzten".
		say("schwach_tod" if recall(DEATHS) > 1 else "schwach",recall(FIGHTS))
	if boss.health.current <= boss.health.maximum*0.1:
		say("knapp_sieg" if recall(LAST) == Outcome.WIN else "knapp",recall(FIGHTS))

func farewell(text: String) -> void:
	RunManager.parting = "Severin: „"+fill(text)+"“"

# Die Nacht endet, solange Severin noch steht: Elias ist gefallen oder hat aufgegeben.
func lost() -> void:
	if town.hero.health.current > 0 and not RunManager.expired:
		GameState.met[LAST] = Outcome.FLIGHT
		farewell(FLED)
		return
	GameState.met[LAST] = Outcome.DEATH
	GameState.met[DEATHS] = recall(DEATHS)+1
	GameState.met[ACT] = boss.pattern.phase
	GameState.met[REST] = clampi(ceili(100.0*boss.health.current/boss.health.maximum),1,100)
	if recall(DEATHS) == 1:
		farewell(LOST_FIRST)
	else:
		farewell(LOST_CLOSE if recall(REST) <= 15 else pick(LOST,recall(DEATHS)))

func won() -> void:
	GameState.met[LAST] = Outcome.WIN
	GameState.met[WINS] = recall(WINS)+1
	farewell(WON_FIRST if recall(WINS) == 1 else pick(WON,recall(WINS)))
	town.bark.emit(RunManager.parting.trim_prefix("Severin: „").trim_suffix("“"))
