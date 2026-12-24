# Unity Animation

[Verify the model converter and Editor importer](../../../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies) before changing clips or bindings.

For frame animation optimization, keep the timing, event and rig contracts here. [Unity Procedural Art](unity-procedural-art.md) owns the choice of VFX Graph, shader math, Blender key views or retained artwork.

For a walk, run, speed change or jitter report, start with [ground travel and step cadence](../../../unity-animation-skill/references/reference-motion-review.md#ground-travel-and-step-cadence). It owns the full-speed and half-speed comparison, support-relative footprints and whole-body jitter check in the saved gameplay entry.

To test the rule itself, use the [virtual character fixture](../../../examples/charge-pulse/README.md#virtual-character-animation-tests) for full and half speed, changing support, planted turns, a physics wall, root motion, toe roll and known defects. For Animator blends, the saved [gesture controller test](../../../examples/charge-pulse/Assets/Editor/Tests/AnimationCases.cs) evaluates the bound hand at intermediate weights with the base and override controllers.

[Unity Animation](../../../unity-animation-skill/SKILL.md) routes [playback and Animator](../../../unity-animation-skill/references/playback-and-animator.md) for one property writer and real action handoffs, [motion curves](../../../unity-animation-skill/references/motion-curves.md) for nonlinear channels, and [reference motion review](../../../unity-animation-skill/references/reference-motion-review.md) for timed comparison. Use the [foot contact and stride checks](../../../unity-animation-skill/references/reference-motion-review.md#foot-contact-and-stride-alignment) for support-relative phase, signed knee bends, and fixed-camera head, hip and shoe continuity at facing changes. [Rig transfer](../../../unity-animation-skill/references/rig-transfer.md) and [Spine migration](../../../unity-animation-skill/references/spine-to-unity-contract.md) own portable mapping and parity. YoFaAssets owns linked generation and delivery.
