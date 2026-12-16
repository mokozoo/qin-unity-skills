using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using UnityEngine;
using NUnit.Framework;
using Qin.Spells;

// Use the normal cast clock under controlled schedules, then measure with no capture clock or readback.
public sealed partial class SpellCapture
{
    static readonly int[] Rates = { 60, 30, 24, 90, 120, 144, 0 };
    static readonly int[] Uneven = { 3, 9, 24, 48, 12, 4, 20 }; // 120 units at 720 Hz.

    IEnumerator Pacing(string folder)
    {
        Directory.CreateDirectory(folder);
        int previous = Time.captureFramerate;
        List<string> log = new List<string> { "ability,rate,boundary,tick,errors,release,calls,cpu_us,alloc" };
        int release = 0;
        Action<Ability> record = _ => release = cast.Tick;
        cast.Activated += record;
        try
        {
            cast.layers = Parts.All;
            foreach (Ability ability in Enum.GetValues(typeof(Ability)))
            {
                foreach (int rate in Rates)
                {
                    release = 0;
                    cast.Cast(ability);
                    int elapsed = 0, wrong = 0, calls = 0;
                    long cost = 0, bytes = 0;
                    using var frames = File.Create(Path.Combine(folder, ability + "-" + rate + ".rgb"));
                    while (elapsed < 2160)
                    {
                        int units = rate == 0 ? Uneven[calls % Uneven.Length] : 720 / rate;
                        elapsed += units;
                        long allocated = GC.GetAllocatedBytesForCurrentThread();
                        long start = Stopwatch.GetTimestamp();
                        cast.Advance(units / 720f);
                        cost += Stopwatch.GetTimestamp() - start;
                        bytes += GC.GetAllocatedBytesForCurrentThread() - allocated;
                        calls++;
                        if (cast.Tick != elapsed / 12) wrong++;
                        yield return null;
                        if (elapsed % 360 != 0) continue;
                        Save(frames);
                        log.Add($"{ability},{rate},{elapsed/12},{cast.Tick},{wrong},{release},{calls},{Micros(cost)},{bytes}");
                    }
                }
            }
            File.WriteAllLines(Path.Combine(folder, "cadence.csv"), log);
            if (Environment.GetEnvironmentVariable("SPELL_PROFILE") == "1")
            {
                Time.captureFramerate = 0;
                yield return ProfileCast(folder);
            }
        }
        finally
        {
            cast.Activated -= record;
            Time.captureFramerate = previous;
        }
    }

    static long Micros(long ticks) => (long)(ticks * (1000000.0 / Stopwatch.Frequency));

    IEnumerator ProfileCast(string folder)
    {
        List<string> data = new List<string> { "ability,frame,tick,frame_us,cpu_us,alloc" };
        var samples = new (int tick, long frame, long cpu, long bytes)[65536];
        foreach (Ability ability in Enum.GetValues(typeof(Ability)))
        {
            cast.Cast(ability);
            for (int j = 0; j < 12; j++) yield return null;
            int count = 0;
            long previous = Stopwatch.GetTimestamp();
            while (cast.Playing && count < samples.Length)
            {
                long before = GC.GetAllocatedBytesForCurrentThread();
                long start = Stopwatch.GetTimestamp();
                cast.Advance(Time.deltaTime);
                long cost = Stopwatch.GetTimestamp() - start;
                long bytes = GC.GetAllocatedBytesForCurrentThread() - before;
                yield return null;
                long now = Stopwatch.GetTimestamp();
                samples[count++] = (cast.Tick, now - previous, cost, bytes);
                previous = now;
            }
            Assert.IsFalse(cast.Playing, $"{ability} stuck on {cast.Tick} at dt {Time.deltaTime}");
            for (int k = 0; k < count; k++)
            {
                var x = samples[k];
                data.Add($"{ability},{k},{x.tick},{Micros(x.frame)},{Micros(x.cpu)},{x.bytes}");
            }
        }
        File.WriteAllLines(Path.Combine(folder, "frames.csv"), data);
    }
}
