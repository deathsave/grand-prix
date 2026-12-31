// A jackpot's picture (modes/shared/scenes.py): it arrives as an arrival's does (pixelate.frag),
// big blocks dissolving in and halving down to `resting`, and all the while it drifts: zoomed in
// enough at the start that no edge shows, turning `turn` degrees and zooming `zoom_by` more over
// `lasts` seconds, about its point `toward`, which is in the middle of the display (its words'
// middle, more or less). The blocks stay on the apron's grid while the picture moves under them.
uniform float seconds = 0.5;         // to arrive in
uniform float resting = 1.0;         // pixels across a block, once it's there
uniform float largest = 32.0;        // and as it starts to arrive
uniform float lasts = 1.0;           // seconds it drifts for
uniform float zoom = 1.15;           // as it starts
uniform float zoom_by = 0.0;         // more, by the end
uniform float turn = 0.0;            // degrees, by the end: either way
uniform vec2 toward = vec2(0.5);     // in fractions of the picture, from its bottom left

float chance(vec2 block) {
    return fract(sin(dot(block, vec2(127.1, 311.7))) * 43758.5453);
}

float block_size(float sharpened) {
    float halvings = max(log2(largest / resting), 0.0);
    float halved = min(floor(sharpened * (halvings + 1.0)), halvings);
    return max(largest / exp2(halved), resting);
}

vec2 drifted(vec2 at, vec2 size) {
    float moved = 1.0 - pow(1.0 - clamp(iTime / lasts, 0.0, 1.0), 2.0);    // slowing down
    float angle = radians(turn * moved);
    vec2 from_middle = mat2(cos(angle), sin(angle), -sin(angle), cos(angle)) * (at - size * 0.5);
    return from_middle / (zoom + zoom_by * moved) / size + toward;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 size = iChannelResolution[0].xy;
    vec2 at = fragCoord / iResolution.xy * size;          // in the picture's pixels
    float done = clamp(iTime / seconds, 0.0, 1.0);

    float dissolved = clamp(done * 2.0, 0.0, 1.0);         // the first half: the blocks come in
    float sharpened = clamp(done * 2.0 - 1.0, 0.0, 1.0);   // the second: they get smaller
    float block = block_size(sharpened);

    float is_in = step(chance(floor(at / largest)), dissolved);
    vec2 middle = (floor(at / block) + 0.5) * block;
    vec4 color = texture(iChannel0, drifted(middle, size));
    fragColor = vec4(color.rgb, color.a * is_in);
}
