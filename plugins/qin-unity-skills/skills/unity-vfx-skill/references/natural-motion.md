# Natural motion for Unity VFX

## Choose the driver before building

Follow [one subject](../../unity-effects-skill/SKILL.md#scope-one-subject) from cause to last visible trace. Observe its closest natural analogue at normal speed and in slow motion. Mark direction, time to peak, curvature, where matter gathers, what bends, what stops first and what persists. For a stylized effect, write down which time or distance scale changes and preserve the causal order. In linked projects [look for a matching mechanism](../../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) for each part. Use the working parts of a suitable example. When the library lacks one, implement that part here.

**Choose a driver for each part.** A single splash can need three different models. A drop accelerates under gravity, water transports a disturbance and suspended light follows a field. A facing quad can shade a small constituent. Moving, scaling, warping or playing back a single picture of the finished effect cannot supply its motion or changing silhouette.

| Visible cause | What to implement | What should change when the cause is removed |
| --- | --- | --- |
| Fluid | Evolve physical state over time. For small free-surface disturbances, store height and velocity, inject at contact, propagate, damp and handle boundaries. Use [the fluid selection rules](../../unity-effects-skill/references/fluid-mixer.md#choose-the-water-simulation) for transport, fill, outflow, moving walls, overturned surfaces or free spray. Derive shading from the result. | Suppress the impulse or inlet while keeping lighting active. Check arrival times at spaced probes, displacement and settling. A scrolling normal or expanding ring cannot pass this test. |
| Gravity | Use a gravity vector in the chosen space. Integrate acceleration, drag and velocity with a fixed step or use the closed-form trajectory where valid. Change direction or transfer momentum at actual contact. | Set gravity to zero with wind, seed and release velocity fixed. Measure height, apex, speed or landing time. Check for double gravity from inherited forces. |
| Gravity-free motion | Explicitly exclude gravity and inherited downward acceleration. Supply a positive cause such as a spatial vector field, attraction, pressure or electrical propagation. | Disable just that field term. A drifting tracer should lose its turn while retaining feed. A fixed world axis should stay fixed. |
| Streamlines and trails | Seed a distribution across the cross-section. Integrate velocity at each position and time. Store past points in the correct space, maintain tangent and width through bends, taper by age and drain the history after cutoff. | Remove curl while retaining advection. Track a tracer and its older samples through a bend. A moving emitter must leave its past positions behind for a world-space trail. |
| Feather | Combine downward weight with air-relative drag, projected area, wind, angular inertia and a flexible shaft. Stagger pitch, roll, tip bend and fine barb response. Let the projected width change as the feather turns. | Compare center height with and without weight. Follow tip relative to shaft through the reversal. The lightest parts should lag and recover. |
| Lightning | Grow a stepped leader toward contact. Seed a connected branching channel at multiple scales. Send a faster return stroke back along the connected path. Let weaker branches decay, reuse the channel for a restrike and regenerate on a new event. | Suppress the return with the leader intact. Check the advancing end and branch roots, then vary seed. Independent full-path noise every frame causes teleporting. |

## Build and merge in stages

Write a short plan **before authoring**. Give each job a source, distribution, driver, space, timing, visible landmark, dependency, solo check and removal check. Record the target camera, units, seed, capacity and end condition. Make and review the [whole motion study](../../unity-effects-skill/references/staged-effects.md#review-the-full-motion-study) before implementing. Keep one clock for related events.

1. **Distribution.** Display birth positions, spread, direction, density, time offsets and lifetimes in isolation. Confirm the volume, gaps and scale against the subject. Seed variation once per event or element.
2. **Primary motion.** Use neutral output to inspect forces, deformation, acceleration, contact, constraints and decay. Check the driver with its control before dressing the effect.
3. **Secondary motion.** Build one dependent job at a time. Feed real contact points into spray and ripples, previous samples into trails and parent vertices into forks. Check attachment, lag, stop and tail with each layer alone.
4. **Surface and light.** Bind live state such as slope, tangent, pressure, phase or age to [Unity Shader](../../unity-shader-skill/SKILL.md#choose-an-operation). Verify shape and coverage before emission, bloom and environmental response. Inspect sorting, clipping and overdraw.
5. **Composition.** Combine in dependency order. At identical ticks inspect each layer alone, the full result with it removed and the full result. Resolve missing, doubled or hidden contributions at their source. Replay the whole interval at speed and in slow motion, including stop, retrigger and the next seed. Use the [production graph route](particles.md#design-one-vfx-graph) for game particles and [shared verification](../../unity-effects-skill/SKILL.md#verify-the-native-result) for the composite.

For a droplet, first verify its descending center. Inject a single pressure impulse into the water on contact. Add offset lip impulses and rebound. Launch spray from the lip and reinject each landing once. Only then use surface gradients for normals, reflection and highlights. Test the same drop with the pressure inputs muted.

## Enforce nonlinear motion throughout

**Every moving channel needs a cause-specific nonlinear response.** Check position, speed along a curve, rotation, scale on each axis, width, roll, deformation, trail length, UV flow, brightness and opacity. Include growth, sustain, shrinking and recovery. Reject constant-speed translation on a curved path, linear size ramps, abrupt starts or stops, and one identical ease applied to every layer.

- Keep the simulation clock uniform. Use force integration for flight and drag, a damped response for recovery, and advect tracers in a changing field. Preserve a physical collision or a quick electrical attack. Never ease simulation time a second time to disguise the wrong force.
- For an authored envelope normalize the phase with `u = saturate((t - onset) / duration)`. A smooth growth can use `s = u²(3 - 2u)`. Drive radius from pressure, projected orientation or age. Use a separate decay duration and response for contraction. Match value and velocity at joins unless an identified impulse changes velocity. Offset dependent jobs from the event.
- Inspect equal-time samples and the adjacent frames around onset, peak, turning points, contact, stop and loop seams. Compare signed steps, speed along the path and local shape relative to the parent. Check for constant increments, a single-frame jump, tip flips, stuttering, clipped tails or a static shape under moving light. Correct the responsible force, lifetime, sampling or curve and replay.
- Save a time sequence through entry, peak and release from two independent native runs. Compare the same seed, a changed seed and a single-driver control. Verify the landmark and the expected direction of change, in addition to the pixel differences. One still, the study GIF alone or an aggregate pixel score cannot establish motion.

## Living trees and grounded vegetation

Start with one frame of the actual walk and a short pan. Mark the supporting wood, open sky, tread, planted sole and nearest occluder. Search the effect catalog by **motion** first, for example `hinged canopy`, `petal release`, `grass wind` or `foot pressure`. Compare the still for silhouette, the video for timing and the original for parent scale, instance overrides, space and output. Record the useful mechanism and the gap. Use approved art and the receiving camera to size the effect.

### Build from the support outward

| Part | Construction | Fast way to catch a false result |
| --- | --- | --- |
| Wood and crown | Keep the trunk and branches. Restrict sites to the boughs of this particular painting. A site owns a hinged spray, the spray owns several flowers, and each flower owns a centre and independently turning petals. For foliage, give each leaf a hinge on the shoot. Stable IDs can share one graph. | Hide the live crown. A second copy of the replaced foliage reveals baked paint. Check the empty spaces against the sky, especially at either pan limit. Mark retained distant foliage separately. |
| Depth and species | Stagger small rear groups, a fuller middle and fewer larger tips. Vary orientation, density and value by whole group. Preserve branch openings. Separate blossom growth, leaf growth, tint and release. | Thin one tier, then turn off one flower. Neighbours retain their positions. A blossom-only tree stays free of substitute leaves during growth and fall. |
| Walkable bank | Preserve terrain and collision. Sample the actual support at each root. A row carries separate grass and flower draws, with independently seeded plants. Stem and bloom share the same bent tip. Use the output shader for blade taper, veins, translucency and local colour. | Walk over a crest and a hollow. A drifting heel means the contact row has the wrong travel. A bright slit or dark trench calls for more overlap between adjacent root and tip ranges at maximum bend. |
| Perspective and cover | Arrange plants in depth lanes with irregular boundaries. Nearer heads grow progressively larger and cross the screen faster. Keep contact art at world speed. Tune the cover line as a fraction of measured standing height above the soles. | Reveal one plane at a time during the same run. Count distinct measured travel ratios. Separate flower and grass draws can share a plane. Compare the actor with and without the tread at the same stride. |
| Wind and contact | Sample one signed wind field in world space. Bend from fixed roots. Offset response by height, stiffness and phase. Apply local pressure only near the foot. | Pause the camera, stop the wind, then reverse it. Plants recover without sliding. A passing character bends nearby stems while distant plants keep their own rhythm. |
| Detachment and rest | At release capture the current hinge pose in the receiving frame. Integrate drift, drag, gravity and tumble. On **first** terrain contact hand the same piece to a bounded ground draw behind the contact grass. Freeze pose, pigment and transparent order until replacement. | Shed, request regrowth mid-fall, pan away and return. Compare isolated ground pixels from the same camera pose. The old landing must survive a moving or recoloured crown. State which restart clears it. |

Budget by live slots, rejected sites, overdraw and update cost. Reuse the graph and immutable site data. Avoid one GameObject or one update loop per blade. Trace one site through three fresh native plays with the same seed and camera. Save the solo draw, its omission and the composite at the same tick. A row count, a nonzero particle count or a still alone cannot establish contact or motion. Keep the game's precise layer names, speeds, art IDs, silhouette targets and test entry points in its scene workflow.

## Cherry tree with persistent petals

A side-view cherry tree grew leaves, opened blossoms and shed them on command. When the player walked away, the tree scrolled more slowly than the path. Resting petals followed the branches. Even after changing their parent, overlapping petals flickered as the camera moved.

### Separate the tree from its litter

The wood stayed on the original renderer. A placement mask selected twig sites from a 128 × 72 grid. Each accepted site held a hinged leaf and a bud with five individually moving petals. Each of two VFX Graph draws reserved 55,296 slots, including rejected sites with zero area. Both used the same ID map and clock. This fixed budget traded memory for predictable reuse.

A gust bent adjacent twigs in sequence. Each released petal started at its current pose. Drag limited its descent and its projected width changed as it rolled. Leaves and blossoms had independent growth, tint and release controls. A new growth request waited for the current fall to finish.

At first contact, the ground draw converted the landing into the path's local space and captured position, axes, size, opacity and pigment. The crown stopped drawing that piece. The ground kept its last sample for that ID until another landing or an effect restart. Stable submission order replaced camera-distance sorting for this flat transparent field. Changing the crown tint then left the resting petals alone.

### Reproduce the camera failure

1. Use a fixed landscape camera for comparison and a moving gameplay camera for the walk. Give the trunk and path different parallax rates. Place overlapping petals over contrasting grass.
2. Stop new arrivals after a breeze. Compare the resting layer immediately and three seconds later. Then shed the entire crown. Hide only the resting draw to check where its contribution appears.
3. Sample the ground from the same comparison pose while the player leaves, returns and regrows a different color. Changing either the local frame or the transparent sort order can disturb the comparison.

In two independent 1280 × 720 Play runs, hiding the ground draw changed more than 61,000 grass pixels and zero sky pixels. Within each run, the isolated resting images were byte-identical after the walk and recolor. These counts describe one framing. For a different tree, compare its own before and after views. This case keeps one landing per ID for the lifetime of the effect and does not save litter across scene loads.

## Drive a UI border

When marks need to stay visible and orbit a fixed icon, use [the icon halo](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon). Track each glyph center and the travelling crest separately. Use a particle lifetime only for marks actually released from the path.

Start with the [actual UI control](../../unity-ui-skill/references/frame-effects.md#attach-a-frame-to-a-control). Use local shape coordinates, a stable per-instance seed and a clock supplied by the UI state owner. Keep the center clear and layer all motion behind the icon and caption. Separate shape, moving detail and light. Toggle each contribution, resize, inspect the corners and test with the driving signal removed.

| Intent | Motion and independent control |
| --- | --- |
| Burning | Inject heat at multiple sites on the rim. Advect and cool the previous field, add rising curl, elongate tips and accelerate individual sparks. Disable heat injection and transport to isolate the base edge. The plume stays screen-up on a stationary button. A rotated control needs an up vector transformed into local coordinates. |
| Frozen or locked | Stagger nucleation by distance from corners, branch along each parent crystal and build local frost coverage. Keep changes in highlights subordinate to the stable frozen shape. Thaw when the state releases. Remove growth while retaining the frame. |
| Electric | Seed a continuous channel along rounded perimeter distance. Reveal it quickly, connect smaller branches and reuse the path for a weaker pulse. Retire before reseeding. Keep the moving highlight off the text. Suppress discharge and check the residual outline. |
| Rarity or focus | Accelerate a soft glint into the turn, then recover smoothly. Run two opposed highlights around a continuous path. Test the wrap and motion-off state. |
| Cooldown or loading | Bind the true remaining fraction directly. Animate the tip and glow independently. The demo drives a nonlinear recharge. A game timer or server value retains its exact meaning. Test 0%, the seam, halfway and 100%. |
| Danger | Use a pair of unequal pulses with a soft expansion and recovery constrained to the rim. Retain an explicit icon or label when motion is reduced. Stop on recovery and verify no pulse survives recycling. |

For a resource pickup, button press or temporary status, feed one state transition to the UI. An effect completing does not grant the reward, unlock a button or change authoritative time. Use [the shader coverage rules](../../unity-shader-skill/references/materials.md#shade-a-ui-frame) and [replay the actual control](../../unity-ui-skill/references/frame-effects.md#replay-the-frame-gallery).

## Recover motion from video

1. Inspect the supplied clip first. Identify cuts, camera movement, repeated frames, slow motion, the event clock, the primary silhouette and any occluded phases. Record presentation timestamps and the first and last visible samples. If a clip is missing, an explicitly named available example can demonstrate the method. Reserve claims about the requested clip until it can be inspected.
2. Choose a fixed landmark, a common crop with a uniform scale, and the features that define the effect. For spray, record the aperture, fan width, median height, top edge, bead aspect, rate, visible area and extinction. For flutter, follow the center, shaft, tip and projected area. For lightning, follow tip arrival, branch points, return direction and luminance. Separate camera motion, exposure and background. Keep uncertain depth and off-screen events explicit.
3. Fit a mechanism to multiple times. For a fixed camera with downward image y, an airborne point can follow `x = x0 + vx t`, `y = y0 - vy t + g t² / 2`, with `t` measured from that point's release. Estimate the shared acceleration from curvature, then each release, velocity and taper. A world scale derived by assuming Earth gravity is a modeling choice. If drag or lift explains residuals, test that term. A fluid front requires an evolving fluid model. Never turn measured screen centers into a sequence of pasted frames.
4. Rebuild with independent state and geometry. First compare the matching isolated body, then restore secondary jobs and compare the complete gesture. [Register source and native evidence](../../unity-effects-skill/references/rendering-and-verification.md#compare-the-native-effect-with-the-original) at each corresponding event. Inspect onset, peak, release, color, contour, timing and failure frames. Repeat at normal speed and slowed down. Keep the source cadence and disclose any interpolation. Changed seeds should vary permitted details without moving the anchor or breaking the motion.
5. Report reference fidelity separately from repeatability. Show source and reconstruction together with a common clock, target tolerances and remaining differences. A fitted clip only tests that example. For a generalization claim, reserve another clip, shot or event outside the fit.

The [measured fountain comparison](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/natural-motion) uses a 0.30 s pulse from an existing VFX Graph recording. The [comparison script](../scripts/compare_fountain.py) is specific to that file, crop, foreground threshold and clock. With NumPy and FFmpeg installed, run it on the original file and the completed replay directory. It checks the isolated droplets against the video independently of the full scene's extra light, spray and water surface.

## Replay five motion examples

Watch the [five annotated animations and their measurements](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/natural-motion). Lightning contains two brief flashes. These are executable motion references for an isolated Built-in project. The runtime builds fields and dynamic geometry and shades them directly. For delivery to a game translate the tested mechanism into its own renderer, graph and lifecycle. These examples supply no serialized gameplay graph.

For interactive inspection, copy the entire [NaturalMotion folder containing the player](../assets/NaturalMotion/NaturalMotionPlayer.cs) into an empty Built-in project's Assets. Keep its Resources and Editor subdirectories together. Select **Tools → Qin → Set up motion preview**, enter Play Mode at 16∶9 and change **Subject**. Set **Speed** for slow motion or enable **Scrub** and drag **Position**. Change **Layers** to inspect Body, Detail and Light alone or in combination. Toggle **Control** to remove the key driver or change **Seed** to replay. The camera presents a full-screen study.

For a reproducible check, use a graphics-enabled Editor with the Image Conversion module, Python and Pillow. Inside the project's allocated Unity task workspace, run [replay_motion.py](../scripts/replay_motion.py) with a fresh direct child of `UNITY_TASK_RUN` as its argument. From a shell already under the workspace's `exec` with `PACK` pointing at the installed pack root, run

```sh
qin-python -B "$PACK/unity-vfx-skill/scripts/replay_motion.py" "$UNITY_TASK_RUN/motion" --play-mode
```

The optional `--play-mode` adds a third project with Unity Test Framework 1.8.0. The [camera tests](../scripts/PreviewTest.cs) exercise layer selection, driver removal, backward scrubbing and reactivation in Play Mode.

The [study generator](../scripts/motion_study.py) checks two decoded timelines per subject. The launcher creates two fresh projects, records 60 samples per second from a 120 Hz clock and [checks the recordings](../scripts/motion_checks.py). Inspect `verification.json`, `first/output/<Subject>/trace.csv`, the registered layer PNGs and both raw movies before cleanup. Each `frames.rgb` is bottom-up RGB24. Use the reported width and height and a vertical flip. Allow about 8 GB for both sets of raw frames at 1280 × 720 plus Editor caches. Exact replay hashes compare fresh runs on the same device and configuration. Evaluate runtime cost separately on the receiving device.

| Subject | Body, detail and light | Driver control | Measurements |
| --- | --- | --- | --- |
| Water | Drop and height field, ballistic spray, reflected light | Mute pressure injections | Initial acceleration, field at four radii, landings and decay |
| Feather | Vane, shaft and down, light shafts and dust | Remove gravity | Center, pitch, roll, lateral reversals and control height |
| Stream | Two advected bundles, short sparks, haze and glow | Remove twist | First tracer in three dimensions, forward speed, live count and drain |
| Lightning | Main channel, forks, cloud and lake illumination | Remove return stroke | Leader progress, pulse timing, channel count and ground coordinate |
| Fountain | 21 fitted trajectories per pulse, fine spray and landing flecks, surface response | Remove gravitational acceleration | Trajectory height, fan width, population, contact count and isolated video samples |

For each later case, keep the source eligibility and asset lookup in the linked catalog. [Promote only the verified mechanism](../../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook) with its inputs, driver control, timing and limitations. Add the new subject, study and mechanism check together when extending these replays.
