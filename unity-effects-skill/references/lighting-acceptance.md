# Real-time lighting in the shipped view

## Check each receiver in the Player

A changed screenshot can hide an unlit object. An isolated light can disappear when the other lights return. Check **both** the isolated contribution and its visibility during play. The receiving project owns the expected surfaces, states, coverage, motion landmarks and limits. Keep one row per expected receiver, including repeated instances.

### Follow the draw before changing it

1. Read the actual Player quality asset, camera stack, renderer and material pass. Inspect a draw and the shipped variants on each claimed graphics backend. Orthographic framing alone says nothing about the pass.
2. For URP Renderer 2D world sprites and tiles use [Common Shader](../../unity-shader-skill/references/common-shader-2d.md#set-up-a-2d-game). Check Light2D blend styles, target sorting layers, secondary textures and the normals pass. A Screen Space Overlay Canvas or unlit draw needs its own explicitly designed treatment.
3. For an existing URP Forward mesh inspect the selected forward pass, main and additional UnityEngine.Light bindings, variant stripping, object light limits, culling and rendering layers. Check which sources survive when all are active. Inspect camera depth, world scale, surface orientation, light depth, distance attenuation and cone. For other pipelines inspect the equivalent bindings. Preserve the chosen renderer.
4. Trace an anchor from animation through the final camera transform to the source and receiver. Compare near and far surfaces, corners and the full backdrop. Check the actual normal import, data color space, unpacking, Y convention, tangents and mirrored frames against a flat control. Use neutral albedo and independent material data. Keep illustrative lighting guides out of runtime layers. Disable emissive decoration, overlays and post effects for the source audit.
5. Restore the shipping composition. Look for lost detail, blown highlights, rectangular cutoffs, halos at transparent edges, seam leaks and distracting motion. Soften attenuation before a mesh boundary. Retain headroom at the brightest event. Compare rest, travel, arrival, peak, cancellation, reduced motion, reuse and recovery. Keep the identity readable without the burst. Verify local deformation with [selective freezes](rendering-and-verification.md#verify-local-motion-per-object).
6. Budget the simultaneous worst case. Reuse lights and shared materials where possible. Check draw calls, allocations and frame time in the target Player. Measure the incremental archive and cold transfer against the same content and compression. Test unavailable capabilities and late optional downloads without blocking input. A shared dependency only incurs its first inclusion cost once.

### Measure matched frames

Pin the Player digest, actual backend, camera, viewport, pose, seed, animation clock, exposure and overlays. Change one variable per pair. Archive hashes and settings with the captures. Put current on the left and candidate on the right. Keep references separate. Without a matched baseline report current coverage only.

Use the [offline verifier](../scripts/verify_lighting.py) for additive light contributions on normal-mapped surfaces. Run `python3 verify_lighting.py FRAMES_DIR PLAN.json` with Pillow. These are example limits for one receiver. Calibrate on approved real frames before applying them and check the complete inventory in the project adapter.

```json
{
  "size": [640, 360], "threshold": 10, "maxDark": 0, "maxDrift": 4,
  "on": "on.png", "without": "without.png", "only": "only.png",
  "flat": "only-flat.png", "dark": "dark.png", "restored": "restored.png",
  "regions": [
    {"name": "surface-a", "box": [80, 70, 100, 80], "minGain": 1,
     "minVisible": 50, "minOnly": 200, "minNormal": 30}
  ],
  "move": {"left": "left.png", "right": "right.png", "allowed": [50, 30, 200, 180],
           "minPixels": 100, "minDx": 3, "maxSpill": 0}
}
```

Use opaque RGB or RGBA PNGs with identical framing. Boxes are top-left x, y, width and height in pixels. Each measurement uses the inclusive 8-bit threshold. Brightness is Pillow L on displayed pixels, independent of physical light units.

| Pair | Required evidence |
| --- | --- |
| on and without | Normal view versus only the tested lights disabled. Signed mean brightness gain and count of visibly brighter pixels per region. |
| only and flat | Tested lights alone on black. Count lit pixels and pixels with an absolute RGB channel change when only the normal is flattened. |
| dark and restored | Lights and ambient off on black, then the original composition restored. Limit full-frame residual and changed pixels by maximum channel. |
| optional move | Isolate one moving source on black, freeze everything else. Verify the horizontal displacement of the lit pixel centroid and bound spill outside the allowed area in each frame. |

Exit status 1 flags failed evidence. This check cannot identify the renderer, source count or authorship from pixels. Inspect bindings and provenance independently. Use a project-specific comparison for intentionally emissive backgrounds, subtractive lighting or unlit receivers. Review full-size playback and readability even when every count passes.
