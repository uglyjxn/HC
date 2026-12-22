"""Rendert das Pflaster von Altstadt und Laternenhof nach assets/hub/floor.png (1254 x 1254, kachelbar).

python tools/court/floors.py [a|b|c] [Zieldatei]
Ohne Angabe b, die Fassung im Spiel. a = Werktreu (Reihenpflaster), b = Domplatten (große Platten), c = Schuppenpflaster mit Messingsternen.
Kamera genau von oben. CourtFloor dreht die Kachel im Spiel um 45 Grad, das Licht ist dagegen vorgedreht.
Braucht: numpy numba scikit-image opencv-python-headless pillow imagequant
"""
import math, sys, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/props'),str(ROOT/'tools/bestiary')]
import forge
forge.GROUND,forge.UP=1.0,.0001
forge.VIEW=forge.unit((0,-.0001,1.0)).astype('float32')
forge.LIGHT=forge.unit((-.62,.12,.72)).astype('float32')
forge.RIM=forge.unit((.80,-.20,.22)).astype('float32')
from kit import *
from PIL import Image
N,L=1254,48.0          # Bildpunkte und Einheiten je Kachel
M=5.0                  # Überlappung, in der die Ränder ineinander laufen
S=N/L
def mats(blue,teal,violet,grit,gold='2a1210 5a3416 94641e c8923a eac070 fff0c0'):
	kit={'blau':blue,'petrol':teal,'violett':violet}
	for k,v in kit.items(): MATS[k]=(v,.42,.24,1.25,0,0)
	MATS['grund']=(grit,.9,.5,1.4,0,0)
	MATS['nass']=('0a1626 14283e 1d3c56 2c5874 4c86a0 88c0d0',.3,.3,3.4,0,0)
	MATS['messing']=(gold,.3,.4,.8,1.0,0)
PAL={
 'a':('0b0e1c 1b2334 2c384c 40506a 5e7492 93a8c0','0a121a 1a2a36 293f4c 3a585e 587e80 8cb4ac','100c1a 271f38 3b314c 514562 706384 a096b0','07070f 0d0d18 141422 1c1b2c 262438 343048'),
 'b':('0c0d1c 1e2034 31344c 474b66 666c8a 9aa2bc','0b111c 1b2838 2b3e50 405a6c 5f8090 94b4c0','100c1a 281f38 3c314c 524562 726384 a294b0','07070f 0d0c18 151324 1e1a30 28243e 38324e'),
 'c':('0d0c1c 211e34 35304c 4c4666 6c668a 9e9abc','0b101c 1c2a38 2d4350 435f68 638888 98bcb4','140c1a 30203a 4a3450 644a66 886a86 b89cb0','08060f 100c18 1a1424 241c30 30263e 40344e'),
}
class Pave:
	def __init__(self,v,seed):
		mats(*PAL[v]); self.p=Prop(seed,rim='6a86b8',height=6); self.r=random.Random(seed)
		self.p.each('grund',[box((M/2,M/2,-.35),(L/2+M,L/2+M,.3),bevel=.05)],.4)
	def put(self,mat,x,y,reach,make,res=.2,k=0):
		"""x, y in 0..L. Zeichnet das Teil auch auf der Gegenseite."""
		for ox in(-L,0,L):
			for oy in(-L,0,L):
				a,b=x%L+ox,y%L+oy
				if -reach<a<L+M+reach and -reach<b<L+M+reach: self.p.fuse(mat,make(a-L/2,b-L/2),k,res)
	def stone(self,x,y,a,b,rot=0,mat=None,h=.5,crack=True,snow=.16,wet=.022):
		r=self.r; t=(r.uniform(-1.6,1.6),r.uniform(-1.6,1.6)); z=r.uniform(-.06,.06); q=r.random()
		mat=mat or r.choice(('blau','blau','petrol','petrol','violett'))
		reach=math.hypot(a,b)+.6
		if q<wet: mat='nass'
		self.put(mat,x,y,reach,lambda X,Y:[box((X,Y,z),(a,b,h),(*t,rot),min(a,b)*.3)])
		c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot)); at=lambda X,Y,u,v,w:(X+u*c-v*s,Y+u*s+v*c,w)
		if q>.86 and crack:
			e=[r.uniform(-.35,.35) for _ in range(3)]
			self.put('grund',x,y,reach,lambda X,Y:[tube([at(X,Y,-a*.7,b*e[0],h),at(X,Y,-a*.15,b*e[1],h+.02),at(X,Y,a*.35,b*e[2],h),at(X,Y,a*.6,b*.9*(1 if e[0]>0 else -1),h)],[.05,.1,.08,.04])],.09)
		elif q<wet+snow:
			# Schnee in der Fuge am oberen Rand (oben am Bildschirm heißt hier: links oben in der Kachel)
			w=r.uniform(.35,.75); o=r.uniform(-.2,.2)
			self.put('snow',x,y,reach,lambda X,Y:[ball(at(X,Y,a*(o-w*.5),b*1.0,h*.7),(a*w*.45,.22,.22),(0,0,rot)),ball(at(X,Y,a*(o+w*.2),b*1.02,h*.7),(a*w*.55,.3,.26),(0,0,rot))],.12,.2)
		elif q>.80: 
			self.put('moss',x,y,reach,lambda X,Y:[ball(at(X,Y,a*.8,-b*1.0,h*.6),(.6,.24,.2),(0,0,rot)),ball(at(X,Y,a*.45,-b*1.05,h*.6),(.42,.2,.18),(0,0,rot))],.12,.2)
	def star(self,x,y,R,ringed=True,rot=45):
		def mk(X,Y):
			out=[]
			for i in range(8):
				a=math.radians(rot+45*i); l=R if i%2==0 else R*.55
				out.append(spike((X,Y,.42),(X+math.cos(a)*l,Y+math.sin(a)*l,.42),R*.2 if i%2==0 else R*.15))
			return out+[ball((X,Y,.42),(R*.26,R*.26,.2))]
		self.put('violett',x,y,R*1.4,lambda X,Y:[cyl((X,Y,-.3),(X,Y,.38),R*1.18,R*1.12,.1)],.14)
		self.put('messing',x,y,R*1.4,mk,.09)
		if ringed: self.put('messing',x,y,R*1.4,lambda X,Y:[ring((X,Y,.36),(0,0,1),R*1.06,.13)],.09)
	def image(self):
		n=N+round(M*S)
		self.p.fig.scale=S/forge.DENSITY
		# Mitte des Bildes liegt bei x=L/2+M/2; der Boden läuft nach oben ins Positive.
		for q in self.p.fig.parts: q['v']=q['v']-np.array([M/2,0,0])
		im=forge.render(self.p.fig,self.p.pal,dict(rot={}),0,n/4,(L/2+M)*S/2,L/2*S/2)
		im=im[:n,:n].astype(np.float32); a=im[...,3:]/255
		im=im[...,:3]*a+np.array([9,8,18])*(1-a)
		# Kachel: der Überstand blendet auf die Gegenseite über
		m=im.shape[1]-N; w=np.linspace(0,1,m)[None,:,None]
		im[:,:m]=im[:,N:N+m]*(1-w)+im[:,:m]*w; im=im[:,:N]
		m=im.shape[0]-N; w=np.linspace(0,1,m)[:,None,None]
		im[:m]=im[N:N+m]*(1-w)+im[:m]*w
		return im[:N].round().clip(0,255).astype(np.uint8)
def cuts(r,lo,hi,off):
	"""Zerlegt eine Reihe in Steine unterschiedlicher Länge."""
	x,out=0,[]
	while x<L-.01:
		w=min(r.uniform(lo,hi),L-x)
		if L-x-w<lo: w=L-x if L-x<hi*1.15 else (L-x)/2
		out.append((x+off,w)); x+=w
	return out
def rows():
	"""Reihenpflaster wie das Original: neunzehn Reihen im Verband."""
	f=Pave('a',61); n=19; h=L/n
	for i in range(n):
		for x,w in cuts(f.r,3.2,5.4,f.r.uniform(0,4)): f.stone(x+w/2,(i+.5)*h,w/2-.13,h/2-.13,f.r.uniform(-1.2,1.2))
	return f
def slabs():
	"""Große Platten, dazwischen schmale Läuferreihen aus Kleinpflaster."""
	f=Pave('b',62); y=0
	for k,h in enumerate((6.4,6.4,3.2,6.4,6.4,3.2,6.4,6.4,3.2)):
		small=h<4
		for x,w in cuts(f.r,2.8,3.8,f.r.uniform(0,3)) if small else cuts(f.r,6.5,10.5,f.r.uniform(0,6)):
			if small: f.stone(x+w/2,y+h/2,w/2-.13,h/2-.16,f.r.uniform(-1.5,1.5),'violett' if f.r.random()<.7 else 'blau',snow=.1)
			else:
				f.stone(x+w/2,y+h/2,w/2-.15,h/2-.15,f.r.uniform(-.4,.4),snow=.12,wet=.03)
		y+=h
	return f
def scales():
	"""Schuppenpflaster: Bögen aus Kopfsteinen, im Scheitelpunkt jeder Schuppe ein Messingstern."""
	f=Pave('c',63); W=L*math.sqrt(.5); R=W/2; T=2.42
	# Bildschirmrichtungen in der Kachel: rechts = (1,1)/√2, unten = (1,-1)/√2 (Kachel-y zeigt nach oben)
	ex,ey=V(1,1)/math.sqrt(2),V(1,-1)/math.sqrt(2)
	laid=[]
	for i,j in((0,0),(1,0),(0,1),(1,1)):
		c=V(i*W+(j%2)*W/2,j*W/2)
		front=[c+V(s*W/2,W/2) for s in(-1,1)]+[c+V(0,W)]
		for k in range(6):
			q=R-T*(k+.5)
			if q<2.6: break
			n=max(5,round(math.tau*q/(T*1.45))); o=f.r.random()
			for m in range(n):
				a=math.tau*(m+o)/n; at=c+V(math.cos(a),math.sin(a))*q
				if any(np.hypot(*(at-g))<R+.05 for g in front): continue
				g=ex*at[0]+ey*at[1]; t=ex*-math.sin(a)+ey*math.cos(a)
				f.stone(g[0],g[1],math.pi*q/n-.13,T/2-.13,math.degrees(math.atan2(t[1],t[0])),('violett','blau','petrol','violett','blau','petrol')[k] if f.r.random()<.62 else None,snow=.13); laid.append((g[0],g[1],math.hypot(math.pi*q/n,T/2)))
		g=ex*c[0]+ey*c[1]; f.star(g[0],g[1],1.95); laid.append((g[0],g[1],2.6))
	# Zwickel mit kleinen Kieseln füllen
	P=np.array(laid)
	for _ in range(9000):
		x,y=f.r.uniform(0,L),f.r.uniform(0,L)
		d=np.abs(P[:,:2]-(x,y)); d=np.hypot(*np.minimum(d,L-d).T)-P[:,2]*.86
		b=min(d.min(),.85)
		if b>.42: f.stone(x,y,b,b*.85,f.r.uniform(0,90),snow=0,crack=False,wet=0,h=.42); P=np.vstack([P,(x,y,b*1.25)])
	return f
def save(im,path):
	im=Image.fromarray(im)
	try:
		import imagequant
		im=imagequant.quantize_pil_image(im,dithering_level=.4,max_colors=256,min_quality=0,max_quality=98)
	except ImportError: pass
	im.save(path)
if __name__=='__main__':
	v=(sys.argv[1:] or ['b'])[0]
	save({'a':rows,'b':slabs,'c':scales}[v]().image(),sys.argv[2] if len(sys.argv)>2 else ROOT/'assets/hub/floor.png')
