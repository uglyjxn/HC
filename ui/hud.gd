extends CanvasLayer

var town: OldTown
var charge := ProgressBar.new()
var boss_bar := ProgressBar.new()
var boss_title := Label.new()
var meta := Label.new()
var summary := Label.new()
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
	charge.position = Vector2(54,629)
	charge.size = Vector2(174,6)
	charge.show_percentage = false
	var gold := StyleBoxFlat.new()
	gold.bg_color = Color("f6c963")
	charge.add_theme_stylebox_override("fill",gold)
	charge.hide()
	add_child(charge)
	label(summary,54,635,"","e6c982")
	label(progress,54,601,"","86eadb")
	label(guide,54,675,"LMT   Angriff       RMT   Special       Q   Silberkeil       Leertaste   Dash       F5   Neustart")
	if OS.is_debug_build():
		label(Label.new(),1100,675,"F1   Debug")
	label(meta,54,76,"","d5c5fc")
	meta.add_theme_font_size_override("font_size",15)
	boss_bar.position = Vector2(395,121)
	boss_bar.size = Vector2(490,12)
	boss_bar.show_percentage = false
	boss_bar.hide()
	add_child(boss_bar)
	label(boss_title,395,93,"","ffaf91")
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
	dash.text = "DASH    " + ("∞" if player.dash.infinite else "%d / %d" % [player.dash.charges,player.dash.maximum])
	ammo.text = "SILBERKEILE    " + ("∞" if player.infinite_cast else "%d / %d" % [player.ammo,player.max_ammo])

	if town:
		var node := RunManager.current
		meta.text = "Erinnerungen +%d   ·   Atemzüge %d   ·   Schläge %d" % [RunManager.payout(),player.health.lives,GameState.points()]
		if "short" in GameState.bells:
			meta.text += "   ·   %02d:%02d" % [floori(RunManager.remaining/60.0),int(RunManager.remaining)%60]
		place.text = "ALTSTADT   %02d/%02d   ·   %d Gold" % [node.depth+1, RunManager.rows.size(), RunManager.gold]
		guide.text = "Tab  Karte      E  Tür      Q  Silberkeil      Leertaste  Dash      F  Anrufung      B  Build      F5  Neue Nacht"
		var names := PackedStringArray()
		for entry: BuildManager.Entry in town.build.active:
			names.append(entry.item.title)
		charge.show()
		charge.value = town.build.charge
		summary.text = "Anrufung   %d %%     /     %s" % [int(town.build.charge),"   ·   ".join(names).left(80)]
		boss_bar.visible = is_instance_valid(town.boss)
		boss_title.visible = boss_bar.visible
		if boss_bar.visible:
			var boss := town.boss
			boss_bar.max_value = boss.health.maximum
			boss_bar.value = boss.health.current
			boss_title.text = "%s   /   Phase %d   ·   %d LP   ·   %d Rüstung" % [boss.data.title,boss.pattern.phase,boss.health.current,boss.health.armor]
		if RunManager.cleared:
			progress.text = "%s     /     %s erhalten     ·     Wähle eine Tür im Norden" % [node.title(), RunManager.receipt]
		elif node.peaceful():
			progress.text = "%s     /     Station in der Mitte mit E oder A benutzen" % node.title()
		else:
			progress.text = "%s     /     Welle %d von %d     ·     %d Gegner     /     Lohn  %s" % [node.title(),mini(town.wave + (1 if town.delay > 0 else 0),node.waves.size()),node.waves.size(),town.enemies.size(),node.prize()]
		progress.text += "     /     Schaden +%d %%" % roundi((player.stats.power-1)*100)