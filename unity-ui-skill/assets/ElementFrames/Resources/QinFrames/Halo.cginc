// Icon diameter is one local unit. The center stays transparent on both UI hosts.
float4 _Halo; // glyph angle, flow phase, glyph family, reciprocal short texture dimension

float haloLine(float2 p, float2 a, float2 b)
{
    float2 v = b - a;
    return length(p - a - v * saturate(dot(p - a, v) / dot(v, v)));
}

float haloNote(float2 p)
{
    float2 h = p - float2(-.018, -.038);
    h.y -= .32 * h.x;
    float head = length(h * float2(.7, 1)) - .019;
    float stem = haloLine(p, float2(.004, -.035), float2(.009, .060)) - .0075;
    float flag = haloLine(p, float2(.009, .060), float2(.038, .032)) - .008;
    flag = min(flag, haloLine(p, float2(.038, .032), float2(.035, .010)) - .006);
    return min(head, min(stem, flag));
}

float haloRune(float2 p)
{
    float diamond = haloLine(abs(p), float2(0, .048), float2(.036, 0)) - .006;
    float spine = haloLine(p, float2(0, -.065), float2(0, .065)) - .006;
    return min(diamond, spine);
}

float4 halo(v2f_img i) : SV_Target
{
    float2 p = panel(i.uv);
    float r = length(p);
    if (r <= .5 || r >= .775) return 0;
    float aa = .65 * (1 + 2 * _Shape.w) * _Halo.w;
    float theta = atan2(p.y, p.x);
    float d = r - .555;
    float3 rim = float3(.07, .48, .68) * (1 - smoothstep(.003 - aa, .003 + aa, abs(d)));

    // Transport a crest and a fine, displaced filament through the band. All phases wrap.
    float u = theta - _Halo.y;
    float crest = pow(saturate(.5 + .5 * cos(u)), 7);
    // The inner current overtakes the crest once per loop. Vary its offset in the
    // crest frame so the surface still shears when the camera follows the bright tip.
    float inner = theta - 1.5 * _Halo.y;
    float wave = sin(3 * inner + .7 * sin(2 * u));
    float stream = stroke(d + .018 + .007 * wave, .003 + .7 * aa);
    float ribbon = stroke(d - .016 - .006 * sin(3 * u), .003 + .65 * aa);
    float core = stroke(d, .005 + .006 * crest + .5 * aa);
    float3 light = float3(.04, .76, 1) * ((.12 + .74 * crest) * stroke(d, .032) + (.18 + crest) * ribbon);
    light += float3(.21, 1.33, 1.06) * stream * (.07 + pow(saturate(.5 + .5 * cos(inner)), 4));
    light += float3(1.45, 2.7, 2.2) * crest * core;

    // Only the closest of five slots can intersect this pixel. Preserve upright glyphs.
    const float stepAngle = 6.28318530718 / 5;
    float angle = _Halo.x + stepAngle * floor((theta - _Halo.x) / stepAngle + .5);
    float2 q = p - .647 * float2(cos(angle), sin(angle));
    float distanceToInk = _Halo.z < .5 ? haloNote(q) : haloRune(q);
    float ink = 1 - smoothstep(-aa, aa, distanceToInk);
    float3 symbol = float3(3.5, 1.55, .38) * ink + float3(.40, .18, .034) * stroke(max(0, distanceToInk), .015);
    return layer(r - .5, rim, symbol, light * smoothstep(.5, .516, r));
}
