# 2D, 3D and UI effects

## Choose the effect space

Start with the receiving renderer, its camera and what must occlude the effect. A flat-looking game may already have depth. A perspective camera can display a flat billboard. Name the input geometry, motion space, depth evidence, lighting source, user interaction and acceptance view **before** choosing a graph or reusing a donor. Split mixed jobs. A world burst behind a character, a glow on its mesh and a reward frame on the HUD have three different owners.

| Requirement | 2D world | 3D world | UI |
| --- | --- | --- | --- |
| Anchor | Sprite pivot, skeleton attachment or gameplay plane | Mesh, bone or world transform | Resolved control rectangle or an explicitly projected world anchor |
| Motion | In-plane integration, sprite-relative deformation, retained trail samples | XYZ dynamics, perspective and volume, actual contacts | Local units, perimeter distance, state event and a declared clock |
| Visibility | Sorting Layer, order, Sprite Mask, explicit front and rear pieces | Depth-tested geometry, transparent order, intersections | Panel hierarchy, overflow, Canvas sort and mask coverage |
| Light | Chosen 2D lights and optional normal map | Normals, view vector, light, receiving material and shadows | Explicit color and glow in the actual UI path |
| Test | Flip, move, change layer and camera scale | Orbit the camera, cross the object and move a light | Resize, clip, scroll, click, hide and recycle |

For linked work [look up the mechanism](effect-cases.md#select-a-case-for-each-job) within the selected space. Reuse compatible geometry, timing or controls independently. If there is no suitable case, build with the appropriate domain Skill. Report which cues are exact, which are approximations and what additional information a missing cue requires.

## Classify an effect by motion

Name the player cue, what stays fixed and what changes relative to it. Match each requested behavior below, even when the request calls the whole thing “VFX”. Use only the rows the brief needs. Assign the mounted host first, then one clock and one visible test per moving part. Start with the smallest legible result and add a secondary response only when it conveys information or is part of the requested look.

| What the viewer follows | Owner and method | Acceptance at play size |
| --- | --- | --- |
| A fixed silhouette with changing tint, glow or reveal | [Shader surface](../../unity-shader-skill/references/materials.md#build-from-the-renderer) | Hold the surface still. Check coverage and preserve the subject. |
| An object changing pose, orientation or scale about its own pivot | [Animation curves](../../unity-animation-skill/references/motion-curves.md#design-and-inspect-each-channel) | Follow the pivot and a second landmark through anticipation and recovery. |
| A glint, warning or progress front on a control boundary | [UI frame](../../unity-ui-skill/references/frame-effects.md#choose-a-ui-response) | A sweep follows the perimeter. Progress follows the real state, including a pause. |
| Persistent symbols orbiting a fixed icon | [Icon halo](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon) | Track each glyph center around the icon. Keep count, spacing and orientation legible. |
| A crest or filament travelling through a band | [Halo flow](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon) or [material transport](../../unity-shader-skill/references/materials.md#reveal-a-surface-from-a-contact) | Lock the geometry. Track a crest past two marks and an inner current past the crest. |
| Sparks, fragments or trails that leave a source | [VFX simulation](../../unity-vfx-skill/references/particles.md#build-from-a-gameplay-event) | Stop the source. Released pieces coast and retire. Verify a clean second trigger. |
| A body responding to pressure, gravity or contact | [Physical drivers](../../unity-vfx-skill/references/natural-motion.md#choose-the-driver-before-building) and [water simulation](fluid-mixer.md#choose-the-water-simulation) | Remove the cause, change the contact point and measure the delayed response. |
| A composite event with several stages or depth changes | [Effects lifecycle](staged-effects.md#native-lifecycle) and [space comparison](#compare-one-orbit-in-both-spaces) | Observe the true release, occlusion, interruption and tail on one instance. |

For example, musical notes circling a button with a flowing halo combine orbit and material transport. Preserve the original button, input bounds and icon. A rotating image locks the currents to the notes. A perimeter gleam has no persistent glyphs. A uniform ring spinning about its center has no visible landmark. Reject those substitutions by freezing each driver independently. For an orbit behind a world object, check depth or explicit front and rear pieces in its own space.

## Translate the same request across spaces

| Request | 2D world | 3D world | UI control |
| --- | --- | --- | --- |
| Fire | Advect a planar heat field. Preserve upward motion when art flips. Layer embers across the silhouette. | Let buoyant velocity, depth, obstacles and wind change the volume. Inspect side and rear views. | Inject along a padded rim, preserve the label and cool the field when released. |
| Frost | Spread an arrival mask over sprite coverage and branch at the boundary. | Propagate over connected surface points. Handle UV seams, normals and protruding crystal geometry. | Use several perimeter fronts, hold the locked edge and thaw on state release. |
| Lightning | Grow connected branches on the gameplay plane. Keep endpoints attached during a flip. | Bind spatial targets. Test line-of-sight, contact depth, forks and ribbon orientation during camera rotation. | Wrap around rounded corners and keep each strike stable until decay. |
| Water | Match a side or overhead simulation to the actual boundary. Use height, flow or free particles as required. | Use surface state in world units, volume for overturning flow, actual scene intersections and a moving view. | For a fill indicator clip a meniscus to the real value. Use evolving fluid state if the brief requires responsive slosh. |
| Feather | Model air-relative drag, angular lag and changing projected width. | Let orientation change projected area, show both faces and bend the mesh under air load. | Keep drift inside its allowed region, disable picking and clear it on dismissal. |
| Trail | Retain earlier positions and tangent on the plane. Split at defined crossings. | Retain XYZ and a stable cross-section. Verify with the camera behind and beside the path. | Follow perimeter length through all four arcs. Test the wrap at multiple aspect ratios. |
| Charge or cooldown | Use a world marker in the correct sorting group. | Place a decal or mesh on the actual surface and inspect occlusion from above and below. | Respect the real progress fraction and animate the decorative end independently. |

Separate the claim about the representation from the claim about the look. Replacing a volumetric image with front and rear layers can fit a locked camera. State the camera constraint and show how it behaves at the limits of the approved view.

## Author 2D world effects

Use two spatial axes and specify which one carries gravity. Bind spawn locations to the sprite pivot, facing, actual scale and plane. Keep released particles in world space where appropriate. [Use the receiving sprite material](sprite-lit-graphs.md#start-with-the-renderer) and [choose the particle driver](../../unity-vfx-skill/references/natural-motion.md#choose-the-driver-before-building). Compare the active sorting group with other scene layers.

For an orbit in one locked view, split the path at the crossings and draw a rear ribbon below the sprite and a front ribbon above it. Share time, seed, width and tangent at the seam. A single overlay draws the entire orbit in front. A normal map can suggest relief and separate layers can suggest parallax. A single flat view supplies no hidden back face, metric thickness or depth for a new viewpoint.

For side-view water, evolve state on the selected plane and test inlet, boundary and return. Use a height field for a surface that has one height per location. A breaking crest wrapping over an air pocket needs a representation that supports more than one interface there. Follow [water simulation selection](fluid-mixer.md#choose-the-water-simulation). For a 2D fire, keep buoyancy along the chosen up axis through a sprite flip.

## Author 3D world effects

If the request requires a changing viewpoint, a strand threading through a mesh, true self-occlusion, object-dependent perspective, contact on a curved surface or an actual moving shadow, supply the necessary geometry, depth or volume. Use [the mesh material route](../../unity-shader-skill/references/materials.md#author-a-3d-mesh-material) with [spatial particle motion](../../unity-vfx-skill/references/particles.md#choose-simulation-space). Keep world forces independent of the camera. Use the same simulation when orbiting the camera.

For a wrapping aura, place points on a spatial curve. Give it radius, depth, tangent, width and a moving head. Use depth-tested geometry against opaque receivers. Verify occlusion on both sides and check transparent sorting separately. For a shell, check thickness and normals from grazing angles. A camera-facing glow can support a spark. It cannot establish a solid rear surface or a different silhouette at every view. For floating smoke, distinguish advected tracers from an evolving volume that can respond to obstacles.

## Compose UI effects

[Classify the visible motion](#classify-an-effect-by-motion). Use the [icon halo](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon) when persistent marks circle a fixed control and the material flows separately.

Start with [the mounted control](../../unity-ui-skill/references/frame-effects.md#attach-a-frame-to-a-control). Route [the motion](../../unity-vfx-skill/references/natural-motion.md#drive-a-ui-border) separately from [material coverage](../../unity-shader-skill/references/materials.md#shade-a-ui-frame). A floating world label can be projected into UI. Update its anchor, off-screen handling and occlusion explicitly. For a rotatable model inside a shop card, render the 3D model and its depth effects with a dedicated camera, then composite that texture within the UI clip. Keep the button's frame and input in UI space.

## Compare one orbit in both spaces

[Open the annotated animation](https://github.com/qinbatista/qin-unity-skills/tree/master/examples/element-frames). The [WorldComparison component](../assets/WorldSpace/WorldComparison.cs) uses a fixed orthographic camera for both sides. The left gem and ring lie on a plane. Its [ribbon](../assets/WorldSpace/Resources/QinSpaces/Ribbon.shader) draws on top. At right the [closed gem](../assets/WorldSpace/Resources/QinSpaces/Gem.shader) rotates and writes depth. The ring follows the same projected path with varying Z and tests depth. At 1 s the head passes behind the gem. At 3 s both heads pass in front.

Copy the entire WorldSpace folder into Assets in a blank Built-in project and choose **Tools → Qin → Set up 2D and 3D comparison** in an empty scene. Use a 2∶1 Game view. Enter Play Mode, enable Scrub and compare Seconds 1 and 3. Toggle Hide Gems and Hide Orbits at each mark. The [shared UI and space replay](../../unity-ui-skill/references/frame-effects.md#replay-the-frame-gallery) checks the same patches with these controls.

When describing the [earlier studies](../../unity-vfx-skill/references/natural-motion.md#replay-five-motion-examples), name the actual representation. Water has a 2D height and velocity grid with a perspective surface and ballistic drops. The feather combines planar flight with spatial barb geometry. The stream uses 3D tracers. The lightning channels are projected against a staged background. The matched fountain follows an image-plane fit. Treat those views as motion references. New camera angles and scene occluders need their own evidence.
