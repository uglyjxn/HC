shader_type canvas_item;

// Kanalwasser in harten Farbstufen. UV.x läuft entlang der Rinne in Weltpixeln, UV.y quer (0 bis 1).
uniform float level : hint_range(0.0, 1.0) = 0.0;
// Ganze Halle statt Rinne: kein Ufer, UV in Weltpixeln, level blendet ein.
uniform bool broad = false;
// Gemalte Räume bringen ihre Sohle mit, dort bleibt neben dem Wasser alles durchsichtig.
uniform bool clear = false;
uniform float rage : hint_range(0.0, 1.0) = 0.0;

varying vec2 at;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	// Polygon2D teilt durch die Größe von floor.png.
	at = UV * 1024.0;
}

void fragment() {
	float run = TIME * mix(70.0, 620.0, rage);
	vec2 flow = broad ? vec2(at.x - run * 0.25, at.y + 18.0 * sin(TIME + at.x / 120.0)) / 85.0 : vec2((at.x - run) / 95.0, at.y * 4.0);
	float n = noise(flow) * 0.6 + noise(flow * vec2(2.3, 2.6) + 7.0) * 0.4;
	// Steine der Sohle, dunkel und nass.
	vec3 bed = texture(TEXTURE, vec2(at.x, at.y * 170.0) / 420.0).rgb * vec3(0.26, 0.42, 0.46);
	float side = broad ? 0.0 : abs(at.y - 0.5) * 2.0;
	bed *= 1.0 - 0.45 * smoothstep(0.6, 1.0, side);
	float reach = mix(0.42, 1.12, level) + (n - 0.5) * 0.22;
	vec3 deep = vec3(0.02, 0.17, 0.22);
	vec3 mid = mix(vec3(0.05, 0.36, 0.38), vec3(0.05, 0.50, 0.52), rage);
	vec3 lit = vec3(0.24, 0.80, 0.74);
	vec3 water = mix(deep, mid, step(0.44, n));
	water = mix(water, lit, step(mix(0.72, 0.62, rage), n));
	water = mix(water, vec3(0.86, 1.0, 0.95), step(mix(0.84, 0.74, rage), n));
	float foam = step(reach - 0.10 - 0.06 * rage, side);
	water = mix(water, vec3(0.72, 0.98, 0.90), foam * (0.55 + 0.45 * level));
	COLOR = broad ? vec4(water, level * 0.88) : clear ? vec4(water, step(side, reach) * mix(0.78, 0.94, level)) : vec4(mix(bed, water, step(side, reach)), 1.0);
}
