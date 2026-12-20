# 2D Lighting Lab

## Brief explanation

[Open the lab](https://qinbatista.github.io/qin-unity-skills/lighting/). Use **All** to mix lighting or inspect the original **Base Map**. Choose **Normal**, **Mask** or **HDR**. Turn **Full scene** **Off** to see the selected effect alone on black. Turn it **On** to see the complete scene at the same position or intensity. You can also click either detail. The large image follows the selected detail. Returning to All restores its settings. Playback is opt-in and reduced motion selects static samples.

| Case | What you control | What to watch |
| --- | --- | --- |
| [All](https://qinbatista.github.io/qin-unity-skills/lighting/?case=all) | Global light, point light, normals, masked lightning, ground HDR and Bloom | Select Dusk or Night and mix five independent switches. |
| [Normal](https://qinbatista.github.io/qin-unity-skills/lighting/?case=normal) | Direction of light at the surface | Check the teapot pattern and wood grain under the same moving point light. |
| [Mask](https://qinbatista.github.io/qin-unity-skills/lighting/?case=mask) | Where the storm light reaches | Off shows the fork. On adds its reflections in the valley, on the paving and along the scarf. |
| [HDR](https://qinbatista.github.io/qin-unity-skills/lighting/?case=hdr) | Which pixels emit and how strongly | Off shows only the emitting joints and moss. On adds the environment and Bloom. |

Use this example for 2D world sprites. Each new game starts with Base Map only. Respect its scale, renderers and existing material controls. A lighting request includes ambient light, motivated local lights, HDR, Bloom and a final in-game comparison. Keep 3D and UI with their own pipelines.

### Use the Skill in Codex

1. Open the receiving Unity project in Codex. Select [Local Skill](https://github.com/qinbatista/qin-unity-skills#grouped-installation) with `$unity-shader-skill` or [Codex plugin](https://github.com/qinbatista/qin-unity-skills#native-plugin) with `$qin-unity-skills:unity-shader-skill`.
2. Name the scene, the sprites and the effect. For ground emission, identify which surface should glow and which areas must stay dark. Supply any authored maps. The Skill describes generated fallbacks for missing inputs.
3. Ask for a fixed-camera comparison. Check relief under a moving light, shelf brightness during the storm and non-emitting stones beside the glowing joints. Keep these instructions in the guide. The public lab is for demonstration only.

## Concrete code

For a lightning strike, attach the kit’s [StormLight.cs](https://github.com/qinbatista/qin-unity-skills/blob/master/examples/common-shader-2d/StormLight.cs) to the dedicated storm light. Drag its **Trigger** method into the event that announces a strike or call `storm.Trigger()` once from game code. The component drives the same intensity function sampled in the lab.

~~~csharp
// StormLight.cs
public sealed class StormLight : MonoBehaviour
{
    public const float Peak = 2.4f;
    public const float Duration = 0.8f;
    private Light2D _light;
    private float _elapsed = Duration;

    public void Trigger()
    {
        _elapsed = 0;
        Sample(_elapsed);
    }

    public void Sample(float seconds)
    {
        if (!_light) _light = GetComponent<Light2D>();
        float _rise = Mathf.Clamp01(seconds / 0.08f);
        float _fade = Mathf.InverseLerp(Duration, 0.08f, seconds);
        _light.intensity = Peak * _rise * _fade * _fade;
    }

    // ...
}
~~~

The full component uses scaled game time in Update. A new trigger restarts the pulse. Disabling it clears the light. The shader reads the mask only where the renderer’s blend style requests that channel. Keep the ambient and local lights independent.

## Detailed explanation and steps

### Prepare the same scene

1. [Download the starter kit](https://qinbatista.github.io/qin-unity-skills/lighting/LanternLab.zip). Extract it outside your game. It contains source files and artwork to assemble in the Editor. Use a clean Unity 6000.7.0f1 URP 17.7 2D project with UI and Tilemap. Copy the `LanternLab` folder into Assets. If the game already owns Common Shader, bring in only Art and StormLight.cs. Preserve the existing shader, material and GUIDs. See [whole-game setup](https://github.com/qinbatista/qin-unity-skills/blob/master/unity-shader-skill/references/common-shader-2d.md).
2. In the pipeline used by the active quality level, choose Renderer 2D, Linear color, HDR on, MSAA off, light texture scale 1 and assigned Post Process Data. Set the gameplay camera to orthographic size 0.4705, position (0, 0, −2), 1672 × 941, HDR and post-processing on. Include the Volume layer. Keep a single global Volume, Neutral tonemapping and high quality Bloom at threshold 1.05, intensity 0.56, scatter 0.75.
3. Import TeaHouse.png and Courier.png as Single sprites with sRGB, center pivots and 1000 pixels per unit. Put the shop at the origin. Put the courier at (−0.284, −0.2095, 0) with uniform scale 285/1254 and sorting order 2. The replay adds a soft contact shadow at (567, 813), order 1. For any pixel (x, y) measured from the top left, world XY is ((x − 836) / 1000, (470.5 − y) / 1000). Scale offsets, radii and normal distances together if the game uses another PPU.
4. Keep the original map dimensions, use Clamp, Bilinear, NPOT None and uncompressed import for this reference. Use mipmaps for the reduced courier only. Use a separate **Qin/2D/Common Shader** material per sprite. Assign each SpriteRenderer its sprite and material. Enable **Receive 2D Lights**. In the material Inspector, each toggle reveals its own slot. Material assignments in code need `CommonShader2D.RefreshMaps(material)` after any map changes. Keep atlas UVs, padding and pivots aligned. Avoid tangent map rotation.
5. Keep the full lighting rig for **All**. Use the same camera framing for each pair. Open the thumbnail beside the title to inspect the map.

### Isolate one effect

- With **Full scene** On, use the Dusk preset with all five switches enabled. Vary only the selected point position, flash intensity or ground emission. This reference preset leaves any custom All settings intact.
- With **Full scene** Off, remove the painted RGB and contact shadow. Disable every global light, all five lamps, unrelated material channels, Bloom and camera post-processing. Keep the floating-point target. Use the same UVs, pivot and sprite coverage for the active effect. Light a neutral surface for Normal, use a black surface for Mask or HDR and hide the courier for the last two.
- Hold the position or intensity fixed while comparing views. Zero flash or zero emission produces a black frame in isolation. Use the slider to raise the intensity. Changing tabs keeps the Full scene switch. Reset restores the full scene and the default sample.

### Normal map and point light

- Build a height field from alpha times (0.25 + 0.75 × linear luminance). Use linear RGB weights 0.2126, 0.7152 and 0.0722. For each axis subtract the positive neighbor from the negative one. Weight the one-step difference by 2.4 and the three-step difference by 1.35. Use a one-pixel step on the shop and four on the downscaled fox. Normalize (dx, dy, 1), remap from −1…1 into 0…1 and store RGB. Check seams, flipped normals and the light direction on a known ridge.
- Import **Normal** as Normal map with Create from Grayscale off. Assign `_NormalMap`, enable `_UseNormalMap` and set Relief to 1.7 on the shop and 1.1 on the courier in both views. Use a neutral linear RGB of 60/255 for the isolated receivers. The native check also renders a flat control at the same position. With the switch on and slot empty the shader takes four one-texel height samples for a lighter-weight authoring workflow.
- Add a temporary Point Light 2D on Multiply with color (1, 0.64, 0.30), intensity 2.6, radius 0.492, Accurate normals and normal distance 0.144. Keep y = 621 and move x from 236 to 1436 in 150-pixel steps. If the grain stays flat, check the normal quality, normal distance and sorting layers. Disable this test light before the storm.

### Mask map and lightning

- In TeaHouseMask.png, paint the branching bolt and its soft falloff in green. Put the sky and wet stone response in blue. Store the maximum of those two weights in red for the complete scene. In the courier image, subtract the upper-left shifted alpha from coverage to isolate the exposed rim. Keep the moving character independent of the sky. The [painting code](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) contains the exact fork coordinates, falloff and height kernel.
- Import **Mask** as Default with sRGB off. Enable `_UseMaskMap` and assign `_MaskTex`. Use the Renderer 2D blend style **Additive with Mask**, red channel, slot 3 in this fixture. Verify the style in the receiving game. Add a dedicated Global Light 2D for that style only. Set its color to (0.48, 0.68, 1), intensity to zero and add StormLight. A scene needs only one global per layer and style.
- Trigger once. The light reaches 2.4 after 80 ms and decays quadratically to zero by 800 ms. The page samples 0, 0.15, 0.60, 1.35 and 2.40. For the isolated view, route only green to the red mask input and disable the global flash. Use a dedicated Point Light 2D at the origin with the same color, blend style and timing. Its inner radius of 2 and outer radius of 3 cover the frame uniformly. The complete scene reads red and restores the storm light and the courier rim. The native test separately checks that leaving the flash on without a mask exposes the entire layer. An enabled empty slot derives highlight and edge weights from the sprite. Supply the authored mask for the precise fork. A game with independent parallax or multiple strike positions should put the fork on its own moving layer.

### HDR emission and night glow

- For the separate glass reference, select the mint bell, attic panes, paper lantern and carried glass. In each selected region ramp the source green channel from 145 to 225 for mint and 112 to 205 for gold on an 8-bit scale. Multiply by coverage and tint linear RGB with (0.035, 0.92, 0.67) or (1, 0.39, 0.046). Leave wood, fur and ceramic black. [Glass](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderShowcase.cs) supplies the selection coordinates.
- Import **Emission** as Default with sRGB off. These PNGs hold linear weights from 0 to 1. Enable **HDR Emission** (`_UseHDR`), assign `_EmissionMap`, leave emission color white and set `_EmissionStrength` to 3.5 and 5 respectively. The shader produces values above 1 before tonemapping. With an empty slot the shader derives emission from bright base colors. Try a generated threshold of 0.52 and check the white muzzle.
- For the path, use **TeaHouseGround.png** in the shop’s emission slot in place of the glass map. The original stone art contains no turquoise paint. [GroundLight](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) selects dark joints and yellow-green moss under the path, restricts the result to six soft patches and varies the blue-to-mint tint with noise. Keep stone faces black in the map. An automatic bright-pixel threshold will miss these dark gaps.
- With the scene hidden, use black base RGB with the original coverage, white tint and white emission color. Disable light reception and assign the ground map only to the shop. Use strengths 0, 1.5, 3, 4.5 and 6. Confirm the lamp and unpainted stones stay black. Restore the painted sprites and the full rig for the other view.

### Combine all controls

Restore white tint and emission color, light reception, post-processing, normal strengths of 1.7 and 1.1, the courier’s glass at 5 and the ground map on the shop. Use the five [placed lamps](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/common-shader-2d#reproduce-the-lighting) on unmasked Multiply at 64.4% of the listed intensities. Use Accurate normals, 12% inner radius and falloff 0.58. Set the global light color to (0.28, 0.56, 1).

**Global light** selects Night (0.14) or Dusk (0.42). **Point light** adds the warm probe at (1010, 621) with intensity 2.6. **Normal map** toggles both surfaces. **Mask · Lightning** enables the masked peak at 80 ms or returns the storm to rest. **HDR · Ground** toggles the shop’s path at strength 6. **Bloom** switches Volume intensity between 0 and 0.75. Keep the five supporting lamps fixed. Reset restores Dusk with all five switches enabled.

The replay uses bits 32, 16, 8, 4, 2 and 1 in that order. Dusk with every switch enabled selects `all-63.jpg`. Turning off only ground emission selects `all-61.jpg`. The page loads one combination at a time.

### Verify the result

The [native replay](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/replay_common_shader.py) installs the template twice, migrates a sample, reopens the original scene, exports seven maps, imports the exact PNGs and renders 64 combinations and 19 matching pairs. Normal has nine positions. Mask and HDR each have five levels including zero. Read the camera before JPEG encoding. Repeat the checks on the receiving game’s renderer and devices.

| Test | Measurement on the reference camera |
| --- | --- |
| Normal | At x = 1136, the flat control and the mapped surface differed by 0.03347 mean absolute red over the 260 × 130 patch at (922, 601). Red at (674, 808) fell from 0.15808 to zero as the light moved from x = 686 to 1436. |
| Mask | In isolation blue at (476, 224) rose from zero to 2.375 and returned to zero. The shelf, valley and paving stayed black. The unmasked control lit the shelf. |
| HDR | Isolated green at (947, 846) rose from zero to 2.14063. The stone at (750, 825) and the courier lamp stayed black. |
| All | All 64 captures differed. Bloom increased the halo in all 32 pairs. At (278, 427) with the other effects on, green rose from 0.27295 to 0.29712. |
| Playback | A Play Mode trigger raised the storm intensity and restored zero on completion and on disable. |

A second blend style, accurate normals, full-resolution light buffers and high quality Bloom add GPU work. Measure the actual target before adopting these reference settings. The downloadable kit excludes the Editor test harness. The kit includes this guide. The browser displays saved frames and does no Unity rendering.
