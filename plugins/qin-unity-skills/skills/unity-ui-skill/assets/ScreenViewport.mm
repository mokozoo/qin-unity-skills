#import <UIKit/UIKit.h>

extern "C" UIView* UnityGetGLView(void);

// A fullscreen iPad can report corner padding even when its top edge is clear.
extern "C" int QinClearPadTop()
{
    if (UIDevice.currentDevice.userInterfaceIdiom != UIUserInterfaceIdiomPad) return 0;
    UIView* view = UnityGetGLView();
    UIWindow* window = view.window;
    UIWindowScene* scene = window.windowScene;
    if (!scene || !scene.statusBarManager.statusBarHidden ||
        !CGRectEqualToRect(window.bounds, scene.screen.bounds) ||
        !CGRectEqualToRect([view convertRect:view.bounds toView:window], window.bounds)) return 0;
#if defined(__IPHONE_27_1) && __IPHONE_OS_VERSION_MAX_ALLOWED >= __IPHONE_27_1
    if (@available(iOS 27.1, *))
    {
        for (UIViewReservedRegion* region in [view reservedRegionsOfKind:[UIViewReservedRegionKind occlusionRegionKind]])
        {
            if (CGRectIntersectsRect(view.bounds, region.frame) &&
                CGRectGetMinY(region.frame) < CGRectGetMinY(view.bounds) + view.safeAreaInsets.top) return 0;
        }
    }
#endif
    return 1;
}
