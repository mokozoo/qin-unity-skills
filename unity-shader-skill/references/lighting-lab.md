# 2D Lighting Lab

## Brief explanation

[Open the lab](https://qinbatista.github.io/qin-unity-skills/lighting/). Use **All** to mix lighting or inspect the original **Base Map**. Choose **Normal**, **Mask** or **HDR**. Turn **Full scene** **Off** to see the selected effect alone on black. Turn it **On** to see the complete scene at the same position or intensity. You can also click either detail. The large image follows the selected detail. Returning to All restores its settings. Playback is opt-in. Reduced motion steps through Normal and HDR. A strike always returns to rest.

| Case | What to try |
| --- | --- |
| [All](https://qinbatista.github.io/qin-unity-skills/lighting/?case=all) | Choose Dusk or Night, mix the four switches and trigger **Mask · Flash once**. Compare the result with Base Map. |
| [Normal](https://qinbatista.github.io/qin-unity-skills/lighting/?case=normal) | Move the amber point light over the teapot and paving. A fixed blue light reveals the fox and leaves at the left. |
| [Mask](https://qinbatista.github.io/qin-unity-skills/lighting/?case=mask) | Set **Flash peak**. Press **Flash once**. With Full scene off, a white flash catches only the upper edges of the fox and left lamp. Turn it on and replay to see the sky bolt. |
| [HDR](https://qinbatista.github.io/qin-unity-skills/lighting/?case=hdr) | Raise emission from zero. Watch the stone joints, tree house window and paper lantern. The fox and left lamp stay dark in isolation. |

The shop and courier are separate sprites. The lamp on the left is painted into the shop. Normal and Mask each have two thumbnails, one per sprite. HDR shows the tree house emission and the ground-only alternative. Downloads include the six maps and a separate lightning sprite. The page plays Unity camera captures.

### Use the Skill in Codex

1. Open the receiving Unity project. Choose the [local Skill](https://github.com/qinbatista/qin-unity-skills#grouped-installation) with `$unity-shader-skill` or the [plugin](https://github.com/qinbatista/qin-unity-skills#native-plugin) with `$qin-unity-skills:unity-shader-skill`.
2. Identify the 2D scene, light sources, visible objects and any authored maps. For ground emission, specify which cracks should glow and which stones should stay dark. Keep the game’s scale, sprite pivots and authored material controls.
3. Ask for matching camera captures. Check both sprites under moving light. Name the only surfaces that should respond to the flash or emit. Check that everything else stays dark in isolation. Inspect the final scene with Bloom. New games start with Base Map only until lighting is requested. Keep 3D and UI on their existing pipelines.

## Concrete code

Call `storm.Trigger()` once from the event that starts a strike. [StormLight.cs](https://github.com/qinbatista/qin-unity-skills/blob/master/examples/common-shader-2d/StormLight.cs) sets the white light to 2.4 immediately. The light and optional bolt fade together for 1.2 seconds. A repeat trigger restarts the pulse. Disabling the component clears it.

Use [SurfaceMaps.cs](https://github.com/qinbatista/qin-unity-skills/blob/master/unity-shader-skill/assets/LightingLab/Editor/SurfaceMaps.cs) in the Editor to prepare a sprite before atlas packing. `SurfaceMaps.Bake(art, width, height, step, maskCoverage)` takes bottom-up sRGB pixels and an optional byte matte aligned with the source. Omit the matte to use sprite alpha. The returned arrays contain the normal, a grayscale upper-edge mask and a bright-pixel emission fallback. Keep authored channels and select emitters explicitly for this example.

The [lab authoring code](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) saves the maps as RGB textures and bakes a separate RGBA bolt. It reimports the exact PNGs used in the kit. Bind both normals and masks. Only the shop material receives an emission texture.

## Detailed explanation and steps

### Prepare the same scene

1. [Download the starter kit](https://qinbatista.github.io/qin-unity-skills/lighting/LanternLab.zip). Extract it outside your game. It contains source files and artwork to assemble in the Editor. Use a clean Unity 6000.7.0f1 URP 17.7 2D project with UI and Tilemap. Copy the `LanternLab` folder into Assets. If the game already owns Common Shader, bring in only Art, StormLight.cs and Editor/SurfaceMaps.cs. Preserve the existing shader, material and GUIDs. See [whole-game setup](https://github.com/qinbatista/qin-unity-skills/blob/master/unity-shader-skill/references/common-shader-2d.md).
2. In the pipeline used by the active quality level, choose Renderer 2D, Linear color, HDR on, MSAA off, light texture scale 1 and assigned Post Process Data. Set the gameplay camera to orthographic size 0.4705, position (0, 0, −2), 1672 × 941, HDR and post-processing on. Include the Volume layer. Keep a single global Volume, Neutral tonemapping and high quality Bloom at threshold 1.05, intensity 0.75, scatter 0.75.
3. Import TeaHouse.png and Courier.png as Single sprites with sRGB, center pivots and 1000 pixels per unit. Put the shop at the origin. Put the courier at (−0.284, −0.2095, 0) with uniform scale 285/1254 and sorting order 2. The replay adds a soft contact shadow at (567, 813), order 1. For any pixel (x, y) measured from the top left, world XY is ((x − 836) / 1000, (470.5 − y) / 1000). Scale offsets, radii and normal distances together if the game uses another PPU.
4. Keep the original map dimensions, use Clamp, Bilinear, NPOT None and uncompressed import for this reference. Use mipmaps for the reduced courier only. Use a separate **Qin/2D/Common Shader** material per sprite. Assign each SpriteRenderer its sprite and material. Enable **Receive 2D Lights**. In the material Inspector, each toggle reveals its own slot. Material assignments in code need `CommonShader2D.RefreshMaps(material)` after any map changes. Keep atlas UVs, padding and pivots aligned. Avoid tangent map rotation.
5. Match the rig below. Use the prebuilt maps for this artwork. Bake missing maps once in the Editor for new art. Inspect small details at gameplay scale and paint corrections where luminance alone misses a boundary.

### Isolate one effect

- **On** restores Dusk, the original sprites, ordinary lighting, HDR, contact shadow, supporting lights and post-processing. Change only the selected sample. The sky bolt follows the flash level. The All tab keeps its independent settings.
- **Off** retains both sprites’ alpha, UVs and transforms. Replace the painted RGB with neutral gray for Normal or black for Mask and HDR. Hide the contact shadow. Disable global lights, the five supporting lamps, unrelated material channels, Bloom and camera post-processing. Keep the floating-point target.
- Keep the warm light position or intensity fixed when comparing views. Zero flash and zero emission produce black in isolation. Flash peak sets the next pulse. At rest, on Stop or Reset, or when leaving the tab, the storm contribution is zero. Switching tabs retains Full scene. Reset restores On and the default sample.

### Normal map and point light

1. Bake with step 1 on the shop and 4 on the reduced courier. Height is alpha times (0.2 + 0.8 × brightness), with sRGB weights 0.26, 0.64 and 0.10. Subtract opposite neighbors at one and three steps, weighting the differences by 2.1 and 1.05. Normalize (dx, dy, 1) and encode from −1…1 to 0…1.
2. Import both Normal PNGs as Normal map with Create from Grayscale off. Bind `_NormalMap` and enable `_UseNormalMap`. Set Relief to 1.7 on the shop and 1.1 on the courier. For isolation use neutral linear RGB 60/255. Check a known ridge for inverted height.
3. Use two Point Lights on unmasked Multiply with Accurate normals, inner radius 12% and falloff 0.58. Use the table’s positions in pixels and lengths in world units. Move only the warm light. Ensure both lights cover the sprites’ sorting layers.

| Light | Center | RGB | Intensity | Radius | Normal distance |
| --- | --- | --- | --- | --- | --- |
| Cool fill | (410, 450) | (0.22, 0.68, 1) | 2.35 | 0.875 | 0.235 |
| Warm sweep | (236…1436 in steps of 150, 535) | (1, 0.64, 0.30) | 2.6 | 0.93 | 0.252 |

### Mask map and lightning

1. Use Courier.png alpha for the fox coverage. For the left lamp in TeaHouse.png, supply a byte matte for the mint glass. In the rectangle x = 185…276 and y = 390…454, select pixels with G > 155, G − R > 32 and B > 116. Leave the timber, sky, shop and paving black.
2. Run `SurfaceMaps.MaskFromNormals(normals, art, selection)` on the original tangent-space RGB normals before Unity packs them. Bake calls this method after generating missing normals. Decode `normalY = G × 2 / 255 − 1` and multiply coverage by `smoothstep(0.30, 0.70, normalY)`. Only upward edges contribute. X and Z have no effect. Flat areas, weak texture and lower edges stay dark. Use a positive green channel for up. Correct inverted normals before baking.
3. Import both Mask PNGs as Default with sRGB off. Enable `_UseMaskMap` and bind `_MaskTex`. Use one white storm light on **Additive with Mask**, slot 3 reading red in URP 17.7. The mask carries a single weight. The light supplies its color. Keep the ordinary lights on unmasked Multiply. An assigned mask takes precedence. Without one, Common Shader uses the unpacked normal Y or derives it from two vertical height samples. For selective lighting on an opaque painting, bind the baked mask. Verify the blend style in each receiving game.
4. For isolation, use only a white Point Light at the origin with inner radius 2 and outer radius 3 to cover the frame uniformly. Omit the sky sprite. At peak check the upper edges of the ears, scarf and glass. The cheek, center of the glass and shelf must remain black. Disable the effect by setting its light intensity to zero. An unmasked active light would flood the frame.
5. For the composite, use one white Global Light on the storm style. Import **TeaHouseBolt.png** as a Single sprite with center pivot, 1000 PPU and no mipmaps. Place its 336 × 360 frame at pixel (456, 290), order 1. Use a Base Map only material. Assign it to Bolt on StormLight. At idle keep intensity and bolt opacity at zero. On the lightning event call `storm.Trigger()`. The intensity follows `2.4 × (1 − clamp01(t / 1.2))²` for time t in seconds. The web demo interpolates Unity captures at 0, 0.15, 0.60, 1.35 and 2.40. The All tab fades its matching peak into the current idle capture.

### HDR emission and night glow

1. Import **TeaHouseEmission.png** as Default with sRGB off. Assign `_EmissionMap` to the shop. The baker combines the recessed joints and moss at 68% weight with the tree house window and right paper lamp at 26% of the [glass selection](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderShowcase.cs). The independent **TeaHouseGround.png** contains just the paving.
2. Enable `_UseHDR` on the shop. Keep the courier’s HDR switch off and its emission slot empty. Use white emission color and strengths 0, 1.5, 3, 4.5 and 6. In isolation disable Receive 2D Lights and all lamps. Check the window, paper lantern and blue-green joints. The fox, its lantern, left lamp, foliage and tea set must remain black.
3. Restore the complete rig. Enable HDR, Neutral tonemapping and Bloom. In the composite, a lamp may illuminate its surroundings through a Point Light even when it has no material emission. Use the isolated view to check the actual emission.

### Combine all controls

Use the five [placed lamps](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/common-shader-2d#reproduce-the-lighting) on unmasked Multiply at 64.4% of the listed intensities. Keep them fixed. Use Accurate normals, 12% inner radius and falloff 0.58. Set the ambient color to (0.28, 0.56, 1).

| Control | Settings | Frame bit |
| --- | --- | --- |
| Global light | Night 0.14 or Dusk 0.42 | 32 |
| Point lights | Both lights, with the warm center at (1010, 535) | 16 |
| Normal map | Relief on both sprites | 8 |
| Mask · Lightning | A white flash on upper edges and a separate bolt | 4 |
| HDR · Emission | Shop and paving at strength 6 or disabled | 2 |
| Bloom | Intensity 0.75 or 0 | 1 |

At Dusk the default is `all-59.jpg`. A strike briefly reaches `all-63.jpg`. With HDR off the same pair is 57 and 61. Normal and HDR comparisons always keep the storm at rest.

### Verify the result

The [native replay](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/replay_common_shader.py) installs the template twice, migrates a sample and reopens the reference scene. It imports six maps and a bolt sprite and renders 64 combinations plus 19 comparison pairs. Check nine warm light positions, five flash levels and five emission levels. At the default Normal position, measure 19 patches. Before JPEG encoding, check the entire Mask and HDR frames for light outside the selected regions. Require equal RGB for the white flash.

| Test | Reference camera result |
| --- | --- |
| Normal | At x = 1136, relief changed the wood patch by 0.05459 mean absolute red. Moving the warm light from x = 686 to 1436 lowered path red from 0.25000 to 0.01436. |
| Mask | The isolated peak lit 11,150 fox pixels and 206 lamp pixels. The upper edge at (231, 393) reached 2.29102 red. The glass center, cheek, shelf, channel difference and outside contribution stayed at zero at peak. Changing X and Z at fixed Y gave 0.247 red in both shader samples. |
| HDR | The window, paper lantern and ground emitted. Green at (947, 846) rose to 1.45801. The stone at (750, 825) and the courier lantern stayed at 0. |
| All | All 64 captures differed. Bloom increased the halo in 32 of 32 pairs. With all other effects enabled, green at (278, 427) rose from 0.32764 to 0.37085. |
| Playback | The light and bolt clear on completion and disable in Play Mode. Compare both camera sequences at 25 fps. Frame 0 is idle, 1 is the peak, 16 shows the decay and 31 matches frame 0 byte for byte. |

The kit includes the guide, artwork, maps, shader, Editor baker and storm component. The native test harness stays in the repository. A masked additive style, Accurate normals, full-resolution light buffers and high quality Bloom add GPU work. Measure the receiving game on its target hardware.
