"""Derive three live URP graphs from the installed TopDownSurface unlit node layout."""
from copy import deepcopy
import json
import re
import uuid

from create_sprite_lit_tint import connect, reference


def write_graphs(pack, dest):
    template = pack / "assets/fluid-mixer/TopDown/TopDownSurface.shadergraph"
    objects = [json.loads(text) for text in re.split(r'\n\s*\n', template.read_text()) if text.strip()]
    indexed = {n["m_ObjectId"]:n for n in objects}

    def find(kind):
        node, = (n for n in objects if n["m_Type"].split('.')[-1]==kind)
        return node

    graph = find("GraphData")
    graph["m_Path"] = "Qin/Casts"
    target = find("UniversalTarget")
    assert target["m_SurfaceType"] == 1 and find("UniversalUnlitSubTarget")
    node = find("CustomFunctionNode")
    node["m_Name"] = "Spell surface (Custom Function)"
    node["m_FunctionName"] = "SpellSurface"
    # Unity must resolve the HLSL GUID even on a first import.
    key = uuid.uuid5(uuid.NAMESPACE_URL, "qin-unity/SpellLab/SpellSurface.hlsl").hex
    node["m_FunctionSource"] = key
    (dest/"SpellSurface.hlsl.meta").write_text("fileFormatVersion: 2\nguid: "+key+"\n")
    uv = find("UVNode")
    slot = indexed[uv["m_Slots"][0]["m_Id"]]
    coord = indexed[node["m_Slots"][0]["m_Id"]]
    coord.update(m_Type=slot["m_Type"],m_Value=slot["m_Value"],m_DefaultValue=slot["m_DefaultValue"])
    # Mesh streams carry independent path coordinates and the local envelope.
    def clone(src, label):
        value = deepcopy(src)
        value["m_ObjectId"] = uuid.uuid5(uuid.NAMESPACE_URL, "qin-unity/SpellLab/"+label).hex
        objects.append(value)
        return value

    vertex = clone(uv, "vertex")
    vertex.update(m_Name="Vertex Color",m_Type="UnityEditor.ShaderGraph.VertexColorNode",
                  m_Slots=[reference(clone(slot, "color"))])
    vertex.pop("m_OutputChannel")
    vertex["m_DrawState"]["m_Position"]["y"] = 550
    graph["m_Nodes"].append(reference(vertex))
    color = clone(coord,"tint")
    color.update(m_DisplayName="Tint",m_ShaderOutputName="Tint",m_Id=7)
    node["m_Slots"].insert(3,reference(color))
    graph["m_Edges"].append(connect(vertex,0,node,7))
    for name, mode in (("Light",2), ("Body",0), ("Crystal",0)):
        target["m_ZWriteControl"]=1 if name=="Crystal" else 2
        target["m_AlphaMode"]=mode
        raw = "\n\n".join(json.dumps(s,indent=4) for s in objects)
        raw = raw.replace("BasinProfile","CastSeconds").replace("BankOpacity","FlowStrength")
        (dest/(name+".shadergraph")).write_text(raw+"\n")
