using System;
using System.Linq;
using System.Reflection;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using SSR = UnityEngine.Rendering.Universal.ScreenSpaceReflectionVolumeSettings;
using Object = UnityEngine.Object;

public sealed class CarRig
{
    public readonly Camera Camera;
    public readonly Light Key;
    public readonly ReflectionProbe Probe;
    public readonly UniversalAdditionalCameraData Data;
    public readonly UniversalRenderPipelineAsset Pipeline;
    public readonly RenderTexture Target;
    public readonly Vector3 Start;
    public readonly Quaternion Aim;
    public readonly string Id;
    public readonly int Slot;
    readonly Vector3 lightStart;
    readonly Volume mainVolume;
    readonly Vector3 anchor;

    public static int SceneFor(string id)
    {
        switch (id)
        {
            case "indirect": case "probes": case "unlitProbes": return 1;
            case "mask": case "distance": return 2;
            case "static": return 3;
            case "sun": case "budgetShadow": case "bare": case "key": case "hard": case "point": case "moving": case "direct": case "surface": return 4;
            default: return 0;
        }
    }

    public CarRig(string id)
    {
        Id = id;
        Camera = Camera.main;
        Data = Camera.GetUniversalAdditionalCameraData();
        Start = Camera.transform.position;
        Aim = Camera.transform.rotation;
        Target = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        Camera.targetTexture = Target;
        Pipeline = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
        Key = GameObject.Find("TopLight1").GetComponent<Light>();
        lightStart = Key.transform.position;
        Probe = GameObject.Find("Reflection Probe").GetComponent<ReflectionProbe>();
        mainVolume = GameObject.Find("Global Volume").GetComponent<Volume>();
        var car = GameObject.Find("Car");
        var meshes = car.GetComponentsInChildren<MeshRenderer>();
        Bounds box = meshes[0].bounds;
        foreach (var r in meshes) box.Encapsulate(r.bounds);
        anchor = box.center;
        if (id != "current") Pipeline.renderScale = 1;
        if (id == "economy") Pipeline.renderScale = 0.8f;
        QualitySettings.shadowmaskMode = id == "mask" ? ShadowmaskMode.Shadowmask : ShadowmaskMode.DistanceShadowmask;
        QualitySettings.realtimeReflectionProbes = true;
        Slot = id switch {
            "plus" or "manyPlus" => 1,
            "deferred" or "manyDeferred" => 2,
            "deferredPlus" or "manyDeferredPlus" => 3,
            "short" or "long" or "hierarchy" or "local" or "masked" => 4,
            "surface" => 5,
            "noAO" or "economy" => 6,
            _ => 0
        };
        Data.SetRenderer(Slot);
        if (id.StartsWith("many", StringComparison.Ordinal)) AddLights(12);
        if (id == "off") Key.enabled = false;
        if (id == "bare") Key.shadows = LightShadows.None;
        if (id == "sun")
        {
            Key.type = LightType.Directional;
            Pipeline.shadowCascadeCount = 1;
            Pipeline.mainLightShadowmapResolution = 1024;
            Key.intensity = 1.3f;
        }
        if (id == "budgetShadow") Pipeline.additionalLightsShadowmapResolution = 1024;
        if (id == "moving" || id == "surface")
        {
            // Surface Cache captures the environment without a sun. Avoid mixing SIMPLE and NONE on the legacy sky.
            RenderSettings.skybox = null;
            Camera.clearFlags = CameraClearFlags.SolidColor;
        }
        if (id == "hard") Key.shadows = LightShadows.Hard;
        if (id == "point") Key.type = LightType.Point;
        if (id == "direct")
        {
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None))
            {
                r.lightmapIndex = -1;
                r.lightProbeUsage = LightProbeUsage.Off;
            }
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = Color.black;
        }
        if (id == "probes" || id == "unlitProbes")
        {
            foreach (var r in meshes)
            {
                r.lightmapIndex = -1;
                r.lightProbeUsage = id == "probes" ? LightProbeUsage.BlendProbes : LightProbeUsage.Off;
            }
        }
        if (id == "none") Probe.enabled = false;
        if (id == "smallBox") Probe.size = Vector3.one;
        if (id == "noBox") Probe.boxProjection = false;
        if (id == "custom")
        {
            var cubemap = Probe.bakedTexture;
            Probe.mode = ReflectionProbeMode.Custom;
            Probe.customBakedTexture = cubemap;
        }
        if (id == "once" || id == "sliced" || id == "each" || id == "lowProbe")
        {
            Probe.mode = ReflectionProbeMode.Realtime;
            Probe.resolution = id == "lowProbe" ? 64 : 128;
            Probe.timeSlicingMode = id == "sliced" ? ReflectionProbeTimeSlicingMode.IndividualFaces : ReflectionProbeTimeSlicingMode.NoTimeSlicing;
            Probe.refreshMode = id == "once" ? ReflectionProbeRefreshMode.ViaScripting : ReflectionProbeRefreshMode.EveryFrame;
            if (id == "once") Probe.RenderProbe();
        }
        if (id == "noVolume") mainVolume.enabled = false;
        if (id == "noPost") Data.renderPostProcessing = false;
        if (Slot == 4)
        {
            var ssr = NewVolume("SSR", false).Add<SSR>(true);
            ssr.mode.Override(SSR.ReflectionMode.OpaquesOnly);
            ssr.resolution.Override(SSR.Resolution.Half);
            ssr.marchingMethod.Override(id == "hierarchy" ? SSR.MarchingMethod.Hierarchical : SSR.MarchingMethod.Linear);
            ssr.maxRaySteps.Override(id == "hierarchy" ? 64 : 32);
            ssr.maxRayLength.Override(id == "short" ? 4 : 12);
            ssr.rayLengthFade.Override(id == "short" ? 0.5f : 2f);
            if (id == "local" || id == "masked")
            {
                // Only the added Local Volume is on layer 8. Keep the scene's original overrides intact.
                ssr.reflectionStrength.Override(0);
                var local = NewVolume("Room", true).Add<SSR>();
                local.reflectionStrength.Override(1);
                Data.volumeLayerMask = id == "masked" ? 1 : (1 | (1 << 8));
                Physics.SyncTransforms();
            }
        }
        if (Slot == 5)
        {
            var gi = NewVolume("Bounce",false).Add<SurfaceCacheGIVolumeOverride>();
            gi.enabled.Override(true);
            gi.volumeSize.Override(22);
            gi.intensity.Override(1);
        }
        if (id == "ssao" || id == "aoNear" || id == "balanced" || id == "showroom")
        {
            var p = NewVolume("Finish",false);
            var ao = p.Add<ScreenSpaceAmbientOcclusionVolumeOverride>(true);
            ao.mode = id == "ssao" ? ScreenSpaceAmbientOcclusionMode.SSAO : ScreenSpaceAmbientOcclusionMode.GTAO;
            if (id == "aoNear") ao.falloffDistance = 4;
            if (id == "balanced" || id == "showroom")
            {
                ao.quality = ScreenSpaceAmbientOcclusionQuality.Low;
                ao.falloffDistance = 14;
            }
            if (id == "showroom")
            {
                var tone = p.Add<Tonemapping>();
                tone.mode.Override(TonemappingMode.ACES);
                var grade = p.Add<ColorAdjustments>();
                grade.postExposure.Override(-0.65f);
                grade.contrast.Override(12f);
                var bloom = p.Add<Bloom>();
                bloom.intensity.Override(0.14f);
                bloom.threshold.Override(1.1f);
                AddSpot(anchor + new Vector3(-3, 2, -1), new Color(0.38f,0.69f,1f), 4.4f);
                AddSpot(anchor + new Vector3(2,2,2), new Color(1,0.58f,0.27f), 7.5f);
            }
        }
    }

    void AddSpot(Vector3 at, Color color, float intensity)
    {
        var l = new GameObject("Accent").AddComponent<Light>();
        l.type = LightType.Spot;
        l.transform.position = at;
        l.transform.LookAt(anchor);
        l.spotAngle = 100;
        l.innerSpotAngle = 55;
        l.range = 8;
        l.color = color;
        l.intensity = intensity;
    }

    void AddLights(int count)
    {
        for (int i=0; i<count; i++)
        {
            var point = new GameObject("Overlap " + i).AddComponent<Light>();
            float a = Mathf.PI * 2 * i / count;
            point.transform.position = anchor + new Vector3(Mathf.Sin(a)*2.7f,1.5f,Mathf.Cos(a)*2.7f);
            point.type = LightType.Point;
            point.range = 7;
            point.intensity = 1.6f;
            point.color = i%2==0 ? new Color(0.15f,0.48f,1) : new Color(1,0.3f,0.1f);
        }
    }

    VolumeProfile NewVolume(string name, bool local)
    {
        var volume = new GameObject(name).AddComponent<Volume>();
        volume.priority = local ? 1001 : 1000;
        volume.isGlobal = !local;
        if (local)
        {
            volume.gameObject.layer = 8;
            volume.transform.position = Start + Vector3.forward*0.55f;
            var box = volume.gameObject.AddComponent<BoxCollider>();
            box.isTrigger = true;
            box.size = new Vector3(2,2,0.8f);
            volume.blendDistance = 0.55f;
            volume.UpdateColliders();
            Data.volumeTrigger = Camera.transform;
        }
        volume.sharedProfile = ScriptableObject.CreateInstance<VolumeProfile>();
        return volume.sharedProfile;
    }

    public void Pose(float phase)
    {
        float wave = Mathf.Sin(2 * Mathf.PI * phase);
        var drift = new Vector3(0.24f*wave,0.12f*wave,0.94f*wave);
        Camera.transform.position = Start + drift;
        Camera.transform.rotation = Quaternion.FromToRotation(Aim*Vector3.forward, Aim*Vector3.forward*6.6f - drift) * Aim;
        if (Id == "moving" || Id == "surface")
            Key.transform.position = lightStart + Vector3.forward*(2.4f*wave);
    }

    public string Observe()
    {
        var renderer = Data.scriptableRenderer;
        var mode = renderer.GetType().GetProperty("renderingModeActual",BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public);
        var stack = VolumeManager.instance.stack;
        var ssr = stack.GetComponent<SSR>();
        var ao = stack.GetComponent<ScreenSpaceAmbientOcclusionVolumeOverride>();
        var gi = stack.GetComponent<SurfaceCacheGIVolumeOverride>();
        var probe = Probe.texture;
        return JsonUtility.ToJson(new State {
            path = mode?.GetValue(renderer)?.ToString() ?? "unavailable", scene=SceneManager.GetActiveScene().name,
            scale=Pipeline.renderScale, maps=LightmapSettings.lightmaps.Length, probes=LightmapSettings.lightProbes?.count ?? 0,
            maskMaps=LightmapSettings.lightmaps.Count(m=>m.shadowMask),
            slot=Slot, key=Key.enabled ? Key.type+"/"+Key.bakingOutput.lightmapBakeType+"/"+Key.shadows : "off",
            lights=Object.FindObjectsByType<Light>(FindObjectsSortMode.None).Count(l=>l.isActiveAndEnabled),
            screen=$"{Target.width}x{Target.height}", probe=Probe.enabled ? $"{Probe.mode}/{Probe.refreshMode}/{probe?.width}" : "off",
            ao=Slot==6 ? "off" : $"{ao?.mode}/{ao?.quality}/{ao?.falloffDistance}",
            post=Data.renderPostProcessing, global=mainVolume.enabled,
            shadowAtlas=Pipeline.additionalLightsShadowmapResolution, mainAtlas=Pipeline.mainLightShadowmapResolution,
            shadowMode=QualitySettings.shadowmaskMode.ToString(), soft=Pipeline.supportsSoftShadows,
            boxProjection=Probe.boxProjection, boxSize=Probe.size.ToString(), slicing=Probe.timeSlicingMode.ToString(),
            layerMask=Data.volumeLayerMask.value, probeVersion=probe ? (int)probe.updateCount : -1,
            ssr=Slot==4 ? $"{ssr?.marchingMethod.value}/{ssr?.maxRayLength.value}/{ssr?.reflectionStrength.value}" : "off",
            surface=Slot==5 && gi!=null && gi.enabled.value,
            features=string.Join(",",Pipeline.rendererDataList[Slot].rendererFeatures.Where(x=>x && x.isActive).Select(x=>x.GetType().Name)),
            device=SystemInfo.graphicsDeviceName, api=SystemInfo.graphicsDeviceType.ToString(), cores=SystemInfo.processorCount,
            engine=Application.unityVersion, msaa=Pipeline.msaaSampleCount
        });
    }

    [Serializable] class State
    {
        public string path,scene,key,screen,probe,ao,ssr,features,device,api,engine;
        public bool post,global,surface,boxProjection,soft;
        public string boxSize,shadowMode,slicing;
        public int shadowAtlas,mainAtlas,layerMask,probeVersion;
        public float scale;
        public int maps,probes,maskMaps,slot,lights,cores,msaa;
    }
}
