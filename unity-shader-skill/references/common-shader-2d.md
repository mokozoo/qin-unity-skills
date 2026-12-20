# Common Shader for 2D games

## Set up a 2D game

Every new 2D Unity game owns one editable **Common Shader** and a shared default material from the first scene. Start with **Base Map only**. When asked to add 2D lighting, bring the same implementation into the existing game, migrate the whole world and set up the lights. Use this route even when the request mentions only a sprite, Common Map or Light 2D as the starting point for game lighting. Keep a single-object repair scoped to its actual consumers.

Apply this contract to world SpriteRenderer and TilemapRenderer draws, including backgrounds, characters, props and inactive or streamed content. Keep Canvas, UI Toolkit, particles, dedicated effect passes and 3D surfaces with their own renderers. In a mixed game classify each draw. Preserve explicit user exceptions. A custom 2D world shader still follows the map, scale, light, coverage and verification rules below.

### Install the game copy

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
| Mask Map `_UseMaskMap` | `_MaskTex` as linear RGBA data. A white or black channel is intentional. | Weight highlights and the inner alpha edge more strongly, with a 0.2 floor. Supply the result to each blend-style channel. Off gives white. |
| HDR Emission `_UseHDR` | `_EmissionMap` RGB with HDR color and intensity. A black painting emits nothing. | Scale the original hue by a luminance ramp above the highlight threshold. Add emission after light composition, before straight-alpha blending. Off adds zero. |

- Keep normal, mask and emission UVs registered through slicing, packing and animation. Disable atlas rotation for tangent maps. Supply extruded padding for the one-texel normal kernel and filtering at every sampled mip. Split or repack unpadded sheets before using the kernel, or supply a normal. Check an adjacent high-contrast cell for bleed. Match scene units and light radii to the game's scale.
- For material inputs use the [Inspector](../assets/CommonShader/Editor/CommonShaderGUI.cs). After programmatic texture assignment or removal call `CommonShader2D.RefreshMaps(material)`. Presence uses bindings, so a 1×1 swatch works. Keep material controls shared only for identical behavior. Do not change one actor through the shared default.
- For Sprite Editor secondary textures use the exact input names above. [CommonSpriteMaps](../assets/CommonShader/CommonSpriteMaps.cs) updates presence on sprite changes. Installation adds it for existing sprite secondaries. Add it to animated actors starting without maps. Preserve its property block when applying overrides. Use one source per slot. For mixed tile sets, group by compatible atlas and map availability, assign aligned textures to shared materials and verify every group.

### Add 2D lighting

1. Turn on Receive 2D Lights. Trace camera culling, sorting layers, rendering layers and blend styles to each world draw. Establish one neutral white Global Light 2D at intensity 1 for each uncovered layer group using Multiply. Reuse existing globals and keep the art direction. Reduce ambient only after the neutral comparison. Avoid duplicate globals on the same layer and style.
2. Add a local Point or Freeform Light 2D at the source. Match radius, falloff and color to the art. With normals enabled, select Fast or Accurate normal quality on the local light, set a nonzero normal distance and sweep it across the sprite. A global light alone cannot demonstrate relief.
3. For masks, choose a Renderer 2D blend style that reads the intended RGBA channel. Start with Multiply with Mask on red, or use an additive masked accent above the ambient light. Verify that unmasked styles ignore the mask. Use Shadow Caster 2D only on intended occluders and check silhouettes, sorting groups and moving receivers.
4. For emission, enable HDR in the active URP asset and camera and verify a floating-point target before tonemapping. Keep glow optional. Use Bloom in the receiving Volume only when requested, with postprocessing enabled on that camera. Check the emissive source with Bloom off. Preserve transparent pixels and apply renderer tint and alpha once.

### Verify the game

Reopen a scene and Prefab and instantiate a runtime actor. Compare Base Map only against the original at the same camera, then dim and restore a light. For each map test off, generated, painted and cleared. Compare normal direction after a flip, a masked light with zero and full response, a highlight above 1 in linear HDR and a half-alpha edge over two backgrounds. Swap between frames with and without secondary maps. Check a tile, an untouched UI control and a second shared-material consumer. Repeat migration and require stable GUIDs, saved values and no new assignments.

Use [active draw checks](materials.md#verify-the-active-draw) for variants and custom work. The base color path needs one artwork sample. The optional normals pass uses one coverage sample plus four height taps or one supplied normal. Painted masks and emission add one sample each to the color pass. Measure transparent overlap, property blocks, batching, light textures and GPU cost on the target before expanding coverage. Report tested renderers, exceptions and remaining hardware gaps.
