# Record a Unity 3D lighting comparison

## Record a lighting comparison

When a user asks to test or record lighting, deliver matched Player evidence with a reason to adopt or reject each option. First [trace the active camera](rendering.md#trace-the-camera-and-frame) and [audit the receivers](rendering.md#read-a-scene-in-unity). A serialized setting can be overridden or stripped. Use the [car replay](https://github.com/qinbatista/UnityLightingSystem/blob/master/AI-INDEX.md) for the worked example and the receiving game’s own representative workload for its decisions.

1. Establish what must stay visible, which objects move, the frame target, API, hardware, resolution, scaler, AA, camera, light counts, reflection fallback and bake owner. Save versioned input hashes and the actual baseline. Label a reconstructed baseline explicitly.
2. In the [UnityCar checkout](https://github.com/qinbatista/UnityLightingSystem/tree/master/LightingBench) double-click `Run Lighting.command` or run `./Run\ Lighting.command --no-open` from its root on macOS. It stages a fresh project, bakes five scenes, builds a Metal Player, measures 46 cases and records a separate camera loop. Open the resulting `LightingBench/Runs/<id>/Results/index.html`. The game owns all content, camera paths, platform code and outputs. For another game adapt its workflow using [the matrix](#choose-controlled-pairs). Never replace that game's project settings with the example.
3. Check `state.json` for the actual path, render scale, MSAA, map counts, lamp mode, probe update counter and features. Read both Volume samples. Reject missing variants, errors, unexpected renderer fallback, absent shadowmask data and a local override that never changes. Check the active passes in the Frame Debugger for surprising results. Keep old runs as history.
4. Compare original on the left, candidate on the right. Match pose and render size. Give the FPS, P95 frame interval, CPU work and process percentage, GPU time and scope of utilization, sample counts, RSS and allocation readings. Use [the verifier](#check-the-current-inputs). Keep measurement, capture, encoding and scene loading separate. FrameTiming samples can arrive late. Deduplicate timestamps. Never derive an occupancy percentage from elapsed GPU time.
5. Check contact, highlights, missing lights, ghost shadows, temporal artifacts and disocclusion. Record each rejected alternative, its visual trade-off and its measured result. Distinguish full-rate throughput from target frame pacing. Repeat in reverse order on quiet target hardware when ranges overlap, contention is visible or a close result affects the choice. A single Mac run cannot set a mobile budget.

## Choose controlled pairs

| Question | Matched replay | Reject this conclusion |
| --- | --- | --- |
| What changed the pixel cost? | Compare 2× and 1× on the identical camera, then hold 1× for lighting. Report the combined showcase separately. | Credit all speedup to GI, a cheaper AO preset or new lights. |
| Which light must move? | Toggle the current light. Compare unshadowed, hard and soft spots with the same cone, then atlas caps. Check point and directional alternatives with their changed coverage documented. Move a light for the dynamic case. | A shadowless or dimmer receiver is automatically equivalent. |
| What should be baked? | Compare realtime direct, Mixed Baked Indirect, Shadowmask, Distance Shadowmask and fully baked with identical contributors. Reopen maps, inspect mask channels and test a shadow-distance crossing. Compare lightmap, probe and unlit receivers. Test real-time bounce with a moving key and matched background. | A fixed car sampling probes proves a driving car works. A near-only shot proves the distant transition. |
| Where should reflections come from? | Test environment fallback, baked and custom cubemaps, bounds, box projection, one refresh, every frame, time slicing and face resolution. Verify texture updates. Compare SSR linear distances and fades, then hierarchical tracing. | One warm capture includes its first-update spike. Lower resolution removes all six views. A probe box controls ray length. |
| Which path? | Record Forward, Forward+, Deferred and Deferred+ for few lights and many overlapping lights. Verify actual runtime mode, transparency and per-object light coverage. | Missing lights or path fallback count as an optimization. |
| Which Volume control matters? | Disable Global Volume and camera post separately. Toggle AO feature, mode, range and quality. Cross a Local Volume twice with its layer excluded then included. Inspect trigger, priority, weight, actual stack and renderer dependency. | A zero override proves the pass stopped. Runtime colliders added after Volume activation are detected automatically. |

In URP 17.7 a dynamically added collider needs `Volume.UpdateColliders()` after attachment. Use a known camera trigger. In the car example the excluded layer reads 0 inside and outside. The included layer reads 1 inside and 0 outside. Confirm this negative control again after camera, layer or package changes.

## Check the current inputs

After [setting up Qin Optimization](https://github.com/qinbatista/qin-optimization-skill), run the installed verifier with the game and one complete report directory. A published example is available under `LightingBench/Results`.

```sh
python3 -B "<pack>/unity-performance-skill/scripts/lighting_results.py" "<car checkout>" "<car checkout>/LightingBench/Results"
```

Read [the evidence contract](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/lighting-results.md#verify-a-lighting-run). Require matched hashes, complete windows and a visual review. On stale, incomplete or invalid inputs, preserve the old record, update the game index, rebuild and remeasure. Repeat the live dependency scan for new scenes, materials, lights, bake settings, Quality overrides, Renderer Features, camera stacks or target hardware. This tool only knows the recorded files. Keep an unmeasured option open.

Use [the measured case](https://github.com/qinbatista/qin-optimization-skill/blob/main/examples/car-lighting/README.md#replay-the-car) to calibrate decisions. On that static display, capturing six faces every frame cost far more than the baked probe. The benefit of 1× came from reducing rendered pixels. The low GTAO preset did not reliably improve the first run. Inspect the matching game before recommending any of these choices.
