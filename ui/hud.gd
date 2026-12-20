extends CanvasLayer

var town: OldTown
var progress := Label.new()
var place := Label.new()
var guide := Label.new()
var player: Hunter
var hp := ProgressBar.new()
var life := Label.new()
var dash := Label.new()
var ammo := Label.new()
var notice := Label.new()
var duration := 0.0

func label(item: Label, x: int, y: int, title: String, tint := "efdbad") -> void:
	item.position = Vector2(x,y)
	item.text = title
	item.add_theme_color_override("font_color",Color(tint))
	item.add_theme_font_size_override("font_size",18)
	add_child(item)

func setup(actor: Hunter) -> void:
	player = actor
	label(life,54,24,"")
	hp.position = Vector2(54,58)
	hp.size = Vector2(280,13)
	hp.show_percentage = false
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("4cdbc3")
	hp.add_theme_stylebox_override("fill",fill)
	add_child(hp)
	label(dash,395,38,"","65e8d1")
	label(ammo,640,38,"")
	label(place,930,38,"FALKENBRÜCK   /   02:00")
	label(progress,54,601,"","86eadb")
	label(guide,54,654,"LMT   Säbel       RMT   Rundumschlag       Q   Silberkeil       Leertaste   Dash       F5   Neustart")
	if OS.is_debug_build():
		label(Label.new(),1100,654,"F1   Debug")
	label(notice,490,70,"","ffac77")
	EventBus.impact.connect(show_hit)
	EventBus.wall_slam.connect(show_slam)

func show_hit(_at: Vector2, amount: int, _heavy: bool, friendly: bool) -> void:
	notice.text = ("Elias" if friendly else "Wiedergänger") + "   −%d" % amount
	duration = 0.7

func show_slam(_at: Vector2) -> void:
	notice.text = "Wandaufprall   ·   " + notice.text

func _process(delta: float) -> void:
	duration -= delta
	notice.visible = duration > 0
	hp.max_value = player.health.maximum
	hp.value = player.health.current
	life.text = "ELIAS DORN     %d / %d" % [player.health.current,player.health.maximum]
	dash.text = "DASH    " + ("∞" if player.dash.infinite else "%d / 2" % player.dash.charges)
	ammo.text = "SILBERKEILE    " + ("∞" if player.infinite_cast else "%d / 3" % player.ammo)

	if town:
		var node := RunManager.current
		place.text = "ALTSTADT   %02d/%02d   ·   %d Gold" % [node.depth+1, RunManager.rows.size(), RunManager.gold]
		guide.text = "Tab  Karte      E  Tür      Q  Silberkeil      Leertaste  Dash      LMT / RMT  Säbel      F5  Neue Nacht"
		if RunManager.cleared:
			progress.text = "%s     /     %s erhalten     ·     Wähle eine Tür im Norden" % [node.title(), node.prize()]
		else:
			progress.text = "%s     /     Welle %d von %d     ·     %d Gegner     /     Lohn  %s" % [node.title(),mini(town.wave + (1 if town.delay > 0 else 0),node.waves.size()),node.waves.size(),town.enemies.size(),node.prize()]
		progress.text += "     /     Schaden +%d %%" % roundi((player.stats.power-1)*100)