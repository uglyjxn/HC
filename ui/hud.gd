extends CanvasLayer
const Seal:=preload("res://district/seal.gd")
const GOLD:=Color("eac080")
const PAPER:=Color("fff0d4")
const DARK:=Color("090d17ed")
const JADE:=Color("63e3cf")
# Halbe Breite einer Raute links und Abstand zur nächsten darunter.
const GEM:=25.0
const GEM_STEP:=54.0
var town:OldTown
var player:Hunter
var face:=Node2D.new()
# Ebene der Fund-Regale links, brush ist die Ebene, auf die gerade gezeichnet wird.
var rack:=Node2D.new()
var brush:=face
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

func setup(actor:Hunter)->void:
	player=actor
	face.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rack.texture_filter=face.texture_filter
	rack.draw.connect(fill_rack)
	# Nach einer neuen Fenstergröße braucht die Schrift neue Bilder.
	get_viewport().size_changed.connect(rack.queue_redraw)
	add_child(rack)
	add_child(face)
	face.draw.connect(paint)
	EventBus.impact.connect(func(at:Vector2,amount:int,heavy:bool,friendly:bool)->void:
		floaters.append({"at":at,"text":"−"+str(amount),"heavy":heavy,"friendly":friendly,"t":0.0,"dx":randf_range(-14,14)}))
	EventBus.wall_slam.connect(func(at:Vector2)->void:
		floaters.append({"at":at,"text":"Wandaufprall","heavy":true,"friendly":false,"t":0.0,"dx":0.0}))
	banner=Banner.new()
	add_child(banner)
	EventBus.notice.connect(func(heading:String,name:String)->void:banner.announce(heading,name))

# Untertitel für Dialoge, z. B. über DialogueHook.
func say(text:String,seconds:=3.0)->void:
	subtitle=text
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
	face.queue_redraw()

func label(x:float,y:float,w:float,title:String,size:=15,col:=PAPER,kind:="fett")->void:
	var font:=UiStyle.font(kind,2 if kind=="titel" else 0)
	brush.draw_string(font,Vector2(x,y+1),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,Color(0,0,0,.8))
	brush.draw_string(font,Vector2(x,y),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,col)

# Text ohne Tafel, mit dunklem Umriss für hellen Boden. Rechtsbündig endet er bei x+300.
func note(x:float,y:float,value:String,size:=15,col:=PAPER,align:=HORIZONTAL_ALIGNMENT_LEFT)->void:
	var font:=UiStyle.font("fett")
	face.draw_string_outline(font,Vector2(x,y),value,align,300,size,5,Color(0,0,0,.8))
	face.draw_string(font,Vector2(x,y),value,align,300,size,col)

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
			Seal.glyph(brush,ids[0],c+Vector2(-7,-1),.55,hue)
			Seal.glyph(brush,ids[1],c+Vector2(8,1),.55,Seal.tone(ids[1]))
		else:
			Seal.glyph(brush,ids[0],c,.8,hue)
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

# Ist kein Gegner im Bild, zeigt eine Klinge am Rand zum nächsten.
func seek()->void:
	var view:Object=get_parent().get("view")
	if view==null:return
	var best:=Vector2.INF
	var mid:=Vector2(640,360)
	for unit in town.enemies:
		var at:Vector2=view.to_screen(unit.position)-Vector2(0,40)
		if Rect2(20,20,1240,680).has_point(at):return
		if at.distance_to(mid)<best.distance_to(mid):best=at
	if best==Vector2.INF:return
	var way:=mid.direction_to(best)
	var reach:=minf(560/maxf(absf(way.x),.001),265/maxf(absf(way.y),.001))
	var tip:=mid+way*(reach+5*sin(pulse*5))
	var side:=way.orthogonal()
	var blade:=PackedVector2Array([tip+way*16,tip-way*10+side*10,tip-way*4,tip-way*10-side*10])
	face.draw_colored_polygon(blade,Color("ff6a5a"))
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
	var info:="Erkundung" if RunManager.cleared else (("Duell   ·   noch %d s"%ceili(town.duel) if town.duel>0 else (town.trial.status() if town.trial else "Station   ·   E")) if stop.peaceful() else "Welle %d / %d"%[mini(town.wave+int(town.delay>0),stop.waves.size()),stop.waves.size()])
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
	note(28,672,"%d / %d"%[hp.current,hp.maximum]+("   ·   Leben +%d"%hp.lives if hp.lives>0 else ""),17,Color("ff8a80") if low else PAPER)
	var red:=Color("d83e49").lerp(Color("ff5a4a"),.5+.5*sin(pulse*7)) if low else Color("d83e49")
	bar(28,682,230,13,ratio,red,lag)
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
	var mark:=282.0
	for i in 3:
		# Dash, Silberkette und, wenn vorhanden, Zusatzladungen des Spezials.
		var n:int=[player.dash.maximum,player.chains(),build.combos.spares()][i]
		var amount:int=[player.dash.charges,player.ammo,build.combos.spare][i]
		for j in n:
			var v:=Vector2(mark,688)
			var col:Color=[JADE,GOLD,Color("ff9a5a")][i] if j<amount else Color("524553")
			if i==1 and j==amount:col=col.lerp(GOLD,.6*player.chain_wait/Hunter.CHAIN_REFILL)
			face.draw_polyline(PackedVector2Array([v+Vector2(-6,4),v+Vector2(0,-4),v+Vector2(6,4)]),col,3,true)
			mark+=18
		mark+=16
	note(952,678,"F   Anrufung   %d %%"%int(build.charge),14,PAPER,HORIZONTAL_ALIGNMENT_RIGHT)
	bar(1112,688,140,7,build.charge/100,JADE)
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
		face.draw_rect(Rect2(240,560,800,40),Color(0,0,0,.72))
		label(250,587,780,subtitle,19,Color.WHITE)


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
