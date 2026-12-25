shader_type canvas_item;
render_mode unshaded;
// Nachtluft in harten Flächen: Nebelbänke mit geraden Kanten, klare Mondstrahlen, gestufter Bildrand.
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform vec2 origin;
uniform float zoom = 1.0;
uniform bool moon = true;
uniform bool mist = true;
// Raummitte und halbe Größe in Weltpixeln (y gestaucht), damit der Nebel vor allem neben dem Spielfeld liegt.
uniform vec4 room = vec4(800.0, 520.0, 800.0, 520.0);
uniform vec3 haze : source_color = vec3(0.36, 0.47, 0.74);
uniform vec3 shade : source_color = vec3(0.07, 0.06, 0.19);
float hash(vec2 p){
 vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
// Rauschen auf Dreiecken: Die Höhenlinien sind gerade Strecken, also kantige Formen statt Wolken.
float facet(vec2 p){
 vec2 i=floor(p), f=fract(p);
 float b=hash(i+vec2(1,0)), c=hash(i+vec2(0,1));
 return f.x+f.y<1. ? hash(i)*(1.-f.x-f.y)+b*f.x+c*f.y : hash(i+vec2(1))*(f.x+f.y-1.)+b*(1.-f.y)+c*(1.-f.x);
}
float cut(float edge,float v){
 float w=fwidth(v)*.75+1e-5;
 return smoothstep(edge-w,edge+w,v);
}
void fragment(){
 vec2 uv=SCREEN_UV;
 vec2 p=(uv/SCREEN_PIXEL_SIZE-origin)/zoom;
 vec3 col=textureLod(screen,uv,0.).rgb;
 float t=TIME;
 float l=max(max(col.r,col.g),col.b);
 float calm=1.-smoothstep(.45,.85,l);
 if(moon){
  float ray=p.x+p.y*.47+4.*sin(t*.19);
  float strip=hash(vec2(floor(ray/210.),3.));
  float inside=abs(fract(ray/210.)-.5)*2.;
  float beam=step(.62,strip)*(1.-cut(.34+.3*fract(strip*7.),inside));
  float core=step(.62,strip)*(1.-cut(.14,inside));
  float fall=1.-cut(.55,uv.y+.12*strip)*.5;
  col+=vec3(.055,.085,.16)*(beam*.62+core*.38)*fall*calm*(.85+.15*sin(t*.5+strip*20.));
 }
 if(mist){
  vec2 q=p*vec2(.0034,.0105);
  float f=facet(q+vec2(-.075*t,.012*t))*.7+facet(q*2.3+vec2(-.12*t,4.))*.3;
  vec2 d=(abs(p-room.xy)-room.zw)/vec2(260.,170.);
  float outer=clamp(max(d.x,d.y)+.40,0.,1.);
  float v=f*.60+outer*.44;
  float k=cut(.62,v)*.20+cut(.74,v)*.20+cut(.86,v)*.22;
  k*=mix(.5,1.,outer);
  col=mix(col,haze*(.62+.38*cut(.86,v)),k*calm);
 }
 vec2 e=(uv-.5)*vec2(1.02,1.1);
 float r=length(e)+(facet(uv*vec2(9.,6.))-.5)*.07;
 float edge=cut(.52,r)*.20+cut(.60,r)*.24+cut(.68,r)*.26;
 col=mix(col,col*shade*2.2+shade*.12,edge);
 COLOR=vec4(col,1.);
}
