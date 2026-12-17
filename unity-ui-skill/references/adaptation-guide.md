# UI Toolkit screen adaptation

Use one screen record for a HUD, shop, inventory, dialog or gameplay overlay. It tells the next engineer where each group belongs, what it may do when space runs out, and which real action proves the result. The same fields work across games. Each game supplies its own minimum sizes, artwork, orientation policy and supported states. [Blank screen record](screen-adaptation-record.md) · [Completed Gold Panner shop record](gold-panner.md#worked-shop-record)

## Start from the mounted screen

Open the page through its production route. Identify its UIDocument or PanelRenderer, PanelSettings, UXML, USS and controller. Name each independent group in that tree. Include persistent chrome supplied by the parent and dialogs created in code. A standalone shop and a shop mounted inside Camp can have the same UXML and different usable space.

Put the region structure and reading order in UXML. Use USS classes for the approved arrangements and visual states. Let one C# owner read current window geometry and apply classes or local offsets to the mounted elements. Keep focus, scroll position, selected item and action bindings with that instance. The game-wide profile and geometry reader feed every screen record. [Screen profiles and binding](screen-profiles.md#bind-the-result)

## Isolate a device report

Separate where the bug was seen from what needs to change. A screenshot from one phone identifies a reproduction case. It does not establish a device exception or a new default for every page.

1. **Reproduce.** Read the existing [screen record](screen-adaptation-record.md) and the last accepted layout. Identify the requested Skill, page or control. Record the reported model, runtime, inner or cover display, posture, orientation, app window, scale, insets, obstruction and actual page state. Mark missing facts unknown. Keep the original frame and measured painted and hit bounds. Label a simulated window separately.
2. **Isolate.** Keep the page open. Change one input at a time. Compare a clear window at the same size, another phone with the same obstruction, the opposite orientation and a nearby size on each side of the failing threshold. Compare a sibling page with the same header or component. Find the first incorrect value from host and active window through safe pane, scale, container, content, artwork and input.
3. **Choose the smallest owner.** Fix a bad local constraint in that group. Use measured available width, obstruction intersection or content overflow as the trigger. Apply it to every phone that meets the condition and restore the original values when it clears. Avoid model and resolution switches. Change a shared reader, profile or template only when its output is wrong across consumers or a measured platform contract is violated. List its consumers and keep the existing clear layout as a control.
4. **Compare layouts.** Try the authored arrangement with correct bounds first. Then compare local spacing, wrapping, reflow or scrolling where needed. Reject obscured actions, unreadable copy, distorted artwork, missed taps or lost state. Among valid options prefer the arrangement that preserves hierarchy and anchor positions with the most usable content. Record the deciding measurement.
5. **Replay and restore.** Run the game's local Unity CLI from the production route. Recheck every affected state and locale through host selection, window and safe area, fit, open overlays, input and return. Include the failing phone, comparable phones, clear tablets, supported foldable displays and a desktop window. Test mobile and desktop browser hosts when supported. Exercise resize or transfer without closing the page. Compare before, changed and restored frames. Check an unaffected screen at the same size and all consumers of any shared change.

Update the same record with the trigger, bound, exit, preserved controls, rejected alternatives and evidence. Keep repeatable cases in the receiving game's test map. On later merges, replay the failing case and its clear control before revising the accepted rule. Preserve independent features from the incoming change.

## Diagnose a recurring layout failure

Start with the last accepted frame from the same route, locale and data state. Keep the window fixed while changing pages. Then keep the page open while changing the window. These two comparisons separate a page defect from a host or shared layout defect.

| Symptom | Decisive check | Smallest useful correction |
| --- | --- | --- |
| A desktop preview has a camera gap, or a phone browser misses one | Compare identical canvas sizes on [different hosts](#identify-the-running-host). Check the active preview override and where the browser canvas intersects the reported inset. | Clear simulated hardware on ordinary desktop hosts. Convert only the intersecting region into the mobile canvas once. |
| A clear tablet or unfolded window keeps a gap | Compare cold entry with a live transfer to the same size. Inspect both the safe rectangle and the list of blocked regions after the change. | Expire geometry belonging to the previous display. Preserve real local obstructions, dividers and gesture edges. |
| A side camera pushes the whole bar down | Trace the available interval before and after each inset, parent padding and local exclusion. Check whether the same lens already bounded the interval. | Apply each exclusion once. Fit the affected row before changing the scale of any neighboring group. |
| Only a list, popup or reused cell breaks | Open the longest locale, scroll to the last item, switch tabs or pages and come back. Compare painted pixels, glyphs and actual picks with the original frame. | Fix the local viewport, artwork fit or binding. Keep the shared header, dock and unrelated screen unchanged. |
| A display capture looks cropped or the automation reports a tap with no visible effect | Match the active display, foreground window and image orientation. Reacquire the target after the layout settles and verify the resulting selection or page. | Correct the capture or input mapping before changing layout. A tap receipt alone cannot establish success. |
| A passing change brings back an old defect | Compare incoming defaults, runtime placement, instructions and test expectations against the accepted record. Run a known failing case through an independent check. | Keep unrelated changes. Restore the affected rule and its regression together. Require the old failure to be rejected and a clear control to pass. |

Record the failing and restored measurements in the [same screen record](screen-adaptation-record.md#acceptance). See the [Gold Panner examples](gold-panner.md#distinguish-shared-and-local-failures) for an identical symptom with different owners.

## Identify the running host

Decide which platform owns the window before measuring layout. The same 9:16 rectangle can be a desktop Game view, a resizable browser or a phone. Window shape chooses the composition. Only the running host can report a physical obstruction.

| Host | Top edge and other boundaries | Check |
| --- | --- | --- |
| Non-mobile — Unity Editor, UI Builder, PC, console, desktop WebGL | Use the whole game viewport. Clear mobile padding, masks, cutouts, hinge and camera overrides on every edge. Keep ordinary artwork margins. | Select a mobile build target and resize the Game view to phone proportions. The header stays at its clear anchor with no mobile preview. |
| Mobile — iOS, iPadOS, Android, phones and tablets running WebGL | Start with the current app window or canvas. Protect the controls affected by actual system edges, a cutout or a separating fold. Keep scenery full bleed. | Compare clear and obstructed windows at identical dimensions, then remove the obstruction without closing the page. |
| Clear iPad or phone | Start at the top of the drawable viewport. Preserve a genuine system bar, bottom gesture edge or local reservation independently. | Compare portrait and both landscape directions with a clear desktop of the same size. A rotated hidden status bar or a bottom inset alone must leave the header unchanged. |
| Confirmed iPhone Duo | Read the current panel and window. Discard the previous panel’s camera region on transfer. | Replay the outer aperture in each turn, the inner panel and a return at unchanged dimensions. |

For WebGL, identify the browser host at runtime. Check mobile platform hints, Android and iOS identifiers and the desktop-style iPad browser. A touch laptop and a narrow desktop window remain desktop cases. Subtract any space the web page already provides around the canvas before converting the remaining CSS insets to Player pixels. [Viewport adapters](screen-profiles.md#resolve-the-host-and-current-window)

Use a separate, explicitly selected replay for mobile geometry. Clear its inputs on exit. Reopen the ordinary Game view and compare it with a clean launch. A full viewport means the game uses its available content area. Leave OS fullscreen and browser window controls to their owners.

## Keep the declared menu shell mounted

When the receiving game declares a shared header and navigation bar across its menu, list the routes that inherit them. Include child pages, payment, recovery, confirmation and error views. Record any gameplay scene with its own HUD and input owner. Let the shell own the actual header and navigation instances, their order, anchors, painted backing and actions. Change the content host when a page opens. A resize preserves the same page, control instances and authored composition. Use the remaining body space for a list, scroll view or dialog.

For a modal inside this shell, fit the card and its input shield between the painted header and navigation. The shield blocks the underlying body. Keep the declared shell controls visible and operable. On a shell action, dismiss or replace the current body through its normal navigation owner. Verify the intended destination and one action per tap. Give an external platform purchase sheet or a separately owned gameplay scene its own window and input record.

Open each affected page through the production menu and keep it open while resizing, rotating or folding. Compare its actual shell nodes, order, painted edges and touch bounds with the home page at the same geometry. Save the full frame with the modal visible, hit each declared action and an obscured body target, then return to the original route and focus. Reopen the modal between navigation trials. A passing close-and-return alone establishes only that path.

## Choose the space before placing the group

| Region | Placement rule | Smallest useful check |
| --- | --- | --- |
| Backdrop or scenery | Cover the viewport proportionally. Identify protected landmarks when cropping. Let approved art extend into passive space. | Inspect all four edges and the subject in the foreground pane. |
| Header or resource row | Give each corner and the middle group a declared anchor. Account for a local obstruction only where its bounds meet the group. | Measure the painted frame and pick the outer edge of each action in both asymmetric turns. |
| Playfield | Fit the visible subject into the band between the painted header and the highest footer control. Share the active camera projection with input. | Drag near the visible rim and observe the gameplay response. |
| List or grid | Subtract fixed chrome and gutters first. Choose columns from the usable container width and the minimum readable item width. Give variable content a ScrollView. | Reach the first and last complete item with the longest supported label. |
| Footer or navigation | Give the backing and the live controls separate bounds. Extend a sliced or tiled backing and keep controls at their declared centers and minimum hit sizes. | Check the final painted row, gap between adjacent targets, last action and bottom gesture clearance. |
| Dialog or sheet | Cover the window with the scrim. Keep the title, Close and primary action on one usable pane. Scroll the variable body. | Open, scroll, cancel and reopen. Check the picked element, shielding and restored focus. |

For an ordinary window, use the current app viewport. A separating hinge divides it into contiguous panes. Select a foreground pane according to the game's policy and intersect its content area with current safe bounds. A nonseparating crease is a local reservation if it obscures a group. Record which coordinate frame owns every anchor. A pane midpoint, a safe-area midpoint and the center of a painted frame can all differ. [Group centering](screen-adaptation.md#center-a-group-within-its-declared-bounds)

## Apply the scale and reservations once

1. [Identify the running host](#identify-the-running-host), then choose the authored composition for the usable shape. In linked projects the portrait reference is 2160 × 3840 and the landscape reference is 3840 × 2160. Record any logical projection used by that screen. At 1080 × 1920 the portrait pixel multiplier is 0.5.
2. Use the uniform fit `min(viewportWidth / referenceWidth, viewportHeight / referenceHeight)` for reference-pixel dimensions, margins and offsets. If PanelSettings already supplies that projection, set the corresponding logical values once. Measure the usable pane to decide how the groups reflow. Icons, circular subjects and hit regions keep their proportions. [Scale and geometry ownership](screen-adaptation.md#scale-and-geometry-ownership)
3. Read the foreground app window, its origin, scale, safe rectangle, local cutouts and reported fold. Convert into the mounted panel's coordinates once. For a bottom-left Player-pixel rectangle, the top-left edges are `(xMin, H - yMax)` and `(xMax, H - yMin)`. Map both through `RuntimePanelUtils.ScreenToPanel` for a screen-space panel. A child inside an already-inset parent consumes the parent's local rectangle. [Unity safe area](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Screen-safeArea.html) · [Unity screen-to-panel conversion](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/UIElements.RuntimePanelUtils.ScreenToPanel.html)
4. Observe the mounted host's settled geometry and the platform's display, orientation and reservation changes. A window can move, acquire a hinge or change exposed corners while its dimensions stay constant. Recompute from the authored anchors, clear obsolete inline overrides and unregister subscriptions when the tree detaches. Applying identical geometry twice must produce the same positions. [Unity geometry event](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/UIElements.GeometryChangedEvent.html)

## Reflow when the controls stop fitting

Calculate the required group width from painted or interactive extents, whichever is larger, plus the declared gutters. Compare it with the group's clear interval at its actual height. Reserve fixed headers, footers and modal actions before budgeting body height. Measure real glyphs, outlines and touch regions under the current font, locale and panel scale.

If a group meets its floors, keep its authored order and offsets. If it fails, change the affected region using its approved second row, alternate column or scrolling body. For example, a two-column shop needs room for a tappable navigation row on one side and a complete item, price and action on the other. A wide window split by a hinge can still require a single-column shop. Size the columns from the selected pane. Enter and leave the breakpoint with the same tab and item selected. [Stock lists](layout-and-input.md#fit-an-illustrated-stock-list)

Use a local exception when a measured collision, authored landmark or confirmed device policy needs a different result. Record its trigger, group, permitted adjustment, exit and regression pair. Compare the obstructed case with a clear case of the same size. Use the portable profile IDs for geometry and keep the game-specific policy beside the affected group. [Gold Panner cases](gold-panner.md)

## Fit the top resource row

Default to one top row. Check its alignment independently of the top inset. Compare the vertical centers of all three resource faces and both corner controls on the rendered frame after navigation. Test every registered tablet orientation and an ordinary window with the same dimensions. Recheck an unobstructed split window, the inner display and a return from a window with a camera. Recompute from the live pane even when its dimensions stay unchanged.

**Both iPhone Duo panels require one row.** Apply this rule before any fallback below. On the cover, intersect the first line with the clear space beside the current lens and its expanded reservation. Center the resource group in that lane. A lower lens changes the footer only. On the inner panel, clear cover geometry and fit the current safe pane, including a split window. If a real central obstruction still intersects a control, translate all five controls together just beyond it. Refit the body from the resulting header bottom. Never drop the counters alone. A hinge can separate the horizontal groups, but their center Y must still agree.

Start at the authored first-line height. Place each corner action at its clear outer margin. When a precise corner camera obstructs an action, move that action horizontally until its visible artwork and touch target clear the local reservation and required gutter. Use the settled corner geometry for the next step.

Keep the designated central artwork on its declared anchor, such as the middle coin frame on the active pane midpoint. Lay out every neighboring resource on that centerline. Try the authored row, then its approved compact spacing and proportional bar sizes. Preserve each control's registered minimum text size, full touch target and positive gutter. At each trial, compare the union of artwork and touch bounds for every control with its neighbors, pane edges and local obstructions at that height. For a first-line HUD with a pane-centered resource, prefer the pane midpoint across display types. When even the compact group cannot fit at that midpoint, clamp its center to the nearest position inside the clear interval before considering another line. Keep Settings or Return close to the nearer active glass or reservation edge, with its actual trim and hit bounds fully clear. When only a broad safe inset is known, use its reported edge as the boundary. Measure the clear interval between the corner controls inside that boundary, including on an unidentified display.

Use the first readable trial that fits. On an ordinary phone, if an obstruction leaves no clear interval for the compact group, move the whole resource group down just far enough for its full bounds and gutters to clear the obstruction or corner controls. Keep its center anchor and order. If a device reports both a local camera and a deeper safe edge, check the lowered group's hit targets against both boundaries after rounding. The corners may still fit beside the camera. Recheck the body below it. Recompute from the original first line on every resize or reservation change.

| Native replay on the same mounted screen | Expected result |
| --- | --- |
| Clear window at a size that accommodates the row | Corners and resources share the first line. Record its Y and the middle artwork's center X. |
| Same size, top-right aperture, Settings shifted left of it | A clear authored or compact row stays on the first line. Verify all resource artwork, touch bounds and the gap to Settings. |
| Same size, mobile host reporting an asymmetric safe inset with no device identity | Keep the inset reserved. If all controls fit between the corner actions, keep their first-line height and move the resource group only as far as necessary. |
| Duo cover or inner window, including an expanded reservation or a live fold | Require one centerline across the two actions and all three resources. Test the same window size after transferring back. |
| Ordinary phone, expanded or centered reservation leaves no interval for the compact row | The resources descend together. Clear corners retain their first-line positions and the middle artwork retains its center X. |
| Resize through the compact minimum, then widen and remove the reservation | At the first failing width the full group clears the corners below. Restoring the initial geometry restores the original positions, focus and open page. |

Save the actual pane, reservation, row Y, center error, nearest painted and touch gaps, and a full frame for each transition. Pick the outer edges of the two corner actions and each resource in their owning scenes. Include the longest supported labels or values. [Gold Panner header](gold-panner.md#header-and-glass)

## Inspect the opened page

Navigate through the real controls. Wait for the new page to paint its localized data and artwork. Inspect a full frame and a readable crop of the interior. Check tabs, titles, body text, amounts, icons, selected states, scroll clips and the final action. Include empty, populated, pending and error states when reachable. A successful pick can coexist with a covered caption.

Measure the panel and header separately. A top row can fit beside a camera while a wider sheet crosses its lower edge. Fit that sheet below the overlapping region, including its Close target. Clear the offset as soon as the region disappears, even when the window keeps the same dimensions.

Check the image inside its frame. Compare the painted proportions of unsliced art with the source, including error cards and button faces. Extend a cropped backdrop or the repeatable center of a sliced border. If a second illustrated frame cannot fit, lay out the message and action on the existing panel. For a short pane, use a suitable wide frame and reflow its contents. Limit the reading width on very wide displays. Keep the last row reachable and release any space left by a hidden footer.

Verify the final scaled bounds. On a high-resolution panel, rounding opposite edges separately can magnify a small layout error. Fit one whole dimension, derive the other from the artwork ratio and check both edges again after projection. Include the painted border beyond the content box when measuring clearance.

Switch tabs, open a dialog, rotate or fold, and switch back. Check for stale sizes and scroll offsets, clipped close buttons and overlays covering the next action. Reopen the same route in the same locale and compare the corrected frame with the failing one. [Gold Panner examples](gold-panner.md#shops-lists-and-dialogs)

## Accept the record in the player

Exercise every supported profile, registered state and installed locale for the changed surface. Include a compact pane, both sides of each changed fit threshold, a wide clear window and asymmetric reservations. Open a scrolled list or a modal, rotate or fold, interact on the new pane, restore and return. Check the actual foreground artwork, glyphs and nearest painted gaps as well as native picks and destinations.

Record the source revision, actual runtime, window versus capture size, input source and missing cases. An Editor replay exercises its supplied geometry. A Simulator or physical Player can establish the native window it actually received. A physical fold or finger gesture needs its own observation. Use the existing receiver inventory and native evidence format for results. [Per-interface evidence](screen-adaptation.md#native-admission-evidence-format) · [Whole-game inventory](layout-and-input.md#register-the-game)
