# Many objects and physics

[Choose the object model](#choose-the-object-model) first. Apply [Jobs and Burst](#jobs-and-burst) with either model.

## Choose the object model

If the user named a model or the project has an established model for these objects, use it without asking. For a few objects such as five crates, default to GameObjects without asking.

“Many” means the user says so (many, a crowd, a swarm, 很多, 大量, 一堆) or a few hundred or more similar objects are expected at once. For many objects with an open choice, **ask once before writing code** and wait for the answer. Use the expected simultaneous count, a recommendation and [measured costs](#measured-costs) for that count and workload. When an exact result is missing, say “not measured” and label any nearest comparison with its real count, platform and build. When N is unknown, state the assumed scale in that one question. Never estimate phone results.

> About 5,000 moving rocks at once. GameObject or ECS? I recommend ECS for this 3D pile. On an M4 in the Mac Editor, Rigidbody took 4.7 ms per step and Unity Physics took 2.3 ms.

> 同屏大约 1,000 块石头。用 GameObject（好编辑、好调试）还是 ECS（适合大批量处理）？我建议 GameObject，M4 上的 Mac 编辑器实测每步分别为 0.7 和 0.8 毫秒，ECS 在这个数量下没有提速。

- **[3D](#3d-unity-physics)** uses Rigidbody for GameObjects and Unity Physics for ECS. The whole world can live in ECS. Near 1,000, the Mac 3D test showed no speed gain. Say so when advising at that scale. Keep every pair that must collide in one simulation.
- **[2D](#2d-physicscore2d)** uses PhysicsCore2D for new work with either owner. Only ownership and drawing change. Prefer GameObjects for editable views and ECS for large batches of similar data. The Rigidbody2D comparison measures solvers, so cite job costs separately when advising on ownership. Keep existing interactions together.
- **Without physics**, follow [creation and baking](entity-creation.md#choose-how-to-create-objects). Compare the two job columns before recommending a migration.

## Jobs and Burst

Use Jobs with Burst by default for repeated work across many GameObjects or ECS entities. Use `IJobParallelForTransform` for transform-driven roots and `IJobEntity` for ECS data. Let the solver own simulated poses. Keep only incompatible operations on the main thread and explain why in one line, for example “The job computes impulses. Rigidbody calls require the main thread.” Other examples include managed objects, Rigidbody2D calls, Animator, UI and GameObject creation.

Complete the job before reading, resizing or disposing its buffers. Follow [completed batches](unity-game-code-structure-design.md#completed-job-batches). Transform writes under one root share a worker. **Measured** on the Mac Player, one parent versus separate roots cost 0.55 vs 0.21 ms for 10,000 nearest-target searches, but 0.66 vs 2.52 ms for movement alone at 100,000. Measure before changing the hierarchy. Measure in a release Player with Burst. Safety checks and Editor overhead can distort timing.

## 3D Unity Physics

1. Add `com.unity.physics`. For supported meshes add `com.unity.entities.graphics` ([URP requires Forward+](https://docs.unity3d.com/Packages/com.unity.entities.graphics@6.7/manual/requirements-and-compatibility.html)). Otherwise batch matrices with `Graphics.RenderMeshInstanced`.
2. In a SubScene give ground and walls a Collider alone. Save a rock with a Collider and Rigidbody as a prefab. Add one **Physics Step** for gravity, solver iterations and broadphase. [Bake the prefab reference and spawn waves](entity-creation.md#choose-how-to-create-objects) with one `Instantiate(prefab, count)`.
3. Queue frame input for one fixed step. Instantiate the shot. Read the cloned `LocalTransform` and change only position to preserve scale and rotation. Set `PhysicsVelocity.Linear`. Contacts push other rocks automatically. To push an existing body call `velocity.ApplyLinearImpulse(mass, impulse)` from `Unity.Physics.Extensions` and write back the velocity. Cast rays through `PhysicsWorldSingleton`.
4. **Source** — For hits enable **Provides Contacts** and schedule `ICollisionEventsJob`. For zones enable **Is Trigger** and use `ITriggerEventsJob`. Schedule each with `SimulationSingleton` and chain its handle into `state.Dependency` in `FixedStepSimulationSystemGroup` after `PhysicsSystemGroup`. [Read events](https://docs.unity3d.com/Packages/com.unity.physics@6.7/manual/simulation-results.html) before the next simulation starts.

### Throw one rock

**Player tested** — Save as `RockThrow.cs`. Assign a unit-diameter sphere prefab with uniform scale 0.8 to one RockThrow in the SubScene. Place another instance at (0, 0.5, 0) above a floor with top at y = 0. The target moves right. Inspect `LocalTransform` without a renderer. The system consumes the request once. Retire the spawned rock with the level.

~~~csharp
using Unity.Entities;
using Unity.Mathematics;
using Unity.Physics;
using Unity.Physics.Systems;
using Unity.Transforms;
using UnityEngine;

public sealed class RockThrow : MonoBehaviour
{
    public GameObject Rock;

    public sealed class BakeThrow : Baker<RockThrow>
    {
        public override void Bake(RockThrow source)
        {
            Entity prefab = GetEntity(source.Rock, TransformUsageFlags.Dynamic);
            AddComponent(GetEntity(TransformUsageFlags.None), new ThrowOnce { Prefab = prefab });
        }
    }
}

public struct ThrowOnce : IComponentData
{
    public Entity Prefab;
}

[UpdateInGroup(typeof(FixedStepSimulationSystemGroup))]
[UpdateBefore(typeof(PhysicsSystemGroup))]
public partial struct ThrowSystem : ISystem
{
    public void OnCreate(ref SystemState state) => state.RequireForUpdate<ThrowOnce>();

    public void OnUpdate(ref SystemState state)
    {
        EntityManager manager = state.EntityManager;
        Entity request = SystemAPI.GetSingletonEntity<ThrowOnce>();
        Entity rock = manager.Instantiate(manager.GetComponentData<ThrowOnce>(request).Prefab);
        LocalTransform pose = manager.GetComponentData<LocalTransform>(rock);
        pose.Position = new float3(-3, 0.5f, 0);
        manager.SetComponentData(rock, pose);
        manager.SetComponentData(rock, new PhysicsVelocity { Linear = new float3(8, 0, 0) });
        manager.DestroyEntity(request);
    }
}
~~~

### 3D pitfalls

- **Source** — Each [fixed step](https://docs.unity3d.com/Packages/com.unity.physics@6.7/manual/concepts-simulation.html) builds from entity state, runs broadphase, narrowphase, solving and integration, then exports `LocalTransform` and `PhysicsVelocity`. No solver state carries over. Incremental broadphase can reuse tree data. A frame can have zero or multiple steps. Enable Rigidbody interpolation for visible stutter.
- **Measured** — Unity Physics has no sleeping. Even 2,000 settled balls cost 4.4 ms per step on single-threaded WebGL. Omit Rigidbody on permanent scenery. Measure Incremental Dynamic Broadphase. To freeze distant rocks, remove `PhysicsVelocity` and restore it before contact. Both switches are structural changes. See [the comparison](#mac-player-checks).
- **Player tested** — The ECS shot crossed a wall that stopped a Rigidbody. Keep interacting bodies in one world. Synchronize exceptions explicitly. Runtime bodies need `PhysicsCollider`, `PhysicsWorldIndex`, `LocalTransform` and `LocalToWorld`. Add `PhysicsVelocity` and `PhysicsMass` for dynamics. Share runtime collider blobs per shape and dispose them after their jobs and bodies retire. Leave baked blobs to their owner.
- **Measured** — Share a few sphere or convex shapes across many looks. The detailed mesh cost more in the [Player test](#mac-player-checks). **Source** — For unstable piles try Contact Solver Stabilization Heuristic, then more substeps or iterations. The Direct Solver favors accuracy at higher cost. Reserve it for small groups.
- **Source** — [Built-in collider bakers](https://docs.unity3d.com/Packages/com.unity.physics@6.7/manual/built-in-components.html) cover box, sphere, capsule and mesh. The 6.7 baker inventory has no WheelCollider, TerrainCollider, Cloth or CharacterController converter. A runtime terrain shape is a separate option. Use the ECS Character Controller package for characters. Handle the rest separately.
- **Measured** — At 10,000 entities, creating empty entities and adding three components took about 9× the [archetype batch](entity-creation.md#measured-results). **Working examples** — Animator needs a GameObject. Use baked bone textures or a Burst pose job for blends on pure entities.

## 2D PhysicsCore2D

1. Check the receiver version first. **Source** — Built-in `com.unity.modules.physicscore2d` uses Box2D 3 independently of ECS. Unity Physics is 3D only. Use `Unity.U2D.Physics` in 6000.7. Check [6000.3 names](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/LowLevelPhysics2D.PhysicsWorld.html) under `UnityEngine.LowLevelPhysics2D`, including changed members.
2. Start each definition at `defaultDefinition`. Use `PhysicsWorld.Create(definition)` or borrow `PhysicsWorld.defaultWorld`. Normally set `simulationType` to `FixedUpdate`. Only call `Simulate(deltaTime)` in `Script` mode.
3. Build static ground first. Create moving bodies with one `PhysicsBody.CreateBatch`. Use `CreateShape` per body or `CreateShapeBatch` for multiple shapes on one body. Throw via `linearVelocity` or `ApplyLinearImpulseToCenter`. Batch throws with `SetBatchVelocity` or `SetBatchImpulse`.
4. With GameObjects bind each body's `transformObject` and enable writes on both body and world. With ECS store the `PhysicsBody` handle in a component. Without GameObjects, call `GetBatchTransform` once per frame, build matrices in a Burst job and draw with `Graphics.RenderMeshInstanced`.
5. Enable `contactEvents` or `hitEvents` on the shape definition. Read `contactBeginEvents` or `contactHitEvents` after the step. For zones enable `isTrigger` and `triggerEvents`, then read `triggerBeginEvents`. Check each shape's `isValid` before use.

### Throw a circle

**Player tested** — Save as `RockPair.cs`. Attach to an empty object with two unit circle children, target first and shot second, without Rigidbody2D. The shot rolls right and moves the target. Destroy the host to release the pair and its private world.

~~~csharp
using Unity.Collections;
using Unity.U2D.Physics;
using UnityEngine;

public sealed class RockPair : MonoBehaviour
{
    private PhysicsWorld _world;
    private NativeArray<PhysicsBody> _rocks;

    private void Start()
    {
        PhysicsWorldDefinition settings = PhysicsWorldDefinition.defaultDefinition;
        settings.simulationType = PhysicsWorld.SimulationType.FixedUpdate;
        settings.transformWriteMode = PhysicsWorld.TransformWriteMode.Fast2D;
        settings.gravity = new Vector2(0, -9.81f);
        _world = PhysicsWorld.Create(settings);

        PhysicsShapeDefinition shape = PhysicsShapeDefinition.defaultDefinition;
        PhysicsBodyDefinition body = PhysicsBodyDefinition.defaultDefinition;
        body.type = PhysicsBody.BodyType.Static;
        body.position = new Vector2(0, -0.5f);
        _world.CreateBody(body).CreateShape(PolygonGeometry.CreateBox(new Vector2(40, 1)), shape);

        body.type = PhysicsBody.BodyType.Dynamic;
        body.transformWriteMode = PhysicsBody.TransformWriteMode.Current;
        body.position = new Vector2(0, 0.5f);
        PhysicsBodyDefinition shot = body;
        shot.position = new Vector2(-3, 0.5f);
        _rocks = PhysicsBody.CreateBatch(_world, new[] { body, shot }, Allocator.Persistent);
        for (int i = 0; i < _rocks.Length; i++)
        {
            PhysicsBody rock = _rocks[i];
            rock.transformObject = transform.GetChild(i);
            rock.CreateShape(CircleGeometry.Create(0.5f), shape);
        }
        PhysicsBody projectile = _rocks[1];
        projectile.linearVelocity = new Vector2(8, 0);
    }

    private void OnDestroy()
    {
        if (_world.isValid) _world.Destroy();
        if (_rocks.IsCreated) _rocks.Dispose();
    }
}
~~~

### 2D pitfalls

- **Player tested** — A Rigidbody2D wall stopped a Rigidbody2D but let the PhysicsCore2D shot pass. Keep interacting bodies together. A manual step in a `FixedUpdate` world advanced the body again. One clock must own stepping. Destroy only owned bodies in a borrowed world. Dispose every owned native array.
- **Source** — If views freeze, check both write modes. `Fast2D` replaces out-of-plane rotation. Use `Slow3D` when that rotation matters. Copy `surfaceMaterial` out, edit and assign the struct back. Reserve `fastCollisionsAllowed` for bullets. Two such bodies do not get continuous checks against one another.
- **Measured** — Keep sleeping enabled. On WebGL, 2,000 settled bodies then cost about 0 ms per step.

## Measured costs

Unity 6000.7.0f1, Entities and Unity Physics 6.7.0, Burst 2.0.0, Apple M4, nine workers. **Measured** denotes a timed workload, **Player tested** a working example or check, **Source** the pinned package or engine API. Phone results are separate.

Mac **Editor**, moving balls in a box, no drawing, ms per 1/60 s step after 60 warm-up steps. Compare within each dimension.

| Bodies | Rigidbody | Unity Physics | Rigidbody2D | PhysicsCore2D |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 0.7 | 0.8 | 1.0 | 0.3 |
| 5,000 | 4.7 | 2.3 | 6.6 | 0.75 |
| 10,000 | 11.8 | 4.4 | 17.2 | 1.4 |
| 20,000 | 26.9 | 9.0 | 41.0 | 3.7 |

Single-threaded WebGL showed no 3D gain through 10,000 (1.1 vs 2.0 ms at 1,000). PhysicsCore2D was about 7× faster than Rigidbody2D at 10,000.

Mac **Player**, movement alone, ms per Update including job completion, mean of two opposite-order runs.

| Objects | MonoBehaviour.Update (Mono) | GameObjects + IJobParallelForTransform | ECS + IJobEntity |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.25 | 0.02 | 0.01 |
| 5,000 | 1.26 | 0.04 | 0.02 |
| 10,000 | 2.47 | 0.08 | 0.03 |
| 100,000 | 25.9 | 2.52 | 0.14 |

Most of the movement gain came from Jobs and Burst. At 10,000 moving objects with drawing (960 × 600), the Transform job plus SpriteRenderer took 7.0 ms/frame, ECS plus instancing 1.7 and plain arrays plus a job and the same instancing 1.9. Match drawing before crediting ECS.

### Mac Player checks

**Measured** in two Mac release Player runs with Metal, Mono and Burst. Both examples moved their targets. In separate closed boxes with 500 stationary rocks and one scripted shot, the near rock moved, the far rock stayed, no body escaped and test counts returned to zero.

- **Resting bodies** — For 1,000 stationary spheres without gravity we ran 60 warm-up and 90 timed steps per case, then reversed order. Median step ranges in ms were 0.18–0.28 by default, 0.19–0.20 with incremental broadphase and 0.13–0.15 with 900 bodies made static. All 1,000 became dynamic again. Switching by distance during impact remains untested. Switching cost 0.16–0.41 ms out and 0.21–0.78 ms back. Incremental had no consistent win. Create bodies before the fixed group to avoid late temporal coherence injection.
- **Shape** — In the same timing protocol with 128 falling rocks, a shared sphere cost 0.27–0.45 ms per step and a shared moving mesh (288 input triangles) cost 11.1–14.3. Test convex shapes separately.
- **Textures** — In one 1,000-entity archetype, a per-entity index used 8 chunks. With 8 `ISharedComponentData` keys it used 15 chunks and with 1,000 keys it used 1,000 chunks. Use an atlas or a `Texture2DArray` with matching slice dimensions, format and mip count. A separate 960 × 600 instanced test read back all 1,000 centers correctly across 8 slices. Two draws, 60 FPS cap, median frame 16.69 ms and p95 16.97–17.07 ms. This includes the cap.

### Physical phones

**Incomplete.** Use release IL2CPP ARM64 with Burst on. Record model, OS, graphics API, workers, display Hz, Unity version and build digest with each run. Report median and p95 for both step and frame in ms, twice in opposite order. Decide by step time under a display cap. Stop a method above 50 ms per step.

| Workload | Physical iPhone | Physical Android |
| --- | --- | --- |
| Rigidbody and Unity Physics, 500 / 1,000 / 2,000 / 5,000 / 10,000 | not measured | not measured |
| Rigidbody2D and PhysicsCore2D, same counts | not measured | not measured |
| Update, Transform job and IJobEntity, 1,000 / 5,000 / 10,000 | not measured | not measured |
| Largest count holding 60 FPS for 5 min, first vs last 30 s | not measured | not measured |
| Touch throw into 500 resting rocks in each dimension, record on device | not measured | not measured |
| 1,000 rocks, 8 indexed textures, visible slices, draw calls and frame time | not measured | not measured |
| Background for 10 s and resume without jumps | not measured | not measured |

For each closed box check displacement on impact, distant rocks at rest, no escapes and zero remaining test bodies and entities after teardown. Keep device captures and raw timings with the test owner.
