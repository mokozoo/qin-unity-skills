# Create many objects with GameObjects or ECS

Use this reference when a game spawns bullets, enemies, units or pickups in volume, moves a slow spawner to Entities, or decides whether baking is needed.

## Choose how to create objects

First [choose the object model](many-object-physics.md#choose-the-object-model). For many similar objects with an open choice, ask “GameObject or ECS?” once before coding. Use [matched measurements](many-object-physics.md#measured-costs) to recommend one. Colliders alone do not decide. Follow [Jobs and Burst](many-object-physics.md#jobs-and-burst) with either owner.

With GameObjects, reuse frequent spawns through a [bounded pool](runtime-resources-and-gc.md#schedule-data-and-bound-reuse). With ECS, select the creation path below.

| Situation | Use |
| --- | --- |
| Entities created at runtime from a few components | [`CreateEntity(archetype, count)`](#create-a-batch-in-code). It needs no baking or subscene. This is the default. |
| Entities with many components, or values tuned in the Inspector | Bake one prefab, then call `Instantiate(prefab, count)` once per wave. |
| A large fixed level placed by hand | Bake a subscene and load it with `SceneSystem.LoadSceneAsync`. Its entities add to the download. |
| Spawning inside a system while it iterates entities | Record the batch in an [`EntityCommandBuffer`](#spawn-from-a-system). |
| One or a few entities per event | `CreateEntity(archetype)` or `Instantiate(prefab)`. Batching a handful has no visible benefit. |

Batch size matters more than baking. Baking only prepares data before the build. After creation, baked and code-created entities ran at the same speed within measurement noise.

## Create a batch in code

Create the archetype once and reuse it. Request every entity in one call, then set values. Setting a value keeps the entity in place.

~~~csharp
public struct Velocity : IComponentData
{
    public float2 Value;
}

public static class BulletSpawner
{
    public static EntityArchetype CreateArchetype(EntityManager manager) =>
        manager.CreateArchetype(typeof(LocalTransform), typeof(LocalToWorld), typeof(Velocity));

    public static void Spawn(EntityManager manager, EntityArchetype archetype, int count, float2 origin, float speed)
    {
        using NativeArray<Entity> bullets = manager.CreateEntity(archetype, count, Allocator.Temp);
        for (int i = 0; i < bullets.Length; i++)
        {
            math.sincos(math.PI2 * i / count, out float sin, out float cos);
            manager.SetComponentData(bullets[i], LocalTransform.FromPosition(new float3(origin, 0)));
            manager.SetComponentData(bullets[i], new Velocity { Value = new float2(cos, sin) * speed });
        }
    }
}
~~~

A MonoBehaviour can call this with `World.DefaultGameObjectInjectionWorld.EntityManager` and its own serialized fields. For a baked prefab replace the creation line with `manager.Instantiate(prefab, count, Allocator.Temp)`.

Retire a finished group with `manager.DestroyEntity(query)` instead of one call per entity.

Avoid `CreateEntity()` followed by several `AddComponentData` calls. Each added component changes the archetype and moves the entity to another chunk.

## Spawn from a system

Creating entities is a structural change, which is not allowed while iterating a query. Record the whole wave and play it back after the loop.

~~~csharp
public struct WaveRequest : IComponentData
{
    public Entity Prefab;
    public int Count;
}

[BurstCompile]
public partial struct WaveSpawn : ISystem
{
    [BurstCompile]
    public void OnCreate(ref SystemState state) => state.RequireForUpdate<WaveRequest>();

    [BurstCompile]
    public void OnUpdate(ref SystemState state)
    {
        var commands = new EntityCommandBuffer(Allocator.Temp);
        foreach (var (wave, request) in SystemAPI.Query<RefRO<WaveRequest>>().WithEntityAccess())
        {
            var enemies = new NativeArray<Entity>(wave.ValueRO.Count, Allocator.Temp);
            commands.Instantiate(wave.ValueRO.Prefab, enemies);
            for (int i = 0; i < enemies.Length; i++)
                commands.SetComponent(enemies[i], LocalTransform.FromPosition(i, 0, 0));
            commands.DestroyEntity(request);
        }
        commands.Playback(state.EntityManager);
    }
}
~~~

Collect requests from the same frame into one wave per prefab. Different prefabs need separate calls.

## Draw the entities

An entity has no `SpriteRenderer`. Plan drawing with the object model. [Separate drawing from movement](many-object-physics.md#measured-costs) when comparing methods.

- **Web and 2D sprites:** copy `LocalToWorld` from a query and draw with `Graphics.RenderMeshInstanced`, up to 1,023 instances per call. Entities Graphics does not support Web.
- **Meshes on supported platforms:** use Entities Graphics. Check its requirements page for the exact version and graphics API.

## Measured results

Unity 6000.7.0f1, Entities 6.7.0, a single-threaded WebGL Player at 960 × 600 in Chromium 156 on an Apple M4. Each entity has a transform and a velocity. Phones need their own measurement.

Creation time in milliseconds, median of 10 runs on the main thread without Burst:

| Method | 10,000 | 50,000 | 100,000 |
| --- | ---: | ---: | ---: |
| `CreateEntity()` and three `AddComponentData` calls each | 6.4 | 31.9 | 64.1 |
| `Instantiate(prefab)` one at a time | 2.7 | 11.7 | 23.1 |
| `CreateEntity(archetype)` one at a time | 1.2 | 6.1 | 12.2 |
| `Instantiate(prefab, count)` | 0.9 | 4.9 | 9.6 |
| `CreateEntity(archetype, count)` | 0.7 | 3.4 | 6.8 |
| Baked subscene load, already downloaded | 1.0 | 2.3 | 3.9 |

The baked subscene added about 2.5 MB of gzip data per 100,000 entities. All methods used about 12.8 MB of chunks for 100,000 entities, at 128 entities per 16 KB chunk.

Frame rate with the display limit removed, mean of two rounds:

| Moving sprites | GameObjects, one `Update` each | Entities, Burst job and instanced drawing |
| ---: | ---: | ---: |
| 1,000 | 1,127 | 1,765 |
| 10,000 | 149 | 824 |
| 20,000 | 69 | 471 |
| 100,000 | 14 | 134 |
| 200,000 | 7 | 73 |

This gain combines ECS, Burst and instanced drawing. Including Entities added 3.2 MB to a minimal WebGL package, 6.7 MB on iOS and 8.3 MB on Android. Weigh that against the object count.

## Verify the choice

Measure the receiving game's peak count on its target in a release Player. Record creation time for the largest wave, frame time after it and the package change. Check that the query count matches the request and returns to zero after cleanup.
