extends Node

# 2: Auftragsbuch. Ältere Stände werden beiseitegelegt, alle beginnen neu.
const VERSION := 2
var path := "user://meta_save.json"
var warning := ""
var blocked := false

func read_file(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var data := parse(file)
	if data.get("version") != VERSION or not data.get("talents") is Dictionary or not data.get("bells") is Array:
		return {}
	for key: String in ["memories","wins","runs","best"]:
		if typeof(data.get(key)) not in [TYPE_INT,TYPE_FLOAT] or data[key] < 0:
			return {}
	if data.get("weapon") not in GameState.WEAPONS:
		return {}
	return data

func parse(file: String) -> Dictionary:
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or not json.data is Dictionary:
		return {}
	return json.data

# Legt einen Stand aus der Zeit vor dem Auftragsbuch samt laufender Nacht als *_vor_auftragsbuch.json beiseite.
func retire() -> bool:
	var keep := path.get_basename()+"_vor_auftragsbuch"
	var found := false
	for suffix: String in ["",".bak",".tmp"]:
		if not FileAccess.file_exists(path+suffix) or parse(path+suffix).get("version") != 1:
			continue
		if not found and DirAccess.copy_absolute(path+suffix,keep+".json") != OK:
			return false
		found = true
		if DirAccess.remove_absolute(path+suffix) != OK:
			return false
	if found and FileAccess.file_exists(night_path()):
		DirAccess.rename_absolute(night_path(),keep+"_nacht.json")
	return found

func exists() -> bool:
	return FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak")

# Die laufende Nacht liegt neben dem Fortschritt, damit ältere Spielstände unverändert gelten.
func night_path() -> String:
	return path.get_basename()+"_nacht.json"

func save_night(data: Dictionary) -> bool:
	if blocked:
		return false
	var temp := night_path()+".tmp"
	var file := FileAccess.open(temp,FileAccess.WRITE)
	if not file:
		return false
	var written := file.store_string(JSON.stringify(data,"",true,true))
	file.close()
	return written and DirAccess.rename_absolute(temp,night_path()) == OK

# Leer, wenn keine Nacht läuft oder sie nicht mehr zum Fortschritt passt.
func load_night() -> Dictionary:
	if blocked or not FileAccess.file_exists(night_path()):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(night_path())) != OK or not json.data is Dictionary:
		return {}
	return json.data if NightSave.usable(json.data) else {}

func drop_night() -> void:
	if FileAccess.file_exists(night_path()):
		DirAccess.remove_absolute(night_path())

# Legt den Spielstand als *_alt.json beiseite, danach ist der Platz frei.
func archive() -> bool:
	if not archive_profile():
		return false
	if FileAccess.file_exists(night_path()) and DirAccess.rename_absolute(night_path(),path.get_basename()+"_alt_nacht.json") != OK:
		warning = "Die laufende Nacht ließ sich nicht beiseitelegen."
		return false
	return true

func archive_profile() -> bool:
	var files: Array[String] = []
	for suffix: String in ["",".tmp",".bak"]:
		if FileAccess.file_exists(path+suffix):
			files.append(path+suffix)
	if files.is_empty():
		return true
	# Der erste lesbare Stand wird aufgehoben, sonst die Hauptdatei.
	var best := files[0]
	for file: String in files:
		if not read_file(file).is_empty():
			best = file
			break
	if DirAccess.copy_absolute(best,path.get_basename()+"_alt.json") != OK:
		warning = "Der alte Spielstand ließ sich nicht sichern. Nichts wurde geändert."
		return false
	# Hauptdatei zuletzt: Bricht das Löschen ab, bleibt der Stand gültig.
	files.reverse()
	for file: String in files:
		if DirAccess.remove_absolute(file) != OK:
			warning = "Der alte Spielstand ließ sich nicht ersetzen."
			return false
	return true

func load_meta() -> Dictionary:
	warning = ""
	blocked = false
	var retired := retire()
	var data := read_file(path)
	if not data.is_empty():
		return data
	for suffix: String in [".tmp",".bak"]:
		data = read_file(path+suffix)
		if not data.is_empty():
			warning = "Fortschritt aus Sicherung geladen."
			return data
	if FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak"):
		blocked = true
		warning = "Spielstand unlesbar. Dateien bleiben geschützt."
	elif retired:
		warning = "Der Hof ist neu, alle beginnen von vorn. Dein alter Stand liegt als Sicherung bereit."
	return {}

func save(data: Dictionary) -> bool:
	if blocked:
		return false
	warning = "Speichern fehlgeschlagen. Fortschritt nur im Arbeitsspeicher."
	var temp := path+".tmp"
	var file := FileAccess.open(temp, FileAccess.WRITE)
	if not file:
		return false
	file.store_string(JSON.stringify(data,"  "))
	file.close()
	if read_file(temp).is_empty():
		return false
	# Nur einen gültigen Stand als Sicherung übernehmen.
	if not read_file(path).is_empty():
		if DirAccess.copy_absolute(path,path+".bak") != OK:
			return false
	elif not FileAccess.file_exists(path+".bak"):
		if DirAccess.copy_absolute(temp,path+".bak") != OK:
			return false
	if DirAccess.rename_absolute(temp,path) != OK:
		return false
	warning = ""
	return true