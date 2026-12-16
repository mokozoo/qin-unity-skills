#if UNITY_STANDALONE_OSX && !UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using System.Runtime.InteropServices;
using Qin.Spells;
using UnityEngine;

public sealed partial class SpellLoad
{
    [DllImport("SpellMeter")] static extern IntPtr MeterCallback();
    [DllImport("SpellMeter")] static extern int MeterRead(int index);

    IEnumerator Sweep()
    {
        IntPtr callback = MeterCallback();
        if (callback == IntPtr.Zero) throw new InvalidOperationException("Missing Metal renderer");
        using var output = File.CreateText(Path.Combine(folder, "gpu.csv"));
        output.WriteLine("ability,count,tick,index,gpu_us");
        int sample = 0;
        foreach (Ability ability in Enum.GetValues(typeof(Ability)))
        {
            foreach (int count in new[] { 1, 30 })
            {
                for (int i = count; i < pool.Length; i++)
                    if (pool[i]) pool[i].gameObject.SetActive(false);
                Begin(ability, count);
                yield return null;
                using var pixels = File.Create(Path.Combine(folder, $"{ability}-{count}.rgb"));
                for (int tick = 1; tick <= 180; tick++)
                {
                    for (int i = 0; i < count; i++) pool[i].Step();
                    yield return null;
                    if (tick != 60 && tick != 96 && tick != 154) continue;
                    for (int i = 0; i < 6; ++i) lens.Render();
                    SaveImage(pixels);
                    for (int i = 0; i < 40; ++i)
                    {
                        GL.IssuePluginEvent(callback, 0);
                        for (int draw = 0; draw < 3; draw++) lens.Render();
                        GL.IssuePluginEvent(callback, ++sample);
                        yield return null;
                    }
                    // The GPU can trail the producer by many frames. Flush before reading results.
                    for (int wait = 0; MeterRead(sample) == 0 && wait < 2000; wait++)
                    {
                        System.Threading.Thread.Sleep(1);
                        yield return null;
                    }
                    for (int i = sample - 39; i <= sample; i++)
                        output.WriteLine($"{ability},{count},{tick},{i},{MeterRead(i) / 3.0:F3}");
                    output.Flush();
                }
            }
        }
    }
}
#endif
