#include "../../../../unity-ui-skill/assets/ScreenViewport.mm"
#include <cstdio>

extern "C" UIView* UnityGetGLView(void) { return nil; }

int main()
{
    // Use a nonzero origin to catch comparisons against the wrong space.
    const CGRect view = CGRectMake(8, 12, 1376, 1032);
    const struct { const char* name; CGRect frame; bool strip; } cases[] = {
        {"top", CGRectMake(8, 12, 1376, 32), true},
        {"left", CGRectMake(8, 12, 32, 1032), true},
        {"right", CGRectMake(1352, 12, 32, 1032), true},
        {"clipped", CGRectMake(0, 0, 1440, 44), true},
        {"localized camera", CGRectMake(622, 12, 140, 32), false},
        {"partial side", CGRectMake(8, 22, 32, 1022), false},
        {"bottom", CGRectMake(8, 1024, 1376, 20), false},
        {"center", CGRectMake(684, 12, 24, 1032), false},
        {"outside", CGRectMake(1384, 12, 48, 1032), false},
        {"whole view", view, false}
    };
    for (const auto& sample : cases)
    {
        if (QinPadEdgeStrip(view, sample.frame) != sample.strip)
        {
            std::fprintf(stderr, "Unexpected iPad edge classification for %s.\n", sample.name);
            return 1;
        }
    }
    if (QinClearPadTop() || QinPadHiddenBar(nil, view)) return 1;
    std::puts("iPad edge classification and detached view checks passed.");
    return 0;
}
