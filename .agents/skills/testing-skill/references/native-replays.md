# Fixture procedures

Use a fresh [tagged test workspace](../SKILL.md) for the selected procedure.

## Run the asset audit fixture

Use [the independent replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/tests/native-replays.md#run-the-asset-audit-fixture) from the Qin Optimization checkout.

## Run the mobile frame pacing replay

Use [the independent replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/tests/native-replays.md#run-the-mobile-frame-pacing-replay) from the Qin Optimization checkout.

## Run the foundation fixture

The [async storage cases](../tests/Editor/SOAsyncStorageTests.cs) compare foreground time for the same four 2 MiB snapshots and 128 key changes. They also hold a real worker operation while gameplay continues reading and assigning values, then verify that the delayed read preserves the edit. The [file SDK cases](../tests/Editor/SOFileCloudProviderTests.cs) cover binary payloads, conditional heads, local-before-remote ordering, duplicate suppression, revision-only refresh, retained outboxes and backoff recovery.

For equal-value suppression, `IdenticalScalarAssignmentsDoNotCommitOrNotify` covers None, LocalFile and DirectAccess. `EqualCloudScalarDoesNotResubmitOrNotify` checks 10,000 equal assignments both before and after a held SDK acknowledgement. The Netcode case repeats the same integer through a real server and client, injects an equal payload with a newer revision, and verifies that the next changed value commits with the updated revision. Count extra writes and `DataChanged` events separately from the original write's confirmation.

To reproduce the [six-mode cost audit](../../../../unity-code-skill/references/so-data-controller.md#audit-storage-cost-by-mode) at level 2, prepare with `--cloud --netcode` and run EditMode without a filter. The [memory, file and inventory workloads](../tests/Editor/SOStorageWorkloadTests.cs) count full serializations, new instances and durable confirmations. They time a key write alone and during a 2 MiB snapshot, and compare equal scalar and collection assignments. The [cloud burst](../tests/Editor/SOCloudProviderTests.cs) holds the first SDK acknowledgement, verifies pending-state coalescing, bounds concurrent mutations across shared clients and reopens the key. The [Netcode burst](../tests/Editor/SOUnityNetcodeTests.cs) sends several positions in one frame and counts actual remote callbacks over loopback. Read the `SO cost` lines from the native test output. Use a signed-in test account separately for hosted service latency and live persistence.

For changes to server data guidance, run the [installed routing cases](../tests/test_topic_routing.py) and follow the [ownership decision](../../../../unity-code-skill/references/so-data-controller.md#choose-the-owner-for-server-data) on an endpoint-only change, an existing value receiving a server update, and a new value with only a connection in place. Check the selected writer, gameplay API and channel in each case.

The [LocalFile replay](../tests/Editor/SOLocalSnapshotTests.cs) applies 128 changes to one 64 KiB snapshot, compares committed bytes, repeats 10,000 clean assignments and reopens the file. It also exercises edits during a write, reversions and recovery after a failed checkpoint. Add `--clock` when preparing the fixture to run [the actual five-minute timer](../tests/Editor/SOLocalFileClockTests.cs) with two dirty domains and one reverted domain. Filter on `LocalFileClockCommits` for that replay alone.

For a file-lock change, run `OfflineKeyDuringALargeSnapshot` in three fresh Unity processes per version with the same 2 MiB fixture. Compare median foreground setter times alone and during the checkpoint. Check the recorded overlap and reopened values. The [directory boundary test](../tests/Editor/SOFileStorageTests.cs) holds the snapshot directory, verifies an independent record commits before release and that a second writer to the held directory waits.

The foundation and device preparers copy the installable `assets/script/SODataController/` tree into `Assets/Scripts/SODataController/` in fresh receivers. Filter the foundation tests on `PickupWalkthroughMenuReportsTheActualWriteAndReopen` to invoke the shipped Editor menu and compare its seven observed messages without networking packages. Enable `--cloud --netcode` on the preparer and omit the test filter to also cover both optional SDK channels. [Walkthrough test](../tests/Editor/SODataControllerTests.cs)

From the tagged Cache workspace, use the [fixture preparer](../tests/prepare_foundation_tests.py) with a fresh allocated task Cache directory. Bind child temporary storage and UPM cache to that run. On macOS verify the [short native temp path](../../../../unity-testing-skill/references/runtime-and-artifact-evidence.md#macos-batch-startup). Use `py -3` for Python 3 on Windows.

```text
python3 -B "<repo>/.agents/skills/testing-skill/tests/prepare_foundation_tests.py" "<task-cache>"
python3 -B "<repo>/unity-code-skill/scripts/unity_cli_daily.py" test "<task-cache>/foundations" --non-interactive --no-pager --mode EditMode --filter UnityFoundationTests --output "<task-cache>/foundations.xml" -- -nographics -logFile "<task-cache>/foundations.log"
```

## Run the native wallet replay

Use a blank task-owned Unity receiver with an enabled empty scene. Install the [storage template](../../../../unity-code-skill/references/so-data-controller.md#copy-and-call-the-template) and copy [NativeWalletDomain.cs](../tests/fixtures/scriptableobjects/NativeWalletDomain.cs) and [NativeWalletProbe.cs](../tests/fixtures/scriptableobjects/NativeWalletProbe.cs) into a runtime assembly referencing it. The domain fixes DirectAccess and exposes typed properties.

Build an iOS Simulator player with IL2CPP and High managed stripping. On a clean app installation, launch the same binary twice and preserve its data container between launches. Read `wallet-probe-first.txt` and `wallet-probe-reopen.txt` under the player's persistent data path. Both must start with `PASS`. Compare the five encrypted records across launches; their bytes must match. The private `.sodata/device.key` must have mode 0600. This replay uses Unity's player file handles and serializer.

## Run the SO device probe

Use [prepare_so_device_probe.py](../tests/prepare_so_device_probe.py) with a fresh registered task run, the installed pack root and private task-owned service settings containing `projectId`, `environment` and a disposable authentication `profile`. It copies the installed template byte for byte into a blank external receiver. The [probe SO](../tests/fixtures/scriptableobjects/SODeviceValue.cs) and [observer](../tests/fixtures/scriptableobjects/SODeviceProbe.cs) belong only to this disposable application; never add them to a game or the published Skill payload.

The [Editor builder](../tests/Editor/SODeviceProbeBuilder.cs) defines the independent fixture identity `com.qin.unityskills.sodataprobe`, selects iOS Device SDK, IL2CPP and High stripping, creates an empty scene and the network prefab, and exports through `SODeviceProbeBuilder.Build`. Pass task-owned `SO_DEVICE_BUILD_OUTPUT` and `SO_DEVICE_TEAM`. Leave `SO_DEVICE_PROFILE` unset for automatic signing with an existing Xcode-managed profile; use it only for a manually managed Development profile. The fixture is not a renamed game package. Preserve actual game defaults for any game replay. Check the fixture is absent before installing, then verify the built and installed identity. Keep Unity, Xcode, package, temporary and readback paths inside the run; use the supported CLI and current device trust.

Launch the same signed binary twice without deleting its data container between launches. Pull `Documents/so-device-first.json` and `Documents/so-device-reopen.json` through the native device owner. Both must report `PASS` and list all six modes. None returns to its authored 37; persistent modes cold-read 5. LocalFileOnline removes only its own local snapshot after the first pass, so its second read must restore the 2 MiB remote snapshot. Real Cloud Save key and Files SDK reads independently verify 5. Equal assignments must add no events or remote revisions. The live mode uses a real local UDP server/client pair, propagates 5 and rejects a raw client override; it does not claim Internet matchmaking coverage.

Check that frames continue during pending file/network receipts and newer local assignments survive older replies. Read the native Player log for unexpected failures. The second pass deletes its disposable service files, keys and player; require `remoteCleanup: true`. Pull and inspect evidence before uninstalling only the app created by this run. Release the fixture, package and task caches after recording the verified outcome in the project's established memory owner.

For a separate installed-template regression, pass `--pack <installed-pack>/unity-code-skill` to the foundation preparer. Compare its copied template with the external Player receiver, then run the existing SDK and Netcode cases. Byte equality proves repeatable inputs; native receipts prove the exercised behavior. Neither alone guarantees every model-generated answer or every device.

## Run the asset replacement cases

In a fresh [tagged workspace](../../../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations), prepare a blank receiver at `<run>/receiver` with the Editor's bundled Unity Test Framework and the built-in animation and image conversion modules. Select the latest published Unity 6.7 LTS patch for this receiver and use the matching installed Editor when available. Pin its exact version in `ProjectSettings/ProjectVersion.txt` and pass it to `test --editor-version`. [Unity release archive](https://unity.com/releases/editor/archive)

Copy [UnityAssetReplacementCases.cs](../tests/Editor/UnityAssetReplacementCases.cs) to the tag's Editor-only assembly with `optionalUnityReferences: ["TestAssemblies"]`. Run `test` through the workspace helper in EditMode with filter `UnityAssetReplacementCases`. Write the Editor log and NUnit XML under the run. Verify the Editor version in the log and the resolved Test Framework version in `packages-lock.json`.

Require both cases to pass. The PNG case reopens a Prefab and verifies replacement pixels with the original `.meta`, GUID, and Sprite file ID. The animation case reads the Animator Controller before and after deleting the old clip. It checks the old file and metadata on disk, queries current assets with `OnlyExistingAssets`, and verifies the controller uses the replacement and still references the shared clip. Both cases check removal of their generated fixture folders before the workspace is closed.

## Run the image sizing fixture

Use [the independent replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/tests/native-replays.md#run-the-image-sizing-fixture) from the Qin Optimization checkout.

## Hosted file acceptance

The [hosted case](../tests/Editor/SOCloudFileLiveTests.cs) enters Play Mode before initializing UGS. Pass `SO_STORAGE_LIVE_CONFIG` with a path inside the task Cache containing the receiving project's `projectId` and `environment`; set the isolated receiver's existing UGS project setting to match. Keep all actual identifiers and authentication state outside this Skill. Filter on `HostedUnityFilesRestoresALocalSnapshotForADisposablePlayer` and run it in a fresh native Editor process.

The case creates an isolated anonymous profile, uploads a 2 MiB SO snapshot, checks it through a direct Files SDK read, verifies 10,000 equal assignments preserve the head revision, removes the local copy, restores the whole snapshot and updates it again. It removes obsolete blobs, deletes all test files and keys and deletes the disposable player in `finally`. Read both independent service results and the cleanup receipt. Distinguish this hosted proof from controlled SDK callbacks and loopback Netcode tests.

## Mobile archive comparison

Use [the independent replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/tests/native-replays.md#mobile-archive-comparison) from the Qin Optimization checkout.
