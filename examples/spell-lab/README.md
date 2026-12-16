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

## Repeating a cast at different frame rates

[Run the same test](../../unity-effects-skill/references/spell-lab.md#verify-timing-and-repeatability) with the [full report](Verification.json) as the baseline. The [regression record](Regression.json) includes the earlier failure, a fourth independent creation and a fresh import of the ZIP. The three previews above come from the second rebuilt project.

In [3.17.0](https://github.com/qinbatista/qin-unity-skills/tree/7c34f08/examples/spell-lab) the float accumulator could end three seconds on tick 179 at 24, 90 or 144 Hz. At 30 Hz the tick was correct but particle substeps could share the last driver value. Across seven schedules, 486 of 4,590 clock checks and 84 of 126 images differed from the expected tick or the 60 Hz film. These measurements used a test hook to feed controlled deltas to the previous Update loop.

In 3.18.0 the clock accumulates fractional ticks in double precision. The VFX Graph evaluates the driver on simulation time. The renderer skips unseen intermediate mesh uploads, while keeping the simulation and activation callbacks. Switching the driver to graph math changed 454 of 1,012,435,200 RGB channel values in the three original 60 Hz films. This version has a new reference.

Across four clean builds, all 18,360 clock checks and all 504 sampled images matched. The three full-length standard films and the corresponding controls also matched across builds. Reopening the exported ZIP in another empty directory reproduced the same six sequences and passed the 126 additional image comparisons.

| Cast | Old CPU at 30 Hz | New CPU at 30 Hz | Editor frame p99 | Longest frame |
| --- | ---: | ---: | ---: | ---: |
| Tidal Bloom | 149.54 ms | 75.82 ms | 1.18 ms | 1.66 ms |
| Frost Ward | 53.09 ms | 27.13 ms | 0.71 ms | 2.00 ms |
| Storm Gate | 108.43 ms | 57.28 ms | 1.02 ms | 1.90 ms |

CPU columns total the cast update calls over three simulated seconds at 30 Hz, comparing the original run with the median of the three rebuilds. The last two columns use the first rebuild's separate warmed, uncapped Editor playback on Metal at 960 × 540. The fourth project's repeat also showed zero intervals above 16.67 ms and zero managed bytes inside Advance. The test covers a single active cast. First use, multiple simultaneous effects, mobile frame presentation and other GPUs need their own measurements.

## Recovering motion from a separate take

![Reference, default settings and recovered motion at matching timestamps](TideMatch.webp)

The left panel shows a separate H.264 recording made with this same rig and modified motion settings. The middle is the standard cast. The right uses the recovered settings. The fitter saw the video, a fixed view and the known motion model. It used 14 bright-core observations and a provisional render for calibration. It did not use the reference settings. The visible difference is clearest before the first second.

| Held-out measure | Default | Recovered |
| --- | ---: | ---: |
| Mean radial error over 29 samples | 33.55 px | 0.33 px |
| Maximum radial error | 45.32 px | 0.73 px |

This measures the radius of three approaching lights. Across the active 452 × 452 crop during gathering, mean absolute channel error fell from 11.36 to 2.14 on the 0–255 scale. Exact native repeatability and approximate video reconstruction are different checks. The [full procedure and limits](../../unity-effects-skill/references/spell-lab.md#verify-independent-creation-and-recovery) describe the accepted input and the information that remains hand-authored.
