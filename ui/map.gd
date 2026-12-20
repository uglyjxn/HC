extends Node2D

const GOLD := Color("f6ce88")
const MINT := Color("6ee5cb")

func center(node: MapGenerator.Stop) -> Vector2:
	var count: int = RunManager.rows[node.depth].size()
	return Vector2(108 + 1064.0*node.depth/(RunManager.rows.size()-1),360 + (node.lane-(count-1)*0.5)*155)

func caption(at: Vector2, value: String, tint: Color, size: int) -> void:
	draw_string(ThemeDB.fallback_font,at-Vector2(70,0),value,HORIZONTAL_ALIGNMENT_CENTER,140,size,tint)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0c101cf9"))
	var font := ThemeDB.fallback_font
	draw_string(font,Vector2(65,68),"FALKENBRÜCK    /    Altstadt",HORIZONTAL_ALIGNMENT_LEFT,-1,28,GOLD)
	draw_string(font,Vector2(935,68),"Seed  %d" % RunManager.run_seed,HORIZONTAL_ALIGNMENT_LEFT,-1,18,GOLD)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			for child: MapGenerator.Stop in node.exits:
				var active := node.visited and child.visited
				draw_line(center(node),center(child),MINT if active else (GOLD if node == RunManager.current else Color("444759")),3,true)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			var p := center(node)
			var tint := MINT if node.visited else (GOLD if node in RunManager.current.exits else Color("abb0c0"))
			draw_circle(p,21,Color("141927"))
			draw_circle(p,21,tint,false,2,true)
			if node == RunManager.current:
				draw_circle(p,27,MINT,false,2,true)
			caption(p+Vector2(0,6),str(node.depth+1),tint,16)
			draw_rect(Rect2(p+Vector2(-42,29),Vector2(84,56)),Color("111624"))
			caption(p+Vector2(0,44),node.title(),tint,12)
			caption(p+Vector2(0,62),node.base_prize(),tint,12)
			caption(p+Vector2(0,78),node.bonus,tint,12)
	draw_string(font,Vector2(65,656),"Doppelring   Standort       /       Türkis   Dein Weg       /       Gold   Nächste Türen                         Tab   Zurück",HORIZONTAL_ALIGNMENT_LEFT,-1,18,MINT)