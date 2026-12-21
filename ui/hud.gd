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

func setup(actor:Hunter)->void:
	player=actor
	add_child(face)
	face.draw.connect(paint)
	EventBus.impact.connect(func(_at:Vector2,amount:int,heavy:bool,friendly:bool)->void:
		notice=("Elias   " if friendly else ("Schwerer Treffer   " if heavy else "Treffer   "))+"−"+str(amount)
		duration=.68)
	EventBus.wall_slam.connect(func(_at:Vector2)->void:notice="Wandaufprall   ·   "+notice)

func _process(dt:float)->void:
	duration-=dt
	lag=move_toward(lag,float(player.health.current)/player.health.maximum,dt*.57)
	face.queue_redraw()

func label(x:float,y:float,w:float,title:String,size:=15,col:=PAPER)->void:
	face.draw_string(ThemeDB.fallback_font,Vector2(x,y),title,HORIZONTAL_ALIGNMENT_CENTER,w,size,col)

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
	label(36,44,240,stop.title(),18)
	var info:="Erkundung" if RunManager.cleared else ("Station   ·   E" if stop.peaceful() else "Welle %d / %d   ·   %d Gegner"%[mini(town.wave+int(town.delay>0),stop.waves.size()),stop.waves.size(),town.enemies.size()])
	label(36,66,240,info,14,GOLD)
	if not RunManager.cleared and not stop.peaceful():
		plate(1027,89,230,34)
		label(1038,111,208,"Lohn   ·   "+stop.prize(),14,GOLD)
	plate(1027,20,230,61)
	label(1040,44,204,"ALTSTADT   ·   %02d / %02d"%[stop.depth+1,RunManager.rows.size()],15)
	label(1040,66,204,"%d Gold    ·    +%d Erinnerung"%[RunManager.gold,RunManager.payout()],14,GOLD)
	if is_instance_valid(town.boss):
		var b:=town.boss
		plate(384,19,512,66,Color("d69373"))
		label(398,44,484,b.data.title+"    ·    "+("II" if b.pattern.phase==2 else "I")+"    ·    "+str(b.health.current)+" LP",17)
		bar(411,55,458,10,float(b.health.current)/b.health.maximum,Color("c53e57"))
		if b.health.armor>0:bar(411,72,458,4,float(b.health.armor)/b.health.max_armor,GOLD)
	plate(26,610,356,83)
	var p:=Vector2(69,651)
	face.draw_arc(p,30,0,TAU,56,GOLD,1.5,true)
	for i in 12:
		var d:=Vector2.from_angle(TAU*i/12)
		face.draw_line(p+d*24,p+d*28,GOLD,1.5)
	face.draw_line(p,p+Vector2(0,-19),PAPER,2,true)
	face.draw_line(p,p+Vector2(13,-6),GOLD,3,true)
	face.draw_circle(p,3,GOLD)
	label(110,635,246,"ELIAS   %d / %d   ·   Leben +%d"%[hp.current,hp.maximum,hp.lives],15)
	bar(114,646,238,12,float(hp.current)/hp.maximum,Color("d83e49"),lag)
	label(108,682,250,"Silberlanze" if player.attack.weapon.returning else "Jägersäbel",14,GOLD)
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
	for entry in build.active:
		if row==8:break
		var hue:=Seal.tone(entry.item.patron.split(" + ")[0])
		plate(23,99+row*48,52,43,hue)
		if entry.item.icon:
			face.draw_texture_rect(entry.item.icon,Rect2(32,103+row*48,34,34),false)
		else:
			Seal.glyph(face,entry.item.patron.split(" + ")[0],Vector2(49,120+row*48),1,hue)
		if Rect2(23,99+row*48,52,43).has_point(get_viewport().get_mouse_position()):
			plate(80,99+row*48,300,43,hue)
			label(95,126+row*48,270,entry.item.title+"  ·  "+str(entry.level),15)
		row+=1
	if duration>0:
		plate(492,98,296,36)
		label(504,122,272,notice,15,GOLD)
