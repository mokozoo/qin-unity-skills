# Reuse UI artwork

Work from the receiving game's control, bound Sprite, importer, atlas, supported sizes and target build. Preserve the renderer, hierarchy, references and input. Extra layers belong in new artwork with suitable slots or an isolated comparison. A one-Image Prefab stays intact. Leave its proposed split in the comparison unless a separate structural change is explicitly requested.

## Design the reusable pieces

For a family of portraits, author the common pieces once. Record the frame, fill, tint, portrait ID, content rectangle and layer order per variant. Ask for a new transparent portrait at the largest painted size, with the same crop and optical center. Keep the border, badge, lettering, baked shadow and background out of that request. Reuse by identity across variants. Rebind the current portrait and reset the tint on pooled rows.

| Content | First candidate | Protect |
| --- | --- | --- |
| One solid color | Existing white graphic and its shader tint | Alpha, gradients, disabled and hover states |
| Flat stretch band with fixed corners | Nine-slice the frame. Preserve each corner and its falloff, then one matching guard pixel per side and one stretch texel in the middle | Minimum size, stroke width, radii, asymmetric cuts and bilinear filtering |
| Repeating material or pattern | One complete tile at design density, including its phase | Opposing seams, partial cells, compression blocks and scale |
| Unique picture, logo or face | One independent foreground with transparent margins trimmed to its registration | Aspect ratio, mask and intended overlap with the rim |
| Highlights, diagonal ornament, text or gradients crossing a cut | Keep the authored artwork or obtain clean layers | A visually similar rectangle cannot prove repeatability |

A crisp one-pixel stroke can use a 5×5 sample with two-pixel cuts. A rounded corner needs more. Treat each axis separately during design. Stretch only through a constant run. A repeated motif needs tiling to keep its spacing. Body color and a portrait should be independent even when the first version has only one palette.

## Extract exact candidates

Use Python 3.10+ and Pillow 9.1+ in the project's tagged scratch run. Pass absolute paths to [compact_ui.py](../scripts/compact_ui.py) and new local output directories. The tool accepts static 8-bit RGB or RGBA PNGs and never edits sources or import settings. Use ordinary sRGB artwork and check color profiles separately.

```sh
python3 -B "$skill/scripts/compact_ui.py" slice "$art/short.png" "$art/tall.png" --output "$UNITY_TASK_RUN/frames"
python3 -B "$skill/scripts/compact_ui.py" tile "$art/pattern.png" --output "$UNITY_TASK_RUN/tiles"
python3 -B "$skill/scripts/compact_ui.py" icon --side 94 "$art/first.png" "$art/second.png" --output "$UNITY_TASK_RUN/icons"
```

- `slice` requires full identical rows and columns crossing the center, with room for guards on both axes. It records borders in Unity order, left, bottom, right, top. Full-size reconstruction must match every decoded RGBA byte. A one-axis design, off-center strip or decorative divider needs separate review at other sizes.
- `tile` finds the smallest exact whole period in each direction, retaining the other dimension when only one repeats. Keep that dimension fixed. A cropped final cell belongs in the rendered test. An incomplete input pattern, a seam hidden by a mask or a lossy approximation cannot establish a seamless tile.
- `icon` accepts a centered, fully opaque square patch inside a uniform-color silhouette. Include a pixel of the matte around the subject and align the crop with target compression blocks when possible. The output is a white alpha mask, its tint and the center patch. **This patch retains its original matte.** Swap it only on the same color. For independent recoloring use a clean transparent foreground. Reject gradient plates, mismatched alpha and artwork crossing the guard. A baked bitmap cannot reliably reveal pixels hidden beneath its subject.
- Check every rejection in `plan.json`. The totals include accepted distinct sources and unique output textures once. Equal samples with different cuts stay separate. Recheck the source hash before replay. Keep paths, copied metadata and reports local. A valid reconstruction may still cost more in the build.

[Measure the tradeoff](#measure-the-tradeoff) with the real importer before accepting any candidate.

## Bind to the existing renderer

- On an existing uGUI Image use Sliced with a Full Rect Sprite, Clamp and the recorded borders. Match Sprite PPU, Canvas reference PPU and the Image multiplier. For a hollow frame check whether its center can be omitted. Test at the minimum width and height, expected peak and a fractional scale. A layout driven by native Sprite size can move when a source shrinks.
- For a repeating fill, use Tiled on the existing Image. The example uses an unpacked borderless Full Rect tile with Repeat on both axes. Wrapping a shared atlas page can sample neighbors. Check generated geometry when packed or bordered, and inspect padding, rotation, bleed, phase and draw order. Avoid tiled quads for a flat fill.
- For Toolkit use the existing element's slice properties or background size, position and repeat. Match the project's scale and clipping. Verify that element in its panel. The Canvas replay below covers uGUI only.
- For a white or neutral layer use the existing UI shader's vertex tint. In uGUI set `Image.color` on that layer only. Keep a shared material and leave the portrait's color unchanged. If the project needs a custom masked shader, test alpha, linear versus gamma color, clipping, stencil, batching and shader inclusion. A single multiplier cannot recolor independent saturated channels or invert a gradient.

[Measure the tradeoff](#measure-the-tradeoff) after changing a binding. Keep captions, controls, navigation, input and states on their original owners.

## Measure the tradeoff

1. Count distinct sources and actual dependencies, including any old copies still used elsewhere. Check the same target, importer overrides, mips, block padding and atlas pages. Report PNG bytes, format-derived texture payload and matched compressed build bytes separately. Atlas space or an unused source can yield zero shipped savings.
2. Compare the same rendered state at the game's logical and peak sizes. Check edges on contrasting backdrops, color states, partial repeats, animation, clipping and reopening. Compare against the current imported result as well as the raw source. The saved PNG may differ from the game's existing compressed output.
3. Check vertices, batches, texture switches, overdraw, memory lifetime and input on a representative screen. Test the busiest scrolling list with reused rows. A smaller texture can add geometry or submissions. Retain the original if appearance changes, more work outweighs the benefit or the existing hierarchy cannot support the change.
4. Use [the replay](#replay-the-unity-example) for a controlled comparison. Confirm actual package savings with the receiving game's matched builds. Keep a whole-game percentage out of an isolated bundle result.

## Replay the Unity example

The fixture bakes two portraits × three tints × three square sizes. It independently renders the same variants from four parts using the shared UI/Default shader. A 110-pixel square clips the last 16-pixel repeat. The center portrait stays 64×64.

| 96×96 frame | 96×96 background | First portrait | Second portrait | Shared 5×5 rim | Shared 16×16 tile |
| --- | --- | --- | --- | --- | --- |
| ![Frame](../assets/frame.png) | ![Background](../assets/back.png) | ![Fox](../assets/fox.png) | ![Owl](../assets/owl.png) | ![Rim](../assets/rim.png) | ![Tile](../assets/tile.png) |

| Native uGUI output | 80 px | 96 px | 110 px |
| --- | --- | --- | --- |
| Fox | ![Teal fox](../assets/captures/0-after.png) | ![Indigo fox](../assets/captures/8-after.png) | ![Rose fox](../assets/captures/16-after.png) |
| Owl | ![Teal owl](../assets/captures/1-after.png) | ![Indigo owl](../assets/captures/9-after.png) | ![Rose owl](../assets/captures/17-after.png) |

Compare the [baked owl capture](../assets/captures/17-before.png) with the [three-layer capture](../assets/captures/17-after.png). All 18 pairs matched exactly on the reference run.

| Measurement | Baked | Shared |
| --- | ---: | ---: |
| Distinct textures | 18 | 4 |
| PNG bytes | 19,508 | 1,204 |
| Level-zero format bytes | 498,888 | 33,636 |
| WebGL LZ4 art bundle bytes | 21,971 | 5,480 |
| Images and generated vertices per icon | 1 / 4 | 3 / 44 |

The Editor used Gamma, bilinear filtering, no mips, RGB24 opaque textures and RGBA32 alpha textures. Bundle bytes include the selected art only and can vary with serialization. Vertex counts do not establish draw calls, frame time or device memory.

1. Use a new empty project at `$UNITY_TASK_RUN/Project` in a tagged run. The verified version is Unity 6000.3.6f1 with WebGL support, Gamma, uGUI 2.0.0 and the built-in image conversion, asset bundle and physics modules. Keep script and scratch files under the task launcher. Set `skill` to the absolute installed Skill folder.
2. Run `python3 -B "$skill/scripts/replay.py" prepare`. The [driver](../scripts/replay.py) stages the [Editor probe](../scripts/UiArtProbe.cs) and generated inputs under the tagged Assets folder. To test selected game copies instead, add `--plan "$UNITY_TASK_RUN/icons/plan.json" --half --astc`. Use trusted local plans only. The optional half-size pass is for even-sized icons. The optional ASTC 4×4 setting applies to proposed parts only. Originals need adjacent .meta files, one full unrotated Sprite per PNG, simple layout and no mips.
3. With the project's permitted Unity CLI run the scratch project in batch mode with `-buildTarget WebGL -executeMethod UiArtProbe.Run` and graphics enabled. Keep logs in the run. The probe compares world-space Canvas renders at 100 reference PPU on a dark backdrop. It builds separate `art` bundles and logs format, dimensions, calculated level-zero bytes and mesh vertices under `UI_ART`.
4. Run `python3 -B "$skill/scripts/replay.py" verify`. Inspect `results/art` before cleanup. The check fails on missing output, blank captures or any difference from the imported comparison. A local plan also reports differences from the uncompressed PNG. Investigate the original importer before interpreting that second comparison. Recheck the mounted control and [measure the tradeoff](#measure-the-tradeoff).
