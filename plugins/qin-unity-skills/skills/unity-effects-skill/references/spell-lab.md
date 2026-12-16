# Spell Lab

## Generate three playable spells

Use this fixed set of authored recipes to test whether the same brief survives fresh Unity authoring. The inputs are the [editable studies](../scripts/spell_study.py), [motion controller](../assets/SpellLab/SpellCast.cs), geometry functions below, [mesh streams](../assets/SpellLab/SpellMesh.cs), [surface calculation](../assets/SpellLab/SpellSurface.hlsl), [unlit node layout](../assets/fluid-mixer/TopDown/TopDownSurface.shadergraph), the [particle graph author](../scripts/particle-graph-trials/QinParticleGraphAuthor.cs) and Unity package shaders. No previous generated graph, game asset, recording or import cache is needed to build the three standard casts.

Run in a [tagged workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations) with Python 3.11+, Pillow, NumPy, Unity CLI, the 6000.7.0f1 Editor and GPU compute. Use FFmpeg with libx264 and ffprobe for the full comparison. The runner selects URP, VFX Graph and Shader Graph 17.7.0 and Test Framework 1.9.0. Set `PACK` to the grouped installation root. Under the workspace's `exec`, pick a fresh direct child of `UNITY_TASK_RUN`.

```sh
qin-python -B "$PACK/unity-effects-skill/scripts/replay_spells.py" "$UNITY_TASK_RUN/spells" --single
```

[The runner](../scripts/replay_spells.py) generates assets in one empty project, runs Play Mode and [exports the project](../scripts/SpellExport.cs) as SpellLab.zip. Unpack into an empty folder, open the project and play **Assets/SpellLab.unity**. Before packaging, the runner reloads the saved scene, observes all three activation events across 700 frames and sends five pointer clicks. Start automatic playback in Update after the dependent components have initialized. A scene can enable the gallery before the cast's Awake even when the scripted fixture constructs the cast first. The [UI Toolkit gallery](../assets/SpellLab/SpellGallery.cs) cycles through all three. Click a name to replay that cast, Cancel to release the visible tail or Play all to resume the loop. The [stage](../assets/SpellLab/SpellStage.cs), [theme](../assets/SpellLab/SpellLab.tss), orthographic camera and menu item **Tools → Qin → Create spell lab** are preview fixtures.

| Ability | Space and trigger | Independent jobs | Control |
| --- | --- | --- | --- |
| [Tidal Bloom](../assets/SpellLab/Tide.cs) | Planar XY healing seal. Activate at tick 56. | Three curved currents converge. Three impulses feed a damped 97 × 97 height and velocity grid. Twelve petals grow in two phases. Fountain droplets respond to gravity. | Disable the impulses. The propagating water response disappears while the petal geometry remains. This patch models shallow surface waves. |
| [Frost Ward](../assets/SpellLab/Ward.cs) | XYZ barrier with an elevated view. Activate at tick 59. | Twelve tapered crystals grow from a rotating base. Their depth-writing faces occlude a curved hexagonal shell. A snowflake follows the hold. Motes converge without gravity. | Disable crystal growth and compare the newly exposed shell. The projected highlight widths use the fixture view. |
| [Storm Gate](../assets/SpellLab/Gate.cs) | Spatial opening projected to an ellipse. Activate at tick 67. | Nested filaments spiral inward. Three rim nodes conduct fast discharges with persistent paths per pulse, delayed forks and decaying brightness. Embers drift upward under drag. | Disable discharges. The moving nodes and inward flow continue. Change the seed to move the forks. |

Attach `Qin.Spells.SpellCast` to an unscaled anchor for one active cast. Keep the generated Resources/QinSpells folder with the runtime assembly. Call `Cast(Ability.Tide, 1729)`, `Cast(Ability.Ward, 1729)` or `Cast(Ability.Gate, 1729)`. Subscribe to `Activated` for the cue. The game determines actual healing, protection or transport. Calling Cast again replaces the current preview. Call Cancel and let Playing finish for a soft interruption. Clear the event subscription on teardown. With Manual enabled, supply one Step per 1/60 second. The seed varies decorative paths without changing the release gate.

The [graph builder](../scripts/spell_graph.py) repurposes the template's Universal Unlit target and custom function, wires vertex color and four UV channels, and binds the live seconds, flow and opacity controls. Light uses additive blending, Body uses transparent color and Crystal also writes depth. The generated particle systems use the package VFXDefault Shader Graph with independent mask textures. The VFX Graph supplies secondary particles. The wave solver and connected geometry are handwritten C# and HLSL. Keep those dependencies when transferring an effect.

## Verify independent creation and recovery

Run [the same command](#generate-three-playable-spells) with a new directory and omit `--single`. For two concurrent isolated project imports on a suitable host append `--workers 2`. Keep the default of one worker on a resource-constrained machine. The full suite needs space for four Unity projects, import caches and raw captures. The [recordings, editable package and measured example](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/spell-lab) show the expected outcome.

1. Regenerate and decode the three motion studies twice. Compare exposure times and pixels. Register the moving emitter, the crystal bases and the opening on their own clocks. Use [independent creation](graph-and-shader.md#rebuild-from-declared-inputs) for the runtime assets.
2. In a pilot project record a separate Tide take with changed radius and duration. The [fitter](../scripts/fit_tide.py) receives RGB video and the known camera, anchor, path model and clock. It fits only odd frames 13 through 39. One provisional render estimates the bias from trailing light. Pass the two inferred numbers to fresh instances. To substitute a compatible take pass `--reference /absolute/path/to/Tide.mp4`. Use the same framing, fixed seed, uninterrupted 217 samples at 960 × 540 and 60 Hz, including both rest endpoints. For other effects [define new landmarks and recover motion](../../unity-vfx-skill/references/natural-motion.md#recover-motion-from-video).
3. Generate three independent URP receivers. In each one [render both casts and controls](../scripts/SpellCapture.cs). Check first motion, active hold, release, particle population and clearance. Render field, form, accents and particles alone, then omit each. At ticks 76, 92 and 115 perturb the driver, material clock and seed individually. Reuse the instance and cancel at ticks 34 and 87. Test all five controls.
4. [Check the outputs](../scripts/verify_spells.py). The fixture requires distinct Unity asset IDs, identical generated shader and mask bytes, exact raw RGB equality between like takes on the same host, visible differences for each control, no residual at rest and an intermediate cancellation sample dimmer than its start. VFX Graph serialization includes local references that vary between projects. Compare the 29 held-out radius observations against the reference at their original times. Require at most 2 px mean and 4 px maximum error and at least 35% improvement in the gathering crop's mean RGB error over the default. Inspect Verification.json and the on-screen paths before claiming agreement.
5. For a failed case inspect the step's CLI and Editor logs and tests.xml. In this fixture a disabled camera could report 41 live particles while the isolated render was blank. Keep the capture camera rendering throughout the simulation. Comparing both the isolated pass and its omission catches that defect. Likewise, continued geometric growth can brighten the middle of a cancellation. Arrest growth and ease the gate from its current state.

The fixed-seed results apply to these authored recipes on one tested renderer. The video check measures two parameters of the same rig. New footage, incompatible rigs, arbitrary text prompts and new devices need their own evaluation. Profile dynamic mesh uploads, VFX capacity, transparent overdraw and per-instance simulation cost before enabling simultaneous casts in a game.

## Verify timing and repeatability

For a repeat request, reuse the saved recipe. Record the source revision, case or reference, shader properties and masks, particle drivers, seed, layer switches, event ticks, camera, resolution, color space, renderer and package versions. Keep the same seed on replay. Give deliberate variations their own recipe and reference. For a new effect, first [rebuild from declared inputs](graph-and-shader.md#rebuild-from-declared-inputs), review the result and save that baseline with the receiving project. Repeating prose alone leaves these choices open.

Use the [tagged setup and project requirements](#generate-three-playable-spells). Set `BASELINE` to the absolute path of the previously accepted Verification.json. For these three unchanged Spell Lab recipes use [the published record](https://github.com/qinbatista/qin-unity-skills/blob/master/examples/spell-lab/Verification.json) on the matching renderer or an approved local record on the target host. Keep it outside the new output folders.

```sh
runner="$PACK/unity-effects-skill/scripts/replay_spells.py"
qin-python -B "$runner" "$UNITY_TASK_RUN/rebuild" --profile --baseline "$BASELINE"
qin-python -B "$runner" "$UNITY_TASK_RUN/check" --single --baseline "$BASELINE"
```

- The full run tests [three independent creations and a separate video fit](#verify-independent-creation-and-recovery). A single run builds one new project. Both check three standard RGB sequences, three control sequences, Shader Graph files and masks against the prior report. Expect new Unity IDs and project-local VFX serialization. A new renderer may need a separate visual review. For the first run without a prior record, omit `--baseline` and label the result as a new candidate.
- [SpellPacing.cs](../scripts/SpellPacing.cs) drives the same `Advance(deltaSeconds)` as Update. In manual mode supply elapsed game time once per render or use Step for one explicit tick. Never drive both. The 60 Hz simulation keeps all steps and publishes the mesh at the last step and at subscribed activation events. The [Spell Lab graph extension](../scripts/SpellDriver.cs) evaluates the moving emitter or attractor at each simulation step. Driver is an additive offset. Regenerate the three graphs together with SpellCast when updating older exports.
- For each ability, [check every call](../scripts/spell_pacing.py) at simulated 24, 30, 60, 90, 120 and 144 Hz and a repeating uneven schedule with gaps up to 66.7 ms. Compare the release tick and raw 960 × 540 RGB at 0.5 s intervals through 3 s against the single-step film. A late tick, changed pixel or missing sample fails. Above 60 Hz a render can repeat a tick. Below 60 Hz fewer distinct frames are displayed.
- `--profile` additionally measures one warmed real-time playback per ability in the first receiver with the capture clock off and no pixel readback. Inspect `pacing` in Verification.json for actual Editor intervals, CPU time on advancing calls and managed bytes in Advance. The run fails if the 99th percentile exceeds 16.67 ms or any interval exceeds 33.33 ms. Inspect the worst frame and over-budget counts too. In a game, measure first use, concurrent casts, GPU time and presentation on the target device separately.

If only the elapsed clock misses, inspect the fractional remainder at the first wrong tick. If time agrees but particles drift at lower rates, isolate the particle layer and compare its driver at every substep. Multiple simulation steps within one render can share a single exposed property value. Keep that motion inside the simulation. If all runs agree with one another but differ from the stored record, identify the changed input before replacing it.

## Compare player load and shader alternatives

Use the [standalone player probe](../scripts/profile_spell_player.py) for a question about visible quality, GPU work or simultaneous casts. Pin the same camera, target device and seed sequence. Use the [timing procedure](#verify-timing-and-repeatability) first. Work in the tagged run and use only trusted local Spell Lab exports. The probe imports each archive into an empty project and compiles its scripts. The runtime ZIP contains no probe, Metal plug-in or benchmark scene.

On macOS use Xcode, the 6000.7.0f1 Editor with Mac Build Support and a working Metal GPU. The runner compiles the [native timing plug-in](../scripts/spell-load/SpellMeter.mm) against the installed Editor headers. For a different Hub location pass `--headers` with the absolute PluginAPI directory. Use an earlier approved ZIP for `CONTROL` and the freshly generated ZIP for `CANDIDATE`.

```sh
load="$PACK/unity-effects-skill/scripts/profile_spell_player.py"
qin-python -B "$load" "$UNITY_TASK_RUN/control" "$CONTROL"
qin-python -B "$load" "$UNITY_TASK_RUN/candidate" "$CANDIDATE" --variants --startup --baseline "$UNITY_TASK_RUN/control/Player.json"
```

1. [Build the non-development player](../scripts/spell-load/SpellLoadBuild.cs). The [playback scene](../scripts/spell-load/SpellLoad.cs) targets 960 × 540. It uses distinct seeds for 1, 10 and 30 visible instances of each ability, with smaller anchors in overlapping rows for the larger groups. In batch mode explicitly render the camera. Check the actual RGB output before interpreting timings.
2. Compare the first activation, a repeat on the pool, normal elapsed time and 30 casts staggered one tick apart. The first Tide frame includes initial pipeline setup. Subsequent groups reuse resources. Use the 216 fixed intervals per repeat for matched work. The uncapped live pass also includes renders between simulation ticks. Inspect over-budget counts and the worst interval in each mode. A counter that misses the allocation control cannot prove zero allocations.
3. [Measure the GPU separately](../scripts/spell-load/SpellSweep.cs) at ticks 60, 96 and 154 with one or 30 casts. Warm each view, then time 40 groups of three renders at the same tick. Use Metal command-buffer completion timestamps and divide by three. Reject split, missing and nonpositive samples. This measures the whole offscreen camera workload including the backdrop. CPU simulation, screen presentation and isolated fragment cost require separate evidence.
4. With `--variants`, compare [simplified shading, the reference, a lattice texture and extra accents](../scripts/spell-load/variants.py). Toggling a detail or baking a function can change other costs. Inspect the [animated comparison and measurements](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/spell-lab) with the subject in motion. Repeat measurements if the apparent margin is close to run-to-run variation. Preserve the approved result if an alternative fails the required image or timing check.
5. Inspect Player.json and the [result checks](../scripts/spell-load/results.py). The reference render must match the normal camera captures and the prior report byte for byte. Alternate looks stay separate. A completed comparison can still report slow frames. Check frame budgets before integration.

Use `--startup` for six fresh processes in a balanced order with three cold and three prepared launches. The private Tide preview advances to tick 52 in the loading phase, renders offscreen and restarts before the first activation at tick 56. Measure preparation and the first user-visible cast separately. Check all six image hashes. Keep any gameplay listeners off the private preview. The exported gallery does no hidden preload.

For a sustained test use the [mixed cast loop](../scripts/spell-load/SpellMixed.cs). It starts ten groups of three different abilities, offsets successive groups by 21 ticks and checks every activation against its release tick. It compares a fixed three-frame prelude, then warms the pool for four seconds and records a full minute with the normal elapsed clock. Keep other builds and recordings off the test machine during this comparison.

```sh
qin-python -B "$load" "$UNITY_TASK_RUN/mixed-before" "$CONTROL" --mixed
qin-python -B "$load" "$UNITY_TASK_RUN/mixed-after" "$CANDIDATE" --mixed --baseline "$UNITY_TASK_RUN/mixed-before/Mixed.json"
```

Size particle graphs for the actual emission window. This fixture stops bursts at ticks 81, 66 and 55. Its [burst overrides](../scripts/SpellDriver.cs) do not change the continuous systems. Check live peaks against each new cap and compare the whole cast to the old film. Verify the specific texture slot in each exported graph. A mask from another export can turn ice motes into rectangles while the particle count still looks correct.

Keep the planar grid topology resident and upload the varying wave response. Retire fully faded ribbons. Cache only the exact unseeded vortex geometry for the same local time. Seeded discharge paths, particle simulation, cancellation and cues remain per instance. If new controls affect that geometry, include them in the cache key or disable the history and compare the full films again.

### Measure on an Android phone

With Unity Android Build Support, SDK, NDK and OpenJDK installed, use the same runner with a fresh output and `--android`. It produces an ARM64 IL2CPP Vulkan test APK. Use a compatible development device that can run the graphs. On an authorized connected device with the test package name available, install and run the probe. Keep the screen on and the test in the foreground. The run exits when all cases have completed.

```sh
qin-python -B "$load" "$UNITY_TASK_RUN/mobile" "$CANDIDATE" --android
adb -s "$SERIAL" install "$UNITY_TASK_RUN/mobile/SpellLoad.apk"
adb -s "$SERIAL" shell monkey -p com.qin.spellload 1
# After completion, pull the data into the tagged workspace.
adb -s "$SERIAL" pull /sdcard/Android/data/com.qin.spellload/files "$UNITY_TASK_RUN/phone"
qin-python -B "$PACK/unity-effects-skill/scripts/spell-load/results.py" "$UNITY_TASK_RUN/phone"
```

The [reader](../scripts/spell-load/results.py) checks the Android and Vulkan identifiers, done.txt, device.txt, samples.csv and nine RGB files. Keep the first Player.json for the same phone and pass it to the next run with `--baseline`. Use the same device, display settings and thermal conditions for both builds. Inspect actual presentation and the mobile GPU separately. Only report physical device measurements from an observed device run. Remove a task-only install after verification using the selected project's device workflow.
