using NUnit.Framework;
using Qin.UnityUI;
using UnityEngine;

public sealed class ScreenViewportCases
{
    [TestCase(RuntimePlatform.WindowsPlayer, false, false, false)]
    [TestCase(RuntimePlatform.OSXPlayer, false, false, false)]
    [TestCase(RuntimePlatform.LinuxPlayer, false, true, false)]
    [TestCase(RuntimePlatform.PS5, false, false, false)]
    [TestCase(RuntimePlatform.Android, true, false, false)]
    [TestCase(RuntimePlatform.IPhonePlayer, true, true, false)]
    [TestCase(RuntimePlatform.WebGLPlayer, true, true, false)]
    [TestCase(RuntimePlatform.IPhonePlayer, false, false, true)]
    [TestCase(RuntimePlatform.Android, false, false, true)]
    [TestCase(RuntimePlatform.WebGLPlayer, false, false, false)]
    [TestCase(RuntimePlatform.WebGLPlayer, false, true, true)]
    public void RunningHostChoosesHardware(RuntimePlatform platform, bool editor, bool browserMobile, bool expected)
    {
        Assert.That(ScreenViewport.IsMobileHost(platform, editor, browserMobile), Is.EqualTo(expected));
    }

    [Test]
    public void OrdinaryEditorHasNoMobilePreview()
    {
        Assert.That(ScreenViewport.IsMobile, Is.False);
        Assert.That(ScreenViewport.Cutouts, Is.Empty);
        Assert.That(ScreenViewport.SafeArea, Is.EqualTo(new Rect(0, 0, Screen.width, Screen.height)));
    }

    [TestCase(1920, 1080)]
    [TestCase(1080, 2400)]
    [TestCase(1668, 2420)]
    [TestCase(2420, 1668)]
    public void SameRasterCanLoseAnObstructionWithoutLosingOtherEdges(int width, int height)
    {
        Rect window = new Rect(0, 0, width, height);
        Rect mobile = Rect.MinMaxRect(12, 40, width - 16, height - 80);
        Assert.That(ScreenViewport.ResolveSafeArea(window, mobile, false), Is.EqualTo(window));
        Assert.That(ScreenViewport.ResolveSafeArea(window, mobile, true), Is.EqualTo(mobile));
        Rect pad = ScreenViewport.ResolveSafeArea(window, mobile, true, clearPadTop: true);
        Assert.That(pad, Is.EqualTo(Rect.MinMaxRect(12, 40, width - 16, height)));
        Assert.That(ScreenViewport.ResolveSafeArea(window, mobile, false), Is.EqualTo(window));
        Assert.That(ScreenViewport.ResolveSafeArea(window, window, true), Is.EqualTo(window));
        Assert.That(ScreenViewport.ResolveSafeArea(window, Rect.zero, true), Is.EqualTo(window));
    }
}
