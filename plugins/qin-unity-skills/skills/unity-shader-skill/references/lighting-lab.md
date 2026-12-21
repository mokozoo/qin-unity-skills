# 2D Lighting Lab

## Brief explanation

[Open Common 2D Shader](../assets/LightingLab/preview/index.html) from the installed Skill. The page runs offline and displays Unity camera captures. Use **All** to mix lighting or inspect the original **Base Map**. Choose **Normal**, **Mask** or **HDR**. Turn **Full scene** **Off** to see the selected effect alone on black. Turn it **On** to see the complete scene at the same position or intensity. You can also click either detail. The large image follows the selected detail. Returning to All restores its settings. Playback is opt-in. Reduced motion steps through Normal and HDR. A strike always returns to rest.

| Case | What to try |
| --- | --- |
| **All** | Choose Dusk or Night, mix the four switches and trigger **Mask · Flash once**. Compare the result with Base Map. |
| **Material** | Select Off, Auto or Map independently for Normal, Mask and HDR. Use Flash once to see an enabled mask. Reset clears all three channels. |
| **Normal** | Move the amber point light over the teapot and paving. A fixed blue light reveals the fox and leaves at the left. |
| **Mask** | Set **Flash peak**. Press **Flash once**. With Full scene off, a white flash catches only the upper edges of the fox and left lamp. Turn it on and replay to see the sky bolt. |
| **HDR** | Raise emission from zero. Watch the stone joints, tree house window and paper lantern. The fox and left lamp stay dark in isolation. |

The shop and courier are separate sprites. The lamp on the left is painted into the shop. Normal and Mask each have two thumbnails, one per sprite. HDR shows the tree house emission and the ground-only alternative. Downloads include the complete game template in `CommonShader.zip`, the originals, six maps and a separate lightning sprite. For a manual install in a clean URP 2D project, extract the CommonShader folder under Assets/Rendering. Create a Qin/2D/Common Shader material and assign it to a world sprite. For automatic binding use the Skill below. The browser previews supplied sample maps. Apply your own textures in Unity.

### Use the Skill in Codex

Invoke `$unity-shader-skill` from a grouped installation or `$qin-unity-skills:unity-shader-skill` from the plugin. Resolve the directory containing this Skill’s SKILL.md as `<shader>`. No repository checkout is required.

- **Show me the demo.** Open [preview/index.html](../assets/LightingLab/preview/index.html) from this installation. Double-clicking it works offline without Python or Unity. For a specific tab use the file URL printed by the first command. If the built-in browser requires HTTP, run the second command in the task workspace, open its printed loopback URL, then stop the process when the viewer is closed. Never publish the demo. No installation step runs in preview mode.
- **Add Common 2D Shader to my game.** Identify the receiving Unity project, [install and bind the editable game copy](common-shader-2d.md#install-the-game-copy), verify the material and test a spawned renderer. Start new games with Base Map only. For lighting, choose the receivers, tune the rig and show the final camera. For ground emission, specify the cracks that should glow and stones that should stay dark. Keep 3D and UI unchanged.
- **Make or replace my maps.** Use [Generate Common 2D Maps](common-shader-2d.md#generate-and-replace-maps) on game artwork or assign original user textures. [Connect the player toggles](common-shader-2d.md#give-the-player-control) when requested. Export the sample kit with the third command only when the user wants the teaching assets.

~~~text
python3 -B "<shader>/scripts/common_shader.py" --demo --case material
python3 -B "<shader>/scripts/common_shader.py" --serve --case material
python3 -B "<shader>/scripts/common_shader.py" --export-kit "<output>/LanternLab.zip"
~~~

The available cases are `all`, `material`, `normal`, `mask` and `hdr`. The server listens only on 127.0.0.1 and stops on Ctrl+C.

## Concrete code

Use the [game material](../assets/CommonShader/CommonShader.shader) to reproduce the Material tab. **Off** disables the channel. **Auto** enables it with no assigned map. **Map** enables it with a supplied texture. Remove the texture to return to Auto. Assignment never acts as the switch. The gallery keeps the same lights and Bloom for all 27 captures. **Base Map** shows the unlit source.

| Channel | Enabled with no texture | Enabled with a texture |
| --- | --- | --- |
| Normal | The shader derives slopes from Base Map brightness and coverage for point lighting. | The tangent normal in `_NormalMap` controls the surface relief. |
| Mask | Positive normal Y selects upward edges on the fox. The shader derives Y from the art if there is no normal texture. | `_MaskTex` selects the fox and the painted lamp inside the background. The white light is zero between events. |
| HDR | Bright parts of the shop sprite emit above the threshold. | `_EmissionMap` confines glow to the tree house and paving. Raise the HDR color or strength and compare Bloom. |

Call `storm.Trigger()` once from the event that starts a strike. [StormLight.cs](../assets/CommonShader/StormLight.cs) sets the white light to 2.4 immediately. The light and optional bolt fade together for 1.2 seconds. A repeat trigger restarts the pulse. Disabling the component clears it.

Use [SurfaceMaps.cs](../assets/CommonShader/Editor/SurfaceMaps.cs) in the Editor to prepare a sprite before atlas packing. `SurfaceMaps.Bake(art, width, height, step, maskCoverage)` takes bottom-up sRGB pixels and an optional byte matte aligned with the source. Omit the matte to use sprite alpha. The returned arrays contain the normal, a grayscale upper-edge mask and a bright-pixel emission fallback. Keep authored channels and select emitters explicitly for this example.

The Unity example saves the maps as RGB textures and bakes a separate RGBA bolt. It reimports the exact PNGs used in the kit. Bind both normals and masks. Only the shop material receives an emission texture.

## Detailed explanation and steps

### Prepare the same scene

1. Extract the locally exported `LanternLab.zip` outside your game. For a new Unity 6000.7.0f1 URP 17.7 2D example with UI and Tilemap, copy the LanternLab directory into Assets. If the game already owns Common Shader, import only the Art folder and use the game’s existing material and map tools. Preserve its GUIDs. For ordinary games skip the example art entirely.
2. In the pipeline used by the active quality level, choose Renderer 2D, Linear color, HDR on, MSAA off, light texture scale 1 and assigned Post Process Data. Set the gameplay camera to orthographic size 0.4705, position (0, 0, −2), 1672 × 941, HDR and post-processing on. Include the Volume layer. Keep a single global Volume, Neutral tonemapping and high quality Bloom at threshold 1.05, intensity 0.75, scatter 0.75.
3. Import TeaHouse.png and Courier.png as Single sprites with sRGB, center pivots and 1000 pixels per unit. Put the shop at the origin. Put the courier at (−0.284, −0.2095, 0) with uniform scale 285/1254 and sorting order 2. The replay adds a soft contact shadow at (567, 813), order 1. For any pixel (x, y) measured from the top left, world XY is ((x − 836) / 1000, (470.5 − y) / 1000). Scale offsets, radii and normal distances together if the game uses another PPU.
4. Keep the original map dimensions, use Clamp, Bilinear, NPOT None and uncompressed import for this reference. Use mipmaps for the reduced courier only. Use a separate **Qin/2D/Common Shader** material per sprite. Assign each SpriteRenderer its sprite and material. Enable **Receive 2D Lights**. In the material Inspector, each toggle reveals its own slot. Material assignments in code need `CommonShader2D.RefreshMaps(material)` after any map changes. Keep atlas UVs, padding and pivots aligned. Avoid tangent map rotation.
5. Match the rig below. Use the prebuilt maps for this artwork. Leave gaps empty for automatic shading or bake maps once in the Editor for manual edits. Inspect small details at gameplay scale and paint corrections where luminance alone misses a boundary.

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
5. For the composite, use one white Global Light on the storm style. Import **TeaHouseBolt.png** as a Single sprite with center pivot, 1000 PPU and no mipmaps. Place its 336 × 360 frame at pixel (456, 290), order 1. Use a Base Map only material. Assign it to Bolt on StormLight. At idle keep intensity and bolt opacity at zero. On the lightning event call `storm.Trigger()`. The intensity follows `2.4 × (1 − clamp01(t / 1.2))²` for time t in seconds. The web demo interpolates Unity captures at 0, 0.15, 0.60, 1.35 and 2.40. The All or Material tab fades its matching peak into the current idle capture.

### HDR emission and night glow

1. Import **TeaHouseEmission.png** as Default with sRGB off. Assign `_EmissionMap` to the shop. The baker combines the recessed joints and moss at 68% weight with the tree house window and right paper lamp at 26% of the glass selection. The independent **TeaHouseGround.png** contains just the paving.
2. Enable `_UseHDR` on the shop. Keep the courier’s HDR switch off and its emission slot empty. Use white emission color and strengths 0, 1.5, 3, 4.5 and 6. In isolation disable Receive 2D Lights and all lamps. Check the window, paper lantern and blue-green joints. The fox, its lantern, left lamp, foliage and tea set must remain black.
3. Restore the complete rig. Enable HDR, Neutral tonemapping and Bloom. In the composite, a lamp may illuminate its surroundings through a Point Light even when it has no material emission. Use the isolated view to check the actual emission.

### Combine all controls

Use five fixed lamps on unmasked Multiply with Accurate normals, 12% inner radius and falloff 0.58. Set the ambient color to (0.28, 0.56, 1). Multiply each intensity below by 0.644 for this rig. Positions and lengths are in pixels.

| Light | Center | Intensity | Outer radius | Normal distance |
| --- | --- | --- | --- | --- |
| Mint glass bell | 231, 422 | 4.5 | 355 | 188 |
| Attic window | 1283, 256 | 2.45 | 462 | 225 |
| Door lantern | 1520, 398 | 5 | 435 | 230 |
| Counter fill | 1030, 520 | 1.34 | 385 | 220 |
| Carried lamp | 662, 693 | 4.6 | 349 | 175 |

| Control | Settings | Frame bit |
| --- | --- | --- |
| Global light | Night 0.14 or Dusk 0.42 | 32 |
| Point lights | Both lights, with the warm center at (1010, 535) | 16 |
| Normal map | Relief on both sprites | 8 |
| Mask · Lightning | A white flash on upper edges and a separate bolt | 4 |
| HDR · Emission | Shop and paving at strength 6 or disabled | 2 |
| Bloom | Intensity 0.75 or 0 | 1 |

At Dusk the default is `all-59.webp`. A strike briefly reaches `all-63.webp`. With HDR off the same pair is 57 and 61. Normal and HDR comparisons always keep the storm at rest.

### Verify the result

The native replay installs the template twice, migrates a sample and reopens the reference scene. It imports six maps and a bolt sprite and renders 27 material states, 64 lighting combinations and 19 comparison pairs. Check that the three map sources produce distinct results. Check that disabling Mask blocks the white strike without dimming the regular lights. Verify that generating maps twice preserves the source and the first output files. Check nine warm light positions, five flash levels and five emission levels. At the default Normal position, measure 19 patches. Before JPEG encoding, check the entire Mask and HDR frames for light outside the selected regions. Require equal RGB for the white flash.

| Test | Reference camera result |
| --- | --- |
| Normal | At x = 1136, relief changed the wood patch by 0.05459 mean absolute red. Moving the warm light from x = 686 to 1436 lowered path red from 0.25000 to 0.01436. |
| Mask | The isolated peak lit 11,150 fox pixels and 206 lamp pixels. The upper edge at (231, 393) reached 2.29102 red. The glass center, cheek, shelf, channel difference and outside contribution stayed at zero at peak. Changing X and Z at fixed Y gave 0.247 red in both shader samples. |
| HDR | The window, paper lantern and ground emitted. Green at (947, 846) rose to 1.45801. The stone at (750, 825) and the courier lantern stayed at 0. |
| All | All 64 captures differed. Bloom increased the halo in 32 of 32 pairs. With all other effects enabled, green at (278, 427) rose from 0.32764 to 0.37085. |
| Playback | The light and bolt clear on completion and disable in Play Mode. Compare both camera sequences at 25 fps. Frame 0 is idle, 1 is the peak, 16 shows the decay and 31 matches frame 0 byte for byte. |

The kit includes the guide, artwork, maps, shader, Editor baker and storm component. The native test harness stays in the repository. A masked additive style, Accurate normals, full-resolution light buffers and high quality Bloom add GPU work. Measure the receiving game on its target hardware.
