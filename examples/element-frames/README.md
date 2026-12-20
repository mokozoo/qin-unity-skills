# Icon halos, six UI borders and a depth comparison

[Download the six frames in landscape](https://qinbatista.github.io/qin-unity-skills/videos/frames.mp4) · [Portrait](https://qinbatista.github.io/qin-unity-skills/videos/frames-portrait.mp4) · [Individual effects and editable projects](https://qinbatista.github.io/qin-unity-skills/videos/) · [Fire close-up](https://qinbatista.github.io/qin-unity-skills/videos/fire.mp4)
[Download the Unity examples](ElementFrames.zip) · [Optional adapter for existing uGUI projects](CanvasAdapter.zip) · [Read the 2D, 3D and UI guide](../../unity-effects-skill/references/effect-space.md)

## Orbiting notes and runes

![Six-second Unity loop with orbiting notes on the left and runes on the right. Two currents move around each stationary gem.](IconHalos.webp)

Five symbols make one turn in six seconds. The bright crest makes two turns and the thin inner strand makes three. Watch the crest pass the symbols and the inner strand pass the crest. Each symbol stays upright as its speed responds to the current.

Extract [ElementFrames.zip](ElementFrames.zip) at the root of a blank Unity Built-in project, or copy the [ElementFrames source](../../unity-ui-skill/assets/ElementFrames) into Assets, including Resources. In an empty scene choose **Tools → Qin → Preview icon halos** and enter Play Mode. Click either gem to pause or resume. Try Orbit and Flow separately in the Inspector. For an existing Canvas also extract [CanvasAdapter.zip](CanvasAdapter.zip) and follow the [binding and verification steps](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon).

## UI effects

![Animated fire, frost and lightning on three interactive controls](Elements.webp)

| Effect | Motion | What to inspect |
| --- | --- | --- |
| Fire | Fuel enters along the edge. Heat rises and curls, then dissipates. Small embers move independently. | Compare the upper and lower rim. Mute the driver to isolate the underlying outline. |
| Frost | Crystals nucleate at several sites and branch over a colder translucent edge. | Track separate growth fronts and watch the short branches recede on release. |
| Lightning | Two short-lived channels advance around the perimeter, fork, brighten and fade. | Check the seams and corners. Vary the seed and compare paths. |

![A moving gleam, a draining cooldown and a pulsing warning frame](Feedback.webp)

| Effect | Motion | What to inspect |
| --- | --- | --- |
| Gleam | Opposed glints sweep across each corner. | Follow the right edge and top edge separately. |
| Cooldown | The remaining fraction controls the length. A bright tip travels with the end. | The gallery uses a demonstration curve. A game supplies its real value. |
| Warning | A small pulse follows the first, with an outward echo. | Check legibility during the peak and watch the recovery between pulses. |

### Try it

Extract ElementFrames.zip in the root of a blank Unity Built-in project. In an empty scene choose **Tools → Qin → Set up UI frame gallery**. Enter Play Mode and try both tabs. Click a tile to replay its effect. Set Scrub and adjust Seconds, toggle Driver Enabled and switch Layers between Edge, Detail and Light. Test 16∶9 and 9∶16 to compare square and wide controls.

The [UI Toolkit example](../../unity-ui-skill/assets/ElementFrames/FrameGallery.cs) owns the test presentation. Use [ElementFrame](../../unity-ui-skill/assets/ElementFrames/ElementFrame.cs) to attach the decoration to a real control. For an existing uGUI Canvas also extract CanvasAdapter.zip. Add [CanvasFrame](../../unity-ui-skill/assets/CanvasFrames/CanvasFrame.cs) to a dedicated RawImage under the control. The optional adapter requires the Unity UI package. Both use the same [rendering code](../../unity-ui-skill/assets/ElementFrames/FrameSurface.cs). Keep the label, button and action on the receiving control. See [binding, clipping, timing and cost](../../unity-ui-skill/references/frame-effects.md).

## 2D and 3D

![The same orbit drawn above a 2D icon and passing through depth around a 3D gem](World.webp)

Open a separate empty scene, choose **Tools → Qin → Set up 2D and 3D comparison** and use a 2∶1 Game view. Both sides use one orthographic camera and the same projected path. On the left a flat ribbon draws above an icon. On the right a mesh writes depth and the spatial ribbon travels behind and in front of it. A fixed 2D camera can approximate crossings by explicitly splitting the ribbon into two layers. A new viewpoint requires extra depth or geometry.

In [WorldComparison](../../unity-effects-skill/assets/WorldSpace/WorldComparison.cs) set Scrub to compare 1 s and 3 s. Try Hide Gems and Hide Orbits. At 1 s the head was visible on the flat icon. The corresponding patch on the 3D gem was identical to rendering the gem alone. Both front patches changed at 3 s. See [the two rendering paths](../../unity-effects-skill/references/effect-space.md#compare-one-orbit-in-both-spaces).

## What passed

The [native replay](../../unity-ui-skill/references/frame-effects.md#replay-the-frame-gallery) ran in two fresh projects on Unity 6000.7.0f1, Metal, Apple M6. Each project recorded 240 samples at 60 Hz for each of the three clips. The original 720 frames and control images matched across runs. Two additional 240-frame portrait clips at 720 × 1280 also matched in both projects with `--portrait`. The animations on this page play at 20 samples per second. [Verification.json](Verification.json) records raw sequence hashes, RGB differences for the layers and controls, and the orbit comparison.

- Each UI Toolkit run delivered ten synthetic clicks to ten intended activations across tab, orientation and reactivation checks. The six 166 × 166 central regions stayed pixel-identical to their unadorned controls throughout the complete clips.
- In the 640 × 360 Canvas fixture, the unmasked flame extended outside its 224 × 180 control. RectMask2D and the stencil Mask both confined the visible effect to the correct rectangle. A graphic raycast at the center returned the button alone. At 0%, 25%, 50%, 75% and 100%, the correct zero through four quadrant probes were illuminated.
- These samples test display behavior under a fixed graphics configuration. Measure the receiving game's clipping, localization, pointer and keyboard paths, frame cost and hardware separately. The project includes editable ShaderLab and C# implementations. The gallery and world fixture use the Built-in pipeline.
