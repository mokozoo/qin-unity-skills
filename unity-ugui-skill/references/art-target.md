# UI generation guides

## Bind art to a mounted Canvas

Use the receiving project's generation command and visual brief. If it lacks a converter, [art_target.py](../scripts/art_target.py) makes two vector layers from one measured state. It requires Python 3 and runs outside Unity.

1. Open the real state in a disposable test receiver. Wait for the expected layout and force the Canvas update. Project all four world corners into the active design root. Record integer pixels from its top left, before viewport fit or letterboxing. Preserve screen profile, safe area, source revision, state and actual object paths with the project.
2. Supply a separate layout for every profile and state. Order regions back to front. Give each an ASCII identifier, a role, an optional shape (`rect` or `ellipse`) and a box of x, y, width, height. Use `surface` for panels, `art` for paintable areas, `reserve` for protected space, `value` for runtime content and `control` for independent active hit owners. Keep covered buttons out of the active layer. Split pass-through decorations from controls.
3. Run the converter. It rejects duplicates, invalid bounds and overlapping control rectangles. Use `guide.svg` or its exact-size raster as the structural reference. Use `overlay.svg` only for inspection. Keep both outside Unity imports and style collections.
4. Keep theme, palette, light, subject, state wording and any special spatial constraints in the project. For a requested style use [Unity Assets and Artstation](../../unity-assets-skill/references/artstation.md#open-a-style-collection-or-split-a-ui). Supply the guide separately alongside the chosen style references. Record the printed layout fingerprint, actual input file hashes, prompt, generator result and reviewed image in the receiving workflow.
5. Align the output under the overlay at the same aspect. Review occupied areas, missing controls, cutoffs and baked-in text. For an independent measurement call `compare(expected, measured, tolerance=1)` for per-ID differences. Check the [mounted control](canvas.md#verify-the-mounted-control) after import. A matching guide hash establishes identity only. It cannot prove generator use, visual alignment or interactivity.

~~~json
{"canvas":[800,600],"regions":[{"id":"panel","role":"surface","box":[40,40,720,520]},{"id":"dismiss","role":"control","box":[680,60,60,60],"shape":"ellipse"}]}
~~~

~~~sh
python3 -B scripts/art_target.py screen.json review
~~~

For example, a close button at the wrong end of a portrait panel requires a fresh portrait guide. A clipped label on an existing button routes directly to [Canvas layout](canvas.md#work-within-the-existing-canvas). A request to extract existing art layers starts with Unity Assets.
