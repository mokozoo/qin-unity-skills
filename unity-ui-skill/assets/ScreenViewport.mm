#import <UIKit/UIKit.h>

extern "C" UIView* UnityGetGLView(void);

// A hidden status bar can be reported along the side after the Unity view
// rotates. Only discard a complete edge strip, never a local obstruction.
static bool QinPadEdgeStrip(CGRect bounds, CGRect region)
{
    CGRect clipped = CGRectIntersection(bounds, region);
    if (CGRectIsEmpty(clipped)) return false;
    bool across = CGRectGetWidth(clipped) == CGRectGetWidth(bounds) &&
        CGRectGetHeight(clipped) < CGRectGetHeight(bounds) &&
        CGRectGetMinY(clipped) == CGRectGetMinY(bounds);
    bool side = CGRectGetHeight(clipped) == CGRectGetHeight(bounds) &&
        CGRectGetWidth(clipped) < CGRectGetWidth(bounds) &&
        (CGRectGetMinX(clipped) == CGRectGetMinX(bounds) || CGRectGetMaxX(clipped) == CGRectGetMaxX(bounds));
    return across || side;
}

static bool QinFullscreenPad(UIView* view)
{
    if (UIDevice.currentDevice.userInterfaceIdiom != UIUserInterfaceIdiomPad) return false;
    UIWindow* window = view.window;
    UIWindowScene* scene = window.windowScene;
    if (!scene || !scene.screen || !scene.statusBarManager.statusBarHidden || CGRectIsEmpty(view.bounds)) return false;
    id<UICoordinateSpace> screen = scene.screen.coordinateSpace;
    CGRect shown = [view convertRect:view.bounds toCoordinateSpace:screen];
    return CGRectContainsRect(shown, CGRectInset(screen.bounds, .5, .5)) &&
        CGRectContainsRect([view convertRect:view.bounds toView:window], CGRectInset(window.bounds, .5, .5));
}

// Native reserved-region readers can use the same rule as the safe-area bridge.
extern "C" bool QinPadHiddenBar(UIView* view, CGRect frame)
{
    return QinPadEdgeStrip(view.bounds, frame) && QinFullscreenPad(view);
}

extern "C" int QinClearPadTop()
{
    UIView* view = UnityGetGLView();
    if (!QinFullscreenPad(view)) return 0;
#if defined(__IPHONE_27_1) && __IPHONE_OS_VERSION_MAX_ALLOWED >= __IPHONE_27_1
    if (@available(iOS 27.1, *))
    {
        for (UIViewReservedRegion* region in [view reservedRegionsOfKind:[UIViewReservedRegionKind occlusionRegionKind]])
        {
            if (!QinPadEdgeStrip(view.bounds, region.frame) && CGRectIntersectsRect(view.bounds, region.frame) &&
                CGRectGetMinY(region.frame) < CGRectGetMinY(view.bounds) + view.safeAreaInsets.top) return 0;
        }
    }
#endif
    return 1;
}
