using UnityEngine;

namespace Qin.NaturalMotion
{
    [RequireComponent(typeof(Camera))]
    public sealed class NaturalMotionPlayer : MonoBehaviour
    {
        public Subject subject;
        public int seed = 37;
        public Layers layers = Layers.All;
        public bool control;
        public bool loop = true;
        [Range(.05f, 2)] public float speed = 1;
        public bool scrub;
        [Range(0, 1)] public float position;
        MotionScene scene;
        double elapsed;
        Subject playing;
        int currentSeed;

        public void Replay()
        {
            scene?.Dispose();
            playing = subject;
            currentSeed = seed;
            scene = MotionScene.Create(subject, seed, control);
            elapsed = 0;
        }

        void OnDisable()
        {
            scene?.Dispose();
            scene = null;
        }

        void Update()
        {
            if (scene == null || subject != playing || currentSeed != seed || control != scene.Control) Replay();
            if (scrub)
            {
                float requested = Mathf.Clamp01(position) * scene.Duration;
                if (requested < elapsed) Replay();
                elapsed = requested;
            }
            else elapsed += Time.deltaTime * speed;
            if (elapsed >= scene.Duration && loop && !scrub)
            {
                double leftover = elapsed % scene.Duration;
                Replay();
                elapsed = leftover;
            }
            int target = Mathf.Min((int)(elapsed * MotionScene.Rate), Mathf.RoundToInt(scene.Duration * MotionScene.Rate));
            while (scene.Tick < target) scene.Advance();
        }

        void OnRenderImage(RenderTexture source, RenderTexture destination)
        {
            if (scene == null) Graphics.Blit(source, destination);
            else scene.Draw(destination, layers);
        }
    }
}
