using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.TestTools;
using UnityEngine.UI;

namespace Qin.UGUI.Tests
{
    public sealed class CanvasInputTests
    {
        [UnityTest]
        public IEnumerator DecorationKeepsTheButtonAndModalRoute()
        {
            GameObject host = new GameObject("Fixture", typeof(EventSystem));
            try
            {
                EventSystem events = host.GetComponent<EventSystem>();
                GameObject canvas = new GameObject("Menu", typeof(Canvas), typeof(GraphicRaycaster));
                canvas.transform.SetParent(host.transform, false);
                canvas.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay;
                Image face = AddImage(canvas.transform, "Confirm");
                Button button = face.gameObject.AddComponent<Button>();
                button.targetGraphic = face;
                Image ornament = AddImage(button.transform, "Decoration");
                Image shield = AddImage(canvas.transform, "Modal shield");
                shield.gameObject.SetActive(false);
                int clicks = 0;
                button.onClick.AddListener(() => clicks++);
                yield return null;

                Component[] original = canvas.GetComponentsInChildren<Component>(true);
                RectTransform slot = face.rectTransform;
                Rect bounds = slot.rect;
                Vector2 anchor = slot.anchoredPosition;
                Button.ButtonClickedEvent action = button.onClick;
                Vector2 point = RectTransformUtility.WorldToScreenPoint(null, slot.TransformPoint(bounds.center));
                Assert.That(Click(events, point, ornament, 2), Is.SameAs(button.gameObject));
                Assert.That(clicks, Is.EqualTo(1));

                ornament.raycastTarget = false;
                yield return null;
                Assert.That(Click(events, point, face, 1), Is.SameAs(button.gameObject));
                Assert.That(clicks, Is.EqualTo(2));
                button.interactable = false;
                Click(events, point, face, 1);
                Assert.That(clicks, Is.EqualTo(2));
                button.interactable = true;
                shield.gameObject.SetActive(true);
                yield return null;
                Assert.That(Click(events, point, shield, 2), Is.Null);
                Assert.That(clicks, Is.EqualTo(2));

                shield.gameObject.SetActive(false);
                canvas.SetActive(false);
                yield return null;
                canvas.SetActive(true);
                yield return null;
                Assert.That(Click(events, point, face, 1), Is.SameAs(button.gameObject));
                Assert.That(clicks, Is.EqualTo(3));
                CollectionAssert.AreEqual(original, canvas.GetComponentsInChildren<Component>(true));
                Assert.That(slot.parent, Is.SameAs(canvas.transform), "Button parent");
                Assert.That(ornament.transform.parent, Is.SameAs(button.transform), "Decoration parent");
                Assert.That(shield.transform.parent, Is.SameAs(canvas.transform), "Shield parent");
                Assert.That(button.onClick, Is.SameAs(action));
                Assert.That(button.targetGraphic, Is.SameAs(face));
                Assert.That(slot.anchoredPosition, Is.EqualTo(anchor));
                Assert.That(slot.rect, Is.EqualTo(bounds));
            }
            finally
            {
                Object.Destroy(host);
            }
        }

        private static Image AddImage(Transform parent, string name)
        {
            GameObject child = new GameObject(name, typeof(RectTransform), typeof(Image));
            child.transform.SetParent(parent, false);
            return child.GetComponent<Image>();
        }

        private static GameObject Click(EventSystem events, Vector2 point, Image front, int expectedHits)
        {
            PointerEventData pointer = new PointerEventData(events) { position = point, button = PointerEventData.InputButton.Left };
            List<RaycastResult> hits = new List<RaycastResult>();
            events.RaycastAll(pointer, hits);
            Assert.That(hits.Count, Is.EqualTo(expectedHits), front.name);
            Assert.That(hits[0].gameObject, Is.SameAs(front.gameObject));
            pointer.pointerCurrentRaycast = hits[0];
            return ExecuteEvents.ExecuteHierarchy(hits[0].gameObject, pointer, ExecuteEvents.pointerClickHandler);
        }
    }
}
