extends Node

var path := "user://meta_save.json"
var warning := ""
var blocked := false

func read_file(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or not json.data is Dictionary:
		return {}
	var data: Dictionary = json.data
	if data.get("version") != 1 or not data.get("talents") is Dictionary or not data.get("bells") is Array:
		return {}
	for key: String in ["memories","wins","runs","best"]:
		if typeof(data.get(key)) not in [TYPE_INT,TYPE_FLOAT] or data[key] < 0:
			return {}
	if data.get("weapon") not in GameState.WEAPONS:
		return {}
	return data

func exists() -> bool:
	return FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak")

# Legt den Spielstand als *_alt.json beiseite, danach ist der Platz frei.
func archive() -> bool:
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