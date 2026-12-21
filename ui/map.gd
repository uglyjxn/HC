extends Node2D
const Brass:=preload("res://district/brass.gd")
const GOLD:=Color("f7c778")
const MINT:=Color("79f6dc")
const MUTED:=Color("afbdcc")
var hover:MapGenerator.Stop

func center(node:MapGenerator.Stop)->Vector2:
	var count:int=RunManager.rows[node.depth].size()
	return Vector2(102+1076.0*node.depth/(RunManager.rows.size()-1),342+(node.lane-(count-1)*.5)*145)

func _process(_dt:float)->void:
	if not is_visible_in_tree():return
	var next:MapGenerator.Stop
	for row:Array in RunManager.rows:
		for node:MapGenerator.Stop in row:
			if center(node).distance_to(get_local_mouse_position())<48:next=node
	if hover!=next:
		hover=next
		queue_redraw()

func caption(p:Vector2,s:String,c:Color,size:int,w:=180)->void:
	draw_string(ThemeDB.fallback_font,p-Vector2(w*.5,0),s,HORIZONTAL_ALIGNMENT_CENTER,w,size,c)

func _draw()->void:
	if not RunManager.current:return
	draw_rect(Rect2(0,0,1280,720),Color("0c1220fa"))
	for i in 45:
		draw_line(Vector2(i*30,0),Vector2(i*30-320,720),Color("92afa612"),1)
		draw_line(Vector2(i*30,0),Vector2(i*30+320,720),Color("92afa612"),1)
	Brass.sky(self,689)
	draw_rect(Rect2(25,25,1230,670),Color("bb9558"),false,1)
	Brass.frame(self,Rect2(23,23,1234,674),2.3)
	caption(Vector2(640,76),"F A L K E N B R Ü C K",GOLD,26,480)
	caption(Vector2(640,104),"Altstadt    ·    Februar 1880",MUTED,16,450)
	caption(Vector2(179,75),"Saat   "+str(RunManager.run_seed),MUTED,15,250)
	caption(Vector2(1110,75),"Tab    ·    Zurück",MUTED,15)
	for row:Array in RunManager.rows:
		for node:MapGenerator.Stop in row:
			for child:MapGenerator.Stop in node.exits:
				var active:=node.visited and child.visited
				var tint:=MINT if active else (GOLD if node==RunManager.current else Color("506477"))
				if node==hover or child==hover:tint=Color.WHITE
				var v:=center(child)-center(node)
				var path:=PackedVector2Array()
				for i in 25:
					var f:=i/24.0
					path.append(center(node)+Vector2(v.x*f,v.y*smoothstep(0,1,f)))
				draw_polyline(path,Color("080e18"),6,true)
				draw_polyline(path,tint,2.4 if tint!=Color("506477") else 1.4,true)
				Brass.point(self,path[12],2.7,tint)
	for row:Array in RunManager.rows:
		for n:MapGenerator.Stop in row:
			var p:=center(n)
			var col:=MINT if n==RunManager.current or n.visited else (GOLD if n in RunManager.current.exits else MUTED)
			draw_circle(p,26,Color("101621"))
			draw_arc(p,24,0,TAU,48,col,1.6,true)
			if n==RunManager.current or n==hover:
				draw_arc(p,30,0,TAU,48,col,2,true)
				Brass.point(self,p+Vector2(0,-31),4,col)
			Brass.emblem(self,n.kind,p,1,col)
			draw_rect(Rect2(p+Vector2(-58,33),Vector2(116,41)),Color("0d1420f4"))
			caption(p+Vector2(0,49),n.title(),col,12,116)
			caption(p+Vector2(0,67),n.base_prize(),Color("d4b989"),12,116)
	var focus:=hover if hover else RunManager.current
	draw_rect(Rect2(218,586,844,81),Color("090f1af5"))
	Brass.frame(self,Rect2(218,586,844,81),1.35)
	caption(Vector2(640,616),"%02d    ·    %s     /     %s"%[focus.depth+1,focus.title(),focus.prize()],GOLD,18,800)
	caption(Vector2(640,647),"Doppelring   Standort       ·       Türkis   Bisheriger Weg       ·       Gold   Nächste Türen",MINT,15,800)
