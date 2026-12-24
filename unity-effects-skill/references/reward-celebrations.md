# Reward celebrations

## Compose a one-shot UI reward

Use this pattern for a first-purchase result, a milestone or a level reward with a ribbon, confetti from both sides and loose banknotes. Keep the existing art, wording, timing and sounds when the request concerns motion alone. A reference can supply the density and rhythm without supplying its chest, stars or other props.

**Start from a confirmed result.** Let the existing state owner decide eligibility, grant the amount and play its sound. Pass the presentation a read-only result and the active pane. Select this variant only for the intended screen and first award. Reopening the sheet or receiving a duplicate callback must not replay the celebration. A repeat purchase keeps its own response. Never grant currency from an animation event.

Use one unscaled presentation clock for the clip, release times, bill poses and exit. Sample each release once as the clock crosses its cue. Track the last emitted index per stream so a slow frame catches up without replaying a wave. If the graph integrates particle age itself, use the presentation clock only to dispatch its events. Keep the test seed local to the effect.

**Compose back to front.** Dim the existing sheet. Place a warm fan of rays behind the ribbon, then the bill streams, horns, confetti, ribbon, localized title and amount. Keep the amount and multiplier above every particle. Ignore picking on decorative layers. Preserve the host's safe areas, input and navigation. For a fixed camera, [compose in UI](effect-space.md#compose-ui-effects) with transparent orthographic targets and an optional UI mesh for small pieces. Match projection and clipping to the active pane on resize. Verify the direction of increasing UV y with a single ray before building the fan.

The following portrait example uses a 4.25 s clip. Fade the whole group over the last 0.44 s. Fit the existing clip first, then tune [the three waves](#launch-confetti-from-both-sides) and [the turning sheets](#turn-and-drop-banknotes). Finish with [a native replay](#check-the-result-in-motion).

## Launch confetti from both sides

Keep the original horn rebounds as timing cues. For wide coverage, place two emitters just outside each side of the pane. In normalized coordinates measured from the top left, try x = −0.025 and 1.025, with y = 0.82 and 0.89 on each side. Mirror the inward velocity. Use the measured mouth anchors instead if the particles must visibly exit the horns.

| Clip time | Long strips per emitter × 4 | Small discs and strips across both sides | Total released |
| --- | ---: | ---: | ---: |
| 0.38 s | 18 × 4 | 206 | 278 |
| 1.05 s | 20 × 4 | 122 | 202 |
| 1.76 s | 32 × 4 | 108 | 236 |

These are 716 releases across the clip. Peak live count depends on lifetime. Stagger long strips by 6.5 ms within each emitter. Give each small piece a delay of `0.21 * random01^1.65` seconds. Alternate its side, mix high arcs with low skips and vary depth, color, phase and spin independently. Reserve the broadest wave for the last rebound.

For a 720 × 1280 design pane, vary inward reach from 65 to 770 units. With age t in seconds and drag k around 3.1–4.9 per second, use `reach * (1 - exp(-0.87*k*t))` for inward travel. Ease lateral sway in over 0.52 s. Use the [rise model](#turn-and-drop-banknotes) for high arcs. Give low skips a small initial impulse. Normalize x and y by the design pane dimensions and scale piece sizes uniformly. Flatten one axis towards 10% as the piece turns edge-on, dim it slightly and restore it as it faces the camera.

In the example, VFX Graph draws 280 long strips and a single UI Toolkit mesh adds 436 small pieces. Precompute piece parameters and disc vertices. Allocate the visible mesh once per repaint. Bound the live count, stop repainting on exit and measure transparent overdraw on the target device. For a different renderer or smaller budget, [choose the supported path](../../unity-vfx-skill/SKILL.md#prepare-both-renderers) and scale counts while preserving the three peaks.

## Turn and drop banknotes

Use two separate feed slots. In this example the mouths are at (0.18, 0.735) and (0.82, 0.735) in top-left pane coordinates. Feed each side every 0.23 s, offset the right by 0.043 s and blend from motion along the barrel into free flight over 0.23 s. Derive age from each sheet's launch time. Hide waiting sheets.

Choose apex height H above the mouth in pane heights, terminal descent speed v in pane heights per second and drag k in inverse seconds. Try H = 0.43–0.815, v = 0.33–0.47 and k = 1.86–2.48. For positive H, solve the impulse once per sheet. This gives a smooth turn at the apex and a bounded descent speed.

```text
q = v / k
impulse = H + q
repeat 4 times
    impulse = H + q * (1 + log(impulse / q))
t = age - 0.063 * (1 - exp(-11 * age))
rise = impulse * (1 - exp(-k * t)) - v * t
y = mouthY - rise
```

Move inward by `reach * (1 - exp(-3.52*t))` with reach between 0.096 and 0.746 pane widths. Blend in sideways drift between 0.19 and 0.89 s. Vary its phase per sheet. Let the in-plane tilt lag the drift. Keep the actual paper turn independent of that tilt.

For a looping sequence of 56 bent paper poses, advance roll at 3.75–6.1 radians per second plus an initial `0.67 * (1 - exp(-4*age))` kick and a small oscillation. Reverse the turn on one side. Sample `floor(56 * frac(roll / (2*pi)))` after applying direction. Confirm the atlas passes through face, edge, reverse and face again. Exclude any spare sparkle cells. Fade each sheet from age 2.97 to 3.55 s or with the shared exit, whichever comes first.

## Check the result in motion

1. Record the actual mounted screen from before confirmation through the exit. Check both mouths, all three rebounds, the last sheet and the return to the original controls. Inspect early, peak and falling frames. A single peak still cannot show a reversed fan, a stalled sheet or a repeated wave.
2. Compare the full shot with each particle layer hidden in turn. Look for empty screen corners, an opaque band across the amount, synchronized flips and cut-off tails. If coverage is poor, adjust launch height, reach and release spread before adding particles.
3. Check the multiplier and final amount at peak density. Exercise a compact Chinese label, a spaced English title and a longer Spanish title. Keep words together, respect authored line breaks and check the inner border on the smallest supported pane.
4. Replay a repeat purchase, a duplicate callback, an interrupted close and a fresh eligible trigger. Verify existing credit and audio event counts. On completion or cancellation, stop emitters, reset counters, detach render targets and release owned resources. No old particles should appear on the next opening.
