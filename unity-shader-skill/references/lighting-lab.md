# 2D Lighting Lab

## Brief explanation

[Open the lab](https://qinbatista.github.io/qin-unity-skills/lighting/) and move one light across the tea shop. Turn off **Normal map** without moving the light. Then try **Mask** at peak intensity and **HDR** at full emission. The controls select real Unity camera frames. Playback steps through the captures, so the website requires no Unity installation. The flash plays once on request. Reduced motion selects static samples.

| Case | What you control | What to watch |
| --- | --- | --- |
| [Normal](https://qinbatista.github.io/qin-unity-skills/lighting/?case=normal) | Direction of light at the surface | The grain below the counter changes relief as the point moves. |
| [Mask](https://qinbatista.github.io/qin-unity-skills/lighting/?case=mask) | Where the storm light reaches | A blue fork illuminates the valley, paving and scarf edge. The shop keeps its warm light. |
| [HDR](https://qinbatista.github.io/qin-unity-skills/lighting/?case=hdr) | Which pixels emit and how strongly | Glass shines at night. Bloom spreads light beyond the silhouette. Pale fur stays reflective. |

Use this example for 2D world sprites. Each new game starts with Base Map only. Respect its scale, renderers and existing material controls. A lighting request includes ambient light, motivated local lights, HDR, Bloom and a final in-game comparison. Keep 3D and UI with their own pipelines.

### Use the Skill in Codex

1. Open the [lab](https://qinbatista.github.io/qin-unity-skills/lighting/), choose Normal, Mask or HDR, then match the selector to your installation. Use **Install** if needed. Choose [Local Skill](https://github.com/qinbatista/qin-unity-skills#grouped-installation) for `$unity-shader-skill` or [Codex plugin](https://github.com/qinbatista/qin-unity-skills#native-plugin) for `$qin-unity-skills:unity-shader-skill`.
2. Click **Copy prompt**. Open the receiving Unity project in Codex, paste the prompt, name the scene or sprites if needed, and send. The prompt requests the selected effect. Add any exact slider values you want to keep.
3. Check the same camera before and after. Look for changing relief, a dark interior during the flash or a halo limited to the lamps.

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
5. Use one Global Light 2D on unmasked Multiply with color (0.28, 0.56, 1) and intensity 0.42. Include both sprites’ sorting layers. For Normal and Mask use the five [placed lamps](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/common-shader-2d#reproduce-the-lighting) at 28% of the listed intensity on unmasked Multiply. Their colors are amber (1, 0.46, 0.14), mint (0.11, 0.97, 0.83) for the bell and (1, 0.61, 0.24) for the counter. Use Accurate normals, 12% inner radius and falloff 0.58. Parent the carried light to its owner. Keep the emission maps at full strength for these two comparisons.

### Normal map and point light

- Build a height field from alpha times (0.25 + 0.75 × linear luminance). Use linear RGB weights 0.2126, 0.7152 and 0.0722. For each axis subtract the positive neighbor from the negative one. Weight the one-step difference by 2.4 and the three-step difference by 1.35. Use a one-pixel step on the shop and four on the downscaled fox. Normalize (dx, dy, 1), remap from −1…1 into 0…1 and store RGB. Check seams, flipped normals and the light direction on a known ridge.
- Import **Normal** as Normal map with Create from Grayscale off. Assign `_NormalMap`, enable `_UseNormalMap` and set Relief to 1.7 on the shop and 1.1 on the courier. Toggle it off for the flat control. With the switch on and slot empty the shader takes four one-texel height samples for a lighter-weight authoring workflow.
- Add a temporary Point Light 2D on Multiply with color (1, 0.64, 0.30), intensity 4.1, radius 0.492, Accurate normals and normal distance 0.144. Keep y = 621 and move x from 236 to 1436 in 150-pixel steps. If the grain stays flat, check the normal quality, normal distance and sorting layers. Disable this test light before the storm.

### Mask map and lightning

- Paint an aligned grayscale image with a white branching path, a soft falloff around it, dimmer wet stones and black interior. In the courier image, subtract the upper-left shifted alpha from coverage to isolate the exposed rim. Keep the moving character independent of the sky. The [painting code](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) contains the exact fork coordinates, falloff and height kernel.
- Import **Mask** as Default with sRGB off. Enable `_UseMaskMap` and assign `_MaskTex`. Use the Renderer 2D blend style **Additive with Mask**, red channel, slot 3 in this fixture. Verify the style in the receiving game. Add a dedicated Global Light 2D for that style only. Set its color to (0.48, 0.68, 1), intensity to zero and add StormLight. A scene needs only one global per layer and style.
- Trigger once. The light reaches 2.4 after 80 ms and decays quadratically to zero by 800 ms. The page samples 0, 0.15, 0.60, 1.35 and 2.40. Turning the mask off passes white and exposes the entire layer. An enabled empty slot derives highlight and edge weights from the sprite. Supply the authored mask for the precise fork. A game with independent parallax or multiple strike positions should put the fork on its own moving layer.

### HDR emission and night glow

- Select the mint bell, attic panes, paper lantern and carried glass. In each selected region ramp the source green channel from 145 to 225 for mint and 112 to 205 for gold on an 8-bit scale. Multiply by coverage and tint linear RGB with (0.035, 0.92, 0.67) or (1, 0.39, 0.046). Leave wood, fur and ceramic black. [Glass](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/Editor/CommonShaderShowcase.cs) supplies the selection coordinates.
- Import **Emission** as Default with sRGB off. These PNGs hold linear weights from 0 to 1. Enable **HDR Emission** (`_UseHDR`), assign `_EmissionMap`, leave emission color white and set `_EmissionStrength` to 3.5 and 5 respectively. The shader produces values above 1 before tonemapping. With an empty slot the shader derives emission from bright base colors. Try a generated threshold of 0.52 and check the white muzzle.
- For this isolation view, disable the storm and all points and set ambient intensity to 0.24. Step emission from off through 25%, 50%, 75% and 100%. Switch Bloom between 0 and 0.56 with exposure fixed. Check the mint bell’s edge. For the complete evening scene, restore the point lights, ambient and normal settings. Keep ordinary lights on a separate style from the storm.

### Verify the result

The [native replay](https://github.com/qinbatista/qin-unity-skills/blob/master/.agents/skills/testing-skill/tests/replay_common_shader.py) installs the template twice, migrates a sample, reopens the original scene, exports six maps, imports the exact PNGs and renders every comparison. The controls share identical off frames at zero. Read the camera before JPEG encoding. Repeat the checks on the receiving game’s renderer and devices.

| Test | Measurement on the reference camera |
| --- | --- |
| Normal | At x = 1136, mean absolute red change over the 260 × 130 patch starting at (922, 601) was 0.027. Red at (674, 808) went from 0.575 to 0.294 as the probe moved from x = 686 to 1436. |
| Mask | At (476, 224), blue rose from 0.130 to 0.917 then recovered. At (1030, 570) the masked shelf stayed at 0.105. Unmasked it reached 0.956. |
| HDR | Before tonemapping, lamp red at (664, 694) rose from 0.065 to 4.984 while muzzle red at (573, 625) stayed at 0.062. After tonemapping, Bloom raised green at (278, 427) from 0.013 to 0.067. |
| Playback | A Play Mode trigger raised the storm intensity and restored zero on completion and on disable. |

A second blend style, accurate normals, full-resolution light buffers and high quality Bloom add GPU work. Measure the actual target before adopting these reference settings. The downloadable kit excludes the Editor test harness. The live page replays the saved frames and links back to these checks.
