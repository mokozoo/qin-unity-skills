# UI motion gallery

The gallery and binding recipe target UI Toolkit. For an existing Canvas follow [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation) and keep the control in place.

## Choose a control effect

Use the [interactive project and native recordings](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/ui-motion) to compare three groups. Use [frame effects](frame-effects.md#attach-a-frame-to-a-control) for a decoration around existing artwork. For rotating notes or runes with an independent current, [bind an icon halo](frame-effects.md#orbit-symbols-around-an-icon). These nine motifs draw their own subject in a square. Keep the control's label, focus, authoritative state and input in the receiving UI.

| Motif | Trigger and cue | Input or control |
| --- | --- | --- |
| Press | A press compresses the switch, then releases concentric waves and a damped rebound. | Record Origin before the button consumes pointer down. Use the center for keyboard activation. |
| Heart | A favorite fills, overshoots, sheds smaller hearts on curved flights and catches a highlight. | Confirm the real state before displaying the filled response. |
| Unlock | A progress arc reaches the latch, then the shackle pivots away and the check appears. | Supply progress and the event clock together. The fixture click replays the gesture. |
| Coins | A lid rebounds. Individual coins spin, rise under an initial impulse, fall under gravity and steer to the receiving symbol. | The depicted destination is local to the tile. Bind a real wallet separately. |
| Foil | A two-sided card flips through a narrow edge. Parallax, a moving sky, lake reflections and a foil sweep reveal the face. | This fixed UI projection has no hidden model or depth buffer. |
| Wings | Wing plates spread in sequence beside a faceted badge. Three stars arrive with separate settling times. | Change Seed for secondary glints. |
| Life | The current bar drops ahead of its trailing highlight. Recovery has a separate rising cue. | Pass the current fraction and the trailing fraction independently. |
| Mana | Equal opposite impulses drive a 48-sample damped height and velocity field with reflecting ends. Bubbles rise and clip to the fill. | Value controls the reference height. The field models shallow surface motion. Use a volume solver for displaced volume. |
| Combo | Fifteen segments illuminate as charge builds. Short forked discharges follow overload. | Pass charge in [0,1]. A reduced-motion setting keeps the measured charge. |

The [touch](../assets/UIMotion/Resources/MotionLab/Touch.cginc), [reward](../assets/UIMotion/Resources/MotionLab/Rewards.cginc) and [meter](../assets/UIMotion/Resources/MotionLab/Meters.cginc) passes share [coverage and color functions](../assets/UIMotion/Resources/MotionLab/Surface.cginc) in [Motion.shader](../assets/UIMotion/Resources/MotionLab/Motion.shader). This is a UI Toolkit render-texture example for the Built-in pipeline.

## Bind a motion tile

Copy the UIMotion directory under Assets. Keep Resources/MotionLab intact. Create one [MotionTile](../assets/UIMotion/MotionTile.cs) per mounted square host. Place it behind content in a fixed layout slot. Use the receiving control's own clock, hit area and state. Disable the extra highlights and particles with Accents. For a static presentation enable ReducedMotion and bind live meter values separately. Provide an explicit state label in production.

```csharp
// Create once after binding the host.
tile = new Qin.MotionLab.MotionTile(host, Qin.MotionLab.Motif.Life);
// Pass seconds since the event and normalized values.
tile.Draw(elapsed, health, trailingHealth, opacity);
// On recycling or disposal.
tile.Dispose();
```

The gallery's four-second motion clock includes a return to rest. Clamp time to the required hold for persistent icons. Reset when rebinding, including a replay of the same subject. Interrupt by dropping the visibility argument from its current weight with a smooth easing curve. Stop advancing when hidden and dispose on unbind. Seeking backward resets and reconstructs the small water field. The decoration uses an absolute, non-pickable Image extending 34% beyond each side. Keep outer effects clear of clipping ancestors, nearby labels and adjacent controls. Record normalized press coordinates during the trickle-down phase. Checking only click counts missed a centered ripple on off-center clicks.

Each visible tile uses a private material, one 448 × 448 RGBA8 target (784 KiB before overhead) and one blit per redraw. The gallery reuses three bindings across nine examples. Profile simultaneous redraws and overdraw on the actual receiving hardware before placing similar effects throughout a scrolling list.

## Replay the UI motion gallery

[Download the nine controls in landscape](https://qinbatista.github.io/qin-unity-skills/videos/motion.mp4) · [Portrait](https://qinbatista.github.io/qin-unity-skills/videos/motion-portrait.mp4) · [Individual effects and editable projects](https://qinbatista.github.io/qin-unity-skills/videos/)

The [gallery](../assets/UIMotion/MotionGallery.cs) uses [UXML](../assets/UIMotion/Resources/MotionLab/Gallery.uxml), [USS](../assets/UIMotion/Resources/MotionLab/Gallery.uss) and a [theme](../assets/UIMotion/Resources/MotionLab/MotionLab.tss). Open the example project and play **Assets/UI Motion.unity**. Alternatively choose **Tools → Qin → Create UI motion gallery** in an empty scene after importing the assets. Selecting a group or replaying a tile pauses automatic page rotation. Restore Cycle in the Inspector to resume.

Run [the replay tool](../scripts/replay_ui_motion.py) inside a tagged workspace with Python 3.11+, Pillow, NumPy and a graphics-enabled Unity 6000.7.0f1 Editor. Set PACK to the installed pack root under the workspace's exec command. Select a fresh directory.

```sh
qin-python -B "$PACK/unity-ui-skill/scripts/replay_ui_motion.py" "$UNITY_TASK_RUN/motion"
```

Append `--portrait` to also capture the reflowed 720 × 1280 panel at 60 Hz. The [recorder](../scripts/GalleryCapture.cs) seeks the same 240 ticks per group. Each project writes portrait0.rgb through portrait2.rgb under its output folder. Check the two sequence hashes and movement in all three rows. These are ordinary Editor viewports. Confirm touch and safe areas separately on the receiving device.

The [native test](../scripts/MotionTest.cs) captures three groups and checks 24 pointer activations per project. The runner compares both projects, validates every motion interval, replays after seeking, checks accents and half opacity against the empty background and measures five fill states. The last step [exports the scene](../scripts/MotionExport.cs) into UIMotion.zip. Check Verification.json and the portrait captures. The raw clips are bottom-up RGB24 at 1280 × 720 with 240 samples per group.

### Screen record

- **Surface** — One preview document with a title, three built-in buttons with independent non-pickable decorations, labels and a tab rail.
- **Window policy** — Use the ordinary Editor viewport. Fit the logical 1280 × 720 horizontal or 720 × 1280 vertical composition uniformly. The preview makes no mobile safe-area assumptions.
- **Regions** — Horizontal 400-unit slots switch to vertical 350-unit slots. Keep a minimum 16-unit gap between neighboring effects along the active axis. The same visual tree owns both orientations.
- **Exceptions** — Decorative overhang is intentional. Only the central button owns the tap. English captions belong to the fixture. Localize production copy through the receiving game.
- **Acceptance** — Inspect both layouts, verify the hit and origin of each press and check detach cleanup. Repeat on the target device for touch, local text and hardware budgets.
