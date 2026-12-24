# Game Assets List

Maintain [Game Assets List](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md) in [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/`. Qin Unity owns the installed entry, [launcher](../../../unity-code-skill/scripts/optimization_link.py) and [topic reader](../../../unity-code-skill/scripts/read_topic.py). See [the companion index](https://github.com/qinbatista/qin-optimization-skill/blob/main/skills/ai-index/index.json) for implementation and tests.

## Image review

[Trace usage](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/image-use.md#trace-an-image-through-the-game) with [review_usage.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/review_usage.py) before encoding. Check consumers, peak size, import requirements and retirement. Include [UI discovery](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-ui-art-optimization-skill/references/game-audit.md#audit-a-whole-game) and [inspect every image](unity-procedural-art.md) including unassigned art and independent frame players. Build only for delivery or verification.

For [texture optimization](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/texture-optimization.md), distinguish [consumer bounds](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/texture_budget.py) (`--bounds`) from completed `--usage`. Apply [the optimizer](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/optimize_textures.py) by path and verify native imports and scene totals.

Include unassigned images with `plan --packed`. For [native pixel comparisons](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/texture-optimization.md#verify-native-pixels) run [the isolated probe](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/probe_asset_use.py) with `--native-hash`, then `verify-native`. Check prior imports separately with `--before`.

[Texture review](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/asset-audit.md#review-duplicate-and-oversized-images) distinguishes equal files and PNG samples, GUID references and name hints. Bind `--usage` to the same snapshot.

Reconcile the inventory with [Data Saver](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/game-saver.md#default-to-data-saver) before validating first download.

For browser optimization run [measured WebGL trials](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/webgl-tiers.md#from-resource-review-to-a-measured-change) and recheck the actual build.

## Private game inventory

The grouped and packaged [entry](../../../unity-game-assets-list-skill/SKILL.md#choose-an-operation) sends library requests through the launcher and the companion's [visual review](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/visual-review.md). Five top-level choices and long recommendations displaced the original image grids. Keep a single page with two tabs. Assets opens at `#library`, with `#images` and `#ui` under the preview selector. Suggestions opens at `#plan`, with `#clusters` for groups. Compare original images and open details for reusable parts, variations and checks. The [routing test](../../../.agents/skills/testing-skill/tests/test_topic_routing.py) checks the default, both names, deep links and read-only boundary. Verify a new and an upgraded inventory.

Browsing a project's asset library defaults to [private review](../../../unity-game-assets-list-skill/SKILL.md#open-asset-review-mode). [Test both menus and direct links](../../../.agents/skills/testing-skill/tests/test_topic_routing.py). Run [the viewer](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/asset-audit.md#open-asset-review-mode) with `--project <game> --live`. Verify the [WebGL columns](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/assets/platform-review.js) against [delivery](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/webgl_delivery.py), scenes, Resources and Addressables. Keep HTML, JSON and CSV in the game's ignored `Cache/temp-*/review/`. Portals may open the saved page or copy a prompt.

[Audit individual assets](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/asset-audit.md#check-sizes-without-launching-unity) via [audit_assets.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/audit_assets.py). Use [probe_asset_use.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/probe_asset_use.py) for the [Editor probe](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/UnityAssetUseProbe.cs) and [asset_routes.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/asset_routes.py) for selector chains. Keep unknown routes and shared consumers even with test references. Verify changes by [native replay](../../../.agents/skills/testing-skill/references/native-replays.md#run-the-asset-audit-fixture).

The [standalone website](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md#open-the-standalone-asset-website) uses [player_gallery.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/player_gallery.py). Only populated scene reviews qualify for offline access.

Use [the exporter commands](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md#choose-the-export-command) or a matching inventory. `--sources-only` omits scene attribution.

Distinguish scene source bytes, measured platform output and compressed archive bytes. Bind archive evidence to its SHA-256.

[Inspect build inputs](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#inventory-the-current-unity-build-inputs) with [player_assets.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/player_assets.py). Verify target, profile and local Addressables membership against the [evidence contract](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md). Legacy scene filters require one proven enabled scene.

[Export in the existing Unity project](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md#export-in-the-existing-unity-project) with `--in-project`. Reuse only complete matching receipts. Isolate new packing plans.

[Refresh a saved inventory](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md#refresh-a-saved-inventory) only from matching inputs. Retain the last complete output on scan failure.

Reuse macOS import caches only from a closed same-volume project.

[Reconcile totals](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/player-build-inputs.md#reconcile-project-and-scene-sizes). Include shared files in each referencing scene but count each source once per project.

[Resolve a copied scene ID](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#find-a-scene-and-its-assets-by-id) with `scene_assets.py --review` or `--inventory`.

## Shipped archives

[Inspect the package](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#inspect-a-package) via the [reader](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/inventory.py). Trace objects, artwork, membership and byte ranges through the [native reader](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/packed_objects.py), [source resolver](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/artwork_sources.py), [group builder](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/asset_groups.py) and [payload reader](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/payload_sizes.py).

[Build and review](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#build-and-review-a-fresh-package) via [review_package.py](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/review_package.py). Require a successful build and its platform manifest. Follow the [first-run guide](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/build-and-review.md) or run the [existing artifact audit](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#run-the-local-package-audit) on a selected APK, AAB or IPA.

Match `game-assets.json` to the grouped [gallery](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/assets/gallery.html) and `inventory.json` to physical IDs. The [renderer](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/scripts/gallery.py) refreshes the grouped data and page.

Check the [evidence contract](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/evidence.md), [Gold Panner case](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/gold-panner.md) and [project test map](../../../.agents/skills/testing-skill/SKILL.md). Keep commercial galleries and archives with their authorized local owner.

[Embed the verified archive viewer](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/package-inspection.md#embed-the-verified-viewer) only with matching grouping and byte readers, independently of scene review.
