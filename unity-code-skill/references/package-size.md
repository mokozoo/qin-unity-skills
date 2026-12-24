# Unity package size reference

Use this reference to answer how large an empty Unity player is, how much a package adds or which package to leave out (包体大小, 空包大小, 加一个包增加多少). Quote these numbers for a quick answer. Measure the receiving game before promising a saving.

Measured 2026-12-22 with Unity 6000.7.0f1 and URP 17.7.0. The 2D players use IL2CPP and High managed stripping. 1 MB is 1,000,000 bytes.

## Look up a package size

| Smallest 2D URP player | Size in MB |
| --- | ---: |
| iOS, unsigned IPA | 8.35 (22.76 installed) |
| Android, arm64 APK | 11.27 |
| Android, AAB | 11.33 |
| Android, Play download estimated by bundletool | 11.17 |
| WebGL, all files with Brotli | 3.48 |

This player draws a camera and one unlit sprite. It is a floor. A game adds its art, audio and the packages below. Rebuilding the same project changed the IPA by 0.01 MB and WebGL by less than 0.001 MB.

Estimates for planning, added up from the single-package results below and never built together, in MB:

| Player without game content | iOS | Android | WebGL |
| --- | ---: | ---: | ---: |
| Smallest, measured | 8.3 | 11.3 | 3.5 |
| With uGUI, Physics 2D, Tilemap, Animator, particles, audio, 2D lights, post-processing, Cinemachine and Shader Graph | about 12 | about 15 | about 5 |
| The same with Input System | about 17.5 | about 22 | about 8 |

## Size added by each package

Each row is one separate build of the smallest player with one minimal use of that package. Values are MB added on each platform. Rows are sorted by iOS size.

| Package | iOS | Android | WebGL |
| --- | ---: | ---: | ---: |
| `com.unity.netcode.gameobjects` 3.3.1 | 9.58 | 11.66 | 4.50 |
| `com.unity.purchasing` 5.6.2 | 8.77 | 11.00 | 3.68 |
| `com.unity.entities` 6.7.0 | 6.68 | 8.26 | 3.23 |
| `com.unity.localization` 2.0.0 | 5.41 | 6.69 | 2.11 |
| `com.unity.inputsystem` 6.7.0 | 5.31 | 6.62 | 2.67 |
| `com.unity.2d.animation` 17.0.4 | 5.24 | 6.46 | 2.61 |
| `com.unity.2d.aseprite` 7.0.2 | 5.18 | 6.39 | 2.62 |
| `com.unity.2d.psdimporter` 16.0.3 | 5.18 | 6.39 | 2.62 |
| `com.unity.2d.tilemap.extras` 10.0.2 | 5.17 | 6.39 | 2.65 |
| `com.unity.services.cloudsave` 3.4.2 | 4.82 | 5.94 | 1.83 |
| `com.unity.modules.uielements` (UI Toolkit) | 4.74 | 5.87 | 2.43 |
| `com.unity.services.authentication` 3.9.1 | 4.72 | 5.81 | 1.79 |
| `com.unity.remote-config` 4.3.1 | 4.71 | 5.80 | 1.80 |
| `com.unity.services.analytics` 6.3.0 | 4.68 | 5.76 | 1.78 |
| `com.unity.nuget.newtonsoft-json` 3.2.2 | 4.25 | 5.27 | 1.67 |
| `com.unity.visualscripting` 1.9.13 | 1.84 | 2.26 | 0.91 |
| `com.unity.ugui` 2.7.0 (uGUI with TextMeshPro) | 1.45 | 1.69 | 0.77 |
| `com.unity.modules.video` | 1.36 | 0.70 | 0.21 |
| `com.unity.addressables` 5.0.0 | 1.34 | 1.61 | 0.38 |
| `com.unity.timeline` 6.7.0 | 0.98 | 0.60 | 0.29 |
| `com.unity.modules.unitywebrequest` | 0.67 | 0.77 | 0.09 |
| `com.unity.ads` 4.22.0 | 0.63 | 0.82 | 0.32 |
| `com.unity.2d.spriteshape` 17.0.2 | 0.60 | 0.71 | 0.30 |
| `com.unity.modules.audio` | 0.58 | 0.12 | 0.10 |
| `com.unity.modules.particlesystem` | 0.49 | 0.62 | 0.15 |
| `com.unity.modules.spritemask` | 0.47 | 0.55 | 0.22 |
| `com.unity.2d.physics` 1.2.0 | 0.46 | 0.57 | 0.23 |
| `com.unity.modules.tilemap` | 0.45 | 0.53 | 0.22 |
| `com.unity.modules.physics2d` | 0.37 | 0.44 | 0.19 |
| `com.unity.modules.animation` (Animator) | 0.28 | 0.34 | 0.13 |
| `com.unity.visualeffectgraph` 17.7.0 | 0.23 | 0.27 | unsupported on WebGL 2 |
| URP post-processing (included with URP) | 0.11 | 0.11 | 0.08 |
| `com.unity.cinemachine` 6.7.0 | 0.11 | 0.14 | 0.06 |
| `com.unity.splines` 2.9.2 | 0.07 | 0.10 | 0.04 |
| `com.unity.2d.tooling` 5.0.2 | 0.05 | 0.06 | 0.04 |
| URP 2D lights (included with URP) | 0.01 | 0.01 | 0.01 |
| `com.unity.mobile.notifications` 2.5.0 | 0.01 | 0.04 | not built |
| Shader Graph (one unlit shader, included with URP) | 0.00 | 0.00 | 0.00 |
| `com.unity.burst` 2.0.0 (one job) | 0.00 | 0.00 | 0.00 |
| `com.unity.2d.sprite` 1.0.0 | 0.00 | 0.00 | 0.00 |
| URP Pixel Perfect Camera (included with URP) | 0.00 | 0.00 | 0.00 |

Rows overlap, so never add up packages from the same group. The first package brings most of the shared code:

- **UI Toolkit:** Input System, 2D Animation, the Aseprite and PSD importers, Tilemap Extras, Entities and Netcode include it.
- **Newtonsoft JSON:** Localization, Purchasing, Authentication, Analytics, Remote Config and Cloud Save include it.

## What makes the smallest player small

| Player, size in MB | iOS IPA | Android APK | WebGL |
| --- | ---: | ---: | ---: |
| Universal 3D template, Minimal stripping, splash logo | not built | not built | 10.16 |
| 2D renderer, one lit sprite, High stripping, size-optimized IL2CPP, no splash, post-processing, HDR or shadows | 9.19 | 13.86 | 3.75 |
| Smallest | 8.35 | 11.27 | 3.48 |

The smallest player keeps URP as the only package in the manifest. It removes the always-included shaders and the unused URP debug, deferred and mip shaders. Android uses OpenGL ES 3 only and the Activity entry without frame pacing. WebGL uses the Minimal template and WebAssembly 2023, which the browser must support.

Engine and game code take most of the compressed size: 7.08 MB of UnityFramework on iOS, 5.72 MB of libunity plus 3.94 MB of libil2cpp on Android and 2.55 MB of Wasm on WebGL.

Before copying these settings into a game:

- Restore Always Included Shaders in Graphics settings before adding uGUI.
- Add `com.unity.modules.androidjni` to the manifest for Localization on Android. Its Addressables build fails without it.
- Keep frame pacing in a real mobile game. Its removal only serves this floor.

## Limits of these numbers

- The two WebGL 2D players in the last table ran in a browser. The IPA is unsigned. No mobile player and no single-package build was run.
- Other Unity versions, render pipelines and stripping levels give different sizes. For 6.3 against 6.7 and Built-in against URP on WebGL, use the [WebGL floor replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/examples/webgl-floor/README.md).
- To reduce a real game, open Unity Performance from the [pack task menu](global-skill-routing.md#choose-by-task) and compare matched builds. The same menu opens Game Assets List, which lists what an existing package contains.
