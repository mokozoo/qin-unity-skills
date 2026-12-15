mergeInto(LibraryManager.library, {
  QinMobileBrowser: function () {
    if (typeof navigator === 'undefined') return 0;
    var hints = navigator.userAgentData;
    var ua = navigator.userAgent || '';
    var mac = navigator.platform === 'MacIntel' || /Macintosh/i.test(ua);
    return (hints && (hints.mobile || /^(Android|iOS|iPadOS)$/i.test(hints.platform)) ||
      /Android|iPhone|iPad|iPod|Windows Phone|Mobile\//i.test(ua) ||
      mac && navigator.maxTouchPoints > 1) ? 1 : 0;
  },

  // Fractions of the rendered canvas, in Unity edge order. Page margins already clear some edges.
  QinCanvasInsets: function (address) {
    var p = address >> 2;
    HEAPF32[p] = HEAPF32[p + 1] = HEAPF32[p + 2] = HEAPF32[p + 3] = 0;
    if (typeof document === 'undefined' || !document.body || !Module.canvas) return;
    var canvas = Module.canvas;
    var box = canvas.getBoundingClientRect();
    if (!(box.width > 0 && box.height > 0)) return;
    var probe = Module.qinInsetProbe;
    if (!probe || !probe.isConnected) {
      probe = document.createElement('div');
      probe.setAttribute('aria-hidden', 'true');
      probe.style.cssText = 'position:fixed;visibility:hidden;pointer-events:none;top:0;left:0;width:0;height:0;' +
        'padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) ' +
        'env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px);';
      document.body.appendChild(probe);
      Module.qinInsetProbe = probe;
    }
    var css = window.getComputedStyle(probe);
    function overlap(padding, margin, length) {
      return Math.max(0, (parseFloat(padding) || 0) - Math.max(0, margin)) / length;
    }
    HEAPF32[p] = overlap(css.paddingLeft, box.left, box.width);
    HEAPF32[p + 1] = overlap(css.paddingBottom, window.innerHeight - box.bottom, box.height);
    HEAPF32[p + 2] = overlap(css.paddingRight, window.innerWidth - box.right, box.width);
    HEAPF32[p + 3] = overlap(css.paddingTop, box.top, box.height);
  }
});
