# Animated UI frames

## Attach a frame to a control

Locate the existing button, card or list row. Establish the [effect space](../../unity-effects-skill/references/effect-space.md#choose-the-effect-space), input owner, clipping ancestors, content bounds, theme, state event, reset condition and whether the animation should advance during pause. Use the [UI motion recipes](../../unity-vfx-skill/references/natural-motion.md#drive-a-ui-border) and [frame shader checks](../../unity-shader-skill/references/materials.md#shade-a-ui-frame) for the active host. For linked work [check cases](../../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) by mechanism. Adapt an eligible case or build the missing job.

The [six animated examples](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/element-frames) share a [FrameSurface](../assets/ElementFrames/FrameSurface.cs). Its [edge math](../assets/ElementFrames/Resources/QinFrames/Field.cginc) uses local units and rounded perimeter distance. The [border shader](../assets/ElementFrames/Resources/QinFrames/Border.shader) has independent edge, detail and glow contributions. Fire also evolves a [heat and fuel field](../assets/ElementFrames/Resources/QinFrames/Heat.shader) in two alternating textures. Each visible instance owns its material parameters and history. The test fixture supplies a decorative backing and button labels separately.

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

In an existing uGUI project include the optional [CanvasFrame adapter](../assets/CanvasFrames/CanvasFrame.cs) and the shared ElementFrames source. Add a dedicated RawImage under the control, above its backing and below the icon and caption. Keep it out of layout with Ignore Layout where applicable. Leave its color white, material at UI default and transform unrotated and unscaled. The adapter stretches it to the parent, adds overhang, disables its raycast target and keeps it maskable. Set Style, Seed, Visibility and Fraction on the component. To provide an external clock enable Scrub and write Seconds. Disabling the component releases its own textures and clears the RawImage.

Select the canvas render mode before judging coverage. Test RectMask2D, Mask and the actual GraphicRaycaster. For a clipped scrolling item, keep the effect inside the same mask. For an outer glow, use an unclipped sibling inside the same sorting context or a padded wrapper around the masked content. Never enlarge the button to accommodate decoration. A world-space Canvas can still be occluded in the scene. Verify the canvas camera and depth separately.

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
