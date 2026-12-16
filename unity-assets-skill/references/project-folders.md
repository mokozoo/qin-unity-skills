# Choose project folders

Follow the game's rules, project Skills and registered workflows in their declared order. **Use these defaults only for decisions the project leaves open.** A game can specify where scripts live and still leave the organization of a new Prefab package open.

For an [existing game](../../unity-code-skill/references/unity-cli.md#existing-game-architecture), check the nearest comparable feature and its actual references. Respect established conventions, shared engines, package boundaries, assembly definitions and paths used by loaders or build tools. If a required project Skill is unavailable, resolve it before changing the affected paths. For a new project with no conventions, start with the first file the feature needs.

Default to **PascalCase** (`FolderName`) for new game-owned folders. Join words without spaces, hyphens or underscores, as in `WeatherManager`, `RainImpact` and `TestScene`. Keep established terms such as `UI`, `VFX` and `SOFiles`. Check sibling spelling and case before creating a folder. Preserve existing names, package IDs, vendor paths and tool-managed names such as `Build Profiles`.

Folder compliance checks are **off by default**. Review only when the game requires it for this change or the user requests it. Use the game's own Skill or checker and respect its exclusions. Do not run a parallel check or install tooling, hooks or CI gates in the game. Ordinary feature work leaves unrelated folders alone.

## Default Assets layout

Create folders as files need them. A game can use fewer, additional or differently named roots. Let Unity and installed packages create the folders they manage.

| Under `Assets/` | Use when needed |
| --- | --- |
| `Scripts/<Feature>/` | Runtime code shared across objects, including shared ScriptableObject types. Group related classes by feature. |
| `Prefabs/<Feature>/` | A self-contained object and its exclusive code, configuration, art, clips, materials, UI or effects. Add a subject folder when several objects form a family. |
| `SOFiles/` | Authored ScriptableObject instances shared across packages. Group by feature as the collection grows. Keep a private instance with its object. |
| `Scenes/` | Gameplay and integration scenes. Group a scene with its scene-specific content when useful. If the game needs saved system fixtures and leaves their location open, use `Scenes/AI/`. Keep a dedicated effect preview in that effect's `TestScene/`. |
| `Editor/Tools/<Feature>/` | Shared Editor tools, builders and test support. An object's own Inspector can live in its package's `Editor/`. Respect test assemblies and Player exclusions. |
| `Settings/` | Project-wide configuration assets such as input or rendering settings. Preserve Unity's separate `ProjectSettings/` directory. |
| `Plugins/` | Integrations distributed under Assets, retaining their required layout. Leave installed packages and shared engine code in their existing locations. |
| `AddressableAssetsData/` | Addressables configuration managed by the package when enabled. Referenced content stays with its feature. |

Keep external source art outside `Assets/` and temporary tests, builds and captures in the [task workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations).

## Preserve loading and build paths

- A font, scene, profile or ScriptableObject can load directly. Check Addressables entries, labels, groups, content directories, serialized references and string keys before changing an asset's owner. Keep one copy of each shared dependency.
- Preserve `Resources.Load` keys and vendor resources such as TMP settings and Spine markers. For a new feature that needs `Resources`, place it inside the owning package when the loader permits. Keep native `StreamingAssets/` paths and leave generated `SceneDependencyCache/` data to its package.
- Keep third-party libraries, licenses, platform import settings and Package Manager locations intact. For loose fonts without an owner, group related font assets and fallbacks in `Plugins/Fonts/<Family>/`. Follow the game's existing Spine integration.
- Keep scene IDs, build profiles, compiler response files, assembly definitions and references with their consumers. Distinguish a buildable diagnostic screen from automated input, recording and test code. Use the game's declared test assemblies. With no convention, keep fixture code in an Editor-only assembly under `Editor/`. Check actual Player exclusions after changing assembly membership.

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

For a requested review without a project checker, compare only the selected paths with the applicable rules. The [optional read-only check](#check-selected-paths) can help. Report the path, governing rule, affected use and suggested action. Distinguish optional naming suggestions from violations. Leave existing folders untouched during a review.

For a requested move or rename, map each source to its destination and [move with identity](../SKILL.md#move-with-identity). Preserve original bytes, folder and file `.meta` files, GUIDs, subasset IDs, import settings, rigs, scale and package versions. Check case-sensitive paths and update loaders, generators and build inputs. Verify the affected bindings and loading paths even when the game skips folder compliance checks. A finding never authorizes a move or [deletion](../SKILL.md#establish-who-uses-each-asset).

## Check selected paths

Use the [packaged Python checker](../scripts/check_unity_assets_layout.py) only for an authorized review without a game-owned equivalent. It runs directly from the Skill and writes nothing to the game. Resolve `<skill>` to the installed `unity-assets-skill` folder. On Windows use `py -3 -B`.

```text
python3 -B "<skill>/scripts/check_unity_assets_layout.py" --project-root "<game>" --scope Assets/Prefabs/Weather --check-names --json
```

- Repeat `--scope` for selected files or subtrees, including their companion metadata. Omit it only for a requested whole-Assets review. Repeat `--exclude Assets/SharedEngine` for out-of-scope owners. Links are never followed. The checker skips the contents of root `StreamingAssets` and `SceneDependencyCache`.
- By default, extra roots, loose root files and possible Editor-only C# produce suggestions. Use `--allow-root SharedEngine` to recognize a custom root while checking its contents. `--check-names` adds advisory spelling checks. Missing optional roots require no action.
- Use `--strict-layout` only for a game that enforces the default root and Editor conventions. It treats those suggestions as violations. Use repeated `--test-code-root Assets/Prefabs/ExampleDemo` only for game-declared packages that require all C# under `Editor/`. This option declares a rule within the selected scope. A gameplay class containing `Test` in its name is insufficient evidence.
- Exit 0 means no violations, 1 indicates findings such as duplicate or malformed GUIDs, skipped links or enforced rule failures, and 2 indicates an unavailable input or read failure. JSON includes the selected scope, warnings, violations and rule hashes. GUID comparisons cover only existing metadata in scope. Verify compilation, saved bindings and gameplay separately when a change affects them.
