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

## Recovering motion from a separate take

![Reference, default settings and recovered motion at matching timestamps](TideMatch.webp)

The left panel shows a separate H.264 recording made with this same rig and modified motion settings. The middle is the standard cast. The right uses the recovered settings. The fitter saw the video, a fixed view and the known motion model. It used 14 bright-core observations and a provisional render for calibration. It did not use the reference settings. The visible difference is clearest before the first second.

| Held-out measure | Default | Recovered |
| --- | ---: | ---: |
| Mean radial error over 29 samples | 33.55 px | 0.33 px |
| Maximum radial error | 45.32 px | 0.73 px |

This measures the radius of three approaching lights. Across the active 452 × 452 crop during gathering, mean absolute channel error fell from 11.36 to 2.14 on the 0–255 scale. Exact native repeatability and approximate video reconstruction are different checks. The [full procedure and limits](../../unity-effects-skill/references/spell-lab.md#verify-independent-creation-and-recovery) describe the accepted input and the information that remains hand-authored.
