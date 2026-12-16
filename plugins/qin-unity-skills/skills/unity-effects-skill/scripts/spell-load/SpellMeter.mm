// Instrument only the off-screen Metal camera sweep, never the frame pacing run.
#import <Metal/Metal.h>
#include "IUnityGraphics.h"
#include "IUnityGraphicsMetal.h"
#include <atomic>

static IUnityGraphicsMetalV2* metal;
static id<MTLCommandBuffer> start;
static std::atomic<int> micros[4096];

extern "C" void UNITY_INTERFACE_EXPORT UNITY_INTERFACE_API UnityPluginLoad(IUnityInterfaces* interfaces)
{
    metal = interfaces->Get<IUnityGraphicsMetalV2>();
}

static void UNITY_INTERFACE_API mark(int sample)
{
    metal->EndCurrentCommandEncoder();
    if (sample == 0) {
        metal->CommitCurrentCommandBuffer();
        start = metal->CurrentCommandBuffer();
        return;
    }
    id<MTLCommandBuffer> buffer = metal->CurrentCommandBuffer();
    if (!buffer || start != buffer) {
        micros[sample] = -1;
    } else {
        [buffer addCompletedHandler:^(id<MTLCommandBuffer> finished) {
            double seconds = finished.GPUEndTime - finished.GPUStartTime;
            micros[sample] = (finished.status == MTLCommandBufferStatusCompleted && seconds > 0)
                ? static_cast<int>(seconds * 1e6 + 0.5) : -2;
        }];
    }
    metal->CommitCurrentCommandBuffer();
    start = nil;
}

extern "C" UnityRenderingEvent UNITY_INTERFACE_EXPORT MeterCallback()
{
    return metal ? mark : nullptr;
}

extern "C" int UNITY_INTERFACE_EXPORT MeterRead(int index)
{
    return micros[index].load();
}
