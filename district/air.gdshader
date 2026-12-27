shader_type canvas_item;
// Wetter über dem Raum: Nebel in zwei Tiefen, Mondstrahlen und weiche Flocken oder Staub in fünf Ebenen.
// Alles hängt an der Welt und verschiebt sich je Ebene etwas anders, wenn die Kamera läuft.
render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D noise : repeat_enable, filter_linear;
// Farbe des Lichts am Boden, färbt Nebel und Flocken.
uniform sampler2D lights : repeat_disable, filter_linear;
uniform vec4 lights_box = vec4(0.0, 0.0, 1.0, 1.0);
// Linke obere Bildecke in der gestauchten Welt und Bildgröße, beides in Bildpunkten bei 1280 x 720.
uniform vec2 corner;
uniform vec2 view = vec2(1280.0, 720.0);
uniform float clock = 0.0;
// Vom Wind zurückgelegter Weg und seine Stärke gerade (0 bis 1).
uniform float blown = 0.0;
uniform float gust = 0.0;
uniform vec3 fog_tint : source_color = vec3(0.42, 0.55, 0.72);
uniform float fog = 0.5;
uniform float beams = 0.0;
uniform vec3 fleck_tint : source_color = vec3(0.9, 0.95, 1.0);
uniform float flecks = 1.0;
// 1 fällt wie Schnee, 0 schwebt und glimmt wie Staub.
uniform float falling = 1.0;

vec3 dice(vec2 p) {
	vec3 a = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	a += dot(a, a.yxz + 33.33);
	return fract((a.xxy + a.yzz) * a.zyx);
}

// Eine Ebene Flocken: Kästchen mit je höchstens einer Flocke, die im Kästchen bleibt.
float layer(vec2 p, float cell, float size, float soft, float speed, float share, float seed) {
	vec2 way = falling > 0.5 ? vec2(-blown * speed * 0.55, clock * speed) : vec2(blown * speed * 0.2, -clock * speed);
	vec2 q = (p - way) / cell;
	// Spalten fallen verschieden schnell, sonst sieht man das Gitter wandern.
	float column = floor(q.x);
	q.y += dice(vec2(column, seed)).x * 37.0 - clock * speed / cell * 0.35 * dice(vec2(column, seed + 5.0)).y * falling;
	vec2 id = floor(q);
	vec3 r = dice(id + seed * 17.0);
	if (r.z > share) {
		return 0.0;
	}
	float reach = size * (0.55 + 0.75 * fract(r.z * 91.7));
	float room = 0.5 - min(0.48, (reach + 1.5) / cell);
	vec2 sway = vec2(sin(clock * (0.6 + r.x) + r.y * 40.0), 0.4 * cos(clock * (0.5 + r.y) + r.x * 40.0)) * 0.35;
	vec2 at = 0.5 + clamp((r.xy - 0.5) * 1.3 + sway, -1.0, 1.0) * room;
	vec2 d = (fract(q) - at) * cell;
	// Im Wind leicht in Flugrichtung gezogen.
	vec2 along = normalize(vec2(-0.55 - gust * 0.6, 1.0));
	float stretch = 1.0 + falling * (0.25 + 0.5 * gust);
	d = vec2(dot(d, vec2(along.y, -along.x)), dot(d, along) / stretch);
	float body = 1.0 - smoothstep(reach * (1.0 - soft), reach + 0.6, length(d));
	float shine = falling > 0.5 ? 0.65 + 0.35 * r.x : pow(0.5 + 0.5 * sin(clock * (0.7 + r.x) + r.y * 60.0), 2.5);
	return body * shine;
}

void fragment() {
	vec2 at = SCREEN_UV * view;
	vec2 p = at + corner;
	vec3 col = textureLod(screen, SCREEN_UV, 0.0).rgb;
	float bright = max(max(col.r, col.g), col.b);

	vec2 spot = (p - lights_box.xy) / lights_box.zw;
	vec2 inside = smoothstep(vec2(0.0), vec2(0.06), spot) * smoothstep(vec2(0.0), vec2(0.06), 1.0 - spot);
	vec3 lamp = texture(lights, spot).rgb * inside.x * inside.y;

	// Nebel: große Schwaden, von feineren verzerrt. Flach gedrückt, weil er am Boden liegt.
	vec2 q = p * vec2(0.00062, 0.00125);
	vec2 bend = texture(noise, q * 0.8 + vec2(-0.006, 0.004) * clock).rg - 0.5;
	float far = texture(noise, q + bend * 0.16 + vec2(blown * 0.00030 + clock * 0.004, clock * 0.002)).r;
	vec2 n = (p + corner * 0.18) * vec2(0.00040, 0.00092);
	float near = texture(noise, n - bend * 0.22 + vec2(blown * 0.00055 + clock * 0.007, 0.3)).r;
	float wisps = texture(noise, q * 2.3 + bend * 0.35 + vec2(blown * 0.0007 + clock * 0.010, -clock * 0.003)).g;
	float gaps = texture(noise, q * 0.35 + vec2(clock * 0.0025, 0.0)).b;
	float veil = smoothstep(0.35, 1.0, far) * 0.6 + smoothstep(0.5, 1.0, near) * 0.55;
	veil *= (0.55 + 0.6 * wisps) * (0.35 + 0.9 * gaps);
	// Zum Bildrand und nach unten dichter, die Mitte bleibt frei für den Kampf.
	vec2 rim = (SCREEN_UV - vec2(0.5, 0.46)) * vec2(1.0, 1.15);
	veil *= fog * (0.45 + 1.25 * smoothstep(0.16, 0.62, length(rim)));
	// Helles bleibt stehen: Figuren, Lampen und Warnungen verschwinden nie im Nebel.
	veil *= 1.0 - 0.8 * smoothstep(0.16, 0.62, bright);
	col = mix(col, fog_tint * (0.62 + 0.3 * far) + lamp * 0.42, clamp(veil, 0.0, 0.8));

	if (beams > 0.0) {
		float ray = p.x + p.y * 0.62 + 14.0 * sin(clock * 0.13);
		float broad = smoothstep(0.45, 0.95, texture(noise, vec2(ray * 0.00042, 0.13 + clock * 0.0016)).r);
		float fine = 0.35 + 0.65 * texture(noise, vec2(ray * 0.0021, 0.61 - clock * 0.0022)).r;
		float shaft = broad * fine * (1.0 - 0.75 * SCREEN_UV.y) * (0.55 + 0.6 * far);
		col += fog_tint * beams * shaft * (1.0 - 0.7 * bright);
	}

	vec2 c = corner;
	float sum = 0.0;
	sum += layer(at + c * 0.94, 32.0, 1.2, 0.7, 34.0, 0.62, 1.0) * 0.5;
	sum += layer(at + c * 0.98, 50.0, 1.8, 0.7, 52.0, 0.62, 2.0) * 0.72;
	sum += layer(at + c * 1.03, 82.0, 2.7, 0.75, 78.0, 0.58, 3.0) * 0.9;
	sum += layer(at + c * 1.12, 150.0, 4.4, 0.85, 118.0, 0.5, 4.0) * 0.68;
	// Ganz vorn wenige große, unscharfe.
	sum += layer(at + c * 1.35, 420.0, 13.0, 1.0, 190.0, 0.38, 5.0) * 0.17;
	// Staub zeigt sich nur im Licht, sonst sähe das Schwarz hinter den Mauern wie ein Sternenhimmel aus.
	sum *= mix(smoothstep(0.04, 0.3, max(max(lamp.r, lamp.g), lamp.b)) * 1.25, 1.0, falling);
	col = mix(col, fleck_tint * (0.72 + 0.28 * bright) + lamp * 0.35, clamp(sum * flecks, 0.0, 0.9));
	COLOR = vec4(col, 1.0);
}
