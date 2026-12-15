using System;
using UnityEngine;
#if (UNITY_WEBGL || UNITY_IOS) && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Qin.UnityUI
{
    // Unity viewport pixels, bottom-left origin. Convert to panel coordinates at the binding.
    public static class ScreenViewport
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        private static extern int QinMobileBrowser();

        [DllImport("__Internal")]
        private static extern void QinCanvasInsets([Out] float[] insets);

        private static readonly float[] Insets = new float[4];
        private static readonly bool MobileBrowser = QinMobileBrowser() != 0;
#else
        private const bool MobileBrowser = false;
#endif

#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")]
        private static extern int QinClearPadTop();
#endif

        public static bool IsMobileHost(RuntimePlatform platform, bool editor, bool mobileBrowser) =>
            !editor && (platform == RuntimePlatform.IPhonePlayer || platform == RuntimePlatform.Android ||
                platform == RuntimePlatform.WebGLPlayer && mobileBrowser);

        public static bool IsMobile => IsMobileHost(Application.platform, Application.isEditor, MobileBrowser);

        public static Rect[] Cutouts => IsMobile && Application.platform != RuntimePlatform.WebGLPlayer
            ? Screen.cutouts : Array.Empty<Rect>();

        public static Rect ResolveSafeArea(Rect window, Rect reported, bool mobile, bool clearPadTop = false)
        {
            if (!mobile || !(reported.width > 0f && reported.height > 0f)) return window;
            float left = Mathf.Max(window.xMin, reported.xMin);
            float bottom = Mathf.Max(window.yMin, reported.yMin);
            float right = Mathf.Min(window.xMax, reported.xMax);
            float top = Mathf.Min(window.yMax, reported.yMax);
            if (!(left < right && bottom < top)) return window;
            return Rect.MinMaxRect(left, bottom, right, clearPadTop ? window.yMax : top);
        }

        private static int _frame = -1;
        private static Rect _window;
        private static Rect _safe;

        public static Rect SafeArea
        {
            get
            {
                Rect window = new Rect(0f, 0f, Screen.width, Screen.height);
                if (!IsMobile) return window;
                if (_frame == Time.frameCount && window == _window) return _safe;
                _frame = Time.frameCount;
                _window = window;
                bool clearPadTop = false;
#if UNITY_WEBGL && !UNITY_EDITOR
                QinCanvasInsets(Insets);
                Rect reported = Rect.MinMaxRect(Insets[0] * window.width, Insets[1] * window.height,
                    (1f - Insets[2]) * window.width, (1f - Insets[3]) * window.height);
#else
                Rect reported = Screen.safeArea;
#if UNITY_IOS && !UNITY_EDITOR
                clearPadTop = reported.yMax < window.yMax && QinClearPadTop() != 0 && Screen.cutouts.Length == 0;
#endif
#endif
                _safe = ResolveSafeArea(window, reported, true, clearPadTop);
                return _safe;
            }
        }
    }
}
