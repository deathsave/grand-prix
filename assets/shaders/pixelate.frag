// A picture in blocks (modes/shared/pixels.py): `resting` pixels of it across each, always, so the
// apron looks like 1986. Given `seconds`, it arrives (modes/shared/arrivals.py): big blocks of it
// dissolve in over what was on the display, in no order, then halve and halve again until they're
// resting. Every layer of an arrival is a whole-display picture, so their blocks line up.
uniform float seconds = 0.0;         // to arrive in; none: it's there
uniform float resting = 1.0;         // pixels of the picture across a block, once it's there
uniform float largest = 32.0;        // and as it starts to arrive
uniform float brightness = 1.0;      // below 1: arriving under a shade

float chance(vec2 block) {
    return fract(sin(dot(block, vec2(127.1, 311.7))) * 43758.5453);
}

float block_size(float sharpened) {
    float halvings = max(log2(largest / resting), 0.0);
    float halved = min(floor(sharpened * (halvings + 1.0)), halvings);
    return max(largest / exp2(halved), resting);
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 size = iChannelResolution[0].xy;
    vec2 at = fragCoord / iResolution.xy * size;          // in the picture's pixels
    float done = seconds > 0.0 ? clamp(iTime / seconds, 0.0, 1.0) : 1.0;

    float dissolved = clamp(done * 2.0, 0.0, 1.0);         // the first half: the blocks come in
    float sharpened = clamp(done * 2.0 - 1.0, 0.0, 1.0);   // the second: they get smaller
    float block = block_size(sharpened);

    float is_in = step(chance(floor(at / largest)), dissolved);
    vec2 middle = (floor(at / block) + 0.5) * block;
    vec4 color = texture(iChannel0, middle / size);
    fragColor = vec4(color.rgb * brightness, color.a * is_in);
}
