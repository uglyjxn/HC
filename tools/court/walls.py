"""Rendert Wände, Tore und Mauerkrone von Altstadt und Laternenhof nach assets/hub/ (wall.png, crown.png).

python tools/court/walls.py [a|b|c]     ohne Angabe c, die Fassung im Spiel. Rund 20 Sekunden.
a = Werktreu, b = Nachtblau, c = Festlich. Drei Felder nebeneinander wie CourtWall.Kind: Tor, Fenster, Engelsnische.
Nutzt die Figurenschmiede (tools/bestiary/forge.py) und den Baukasten der Requisiten (tools/props/kit.py).
Braucht: numpy numba scikit-image opencv-python-headless pillow imagequant
"""
import math, sys, random
from multiprocessing import Pool
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/props'),str(ROOT/'tools/bestiary')]
import forge
forge.GROUND,forge.UP=.0001,1.0
forge.VIEW=forge.unit((0,-1.0,.0001)).astype('float32')
import inspect
_src=inspect.getsource(forge.render).replace('ss, so = 7.0, 256.0','ss, so = 30.0, 1100.0').replace('f, 512, 512)','f, 2200, 2200)')
assert '30.0' in _src and '2200' in _src
exec(_src,forge.__dict__)   # feinerer Schattenwurf für große, flache Wände
import kit
from kit import *
import numpy as np, cv2
from PIL import Image
OUT=ROOT/'assets/hub'
W,H,TOP=24.0,20.4,3.6
_s=forge.solid
def solid(pr,k,res):
	try: return _s(pr,k,res)
	except ValueError: return _s(pr,k,res*.4)
forge.solid=solid
_fuse=Prop.fuse
def fuse(self,*a,**k):
	try: _fuse(self,*a,**k)
	except ValueError: pass   # Stein liegt ganz in der Öffnung
Prop.fuse=fuse
COMMON={
 'g1':('a03808 d8620a f48c14 ffb42c ffd860 fff0b0',0,1,.9,0,.9),
 'g2':('8a280a c04a0a e8740c fc981c ffbe40 ffe490',0,1,.9,0,.85),
 'g3':('b04c0a e88410 ffb024 ffd048 ffe884 fff8cc',0,1,.9,0,.95),
 'gr':('701010 a8200e d8400e f46c1c ff9a3c ffc878',0,1,.9,0,.8),
 'lead':('140a14 2c1620 50282a 845030 c08c44 f0c470',.3,.3,.5,.6,0),
 'door':('1e0c10 5a2818 8e4622 b8642e d8884a f0b87c',.3,.35,1.7,0,0),
 'brass':('2a1210 643414 a86a1e dca038 ffdc80 fffbe0',.3,.6,.5,1.4,0),
 'banner':('220614 4c0c20 84142a b42430 d84c44 f49070',.3,.4,.8,0,0),
}
def lift(h,k):
	L=h.split(); return ' '.join([L[0]]+['%02x%02x%02x'%tuple(min(255,round(int(c[i:i+2],16)*k)) for i in(0,2,4)) for c in L[1:]])
PAL={
 # Violett wie das Original, etwas ruhiger
 'a':dict(stone='150f26 2c2244 473a62 66587e 8b7fa0 bdb4cc',dark='0e0a1c 1f1834 352a4e 50446a 71658a a094b4',pale='1a1430 382c52 5a4c74 80729a a99dbc dcd4e6',statue='1a1430 3a2f54 64577c 8f83a4 b9aec6 e8e0ee',rim='5f7fe0',snow='4a4c86 7c84bc b0bce4 dce6fa f8faff ffffff'),
 # Dunkler, kühler, große Quader
 'b':dict(stone='0e0f22 1f2140 343658 4c4f72 6c7092 a0a6c0',dark='0a0a1a 171830 282a48 3c3f60 575b7e 868cac',pale='14152c 2c2f50 484c70 696e92 959bb8 d0d6e4',statue='14162c 303454 555a7c 8086a4 adb4c8 e2e8f0',rim='4f9fe0',snow='46588e 7892c4 acc8e8 dcf0fc f8fdff ffffff'),
 # Wärmer, mit Messing
 'c':dict(stone='1a0f24 38223e 5a3e58 7e5f74 a68a94 d8c4bc',dark='120a1c 281830 432d48 624962 866d80 b8a0a4',pale='201430 463048 725668 9c7e86 c8aca4 f4e2cc',statue='20162e 48384e 7a6674 a8949a d4c4bc fcf0dc',rim='5f8fe0',snow='54508a 8a88bc bcc0e4 e4e8fa fafaff ffffff'),
}
def setpal(v):
	kit.MATS.update(COMMON)
	for k in('stone','dark','pale','statue'):
		kit.MATS[k]=(lift(PAL[v][k],{'stone':1.16,'dark':1.2,'pale':1.12,'statue':1.34}[k]),.45,.3,1.0,0,0)
	kit.MATS['snow']=(PAL[v]['snow'],.15,.35,.3,0,0)

# ---------------------------------------------------------------- Bogen
def apex(w,h,e): return h+w*math.sqrt(1+2*e)
def pts(x,z,w,h,e,y,n=9,legs=True):
	"""Linie über den Spitzbogen, von links unten nach rechts unten."""
	a1=math.acos(e/(1+e)); L=[]
	if legs: L.append((x-w,y,z))
	for i in range(n+1):
		a=a1*i/n; L.append((x+e*w-math.cos(a)*w*(1+e),y,h+math.sin(a)*w*(1+e)))
	return L+[(2*x-q[0],y,q[2]) for q in L[::-1][1:]]
def hole(x,z,w,h,e,y=3,d=9):
	def fn(P):
		ax=np.abs(P[:,0]-x); up=np.hypot(ax+e*w,np.maximum(P[:,2]-h,0))-w*(1+e)
		return np.maximum(np.maximum(np.where(P[:,2]>h,up,ax-w),z-P[:,2]),np.abs(P[:,1]-y)-d)
	q=Prim(fn,(x-w,y-d,z),(x+w,y+d,apex(w,h,e))); q.inside=lambda a,b,m=0:float(fn(np.array([[a,y,b]]))[0])<m
	return q
def cusps(p,x,w,h,e,y,n=7,r=.6,mat='pale'):
	"""Nasen im Bogen: kleine Halbkreise nach innen."""
	L=[V(q) for q in pts(x,h,w,h,e,y,24,False)]
	step=(len(L)-1)/n
	for i in range(n):
		a,b=L[round(i*step)],L[round((i+1)*step)]; m=L[round((i+.5)*step)]
		c=V(x,y,h+w*.25); d=unit(c-m)
		p.fuse(mat,[tube([a,a+(m-a)*.35+d*r*.75,m+d*r,b+(m-b)*.35+d*r*.75,b],.17)],0,.11)
def masonry(p,cuts,course=2.7,brick=5.2,y=1.9,top=H,mat='stone',alt=.13,z0=1.9):
	p.fuse('dark',[box((0,2.7,H/2),(12.8,.5,H/2+.3),bevel=.05)]+[Prim(q.fn,q.lo,q.hi).cut() for q in cuts],0,.2)
	z=z0;row=0
	while z<top-.2:
		h=course*p.u(.94,1.06)
		if top-z-h<1.2: h=top-z
		x=-12-(brick*.5 if row%2 else 0)*1
		while x<12:
			w=brick*p.u(.8,1.2); a,b=max(x,-12.6),min(x+w,12.6)
			if b-a>.6:
				c=((a+b)/2,y+1+p.u(-.12,.12),z+h/2)
				m='dark' if p.rng.random()<alt else mat
				corners=[(a,z),(b,z),(a,z+h),(b,z+h),((a+b)/2,z+h/2)]
				if not any(all(q.inside(*k) for k in corners) for q in cuts):
					near=[q for q in cuts if any(q.inside(*k,1.5) for k in corners)]
					p.fuse(m,[box(c,((b-a)/2-.06,1,h/2-.06),(0,p.u(-.7,.7),p.u(-1,1)),.2)]+[q.__class__(q.fn,q.lo,q.hi).cut() for q in near],0,.17)
			x+=w
		z+=h;row+=1
def cap(p,x,y,z,w,s=1.0,n=5):
	"""Schnee auf einem Absatz, mit kleinen Zapfen."""
	p.snow(x,y,z,w,.9,.42*s,n)
	for i in range(int(w*1.3)):
		q=x+p.u(-w*.8,w*.8); p.fuse('snow',[spike((q,y-.75,z+.1),(q,y-.75,z-p.u(.4,1.0)*s),.17)],0,.07)
def buttress(p,v,s):
	x=s*12
	if v=='b':
		p.each('stone',[box((x,.9,5),(1.7,1.8,5.4),bevel=.25),box((x,1.3,14.6),(1.25,1.6,6.2),bevel=.25)],.2)
		p.each('pale',[box((x,.6,10.3),(1.95,1.9,.38),bevel=.15),box((x,.5,1.6),(2.2,2.2,1.6),bevel=.25)],.18)
		cap(p,x,-.6,10.7,1.7); return
	p.each('stone',[box((x,.8,5),(1.6,1.8,5.2),bevel=.22),box((x,1.1,12.6),(1.3,1.6,3.6),bevel=.2),box((x,1.4,18.6),(1.05,1.4,2.6),bevel=.18)],.19)
	p.each('pale',[box((x,.3,1.3),(2.1,2.3,1.3),bevel=.25),box((x,.3,3.0),(1.85,2.0,.3),bevel=.12),box((x,.4,9.7),(1.85,2.0,.34),bevel=.12),box((x,.8,16.1),(1.55,1.8,.32),bevel=.12)],.16)
	# Blendmaßwerk auf dem Schaft
	for z,h,w in((4.0,8.0,.95),(10.8,14.6,.78)):
		p.fuse('pale',[tube(pts(x,z,w,h,.3,-1.0 if z<9 else -.5,6),.15)],0,.1)
	cap(p,x,-.9,3.3,1.6,.8); cap(p,x,-.9,10.0,1.6); cap(p,x,-.6,16.4,1.3)
	if v=='c': p.each('brass',[ball((x,-1.7,9.7),(.45,.3,.45))],.1)
def frame(p,v,plinth=()):
	p.each('void',[box((0,9,12),(13,.4,14),bevel=.05)],.5)
	for s in(-1,1): buttress(p,v,s)
	# Sockel und Gesims; Aussparung fürs Tor
	xs=[(-10.2,-7.6),(7.6,10.2)] if plinth=='gate' else [(-10.2,-3.4),(-3.4,3.4),(3.4,10.2)]
	for a,b in xs:
		p.each('stone',[box(((a+b)/2,1.2,.95),((b-a)/2-.05,1.4,.95),bevel=.18)],.18)
		p.each('pale',[box(((a+b)/2,1.0,2.05),((b-a)/2,1.5,.2),bevel=.1)],.13)
	p.each('pale',[box((0,1.6,H-.35),(12.2,1.25,.33),bevel=.14)],.17)
	crown(p,v)
def crown(p,v):
	p.each('stone',[box((0,1.5,H+.45),(12.2,1.5,.45),bevel=.12)],.17)
	for i in range(6):
		x=-10+i*4
		p.each('stone' if i%3 else 'dark',[box((x,1.6,H+1.75),(1.15,1.2,1.0),bevel=.18)],.17)
		p.each('pale',[box((x,1.5,H+2.75),(1.35,1.4,.22),bevel=.1)],.13)
		p.snow(x+p.u(-.2,.2),.9,H+2.95,1.15,1.0,.32,4)
		p.snow(x+2,.9,H+.9,.8,.9,.25,3)
def quatrefoil(p,x,y,z,r,mat='pale',t=.16,glass=None):
	p.fuse(mat,[ring((x,y,z),(0,1,0),r,t*1.2)]+[ring((x+math.cos(a)*r*.47,y,z+math.sin(a)*r*.47),(0,1,0),r*.44,t*.8) for a in np.arange(4)*TAU/4+TAU/8*0],0,max(.08,r*.06))
	if glass: 
		p.each(glass,[cyl((x,y+.6,z),(x,y+.75,z),r)],.12)
		p.each('g3',[ball((x+math.cos(a)*r*.47,y+.5,z+math.sin(a)*r*.47),(r*.4,.12,r*.4)) for a in np.arange(4)*TAU/4],.1)
def diamonds(p,x,z0,z1,w,y,dx=1.0,dz=1.7,cut=None):
	"""Bleiverglasung aus einzelnen Rauten."""
	n=int(w/dx)+2; k=0; z=z0-dz
	while z<z1+dz:
		for i in range(-n,n+1):
			cx=x+(i+(k%2)*.5)*dx; cz=z
			if abs(cx-x)>w+dx or (cut and not cut.inside(cx,cz,.9)): continue
			m=p.rng.choice(('g1','g1','g2','g3','g3','g2','gr') if cz<z0+(z1-z0)*.4 else ('g1','g3','g3','g2','g1'))
			g=.06
			p.sheet(m,lambda u,t,cx=cx,cz=cz:(cx+((u-.5)-(t-.5))*(dx-g),y,cz+((u-.5)+(t-.5))*(dz-g)),2,2)
		z+=dz/2;k+=1
def lancet(p,x,z,w,h,e,y=.9,sub=2,t=.3,tracery=True,dx=1.0):
	"""Fenster mit Bleiglas, Stabwerk und Vierpass."""
	c=hole(x,z,w,h,e)
	p.each('lead',[box((x,4.4,(z+h)/2+w),(w+.4,.1,(h-z)/2+w+1),bevel=.03)],.3)
	diamonds(p,x,z,apex(w,h,e),w,3.6,dx,dx*1.65,c)
	p.fuse('stone',[tube(pts(x,z,w+.32,h,e,1.0),t*1.5)],0,.15)
	p.fuse('lead',[tube(pts(x,z,w-.12,h,e,1.4),t*.8)],0,.12)
	if sub>1:
		sw=w/sub
		sh=h-(.2 if tracery else -1.0)*w
		for i in range(sub):
			sx=x-w+sw*(2*i+1)
			p.fuse('lead',[tube(pts(sx,z,sw,sh-sw,.3,1.7),t*.55)],0,.1)
			if sw>1.2: quatrefoil(p,sx,1.8,sh-sw*1.05,sw*.5,'lead',.11)
		if tracery: quatrefoil(p,x,1.6,h+w*.42,w*.5,'lead',.17,'g2')
	p.each('pale',[box((x,.5,z-.35),(w+.75,1.5,.35),bevel=.12)],.14)
	cap(p,x,-.7,z-.02,w+.2,.55)

def banner(p,x,z,w,l,y=-.7):
	p.fuse('brass',[tube([(x-w-.6,y,z),(x+w+.6,y,z)],.17),ball((x-w-.7,y,z),.32),ball((x+w+.7,y,z),.32)],0,.1)
	def fn(u,t):
		q=(u-.5)*2; end=l-(1.3*(1-abs(q)))
		return (x+q*w*(1-.05*t),y-.25+.16*math.sin(u*9+t*2),z-t*end)
	p.sheet('banner',fn,17,14)
	for s in(-1,1): p.fuse('brass',[tube([(x+s*w*.86,y-.5,z-.2),(x+s*w*.83,y-.5,z-l+.9)],.07)],0,.06)
	c=z-l*.42
	p.fuse('brass',[tube([(x,y-.55,c+1.25),(x,y-.55,c-1.35)],.16),tube([(x-w*.55,y-.55,c),(x+w*.55,y-.55,c)],.16)]+[ball((x+a,y-.55,c+b),.27) for a,b in((0,1.3),(-w*.55,0),(w*.55,0),(0,-1.35))]+[ring((x,y-.5,c),(0,1,0),.5,.1)],.05,.08)
def saint(p,x,z,s=1.0,y=.2):
	q=lambda a,b,c:(x+a*s,y+b*s,z+c*s)
	p.fuse('statue',[cyl(q(0,0,0),q(0,0,3.6),.95*s,.6*s,.12),ball(q(0,0,3.5),(.95*s,.6*s,.6*s)),tube([q(-.85,0,3.5),q(-.8,-.6,2.6),q(-.1,-.8,2.8)],.27*s),tube([q(.85,0,3.5),q(.8,-.6,2.6),q(.1,-.8,2.8)],.27*s)],.18,.1)
	p.fuse('statue',[ball(q(0,-.1,4.5),(.52*s,.55*s,.62*s)),ball(q(0,.15,4.55),(.72*s,.6*s,.8*s))],.12,.08)
	p.fuse('brass',[tube([q(0,-.95,3.1),q(0,-.95,.3)],.13*s),tube([q(-.5,-.95,2.6),q(.5,-.95,2.6)],.12*s)],0,.07)
def canopy(p,x,z,w=1.2,h=2.6,y=-.3,mat='pale'):
	p.fuse(mat,[tube([(x-w,y,z),(x,y,z+h),(x+w,y,z)],.2),tube(pts(x,z-.6,w*.8,z,.3,y,6),.14)],0,.1)
	p.fuse('brass',[spike((x,y,z+h-.1),(x,y,z+h+1.5),.2),ball((x,y,z+h+.35),.26)],0,.08)
	for s in(-1,1): p.fuse('brass',[spike((x+s*w,y,z-.7),(x+s*w,y,z+1.4),.17)],0,.07)
def scroll(p,x,z,s,l,y):
	"""Zierband mit Ranken, wächst von der Angel x nach innen."""
	f=lambda a,b:(x+s*a*l,y,z+b*l)
	p.fuse('brass',[tube([f(0,0),f(.82,0)],[.3,.2]),spike(f(.78,0),f(1.05,0),.42)]+[tube([f(.1,k*.02),f(.2,k*.2),f(.1,k*.36),f(-.0,k*.3),f(.04,k*.22)],[.2,.17,.15,.13,.12]) for k in(-1,1)]+[tube([f(.3,0),f(.45,k*.15),f(.38,k*.24),f(.31,k*.18)],[.16,.14,.12,.1]) for k in(-1,1)],.05,.09)
	p.each('brass',[ball(f(a,0)[:1]+(y-.25,z),.2) for a in(.12,.4,.66)],.08)
def lion(p,x,z,y,r=.62):
	for i in range(9):
		a=TAU*i/9; p.each('brass',[ball((x+math.cos(a)*r,y+.1,z+math.sin(a)*r),r*.42)],.09)
	p.fuse('brass',[ball((x,y-.2,z),r*.85),ball((x,y-.65,z-r*.3),r*.45),ball((x-.24,y-.8,z+.16),.12).cut(),ball((x+.24,y-.8,z+.16),.12).cut()],.12,.07)
	p.fuse('brass',[ring((x,y-.7,z-r*1.7),(0,1,0),r*1.05,.16)],0,.08)
def leaves(p,v,w,z1,e,y=3.0):
	"""Zwei Torflügel, oben vom Bogen beschnitten."""
	c=hole(0,-1,w,z1,e)
	n=4 if v=='b' else 5
	bw=w/n
	for s in(-1,1):
		for i in range(n):
			x=s*(i+.5)*bw
			top=apex(w,z1,e)+.2
			p.fuse('door',[box((x,y+p.u(-.06,.06),top/2),(bw/2-.05,.45,top/2),bevel=.12),inv(c)],0,.13)
	p.each('brass',[box((0,y-.6,apex(w,z1,e)/2-.2),(.24,.3,apex(w,z1,e)/2-.4),bevel=.08)],.12)
	return c
def inv(q):
	return Prim(lambda P:-q.fn(P),q.lo,q.hi).cut()

# ---------------------------------------------------------------- Tore
def gate(v):
	p=Prop(101,rim=PAL[v]['rim'],height=27)
	w,h,e={'a':(6.1,10.6,.22),'b':(6.4,10.2,.45),'c':(6.0,10.6,.2)}[v]
	c=hole(0,-1,w,h,e)
	frame(p,v,'gate'); masonry(p,[c],*((3.3,6.4) if v=='b' else (2.7,5.0)))
	p.each('stone',[box((0,1.6,.18),(w+.6,2.2,.22),bevel=.08)],.15)
	# Laibung: drei gestaffelte Bögen
	p.fuse('pale',[tube(pts(0,0,w+.35,h,e,.6,14),.42)],0,.16)
	p.fuse('stone',[tube(pts(0,0,w-.15,h,e,1.6,14),.4)],0,.16)
	p.fuse('pale',[tube(pts(0,0,w+1.55,h,e,.3,14),.34)],0,.15)
	if v!='b':
		# Laubkranz zwischen den Bögen
		L=[V(q) for q in pts(0,h,w+.95,h,e,.25,26,False)]
		for i,q in enumerate(L[1:-1]):
			p.each('pale' if i%2 else 'statue',[ball(q,(.5,.35,.34),(0,(i*47)%180,0))],.1)
		if v=='c':
			for i in range(2,len(L)-2,5): p.each('brass',[ball(L[i]-V(0,.35,0),.3)],.09)
	for s in(-1,1):
		p.each('pale',[box((s*(w+.8),.2,h),(1.25,1.2,.32),bevel=.12),box((s*(w+.8),.2,1.1),(1.25,1.3,1.1),bevel=.18)],.14)
	if v=='b':
		# Tor füllt den ganzen Bogen: schlicht, zwei vergitterte Lichter
		leaves(p,v,w,h,e)
		for z,l in((2.6,4.6),(11.2,4.3)):
			for s in(-1,1): scroll(p,s*5.9,z,-s,l,2.1)
		for s in(-1,1):
			p.each('lead',[box((s*3.1,2.35,7.0),(1.35,.25,1.7),bevel=.1)],.12)
			p.each('g1' if s<0 else 'g3',[box((s*3.1,2.05,7.0),(1.1,.12,1.45),bevel=.05)],.12)
			p.fuse('iron',[tube([(s*3.1+k,1.85,5.5),(s*3.1+k,1.85,8.5)],.11) for k in(-.4,.4)]+[tube([(s*3.1-1.1,1.85,z),(s*3.1+1.1,1.85,z)],.11) for z in(6.4,7.6)],0,.08)
			lion(p,s*1.35,4.0,2.1,.6)
			# Laternen an der Laibung
			p.fuse('iron',[tube([(s*9.2,1.4,10.0),(s*9.2,-1.0,10.3),(s*9.2,-1.0,9.6)],.2)],0,.09)
			p.lantern(s*9.2,-1.0,5.6,1.05)
		p.fuse('pale',[box((0,-.2,apex(w,h,e)+.6),(1.0,1.2,1.3),bevel=.25,taper=.2)],0,.14)
		cap(p,0,-.9,apex(w,h,e)+1.8,.9,.8)
		cap(p,-4.6,-.1,h+6.0-.3,1.3,.6); cap(p,4.4,-.1,h+6.2-.3,1.2,.6)
		return p
	zt=10.9
	# Flügel mit flachem Bogen, darüber das Bogenfeld
	n=5;bw=w/n
	for s in(-1,1):
		for i in range(n):
			x=s*(i+.5)*bw; t=zt-.045*x*x
			p.each('door',[box((x,3.0+p.u(-.06,.06),t/2),(bw/2-.05,.45,t/2),bevel=.12)],.13)
		for z in(2.4,9.0): scroll(p,s*5.7,z,-s,4.5,2.15)
		lion(p,s*1.5,5.3 if v=='a' else 4.6,2.1)
		p.each('brass',[box((s*3,2.45,.5),(2.85,.2,.4),bevel=.08)],.1)
	p.each('brass',[box((0,2.3,zt/2),(.26,.3,zt/2),bevel=.08)],.12)
	p.each('brass',[ball((0,1.95,z),.2) for z in np.arange(1,zt,1.25)],.08)
	p.fuse('lead',[tube([(x,2.0,zt+.15-.045*x*x) for x in np.linspace(-w,w,15)],.38)],0,.14)
	p.each('brass',[ball((x,1.6,zt+.15-.045*x*x),.18) for x in np.linspace(-w+.8,w-.8,11)],.08)
	c0=V(0,1.9,zt+.4); R=apex(w,h,e)-zt-.55
	p.each('lead',[box((0,4.2,zt+3.5),(w,.1,4.2),bevel=.03)],.3)
	inner=hole(0,zt-1,w,h,e)
	if v=='a':
		# Fächerfenster
		diamonds(p,0,zt,zt+R,w,3.6,1.0,1.5,inner)
		n=9
		for i in range(n+1):
			a=math.pi*i/n; d=V(math.cos(a),0,math.sin(a)); r=min(R*.97,(w-.2)/max(abs(d[0]),.01)) if abs(d[0])>.75 else R*.97
			if 0<i<n: p.fuse('lead',[tube([c0+d*1.6,c0+d*r],.17)],0,.09)
		for i in range(n):
			a=math.pi*(i+.5)/n; d=V(math.cos(a),0,math.sin(a)); r=5.0
			p.fuse('lead',[ring(c0+d*r*.93,(0,1,0),.72,.13)],0,.08); p.each('g3',[ball(c0+d*r*.93+V(0,.8,0),(.62,.12,.62))],.1)
			p.fuse('lead',[tube([c0+d*2.0,c0+d*3.9],.08)],0,.07)
		p.fuse('lead',[ring(c0,(0,1,0),1.6,.24)],0,.1); quatrefoil(p,0,1.7,zt+.55+.5,.85,'lead',.12,'g1')
	else:
		# Bogenfeld mit der Uhr der dreizehn Stunden
		diamonds(p,0,zt,zt+R,w,3.6,1.1,1.8,inner)
		cc=V(0,1.3,zt+3.35); r=3.0
		p.each('g3',[cyl(cc+V(0,.5,0),cc+V(0,.1,0),r)],.14)
		p.fuse('brass',[ring(cc,(0,1,0),r,.34)],0,.12); p.fuse('lead',[ring(cc-V(0,.1,0),(0,1,0),r*.62,.09)],0,.08)
		for i in range(13):
			a=TAU*i/13; d=V(math.sin(a),0,math.cos(a))
			p.fuse('banner' if i==0 else 'lead',[tube([cc+d*r*.68-V(0,.12,0),cc+d*r*.88-V(0,.12,0)],.2 if i==0 else .14)],0,.07)
		p.fuse('lead',[spike(cc-V(0,.3,0),cc+V(-.35,-.3,2.5),.3),spike(cc-V(0,.3,0),cc+V(1.35,-.3,.9),.32),ball(cc-V(0,.35,0),.38)],0,.08)
		for i in range(12):
			a=math.pi*(i+.5)/12; d=V(math.cos(a),0,math.sin(a))
			if abs(d[0])<.97: p.fuse('lead',[tube([cc+d*r,cc+d*(r+2.6)],.13)],0,.08)
	# Kreuzblume
	z=apex(w,h,e)+1.3
	fm='brass' if v=='c' else 'pale'
	p.fuse(fm,[tube([(0,-.4,z-1.5),(0,-.5,z-.2)],[.5,.3]),ball((0,-.5,z-.95),(.75,.5,.3)),ball((0,-.55,z+.35),(.42,.35,.85))]+[tube([(0,-.5,z-.5),(s*.55,-.5,z+.05),(s*1.0,-.5,z-.05),(s*1.0,-.5,z-.4)],[.24,.28,.24,.16]) for s in(-1,1)],.08,.08)
	for s in(-1,1):
		x=s*9.15
		if v=='a':
			p.each('stone',[box((x,.2,1.9),(.95,1.0,1.9),bevel=.15)],.15); p.each('pale',[box((x,0,3.95),(1.15,1.2,.22),bevel=.08)],.11)
			saint(p,x,4.15,1.0,-.1); canopy(p,x,9.9,1.15,2.2,-.7); cap(p,x,-.9,4.05,.8,.3)
		else:
			p.fuse('brass',[tube([(x,1.0,7.6),(x,-1.0,7.0),(x,-1.0,7.9)],.22),cyl((x,-1.0,7.8),(x,-1.0,8.1),.9,1.0,.08)],0,.1)
			p.lantern(x,-1.0,8.1,1.05,'lamp','brass'); canopy(p,x,14.4,1.1,1.9,-.3)
		cap(p,s*4.9,-.1,apex(w,h,e)-1.35,1.2,.6)
	return p

# ---------------------------------------------------------------- Fenster
def window(v):
	p=Prop(102,rim=PAL[v]['rim'],height=27)
	frame(p,v)
	if v=='a':
		L=[(-6.9,4.3,1.75,10.6,.45),(0,4.3,2.75,12.0,.6),(6.9,4.3,1.75,10.6,.45)]
	elif v=='b':
		L=[(-4.7,4.6,2.7,11.4,.6),(4.7,4.6,2.7,11.4,.6)]
	else:
		L=[(-3.15,3.9,2.45,8.2,.35),(3.15,3.9,2.45,8.2,.35)]
	cuts=[hole(x,z,w+.2,h,e) for x,z,w,h,e in L]
	if v=='c':
		rr=3.55; rz=15.2
		q=Prim(lambda P:np.maximum(np.hypot(P[:,0],P[:,2]-rz)-rr-.2,np.abs(P[:,1]-3)-9),(-rr,-6,rz-rr),(rr,12,rz+rr)); q.inside=lambda a,b,m=0:math.hypot(a,b-rz)-rr-.2<m; cuts.append(q)
	masonry(p,cuts,*((3.3,6.4) if v=='b' else (2.7,5.0)),z0=2.2)
	for q in L: lancet(p,*q,sub=2,dx=.95 if v!='b' else 1.25,t=.3 if v!='b' else .34)
	for x,z,w,h,e in L:
		# Überfangbogen mit Spitze
		p.fuse('pale',[tube(pts(x,h-.3,w+1.0,h,e,.2,10),.3)],0,.14)
		t=apex(w+1.0,h,e)
		if v!='b': p.fuse('pale',[spike((x,-.2,t-.2),(x,-.2,min(t+1.5,H-.8)),.35),ball((x,-.2,t+.35),.34)],0,.1)
		cap(p,x,-.1,t-.1,.7,.5)
	if v=='a':
		for x in(-4.05,4.05):
			p.each('pale',[cyl((x,-.1,2.6),(x,-.1,11.4),.42),cyl((x,-.1,11.3),(x,-.1,12.2),.45,.85,.1,8),cyl((x,-.1,2.2),(x,-.1,3.4),.8,.6,.1,8)],.12)
		for x,w in((-6.9,2.2),(0,3.1),(6.9,2.2)):
			for k in((-1,1) if w<3 else (-1.75,0,1.75)): quatrefoil(p,x+k*(1.02 if w<3 else 1.1),.55,3.0,.62,'pale',.12)
		for s in(-1,1): banner(p,s*8.6,18.6,1.35,5.6)
	elif v=='b':
		p.each('stone',[box((0,.6,9.2),(.95,1.4,7),bevel=.2)],.2); p.each('pale',[box((0,.3,16.0),(1.25,1.6,.3),bevel=.12)],.13); cap(p,0,-.7,16.3,1.0)
		banner(p,0,15.3,1.25,7.2,-1.2)
	else:
		c=V(0,1.0,rz)
		p.each('lead',[cyl(c+V(0,3.6,0),c+V(0,3.4,0),rr+.3)],.2); diamonds(p,0,rz-rr,rz+rr,rr,3.9,.95,1.5,cuts[-1])
		p.fuse('pale',[ring(c-V(0,.6,0),(0,1,0),rr+.6,.42)],0,.15); p.fuse('stone',[ring(c,(0,1,0),rr+.05,.38)],0,.14)
		p.fuse('lead',[ring(c+V(0,.5,0),(0,1,0),1.05,.2)]+[ring(c+V(0,.5,0)+V(math.sin(TAU*i/13),0,math.cos(TAU*i/13))*2.75,(0,1,0),.6,.13) for i in range(13)]+[tube([c+V(0,.5,0)+V(math.sin(TAU*(i+.5)/13),0,math.cos(TAU*(i+.5)/13))*q for q in(1.05,rr-.2)],.1) for i in range(13)],0,.09)
		for i in range(13): p.each('g3' if i else 'gr',[ball(c+V(0,1.3,0)+V(math.sin(TAU*i/13),0,math.cos(TAU*i/13))*2.75,(.52,.1,.52))],.1)
		p.each('g3',[ball(c+V(0,1.2,0),(1.0,.12,1.0))],.12); p.fuse('brass',[ball(c-V(0,.05,0),.42)],0,.09)
		cap(p,0,-.2,rz+rr+.75,1.4,.6)
		for s in(-1,1): banner(p,s*8.4,18.4,1.5,9.2)
		for x in(-6.9,-3.4,0,3.4,6.9): quatrefoil(p,x,.5,2.75,.55,'brass' if x==0 else 'pale',.12)
	return p

# ---------------------------------------------------------------- Der trauernde Engel
def wing(p,s,k,long,spread,mat='statue',lift=3.0):
	"""Schwinge: Bug steigt vom Rücken auf, Federn in drei Lagen fallen davon herab."""
	top=[k,k+V(s*.9,-.1,lift*.75),k+V(s*2.4,-.1,lift),k+V(s*4.0,0,lift*.8)]
	at=lambda q:top[min(2,int(q*3))]+(top[min(2,int(q*3))+1]-top[min(2,int(q*3))])*(q*3-min(2,int(q*3)))
	for n,L0,r,y0 in((9,long,.62,.7),(8,long*.62,.6,.3),(7,long*.34,.55,-.1)):
		for i in range(n):
			q=i/(n-1); a=math.radians(spread[0]+(spread[1]-spread[0])*q); L=L0*(.72+.28*math.sin(math.pi*min(1,q+.25)))
			b=at(q)+V(0,y0,0); d=V(s*math.cos(a),0,math.sin(a)); e=b+d*L; m=b+d*L*.55+V(s*.35,-.15,.1)
			p.each(mat,[tube([b,m,e],[.42,r,.22],((0,1,0),.4))],.11)
	p.fuse(mat,[tube(top,[.65,.75,.7,.45])],0,.12)
def angel(v):
	p=Prop(103,rim=PAL[v]['rim'],height=27)
	frame(p,v)
	w,h,e=(7.5,9.6,.16) if v!='b' else (6.6,9.4,.45)
	c=hole(0,2.2,w,h,e)
	masonry(p,[c],*((3.3,6.4) if v=='b' else (2.7,5.0)),z0=2.2)
	# Rückwand der Nische
	z=2;r=0
	while z<19:
		x=-9-(r%2)*1.8
		while x<9:
			p.each('dark',[box((x+1.8,5.4,z+1.1),(1.74,.4,1.04),bevel=.12)],.24); x+=3.6
		z+=2.2;r+=1
	p.fuse('pale',[tube(pts(0,2.4,w+.35,h,e,.5,14),.42)],0,.16); p.fuse('stone',[tube(pts(0,2.4,w-.2,h,e,1.4,14),.36)],0,.15)
	p.fuse('pale',[tube(pts(0,h-.4,w+1.45,h,e,.2,14),.32)],0,.15)
	if v!='b': cusps(p,0,w-.3,h,e,1.3,9,.95,'pale')
	for s in(-1,1): 
		p.each('pale',[box((s*(w+.6),.2,h-.2),(1.15,1.2,.3),bevel=.1)],.13)
		if v!='b': 
			p.each('pale',[cyl((s*(w+.6),-.2,2.3),(s*(w+.6),-.2,h-.5),.42)],.12)
			quatrefoil(p,s*8.6,.7,16.6,.95,'pale',.15)
	t=apex(w+1.45,h,e); cap(p,0,-.2,min(t+.1,H-1),1.2,.6); cap(p,-5.4,-.1,h+6.1 if v!='b' else h+7,1.1,.6); cap(p,5.2,-.1,h+6.3 if v!='b' else h+7.2,1.2,.6)
	# Sockel
	p.each('stone',[box((0,1.2,2.4),(5.2,2.2,1.5),bevel=.2)],.18); p.each('pale',[box((0,1.0,4.0),(5.7,2.6,.3),bevel=.12),box((0,1.0,.9),(5.7,2.6,.4),bevel=.12)],.15)
	for x in(-3.4,0,3.4): p.fuse('pale',[tube(pts(x,1.4,1.25,2.5,.25,-1.05,6),.16)],0,.1)
	z=4.3
	if v=='b':
		# stehend, Flügel angelegt, Gesicht in den Händen
		for s in(-1,1): wing(p,s,V(s*1.1,1.7,z+7.6),7.6,(-88,-66),lift=2.6)
		folds=[tube([(math.sin(a)*1.2,.9-math.cos(a)*1.2,z+6.2),(math.sin(a)*2.0,.8-math.cos(a)*2.1,z+3),(math.sin(a)*3.2,.7-math.cos(a)*2.9,z+.1)],[.22,.36,.5]) for a in np.linspace(-1.4,1.4,7)]
		p.fuse('statue',[cyl((0,.9,z),(0,.9,z+6.4),2.7,1.4,.3),*folds],.12,.12)
		p.fuse('statue',[tube([(0,.9,z+5.6),(0,.7,z+8.8)],[1.5,1.6]),ball((0,.8,z+9.2),(2.0,1.0,.9))],.4,.14)
		p.fuse('statue',[ball((0,-.3,z+10.9),(1.15,1.2,1.35)),ball((0,.4,z+11.3),(1.45,1.3,1.4)),ball((0,1.3,z+11.6),(.8,.8,.8))],.2,.11)
		for k in range(7):
			a=-1.15+k*2.3/6; p.fuse('statue',[tube([(0,-.55,z+12.6),(math.sin(a)*1.25,-.5,z+12.0),(math.sin(a)*1.75,-.1,z+10.6),(math.sin(a)*1.6,.1,z+9.2)],[.16,.3,.32,.16])],0,.08)
		for s in(-1,1): p.fuse('statue',[tube([(s*1.8,.6,z+9.2),(s*2.2,-1.2,z+7.4),(s*.75,-1.7,z+10.3)],[.72,.62,.42]),ball((s*.62,-1.6,z+10.9),(.5,.35,.7))],.25,.11)
		p.fuse('statue',[tube([(-1.4,-.6,z+6.3),(0,-.95,z+6.0),(1.4,-.6,z+6.3)],.28)],0,.1)
	else:
		for s in(-1,1): wing(p,s,V(s*1.0+(.6 if s>0 else -.2),1.7,z+6.6),7.4,(-84,-52),lift=3.4 if s>0 else 3.0)
		# sitzend, nach links gebeugt
		y=.2
		p.fuse('statue',[ball((1.2,y+.6,z+1.9),(2.3,1.7,1.8)),tube([(1.0,y,z+2.3),(-2.6,y-1.4,z+3.7)],[1.5,1.15]),tube([(1.4,y+.6,z+2.3),(-1.5,y-.4,z+3.6)],[1.5,1.1]),tube([(-2.6,y-1.4,z+3.6),(-2.7,y-1.4,z+.3)],[1.1,1.25]),tube([(-1.5,y-.6,z+3.4),(-1.2,y-1.0,z+.3)],[1.0,1.3])],.5,.15)
		# Gewandfalten fließen vom Knie zum Sockel
		for i in range(8):
			q=i/7; a=V(-2.9+3.6*q,y-2.1+.6*q,z+4.0-1.4*q); b=V(-3.6+8.2*q,y-2.0+.5*q,z+.25)
			p.fuse('statue',[tube([a,a+(b-a)*.5+V(.35,-.25,-.35),b],[.3,.42,.5])],0,.11)
		p.fuse('statue',[tube([(4.9,y-1.2,z+.2),(2.8,y-1.6,z+.35),(-3.8,y-2.0,z+.2)],[.35,.55,.5])],0,.12)
		p.fuse('statue',[tube([(1.3,y+.6,z+2.6),(.9,y+.5,z+5.2),(-.1,y+.1,z+7.0)],[1.55,1.35,1.4]),ball((-.1,y+.1,z+7.3),(1.7,1.1,.85),(0,14,0))],.4,.14)
		p.fuse('statue',[tube([(-.1,y-.6,z+3.6),(1.0,y-1.0,z+4.1),(2.5,y-.5,z+4.0)],.24)],0,.1)
		hx,hz=-1.55,z+8.9
		p.fuse('statue',[ball((hx,y-.5,hz),(1.15,1.15,1.35),(0,-22,0)),ball((hx+.45,y+.1,hz+.45),(1.35,1.25,1.25),(0,-22,0)),ball((hx+1.6,y+.4,hz+.9),(.75,.7,.7))],.15,.1)
		for k in range(4): p.fuse('statue',[tube([(hx-.6+k*.35,y-1.2+.1*k,hz+1.2-.05*k),(hx+.4+k*.3,y-1.15,hz+.9-.2*k),(hx+1.4,y-.4,hz+.8)],.17)],0,.08)
		p.fuse('statue',[tube([(-1.4,y-.3,z+7.0),(-3.0,y-1.8,z+4.9),(-2.5,y-1.9,z+7.6)],[.75,.62,.4]),ball((-2.35,y-1.75,z+8.4),(.5,.4,.8),(0,14,0))],.25,.11)
		p.fuse('statue',[tube([(1.1,y-.7,z+6.9),(-.7,y-2.0,z+4.8),(-1.2,y-2.0,z+7.4)],[.75,.62,.4]),ball((-1.35,y-1.9,z+8.2),(.5,.4,.8),(0,-10,0))],.25,.11)
		if v=='c':
			p.fuse('brass',[ring((hx+.3,y+.9,hz+.6),(0,1,0),2.5,.17)]+[spike((hx+.3+math.sin(a)*2.6,y+.9,hz+.6+math.cos(a)*2.6),(hx+.3+math.sin(a)*3.4,y+.9,hz+.6+math.cos(a)*3.4),.16) for a in np.arange(13)*TAU/13],0,.08)
			for x,hs in((-4.5,(1.2,2.0)),(4.9,(1.7,1.0))): p.candles(x,-1.0,z,hs,.95)
	cap(p,-4.4 if v!='c' else -2.6,-1.3,z,1.0,.7); cap(p,4.2 if v!='c' else 3.2,-1.3,z,1.3,.7)
	return p

def tile(job):
	v,name=job; setpal(v)
	p={'gate':gate,'window':window,'angel':angel}[name](v)
	s=724/W/forge.DENSITY
	print(name,flush=True)
	return p.image(s,181,(H+TOP)*s,0)
def save(im,name):
	im=Image.fromarray(im)
	try:
		import imagequant
		im=imagequant.quantize_pil_image(im,dithering_level=.4,max_colors=256,min_quality=0,max_quality=98)
	except ImportError: pass
	im.save(OUT/f'{name}.png')
if __name__=='__main__':
	v=(sys.argv[1:] or ['c'])[0]
	with Pool(3) as pool: ims=pool.map(tile,[(v,n) for n in('gate','window','angel')],1)
	cut=round(TOP*724/W)
	im=np.hstack(ims); body=im[cut:]
	a=body[...,3:].astype(np.float32)/255; col=body[...,:3]*a+np.array([12,9,24])*(1-a)
	# Das Spiel zeigt die Felder quadratisch abgelegt und staucht sie beim Zeichnen auf die Wandhöhe.
	save(np.hstack([cv2.resize(col[:,k*724:k*724+724].round().astype(np.uint8),(724,724),interpolation=cv2.INTER_CUBIC) for k in range(3)]),'wall')
	save(im[:cut],'crown')
