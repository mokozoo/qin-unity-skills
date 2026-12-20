# Material authoring

Follow the material from the production renderer to its active pass. Preserve the receiving project's names, property references, material slots, texture import contract and asset GUIDs. Place additions with the existing feature. For a linked project [select useful cases](../../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job). A material-only repair keeps its existing pipeline and scope. [Verify the active draw](#verify-the-active-draw) after each change.

## Build from the renderer

Start with the nearest working material on that draw type. Record Editor and package versions, renderer, backend, color space, light model and camera. Identify vertex streams, coordinate spaces, UV transforms or atlas rect, texture channels, property types, units and who writes each value. Follow overrides through the material, animation, script and renderer. Test two instances with different values before changing a shared default.

| Draw | First implementation and discriminating check |
| --- | --- |
| World sprite or tile | Use the game’s [Common Shader](common-shader-2d.md#set-up-a-2d-game). For an explicit graph variant use the [Sprite Lit graph](../../unity-effects-skill/references/sprite-lit-graphs.md#start-with-the-renderer). Switch Light 2D, flip the sprite and sample its border in the active atlas. Compare skinning and pivot in a non-origin pose where applicable. |
| Mesh | [Choose and verify the lit passes](#author-a-3d-mesh-material), including depth and shadow variants when the silhouette changes. |
| Particles | Trace the [live Shader Graph](../../unity-effects-skill/references/graph-and-shader.md#author-the-live-graphs) from the actual VFX Output Context through its UVs, color and age attributes. Neutralize one input at fixed age. Confirm the output changes on the intended particles. |
| UI or fullscreen | Inspect the actual host's supported draw path. Preserve clipping, masking, draw order and source color/alpha. For a screen pass, name the sampled target, injection point and destination. Test the edge of the viewport and a resized camera. |

Build the smallest observable signal first. Display a UV ramp or a single channel on the target surface, then add the mask, lighting and motion individually. Compare against an unchanged neighboring draw. Keep a static result static. For animated material, map the host's real event time to independent visual responses and inspect the resulting pixels through [formation and retirement](../../unity-effects-skill/references/staged-effects.md#progressive-formation-and-layers).

## Shade a UI frame

For an [icon halo](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon), evaluate radius and angle in icon-local units. Keep the glyph phase independent of the advected material. Compare the same symbol, crest and inner strand across the angular seam. A uniform ring has no observable rotation.

Identify the active host and [control binding](../../unity-ui-skill/references/frame-effects.md#attach-a-frame-to-a-control). A Sprite Lit material belongs to a world sprite. A Canvas mask follows the Canvas renderer. UI Toolkit uses its own draw path. A reusable option is to shade an isolated transparent texture and let the active UI renderer display and clip it. Keep world-space lighting and postprocessing out of the assumptions for overlay glow.

1. Measure layout width, height, corner radius and permitted halo in the same local units. Let `p` be the point relative to center, `h` the half extents, and `r` clamped to the smaller half extent. Compute `q = abs(p) - h + r` and `d = length(max(q, 0)) + min(max(q.x, q.y), 0) - r`. A negative distance is inside. Use a signed field for custom outlines when rounded rectangles do not describe the sprite.
2. Drive motion by distance along the perimeter. Accumulate straight lengths and circular arc lengths. Wrap the phase continuously at the top seam. Stretching a square UV map changes the corner radius and sweep speed on long controls. Compare the corner, straight segment, start and end separately.
3. Separate the edge band, [live material response](../../unity-vfx-skill/references/natural-motion.md#drive-a-ui-border) and outer glow. Multiply coverage by an interior exclusion mask and a soft falloff before the padded edge. Keep icon ink, text and focus rings visible. Inspect transparent corners against both dark and bright backgrounds.
4. Match the active color space and alpha convention. In a straight-alpha texture keep RGB independent of coverage and apply the envelope once in alpha. For a premultiplied pass multiply color once and use the corresponding blend. Clear reused targets to transparent, avoid sampling a target while writing it and restore the current target. Use distinct instance parameters and state fields.
5. For real glass distortion capture the intended background at the correct composition point. Without a background input restrict the design to local facets, gradients and highlights. For a dissolve bind a separate reveal mask above intact hit geometry. A freeze overlay cannot decide input eligibility. Test masks, list reuse and a reduced-motion state.

## Author a 3D mesh material

For a 2D sprite, follow the [Sprite Lit graph workflow](../../unity-effects-skill/references/sprite-lit-graphs.md#start-with-the-renderer). For a 3D mesh, identify the receiving mesh material, pipeline, renderer and light model. Start from the compatible Lit or physically based Shader Graph target. Match the surface type, face culling, depth, shadow casting and receiving, and the material's texture and property references. Feed albedo, tangent-space normals, metallic or specular response, smoothness, occlusion and emission only where the surface needs them. Name the space for each deformation and preserve skinning, tangents and displaced bounds as applicable.

Inspect the mesh at the intended view distance under the project's 3D lights. Rotate a light or the mesh to check normal and specular response, then check silhouettes, shadow/depth passes and transparent sorting where used. Exercise instancing or skinned variants on the real renderer. Recheck cost at representative coverage.

## Reveal a surface from a contact

Use the receiving plane's local metric for distance. Transform the contact into that space once. With nonuniform scale, project world displacement onto orthonormal plane axes or compensate for the scale. For atlas art derive local coordinates from the sprite's mapping before measuring the shape. Keep the texture lookup in its authored cell.

For a decelerating ripple, take normalized elapsed time `u` over the expansion and compute `radius = maxRadius * (1 - (1-u)^2)`. At half time the crest has traveled 75% of the radius. For each fragment compute `d = abs(distanceToHit - radius)`. A band with half-width `h` and positive edge softness `s` can use `1 - smoothstep(h, h+s, d)`. Shape local visibility and emission independently. Cover an arc by unwrapping the polar angle from the design's start direction and advancing the end angle. Check the closure seam and the center separately. For a dissolve use the authored distance or noise field in place of radial distance. Inspect the actual post-clip intermediate.

On interruption preserve the current front and phase. Stop expansion or unwind as the brief requires, then retire the remaining material. With emission held fixed, measure radius, width and exposed arc at early, middle and late times. Move the hit and change aspect ratio. An outline centered on the object or a full ring visible on frame one fails a contact-driven reveal.

For transported detail, hold the carrier still and follow two internal features along the local flow. Integrate a changing velocity into phase so a speed change preserves the current offset. Check the loop seam. When motion depends on displacement, contacts or boundaries, read [the evolving liquid state](../../unity-effects-skill/references/graph-and-shader.md#simulate-the-body-when-its-motion-depends-on-fluid-interaction) for both surface and spray.

## Fade the body and keep the line

For a luminous line composited over a fading body, let `b` and `l` be independent normalized coverages, including each texture's alpha. With linear colors `B` and `L` and emission already in `L`, source-over gives `a = l + (1-l)*b` and premultiplied `p = l*L + (1-l)*b*B`. For a straight-alpha RGB blend, supply `p/a` where coverage is positive with a safe denominator, and zero at zero coverage. For premultiplied RGB supply `p`. Check whether the generated pass already performs that conversion. Keep HDR values above one when the target supports them. An additive pass has its own blend contract.

As a control, set `b=0`, `l=0.25`, `L=4` in one channel. Over black, expect 1 before tone mapping. A value of 0.25 suggests double application of coverage. Repeat with both weights zero and a texture whose transparent pixels retain bright RGB. Check that the background is unchanged. Inspect the mesh footprint when the line extends beyond a tight sprite silhouette. Compare light and dark backgrounds and inspect alpha separately using the actual alpha blend factors.

## Share a calculation across passes

Use a Sub Graph for graph-only math. For an existing code shader and a Graph caller, extract the calculation into one guarded include and bind it through the installed package's file-based Custom Function node. Pass UVs, time, vertex data and values explicitly. Match function name, types and precision. Document whether the result already includes tint, alpha or emission. Keep ShaderLab tags, passes, lighting, depth, blend state, keywords and target-specific transforms with their wrappers.

Check the imported include dependency and the live Master Stack connection. Compare old and new draws at fixed inputs, extremes and ordinary playback with matching cameras. Compare RGB and alpha separately. Wait for compilation before sampling, restore scoped test settings and run the actual variants on each claimed backend.

## Verify the active draw

1. Reopen the saved asset and confirm its renderer binding. Inspect compile diagnostics and rendered pixels for every affected pass or kernel. Trace pink output to variant, dependency or compiler failure. For invisible pixels check bounds, winding, depth, sorting, UV, clipping and coverage before raising brightness.
2. Change one live property between meaningful extremes while holding all other inputs fixed. Compare its footprint in isolation and in the composite. For moving contributions freeze that control at matching times in [two native replays](../../unity-effects-skill/references/rendering-and-verification.md#verify-local-motion-per-object). Restore it, cancel during partial reveal and reuse the same slot. Check the original material and neighboring instances.
3. Measure representative screen coverage, samples, passes, variants, texture residency, overlapping draws and CPU/GPU cost. Recheck batching and material lifetime. Keep the source, renderer, backend, camera and measurements with the game's test. [Record a reusable case](../../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook) only after the control and outcome agree.
