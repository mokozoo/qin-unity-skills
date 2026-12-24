# Light transport, shadows and baking

Scope these settings to Unity 6.7 URP. Read the [actual camera and quality tier](rendering.md#trace-the-camera-and-frame) first. Direct and indirect describe the route light travels. Baked, Mixed and Realtime determine which contributions are precomputed. A lamp can have direct illumination and bounced illumination at once. Diffuse GI, view-dependent reflections, occlusion and Bloom have separate controls. [Verify each change](rendering.md#verify-a-candidate) with exposure fixed.

## Choose light modes

Ask what must change during play. Trace lamp → receiver for direct illumination, lamp → colored wall → receiver for diffuse bounce and reflected scene → glossy floor → camera for [specular reflections](reflections.md#choose-a-reflection-source). Indirect light can be sampled from baked textures or probes. It does not require runtime ray tracing.

| Requirement | First candidate | What to verify |
| --- | --- | --- |
| Permanent window, static architecture, decorative fill | Baked direct, indirect and fixed occlusion on lightmaps. Use probe data for movable receivers. | Switch off the live light after a test bake. The baked imprint should remain. Check moving characters for missing dynamic shadows and specular highlights. |
| Stable key light, a moving character needs highlights and contact shadows | Mixed with Baked Indirect first. Add Shadowmask if static shadows must extend beyond the realtime shadow range. | Test movement and shadow distance. Mixed adds runtime work and storage. Changing a Mixed light leaves the old bounce and potentially old occlusion. |
| Moving flashlight, destructible lamp, hard on/off switch or moving sun | Realtime direct with a deliberately chosen shadow budget. Keep unrelated stationary fills baked. | Move and turn off the source. Verify direct response, occlusion and any residual baked light. Decide separately whether the bounce must follow. |
| Several known lighting states, such as day and night | Compare separate compatible APV Lighting Scenarios with an independently changing direct light, sky and reflection setup. | Check matching probe layouts, transition memory and the lightmapped geometry. Scenario changes do not automatically swap lightmaps, sky or probe cubemaps. |
| Arbitrary moving geometry or changing lights must alter diffuse bounce | Evaluate [Surface Cache GI](#evaluate-dynamic-bounce) on capable targets. | Include convergence, lighting outside coverage and the low-tier alternative. |

Use Directional for sunlight, Spot for a cone or a local projected pattern, Point for an omnidirectional source and baked Area for broad static illumination. In URP an Area Light selects Baked. A Spot cookie is a 2D projection, a Point cookie uses a cubemap. A cookie shapes illumination. A Reflection Probe captures surroundings. Enable cookies on the active asset and check atlas quality. Use [URP Light controls](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/light-component) for intensity, range, angles, indirect multiplier and shadows. Indirect Multiplier scales a contribution where supported. It cannot choose a GI solver or bounce count.

### Choose a Mixed lighting mode

Set the Light component's Mode to Mixed. Under Window > Rendering > Lighting > Scene assign the intended Lighting Settings asset, enable Baked Global Illumination and choose Lighting Mode. Without Baked GI Unity treats Baked and Mixed lights as Realtime, subject to supported light types. In URP select Shadowmask there and choose Shadowmask or Distance Shadowmask in the active Quality tier's Shadowmask Mode. Read back `QualitySettings.shadowmaskMode`. This choice affects Mixed lights. It cannot force a Realtime spot into a bake.

| Mode | Static surfaces | Moving receivers and casters |
| --- | --- | --- |
| Baked Indirect | Baked indirect, realtime direct, shadow maps within shadow distance. Far static shadows disappear. | Probe indirect plus realtime direct. Check the moving shadow near the cutoff. |
| Shadowmask | Realtime direct and baked indirect. Static occlusion comes from baked mask data, even nearby. | Probe occlusion for static casters and realtime shadows from dynamic casters in range. |
| Distance Shadowmask | Realtime direct and baked indirect. Near static shadows use shadow maps, distant static occlusion uses mask data. | Realtime shadows within distance. Check the transition and probe occlusion beyond it. |
| Subtractive | Direct, indirect and static shadows baked into lightmaps. | Realtime direct on dynamic objects. Limited shadow interaction from the main directional light. Check shadow tint and seams on baked receivers. |

For Shadowmask inspect overlap visualization and actual baked channels. A mask has four channels per texel. A directional light can occupy a channel across a large area. Isolate excess overlap, narrow local lights or bake a fill. Check which lights fell back. HDRP handles the two shadowmask behaviors per light and lacks Subtractive. See [Lighting Settings](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting-reference/class-lighting-settings) and [Mixed light behavior](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting-light-sources/components/configuring/lighting-mode/lighting-mode).

## Bake and check receivers

1. Confirm which scenes load together and which settings and output assets each references. Keep a known bake for rollback. Choose the backend in Project Settings > Graphics > Light Baker > Default Light Baker. In 6.7 the **Unity Compute Light Baker** is opt-in for URP and HDRP. Progressive CPU and GPU backends are deprecated. Record the actual backend and GPU support. Changing backend can change quality, bake time and controls.
2. Set Contribute Global Illumination only on stable geometry that should block or bounce baked light. Check Mesh Renderer > Lighting > Receive Global Illumination independently. Static contributors can receive **Lightmaps** or **Light Probes**. For moving objects avoid a fixed baked imprint, use probes and choose a stable anchor for multipart objects. Check per-renderer shadows and probe usage separately from the Static dropdown.
3. For lightmaps inspect unique, non-overlapping UV charts, scale, padding and actual world scale. Fix UV overlap or thin walls before raising samples. Resolution sets texels per unit. Doubling density can roughly quadruple surface texels at fixed coverage. Adjust Scale In Lightmap on the important receiver. Max Lightmap Size caps atlas dimensions. Inspect chart occupancy, atlas count, directional textures, shadow masks, compression and loaded bytes.
4. Test emissive materials on a neutral wall with Bloom disabled. Check the shader's bake/Meta pass, emission color, material GI flags, contributor, bake settings and adjacent receiver. Emission can appear bright without lighting the wall. A value above one is no universal threshold. Use baked AO sparingly and check for excess darkening when SSAO also runs.
5. Tune sample counts for noise and bounce count for indirect transport. Samples do not set ray distance. The Compute baker uses Direct Samples for environment and emissive sampling too. Its first bounce includes direct lighting. Two or more permit diffuse interreflection. Compare a low-cost draft and a final crop of the same corner before increasing scene-wide settings.
6. Generate Lighting from the Lighting window with the intended scene set loaded. Check the log, reopen the scene and verify the active Lighting Data Asset, atlas bindings, masks, probes and prefab overrides. Rebake after contributor, UV, emissive, lighting or sky changes that affect baked results. Refresh reflection captures after diffuse lighting is current. A matching filename cannot establish freshness.

### Pick a diffuse probe system

- For a small bounded path try Light Probe Groups. Place a three-dimensional set around and along the moving subject at multiple heights, on both sides of doors and away from walls. Inspect interpolation and anchor changes. A single plane of probes cannot enclose a volume.
- For long rooms, large meshes, additive scenes or visible per-object seams, test Adaptive Probe Volumes (APV). In the active URP Asset choose Lighting > Light Probe Lighting > Light Probe System > Adaptive Probe Volumes. Add GameObject > Light > Adaptive Probe Volume. Start Global, refine coverage and spacing where the gradient changes. Check every target tier. Rebuild placement when migrating from Light Probe Groups.
- In Lighting > Adaptive Probe Volumes select Single Scene or a Baking Set for connected scenes. Include Mixed or Baked sources and GI contributors. Enable Baked GI, then Generate Lighting or Bake Probe Volumes. Inspect validity, dilation, leaks through walls, streaming and memory. Use per-pixel sampling where gradients demand it. A Probe Volumes Options override tunes runtime sampling. It cannot place or bake probes.

See [Lighting window](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting-reference/lighting-window), [Compute baker](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/baking-before-runtime/configure/unity-compute-light-baker) and [APV setup](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/probevolumes/use).

## Evaluate dynamic bounce

Realtime direct light works without any realtime GI. Compare it first against the real need, such as a red moving wall changing the color of the shaded floor. For unrestricted changes Unity 6.7 URP offers Surface Cache Global Illumination. It **replaces baked indirect lighting on opaque surfaces**. It supplies diffuse illumination inside the cache, while transparent materials rely on ambient probe lighting and specular reflections need a separate source.

1. Check backend and compute support on the actual device. Hardware ray tracing can accelerate tracing. Compute emulation can be expensive. Test memory for mesh, color and cache data. Review effects on the whole project before changing batching or buffer targets.
2. In a test copy disable Static Batching in Player settings and set Graphics > Mesh Settings > Default Mesh Buffer Target to Raw. Add Surface Cache Global Illumination to the active Universal Renderer and Lighting > Surface Cache Global Illumination to a Volume. Enable the Size override and cover the smallest useful area. Check the focus point and rendering layer mask.
3. Test camera cuts, moving occluders, newly exposed surfaces, alpha-clipped vegetation, skinned meshes and animated materials. Account for settling frames. Skinned meshes can receive light without contributing bounce. Cutouts can behave as solid triangles.
4. Compare a separate renderer configuration with the feature absent and known baked data. Intensity zero keeps the cache working. State Disabled releases it and can incur warm-up on return. Verify the actual fallback before shipping a lower tier. For HDRP evaluate its own SSGI or ray-traced GI through the HDRP asset, Frame Settings and Volume.

See [requirements and limits](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/direct-and-indirect-lighting/lightmapping/surface-cache-gi-introduction) and [setup](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/surface-cache-gi/set-up).

## Budget shadows

URP supports multiple directional lights and one realtime shadowed directional. Check the main light, Sun Source assignment and the active URP Asset's Main Light and Additional Lights shadow settings. A shadowed spot needs one view and a point light can need six. Count actual shadow maps, atlas pressure, caster draws and filtering. Remove low-value shadow casters or shadowed fills before reducing the hero's shadow quality.

Set Max Distance to the useful visible range, then tune directional cascade count and splits for near contact and the far transition. Inspect actual tiles and per-light shadow resolution tiers. Test hard versus soft on the target. Check acne and detached contact shadows under grazing light. Adjust depth and normal bias in small increments, then check thin objects, gaps, near-plane clipping and motion. New [6.7 depth bias defaults](https://docs.unity.com/en-us/engine/6000.7/manual/whats-new/unity67) differ from upgraded projects.

If a light misses one receiver, check active hierarchy, camera culling, distance, Light Rendering Layers, renderer mask, shadow layers, light limit and shader support. Inspect the baked result separately. See [URP shadows](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/shadows-in-urp).
