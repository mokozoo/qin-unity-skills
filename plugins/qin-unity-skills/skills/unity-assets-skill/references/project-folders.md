# Choose project folders

Follow the game's rules, project Skills and registered workflows in their declared order. **Use these defaults only for decisions the project leaves open.** A game can specify where scripts live and still leave the organization of a new Prefab package open.

For an [existing game](../../unity-code-skill/references/unity-cli.md#existing-game-architecture), check the nearest comparable feature and its actual references. Respect established conventions, shared engines, package boundaries, assembly definitions and paths used by loaders or build tools. If a required project Skill is unavailable, resolve it before changing the affected paths. For a new project with no conventions, start with the first file the feature needs.

Default to **PascalCase** (`FolderName`) for new game-owned folders. Join words without spaces, hyphens or underscores, as in `WeatherManager`, `RainImpact` and `TestScene`. Keep established terms such as `UI`, `VFX` and `SOFiles`. Check sibling spelling and case before creating a folder. Preserve existing names, package IDs, vendor paths and tool-managed names such as `Build Profiles`.

Folder compliance checks are **off by default**. Review only when the game requires it for this change or the user requests it. Use the game's own Skill or checker and respect its exclusions. Do not add a second review, a new checker, hooks or CI gates. Ordinary feature work leaves unrelated folders alone.

## Default Assets layout

Create folders as files need them. A game can use fewer, additional or differently named roots. Let Unity and installed packages create the folders they manage.

| Under `Assets/` | Use when needed |
| --- | --- |
| `Scripts/<Feature>/` | Runtime code shared across objects, including shared ScriptableObject types. Group related classes by feature. |
| `Prefabs/<Feature>/` | A self-contained object and its exclusive code, configuration, art, clips, materials, UI or effects. Add a subject folder when several objects form a family. |
| `SOFiles/` | Authored ScriptableObject instances shared across packages. Group by feature as the collection grows. Keep a private instance with its object. |
| `Scenes/` | Gameplay and integration scenes. Group a scene with its scene-specific content when useful. Keep a dedicated effect preview in that effect's `TestScene/`. |
| `Editor/Tools/<Feature>/` | Shared Editor tools, builders and test support. An object's own Inspector can live in its package's `Editor/`. Respect test assemblies and Player exclusions. |
| `Settings/` | Project-wide configuration assets such as input or rendering settings. Preserve Unity's separate `ProjectSettings/` directory. |
| `Plugins/` | Integrations distributed under Assets, retaining their required layout. Leave installed packages and shared engine code in their existing locations. |
| `AddressableAssetsData/` | Addressables configuration managed by the package when enabled. Referenced content stays with its feature. |

Preserve special locations such as `Resources` and `StreamingAssets` where the loading contract needs them. Keep external source art outside `Assets/` and temporary tests, builds and captures in the [task workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations).

## Place a new feature

Start with the smallest unit that owns the files. A simple object can keep its Prefab and material side by side. Split a larger package only where the contents justify it.

For example, `Rain.prefab` and `RainEffect.prefab` reference the same rain configuration. It stays in `Rain/Data/` because only that package uses it. Rain and snow share the weather base class and runtime data. Their shared types go under `Scripts/` and the shared instance goes under `SOFiles/`.

```text
Assets/
  Scripts/Environment/WeatherController.cs
  Scripts/Environment/SOWeatherRuntimeData.cs
  SOFiles/SOWeatherRuntimeData.asset
  Prefabs/Weather/Rain/
    Prefabs/Rain.prefab
    Prefabs/RainEffect.prefab
    Scripts/RainController.cs
    Scripts/SORainEffectData.cs
    Data/SORainEffectData.asset
    TestScene/Rain_TestScene.unity
```

If a shared engine already supplies the base class, reference it in place. Keep game-specific adapters in the game. Change the shared implementation only for work that targets the engine itself. If the game keeps modules under `Assets/Game/Features/`, extend its existing weather module and avoid a parallel `Assets/Scripts/` tree.

## Review or move folders

For a requested review without a project checker, compare only the selected paths with the applicable rules. Report the path, governing rule, affected use and suggested action. Distinguish optional naming suggestions from violations. Leave existing folders untouched during a review.

For a requested move or rename, [move with identity](../SKILL.md#move-with-identity). Preserve folder and file `.meta` files, check case-sensitive paths and update actual consumers. Verify the affected bindings and loading paths even when the game skips folder compliance checks.
