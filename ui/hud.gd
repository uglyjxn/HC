extends CanvasLayer
const Seal:=preload("res://district/seal.gd")
const GOLD:=Color("eac080")
const PAPER:=Color("fff0d4")
const DARK:=Color("090d17ed")
const JADE:=Color("63e3cf")
# Halbe Breite einer Raute links und Abstand zur nächsten darunter.
const GEM:=25.0
const HEART:=preload("res://assets/signs/life.png")
# Eine Ladung ist ein Bild: Dash, Silberkette, Zusatzladung des Spezials.
const PIPS:=[preload("res://assets/hud/dash.png"),preload("res://assets/hud/chain.png"),preload("res://assets/hud/spare.png")]
const CALL:=preload("res://assets/hud/call.png")
const SPENT:=Color(.3,.28,.4,.6)
# Wer im Untertitel spricht: Porträt und Ausschnitt mit dem Gesicht.
const FACES:={"Elias":["elias",Rect2(330,130,480,480)],"Der andere Elias":["spiegel",Rect2(320,250,480,480)],"Marta":["marta",Rect2(310,90,480,480)],
	"Severin":["severin",Rect2(300,130,480,480)],"Der Puppenspieler":["puppentheater",Rect2(40,33,1001,1001)]}
const GEM_STEP:=54.0
var town:OldTown
var player:Hunter
var face:=Node2D.new()
# Ebene der Fund-Regale links, brush ist die Ebene, auf die gerade gezeichnet wird.
var rack:=Node2D.new()
var brush:=face
# Leben, Ladungen und Anrufung unten, gezeichnet nur bei einer Änderung.
var gauge:=Node2D.new()
var measured:Array=[]
var shown:Array=[]
# Mitte jeder Raute und ihr Fund, für den Hinweis unter dem Mauszeiger.
var spots:Array[Array]=[]
var duration:=0.0
var notice:=""
var lag:=1.0
# Ergänzungen aus PR 1: Banner, Schadenszahlen am Ziel, Restzeit, Warnung bei wenig Leben.
var banner:Banner
var floaters:Array[Dictionary]=[]
var subtitle:=""
var subtitle_time:=0.0
var speaker:=""
var portrait:Texture2D
var pulse:=0.0
var last_wave:=-1
var last_stop:Object
var was_cleared:=false
var had_boss:=false
var last_act:=1
var last_area:=0
var known:Dictionary={}
var primed:=false
# Fund unter dem Mauszeiger, beim Zeichnen der Spalten ermittelt.
var hovered:BuildManager.Entry
var hovered_y:=0.0
# In dieser Zeit und Nähe gehört ein Treffer noch zur selben Schadenszahl.
const COUNT_UP:=.4
const COUNT_NEAR:=60.0

func setup(actor:Hunter)->void:
	player=actor
	face.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rack.texture_filter=face.texture_filter
	rack.draw.connect(fill_rack)
	# Nach einer neuen Fenstergröße braucht die Schrift neue Bilder.
	get_viewport().size_changed.connect(rack.queue_redraw)
	get_viewport().size_changed.connect(gauge.queue_redraw)
	gauge.texture_filter=face.texture_filter
	gauge.draw.connect(fill_gauge)
	add_child(rack)
	add_child(face)
	add_child(gauge)
	face.draw.connect(paint)
	EventBus.impact.connect(func(at:Vector2,amount:int,heavy:bool,friendly:bool)->void:
		# Schnelle Treffer auf dieselbe Figur zählen in einer Zahl hoch, statt sich zu stapeln.
		for f in floaters:
			if f.get("sum",0)>0 and f.friendly==friendly and f.t<COUNT_UP and f.at.distance_to(at)<COUNT_NEAR:
				f.sum+=amount
				f.text="−"+str(f.sum)
				f.heavy=f.heavy or heavy
				f.at=at
				f.t=0.0
				return
		floaters.append({"at":at,"text":"−"+str(amount),"sum":amount,"heavy":heavy,"friendly":friendly,"t":0.0,"dx":randf_range(-14,14)}))
	EventBus.wall_slam.connect(func(at:Vector2)->void:
		floaters.append({"at":at,"text":"Wandaufprall","heavy":true,"friendly":false,"t":0.0,"dx":0.0}))
	banner=Banner.new()
	add_child(banner)
	EventBus.notice.connect(func(heading:String,name:String)->void:banner.announce(heading,name))

# Untertitel für Dialoge, z. B. über DialogueHook.
func say(text:String,seconds:=3.0)->void:
	# „Marta: „…““ zeigt Namen und Gesicht über dem Satz.
	var cut:=text.find(": „")
	speaker=text.left(cut) if cut>0 else ""
	subtitle=text.substr(cut+2) if cut>0 else text
	portrait=Encounters.portrait(FACES[speaker][0]) if speaker in FACES else null
	subtitle_time=seconds

func _process(dt:float)->void:
	duration-=dt
	pulse+=dt
	subtitle_time-=dt
	for f in floaters:f.t+=dt
	floaters=floaters.filter(func(f:Dictionary)->bool:return f.t<.85)
	if town:
		watch_room()
		watch_rack()
	lag=move_toward(lag,float(player.health.current)/player.health.maximum,dt*.57)
	if town:watch_gauge()
	face.queue_redraw()

func label(x:float,y:float,w:float,title:String,size:=15,col:=PAPER,kind:="fett")->void:
	var font:=UiStyle.font(kind,2 if kind=="titel" else 0)
	brush.draw_string(font,Vector2(x,y+1),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,Color(0,0,0,.8))
	brush.draw_string(font,Vector2(x,y),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,col)

# Text ohne Tafel, mit dunklem Umriss für hellen Boden. Rechtsbündig endet er bei x+300.
func note(x:float,y:float,value:String,size:=15,col:=PAPER,align:=HORIZONTAL_ALIGNMENT_LEFT)->void:
	var font:=UiStyle.font("fett")
	brush.draw_string_outline(font,Vector2(x,y),value,align,300,size,5,Color(0,0,0,.8))
	brush.draw_string(font,Vector2(x,y),value,align,300,size,col)

func plate(x:float,y:float,w:float,h:float,col:=GOLD)->void:
	var path:=PackedVector2Array()
	for p in [Vector2(11,0),Vector2(w-11,0),Vector2(w,11),Vector2(w,h-11),Vector2(w-11,h),Vector2(11,h),Vector2(0,h-11),Vector2(0,11),Vector2(11,0)]:
		path.append(Vector2(x,y)+p)
	face.draw_colored_polygon(path.slice(0,8),DARK)
	face.draw_polyline(path,Color(col,.8),1.3,true)
	if h>40:preload("res://district/brass.gd").frame(face,Rect2(x,y,w,h),.78,col)
	for k in [x+12,x+w-12]:
		face.draw_circle(Vector2(k,y+h*.5),2,col)

func bar(x:float,y:float,w:float,h:float,value:float,col:Color,trail:=0.0)->void:
	face.draw_rect(Rect2(x,y,w,h),Color("302535"))
	if trail>value:face.draw_rect(Rect2(x,y,w*trail,h),GOLD)
	face.draw_rect(Rect2(x,y,w*value,h),col)
	face.draw_rect(Rect2(x,y,w*value,2),col.lightened(.42))
	face.draw_rect(Rect2(x-2,y-2,w+4,h+4),Color(GOLD,.65),false,1)

# Lebensleiste mit Spitze, Kerben alle 25 LP.
func vein(x:float,y:float,w:float,h:float,value:float,col:Color,trail:float,total:int)->void:
	var shape:=func(k:float,grow:float)->PackedVector2Array:
		var tip:=x+w*k+grow
		return PackedVector2Array([Vector2(x,y-grow),Vector2(maxf(x,tip-h*.5),y-grow),Vector2(tip,y+h*.5),Vector2(maxf(x,tip-h*.5),y+h+grow),Vector2(x,y+h+grow)])
	brush.draw_colored_polygon(shape.call(1.0,4.0),Color("0b0a14"))
	brush.draw_colored_polygon(shape.call(1.0,0.0),Color("32202e"))
	if trail>value+.004:brush.draw_colored_polygon(shape.call(trail,0.0),Color("ffd27a"))
	if value>.03:
		var fill:PackedVector2Array=shape.call(value,0.0)
		var deep:=col.darkened(.38)
		brush.draw_polygon(fill,PackedColorArray([col.lightened(.2),col.lightened(.2),col,deep,deep]))
		brush.draw_line(Vector2(x,y+3),Vector2(maxf(x,fill[1].x-1),y+3),Color(1,.86,.8,.55),2)
	for i in range(1,ceili(total/25.0)):
		var v:=x+w*i*25.0/total
		brush.draw_line(Vector2(v,y),Vector2(v,y+h*.45),Color(0,0,0,.4),1.5)
	var rim:PackedVector2Array=shape.call(1.0,3.0)
	brush.draw_polyline(rim,GOLD,1.8,true)
	preload("res://district/brass.gd").point(brush,rim[2],3.4)

# Anrufung unten rechts: Der Ring füllt sich, voll glüht das Zeichen des Gottes.
func summon(build:BuildManager)->void:
	var c:=Vector2(1212,656)
	var k:=clampf(build.charge/100.0,0,1)
	var ready:=k>=1.0
	var god:=UiStyle.god_of(Seal.for_slot(player,"Ultimate"))
	var hue:=Seal.tone(god) if god else JADE
	var swell:=.5+.5*sin(pulse*4)
	if ready:
		for i in 6:brush.draw_circle(c,40+i*5+swell*4,Color(hue,.07))
		for i in 12:
			var way:=Vector2.from_angle(TAU*i/12+pulse*.5)
			brush.draw_line(c+way*43,c+way*(50+(8 if i%2 else 3)*(.6+.4*swell)),Color(hue,.9),2.5,true)
	brush.draw_circle(c,40,Color("0b0a14"),true,-1,true)
	brush.draw_circle(c,31,Color("141a30"),true,-1,true)
	brush.draw_arc(c,35,0,TAU,64,Color("32283c"),6,true)
	if k>0:brush.draw_arc(c,35,-PI*.5,-PI*.5+TAU*k,64,hue.lightened(.25*swell) if ready else hue,6,true)
	brush.draw_arc(c,39.5,0,TAU,64,GOLD,1.6,true)
	brush.draw_arc(c,31,0,TAU,64,Color(GOLD,.5),1,true)
	var light:=Color.WHITE if ready else Color(.6,.6,.72)
	var big:=50.0+(3*swell if ready else 0.0)
	if god:
		Seal.glyph(brush,god,c,big/32,light)
		if not ready:brush.draw_circle(c,30,Color(.05,.06,.13,.45),true,-1,true)
	else:
		brush.draw_texture_rect(CALL,Rect2(c-Vector2(big,big)*.5,Vector2(big,big)),false,light)
	UiStyle.keycap(brush,"F",c+Vector2(0,41),17,hue if ready else GOLD)
	note(860,658,"Anrufung",16,PAPER if ready else Color("c9bda8"),HORIZONTAL_ALIGNMENT_RIGHT)
	note(860,680,"bereit" if ready else "%d %%"%int(build.charge),18 if ready else 15,hue if ready else Color("c9bda8"),HORIZONTAL_ALIGNMENT_RIGHT)

# Gesprochenes im Kampf: Band mit weichen Enden, Name und Gesicht, wenn jemand spricht.
func caption()->void:
	var font:=UiStyle.font("text")
	var size:=22
	while size>15 and font.get_string_size(subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x>760:size-=1
	var fade:=clampf(subtitle_time*3,0,1)
	var wide:=font.get_string_size(subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	var mid:=640.0+(38 if portrait else 0)
	var r:=Rect2(mid-wide*.5-24,556,wide+48,46)
	var ink:=Color(.03,.035,.08,.86*fade)
	var none:=Color(ink,0)
	face.draw_rect(r,ink)
	for side in [-1,1]:
		var x:=r.position.x if side<0 else r.end.x
		face.draw_polygon(PackedVector2Array([Vector2(x,r.position.y),Vector2(x+90*side,r.position.y),Vector2(x+90*side,r.end.y),Vector2(x,r.end.y)]),PackedColorArray([ink,none,none,ink]))
		for y in [r.position.y,r.end.y]:
			face.draw_line(Vector2(mid,y),Vector2(x,y),Color(GOLD,.75*fade),1.4)
			face.draw_polyline_colors(PackedVector2Array([Vector2(x,y),Vector2(x+90*side,y)]),PackedColorArray([Color(GOLD,.75*fade),Color(GOLD,0)]),1.4)
	if portrait:
		var c:=Vector2(r.position.x-30,r.get_center().y-6)
		face.draw_circle(c,42,Color("0b0a14",fade),true,-1,true)
		face.draw_circle(c,38,Color("1c3a48",fade),true,-1,true)
		var part:Rect2=FACES[speaker][1]
		var disk:=PackedVector2Array()
		var spots:=PackedVector2Array()
		for i in 40:
			var way:=Vector2.from_angle(TAU*i/40)
			disk.append(c+way*38)
			spots.append((part.get_center()+way*part.size*.5)/portrait.get_size())
		face.draw_colored_polygon(disk,Color(1,1,1,fade),spots,portrait)
		face.draw_arc(c,40,0,TAU,64,Color(GOLD,fade),2.4,true)
	var x:=r.position.x+24
	if speaker:
		var name:=UiStyle.font("menu_fett")
		face.draw_string_outline(name,Vector2(x,r.position.y-8),speaker,HORIZONTAL_ALIGNMENT_LEFT,-1,18,6,Color(0,0,0,.8*fade))
		face.draw_string(name,Vector2(x,r.position.y-8),speaker,HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color(GOLD,fade))
	face.draw_string(font,Vector2(x,r.get_center().y+size*.33),subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,size,Color(UiStyle.TEXT,fade))

# Raute mit Mittelpunkt c, Rahmen in der Farbe des Fundes.
func gem(c:Vector2,col:Color)->void:
	var path:=PackedVector2Array([c+Vector2(0,-GEM),c+Vector2(GEM,0),c+Vector2(0,GEM),c+Vector2(-GEM,0),c+Vector2(0,-GEM)])
	brush.draw_colored_polygon(path.slice(0,4),DARK)
	brush.draw_polyline(path,Color(col,.9),1.6,true)

# Eine Reihe Rauten ab Mittelpunkt c nach unten. Gibt zurück, wo die nächste Raute säße.
func shelf(entries:Array,c:Vector2,limit:int)->Vector2:
	for i in entries.size():
		if i==limit:
			gem(c,GOLD)
			label(c.x-GEM,c.y+5,GEM*2,"+%d"%(entries.size()-limit),14,GOLD)
			return c+Vector2(0,GEM_STEP)
		var entry:BuildManager.Entry=entries[i]
		var ids:=entry.item.patron.split(" + ") if entry.item.patron else PackedStringArray([""])
		var hue:=UiStyle.TROPHY if entry.item.slot=="Trophäe" else Seal.tone(ids[0])
		gem(c,hue)
		if entry.item.icon:
			brush.draw_texture_rect(entry.item.icon,Rect2(c-Vector2(15,15),Vector2(30,30)),false)
		elif ids.size()>1:
			# Duo: beide Götterzeichen, je in ihrer Farbe.
			Seal.glyph(brush,ids[0],c+Vector2(-8,-1),.6,hue)
			Seal.glyph(brush,ids[1],c+Vector2(8,2),.6,Seal.tone(ids[1]))
		else:
			Seal.glyph(brush,ids[0],c,1.0 if ids[0] else .8,hue)
		if BuildManager.shelf(entry.item)=="Segen":
			# Kleine Raute in der Farbe der Seltenheit.
			var v:=c+Vector2(0,-GEM+3)
			brush.draw_colored_polygon(PackedVector2Array([v+Vector2(0,-6),v+Vector2(6,0),v+Vector2(0,6),v+Vector2(-6,0)]),FactCard.rank_tone(entry))
		if entry.level>1:
			label(c.x-9,c.y+21,18,"×2" if entry.item.slot=="Augment" else str(entry.level),12,PAPER,"zahl")
		spots.append([c,entry])
		c.y+=GEM_STEP
	return c

# Segen außen, Augments um eine halbe Raute versetzt in den Lücken, Trophäen auf der anderen Seite der Augments.
func fill_rack()->void:
	brush=rack
	spots.clear()
	var shelves:={"Segen":[],"Augment":[],"Trophäe":[]}
	for entry in town.build.active if town and RunManager.current else []:shelves[BuildManager.shelf(entry.item)].append(entry)
	shelf(shelves["Segen"],Vector2(50,108),9)
	shelf(shelves["Augment"],Vector2(50+GEM_STEP*.5,108+GEM_STEP*.5),8)
	shelf(shelves["Trophäe"],Vector2(50+GEM_STEP,108),9)
	brush=face

# Die Regale kosten viele Striche und ändern sich nur mit einem Fund. Darum nur dann neu zeichnen.
func watch_rack()->void:
	var state:Array=[]
	for entry in town.build.active:state.append_array([entry.item,entry.level,entry.tier])
	if state!=shown:
		shown=state
		rack.queue_redraw()

# Leben, Ladungen und Anrufung am unteren Rand.
func fill_gauge()->void:
	if not town or not RunManager.current:return
	brush=gauge
	var hp:=player.health
	var build:=town.build
	var ratio:=float(hp.current)/hp.maximum
	var low:=ratio<=.3 and hp.current>0
	note(72,668,"%d / %d"%[hp.current,hp.maximum]+("   ·   Leben +%d"%hp.lives if hp.lives>0 else ""),18,Color("ff8a80") if low else PAPER)
	var red:=Color("d83e49").lerp(Color("ff5a4a"),.5+.5*sin(pulse*7)) if low else Color("d83e49")
	vein(56,677,246,16,ratio,red,lag,hp.maximum)
	var beat:=44.0*(1.0+(.07*maxf(0.0,sin(pulse*7)) if low else 0.0))
	brush.draw_texture_rect(HEART,Rect2(48-beat*.5,684-beat*.5,beat,beat),false)
	var mark:=338.0
	for i in 3:
		# Dash, Silberkette und, wenn vorhanden, Zusatzladungen des Spezials.
		var n:int=[player.dash.maximum,player.chains(),build.combos.spares()][i]
		var amount:int=[player.dash.charges,player.ammo,build.combos.spare][i]
		var art:Texture2D=PIPS[i]
		for j in n:
			var box:=Rect2(mark-15,668,30,30)
			var c:=box.get_center()
			brush.draw_circle(c,17,Color(.04,.04,.09,.8),true,-1,true)
			brush.draw_arc(c,17,0,TAU,32,Color([JADE,GOLD,Color("ff9a5a")][i],.85) if j<amount else Color(.45,.4,.5,.6),1.5,true)
			brush.draw_texture_rect(art,box,false,Color.WHITE if j<amount else SPENT)
			if i==1 and j==amount:
				# Die nächste Kette füllt sich von unten.
				var k:=clampf(player.chain_wait/Tuning.value("chain"),0,1)
				var full:=art.get_size()
				brush.draw_texture_rect_region(art,Rect2(box.position+Vector2(0,30*(1-k)),Vector2(30,30*k)),Rect2(0,full.y*(1-k),full.x,full.y*k),Color(.8,.8,.9))
			mark+=38
		mark+=12
	summon(build)
	brush=face

# Auch hier nur neu zeichnen, wenn sich etwas ändert. Bei wenig Leben und voller Anrufung pulst es, dann 30-mal je Sekunde.
func watch_gauge()->void:
	var hp:=player.health
	var combos:=town.build.combos
	var ratio:=float(hp.current)/hp.maximum
	var alive:=hp.current>0 and ratio<=.3 or town.build.charge>=100
	var state:=[RunManager.current,hp.current,hp.maximum,hp.lives,snappedf(maxf(lag,ratio),.002),player.dash.charges,player.dash.maximum,player.ammo,player.chains(),
		snappedf(player.chain_wait,.05) if player.ammo<player.chains() else 0.0,combos.spare,combos.spares(),snappedf(town.build.charge,.5),Seal.for_slot(player,"Ultimate"),snappedf(pulse,1.0/30) if alive else 0.0]
	if state!=measured:
		measured=state
		gauge.queue_redraw()

# Ist kein Gegner im Bild, zeigt eine Klinge am Rand zum nächsten. Nach dem Kampf zeigt sie zum Lohn.
func seek()->void:
	var view:Object=get_parent().get("view")
	if view==null:return
	var best:=Vector2.INF
	var mid:=Vector2(640,360)
	for unit in ([town.reward] if is_instance_valid(town.reward) else town.enemies):
		var at:Vector2=view.to_screen(unit.position)-Vector2(0,40)
		if Rect2(20,20,1240,680).has_point(at):return
		if at.distance_to(mid)<best.distance_to(mid):best=at
	if best==Vector2.INF:return
	var way:=mid.direction_to(best)
	var reach:=minf(560/maxf(absf(way.x),.001),265/maxf(absf(way.y),.001))
	var tip:=mid+way*(reach+5*sin(pulse*5))
	var side:=way.orthogonal()
	var blade:=PackedVector2Array([tip+way*16,tip-way*10+side*10,tip-way*4,tip-way*10-side*10])
	face.draw_colored_polygon(blade,town.reward.tone() if is_instance_valid(town.reward) else Color("ff6a5a"))
	blade.append(blade[0])
	face.draw_polyline(blade,DARK,2,true)

func paint()->void:
	if not town or not RunManager.current:return
	var stop:=RunManager.current
	var hp:=player.health
	var build:=town.build
	# Schlankes HUD: Werte ohne Tafeln an den Bildrändern, die Mitte bleibt frei.
	var night:=Color(.02,.03,.06,.55)
	face.draw_primitive(PackedVector2Array([Vector2(0,720),Vector2(1280,720),Vector2(1280,640),Vector2(0,640)]),PackedColorArray([night,night,Color(night,0),Color(night,0)]),PackedVector2Array())
	var info:="Hol dir deinen Lohn" if RunManager.waiting else "Erkundung" if RunManager.cleared else (("Duell   ·   noch %d s"%ceili(town.duel) if town.duel>0 else (town.trial.status() if town.trial else "Station   ·   E")) if stop.peaceful() else "Welle %d / %d"%[mini(town.wave+int(town.delay>0),stop.waves.size()),stop.waves.size()])
	note(28,36,info,16,GOLD)
	note(952,36,"%d Gold"%RunManager.gold,16,GOLD,HORIZONTAL_ALIGNMENT_RIGHT)
	var omens:=RunManager.omens()
	for i in omens.size():
		note(952,60+i*22,omens[i],14,Color("d9ccff"),HORIZONTAL_ALIGNMENT_RIGHT)
	if is_instance_valid(town.boss) and town.boss.health:
		var b:=town.boss
		plate(384,19,512,66,Color("d69373"))
		label(398,46,484,b.data.title+"    ·    "+["I","II","III","IV"][b.pattern.phase-1]+"    ·    "+str(b.health.current)+" LP",19 if b.data.title.length()<26 else 16,PAPER,"titel")
		bar(411,55,458,10,float(b.health.current)/b.health.maximum,Color("c53e57"))
		for mark:float in AttackPattern.marks(b.data):
			face.draw_line(Vector2(411+458*mark,52),Vector2(411+458*mark,68),GOLD,2)
		if b.health.armor>0:bar(411,72,458,4,float(b.health.armor)/b.health.max_armor,GOLD)
	var ratio:=float(hp.current)/hp.maximum
	var low:=ratio<=.3 and hp.current>0
	# Die Restzeit der Nacht läuft nur, wenn die Glocke „kurze Nacht“ läutet.
	if GameState.rung("short")>0:
		var rest:=int(RunManager.remaining)
		note(28,60,"Restzeit   %d:%02d"%[rest/60,rest%60],15,Color("ff8a80") if rest<60 else PAPER)
	seek()
	if low:
		var k:=.22+.12*sin(pulse*7)
		for i in 10:
			var w:=float(10-i)*9
			var c:=Color(.75,0,.05,k*.1)
			face.draw_rect(Rect2(0,0,1280,w),c)
			face.draw_rect(Rect2(0,720-w,1280,w),c)
			face.draw_rect(Rect2(0,0,w,720),c)
			face.draw_rect(Rect2(1280-w,0,w,720),c)
	hovered=null
	var mouse:=get_viewport().get_mouse_position()
	for spot in spots:
		var off:Vector2=(mouse-spot[0]).abs()
		if off.x+off.y<GEM:
			hovered=spot[1]
			hovered_y=spot[0].y
	if hovered:
		var hue:=Seal.tone(hovered.item.patron.split(" + ")[0])
		var extra:=hovered.item.combo if hovered.item.slot=="Augment" else FactCard.rank(hovered)+"   ·   Stufe "+str(hovered.level)
		plate(112,hovered_y-21,430,43,hue)
		label(127,hovered_y+6,400,hovered.item.title+"   ·   "+extra,15)
	var view:Object=get_parent().get("view")
	for f in floaters:
		if view==null:break
		var at:Vector2=view.to_screen(f.at)+Vector2(f.dx,-40-f.t*46)
		var col:=Color("ff6a5a") if f.friendly else (Color("ffd27a") if f.heavy else PAPER)
		col.a=clampf(1.6-f.t*1.9,0,1)
		# Springt groß auf und zieht sich in 0,12 s zusammen.
		var size:=roundi((28 if f.heavy else 20)*(1.0+(0.7 if f.heavy else 0.4)*pow(maxf(0.0,1.0-f.t/0.12),2)))
		face.draw_string_outline(UiStyle.font("zahl"),at-Vector2(60,0),f.text,HORIZONTAL_ALIGNMENT_CENTER,240,size,5,Color(0,0,0,col.a))
		face.draw_string(UiStyle.font("zahl"),at-Vector2(60,0),f.text,HORIZONTAL_ALIGNMENT_CENTER,240,size,col)
	if subtitle_time>0:
		caption()


# Banner für Wellen, geschaffte Räume, neue Augments, verstärkte Segen und den Boss.
func watch_room()->void:
	var stop:=RunManager.current
	if stop==null:return
	# Unter der Bossleiste bleibt Platz für das Banner.
	banner.top=96.0 if is_instance_valid(town.boss) else 14.0
	if stop!=last_stop:
		last_stop=stop
		if stop.kind=="porch":banner.announce(stop.title(),"Nimm dir etwas mit in die Nacht")
		elif stop.area>last_area:banner.announce(RunManager.region().name,["","Unter dem Dom, wo die Stadt ihre Toten stapelt","Unter den Toten, wo die Stadt ihr Wasser lässt"][stop.area])
		if stop.kind!="porch":last_area=stop.area
		last_wave=-1
		was_cleared=RunManager.cleared
	if not stop.peaceful() and stop.waves.size()>1 and town.wave!=last_wave and town.wave>0 and not RunManager.cleared:
		last_wave=town.wave
		if stop.champion() and town.wave==stop.waves.size():
			banner.announce(stop.champion().alias,stop.champion().line)
		else:
			banner.announce("Welle %d von %d"%[mini(town.wave,stop.waves.size()),stop.waves.size()],stop.title(),"",2.5 if town.wave==1 else .9)
	if RunManager.cleared and not was_cleared:
		was_cleared=true
		if not stop.peaceful():banner.announce("Raum befreit",RunManager.receipt)
	elif not RunManager.cleared:
		was_cleared=false
	# Beim Wortwechsel vor dem Kampf wartet das Banner.
	var boss_now:=is_instance_valid(town.boss) and not (is_instance_valid(town.feud) and town.feud.talking)
	if boss_now and not had_boss:
		banner.announce(town.boss.data.title,town.boss.data.line)
	had_boss=boss_now
	if not boss_now:
		last_act=1
	elif town.boss.pattern.phase!=last_act:
		last_act=town.boss.pattern.phase
		if town.feud:banner.announce(SeverinFeud.ACTS[last_act-1][0],SeverinFeud.ACTS[last_act-1][1])
		elif last_act==AttackPattern.acts(town.boss.data).size() and not town.boss.data.encore.is_empty():banner.announce("Zugabe","Er ist noch nicht fertig mit dir")
		elif town.boss.data.fury.size()>=last_act*2-2:banner.announce(town.boss.data.fury[last_act*2-4],town.boss.data.fury[last_act*2-3])
	var now:Dictionary={}
	for entry in town.build.active:
		now[entry.item.title]=entry.level
		if not primed:continue
		if not known.has(entry.item.title):
			if entry.item.slot=="Augment":banner.announce("Umgeschmiedet",entry.item.title)
			elif entry.item.slot=="Trophäe":banner.announce("Trophäe: "+entry.item.title,entry.info())
		elif entry.level>known[entry.item.title]:
			if entry.item.slot=="Augment":
				banner.announce("Augment verdoppelt",entry.item.title,entry.item.patron)
				continue
			banner.announce("Trophäe verstärkt" if entry.item.slot=="Trophäe" else "Segen verstärkt","%s   ·   Stufe %d"%[entry.item.title,entry.level],entry.item.patron)
	known=now
	primed=true
