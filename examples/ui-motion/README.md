# Nine UI effects

[Download the nine controls in landscape](https://qinbatista.github.io/qin-unity-skills/videos/motion.mp4) · [Portrait](https://qinbatista.github.io/qin-unity-skills/videos/motion-portrait.mp4) · [Individual effects and editable projects](https://qinbatista.github.io/qin-unity-skills/videos/)
[Download the editable Unity project](UIMotion.zip) · [Bind an individual effect](../../unity-ui-skill/references/ui-motion.md#bind-a-motion-tile) · [Read the measurements](Verification.json)

Unzip the folder, open it in Unity 6000.7.0f1 and play **Assets/UI Motion.unity**. The gallery cycles every four seconds. Select a group to stay on it. Tap a control to restart just that effect. Use the MotionGallery Inspector for the seed, speed, scrub time, accents, opacity and fill override.

## Touch

![A pressed switch sends out rings, a heart pops and a latch swings open](Touch.webp)

## Rewards

![Coins fly to a local wallet, a moonlit card turns over and a winged badge gains stars](Rewards.webp)

## Meters

![A delayed damage bar, a sloshing orb and a segmented charge indicator](Meters.webp)

The animations here sample the Unity captures at 24 Hz. Two fresh Built-in projects captured identical raw sequences at 60 Hz on Metal. Each recorded 720 landscape frames and checked 24 pointer activations across both orientations. With `--portrait`, both also recorded 720 matching portrait frames. All nine passed motion, secondary detail, opacity and seek checks. Five sampled levels increased visible meter coverage. The result applies to this preview, with simulated values and a fixed camera-free UI presentation. See the [replay procedure and screen record](../../unity-ui-skill/references/ui-motion.md#replay-the-ui-motion-gallery).
