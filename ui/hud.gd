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

func paint()->void:
	if not town or not RunManager.current:return
	var stop:=RunManager.current
	var hp:=player.health
	var build:=town.build
	plate(23,20,266,61)
	label(36,46,240,stop.title(),21 if stop.title().length()<21 else 18,PAPER,"titel")
	var info:="Erkundung" if RunManager.cleared else (("Duell   ·   noch %d s"%ceili(town.duel) if town.duel>0 else "Station   ·   E") if stop.peaceful() else "Welle %d / %d   ·   %d Gegner"%[mini(town.wave+int(town.delay>0),stop.waves.size()),stop.waves.size(),town.enemies.size()])
	label(36,66,240,info,14,GOLD)
	if not RunManager.cleared and not stop.peaceful():
		plate(1027,89,230,34)
		label(1038,111,208,"Lohn   ·   "+stop.prize(),14,GOLD)
	var omens:=RunManager.omens()
	for i in omens.size():
		var y:=131+i*30
		plate(967,y,290,26,Color("b9a2ff"))
		label(977,y+18,270,omens[i],13,Color("d9ccff"))
	plate(1027,20,230,61)
	label(1040,44,204,"%s   ·   %02d / %02d"%[(RunManager.region().name as String).to_upper(),stop.depth+1,RunManager.rows.size()],15)
	label(1040,66,204,"%d Gold    ·    +%d Erinnerung"%[RunManager.gold,RunManager.payout()],14,GOLD)
	if is_instance_valid(town.boss):
		var b:=town.boss
		plate(384,19,512,66,Color("d69373"))
		label(398,46,484,b.data.title+"    ·    "+["I","II","III"][b.pattern.phase-1]+"    ·    "+str(b.health.current)+" LP",19 if b.data.title.length()<26 else 16,PAPER,"titel")
		bar(411,55,458,10,float(b.health.current)/b.health.maximum,Color("c53e57"))
		for mark:float in AttackPattern.marks(b.data):
			face.draw_line(Vector2(411+458*mark,52),Vector2(411+458*mark,68),GOLD,2)
		if b.health.armor>0:bar(411,72,458,4,float(b.health.armor)/b.health.max_armor,GOLD)
	plate(26,610,356,83)
	var p:=Vector2(69,651)
	face.draw_arc(p,30,0,TAU,56,GOLD,1.5,true)
	for i in 12:
		var d:=Vector2.from_angle(TAU*i/12)
		face.draw_line(p+d*24,p+d*28,GOLD,1.5)
	# Die Uhr zeigt die Restzeit der Nacht, wenn die Glocke „kurze Nacht“ läutet.
	var timed:="short" in GameState.bells
	var left:=clampf(RunManager.remaining/480.0,0,1) if timed else 1.0
	var a:=-PI*.5+TAU*(1.0-left)
	if timed:
		face.draw_arc(p,21,-PI*.5,a,48,Color("d83e49",.55),5,true)
	face.draw_line(p,p+Vector2.from_angle(a)*19,PAPER,2,true)
	face.draw_line(p,p+Vector2(13,-6),GOLD,3,true)
	face.draw_circle(p,3,GOLD)
	var ratio:=float(hp.current)/hp.maximum
	var low:=ratio<=.3 and hp.current>0
	label(110,635,246,"ELIAS   %d / %d"%[hp.current,hp.maximum]+("   ·   Leben +%d"%hp.lives if hp.lives>0 else ""),16,Color("ff8a80") if low else PAPER)
	var red:=Color("d83e49").lerp(Color("ff5a4a"),.5+.5*sin(pulse*7)) if low else Color("d83e49")
	bar(114,646,238,12,ratio,red,lag)
	if timed:
		var rest:=int(RunManager.remaining)
		label(108,683,250,"Restzeit   %d:%02d"%[rest/60,rest%60],15,Color("ff8a80") if rest<60 else GOLD)
	else:
		label(108,682,250,player.attack.weapon.title,14,GOLD)
	if low:
		var k:=.22+.12*sin(pulse*7)
		for i in 10:
			var w:=float(10-i)*9
			var c:=Color(.75,0,.05,k*.1)
			face.draw_rect(Rect2(0,0,1280,w),c)
			face.draw_rect(Rect2(0,720-w,1280,w),c)
			face.draw_rect(Rect2(0,0,w,720),c)
			face.draw_rect(Rect2(1280-w,0,w,720),c)
	plate(396,642,242,51)
	for i in 2:
		var n:=player.dash.maximum if i==0 else player.max_ammo
		var amount:=player.dash.charges if i==0 else player.ammo
		var x:=414+i*108
		label(x,662,99,"Dash" if i==0 else "Silberkeile",13)
		for j in n:
			var v:=Vector2(x+50+(j-(n-1)*.5)*18,678)
			var col:Color=(JADE if i==0 else GOLD) if j<amount else Color("524553")
			face.draw_polyline(PackedVector2Array([v+Vector2(-6,4),v+Vector2(0,-4),v+Vector2(6,4)]),col,3,true)
	plate(1015,628,240,65)
	label(1026,654,218,"F    ·    Anrufung   %d %%"%int(build.charge),16,GOLD)
	bar(1042,666,186,8,build.charge/100,JADE)
	var row:=0
	var hover:=-1
	for entry in build.active:
		if row==9:
			plate(23,99+row*48,52,43)
			label(23,126+row*48,52,"+%d"%(build.active.size()-9),16,GOLD)
			break
		var ids:=entry.item.patron.split(" + ") if entry.item.patron else PackedStringArray([""])
		var hue:=Seal.tone(ids[0])
		plate(23,99+row*48,52,43,hue)
		if entry.item.icon:
			face.draw_texture_rect(entry.item.icon,Rect2(32,103+row*48,34,34),false)
		elif ids.size()>1:
			# Duo: beide Götterzeichen, je in ihrer Farbe.
			Seal.glyph(face,ids[0],Vector2(40,114+row*48),.7,hue)
			Seal.glyph(face,ids[1],Vector2(58,127+row*48),.7,Seal.tone(ids[1]))
		else:
			Seal.glyph(face,ids[0],Vector2(49,120+row*48),1,hue)
		if entry.level>1:
			label(57,138+row*48,18,str(entry.level),12,PAPER,"zahl")
		if Rect2(23,99+row*48,52,43).has_point(get_viewport().get_mouse_position()):hover=row
		row+=1
	if hover>=0:
		var e:BuildManager.Entry=build.active[hover]
		var hue2:=Seal.tone(e.item.patron.split(" + ")[0])
		plate(80,99+hover*48,330,43,hue2)
		label(95,126+hover*48,300,e.item.title+"   ·   Stufe "+str(e.level),15)
	var view:Object=get_parent().get("view")
	for f in floaters:
		if view==null:break
		var at:Vector2=view.to_screen(f.at)+Vector2(f.dx,-40-f.t*46)
		var col:=Color("ff6a5a") if f.friendly else (Color("ffd27a") if f.heavy else PAPER)
		col.a=clampf(1.6-f.t*1.9,0,1)
		var size:=26 if f.heavy else 20
		face.draw_string_outline(UiStyle.font("zahl"),at,f.text,HORIZONTAL_ALIGNMENT_CENTER,120,size,5,Color(0,0,0,col.a))
		face.draw_string(UiStyle.font("zahl"),at,f.text,HORIZONTAL_ALIGNMENT_CENTER,120,size,col)
	if subtitle_time>0:
		face.draw_rect(Rect2(240,560,800,40),Color(0,0,0,.72))
		label(250,587,780,subtitle,19,Color.WHITE)


# Banner für Wellen, geschaffte Räume, neue Relikte, verstärkte Segen und den Boss.
func watch_room()->void:
	var stop:=RunManager.current
	if stop==null:return
	if stop!=last_stop:
		last_stop=stop
		if stop.area>last_area:banner.announce(RunManager.region().name,"Unter dem Dom, wo die Stadt ihre Toten stapelt")
		last_area=stop.area
		last_wave=-1
		was_cleared=RunManager.cleared
	if not stop.peaceful() and stop.waves.size()>1 and town.wave!=last_wave and town.wave>0 and not RunManager.cleared:
		last_wave=town.wave
		banner.announce("Welle %d von %d"%[mini(town.wave,stop.waves.size()),stop.waves.size()],stop.title())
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
		elif town.boss.data.fury.size()==2:banner.announce(town.boss.data.fury[0],town.boss.data.fury[1])
	var now:Dictionary={}
	for entry in town.build.active:
		now[entry.item.title]=entry.level
		if not primed:continue
		if not known.has(entry.item.title):
			if entry.item.slot=="Relikt":banner.announce("Neues Relikt",entry.item.title)
		elif entry.level>known[entry.item.title]:
			banner.announce("Segen verstärkt","%s   ·   Stufe %d"%[entry.item.title,entry.level],entry.item.patron)
	known=now
	primed=true
