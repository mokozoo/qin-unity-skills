"""Offline candidates for the Spell Lab camera comparison. Never change a game asset."""
from pathlib import Path

OPTIONS = ("reference", "lookup", "simple", "detail")


def candidate(source, name):
    if name not in OPTIONS:
        raise ValueError(name)
    if name == "reference":
        return source
    if name == "lookup":
        # Interpolate a 128 x 128 field of lattice values in hardware.
        table = """TEXTURE2D(_SpellLattice);
SAMPLER(sampler_SpellLattice);
float TableNoise(float2 p)
{
    float2 f=frac(p);
    float2 uv=(floor(p)+64.5+f*f*(3-2*f))/128;
    return SAMPLE_TEXTURE2D_LOD(_SpellLattice,sampler_SpellLattice,uv,0).r;
}

"""
        return source.replace("void SpellSurface_float", table+"void SpellSurface_float").replace(
            "SpellNoise(eddy", "TableNoise(eddy")
    if name == "simple":
        # Remove moving secondary hairs, two water octaves and part of the frost detail.
        a = source.index("        float n=sin")
        b = source.index("        float hot=", a)
        source = source[:a] + source[b:]
        return (source.replace("1.6*rim+.42*hair", "1.6*rim")
                .replace(".54*SpellNoise(eddy*2)+.29*SpellNoise(eddy*4)+.17*SpellNoise(eddy*9)", "SpellNoise(eddy*2)")
                .replace("+b*.18", "").replace("+.14*b+.45*b*gleam", ""))
    # Higher contrast on the ribbon core, transmitted light on petals and ice cracks.
    return (source.replace("1.6*rim+.42*hair", "1.16*rim+.76*hair").replace("1,.65)*1.5", "1,.9)*2.3")
            .replace(".017*crest+.64*glint", ".052*crest+.92*glint")
            .replace("Alpha*=smoothstep(0,.62,x);", """float vein = exp(-45*abs(y-.12-.47*abs(sin(7*x+phase))));
        Color += float3(.28,.78,.51)*vein*(.33+.67*lit)*x;
        Alpha*=smoothstep(0,.62,x);""")
            .replace("Color*=.56 + .40*x + .26*y + .78*beam;", """Color*=.46 + .43*x + .24*y + .94*beam;
        Color+=float3(.46,.81,1)*exp(-72*abs(y-.45-.4*sin(8*x+phase)))*beam;""")
            .replace(".14*b+.45*b*gleam", ".26*b+.62*b*gleam"))


def apply(resources, source, name):
    (resources / "SpellSurface.hlsl").write_text(candidate(source, name))
    table = resources.parent / "SpellLattice.cs"
    if name == "lookup":
        table.write_bytes((Path(__file__).parent / "SpellLattice.cs").read_bytes())
    elif table.exists():
        table.unlink()
