# Animated UI frames

For existing Canvas controls, start with [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation). Keep gallery construction in the isolated example.

## Attach a frame to a control

Locate the existing button, card or list row. Establish the [effect space](../../unity-effects-skill/references/effect-space.md#choose-the-effect-space), input owner, clipping ancestors, content bounds, theme, state event, reset condition and whether the animation should advance during pause. Use the [UI motion recipes](../../unity-vfx-skill/references/natural-motion.md#drive-a-ui-border) and [frame shader checks](../../unity-shader-skill/references/materials.md#shade-a-ui-frame) for the active host. For linked work [check cases](../../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) by mechanism. Adapt an eligible case or build the missing job.

The [six gallery frames and icon halo](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/element-frames) share a [FrameSurface](../assets/ElementFrames/FrameSurface.cs). Its [edge math](../assets/ElementFrames/Resources/QinFrames/Field.cginc) uses local units and rounded perimeter distance. The [border shader](../assets/ElementFrames/Resources/QinFrames/Border.shader) has independent edge, detail and glow contributions. Fire also evolves a [heat and fuel field](../assets/ElementFrames/Resources/QinFrames/Heat.shader) in two alternating textures. Each visible instance owns its material parameters and history. The test fixture supplies a decorative backing and button labels separately.

### UI Toolkit

Copy the ElementFrames folder into Assets in a compatible project. Keep Resources/QinFrames intact. Start with an existing mounted control that owns its children. Use an unclipped wrapper when the control must clip its own contents. [ElementFrame](../assets/ElementFrames/ElementFrame.cs) inserts an absolutely positioned, non-pickable Image behind the label. It reads the control's resolved inner border dimensions and sets the decorative overhang outside that rectangle. The control retains its own transform, label, focus and click callback.

```csharp
// Bind once after locating the receiving button.
frame = new Qin.ElementFrames.ElementFrame(button, Qin.ElementFrames.FrameStyle.Fire, 22);
// From the screen's visual update while the effect is active.
frame.Draw(elapsedSeconds, visibility, remainingFraction);
// On unbind, row recycle or final screen disposal.
frame.Dispose();
```

Use a dedicated wrapper for internal Unity controls, a clipped viewport or multiple independent overlays. Put it at the correct sibling depth and set its picking mode to Ignore. Keep the wrapper outside a rounded content mask when flame tips must extend beyond it. Keep the wrapper inside a scroll viewport when rows must clip together. Observe the resolved size after reflow. Change the radius argument when the host changes its corners. A zero-sized or detached host does not draw. Detaching releases the effect textures. Dispose when the binding ends.

### Existing uGUI Canvas

Use the [uGUI artwork and input checks](../../unity-ugui-skill/references/canvas.md#check-existing-artwork-and-effects) for the receiving control. The [CanvasFrame adapter](../assets/CanvasFrames/CanvasFrame.cs) in the [gallery fixture](../scripts/CanvasFrameTest.cs) uses a decorative RawImage. The fixture supplies its own objects and exercises Style, Fraction and the external clock through Scrub and Seconds.

## Orbit symbols around an icon

For a flowing ring with musical notes, runes or other persistent symbols, keep the mounted icon fixed. Use a square icon slot with a circular safe area, local diameter `D` and room for the existing 29% overhang on each side. The template uses the shorter side. A wide button needs a separate icon slot to keep the ring away from its label. For a plain glint, a cooldown or a world orbit [choose the corresponding motion](../../unity-effects-skill/references/effect-space.md#classify-an-effect-by-motion).

**Try it.** Copy the entire `ElementFrames` folder including Resources into a blank compatible project. Choose **Tools → Qin → Preview icon halos** in an empty scene and enter Play Mode. Click either gem to pause or resume. With Scrub on, compare 0 and 1.2 seconds. The [preview](../assets/ElementFrames/IconHaloPreview.cs) is Editor-only. The real icon, label and selection state belong to the host.

| Requested result | Layers | Motion | What to check |
| --- | --- | --- | --- |
| Quiet outline | Edge | None | The rim stays outside the icon. |
| Flowing ring without symbols | Edge and Light | Flow | The inner strand overtakes the bright crest. |
| Symbols on a quiet ring | Edge and Detail | Orbit | Five persistent glyphs travel without turning upside down. |
| Orbit and flow | All | Both | Hold either driver still and observe the other. |

For **UI Toolkit**, bind the existing [ElementFrame](../assets/ElementFrames/ElementFrame.cs) once to the mounted icon slot. The screen owns elapsed seconds and visibility. For example, use the following calls at their indicated lifecycle points.

```csharp
// On bind, store the instance in the screen's field.
_halo = new Qin.ElementFrames.ElementFrame(icon, Qin.ElementFrames.FrameStyle.Halo);
_halo.Glyph = Qin.ElementFrames.HaloGlyph.Note; // or Rune
_halo.Motion = Qin.ElementFrames.HaloMotion.Both;
// During visible updates.
_halo.Draw(elapsedSeconds, visibility);
// On final unbind.
_halo.Dispose();
```

For an **existing uGUI Canvas**, follow [the Canvas owner](../../unity-ugui-skill/references/canvas.md#check-existing-artwork-and-effects). Copy the `CanvasFrames` folder alongside `ElementFrames`. On the dedicated decorative RawImage under the icon, use [CanvasFrame](../assets/CanvasFrames/CanvasFrame.cs) with Style set to Halo, Glyph to Note or Rune, and Motion to Both. Its clock uses unscaled time unless Scrub supplies Seconds. Preserve the existing button and mask hierarchy. Without a suitable slot, report the constraint. Keep decorative graphics outside input handling.

[FrameSurface.HaloPhases](../assets/ElementFrames/FrameSurface.cs) evaluates a six-second periodic solution. The guide constrains the radius. With `a = 2πt/6`, the main crest phase is `2(a + 0.28 sin a)`. Equal linear drag against the current and a stationary guide gives `τ θ″ + θ′ = crest′ / 2` with `τ = 0.4 × 6 / (2π)` seconds. The symbols follow with inertia. [Halo.cginc](../assets/ElementFrames/Resources/QinFrames/Halo.cginc) draws the independent inner strand at 1.5 times the crest phase. This is stylized transport along a prescribed circular path. For splashes or pressure-driven deformation use [a surface simulation](../../unity-effects-skill/references/fluid-mixer.md#choose-the-water-simulation).

Fade the current visibility smoothly on selection and cancellation. At zero hide the effect and stop ticking. Use Motion None with the desired layers for reduced motion. For a requested symbol outside the two supplied shapes, replace the glyph distance function or sample the approved mask in glyph-local coordinates. Verify its silhouette before calling it a match.

[Replay the frame gallery](#replay-the-frame-gallery) to compare both hosts. The [halo check](../scripts/IconHaloTest.cs) records a 30 Hz loop including the repeated endpoint. [Measure the rendered paths](../scripts/verify_frames.py) for one symbol revolution, two crest revolutions and three inner revolutions. Inspect the immutable center, visibility, seam, independent freezes, remount, picking and clipping. Confirm the receiving control at its smallest size and intended peak count. Keep the UI shader outside the particle authoring route unless the brief also calls for detached particles.

## Choose a UI response

For interactive icons, reward reveals and state gauges, [choose a control effect](ui-motion.md#choose-a-control-effect).

| FrameStyle | Typical state | Driver and exit |
| --- | --- | --- |
| Fire | Charged or enhanced action | Feed the edge while active. Screen-up heat and rising embers outlive the onset. Fade visibility on removal. |
| Frost | Frozen, locked or temporarily unavailable | Grow branches from multiple sites. Hold the shape while frozen, then reduce visibility to thaw. The input owner controls availability. |
| Lightning | Ready, charge complete or short attention cue | Advance fast along rounded corners. Change channel seed per new event. Retire the pulse and retain a stable icon when idle. |
| Gleam | Selected, rare or newly acquired | Sweep opposed glints around the perimeter. Let a focus change fade the old item before reuse. |
| Cooldown | Reload, charge or progress | Supply the real remaining fraction from 1 to 0. Reverse the input for a filling bar. At completion clear the state and its tip. |
| Warning | Low resource or urgent status | Pair unequal rim pulses with an explicit symbol. Recover to the resting control once the gameplay threshold clears. |
| Halo | Persistent icon state | [Separate glyph orbit and ring flow](#orbit-symbols-around-an-icon). A fixed icon remains legible throughout. |

Provide a static state with a clear icon or label for reduced motion. Suppress animated detail and pulses, preserve the actual cooldown value and avoid fast full-panel flashes. The Driver Enabled switch in the gallery is a diagnostic. Use a fixed presentation time plus appropriate layers for a static variant. The gallery uses a local up axis, a four-second demonstration clock and English fixture captions. A receiving game supplies its own [text keys](layout-and-input.md#bind-player-facing-text-by-key), timing, pause policy, state transitions and accessibility settings.

## Replay the frame gallery

[Download the six frames in landscape](https://qinbatista.github.io/qin-unity-skills/videos/frames.mp4) · [Portrait](https://qinbatista.github.io/qin-unity-skills/videos/frames-portrait.mp4) · [Individual effects and editable projects](https://qinbatista.github.io/qin-unity-skills/videos/)

Use Unity 6000.7.0f1 with graphics enabled and a blank Built-in project for the verified examples. Import ElementFrames and choose **Tools → Qin → Set up UI frame gallery** in an empty scene. Play at 16∶9, then 9∶16. Click Elements or Feedback to select three examples. Click a tile to restart it during regular playback. In the Inspector set Scrub and Seconds to inspect the same phase, vary Seed and disable one layer at a time. The [component](../assets/ElementFrames/FrameGallery.cs) uses the [UXML](../assets/ElementFrames/Resources/QinFrames/Gallery.uxml), [USS](../assets/ElementFrames/Resources/QinFrames/Gallery.uss), [theme](../assets/ElementFrames/Resources/QinFrames/Frames.tss) and [glyph material](../assets/ElementFrames/Resources/QinFrames/Plate.shader). Use a separate scene for the [2D and 3D orbit](../../unity-effects-skill/references/effect-space.md#compare-one-orbit-in-both-spaces).

For the native checks, use Python 3.11+, NumPy and Pillow. The test projects also resolve Unity Test Framework 1.8.0 and uGUI 2.7.0. From the project's allocated Unity workspace under `unity_task_workspace.py exec`, set `PACK` to the installed pack root and run

```sh
qin-python -B "$PACK/unity-ui-skill/scripts/replay_frames.py" "$UNITY_TASK_RUN/frames"
```

Append `--portrait` to also capture the reflowed 720 × 1280 panel at 60 Hz. The [recorder](../scripts/GalleryCapture.cs) seeks the same 240 ticks per group. Each project writes Elements/portrait.rgb and Feedback/portrait.rgb under its output folder. Check the two sequence hashes and movement in all three rows. These are ordinary Editor viewports. Confirm touch and safe areas separately on the receiving device.

The [runner](../scripts/replay_frames.py) compares two [timing studies](../scripts/frame_study.py), creates two fresh projects and runs [Toolkit input and capture](../scripts/FrameTest.cs), [Canvas raycast and mask](../scripts/CanvasFrameTest.cs) and [world-space controls](../scripts/WorldTest.cs). The [verifier](../scripts/verify_frames.py) compares the complete raw clips and matching probes, then checks each mechanism independently. Inspect verification.json, the registered layers and the clips in each output. The two panel sequences are 1280 × 720. World is 1088 × 544. All three use bottom-up RGB24 at 60 samples/s. The masks and thresholds are specific to these fixtures.

For the receiving screen, repeat the control, clipping, keyboard, focus, touch, scrolling, recycle, resize and [visible gap checks](layout-and-input.md#keep-visible-ui-groups-separated) in its own layout and locales. Verify actual text contrast and hit bounds throughout. Keep the center clear by construction. Check motion through the seam and stop. Do not infer physical device fit, GPU budget or accessibility from Editor replay alone.

## Budget visible effects

Reserve the overhang in the layout plan. The sample reserves 29% of the shorter side on each edge and bounds its texture to 640 pixels on the long side by default. For a 256 × 256 tile that creates a 508 × 508 RGBA8 output. Fire also uses two half-resolution RGHalf buffers and advances transport at 60 Hz with at most one second of reconstruction after a seek. This field represents local heat transport and cooling for an interface. A volumetric fire in the world needs a separate spatial solution.

Stop updating hidden rows and dispose recycled bindings. Share an output only for identical geometry, time, seed and state. Use a static backing for a resting icon. Profile target memory, draw calls, overdraw and active simulation count in a scrolling list before raising resolution or running one effect per cell. Keep the preview-only plate and gallery out of the production scene.
