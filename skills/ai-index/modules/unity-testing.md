# Unity Testing

For the [private asset library](game-assets-list.md#private-game-inventory), run [test_topic_routing](../../../.agents/skills/testing-skill/tests/test_topic_routing.py) against both Skill names. Both tabs must use the final package without an inventory selector. Verify that loose files stay in the separate project audit.

[Packaging](../../../unity-testing-skill/SKILL.md#test-packaging) includes unchanged images. Check [implicit requests](../../../.agents/skills/testing-skill/tests/test_topic_routing.py) as well as code-only controls.

For a thrown rock, use the [routing cases](../../../.agents/skills/testing-skill/references/test-cases.md#catalog-and-routing). Require a moving classic control that stops at its own wall, the other solver’s displaced target, retained 3D scale and zero test bodies after teardown.

For Draw Call comparisons verify the [installed topic](../../../.agents/skills/testing-skill/tests/test_topic_routing.py) and [managed reader fallback](../../../.agents/skills/testing-skill/tests/test_optimization_link.py). The [native grid](https://github.com/qinbatista/qin-optimization-skill/tree/main/examples/draw-calls) verifies actual rendering. Keep private scene captures out of both repositories.

[Receiver lighting](../../../unity-effects-skill/references/lighting-acceptance.md#check-each-receiver-in-the-player) covers pipeline selection, matched frames and [negative cases](../../../.agents/skills/testing-skill/tests/test_lighting_acceptance.py).

For a lit 2D world, [LightTheTeaHouse](../../../.agents/skills/testing-skill/tests/Editor/CommonShaderShowcase.cs) uses [two sprites](../../../examples/common-shader-2d/README.md) and the packaged Common Shader. Check the reopened camera, emitted and reflected light and Bloom response with the [native replay](../../../.agents/skills/testing-skill/tests/replay_common_shader.py).

[2D Lighting Lab](../../../.agents/skills/testing-skill/tests/Editor/CommonShaderLab.cs) covers 27 material states, 64 lighting states, 32 Bloom pairs and 19 isolated/full pairs. Check positive normal Y, masked spill and HDR. [StormLight](../../../unity-shader-skill/assets/CommonShader/StormLight.cs) peaks immediately and clears after 1.2 seconds. Regenerate WebP and CommonShader.zip with `--encode-preview`. [Check controls, kit and sources](../../../.agents/skills/testing-skill/tests/test_common_shader_local.py).

[Exercise every case](../../../.agents/skills/testing-skill/tests/test_optimization_link.py) from the extracted pack without companion setup. Check one link per cover, all method tabs, the numbered picker, resume and grouped references. Test the cache example after installer exclusions. Check that the 1029 × 954 side panel shows the last row and the 320 px method tabs wrap.

[Platform acceptance](../../../unity-testing-skill/SKILL.md#test-packaging) uses the [shared WebGL profiles](../../../unity-performance-skill/SKILL.md#select-a-platform) and verifies the receiver’s artifact, browser results and actions.

[Unity Testing](../../../unity-testing-skill/SKILL.md) chooses the smallest claim-bound case and cleans consumed task output. [Runtime and artifact evidence](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md) owns package readback, native replay, [runtime manager fixtures](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#verify-a-runtime-manager), [playable scene review](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#playable-scene-review), performance and [macOS batch recovery](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#macos-batch-startup). Verify this package through the [repository test map](../../../.agents/skills/testing-skill/SKILL.md).

[Isolated test packaging](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#isolated-test-packaging) freezes the current saved game inputs in a fresh Workflow run, builds from the copy and releases it after verification. Select the canonical YoFaPublisher workflow before staging whenever that route owns the package.

The [Charge Pulse macOS package smoke](../../../examples/charge-pulse/README.md#run-a-macos-package-smoke-test) checks the bundle, headless startup, native preference isolation and registered run cleanup.

For test-only imports use the [tagged workspace](../../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations). [Asset replacement](../../../unity-assets-skill/SKILL.md#replace-an-asset-and-delete-the-old-version) owns deletion of user-confirmed fixture and game assets. [Immediate cleanup and task-start review](../../../unity-code-skill/references/unity-cli.md#close-a-unity-task-and-recover-interrupted-runs) cover temporary files and folder metadata while preserving accepted game changes.

The [SO device probe](../../../.agents/skills/testing-skill/SKILL.md#run-the-so-device-probe) prepares an external iOS receiver from the installed template. Its [preparer](../../../.agents/skills/testing-skill/tests/prepare_so_device_probe.py), [Editor builder](../../../.agents/skills/testing-skill/tests/Editor/SODeviceProbeBuilder.cs) and [Player observer](../../../.agents/skills/testing-skill/tests/fixtures/scriptableobjects/SODeviceProbe.cs) own six-mode assignment, duplicate suppression, real provider readback, cold reopening and cleanup. Keep this automated probe out of game runtime assemblies and published Skill payloads.

The [physical Duo sequence](../../../unity-iphone-duo-skill/SKILL.md#run-the-device-sequence) groups all inner cases before a single live fold and the outer cases. Inverse and repeated transfers belong to local replay. The [native runtime guide](../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#observe-the-native-runtime) follows per-platform target selection and verifies disposal of a task-owned Android guest.
