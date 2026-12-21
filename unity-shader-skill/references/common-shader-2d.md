# Common Shader for 2D games

## Set up a 2D game

Every new 2D Unity game owns one editable **Common Shader** and a shared default material from the first scene. Start with **Base Map only**. When asked to add 2D lighting, bring the same implementation into the existing game, migrate the whole world and set up the lights. Use this route even when the request mentions only a sprite, Common Map or Light 2D as the starting point for game lighting. Keep a single-object repair scoped to its actual consumers.

Apply this contract to world SpriteRenderer and TilemapRenderer draws, including backgrounds, characters, props and inactive or streamed content. Keep Canvas, UI Toolkit, particles, dedicated effect passes and 3D surfaces with their own renderers. In a mixed game classify each draw. Preserve explicit user exceptions. A custom 2D world shader still follows the map, scale, light, coverage and verification rules below.

For existing orthographic meshes rendered by URP Forward, preserve the active pipeline. [Check the actual draw and each receiver](../../unity-effects-skill/references/lighting-acceptance.md#check-each-receiver-in-the-player) before changing any material or light.

### Install the game copy

When the user requests a new 2D game or asks to apply the shader, perform both the copy and Unity binding steps below and verify the result. Opening the [local demo](lighting-lab.md#use-the-skill-in-codex) alone leaves game files unchanged. Resolve `<pack>` as the parent of this installed Skill directory. No download, public site or example scene is needed for installation.

1. Use URP with Renderer 2D for new projects. Verify the active quality pipeline, default renderer and gameplay camera. The [template](../assets/CommonShader/CommonShader.shader) targets Unity 6000.7, URP 17.7, shader model 3.5, UI and Tilemap modules. For an existing pipeline, adapt its Sprite Lit passes to this contract and test that backend. Keep the project's render pipeline and 3D lighting intact.
2. Inventory scenes, Prefabs, Addressables, tile sets, animation frames, spawn and pool factories, shared materials, secondary textures and property writers. Identify the existing common shader first. Extend it in place if present. Otherwise run the [installer](../scripts/common_shader.py) in the game's tagged workspace. Use the project's runtime folder outside an Editor-only assembly. Preserve the nested Editor folder. Unity creates local GUIDs. Rerunning the installer preserves matching sources, the material and metadata. Reconcile any reported custom copy in place.

~~~text
python3 -B "<pack>/unity-shader-skill/scripts/common_shader.py" --project "<game>" --destination Assets/Rendering/CommonShader
~~~

3. Run [CommonShaderSetup.Install](../assets/CommonShader/Editor/CommonShaderSetup.cs) with the project's background Edit Mode runner on a clean receiver. Set the following **child environment** from the inventory. The standalone Unity CLI arguments after the launcher are shown below. On Windows use the same Python scripts with the project's Python 3 interpreter.

| Input | Value |
| --- | --- |
| `QIN_COMMON_2D_ROOTS` | Semicolon-separated game folders under Assets, such as `Assets/World;Assets/Characters`. Include every owned scene and Prefab root. Exclude vendors and samples. An empty world folder works for a new game. |
| `QIN_COMMON_2D_LIGHTS` | Set to `1` to receive Light 2D. Omit for a new Base Map game. Omission preserves prior edits. |
| `QIN_COMMON_2D_MATERIALS` | Semicolon-separated exact paths of all verified world-only stock sprite materials and existing Common Shader materials to update in place. Omit when the world uses only engine defaults. Split shared non-world consumers first. |

~~~text
run "<game>" --non-interactive --no-pager --no-accelerator --no-tail --log-file "<run>/common.log" -- -executeMethod Qin.Lighting2D.CommonShaderSetup.Install
~~~

4. Verify the new `CommonShader.mat` beside the shader. The command binds empty and engine-default slots and upgrades the listed materials. Check every `Common Shader review` line. Port special behavior into a Common Shader variant, preserve animated property names and bind the variant. Retain only explicit exceptions. A warning is an unresolved consumer until reviewed. Never replace the original image files or flatten the artwork. Preserve sprite IDs, slices, pivots, PPU, transforms, flips, draw mode, sorting and atlas UVs.
5. Editor creation through ObjectFactory uses the shared material. For code-created sprites or tiles call [CommonShader2D.BindNew](../assets/CommonShader/CommonShader2D.cs) after assigning the sprite with a serialized reference to the game material. Cover pool reuse and later material writes. Use `animatedSecondaryMaps: true` when later frames may supply maps. Rerun the inventory after content generation. Require zero unexplained bypasses.

### Choose the maps

The Sprite or tile supplies Base Map (`_MainTex`) at UV0. The default uses artwork, white tint and sprite alpha. Receive 2D Lights, Normal Map, Mask Map and HDR Emission start off. A disabled map contributes nothing even if assigned. Switching on Normal or Mask also engages 2D lighting. Each enabled channel prefers an aligned authored map and otherwise derives its result from the current Base Map on the GPU. No generated texture files, Read/Write import or per-frame CPU baking are required.

| Independent switch | Authored input | Missing input |
| --- | --- | --- |
| Normal Map `_UseNormalMap` | `_NormalMap` as a tangent-space normal, imported as Normal Map. Adjust Relief. | Compute a height from coverage and luminance. Take four one-texel differences in texture space, normalize and use the NormalsRendering pass. Off gives a flat normal. |
| Mask Map `_UseMaskMap` | `_MaskTex` as linear RGBA data. A white or black channel is intentional. | Read only the unpacked tangent normal Y. Without a normal map, use two vertical Base Map samples to derive Y. Apply `smoothstep(0.30, 0.70, normalY)` with alpha coverage in every channel. This works with point-light normals off. Off gives zero to the non-inverted masked light. Keep the global and point lights on unmasked Multiply. |
| HDR Emission `_UseHDR` | `_EmissionMap` RGB with HDR color and intensity. A black painting emits nothing. | Scale the original hue by a luminance ramp above the highlight threshold. Add emission after light composition, before straight-alpha blending. Off adds zero. |

- Keep normal, mask and emission UVs registered through slicing, packing and animation. Disable atlas rotation for tangent maps. Supply extruded padding for the one-texel normal kernel and filtering at every sampled mip. Split or repack unpadded sheets before using the kernel, or supply a normal. Check an adjacent high-contrast cell for bleed. Match scene units and light radii to the game's scale.
- For material inputs use the [Inspector](../assets/CommonShader/Editor/CommonShaderGUI.cs). After programmatic texture assignment or removal call `CommonShader2D.RefreshMaps(material)`. Presence uses bindings, so a 1×1 swatch works. Keep material controls shared only for identical behavior. Do not change one actor through the shared default.
- For Sprite Editor secondary textures use the exact input names above. [CommonSpriteMaps](../assets/CommonShader/CommonSpriteMaps.cs) updates presence on sprite changes. Installation adds it for existing sprite secondaries. Add it to animated actors starting without maps. Preserve its property block when applying overrides. Use one source per slot. For mixed tile sets, group by compatible atlas and map availability, assign aligned textures to shared materials and verify every group.

### Generate and replace maps

1. Use the GPU fallback immediately for each enabled empty slot. Assign an existing texture directly when available. A black map, a white map and a flat normal are valid supplied inputs. Clearing a slot selects the fallback on the next draw. Turning a channel off preserves its texture for later. The Normal switch controls point-light relief. An automatic Mask may still read the source normal Y independently.
2. For editable files select a game-owned PNG or JPEG in Unity's Project window and run **Assets → Qin → Generate Common 2D Maps**. The [Editor generator](../assets/CommonShader/Editor/CommonMapGenerator.cs) writes sibling `_Normal.png`, `_Mask.png` and `_Emission.png` at source size. It uses unique names on repeats and leaves the original import and material assignments intact. It imports the tangent normal as Normal Map and the other two as linear data. Work from a single untrimmed sprite before packing. For an atlas, bake each source separately, then pack the aligned layers together.
3. Paint or generate any subset yourself. Preserve the UVs and positive Y convention. For a painted normal use [MaskFromNormals](../assets/CommonShader/Editor/SurfaceMaps.cs) on its unpacked RGB pixels to bake an upward-edge mask. Paint unrelated regions black. HDR uses RGB emission weights in the PNG. Color and strength on the material produce values above 1. Limit emission to the intended luminous details.
4. Enable each chosen channel and drag its texture to the corresponding material slot or supply it as a sprite secondary. The offline baker uses a wider relief kernel than the live fallback. Compare both under a moving point light. Remove and restore the map without changing the switch. Verify the actual import size and filtering at gameplay scale.

### Give the player control

For a single character or tile layer, attach [CommonShaderControls](../assets/CommonShader/CommonShaderControls.cs) to its bound world renderer. Wire three UI Toggle **On Value Changed (Boolean)** events to the dynamic methods `SetNormal`, `SetMask` and `SetHDR`. Initialize the UI from the material or the game's settings. Keep the light rig and Bloom in the scene. Enabling a mask arms the receiver. The gameplay event triggers the white light separately.

~~~csharp
controls.SetNormal(true);
controls.SetNormalMap(paintedNormal);
controls.SetNormalMap(null);  // The empty slot now uses the shader fallback.
controls.SetMask(true);
controls.SetHDR(false);
~~~

Use `SetMaskMap` and `SetEmissionMap` the same way. Use one texture source per slot. Remove any sprite secondary too when testing a missing input. The first change creates one private material for this renderer. Call `Restore()` on pool return to restore the original and release the copy. For a shared quality setting, update a game-owned group material once and refresh its map bindings after texture changes. Avoid one instance per tile or per-frame copies. Keep unselected objects out of each group.

### Add 2D lighting

A lighting request includes Common Shader tuning, one Global Light 2D, local Point Lights where the scene calls for them, HDR, Bloom and a visible Unity result. Installing the shader or setting `QIN_COMMON_2D_LIGHTS=1` only prepares the materials. Finish the scene and camera work too. Keep a new game at Base Map only until lighting is requested. Honor explicit exceptions.

For a lit 2D scene, check normals on each eligible world sprite and tile. Keep authored channels and derive missing inputs for enabled effects. Select mask receivers and HDR emitters separately. For lightning, select only upper edges from positive normal Y. Keep flat, horizontal-facing and downward normals dark. Alpha and an optional matte limit the receivers. Use the [storm recipe](lighting-lab.md#mask-map-and-lightning) for a white additive light that peaks on the event and fades to zero over 1.2 seconds. Keep normal scene lights independent. Leave unselected regions black and disable HDR on non-emitters. Disable Mask on unrelated Common Shader draws. For other shaders or inverted filters, verify coverage and use a separate sorting layer when necessary. Use the [Editor baker](../assets/CommonShader/Editor/SurfaceMaps.cs) to select a shape inside opaque art. Check dark control regions and the full composite.

1. **Establish the ambient light.** Turn on Receive 2D Lights. Trace the gameplay camera, culling, sorting and rendering layers to each draw. Reuse one Global Light 2D on Multiply across the world. Cover each layer once per style, including when scenes load additively. Compare neutral white at intensity 1 to the source, then set ambient color and intensity for the time of day. Keep navigation and silhouettes legible.
2. **Place lights at real sources.** Put Point Lights at lamps, windows and carried objects. Parent moving lights to their source. Set the radius, inner radius, color and falloff at game scale. Add a restrained fill only where reflected light helps the player read an object. Use Freeform for shaped light and Shadow Caster 2D only on intended occluders. Check overlaps, sorting groups and moving receivers. In an evenly lit scene without a local source, keep the global light alone.
3. **Tune the material under those lights.** Choose Relief by sweeping a local light with Fast or Accurate normals and nonzero normal distance. A global alone cannot show relief. Use a matching RGBA blend style for masks, such as Additive with Mask on red for lightning. Keep ambient on unmasked Multiply. Check derived and supplied maps with lights off and on. Start HDR emission from the generated highlights. If pale fur, cloth or glazed surfaces emit, narrow the threshold or supply an aligned emission map limited to the intended sources. Verify those pixels with emission disabled.
4. **Tune Bloom by default.** Enable HDR in the active URP asset and camera. Check that the active 2D Renderer has Post Process Data, the gameplay camera enables post-processing and its Volume mask reaches the intended profile. Reuse the scene's Volume and profile, isolating changes from unrelated cameras. Check a floating-point source above 1 before tonemapping. With exposure and tonemapping fixed, raise Bloom from zero and tune threshold, intensity and scatter until light extends beyond the lamp while trim, character edges and dark areas stay distinct. Match the art and screen size. Check the HUD separately. Preserve straight alpha and apply tint once.
5. **Show the result.** Use actual scene artwork and a distinct character or prop at playing scale. For standalone demonstrations use representative assets with clear rights. Capture the same game camera at Base Map only, ambient only, lit with Bloom off and final with Bloom on. Compare an emitter, a nearby pixel outside it and a distant control. Check a bright non-emitter. A checkbox with no pixel change needs investigation. Save and reopen the scene, materials and profile, then render again. Show the final Unity image first with an accessible comparison and the actual settings. Identify any test scene and untested targets.

See the [woodland tea house](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/common-shader-2d) for a renderer-tested starting point. Its cool ambient intensity of 0.42 and Bloom threshold 1.05, intensity 0.56 and scatter 0.75 fit that night scene. Tune each game independently.

In the [installed 2D Lighting Lab](../assets/LightingLab/preview/index.html), [make the maps and bolt](lighting-lab.md#2d-lighting-lab) and compare both sprites. Sweep a warm point light past a fixed cool fill. Use one white masked light on the fox and left lamp. Keep the bolt separate. Check emission on the ground and tree house with and without Bloom.

### Verify the game

Reopen a scene and Prefab and instantiate a runtime actor. Compare Base Map only against the original at the same camera, then dim and restore a light. For each map test off, generated, painted and cleared. Compare normal direction after a flip, a masked light with zero and full response, a highlight above 1 in linear HDR and a half-alpha edge over two backgrounds. Swap between frames with and without secondary maps. Check a tile, an untouched UI control and a second shared-material consumer. Repeat migration and require stable GUIDs, saved values and no new assignments.

Use [active draw checks](materials.md#verify-the-active-draw) for variants and custom work. The base color path needs one artwork sample. The optional normals pass uses one coverage sample plus four height taps or one supplied normal. Painted masks and emission add one sample each to the color pass. Measure transparent overlap, property blocks, batching, light textures and GPU cost on the target before expanding coverage. Report tested renderers, exceptions and remaining hardware gaps.
