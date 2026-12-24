"""Everything the graphics card does."""

COMMON = """
#version 330
uniform mat4 view_proj;
uniform vec3 eye;
uniform vec3 look;
uniform float time;
uniform vec3 fog_colour;
uniform vec3 ambient;
uniform float fog_density;
uniform vec3 moon_dir;
uniform float flash;            // torch strength
uniform int channel;            // 0 now, 1 festival night, 2 the hum, 3 visiting hours
uniform int lamp_count;
uniform vec4 lamp_at[16];       // xyz, reach
uniform vec3 lamp_colour[16];

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
    float t = 0.0, a = 0.5;
    for (int i = 0; i < 4; i++) { t += a * noise(p); p = p * 2.03 + 17.0; a *= 0.5; }
    return t;
}
vec3 haze(vec3 dir) {
    float m = max(dot(normalize(dir), moon_dir), 0.0);
    float up = clamp(dir.y / length(dir), -0.2, 1.0);
    return fog_colour * (0.42 + 1.5 * pow(m, 5.0) + 0.5 * pow(m, 1.6)) * (1.0 - 0.62 * smoothstep(0.0, 0.55, up));
}
vec3 lit(vec3 colour, vec3 at, vec3 normal, float wrap) {
    vec3 light = ambient;
    for (int i = 0; i < lamp_count; i++) {
        vec3 d = lamp_at[i].xyz - at;
        float r = length(d) / lamp_at[i].w;
        float n = mix(max(dot(normalize(d), normal), 0.0), 1.0, wrap);
        light += lamp_colour[i] * n * pow(max(1.0 - r, 0.0), 1.7);
    }
    vec3 d = at - eye;
    float far = length(d);
    float cone = smoothstep(0.86, 0.975, dot(d / far, look));
    float n = mix(max(dot(-d / far, normal), 0.0), 1.0, wrap);
    light += vec3(1.0, 0.95, 0.82) * flash * cone * n * 3.4 / (1.0 + far * far * 0.022);
    return colour * light;
}
vec3 veil(vec3 colour, vec3 at) {
    vec3 d = at - eye;
    float far = length(d);
    float drift = 0.75 + 0.5 * fbm(at.xz * 0.05 + vec2(time * 0.03, 0.0));
    float f = 1.0 - exp(-pow(far * fog_density * drift, 1.5));
    return mix(colour, haze(d), clamp(f, 0.0, 1.0));
}
"""

SKY_V = """
#version 330
in vec2 at;
out vec2 screen;
void main() { screen = at; gl_Position = vec4(at, 0.9999, 1.0); }
"""

SKY_F = COMMON + """
uniform mat4 unproject;
in vec2 screen;
out vec4 result;
void main() {
    vec4 p = unproject * vec4(screen, 1.0, 1.0);
    vec3 dir = normalize(p.xyz / p.w - eye);
    vec3 colour = haze(dir);
    float up = dir.y;
    vec2 cloud = dir.xz / max(up + 0.12, 0.06);
    float c = fbm(cloud * 0.9 + time * 0.012);
    colour += fog_colour * smoothstep(0.45, 0.95, c) * 0.55 * smoothstep(0.02, 0.3, up) * (0.4 + pow(max(dot(dir, moon_dir), 0.0), 3.0) * 1.8);
    vec2 cell = floor(vec2(atan(dir.z, dir.x) * 90.0, up * 110.0));
    float star = step(0.9965, hash(cell)) * smoothstep(0.12, 0.5, up) * (0.5 + 0.5 * sin(time * 2.0 + hash(cell + 3.0) * 40.0));
    colour += star * 0.8 * (1.0 - smoothstep(0.4, 0.7, c));
    float m = dot(dir, moon_dir);
    float disc = smoothstep(0.9948, 0.9956, m);
    vec3 side = normalize(cross(moon_dir, vec3(0, 1, 0)));
    vec2 on_moon = vec2(dot(dir, side), dot(dir, cross(side, moon_dir))) * 10.0;
    float mark = fbm(on_moon * 3.0 + 4.0);
    vec3 white = mix(fog_colour * 2.4, vec3(1.35), 0.72);
    colour = mix(colour, white * (0.72 + 0.4 * mark), disc);
    colour += white * 0.34 * pow(max(m, 0.0), 180.0) + fog_colour * 0.9 * pow(max(m, 0.0), 26.0);
    if (channel == 2) colour = vec3(0.0, 0.02, 0.05) + vec3(0.0, 0.12, 0.2) * fbm(vec2(dir.x * 6.0, up * 40.0 + time * 3.0));
    result = vec4(colour, 1.0);
}
"""

GROUND_V = COMMON + """
in vec2 at;
out vec3 world;
void main() { world = vec3(at.x, 0.0, at.y); gl_Position = view_proj * vec4(world, 1.0); }
"""

GROUND_F = COMMON + """
uniform sampler2D plan;         // red road, green path, blue clearing
in vec3 world;
out vec4 result;
void main() {
    vec4 m = texture(plan, world.xz / 320.0 + 0.5);
    float near = 1.0 / (1.0 + length(world - eye) * 0.12);
    float rough = fbm(world.xz * 0.7), fine = noise(world.xz * 9.0) * near + 0.5 * (1.0 - near);
    vec3 grass = mix(vec3(0.07, 0.12, 0.085), vec3(0.16, 0.24, 0.17), rough) * (0.55 + 0.9 * fine);
    vec3 dirt = mix(vec3(0.17, 0.135, 0.10), vec3(0.27, 0.22, 0.17), rough) * (0.6 + 0.7 * fine);
    vec3 tar = vec3(0.085, 0.09, 0.105) * (0.7 + 0.5 * fine) + 0.02 * rough;
    float edge = 0.2 * (rough - 0.5);
    vec3 colour = mix(grass, dirt, smoothstep(0.35, 0.65, max(m.g, m.b * 0.8) + edge));
    float road = step(abs(world.z), 3.6);
    if (road > 0.5) {
        colour = tar;
        float dash = step(abs(world.z), 0.09) * step(fract(world.x / 7.0), 0.45);
        float rim = step(abs(abs(world.z) - 3.3), 0.06);
        colour = mix(colour, vec3(0.75, 0.6, 0.3), max(dash, rim * 0.7) * (0.4 + 0.6 * rough));
    }
    vec3 normal = vec3(0, 1, 0);
    vec3 c = lit(colour, world, normal, 0.35);
    if (road > 0.5) {               // a wet road holds the light
        vec3 v = normalize(world - eye), r = reflect(v, normalize(normal + 0.05 * vec3(rough - 0.5, 0.0, fine - 0.5)));
        c += haze(vec3(r.x, abs(r.y), r.z)) * 0.30 * pow(1.0 - max(dot(-v, normal), 0.0), 4.0);
        for (int i = 0; i < lamp_count; i++) {
            vec3 d = normalize(lamp_at[i].xyz - world);
            float far = length(lamp_at[i].xyz - world) / (lamp_at[i].w * 2.2);
            c += lamp_colour[i] * pow(max(dot(r, d), 0.0), 26.0) * max(1.0 - far, 0.0) * 0.7;
        }
    }
    c = veil(c, world);
    if (channel == 2) c = vec3(0.0, 0.03, 0.06) + vec3(0.0, 0.25, 0.35) * step(0.94, max(fract(world.x * 0.5), fract(world.z * 0.5))) * near;
    result = vec4(c, 1.0);
}
"""

BOX_V = COMMON + """
uniform vec3 move;
uniform float turn;
in vec3 at;
in vec3 facing;
in vec3 tint;
in vec2 on;
in vec2 kind;                   // material, layer
out vec3 world;
out vec3 normal;
out vec3 colour;
out vec2 uv;
flat out vec2 what;
void main() {
    float c = cos(turn), s = sin(turn);
    mat3 r = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
    world = r * at + move;
    normal = r * facing;
    colour = tint; uv = on; what = kind;
    gl_Position = view_proj * vec4(world, 1.0);
}
"""

BOX_F = COMMON + """
uniform sampler2D screen_picture;
uniform float power;            // is the factory switched on
uniform float ride;             // how fast the world goes past the bus windows
in vec3 world;
in vec3 normal;
in vec3 colour;
in vec2 uv;
flat in vec2 what;
out vec4 result;
void main() {
    int layer = int(what.y + 0.5), kind = int(what.x + 0.5);
    if (layer == 1 && channel == 1) discard;
    if (layer > 1 && channel != layer - 1) discard;
    vec3 c = colour;
    if (kind == 1) {            // boards
        float n = floor(uv.x * 4.0);
        c *= (0.62 + 0.55 * hash(vec2(n, 3.0))) * (0.8 + 0.3 * noise(vec2(uv.x * 30.0, uv.y * 1.6 + n * 9.0)));
        c *= mix(0.35, 1.0, smoothstep(0.0, 0.07, fract(uv.x * 4.0)));
    } else if (kind == 3) {     // tin
        c *= 0.7 + 0.35 * sin(uv.x * 42.0) + 0.25 * fbm(uv * 3.0);
    } else if (kind == 7) {     // seat cloth, in a pattern nobody would choose
        vec2 q = fract(uv * 7.0) - 0.5;
        float z = step(abs(q.x + 0.3 * sin(floor(uv.y * 7.0) * 2.0)), 0.13) + step(length(q - 0.2), 0.12);
        c = mix(c, vec3(0.95, 0.25, 0.75), clamp(z, 0.0, 1.0) * 0.55);
    }
    else if (kind == 10) {      // wallpaper, older than anyone
        vec2 q = vec2(uv.x * 2.6, uv.y * 1.9);
        q.x += 0.5 * mod(floor(q.y), 2.0);
        vec2 f = fract(q) - 0.5;
        float r = length(f * vec2(1.35, 1.0)), a = atan(f.x, f.y);
        float bloom = smoothstep(0.05, 0.0, abs(r - 0.26 - 0.10 * cos(a * 4.0)) - 0.03) + smoothstep(0.09, 0.05, r);
        c = mix(c, c * 2.2 + vec3(0.05, 0.03, 0.0), bloom * 0.6) * (0.65 + 0.5 * fbm(uv * 0.9));
        c *= 1.0 - 0.6 * smoothstep(0.5, 0.72, fbm(uv * 0.6 + 9.0)) * step(1.2, uv.y);        // damp
    }
    vec3 shown;
    if (kind == 8) {                                            // wood that hasn't finished
        float grain = fbm(vec2(uv.x * 2.0 + 0.4 * sin(uv.y * 3.0), uv.y * 14.0));
        float breath = 0.5 + 0.5 * sin(time * 1.35 + floor(world.y * 3.0) * 0.7 + world.x * 0.2);
        shown = lit(c * (0.6 + 0.7 * grain), world, normal, 0.22) + vec3(0.95, 0.34, 0.16) * smoothstep(0.52, 0.66, grain) * breath * breath * 0.75;
    } else if (kind == 9) shown = c * power + colour * 0.02;    // lights on the factory's supply
    else if (kind == 2) shown = c;                                   // gives off its own light
    else if (kind == 4) {                                       // the night, going past the bus
        float x = uv.x * 0.42 + time * ride, horizon = 0.34;
        vec3 sky = mix(vec3(0.62, 0.22, 0.95), vec3(0.07, 0.02, 0.17), smoothstep(horizon, 1.0, uv.y));
        for (int i = 0; i < 3; i++) {
            float k = float(i), size = 7.0 - 2.0 * k, xx = (x * (0.35 + 0.5 * k)) * size + k * 7.7;
            float id = floor(xx), h = horizon + (0.16 + 0.14 * k) * (0.5 + hash(vec2(id, k)));
            float jag = 0.5 - 0.5 * fract((h - uv.y) * 13.0);
            float w = (h - uv.y) * (0.95 - 0.1 * k) + 0.05 * jag;
            if (abs(fract(xx) - 0.5) < w * 1.5) sky = mix(vec3(0.24, 0.08, 0.42), vec3(0.015, 0.004, 0.04), k / 2.0);
        }
        float streak = step(0.985, hash(vec2(floor(uv.y * 90.0), floor(x * 5.0)))) * 0.25;
        shown = sky * 0.95 + streak * vec3(0.8, 0.6, 1.0);
    } else if (kind == 5) {                                     // a television
        vec3 p = texture(screen_picture, vec2(uv.x, 1.0 - uv.y)).rgb;
        shown = p * 1.25 * (0.85 + 0.15 * sin(uv.y * 400.0));
    } else shown = lit(c, world, normal, 0.22);
    if (kind != 4) shown = veil(shown, world);
    if (kind == 2) shown = mix(shown, c, 0.55);
    if (channel == 2) shown = vec3(0.0, 0.10, 0.16) * (0.6 + 0.5 * abs(normal.x) + 0.3 * normal.y);
    result = vec4(shown, kind == 6 ? 0.25 : 1.0);
}
"""

SPRITE_V = COMMON + """
in vec2 corner;                 // -0.5..0.5 across, 0..1 up
in vec3 at;
in vec2 size;
in vec4 patch;
in vec4 nature;                 // glow, layer, sway, seed
out vec2 uv;
out vec3 world;
out vec3 normal;
flat out vec4 trait;
void main() {
    vec2 d = eye.xz - at.xz;
    float far = max(length(d), 0.001);
    vec3 side = normalize(vec3(d.y, 0.0, -d.x) / far);
    if (nature.z < -1.5) side = nature.z < -3.5 ? vec3(-1.0, 0.0, 0.0) : nature.z < -2.5 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);     // signs stay where they were hung
    float sway = max(nature.z, 0.0) * sin(time * (0.7 + nature.w) + nature.w * 40.0 + at.x * 0.3) * corner.y * corner.y;
    world = at + side * (corner.x * size.x + sway) + vec3(0.0, corner.y * size.y, 0.0);
    normal = normalize(vec3(d.x, 0.15 * far, d.y) + side * corner.x * far * 0.9);
    float across = fract(nature.w * 7.31) > 0.5 && nature.z > 0.0 ? 0.5 - corner.x : corner.x + 0.5;
    uv = patch.xy + vec2(across, 1.0 - corner.y) * patch.zw;
    trait = nature;
    gl_Position = view_proj * vec4(world, 1.0);
}
"""

SPRITE_F = COMMON + """
uniform sampler2D sheet;
in vec2 uv;
in vec3 world;
in vec3 normal;
flat in vec4 trait;
out vec4 result;
void main() {
    int layer = int(trait.y + 0.5);
    if (layer == 1 && channel == 1) discard;
    if (layer > 1 && channel != layer - 1) discard;
    vec4 t = texture(sheet, uv);
    if (trait.x > 1.5) {                    // pure light, added on
        vec3 tint = trait.w > 0.5 ? vec3(0.85, 0.62, 1.25) : vec3(1.25, 0.82, 0.42);      // violet for the bus, warm for the rest
        result = vec4(t.rgb * tint * t.a * (trait.x - 1.0), 0.0);
        if (channel == 2) result.rgb = vec3(dot(result.rgb, vec3(1.0)));
        return;
    }
    if (t.a < 0.5) discard;
    vec3 c = mix(lit(t.rgb * 1.7, world, normal, 0.45), t.rgb * 1.7, trait.x);
    float up = (world.y);
    vec3 v = veil(c, world);
    c = mix(v, c, trait.x * 0.85);
    if (channel == 2) {
        float far = length(world - eye);
        c = trait.z < 0.0 && trait.z > -1.5 ? vec3(1.3) : vec3(0.0, 0.07, 0.11) * (1.0 + 6.0 / (1.0 + far));
        if ((trait.z >= 0.0 || trait.z < -1.5) && fract(world.y * 3.0 - time * 0.4) < 0.12) c *= 2.2;
    }
    result = vec4(c, 1.0);
}
"""

FLAT_V = """
#version 330
in vec2 at;
out vec2 uv;
void main() { uv = at * 0.5 + 0.5; gl_Position = vec4(at, 0.0, 1.0); }
"""

COPY_F = """
#version 330
uniform sampler2D picture;
in vec2 uv;
out vec4 result;
void main() { result = texture(picture, uv); }
"""

BLUR_F = """
#version 330
uniform sampler2D picture;
uniform vec2 step_by;
uniform float floor_at;
in vec2 uv;
out vec4 result;
void main() {
    vec3 t = vec3(0.0);
    float w[5] = float[](0.227, 0.194, 0.121, 0.054, 0.016);
    for (int i = -4; i <= 4; i++) t += max(texture(picture, uv + step_by * float(i)).rgb - floor_at, 0.0) * w[abs(i)];
    result = vec4(t, 1.0);
}
"""

TUBE_F = """
#version 330
uniform sampler2D picture;      // the low-resolution world
uniform sampler2D bloom;
uniform sampler2D words;        // text and menus
uniform sampler2DArray memory;  // the last few seconds, for rewinding
uniform float rewind;           // -1, or which remembered frame to show
uniform vec2 lines;             // low resolution
uniform float time;
uniform float static_level;     // 0..1
uniform float roll;             // vertical hold
uniform float strength;         // how much television
uniform float dark;             // fade to black
uniform vec3 wash;              // tint of the tube
in vec2 uv;
out vec4 result;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
    vec2 c = uv * 2.0 - 1.0;
    vec2 p = c * (1.0 + strength * 0.032 * c.yx * c.yx * vec2(1.0, 1.35)) * (1.0 + 0.012 * strength);
    vec2 q = p * 0.5 + 0.5;
    if (max(abs(p.x), abs(p.y)) > 1.0) { result = vec4(0.0, 0.0, 0.0, 1.0); return; }
    float line = floor(q.y * lines.y);
    float s = static_level;
    // rows slip out of place
    float slip = (hash(vec2(line, floor(time * 24.0))) - 0.5) * (0.0016 + 0.03 * s * s) * strength;
    float band = fract(time * 0.07);
    slip += strength * 0.012 * (0.3 + 3.0 * s) * exp(-pow((q.y - band) * 26.0, 2.0)) * (hash(vec2(line, time)) + 0.4);
    float fold = 0.0;
    if (rewind >= 0.0) {
        fold = step(fract(q.y * 2.3 + time * 1.7), 0.10) + step(fract(q.y * 1.1 - time * 1.1), 0.06);
        slip += 0.05 * fold * (hash(vec2(line, floor(time * 30.0))) - 0.2) + 0.004 * sin(q.y * 60.0 + time * 30.0);
    }
    float bottom = smoothstep(0.035, 0.0, q.y) * strength;      // the torn edge at the foot of every tape
    slip += bottom * 0.06 * (hash(vec2(line, floor(time * 20.0))) - 0.3);
    vec2 a = vec2(q.x + slip, fract(q.y + roll));
    float bleed = strength * (1.6 + 5.0 * s) / lines.x;
    vec3 col;
    if (rewind >= 0.0) {
        float f = floor(rewind);
        col = vec3(texture(memory, vec3(a + vec2(bleed * 2.0, 0.0), f)).r, texture(memory, vec3(a, f)).g, texture(memory, vec3(a - vec2(bleed * 2.0, 0.0), f)).b);
        col = mix(col, vec3(dot(col, vec3(0.33))), 0.45) * vec3(0.95, 1.0, 1.1);
    } else {
        col.g = texture(picture, a).g;
        col.r = 0.6 * texture(picture, a - vec2(bleed, 0.0)).r + 0.4 * texture(picture, a - vec2(bleed * 2.0, 0.0)).r;
        col.b = 0.6 * texture(picture, a + vec2(bleed, 0.0)).b + 0.4 * texture(picture, a + vec2(bleed * 1.8, 0.0)).b;
        col += texture(bloom, a).rgb * 0.85;
    }
    float grain = hash(floor(vec2(q.x * lines.x, q.y * lines.y)) + fract(time) * 91.0);
    col += (grain - 0.5) * (0.035 + 0.30 * s) * strength;
    float snow = step(1.0 - 0.34 * s * s, hash(vec2(floor(q.x * lines.x * 0.36), line) + floor(time * 30.0)));
    col = mix(col, vec3(hash(vec2(line * 1.3, floor(q.x * lines.x * 0.36) + time))), snow * 0.85);
    col += fold * 0.35 * hash(vec2(line, floor(q.x * 60.0) + time));
    col *= 1.0 - dark;
    vec4 w = texture(words, vec2(q.x + slip * 0.12, 1.0 - q.y));
    vec4 g = texture(words, vec2(q.x + slip * 0.12 - 1.6 / lines.x, 1.0 - q.y));
    float halo = 0.0;
    for (int i = 0; i < 8; i++) { float r = 0.785 * float(i); halo += texture(words, vec2(q.x, 1.0 - q.y) + vec2(cos(r), sin(r)) * 2.6 / lines).a; }
    col *= 1.0 - 0.055 * halo;
    col = mix(col, vec3(g.r, 0.0, 0.0) * g.a + col, 0.35 * g.a);
    col = mix(col, w.rgb * 1.12, w.a);
    col *= wash;
    float y = fract(q.y * lines.y) - 0.5;
    float beam = mix(1.0, 0.62 + 0.62 * exp(-y * y * 9.0), strength * 0.85);
    vec3 mask = vec3(1.0);
    int m = int(mod(gl_FragCoord.x, 3.0));
    mask[m] += 0.32 * strength; mask[(m + 1) % 3] -= 0.12 * strength; mask[(m + 2) % 3] -= 0.12 * strength;
    col = col * beam * mask * 1.12;
    col = 1.0 - exp(-col * 1.95);
    float corner = smoothstep(1.0, 0.985, max(abs(p.x), abs(p.y))) * (1.0 - 0.34 * strength * dot(c, c) * 0.5);
    col = col * corner * (0.985 + 0.015 * sin(time * 113.0));
    result = vec4(col, 1.0);
}
"""
