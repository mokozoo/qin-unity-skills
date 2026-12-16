# Natural motion in Unity

[Download the Unity source](NaturalMotion.zip) · [Run the studies](#run-the-interactive-studies) · [Compare the fountain with the original](#from-footage-to-motion)

Open a clip to see each phase of its motion. The fourth example contains two brief lightning flashes. The five annotated animations show 23 seconds of motion at 20 samples per second, drawn from the 1280 × 720 Unity render at 60 samples per second. Start times are relative to playing the examples in order.

[![Water impact with labeled phases](Water.webp)](Water.webp)

| Start | Clip | What to watch | Observed control |
| --- | --- | --- | --- |
| 0 s | [Water impact](Water.webp) | A drop depresses the pool. The lip rises, the central column rebounds and returning spray adds smaller waves. | The first displacement above 1 mm in magnitude reached probes at the center, 1 m, 2 m and 3 m at 0.60, 0.90, 1.45 and 2.05 s. Muting impulses left all four probes flat. All 22 secondary drops landed. |
| 4 s | [Drifting feather](Feather.webp) | Watch projected width as the vane rolls. The flexible tip trails the shaft through four lateral reversals. | At frame 140 the center was 0.2675 m high with gravity and 2.5122 m without it. Both retained the same air movement. |
| 9 s | [Gravity-free flow](Stream.webp) | Two colored populations intertwine. Short sparks lead fading histories. | Removing twist changes depth while leaving the feed active. The first tracer's forward speed varied from 1.016 to 1.564 scene units per second. All 480 tracers drained. |
| 14 s | [Branching lightning](Lightning.webp) | The leader descends, the connected channel brightens upward, then a weaker pulse follows the same route. The next event chooses new branches. | The two events generated 43 and 44 channels including the trunk. Turning off the return left the leader and removed its bright response. |
| 18 s | [Fountain](Fountain.webp) | Watch steady emission followed by a single pulse. Fine spray and landing flecks share the water surface with the main beads. | The first group contains 63 primary drops and the short pulse contains 21. All 84 landed. Removing gravity prevented the landing events. |

## Run the interactive studies

Extract [NaturalMotion.zip](NaturalMotion.zip) into the root of an empty Unity Built-in Render Pipeline project or copy the [source folder](../../unity-vfx-skill/assets/NaturalMotion) into Assets. In an empty scene use **Tools → Qin → Set up motion preview**. Select the new camera, choose **Subject**, open a 16∶9 Game view and press Play. The preview camera fills the view. The examples require a graphics device and the Image Conversion module.

1. Switch **Layers** between Body, Detail, Light, their combinations and All. Disable one contribution at a time and look at the same point in the motion.
2. Lower **Speed** or enable **Scrub** and move **Position** in either direction. Try the water rebound near 19%, the feather's change of width near 47% and the first lightning return near 23%.
3. Toggle **Control** to suppress the named driver. Change **Seed** to regenerate variation. The short fountain pulse preserves its measured launches, while the first jet and fine spray vary. Disable and re-enable the component to check restart.

These examples use C#, dynamic geometry, an evolving GPU height field and ShaderLab. They are editable motion studies for the Built-in pipeline. For game integration, carry the driver and response into the receiving project's [VFX Graph workflow](../../unity-vfx-skill/references/particles.md#design-one-vfx-graph) and its own renderer. The [five existing URP particle graphs](../particle-graphs/README.md) remain available separately.

## From footage to motion

The [source movie](../particle-graphs/Comparison.mp4) is the repository's earlier VFX Graph recording. The example uses **Fountain → Creation 1 → Pulse**, 12.00–14.00 s. Compare the first panel in that interval to the [finished clip](Fountain.webp) beginning at 2.35 s. Set Layers to Body to isolate the simulated droplets. Then restore Detail and Light to show the secondary spray, pool, atmosphere and light. The replay saves the corresponding two seconds of isolated motion in `first/output/Fountain/pulse.rgb` at 60 samples per second.

The source is encoded at 20 fps but the pulse advances in 0.10 s steps, beginning at a displayed 0.10 s. The crop starts at (8, 104) and covers 496 × 434 pixels. The new view shares the centerline and aperture height. We fitted a common downward acceleration of about 894 image pixels/s² across rising and falling droplets. Assuming 9.81 m/s² gives about 91 pixels/m. For 21 tracks we estimated release time, offset, two velocity components and a visibility envelope. The [solver](../../unity-vfx-skill/assets/NaturalMotion/Fountain.cs) evaluates flight continuously between measurements and triggers a surface impulse on landing. It reads no video frames.

The comparison uses 20 paired instants from native frame 141, then every sixth frame. Both runs contained droplets at 15 of those instants. [Per-sample measurements](FountainComparison.json) use a blue-channel threshold above 96 on the black background. Positions are expressed in original image pixels. For the 15 active samples, the mean absolute differences were **0.49 px** for the upper edge, **1.25 px** for median height and **5.05 px** for fan width. Both median heights peaked at **0.90 s**. The highest individual simulated bead peaked earlier, at 0.80 s. Total projected foreground area was 98.89% of the reference.

The upper edge is the third percentile of vertical coordinates. Fan width spans the third through 97th horizontal percentiles. The largest width difference was 66.43 px at 1.40 s, when only 61 original pixels were visible and a few outer pixels changed the percentile. Small differences in the fading tips and specular highlights remain. These measurements describe the fitted, isolated pulse. The final environment is original. A different camera, moving background or unrelated clip needs its own landmarks, extraction and independent checks.

## Evidence and limits

The [replay instructions](../../unity-vfx-skill/references/natural-motion.md#replay-five-motion-examples) cover two fresh projects, optional Play Mode tests and driver controls. The [verification record](Verification.json) contains the raw RGB sequence digests, decoded timing-study digests, layer differences and measured trajectories. Each run had **1,380 frames** across all five shots on Unity 6000.7.0f1 using Metal on Apple M6. The two complete frame sequences matched byte for byte. The camera tests in a separate project exercise all five subjects, driver controls, layer selection, backward scrubbing and reactivation.

To reproduce the video comparison after replay, run the [comparison script](../../unity-vfx-skill/scripts/compare_fountain.py) inside the same allocated workspace. Set `REPO` to this checkout and use the replay directory that contains `verification.json`. This step requires Python 3.11 or newer, NumPy and FFmpeg.

```sh
qin-python -B "$REPO/unity-vfx-skill/scripts/compare_fountain.py" \
  "$REPO/examples/particle-graphs/Comparison.mp4" "$UNITY_TASK_RUN/motion"
```

- The water model follows [free-surface wave propagation](https://web.mit.edu/fluids-modules/waves/www/material/chap-1.pdf#page=7) with a 384 × 384 height and velocity grid, a fixed 1/120 s step, damping and edge absorption. It models small displacements plus separate ballistic drops. Overturning liquid, volume transport and filling a container need a suitable [fluid solver](../../unity-effects-skill/references/fluid-mixer.md#choose-the-water-simulation).
- The feather combines a reduced angular response with [quadratic drag](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/) and orientation-dependent pressure. [Fluttering plates](https://dragonfly.tam.cornell.edu/publications/S002211200500594Xa.pdf#page=1) inform the turning behavior. The wind and flexibility are artistic parameters.
- The stream integrates a prescribed velocity field with midpoint sampling. Its 480 histories retain up to 96 positions each. The lightning follows the order of [leader and return](https://www.nssl.noaa.gov/education/svrwx101/lightning/types/) and [channel reuse](https://www.noaa.gov/jetstream/lightning/how-lightning-is-created/jetstream-max-lightning-process-keeping-in-step). The discharge is time-expanded for legibility.
- Full-screen shading, water intersections, dynamic strand uploads and bloom are reference costs. The recordings use fixed simulation steps and synchronous GPU readback. Measure overdraw, GPU time, allocations and concurrent load again on the target device before choosing a production budget.
