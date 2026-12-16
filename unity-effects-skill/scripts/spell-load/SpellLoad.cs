using System;
using System.Collections;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using Qin.Spells;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// Disposable player scene. Keep timing, image readback and CSV writes in separate intervals.
public sealed partial class SpellLoad : MonoBehaviour
{
    const int Width = 960, Height = 540;
    readonly SpellCast[] pool = new SpellCast[30];
    readonly Sample[] samples = new Sample[65536];
    int activations;
    string folder;
    Camera lens;
    RenderTexture target;
    Texture2D image;
    StreamWriter log;
    struct Sample
    {
        public int tick, vertices;
        public long wall, cpu, allocated;
    }

    static long Micros(long ticks) => (long)(ticks * (1000000.0 / Stopwatch.Frequency));
    void OnCue(Ability ability) => activations++;

#if UNITY_ANDROID && !UNITY_EDITOR
    void OnGUI()
    {
        if (target && Event.current.type == EventType.Repaint)
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), target, ScaleMode.ScaleToFit, false);
    }
#endif

    IEnumerator Start()
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        Application.runInBackground = true;
        Application.targetFrameRate = Application.isMobilePlatform ? 60 : -1;
        if (Application.isMobilePlatform) Screen.sleepTimeout = SleepTimeout.NeverSleep;
        long allocated = GC.GetAllocatedBytesForCurrentThread();
        GC.KeepAlive(new byte[4096]);
        bool allocationCounter = GC.GetAllocatedBytesForCurrentThread() - allocated >= 4096;
        QualitySettings.vSyncCount = 0;
        folder = Environment.GetEnvironmentVariable("QIN_SPELL_RESULT") ?? Application.persistentDataPath;
        Directory.CreateDirectory(folder);
        File.Delete(Path.Combine(folder, "done.txt"));
        File.WriteAllText(Path.Combine(folder, "device.txt"),
            $"{Application.unityVersion}\n{Application.platform}\n{SystemInfo.graphicsDeviceType}\n{SystemInfo.graphicsDeviceName}\n{allocationCounter}\n");
        log = new StreamWriter(Path.Combine(folder, "samples.csv"));
        log.WriteLine("ability,count,mode,frame,tick,vertices,frame_us,cpu_us,alloc");
        lens = gameObject.AddComponent<Camera>();
        gameObject.AddComponent<UniversalAdditionalCameraData>();
        transform.position = Vector3.back * 10;
        lens.orthographic = true;
        lens.orthographicSize = 3;
        lens.clearFlags = CameraClearFlags.SolidColor;
        lens.backgroundColor = Color.black;
        lens.allowHDR = false;
        target = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGB32);
        target.Create();
        lens.targetTexture = target;
        image = new Texture2D(Width, Height, TextureFormat.RGB24, false);
        new GameObject("Stage").AddComponent<SpellStage>();
        for (int i = 0; i < 12; i++) yield return null;
#if UNITY_STANDALONE_OSX && !UNITY_EDITOR
        string startup = Environment.GetEnvironmentVariable("QIN_SPELL_STARTUP");
        if (Environment.GetEnvironmentVariable("QIN_SPELL_MIXED") == "1")
        {
            yield return Mixed();
            log.Close();
            File.WriteAllText(Path.Combine(folder, "done.txt"), "complete");
            Application.Quit();
            yield break;
        }
        if (startup == "cold" || startup == "warm")
        {
            long start = Stopwatch.GetTimestamp();
            if (startup == "warm")
            {
                // Private preview with no gameplay listener. Stop before the cue at tick 56.
                Begin(Ability.Tide, 1);
                pool[0].Advance(52f / SpellCast.Rate);
                yield return null;
                lens.Render();
                yield return null;
                if (activations != 0 || pool[0].Tick != 52) throw new InvalidOperationException("Preload cue");
            }
            long prepare = startup == "warm" ? Micros(Stopwatch.GetTimestamp() - start) : 0;
            yield return Measure(Ability.Tide, 1, "first");
            yield return Pictures(Ability.Tide, 1);
            log.Close();
            File.WriteAllText(Path.Combine(folder, "prepare_us.txt"), prepare.ToString());
            File.WriteAllText(Path.Combine(folder, "done.txt"), "complete");
            Application.Quit();
            yield break;
        }
        if (Environment.GetEnvironmentVariable("QIN_SPELL_SWEEP") == "1")
        {
            yield return Sweep();
            log.Close();
            File.WriteAllText(Path.Combine(folder, "done.txt"), "complete");
            Application.Quit();
            yield break;
        }
#endif
        foreach (Ability ability in Enum.GetValues(typeof(Ability)))
        {
            foreach (int count in new[] { 1, 10, 30 })
            {
                for (int i = count; i < pool.Length; i++)
                    if (pool[i]) pool[i].gameObject.SetActive(false);
                yield return Measure(ability, count, "first");
                yield return Measure(ability, count, "repeat");
                yield return Measure(ability, count, "live");
                if (count == 30) yield return Measure(ability, count, "stagger");
                yield return Pictures(ability, count);
            }
        }
        log.Close();
        File.WriteAllText(Path.Combine(folder, "done.txt"), "complete");
        Application.Quit();
    }

    void Begin(Ability ability, int count)
    {
        activations = 0;
        int columns = count == 1 ? 1 : count == 10 ? 5 : 6;
        int rows = count / columns;
        for (int i = 0; i < count; ++i)
        {
            SpellCast cast = pool[i];
            if (!cast)
            {
                cast = new GameObject("Spell").AddComponent<SpellCast>();
                cast.manual = true;
                cast.Activated += OnCue;
                pool[i] = cast;
            }
            cast.gameObject.SetActive(true);
            float x = (i % columns - .5f * (columns - 1)) * (8.8f / columns);
            float y = (i / columns - .5f * (rows - 1)) * (5f / rows);
            cast.transform.localPosition = new Vector3(x, y, 0);
            cast.transform.localScale = Vector3.one * (count == 1 ? 1 : count == 10 ? .52f : .35f);
            cast.Cast(ability, (uint)(1729 + i));
        }
    }

    IEnumerator Measure(Ability ability, int count, string mode)
    {
        bool live = mode == "live";
        bool stagger = mode == "stagger";
        if (stagger)
        {
            Begin(ability, count);
            for (int i = 0; i < count; ++i)
                for (int k = 0; k < i; ++k) pool[i].Step();
            yield return null;
        }
        int n = 0;
        long previous = Stopwatch.GetTimestamp();
        do
        {
            long bytes = GC.GetAllocatedBytesForCurrentThread();
            long start = Stopwatch.GetTimestamp();
            if (n == 0 && !stagger) Begin(ability, count);
            else
            {
                float seconds = live ? Time.deltaTime : 1f / SpellCast.Rate;
                for (int i = 0; i < count; i++) pool[i].Advance(seconds);
            }
            long cost = Stopwatch.GetTimestamp() - start;
            bytes = GC.GetAllocatedBytesForCurrentThread() - bytes;
            yield return null;
            if (Application.isBatchMode) lens.Render();
            long end = Stopwatch.GetTimestamp();
            samples[n++] = new Sample {
                tick = pool[0].Tick, vertices = pool[0].Vertices, wall = end - previous,
                cpu = cost, allocated = bytes
            };
            previous = end;
        } while (pool[0].Playing && n < samples.Length);
        if (activations != count || pool[0].Playing || (!live && n != (stagger ? 216 : 217)))
            throw new InvalidOperationException($"{ability} {count} {mode} ticks or cues");
        for (int i = 0; i < n; i++)
        {
            Sample s = samples[i];
            log.WriteLine($"{ability},{count},{mode},{i},{s.tick},{s.vertices},{Micros(s.wall)},{Micros(s.cpu)},{s.allocated}");
        }
        log.Flush();
        yield return null;
    }

    IEnumerator Pictures(Ability ability, int count)
    {
        Begin(ability, count);
        yield return null;
        using var stream = File.Create(Path.Combine(folder, $"{ability}-{count}.rgb"));
        for (int k = 1; k <= SpellCast.LastTick; k++)
        {
            for (int i = 0; i < count; i++) pool[i].Step();
            yield return null;
            if (k != 60 && k != 96 && k != 154) continue;
            if (Application.isBatchMode) lens.Render();
            SaveImage(stream);
        }
        if (activations != count) throw new InvalidOperationException("Missing cue in visual replay");
    }

    void SaveImage(Stream stream)
    {
        var old = RenderTexture.active;
        try
        {
            RenderTexture.active = target;
            image.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
        }
        finally { RenderTexture.active = old; }
        byte[] rgb = image.GetRawTextureData();
        if (Array.TrueForAll(rgb, b => b == 0)) throw new InvalidOperationException("Empty player image");
        stream.Write(rgb, 0, rgb.Length);
    }
}
