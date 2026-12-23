// The boss glow (Spirebound, roadmap FB8): a gold rim that breathes slowly round the item's outline, and a faint warm
// sheen on the item itself, so a weapon earned at a floor boss's first fall reads as special without hiding its shape.
uniform float u_Time;
uniform sampler2D u_Tex0;
uniform mat3 u_TextureMatrix;   // the client's own: 1/width and 1/height of the texture drawn from
varying vec2 v_TexCoord;
const vec3 gold = vec3(1.0, 0.80, 0.30);

void main()
{
    vec4 col = texture2D(u_Tex0, v_TexCoord);
    // one real pixel of the texture (FB14, seen in the client: items are drawn from a large atlas, so the fixed 1/64 of
    // the first version reached other sprites and lit the whole square)
    vec2 px = vec2(u_TextureMatrix[0][0], u_TextureMatrix[1][1]);
    float breathe = (sin(u_Time * 2.4) + 1.0) * 0.5;          // 0..1, about once every 2.6 seconds
    if (col.a > 0.5) {
        // the item itself: a touch of gold that comes and goes, strongest on its light parts
        float light = dot(col.rgb, vec3(0.299, 0.587, 0.114));
        gl_FragColor = vec4(mix(col.rgb, col.rgb * 0.75 + gold * 0.35, (0.10 + 0.15 * breathe) * light), col.a);
        return;
    }
    // just outside the item: the rim, two pixels deep, softer on the outer pixel
    // (FB14, seen in the client: the "empty" pixels round an item are not quite empty, so counting any alpha at all lit
    // the whole square; a neighbour counts only when it is clearly part of the item)
    float near = step(0.5, texture2D(u_Tex0, v_TexCoord + vec2(px.x, 0.0)).a) + step(0.5, texture2D(u_Tex0, v_TexCoord - vec2(px.x, 0.0)).a)
               + step(0.5, texture2D(u_Tex0, v_TexCoord + vec2(0.0, px.y)).a) + step(0.5, texture2D(u_Tex0, v_TexCoord - vec2(0.0, px.y)).a);
    float far = step(0.5, texture2D(u_Tex0, v_TexCoord + vec2(2.0 * px.x, 0.0)).a) + step(0.5, texture2D(u_Tex0, v_TexCoord - vec2(2.0 * px.x, 0.0)).a)
              + step(0.5, texture2D(u_Tex0, v_TexCoord + vec2(0.0, 2.0 * px.y)).a) + step(0.5, texture2D(u_Tex0, v_TexCoord - vec2(0.0, 2.0 * px.y)).a);
    float rim = near > 0.0 ? 0.55 + 0.35 * breathe : (far > 0.0 ? 0.20 + 0.20 * breathe : 0.0);
    gl_FragColor = rim > 0.0 ? vec4(gold * rim, rim) : col;
}
