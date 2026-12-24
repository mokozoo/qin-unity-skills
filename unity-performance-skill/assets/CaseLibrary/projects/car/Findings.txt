# UnityCar · first complete recording

Open [the interactive viewer](Results/index.html) in a local browser or follow each video link below. Read [the conditions](README.md#measurement-contract) before using a result. Both sides are from the reconstructed Mac Player. The original pre-upgrade executable is missing. Current references are on the left. Every candidate has its own timing windows and independent recording.

On this static display, start from 1× Forward with the baked cubemap. If the extra reflection really changes, try an event refresh before a continuous six-face capture. Keep a real-time spot for the sharp roof response. Consider a baked key only when the car and light are fixed and the highlight change is acceptable. Keep the new showroom as a separate art choice. Its FPS increase over the reconstructed original comes mainly from reducing the internal resolution. It costs more than the 1× reference.

CPU percent uses one logical core as 100%. GPU percent is whole-device utilization. Memory is mean sampled RSS in MiB. The machine was shared. OS compression and activity from other jobs varied. The RSS and CPU columns alone cannot establish a change in asset footprint. The recordings use a fixed trajectory. The supplied car never drives out of its parking spot.

[Raw windows and samples](Results/evidence.zip) · [All counters and three individual rounds](Results/measurements.csv) · [Observed states and source hashes](Results/data.json)


## Output and presentation

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Baseline | [current](Results/media/current.mp4) | 308.1 | 4.04 | 48.5 | 98.9 | 5.31 | 456.1 | Preserve this reconstructed baseline for scale and showcase comparisons. The original legacy Player is unavailable. |
| [current](Results/media/current.mp4) | [native](Results/media/native.mp4) | 679.7 | 2.23 | 75.8 | 100.0 | 2.06 | 458.0 | Use 1× as the default trial. The largest single reduction in this small garage comes from shading fewer pixels. Inspect roof edges. |
| [native](Results/media/native.mp4) | [balanced](Results/media/balanced.mp4) | 660.9 | 2.36 | 77.4 | 99.7 | 2.12 | 457.1 | Low GTAO plus shorter distance lost this comparison. Do not assume lower quality improves throughput. |
| [native](Results/media/native.mp4) | [economy](Results/media/economy.mp4) | 871.9 | 2.05 | 81.9 | 99.3 | 1.46 | 457.1 | Use only when the softer outline and lost contact shadow are acceptable. No power reading was taken. |
| [current](Results/media/current.mp4) | [showroom](Results/media/showroom.mp4) | 650.6 | 2.51 | 81.7 | 99.6 | 2.09 | 457.8 | The cool body and warm rim separate the car from the hangar. The darker front wheel and the combined changes need art review. |

## Direct light, shadows and bounce

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [native](Results/media/native.mp4) | [off](Results/media/off.mp4) | 682.6 | 2.28 | 77.5 | 97.2 | 2.01 | 457.8 | The measured ranges overlap. Keep the fixture until another angle confirms it contributes nothing. |
| [native](Results/media/native.mp4) | [key](Results/media/key.mp4) | 620.8 | 2.42 | 88.5 | 99.7 | 2.18 | 461.5 | The new key reveals roof and floor response. Use this separate reference for soft shadows and baking. |
| [key](Results/media/key.mp4) | [bare](Results/media/bare.mp4) | 611.3 | 2.99 | 92.7 | 100.0 | 2.19 | 459.7 | Removing the shadow brightens the ground without a convincing speedup. Keep contact in the hero view. |
| [key](Results/media/key.mp4) | [hard](Results/media/hard.mp4) | 587.6 | 3.09 | 108.9 | 99.9 | 2.13 | 461.8 | Hard edges did not win here. Keep soft shadows if their edge quality is preferred. |
| [key](Results/media/key.mp4) | [budgetShadow](Results/media/budgetShadow.mp4) | 615.9 | 2.45 | 99.5 | 99.8 | 2.15 | 462.2 | Atlas cap alone barely changed throughput. Check tile size under more shadowed lights. |
| [key](Results/media/key.mp4) | [point](Results/media/point.mp4) | 575.0 | 2.96 | 131.2 | 99.6 | 2.05 | 461.9 | The broader pool and extra CPU work make point shadows a poor substitute for this spot. |
| [key](Results/media/key.mp4) | [sun](Results/media/sun.mp4) | 603.6 | 2.76 | 121.6 | 97.1 | 1.91 | 460.7 | A directional source lights the entire set. Use it for a distant source. Keep local ceiling lamps directional within their own cones. |
| [key](Results/media/key.mp4) | [direct](Results/media/direct.mp4) | 613.9 | 2.50 | 135.4 | 97.2 | 1.81 | 262.6 | Without diffuse data the walls collapse to black. Keep a baked or validated dynamic fill. |
| [key](Results/media/key.mp4) | [moving](Results/media/moving.mp4) | 600.2 | 2.52 | 119.8 | 97.4 | 2.10 | 345.1 | The key can move without replacing the fixed environment bounce. Use this as the moving reference. |
| [moving](Results/media/moving.mp4) | [surface](Results/media/surface.mp4) | 390.8 | 3.51 | 81.0 | 99.9 | 4.15 | 498.1 | Real-time GI raises GPU time and the walls get much darker. Reject as a drop-in swap. Check emissive participation and convergence before retuning. |

## Baking and receivers

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [key](Results/media/key.mp4) | [indirect](Results/media/indirect.mp4) | 575.4 | 2.53 | 115.6 | 96.4 | 1.97 | 463.6 | The mixed result retains the real-time key. Use if its stable bounce matters. The slowest round depresses its mean. |
| [key](Results/media/key.mp4) | [static](Results/media/static.mp4) | 698.0 | 2.19 | 94.5 | 99.5 | 1.85 | 455.6 | The fixed car runs faster but loses the strong roof highlight. Require new art approval and never bake a driving car into its parking spot. |
| [indirect](Results/media/indirect.mp4) | [mask](Results/media/mask.mp4) | 656.6 | 2.35 | 81.9 | 99.6 | 2.10 | 462.5 | Mixed shadow masks retain the key and store static occlusion. Review channel overlap and the added mask maps. |
| [mask](Results/media/mask.mp4) | [distance](Results/media/distance.mp4) | 604.2 | 2.65 | 102.0 | 99.5 | 2.15 | 462.5 | Use when near real-time shadows matter. The camera never crosses the far cutoff, so retest that separately. |
| [indirect](Results/media/indirect.mp4) | [unlitProbes](Results/media/unlitProbes.mp4) | 618.9 | 2.49 | 89.5 | 99.8 | 2.19 | 462.7 | The lighter car shows a different ambient fallback. This is only the probe control. |
| [unlitProbes](Results/media/unlitProbes.mp4) | [probes](Results/media/probes.mp4) | 614.1 | 2.50 | 104.6 | 99.4 | 2.10 | 462.5 | Probe sampling changes the body shading at similar cost. Rebuild without a static car for road testing. |

## Rendering paths

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [native](Results/media/native.mp4) | [plus](Results/media/plus.mp4) | 631.1 | 2.61 | 100.5 | 99.7 | 2.12 | 459.6 | This camera has one light. Forward+ adds overhead without a clear coverage benefit. |
| [native](Results/media/native.mp4) | [deferred](Results/media/deferred.mp4) | 628.5 | 2.44 | 88.7 | 99.6 | 2.13 | 459.2 | Deferred adds work for this single-light opaque view. Keep Forward unless other scene requirements justify it. |
| [native](Results/media/native.mp4) | [deferredPlus](Results/media/deferredPlus.mp4) | 582.6 | 2.99 | 104.5 | 99.6 | 2.18 | 462.6 | No advantage on this one-light shot. Recheck when the light distribution changes. |
| [native](Results/media/native.mp4) | [many](Results/media/many.mp4) | 583.5 | 3.16 | 104.2 | 99.7 | 2.00 | 458.3 | This establishes an overlap stress case. Per-object light limits can make the apparent winner render less work. |
| [many](Results/media/many.mp4) | [manyPlus](Results/media/manyPlus.mp4) | 537.5 | 2.96 | 116.9 | 99.8 | 2.57 | 280.2 | Prefer this trial for all overlapping lights. It beats both deferred paths here. Verify visible light coverage before signing off. |
| [many](Results/media/many.mp4) | [manyDeferred](Results/media/manyDeferred.mp4) | 474.6 | 3.19 | 116.2 | 99.9 | 2.88 | 287.3 | The G-buffer path costs more in this view. Test again on opaque-heavy rooms and the target GPU. |
| [many](Results/media/many.mp4) | [manyDeferredPlus](Results/media/manyDeferredPlus.mp4) | 482.0 | 3.24 | 133.6 | 98.0 | 2.82 | 452.1 | Grouped deferred did not beat Forward+ under this light layout. Check pass costs when scenes become denser. |

## Probe capture and projection

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [native](Results/media/native.mp4) | [none](Results/media/none.mp4) | 599.1 | 3.16 | 112.5 | 99.6 | 1.91 | 349.0 | The room reflection disappears from the floor. Keep a local cubemap for this metal display. |
| [native](Results/media/native.mp4) | [custom](Results/media/custom.mp4) | 595.2 | 3.00 | 112.0 | 99.7 | 1.96 | 445.0 | Same image source as the bake. The FPS spread cannot be credited to assigning a custom texture. |
| [native](Results/media/native.mp4) | [smallBox](Results/media/smallBox.mp4) | 588.8 | 3.21 | 115.8 | 99.3 | 1.94 | 457.8 | Shrinking the box loses nearby coverage. Inspect the receiving bounds when transitioning into another room. |
| [native](Results/media/native.mp4) | [noBox](Results/media/noBox.mp4) | 577.0 | 3.33 | 104.1 | 97.2 | 2.04 | 457.6 | Projection changes where highlights fall. Keep it if the walls should stay aligned during motion. |
| [native](Results/media/native.mp4) | [once](Results/media/once.mp4) | 581.5 | 3.41 | 118.7 | 99.7 | 1.92 | 276.7 | Viable for an occasional set change. The initial capture was excluded. Measure that spike before using it during interaction. |
| [native](Results/media/native.mp4) | [each](Results/media/each.mp4) | 77.7 | 14.62 | 62.2 | 95.3 | 12.86 | 293.4 | Every-frame capture is the largest recurring penalty in this set. Reject it for an unchanged room. |
| [each](Results/media/each.mp4) | [sliced](Results/media/sliced.mp4) | 351.4 | 8.84 | 96.6 | 98.5 | 2.90 | 363.2 | Time slicing greatly improves the mean. Its P95 still exceeds that of a baked probe. Check lag on fast motion. |
| [each](Results/media/each.mp4) | [lowProbe](Results/media/lowProbe.mp4) | 88.7 | 12.21 | 73.9 | 95.8 | 11.30 | 218.5 | Fewer texels help less than reducing capture frequency. The six-face submission cost remains. |

## SSR, Volumes and ambient occlusion

| Current | Candidate | FPS | P95 ms | CPU % | GPU % | GPU ms | RSS | Decision for this view |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [native](Results/media/native.mp4) | [short](Results/media/short.mp4) | 437.2 | 3.17 | 118.8 | 99.9 | 3.33 | 270.8 | Try a short trace only for visible dynamic floor detail. Keep the local probe for offscreen content. |
| [short](Results/media/short.mp4) | [long](Results/media/long.mp4) | 381.2 | 3.74 | 114.0 | 99.3 | 3.77 | 203.3 | The longer trace and fade cost more. Use if additional floor coverage survives visual review. |
| [long](Results/media/long.mp4) | [hierarchy](Results/media/hierarchy.mp4) | 375.6 | 3.90 | 121.7 | 99.7 | 3.58 | 185.9 | A different traversal with more steps. No clear win for this garage and the linear distance cap is inactive. |
| [long](Results/media/long.mp4) | [masked](Results/media/masked.mp4) | 373.7 | 3.89 | 112.6 | 99.9 | 3.80 | 225.0 | The local override never contributes. The SSR feature still costs time at zero strength. |
| [masked](Results/media/masked.mp4) | [local](Results/media/local.mp4) | 373.5 | 3.92 | 110.4 | 99.9 | 3.86 | 243.2 | Entering and leaving the box changes strength as expected at nearly identical throughput. Use this for localized blending. |
| [native](Results/media/native.mp4) | [noVolume](Results/media/noVolume.mp4) | 851.8 | 2.23 | 159.5 | 99.4 | 1.51 | 214.1 | Removing the original profile cuts work. Check the bright window and glow before dropping it. |
| [native](Results/media/native.mp4) | [noPost](Results/media/noPost.mp4) | 1018.4 | 1.89 | 161.1 | 98.3 | 1.19 | 272.4 | Disabling post wins throughput but changes the presentation. Isolate individual active effects before shipping. |
| [native](Results/media/native.mp4) | [ssao](Results/media/ssao.mp4) | 618.4 | 2.82 | 141.8 | 99.4 | 1.71 | 250.0 | SSAO reports less GPU time but lower throughput and worse P95. Repeat under steady CPU load. |
| [native](Results/media/native.mp4) | [aoNear](Results/media/aoNear.mp4) | 583.6 | 3.40 | 120.4 | 99.7 | 1.89 | 262.0 | The nearby cutoff changes contact shading. This run provides no frame-rate reason to adopt it. |
| [native](Results/media/native.mp4) | [noAO](Results/media/noAO.mp4) | 746.0 | 2.80 | 118.9 | 99.4 | 1.35 | 281.6 | Mean throughput improves but P95 gets worse. Decide using the wheels, floor and sustained frame pacing. |
