#if UNITY_STANDALONE_OSX && !UNITY_EDITOR
using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using Qin.Spells;
using UnityEngine;

public sealed partial class SpellLoad
{
    // Ten staggered groups of all three abilities. Count a cue only when a cast crosses its own gate.
    static readonly int[] CueTicks = { 56, 59, 67 };
    int expected, restarts;

    void AdvanceGroup(float seconds)
    {
        for (int i = 0; i < pool.Length; i++)
        {
            SpellCast cast = pool[i];
            int gate = CueTicks[i % 3];
            int previous = cast.Tick;
            cast.Advance(seconds);
            if (previous < gate && cast.Tick >= gate) ++expected;
            if (!cast.Playing)
            {
                cast.Cast((Ability)(i % 3), (uint)(1729 + i + 30 * ++restarts));
            }
        }
        if (expected != activations) throw new InvalidOperationException("Mixed ability cue drift");
    }

    IEnumerator Mixed()
    {
        Begin(Ability.Tide, pool.Length);
        for (int i = 0; i < pool.Length; ++i)
        {
            SpellCast cast = pool[i];
            cast.Cast((Ability)(i % 3), (uint)(1729 + i));
            int offset = (i / 3) * 21;
            for (int step = 0; step < offset; ++step) cast.Step();
            if (offset >= CueTicks[i % 3]) ++expected;
        }
        // Check a deterministic prelude before switching to the actual player clock.
        using (var stream = File.Create(Path.Combine(folder, "Mixed.rgb")))
        {
            for (int i = 1; i <= 90; i++)
            {
                AdvanceGroup(1f / SpellCast.Rate);
                yield return null;
                lens.Render();
                if (i % 30 == 0) SaveImage(stream);
            }
        }
        long warm = Stopwatch.GetTimestamp();
        while (Stopwatch.GetTimestamp() - warm < 4 * Stopwatch.Frequency)
        {
            AdvanceGroup(Time.deltaTime);
            yield return null;
            lens.Render();
        }
        int cues = activations, cycles = restarts, n = 0;
        var records = new (int cues, int restarts, long wall, long cpu)[samples.Length];
        long start = Stopwatch.GetTimestamp(), previous = start;
        do
        {
            long begin = Stopwatch.GetTimestamp();
            AdvanceGroup(Time.deltaTime);
            long cost = Stopwatch.GetTimestamp() - begin;
            yield return null;
            lens.Render();
            long end = Stopwatch.GetTimestamp();
            records[n++] = (activations - cues, restarts - cycles, end - previous, cost);
            previous = end;
        } while (previous - start < 60 * Stopwatch.Frequency && n < records.Length);
        using var csv = File.CreateText(Path.Combine(folder, "mixed.csv"));
        csv.WriteLine("frame,cues,restarts,frame_us,cpu_us");
        for (int i = 0; i < n; i++)
        {
            var s = records[i];
            csv.WriteLine($"{i},{s.cues},{s.restarts},{Micros(s.wall)},{Micros(s.cpu)}");
        }
    }
}
#endif
