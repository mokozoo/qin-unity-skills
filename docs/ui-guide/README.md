# UI downloads

[Public video gallery](https://qinbatista.github.io/qin-unity-skills/videos/) · [All MP4s](https://qinbatista.github.io/qin-unity-skills/videos/ui-videos.zip)

Run under the [tagged Unity workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations). Set REPO to the absolute source checkout and PACK to the installed Skill pack. The two Play Mode replays use Python 3.11+, NumPy, Pillow and Unity with graphics. Use the Markdown version pinned in the [Pages workflow](../../.github/workflows/ui-guide.yml). For encoding install imageio-ffmpeg 0.6.0 alongside FFmpeg with libx264. The download checks need FFmpeg and ffprobe.

## Publish the lighting example

The [Pages builder](build.py) also publishes the [lighting lab](../../examples/common-shader-2d/lab/index.html) at /lighting/. Reproduce the images with the [Common Shader test](../../.agents/skills/testing-skill/references/test-cases.md#shaders-particles-and-water). Keep the six maps, separate bolt sprite, 64 combined frames and 19 comparison pairs beside the demo. Each position or intensity uses two Unity captures. In the file name, 0 selects the effect on black and 1 selects the full scene at that same step. Check both map previews on each tab. Verify dual lights, a flash confined to the upper edges of the fox and left lamp and emission limited to the tree house and path. HDR previews the emission map and ground-only alternative. Full Mask starts and ends at All state 59 and reaches state 63 on a strike. Full HDR spans states 57 to 59. Keep both Mask detail views in sync. Cancel the pulse on tab change, stop and reset. Pin the script, stylesheet, [comparison GIF](../../examples/common-shader-2d/lab/storm-compare.gif), kit and frame URLs to the source revision. Keep Skill instructions in the guide. Build the downloadable kit from the shader, original sprites, lab maps, Editor baker, storm component and [installed lesson](../../unity-shader-skill/references/lighting-lab.md). Check the live revision and archive contents after deployment.

## Refresh the source clips

```sh
qin-python -B "$PACK/unity-ui-skill/scripts/replay_frames.py" "$UNITY_TASK_RUN/frames" --portrait
qin-python -B "$PACK/unity-ui-skill/scripts/replay_ui_motion.py" "$UNITY_TASK_RUN/motion" --portrait
qin-python -B "$REPO/docs/ui-guide/encode.py" "$UNITY_TASK_RUN/frames" "$UNITY_TASK_RUN/motion" "$UNITY_TASK_RUN/media"
```

Compare both reports with the example records, including the five portrait hashes. The encoder checks the byte count and both project hashes before encoding each group. Inspect all eleven source movies and the derived close-ups and compilations. Keep the raw recordings and the candidate ZIP in the temporary run. Publish ui-videos.zip, posters.zip and the accepted MP4 downloads as release assets. Update the release URL and both SHA-256 values in [videos.py](videos.py) with the two example receipts. Keep binary recordings out of Git. The 15 individual downloads are close-ups of the landscape controls. The portrait movies use a separate Unity render with stacked controls.

## Check publication

The builder checks both public archives by digest before extracting their contents. For an offline build, set UI_VIDEO_RELEASE to a directory containing verified copies of both ZIP files. Use a fresh site directory.

```sh
qin-python -B "$REPO/docs/ui-guide/build.py" "$UNITY_TASK_RUN/site" --revision "$(git -C "$REPO" rev-parse HEAD)"
qin-python -B "$REPO/.agents/skills/testing-skill/tests/verify_ui_downloads.py" "$UNITY_TASK_RUN/site/videos"
```

The [checker](../../.agents/skills/testing-skill/tests/verify_ui_downloads.py) compares the links, archive members and editable packages, decodes each stream and verifies every frame of the seven joins. Errors exit nonzero. Check the gallery at phone and desktop widths and download one individual MP4, the portrait collection and the ZIP. After deployment, confirm the source-revision meta tag. Fetch the public index and each download into a fresh directory and rerun the checker there. Compare the deployed archive with the reviewed release. If only an example project ZIP changes, run the Pages workflow manually to refresh the download.
