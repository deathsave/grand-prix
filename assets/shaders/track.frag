// The track ahead at speed: streaked toward where the road meets the sky, surging now and then,
// and shaken by the same road as the mirror (rear_view.frag), less, so the two feel like one car.
// In blocks, as every background is (pixelate.frag): the picture moves under a grid that stays.
uniform float streak = 0.02;          // how far toward the far end each pixel is smeared
uniform float surge = 0.015;          // and how much more, at a surge's peak
uniform float surge_every = 5.0;      // seconds
uniform float buzz = 0.3;             // pixels the road shakes it: the mirror's timing
uniform float overscan = 0.01;        // drawn this much bigger, so the shake shows no edge
uniform vec2 far_end = vec2(0.36, 1.0);   // where the road's lines meet
uniform float block = 1.0;            // pixels of the picture across a block

const int TAPS = 10;
const float TURN = 6.28318;

float smear(float time) {
    float surging = smoothstep(0.3, 1.0, 0.5 + 0.5 * sin(time * TURN / surge_every));
    return streak + surge * surging;
}

// The same shake as the mirror's, so both move with the car.
vec2 shaken(vec2 uv, vec2 size, float time) {
    vec2 shake = buzz * vec2(sin(time * 37.0), sin(time * 29.0 + 1.3));
    return 0.5 + (uv - 0.5) / (1.0 + overscan) + shake / size;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 size = iChannelResolution[0].xy;
    vec2 on_grid = (floor(fragCoord / iResolution.xy * size / block) + 0.5) * block / size;
    vec2 uv = shaken(on_grid, size, iTime);
    float amount = smear(iTime);

    vec3 sum = vec3(0.0);
    for (int tap = 0; tap < TAPS; tap++) {
        float toward = amount * float(tap) / float(TAPS - 1);
        vec2 at = far_end + (uv - far_end) * (1.0 - toward);
        sum += texture(iChannel0, clamp(at, 0.0, 1.0)).rgb;
    }

    fragColor = vec4(sum / float(TAPS), 1.0);
}
