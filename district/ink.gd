extends Node2D
# Pinselstriche im Raumkoordinatensystem. Kein Zugriff auf den Run-Zufall.
const Seal:=preload("res://district/seal.gd")
var patron:=""
var age:=0.0
var duration:=0.32
var radius:=100.0
var span:=PI
var mode:="cut"
var ink:=Color("45e6db")
var reverse:=false
var weight:=1.0
# Neue Effekt-Stile zeigen Ringe als Explosion, hier bleibt nur das Licht.
var hide_strokes:=false
var ghost:Texture2D
var ghost_scale:=Vector2.ONE

static func spawn(parent:Node,at:Vector2,kind:String,color:Color,size:float,seconds:float,angle:=0.0):
	var fx:=new()
	fx.mode=kind
	fx.ink=color
	fx.position=at
	fx.radius=size
	fx.duration=seconds
	fx.rotation=angle
	fx.z_index=3
	parent.add_child(fx)
	if kind=="ring" and FxSkin.style!="":
		fx.hide_strokes=true
		FxSkin.blast(parent,at,size,color,seconds+.08)
	if kind!="echo":
		fx.kindle()
		var pool:=preload("res://district/reflection.gd").new()
		pool.fx=fx
		pool.position=at
		pool.z_index=-1
		pool.material=CourtGlow.shared_material()
		parent.add_child(pool)
	return fx

func _process(dt:float)->void:
	age+=dt
	if lamp:
		var t:=clampf(age/duration,0,1)
		lamp.color=ink
		lamp.energy=(.5 if mode=="hit" else 1.24)*pow(1-t,2)
		lamp.position=Vector2(0,-26) if mode in ["ring","hit"] else Vector2.from_angle(span*(t-.35))*radius*.58
	if age>=duration:queue_free()
	else:queue_redraw()

func shard(p:Vector2,v:Vector2,width:float,col:Color)->void:
	if v.length_squared()<.25 or width<.1:return
	var side:=v.normalized().orthogonal()*width
	var mid:=p+v*.34
	draw_primitive(PackedVector2Array([p,mid+side,p+v,mid-side]),PackedColorArray([col,col,col,col]),PackedVector2Array())

# Ein Strich ist ein Band aus festen Vierecken. Was nur von der Stelle im Strich abhängt, steht in Tabellen,
# und die Dreiecke sind vorgegeben: Godot müsste jedes Polygon sonst in jedem Bild neu zerlegen.
const STEPS:=41
static var swell:PackedFloat32Array
static var wobble:PackedFloat32Array
static var band:PackedInt32Array
static func prepare()->void:
	for i in STEPS:
		var u:=i/float(STEPS-1)
		swell.append(pow(maxf(.0001,sin(PI*u)),.68)*(.25+.75*u))
		wobble.append(1+.007*sin(u*34)+.009*cos(u*17))
		if i<STEPS-1:
			var k:=i*2
			band.append_array([k,k+1,k+2,k+1,k+3,k+2])

func stroke(r:float,start:float,sweep:float,width:float,col:Color)->void:
	if band.is_empty():prepare()
	var pts:=PackedVector2Array()
	pts.resize(STEPS*2)
	for i in STEPS:
		var u:=i/float(STEPS-1)
		var thick:=width*swell[i]*(1+.105*sin(u*47+r)+.08*cos(u*63))
		var d:=Vector2.from_angle(start+sweep*u)*wobble[i]
		pts[i*2]=d*(r+thick)
		pts[i*2+1]=d*(r-thick)
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(),band,pts,PackedColorArray([col]))

func _draw()->void:
	if hide_strokes or age>=duration*.97:return
	var t:=age/duration
	var fade:=1.0-t
	var out:=1.0-pow(fade,3)
	var white:=Color("fff9d6")
	modulate.a=minf(1,fade*1.65)
	if ghost:
		draw_set_transform(HunterSprite.LIFT*ghost_scale,0,ghost_scale)
		draw_texture(ghost,-ghost.get_size()*.5,Color(ink,fade*.56))
		return
	if patron!="":detail(t)
	if mode=="cut":
		var signum:float=-1 if reverse else 1
		var start:=signum*span*(-.5+.78*t*t)
		var sweep:=signum*span*(minf(1,.38+3*t)-.78*t*t)
		var r:=radius*(.86+.14*out)
		var w:=weight*fade
		stroke(r*.89,start,sweep,24*w,Color(ink,.19))
		if patron!="":
			signature(r,start,sweep,w,t)
			return
		stroke(r*.96,start,sweep,12*w,Color("111323bc"))
		stroke(r*.97,start,sweep,10*w,ink)
		stroke(r,start,sweep,4*w,white)
		stroke(r*1.06,start+.14*sweep,sweep*.68,1.3*w,Color(ink,.9))
		stroke(r*.79,start+.27*sweep,sweep*.6,2*w,Color(white,.72))
		for i in 5:
			stroke(r*(.7+i*.071),start+sweep*(.04+i*.082),sweep*(.4+i*.038),1.25*w,Color(ink,.76))
		for i in 13:
			var d:=Vector2.from_angle(start+sweep*(i+.3)/14)
			shard(d*r*(.84+.08*(i%4)+.17*t),-signum*d.orthogonal()*fade*(6+i%5*4),1.6*fade,white if i%3==0 else ink)
	elif mode=="thrust":
		var p:=Vector2.RIGHT*radius*minf(1,.52+out)
		for j in [-1,1]:
			shard(p*.25+Vector2(0,j*14),p*.68-Vector2(0,j*14),3*fade,ink)
		shard(p*t,p*fade,17*fade,Color(ink,.36))
		shard(p*t,p*fade,6*fade,ink)
		shard(p*t,p*fade,2.6*fade,white)
	else:
		var ring:=mode=="ring"
		var r:=radius*(.42+.58*out) if ring else radius*out
		if ring:
			for i in 6:
				stroke(r,i*TAU/6+t,.96,10*fade,ink)
				stroke(r*1.025,i*TAU/6+t,.94,3*fade,white)
				stroke(r*.84,i*TAU/6-t,.82,4*fade,Color(ink,.64))
		else:
			for i in 6:
				draw_circle(Vector2.ZERO,radius*.093*(7-i)*fade,Color(ink,.075))
			for i in 4:
				var v:=Vector2.from_angle(i*PI/2-.45)*radius*fade*fade*(.78 if i%2==0 else .44)
				shard(-v*.1,v,6*fade,white)
		for i in (28 if ring else 17):
			var d:=Vector2.from_angle(i*2.39996)
			var p:=d*r*(.56+.07*(i%8))
			if not ring:p.y+=t*t*34
			shard(p,d*radius*(.09+.05*(i%5))*fade,fade*(1+i%4),white if i%3==0 else ink)


func detail(t:float)->void:
	var f:=1-t
	for i in 7:
		var a:=span*(i/6.0-.5) if mode!="ring" else TAU*i/7
		var d:=Vector2.from_angle(a)
		var p:=d*radius*(.68+.46*t+.055*(i%3))
		var v:=d.orthogonal()
		match patron:
			"Wodan":stroke(radius*(.6+.06*i),a+t,.54,2.1*f,Color(ink,.87))
			"Perun":
				var path:=PackedVector2Array()
				for j in 7:path.append(p+d*(j-3)*9+v*sin(j*13.9+i)*8)
				draw_polyline(path,ink,3*f,true)
				draw_polyline(path,Color.WHITE,1.15*f,true)
			"Morrígan":
				var tip:=v.rotated(t+i)*33
				shard(p,tip,6*f,Color("221331"))
				draw_line(p,p+tip,ink,1.3*f,true)
				for k in 3:draw_line(p+tip*(.15+.16*k),p+tip*(.3+.16*k)+tip.orthogonal()*.19,ink,f)
			"Perchta":
				shard(p,d*31,6*f,ink)
				shard(p,d*31+v*2,2*f,Color.WHITE)
				if i%2==0:Seal.glyph(self,patron,p,.58*f,Color.WHITE)
			"Veles":
				draw_circle(p,7*f,Color(ink,.27))
				draw_arc(p,7*f,0,TAU,20,ink,1.4,true)
				draw_circle(p+v*9,2*f,ink)
			"Brigid":
				shard(p,d*41+v*13,9*f,Color("f74221"))
				shard(p,d*28+v*12,5*f,Color("ffde65"))
				shard(p,d*19,3*f,Color.WHITE)


var lamp:PointLight2D
static var light_map:GradientTexture2D
func kindle()->void:
	if not light_map:
		light_map=GradientTexture2D.new()
		light_map.width=256
		light_map.height=256
		light_map.fill=GradientTexture2D.FILL_RADIAL
		light_map.fill_from=Vector2(.5,.5)
		light_map.fill_to=Vector2(1,.5)
		light_map.gradient=Gradient.new()
		light_map.gradient.offsets=PackedFloat32Array([0,.31,.7,1])
		light_map.gradient.colors=PackedColorArray([Color.WHITE,Color("aaaaaa"),Color("292929"),Color.BLACK])
	lamp=PointLight2D.new()
	lamp.texture=light_map
	lamp.texture_scale=clampf(radius/78.0,1.35,3.8)
	lamp.range_z_max=2
	lamp.energy=0
	add_child(lamp)

func signature(r:float,a:float,b:float,w:float,t:float)->void:
	match patron:
		"Wodan":
			for j in 3:
				stroke(r*(.64+.16*j),a+.11*j*b,b*(1-.07*j),w*(5+2*j),ink)
				stroke(r*(.67+.16*j),a+.11*j*b,b*(1-.07*j),w*2,Color.WHITE)
		"Perun":
			var pts:=PackedVector2Array()
			for i in 23:
				pts.append(Vector2.from_angle(a+b*i/22)*r*(.94+.08*sin(i*8.6)))
			draw_polyline(pts,Color(ink,.3),17*w,true)
			draw_polyline(pts,ink,8*w,true)
			draw_polyline(pts,Color.WHITE,2.4*w,true)
		"Morrígan":
			for j in 9:
				var p:=a+b*j/10.0
				stroke(r*(.86+.055*sin(j)),p,b*.22,14*w,Color("210f35"))
				stroke(.94*r,p,b*.21,4*w,ink)
		"Perchta":
			for j in 6:
				var p:=a+b*j/6.0
				var v:=Vector2.from_angle(p)*r
				var u:=Vector2.from_angle(p+b*.16)*r-v
				shard(v,u,10*w,ink)
				shard(v,u,3*w,Color.WHITE)
		"Veles":
			for j in 3:
				var pts:=PackedVector2Array()
				for i in 37:
					pts.append(Vector2.from_angle(a+b*i/36)*r*(.87+.09*sin(i*.36+t*6+j*2)))
				draw_polyline(pts,Color(ink,.85),w*4,true)
		"Brigid":
			for j in 12:
				var p:=a+b*j/12.0
				var d:=Vector2.from_angle(p)
				shard(d*r*.78,(Vector2.from_angle(p+b*.145)*(1.08+.08*cos(j*4))-d*.78)*r,11*w,Color("ff471c"))
			stroke(.9*r,a,b,13*w,ink)
			stroke(.89*r,a,b,6*w,Color("ffe574"))
