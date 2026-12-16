using UnityEditor.VFX;
using UnityEngine;
using UnityEditor.VFX.Operator;

// Installed alongside the shared graph author only for the three Spell Lab systems.
public static partial class QinParticleGraphAuthor
{
    // SpellCast stops these bursts after 33, 65 and 54 ticks. Continuous emitters keep their own limits.
    static partial void ApplyCastLimit(string subject, ref uint capacity)
    {
        if (subject == "Fountain") capacity = 48;
        if (subject == "Motes") capacity = 56;
        if (subject == "Embers") capacity = 40;
    }

    static partial void AnimateDriver(string subject, VFXParameter param, ref VFXSlot input, ref Vector2 position)
    {
        if (subject != "Fountain" && subject != "Motes" && subject != "Embers") return;
        VFXGraph graph = param.GetGraph();
        float y = position.y;
        // Simulation time advances on every Simulate, even when several steps share a render.
        var clock = Node<PeriodicTotalTime>(graph, -1760, y);
        // Total Time starts at zero on the first dispatch. Phase one starts on tick 48 or 1.
        float offset = (subject == "Fountain" ? 48f : 1f) / 60f;
        clock.inputSlots[0].value = 8f;
        clock.inputSlots[1].value = new Vector2(offset, 8f + offset);
        var frequency = Node<Multiply>(graph, -1490, y);
        frequency.SetOperandType(1, typeof(Vector3));
        frequency.inputSlots[1].value = XY(5, 4);
        Wire(clock.outputSlots[0], frequency.inputSlots[0]);
        var phase = Node<Add>(graph, -1230, y);
        phase.SetOperandType(0, typeof(Vector3));
        phase.SetOperandType(1, typeof(Vector3));
        phase.inputSlots[1].value = XY(0, Mathf.PI * .5f);
        Wire(frequency.outputSlots[0], phase.inputSlots[0]);
        var wave = Node<Sine>(graph, -970, y);
        wave.SetOperandType(typeof(Vector3));
        Wire(phase.outputSlots[0], wave.inputSlots[0]);
        var amplitude = Node<Multiply>(graph, -710, y);
        amplitude.SetOperandType(0, typeof(Vector3));
        amplitude.SetOperandType(1, typeof(Vector3));
        amplitude.inputSlots[1].value = XY(.44f, .24f);
        Wire(wave.outputSlots[0], amplitude.inputSlots[0]);
        var origin = Node<Add>(graph, -410, y);
        origin.SetOperandType(0, typeof(Vector3));
        origin.SetOperandType(1, typeof(Vector3));
        Wire(amplitude.outputSlots[0], origin.inputSlots[0]);
        Wire(origin.outputSlots[0], input);
        input = origin.inputSlots[1];
        position = new Vector2(-680, y + 280);
    }
}
