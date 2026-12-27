class_name Encounters
extends RefCounted

# Alle Begegnungen: Texte, Wahlmöglichkeiten und ihre Wirkung.
# Die Reihenfolge ist die event_id im MapGenerator, neue Begegnungen also hinten anhängen.
# Zeilen sind [Sprecher, Text]. "E" ist Elias, alle anderen Kürzel stehen in speakers.
# first läuft beim ersten Treffen, danach der Reihe nach die Fassungen aus again:
# Die Zeitschleife wiederholt die Nacht, aber manche erinnern sich.
const HERO := "E"
const LIST: Array[Dictionary] = [
	{
		"id": "brunnen", "title": "Der Blutpfand", "portrait": "brunnen", "prop": "res://district/well.png", "tint": Color("ff6a70"),
		"speakers": {"B": "Stimme im Brunnen"},
		"first": [
			["B", "Pssst. Hier unten. Nein, tiefer. Noch tiefer. Genau, da, wo es dir unangenehm wird."],
			["E", "Brunnen reden nicht."],
			["B", "Und Tote laufen nicht. Schöner Abend für Prinzipien, was?"],
			["B", "Ein Schluck von dir, ein Geschenk von mir. Ich bin sehr durstig und sehr großzügig."],
		],
		"again": [
			[
				["B", "Du schon wieder! Ich habe deinen Eimer warm gehalten."],
				["E", "Das ist nicht mein Eimer."],
				["B", "Nach dem dritten Mal ist es dein Eimer. So sind die Regeln."],
			],
			[
				["E", "Lass mich raten. Du hast Durst."],
				["B", "Er merkt sich Dinge! Weißt du, wie selten das ist? Der Letzte hat sich nicht einmal den Rand gemerkt."],
			],
			[
				["B", "Ich habe über uns nachgedacht. Du blutest ohnehin die ganze Nacht, überall hin, völlig planlos."],
				["B", "Bei mir hätte das wenigstens System."],
			],
		],
		"after": {
			"blood": [["B", "Mmmh. Eisen, Ruß und ein Hauch schlechtes Gewissen. Ein guter Jahrgang."]],
			"leave": [["B", "Wie du willst. Ich laufe nicht weg. Das ist ja gerade mein Problem."]],
		},
	},
	{
		"id": "muenzerin", "title": "Die blinde Münzerin", "portrait": "muenzerin", "prop": "res://district/event.png", "tint": Color("ffc861"),
		"speakers": {"M": "Die blinde Münzerin"},
		"first": [
			["M", "Halt. Du trägst Silber links, Schulden rechts, und deine Kapuze ist nicht bezahlt."],
			["E", "Die Kapuze war ein Geschenk."],
			["M", "Das sagen sie alle, kurz bevor ich recht behalte. Komm, wir wechseln. Lebenszeit gegen Gold, der Kurs ist heute mild."],
		],
		"again": [
			[
				["M", "Diese Schritte kenne ich. Links ein wenig schwerer als gestern."],
				["E", "Es gab kein Gestern."],
				["M", "Mein Kassenbuch sieht das anders, Junge, und mein Kassenbuch irrt sich nie."],
			],
			[
				["M", "Ich habe die Münzen auf den Augen, damit sie keiner stiehlt. Und damit ich die Kunden nicht sehen muss."],
				["E", "Bin ich so schlimm?"],
				["M", "Du klingst jedenfalls so."],
			],
		],
		"after": {
			"bargain": [["M", "Gezählt, gewogen, für lebendig befunden. Den Rest behalte ich als Gebühr."]],
			"gift": [["M", "Das Wechselgeld? Nimm. Wer ehrlich fragt, bekommt es. Wer nicht fragt, bezahlt es."]],
		},
	},
	{
		"id": "kutsche", "title": "Die schwarze Kutsche", "portrait": "kutscher", "prop": "res://assets/hub/carriage.png", "tint": Color("ffb45e"),
		"speakers": {"K": "Der Kutscher"},
		"first": [
			["K", "Guten Abend, der Herr. Einmal Dom und zurück? Das Zurück ist leider seit Februar außer Betrieb."],
			["E", "Du hast kein Gesicht."],
			["K", "Und Sie haben Blut am Kragen. Sehen Sie, wir übersehen beide etwas, das nennt man Umgangsformen."],
			["K", "Steigen Sie ein. Die Polster sind frisch, die Pferde sind es nicht."],
			["E", "Welche Pferde?"],
			["K", "Eben."],
		],
		"again": [
			[
				["K", "Der Herr von gestern! Oder von morgen. Der Fahrplan ist da ein wenig ungenau."],
				["E", "Du erinnerst dich an mich?"],
				["K", "An jeden Fahrgast. Vor allem an die, die aussteigen, ohne zu zahlen."],
			],
			[
				["K", "Man lobt meine Pünktlichkeit. Es ist aber auch nicht schwer. Es ist ja immer zwei Uhr."],
				["E", "Und wohin fährst du, wenn niemand einsteigt?"],
				["K", "Im Kreis. Ganz wie Sie, wenn ich das bemerken darf."],
			],
		],
		"after": {
			"ride": [["K", "Sehr wohl. Bitte nicht aus dem Fenster lehnen. Es lehnt sonst jemand zurück."]],
			"trunk": [
				["K", "Ach, der Koffer. Zwei Herrschaften haben ihn hier vergessen. Sie werden Sie darauf ansprechen."],
				["E", "Wann?"],
				["K", "Beim nächsten Handgemenge, nehme ich an."],
			],
			"leave": [["K", "Er grüßt! Das macht heute sonst niemand mehr. Gute Nacht, der Herr, und viel Erfolg beim Sterben."]],
		},
	},
	{
		"id": "engel", "title": "Der weinende Engel", "portrait": "engel", "prop": "res://assets/hub/fountain.png", "tint": Color("7fe9e4"),
		"speakers": {"W": "Der weinende Engel"},
		"first": [
			["W", "Beachte mich nicht. Ich weine nur. Ich mache das seit 1614 und bin inzwischen recht gut."],
			["E", "Das Wasser ist warm. Im Februar."],
			["W", "Frisch geweint. Es schließt jede Wunde, aber es macht schwermütig. Man haut danach nicht mehr so gern zu."],
			["W", "Eine Münze heitert mich übrigens auf. Kurz. Dann denke ich an die Münze und wie allein sie da unten liegt."],
		],
		"again": [
			[
				["W", "Du lebst! Oh. Oh nein, jetzt weine ich vor Freude. Das ist so viel anstrengender."],
				["E", "Soll ich später wiederkommen?"],
				["W", "Es gibt kein Später. Das ist ja das Traurige."],
			],
			[
				["W", "Vorhin saß eine Taube auf mir. Sie ist weitergeflogen."],
				["E", "Tauben tun das."],
				["W", "Ja. Alle tun das."],
			],
		],
		"after": {
			"drink": [["E", "Schmeckt nach Salz. Und nach Montag."], ["W", "Danke. Das hat noch nie jemand so schön gesagt."]],
			"coin": [["W", "Für mich? Ach, du. Warte, ich weine dir etwas Schönes hinein."]],
			"leave": [["W", "Er hat nichts angefasst. So rücksichtsvoll. Ich brauche einen Moment."]],
		},
	},
	{
		"id": "briefe", "title": "Briefe an niemanden", "portrait": "briefe", "prop": "res://district/books.png", "tint": Color("ffcf8a"),
		"speakers": {"N": "Drei Briefe"},
		"first": [
			["N", "Drei Umschläge liegen auf dem Pult. Der Lack ist noch weich."],
			["E", "Das ist meine Handschrift."],
			["N", "Auf jedem steht: „An mich, falls ich wieder so dumm bin.“"],
			["E", "Und mein Ton ist es auch."],
			["N", "Die Kerze reicht für genau einen Brief."],
		],
		"again": [
			[
				["N", "Wieder drei Briefe. Auf dem obersten klebt ein Zettel: „Diesmal mit Interpunktion.“"],
				["E", "Ich bin nachts offenbar sehr streng mit mir."],
			],
			[
				["N", "Der Tisch, die Kerze, die Umschläge. Neben dem Tintenfass liegt ein halb gegessener Apfel."],
				["E", "Winterapfel. Ich mag keine Winteräpfel."],
				["N", "Auf der Rückseite des Umschlags steht: „Doch.“"],
			],
		],
		"after": {
			"trust": [["N", "„Vertrau ihr. Du hast es schon einmal getan, und es war das einzig Kluge an dieser Nacht.“"]],
			"path": [["N", "„Merk dir den Weg. Sie warten hinter dem zweiten Bogen. Geh außen herum, und tu überrascht.“"]],
			"forget": [["N", "„Vergiss mich.“ Mehr steht da nicht."], ["E", "Das merke ich mir."]],
		},
	},
	{
		"id": "gericht", "title": "Das Gericht der Gebeine", "portrait": "schaedel", "prop": "res://district/ossuary.png", "tint": Color("7df0bd"),
		"speakers": {"V": "Der Vorsitzende", "L": "Der linke Beisitzer", "R": "Der rechte Beisitzer"},
		"first": [
			["V", "Ruhe im Saal! Verhandelt wird die Sache Elias Dorn gegen den guten Geschmack."],
			["E", "Ich bin nur auf der Durchreise."],
			["L", "Schuldig."],
			["R", "Einspruch! Er hat doch noch gar nichts getan."],
			["L", "Eben. Schuldig der Trägheit."],
			["V", "Das Gericht ist gnädig. Der Angeklagte darf sich von etwas trennen und wird dafür entschädigt."],
		],
		"again": [
			[
				["V", "Die Sache Dorn, zum wievielten Mal?"],
				["R", "Ich habe keine Finger zum Zählen, Herr Vorsitzender."],
				["L", "Schuldig."],
				["E", "Euch auch einen guten Abend."],
			],
			[
				["R", "Er hat sich gebessert! Seht, wie gerade er steht."],
				["L", "Das ist Angst."],
				["V", "Das Gericht nimmt beides zu Protokoll."],
			],
		],
		"after": {
			"blessing": [["V", "Das Gericht sichtet die Beweisstücke. Welches davon gibt der Angeklagte her?"]],
			"augment": [["V", "Ersatzteile! Das Gericht liebt Ersatzteile. Welches bleibt hier?"]],
			"give_blessing": [["R", "Eingezogen!"], ["V", "Und ersetzt. Ein anderer Gott hat sich bereits beschwert, dass er nie gefragt wird."]],
			"give_augment": [["L", "Hübsch. Kommt in mein Fach."], ["V", "Der Angeklagte wird um eine Last leichter und schlägt fortan härter zu. So lautet das Urteil."]],
			"leave": [["V", "Berufung! Das Gericht zieht sich zur Beratung zurück."], ["R", "Wir können uns nicht zurückziehen, Herr Vorsitzender."], ["V", "Dann beraten wir eben hier. Wie seit 1614."]],
		},
	},
	{
		"id": "severin", "title": "Severins Einladung", "portrait": "severin", "prop": "res://district/feast.png", "tint": Color("ff6d86"), "from": 4,
		"speakers": {"S": "Graf Severin von Rabenau"},
		"first": [
			["S", "Herr Dorn. Setzen Sie sich, der Braten wird kalt. Er war es allerdings schon, als ich ihn bestellte."],
			["E", "Du bist der Graf."],
			["S", "Und Sie sind der Mann, der mir seit Wochen die Fenster einwirft. Nach Ihrer Rechnung heute zum ersten Mal, ich weiß."],
			["S", "Ein Glas unter Feinden? Es bindet uns beide. Oder wir überspringen den Anstand, dann aber bitte rasch. Ich habe um drei einen Termin."],
		],
		"again": [
			[
				["S", "Derselbe Tisch, derselbe Wein, derselbe Gast. Man könnte es Tradition nennen."],
				["E", "Oder einen Fluch."],
				["S", "Das ist bei alten Familien dasselbe."],
			],
			[
				["S", "Sie sehen müde aus. Schlafen Sie genug zwischen den Toden?"],
				["E", "Du könntest die Uhr einfach weiterlaufen lassen."],
				["S", "Und die beste Gesellschaft verlieren, die ich seit hundert Jahren hatte? Setzen Sie sich."],
			],
		],
		"after": {
			"toast": [["S", "Auf die Gesundheit. Ihre lässt nach, wie ich sehe."], ["S", "Mein Wort darauf: Am Domtor empfange ich Sie ohne Rüstung. Unter Tischgenossen gehört sich das."]],
			"decline": [["S", "Schade. Hier, für Ihre Umstände. Ich lasse mir nicht nachsagen, ein Gast ginge bei mir leer aus."]],
			"attack": [["E", "Ich esse nicht mit Leuten, die ich noch umbringen muss."], ["S", "Endlich! Eine halbe Minute, Herr Dorn. Beeindrucken Sie mich."]],
		},
	},
	{
		"id": "heinzelmann", "title": "Heinzelmanns Werkstatt", "portrait": "heinzelmann", "prop": "res://district/workbench.png", "tint": Color("ffb25a"),
		"speakers": {"H": "Der Heinzelmann"},
		"first": [
			["H", "Das nennst du einen Segen? Wer hat den zusammengeschraubt, ein Gott?"],
			["E", "Ja."],
			["H", "Merkt man. Gib her. Zwei Räume, dann ist er fertig. Und nicht zusehen, sonst kündige ich."],
		],
		"again": [
			[
				["H", "Du schon wieder. Hast du zugesehen?"],
				["E", "Ich habe gekämpft."],
				["H", "Sagen sie alle. Dann rascheln die Erbsen auf der Treppe, und ich muss mir einen neuen Kunden suchen."],
			],
			[
				["E", "Arbeitest du auch bei Tag?"],
				["H", "Bei welchem Tag?"],
				["E", "Da ist etwas dran."],
				["H", "Eben. Seit Februar mache ich Überstunden, und keiner führt ein Buch darüber. Also ich schon. Auf dich."],
			],
		],
		"after": {
			"lend": [["H", "Welchen? Und sag nicht „den schönen“. Sie sind alle nicht schön."]],
			"pair": [["H", "Zwei auf einmal, mit Vorkasse. Endlich ein Mann mit Verstand. Den ersten bitte."]],
			"second": [["H", "Und der zweite? Nicht so festhalten, der wird davon nicht besser."]],
			"handed": [["H", "Zwei Räume. Und wenn hinterher eine Schraube übrig ist, dann war sie von Anfang an zu viel."]],
			"leave": [["H", "Geh nur. Wenn das Ding dir im Kampf auseinanderfällt, war ich es nicht. Diesmal."]],
		},
	},
	{
		"id": "hund", "title": "Ein Knochen für den Hund", "portrait": "hund", "prop": "res://district/grave_dog.png", "tint": Color("ff9a4d"), "areas": [0], "before": "mini",
		"speakers": {"N": "Der Kirchengrimm"},
		"first": [
			["N", "Auf einem frischen Grab liegt ein schwarzer Hund, so groß wie ein Kalb. Er schläft. Oder er tut so."],
			["E", "Braver Hund."],
			["N", "Ein Ohr geht hoch. Der Grabstein darunter trägt noch keinen Namen."],
			["E", "Und wir sehen uns nachher am Friedhof, nehme ich an."],
			["N", "Der Schwanz klopft genau einmal auf die Erde."],
		],
		"again": [
			[
				["N", "Der Hund liegt wieder da. Neben ihm liegt ein halber Stiefel. Es ist deiner."],
				["E", "Von welcher Nacht ist der denn?"],
				["N", "Der Hund gähnt. Es passen noch einige Stiefel hinein."],
			],
			[
				["E", "Sitz."],
				["N", "Der Hund liegt."],
				["E", "Fast."],
			],
		],
		"after": {
			"bone": [["N", "Der Knochen verschwindet samt Papier. Der Hund rollt sich auf die Seite und wird schwer wie ein Sarg."], ["E", "Verdau schön langsam."]],
			"tail": [["N", "Es wird sehr still. Dann ist das Grab leer, und irgendwo vor dir heult etwas deinen Namen."], ["E", "Das war es wert. Glaube ich."]],
			"leave": [["N", "Du gehst auf Zehenspitzen vorbei. Hinter dir seufzt etwas, das sich mehr erhofft hatte."]],
		},
	},
	{
		"id": "irrlichter", "title": "Irrlichterzug", "portrait": "irrlicht", "prop": "res://district/wisp_train.png", "tint": Color("b9a0ff"), "areas": [0], "cast": ["will_o_wisp"],
		"speakers": {"I": "Das erste Irrlicht", "Z": "Das sechste Irrlicht"},
		"first": [
			["I", "Bitte zusammenbleiben! Wir sind eine geschlossene Gesellschaft auf dem Weg zum Tor."],
			["E", "Ihr leuchtet wie eine ganze Straße."],
			["I", "Danke. Wir haben in jedem von uns einen Beutel Gold, das macht den Glanz. Das hätte ich nicht sagen sollen."],
			["Z", "Hat er das gerade gesagt?"],
			["I", "Zwanzig Sekunden bis zum Tor. Lauft."],
		],
		"again": [
			[
				["Z", "Der mit der Kapuze ist wieder da!"],
				["I", "Ruhig. Er hat das letzte Mal sicher alles vergessen."],
				["E", "Hat er nicht."],
				["I", "Lauft."],
			],
			[
				["I", "Wir haben die Route geändert. Und die Beutel besser versteckt."],
				["Z", "Meiner klimpert."],
				["I", "Du gehst hinten."],
			],
		],
		"after": {
			"chase": [["I", "Nicht alle in dieselbe Richtung! Gut, dann eben alle in dieselbe Richtung!"]],
			"leave": [["I", "Er lässt uns ziehen! Ein Ehrenmann."], ["Z", "Oder er kann nicht rennen."]],
		},
	},
	{
		"id": "vorhang", "title": "Vorhang auf", "portrait": "puppentheater", "prop": "res://district/puppets.png", "tint": Color("ff7a86"), "areas": [0],
		"speakers": {"P": "Der Puppenspieler"},
		"first": [
			["P", "Hereinspaziert! Heute: „Der Tod des Elias Dorn“. Ein Trauerspiel in einem Akt, nach einer wahren Begebenheit."],
			["E", "Ich lebe noch."],
			["P", "Das macht nichts, das Stück geht ja noch weiter. In der Rolle des Mörders, vom Publikum gefürchtet: {feind}!"],
			["P", "Die Titelrolle ist leider ausgefallen. Der Holzwurm. Sie hätten nicht zufällig Zeit?"],
		],
		"again": [
			[
				["P", "Der Herr von gestern! Wir haben umbesetzt. Heute sterben Sie durch: {feind}."],
				["E", "Ich erinnere mich an die Vorstellung."],
				["P", "Dann kennen Sie Ihren Text. Er ist kurz. Meistens ist es ein „Oh“."],
			],
			[
				["E", "Bringt ihr auch einmal etwas Heiteres?"],
				["P", "Das ist heiter! Der ganze Friedhof hat gelacht. Auf dem Zettel steht heute: {feind}."],
			],
		],
		"after": {
			"join": [["P", "Licht! Musik! Und bitte erst sterben, wenn das Publikum sitzt!"], ["E", "Ich ändere den Schluss."]],
			"boo": [["E", "Buh."], ["P", "Ein Kritiker! Hier, zwanzig Gold, und Sie schreiben, es sei ergreifend gewesen."]],
		},
	},
	{
		"id": "marta", "title": "Marta braucht Hilfe", "portrait": "marta", "prop": "res://district/shop.png", "tint": Color("8fd0a0"), "areas": [0], "before": "shop", "cast": ["revenant"], "stays": true,
		"speakers": {"M": "Marta, Nachtapothekerin"},
		"first": [
			["M", "Elias! Gut. Stell dich da hin. Nein, weiter links, sonst stehst du im Kamillentee."],
			["E", "Was ist los?"],
			["M", "Kundschaft. Dreißig Tote, und jeder behauptet, mein Hustensaft hätte nicht gewirkt."],
			["E", "Hat er?"],
			["M", "Den Husten sind sie los. Halt mir vierzig Sekunden den Rücken frei, dann packe ich zusammen."],
		],
		"again": [
			[
				["M", "Da bist du ja. Sie stehen schon wieder Schlange, und keiner hat ein Rezept."],
				["E", "Vielleicht solltest du den Stand verlegen."],
				["M", "Vielleicht solltest du den Säbel ziehen."],
			],
			[
				["M", "Ich habe ein Schild aufgestellt: „Keine Rückgabe nach dem Ableben.“"],
				["E", "Lesen sie es?"],
				["M", "Einer hat es gegessen."],
			],
		],
		"after": {
			"hold": [["M", "Vierzig Sekunden! Und wenn einer an die Flaschen geht, dann hau ihm bitte von der anderen Seite auf den Kopf."]],
			"leave": [["M", "Geh nur, ich komme zurecht. Ich habe Äther und schlechte Laune."]],
		},
	},
	{
		"id": "kegler", "title": "Alle neune", "portrait": "kegler", "prop": "res://assets/crypt/skittles.png", "tint": Color("8ff0c0"), "areas": [1], "cast": ["revenant"],
		"speakers": {"K": "Der Kegelbruder", "S": "Die Kugel"},
		"first": [
			["K", "Neun Kegel, drei Würfe, und die Kugel ist mein Schwager."],
			["S", "Angenehm. Bitte nicht auf die Nase."],
			["E", "Du hast keine Nase."],
			["S", "Eben. Rat mal, warum."],
			["K", "Einfach draufhauen. Er rollt dorthin, wohin du schaust, und beschwert sich erst hinterher."],
		],
		"again": [
			[
				["K", "Der Mann mit dem harten Schlag! Der Schwager hat noch eine Beule von dir."],
				["S", "Zwei. Ich zähle mit, ich habe ja sonst nichts zu tun."],
			],
			[
				["K", "Wir spielen seit dreihundert Jahren, und noch nie hat einer alle neune mit einem Wurf geschafft."],
				["E", "Woran liegt es?"],
				["S", "An mir. Ich bin nicht rund."],
			],
		],
		"after": {
			"play": [["S", "Augen zu und durch. Augen hätte ich auch gern."], ["K", "Bahn frei!"]],
			"leave": [["K", "Dann eben nicht. Schwager, du bist wieder Kerzenhalter."], ["S", "Ach, das ist auch ein ehrlicher Beruf."]],
		},
	},
	{
		"id": "spiegel", "title": "Der andere Elias", "portrait": "spiegel", "prop": "res://assets/crypt/mirror.png", "tint": Color("8fb8ff"), "areas": [1], "models": ["doppel"],
		"speakers": {"A": "Der andere Elias"},
		"first": [
			["A", "Du bist spät dran. Ich stand hier schon gestern."],
			["E", "Das ist ein Spiegel."],
			["A", "Von deiner Seite aus. Von meiner aus ist es ein Fenster, und dahinter steht einer mit schiefer Kapuze."],
			["E", "Die Kapuze sitzt gerade."],
			["A", "Das dachte ich auch, bis ich gestorben bin. Ich habe noch meine Segen von letzter Nacht. Willst du sie dir holen, oder fragst du nett?"],
		],
		"again": [
			[
				["A", "Weißt du, was am Sterben das Schlimmste ist?"],
				["E", "Dass du mir danach davon erzählst."],
				["A", "Wir werden uns immer ähnlicher."],
			],
			[
				["E", "Wer von uns beiden ist eigentlich der echte?"],
				["A", "Der, der heute die Wäsche macht."],
				["E", "Dann bist du es."],
				["A", "Siehst du, und schon haben wir einen Grund zum Kämpfen."],
			],
		],
		"after": {
			"duel": [["A", "Gut. Ich kenne jeden deiner Tricks. Leider kennst du meine auch."]],
			"hand": [["A", "Oh. Das habe ich mich nie getraut."], ["A", "Geh vor. Im nächsten Kampf steige ich aus und helfe dir. Und schau nicht auf meine Kapuze."]],
			"leave": [["A", "Er dreht den Spiegel um. Sehr reif. Jetzt sehe ich eine Wand. Die Wand hat mehr Charakter."]],
		},
	},
	{
		"id": "faehrmann", "title": "Der Fährmann", "portrait": "faehrmann", "prop": "res://assets/siele/ferry.png", "tint": Color("7fe0d0"), "areas": [2],
		"speakers": {"F": "Der Fährmann"},
		"first": [
			["F", "Früher habe ich Seelen übergesetzt. Heute setze ich Hoffnungen herab."],
			["E", "Wohin fährst du?"],
			["F", "Zu jeder Tür. Ich kenne sie alle. Und das, was dahinter liegt, liegt dort, weil ich es hingelegt habe."],
			["F", "Vierzig Gold, und du sagst mir, was du findest."],
		],
		"again": [
			[
				["F", "Wieder du. Der Fluss fließt im Kreis, seit die Uhr steht. Schlecht für die Fische, gut für Stammkunden."],
				["E", "Bekomme ich Rabatt?"],
				["F", "Nein."],
			],
			[
				["E", "Hast du die Münzen noch, die man den Toten mitgibt?"],
				["F", "Zwei Kisten voll. Keiner nimmt sie an. Sie sind alle ein wenig feucht."],
			],
		],
		"after": {
			"boon": [["F", "Ein Segen also. Ich lege ihn obenauf, dann wird er nicht nass."]],
			"forge": [["F", "Werkzeug für die Klinge. Das schwere Ende trägst du selbst."]],
			"step": [["F", "Du willst behalten, was du hast, nur mehr davon. Das sagen sie alle. Bei dir geht es."]],
			"leave": [["F", "Dann nimm die Tür, wie sie kommt. Die meisten nehmen sie so. Die meisten habe ich auch übergesetzt."]],
		},
	},
	{
		"id": "tasse", "title": "Die flüsternde Tasse", "portrait": "tasse", "prop": "res://assets/siele/whisper_cup.png", "tint": Color("9fe8ff"), "areas": [2],
		"speakers": {"T": "Die Tasse", "N": "Eine umgedrehte Tasse"},
		"first": [
			["N", "Mitten im Gang steht eine umgedrehte Teetasse. Sie beschlägt von innen."],
			["T", "Hallo? Ist da jemand mit Händen?"],
			["E", "Kommt darauf an."],
			["T", "Der Wassermann sammelt uns. Ich bin Nummer vierhundertzwölf. Ich war einmal Buchhalter, die Nummer stört mich also weniger als der Geruch."],
		],
		"again": [
			[
				["T", "Schritte! Kapuze, Stiefel, ein wenig Blut. Du bist es!"],
				["E", "Du bist wieder unter der Tasse."],
				["T", "Er spült jede Nacht ab. Man gewöhnt sich an fast alles, nur nicht an die Bürste."],
			],
			[
				["T", "Ich habe nachgerechnet. Wir sind uns schon öfter begegnet, als es Nächte gab."],
				["E", "Das geht nicht auf."],
				["T", "Danke! Das sage ich seit Februar, und niemand hört einer Tasse zu."],
			],
		],
		"after": {
			"free": [["N", "Du hebst die Tasse an. Etwas Kühles streift deine Wange und duftet nach Tinte."], ["T", "Beim Wassermann achte auf mein Licht. Ich setze mich auf die richtige Tasse. Aus Prinzip."]],
			"keep": [["T", "In die Manteltasche? Na schön. Ich zähle mit. Jeder, den du umlegst, macht dich ein wenig stärker."], ["E", "Wie viel ist ein wenig?"], ["T", "Ein Prozent. Ich bin Buchhalter, ich runde nicht."]],
			"leave": [["T", "Er geht. Nun gut. Ich wollte ohnehin gerade nachdenken."]],
		},
	},
]
# Zeilen am unteren Bildrand während und nach dem Duell mit Severin.
const DUEL_WON := "Severin: „Touché. Behalten Sie das Andenken, ich habe noch mehr davon.“"
const DUEL_LOST := "Severin: „Die Zeit ist um. Nett war es trotzdem. Bis drei Uhr, Herr Dorn.“"

const DRINK_ROOMS := 3
const DRINK_FACTOR := 0.8
const COIN_PRICE := 30
const TOAST_HP := 25
# Heinzelmann: So viele Räume lang fehlt der Segen, und was der zweite kostet.
const WORK_ROOMS := 2
const PAIR_PRICE := 40
const BONE_PRICE := 20
const FERRY_PRICE := 40
const BOO := 20
# Aufgaben, bei denen Elias im Raum der Begegnung zur Waffe greift.
const TRIALS: Array[String] = ["chase","join","hold","play","duel"]

static func at(event_id: int) -> Dictionary:
	return LIST[clampi(event_id,0,LIST.size()-1)]

static func by_id(id: String) -> Dictionary:
	for entry: Dictionary in LIST:
		if entry.id == id:
			return entry
	return {}

static func portrait(file: String) -> Texture2D:
	return load("res://assets/portraits/%s.png" % file)

# Zählt das Treffen und liefert die passende Fassung des Gesprächs.
static func greet(entry: Dictionary) -> Array:
	var met: int = GameState.met.get(entry.id,0)
	GameState.met[entry.id] = met+1
	# Nach einem Kampf am Domtor kommt Severin zuerst darauf zu sprechen.
	if entry.id == "severin":
		var news := SeverinFeud.table_talk()
		if not news.is_empty():
			return news
	var lines: Array = entry.first if met == 0 else entry.again[(met-1) % entry.again.size()]
	if entry.id == "vorhang":
		var name: String = TheatreTrial.villain()
		return lines.map(func(line: Array) -> Array: return [line[0],line[1].replace("{feind}",name)])
	return lines

# Passt eine Begegnung in diesen Raum? "areas" nennt ihre Gebiete, "before" einen Raum, der noch erreichbar sein muss.
static func fits(entry: Dictionary, stop: MapGenerator.Stop) -> bool:
	if stop.depth < entry.get("from",0) or entry.id in MapGenerator.AREAS[stop.area].without or stop.area not in entry.get("areas",[stop.area]):
		return false
	return not entry.has("before") or MapGenerator.leads_to(stop,entry.before)

# Gegnermodelle, die in dieser Begegnung auftreten.
static func models(entry: Dictionary, town: OldTown) -> Array[String]:
	var found: Array[String] = []
	found.assign(entry.get("models",[]))
	for id: String in entry.get("cast",[]):
		found.append(EnemySprite.model_for(town.catalog[id]))
	if entry.id == "vorhang":
		found.append_array(TheatreTrial.models(town))
	return found

static func choice(id: String, title: String, note: String, enabled := true, reason := "") -> Dictionary:
	return {"id": id, "title": title, "note": note if enabled else reason, "enabled": enabled}

static func choices(entry: Dictionary, town: OldTown) -> Array[Dictionary]:
	var hp := town.hero.health
	match entry.id:
		"brunnen":
			return [
				choice("blood","Bluten","−20 LP, dafür wählst du einen Segen",hp.current > 20,"Dafür fehlt dir das Blut"),
				choice("leave","Den Brunnen umgehen","Nichts geschieht")]
		"muenzerin":
			return [
				choice("bargain","Lebenszeit eintauschen","−10 maximale LP, +100 Gold",hp.maximum > 10,"So viel Zeit hast du nicht"),
				choice("gift","Nach dem Wechselgeld fragen","+15 Gold")]
		"kutsche":
			return [
				choice("ride","Einsteigen","Die Kutsche fährt am nächsten Raum vorbei, samt Belohnung. +%d LP" % ride_heal(town)),
				choice("trunk","Den Koffer öffnen","+80 Gold, aber zwei Alben eröffnen den nächsten Kampf"),
				choice("leave","Freundlich grüßen","Zu Fuß weiter")]
		"engel":
			return [
				choice("drink","Trinken","Volle Heilung, aber −20 %% Schaden in den nächsten %d Räumen" % DRINK_ROOMS),
				choice("coin","%d Gold hineinwerfen" % COIN_PRICE,"Ein zufälliger Segen steigt um eine Seltenheit",
					RunManager.gold >= COIN_PRICE and not upgradable(town.build).is_empty(),
					"Dir fehlt das Gold" if RunManager.gold < COIN_PRICE else "Kein Segen, der noch steigen kann"),
				choice("leave","Nichts anfassen","Zu Fuß weiter")]
		"briefe":
			return [
				choice("trust","„Vertrau ihr.“","Wähle einen Segen aus deiner letzten Nacht",not remembered(town.build).is_empty(),"Es gibt keine letzte Nacht, die dir hier hilft"),
				choice("path","„Merk dir den Weg.“","Im nächsten Kampfraum entfällt die erste Welle"),
				choice("forget","„Vergiss mich.“","+25 Erinnerungen")]
		"gericht":
			return [
				choice("blessing","Einen Segen abgeben","Du wählst dafür einen von einem anderen Gott, eine Seltenheit höher",not evidence(town.build,false).is_empty(),"Du trägst keinen Segen"),
				choice("augment","Ein Augment abgeben","+25 % Schaden",not evidence(town.build,true).is_empty(),"Du trägst kein Augment"),
				choice("leave","Berufung einlegen","Das Gericht berät. Es wird dauern")]
		"severin":
			return [
				choice("toast","Mit ihm trinken","−%d maximale LP, am Domtor trägt er keine Rüstung" % TOAST_HP,hp.maximum > TOAST_HP,"Das würdest du nicht überleben"),
				choice("decline","Ablehnen","+40 Gold für die Umstände"),
				choice("attack","Angreifen","Nimm ihm in %d s %d LP ab, dann lässt er ein Augment fallen" % [roundi(OldTown.DUEL_TIME),OldTown.DUEL_LIFE])]
		"heinzelmann":
			var ready := upgradable(town.build).size()
			return [
				choice("lend","Einen Segen leihen","Er fehlt dir %d Räume lang und kommt eine Seltenheit höher zurück" % WORK_ROOMS,ready > 0,"Kein Segen, der noch steigen kann"),
				choice("pair","Zwei Segen leihen, %d Gold" % PAIR_PRICE,"Beide kommen nach %d Räumen eine Seltenheit höher zurück" % WORK_ROOMS,
					ready > 1 and RunManager.gold >= PAIR_PRICE,"Dir fehlt das Gold" if ready > 1 else "Dafür brauchst du zwei Segen, die noch steigen können"),
				choice("leave","Alles behalten","Zu Fuß weiter")]
		"hund":
			return [
				choice("bone","Einen Knochen kaufen, %d Gold" % BONE_PRICE,"Der Kirchengrimm startet satt, mit halbem Leben",RunManager.gold >= BONE_PRICE,"Dir fehlt das Gold"),
				choice("tail","Am Schwanz ziehen","Der Kirchengrimm startet wütend und gibt doppelten Lohn"),
				choice("leave","Schlafen lassen","Zu Fuß weiter")]
		"irrlichter":
			return [
				choice("chase","Hinterher!","%d Gold je Licht in %d s, bei allen sechs dazu ein Segen" % [WispTrial.GOLD,roundi(WispTrial.TIME)]),
				choice("leave","Ziehen lassen","Sie leuchten dir den Weg, mehr nicht")]
		"vorhang":
			return [
				choice("join","Die Hauptrolle übernehmen",TheatreTrial.offer(town)),
				choice("boo","Buhen","+%d Gold Schweigegeld" % BOO)]
		"marta":
			return [
				choice("hold","Den Stand verteidigen","%d s gegen Wiedergänger. Steht er dann noch, kostet heute Nacht alles die Hälfte" % roundi(StandTrial.TIME)),
				choice("leave","Ihr Glück wünschen","Zu Fuß weiter")]
		"kegler":
			return [
				choice("play","Die Kugel schlagen","Drei Würfe mit deiner Waffe. %d Gold je Kegel, bei allen neun ein Augment" % SkittleTrial.GOLD),
				choice("leave","Nicht mit dem Schwager","Zu Fuß weiter")]
		"spiegel":
			return [
				choice("duel","Ihn herausfordern","Besiege ihn und nimm " + ("einen seiner Segen aus der letzten Nacht" if not remembered(town.build).is_empty() else "einen Segen")),
				choice("hand","Ihm die Hand reichen","Er kämpft im nächsten Kampfraum an deiner Seite"),
				choice("leave","Den Spiegel umdrehen","Zu Fuß weiter")]
		"faehrmann":
			var rich := RunManager.gold >= FERRY_PRICE
			var poor := "Dir fehlen %d Gold" % maxi(0,FERRY_PRICE-RunManager.gold)
			return [
				choice("boon","Segen, %d Gold" % FERRY_PRICE,"Hinter einer der nächsten Türen liegt ein Segen",rich,poor),
				choice("forge","Augment, %d Gold" % FERRY_PRICE,"Hinter einer der nächsten Türen liegt ein Augment",rich and town.build.can_forge(),poor if not rich else "Für deine Waffe ist keines mehr übrig"),
				choice("step","Stufe, %d Gold" % FERRY_PRICE,"Hinter einer der nächsten Türen steigt einer deiner Segen",rich,poor),
				choice("leave","Die Türen nehmen, wie sie sind","Zu Fuß weiter")]
		"tasse":
			return [
				choice("free","Die Seele freilassen","Beim Wassermann zeigt sie dir immer die richtige Tasse"),
				choice("keep","Die Seele behalten","+1 % Schaden je besiegtem Gegner, bis zum Ende der Nacht"),
				choice("leave","Die Tasse stehen lassen","Zu Fuß weiter")]
	return []

# Führt eine Wahl aus. Rückgabe:
# offer: Auswahl nach dem Gespräch, duel: Severin greift an, trial: Aufgabe aus TRIALS, ask: Rückfrage mit neuen Möglichkeiten,
# say: Schlüssel in after, falls er von der Wahl abweicht.
static func resolve(id: String, town: OldTown) -> Dictionary:
	var hp := town.hero.health
	var build := town.build
	if id.begins_with("give:"):
		var given := build.active[int(id.get_slice(":",1))]
		build.active.erase(given)
		build.rebuild()
		if given.item.slot == "Augment":
			town.hero.stats.power += 0.25
			return {"say": "give_augment"}
		build.prepared = replacements(build,given)
		return {"say": "give_blessing", "offer": "Bereit"}
	if id.begins_with("lend:") or id.begins_with("pair:"):
		var lent := build.active[int(id.get_slice(":",1))]
		build.active.erase(lent)
		build.rebuild()
		build.note_finds()
		# Der Raum der Werkstatt zählt nicht mit.
		RunManager.workshop.append({"item": lent.item.resource_path, "tier": mini(lent.tier+1,BuildManager.TIERS.size()-1), "level": lent.level, "rooms": WORK_ROOMS+1})
		if id.begins_with("pair:"):
			return {"say": "second", "ask": lendable(build,"lend")}
		return {"say": "handed"}
	if id in TRIALS:
		return {"trial": id}
	match id:
		"blood":
			hp.current -= 20
			return {"offer": "Segen"}
		"bargain":
			hp.maximum -= 10
			hp.current = mini(hp.current,hp.maximum)
			RunManager.gold += 100
		"gift": RunManager.gold += 15
		"ride":
			hp.current = mini(hp.maximum,hp.current+ride_heal(town))
			RunManager.ride = true
			town.place_doors()
		"trunk":
			RunManager.gold += 80
			RunManager.ambush = true
		"drink":
			hp.current = hp.maximum
			# Der Raum mit dem Engel zählt nicht mit.
			RunManager.sorrow = DRINK_ROOMS+1
			town.hero.stats.burden = DRINK_FACTOR
		"coin":
			RunManager.gold -= COIN_PRICE
			var pool := upgradable(build)
			var lucky := pool[RNG.builds.randi_range(0,pool.size()-1)]
			lucky.tier += 1
			build.rebuild()
			town.remark.emit("%s ist jetzt %s." % [lucky.item.title,BuildManager.TIERS[lucky.tier]])
		"trust":
			build.prepared = remembered(build)
			return {"offer": "Bereit"}
		"path": RunManager.foresight = true
		"forget": RunManager.base_memories += 25
		"blessing","augment":
			var asked: Array[Dictionary] = []
			for entry: BuildManager.Entry in evidence(build,id == "augment"):
				asked.append(choice("give:%d" % build.active.find(entry),entry.item.title,entry.label()+"   ·   "+entry.info()))
			return {"ask": asked}
		"toast":
			hp.maximum -= TOAST_HP
			hp.current = mini(hp.current,hp.maximum)
			RunManager.toast = true
		"decline": RunManager.gold += 40
		"attack": return {"duel": true}
		"lend": return {"ask": lendable(build,"lend")}
		"pair":
			RunManager.gold -= PAIR_PRICE
			return {"ask": lendable(build,"pair")}
		"bone":
			RunManager.gold -= BONE_PRICE
			RunManager.hound = "bone"
		"tail": RunManager.hound = "tail"
		"boo": RunManager.gold += BOO
		"hand": RunManager.twin = true
		"boon","forge","step":
			RunManager.gold -= FERRY_PRICE
			RunManager.ferry = {"boon": "Segen", "forge": "Augment", "step": "Stufe"}[id]
			town.place_doors()
		"free","keep": RunManager.soul = id
	return {}

static func ride_heal(town: OldTown) -> int:
	var hp := town.hero.health
	return mini(hp.maximum-hp.current,ceili(hp.maximum*0.3))

static func upgradable(build: BuildManager) -> Array[BuildManager.Entry]:
	return build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == "Segen" and e.item.slot != "Duo" and e.tier < BuildManager.TIERS.size()-1)

# Bis zu vier Segen, die in die Werkstatt können, die niedrigsten Seltenheiten zuerst.
static func lendable(build: BuildManager, verb: String) -> Array[Dictionary]:
	var pool := upgradable(build)
	pool.sort_custom(func(a: BuildManager.Entry, b: BuildManager.Entry) -> bool: return a.tier < b.tier)
	var asked: Array[Dictionary] = []
	for entry: BuildManager.Entry in pool.slice(0,4):
		asked.append(choice("%s:%d" % [verb,build.active.find(entry)],entry.item.title,"%s, wird %s   ·   %s" % [BuildManager.TIERS[entry.tier],BuildManager.TIERS[entry.tier+1],entry.info()]))
	return asked

# Bis zu drei Funde, die das Gericht sehen will.
static func evidence(build: BuildManager, augments: bool) -> Array[BuildManager.Entry]:
	var found := build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == ("Augment" if augments else "Segen"))
	return draw(found)

# Zieht bis zu drei Einträge. Fragt die Oberfläche mehrmals, bleibt der Zufall pro Raum gleich.
static func draw(pool: Array[BuildManager.Entry]) -> Array[BuildManager.Entry]:
	var dice := RandomNumberGenerator.new()
	dice.seed = RunManager.run_seed+RunManager.current.depth*31+RunManager.current.lane
	var picked: Array[BuildManager.Entry] = []
	while picked.size() < 3 and not pool.is_empty():
		picked.append(pool.pop_at(dice.randi_range(0,pool.size()-1)))
	return picked

# Segen der letzten Nacht, die jetzt passen, in ihrer damaligen Seltenheit.
static func remembered(build: BuildManager) -> Array[BuildManager.Entry]:
	var pool: Array[BuildManager.Entry] = []
	for item: BuildItem in build.catalog:
		var file := item.resource_path.get_file().get_basename()
		if GameState.past.has(file) and BuildManager.shelf(item) == "Segen" and not build.owned(item) and build.eligible(item) and build.useful(item):
			pool.append(build.make_entry(item,GameState.past[file]))
	return draw(pool)

static func replacements(build: BuildManager, given: BuildManager.Entry) -> Array[BuildManager.Entry]:
	var gods := given.item.patron.split(" + ")
	var pool: Array[BuildManager.Entry] = []
	for item: BuildItem in build.catalog:
		if BuildManager.shelf(item) != "Segen" or item.slot == "Duo" or item == given.item or item.patron in gods or build.owned(item) or not build.eligible(item) or not build.useful(item):
			continue
		pool.append(build.make_entry(item,mini(given.tier+1,BuildManager.TIERS.size()-1)))
	return draw(pool)
