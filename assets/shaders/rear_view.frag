// The rear view at speed: the car behind, shaken by the road, drifting nearer and back, and going
// soft now and then, as a mirror on a car does. The mirror's shape stays put; only what's in it
// moves. In blocks, as every background is (pixelate.frag).
uniform float blur = 2.5;            // pixels, at its softest
uniform float focus_every = 7.0;     // seconds from one soft spell to the next
uniform float sway = 3.0;            // pixels the view drifts
uniform float buzz = 0.6;            // pixels the road shakes it
uniform float nearer = 0.015;        // how much bigger the car behind gets, at its nearest
uniform float nearer_every = 11.0;   // seconds
uniform vec2 middle = vec2(0.6, 0.375);   // of the mirror, which comes nearer about it
uniform float block = 1.0;           // pixels of the picture across a block

const int TAPS = 16;
const float GOLDEN_ANGLE = 2.39996;
const float TURN = 6.28318;

vec4 premultiplied(vec2 uv) {
    vec4 color = texture(iChannel0, clamp(uv, 0.0, 1.0));
    return vec4(color.rgb * color.a, color.a);
}

// Mostly sharp: soft for a second or two of each focus_every.
float softness(float time) {
    return smoothstep(0.55, 1.0, 0.5 + 0.5 * sin(time * TURN / focus_every));
}

vec2 moved(vec2 uv, vec2 size, float time) {
    vec2 drift = sway * vec2(sin(time * 0.7), 0.6 * cos(time * 0.53));
    vec2 shake = buzz * vec2(sin(time * 37.0), sin(time * 29.0 + 1.3));
    float scale = 1.0 + nearer * (0.5 - 0.5 * cos(time * TURN / nearer_every));
    return middle + (uv - middle) / scale + (drift + shake) / size;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 size = iChannelResolution[0].xy;
    vec2 uv = (floor(fragCoord / iResolution.xy * size / block) + 0.5) * block / size;
    vec2 at = moved(uv, size, iTime);
    float radius = blur * softness(iTime);

    vec4 sum = vec4(0.0);
    for (int tap = 0; tap < TAPS; tap++) {
        float out_by = radius * sqrt((float(tap) + 0.5) / float(TAPS));
        float angle = float(tap) * GOLDEN_ANGLE;
        sum += premultiplied(at + out_by * vec2(cos(angle), sin(angle)) / size);
    }
    sum /= float(TAPS);

    vec3 color = sum.a > 0.0 ? sum.rgb / sum.a : vec3(0.0);
    fragColor = vec4(color, texture(iChannel0, uv).a);
}
