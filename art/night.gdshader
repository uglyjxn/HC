shader_type canvas_item;
render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform vec2 origin;
uniform float zoom = 1.0;
uniform bool moon = true;
uniform bool mist = true;
float hash(vec2 p){
 vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
float noise(vec2 p){
 vec2 a=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),f.x),f.y);
}
void fragment(){
 vec2 uv=SCREEN_UV;
 vec2 p=(uv/SCREEN_PIXEL_SIZE-origin)/zoom;
 vec3 col=textureLod(screen,uv,0.).rgb;
 float t=TIME;
 float l=max(max(col.r,col.g),col.b);
 if(moon){
  float v=smoothstep(.22,.74,length((uv-.5)*vec2(.96,1.12)));
  float ray=p.x+p.y*.47+5.*sin(t*.19);
  float mask=smoothstep(.30,.75,noise(vec2(ray*.007,t*.03)))*(.26+.74*noise(vec2(ray*.032,.21)));
  float beams=mask*(.3+.7*(1.-uv.y));
  col*=mix(vec3(.81,.88,1.01),vec3(1.05,1.,.98),smoothstep(.34,.89,l));
  col+=vec3(.124,.209,.242)*beams*(1.-l);
  col*=1.-v*.34;
  col+=vec3(.046,.098,.119)*max(0.,1.-length((p-vec2(765,497))/vec2(460,380)))*(1.-l);
 }
 if(mist){
  vec2 q=p*vec2(.0031,.011);
  float f=noise(q+vec2(-.11*t,.034*t))*.62+noise(q*2.31+vec2(-.18*t,-.04*t))*.26+noise(q*4.3-t*.18)*.12;
  float outer=smoothstep(660.,905.,abs(p.x-800.))+smoothstep(811.,1100.,p.y);
  float density=smoothstep(.43,.88,f)*(.19+.26*outer);
  col=mix(col,vec3(.42,.55,.69),density*(1.-smoothstep(.13,.5,l)));
 }
 COLOR=vec4(col,1.);
}
