# 2D Lighting Lab

## Brief explanation

[Open the lab](https://qinbatista.github.io/qin-unity-skills/lighting/). Use **All** to mix lighting or inspect the original **Base Map**. Choose **Normal**, **Mask** or **HDR**. Turn **Full scene** **Off** to see the selected effect alone on black. Turn it **On** to see the complete scene at the same position or intensity. You can also click either detail. The large image follows the selected detail. Returning to All restores its settings. Playback is opt-in and reduced motion selects static samples.

| Case | What to try |
| --- | --- |
| [All](https://qinbatista.github.io/qin-unity-skills/lighting/?case=all) | Choose Dusk or Night and mix the five switches. Compare the result with Base Map. |
| [Normal](https://qinbatista.github.io/qin-unity-skills/lighting/?case=normal) | Move the amber point light over the teapot and paving. A fixed blue light reveals the fox and leaves at the left. |
| [Mask](https://qinbatista.github.io/qin-unity-skills/lighting/?case=mask) | Flash once. Watch the bolt, mint leaf edges, copper outlines on the cups and the rim of the scarf. |
| [HDR](https://qinbatista.github.io/qin-unity-skills/lighting/?case=hdr) | Raise emission from zero. Follow the courier’s lantern, window, cups, moss and stone joints. |

The scene has two independent sprites. The cat, cups and trees are painted into the shop image. The scarf, satchel and lamp move with the fox. Each sprite uses its own normal, RGB mask and emission maps. Open either thumbnail to inspect it. The seventh map isolates the ground for other scenes. The browser plays Unity camera captures.

### Use the Skill in Codex

1. Open the receiving Unity project. Choose the [local Skill](https://github.com/qinbatista/qin-unity-skills#grouped-installation) with `$unity-shader-skill` or the [plugin](https://github.com/qinbatista/qin-unity-skills#native-plugin) with `$qin-unity-skills:unity-shader-skill`.
2. Identify the 2D scene, light sources, visible objects and any authored maps. For ground emission, specify which cracks should glow and which stones should stay dark. Keep the game’s scale, sprite pivots and authored material controls.
3. Ask for matching camera captures. Check each object under moving light, during the flash and with emission isolated. Inspect the final scene with Bloom. New games start with Base Map only until lighting is requested. Keep 3D and UI on their existing pipelines.

## Concrete code

Use [SurfaceMaps.cs](https://github.com/qinbatista/qin-unity-skills/blob/master/unity-shader-skill/assets/LightingLab/Editor/SurfaceMaps.cs) in the Editor for each sprite that needs maps. Pass bottom-up sRGB bytes from a readable source texture before atlas packing. Save each output as an RGB texture with the original dimensions. Keep supplied textures for any channel the artist already authored.

~~~csharp
// Editor, using Qin.Lighting2D.Examples
var (normal, mask, emission) = SurfaceMaps.Bake(
    source.GetPixels32(), source.width, source.height, step);
~~~

The [lab authoring code](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) adds the fork, glass and ground accents and reimports the saved PNGs. Assign the three imported textures to each material. The example below assumes a material that already receives 2D lights.

~~~csharp
material.SetTexture("_NormalMap", normalTexture);
material.SetTexture("_MaskTex", maskTexture);
material.SetTexture("_EmissionMap", emissionTexture);
CommonShader2D.RefreshMaps(material);
material.SetFloat("_UseNormalMap", 1);
material.SetFloat("_UseMaskMap", 1);
material.SetFloat("_UseHDR", 1);
material.SetFloat("_EmissionStrength", 6);
~~~

Call `storm.Trigger()` once from the gameplay event that starts a strike. [StormLight.cs](https://github.com/qinbatista/qin-unity-skills/blob/master/examples/common-shader-2d/StormLight.cs) drives the red light and its assigned green and blue lights together. Triggering again restarts the pulse. Disabling the component clears all three lights.

## Detailed explanation and steps

### Prepare the same scene

1. [Download the starter kit](https://qinbatista.github.io/qin-unity-skills/lighting/LanternLab.zip). Extract it outside your game. It contains source files and artwork to assemble in the Editor. Use a clean Unity 6000.7.0f1 URP 17.7 2D project with UI and Tilemap. Copy the `LanternLab` folder into Assets. If the game already owns Common Shader, bring in only Art, StormLight.cs and Editor/SurfaceMaps.cs. Preserve the existing shader, material and GUIDs. See [whole-game setup](https://github.com/qinbatista/qin-unity-skills/blob/master/unity-shader-skill/references/common-shader-2d.md).
2. In the pipeline used by the active quality level, choose Renderer 2D, Linear color, HDR on, MSAA off, light texture scale 1 and assigned Post Process Data. Set the gameplay camera to orthographic size 0.4705, position (0, 0, −2), 1672 × 941, HDR and post-processing on. Include the Volume layer. Keep a single global Volume, Neutral tonemapping and high quality Bloom at threshold 1.05, intensity 0.75, scatter 0.75.
3. Import TeaHouse.png and Courier.png as Single sprites with sRGB, center pivots and 1000 pixels per unit. Put the shop at the origin. Put the courier at (−0.284, −0.2095, 0) with uniform scale 285/1254 and sorting order 2. The replay adds a soft contact shadow at (567, 813), order 1. For any pixel (x, y) measured from the top left, world XY is ((x − 836) / 1000, (470.5 − y) / 1000). Scale offsets, radii and normal distances together if the game uses another PPU.
4. Keep the original map dimensions, use Clamp, Bilinear, NPOT None and uncompressed import for this reference. Use mipmaps for the reduced courier only. Use a separate **Qin/2D/Common Shader** material per sprite. Assign each SpriteRenderer its sprite and material. Enable **Receive 2D Lights**. In the material Inspector, each toggle reveals its own slot. Material assignments in code need `CommonShader2D.RefreshMaps(material)` after any map changes. Keep atlas UVs, padding and pivots aligned. Avoid tangent map rotation.
5. Match the rig below. Use the prebuilt maps for this artwork. Bake missing maps once in the Editor for new art. Inspect small details at gameplay scale and paint corrections where luminance alone misses a boundary.

### Isolate one effect

- **On** restores Dusk, the original sprites, all five switches, contact shadow, supporting lights and post-processing. Change only the selected sample. The All tab keeps its independent settings.
- **Off** retains both sprites’ alpha, UVs and transforms. Replace the painted RGB with neutral gray for Normal or black for Mask and HDR. Hide the contact shadow. Disable global lights, the five supporting lamps, unrelated material channels, Bloom and camera post-processing. Keep the floating-point target.
- Keep the warm light position or intensity fixed when comparing views. Zero flash and zero emission produce black in isolation. The flash preview returns to the selected level after playback. Switching tabs retains Full scene. Reset restores On and the default sample.

### Normal map and point light

1. Bake with step 1 on the shop and 4 on the reduced courier. Height is alpha times (0.2 + 0.8 × brightness), with sRGB weights 0.26, 0.64 and 0.10. Subtract opposite neighbors at one and three steps, weighting the differences by 2.1 and 1.05. Normalize (dx, dy, 1) and encode from −1…1 to 0…1.
2. Import both Normal PNGs as Normal map with Create from Grayscale off. Set Relief to 1.7 on the shop and 1.1 on the courier. For isolation use neutral linear RGB 60/255. Check a known ridge for inverted height.
3. Use two Point Lights on unmasked Multiply with Accurate normals, inner radius 12% and falloff 0.58. Use the table’s positions in pixels and lengths in world units. Move only the warm light. Ensure both lights cover the sprites’ sorting layers.

| Light | Center | RGB | Intensity | Radius | Normal distance |
| --- | --- | --- | --- | --- | --- |
| Cool fill | (410, 450) | (0.22, 0.68, 1) | 2.35 | 0.875 | 0.235 |
| Warm sweep | (236…1436 in steps of 150, 535) | (1, 0.64, 0.30) | 2.6 | 0.93 | 0.252 |

### Mask map and lightning

1. Import both Mask PNGs as Default with sRGB off. Preserve all three channels. The baker uses alpha changes around cutouts and directional brightness differences inside the painting. Red, green and blue carry separate light weights. The shop mask also contains the branching strike. A white mask would flood every surface.
2. In the example’s Renderer 2D, keep slot 0 as unmasked Multiply. Configure **Additive with Mask** for three styles, with slot 3 reading R, slot 1 reading G and slot 2 reading B. Create one pure red, green and blue Light 2D respectively. Set their intensities to zero. Avoid reassigning styles already used by a game.
3. For the complete scene use Global lights, one per storm style and sorting layer. For isolation use Point lights at the origin with inner radius 2 and outer radius 3. Their uniform centers cover the camera. Disable the two normal lights in isolation. Attach StormLight to red and assign Green Channel and Blue Channel in the Inspector.
4. Trigger the flash. It peaks at 2.4 after 80 ms and decays quadratically to zero by 800 ms. The slider samples 0, 0.15, 0.60, 1.35 and 2.40. Inspect the colored rims and check that the shelf interior remains dark. Move the bolt to its own layer if it must move independently.

### HDR emission and night glow

1. Use **TeaHouseEmission.png** and **CourierEmission.png** as Default with sRGB off. The baker isolates ridges, silhouettes and colored details. The example combines those with the [glass selections](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderShowcase.cs) and six patches of blue-green moss and stone joints. The lighting lab uses both complete emission maps. **TeaHouseGround.png** is an optional ground-only alternative.
2. Enable HDR Emission. Use white emission color and strengths 0, 1.5, 3, 4.5 and 6 on both sprites. The maps store linear weights between 0 and 1. Strength raises selected pixels above 1 before tonemapping. In isolation disable Receive 2D Lights and every light. Confirm the lantern and cracks brighten while the stone beside them stays dark.
3. Restore the full rig. Enable camera HDR, Neutral tonemapping and Bloom. Compare lamp edges before and after Bloom at constant exposure. Reduce emission on flat paint if nearby details wash out.

### Combine all controls

Use the five [placed lamps](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/common-shader-2d#reproduce-the-lighting) on unmasked Multiply at 64.4% of the listed intensities. Keep them fixed. Use Accurate normals, 12% inner radius and falloff 0.58. Set the ambient color to (0.28, 0.56, 1).

| Control | Settings | Frame bit |
| --- | --- | --- |
| Global light | Night 0.14 or Dusk 0.42 | 32 |
| Point lights | Both lights, with the warm center at (1010, 535) | 16 |
| Normal map | Relief on both sprites | 8 |
| Mask · Lightning | RGB rims and bolt at peak or storm lights at rest | 4 |
| HDR · Emission | Both emission maps at strength 6 or disabled | 2 |
| Bloom | Intensity 0.75 or 0 | 1 |

Dusk with everything enabled selects `all-63.jpg`. Disabling HDR selects `all-61.jpg`.

### Verify the result

The [native replay](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/replay_common_shader.py) installs the template twice, migrates a sample and reopens the reference scene. It imports all seven saved maps and renders 64 combinations plus 19 comparison pairs. Check nine warm light positions, five flash levels and five emission levels. At the default Normal position and both peaks, measure 19 patches across the scene and courier before JPEG encoding. Require colored pixels in every Mask and HDR patch. Check actual objects at display scale as well.

| Test | Reference camera result |
| --- | --- |
| Normal | At x = 1136, relief changed the wood patch by 0.05459 mean absolute red. Moving the warm light from x = 686 to 1436 lowered path red from 0.25000 to 0.01436. |
| Mask | Bolt blue at (476, 224) rose from 0 to 2.375. Shelf blue at (1030, 570) stayed at 0 and reached 2.375 in the unmasked control. |
| HDR | At (947, 846), green rose from 0 to 2.14063. At (750, 825), stone green stayed at 0. The carried lamp exceeded 1 in red. |
| All | All 64 captures differed. Bloom increased the halo in 32 of 32 pairs. Green at (278, 427) rose from 0.32764 to 0.43408 with the other effects on. |
| Playback | All three channels followed the same Play Mode pulse and returned to zero on completion and disable. |

The kit includes the guide, artwork, maps, shader, Editor baker and storm component. The native test harness stays in the repository. Three additive styles, Accurate normals, full-resolution light buffers and high quality Bloom add GPU work. Measure the receiving game on its target hardware.
