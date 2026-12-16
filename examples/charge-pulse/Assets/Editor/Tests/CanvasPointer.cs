using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Qin.UnitySamples.Tests
{
    static class CanvasPointer
    {
        // Each sample Canvas has its own render target and camera.
        public static void ClickCenter(EventSystem events, RectTransform button)
        {
            GraphicRaycaster raycaster = button.GetComponentInParent<GraphicRaycaster>();
            Camera camera = raycaster.eventCamera;
            Vector2 center = RectTransformUtility.WorldToScreenPoint(camera, button.TransformPoint(button.rect.center));
            Assert.That(RectTransformUtility.RectangleContainsScreenPoint(button, center, camera), Is.True, button.name);
            PointerEventData pointer = new PointerEventData(events) { position = center, button = PointerEventData.InputButton.Left };
            List<RaycastResult> hits = new List<RaycastResult>();
            raycaster.Raycast(pointer, hits);
            Assert.That(hits, Is.Not.Empty, button.name);
            pointer.pointerCurrentRaycast = hits[0];
            GameObject receiver = ExecuteEvents.ExecuteHierarchy(hits[0].gameObject, pointer, ExecuteEvents.pointerClickHandler);
            Assert.That(receiver, Is.SameAs(button.gameObject), hits[0].gameObject.name);
        }
    }
}
