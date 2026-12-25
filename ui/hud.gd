extends CanvasLayer
const Seal:=preload("res://district/seal.gd")
const GOLD:=Color("eac080")
const PAPER:=Color("fff0d4")
const DARK:=Color("090d17ed")
const JADE:=Color("63e3cf")
var town:OldTown
var player:Hunter
var face:=Node2D.new()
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
	add_child(face)
	face.draw.connect(paint)
	EventBus.impact.connect(func(at:Vector2,amount:int,heavy:bool,friendly:bool)->void:
		floaters.append({"at":at,"text":"−"+str(amount),"heavy":heavy,"friendly":friendly,"t":0.0,"dx":randf_range(-14,14)}))
	EventBus.wall_slam.connect(func(at:Vector2)->void:
		floaters.append({"at":at,"text":"Wandaufprall","heavy":true,"friendly":false,"t":0.0,"dx":0.0}))
	banner=Banner.new()
	add_child(banner)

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
	if town:watch_room()
	lag=move_toward(lag,float(player.health.current)/player.health.maximum,dt*.57)
	face.queue_redraw()

func label(x:float,y:float,w:float,title:String,size:=15,col:=PAPER,kind:="fett")->void:
	var font:=UiStyle.font(kind,2 if kind=="titel" else 0)
	face.draw_string(font,Vector2(x,y+1),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,Color(0,0,0,.8))
	face.draw_string(font,Vector2(x,y),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,col)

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

# Eine Spalte Funde mit Überschrift. Gibt zurück, wo die nächste Gruppe beginnen kann.
func shelf(title:String,entries:Array,x:float,y:float,limit:int)->float:
	if entries.is_empty():return y
	note(x,y-7,title,13,GOLD)
	for i in entries.size():
		if i==limit:
			plate(x,y,52,43)
			label(x,y+27,52,"+%d"%(entries.size()-limit),16,GOLD)
			return y+48
		var entry:BuildManager.Entry=entries[i]
		var ids:=entry.item.patron.split(" + ") if entry.item.patron else PackedStringArray([""])
		var hue:=Seal.tone(ids[0])
		plate(x,y,52,43,hue)
		if entry.item.icon:
			face.draw_texture_rect(entry.item.icon,Rect2(x+9,y+4,34,34),false)
		elif ids.size()>1:
			# Duo: beide Götterzeichen, je in ihrer Farbe.
			Seal.glyph(face,ids[0],Vector2(x+17,y+15),.7,hue)
			Seal.glyph(face,ids[1],Vector2(x+35,y+28),.7,Seal.tone(ids[1]))
		else:
			Seal.glyph(face,ids[0],Vector2(x+26,y+21),1,hue)
		if entry.level>1:
			label(x+34,y+39,18,str(entry.level),12,PAPER,"zahl")
		if Rect2(x,y,52,43).has_point(get_viewport().get_mouse_position()):
			hovered=entry
			hovered_y=y
		y+=48
	return y

func paint()->void:
	if not town or not RunManager.current:return
	var stop:=RunManager.current
	var hp:=player.health
	var build:=town.build
	# Schlankes HUD: Werte ohne Tafeln an den Bildrändern, die Mitte bleibt frei.
	for i in 40:
		face.draw_rect(Rect2(0,720-i*2,1280,2),Color(.02,.03,.06,.55*(1.0-i/40.0)))
	var info:="Erkundung" if RunManager.cleared else (("Duell   ·   noch %d s"%ceili(town.duel) if town.duel>0 else "Station   ·   E") if stop.peaceful() else "Welle %d / %d"%[mini(town.wave+int(town.delay>0),stop.waves.size()),stop.waves.size()])
	note(28,36,info,16,GOLD)
	note(952,36,"%d Gold"%RunManager.gold,16,GOLD,HORIZONTAL_ALIGNMENT_RIGHT)
	var omens:=RunManager.omens()
	for i in omens.size():
		note(952,60+i*22,omens[i],14,Color("d9ccff"),HORIZONTAL_ALIGNMENT_RIGHT)
	if is_instance_valid(town.boss):
		var b:=town.boss
		plate(384,19,512,66,Color("d69373"))
		label(398,46,484,b.data.title+"    ·    "+["I","II","III"][b.pattern.phase-1]+"    ·    "+str(b.health.current)+" LP",19 if b.data.title.length()<26 else 16,PAPER,"titel")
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
	if "short" in GameState.bells:
		var rest:=int(RunManager.remaining)
		note(28,60,"Restzeit   %d:%02d"%[rest/60,rest%60],15,Color("ff8a80") if rest<60 else PAPER)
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
	for i in 2:
		var n:=player.dash.maximum if i==0 else player.max_ammo
		var amount:=player.dash.charges if i==0 else player.ammo
		for j in n:
			var v:=Vector2(mark,688)
			var col:Color=(JADE if i==0 else GOLD) if j<amount else Color("524553")
			face.draw_polyline(PackedVector2Array([v+Vector2(-6,4),v+Vector2(0,-4),v+Vector2(6,4)]),col,3,true)
			mark+=18
		mark+=16
	note(952,678,"F   Anrufung   %d %%"%int(build.charge),14,PAPER,HORIZONTAL_ALIGNMENT_RIGHT)
	bar(1112,688,140,7,build.charge/100,JADE)
	# Segen links, Relikte rechts daneben, Augments mit eigener Zeile unter den Relikten.
	var shelves:={"Segen":[],"Relikt":[],"Augment":[]}
	for entry in build.active:shelves[build.shelf(entry.item)].append(entry)
	var augments:int=shelves["Augment"].size()
	hovered=null
	shelf("Segen",shelves["Segen"],23,99,9)
	var below:=shelf("Relikte",shelves["Relikt"],87,99,8-augments if augments else 9)
	shelf("Augments",shelves["Augment"],87,below+24 if below>99 else 99.0,9)
	if hovered:
		var hue:=Seal.tone(hovered.item.patron.split(" + ")[0])
		plate(147,hovered_y,330,43,hue)
		label(162,hovered_y+27,300,hovered.item.title+"   ·   Stufe "+str(hovered.level),15)
	var view:Object=get_parent().get("view")
	for f in floaters:
		if view==null:break
		var at:Vector2=view.to_screen(f.at)+Vector2(f.dx,-40-f.t*46)
		var col:=Color("ff6a5a") if f.friendly else (Color("ffd27a") if f.heavy else PAPER)
		col.a=clampf(1.6-f.t*1.9,0,1)
		# Springt groß auf und zieht sich in 0,12 s zusammen.
		var size:=roundi((28 if f.heavy else 20)*(1.0+(0.7 if f.heavy else 0.4)*pow(maxf(0.0,1.0-f.t/0.12),2)))
		face.draw_string_outline(UiStyle.font("zahl"),at,f.text,HORIZONTAL_ALIGNMENT_CENTER,120,size,5,Color(0,0,0,col.a))
		face.draw_string(UiStyle.font("zahl"),at,f.text,HORIZONTAL_ALIGNMENT_CENTER,120,size,col)
	if subtitle_time>0:
		face.draw_rect(Rect2(240,560,800,40),Color(0,0,0,.72))
		label(250,587,780,subtitle,19,Color.WHITE)


# Banner für Wellen, geschaffte Räume, neue Relikte, verstärkte Segen und den Boss.
func watch_room()->void:
	var stop:=RunManager.current
	if stop==null:return
	# Unter der Bossleiste bleibt Platz für das Banner.
	banner.top=96.0 if is_instance_valid(town.boss) else 14.0
	if stop!=last_stop:
		last_stop=stop
		if stop.area>last_area:banner.announce(RunManager.region().name,["","Unter dem Dom, wo die Stadt ihre Toten stapelt","Unter den Toten, wo die Stadt ihr Wasser lässt"][stop.area])
		last_area=stop.area
		last_wave=-1
		was_cleared=RunManager.cleared
	if not stop.peaceful() and stop.waves.size()>1 and town.wave!=last_wave and town.wave>0 and not RunManager.cleared:
		last_wave=town.wave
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
		elif town.boss.data.fury.size()>=last_act*2-2:banner.announce(town.boss.data.fury[last_act*2-4],town.boss.data.fury[last_act*2-3])
	var now:Dictionary={}
	for entry in town.build.active:
		now[entry.item.title]=entry.level
		if not primed:continue
		if not known.has(entry.item.title):
			if entry.item.slot in ["Relikt","Augment"]:banner.announce("Neues Relikt" if entry.item.slot=="Relikt" else "Umgeschmiedet",entry.item.title)
		elif entry.level>known[entry.item.title]:
			banner.announce("Segen verstärkt","%s   ·   Stufe %d"%[entry.item.title,entry.level],entry.item.patron)
	known=now
	primed=true
