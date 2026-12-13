# Audit individual Unity assets

Use this when a file looks too large, the source dimensions look wrong, a package page shows surprising assets, or the user wants unused content removed. Start with a read-only scan. Keep the requested scope, including every asset for a whole-game request. Prioritize large files in the report and preserve every row.

Follow the receiving game's workflow. Resolve `<skill>` to this Skill, `<game>` to the saved Unity project and `<run>` to a [tagged task workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations). Use Python 3.10+ with Pillow from [the reader dependencies](../scripts/requirements.txt). Use fresh output directories. Read the sections on [game reachability](#resolve-game-ids) and [cleanup](#remove-or-disconnect-one-asset) together before any change.

## Open asset review mode

When asked to review a game's resources or open its asset website, resolve the named game through its project registration or use the current Unity root. Ask for the game only if the choice is ambiguous. Apply the receiving project's rules first. Use the directory containing `Assets`, `Packages` and `ProjectSettings/ProjectVersion.txt`. The [review command](../scripts/review_project.py) needs Python 3.11+ and Pillow. It reads saved files without starting Unity, building, changing import settings or uploading data.

~~~text
python3 -B "<skill>/scripts/review_project.py" --project "<game>" --language zh --serve
~~~

Use `--language en` for English and optional `--title` for the game's display name. Pass the task identifier with `--task-id` when the host does not supply `CODEX_THREAD_ID`. Add **`--keep`** when the user wants the data saved. Omitting `--serve` creates only a saved offline snapshot.

For a linked game use the verified YoFaAssets checkout from its project connection. The command reads the existing registration and Player inventory locally. It never launches the website's background scanner.

~~~text
python3 -B "<skill>/scripts/review_project.py" --project "<game>" --yofa-root "<registered-owner>" --language zh --serve --keep
~~~

Without an explicit owner the command checks nearby YoFaAssets registrations and then `YOFA_ASSETS_ROOT`. Only a game link resolving to the selected Unity root qualifies. For another workflow pass `--inventory "<inventory.json>"` instead. An explicitly supplied stale or incomplete inventory stops the command. An unavailable automatic receipt leaves the full source review accessible.

Use the YoFaAssets **Unity Assets** page at `/package-size/<game>/` as the visual reference. Both views use the [Player template](../assets/player-assets.html), [compact grid](../assets/gallery.css) and [scene renderer](../assets/player-assets.js). Keep the 48 px toolbar, 68 px minimum column, 66 px card height, 2 px gap, size above art and name below. Keep the grid immediately below the toolbar and section heading. Put dimensions and review decisions in the tooltip and details. The local **Review** button occupies the host sync position and performs only local operations.

- With `playerStatus=current`, verify the target, build input total, selected scene, scene ID and first image against the same saved inventory. Scene order, default selection and green shared borders follow the Player renderer. Click a card for its scene references and inclusion reasons. Expand **Source review** for image evidence.
- Choose **Review** or the scene menu to browse all project sources, duplicates, near-4K images and Editor references. Source totals include files outside the Player inventory. A matching path with a different size keeps its own source row without Player attribution. Search applies to the current scope and persists when switching filters. **Back** clears a search or returns from project sources to the prior Player view.
- For any other status, report source-only coverage. Never infer scene membership from file names, folder layout or text references. Keep the same compact grid even when an inventory or review decisions are missing.

1. Run in the background. Read the JSON result and open its exact `url` in the visible built-in browser when requested. Keep the process available during review. It serves only this page on loopback for one hour. Never expose the project directory. Verify the correct title, total, one preview and a path search. Give the user the link and the saved `index` path when applicable.
2. Each run belongs to `<game>/Cache/temp-*/review/`. The website (`index.html`), detailed report (`audit.json`) and size ranking (`assets.csv`) share the same snapshot. Keep them private. With Workflow the run is registered automatically. Git must ignore Cache and track none of its contents. If validation fails, fix the selected root or exclusion before retrying. Never redirect to the Skill, a shared service or another game.
3. Click the total for the current breakdown. In project review, filter by type, file size, long image edge or image read failure. The default checks flag files of at least 1 MB and edges of at least 4092 px. Adjust with `--max-bytes` and `--edge`. Counts can overlap. The source audit covers all saved non-metadata files in Assets, including Editor and unused content. The [native inventory](player-build-inputs.md#choose-the-export-command) separately measures build inputs, including eligible Packages files. A flag alone never justifies deletion.
4. Reopen a saved HTML file offline for the same snapshot. Rerun the command for current data or another game. A changed input during capture stops the review and leaves earlier snapshots intact. Stop a temporary server with Ctrl+C to release its run. For a saved review, keep only the three requested files until the user retires it. Release that exact run through Workflow's retention owner after the server and readers finish.

## Review duplicate and oversized images

Run the [project review](#open-asset-review-mode) first. Open **Review** and check **Duplicates** and **Near 4K**. The 3584 px shortlist includes slightly cropped originals independently of the configurable long-edge flag. [Texture review](../scripts/texture_review.py) groups byte-identical images by SHA-256 and compares decoded RGBA for equal canvases in single-frame 8-bit PNGs up to 32 million pixels. Inspect visually similar crops, resamples and alternate art separately. Repeated bytes count only identical files after the first copy. A group can contain more than two files.

1. Open each member. Distinguish Editor references, development groups and production assets. Follow GUID edges and check literal hints against actual USS paths, Addressables entries, runtime keys, saves and external tools. Review [usage at peak scale](../../unity-performance-skill/SKILL.md#review-every-unity-task). Keep unresolved cases open.
2. For an inspection, report the evidence. When the user requests changes, apply confirmed fixes in the selected game, verify each import and consumer, and run a fresh scan. Keep the before revision for rollback. Never change a source through the HTML viewer.
3. Attach the receiving game's observed results with `--usage <run>/usage.json`. Use a fresh ignored task run. Copy `sourceInputsFingerprint` from the final scan of that same Unity root. Recapture whenever an input changes. The viewer accepts a reviewer's conclusions and cannot observe Play Mode itself. For example, after verifying a shared texture, supply a document of this form.

~~~json
{
  "schema": "unity-texture-use/1",
  "sourceInputsFingerprint": "<final scan fingerprint>",
  "rows": [{
    "path": "Assets/UI/Confirm.png",
    "action": "shared",
    "use": "Confirm and retry buttons use this texture through one stylesheet.",
    "zoom": "Press shrinks to 0.96 and returns to 1.",
    "proof": "Dialog.uss lines 14 and 33, native dependency check on Standalone"
  }]
}
~~~

Use one exact path per reviewed file. Actions are `resized`, `shared`, `preserve`, `development` and `inspect`. For a smaller replacement include `before` as [width, height, file bytes], `peak` as the largest physical [width, height] or a conservative upper bound, and `native` as the verified imported [width, height]. Identify the target, states, peak assumptions and measurement method in `proof`. Never attach an old result to a new fingerprint without replaying it. Open the new URL and check one changed asset, one preserved case and its evidence. The source reduction includes only smaller replacement files.

## Check sizes without launching Unity

~~~text
python3 -B "<skill>/scripts/audit_assets.py" scan --project "<game>" --quick --out "<run>/headers"
python3 -B "<skill>/scripts/audit_assets.py" scan --project "<game>" --inventory "<inventory.json>" --out "<run>/all"
~~~

1. The [scanner](../scripts/audit_assets.py) covers files under Assets, excluding metadata, plus package inputs listed in a supplied [Player inventory](player-build-inputs.md#choose-the-export-command). Use `--scene-id "<guid>"` with a current inventory for one scene or repeat `--path "Assets/..."` for exact assets. A scene filter omits other scenes, global loads and loose files. Always inspect the whole project before cleanup. Omit `--inventory` when none is current. Unverified membership stays unknown.
2. Read `assets.csv` in descending byte order and `audit.json` for full evidence. Keep logical file length, filesystem allocation (`st_blocks × 512` when available), imported Editor allocation, Player input bytes and compressed [archive cost](evidence.md#measure-asset-sizes) separate. Shared filesystem blocks, clones, sparse files and hard links prevent summing allocations as guaranteed freed space. Report missing or unsupported data explicitly. Use `--quick` for headers and sizes only. Full mode decodes supported images, scans GUIDs and literal hints, and follows evidence supplied below. Keep other file types in the inventory. For large audio, video, mesh or font assets use the matching native importer and the highest-use playback, mesh LOD or glyph set.
3. `--max-bytes 1000000` and `--edge 4092` are adjustable review thresholds. Check any smaller file with a wrong source, scale, format, duplicate consumer or display budget. Large PNG IDAT locates the bytes in compressed pixels. Check transparent pixels, RGB under zero alpha, alpha ≥ 16 bounds and file overhead. Preserve low-alpha effects, shader data channels, edge extrusion, pivots, borders, UVs and animation alignment. A valid fullscreen image can cost multiple MB. Prove savings with a candidate comparison at the same quality and target.
4. Use `--spec "<run>/expected.json"` with an optional array of exact contracts. Derive these from the approved originals, layout and largest supported state. Compare the original's content hash only when identity is intended. Respect existing source sizes and IDs. Never infer a new gameplay scale from an oversized historical export.

~~~json
[
  {"path":"Assets/UI/Badge.png","sourcePixels":[256,256],"maxDisplayPixels":[196,196]},
  {"path":"Assets/Ore.png","sourcePixels":[21,21],"ppu":1000}
]
~~~

Each entry can include `sha256`. `sourcePixels` checks the original canvas. `maxDisplayPixels` describes the largest confirmed display rectangle. `ppu` checks the imported single Sprite. Effective world size also depends on sprite rect, transforms and the project's simulation mapping. Use 4K as a UI reference canvas when applicable. Measure the actual control and its largest state. Check world art at maximum zoom. A 21 px canvas at 1000 PPU spans 0.021 units at scale one only when imported unchanged. Protect collisions, loot, sieve behavior and saved item data.

## Open selected assets in Unity

Use the [probe](../scripts/probe_asset_use.py) with the project's registered Python Unity CLI launcher. For a standalone game use the [standalone launcher](../../unity-code-skill/references/unity-cli.md#standalone-cli). The exporter uses Unity 6 build APIs. Match the project version, target, profile and packages. For earlier versions use the game's compatible exporter. Keep the quick scan available when native evidence is unavailable.

~~~text
python3 -B "<skill>/scripts/probe_asset_use.py" --project "<game>" --unity-policy "<launcher.py>" --work "<run>/capture" --path "Assets/Ore.png" --path "Assets/UI/Badge.png" --previews 2
~~~

- The isolated [Editor probe](../scripts/UnityAssetUseProbe.cs) opens selected imports, records actual format, dimensions, mip count, Sprite PPU and memory, and generates bounded previews. `--previews 0` skips thumbnails. It never builds a Player. Look at the image and the exact native binding. A missing preview for a non-texture is expected.
- For authorized game checks add `--play-scene "Assets/Scenes/Start.unity" --frames 90`. Use a safe offline bootstrap with separate disposable storage, test credentials, disabled external writes and the game's own harness. A copy of the project can still share real account, network or PlayerPrefs state. If side effects cannot be isolated, use an approved replay. Play sampling requires the Unity Test Framework. The test disables domain reload in the receiver. Confirm this matches the behavior under test.
- For a supported renderer, add `--camera "Main Camera" --viewport 1080 1920` for an explicit final camera render. Inspect `camera.png` and `probe.json`. The viewport applies to that render. Screen overlays may require the game's own screenshot. Observe sprites, UI Toolkit, optional uGUI, materials, shaders, texture slots and property blocks. A binding or projected rectangle can be clipped, masked, replaced or occluded. Inspect shader sampling, atlas slices, tiled UVs, 9-slicing, particle stretch, draw overrides and full effects before using ratios. The probe samples every fourth frame and the last frame. No sample proves only that no binding was observed in that run.
- To check packing and direct incoming dependencies together, add `--inventory --full-graph`. This is the slower targeted pass. Include suspect assets and any intermediate Prefabs, materials, shaders and effect graphs. Check all relevant targets. Combine the evidence in one new scan.

~~~text
python3 -B "<skill>/scripts/audit_assets.py" scan --project "<game>" --inventory "<run>/capture/inventory.json" --probe "<run>/capture/probe.json" --routes "<run>/routes.json" --out "<run>/before"
~~~

## Resolve game IDs

Build `routes.json` from this game's real selectors, catalogs and configuration. The [resolver](../scripts/asset_routes.py) joins flat JSON tables, explicit edges, serialized GUID references and native incoming edges. It follows cycles once per root kind and retains an example path. Extract non-JSON data through the owner. Use a new snapshot after any source change. Copy `sourceInputsFingerprint` from this run's capture or scan. Keep exact IDs, address keys and GUIDs, including aliases and generated variants.

- Enumerate playable roles, enemies, bosses, stage unlocks, random weights, drops, summons, skill upgrades, events, pooled effects and generated IDs. Include saves, migrations, live configuration, remote catalogs, downloadable content, fallback paths and all supported platforms. Trace skill → variant → VFX → material → shader, textures and variant collections. A valid selectable ID wins even if absent from every sampled scene. A catalog row alone cannot establish whether that ID can be selected.
- Inspect `Resources.Load(All)`, Addressables keys and labels, bundles, StreamingAssets, preload lists, shader lookup, reflection, scripts, build callbacks, scene references, source generators and authoring tools. Include paths computed from strings and directory enumeration. Use the shipping version's remote and save contracts. Mark unknown ranges, server responses or missing links in `unresolved`. An unanswered question blocks mutations.
- Supply arrays for all six root kinds. `tables` is optional. Each table selects a JSON array by a dotted `rows` key under `Assets`. Use `prefix` plus `id` for its keys. `links` maps scalar or array fields to target prefixes. `assets` lists columns holding exact Unity paths. Set `root` only for rows proven selectable. Add explicit `nodes` for resolved addresses and formats outside these tables. Treat the following as a schema example and replace all facts with reviewed evidence.

~~~json
{
  "schema":"unity-asset-routes/1",
  "sourceInputsFingerprint":"<current snapshot>",
  "roots":{"live":["role:7"],"saved":[],"remote":[],"fallback":[],"test":["preview:1"],"authoring":[]},
  "tables":[
    {"file":"Assets/Data/Rules.json","rows":"roles","prefix":"role:","id":"id","links":{"skillIds":"skill:"}},
    {"file":"Assets/Data/Rules.json","rows":"skills","prefix":"skill:","id":"id","links":{"effect":"fx:"},"assets":["icon"]}
  ],
  "nodes":[
    {"id":"fx:12","assets":["Assets/Effects/Beam.prefab"]},
    {"id":"preview:1","assets":["Assets/Resources/Preview.png"]}
  ],
  "unresolved":[],
  "reviews":[
    {"path":"Assets/Resources/Preview.png","guid":"<exact meta GUID>",
     "checks":{
       "selectors":"<selector files, bounded IDs and result>",
       "savesAndRemote":"<migration and catalog revisions checked>",
       "dynamicLoads":"<keys, computed paths and directory loaders checked>",
       "buildsAndVariants":"<platforms, group, build steps and shader verification>",
       "toolsAndTests":"<test owner and authoring consumer evidence>",
       "moveTo":"Assets/Diagnostics/Preview.png"
     }}
  ]
}
~~~

Record concrete evidence per candidate. The resolver cannot establish that a supplied graph is complete. Keep possible consumers in the graph until disproved. Use `reviews` only after tracing the five checks. Never turn placeholder strings into approval. Include `moveTo` only for a confirmed safe move.

## Remove or disconnect one asset

Use the [ID review](#resolve-game-ids) and a fresh native capture before cleanup. Present the measured cause, inclusion chain, game checks and decision per asset. A size finding never grants permission to delete. For an authorized cleanup process verified candidates to completion. Keep the original Git checkpoint recoverable and isolate active edits.

| Decision | Action |
| --- | --- |
| `keep` | Preserve reachable IDs, lookup contracts and shared consumers. Right-size a used asset only after validating the replacement at the maximum supported display state and preserving import identity. Remove the rejected export once the replacement and all consumers pass. |
| `review` | Inspect the exact incoming edge, literal hint, unsupported format or missing proof. Leave unresolved sources intact. |
| `exclude` | Preserve test or authoring art with its GUID. Disconnect the narrow inclusion edge. Remove the preview from the shipping group or scene, move a proven loose Resources preview, or separate the test-only VFX or shader collection. Check always-included shaders, stripping, warm-up and shared variants. Preserve the test tool. Never disable an entire group or delete a shader based on name or scene absence. |
| `retire` | Delete a fully reviewed loose leaf and its metadata only after proving zero production, test, remote, save, build and authoring consumers. A packed obsolete asset first needs disconnection, recapture and another review. |

Use `<evidence>` below for `--project "<game>" --inventory "<run>/capture/inventory.json" --probe "<run>/capture/probe.json" --routes "<run>/routes.json"`. Run one exact path. The change commands preview by default. Append `--apply` only within the user's authorized cleanup. They require clean tracked, byte-recoverable originals and matching evidence. A moved Resources leaf must have no inbound dependency and a reviewed destination under an existing folder. Use the owning project workflow for LFS, scenes, VFX, shaders, composites, bundles or path-dependent tools. Retain the same path when only a group or build edge changes.

~~~text
python3 -B "<skill>/scripts/audit_assets.py" exclude <evidence> --path "Assets/Resources/Preview.png" --to "Assets/Diagnostics/Preview.png"
python3 -B "<skill>/scripts/audit_assets.py" retire <evidence> --path "Assets/Old.png"
~~~

After each change, inspect the original and destination, reimport, repeat the affected scenarios, collect a new whole-project inventory, and compare against `before/audit.json`. Each example is an independent case. `--to` identifies a retained asset, including an unchanged source path. Omit it only for a retirement.

~~~text
python3 -B "<skill>/scripts/audit_assets.py" verify --project "<game>" --before "<run>/before/audit.json" --inventory "<run>/after/inventory.json" --path "Assets/Resources/Preview.png" --to "Assets/Diagnostics/Preview.png"
python3 -B "<skill>/scripts/audit_assets.py" verify --project "<game>" --before "<run>/before/audit.json" --inventory "<run>/after/inventory.json" --path "Assets/Old.png"
~~~

Verify every removed identity against disk and metadata, all relevant inventories, other delivery channels and the game. Reproduce the normal path, rare ID, fallback, old-save load, offline startup, first load and reentry with bounded waits. Compare deterministic drops, progression, persistence, interactions, layout, rendered frames and logs for missing content, pink shaders, stalls or exceptions. Confirm retained test tools can still open their sources. Restore the affected change and rerun on regression. Report exact tested states and remaining gaps. Sign off shipped byte changes only against the matching archive.

### Verified small case

In Unity 6000.7.0f1 a 384 × 240 Sprite at 1000 PPU projected to 14 × 9 px in the fixture's 640 × 360 camera. Its material override and a separate UI Toolkit image were both observed. A role-selected skill icon stayed protected without a scene binding. Moving a test-only Resources image removed 5,388 source bytes from the StandaloneOSX inventory and preserved its GUID and bytes. Deleting an unrelated loose leaf saved no further Player input bytes. All three 15-frame camera captures had identical PNG hashes. Reproduce with the receiving game's own assets, targets and selectors before applying any size change.
