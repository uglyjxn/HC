shader_type canvas_item;
render_mode unshaded, blend_mix;
// Färbt die Tonwerte aus tools/effects/render.py ein. Rot = Tonwert, Grün = Tusche, Alpha = Deckung.
uniform vec4 deep : source_color;
uniform vec4 mid : source_color;
uniform vec4 pale : source_color;
const vec3 INK = vec3(0.035,0.025,0.06);

void fragment() {
	vec4 t = texture(TEXTURE,UV);
	vec3 c = mix(deep.rgb*0.6,deep.rgb,smoothstep(0.0,0.3,t.r));
	c = mix(c,mid.rgb,smoothstep(0.34,0.6,t.r));
	c = mix(c,pale.rgb,smoothstep(0.66,0.96,t.r));
	COLOR = vec4(mix(c,INK,t.g),t.a*COLOR.a);
}
