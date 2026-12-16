# Spell Lab

[Open the editable Unity project](SpellLab.zip) · [Rebuild from the Skill](../../unity-effects-skill/references/spell-lab.md#generate-three-playable-spells) · [Inspect the verification record](Verification.json)

Unzip into an empty directory and open the project in Unity 6000.7.0f1. Open **Assets/SpellLab.unity** and enter Play Mode. Select a spell to restart it, Cancel to interrupt it, or Play all to cycle. The project contains three editable VFX Graphs, three generated Shader Graphs, their masks, a common HLSL function, the C# motion code and a UI Toolkit gallery. The gameplay effect is left to the subscriber of `SpellCast.Activated`.

## Tidal Bloom

![Three lights converge on a healing seal, triggering waves and two staggered layers of petals](Tide.webp)

Watch the bright fronts before the bloom opens. The ring in the water comes from the simulated field. Disable Impulse on SpellCast to compare the same petals and seal without the pressure disturbances.

## Frost Ward

![A ring of twelve three-dimensional crystals grows around a curved, hexagonal shield](Ward.webp)

The rotating bases establish near and far crystals. Turn off Form to expose the shell, then enable only Form to see the solid geometry and highlights.

## Storm Gate

![Orange electric discharges leap between three moving nodes around a violet spiral](Gate.webp)

Follow the endpoint during a strike. Each fork inherits its start from the live main path. The next event has a new route. The incoming filaments and outgoing sparks use independent drivers.

## What repeated

Three blank projects each created their own masks, editable VFX Graphs and generated Shader Graphs using URP 17.7.0 on Metal, Apple M6. Each ability supplied 217 samples at 60 Hz, including both rest frames. For each corresponding cast the three raw sequences matched byte for byte. The separate control sets and recovered take matched too. Graphs had new asset IDs in every project. The Shader Graph source and masks matched, while serialized VFX Graph bytes varied. These WebP previews are sampled at 20 Hz.

| Cast | Activation tick | Peak dynamic vertices | Peak live VFX particles | Last changed tick |
| --- | ---: | ---: | ---: | ---: |
| Tidal Bloom | 56 | 15,313 | 41 | 208 |
| Frost Ward | 59 | 5,017 | 46 | 204 |
| Storm Gate | 67 | 9,464 | 35 | 203 |

One cast was active at a time. Peak vertices count the procedural cast batches and exclude the preview stage. The test exercised isolated and omitted layers, changed seeds, shader and driver controls, two cancellation times, reuse and five button callbacks. An additional Play Mode test loaded the actual saved scene, checked the three activation events through a full cycle and clicked each control. Importing the exported assets in another clean project reproduced all three default sequences and control captures. Neither the counts nor the fixed clock measure achievable device frame rate.

## Standalone player comparison

[Reproduce the workload](../../unity-effects-skill/references/spell-lab.md#compare-player-load-and-shader-alternatives) using the [previous recipe](https://github.com/qinbatista/qin-unity-skills/tree/cd8206f/examples/spell-lab) and the [current export](SpellLab.zip). The macOS non-development Player ran on Apple M6, Metal, Unity 6000.7.0f1 and URP 17.7.0 with a 960 × 540 offscreen camera. Each group used 1, 10 or 30 visible instances and seeds starting at 1729. No image readback ran inside the timed playback intervals.

### Which look to keep

![Synchronized Unity renders of simplified, reference, lookup and high-detail shading for all three casts](Comparison.webp)

Watch the water around the petals, the hexagons on the shield and the thin lines inside the gate. Simplification strips out two water frequencies, part of the shield pattern and secondary moving filaments. The last column emphasizes highlights along the ice and petals. The lookup column replaces water noise with a bilinear 128 × 128 RFloat texture.

The [raw film comparison](Visual.json) uses the central 540 × 540 crop of all 217 samples at 60 Hz, before scaling or compression. The preview shows 15 frames per second. Lookup changes 207 Tide frames. Its mean absolute RGB error is 0.00579 on the 0–255 scale with a maximum channel difference of 16. The other two casts match exactly. Simplification gives a Tide error of 0.823 and extra detail gives 0.959. Pixel error measures fidelity to the current look. It cannot rank artistic quality. The approved shader remains the default for exact replay. Lookup is the closest tested alternative when a small visual change is acceptable.

### GPU cost of the four treatments

| 30 Tidal Bloom casts | [First sweep](Player.json) | [Reverse order](MetalRepeat.json) | [Fresh import](PlayerRebuilt.json) |
| --- | ---: | ---: | ---: |
| Simplified | 6.21 ms | 6.24 ms | 5.40 ms |
| Reference | 7.82 ms | 7.14 ms | 7.19 ms |
| Noise lookup | 6.28 ms | 5.99 ms | 6.67 ms |
| Extra detail | 7.59 ms | 7.63 ms | 8.01 ms |

Each entry is the median of 120 GPU samples at ticks 60, 96 and 154. Each sample divides a completed Metal command buffer's elapsed GPU time by three identical renders. All three sweeps together supplied 8,640 valid samples across four variants, three spells and two loads. The figures include the whole camera and stage. They exclude display presentation and cannot isolate the cost of a particular shader instruction. The fresh import overlapped other project imports during the later GPU tests. Even Ward with unchanged pixels had large timing variation. Use the first two sweeps for the controlled comparison and repeat on the target GPU before adopting a change.

### Playback and particle budgets

| 30 simultaneous casts | Median interval before → after | p99 before → after | Median advance CPU before → after | Peak particles | Graph capacity before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tidal Bloom | 27.27 → 9.69 ms | 29.52 → 15.72 ms | 24.10 → 7.50 ms | 41 | 128 → 48 |
| Frost Ward | 13.20 → 10.62 ms | 14.12 → 11.60 ms | 10.97 → 8.46 ms | 46 | 104 → 56 |
| Storm Gate | 20.73 → 8.98 ms | 22.26 → 10.25 ms | 18.66 → 7.20 ms | 35 | 96 → 40 |

Compare the [control](PlayerControl.json) with the [optimized export](Player.json), [second run](PlayerRepeat.json) and [clean rebuild](PlayerRebuilt.json). For equal work, measure 216 warmed intervals per ability at one simulation tick per render. Above 16.667 ms the control had 413 of 648 intervals and all three optimized runs had zero. Staggered starts gave 373 over budget before and 0, 2 and 3 afterward. With the actual elapsed clock the three optimized runs saw 5, 1 and 0 over budget, all in Tide. The longest of those live intervals was 18.57 ms. The uncapped clock also renders frames between simulation ticks. The allocation counter missed a known 4 KiB allocation in the Player, so its zero readings cannot establish allocation-free playback.

The [three new authoring projects](Verification.json) each matched all 651 standard frames and 126 control frames from 3.18.0. All 27 standalone images at the three counts matched the previous player in each optimized run. Particle limits total 144 slots across three short bursts, down from 328. The peaks come from single casts. Continuous graphs retain their limits. Capacity is a configuration value and does not measure GPU memory.

Tide keeps the grid topology, refreshes the wave response and skips faded strands. Gate shares 32 recent samples of the unseeded spiral while keeping the discharge paths independent. Fixed mesh arrays with 16-bit indices reduce reserved element storage per cast from 4,320,000 to 1,163,436 bytes. The shared vortex history uses 2,440,520 bytes once. These calculations exclude object headers, other simulation data, native allocations and GPU storage.

### First use and sustained playback

Two launch series ([first](Startup.json), [repeat](StartupRepeat.json)) compared six cold processes with six prepared processes. Median first Tide interval fell from 72.09 to 1.09 ms after a median 76.25 ms of loading work. All twelve launches reproduced the same Tide samples. Preparation shifts work into loading. Only the test harness opts into the preview.

![30 staggered instances in the mixed Player prelude](Mixed.png)

For the [one-minute mixed test](Mixed.json), ten groups each contained Tide, Ward and Gate, with 21 ticks between groups. After a fixed prelude and four seconds of warmup the test sampled the actual elapsed clock and recycled each instance with a new seed. The three prelude images matched across all runs. Both control passes exceeded 16.667 ms in every interval (3,267 and 3,280 intervals). The second control ran after all builds had finished. The optimized run exceeded the budget once in 53,519 uncapped intervals, peaked at 17.65 ms and completed 501 activations and 498 restarts. The counter checked every release against its expected tick. No mixed interval exceeded 33.33 ms.

The pool advances at 60 ticks per simulated second. Faster renders can show an unchanged tick, so the interval count cannot predict displayed FPS. The stopwatch runs for at least 60 s. The report sums intervals truncated to whole microseconds, which can undercount duration by less than one microsecond per interval.

The Android ARM64 IL2CPP Vulkan probe built and passed APK signature and package checks. No physical Android or iOS device was available. [Phone playback](../../unity-effects-skill/references/spell-lab.md#measure-on-an-android-phone), thermal throttling and mobile GPU timing remain unverified.

## Repeating a cast at different frame rates

[Run the same test](../../unity-effects-skill/references/spell-lab.md#verify-timing-and-repeatability) with the [full report](Verification.json) as the baseline. The [regression record](Regression.json) includes the earlier failure, a fourth independent creation and a fresh import of the ZIP. The single-cast previews above use the same standard films. The next table records the historical 3.17.0 to 3.18.0 change.

In [3.17.0](https://github.com/qinbatista/qin-unity-skills/tree/7c34f08/examples/spell-lab) the float accumulator could end three seconds on tick 179 at 24, 90 or 144 Hz. At 30 Hz the tick was correct but particle substeps could share the last driver value. Across seven schedules, 486 of 4,590 clock checks and 84 of 126 images differed from the expected tick or the 60 Hz film. These measurements used a test hook to feed controlled deltas to the previous Update loop.

In 3.18.0 the clock accumulates fractional ticks in double precision. The VFX Graph evaluates the driver on simulation time. The renderer skips unseen intermediate mesh uploads, while keeping the simulation and activation callbacks. Switching the driver to graph math changed 454 of 1,012,435,200 RGB channel values in the three original 60 Hz films. This version has a new reference.

Across four clean builds, all 18,360 clock checks and all 504 sampled images matched. The three full-length standard films and the corresponding controls also matched across builds. Reopening the exported ZIP in another empty directory reproduced the same six sequences and passed the 126 additional image comparisons.

| Cast | Old CPU at 30 Hz | New CPU at 30 Hz | Editor frame p99 | Longest frame |
| --- | ---: | ---: | ---: | ---: |
| Tidal Bloom | 149.54 ms | 75.82 ms | 1.18 ms | 1.66 ms |
| Frost Ward | 53.09 ms | 27.13 ms | 0.71 ms | 2.00 ms |
| Storm Gate | 108.43 ms | 57.28 ms | 1.02 ms | 1.90 ms |

CPU columns total the cast update calls over three simulated seconds at 30 Hz, comparing the original run with the median of the three rebuilds. The last two columns use the first rebuild's separate warmed, uncapped Editor playback on Metal at 960 × 540. The fourth project's repeat also showed zero intervals above 16.67 ms and zero managed bytes inside Advance. That Editor test covered one active cast. See the [standalone runs](#standalone-player-comparison) for concurrent playback and first use.

## Recovering motion from a separate take

![Reference, default settings and recovered motion at matching timestamps](TideMatch.webp)

The left panel shows a separate H.264 recording made with this same rig and modified motion settings. The middle is the standard cast. The right uses the recovered settings. The fitter saw the video, a fixed view and the known motion model. It used 14 bright-core observations and a provisional render for calibration. It did not use the reference settings. The visible difference is clearest before the first second.

| Held-out measure | Default | Recovered |
| --- | ---: | ---: |
| Mean radial error over 29 samples | 33.55 px | 0.33 px |
| Maximum radial error | 45.32 px | 0.73 px |

This measures the radius of three approaching lights. Across the active 452 × 452 crop during gathering, mean absolute channel error fell from 11.36 to 2.14 on the 0–255 scale. Exact native repeatability and approximate video reconstruction are different checks. The [full procedure and limits](../../unity-effects-skill/references/spell-lab.md#verify-independent-creation-and-recovery) describe the accepted input and the information that remains hand-authored.
